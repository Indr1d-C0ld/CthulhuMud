@file:OptIn(ExperimentalLayoutApi::class, ExperimentalMaterial3Api::class)

package army.dns.timrouter.cthulhumud.regia

import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import org.json.JSONArray
import org.json.JSONObject

val PERMESSI = listOf("Player", "Helper", "Builder", "Admin", "Developer")

/**
 * Audit del 15 dicembre 2026 (APP-8): l'API manda i permessi in minuscolo («player», «developer»):
 * il confronto con «Player» metteva fra lo staff tutti gli account, e la finestra dei permessi non
 * riconosceva il livello attuale. Si confronta senza maiuscole e si parte dal livello più alto.
 */
fun staff(a: JSONObject): Boolean = a.optBoolean("superuser") || a.arr("permessi").stringhe().any { !it.equals("player", true) }

fun livelloAttuale(permessi: List<String>): String = PERMESSI.lastOrNull { p -> permessi.any { it.equals(p, true) } } ?: "Player"

/** Una sessione entrata con un account (APP-14); le risposte senza il campo contano come entrate. */
fun autenticata(s: JSONObject): Boolean = !s.has("autenticato") || s.optBoolean("autenticato")

/** Un personaggio scelto da un elenco, con la sua lingua (APP-13). */
data class PgScelto(val id: Int, val nome: String, val lingua: String)

/** Gli attributi del gioco (typeclasses/characters.py, ATTRIBUTI_BASE) con il nome italiano. */
private val ATTRIBUTI = mapOf("str" to "Forza", "int" to "Intelligenza", "wis" to "Saggezza", "dex" to "Destrezza", "con" to "Costituzione",
    "luck" to "Fortuna", "cha" to "Carisma")

/** Un valore qualunque della scheda come testo: {nome}, {id, valore}, stringa, numero. */
fun testoDi(x: Any?): String = when (x) {
    null, JSONObject.NULL -> "—"
    is JSONObject -> x.str("nome").ifBlank { x.str("id") }.let { n ->
        val v = if (x.has("valore") && !x.isNull("valore")) x.opt("valore") else if (x.has("rango") && !x.isNull("rango")) x.opt("rango") else null
        pulisci(n) + (v?.takeIf { it != true }?.let { " ($it)" } ?: "")
    }
    is JSONArray -> (0 until x.length()).joinToString(", ") { testoDi(x.opt(it)) }.ifBlank { "—" }
    else -> pulisci(x.toString())
}

fun elencoDi(x: Any?): List<String> = when (x) {
    is JSONArray -> (0 until x.length()).map { testoDi(x.opt(it)) }
    null, JSONObject.NULL -> emptyList()
    else -> listOf(testoDi(x))
}

// ============================================================================== elenco
@Composable
fun SchermataGiocatori(r: Regia) {
    var scheda by rememberSaveableInt(0)
    Column(Modifier.fillMaxSize()) {
        PrimaryTabRow(selectedTabIndex = scheda, containerColor = Colori.inchiostro, contentColor = Colori.ottoneChiaro) {
            listOf("Connessi", "Account", "Personaggi").forEachIndexed { i, t ->
                Tab(selected = scheda == i, onClick = { scheda = i }, text = { Text(t) })
            }
        }
        when (scheda) {
            0 -> ElencoConnessi(r)
            1 -> ElencoAccount(r)
            else -> ElencoPersonaggi(r)
        }
    }
}

@Composable
private fun rememberSaveableInt(v: Int) = androidx.compose.runtime.saveable.rememberSaveable { mutableIntStateOf(v) }

@Composable
private fun ElencoConnessi(r: Regia) {
    val p = r.pannello!!
    var ss by remember { mutableStateOf<Esito<List<JSONObject>>?>(null) }
    var espelli by rememberSaveable { mutableStateOf<Pair<Int, String>?>(null) }      // sessid, chi
    var motivo by rememberSaveable { mutableStateOf("") }
    OgniTanto(10_000, p) {
        ss = try { Esito.Ok(p.elenco("/api/sessioni").oggetti().sortedBy { it.optDouble("connesso_da") }) } catch (e: Exception) { if (ss is Esito.Ok) ss else Esito.Errore(e.message ?: "errore") }
    }
    Pagina {
        Caricato(ss, {}) { lista ->
            if (lista.isEmpty()) Scheda { Vuoto("Nessuno è connesso. Arkham dorme.") }
            lista.forEach { s ->
                val entrata = autenticata(s)
                val chi = s.str("personaggio").ifBlank { s.str("account") }.ifBlank { T("sessione ${s.optInt("sessid")}", "session ${s.optInt("sessid")}") }
                Scheda {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        if (entrata) Lingua(s.str("lingua")) else Etichetta(T("in attesa", "waiting"), Colori.ambra)
                        // Audit del 15 dicembre 2026 (APP-14): chi è fermo alla schermata d'ingresso
                        Text(if (!entrata) T("In attesa di accesso", "Waiting at login") else s.str("personaggio").ifBlank { "(senza personaggio)" },
                            fontFamily = Serif, fontSize = 19.sp, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
                        Text(s.str("account"), color = Colori.carta3, fontSize = 13.sp)
                    }
                    s.intOrNull("stanza_id")?.let { sid ->
                        Text(pulisci(s.str("stanza")).ifBlank { "#$sid" } + (s.str("area").takeIf { it.isNotBlank() }?.let { " · $it" } ?: ""),
                            color = Colori.ottoneChiaro, fontSize = 14.sp, modifier = Modifier.clickable { r.apriStanza(sid, pulisci(s.str("stanza"))) })
                    }
                    Text("${s.str("protocollo").ifBlank { "?" }}${s.str("client").takeIf { it.isNotBlank() }?.let { " · $it" } ?: ""} · ${s.str("indirizzo").ifBlank { "—" }}",
                        color = Colori.carta3, fontSize = 12.sp, fontFamily = FontFamily.Monospace)
                    Text("connesso da ${durata(s.numOrNull("connesso_da")?.let { adesso() - it })} · inattivo ${durata(s.numOrNull("inattivo_s"))}", color = Colori.carta3, fontSize = 12.sp)
                    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        s.intOrNull("personaggio_id")?.let { pid ->
                            OutlinedButton(onClick = { r.apriPersonaggio(pid, s.str("personaggio")) }) { Text("Scheda") }
                            OutlinedButton(onClick = { r.mostraSullaMappa(s.intOrNull("stanza_id"), pid) }) { Text("Mappa") }
                        }
                        // APP-14, APP-19: «Espelli» di una sola sessione (con sessid), come la pagina web
                        s.intOrNull("sessid")?.let { sid ->
                            OutlinedButton(onClick = { motivo = ""; espelli = sid to chi }, colors = ButtonDefaults.outlinedButtonColors(contentColor = Colori.ruggine)) { Text("Espelli") }
                        }
                    }
                }
            }
            if (lista.isNotEmpty()) Nota("${lista.size} ${if (lista.size == 1) "sessione" else "sessioni"}." + lista.count { !autenticata(it) }.takeIf { it > 0 }?.let { n ->
                T(" $n in attesa di accesso.", " $n waiting at login.") }.orEmpty())
        }
    }
    espelli?.let { (sid, chi) ->
        Conferma(T("Espellere $chi?", "Kick $chi?"), T("Si chiude questa connessione (sessione $sid), come BOOT; può rientrare.",
            "This connection (session $sid) is closed, like BOOT; they can come back."), "Espelli", pericolosa = true,
            onSi = {
                espelli = null
                r.azione(JSONObject().put("tipo", "espelli").put("sessid", sid).put("motivo", motivo.trim()))
            }, onNo = { espelli = null }) {
            Campo(motivo, { v -> motivo = v.take(200) }, "Motivo (lo vede il giocatore)")
        }
    }
}

@Composable
private fun ElencoAccount(r: Regia) {
    val p = r.pannello!!
    val (esito, ricarica) = rememberCarica(p) { p.elenco("/api/account").oggetti() }
    var cerca by remember { mutableStateOf("") }
    var filtro by remember { mutableStateOf("tutti") }
    Pagina {
        Campo(cerca, { cerca = it }, "Cerca per nome o email")
        Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            listOf("tutti" to "Tutti", "connessi" to "Connessi", "staff" to "Staff", "bannati" to "Bannati", "it" to "Italiano", "en" to "Inglese", "inattivi" to "Assenti da 30 g").forEach { (k, n) ->
                FilterChip(selected = filtro == k, onClick = { filtro = k }, label = { Text(n) })
            }
        }
        Caricato(esito, ricarica) { aa ->
            val q = cerca.trim().lowercase()
            val righe = aa.filter { a ->
                (q.isEmpty() || a.str("nome").lowercase().contains(q) || a.str("email").lowercase().contains(q)) && when (filtro) {
                    "connessi" -> a.optBoolean("connesso"); "staff" -> staff(a); "bannati" -> a.optBoolean("bannato")
                    "it", "en" -> a.str("lingua", "it") == filtro
                    "inattivi" -> (a.numOrNull("ultimo_accesso") ?: 0.0) < adesso() - 30 * 86400
                    else -> true
                }
            }.sortedWith(compareByDescending<JSONObject> { it.optBoolean("connesso") }.thenByDescending { it.optDouble("ultimo_accesso", 0.0) })
            Scheda {
                if (righe.isEmpty()) Vuoto("Nessun account corrisponde.")
                righe.forEach { a ->
                    VoceElenco(a.str("nome") + (if (a.optBoolean("superuser")) " ★" else ""),
                        listOf(a.arr("permessi").stringhe().joinToString(", ").ifBlank { "Player" },
                            a.arr("personaggi").oggetti().joinToString(", ") { it.str("nome") }.ifBlank { "nessun personaggio" },
                            if (a.optBoolean("connesso")) "connesso" else "visto ${fa(a.numOrNull("ultimo_accesso"))}").joinToString(" · "),
                        sinistra = { Lingua(a.str("lingua", "it")) },
                        destra = { if (a.optBoolean("bannato")) Etichetta("bannato", Colori.ruggine) else if (a.optBoolean("connesso")) Etichetta("connesso", Colori.ok) },
                        onClick = { r.apri(Dettaglio.Account(a.optInt("id"), a.str("nome"))) })
                }
            }
            Nota("${righe.size} di ${aa.size} account.")
        }
    }
}

@Composable
private fun ElencoPersonaggi(r: Regia) {
    val p = r.pannello!!
    val (esito, ricarica) = rememberCarica(p) { p.elenco("/api/personaggi").oggetti() }
    var cerca by remember { mutableStateOf("") }
    var filtro by remember { mutableStateOf("tutti") }
    Pagina {
        Campo(cerca, { cerca = it }, "Nome, account, razza, professione, stanza")
        Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            listOf("tutti" to "Tutti", "connessi" to "Connessi", "combattimento" to "In combattimento", "congelati" to "Congelati", "sanita" to "Sanità bassa").forEach { (k, n) ->
                FilterChip(selected = filtro == k, onClick = { filtro = k }, label = { Text(n) })
            }
        }
        Caricato(esito, ricarica) { pp ->
            val q = cerca.trim().lowercase()
            val righe = pp.filter { x ->
                (q.isEmpty() || listOf("nome", "account", "razza", "professione", "stanza").any { x.str(it).lowercase().contains(q) }) && when (filtro) {
                    "connessi" -> x.optBoolean("connesso"); "combattimento" -> x.optBoolean("in_combattimento"); "congelati" -> x.optBoolean("congelato")
                    "sanita" -> (x.numOrNull("sanita_max") ?: 0.0) > 0 && (x.numOrNull("sanita") ?: 0.0) / x.optDouble("sanita_max") < 0.3
                    else -> true
                }
            }.sortedWith(compareByDescending<JSONObject> { it.optBoolean("connesso") }.thenByDescending { it.optInt("livello") })
            Scheda {
                if (righe.isEmpty()) Vuoto("Nessun personaggio corrisponde.")
                righe.forEach { x ->
                    VoceElenco(x.str("nome") + (x.optInt("remort").takeIf { it > 0 }?.let { " ✦$it" } ?: ""),
                        "liv. ${x.optInt("livello")} · ${x.str("razza")} · ${x.str("professione")}" + (pulisci(x.str("stanza")).takeIf { it.isNotBlank() }?.let { "\n$it" } ?: ""),
                        sinistra = { Lingua(x.str("lingua", "it")) },
                        destra = {
                            Column(horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(3.dp)) {
                                BarraSalute(x.numOrNull("hp"), x.numOrNull("hp_max"), 48)
                                Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                                    if (x.optBoolean("connesso")) Etichetta("connesso", Colori.ok)
                                    if (x.optBoolean("in_combattimento")) Etichetta("combatte", Colori.ambra)
                                    if (x.optBoolean("congelato")) Etichetta("congelato", Colori.ruggine)
                                }
                            }
                        },
                        onClick = { r.apriPersonaggio(x.optInt("id"), x.str("nome")) })
                }
            }
            Nota("${righe.size} di ${pp.size} personaggi.")
        }
    }
}

// ============================================================================== scheda del personaggio
@Composable
fun SchermataPersonaggio(r: Regia, id: Int) {
    val p = r.pannello!!
    var giro by remember { mutableIntStateOf(0) }
    val (esito, ricarica) = rememberCarica(id, giro) {
        val pg = p.oggetto("/api/personaggio/$id")
        val acc = pg.intOrNull("account_id")?.let { aid -> try { p.oggetto("/api/account/$aid") } catch (_: Exception) { null } }
        pg to acc
    }
    var azione by remember { mutableStateOf<String?>(null) }
    Pagina {
        Caricato(esito, ricarica) { (pg, acc) ->
            val nome = pg.str("nome")
            Scheda {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    Lingua(pg.str("lingua", "it"))
                    Text(nome, fontFamily = Serif, fontSize = 26.sp, fontWeight = FontWeight.SemiBold, color = Colori.ottoneChiaro, modifier = Modifier.weight(1f),
                        maxLines = 1, overflow = TextOverflow.Ellipsis)
                }
                Text("Livello ${pg.optInt("livello")}" + (pg.optInt("remort").takeIf { it > 0 }?.let { " · remort $it" } ?: "") +
                    " · ${pg.str("razza")} · ${pg.str("professione")}", color = Colori.carta2)
                FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Etichetta(if (pg.optBoolean("connesso")) "connesso" else "non connesso", if (pg.optBoolean("connesso")) Colori.ok else Colori.carta3)
                    if (pg.optBoolean("in_combattimento")) Etichetta("in combattimento", Colori.ambra)
                    if (pg.optBoolean("congelato")) Etichetta("congelato", Colori.ruggine)
                    if (acc?.optBoolean("bannato") == true) Etichetta("account bannato", Colori.ruggine)
                    if (pg.optBoolean("criminale")) Etichetta("criminale", Colori.ruggine)
                }
                Punteggio("Salute", pg.numOrNull("hp"), pg.numOrNull("hp_max"), coloreSalute(pg.numOrNull("hp")?.let { h -> pg.numOrNull("hp_max")?.takeIf { it > 0 }?.let { h / it } }))
                Punteggio("Mana", pg.numOrNull("mana"), pg.numOrNull("mana_max"), Colori.s6)
                Punteggio("Movimento", pg.numOrNull("mv"), pg.numOrNull("mv_max"), Colori.s5)
                Punteggio("Sanità", pg.numOrNull("sanita"), pg.numOrNull("sanita_max"), Colori.s4)
            }
            Scheda("Azioni") {
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    OutlinedButton(onClick = { azione = "messaggio" }) { Text("Messaggio") }
                    OutlinedButton(onClick = { azione = "teletrasporta" }) { Text("Teletrasporta") }
                    OutlinedButton(onClick = { azione = "ristora" }) { Text("Ristora") }
                    if (pg.optBoolean("congelato")) OutlinedButton(onClick = { azione = "scongela" }) { Text("Scongela") }
                    else OutlinedButton(onClick = { azione = "congela" }, colors = ButtonDefaults.outlinedButtonColors(contentColor = Colori.ruggine)) { Text("Congela") }
                    OutlinedButton(onClick = { r.mostraSullaMappa(pg.intOrNull("stanza_id"), id) }) { Text("Sulla mappa") }
                }
                if (pg.intOrNull("account_id") != null) {
                    Text("Account ${pg.str("account")}", color = Colori.carta3, fontSize = 13.sp)
                    AzioniAccount(acc ?: JSONObject().put("id", pg.optInt("account_id")).put("nome", pg.str("account")).put("lingua", pg.str("lingua")).put("connesso", pg.optBoolean("connesso"))) { azione = it }
                }
            }
            Scheda("Dati") {
                pg.intOrNull("stanza_id")?.let { sid ->
                    // APP-20: righe toccabili alte almeno 48 dp (prima circa 24)
                    Row(Modifier.heightIn(min = 48.dp).clickable { r.apriStanza(sid, pulisci(pg.str("stanza"))) }, verticalAlignment = Alignment.CenterVertically) {
                        Text("Stanza", color = Colori.carta3, fontSize = 14.sp, modifier = Modifier.weight(0.42f))
                        Text("${pulisci(pg.str("stanza"))} (#$sid)", color = Colori.ottoneChiaro, fontSize = 14.sp, modifier = Modifier.weight(0.58f))
                    }
                }
                Row(Modifier.heightIn(min = 48.dp).clickable { pg.intOrNull("account_id")?.let { r.apri(Dettaglio.Account(it, pg.str("account"))) } },
                    verticalAlignment = Alignment.CenterVertically) {
                    Text("Account", color = Colori.carta3, fontSize = 14.sp, modifier = Modifier.weight(0.42f))
                    Text("${pg.str("account")} (#${pg.str("account_id")})", color = Colori.ottoneChiaro, fontSize = 14.sp, modifier = Modifier.weight(0.58f))
                }
                Valore("Esperienza", "${num(pg.numOrNull("xp"))} XP")
                Valore("Oro", "${num(pg.numOrNull("oro"))} in tasca · ${num(pg.numOrNull("banca"))} in banca")
                Valore("Allineamento", num(pg.numOrNull("allineamento")))
                if (pg.has("mostri_uccisi")) Valore("Mostri uccisi", num(pg.numOrNull("mostri_uccisi")))
                if (pg.has("omicidi_pk")) Valore("Omicidi PK", num(pg.numOrNull("omicidi_pk")))
                if (pg.has("fama")) Valore("Fama", num(pg.numOrNull("fama")))
                if (pg.has("practices")) Valore("Practice · Train", "${num(pg.numOrNull("practices"))} · ${num(pg.numOrNull("trains"))}")
                // APP-19: campi della scheda che l'app non mostrava
                pg.str("sottorazza").takeIf { it.isNotBlank() }?.let { Valore(T("Sottorazza", "Subrace"), pulisci(it)) }
                pg.optJSONObject("professioni")?.takeIf { it.length() > 0 }?.let { pr ->
                    Valore(T("Professioni", "Professions"), pr.keys().asSequence().joinToString(", ") { k -> "$k ${testoDi(pr.opt(k))}" })
                }
                pg.numOrNull("taglia")?.takeIf { it > 0 }?.let { Valore(T("Taglia", "Bounty"), "${num(it)} " + T("oro", "gold"), Colori.ruggine) }
                Valore("Clan", testoDi(pg.opt("clan")))
                Valore("Divinità", testoDi(pg.opt("divinita")))
                Valore("Creato", dataOra(pg.numOrNull("creato")))
            }
            pg.optJSONObject("attributi")?.takeIf { it.length() > 0 }?.let { at ->
                Scheda("Attributi") { Tessere(at.keys().asSequence().map { Triple(ATTRIBUTI[it] ?: it.replaceFirstChar { c -> c.uppercase() }, testoDi(at.opt(it)), null) }.toList()) }
            }
            pg.optJSONArray("abilita")?.oggetti()?.takeIf { it.isNotEmpty() }?.let { ab ->
                Scheda("Abilità") { Tessere(ab.sortedByDescending { it.optInt("valore") }.map { Triple(pulisci(it.str("nome").ifBlank { it.str("id") }), num(it.numOrNull("valore")) + "%", null) }) }
            }
            listOf("incantesimi" to "Incantesimi", "inventario" to "Inventario", "effetti" to "Effetti", "seguaci" to "Seguaci").forEach { (k, t) ->
                val voci = elencoDi(pg.opt(k))
                Scheda(t) { if (voci.isEmpty()) Vuoto("—") else Text(voci.joinToString(" · "), fontSize = 14.sp) }
            }
            pg.optJSONObject("equipaggiamento")?.let { eq ->
                Scheda("Equipaggiamento") {
                    val slot = eq.keys().asSequence().filter { !eq.isNull(it) }.toList()
                    if (slot.isEmpty()) Vuoto("—")
                    slot.forEach { k -> Valore(k.replace('_', ' '), testoDi(eq.opt(k))) }
                }
            }
            azione?.let { a -> DialoghiGiocatore(r, a, id, nome, pg.intOrNull("account_id"), pg.str("account"), acc, pg.str("lingua")) { fatto -> azione = null; if (fatto) giro++ } }
        }
    }
}

/** I pulsanti delle azioni sull'account (dalla scheda del personaggio e da quella dell'account). */
@Composable
fun AzioniAccount(a: JSONObject, scegli: (String) -> Unit) {
    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        OutlinedButton(onClick = { scegli("permessi") }) { Text("Permessi") }
        OutlinedButton(onClick = { scegli("lingua") }) { Text(if (a.str("lingua") == "en") "Passa all'italiano" else "Passa all'inglese") }
        OutlinedButton(onClick = { scegli("password") }) { Text("Password") }
        if (a.optBoolean("connesso")) OutlinedButton(onClick = { scegli("espelli") }, colors = ButtonDefaults.outlinedButtonColors(contentColor = Colori.ruggine)) { Text("Espelli") }
        if (a.optBoolean("bannato")) OutlinedButton(onClick = { scegli("sbanna") }) { Text("Togli il ban") }
        else OutlinedButton(onClick = { scegli("banna") }, colors = ButtonDefaults.outlinedButtonColors(contentColor = Colori.ruggine)) { Text("Banna") }
    }
}

/**
 * Le finestre delle azioni su un personaggio o un account. Ognuna chiede conferma; [chiudi]
 * riceve true se l'azione è partita (la scheda si ricarica).
 */
@Composable
fun DialoghiGiocatore(r: Regia, azione: String, personaggioId: Int?, nome: String, accountId: Int?, accountNome: String, account: JSONObject?,
                      linguaPg: String, chiudi: (Boolean) -> Unit) {
    // APP-9: i testi restano anche se l'attività viene ricreata (le password no, di proposito)
    var tIt by rememberSaveable { mutableStateOf("") }
    var en by rememberSaveable { mutableStateOf("") }
    var motivo by rememberSaveable { mutableStateOf("") }
    var pw1 by remember { mutableStateOf("") }
    var pw2 by remember { mutableStateOf("") }
    var livello by rememberSaveable { mutableStateOf(livelloAttuale(account?.arr("permessi")?.stringhe().orEmpty())) }
    var stanza by rememberSaveable { mutableStateOf<Pair<Int, String>?>(null) }
    fun fai(corpo: JSONObject, fatto: String? = null) { r.azione(corpo, fatto, dopo = { chiudi(true) }); chiudi(false) }
    val chi = accountNome.ifBlank { nome }
    when (azione) {
        // Audit del 15 dicembre 2026 (APP-13): dalla Moderazione la lingua arrivava vuota e diceva sempre «italiano»
        "messaggio" -> Conferma("Messaggio a $nome", when (linguaPg) {
                "en" -> "Lo riceve dall'amministrazione, nella sua lingua (inglese)."
                "it" -> "Lo riceve dall'amministrazione, nella sua lingua (italiano)."
                else -> T("Lo riceve dall'amministrazione, nella sua lingua: senza testo inglese, in italiano.",
                    "It comes from the administration, in their language: without an English text, in Italian.")
            }, "Invia",
            attiva = tIt.isNotBlank(), onSi = {
                val c = JSONObject().put("tipo", "messaggio").put("personaggio_id", personaggioId).put("it", tIt.trim())
                if (en.isNotBlank()) c.put("en", en.trim()); fai(c)
            }, onNo = { chiudi(false) }) {
            Campo(tIt, { v -> tIt = v.take(500) }, "Italiano", righe = 2)
            Campo(en, { v -> en = v.take(500) }, "Inglese (facoltativo)", righe = 2)
        }
        "teletrasporta" -> if (stanza == null) ScegliStanza(r, "Dove mandare $nome?", { s -> stanza = s }, { chiudi(false) })
            else Conferma("Teletrasporto", "Mandare $nome in «${stanza!!.second}» (#${stanza!!.first})?", "Teletrasporta",
                onSi = { fai(JSONObject().put("tipo", "teletrasporta").put("personaggio_id", personaggioId).put("stanza_id", stanza!!.first)) }, onNo = { chiudi(false) })
        "ristora" -> Conferma("Ristorare $nome?", "Salute, mana, movimento e sanità al massimo, fuori dal combattimento.", "Ristora",
            onSi = { fai(JSONObject().put("tipo", "ristora").put("personaggio_id", personaggioId)) }, onNo = { chiudi(false) })
        "congela" -> Conferma("Congelare $nome?", "Il personaggio non potrà più agire finché non viene scongelato.", "Congela", pericolosa = true,
            onSi = { fai(JSONObject().put("tipo", "congela").put("personaggio_id", personaggioId)) }, onNo = { chiudi(false) })
        "scongela" -> Conferma("Scongelare $nome?", null, "Scongela",
            onSi = { fai(JSONObject().put("tipo", "scongela").put("personaggio_id", personaggioId)) }, onNo = { chiudi(false) })
        "espelli" -> Conferma("Espellere $chi?", "La connessione viene chiusa (come BOOT); può rientrare.", "Espelli", pericolosa = true,
            onSi = { fai(JSONObject().put("tipo", "espelli").put("account_id", accountId).put("motivo", motivo.trim())) }, onNo = { chiudi(false) }) {
            Campo(motivo, { v -> motivo = v.take(200) }, "Motivo (lo vede il giocatore)")
        }
        "banna" -> Conferma("Bannare $chi?", "L'account non potrà più entrare; se è connesso viene espulso.", "Banna", pericolosa = true, attiva = motivo.isNotBlank(),
            onSi = { fai(JSONObject().put("tipo", "banna").put("account_id", accountId).put("motivo", motivo.trim())) }, onNo = { chiudi(false) }) {
            Campo(motivo, { v -> motivo = v.take(200) }, "Motivo")
        }
        "sbanna" -> Conferma("Togliere il ban a $chi?", "Potrà di nuovo entrare con il suo account.", "Togli il ban",
            onSi = { fai(JSONObject().put("tipo", "sbanna").put("account_id", accountId)) }, onNo = { chiudi(false) })
        "lingua" -> {
            val nuova = if ((account?.str("lingua") ?: linguaPg) == "en") "it" else "en"
            Conferma("Lingua dell'account", "Impostare la lingua di $chi su ${if (nuova == "it") "italiano" else "inglese"}? Da subito il gioco gli parla in quella lingua.", "Imposta",
                onSi = { fai(JSONObject().put("tipo", "lingua").put("account_id", accountId).put("lingua", nuova)) }, onNo = { chiudi(false) })
        }
        "permessi" -> Conferma("Permessi di $chi", "Attuali: ${account?.arr("permessi")?.stringhe()?.joinToString(", ") { it.replaceFirstChar { c -> c.uppercase() } }?.ifBlank { null } ?: "Player"}" +
            (if (account?.optBoolean("superuser") == true) " (superuser)" else ""), "Imposta $livello", pericolosa = livello in setOf("Admin", "Developer"),
            onSi = { fai(JSONObject().put("tipo", "permesso").put("account_id", accountId).put("livello", livello)) }, onNo = { chiudi(false) }) {
            Scelte(PERMESSI, livello) { v -> livello = v }
        }
        "password" -> Conferma("Nuova password per $chi", "Comunicala al giocatore per un canale sicuro. Almeno 8 caratteri.", "Cambia", pericolosa = true,
            attiva = pw1.length >= 8 && pw1 == pw2,
            onSi = { fai(JSONObject().put("tipo", "password").put("account_id", accountId).put("nuova", pw1), "Password di $chi cambiata") }, onNo = { chiudi(false) }) {
            Campo(pw1, { v -> pw1 = v }, "Nuova password", password = true, keyboard = KeyboardOptions(keyboardType = KeyboardType.Password))
            Campo(pw2, { v -> pw2 = v }, "Ripeti la password", password = true, keyboard = KeyboardOptions(keyboardType = KeyboardType.Password))
            if (pw2.isNotEmpty() && pw1 != pw2) Nota("Le due password sono diverse.", Colori.ruggine)
        }
        else -> chiudi(false)
    }
}

// ============================================================================== scheda dell'account
@Composable
fun SchermataAccount(r: Regia, id: Int) {
    val p = r.pannello!!
    var giro by remember { mutableIntStateOf(0) }
    val (esito, ricarica) = rememberCarica(id, giro) { p.oggetto("/api/account/$id") }
    var azione by remember { mutableStateOf<String?>(null) }
    Pagina {
        Caricato(esito, ricarica) { a ->
            Scheda {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    Lingua(a.str("lingua", "it"))
                    Text(a.str("nome"), fontFamily = Serif, fontSize = 26.sp, fontWeight = FontWeight.SemiBold, color = Colori.ottoneChiaro, modifier = Modifier.weight(1f))
                    if (a.optBoolean("bannato")) Etichetta("bannato", Colori.ruggine) else Etichetta("in regola", Colori.ok)
                }
                Valore("Numero", "#${a.optInt("id")}")
                Valore("Email", a.str("email").ifBlank { "—" })
                Valore("Creato", dataOra(a.numOrNull("creato")))
                Valore("Ultimo accesso", if (a.optBoolean("connesso")) "connesso ora" else dataOra(a.numOrNull("ultimo_accesso")))
                Valore("Permessi", a.arr("permessi").stringhe().joinToString(", ").ifBlank { "Player" } + if (a.optBoolean("superuser")) " (superuser)" else "")
            }
            Scheda("Personaggi") {
                val pp = a.arr("personaggi").oggetti()
                if (pp.isEmpty()) Vuoto("Nessun personaggio.")
                pp.forEach { x -> VoceElenco(x.str("nome"), "#${x.optInt("id")}", onClick = { r.apriPersonaggio(x.optInt("id"), x.str("nome")) }) }
            }
            Scheda("Indirizzi recenti") {
                val ii = a.arr("indirizzi_recenti")
                if (ii.length() == 0) Vuoto("—")
                (0 until ii.length()).forEach { k ->
                    val x = ii.opt(k)
                    if (x is JSONObject) Row { Mono(x.str("indirizzo"), modifier = Modifier.weight(1f)); Text(fa(x.numOrNull("ts")), color = Colori.carta3, fontSize = 12.sp) }
                    else Mono(x.toString())
                }
            }
            Scheda("Azioni") { AzioniAccount(a) { azione = it } }
            azione?.let { az -> DialoghiGiocatore(r, az, null, a.str("nome"), id, a.str("nome"), a, a.str("lingua")) { fatto -> azione = null; if (fatto) giro++ } }
        }
    }
}

// ============================================================================== scelte
/** Cerca una stanza per nome (anche inglese), area o numero, nella mappa del pannello. */
@Composable
fun ScegliStanza(r: Regia, titolo: String, scelta: (Pair<Int, String>) -> Unit, annulla: () -> Unit) {
    LaunchedEffect(Unit) { r.caricaLayout() }
    var q by remember { mutableStateOf("") }
    val tutte = remember(r.layout) {
        r.layout?.arr("aree")?.oggetti().orEmpty().flatMap { a -> a.arr("stanze").oggetti().map { s -> Triple(s, a.str("nome"), pulisci(s.str("nome"))) } }
    }
    val qq = q.trim().lowercase().removePrefix("#")
    val trovate = tutte.filter { (s, area, n) -> qq.isEmpty() || s.optInt("id").toString() == qq || n.lowercase().contains(qq) ||
        pulisci(s.str("nome_en")).lowercase().contains(qq) || area.lowercase().contains(qq) }.take(80)
    AlertDialog(onDismissRequest = annulla, containerColor = Colori.inchiostro3,
        title = { Text(titolo, fontFamily = Serif) },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Campo(q, { q = it }, "Nome della stanza, area o numero")
                if (r.layout == null) Box(Modifier.fillMaxWidth().padding(16.dp), Alignment.Center) { CircularProgressIndicator() }
                else LazyColumn(Modifier.heightIn(max = 380.dp)) {
                    items(trovate, key = { it.first.optInt("id") }) { (s, area, n) ->
                        VoceElenco(n, "#${s.optInt("id")} · $area", righe = 1, onClick = { scelta(s.optInt("id") to n) })
                    }
                    if (trovate.isEmpty()) item { Vuoto("Nessuna stanza.") }
                }
            }
        },
        confirmButton = {}, dismissButton = { TextButton(onClick = annulla) { Text("Annulla") } })
}

/** Sceglie un personaggio (prima i connessi). */
@Composable
fun ScegliPersonaggio(r: Regia, titolo: String, scelta: (PgScelto) -> Unit, annulla: () -> Unit) {
    val p = r.pannello!!
    val (esito, ricarica) = rememberCarica(p) { p.elenco("/api/personaggi").oggetti().sortedWith(compareByDescending<JSONObject> { it.optBoolean("connesso") }.thenBy { it.str("nome") }) }
    var q by remember { mutableStateOf("") }
    AlertDialog(onDismissRequest = annulla, containerColor = Colori.inchiostro3,
        title = { Text(titolo, fontFamily = Serif) },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Campo(q, { q = it }, "Cerca")
                Caricato(esito, ricarica) { pp ->
                    val trovati = pp.filter { q.isBlank() || it.str("nome").contains(q.trim(), true) || it.str("account").contains(q.trim(), true) }
                    LazyColumn(Modifier.heightIn(max = 380.dp)) {
                        items(trovati, key = { it.optInt("id") }) { x ->
                            VoceElenco(x.str("nome"), "liv. ${x.optInt("livello")} · ${x.str("account")}" + if (x.optBoolean("connesso")) " · connesso" else "", righe = 1,
                                sinistra = { Lingua(x.str("lingua", "it")) }, onClick = { scelta(PgScelto(x.optInt("id"), x.str("nome"), x.str("lingua", "it"))) })
                        }
                        if (trovati.isEmpty()) item { Vuoto("Nessuno.") }
                    }
                }
            }
        },
        confirmButton = {}, dismissButton = { TextButton(onClick = annulla) { Text("Annulla") } })
}
