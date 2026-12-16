@file:OptIn(ExperimentalLayoutApi::class)

package army.dns.timrouter.cthulhumud.regia

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import kotlinx.coroutines.delay
import java.text.NumberFormat
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.math.abs
import kotlin.math.roundToInt

// ------------------------------------------------------------------------------------------ lingua
/**
 * Audit del 15 dicembre 2026: i testi nuovi dell'app sono in italiano e in inglese, come T("it", "en")
 * del gioco. Si usa l'inglese se il telefono è in inglese; altrimenti l'italiano, la lingua di tutta
 * l'app. I testi della 1.0.0 e della 1.0.1 sono ancora solo in italiano.
 */
fun T(it: String, en: String): String = if (Locale.getDefault().language == "en") en else it

/** Vero nella modalità dimostrativa: le conferme lo dicono nel titolo (APP-10). */
val LocalDimostrazione = staticCompositionLocalOf { false }

// ------------------------------------------------------------------------------------------ tema
// I colori della pagina web (pannello.css): inchiostro, carta e ottone, anni Venti.
object Colori {
    val inchiostro = Color(0xFF13100C)
    val inchiostro2 = Color(0xFF1A1712)
    val inchiostro3 = Color(0xFF231E18)
    val inchiostro4 = Color(0xFF2D261E)
    val bordo = Color(0xFF3B3228)
    val bordoForte = Color(0xFF5A4B38)
    val carta = Color(0xFFECE2CB)
    val carta2 = Color(0xFFBCAE92)
    val carta3 = Color(0xFF8D8069)
    val ottone = Color(0xFFC9A24A)
    val ottoneChiaro = Color(0xFFE2C271)
    val ottoneScuro = Color(0xFF8A6A2A)
    val verderame = Color(0xFF4FAE9F)
    val ruggine = Color(0xFFD0654C)
    val ambra = Color(0xFFD99A36)
    val ok = Color(0xFF6FB38A)
    // serie dei grafici, nello stesso ordine della pagina web
    val s1 = Color(0xFFB58A2E); val s2 = Color(0xFF2FA69A); val s3 = Color(0xFFD0654C)
    val s4 = Color(0xFF8C76D0); val s5 = Color(0xFF6C9A35); val s6 = Color(0xFF4F8FDB)
    val serie = listOf(s1, s2, s3, s4, s5, s6)
    // lingue dei giocatori, come i segnalini della mappa web
    val italiano = Color(0xFFE8B04B)
    val inglese = Color(0xFF7FB2E5)
    fun lingua(l: String?) = if (l == "en") inglese else italiano
}

private val schema = darkColorScheme(
    primary = Colori.ottone, onPrimary = Color(0xFF1C1405),
    primaryContainer = Colori.ottoneScuro, onPrimaryContainer = Color(0xFFFFF1CF),
    secondary = Colori.verderame, onSecondary = Color(0xFF04201C),
    secondaryContainer = Color(0xFF24403B), onSecondaryContainer = Color(0xFFD6F3EE),
    tertiary = Colori.ottoneChiaro,
    background = Colori.inchiostro, onBackground = Colori.carta,
    surface = Colori.inchiostro2, onSurface = Colori.carta,
    surfaceVariant = Colori.inchiostro3, onSurfaceVariant = Colori.carta2,
    surfaceContainer = Colori.inchiostro2, surfaceContainerHigh = Colori.inchiostro3,
    surfaceContainerHighest = Colori.inchiostro4, surfaceContainerLow = Colori.inchiostro2, surfaceContainerLowest = Colori.inchiostro,
    outline = Colori.bordoForte, outlineVariant = Colori.bordo,
    error = Colori.ruggine, onError = Color.White,
)

/** I titoli in un carattere con le grazie, come la pagina web. */
val Serif = FontFamily.Serif

@Composable
fun TemaRegia(contenuto: @Composable () -> Unit) = MaterialTheme(colorScheme = schema, content = contenuto)

// ------------------------------------------------------------------------------------------ stato del gioco
data class InfoStato(val etichetta: String, val colore: Color, val chiave: String)

/** Stato del gioco come lo dice la pagina web: spento, acceso, acceso ma l'API tace, in corso. */
fun infoStato(s: org.json.JSONObject?): InfoStato {
    if (s == null) return InfoStato("…", Colori.carta3, "?")
    s.optJSONObject("in_corso")?.let { c -> return InfoStato((Regia.NOMI_AZIONE[c.str("azione")] ?: "Operazione") + " in corso", Colori.ambra, "attesa") }
    return when {
        !s.optBoolean("acceso") -> InfoStato(if (s.optBoolean("motore_spento")) "Spento (motore)" else "Spento", Colori.carta3, "spento")
        !s.optBoolean("api_ok") -> InfoStato("Acceso, ma l'API tace", Colori.ambra, "giu")
        else -> InfoStato("Acceso", Colori.ok, "acceso")
    }
}

// ------------------------------------------------------------------------------------------ formati
private val oraFmt = SimpleDateFormat("HH:mm:ss", Locale.ITALY)
private val dataOraFmt = SimpleDateFormat("d MMM HH:mm", Locale.ITALY)
private val dataFmt = SimpleDateFormat("d MMM yyyy", Locale.ITALY)
private val numeri = NumberFormat.getNumberInstance(Locale.ITALY)

fun ora(ts: Double?) = if (ts == null) "—" else oraFmt.format(Date((ts * 1000).toLong()))
fun dataOra(ts: Double?) = if (ts == null) "—" else dataOraFmt.format(Date((ts * 1000).toLong()))
fun data(ts: Double?) = if (ts == null) "—" else dataFmt.format(Date((ts * 1000).toLong()))
private val giornoOraFmt = SimpleDateFormat("dd/MM HH:mm", Locale.ITALY)
/** «14/12 23:54»: data e ora in poco spazio, per i registri. */
fun giornoOra(ts: Double?) = if (ts == null) "—" else giornoOraFmt.format(Date((ts * 1000).toLong()))
fun adesso() = System.currentTimeMillis() / 1000.0

/** L'ora se è di oggi (meno di 20 ore fa), altrimenti giorno e ora. */
fun quando(ts: Double?): String = if (ts != null && adesso() - ts < 72_000) ora(ts).take(5) else dataOra(ts)

/** «3 min fa», «2 h fa», oppure la data. */
fun fa(ts: Double?): String {
    if (ts == null) return "mai"
    val s = adesso() - ts
    return when {
        s < 60 -> "adesso"
        s < 3600 -> "${(s / 60).toInt()} min fa"
        s < 86400 -> "${(s / 3600).toInt()} h fa"
        s < 86400 * 30 -> "${(s / 86400).toInt()} g fa"
        else -> data(ts)
    }
}

fun durata(sec: Double?): String {
    if (sec == null) return "—"
    val s = abs(sec).toLong()
    return when {
        s < 60 -> "$s s"
        s < 3600 -> "${s / 60} min" + (if (s % 60 != 0L && s < 600) " ${s % 60} s" else "")
        s < 86400 -> "${s / 3600} h" + (if (s % 3600 >= 60) " ${(s % 3600) / 60} min" else "")
        else -> "${s / 86400} g" + (if (s % 86400 >= 3600) " ${(s % 86400) / 3600} h" else "")
    }
}

fun num(v: Double?, dec: Int = 0): String {
    if (v == null) return "—"
    numeri.minimumFractionDigits = 0; numeri.maximumFractionDigits = dec
    return numeri.format(v)
}
fun num(v: Int?) = num(v?.toDouble())
fun perc(v: Double?) = if (v == null) "—" else "${num(v, if (v < 10) 1 else 0)}%"
/** Memoria in MiB (come la manda il pannello per i processi). */
fun mib(v: Double?) = if (v == null) "—" else if (v >= 1024) "${num(v / 1024, 2)} GiB" else "${num(v)} MiB"
fun byte(b: Double?) = mib(b?.let { it / 1048576 })

// ------------------------------------------------------------------------------------------ componenti
@Composable
fun Scheda(titolo: String? = null, modifier: Modifier = Modifier, azione: (@Composable () -> Unit)? = null, contenuto: @Composable ColumnScope.() -> Unit) {
    Column(
        modifier.fillMaxWidth().clip(RoundedCornerShape(10.dp)).background(Colori.inchiostro2)
            .border(1.dp, Colori.bordo, RoundedCornerShape(10.dp)).padding(14.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        if (titolo != null || azione != null) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                if (titolo != null) Text(titolo, fontFamily = Serif, fontSize = 18.sp, color = Colori.ottoneChiaro,
                    fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
                azione?.invoke()
            }
        }
        contenuto()
    }
}

@Composable
fun Valore(etichetta: String, valore: String, colore: Color = Colori.carta) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.Top) {
        Text(etichetta, color = Colori.carta3, fontSize = 14.sp, modifier = Modifier.weight(0.42f))
        Text(valore, color = colore, fontSize = 14.sp, fontWeight = FontWeight.Medium, modifier = Modifier.weight(0.58f))
    }
}

@Composable
fun Spia(colore: Color, dimensione: Int = 10) {
    Box(Modifier.size(dimensione.dp).clip(CircleShape).background(colore))
}

@Composable
fun Etichetta(testo: String, colore: Color = Colori.carta2) {
    Text(testo, color = colore, fontSize = 12.sp, fontWeight = FontWeight.SemiBold, maxLines = 1,
        modifier = Modifier.clip(RoundedCornerShape(5.dp)).background(colore.copy(alpha = 0.16f)).padding(horizontal = 7.dp, vertical = 2.dp))
}

/** Il distintivo della lingua: IT ambra, EN azzurro, come sulla mappa. */
@Composable
fun Lingua(l: String?) {
    val c = Colori.lingua(l)
    Text((l ?: "?").uppercase(), color = Color(0xFF15100A), fontSize = 10.sp, fontWeight = FontWeight.Bold,
        modifier = Modifier.clip(RoundedCornerShape(4.dp)).background(c).padding(horizontal = 5.dp, vertical = 1.dp))
}

@Composable
fun Tessera(titolo: String, valore: String, sotto: String? = null, colore: Color = Colori.carta, modifier: Modifier = Modifier) {
    Column(modifier.clip(RoundedCornerShape(8.dp)).background(Colori.inchiostro3).border(1.dp, Colori.bordo, RoundedCornerShape(8.dp)).padding(10.dp)) {
        Text(titolo, color = Colori.carta3, fontSize = 12.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
        Text(valore, color = colore, fontSize = 21.sp, fontFamily = Serif, fontWeight = FontWeight.SemiBold, maxLines = 1, overflow = TextOverflow.Ellipsis)
        if (sotto != null) Text(sotto, color = Colori.carta3, fontSize = 11.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
    }
}

/** Tessere in righe da [perRiga], come la griglia dei «tasselli» della pagina web. */
@Composable
fun Tessere(voci: List<Triple<String, String, String?>>, perRiga: Int = 3) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        voci.chunked(perRiga).forEach { riga ->
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                riga.forEach { (t, v, s) -> Tessera(t, v, s, modifier = Modifier.weight(1f)) }
                repeat(perRiga - riga.size) { Spacer(Modifier.weight(1f)) }
            }
        }
    }
}

@Composable
fun Vuoto(testo: String) {
    Text(testo, color = Colori.carta3, fontSize = 14.sp, fontStyle = FontStyle.Italic, modifier = Modifier.padding(vertical = 6.dp))
}

@Composable
fun Nota(testo: String, colore: Color = Colori.carta3) = Text(testo, color = colore, fontSize = 12.sp, lineHeight = 16.sp)

@Composable
fun Mono(testo: String, colore: Color = Colori.carta, modifier: Modifier = Modifier) {
    Text(testo, color = colore, fontFamily = FontFamily.Monospace, fontSize = 12.sp, lineHeight = 15.sp, modifier = modifier)
}

/** Una misura con la barra, come «Risorse» della pagina web. */
@Composable
fun Misura(nome: String, testo: String, percentuale: Double?) {
    Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
        Row { Text(nome, color = Colori.carta2, fontSize = 13.sp, modifier = Modifier.weight(1f)); Text(testo, fontSize = 13.sp, fontWeight = FontWeight.Medium) }
        Barra(percentuale)
    }
}

@Composable
fun Barra(percentuale: Double?, colore: Color = Colori.verderame, altezza: Int = 6) {
    val v = ((percentuale ?: 0.0) / 100.0).coerceIn(0.0, 1.0).toFloat()
    Box(Modifier.fillMaxWidth().height(altezza.dp).clip(RoundedCornerShape(3.dp)).background(Colori.inchiostro4)) {
        Box(Modifier.fillMaxWidth(v).fillMaxHeight().background(if (v >= 0.9f) Colori.ruggine else if (v >= 0.7f) Colori.ambra else colore))
    }
}

/** Colore della salute (frazione 0-1): verde, ambra, ruggine. */
fun coloreSalute(f: Double?): Color = when {
    f == null -> Colori.carta3
    f > 0.6 -> Color(0xFF86B86A)
    f > 0.3 -> Color(0xFFE2B33F)
    else -> Color(0xFFDC5A4A)
}

/** «hp/max» con la barra della salute accanto. */
@Composable
fun BarraSalute(hp: Double?, max: Double?, larghezza: Int = 64, modifier: Modifier = Modifier) {
    val f = if (hp != null && max != null && max > 0) (hp / max).coerceIn(0.0, 1.0) else null
    Row(modifier, verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        Box(Modifier.width(larghezza.dp).height(7.dp).clip(RoundedCornerShape(4.dp)).background(Colori.inchiostro4)) {
            Box(Modifier.fillMaxWidth((f ?: 0.0).toFloat()).fillMaxHeight().background(coloreSalute(f)))
        }
        Text(if (hp == null) "—" else "${hp.roundToInt()}/${max?.roundToInt() ?: "?"}", fontSize = 12.sp, color = Colori.carta2)
    }
}

/** Una riga di punteggio con la barra (salute, mana, movimento, sanità). */
@Composable
fun Punteggio(nome: String, v: Double?, max: Double?, colore: Color) {
    val f = if (v != null && max != null && max > 0) (v / max).coerceIn(0.0, 1.0) else 0.0
    Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
        Row { Text(nome, color = Colori.carta2, fontSize = 13.sp, modifier = Modifier.weight(1f)); Text("${num(v)} / ${num(max)}", fontSize = 13.sp, fontWeight = FontWeight.Medium) }
        Box(Modifier.fillMaxWidth().height(7.dp).clip(RoundedCornerShape(4.dp)).background(Colori.inchiostro4)) {
            Box(Modifier.fillMaxWidth(f.toFloat()).fillMaxHeight().background(colore))
        }
    }
}

@Composable
fun VoceElenco(titolo: String, sotto: String? = null, sinistra: (@Composable () -> Unit)? = null, destra: (@Composable () -> Unit)? = null,
               righe: Int = 2, onClick: (() -> Unit)? = null) {
    Row(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(8.dp)).then(if (onClick != null) Modifier.clickable(onClick = onClick) else Modifier)
            .padding(vertical = 7.dp, horizontal = 4.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)
    ) {
        sinistra?.invoke()
        Column(Modifier.weight(1f)) {
            Text(titolo, color = Colori.carta, fontSize = 15.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
            if (!sotto.isNullOrBlank()) Text(sotto, color = Colori.carta3, fontSize = 12.sp, maxLines = righe, overflow = TextOverflow.Ellipsis)
        }
        destra?.invoke()
    }
}

@Composable
fun Divisore() = HorizontalDivider(color = Colori.bordo, thickness = 1.dp)

/** Finestra di conferma per ogni azione che cambia qualcosa nel gioco. */
@Composable
fun Conferma(titolo: String, testo: String?, conferma: String = "Conferma", pericolosa: Boolean = false,
             attiva: Boolean = true, onSi: () -> Unit, onNo: () -> Unit, contenuto: (@Composable ColumnScope.() -> Unit)? = null) {
    // Audit del 15 dicembre 2026 (APP-10): nella dimostrazione ogni conferma lo dice nel titolo, così
    // non la si scambia per un'azione sul gioco vero.
    val demo = LocalDimostrazione.current
    AlertDialog(
        onDismissRequest = onNo,
        title = { Text((if (demo) T("Dimostrazione · ", "Demo · ") else "") + titolo, fontFamily = Serif) },
        text = {
            Column(Modifier.scorre(), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                if (!testo.isNullOrBlank()) Text(testo, color = Colori.carta2)
                contenuto?.invoke(this)
            }
        },
        confirmButton = {
            TextButton(onClick = onSi, enabled = attiva) {
                Text(conferma, color = if (!attiva) Colori.carta3 else if (pericolosa) Colori.ruggine else Colori.ottoneChiaro, fontWeight = FontWeight.Bold)
            }
        },
        dismissButton = { TextButton(onClick = onNo) { Text("Annulla", color = Colori.carta2) } },
        containerColor = Colori.inchiostro3
    )
}

/** Vero se la finestra è più larga che alta: in orizzontale la struttura cambia (APP-9). */
@Composable
fun orizzontale(): Boolean = androidx.compose.ui.platform.LocalWindowInfo.current.containerSize.let { it.width > it.height }

/** Una colonna che scorre in verticale. */
@Composable
fun Modifier.scorre(): Modifier = this.verticalScroll(rememberScrollState())

@Composable
fun Interruttore(titolo: String, sotto: String?, valore: Boolean, onCambia: (Boolean) -> Unit) {
    Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.padding(vertical = 2.dp)) {
        Column(Modifier.weight(1f)) {
            Text(titolo, fontSize = 14.sp)
            if (!sotto.isNullOrBlank()) Text(sotto, color = Colori.carta3, fontSize = 11.sp)
        }
        Switch(checked = valore, onCheckedChange = onCambia)
    }
}

@Composable
fun Scelte(voci: List<String>, scelta: String?, nome: (String) -> String = { it }, onScegli: (String) -> Unit) {
    FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        voci.forEach { v -> FilterChip(selected = v == scelta, onClick = { onScegli(v) }, label = { Text(nome(v)) }) }
    }
}

@Composable
fun Campo(valore: String, cambia: (String) -> Unit, etichetta: String, modifier: Modifier = Modifier.fillMaxWidth(), righe: Int = 1,
          segnaposto: String? = null, stile: TextStyle? = null, keyboard: androidx.compose.foundation.text.KeyboardOptions = androidx.compose.foundation.text.KeyboardOptions.Default,
          password: Boolean = false) {
    OutlinedTextField(valore, cambia, label = { Text(etichetta) }, singleLine = righe == 1, minLines = righe, modifier = modifier,
        placeholder = segnaposto?.let { { Text(it, color = Colori.carta3) } }, keyboardOptions = keyboard,
        textStyle = stile ?: LocalTextStyle.current,
        visualTransformation = if (password) androidx.compose.ui.text.input.PasswordVisualTransformation() else androidx.compose.ui.text.input.VisualTransformation.None)
}

/** Stato di una richiesta: in caricamento, errore, oppure il contenuto. */
@Composable
fun <T> Caricato(stato: Esito<T>?, onRiprova: () -> Unit, contenuto: @Composable (T) -> Unit) {
    when (stato) {
        null, is Esito.Attesa -> Box(Modifier.fillMaxWidth().padding(32.dp), contentAlignment = Alignment.Center) { CircularProgressIndicator() }
        is Esito.Errore -> Scheda {
            Text(stato.messaggio, color = Colori.ruggine)
            OutlinedButton(onClick = onRiprova) { Text("Riprova") }
        }
        is Esito.Ok -> contenuto(stato.valore)
    }
}

sealed interface Esito<out T> {
    data object Attesa : Esito<Nothing>
    data class Ok<T>(val valore: T) : Esito<T>
    data class Errore(val messaggio: String) : Esito<Nothing>
}

/** Carica [blocco] alla prima composizione e a ogni `ricarica`; restituisce lo stato e la funzione per ricaricare. */
@Composable
fun <T> rememberCarica(vararg chiavi: Any?, blocco: suspend () -> T): Pair<Esito<T>?, () -> Unit> {
    var esito by remember(*chiavi) { mutableStateOf<Esito<T>?>(null) }
    var giro by remember(*chiavi) { mutableIntStateOf(0) }
    LaunchedEffect(giro, *chiavi) {
        if (esito !is Esito.Ok) esito = Esito.Attesa
        esito = try { Esito.Ok(blocco()) } catch (e: kotlinx.coroutines.CancellationException) { throw e } catch (e: Exception) { Esito.Errore(e.message ?: e.toString()) }
    }
    return esito to { giro++ }
}

/**
 * Ripete [blocco] ogni [ms] millisecondi finché la schermata è visibile e l'app è in primo piano:
 * in secondo piano tutto si ferma, e riparte subito al ritorno.
 */
@Composable
fun OgniTanto(ms: Long, vararg chiavi: Any?, blocco: suspend () -> Unit) {
    val ciclo = LocalLifecycleOwner.current.lifecycle
    // Audit del 15 dicembre 2026 (APP-6): il ciclo teneva il blocco della prima composizione, che
    // leggeva valori catturati allora (l'esito ancora nullo): scheda della stanza e Telemetria non si
    // aggiornavano mai. Si chiama sempre il blocco dell'ultima composizione.
    val attuale by rememberUpdatedState(blocco)
    LaunchedEffect(ciclo, *chiavi) {
        ciclo.repeatOnLifecycle(Lifecycle.State.STARTED) {
            while (true) {
                try { attuale() } catch (e: kotlinx.coroutines.CancellationException) { throw e } catch (_: Exception) {}
                delay(ms)
            }
        }
    }
}

/** Una pagina che scorre, con il margine e lo spazio fra le schede. */
@Composable
fun Pagina(contenuto: @Composable ColumnScope.() -> Unit) =
    Column(Modifier.fillMaxSize().scorre().padding(12.dp), verticalArrangement = Arrangement.spacedBy(12.dp), content = contenuto)
