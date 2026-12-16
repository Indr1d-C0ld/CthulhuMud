package army.dns.timrouter.cthulhumud.regia

import android.app.Application
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.runInterruptible
import org.json.JSONArray
import org.json.JSONObject

enum class Sezione(val titolo: String) {
    Panoramica("Panoramica"), Mappa("Mappa"), Giocatori("Giocatori"), Console("Console"), Altro("Altro"),
    Moderazione("Moderazione"), Regolazioni("Regolazioni"), Statistiche("Statistiche"), Telemetria("Telemetria"),
    Eventi("Eventi"), Mondo("Mondo"), Impostazioni("Impostazioni");

    val radice get() = ordinal <= Altro.ordinal
}

/** Pagina di dettaglio aperta sopra una sezione: scheda di un personaggio, di un account, di una stanza. */
sealed interface Dettaglio {
    val titolo: String
    data class Personaggio(val id: Int, val nome: String) : Dettaglio { override val titolo get() = nome }
    data class Account(val id: Int, val nome: String) : Dettaglio { override val titolo get() = "Account $nome" }
    data class Stanza(val id: Int, val nome: String) : Dettaglio { override val titolo get() = nome.ifBlank { "Stanza #$id" } }
}

data class Vista(val sezione: Sezione, val dettaglio: Dettaglio?)

/** Una riga della console: dal log di server o portal, oppure scritta dall'app (comando e risposta). */
data class RigaLog(val chiave: Long, val fonte: String, val testo: String)

/** Dove portare la mappa alla prossima apertura. */
data class RichiestaMappa(val stanzaId: Int? = null, val personaggioId: Int? = null)

/** La vista della mappa (area, piano, centro, zoom, strati): resta fra una pagina e l'altra. */
class StatoMappa {
    var vista by mutableStateOf("insieme")
    var piano by mutableIntStateOf(0)
    var mostri by mutableStateOf(true)
    var png by mutableStateOf(false)
    var cx by mutableFloatStateOf(Float.NaN)
    var cy by mutableFloatStateOf(Float.NaN)
    var scala by mutableFloatStateOf(1f)
}

/**
 * Stato dell'app: accesso, stato del gioco in tempo reale (flusso SSE della regia, con un
 * aggiornamento di riserva ogni 15 secondi se il flusso cade), eventi, log, navigazione, azioni.
 */
class Regia(app: Application) : AndroidViewModel(app) {
    var pannello: Pannello? by mutableStateOf(null); private set
    var accedendo by mutableStateOf(false); private set
    var erroreAccesso by mutableStateOf<String?>(null); private set
    var utente by mutableStateOf(""); private set
    var versionePannello by mutableStateOf(""); private set
    var dimostrazione by mutableStateOf(false); private set

    /** Lo stato pubblico del pannello: acceso, api_ok, api {…}, server, portal, host, in_corso, motore_spento. */
    var stato by mutableStateOf<JSONObject?>(null); private set
    var collegato by mutableStateOf(false); private set
    /** Eventi del registro del gioco, i più recenti per primi. */
    var eventi by mutableStateOf<List<JSONObject>>(emptyList()); private set
    val log = mutableStateListOf<RigaLog>()
    private var chiaveLog = 0L

    /** La mappa calcolata dal pannello (/api/mappa): aree, stanze, collegamenti. Si carica una volta. */
    var layout by mutableStateOf<JSONObject?>(null); private set
    private var caricoLayout: Job? = null

    var sezione by mutableStateOf(Sezione.Panoramica); private set
    var dettaglio by mutableStateOf<Dettaglio?>(null); private set
    private val pila = ArrayDeque<Vista>()
    var richiestaMappa by mutableStateOf<RichiestaMappa?>(null)
    var mappa = StatoMappa(); private set

    var messaggio by mutableStateOf<String?>(null)

    /**
     * Audit del 15 dicembre 2026 (APP-16): quando è arrivato l'ultimo stato buono e quanti giri di
     * lettura sono falliti di fila. Dopo due la regia si dà per irraggiungibile: lo stato mostrato è
     * vecchio e lo si dice, invece di continuare a mostrare «Acceso» in verde.
     */
    var statoAlle by mutableStateOf<Double?>(null); private set
    var giriFalliti by mutableIntStateOf(0); private set
    val statoVecchio: Boolean get() = !dimostrazione && giriFalliti >= 2

    /** Audit del 15 dicembre 2026 (APP-19): azioni partite e senza ancora una risposta. */
    var inCorso by mutableIntStateOf(0); private set

    private var flussoJob: Job? = null
    private var riservaJob: Job? = null
    private var accessoJob: Job? = null
    @Volatile private var ricevuto = false

    init {
        Sentinella.migraDalla101(app)
        Credenziali.leggi(app)?.let { accedi(it, salva = false) }
    }

    // ------------------------------------------------------------------ navigazione
    fun vai(s: Sezione) {
        if (s == sezione && dettaglio == null) return
        if (s.radice) pila.clear() else pila.addLast(Vista(sezione, dettaglio))
        sezione = s; dettaglio = null
    }

    fun apri(d: Dettaglio) {
        if (d == dettaglio) return
        pila.addLast(Vista(sezione, dettaglio))
        dettaglio = d
    }

    fun apriPersonaggio(id: Int, nome: String) = apri(Dettaglio.Personaggio(id, nome))
    fun apriStanza(id: Int, nome: String = "") = apri(Dettaglio.Stanza(id, nome.ifBlank { nomeStanza(id) }))

    /** Porta la mappa su una stanza o su un personaggio, da qualunque pagina. */
    fun mostraSullaMappa(stanzaId: Int? = null, personaggioId: Int? = null) {
        richiestaMappa = RichiestaMappa(stanzaId, personaggioId)
        if (sezione != Sezione.Mappa || dettaglio != null) { pila.addLast(Vista(sezione, dettaglio)); sezione = Sezione.Mappa; dettaglio = null }
    }

    fun indietro(): Boolean {
        val p = pila.removeLastOrNull()
        if (p != null) { sezione = p.sezione; dettaglio = p.dettaglio; return true }
        if (dettaglio != null) { dettaglio = null; return true }
        if (sezione != Sezione.Panoramica) { sezione = Sezione.Panoramica; return true }
        return false
    }

    val radice: Boolean get() = sezione.radice && dettaglio == null

    // ------------------------------------------------------------------ accesso
    /**
     * Entra nella regia. [salva] falso: l'accesso automatico all'avvio, con le credenziali e la
     * sessione salvate (APP-4: se la sessione è ancora buona non si rifà l'accesso).
     */
    /**
     * Revisione della 1.0.2: un accesso annullato resta vivo finché la sua chiamata di rete non torna
     * (fino a 40 s), e il suo `finally` azzerava lo stato dell'accesso partito dopo; quello poteva poi
     * prendere il posto della dimostrazione (APP-2). Ogni accesso ha un numero: solo l'ultimo conta.
     */
    private var generazioneAccesso = 0

    fun accedi(a: Accesso, salva: Boolean = true) {
        if (accedendo) return
        val app = getApplication<Application>()
        if (ReteLocale.manca(app, a.indirizzo)) { erroreAccesso = ReteLocale.spiegazione; return }
        accedendo = true; erroreAccesso = null
        val mio = ++generazioneAccesso
        accessoJob = viewModelScope.launch {
            try {
                val p = Pannello(a.indirizzo, a.utente, a.password)
                p.suRifiuto = { r -> viewModelScope.launch(Dispatchers.Main) { accessoPerso(p, r) } }
                p.suNuovaSessione = { c, scade -> Credenziali.salvaSessione(app, a.indirizzo, a.utente, c, scade) }
                val salvata = if (salva) null else Credenziali.sessione(app, a.indirizzo, a.utente)
                if (salvata != null) p.cookie = salvata else p.accedi()
                val io = p.oggetto("/api/io")
                // Audit del 15 dicembre 2026 (APP-2): se nel frattempo si è aperta la dimostrazione
                // (o un altro accesso), questo risultato non deve prenderne il posto.
                if (mio != generazioneAccesso || dimostrazione || pannello != null) return@launch
                utente = io.str("utente"); versionePannello = io.str("versione")
                if (salva) Credenziali.salva(app, a)
                pannello = p
                avviaFlusso()
            } catch (e: CancellationException) { throw e } catch (e: Exception) {
                if (mio != generazioneAccesso || dimostrazione) return@launch
                // l'accesso automatico con la password salvata rifiutato (cambiata): la si dimentica (APP-1).
                // Revisione della 1.0.2: senza sessione salvata il 401 arriva da accedi() come
                // ErrorePannello semplice, non come AccessoRifiutato.
                if (!salva && e is ErrorePannello && e.codice == 401) Credenziali.dimentica(app)
                erroreAccesso = e.message ?: e.toString()
            } finally { if (mio == generazioneAccesso) { accedendo = false; accessoJob = null } }
        }
    }

    /** Audit del 15 dicembre 2026 (APP-2): «Annulla» durante un accesso lento. */
    fun annullaAccesso() {
        generazioneAccesso++
        accessoJob?.cancel(); accessoJob = null
        accedendo = false
    }

    /**
     * Revisione della 1.0.2: su Android 17 l'accesso automatico verso la rete di casa si fermava
     * senza chiedere il permesso, e «Entra» restava spento finché non si riscriveva la password.
     * Vero se ci sono credenziali salvate e serve solo il permesso: la schermata offre «Concedi e riprova».
     */
    fun soloPermessoReteManca(): Boolean {
        val salvate = Credenziali.leggi(getApplication()) ?: return false
        return ReteLocale.manca(getApplication(), salvate.indirizzo)
    }

    fun riprovaConLeCredenzialiSalvate() {
        val salvate = Credenziali.leggi(getApplication()) ?: return
        accedi(salvate, salva = false)
    }

    /**
     * Il pannello non accetta più il rientro automatico (APP-1): si ferma tutto, si torna alla
     * schermata d'accesso con il motivo e, se la password è cambiata, la si dimentica. La
     * Sentinella, senza credenziali, smette di provare.
     */
    private fun accessoPerso(p: Pannello, r: AccessoRifiutato) {
        if (p !== pannello) return
        fermaFlusso()
        pannello = null; stato = null; log.clear(); eventi = emptyList(); layout = null; caricoLayout = null
        sezione = Sezione.Panoramica; dettaglio = null; pila.clear(); richiestaMappa = null; mappa = StatoMappa()
        statoAlle = null; giriFalliti = 0
        Credenziali.dimenticaSessione(getApplication())
        if (r.codice == 401) Credenziali.dimentica(getApplication())
        erroreAccesso = r.message
    }

    /** Dati inventati (giocatori, account, numeri): per le immagini pubbliche e per provare l'app senza server. */
    fun avviaDimostrazione() {
        annullaAccesso()      // APP-2: un accesso ancora in corso non deve sostituire la dimostrazione
        erroreAccesso = null
        dimostrazione = true
        utente = "admin"; versionePannello = "1.0"
        pannello = PannelloFinto(getApplication())
        avviaFlusso()
    }

    fun esci() {
        val p = pannello
        val app = getApplication<Application>()
        fermaFlusso()
        pannello = null; stato = null; log.clear(); eventi = emptyList(); layout = null; caricoLayout = null
        sezione = Sezione.Panoramica; dettaglio = null; pila.clear(); richiestaMappa = null; mappa = StatoMappa()
        statoAlle = null; giriFalliti = 0
        if (!dimostrazione) {
            Credenziali.dimentica(app)
            // Audit del 15 dicembre 2026 (APP-5, APP-17): si ferma il lavoro della Sentinella senza
            // spegnere le notifiche (ripartono al rientro), e dal telefono spariscono cronologia dei
            // comandi e nomi dei connessi.
            Sentinella.ferma(app)
            Sentinella.dimenticaStato(app)
            StoriaComandi.cancella(app)
            // Revisione della 1.0.2: la notifica «La regia non risponde» non resta dopo l'uscita
            androidx.core.app.NotificationManagerCompat.from(app).cancel(5)
            viewModelScope.launch { p?.esci() }
        }
        dimostrazione = false
    }

    // ------------------------------------------------------------------ tempo reale
    fun avviaFlusso() {
        fermaFlusso()
        val p = pannello ?: return
        flussoJob = viewModelScope.launch(Dispatchers.IO) {
            // Audit del 15 dicembre 2026 (APP-16): attesa crescente (4, 8, 16… fino a 60 secondi)
            // fra un tentativo e l'altro, azzerata appena il flusso porta qualcosa; prima 4 secondi
            // fissi, e tre letture a ogni giro anche con la regia irraggiungibile.
            var attesa = 4_000L
            while (isActive) {
                ricevuto = false
                try {
                    // a ogni (ri)collegamento si rileggono stato, eventi e log: nel buco si può essere perso qualcosa
                    launch(Dispatchers.Main) { if (aggiornaStato()) { caricaEventi(); caricaLog() } }
                    if (p is PannelloFinto) { collegato = true; p.flussoFinto { n, d -> ricevi(p, n, d) } }
                    else runInterruptible { p.flusso { nome, dati -> ricevi(p, nome, dati) } }
                } catch (e: CancellationException) { throw e } catch (_: Exception) {}
                collegato = false
                if (ricevuto) attesa = 4_000L
                delay(attesa)
                attesa = minOf(attesa * 2, 60_000L)
            }
        }
        riservaJob = viewModelScope.launch {
            while (isActive) {
                delay(15_000)
                // con la regia irraggiungibile ci pensa il ciclo del flusso, con la sua attesa crescente
                if (!collegato && !statoVecchio) { if (aggiornaStato()) { caricaEventi(); caricaLog() } }
            }
        }
        caricaLayout()
    }

    fun fermaFlusso() {
        flussoJob?.cancel(); riservaJob?.cancel(); flussoJob = null; riservaJob = null; collegato = false
        pannello?.chiudiFlusso()       // la lettura dello stream è bloccante: la chiusura la sblocca
    }

    private fun ricevi(da: Pannello, nome: String, dati: String) {
        if (da !== pannello) { da.chiudiFlusso(); return }    // un flusso rimasto da una sessione chiusa
        collegato = true; ricevuto = true
        try {
            when (nome) {
                "stato" -> { val s = JSONObject(dati); viewModelScope.launch { stato = s; statoAlle = adesso(); giriFalliti = 0 } }
                "evento" -> { val e = JSONObject(dati); viewModelScope.launch { aggiungiEvento(e) } }
                "log" -> { val l = JSONObject(dati); viewModelScope.launch { aggiungiLog(l.str("file", "server"), l.arr("righe").stringhe()) } }
                "azione" -> { val a = JSONObject(dati); viewModelScope.launch { messaggio = esitoGioco(a) } }
            }
        } catch (_: Exception) {}
    }

    /** Rilegge lo stato; vero se la regia ha risposto. */
    suspend fun aggiornaStato(): Boolean {
        val p = pannello ?: return false
        return try {
            val j = p.oggetto("/api/stato")
            if (p === pannello) { stato = j; statoAlle = adesso(); giriFalliti = 0 }
            true
        } catch (e: CancellationException) { throw e } catch (e: Exception) {
            if (p !== pannello) return false
            giriFalliti++
            // APP-16: l'errore si dice una volta, non a ogni giro
            if (!collegato && giriFalliti == 1) messaggio = e.message
            false
        }
    }

    suspend fun caricaEventi() {
        val p = pannello ?: return
        try {
            val a = p.elenco("/api/eventi", mapOf("limite" to 60)).oggetti().reversed()
            if (p === pannello) eventi = a
        } catch (e: CancellationException) { throw e } catch (_: Exception) {}
    }

    private fun aggiungiEvento(e: JSONObject) {
        if (eventi.any { it.optDouble("ts") == e.optDouble("ts") && it.str("testo") == e.str("testo") }) return
        eventi = (listOf(e) + eventi).take(200)
    }

    /** Le ultime righe di server.log e portal.log, mescolate in ordine di tempo come nella pagina web. */
    suspend fun caricaLog() {
        val p = pannello ?: return
        try {
            val righe = ArrayList<Pair<String, String>>()
            for ((f, n) in listOf("server" to 800, "portal" to 300)) {
                val j = p.oggetto("/api/log", mapOf("file" to f, "righe" to n))
                j.arr("righe").stringhe().forEach { righe.add(f to it) }
                if (!j.optBoolean("esiste", true)) righe.add(f to "(il file ${j.str("percorso")} non c'è ancora)")
            }
            if (p !== pannello) return
            ordinaLog(righe)
            val locali = log.filter { it.fonte == "io" || it.fonte == "risposta" || it.fonte == "errore" }
            log.clear()
            log.addAll(righe.map { (f, t) -> RigaLog(++chiaveLog, f, t) })
            // i comandi dati dall'app restano in fondo, dopo il log ricaricato
            log.addAll(locali)
        } catch (e: CancellationException) { throw e } catch (_: Exception) {}
    }

    private fun aggiungiLog(file: String, righe: List<String>) {
        log.addAll(righe.map { RigaLog(++chiaveLog, file, it) })
        if (log.size > 4000) log.removeRange(0, log.size - 3200)
    }

    fun caricaLayout(forza: Boolean = false) {
        val p = pannello ?: return
        if (caricoLayout?.isActive == true || (layout != null && !forza)) return
        caricoLayout = viewModelScope.launch {
            try { val l = p.oggetto("/api/mappa"); if (p === pannello) layout = l }
            catch (e: CancellationException) { throw e } catch (_: Exception) {}
        }
    }

    // ------------------------------------------------------------------ azioni
    /**
     * Un'azione dell'API di regia (POST /api/azione) con l'esito in basso: il «testo» della
     * risposta, o [fatto] se c'è. Gli errori li mostra lei, già in italiano.
     */
    fun azione(corpo: JSONObject, fatto: String? = null, dopo: (JSONObject) -> Unit = {}) {
        val p = pannello ?: return
        viewModelScope.launch {
            inCorso++
            try {
                val r = p.azione(corpo)
                messaggio = fatto ?: r.str("testo").ifBlank { "Fatto." }
                dopo(r)
                if (corpo.optString("tipo") in setOf("wizlock", "riarma_script", "costruisci_mondo")) aggiornaStato()
            } catch (e: CancellationException) { throw e } catch (e: Exception) {
                messaggio = "Errore: " + (e.message ?: e.toString())
            } finally { inCorso-- }
        }
    }

    /** Un lavoro breve sul pannello, con l'errore in basso se va male. */
    fun conPannello(blocco: suspend () -> Unit) {
        viewModelScope.launch {
            inCorso++
            try { blocco() } catch (e: CancellationException) { throw e } catch (e: Exception) { messaggio = "Errore: " + (e.message ?: e.toString()) }
            finally { inCorso-- }
        }
    }

    /** Una POST qualunque del pannello (avvio e arresto, impostazioni) con l'esito in basso. */
    fun invia(percorso: String, corpo: JSONObject, dopo: (JSONObject) -> Unit = {}) {
        val p = pannello ?: return
        viewModelScope.launch {
            inCorso++
            try {
                val r = p.post(percorso, corpo)
                messaggio = r.str("testo").ifBlank { "Fatto." }
                dopo(r)
                aggiornaStato()
            } catch (e: CancellationException) { throw e } catch (e: Exception) {
                messaggio = "Errore: " + (e.message ?: e.toString())
            } finally { inCorso-- }
        }
    }

    /** Avvia, ferma, ricarica o riavvia il gioco (POST /api/gioco), con l'annuncio ai giocatori. */
    fun gioco(azione: String, attesa: Int = 0, annuncio: Boolean = true, testoIt: String = "", testoEn: String = "") =
        invia("/api/gioco", JSONObject().put("azione", azione).put("attesa_s", attesa).put("annuncio", annuncio)
            .put("testo_it", testoIt).put("testo_en", testoEn))

    fun annullaGioco() = invia("/api/gioco/annulla", JSONObject())

    /** COSTRUISCIMONDO: può durare minuti; il riepilogo resta qui anche se si cambia pagina. */
    var costruendo by mutableStateOf(false); private set
    var riepilogoCostruzione by mutableStateOf<String?>(null); private set

    fun costruisciMondo() {
        val p = pannello ?: return
        if (costruendo) return
        costruendo = true; riepilogoCostruzione = null
        viewModelScope.launch {
            try {
                val r = p.azione(JSONObject().put("tipo", "costruisci_mondo"))
                val rie = r.opt("riepilogo")
                riepilogoCostruzione = pulisci(when (rie) { is String -> rie; null, JSONObject.NULL -> r.str("uscita").ifBlank { r.str("testo") }; else -> rie.toString() }).ifBlank { "Fatto." }
                messaggio = "COSTRUISCIMONDO completato"
                caricaLayout(forza = true)
                aggiornaStato()
            } catch (e: CancellationException) { throw e } catch (e: Exception) {
                riepilogoCostruzione = "Errore: " + (e.message ?: e.toString())
                messaggio = "COSTRUISCIMONDO: " + (e.message ?: "errore")
            } finally { costruendo = false }
        }
    }

    /** Un comando di gioco come l'account #1: comando e risposta compaiono nella console. */
    fun comando(testo: String) {
        val p = pannello ?: return
        log.add(RigaLog(++chiaveLog, "io", "> $testo"))
        viewModelScope.launch {
            inCorso++
            try {
                val r = p.azione(JSONObject().put("tipo", "comando").put("testo", testo))
                val out = pulisci(r.str("uscita").ifBlank { r.str("testo") }).ifBlank { "(nessuna uscita)" }
                out.lines().forEach { log.add(RigaLog(++chiaveLog, "risposta", it)) }
            } catch (e: CancellationException) { throw e } catch (e: Exception) {
                log.add(RigaLog(++chiaveLog, "errore", e.message ?: e.toString()))
                messaggio = "Errore: " + (e.message ?: e.toString())
            } finally { inCorso-- }
        }
    }

    // ------------------------------------------------------------------ dati derivati
    val api: JSONObject get() = stato?.optJSONObject("api") ?: JSONObject()
    val apiOk: Boolean get() = stato?.optBoolean("api_ok") == true
    val acceso: Boolean get() = stato?.optBoolean("acceso") == true
    /**
     * Audit del 15 dicembre 2026 (APP-14): «connessi» conta solo chi è entrato con un account; le
     * sessioni ferme alla schermata d'ingresso (un bot, per esempio) sono [inAttesa].
     */
    val connessi: Int get() = if (apiOk) autenticati(api) else 0
    val inAttesa: Int get() = if (apiOk) (api.optInt("sessioni") - autenticati(api)).coerceAtLeast(0) else 0

    /** Nome di una stanza dalla mappa già caricata (vuoto se non c'è). */
    fun nomeStanza(id: Int): String = stanzaDelLayout(id)?.str("nome")?.let { pulisci(it) }.orEmpty()

    fun stanzaDelLayout(id: Int): JSONObject? {
        val l = layout ?: return null
        for (a in l.arr("aree").oggetti()) for (s in a.arr("stanze").oggetti())
            if (s.optInt("id") == id) return JSONObject(s.toString()).put("_area", a.str("id")).put("_area_nome", a.str("nome"))
        return null
    }

    override fun onCleared() { fermaFlusso() }

    companion object {
        val NOMI_AZIONE = mapOf("avvia" to "Avvio", "ferma" to "Arresto", "reload" to "Reload", "riavvia" to "Riavvio")
        fun esitoGioco(a: JSONObject): String {
            val n = NOMI_AZIONE[a.str("azione")] ?: a.str("azione")
            return "$n: " + when { a.optBoolean("ok") -> "fatto"; a.str("testo") == "annullato" -> "annullato"; else -> "non riuscito" }
        }
    }
}

/** Le sessioni entrate con un account, dallo stato dell'API (`connessi_lingue` conta solo quelle). */
fun autenticati(api: JSONObject): Int =
    api.optJSONObject("connessi_lingue")?.let { cl -> cl.keys().asSequence().sumOf { cl.optInt(it) } } ?: api.optInt("sessioni")

private val DATA_LOG = Regex("\\d{4}-\\d\\d-\\d\\d \\d\\d:\\d\\d:\\d\\d|\\d\\d-\\d\\d-\\d\\d \\d\\d:\\d\\d:\\d\\d")

/**
 * Mescola le righe di server.log e portal.log in ordine di tempo. Audit del 15 dicembre 2026
 * (APP-7): si ordinava sui primi 19 caratteri, ma le righe del portal cominciano con «|Portal| »
 * e finivano tutte dopo quelle del server. Ora la chiave è la data trovata nei primi 30
 * caratteri (completata a quattro cifre per l'anno); una riga senza data (un traceback) prende
 * quella della riga prima. L'ordinamento è stabile: a parità di data resta l'ordine del file.
 */
fun ordinaLog(righe: MutableList<Pair<String, String>>) {
    var ultima = ""
    var file = ""
    val conChiave = righe.map { r ->
        if (r.first != file) { file = r.first; ultima = "" }
        val d = DATA_LOG.find(r.second.take(30))?.value
        if (d != null) ultima = if (d.length == 17) "20$d" else d
        r to ultima
    }
    righe.clear()
    righe.addAll(conChiave.sortedBy { it.second }.map { it.first })
}

/** Toglie i codici colore di Evennia (|w, |n, |[r, |#ff0000 …) per mostrare i testi del gioco. */
fun pulisci(t: String?): String =
    accenti((t ?: "").replace(Regex("\\|\\[?#[0-9a-fA-F]{6}|\\|\\[?[a-zA-Z0-9](?:[0-9]{2})?|\\|/|\\|-|\\|_"), "").replace("||", "|"))

private val APOSTROFI = Regex("([aeiouAEIOU])'(?=[\\s.,;:!?)»\\-]|$)")
private val ACCENTATE = mapOf('a' to "à", 'e' to "è", 'i' to "ì", 'o' to "ò", 'u' to "ù", 'A' to "À", 'E' to "È", 'I' to "Ì", 'O' to "Ò", 'U' to "Ù")

/** I testi del gioco scrivono gli accenti con l'apostrofo («Universita'», «piu'»): qui tornano accenti. */
fun accenti(t: String): String = APOSTROFI.replace(t) { m -> ACCENTATE[m.groupValues[1][0]] ?: m.value }

/** Elenco JSON → lista di oggetti (per le risposte che sono elenchi). */
fun JSONArray?.lista(): List<JSONObject> = this?.oggetti().orEmpty()
