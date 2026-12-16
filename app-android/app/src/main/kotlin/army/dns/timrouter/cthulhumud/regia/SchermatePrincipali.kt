@file:OptIn(ExperimentalLayoutApi::class)

package army.dns.timrouter.cthulhumud.regia

import androidx.core.content.edit
import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.delay
import org.json.JSONArray
import org.json.JSONObject

// ============================================================================== Panoramica
@Composable
fun SchermataPanoramica(r: Regia) {
    val p = r.pannello!!
    val s = r.stato
    // Audit del 15 dicembre 2026 (APP-9): testi e finestre aperte restano anche se l'attività viene ricreata
    var chiedi by rememberSaveable { mutableStateOf<String?>(null) }        // avvia, reload, riavvia, ferma
    var annulla by rememberSaveable { mutableStateOf(false) }
    var wizlock by rememberSaveable { mutableStateOf<Boolean?>(null) }
    var riarma by rememberSaveable { mutableStateOf<String?>(null) }
    var annuncio by rememberSaveable { mutableStateOf(false) }
    var testoIt by rememberSaveable { mutableStateOf("") }
    var testoEn by rememberSaveable { mutableStateOf("") }
    var sessioni by remember { mutableStateOf<List<JSONObject>>(emptyList()) }
    var mini by remember { mutableStateOf<JSONObject?>(null) }
    var attesaPredefinita by remember { mutableIntStateOf(60) }

    LaunchedEffect(p) { try { attesaPredefinita = p.oggetto("/api/impostazioni").optInt("attesa_spegnimento_s", 60) } catch (_: Exception) {} }
    OgniTanto(10_000, p, r.connessi, r.inAttesa, r.apiOk) { sessioni = if (r.apiOk && r.connessi + r.inAttesa > 0) p.elenco("/api/sessioni").oggetti() else emptyList() }
    OgniTanto(60_000, p) { mini = p.oggetto("/api/telemetria", mapOf("periodo" to "2h")) }

    Pagina {
        if (s == null) { Box(Modifier.fillMaxWidth().padding(40.dp), Alignment.Center) { CircularProgressIndicator() }; return@Pagina }
        val api = r.api
        val st = infoStato(s)

        // --- strisce: regia irraggiungibile, motore spento, operazione in corso, ultima operazione fallita
        // Audit del 15 dicembre 2026 (APP-16): i numeri qui sotto sono quelli dell'ultimo stato buono
        if (r.statoVecchio) Striscia(Colori.carta3, T("La regia non risponde", "The admin panel is not answering"),
            T("I dati qui sotto sono dell'ultimo stato ricevuto, alle ${quando(r.statoAlle)}. Riprovo da solo, sempre più di rado.",
                "The data below is from the last state received, at ${quando(r.statoAlle)}. Retrying on my own, less and less often."))
        if (s.optBoolean("motore_spento")) Striscia(Colori.ruggine, "Interruttore motore spento.",
            "CthulhuMUD è stato spento di proposito dalla landing di Balthasar: la regia non lo avvia. Si riaccende con «servizio accendi cthulhumud».")
        s.optJSONObject("in_corso")?.let { c ->
            var ora by remember { mutableDoubleStateOf(adesso()) }
            LaunchedEffect(c.optLong("scade")) { while (true) { ora = adesso(); delay(1000) } }
            val resta = (c.optDouble("scade") - ora).coerceAtLeast(0.0)
            Striscia(Colori.ambra, "${Regia.NOMI_AZIONE[c.str("azione")] ?: c.str("azione")} in corso",
                if (c.str("fase") == "attesa") "Si procede fra ${durata(resta)}: i giocatori sono stati avvisati." else "Esecuzione…") {
                if (c.str("fase") == "attesa") OutlinedButton(onClick = { annulla = true }, colors = ButtonDefaults.outlinedButtonColors(contentColor = Colori.ruggine)) { Text("Annulla") }
            }
        } ?: s.optJSONObject("ultima_azione")?.takeIf { !it.optBoolean("ok") && adesso() - it.optDouble("ts") < 600 && it.str("testo") != "annullato" }?.let { u ->
            Striscia(Colori.ruggine, "${Regia.NOMI_AZIONE[u.str("azione")] ?: u.str("azione")}: non riuscito", u.str("testo").takeLast(300))
        }

        // --- il gioco
        Scheda("Il gioco") {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Spia(st.colore, 14)
                Text(st.etichetta, fontSize = 25.sp, fontFamily = Serif, fontWeight = FontWeight.SemiBold, color = st.colore, modifier = Modifier.weight(1f))
            }
            val avviato = s.numOrNull("avviato")
            Valore("Da", if (s.optBoolean("acceso") && avviato != null) "${durata(adesso() - avviato)} (${dataOra(avviato)})" else "—")
            Valore("Ora di gioco", api.str("ora_di_gioco").takeIf { it.isNotBlank() }?.let { it + (api.str("luna").takeIf { l -> l.isNotBlank() }?.let { l -> " · luna $l" } ?: "") } ?: "—")
            Valore("Commit", api.str("commit").ifBlank { "—" })
            Valore("Evennia", api.str("versione_evennia").ifBlank { "—" })
            if (r.apiOk) Row(verticalAlignment = Alignment.CenterVertically) {
                Text("Wizlock", color = Colori.carta3, fontSize = 14.sp, modifier = Modifier.weight(0.42f))
                Row(Modifier.weight(0.58f), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Etichetta(if (api.optBoolean("wizlock")) "attivo" else "spento", if (api.optBoolean("wizlock")) Colori.ambra else Colori.carta3)
                    TextButton(onClick = { wizlock = !api.optBoolean("wizlock") }, contentPadding = PaddingValues(horizontal = 8.dp)) {
                        Text(if (api.optBoolean("wizlock")) "Togli" else "Attiva", fontSize = 13.sp)
                    }
                }
            }
            // APP-19: il newlock (nuovi account chiusi) si vedeva solo nella pagina web
            if (r.apiOk && api.optBoolean("newlock")) Valore(T("Nuovi account", "New accounts"), T("chiusi (newlock)", "closed (newlock)"), Colori.ambra)
            if (s.optBoolean("acceso") && !r.apiOk && s.str("api_errore").isNotBlank()) Nota("API: ${s.str("api_errore")}", Colori.ambra)
            val occupato = s.optJSONObject("in_corso") != null
            val acceso = s.optBoolean("acceso")
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp), modifier = Modifier.fillMaxWidth().padding(top = 4.dp)) {
                Button(onClick = { chiedi = "avvia" }, enabled = !occupato && !acceso && !s.optBoolean("motore_spento"), modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 4.dp)) { Text("Avvia", maxLines = 1) }
                OutlinedButton(onClick = { chiedi = "reload" }, enabled = !occupato && acceso, modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 4.dp)) { Text("Reload", maxLines = 1) }
                OutlinedButton(onClick = { chiedi = "riavvia" }, enabled = !occupato && acceso, modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 4.dp)) { Text("Riavvia", maxLines = 1) }
                OutlinedButton(onClick = { chiedi = "ferma" }, enabled = !occupato && acceso, modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(horizontal = 4.dp), colors = ButtonDefaults.outlinedButtonColors(contentColor = Colori.ruggine)) { Text("Ferma", maxLines = 1) }
            }
        }

        // --- connessi
        val cl = api.obj("connessi_lingue")
        Scheda("Connessi ora", azione = { TextButton(onClick = { r.vai(Sezione.Giocatori) }) { Text("Tutti") } }) {
            Row(verticalAlignment = Alignment.Bottom, horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                // APP-14: si contano solo le sessioni entrate con un account
                Text(if (r.apiOk) num(r.connessi) else "—", fontFamily = Serif, fontSize = 34.sp, fontWeight = FontWeight.SemiBold, color = Colori.ottoneChiaro)
                Text(if (r.connessi == 1) "connesso" else "connessi", color = Colori.carta3, fontSize = 13.sp, modifier = Modifier.padding(bottom = 7.dp))
                Spacer(Modifier.weight(1f))
                Row(Modifier.padding(bottom = 8.dp), horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
                    Lingua("it"); Text(num(cl.optInt("it")), fontSize = 14.sp); Spacer(Modifier.width(6.dp)); Lingua("en"); Text(num(cl.optInt("en")), fontSize = 14.sp)
                }
            }
            if (!r.apiOk) Vuoto("Il gioco non risponde.")
            else if (sessioni.isEmpty()) Vuoto(if (r.connessi + r.inAttesa > 0) "Carico…" else "Nessuno è connesso. Arkham dorme.")
            sessioni.sortedBy { it.str("personaggio").ifBlank { it.str("account") } }.take(12).forEach { x ->
                // Audit del 15 dicembre 2026 (APP-14): chi è fermo alla schermata d'ingresso aveva il titolo vuoto
                if (!autenticata(x)) VoceElenco(T("In attesa di accesso", "Waiting at login"),
                    x.str("indirizzo").ifBlank { "—" } + " · " + x.str("protocollo").ifBlank { "?" }, righe = 1,
                    onClick = { r.vai(Sezione.Giocatori) })
                else VoceElenco(x.str("personaggio").ifBlank { x.str("account") },
                    pulisci(x.str("stanza")).ifBlank { "—" } + (x.numOrNull("inattivo_s")?.takeIf { it > 300 }?.let { " · inattivo ${durata(it)}" } ?: ""),
                    sinistra = { Lingua(x.str("lingua")) },
                    righe = 1,
                    onClick = x.intOrNull("personaggio_id")?.let { id -> { r.apriPersonaggio(id, x.str("personaggio")) } })
            }
        }

        // --- il mondo
        Scheda("Il mondo") {
            fun v(k: String) = if (r.apiOk) num(api.optInt(k)) else "—"
            Tessere(listOf(Triple("Account", v("account"), null), Triple("Personaggi", v("personaggi"), null), Triple("Stanze", v("stanze"), null),
                Triple("Uscite", v("uscite"), null), Triple("PNG", v("npc"), null), Triple("Mostri vivi", v("mostri_vivi"), null),
                Triple("Oggetti", v("oggetti"), null)))
        }

        // --- risorse
        val h = s.obj("host"); val srv = s.optJSONObject("server"); val por = s.optJSONObject("portal")
        val memTot = h.numOrNull("mem_totale")?.let { it / 1048576 }
        Scheda("Risorse") {
            Misura("Server · CPU", srv?.let { perc(it.numOrNull("cpu")) } ?: "spento", srv?.numOrNull("cpu"))
            Misura("Server · RAM", srv?.let { mib(it.numOrNull("rss")) } ?: "—", if (srv != null && memTot != null) 100 * (srv.numOrNull("rss") ?: 0.0) / memTot else 0.0)
            Misura("Portal · CPU", por?.let { perc(it.numOrNull("cpu")) } ?: "spento", por?.numOrNull("cpu"))
            Misura("Portal · RAM", por?.let { mib(it.numOrNull("rss")) } ?: "—", if (por != null && memTot != null) 100 * (por.numOrNull("rss") ?: 0.0) / memTot else 0.0)
            Misura("Balthasar · CPU", perc(h.numOrNull("cpu")), h.numOrNull("cpu"))
            Misura("Memoria", if (h.has("mem_totale")) "${byte(h.numOrNull("mem_usata"))} · ${perc(h.numOrNull("mem"))}" else perc(h.numOrNull("mem")), h.numOrNull("mem"))
            Misura("Disco", perc(h.numOrNull("disco")), h.numOrNull("disco"))
            val carico = h.optJSONArray("carico")?.numeri()
            val cpuN = h.numOrNull("cpu_n")
            Misura("Carico", carico?.let { "${num(it.getOrNull(0), 2)} · ${num(it.getOrNull(2), 2)}" } ?: "—",
                if (carico?.getOrNull(0) != null && cpuN != null) 100 * carico[0]!! / cpuN else 0.0)
        }

        // --- ultime due ore
        mini?.let { m ->
            val ser = m.obj("serie")
            Scheda("Ultime due ore", azione = { TextButton(onClick = { r.vai(Sezione.Telemetria) }) { Text("Telemetria") } }) {
                listOf(Triple("Connessi", "connessi", Colori.s1), Triple("CPU del server", "cpu_server", Colori.s2), Triple("RAM del server", "rss_server", Colori.s4)).forEach { (n, k, c) ->
                    val vv = ser.arr(k).numeri()
                    val ultimo = vv.lastOrNull { it != null }
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        Text(n, color = Colori.carta3, fontSize = 13.sp, modifier = Modifier.width(110.dp))
                        Scintilla(vv, c, Modifier.weight(1f))
                        Text(when (k) { "cpu_server" -> perc(ultimo); "rss_server" -> mib(ultimo); else -> num(ultimo) }, fontSize = 13.sp,
                            fontWeight = FontWeight.SemiBold, modifier = Modifier.width(72.dp), maxLines = 1)
                    }
                }
                if (m.arr("ts").length() == 0) Nota("I campioni arrivano ogni mezzo minuto.")
            }
        }

        // --- ultimi eventi
        Scheda("Ultimi eventi", azione = { TextButton(onClick = { r.vai(Sezione.Eventi) }) { Text("Registro") } }) {
            if (r.eventi.isEmpty()) Vuoto("Nessun evento registrato.")
            r.eventi.take(12).forEach { e -> RigaEvento(e) }
        }

        // --- annuncio a tutti
        Scheda("Annuncio a tutti") {
            Nota("Ognuno lo legge nella sua lingua; senza testo inglese, arriva a tutti quello italiano.")
            Campo(testoIt, { testoIt = it.take(500) }, "Italiano", righe = 2)
            Campo(testoEn, { testoEn = it.take(500) }, "Inglese (facoltativo)", righe = 2)
            Button(onClick = { annuncio = true }, enabled = r.apiOk && testoIt.isNotBlank(), modifier = Modifier.fillMaxWidth()) { Text("Annuncia a tutti") }
        }

        // --- battito degli script
        Scheda("Battito degli script globali") {
            val sc = api.arr("script").oggetti()
            if (!r.apiOk) Vuoto("Il gioco non risponde.") else if (sc.isEmpty()) Vuoto("Nessuno script globale.")
            sc.forEach { x -> RigaScript(x) { riarma = x.str("chiave") } }
        }
    }

    // --- finestre di conferma
    chiedi?.let { a -> DialogoGioco(r, a, attesaPredefinita) { chiedi = null } }
    if (annulla) Conferma("Annullare l'operazione?", "I giocatori ricevono un contrordine.", "Annulla l'operazione",
        onSi = { annulla = false; r.annullaGioco() }, onNo = { annulla = false })
    wizlock?.let { att ->
        Conferma(if (att) "Attivare il wizlock?" else "Togliere il wizlock?", if (att) "Solo lo staff potrà entrare nel gioco." else "Tutti potranno di nuovo entrare.",
            if (att) "Attiva" else "Togli", pericolosa = att,
            onSi = { wizlock = null; r.azione(JSONObject().put("tipo", "wizlock").put("attivo", att)) }, onNo = { wizlock = null })
    }
    riarma?.let { k ->
        Conferma("Riarmare lo script?", k, "Riarma", onSi = { riarma = null; r.azione(JSONObject().put("tipo", "riarma_script").put("chiave", k)) }, onNo = { riarma = null })
    }
    if (annuncio) Conferma("Annuncio a tutti", "«${testoIt.trim()}»" + (testoEn.trim().takeIf { it.isNotEmpty() }?.let { "\n«$it»" } ?: ""), "Annuncia",
        onSi = {
            annuncio = false
            val c = JSONObject().put("tipo", "annuncio").put("it", testoIt.trim())
            if (testoEn.isNotBlank()) c.put("en", testoEn.trim())
            r.azione(c, dopo = { testoIt = ""; testoEn = "" })
        }, onNo = { annuncio = false })
}

@Composable
fun Striscia(colore: Color, titolo: String, testo: String?, azione: (@Composable () -> Unit)? = null) {
    Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(8.dp)).background(colore.copy(alpha = 0.13f)).border(1.dp, colore.copy(alpha = 0.6f), RoundedCornerShape(8.dp)).padding(12.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Column(Modifier.weight(1f)) {
            Text(titolo, color = colore, fontWeight = FontWeight.Bold, fontSize = 14.sp)
            if (!testo.isNullOrBlank()) Text(testo, color = Colori.carta2, fontSize = 13.sp)
        }
        azione?.invoke()
    }
}

@Composable
fun RigaScript(x: JSONObject, riarma: () -> Unit) {
    val attivo = x.optBoolean("attivo")
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.padding(vertical = 3.dp)) {
        Spia(if (attivo) Colori.ok else Colori.ruggine, 9)
        Column(Modifier.weight(1f)) {
            Text(x.str("chiave"), fontFamily = FontFamily.Monospace, fontSize = 13.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
            Text("ogni ${durata(x.numOrNull("intervallo"))}" +
                (if (attivo) x.numOrNull("prossimo_s")?.let { " · prossimo fra ${durata(it)}" }.orEmpty() else " · fermo") +
                (x.intOrNull("ripetizioni")?.let { " · ancora $it" } ?: ""), color = Colori.carta3, fontSize = 11.sp)
        }
        if (!attivo) OutlinedButton(onClick = riarma, contentPadding = PaddingValues(horizontal = 12.dp)) { Text("Riarma") }
    }
}

/** Colore del tipo di evento, come le etichette del registro nella pagina web. */
fun coloreEvento(tipo: String): Color = when (tipo) {
    "accesso", "nuovo_account", "nuovo_personaggio" -> Colori.ok
    "uscita" -> Colori.carta3
    "morte", "pk", "errore", "accesso_fallito" -> Colori.ruggine
    "livello", "remort" -> Colori.ottoneChiaro
    "uccisione" -> Colori.ambra
    "admin" -> Colori.s4
    "server" -> Colori.verderame
    else -> Colori.carta2
}

@Composable
fun RigaEvento(e: JSONObject, conData: Boolean = false) {
    val tipo = e.str("tipo")
    Row(verticalAlignment = Alignment.Top, horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.padding(vertical = 2.dp)) {
        Text(if (conData) giornoOra(e.numOrNull("ts")) else quando(e.numOrNull("ts")), color = Colori.carta3, fontSize = 12.sp, fontFamily = FontFamily.Monospace,
            modifier = Modifier.width(if (conData) 96.dp else 44.dp), maxLines = 1)
        Text(tipo.replace('_', ' '), color = coloreEvento(tipo), fontSize = 11.sp, fontWeight = FontWeight.SemiBold, maxLines = 1,
            modifier = Modifier.width(78.dp).padding(top = 1.dp), overflow = TextOverflow.Ellipsis)
        Text(pulisci(e.str("testo")), fontSize = 13.sp, color = Colori.carta, modifier = Modifier.weight(1f))
    }
}

private val PREAVVISI = listOf(0, 10, 30, 60, 120, 300, 600)

/** Avvio, reload, riavvio e arresto del gioco, con l'avviso ai giocatori e il preavviso scelto. */
@Composable
fun DialogoGioco(r: Regia, azione: String, attesaPredefinita: Int, chiudi: () -> Unit) {
    if (azione == "avvia") {
        Conferma("Avviare il gioco?", "Lancia «evennia start» nella cartella del gioco.", "Avvia", onSi = { chiudi(); r.gioco("avvia") }, onNo = chiudi)
        return
    }
    var attesa by rememberSaveable { mutableIntStateOf(if (r.connessi > 0) attesaPredefinita else 0) }
    var avvisa by rememberSaveable { mutableStateOf(true) }
    var extraIt by rememberSaveable { mutableStateOf("") }
    var extraEn by rememberSaveable { mutableStateOf("") }
    val nome = Regia.NOMI_AZIONE[azione] ?: azione
    Conferma("$nome del gioco", when (azione) {
        "ferma" -> "Spegne server e portal: tutti i giocatori vengono disconnessi."
        "reload" -> "Ricarica il codice del server: i giocatori restano connessi."
        else -> "Ferma e riaccende server e portal (evennia reboot): tutti vengono disconnessi per qualche istante."
    } + if (r.connessi > 0) " Ora ci sono ${r.connessi} connessi." else " Ora non c'è nessuno.",
        when (azione) { "ferma" -> "Ferma"; "reload" -> "Ricarica"; else -> "Riavvia" }, pericolosa = azione != "reload", onSi = { chiudi(); r.gioco(azione, attesa, avvisa, extraIt.trim(), extraEn.trim()) }, onNo = chiudi) {
        Interruttore("Avvisa prima i giocatori", "In italiano e in inglese, con un secondo avviso a 10 secondi", avvisa) { avvisa = it }
        Text("Preavviso", color = Colori.carta3, fontSize = 13.sp)
        FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            (PREAVVISI + attesaPredefinita).distinct().sorted().forEach { a ->
                FilterChip(selected = attesa == a, onClick = { attesa = a }, label = { Text(if (a == 0) "subito" else durata(a.toDouble())) })
            }
        }
        if (avvisa) {
            Campo(extraIt, { extraIt = it.take(300) }, "Aggiunta all'avviso, italiano", segnaposto = "Torniamo fra dieci minuti.")
            Campo(extraEn, { extraEn = it.take(300) }, "Aggiunta all'avviso, inglese", segnaposto = "Back in ten minutes.")
        }
    }
}

// ============================================================================== Console
/** Comandi che solo guardano: si eseguono senza conferma. Tutti gli altri la chiedono. */
private val SOLO_LETTURA = setOf("who", "look", "l", "examine", "ex", "find", "locate", "help", "about", "time", "objects", "stats",
    "serverload", "server", "service", "tasks", "channels", "sessions", "accounts", "listaccounts", "version", "mudinfo", "score", "inventory", "i", "where")
private val SCORCIATOIE = listOf("who", "look", "@find ", "examine #", "@serverload", "@objects", "@tasks", "help ")

/**
 * La cronologia dei comandi della Console. Audit del 15 dicembre 2026 (APP-17): era in chiaro nelle
 * preferenze (console.xml) e restava dopo l'uscita; ora è cifrata con la chiave del Keystore, come
 * la password, e «Esci» la cancella. Quella vecchia in chiaro si cifra al primo uso.
 */
object StoriaComandi {
    private const val PREF = "console"

    fun leggi(ctx: Context): List<String> {
        val p = ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE)
        p.getString("storia", null)?.let { vecchia ->
            val l = try { JSONArray(vecchia).stringhe() } catch (_: Exception) { emptyList() }
            p.edit { remove("storia") }
            salva(ctx, l)
            return l
        }
        val cif = p.getString("storia_cifrata", null) ?: return emptyList()
        return Credenziali.decifraTesto(cif)?.let { try { JSONArray(it).stringhe() } catch (_: Exception) { null } } ?: emptyList()
    }

    fun salva(ctx: Context, s: List<String>) {
        try {
            ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE).edit { this
                .putString("storia_cifrata", Credenziali.cifraTesto(JSONArray(s.take(40)).toString())) }
        } catch (_: Exception) {}
    }

    fun cancella(ctx: Context) { ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE).edit { clear() } }
}

/** Classe di una riga di log, come console.js: errore, avviso, portal. */
private fun coloreRiga(rg: RigaLog): Color = when {
    rg.fonte == "io" -> Colori.ottoneChiaro
    rg.fonte == "risposta" -> Colori.carta
    rg.fonte == "errore" -> Colori.ruggine
    Regex("Traceback|\\[EE]|ERROR|Error:|Exception").containsMatchIn(rg.testo) -> Color(0xFFF2A08C)
    Regex("\\[WW]|WARNING|Warning").containsMatchIn(rg.testo) -> Colori.ambra
    rg.fonte == "portal" -> Color(0xFF8FC9BF)
    else -> Colori.carta2
}

@Composable
fun SchermataConsole(r: Regia) {
    val ctx = LocalContext.current
    // APP-9: comando scritto, filtri e conferma aperta restano anche se l'attività viene ricreata
    var comando by rememberSaveable { mutableStateOf("") }
    var filtro by rememberSaveable { mutableStateOf("") }
    var fonte by rememberSaveable { mutableStateOf("tutti") }
    var segui by rememberSaveable { mutableStateOf(true) }
    var aCapo by rememberSaveable { mutableStateOf(true) }
    var storia by remember { mutableStateOf(StoriaComandi.leggi(ctx)) }
    var chiedi by rememberSaveable { mutableStateOf<String?>(null) }
    val lista = rememberLazyListState()
    val righe = r.log.filter { rg ->
        (fonte == "tutti" || rg.fonte == fonte || (fonte == "comandi" && rg.fonte in setOf("io", "risposta", "errore"))) &&
            (filtro.isBlank() || rg.testo.contains(filtro, true))
    }.takeLast(1500)
    LaunchedEffect(righe.size, segui) { if (segui && righe.isNotEmpty()) lista.scrollToItem(righe.size - 1) }

    fun manda(c: String) {
        r.comando(c)
        storia = (listOf(c) + storia.filter { it != c }).take(40); StoriaComandi.salva(ctx, storia)
        comando = ""; segui = true
    }
    fun invia() {
        val c = comando.trim()
        if (c.isEmpty()) return
        if (c.split(" ")[0].lowercase().trimStart('@', '+') !in SOLO_LETTURA) { chiedi = c; return }
        manda(c)
    }

    // Audit del 15 dicembre 2026 (APP-9): in orizzontale filtro e scelte stanno su una riga sola e i
    // suggerimenti si nascondono: prima il log restava alto zero.
    val orizzontale = orizzontale()
    val chips: @Composable () -> Unit = {
        listOf("tutti" to "Server e portal", "server" to "Solo server", "portal" to "Solo portal", "comandi" to "Comandi").forEach { (k, n) ->
            FilterChip(selected = fonte == k, onClick = { fonte = k }, label = { Text(n) })
        }
        // Audit del 15 dicembre 2026 (APP-20): le tabelle (who, @objects) andavano a capo in tre righe per
        // riga; senza «a capo» il log scorre anche in orizzontale.
        FilterChip(selected = aCapo, onClick = { aCapo = !aCapo }, label = { Text(T("A capo", "Wrap")) })
    }
    Column(Modifier.fillMaxSize().imePadding()) {
        Row(Modifier.padding(horizontal = 12.dp, vertical = if (orizzontale) 2.dp else 6.dp).then(if (orizzontale) Modifier.horizontalScroll(rememberScrollState()) else Modifier),
            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(filtro, { filtro = it }, placeholder = { Text("Filtra (Traceback, un nome…)") }, singleLine = true,
                modifier = (if (orizzontale) Modifier.width(280.dp) else Modifier.weight(1f)).height(52.dp),
                textStyle = LocalTextStyle.current.copy(fontSize = 14.sp))
            FilterChip(selected = segui, onClick = { segui = !segui }, label = { Icon(painterResource(R.drawable.ic_freccia_giu), "Segui le righe nuove") })
            if (orizzontale) chips()
        }
        if (!orizzontale) Row(Modifier.horizontalScroll(rememberScrollState()).padding(horizontal = 12.dp), horizontalArrangement = Arrangement.spacedBy(6.dp)) { chips() }
        val orizz = rememberScrollState()
        LazyColumn(
            state = lista,
            modifier = Modifier.weight(1f).fillMaxWidth().padding(horizontal = 8.dp, vertical = 6.dp).clip(RoundedCornerShape(8.dp))
                .background(Color(0xFF0D0B08)).border(1.dp, Colori.bordo, RoundedCornerShape(8.dp)).padding(8.dp)
                .then(if (aCapo) Modifier else Modifier.horizontalScroll(orizz))
        ) {
            if (righe.isEmpty()) item { Mono(if (r.log.isEmpty()) "Il log è vuoto: il gioco è spento o non ha ancora scritto niente." else "Nessuna riga corrisponde al filtro.", Colori.carta3) }
            items(righe, key = { it.chiave }) { rg ->
                Text(buildAnnotatedString {
                    if (fonte == "tutti" && rg.fonte in setOf("server", "portal")) withStyle(SpanStyle(color = Colori.ottoneScuro)) { append(if (rg.fonte == "portal") "P " else "S ") }
                    withStyle(SpanStyle(color = coloreRiga(rg), fontWeight = if (rg.fonte == "io") FontWeight.Bold else FontWeight.Normal)) { append(rg.testo) }
                }, fontFamily = FontFamily.Monospace, fontSize = 11.sp, lineHeight = 14.sp, softWrap = aCapo, modifier = Modifier.padding(vertical = 1.dp))
            }
        }
        if (!orizzontale) Row(Modifier.horizontalScroll(rememberScrollState()).padding(horizontal = 8.dp, vertical = 2.dp), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            (storia.take(6) + SCORCIATOIE.filter { it !in storia }).forEach { c ->
                AssistChip(onClick = { comando = c }, label = { Text(c.trim(), fontFamily = FontFamily.Monospace, fontSize = 12.sp) })
            }
        }
        Row(Modifier.padding(horizontal = 8.dp, vertical = if (orizzontale) 2.dp else 6.dp), verticalAlignment = Alignment.CenterVertically) {
            OutlinedTextField(comando, { comando = it }, placeholder = { Text(if (r.apiOk) "Comando di gioco, come l'account #1" else "Il gioco non risponde") },
                enabled = r.apiOk, singleLine = true, modifier = Modifier.weight(1f),
                textStyle = LocalTextStyle.current.copy(fontFamily = FontFamily.Monospace),
                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Send, autoCorrectEnabled = false), keyboardActions = KeyboardActions(onSend = { invia() }))
            IconButton(onClick = { invia() }, enabled = r.apiOk && comando.isNotBlank()) { Icon(painterResource(R.drawable.ic_invia), "Esegui", tint = Colori.ottone) }
        }
    }
    chiedi?.let { c ->
        Conferma("Eseguire «$c»?", "Può cambiare il gioco: lo esegue l'account superuser #1. La regia rifiuta comunque py, batchcode, shutdown, reset e i comandi con editor o menu.",
            "Esegui", pericolosa = true, onSi = { manda(c); chiedi = null }, onNo = { chiedi = null })
    }
}
