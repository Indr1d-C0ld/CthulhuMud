@file:OptIn(ExperimentalLayoutApi::class, ExperimentalMaterial3Api::class)

package army.dns.timrouter.cthulhumud.regia

import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import org.json.JSONObject

@Composable
private fun Schede(voci: List<String>, scelta: Int, onScegli: (Int) -> Unit) {
    PrimaryTabRow(selectedTabIndex = scelta, containerColor = Colori.inchiostro, contentColor = Colori.ottoneChiaro) {
        voci.forEachIndexed { i, t -> Tab(selected = scelta == i, onClick = { onScegli(i) }, text = { Text(t, maxLines = 1) }) }
    }
}

// ============================================================================== Moderazione
@Composable
fun SchermataModerazione(r: Regia) {
    var scheda by rememberSaveable { mutableIntStateOf(0) }
    Column(Modifier.fillMaxSize()) {
        Schede(listOf("Canali", "Ban", "Messaggi"), scheda) { scheda = it }
        when (scheda) { 0 -> Canali(r); 1 -> Ban(r); else -> Messaggi(r) }
    }
}

@Composable
private fun Canali(r: Regia) {
    val p = r.pannello!!
    var giro by remember { mutableIntStateOf(0) }
    val (esito, ricarica) = rememberCarica(p, giro) { p.elenco("/api/canali").oggetti() }
    var conferma by remember { mutableStateOf<Triple<String, String, JSONObject>?>(null) }   // titolo, testo, corpo
    var silenzia by remember { mutableStateOf<String?>(null) }
    Pagina {
        Caricato(esito, ricarica) { cc ->
            if (cc.isEmpty()) Scheda { Vuoto("Nessun canale.") }
            cc.forEach { ch ->
                val nome = ch.str("nome")
                var aperta by remember(nome) { mutableStateOf(false) }
                var testo by remember(nome) { mutableStateOf("") }
                var storia by remember(nome) { mutableStateOf<Esito<List<JSONObject>>?>(null) }
                LaunchedEffect(aperta, giro) {
                    if (aperta) storia = try { Esito.Ok(p.elenco("/api/canale/${Pannello.enc(nome)}/storia", mapOf("righe" to 40)).oggetti()) } catch (e: Exception) { Esito.Errore(e.message ?: "errore") }
                }
                Scheda(nome, azione = { TextButton(onClick = { silenzia = nome }) { Text("Silenzia…", color = Colori.ruggine) } }) {
                    Nota(listOfNotNull(ch.str("descrizione").takeIf { it.isNotBlank() }, ch.arr("alias").stringhe().takeIf { it.isNotEmpty() }?.let { "alias ${it.joinToString(", ")}" },
                        "${num(ch.optInt("iscritti"))} iscritti").joinToString(" · "))
                    val sil = ch.arr("silenziati")
                    if (sil.length() > 0) {
                        Text("Silenziati", color = Colori.carta3, fontSize = 12.sp)
                        FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            (0 until sil.length()).forEach { i ->
                                val x = sil.opt(i); val n = if (x is JSONObject) x.str("nome") else x.toString(); val id = (x as? JSONObject)?.intOrNull("id")
                                AssistChip(onClick = {
                                    conferma = Triple("Riabilitare $n su $nome?", "Potrà di nuovo scrivere sul canale.",
                                        JSONObject().put("tipo", "canale_riabilita").put("canale", nome).put("account_id", id ?: JSONObject.NULL).put("_nome", n))
                                }, label = { Text("$n · riabilita") })
                            }
                        }
                    }
                    ch.arr("banditi").let { b -> if (b.length() > 0) Nota("Banditi dal canale: " + (0 until b.length()).joinToString(", ") { testoDi(b.opt(it)) }) }
                    TextButton(onClick = { aperta = !aperta }) { Text(if (aperta) "Nascondi la storia" else "Mostra la storia") }
                    if (aperta) Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(6.dp)).background(androidx.compose.ui.graphics.Color(0xFF0D0B08)).padding(8.dp),
                        verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Caricato(storia, { aperta = false; aperta = true }) { st ->
                            if (st.isEmpty()) Nota("Silenzio.")
                            st.takeLast(40).forEach { x -> Text(quando(x.numOrNull("ts")) + "  " + pulisci(x.str("testo")), fontFamily = FontFamily.Monospace, fontSize = 11.sp, color = Colori.carta2) }
                        }
                    }
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Campo(testo, { testo = it.take(400) }, "Annuncio sul canale come «Regia»", Modifier.weight(1f))
                        Button(onClick = { conferma = Triple("Scrivere su $nome?", "«${testo.trim()}»", JSONObject().put("tipo", "canale_annuncio").put("canale", nome).put("testo", testo.trim())); testo = "" },
                            enabled = testo.isNotBlank() && r.apiOk) { Text("Invia") }
                    }
                }
            }
        }
    }
    silenzia?.let { canale ->
        ScegliAccount(r, "Silenziare su $canale", { (id, n) ->
            silenzia = null
            conferma = Triple("Silenziare $n su $canale?", "Non potrà più scrivere su questo canale.", JSONObject().put("tipo", "canale_silenzia").put("canale", canale).put("account_id", id))
        }, { silenzia = null })
    }
    conferma?.let { (t, testo, corpo) ->
        AzioneConAccount(r, t, testo, corpo, { conferma = null }) { giro++ }
    }
}

/**
 * Conferma un'azione; se nel corpo manca l'account_id (elenchi che danno solo il nome), lo cerca
 * fra gli account per nome (campo `_nome`).
 */
@Composable
private fun AzioneConAccount(r: Regia, titolo: String, testo: String?, corpo: JSONObject, chiudi: () -> Unit, dopo: () -> Unit) {
    val p = r.pannello!!
    val pericolosa = corpo.optString("tipo") in setOf("banna", "canale_silenzia")
    Conferma(titolo, testo, "Conferma", pericolosa = pericolosa, onSi = {
        chiudi()
        val c = JSONObject(corpo.toString())
        val nome = c.optString("_nome"); c.remove("_nome")
        if (c.has("account_id") && c.isNull("account_id")) {
            // l'API ha dato solo il nome: si cerca l'id fra gli account, poi si fa l'azione
            r.conPannello {
                val id = p.elenco("/api/account").oggetti().firstOrNull { it.str("nome").equals(nome, true) }?.optInt("id")
                if (id == null) r.messaggio = "Non trovo l'account $nome." else r.azione(c.put("account_id", id), dopo = { dopo() })
            }
        } else r.azione(c, dopo = { dopo() })
    }, onNo = chiudi)
}

@Composable
private fun Ban(r: Regia) {
    val p = r.pannello!!
    var giro by remember { mutableIntStateOf(0) }
    val (esito, ricarica) = rememberCarica(p, giro) { p.oggetto("/api/ban") }
    var conferma by remember { mutableStateOf<Triple<String, String, JSONObject>?>(null) }
    var bannaAccount by remember { mutableStateOf(false) }
    var account by remember { mutableStateOf<Pair<Int, String>?>(null) }
    var bannaIndirizzo by remember { mutableStateOf(false) }
    var indirizzo by remember { mutableStateOf("") }
    var motivo by remember { mutableStateOf("") }
    Pagina {
        Caricato(esito, ricarica) { b ->
            Scheda("Account bannati", azione = { TextButton(onClick = { bannaAccount = true }) { Text("Banna…", color = Colori.ruggine) } }) {
                val aa = b.arr("account")
                if (aa.length() == 0) Vuoto("Nessun account bannato.")
                (0 until aa.length()).forEach { i ->
                    val x = aa.opt(i)
                    val nome = if (x is JSONObject) x.str("nome") else x.toString()
                    val id = (x as? JSONObject)?.let { it.intOrNull("account_id") ?: it.intOrNull("id") }
                    VoceElenco(nome, (x as? JSONObject)?.let { listOfNotNull(it.str("motivo").ifBlank { null }, it.str("data").ifBlank { null }).joinToString(" · ") },
                        destra = { TextButton(onClick = {
                            conferma = Triple("Togliere il ban a $nome?", "Potrà di nuovo entrare.", JSONObject().put("tipo", "sbanna").put("account_id", id ?: JSONObject.NULL).put("_nome", nome))
                        }) { Text("Togli") } })
                }
            }
            Scheda("Indirizzi bannati", azione = { TextButton(onClick = { bannaIndirizzo = true }) { Text("Banna…", color = Colori.ruggine) } }) {
                val ii = b.arr("indirizzi")
                if (ii.length() == 0) Vuoto("Nessun indirizzo bannato.")
                (0 until ii.length()).forEach { i ->
                    val x = ii.opt(i)
                    val ind = if (x is JSONObject) x.str("indirizzo") else x.toString()
                    VoceElenco(ind, (x as? JSONObject)?.let { listOfNotNull(it.str("motivo").ifBlank { null }, it.str("data").ifBlank { null }).joinToString(" · ") },
                        destra = { TextButton(onClick = { conferma = Triple("Togliere il ban a $ind?", "Da quell'indirizzo si potrà di nuovo entrare.", JSONObject().put("tipo", "sbanna").put("indirizzo", ind)) }) { Text("Togli") } })
                }
            }
        }
    }
    if (bannaAccount) ScegliAccount(r, "Bannare un account", { account = it; bannaAccount = false; motivo = "" }, { bannaAccount = false })
    account?.let { (id, nome) ->
        Conferma("Bannare $nome?", "L'account non potrà più entrare; se è connesso viene espulso.", "Banna", pericolosa = true, attiva = motivo.isNotBlank(),
            onSi = { account = null; r.azione(JSONObject().put("tipo", "banna").put("account_id", id).put("motivo", motivo.trim()), dopo = { giro++ }) }, onNo = { account = null }) {
            Campo(motivo, { motivo = it.take(200) }, "Motivo")
        }
    }
    if (bannaIndirizzo) Conferma("Bannare un indirizzo", "Si possono usare i caratteri jolly, come nel comando BAN (es. 203.0.113.*).", "Banna", pericolosa = true,
        attiva = indirizzo.isNotBlank() && motivo.isNotBlank(),
        onSi = { bannaIndirizzo = false; r.azione(JSONObject().put("tipo", "banna").put("indirizzo", indirizzo.trim()).put("motivo", motivo.trim()), dopo = { giro++ }); indirizzo = "" },
        onNo = { bannaIndirizzo = false }) {
        Campo(indirizzo, { indirizzo = it.trim().take(60) }, "Indirizzo IP", segnaposto = "203.0.113.7", keyboard = KeyboardOptions(keyboardType = KeyboardType.Uri))
        Campo(motivo, { motivo = it.take(200) }, "Motivo")
    }
    conferma?.let { (t, testo, corpo) -> AzioneConAccount(r, t, testo, corpo, { conferma = null }) { giro++ } }
}

@Composable
private fun Messaggi(r: Regia) {
    // APP-9: testi e finestre restano anche se l'attività viene ricreata
    var it by rememberSaveable { mutableStateOf("") }
    var en by rememberSaveable { mutableStateOf("") }
    var annuncio by rememberSaveable { mutableStateOf(false) }
    var scegli by rememberSaveable { mutableStateOf<String?>(null) }       // "messaggio" o "teletrasporta"
    var scelto by remember { mutableStateOf<Pair<String, PgScelto>?>(null) }
    Pagina {
        Scheda("Annuncio a tutti i connessi") {
            Nota("Ognuno lo legge nella sua lingua; senza testo inglese, arriva a tutti quello italiano.")
            Campo(it, { v -> it = v.take(500) }, "Italiano", righe = 3)
            Campo(en, { v -> en = v.take(500) }, "Inglese (facoltativo)", righe = 3)
            Button(onClick = { annuncio = true }, enabled = it.isNotBlank() && r.apiOk, modifier = Modifier.fillMaxWidth()) { Text("Annuncia a tutti") }
        }
        Scheda("A un personaggio") {
            Nota("Un messaggio dall'amministrazione, o un trasferimento d'urgenza.")
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = { scegli = "messaggio" }) { Text("Messaggio privato…") }
                OutlinedButton(onClick = { scegli = "teletrasporta" }) { Text("Teletrasporta…") }
            }
        }
    }
    if (annuncio) Conferma("Annuncio a tutti", "«${it.trim()}»" + (en.trim().takeIf { x -> x.isNotEmpty() }?.let { x -> "\n«$x»" } ?: ""), "Annuncia",
        onSi = {
            annuncio = false
            val c = JSONObject().put("tipo", "annuncio").put("it", it.trim()); if (en.isNotBlank()) c.put("en", en.trim())
            r.azione(c, dopo = { _ -> it = ""; en = "" })
        }, onNo = { annuncio = false })
    scegli?.let { a -> ScegliPersonaggio(r, if (a == "messaggio") "A chi scrivere?" else "Chi spostare?", { pg -> scelto = a to pg; scegli = null }, { scegli = null }) }
    // Audit del 15 dicembre 2026 (APP-13): si passa la lingua del personaggio scelto (prima vuota)
    scelto?.let { (a, pg) -> DialoghiGiocatore(r, a, pg.id, pg.nome, null, "", null, pg.lingua) { scelto = null } }
}

/** Sceglie un account dall'elenco (/api/account). */
@Composable
fun ScegliAccount(r: Regia, titolo: String, scelta: (Pair<Int, String>) -> Unit, annulla: () -> Unit) {
    val p = r.pannello!!
    val (esito, ricarica) = rememberCarica(p) { p.elenco("/api/account").oggetti().sortedBy { it.str("nome").lowercase() } }
    var q by remember { mutableStateOf("") }
    AlertDialog(onDismissRequest = annulla, containerColor = Colori.inchiostro3,
        title = { Text(titolo, fontFamily = Serif) },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Campo(q, { q = it }, "Cerca")
                Caricato(esito, ricarica) { aa ->
                    val trovati = aa.filter { q.isBlank() || it.str("nome").contains(q.trim(), true) }
                    LazyColumn(Modifier.heightIn(max = 380.dp)) {
                        items(trovati, key = { it.optInt("id") }) { a ->
                            VoceElenco(a.str("nome"), if (a.optBoolean("connesso")) "connesso" else "visto ${fa(a.numOrNull("ultimo_accesso"))}", righe = 1,
                                sinistra = { Lingua(a.str("lingua", "it")) }, onClick = { scelta(a.optInt("id") to a.str("nome")) })
                        }
                    }
                }
            }
        },
        confirmButton = {}, dismissButton = { TextButton(onClick = annulla) { Text("Annulla") } })
}

// ============================================================================== Regolazioni
private fun uguale(a: Any?, b: Any?): Boolean = when {
    a is Number && b is Number -> a.toDouble() == b.toDouble()
    else -> a == b
}

private fun mostra(tipo: String, v: Any?): String = when {
    v == null || v == JSONObject.NULL -> "—"
    tipo == "bool" -> if (v == true) "sì" else "no"
    tipo == "percento" -> "${num((v as? Number)?.toDouble(), 1)}%"
    tipo == "float" -> num((v as? Number)?.toDouble(), 3)
    else -> num((v as? Number)?.toDouble())
}

@Composable
fun SchermataRegolazioni(r: Regia) {
    val p = r.pannello!!
    var giro by remember { mutableIntStateOf(0) }
    val (esito, ricarica) = rememberCarica(p, giro) { p.elenco("/api/regolazioni").oggetti() }
    var cerca by remember { mutableStateOf("") }
    var aperta by remember { mutableStateOf<JSONObject?>(null) }
    Pagina {
        Campo(cerca, { cerca = it }, "Cerca una regolazione")
        Caricato(esito, ricarica) { rr ->
            val q = cerca.trim().lowercase()
            val mod = rr.count { !uguale(it.opt("valore"), it.opt("predefinito")) }
            Nota("${rr.size} regolazioni, $mod diverse dal predefinito. Ogni cambio vale subito, per tutti, e resta anche dopo un riavvio.")
            val gruppi = rr.filter { x -> q.isEmpty() || listOf("nome", "descrizione", "chiave", "gruppo").any { x.str(it).lowercase().contains(q) } }
                .groupBy { it.str("gruppo").ifBlank { "Altro" } }
            if (gruppi.isEmpty()) Scheda { Vuoto("Nessuna regolazione corrisponde.") }
            gruppi.forEach { (g, voci) ->
                Scheda(pulisci(g), azione = { Nota("${voci.count { !uguale(it.opt("valore"), it.opt("predefinito")) }} modificate su ${voci.size}") }) {
                    voci.forEachIndexed { i, x ->
                        if (i > 0) Divisore()
                        val tipo = x.str("tipo")
                        val modificata = !uguale(x.opt("valore"), x.opt("predefinito"))
                        Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(6.dp)).clickable { aperta = x }.padding(vertical = 6.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                Text(x.str("nome").let { accenti(it) }, fontSize = 15.sp, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
                                Text(mostra(tipo, x.opt("valore")), fontSize = 17.sp, fontFamily = Serif, fontWeight = FontWeight.Bold, color = if (modificata) Colori.ambra else Colori.ottoneChiaro)
                            }
                            if (modificata) Etichetta("modificata · predefinito ${mostra(tipo, x.opt("predefinito"))}", Colori.ambra)
                            Text(x.str("descrizione").let { accenti(it) }, color = Colori.carta2, fontSize = 13.sp, lineHeight = 17.sp)
                            Text(x.str("chiave") + limiti(x).let { if (it.isBlank()) "" else " · $it" }, color = Colori.carta3, fontSize = 11.sp, fontFamily = FontFamily.Monospace)
                        }
                    }
                }
            }
        }
    }
    aperta?.let { x -> DialogoRegolazione(r, x, { aperta = null }) { giro++ } }
}

private fun limiti(x: JSONObject): String {
    val tipo = x.str("tipo")
    if (tipo == "bool") return ""
    return listOfNotNull(x.opt("min")?.takeIf { it != JSONObject.NULL }?.let { "min ${mostra(tipo, it)}" }, x.opt("max")?.takeIf { it != JSONObject.NULL }?.let { "max ${mostra(tipo, it)}" }).joinToString(" · ")
}

@Composable
private fun DialogoRegolazione(r: Regia, x: JSONObject, chiudi: () -> Unit, dopo: () -> Unit) {
    val tipo = x.str("tipo")
    val nome = x.str("nome").let { accenti(it) }
    var testo by remember { mutableStateOf(if (tipo == "bool") "" else mostraGrezzo(x.opt("valore"))) }
    var vero by remember { mutableStateOf(x.opt("valore") == true) }
    var ripristina by remember { mutableStateOf(false) }
    val nuovo: Any? = if (tipo == "bool") vero else valoreRegolazione(testo, tipo)
    val minimo = x.numOrNull("min"); val massimo = x.numOrNull("max")
    val fuori = nuovo is Number && ((minimo != null && nuovo.toDouble() < minimo) || (massimo != null && nuovo.toDouble() > massimo))
    val valido = nuovo != null && !fuori && !uguale(nuovo, x.opt("valore"))
    if (ripristina) {
        Conferma(nome, "Tornare al predefinito, ${mostra(tipo, x.opt("predefinito"))}? Il cambio vale subito, per tutti.", "Ripristina",
            onSi = { chiudi(); r.azione(JSONObject().put("tipo", "ripristina_regolazione").put("chiave", x.str("chiave")), dopo = { dopo() }) }, onNo = { ripristina = false })
        return
    }
    Conferma(nome, x.str("descrizione").let { accenti(it) }, "Cambia", attiva = valido,
        onSi = { chiudi(); r.azione(JSONObject().put("tipo", "regolazione").put("chiave", x.str("chiave")).put("valore", nuovo), dopo = { dopo() }) }, onNo = chiudi) {
        Valore("Valore attuale", mostra(tipo, x.opt("valore")))
        Valore("Predefinito", mostra(tipo, x.opt("predefinito")))
        limiti(x).takeIf { it.isNotBlank() }?.let { Valore("Limiti", it) }
        if (tipo == "bool") Interruttore("Nuovo valore", if (vero) "sì" else "no", vero) { vero = it }
        else Campo(testo, { testo = it.take(20) }, "Nuovo valore" + if (tipo == "percento") " (%)" else "",
            keyboard = KeyboardOptions(keyboardType = if (tipo == "int" || tipo == "percento") KeyboardType.Number else KeyboardType.Decimal))
        if (fuori) Nota("Fuori dai limiti.", Colori.ruggine)
        if (valido) Text("Da ${mostra(tipo, x.opt("valore"))} a ${mostra(tipo, nuovo)}: vale subito, per tutti.", color = Colori.ambra, fontSize = 13.sp)
        if (!uguale(x.opt("valore"), x.opt("predefinito"))) TextButton(onClick = { ripristina = true }) { Text("Torna al predefinito (${mostra(tipo, x.opt("predefinito"))})") }
    }
}

/**
 * Il numero scritto nella finestra di una regolazione, o null se non va bene. Audit del 15 dicembre
 * 2026 (APP-11): «NaN» e «1e999» passavano (i confronti con NaN sono falsi, l'infinito non è «fuori
 * dai limiti» se non ce ne sono) e JSONObject.put lanciava un'eccezione che chiudeva l'app.
 */
fun valoreRegolazione(testo: String, tipo: String): Number? =
    testo.trim().replace(',', '.').toDoubleOrNull()?.takeIf { it.isFinite() }?.let { if (tipo == "int") it.toLong().takeIf { l -> l.toDouble() == it } else it }

private fun mostraGrezzo(v: Any?): String = when (v) {
    is Double -> if (v == v.toLong().toDouble()) v.toLong().toString() else v.toString()
    null, JSONObject.NULL -> ""
    else -> v.toString()
}

// ============================================================================== Statistiche
private fun coppie(o: Any?): List<Pair<String, Double>> = when (o) {
    is JSONObject -> o.keys().asSequence().map { it to o.optDouble(it, 0.0) }.toList()
    is org.json.JSONArray -> o.oggetti().map { x -> (x.str("fascia").ifBlank { x.str("nome") }.ifBlank { x.str("etichetta") }) to (x.numOrNull("n") ?: x.numOrNull("valore") ?: x.numOrNull("totale") ?: 0.0) }
    else -> emptyList()
}

@Composable
fun SchermataStatistiche(r: Regia) {
    val p = r.pannello!!
    val (esito, ricarica) = rememberCarica(p) { p.oggetto("/api/statistiche") }
    Pagina {
        Caricato(esito, ricarica) { s ->
            val a = s.obj("account"); val pg = s.obj("personaggi"); val ec = s.obj("economia"); val ev = s.obj("eventi"); val cl = s.obj("classifiche"); val mo = s.obj("mostri")
            Scheda("Account") {
                Tessere(listOf(Triple("Totale", num(a.numOrNull("totale")), null), Triple("Nuovi in 7 g", num(a.numOrNull("nuovi_7g")), null),
                    Triple("Nuovi in 30 g", num(a.numOrNull("nuovi_30g")), null), Triple("Attivi in 7 g", num(a.numOrNull("attivi_7g")), null)), 2)
            }
            Scheda("La settimana") {
                Tessere(listOf(Triple("Accessi", num(ev.numOrNull("accessi_7g")), null), Triple("Morti", num(ev.numOrNull("morti_7g")), null),
                    Triple("Livelli", num(ev.numOrNull("livelli_7g")), null), Triple("Mostri uccisi", num(ev.numOrNull("uccisioni_mostri_7g")), null),
                    Triple("PK", num(ev.numOrNull("pk_7g")), null)))
            }
            Scheda("Personaggi per razza", azione = { Nota("${num(pg.numOrNull("totale"))} personaggi · ${num(pg.numOrNull("remort"))} remort") }) {
                Barre(coppie(pg.opt("per_razza")).sortedByDescending { it.second }, Colori.s1)
            }
            Scheda("Per professione") { Barre(coppie(pg.opt("per_professione")).sortedByDescending { it.second }, Colori.s2) }
            Scheda("Per livello") { Barre(coppie(pg.opt("per_livello")).sortedBy { it.first.takeWhile { c -> c.isDigit() }.toIntOrNull() ?: 0 }, Colori.s4) }
            Scheda("Account per lingua") { Barre(coppie(a.opt("per_lingua")).map { (k, v) -> (when (k) { "it" -> "Italiano"; "en" -> "Inglese"; else -> k }) to v }.sortedByDescending { it.second }, Colori.s6) }
            Scheda("Economia") {
                Tessere(listOf(Triple("Oro in tasca", num(ec.numOrNull("oro_in_tasca")), null), Triple("Oro in banca", num(ec.numOrNull("oro_in_banca")), null),
                    Triple("Totale", num((ec.numOrNull("oro_in_tasca") ?: 0.0) + (ec.numOrNull("oro_in_banca") ?: 0.0)), null)))
            }
            listOf(Triple("Classifica per livello", cl.opt("livello"), "livello"), Triple("Per esperienza", cl.opt("xp"), "xp"), Triple("Uccisioni", cl.opt("uccisioni"), "uccisioni"),
                Triple("I più ricchi", ec.opt("piu_ricchi"), "totale"), Triple("Morti", cl.opt("morti"), "morti")).forEach { (t, v, k) -> Scheda(t) { Classifica(v, k) } }
            Scheda("Mostri vivi per specie", azione = { Nota("${num(mo.numOrNull("vivi"))} in tutto") }) {
                Barre(coppie(mo.opt("per_specie")).sortedByDescending { it.second }, Colori.s3)
            }
            Scheda("Stanze per area") { Barre(coppie(s.obj("mondo").opt("stanze_per_area")).sortedByDescending { it.second }, Colori.s5, 20) }
        }
    }
}

@Composable
private fun Classifica(v: Any?, chiave: String) {
    val righe = (v as? org.json.JSONArray)?.oggetti().orEmpty()
    if (righe.isEmpty()) { Vuoto("Ancora nessuno."); return }
    righe.take(10).forEachIndexed { i, x ->
        val valore = x.numOrNull("valore") ?: x.numOrNull(chiave) ?: x.numOrNull("totale") ?: x.numOrNull("oro")
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("${i + 1}.", color = if (i < 3) Colori.ottoneChiaro else Colori.carta3, fontFamily = Serif, fontWeight = FontWeight.Bold, modifier = Modifier.width(26.dp))
            Text(x.str("nome").ifBlank { x.str("personaggio") }, fontSize = 14.sp, modifier = Modifier.weight(1f), maxLines = 1, overflow = TextOverflow.Ellipsis)
            Text(num(valore), fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
        }
    }
}

// ============================================================================== Telemetria
private data class Grafico(val titolo: String, val serie: List<Pair<String, String>>, val fmt: (Double) -> String, val max: Double? = null, val intero: Boolean = false)

private val GRAFICI = listOf(
    Grafico("Giocatori connessi", listOf("connessi" to "Totale", "conn_it" to "Italiano", "conn_en" to "Inglese"), { num(it, 1) }, intero = true),
    Grafico("CPU dei processi", listOf("cpu_server" to "Server", "cpu_portal" to "Portal"), { perc(it) }),
    Grafico("Memoria dei processi", listOf("rss_server" to "Server", "rss_portal" to "Portal"), { mib(it) }),
    Grafico("CPU della macchina", listOf("cpu_host" to "CPU"), { perc(it) }, max = 100.0),
    Grafico("Memoria della macchina", listOf("mem_host" to "Memoria"), { perc(it) }, max = 100.0),
    Grafico("Carico (1 minuto)", listOf("carico" to "Carico"), { num(it, 2) }),
    Grafico("Mostri vivi", listOf("mostri" to "Mostri"), { num(it) }, intero = true),
    Grafico("Oggetti", listOf("oggetti" to "Oggetti"), { num(it) }, intero = true),
    Grafico("Gioco acceso", listOf("acceso" to "Acceso"), { perc(it * 100) }, max = 1.0),
)

@Composable
fun SchermataTelemetria(r: Regia) {
    val p = r.pannello!!
    var periodo by rememberSaveable { mutableStateOf("2h") }
    var giro by remember { mutableIntStateOf(0) }
    val (esito, ricarica) = rememberCarica(periodo, giro) { p.oggetto("/api/telemetria", mapOf("periodo" to periodo)) }
    OgniTanto(60_000, periodo) { if (periodo == "2h" && esito is Esito.Ok) giro++ }
    Pagina {
        Scelte(listOf("2h", "24h", "7g", "30g"), periodo, { when (it) { "2h" -> "2 ore"; "24h" -> "24 ore"; "7g" -> "7 giorni"; else -> "30 giorni" } }) { periodo = it }
        Caricato(esito, ricarica) { t ->
            val passo = t.numOrNull("passo")
            Nota(if (passo != null) "Medie ogni ${durata(passo)} · un campione ogni ${t.optInt("campionamento_s")} s" else "Un campione ogni ${t.optInt("campionamento_s")} s, a piena risoluzione")
            val ts = t.arr("ts").numeri().map { it ?: 0.0 }
            val ser = t.obj("serie")
            GRAFICI.forEach { g ->
                val serie = g.serie.mapIndexed { i, (k, n) -> Serie(n, ser.arr(k).numeri(), Colori.serie[i % Colori.serie.size]) }
                val ultimo = serie.first().valori.lastOrNull { it != null }
                Scheda(g.titolo, azione = { if (ultimo != null) Text("ora ${g.fmt(ultimo)}", color = Colori.carta2, fontSize = 13.sp) }) {
                    GraficoLinee(ts, serie, g.fmt, g.max, g.intero, altezza = if (g.serie.size > 1) 170 else 140)
                }
            }
        }
    }
}

// ============================================================================== Eventi
@Composable
fun SchermataEventi(r: Regia) {
    var scheda by rememberSaveable { mutableIntStateOf(0) }
    Column(Modifier.fillMaxSize()) {
        Schede(listOf("Registro del gioco", "Registro della regia"), scheda) { scheda = it }
        if (scheda == 0) RegistroGioco(r) else RegistroRegia(r)
    }
}

@Composable
private fun RegistroGioco(r: Regia) {
    val p = r.pannello!!
    var dati by remember { mutableStateOf<Esito<List<JSONObject>>?>(null) }
    var tipo by remember { mutableStateOf<String?>(null) }
    var cerca by remember { mutableStateOf("") }
    OgniTanto(15_000, p) {
        dati = try { Esito.Ok(p.elenco("/api/eventi", mapOf("limite" to 1000)).oggetti().reversed()) } catch (e: Exception) { if (dati is Esito.Ok) dati else Esito.Errore(e.message ?: "errore") }
    }
    Column(Modifier.fillMaxSize()) {
        Column(Modifier.padding(horizontal = 12.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Campo(cerca, { cerca = it }, "Testo o nome")
            val tipi = (dati as? Esito.Ok)?.valore?.map { it.str("tipo") }?.distinct()?.sorted().orEmpty()
            Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                FilterChip(selected = tipo == null, onClick = { tipo = null }, label = { Text("Tutti") })
                tipi.forEach { t -> FilterChip(selected = tipo == t, onClick = { tipo = if (tipo == t) null else t }, label = { Text(t.replace('_', ' '), color = coloreEvento(t)) }) }
            }
        }
        Box(Modifier.weight(1f).padding(horizontal = 12.dp)) {
            Caricato(dati, {}) { ev ->
                val q = cerca.trim().lowercase()
                val f = ev.filter { e -> (tipo == null || e.str("tipo") == tipo) && (q.isEmpty() || e.str("testo").lowercase().contains(q) || e.obj("dati").toString().lowercase().contains(q)) }
                LazyColumn(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    item { Nota("${f.size} eventi${if (f.size > 400) " (i più recenti 400)" else ""}, su ${ev.size} caricati.") }
                    items(f.take(400)) { e ->
                        Column(Modifier.padding(vertical = 3.dp)) {
                            RigaEvento(e, conData = true)
                            e.optJSONObject("dati")?.takeIf { it.length() > 0 }?.let { d ->
                                Text(d.toString().take(240), color = Colori.carta3, fontSize = 10.sp, fontFamily = FontFamily.Monospace, modifier = Modifier.padding(start = 104.dp))
                            }
                        }
                        Divisore()
                    }
                }
            }
        }
    }
}

@Composable
private fun RegistroRegia(r: Regia) {
    val p = r.pannello!!
    var cerca by remember { mutableStateOf("") }
    var cercato by remember { mutableStateOf("") }
    val (esito, ricarica) = rememberCarica(cercato) { p.elenco("/api/registro", mapOf("n" to 400, "cerca" to cercato.ifBlank { null })).oggetti() }
    Column(Modifier.fillMaxSize()) {
        Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Campo(cerca, { cerca = it }, "Azione, dettagli, esito, indirizzo", Modifier.weight(1f))
            Button(onClick = { cercato = cerca.trim() }) { Text("Cerca") }
        }
        Box(Modifier.weight(1f).padding(horizontal = 12.dp)) {
            Caricato(esito, ricarica) { rr ->
                LazyColumn {
                    item { Nota("Ogni azione fatta dalla regia, anche dall'app: accessi, comandi, avvii e arresti, regolazioni. Le password non vengono mai scritte.") }
                    if (rr.isEmpty()) item { Vuoto("Il registro è vuoto.") }
                    items(rr) { a ->
                        Column(Modifier.padding(vertical = 5.dp)) {
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                                Spia(if (a.optBoolean("ok", true)) Colori.ok else Colori.ruggine, 8)
                                Text(a.str("azione"), fontSize = 14.sp, fontWeight = FontWeight.Medium, modifier = Modifier.weight(1f))
                                Text(dataOra(a.numOrNull("ts")), color = Colori.carta3, fontSize = 12.sp)
                            }
                            val det = a.optJSONObject("dettagli")?.takeIf { it.length() > 0 }?.toString()?.take(200)
                            Text("${a.str("utente").ifBlank { "—" }} · ${a.str("ip")}" + (a.str("esito").takeIf { it.isNotBlank() }?.let { " · ${it.take(160)}" } ?: ""),
                                color = Colori.carta3, fontSize = 12.sp)
                            if (det != null) Text(det, color = Colori.carta3, fontSize = 10.sp, fontFamily = FontFamily.Monospace)
                        }
                        Divisore()
                    }
                }
            }
        }
    }
}

// ============================================================================== Mondo
@Composable
fun SchermataMondo(r: Regia) {
    var costruisci by remember { mutableStateOf(false) }
    var riarma by remember { mutableStateOf<String?>(null) }
    var wizlock by remember { mutableStateOf<Boolean?>(null) }
    var cerca by remember { mutableStateOf("") }
    var area by remember { mutableStateOf<String?>(null) }
    LaunchedEffect(Unit) { r.caricaLayout() }
    val api = r.api
    Pagina {
        Scheda("Script globali") {
            val sc = api.arr("script").oggetti()
            if (!r.apiOk) Vuoto("Il gioco non risponde.") else if (sc.isEmpty()) Vuoto("Nessuno script globale.")
            sc.forEach { x -> RigaScript(x) { riarma = x.str("chiave") } }
        }
        Scheda("Wizlock") {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("Con il wizlock attivo entra solo lo staff.", color = Colori.carta2, fontSize = 14.sp, modifier = Modifier.weight(1f))
                Etichetta(if (api.optBoolean("wizlock")) "attivo" else "spento", if (api.optBoolean("wizlock")) Colori.ambra else Colori.ok)
            }
            OutlinedButton(onClick = { wizlock = !api.optBoolean("wizlock") }, enabled = r.apiOk) { Text(if (api.optBoolean("wizlock")) "Togli il wizlock" else "Attiva il wizlock") }
        }
        Scheda("Costruzione del mondo") {
            Nota("COSTRUISCIMONDO riallinea il mondo vivo con i file del mondo (stanze, uscite, PNG, testi inglesi), dopo un aggiornamento che tocca il mondo. Può durare qualche minuto.")
            Button(onClick = { costruisci = true }, enabled = r.apiOk && !r.costruendo, colors = ButtonDefaults.buttonColors(containerColor = Colori.ruggine)) {
                Text(if (r.costruendo) "Costruzione in corso…" else "Lancia COSTRUISCIMONDO")
            }
            if (r.costruendo) LinearProgressIndicator(Modifier.fillMaxWidth())
            r.riepilogoCostruzione?.let { Mono(it, if (it.startsWith("Errore")) Colori.ruggine else Colori.carta2) }
        }
        Scheda("Stanze") {
            Campo(cerca, { cerca = it }, "Nome (anche inglese) o numero")
            val l = r.layout
            if (l == null) Box(Modifier.fillMaxWidth().padding(16.dp), Alignment.Center) { CircularProgressIndicator() }
            else {
                val aree = l.arr("aree").oggetti()
                Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    FilterChip(selected = area == null, onClick = { area = null }, label = { Text("Tutte") })
                    aree.forEach { a -> FilterChip(selected = area == a.str("id"), onClick = { area = a.str("id") }, label = { Text(a.str("nome")) }) }
                }
                val q = cerca.trim().lowercase().removePrefix("#")
                val trovate = aree.filter { area == null || it.str("id") == area }.flatMap { a -> a.arr("stanze").oggetti().map { it to a.str("nome") } }
                    .filter { (s, _) -> q.isEmpty() || s.optInt("id").toString() == q || pulisci(s.str("nome")).lowercase().contains(q) || pulisci(s.str("nome_en")).lowercase().contains(q) }
                trovate.take(100).forEach { (s, an) ->
                    VoceElenco(pulisci(s.str("nome")), "#${s.optInt("id")} · $an" + (pulisci(s.str("nome_en")).takeIf { it.isNotBlank() }?.let { " · $it" } ?: ""), righe = 1,
                        destra = { if (s.optInt("npc") > 0) Etichetta("${s.optInt("npc")} PNG", Colori.ottone) },
                        onClick = { r.apriStanza(s.optInt("id"), pulisci(s.str("nome"))) })
                }
                Nota("${trovate.size} stanze${if (trovate.size > 100) " (le prime 100)" else ""}.")
            }
        }
    }
    if (costruisci) Conferma("COSTRUISCIMONDO", "Riallinea il mondo vivo con i file del mondo (stanze, uscite, PNG, testi inglesi). Può durare qualche minuto e i giocatori possono notare dei movimenti.",
        "Costruisci", pericolosa = true, onSi = { costruisci = false; r.costruisciMondo() }, onNo = { costruisci = false })
    riarma?.let { k -> Conferma("Riarmare lo script?", k, "Riarma", onSi = { riarma = null; r.azione(JSONObject().put("tipo", "riarma_script").put("chiave", k)) }, onNo = { riarma = null }) }
    wizlock?.let { att ->
        Conferma(if (att) "Attivare il wizlock?" else "Togliere il wizlock?", if (att) "Solo lo staff potrà entrare nel gioco." else "Tutti potranno di nuovo entrare.",
            if (att) "Attiva" else "Togli", pericolosa = att, onSi = { wizlock = null; r.azione(JSONObject().put("tipo", "wizlock").put("attivo", att)) }, onNo = { wizlock = null })
    }
}

// ============================================================================== Impostazioni
@Composable
fun SchermataImpostazioni(r: Regia) {
    val p = r.pannello!!
    val ctx = LocalContext.current
    var giro by remember { mutableIntStateOf(0) }
    val (esito, ricarica) = rememberCarica(p, giro) { p.oggetto("/api/impostazioni") }
    var notifiche by remember { mutableStateOf(Sentinella.attivata(ctx)) }
    // Audit del 15 dicembre 2026 (APP-12): con il permesso negato l'interruttore restava acceso e non
    // partiva niente. Il permesso si ricontrolla a ogni ritorno nell'app (dalle impostazioni di Android).
    var permessoOk by remember { mutableStateOf(Sentinella.permessoNotifiche(ctx)) }
    androidx.lifecycle.compose.LifecycleResumeEffect(Unit) {
        permessoOk = Sentinella.permessoNotifiche(ctx)
        if (permessoOk && notifiche && !r.dimostrazione) Sentinella.attiva(ctx, true)
        onPauseOrDispose {}
    }
    var esci by rememberSaveable { mutableStateOf(false) }
    var salva by rememberSaveable { mutableStateOf<Pair<String, Int>?>(null) }
    val permesso = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { ok ->
        permessoOk = ok
        if (ok) { notifiche = true; Sentinella.attiva(ctx, true) }
    }

    Pagina {
        Caricato(esito, ricarica) { i ->
            Scheda("La regia") {
                val lim = i.obj("limiti")
                listOf(Triple("attesa_spegnimento_s", "Attesa prima di fermare o ricaricare", "Secondi di preavviso ai giocatori (si sceglie anche volta per volta)"),
                    Triple("campionamento_s", "Campionamento della telemetria", "Ogni quanti secondi la regia prende un campione")).forEach { (k, t, sotto) ->
                    var v by remember(i) { mutableStateOf(i.optInt(k).toString()) }
                    val l = lim.optJSONArray(k)
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Column(Modifier.weight(1f)) {
                            Text(t, fontSize = 14.sp)
                            Text(sotto + (l?.let { " (${it.optInt(0)}–${it.optInt(1)} s)" } ?: ""), color = Colori.carta3, fontSize = 11.sp)
                        }
                        OutlinedTextField(v, { v = it.filter(Char::isDigit).take(4) }, singleLine = true, modifier = Modifier.width(96.dp),
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number))
                        TextButton(onClick = { salva = k to v.toInt() }, enabled = v.isNotBlank() && v != i.optInt(k).toString() &&
                            (l == null || v.toInt() in l.optInt(0)..l.optInt(1))) { Text("Salva") }
                    }
                }
                Divisore()
                Valore("Versione", i.str("versione"))
                Valore("Utente", i.str("utente"))
                Valore("API di regia", i.str("api"))
                Valore("Cartella del gioco", i.str("gioco_dir"))
                Valore("Interruttore motore", i.str("interruttore_motore").ifBlank { "—" })
                Valore("Sessioni della regia", num(i.numOrNull("sessioni_attive")))
                Nota("La password della regia si cambia dalla pagina web (Impostazioni): cambiandola si chiudono le altre sessioni, anche quella dell'app, che chiederà di nuovo la password.")
            }
        }
        Scheda("App") {
            Interruttore("Notifiche", "Ogni 15 minuti controlla il gioco: avvisa se si accende, si spegne o va giù, se entra qualcuno e degli eventi importanti (morti, PK, errori, nuovi account)",
                notifiche && permessoOk) { si ->
                if (si && Build.VERSION.SDK_INT >= 33 && ContextCompat.checkSelfPermission(ctx, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED)
                    permesso.launch(Manifest.permission.POST_NOTIFICATIONS)
                else { notifiche = si; Sentinella.attiva(ctx, si) }
            }
            if (notifiche && !permessoOk) {
                Nota(T("Android non dà il permesso per le notifiche: nessun avviso può uscire. Concedilo dalle impostazioni dell'app.",
                    "Android has not granted the notification permission: no alert can be shown. Grant it in the app settings."), Colori.ambra)
                OutlinedButton(onClick = {
                    ctx.startActivity(android.content.Intent(android.provider.Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                        .putExtra(android.provider.Settings.EXTRA_APP_PACKAGE, ctx.packageName))
                }) { Text(T("Impostazioni di Android", "Android settings")) }
            }
            Valore("Indirizzo", r.pannello?.base ?: "—")
            Nota("Per cambiare indirizzo: esci e rientra. La password è cifrata con una chiave del Keystore di Android e non lascia il telefono.")
            Valore("Versione dell'app", BuildConfig.VERSION_NAME)
            OutlinedButton(onClick = { esci = true }, colors = ButtonDefaults.outlinedButtonColors(contentColor = Colori.ruggine), modifier = Modifier.fillMaxWidth()) {
                Text(if (r.dimostrazione) "Chiudi la dimostrazione" else "Esci e dimentica la password")
            }
        }
    }
    salva?.let { (k, v) ->
        Conferma("Salvare?", "${if (k == "campionamento_s") "Campionamento" else "Attesa predefinita"}: $v secondi.", "Salva",
            onSi = { salva = null; r.invia("/api/impostazioni", JSONObject().put(k, v)) { giro++ } }, onNo = { salva = null })
    }
    if (esci) Conferma(if (r.dimostrazione) "Chiudere la dimostrazione?" else "Uscire?",
        if (r.dimostrazione) "Si torna alla schermata di accesso." else "La password viene cancellata dal telefono; le notifiche si fermano finché non rientri." +
            T(" Si cancellano anche la cronologia dei comandi e i nomi dei connessi visti dalle notifiche.",
                " The command history and the names seen by the notifications are deleted too."),
        // Audit del 15 dicembre 2026 (APP-5): l'uscita ferma la Sentinella senza spegnere le notifiche
        // (Regia.esci), così al rientro ripartono da sole
        "Esci", onSi = { esci = false; r.esci() }, onNo = { esci = false })
}
