package army.dns.timrouter.cthulhumud.regia

import android.content.Context
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.roundToInt
import kotlin.math.sin
import kotlin.random.Random

/**
 * La regia finta della modalità dimostrativa. Il mondo è quello vero del gioco (stanze, uscite e
 * disposizione della mappa, preparati da mondo_dimostrativo.py con il codice del pannello);
 * giocatori, account, mostri, eventi, log e numeri sono inventati, e gli indirizzi sono quelli
 * riservati alla documentazione (192.0.2.0/24, 198.51.100.0/24). Serve per provare l'app senza
 * un server e per le immagini pubbliche, dove non devono comparire giocatori veri.
 */
private fun ora() = System.currentTimeMillis() / 1000.0
private fun jo(vararg c: Pair<String, Any?>) = JSONObject().apply { c.forEach { (k, v) -> put(k, v ?: JSONObject.NULL) } }
private fun ja(vararg v: Any?) = JSONArray().apply { v.forEach { put(it) } }
private fun jl(v: List<Any?>) = JSONArray().apply { v.forEach { put(it) } }

/** Un personaggio inventato. [stanza]: dove comincia; [connesso]: se gira per il mondo adesso. */
private class Finto(val id: Int, val nome: String, val accountId: Int, val account: String, val lingua: String, val livello: Int, val razza: String,
                    val professione: String, var stanza: Int, val connesso: Boolean, val hpMax: Int, var hp: Int, val sanitaMax: Int, var sanita: Int,
                    val xp: Int, val oro: Int, val banca: Int, val remort: Int = 0, var congelato: Boolean = false, var combatte: Boolean = false,
                    val permessi: List<String> = listOf("Player"), var bannato: Boolean = false, val creato: Double, val ultimo: Double,
                    val email: String? = null, val uccisi: Int = 0, val morti: Int = 0, val abilita: Map<String, Int> = emptyMap())

class PannelloFinto(private val ctx: Context) : Pannello("https://dimostrazione.invalid/cthulhumud-admin", "admin", "") {
    private val t0 = ora()
    private val dati: JSONObject by lazy {
        ctx.resources.openRawResource(R.raw.mondo_dimostrativo).use { JSONObject(it.readBytes().toString(Charsets.UTF_8)) }
    }
    private val layout get() = dati.obj("layout")
    private val stanze get() = dati.obj("stanze")
    /** Stanze collegate (nella stessa area e sullo stesso piano), per far camminare i giocatori. */
    private val vicini: Map<Int, List<Int>> by lazy {
        val m = HashMap<Int, MutableList<Int>>()
        layout.arr("aree").oggetti().forEach { a ->
            val z = a.arr("stanze").oggetti().associate { it.optInt("id") to it.optInt("z") }
            a.arr("collegamenti").oggetti().filter { it.str("tipo") != "verticale" }.forEach { c ->
                val x = c.optInt("da"); val y = c.optInt("a")
                if (z[x] == z[y]) { m.getOrPut(x) { ArrayList() }.add(y); m.getOrPut(y) { ArrayList() }.add(x) }
            }
        }
        m
    }
    private fun nomeStanza(id: Int) = stanze.optJSONObject(id.toString())?.str("nome").orEmpty()
    private fun areaStanza(id: Int) = stanze.optJSONObject(id.toString())?.str("area").orEmpty()

    private val pg = listOf(
        Finto(201, "Annabel Crane", 11, "annabel", "it", 34, "Umano", "Investigatrice", 152, true, 212, 168, 99, 71, 48_300, 412, 6_800,
            permessi = listOf("Builder"), creato = t0 - 86400 * 120, ultimo = t0 - 2400, email = "annabel@example.org", uccisi = 318, morti = 2,
            abilita = mapOf("Schivata" to 72, "Parata" to 55, "Pronto soccorso" to 64, "Biblioteconomia" to 81, "Pistola" to 58, "Occultismo" to 47)),
        Finto(202, "Tobias Weld", 12, "tobias", "en", 21, "Umano", "Professore", 153, true, 140, 131, 99, 88, 19_700, 95, 2_100,
            creato = t0 - 86400 * 64, ultimo = t0 - 1800, uccisi = 97, morti = 4,
            abilita = mapOf("Biblioteconomia" to 77, "Lingue antiche" to 69, "Schivata" to 41, "Psicologia" to 52)),
        Finto(203, "Ines Varga", 13, "ines", "it", 58, "Profondo", "Occultista", 486, true, 388, 301, 120, 54, 151_000, 1_240, 22_500, remort = 1,
            creato = t0 - 86400 * 300, ultimo = t0 - 5400, email = "ines@example.org", uccisi = 1_204, morti = 9,
            abilita = mapOf("Occultismo" to 95, "Incantesimi" to 88, "Schivata" to 63, "Parata" to 40, "Nuoto" to 90)),
        Finto(204, "Corwin Hale", 14, "corwin", "en", 12, "Umano", "Giornalista", 590, true, 96, 44, 99, 63, 7_100, 61, 300,
            creato = t0 - 86400 * 21, ultimo = t0 - 900, uccisi = 31, morti = 1, abilita = mapOf("Fotografia" to 60, "Persuasione" to 55, "Schivata" to 30)),
        Finto(205, "Mirella Fosco", 15, "mirella", "it", 7, "Umano", "Medica", 161, true, 70, 23, 99, 92, 2_300, 18, 0, combatte = true,
            creato = t0 - 86400 * 6, ultimo = t0 - 600, uccisi = 12, abilita = mapOf("Pronto soccorso" to 70, "Medicina" to 58, "Schivata" to 22)),
        Finto(206, "Silas Pembroke", 16, "silas", "en", 45, "Yithiano", "Archivista", 469, false, 260, 260, 110, 110, 98_000, 880, 41_000,
            permessi = listOf("Admin"), creato = t0 - 86400 * 410, ultimo = t0 - 86400 * 2, uccisi = 640, morti = 6),
        Finto(207, "Nora Quist", 17, "nora", "it", 19, "Zoog", "Esploratrice", 0, false, 120, 120, 99, 99, 16_000, 210, 1_500, congelato = true,
            creato = t0 - 86400 * 90, ultimo = t0 - 86400 * 9, uccisi = 150, morti = 3),
        Finto(208, "Edda Rinaldi", 18, "edda", "it", 3, "Umano", "Studentessa", 3, false, 52, 52, 99, 99, 600, 7, 0,
            creato = t0 - 86400 * 2, ultimo = t0 - 86400, uccisi = 4),
        Finto(209, "Bartolo Venn", 19, "bartolo", "it", 27, "Mi-Go", "Contrabbandiere", 0, false, 180, 180, 99, 40, 31_000, 2_900, 0, bannato = true,
            creato = t0 - 86400 * 150, ultimo = t0 - 86400 * 14, uccisi = 280, morti = 12),
    )

    /** Mostri vaganti, nelle stanze vere del mondo (Arkham la notte, il Cairo, le Terre del Sogno). */
    private val mostri = listOf(
        Triple("un ghoul affamato", "ghoul", 433), Triple("un ghoul affamato", "ghoul", 433), Triple("un cultista incappucciato", "cultista", 161),
        Triple("un cultista incappucciato", "cultista", 176), Triple("un ibrido dei Profondi", "ibrido_profondo", 457), Triple("un marinaio annegato", "marinaio_annegato", 457),
        Triple("uno sciacallo mutato", "sciacallo_mutato", 593), Triple("una mummia custode", "mummia_custode", 593), Triple("uno sciacallo mutato", "sciacallo_mutato", 599),
        Triple("un byakhee", "byakhee", 155), Triple("un gug", "gug", 0), Triple("una bestia lunare", "bestia_lunare", 0), Triple("uno shoggoth minore", "shoggoth_minore", 87),
        Triple("un cultista incappucciato", "cultista", 149),
    )
    private val png = listOf(Triple("il bibliotecario", "negoziante", 3), Triple("l'infermiera", "guaritore", 4), Triple("Hans Yodin", "negoziante", 292),
        Triple("il barista del Black Dahlia", "negoziante", 310), Triple("l'agente di guardia", "guardia", 277), Triple("Abdul, l'armaiolo", "negoziante", 633),
        Triple("il custode del cimitero", "istruttore", 433), Triple("il direttore dell'hotel", "negoziante", 421))

    private var passoCammino = 0L      // il primo passo dopo 45 secondi

    /** Ogni 45 secondi chi è connesso fa un passo verso una stanza vicina (sempre gli stessi passi: il percorso è fisso). */
    private fun cammina() {
        val passo = ((ora() - t0) / 45).toLong()
        while (passoCammino < passo) {
            passoCammino++
            pg.filter { it.connesso && !it.congelato && !it.combatte }.forEachIndexed { i, p ->
                if ((passoCammino + i) % 3L == 2L) return@forEachIndexed          // a volte resta dov'è
                val v = vicini[p.stanza].orEmpty()
                if (v.isNotEmpty()) p.stanza = v[Random(passoCammino * 31 + p.id).nextInt(v.size)]
            }
        }
    }

    private fun primaStanza(area: String) = layout.arr("aree").oggetti().firstOrNull { it.str("id") == area }?.arr("stanze")?.oggetti()?.firstOrNull()?.optInt("id") ?: 0

    init {
        // chi comincia in una stanza «0» va nella prima del suo luogo: le Terre del Sogno per gug e bestia lunare
        pg.filter { it.stanza == 0 }.forEach { it.stanza = 3 }
    }

    override suspend fun accedi() = jo("ok" to true, "utente" to "admin")
    override suspend fun esci() {}

    // ------------------------------------------------------------------ letture
    private val connessi get() = pg.filter { it.connesso }
    private val avviato get() = t0 - 3 * 86400 - 4 * 3600 - 17 * 60

    private fun oraDiGioco(): String {
        // un giorno di gioco dura due ore vere: la notte di Arkham scorre
        val minuti = (((ora() - t0) / 5 + 22 * 60 + 40) % 1440).toInt()
        return "%02d:%02d".format(minuti / 60, minuti % 60)
    }

    private fun api() = jo(
        "avviato" to avviato.toLong(), "ora" to ora().toLong(), "versione_evennia" to "6.1.0", "commit" to "5598687",
        "wizlock" to wizlock, "newlock" to false, "sessioni" to connessi.size + 1, "account" to 23, "personaggi" to 31, "stanze" to 240, "uscite" to 612,
        "npc" to 57, "mostri_vivi" to 38 + (sin(ora() / 90) * 2).roundToInt(), "oggetti" to 2874,
        "lingue" to jo("it" to 15, "en" to 8),
        "connessi_lingue" to jo("it" to connessi.count { it.lingua == "it" }, "en" to connessi.count { it.lingua == "en" }),
        "script" to ja(
            jo("chiave" to "battito_mostri", "tipo" to "BattitoMostri", "intervallo" to 10, "prossimo_s" to (10 - (ora() % 10)).roundToInt(), "attivo" to true, "ripetizioni" to null),
            jo("chiave" to "ripopolamento", "tipo" to "Ripopolamento", "intervallo" to 60, "prossimo_s" to (60 - (ora() % 60)).roundToInt(), "attivo" to true, "ripetizioni" to null),
            jo("chiave" to "sopravvivenza", "tipo" to "Sopravvivenza", "intervallo" to 120, "prossimo_s" to (120 - (ora() % 120)).roundToInt(), "attivo" to true, "ripetizioni" to null),
            jo("chiave" to "meteo_e_luna", "tipo" to "MeteoLuna", "intervallo" to 300, "prossimo_s" to (300 - (ora() % 300)).roundToInt(), "attivo" to true, "ripetizioni" to null),
            jo("chiave" to "interessi_banca", "tipo" to "InteressiBanca", "intervallo" to 86400, "prossimo_s" to 40_312, "attivo" to true, "ripetizioni" to null),
            jo("chiave" to "orologio_eventi", "tipo" to "OrologioEventi", "intervallo" to 3600, "prossimo_s" to null, "attivo" to scriptRiarmato, "ripetizioni" to null)),
        "ora_di_gioco" to oraDiGioco(), "luna" to "piena")

    private var wizlock = false
    private var scriptRiarmato = false

    private fun stato() = jo(
        "ora" to ora().toLong(), "acceso" to true,
        "server" to jo("pid" to 48213, "cpu" to 6.5 + 3 * sin(ora() / 7), "rss" to 214.6, "avviato" to avviato.toLong()),
        "portal" to jo("pid" to 48190, "cpu" to 0.8, "rss" to 71.2, "avviato" to avviato.toLong()),
        "avviato" to avviato.toLong(), "api_ok" to true, "api_errore" to null, "api" to api(),
        "host" to jo("cpu" to 17.0 + 6 * sin(ora() / 5), "mem" to 43.8, "mem_usata" to 7_220_000_000L, "mem_totale" to 16_480_000_000L, "disco" to 61.2,
            "carico" to ja(0.62, 0.71, 0.66), "cpu_n" to 4),
        "pannello" to jo("versione" to "1.0", "avviato" to (t0 - 86400).toLong()),
        "in_corso" to null, "ultima_azione" to null, "motore_spento" to false)

    // più una sessione ferma alla schermata d'ingresso, come un bot (APP-14)
    private fun sessioni() = jl(connessi.mapIndexed { k, p ->
        jo("sessid" to k + 1, "account" to p.account, "account_id" to p.accountId, "personaggio" to p.nome, "personaggio_id" to p.id,
            "stanza_id" to p.stanza, "stanza" to nomeStanza(p.stanza), "area" to areaStanza(p.stanza),
            "protocollo" to if (k % 2 == 0) "telnet" else "websocket", "client" to if (k % 2 == 0) "Mudlet" else null,
            "indirizzo" to "192.0.2.${24 + k * 7}", "lingua" to p.lingua, "connesso_da" to (ora() - p.ultimo.let { t0 - it } - 300).toLong(),
            "inattivo_s" to listOf(4, 31, 12, 410, 2)[k % 5], "autenticato" to true)
    } + jo("sessid" to 9, "account" to null, "account_id" to null, "personaggio" to null, "personaggio_id" to null, "stanza_id" to null,
        "stanza" to null, "area" to null, "protocollo" to "telnet", "client" to null, "indirizzo" to "198.51.100.7", "lingua" to "it",
        "connesso_da" to (ora() - 95).toLong(), "inattivo_s" to 95, "autenticato" to false))

    private fun voceAccount(p: Finto) = jo("id" to p.accountId, "nome" to p.account, "email" to p.email, "creato" to p.creato.toLong(),
        "ultimo_accesso" to p.ultimo.toLong(), "lingua" to p.lingua, "permessi" to jl(p.permessi), "superuser" to false, "bannato" to p.bannato,
        "connesso" to p.connesso, "personaggi" to ja(jo("id" to p.id, "nome" to p.nome)))

    private fun account() = jl(listOf(jo("id" to 1, "nome" to "admin", "email" to null, "creato" to (t0 - 86400 * 500).toLong(), "ultimo_accesso" to (t0 - 7200).toLong(),
        "lingua" to "it", "permessi" to ja("Developer"), "superuser" to true, "bannato" to false, "connesso" to false, "personaggi" to JSONArray())) + pg.map { voceAccount(it) })

    private fun vocePg(p: Finto) = jo("id" to p.id, "nome" to p.nome, "account" to p.account, "account_id" to p.accountId, "connesso" to p.connesso,
        "stanza_id" to p.stanza, "stanza" to nomeStanza(p.stanza), "livello" to p.livello, "razza" to p.razza, "professione" to p.professione,
        "hp" to p.hp, "hp_max" to p.hpMax, "mana" to p.livello * 3, "mana_max" to p.livello * 4 + 20, "mv" to 88, "mv_max" to 110,
        "sanita" to p.sanita, "sanita_max" to p.sanitaMax, "xp" to p.xp, "oro" to p.oro, "banca" to p.banca, "remort" to p.remort,
        "allineamento" to (350 - p.id % 7 * 120), "congelato" to p.congelato, "in_combattimento" to p.combatte, "lingua" to p.lingua)

    private fun scheda(p: Finto) = vocePg(p).apply {
        put("attributi", jo("str" to 14 + p.id % 4, "int" to 16 + p.id % 3, "wis" to 13, "dex" to 12 + p.id % 5, "con" to 14, "luck" to 11, "cha" to 15 - p.id % 4))
        put("abilita", jl(p.abilita.entries.mapIndexed { i, (n, v) -> jo("id" to "abilita_$i", "nome" to n, "valore" to v) }))
        put("incantesimi", if (p.professione == "Occultista") ja(jo("id" to "segno_voor", "nome" to "Segno di Voor", "valore" to 80), jo("id" to "polvere_ibn_ghazi", "nome" to "Polvere di Ibn-Ghazi", "valore" to 74))
            else JSONArray())
        put("equipaggiamento", jo("mano destra" to if (p.livello > 15) "un revolver .38" else "un bastone da passeggio", "corpo" to "un impermeabile logoro",
            "testa" to "un cappello di feltro", "collo" to if (p.remort > 0) "un amuleto con il Segno Antico" else null))
        put("inventario", ja(jo("id" to 9001, "nome" to "una lanterna a olio"), jo("id" to 9002, "nome" to "un taccuino di appunti"), jo("id" to 9003, "nome" to "una borraccia")))
        put("effetti", if (p.combatte) ja(jo("id" to "adrenalina", "valore" to true)) else if (p.sanita < 60) ja(jo("id" to "inquieto", "valore" to true)) else JSONArray())
        put("seguaci", JSONArray())
        put("clan", if (p.id == 203) ja(jo("id" to "ordine_argenteo", "nome" to "Ordine del Crepuscolo Argenteo", "rango" to 3)) else JSONArray())
        put("divinita", if (p.id == 203) jo("id" to "nodens", "nome" to "Nodens", "pieta" to 140) else null)
        put("creato", p.creato.toLong()); put("fama", p.livello * 7); put("practices", 4); put("trains", 2)
        put("mostri_uccisi", p.uccisi); put("omicidi_pk", if (p.id == 209) 3 else 0); put("criminale", p.id == 209)
    }

    private fun stanza(id: Int): JSONObject {
        val s = stanze.optJSONObject(id.toString()) ?: throw ErrorePannello("stanza $id non trovata", 404)
        val cont = JSONArray()
        cammina()
        pg.filter { it.connesso && it.stanza == id }.forEach { cont.put(jo("id" to it.id, "nome" to it.nome, "tipo" to "giocatore", "livello" to it.livello, "hp" to it.hp, "hp_max" to it.hpMax)) }
        posMostri().filter { it.optInt("stanza_id") == id }.forEach { cont.put(jo("id" to it.optInt("id"), "nome" to it.str("nome"), "tipo" to "mostro",
            "livello" to it.optInt("livello"), "hp" to it.optInt("hp"), "hp_max" to it.optInt("hp_max"))) }
        png.filter { it.third == id }.forEachIndexed { i, (n, _, _) -> cont.put(jo("id" to 7000 + i, "nome" to n, "tipo" to "npc", "livello" to 30, "hp" to 400, "hp_max" to 400)) }
        if (id % 3 == 0) cont.put(jo("id" to 8000 + id, "nome" to "un giornale dell'Arkham Advertiser", "tipo" to "oggetto"))
        return jo("id" to id, "nome" to s.str("nome"), "nome_en" to s.str("nome_en"), "area" to s.str("area"), "desc" to s.str("desc"),
            "desc_en" to s.opt("desc_en"), "uscite" to s.arr("uscite"), "contenuto" to cont, "buio" to (id == 433))
    }

    private fun posMostri(): List<JSONObject> {
        val passo = ((ora() - t0) / 40).toLong()
        return mostri.mapIndexed { i, (n, sp, s0) ->
            val base = if (s0 == 0) primaStanza(if (sp == "gug") "zoogvillage_room" else "dreamlands_overworld") else s0
            // i mostri vaganti fanno un passo ogni tanto, e tornano
            val v = vicini[base].orEmpty()
            val s = if (v.isNotEmpty() && (passo + i) % 4 == 1L) v[(i + passo.toInt()) % v.size] else base
            jo("id" to 5000 + i, "nome" to n, "stanza_id" to s, "livello" to 4 + i * 3, "hp" to 30 + i * 9 - (i % 3) * 7, "hp_max" to 30 + i * 9,
                "aggressivo" to (sp in setOf("ghoul", "gug", "shoggoth_minore", "byakhee")), "specie" to sp)
        }
    }

    private fun posizioni(): JSONObject {
        cammina()
        return jo("ora" to ora().toLong(),
            "giocatori" to jl(connessi.map { p ->
                jo("personaggio_id" to p.id, "nome" to p.nome, "account" to p.account, "stanza_id" to p.stanza, "lingua" to p.lingua, "livello" to p.livello,
                    "hp" to p.hp, "hp_max" to p.hpMax, "in_combattimento" to p.combatte, "inattivo_s" to if (p.id == 204) 640 else 12)
            }),
            "mostri" to jl(posMostri()),
            "npc" to jl(png.mapIndexed { i, (n, ruolo, s) -> jo("id" to 7000 + i, "nome" to n, "stanza_id" to s, "ruolo" to ruolo) }))
    }

    // ------------------------------------------------------------------ eventi e log
    private val eventi = ArrayList<JSONObject>().apply {
        fun e(fa: Double, tipo: String, testo: String, dati: JSONObject = JSONObject()) = add(jo("ts" to t0 - fa, "tipo" to tipo, "testo" to testo, "dati" to dati))
        e(86400.0 * 3 + 15_000, "server", "Server avviato", jo("porta_regia" to 4010))
        e(86400.0 * 2 + 400, "nuovo_account", "Nuovo account: edda", jo("account" to "edda"))
        e(86400.0 * 2 + 300, "nuovo_personaggio", "Nuovo personaggio: Edda Rinaldi (edda)")
        e(86400.0 + 7200, "remort", "Ines Varga remorta (remort n. 1)")
        e(86400.0 + 5000, "pk", "Bartolo Venn uccide Corwin Hale", jo("stanza" to "Il Bazaar del Cairo"))
        e(86400.0 + 4800, "admin", "Regia: banna bartolo (furti ripetuti fuori dalle missioni)", jo("tipo" to "banna"))
        e(30_000.0, "morte", "Tobias Weld muore per mano di un ghoul affamato nel Cimitero della Città Vecchia", jo("uccisore" to "un ghoul affamato"))
        e(9_000.0, "livello", "Annabel Crane sale al livello 34")
        e(5_400.0, "accesso", "ines entra (192.0.2.38)")
        e(2_400.0, "accesso", "annabel entra (192.0.2.24)")
        e(2_100.0, "uccisione", "Annabel Crane uccide un cultista incappucciato (livello 22)", jo("specie" to "cultista"))
        e(1_800.0, "accesso", "tobias entra (192.0.2.31)")
        e(1_500.0, "errore", "Traceback nel battito dei mostri: KeyError 'bestia_lunare' (ripreso al giro dopo)")
        e(1_200.0, "admin", "Regia: annuncio «Stanotte la luna è piena: occhi aperti nel cimitero.»", jo("tipo" to "annuncio"))
        e(900.0, "accesso", "corwin entra (192.0.2.45)")
        e(700.0, "uccisione", "Ines Varga uccide uno sciacallo mutato (livello 13)", jo("specie" to "sciacallo_mutato"))
        e(600.0, "accesso", "mirella entra (192.0.2.52)")
        e(240.0, "livello", "Mirella Fosco sale al livello 7")
        e(90.0, "uccisione", "Corwin Hale uccide uno sciacallo mutato (livello 10)", jo("specie" to "sciacallo_mutato"))
    }
    private val frasiEvento = listOf(
        "uccisione" to "Ines Varga uccide un byakhee (livello 31)", "livello" to "Corwin Hale sale al livello 13",
        "uccisione" to "Annabel Crane uccide un ghoul affamato (livello 18)", "uscita" to "tobias esce", "accesso" to "tobias entra (192.0.2.31)",
        "uccisione" to "Mirella Fosco uccide un cultista incappucciato (livello 9)")
    private var prossimoEvento = 0

    private val log = ArrayList<Pair<String, String>>()
    private val fmtLog = SimpleDateFormat("yy-MM-dd HH:mm:ss", Locale.ITALY)
    private fun riga(file: String, testo: String, ts: Double = ora()) { log.add(file to "${fmtLog.format(Date((ts * 1000).toLong()))} [-] $testo") }

    init {
        val t = t0 - 3 * 3600
        listOf(
            "server" to "Evennia Server successfully started.", "portal" to "Evennia Portal 6.1.0 started.", "portal" to "telnet: listening on 127.0.0.1:4000",
            "portal" to "webserver-proxy: listening on 127.0.0.1:4001", "portal" to "websocket: listening on 127.0.0.1:4002",
            "server" to "regia: API in ascolto su 127.0.0.1:4010", "server" to "regolazioni: 2 valori dal pannello applicati",
            "server" to "Loaded 240 rooms, 612 exits, 57 NPCs.", "server" to "Script globali: battito_mostri, ripopolamento, sopravvivenza, meteo_e_luna, interessi_banca",
            "portal" to "Connection from 192.0.2.38 (telnet)", "server" to "Logged in: ines(account 13) 192.0.2.38 (Session(s): 1)",
            "server" to "[WW] orologio_eventi: timer fermo dopo il reload, da riarmare", "portal" to "Connection from 192.0.2.24 (telnet)",
            "server" to "Logged in: annabel(account 11) 192.0.2.24 (Session(s): 2)", "portal" to "Connection from 192.0.2.31 (websocket)",
            "server" to "Logged in: tobias(account 12) 192.0.2.31 (Session(s): 3)",
            "server" to "Traceback (most recent call last):", "server" to "  File \"world/mostri_movimento.py\", line 212, in battito",
            "server" to "KeyError: 'bestia_lunare'", "server" to "battito_mostri: ripreso al giro successivo",
            "portal" to "Connection from 192.0.2.45 (telnet)", "server" to "Logged in: corwin(account 14) 192.0.2.45 (Session(s): 4)",
            "server" to "ripopolamento: 6 mostri ricreati in arkham (zona vuota da 600 s)",
            "portal" to "Connection from 192.0.2.52 (websocket)", "server" to "Logged in: mirella(account 15) 192.0.2.52 (Session(s): 5)",
            "server" to "combattimento: Mirella Fosco contro un cultista incappucciato (Via Water)",
        ).forEachIndexed { i, (f, s) -> riga(f, s, t + i * 400) }
    }
    private val frasiLog = listOf("server" to "battito_mostri: 14 mostri mossi, 2 frasi d'ambiente", "server" to "sopravvivenza: fame e sete aggiornate per 5 personaggi",
        "portal" to "Connection from 198.51.100.7 (telnet)", "server" to "ripopolamento: niente da fare", "server" to "meteo_e_luna: luna piena, nebbia su Arkham",
        "portal" to "Connection from 198.51.100.7 (telnet) closed")

    private fun registro() = jl(listOf(
        jo("ts" to (ora() - 300).toLong(), "utente" to "admin", "ip" to "192.0.2.10", "azione" to "azione ristora", "dettagli" to jo("personaggio_id" to 205), "ok" to true, "esito" to "Mirella Fosco ristorata"),
        jo("ts" to (t0 - 1200).toLong(), "utente" to "admin", "ip" to "192.0.2.10", "azione" to "azione annuncio", "dettagli" to jo("it" to "Stanotte la luna è piena: occhi aperti nel cimitero.", "en" to "The moon is full tonight: keep your eyes open in the cemetery."), "ok" to true, "esito" to "annuncio a 5 sessioni"),
        jo("ts" to (t0 - 3600).toLong(), "utente" to "admin", "ip" to "192.0.2.10", "azione" to "azione regolazione", "dettagli" to jo("chiave" to "MOLTIPLICATORE_XP", "valore" to 1.5), "ok" to true, "esito" to "Moltiplicatore globale dell'esperienza: da 1 a 1.5"),
        jo("ts" to (t0 - 3700).toLong(), "utente" to "admin", "ip" to "192.0.2.10", "azione" to "accesso", "dettagli" to JSONObject(), "ok" to true, "esito" to "entrato"),
        jo("ts" to (t0 - 86400 - 4800).toLong(), "utente" to "admin", "ip" to "192.0.2.10", "azione" to "azione banna", "dettagli" to jo("account_id" to 19, "motivo" to "furti ripetuti fuori dalle missioni"), "ok" to true, "esito" to "bartolo bannato"),
        jo("ts" to (t0 - 86400 * 3 - 15_100).toLong(), "utente" to "admin", "ip" to "192.0.2.10", "azione" to "gioco riavvia", "dettagli" to jo("attesa_s" to 60, "annuncio" to true), "ok" to true, "esito" to "ok"),
        jo("ts" to (t0 - 86400 * 3 - 16_000).toLong(), "utente" to "amdin", "ip" to "198.51.100.77", "azione" to "accesso", "dettagli" to JSONObject(), "ok" to false, "esito" to "credenziali sbagliate"),
    ))

    // ------------------------------------------------------------------ regolazioni (le voci vere del gioco, alcune cambiate)
    private val regolazioni = mutableListOf(
        reg("MOLTIPLICATORE_XP", "Esperienza", "Moltiplicatore globale dell'esperienza", "Moltiplica tutta l'esperienza guadagnata (uccisioni e dibattiti). 1 = normale, 2 = doppia (per un fine settimana di eventi), 0,5 = dimezzata.", "float", 0.1, 10.0, 1.0, 1.5),
        reg("XP_BASE_PER_LIVELLO", "Esperienza", "XP base per livello", "Esperienza necessaria per salire dal livello n al successivo: questo valore per (n + 1). Più alto = si sale più lentamente.", "int", 10.0, 10000.0, 1000, 1000),
        reg("XP_PERSA_PER_MORTE", "Esperienza", "XP persa a ogni morte", "Esperienza tolta a ogni morte, oltre la soglia di livello qui sotto.", "int", 0.0, 100000.0, 500, 500),
        reg("TRAINS_PER_LIVELLO", "Esperienza", "Train per livello", "Sessioni di allenamento (TRAIN) guadagnate a ogni nuovo livello.", "int", 0.0, 20.0, 1, 1),
        reg("PROBABILITA_MOVIMENTO", "Mostri", "Probabilità che un mostro si sposti", "A ogni giro dello script dei mostri, probabilità che ciascun mostro vagante cambi stanza (frazione: 0,25 = 25%).", "float", 0.0, 1.0, 0.25, 0.3),
        reg("MARGINE_AGGRESSIONE", "Mostri", "Margine di aggressione", "Un mostro aggressivo attacca a vista solo i personaggi di livello non superiore al suo più questo margine.", "int", -50.0, 500.0, 5, 5),
        reg("BONUS_DANNO_LUNA_PIENA", "Mostri", "Danno in più con la luna piena", "Danno aggiunto a ogni colpo dei mostri sensibili alla luna quando la luna è piena.", "int", 0.0, 100.0, 3, 3),
        reg("INTERVALLO_ZONA_VUOTA", "Mostri", "Ripopolamento di una zona vuota (secondi)", "Ogni quanti secondi si ripopolano i mostri di una zona dove non c'è nessun giocatore.", "int", 30.0, 86400.0, 600, 600),
        reg("LIVELLO_NEWBIE_MAX", "PK e taglie", "Livello massimo da novizio", "Ultimo livello in cui un personaggio conta come novizio (protetto dal PK).", "int", 0.0, 1000.0, 10, 10),
        reg("PROBABILITA_NESSUNA_MISSIONE", "PK e taglie", "Probabilità che non ci siano missioni", "Percentuale di richieste di missione a cui l'ufficio risponde che non c'è nulla.", "percento", 0.0, 100.0, 20, 20),
        reg("TEMPO_LANCIO_SECONDI", "Magia", "Tempo di lancio (secondi)", "Secondi fra l'inizio del lancio di un incantesimo e il suo effetto.", "int", 0.0, 30.0, 3, 3),
        reg("PROBABILITA_INTERRUZIONE_COMBATTIMENTO", "Magia", "Interruzione del lancio in combattimento", "Percentuale di probabilità che un colpo subito interrompa un incantesimo in corso.", "percento", 0.0, 100.0, 25, 25),
        reg("SOGLIA_ERRATICO", "Sanità", "Soglia delle azioni erratiche", "Sotto questa sanità il personaggio rischia azioni erratiche (follia).", "int", 0.0, 1000.0, 30, 30),
        reg("TASSO_INTERESSE", "Economia", "Interesse bancario", "Interesse pagato sui depositi a ogni scadenza dello script della banca (frazione: 0,01 = 1%).", "float", 0.0, 0.5, 0.01, 0.01),
        reg("COSTO_RIPARAZIONE_PER_PUNTO", "Economia", "Riparazione: oro per punto", "Oro chiesto dai riparatori per ogni punto di condizione recuperato.", "int", 0.0, 1000.0, 2, 2),
        reg("LIVELLO_PRIMO_REMORT", "Remort", "Livello per il primo remort", "Livello della professione attiva richiesto per il primo remort.", "int", 1.0, 10000.0, 50, 50),
        reg("DURATA_DECADIMENTO_MINUTI", "Sopravvivenza", "Durata dei cadaveri (minuti)", "Minuti reali prima che un cadavere si dissolva.", "int", 1.0, 1440.0, 15, 15),
    )
    private fun reg(k: String, g: String, n: String, d: String, t: String, lo: Double, hi: Double, pred: Any, v: Any) =
        jo("chiave" to k, "gruppo" to g, "nome" to n, "descrizione" to d, "tipo" to t, "min" to lo, "max" to hi, "predefinito" to pred, "valore" to v)

    // ------------------------------------------------------------------ statistiche e telemetria
    private fun statistiche(): JSONObject {
        fun cl(k: (Finto) -> Int) = jl(pg.sortedByDescending(k).take(6).map { jo("id" to it.id, "nome" to it.nome, "valore" to k(it)) })
        return jo(
            "account" to jo("totale" to 23, "per_lingua" to jo("it" to 15, "en" to 8), "nuovi_7g" to 3, "nuovi_30g" to 7, "attivi_7g" to 12),
            "personaggi" to jo("totale" to 31, "per_razza" to jo("Umano" to 17, "Profondo" to 5, "Mi-Go" to 3, "Yithiano" to 2, "Zoog" to 3, "Shoggoth" to 1),
                "per_professione" to jo("Investigatore" to 7, "Professore" to 5, "Occultista" to 6, "Medico" to 4, "Giornalista" to 3, "Archivista" to 2, "Contrabbandiere" to 2, "Esploratore" to 2),
                "per_livello" to jo("1-10" to 11, "11-25" to 10, "26-50" to 7, "51-100" to 3), "remort" to 2),
            "economia" to jo("oro_in_tasca" to 18_420, "oro_in_banca" to 96_300,
                "piu_ricchi" to jl(pg.sortedByDescending { it.oro + it.banca }.take(5).map { jo("id" to it.id, "nome" to it.nome, "oro" to it.oro, "banca" to it.banca, "totale" to it.oro + it.banca) })),
            "classifiche" to jo("livello" to cl { it.livello }, "xp" to cl { it.xp }, "uccisioni" to cl { it.uccisi }, "morti" to cl { it.morti }),
            "eventi" to jo("morti_7g" to 6, "livelli_7g" to 19, "accessi_7g" to 87, "uccisioni_mostri_7g" to 412, "pk_7g" to 1),
            "mostri" to jo("vivi" to 38, "per_specie" to jo("ghoul" to 9, "cultista" to 8, "sciacallo_mutato" to 6, "ibrido_profondo" to 5, "marinaio_annegato" to 3,
                "mummia_custode" to 2, "byakhee" to 2, "gug" to 1, "bestia_lunare" to 1, "shoggoth_minore" to 1)),
            "mondo" to jo("stanze_per_area" to JSONObject().apply {
                stanze.keys().asSequence().map { stanze.getJSONObject(it).str("area").ifBlank { "nessuna" } }.groupingBy { it }.eachCount().forEach { (k, v) -> put(k, v) }
            }))
    }

    private fun telemetria(periodo: String): JSONObject {
        val (durata, passo) = when (periodo) { "24h" -> 86400 to 300; "7g" -> 7 * 86400 to 1800; "30g" -> 30 * 86400 to 7200; else -> 7200 to 30 }
        val fine = ora().toLong(); val n = durata / passo
        val r = Random(periodo.hashCode())
        val ts = (0 until n).map { fine - (n - 1 - it) * passo.toLong() }
        // connessi: più gente la sera, e un riavvio tre giorni fa
        fun sera(t: Long): Double { val h = ((t / 3600.0 + 1) % 24); return max(0.0, 2.6 + 3.2 * cos((h - 21.5) / 24 * 2 * PI)) }
        val spento = { t: Long -> t in (avviato.toLong() - 160)..avviato.toLong() }
        val conn = ts.map { t -> if (spento(t)) 0.0 else (sera(t) + 0.7 * sin(t / 1700.0) + 0.4).roundToInt().coerceAtLeast(0).toDouble().let { if (t > fine - 1200) connessi.size.toDouble() else it } }
        val it_ = conn.map { (it * 0.62).roundToInt().toDouble() }
        val en = conn.mapIndexed { i, c -> c - it_[i] }
        fun s(f: (Int, Long) -> Double?) = jl(ts.mapIndexed { i, t -> if (spento(t) && periodo != "2h") null else f(i, t)?.let { v -> (v * 100).roundToInt() / 100.0 } })
        return jo("periodo" to periodo, "passo" to if (passo == 30) null else passo, "da" to fine - durata, "a" to fine, "campionamento_s" to 30,
            "ts" to jl(ts), "connessi_max" to jl(conn.map { it + if (passo > 30) 1 else 0 }),
            "serie" to jo(
                "acceso" to s { _, t -> if (spento(t)) 0.0 else 1.0 }, "connessi" to s { i, _ -> conn[i] }, "conn_it" to s { i, _ -> it_[i] }, "conn_en" to s { i, _ -> en[i] },
                "mostri" to s { i, _ -> 36.0 + (i * 7 % 5) + r.nextInt(3) }, "oggetti" to s { i, _ -> 2860.0 + (i % 40) * 0.6 + r.nextInt(4) },
                "cpu_server" to s { i, _ -> 3.0 + conn[i] * 1.4 + r.nextDouble() * 3 }, "rss_server" to s { i, _ -> 196.0 + i * 18.0 / n + r.nextDouble() * 2 },
                "cpu_portal" to s { _, _ -> 0.4 + r.nextDouble() * 0.8 }, "rss_portal" to s { _, _ -> 70.0 + r.nextDouble() },
                "cpu_host" to s { i, _ -> 9.0 + conn[i] * 2 + r.nextDouble() * 9 }, "mem_host" to s { _, _ -> 42.0 + r.nextDouble() * 3 },
                "carico" to s { i, _ -> 0.35 + conn[i] * 0.08 + r.nextDouble() * 0.4 }))
    }

    private fun canali() = ja(
        jo("nome" to "Pubblico", "alias" to ja("pub", "public"), "descrizione" to "Il canale di tutti, in tutte e due le lingue", "iscritti" to 21,
            "silenziati" to ja(jo("id" to 19, "nome" to "bartolo")), "banditi" to JSONArray(), "zittiti_da_se" to JSONArray()),
        jo("nome" to "Aiuto", "alias" to ja("help"), "descrizione" to "Domande dei nuovi arrivati", "iscritti" to 14, "silenziati" to JSONArray(), "banditi" to JSONArray()),
        jo("nome" to "Staff", "alias" to ja("st"), "descrizione" to "Solo lo staff", "iscritti" to 3, "silenziati" to JSONArray(), "banditi" to JSONArray()))

    private fun storia(nome: String) = jl(when (nome) {
        "Pubblico" -> listOf("Annabel Crane: qualcuno ha visto Tobias? Doveva portarmi il Necronomicon...", "Tobias Weld: on my way, the library closes at midnight",
            "Ines Varga: occhio al cimitero stanotte, c'è la luna piena", "Corwin Hale: anyone in Cairo? the bazaar is full of jackals", "Mirella Fosco: aiuto! un cultista in Via Water!",
            "Annabel Crane: arrivo, resisti")
        "Aiuto" -> listOf("Edda Rinaldi: come si torna all'università?", "Ines Varga: scrivi RECALL, ti porta alla Sala Comune", "Edda Rinaldi: grazie!")
        else -> listOf("Silas Pembroke: ho sistemato le uscite della Missione di San Rospo", "admin: bene, domani COSTRUISCIMONDO")
    }.mapIndexed { i, t -> jo("ts" to (ora() - (60 - i * 9) * 60).toLong(), "testo" to "[$nome] $t") })

    // ------------------------------------------------------------------ le rotte
    override suspend fun leggi(percorso: String, parametri: Map<String, Any?>): Any = withContext(Dispatchers.Default) {
        delay(120)
        val p = percorso.substringBefore('?')
        Regex("^/api/personaggio/(\\d+)$").find(p)?.let { m -> return@withContext scheda(pg.firstOrNull { it.id == m.groupValues[1].toInt() } ?: throw ErrorePannello("personaggio non trovato", 404)) }
        Regex("^/api/account/(\\d+)$").find(p)?.let { m ->
            val id = m.groupValues[1].toInt()
            val f = pg.firstOrNull { it.accountId == id }
            return@withContext (f?.let { voceAccount(it) } ?: account().oggetti().firstOrNull { it.optInt("id") == id } ?: throw ErrorePannello("account non trovato", 404)).apply {
                put("indirizzi_recenti", ja(jo("indirizzo" to "192.0.2.${20 + id}", "ts" to (ora() - 2400).toLong()), jo("indirizzo" to "198.51.100.${id * 3}", "ts" to (t0 - 86400 * 4).toLong())))
            }
        }
        Regex("^/api/stanza/(\\d+)$").find(p)?.let { m -> return@withContext stanza(m.groupValues[1].toInt()) }
        Regex("^/api/canale/([^/]+)/storia$").find(p)?.let { m -> return@withContext storia(java.net.URLDecoder.decode(m.groupValues[1], "UTF-8")) }
        when (p) {
            "/api/io" -> jo("ok" to true, "utente" to "admin", "scade" to (ora() + 43200).toLong(), "versione" to "1.0")
            "/api/stato" -> stato()
            "/api/sessioni" -> { cammina(); sessioni() }
            "/api/account" -> account()
            "/api/personaggi" -> { cammina(); jl(pg.map { vocePg(it) }) }
            "/api/eventi" -> {
                val dopo = (parametri["dopo"] as? Number)?.toDouble() ?: 0.0
                val lim = (parametri["limite"] as? Number)?.toInt() ?: 100
                jl(synchronized(eventi) { eventi.filter { it.optDouble("ts") > dopo }.takeLast(lim) })
            }
            "/api/statistiche" -> statistiche()
            "/api/regolazioni" -> jl(regolazioni)
            "/api/canali" -> canali()
            "/api/ban" -> jo("account" to jl(pg.filter { it.bannato }.map { jo("indice" to 1, "nome" to it.account, "account_id" to it.accountId, "data" to "Sat Dec 12 21:40:11 2026", "motivo" to "furti ripetuti fuori dalle missioni") }),
                "indirizzi" to ja(jo("indice" to 2, "indirizzo" to "203.0.113.*", "data" to "Thu Dec 10 09:12:40 2026", "motivo" to "bot di registrazione")))
            "/api/mappa" -> JSONObject(layout.toString()).put("dal_vivo", true)
            "/api/posizioni" -> posizioni()
            "/api/telemetria" -> telemetria((parametri["periodo"] ?: "2h").toString())
            "/api/registro" -> registro().let { r -> val q = parametri["cerca"]?.toString()?.lowercase(); if (q.isNullOrBlank()) r else jl(r.oggetti().filter { it.toString().lowercase().contains(q) }) }
            "/api/log" -> {
                val f = parametri["file"]?.toString() ?: "server"
                jo("file" to f, "percorso" to "game/server/logs/$f.log", "esiste" to true, "righe" to jl(synchronized(log) { log.filter { it.first == f }.map { it.second } }))
            }
            "/api/impostazioni" -> jo("campionamento_s" to 30, "attesa_spegnimento_s" to 60, "limiti" to jo("campionamento_s" to ja(10, 600), "attesa_spegnimento_s" to ja(0, 900)),
                "utente" to "admin", "versione" to "1.0", "api" to "127.0.0.1:4010", "gioco_dir" to "/home/balthasar/Claude/balthasar-cthulhumud/game",
                "interruttore_motore" to "/var/lib/balthasar/interruttori/motore/cthulhumud", "sessioni_attive" to 2)
            else -> jo("ok" to true)
        }
    }

    override suspend fun post(percorso: String, corpo: JSONObject, secondi: Int): JSONObject = withContext(Dispatchers.Default) {
        delay(if (corpo.optString("tipo") == "costruisci_mondo") 2500 else 300)
        when (percorso) {
            "/api/azione" -> azioneFinta(corpo)
            "/api/gioco" -> jo("ok" to true, "testo" to "Dimostrazione: il gioco non si ferma davvero.")
            "/api/gioco/annulla" -> jo("ok" to true, "testo" to "Annullato.")
            else -> jo("ok" to true, "testo" to "Dimostrazione: salvato per finta.")
        }
    }

    private fun azioneFinta(c: JSONObject): JSONObject {
        val tipo = c.optString("tipo")
        val p = pg.firstOrNull { it.id == c.optInt("personaggio_id") }
        synchronized(eventi) { eventi.add(jo("ts" to ora(), "tipo" to "admin", "testo" to "Regia: $tipo" + (p?.let { " (${it.nome})" } ?: ""), "dati" to jo("tipo" to tipo))) }
        return when (tipo) {
            "comando" -> {
                val t = c.optString("testo").trim()
                jo("ok" to true, "testo" to "eseguito", "uscita" to when (t.split(" ")[0].lowercase().trimStart('@')) {
                    "who" -> "|wGiocatori connessi:|n\n" + connessi.joinToString("\n") { "  ${it.nome.padEnd(16)} liv. ${it.livello.toString().padStart(3)}  ${nomeStanza(it.stanza)}" } + "\n${connessi.size} connessi."
                    "py", "shutdown", "reset", "batchcode" -> throw ErrorePannello("comando rifiutato dalla regia", 403)
                    else -> "Dimostrazione: «$t» non va da nessuna parte.\nTutto tace ad Arkham."
                })
            }
            "regolazione", "ripristina_regolazione" -> {
                val r = regolazioni.firstOrNull { it.str("chiave") == c.optString("chiave") } ?: throw ErrorePannello("regolazione sconosciuta", 404)
                val prima = r.opt("valore")
                r.put("valore", if (tipo == "regolazione") c.opt("valore") else r.opt("predefinito"))
                jo("ok" to true, "testo" to "${r.str("nome")}: da $prima a ${r.opt("valore")}")
            }
            "ristora" -> { p?.let { it.hp = it.hpMax; it.sanita = it.sanitaMax; it.combatte = false }; jo("ok" to true, "testo" to "${p?.nome ?: "?"} ristorato") }
            "congela", "scongela" -> { p?.congelato = tipo == "congela"; jo("ok" to true, "testo" to "${p?.nome ?: "?"} ${if (tipo == "congela") "congelato" else "scongelato"}") }
            "teletrasporta" -> { p?.stanza = c.optInt("stanza_id"); jo("ok" to true, "testo" to "${p?.nome ?: "?"} portato in ${nomeStanza(c.optInt("stanza_id"))}") }
            "wizlock" -> { wizlock = c.optBoolean("attivo"); jo("ok" to true, "testo" to if (wizlock) "Wizlock attivo" else "Wizlock tolto") }
            "riarma_script" -> { scriptRiarmato = true; jo("ok" to true, "testo" to "Script ${c.optString("chiave")} riarmato") }
            "costruisci_mondo" -> jo("ok" to true, "testo" to "COSTRUISCIMONDO completato",
                "riepilogo" to "Dimostrazione: 240 stanze controllate, 612 uscite, 57 PNG; 0 create, 0 modificate, 0 errori.")
            else -> jo("ok" to true, "testo" to "Dimostrazione: «$tipo» non va da nessuna parte.")
        }
    }

    // ------------------------------------------------------------------ flusso finto
    suspend fun flussoFinto(evento: (String, String) -> Unit) {
        var k = 0
        while (true) {
            if (k % 3 == 0) evento("stato", stato().toString())
            if (k % 6 == 2) {
                val (f, t) = frasiLog[(k / 6) % frasiLog.size]
                synchronized(log) { riga(f, t) }
                evento("log", jo("file" to f, "righe" to ja(log.last().second)).toString())
            }
            if (k % 11 == 7) {
                val (tipo, testo) = frasiEvento[prossimoEvento++ % frasiEvento.size]
                val e = jo("ts" to ora(), "tipo" to tipo, "testo" to testo, "dati" to JSONObject())
                synchronized(eventi) { eventi.add(e) }
                evento("evento", e.toString())
            }
            k++
            delay(2000)
        }
    }
}
