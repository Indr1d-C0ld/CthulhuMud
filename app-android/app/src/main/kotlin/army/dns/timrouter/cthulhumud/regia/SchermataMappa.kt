@file:OptIn(ExperimentalLayoutApi::class)

package army.dns.timrouter.cthulhumud.regia

import android.graphics.Paint
import android.graphics.Typeface
import androidx.compose.animation.core.*
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import org.json.JSONObject
import kotlin.math.*

// ------------------------------------------------------------------------------------------ il mondo della mappa
// Misure del disegno in «unità del mondo», le stesse di mappa.js: una cella è 148 × 80.
private const val CW = 148f
private const val CH = 80f

class StanzaM(val id: Int, val x: Int, val y: Int, val z: Int, val nome: String, val nomeEn: String, val tipo: String, val partenza: Boolean,
              val area: String) {
    val cx get() = (x + 0.5f) * CW
    val cy get() = (y + 0.5f) * CH
    val w get() = when (tipo) { "via" -> 112f; "edificio" -> 120f; else -> 116f }
    val h get() = when (tipo) { "via" -> 34f; "edificio" -> 48f; else -> 44f }
    /** Il nome a capo in due righe al più, come avvolgi() di mappa.js. */
    val righe: List<String> by lazy { avvolgi(nome, if (tipo == "via") 18 else 19, 2) }
}

class CollM(val da: Int, val a: Int, val tipo: String, val chiuso: Boolean, val contraddetto: Boolean)
class EsternaM(val da: Int, val a: Int, val areaA: String, val nome: String, val dx: Int, val dy: Int)
class AreaM(val id: String, val nome: String, val nomeEn: String, val continente: String, val livelli: List<Int>, val larghezza: Int, val altezza: Int,
            val stanze: List<StanzaM>, val coll: List<CollM>, val esterne: List<EsternaM>) {
    val perId = stanze.associateBy { it.id }
    /** Stanze con una scala (collegamento verticale): verso quale piano. */
    val scale: Map<Int, List<Int>> = coll.filter { it.tipo == "verticale" }.flatMap { c ->
        val a = perId[c.da]; val b = perId[c.a]
        if (a == null || b == null || a.z == b.z) emptyList() else listOf(a.id to b.z, b.id to a.z)
    }.groupBy({ it.first }, { it.second }).mapValues { it.value.distinct() }

    // Audit del 15 dicembre 2026 (APP-15): filtri e ordinamenti si rifacevano a ogni fotogramma del
    // disegno; ora si preparano una volta per area (e per piano, alla prima richiesta).
    /** I collegamenti sullo stesso piano, prima gli ingressi (uscite con nome), poi le strade. */
    val collOrdinati: List<CollM> = coll.filter { it.tipo != "verticale" }.sortedBy { if (it.tipo == "nome") 0 else 1 }
    private val perPiano = HashMap<Int, List<StanzaM>>()
    fun alPiano(z: Int): List<StanzaM> = perPiano.getOrPut(z) { stanze.filter { it.z == z } }
}
class ContinenteM(val id: String, val nome: String, val nomeEn: String, val aree: List<String>)
class MondoM(val aree: List<AreaM>, val continenti: List<ContinenteM>, val panorama: List<Triple<String, String, Int>>, val avviso: String?) {
    val perArea = aree.associateBy { it.id }
    val stanza: Map<Int, StanzaM> = aree.flatMap { it.stanze }.associateBy { it.id }
}

fun leggiMondo(l: JSONObject): MondoM {
    val aree = l.arr("aree").oggetti().map { a ->
        val id = a.str("id")
        AreaM(id, pulisci(a.str("nome")), pulisci(a.str("nome_en")), a.str("continente"), a.arr("livelli").let { v -> (0 until v.length()).map { v.optInt(it) } }.ifEmpty { listOf(0) },
            a.optInt("larghezza", 1), a.optInt("altezza", 1),
            a.arr("stanze").oggetti().map { s -> StanzaM(s.optInt("id"), s.optInt("x"), s.optInt("y"), s.optInt("z"), pulisci(s.str("nome")), pulisci(s.str("nome_en")),
                s.str("tipo", "stanza"), s.optBoolean("partenza"), id) },
            a.arr("collegamenti").oggetti().map { c -> CollM(c.optInt("da"), c.optInt("a"), c.str("tipo"), c.optBoolean("chiuso"), c.optBoolean("contraddetto")) },
            a.arr("uscite_esterne").oggetti().map { u ->
                val d = u.optJSONArray("direzione")
                EsternaM(u.optInt("da"), u.optInt("a"), u.str("area_a"), pulisci(u.str("nome")), d?.optInt(0) ?: 0, d?.optInt(1) ?: 0)
            })
    }
    val cont = l.arr("continenti").oggetti().map { c -> ContinenteM(c.str("id"), c.str("nome"), c.str("nome_en"), c.arr("aree").stringhe()) }
        .ifEmpty { listOf(ContinenteM("veglia", "Il mondo", "The world", aree.map { it.id })) }
    val pan = l.arr("panorama").oggetti().map { Triple(it.str("da"), it.str("a"), it.optInt("n")) }
    return MondoM(aree, cont, pan, l.str("avviso").takeIf { it.isNotBlank() })
}

fun avvolgi(testo: String, max: Int, righe: Int): List<String> {
    val parole = testo.split(Regex("\\s+")).filter { it.isNotBlank() }
    val out = ArrayList<String>(); var riga = ""
    for (p0 in parole) {
        var p = p0
        while (p.length > max) { if (riga.isNotEmpty()) { out.add(riga); riga = "" }; out.add(p.take(max - 1) + "-"); p = p.drop(max - 1) }
        riga = if (riga.isEmpty()) p else if ("$riga $p".length <= max) "$riga $p" else { out.add(riga); p }
    }
    if (riga.isNotEmpty()) out.add(riga)
    if (out.size > righe) {
        val ultima = out.drop(righe - 1).joinToString(" ")
        return out.take(righe - 1) + (if (ultima.length > max) ultima.take(max - 1).trimEnd() + "…" else ultima)
    }
    return out
}

// colori della carta d'archivio (mappa.css)
private object CM {
    val fondo = Color(0xFF120E09); val foglio = Color(0xFF1F170E); val reticolo = Color(0x0FC9A45C)
    val ottone = Color(0xFFC9A45C); val ottoneChiaro = Color(0xFFE8CF98); val ottoneScuro = Color(0xFF8A6D3F)
    val carta = Color(0xFFE9DCBC); val carta2 = Color(0xFFD4C095); val carta3 = Color(0xFFBCA679)
    val inchiostro = Color(0xFF2E2113); val seppia = Color(0xFF6B4F2A)
    val verderame = Color(0xFF6FB3A6); val viola = Color(0xFFA993D6); val ruggine = Color(0xFFC0583F)
    val via = Color(0xFF2B2116); val strada = Color(0xFF7A5F37); val mostro = Color(0xFFD9534F); val png = Color(0xFFC9A45C)
}

private fun coloreContinente(c: String) = when (c) { "sogno" -> CM.viola; "oltre" -> CM.verderame; else -> CM.ottone }

/** Pennelli per i testi (tela nativa: più veloce di TextMeasurer quando lo zoom cambia a ogni fotogramma). */
private class Pennelli {
    // [bordo] è il contorno delle scritte: prima un Paint nuovo per ogni scritta, a ogni fotogramma (APP-15)
    val serif = Paint(Paint.ANTI_ALIAS_FLAG).apply { typeface = Typeface.create(Typeface.SERIF, Typeface.NORMAL); textAlign = Paint.Align.CENTER }
    val serifB = Paint(Paint.ANTI_ALIAS_FLAG).apply { typeface = Typeface.create(Typeface.SERIF, Typeface.BOLD); textAlign = Paint.Align.CENTER }
    val serifI = Paint(Paint.ANTI_ALIAS_FLAG).apply { typeface = Typeface.create(Typeface.SERIF, Typeface.ITALIC); textAlign = Paint.Align.CENTER }
    val sans = Paint(Paint.ANTI_ALIAS_FLAG).apply { typeface = Typeface.create(Typeface.SANS_SERIF, Typeface.BOLD); textAlign = Paint.Align.CENTER }
    val bordo = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeJoin = Paint.Join.ROUND }
}

private fun DrawScope.testo(p: Paint, t: String, x: Float, y: Float, px: Float, colore: Color, contorno: Color? = null, allinea: Paint.Align = Paint.Align.CENTER,
                            tratto: Paint? = null) {
    drawIntoCanvas { c ->
        p.textSize = px; p.textAlign = allinea
        if (contorno != null) {
            val s = (tratto ?: Paint(p)).apply {
                typeface = p.typeface; textSize = px; textAlign = allinea
                style = Paint.Style.STROKE; strokeWidth = px * 0.32f; strokeJoin = Paint.Join.ROUND; color = contorno.toArgb()
            }
            c.nativeCanvas.drawText(t, x, y, s)
        }
        p.color = colore.toArgb()
        c.nativeCanvas.drawText(t, x, y, p)
    }
}

/** Dove sta un segnalino toccabile sullo schermo. */
private sealed interface Tocco {
    data class Giocatore(val id: Int, val nome: String) : Tocco
    data class Stanza(val id: Int) : Tocco
    data class Area(val id: String, val stanza: Int? = null) : Tocco
    data class Piano(val z: Int) : Tocco
}

// ------------------------------------------------------------------------------------------ la schermata
/**
 * La carta delle aree, disegnata dal layout già calcolato dal pannello (/api/mappa): una vista
 * per area (con i piani) e una d'insieme; giocatori dal vivo da /api/posizioni ogni 5 secondi,
 * mostri e PNG accendibili. Tocco su una stanza → la sua scheda; su un giocatore → la sua scheda.
 */
@Composable
fun SchermataMappa(r: Regia) {
    val p = r.pannello!!
    LaunchedEffect(p) { r.caricaLayout() }
    val layout = r.layout
    if (layout == null) {
        var errore by remember { mutableStateOf<String?>(null) }
        LaunchedEffect(p) { try { p.oggetto("/api/mappa") } catch (e: Exception) { errore = e.message }; r.caricaLayout(true) }
        Box(Modifier.fillMaxSize().padding(24.dp), Alignment.Center) {
            if (errore != null) Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text(errore!!, color = Colori.ruggine); OutlinedButton(onClick = { errore = null; r.caricaLayout(true) }) { Text("Riprova") }
            } else CircularProgressIndicator()
        }
        return
    }
    val mondo = remember(layout) { leggiMondo(layout) }
    var posizioni by remember { mutableStateOf<JSONObject?>(null) }
    var errorePos by remember { mutableStateOf<String?>(null) }
    OgniTanto(5_000, p) {
        try { posizioni = p.oggetto("/api/posizioni"); errorePos = null } catch (e: Exception) { errorePos = e.message; if (e is ErrorePannello && e.codice == 503) posizioni = null }
    }

    // la vista resta nella Regia: tornando dalla scheda di una stanza la carta è dove la si era lasciata
    val sm = r.mappa
    var vista by sm::vista
    var piano by sm::piano
    var mostri by sm::mostri
    var png by sm::png
    var cx by sm::cx
    var cy by sm::cy
    var scala by sm::scala          // pixel per unità del mondo
    var larghezza by remember { mutableFloatStateOf(1080f) }
    var altezza by remember { mutableFloatStateOf(1600f) }
    // Audit del 15 dicembre 2026 (APP-9): il primo adattamento usava misure finte (1080 × 1600) e le
    // carte disposte per il verticale anche in orizzontale; ora si adatta solo con le misure vere
    var misurato by remember { mutableStateOf(false) }
    var evidenzia by remember { mutableStateOf<Int?>(null) }
    val densita = LocalDensity.current.density
    val pennelli = remember { Pennelli() }

    val giocatori = posizioni?.arr("giocatori")?.oggetti().orEmpty()
    val mostriV = posizioni?.arr("mostri")?.oggetti().orEmpty()
    val pngV = posizioni?.arr("npc")?.oggetti().orEmpty()
    val perStanza = giocatori.groupBy { it.optInt("stanza_id") }
    val giocatoriPerArea = giocatori.groupingBy { mondo.stanza[it.optInt("stanza_id")]?.area ?: "?" }.eachCount()

    // posizioni delle carte nella vista d'insieme (come mappa.js: colonne per continente)
    val verticale = altezza > larghezza * 1.1f
    val carte = remember(mondo, verticale) { disponiCarte(mondo, verticale) }

    fun limiti(): Rect = if (vista == "insieme") carte.second
        else mondo.perArea[vista]?.let { a -> Rect(-40f, -40f, a.larghezza * CW + 40f, a.altezza * CH + 40f) } ?: Rect(0f, 0f, 1000f, 1000f)
    fun adatta() {
        val b = limiti()
        // margini: in alto il cartiglio, in basso la legenda (ma su una tela bassa, in orizzontale,
        // non più di metà dell'altezza: prima la carta d'insieme diventava un puntino)
        // in orizzontale cartiglio e legenda stanno a sinistra: la carta può usare quasi tutta l'altezza
        val utile = if (larghezza > altezza * 1.3f) altezza * 0.92f else max(altezza - 130 * densita, altezza * 0.55f)
        scala = min(larghezza / b.width, utile / b.height).coerceIn(0.03f, 4f * densita)
        cx = b.center.x; cy = b.center.y - 10 * densita / scala
    }
    fun centra(s: StanzaM) {
        vista = s.area; piano = s.z
        cx = s.cx; cy = s.cy
        scala = max(scala, 0.72f * densita).coerceAtMost(3f * densita)     // abbastanza vicino da leggere i nomi
        evidenzia = s.id
    }
    // richieste da altre pagine: «vedi sulla mappa»
    LaunchedEffect(r.richiestaMappa, posizioni != null) {
        val q = r.richiestaMappa ?: return@LaunchedEffect
        val sid = q.stanzaId ?: q.personaggioId?.let { pid -> giocatori.firstOrNull { it.optInt("personaggio_id") == pid }?.optInt("stanza_id") }
        if (sid == null && q.personaggioId != null && posizioni == null) return@LaunchedEffect   // aspetta le posizioni
        r.richiestaMappa = null
        mondo.stanza[sid]?.let { centra(it) }
    }
    LaunchedEffect(evidenzia) { if (evidenzia != null) { kotlinx.coroutines.delay(4000); evidenzia = null } }
    val area = mondo.perArea[vista]
    if (area != null && piano !in area.livelli) piano = if (0 in area.livelli) 0 else area.livelli.first()

    // il bagliore attorno a chi combatte. Audit del 15 dicembre 2026 (APP-15): l'animazione ridisegnava
    // tutta la tela a ogni fotogramma (52 in 10 secondi al Cairo, senza nessuno in combattimento);
    // ora esiste solo se nell'area e nel piano in vista qualcuno combatte.
    val lotta = area != null && giocatori.any { g -> g.optBoolean("in_combattimento") && mondo.stanza[g.optInt("stanza_id")]?.let { it.area == area.id && it.z == piano } == true }
    val pulsa: State<Float> = if (lotta)
        rememberInfiniteTransition(label = "lotta").animateFloat(0f, 1f, infiniteRepeatable(tween(1100), RepeatMode.Reverse), label = "lotta")
    else remember { mutableFloatStateOf(0f) }

    val tocchi = remember { ArrayList<Pair<Rect, Tocco>>() }
    val ora by rememberUpdatedState(Triple(mondo, area, giocatori))
    // APP-15: i gesti (pointerInput(Unit)) tenevano adatta() e centra() della prima composizione,
    // con il mondo e le carte di allora (dopo COSTRUISCIMONDO, il mondo vecchio)
    val adattaOra by rememberUpdatedState<() -> Unit>({ adatta() })
    val centraOra by rememberUpdatedState<(StanzaM) -> Unit>({ centra(it) })
    LaunchedEffect(misurato, verticale, cx.isNaN()) { if (misurato && cx.isNaN()) adatta() }

    // APP-9: in orizzontale aree, piani e strati stanno su una riga sola, e la carta ha più altezza
    val orizzontale = orizzontale()
    val scorriAree = rememberScrollState()
    Column(Modifier.fillMaxSize()) {
      RigaOColonna(orizzontale, scorriAree) {
        // --- aree
        Row(Modifier.then(if (orizzontale) Modifier else Modifier.horizontalScroll(scorriAree)).padding(horizontal = 8.dp, vertical = 4.dp), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            FilterChip(selected = vista == "insieme", onClick = { vista = "insieme"; adatta() }, label = { Text("Insieme" + (giocatori.size.takeIf { it > 0 }?.let { " · $it" } ?: "")) })
            mondo.continenti.flatMap { c -> c.aree.mapNotNull { mondo.perArea[it] } }.forEach { a ->
                val n = giocatoriPerArea[a.id] ?: 0
                FilterChip(selected = vista == a.id, onClick = { vista = a.id; evidenzia = null; adatta() },
                    leadingIcon = { Spia(coloreContinente(a.continente), 8) },
                    label = { Text(a.nome + if (n > 0) " · $n" else "") })
            }
        }
        // --- piani e strati
        val scorriPiani = rememberScrollState()
        Row(Modifier.then(if (orizzontale) Modifier else Modifier.horizontalScroll(scorriPiani)).padding(horizontal = 8.dp), horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
            if (area != null && area.livelli.size > 1) area.livelli.sortedDescending().forEach { z ->
                val n = giocatori.count { g -> mondo.stanza[g.optInt("stanza_id")]?.let { it.area == area.id && it.z == z } == true }
                FilterChip(selected = piano == z, onClick = { piano = z }, label = { Text(nomePiano(z) + if (n > 0) " · $n" else "") })
            }
            FilterChip(selected = mostri, onClick = { mostri = !mostri }, label = { Text("Mostri") }, leadingIcon = { Spia(CM.mostro, 8) })
            FilterChip(selected = png, onClick = { png = !png }, label = { Text("PNG") }, leadingIcon = { Spia(CM.png, 8) })
        }
      }
        Box(Modifier.fillMaxSize().padding(horizontal = 8.dp).padding(bottom = 8.dp, top = 4.dp).clip(RoundedCornerShape(10.dp))
            .background(Brush.radialGradient(listOf(Color(0xFF2A2012), CM.fondo), radius = 1400f)).border(1.dp, Color(0xFF3D2F1D), RoundedCornerShape(10.dp))
            .onSizeChanged {
                val w = it.width.toFloat(); val h = it.height.toFloat()
                // girando il telefono la carta si riadatta alla tela nuova
                if (misurato && (w > h) != (larghezza > altezza)) cx = Float.NaN
                larghezza = w; altezza = h; misurato = true
            }) {
            if (cx.isNaN() || !misurato) return@Box
            // Audit del 15 dicembre 2026 (APP-20): la tela era invisibile a TalkBack; ora dice dove si è e
            // chi c'è in vista (per il resto restano gli elenchi: Mondo → Stanze, Giocatori)
            val descrizione = if (area == null) T("Carta d'insieme delle aree. ", "Overview map of the areas. ") + giocatori.size + T(" giocatori connessi.", " players online.")
                else area.nome + " · " + nomePiano(piano) + ". " + giocatori.filter { g -> mondo.stanza[g.optInt("stanza_id")]?.let { it.area == area.id && it.z == piano } == true }
                    .joinToString("; ") { g -> g.str("nome") + ", " + (mondo.stanza[g.optInt("stanza_id")]?.nome ?: "") }.ifBlank { T("Nessun giocatore in vista.", "No players in view.") }
            Canvas(
                Modifier.fillMaxSize()
                    .semantics { contentDescription = descrizione }
                    .pointerInput(Unit) {
                        detectTransformGestures { centroide, pan, zoom, _ ->
                            val ns = (scala * zoom).coerceIn(0.03f, 4f * densita)
                            val wx = (centroide.x - size.width / 2) / scala + cx
                            val wy = (centroide.y - size.height / 2) / scala + cy
                            scala = ns
                            cx = wx - (centroide.x - size.width / 2) / ns - pan.x / ns
                            cy = wy - (centroide.y - size.height / 2) / ns - pan.y / ns
                        }
                    }
                    .pointerInput(Unit) {
                        detectTapGestures(
                            onDoubleTap = { o ->
                                val ns = (scala * 2f).coerceAtMost(4f * densita)
                                val wx = (o.x - size.width / 2) / scala + cx; val wy = (o.y - size.height / 2) / scala + cy
                                scala = ns; cx = wx - (o.x - size.width / 2) / ns; cy = wy - (o.y - size.height / 2) / ns
                            },
                            onTap = { o ->
                                val t = tocchi.lastOrNull { it.first.inflate(6 * densita).contains(o) }?.second ?: return@detectTapGestures
                                when (t) {
                                    is Tocco.Giocatore -> r.apriPersonaggio(t.id, t.nome)
                                    is Tocco.Stanza -> r.apriStanza(t.id, ora.first.stanza[t.id]?.nome.orEmpty())
                                    is Tocco.Piano -> piano = t.z
                                    is Tocco.Area -> {
                                        val s = t.stanza?.let { ora.first.stanza[it] }
                                        if (s != null) centraOra(s) else { vista = t.id; evidenzia = null; adattaOra() }
                                    }
                                }
                            })
                    }
            ) {
                tocchi.clear()
                val x0 = cx - size.width / 2 / scala; val y0 = cy - size.height / 2 / scala
                fun sx(x: Float) = (x - x0) * scala
                fun sy(y: Float) = (y - y0) * scala
                if (area == null) disegnaInsieme(mondo, carte.first, verticale, giocatori, pennelli, ::sx, ::sy, scala, densita, tocchi)
                else disegnaArea(area, piano, mondo, perStanza, if (mostri) mostriV else emptyList(), if (png) pngV else emptyList(), pennelli,
                    ::sx, ::sy, scala, densita, evidenzia, pulsa.value, tocchi)
                // vignettatura ai bordi, come la tela della pagina web
                drawRect(Brush.radialGradient(listOf(Color.Transparent, Color(0x99000000)), center = center, radius = max(size.width, size.height) * 0.75f))
            }
            // --- comandi: zoom e «tutto in vista»
            Column(Modifier.align(Alignment.BottomEnd).padding(8.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                SmallFloatingActionButton(onClick = { scala = (scala * 1.6f).coerceAtMost(4f * densita) }, containerColor = Colori.inchiostro3, contentColor = Colori.ottoneChiaro) { Text("+", fontSize = 20.sp) }
                SmallFloatingActionButton(onClick = { scala = (scala / 1.6f).coerceAtLeast(0.03f) }, containerColor = Colori.inchiostro3, contentColor = Colori.ottoneChiaro) { Text("−", fontSize = 20.sp) }
                SmallFloatingActionButton(onClick = { adatta() }, containerColor = Colori.inchiostro3, contentColor = Colori.ottoneChiaro) { Text("▣", fontSize = 16.sp) }
            }
            // --- cartiglio
            Column(Modifier.align(Alignment.TopStart).padding(10.dp).clip(RoundedCornerShape(6.dp)).background(Color(0xDB120D08))
                .border(1.dp, CM.ottoneScuro, RoundedCornerShape(6.dp)).padding(horizontal = 12.dp, vertical = 6.dp)) {
                Text(area?.nome ?: "Le terre conosciute", color = CM.ottoneChiaro, fontFamily = FontFamily.Serif, fontWeight = FontWeight.SemiBold, fontSize = 17.sp)
                Text(if (area == null) "Tocca un'area per aprirne la carta" else area.nomeEn + (if (area.livelli.size > 1) " · ${nomePiano(piano).lowercase()}" else "") + " · ${area.stanze.size} luoghi",
                    color = Color(0xFFB9A98A), fontFamily = FontFamily.Serif, fontStyle = FontStyle.Italic, fontSize = 12.sp)
            }
            // --- legenda in basso
            Column(Modifier.align(Alignment.BottomStart).padding(8.dp).clip(RoundedCornerShape(6.dp)).background(Color(0xB0000000)).padding(horizontal = 8.dp, vertical = 4.dp)) {
                val t = posizioni?.numOrNull("ora")
                Text(when {
                    errorePos != null && posizioni == null -> "Posizioni non disponibili: ${errorePos}"
                    t != null -> "Dal vivo alle ${ora(t)} · ${giocatori.size} ${if (giocatori.size == 1) "giocatore" else "giocatori"}"
                    else -> "Carico le posizioni…"
                }, color = Color.White, fontSize = 11.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
                    Spia(Colori.italiano, 8); Text("IT", color = Colori.carta2, fontSize = 10.sp); Spia(Colori.inglese, 8); Text("EN", color = Colori.carta2, fontSize = 10.sp)
                    Text(if (area == null) "· tocca un'area" else "· tocca una stanza o un giocatore", color = Colori.carta3, fontSize = 10.sp)
                }
                mondo.avviso?.let { Text(it, color = Colori.ambra, fontSize = 10.sp) }
            }
        }
    }
}

/** In orizzontale una riga che scorre (APP-9), in verticale una colonna. */
@Composable
private fun RigaOColonna(riga: Boolean, scorri: androidx.compose.foundation.ScrollState, contenuto: @Composable () -> Unit) {
    if (riga) Row(Modifier.horizontalScroll(scorri), verticalAlignment = Alignment.CenterVertically) { contenuto() } else Column { contenuto() }
}

fun nomePiano(z: Int) = when { z == 0 -> "Piano terra"; z > 0 -> "Su $z"; else -> "Sotto ${-z}" }

// ------------------------------------------------------------------------------------------ vista d'insieme
private const val CARTA_W = 280f
private const val CARTA_H = 214f

/**
 * Le carte delle aree, raggruppate per continente: in colonne (come mappa.js) su uno schermo largo,
 * in righe su un telefono in verticale. Restituisce le carte, i riquadri dei continenti ("#id") e i
 * limiti di tutto.
 */
private fun disponiCarte(m: MondoM, verticale: Boolean): Pair<Map<String, Rect>, Rect> {
    val out = HashMap<String, Rect>()
    val gruppi = m.continenti.map { c -> c to c.aree.filter { it in m.perArea } }.filter { it.second.isNotEmpty() }
    if (verticale) {
        val passoX = CARTA_W + 50; val passoY = CARTA_H + 160
        val larghezze = gruppi.map { it.second.size * passoX - 50 }
        val maxX = larghezze.maxOrNull() ?: 0f
        gruppi.forEachIndexed { ri, (c, aree) ->
            val y = ri * passoY; val x0 = (maxX - larghezze[ri]) / 2
            aree.forEachIndexed { i, id -> out[id] = Rect(x0 + i * passoX, y, x0 + i * passoX + CARTA_W, y + CARTA_H) }
            out["#" + c.id] = Rect(x0 - 30, y - 74, x0 + larghezze[ri] + 30, y + CARTA_H + 26)
        }
        return out to Rect(-60f, -100f, maxX + 60f, gruppi.size * passoY - 110f)
    }
    val passoY = CARTA_H + 56; val passoX = CARTA_W + 230
    val altezze = gruppi.map { it.second.size * passoY - 56 }
    val maxY = altezze.maxOrNull() ?: 0f
    gruppi.forEachIndexed { ci, (c, aree) ->
        val x = ci * passoX
        val y0 = (maxY - altezze[ci]) / 2
        aree.forEachIndexed { i, id -> out[id] = Rect(x, y0 + i * passoY, x + CARTA_W, y0 + i * passoY + CARTA_H) }
        out["#" + c.id] = Rect(x - 34, y0 - 86, x + CARTA_W + 34, y0 + altezze[ci] + 34)
    }
    val larghezza = gruppi.size * passoX - (passoX - CARTA_W)
    return out to Rect(-80f, -110f, larghezza + 80f, maxY + 60f)
}

private fun DrawScope.disegnaInsieme(m: MondoM, carte: Map<String, Rect>, verticale: Boolean, giocatori: List<JSONObject>, pn: Pennelli,
                                     sx: (Float) -> Float, sy: (Float) -> Float, k: Float, d: Float, tocchi: MutableList<Pair<Rect, Tocco>>) {
    fun r(rt: Rect) = Rect(sx(rt.left), sy(rt.top), sx(rt.right), sy(rt.bottom))
    val tratteggio = PathEffect.dashPathEffect(floatArrayOf(3 * k, 6 * k))
    // continenti
    m.continenti.forEach { c ->
        val rt = carte["#" + c.id] ?: return@forEach
        val col = coloreContinente(c.id)
        drawRoundRect(col.copy(alpha = 0.05f), r(rt).topLeft, r(rt).size, CornerRadius(26 * k))
        drawRoundRect(col.copy(alpha = 0.45f), r(rt).topLeft, r(rt).size, CornerRadius(26 * k), style = Stroke(1.5f * d, pathEffect = tratteggio, cap = StrokeCap.Round))
        testo(pn.serifB, c.nome, sx(rt.center.x), sy(rt.top + 32), 21 * k, col)
        testo(pn.serifI, c.nomeEn, sx(rt.center.x), sy(rt.top + 52), 14 * k, Color(0xFF8A7B62))
    }
    // passaggi fra le aree: verderame fra continenti diversi, ottone dentro lo stesso
    val continenteDi = m.continenti.flatMap { c -> c.aree.map { it to c.id } }.toMap()
    m.panorama.forEach { (da, a, n) ->
        val A = carte[da] ?: return@forEach; val B = carte[a] ?: return@forEach
        val varco = continenteDi[da] != continenteDi[a]
        val p = Path(); val mx: Float; val my: Float
        if (verticale) {
            if (!varco) {          // stessa riga: un arco sotto le carte
                val (s, dd) = if (A.left < B.left) A to B else B to A
                val sp = 46 + (dd.left - s.left) / (CARTA_W + 50) * 22
                p.moveTo(sx(s.center.x), sy(s.bottom)); p.cubicTo(sx(s.center.x), sy(s.bottom + sp), sx(dd.center.x), sy(dd.bottom + sp), sx(dd.center.x), sy(dd.bottom))
                mx = (s.center.x + dd.center.x) / 2; my = s.bottom + sp * 0.75f
            } else {
                val (alto, basso) = if (A.top < B.top) A to B else B to A
                p.moveTo(sx(alto.center.x), sy(alto.bottom)); p.cubicTo(sx(alto.center.x), sy(alto.bottom + 90), sx(basso.center.x), sy(basso.top - 90), sx(basso.center.x), sy(basso.top))
                mx = (alto.center.x + basso.center.x) / 2; my = (alto.bottom + basso.top) / 2
            }
        } else if (abs(A.left - B.left) < 1f) {
            val (alto, basso) = if (A.top < B.top) A to B else B to A
            val x = alto.right; val y1 = alto.center.y; val y2 = basso.center.y
            val sp = 60 + (basso.top - alto.top) / (CARTA_H + 56) * 24
            p.moveTo(sx(x), sy(y1)); p.cubicTo(sx(x + sp), sy(y1), sx(x + sp), sy(y2), sx(x), sy(y2))
            mx = x + sp * 0.75f; my = (y1 + y2) / 2
        } else {
            val (s, dd) = if (A.left < B.left) A to B else B to A
            p.moveTo(sx(s.right), sy(s.center.y)); p.cubicTo(sx(s.right + 110), sy(s.center.y), sx(dd.left - 110), sy(dd.center.y), sx(dd.left), sy(dd.center.y))
            mx = (s.right + dd.left) / 2; my = (s.center.y + dd.center.y) / 2
        }
        drawPath(p, Color.Black.copy(alpha = 0.5f), style = Stroke(7 * k))
        drawPath(p, if (varco) CM.verderame else CM.ottone, style = Stroke(2.4f * k + 1f, pathEffect = PathEffect.dashPathEffect(floatArrayOf(7 * k, 5 * k))))
        drawCircle(Color(0xFF1F170E), 12 * k, Offset(sx(mx), sy(my)))
        drawCircle(if (varco) CM.verderame else CM.ottone, 12 * k, Offset(sx(mx), sy(my)), style = Stroke(1.6f * k))
        testo(pn.sans, "$n", sx(mx), sy(my + 4.5f), 12 * k, Color(0xFFEFE4CC))
    }
    // le carte
    val perArea = giocatori.groupBy { g -> m.stanza[g.optInt("stanza_id")]?.area }
    m.aree.forEach { a ->
        val rt = carte[a.id] ?: return@forEach
        val sr = r(rt)
        drawRoundRect(Color.Black.copy(alpha = 0.45f), Offset(sr.left + 4 * k, sr.top + 6 * k), sr.size, CornerRadius(10 * k))
        drawRoundRect(CM.carta, sr.topLeft, sr.size, CornerRadius(10 * k))
        drawRoundRect(CM.seppia, sr.topLeft, sr.size, CornerRadius(10 * k), style = Stroke(1.5f * k))
        drawRoundRect(CM.seppia.copy(alpha = 0.55f), Offset(sr.left + 7 * k, sr.top + 7 * k), Size(sr.width - 14 * k, sr.height - 14 * k), CornerRadius(6 * k), style = Stroke(0.8f * k))
        testo(pn.serifB, a.nome, sr.left + 16 * k, sy(rt.top + 32), 20 * k, CM.inchiostro, allinea = Paint.Align.LEFT)
        if (a.nomeEn.isNotBlank() && a.nomeEn != a.nome) testo(pn.serifI, a.nomeEn, sr.left + 16 * k, sy(rt.top + 50), 13 * k, CM.seppia, allinea = Paint.Align.LEFT)
        // miniatura
        val mx = rt.left + 16; val my = rt.top + 62; val mw = CARTA_W - 32; val mh = CARTA_H - 62 - 34
        val sc = min(min(mw / (a.larghezza * CW), mh / (a.altezza * CH)), 0.16f)
        val ox = mx + (mw - a.larghezza * CW * sc) / 2; val oy = my + (mh - a.altezza * CH * sc) / 2
        val z0 = if (0 in a.livelli) 0 else a.livelli.first()
        a.coll.forEach { c ->
            val s1 = a.perId[c.da] ?: return@forEach; val s2 = a.perId[c.a] ?: return@forEach
            if (s1.z != z0 || s2.z != z0 || c.tipo == "verticale") return@forEach
            drawLine(if (c.tipo == "direzione") Color(0xFF7C6037) else Color(0xFFA78D62), Offset(sx(ox + s1.cx * sc), sy(oy + s1.cy * sc)), Offset(sx(ox + s2.cx * sc), sy(oy + s2.cy * sc)),
                (if (c.tipo == "direzione") 1.6f else 0.8f) * k)
        }
        a.stanze.filter { it.z == z0 }.forEach { s ->
            val w = s.w * sc; val h = s.h * sc
            drawRect(when (s.tipo) { "via" -> Color(0xFF5A4426); "edificio" -> Color(0xFFFFF8E6); else -> Color(0xFFB89F72) },
                Offset(sx(ox + s.cx * sc - w / 2), sy(oy + s.cy * sc - h / 2)), Size(w * k, h * k))
        }
        val qui = perArea[a.id].orEmpty()
        qui.forEach { g ->
            val s = a.perId[g.optInt("stanza_id")] ?: return@forEach
            val c = Offset(sx(ox + s.cx * sc), sy(oy + s.cy * sc))
            drawCircle(if (g.str("lingua") == "en") Color(0xFF2F74C0) else Color(0xFFD58B16), 5.5f * k, c)
            drawCircle(Color(0xFF1A1208), 5.5f * k, c, style = Stroke(1.4f * k))
        }
        testo(pn.serif, "${a.stanze.size} ${if (a.stanze.size == 1) "luogo" else "luoghi"}", sr.left + 16 * k, sy(rt.bottom - 14), 12.5f * k, CM.seppia, allinea = Paint.Align.LEFT)
        if (qui.isNotEmpty()) testo(pn.sans, "${qui.size} ${if (qui.size == 1) "giocatore" else "giocatori"}", sr.right - 16 * k, sy(rt.bottom - 14), 12.5f * k, Color(0xFF8A4F00), allinea = Paint.Align.RIGHT)
        tocchi.add(sr to Tocco.Area(a.id))
    }
}

// ------------------------------------------------------------------------------------------ vista di un'area
private fun DrawScope.disegnaArea(a: AreaM, z: Int, m: MondoM, perStanza: Map<Int, List<JSONObject>>, mostri: List<JSONObject>, png: List<JSONObject>,
                                  pn: Pennelli, sx: (Float) -> Float, sy: (Float) -> Float, k: Float, d: Float, evidenzia: Int?, pulsa: Float,
                                  tocchi: MutableList<Pair<Rect, Tocco>>) {
    val larg = a.larghezza * CW; val alt = a.altezza * CH
    // il foglio, con il reticolo delle celle e la cornice
    drawRect(CM.foglio, Offset(sx(-30f), sy(-30f)), Size((larg + 60) * k, (alt + 60) * k))
    if (CW * k > 22 * d) {
        for (i in 0..a.larghezza) drawLine(CM.reticolo, Offset(sx(i * CW), sy(0f)), Offset(sx(i * CW), sy(alt)), 1f)
        for (j in 0..a.altezza) drawLine(CM.reticolo, Offset(sx(0f), sy(j * CH)), Offset(sx(larg), sy(j * CH)), 1f)
    }
    drawRect(CM.ottoneScuro, Offset(sx(-30f), sy(-30f)), Size((larg + 60) * k, (alt + 60) * k), style = Stroke(1.2f * d))
    drawRect(CM.ottone.copy(alpha = 0.75f), Offset(sx(-38f), sy(-38f)), Size((larg + 76) * k, (alt + 76) * k), style = Stroke(2.5f * d))
    if (CW * k > 40 * d) {
        for (i in 0 until a.larghezza) testo(pn.serifB, colonna(i), sx((i + 0.5f) * CW), sy(-12f), 13 * k, CM.ottoneScuro)
        for (j in 0 until a.altezza) testo(pn.serifB, "${j + 1}", sx(-14f), sy((j + 0.5f) * CH + 5), 13 * k, CM.ottoneScuro)
    }

    val qui = a.alPiano(z)
    val visibile = Rect(-200f, -200f, size.width + 200f, size.height + 200f)
    // collegamenti: prima gli ingressi (uscite con nome), poi le strade
    a.collOrdinati.forEach { c ->
        val s1 = a.perId[c.da] ?: return@forEach; val s2 = a.perId[c.a] ?: return@forEach
        if (s1.z != z || s2.z != z) return@forEach
        val p1 = Offset(sx(s1.cx), sy(s1.cy)); val p2 = Offset(sx(s2.cx), sy(s2.cy))
        if (!visibile.contains(p1) && !visibile.contains(p2)) return@forEach
        val path = Path().apply {
            moveTo(p1.x, p1.y)
            if (c.contraddetto) {
                val lx = p2.x - p1.x; val ly = p2.y - p1.y; val l = hypot(lx, ly).coerceAtLeast(1f); val curva = min(140 * k, l * 0.35f)
                quadraticTo((p1.x + p2.x) / 2 - ly / l * curva, (p1.y + p2.y) / 2 + lx / l * curva, p2.x, p2.y)
            } else lineTo(p2.x, p2.y)
        }
        val strada = c.tipo == "direzione" && s1.tipo == "via" && s2.tipo == "via"
        when {
            strada -> {
                drawPath(path, Color(0xE60D0905), style = Stroke((if (c.contraddetto) 8f else 12f) * k, cap = StrokeCap.Round))
                drawPath(path, if (c.chiuso) CM.ruggine else CM.strada, style = Stroke(7f * k, cap = StrokeCap.Round))
            }
            c.tipo == "direzione" -> drawPath(path, if (c.chiuso) CM.ruggine else CM.ottone, style = Stroke(3.2f * k, cap = StrokeCap.Round,
                pathEffect = if (c.contraddetto) PathEffect.dashPathEffect(floatArrayOf(9 * k, 6 * k)) else null))
            else -> drawPath(path, (if (c.chiuso) CM.ruggine else CM.carta3).copy(alpha = 0.7f), style = Stroke(1.6f * k + 0.6f, cap = StrokeCap.Round,
                pathEffect = PathEffect.dashPathEffect(floatArrayOf(5 * k, 4 * k))))
        }
        if (c.chiuso) {
            val mx = (p1.x + p2.x) / 2; val my = (p1.y + p2.y) / 2
            drawRect(CM.ruggine, Offset(mx - 4 * k, my - 4 * k), Size(8 * k, 8 * k))
        }
    }

    // uscite verso altre aree: una targa nella direzione dell'uscita (o verso l'esterno dell'area)
    val prese = HashMap<Int, Int>()
    a.esterne.forEach { u ->
        val s = a.perId[u.da] ?: return@forEach
        if (s.z != z) return@forEach
        val altra = m.perArea[u.areaA]
        var dx = u.dx.toFloat(); var dy = u.dy.toFloat()
        if (dx == 0f && dy == 0f) { dx = if (s.cx < larg / 2) -1f else 1f; dy = if (s.cy < alt / 2) -0.6f else 0.6f }
        val n = prese.merge(s.id, 1, Int::plus)!! - 1
        val l = hypot(dx, dy); dx /= l; dy /= l
        val fine = Offset(sx(s.cx + dx * CW * 0.62f), sy(s.cy + dy * CH * 0.95f + n * 26))
        val inizio = Offset(sx(s.cx), sy(s.cy))
        val col = coloreContinente(altra?.continente ?: "veglia")
        drawLine(col, inizio, fine, 2.4f * k, pathEffect = PathEffect.dashPathEffect(floatArrayOf(4 * k, 3 * k)))
        val etichetta = "→ " + (altra?.nome ?: u.areaA)
        val px = 12.5f * k
        if (px >= 6.5f * d) {
            pn.serifB.textSize = px
            val tw = pn.serifB.measureText(etichetta) + 14 * k
            val rt = Rect(fine.x - tw / 2, fine.y - 11 * k, fine.x + tw / 2, fine.y + 11 * k)
            drawRoundRect(when (altra?.continente) { "sogno" -> Color(0xFF1D1828); "oltre" -> Color(0xFF12221F); else -> Color(0xFF2A1F11) }, rt.topLeft, rt.size, CornerRadius(5 * k))
            drawRoundRect(col, rt.topLeft, rt.size, CornerRadius(5 * k), style = Stroke(1.3f * k))
            testo(pn.serifB, etichetta, fine.x, fine.y + 4.5f * k, px, when (altra?.continente) { "sogno" -> Color(0xFFDDD2F5); "oltre" -> Color(0xFFBFE6DD); else -> CM.ottoneChiaro })
            tocchi.add(rt to Tocco.Area(u.areaA, u.a))
        } else {
            drawCircle(col, 4 * d, fine)
            tocchi.add(Rect(fine, 8 * d) to Tocco.Area(u.areaA, u.a))
        }
    }

    // stanze
    val etichette = 11.5f * k >= 4.6f * d
    qui.forEach { s ->
        val c = Offset(sx(s.cx), sy(s.cy))
        if (!visibile.contains(c)) return@forEach
        val w = s.w * k; val h = s.h * k
        val tl = Offset(c.x - w / 2, c.y - h / 2)
        val raggio = CornerRadius(if (s.tipo == "via") 17 * k else 4 * k)
        drawRoundRect(Color.Black.copy(alpha = 0.45f), tl + Offset(3 * k, 4 * k), Size(w, h), raggio)
        val (fondo, bordo) = when (s.tipo) { "via" -> CM.via to CM.ottone; "edificio" -> CM.carta to CM.seppia; else -> CM.carta2 to CM.seppia }
        drawRoundRect(fondo, tl, Size(w, h), raggio)
        drawRoundRect(if (s.partenza) CM.verderame else bordo, tl, Size(w, h), raggio,
            style = Stroke((if (s.partenza) 2.2f else 1.4f) * k + 0.5f, pathEffect = if (s.tipo == "stanza") PathEffect.dashPathEffect(floatArrayOf(4 * k, 2.5f * k)) else null))
        if (s.tipo == "edificio") drawLine(CM.seppia.copy(alpha = 0.55f), tl + Offset(4 * k, 5 * k), tl + Offset(w - 4 * k, 5 * k), 2.2f * k)
        if (s.id == evidenzia) {
            drawRoundRect(Color(0xFFFFF1C9), tl - Offset(4 * k, 4 * k), Size(w + 8 * k, h + 8 * k), raggio, style = Stroke(3.4f * k + 1f))
        }
        if (etichette) {
            val px = (if (s.tipo == "via") 11.5f else if (s.tipo == "edificio") 11f else 10.5f) * k
            val righe = s.righe
            val passo = px * 1.12f
            val y0 = c.y - (righe.size - 1) * passo / 2 + px * 0.35f
            righe.forEachIndexed { i, t ->
                when (s.tipo) {
                    "via" -> testo(pn.serifB, t, c.x, y0 + i * passo, px, CM.ottoneChiaro, Color(0xFF1D150C), tratto = pn.bordo)
                    "edificio" -> testo(pn.serif, t, c.x, y0 + i * passo, px, CM.inchiostro)
                    else -> testo(pn.serifI, t, c.x, y0 + i * passo, px, Color(0xFF3A2A17))
                }
            }
        }
        if (s.partenza && etichette) drawStella(Offset(tl.x + w - 2 * k, tl.y + 2 * k), 6 * k)
        // scale verso altri piani
        a.scale[s.id]?.let { versi -> versi.forEachIndexed { i, verso ->
            val pc = Offset(tl.x - 4 * k, tl.y + h / 2 + (i * 18 - (versi.size - 1) * 9) * k)
            val rr = max(9f * k, 7f * d)
            drawCircle(Color(0xFF1F170E), rr, pc); drawCircle(CM.verderame, rr, pc, style = Stroke(1.6f * d))
            testo(pn.sans, if (verso > z) "↑" else "↓", pc.x, pc.y + rr * 0.42f, rr * 1.25f, CM.verderame)
            tocchi.add(Rect(pc, rr * 1.6f) to Tocco.Piano(verso))
        } }
        tocchi.add(Rect(tl, Size(w, h)) to Tocco.Stanza(s.id))
    }

    // mostri e PNG: contatori sugli angoli delle stanze
    val rb = max(8f * k, 7.5f * d)
    if (mostri.isNotEmpty()) mostri.groupBy { it.optInt("stanza_id") }.forEach { (sid, lista) ->
        val s = a.perId[sid]?.takeIf { it.z == z } ?: return@forEach
        val pc = Offset(sx(s.cx) + s.w * k / 2, sy(s.cy) - s.h * k / 2)
        val aggressivi = lista.any { it.optBoolean("aggressivo") }
        val t = Path().apply { moveTo(pc.x, pc.y - rb * 1.15f); lineTo(pc.x + rb * 1.1f, pc.y + rb * 0.85f); lineTo(pc.x - rb * 1.1f, pc.y + rb * 0.85f); close() }
        drawPath(t, if (aggressivi) Color(0xFFF0473F) else CM.mostro)
        drawPath(t, if (aggressivi) Color(0xFFFFD2CC) else Color(0xFF2A0D0B), style = Stroke(1.5f * d / 2.6f + 0.8f))
        testo(pn.sans, "${lista.size}", pc.x, pc.y + rb * 0.55f, rb * 1.05f, Color.White)
    }
    if (png.isNotEmpty()) png.groupBy { it.optInt("stanza_id") }.forEach { (sid, lista) ->
        val s = a.perId[sid]?.takeIf { it.z == z } ?: return@forEach
        val pc = Offset(sx(s.cx) - s.w * k / 2, sy(s.cy) - s.h * k / 2)
        drawCircle(CM.png, rb, pc); drawCircle(Color(0xFF2A1D0B), rb, pc, style = Stroke(1.2f))
        testo(pn.sans, "${lista.size}", pc.x, pc.y + rb * 0.4f, rb * 1.05f, Color(0xFF1A1208))
    }

    // giocatori: gettoni del colore della lingua, con l'anello della salute e il nome
    perStanza.forEach { (sid, lista) ->
        val s = a.perId[sid]?.takeIf { it.z == z } ?: return@forEach
        val r = 12.5f * d
        lista.sortedBy { it.str("nome") }.forEachIndexed { i, g ->
            val off = (i - (lista.size - 1) / 2f) * (r * 2.6f)
            val c = Offset(sx(s.cx) + off, sy(s.cy) - s.h * k / 2 - r * 0.55f)
            val inglese = g.str("lingua") == "en"
            val hp = g.numOrNull("hp"); val hpMax = g.numOrNull("hp_max")
            val f = if (hp != null && hpMax != null && hpMax > 0) (hp / hpMax).coerceIn(0.0, 1.0) else null
            if (g.optBoolean("in_combattimento")) {
                drawCircle(Color(0x2EDC463C), r * 1.75f, c)
                drawCircle(Color(0xFFFF5A4A).copy(alpha = 1f - pulsa * 0.75f), r * 1.75f, c, style = Stroke(2.4f + pulsa * 3.6f))
            }
            drawCircle(Color.Black.copy(alpha = 0.7f), r + 3.5f * d / 2.6f, c, style = Stroke(4.5f))
            if (f != null) drawArc(coloreSalute(f), -90f, (360 * f).toFloat(), false, c - Offset(r + 2.5f, r + 2.5f), Size((r + 2.5f) * 2, (r + 2.5f) * 2),
                style = Stroke(3.2f * d / 2.6f + 1.5f, cap = StrokeCap.Round))
            drawCircle(if (inglese) Colori.inglese else Colori.italiano, r, c)
            drawCircle(Color(0xFF120D08), r, c, style = Stroke(1.6f))
            val inattivo = (g.numOrNull("inattivo_s") ?: 0.0) > 600
            testo(pn.sans, g.str("nome").take(1).uppercase(), c.x, c.y + r * 0.4f, r * 1.05f, Color(0xFF120D08).copy(alpha = if (inattivo) 0.55f else 1f))
            // la targa col nome
            val nome = g.str("nome")
            pn.sans.textSize = 11.5f * d
            val tw = pn.sans.measureText(nome) + 12 * d
            val tr = Rect(c.x - tw / 2, c.y - r - 22 * d, c.x + tw / 2, c.y - r - 5 * d)
            drawRoundRect(Color(0xEB120D08), tr.topLeft, tr.size, CornerRadius(4 * d))
            drawRoundRect(if (inglese) Colori.inglese else Colori.italiano, tr.topLeft, tr.size, CornerRadius(4 * d), style = Stroke(1.4f))
            testo(pn.sans, nome, c.x, tr.bottom - 4.6f * d, 11.5f * d, Color(0xFFEFE4CC))
            tocchi.add(Rect(c, r * 1.4f) to Tocco.Giocatore(g.optInt("personaggio_id"), nome))
            tocchi.add(tr to Tocco.Giocatore(g.optInt("personaggio_id"), nome))
        }
    }
}

private fun DrawScope.drawStella(c: Offset, r: Float) {
    val p = Path()
    for (i in 0 until 10) {
        val a = -PI / 2 + i * PI / 5; val rr = if (i % 2 == 0) r else r * 0.45f
        val x = c.x + (rr * cos(a)).toFloat(); val y = c.y + (rr * sin(a)).toFloat()
        if (i == 0) p.moveTo(x, y) else p.lineTo(x, y)
    }
    p.close()
    drawPath(p, Color(0xFF6FB3A6)); drawPath(p, Color(0xFF0F1A18), style = Stroke(1.2f))
}

/** 0 → A, 25 → Z, 26 → AA: le colonne del reticolo, come mappa.js. */
private fun colonna(n0: Int): String {
    var n = n0 + 1; var t = ""
    while (n > 0) { val r = (n - 1) % 26; t = ('A' + r) + t; n = (n - 1) / 26 }
    return t
}

// ------------------------------------------------------------------------------------------ la scheda della stanza
@Composable
fun SchermataStanza(r: Regia, id: Int) {
    val p = r.pannello!!
    var giro by remember { mutableIntStateOf(0) }
    val (esito, ricarica) = rememberCarica(id, giro) { p.oggetto("/api/stanza/$id") }
    var inglese by rememberSaveable { mutableStateOf(false) }
    var scegli by remember { mutableStateOf(false) }
    var chi by remember { mutableStateOf<Pair<Int, String>?>(null) }
    OgniTanto(10_000, id) { if (esito is Esito.Ok) giro++ }
    Pagina {
        Caricato(esito, ricarica) { s ->
            val nome = pulisci(s.str("nome"))
            val areaNome = r.layout?.let { l -> l.arr("aree").oggetti().firstOrNull { a -> a.arr("stanze").oggetti().any { it.optInt("id") == id } }?.str("nome") }
            Scheda {
                Text(nome, fontFamily = Serif, fontSize = 24.sp, fontWeight = FontWeight.SemiBold, color = Colori.ottoneChiaro)
                s.str("nome_en").takeIf { it.isNotBlank() }?.let { Text(pulisci(it), fontFamily = Serif, fontStyle = FontStyle.Italic, color = Colori.carta2) }
                Text("#$id · ${areaNome ?: s.str("area").ifBlank { "senza area" }}" + (if (s.str("area").isNotBlank() && areaNome != null) " (${s.str("area")})" else "") +
                    if (s.optBoolean("buio")) " · buia" else "", color = Colori.carta3, fontSize = 13.sp)
                if (!s.isNull("desc_en") && s.str("desc_en").isNotBlank()) Scelte(listOf("it", "en"), if (inglese) "en" else "it", { if (it == "it") "Italiano" else "English" }) { inglese = it == "en" }
                Text(pulisci(if (inglese) s.str("desc_en") else s.str("desc")).ifBlank { "(senza descrizione)" }, fontFamily = Serif, fontSize = 16.sp, lineHeight = 23.sp, color = Colori.carta)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = { scegli = true }, enabled = r.apiOk) { Text("Teletrasporta qui…") }
                    OutlinedButton(onClick = { r.mostraSullaMappa(stanzaId = id) }) { Text("Sulla mappa") }
                }
            }
            Scheda("Uscite") {
                val uu = s.arr("uscite").oggetti()
                if (uu.isEmpty()) Vuoto("Nessuna.")
                FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    uu.forEach { u ->
                        AssistChip(onClick = { u.intOrNull("verso")?.let { v -> r.apriStanza(v) } },
                            label = { Text(pulisci(u.str("nome")) + (u.str("nome_en").takeIf { it.isNotBlank() && it != u.str("nome") }?.let { " / ${pulisci(it)}" } ?: "") +
                                (if (u.optBoolean("chiusa")) " (chiusa)" else "") + " → ${r.nomeStanza(u.optInt("verso")).ifBlank { "#" + u.optInt("verso") }}") })
                    }
                }
            }
            Scheda("Contenuto") {
                val cc = s.arr("contenuto").oggetti()
                if (cc.isEmpty()) Vuoto("Vuota.")
                listOf("giocatore" to "Giocatori", "mostro" to "Mostri", "npc" to "PNG", "oggetto" to "Oggetti").forEach { (tipo, titolo) ->
                    val voci = cc.filter { it.str("tipo") == tipo }
                    if (voci.isEmpty()) return@forEach
                    Text(titolo, color = Colori.carta3, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                    voci.forEach { x ->
                        VoceElenco(pulisci(x.str("nome")),
                            listOfNotNull(x.intOrNull("livello")?.let { "liv. $it" }, x.numOrNull("hp")?.let { "salute ${num(it)}/${num(x.numOrNull("hp_max"))}" }, "#${x.optInt("id")}").joinToString(" · "),
                            sinistra = { Spia(when (tipo) { "giocatore" -> Colori.italiano; "mostro" -> CM.mostro; "npc" -> CM.png; else -> Colori.carta3 }, 9) },
                            righe = 1,
                            onClick = if (tipo == "giocatore") ({ r.apriPersonaggio(x.optInt("id"), x.str("nome")) }) else null)
                    }
                }
            }
            if (scegli) ScegliPersonaggio(r, "Chi teletrasportare qui?", { chi = it.id to it.nome; scegli = false }, { scegli = false })
            chi?.let { (pid, pnome) ->
                Conferma("Teletrasporto", "Mandare $pnome in «$nome» (#$id)?", "Teletrasporta",
                    onSi = { chi = null; r.azione(JSONObject().put("tipo", "teletrasporta").put("personaggio_id", pid).put("stanza_id", id), dopo = { giro++ }) },
                    onNo = { chi = null })
            }
        }
    }
}
