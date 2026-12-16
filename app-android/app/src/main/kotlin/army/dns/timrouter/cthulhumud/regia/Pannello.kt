package army.dns.timrouter.cthulhumud.regia

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import org.json.JSONTokener
import java.io.BufferedReader
import java.io.IOException
import java.io.InputStreamReader
import java.net.ConnectException
import java.net.HttpURLConnection
import java.net.MalformedURLException
import java.net.NoRouteToHostException
import java.net.SocketTimeoutException
import java.net.URL
import java.net.URLEncoder
import java.net.UnknownHostException
import javax.net.ssl.SSLException

/** Errore restituito dal pannello ({errore: "..."}) o dalla rete, già in italiano. */
open class ErrorePannello(messaggio: String, val codice: Int = 0) : IOException(messaggio)

/**
 * Il pannello ha rifiutato il rientro automatico (401: password cambiata; 429: troppi tentativi).
 * Audit del 15 dicembre 2026 (APP-1): prima l'app ritentava a ogni richiesta, a raffica, e faceva
 * scattare il blocco dei tentativi anche per la password nuova e giusta.
 */
class AccessoRifiutato(messaggio: String, codice: Int) : ErrorePannello(messaggio, codice)

/**
 * Client HTTP della regia di CthulhuMUD (aiohttp su Balthasar, dietro Apache in /cthulhumud-admin/).
 *
 * L'accesso è quello della pagina web: POST /api/accesso con utente e password, poi il cookie
 * `cthulhumud_regia` su ogni richiesta a /api/. Se il cookie scade (12 ore) o il pannello si
 * riavvia, il client rifà l'accesso da solo con le credenziali salvate e ripete la richiesta.
 * Le POST sono sempre application/json (il pannello rifiuta il resto, come difesa dal CSRF).
 *
 * Molte letture passano dritte all'API di regia dentro Evennia e rispondono con un elenco JSON
 * (/api/sessioni, /api/account, /api/eventi…): [leggi] restituisce JSONObject o JSONArray,
 * [oggetto] e [elenco] li prendono già del tipo giusto.
 */
open class Pannello(base: String, private val utente: String, private val password: String) {
    val base: String = normalizzaIndirizzo(base)
    @Volatile var cookie: String? = null

    /**
     * Chiamata a ogni accesso riuscito con il cookie nuovo e la sua scadenza (millisecondi), per
     * conservarlo cifrato. Audit del 15 dicembre 2026 (APP-4): prima la Sentinella rifaceva
     * l'accesso a ogni giro, 96 righe «accesso» al giorno nel registro e decine di sessioni vive.
     */
    @Volatile var suNuovaSessione: ((String, Long) -> Unit)? = null

    /** Il rifiuto del rientro automatico, se c'è stato: da lì in poi nessuna richiesta riparte. */
    @Volatile var rifiutato: AccessoRifiutato? = null
        private set

    /** Chiamata una volta sola al primo rifiuto (per tornare alla schermata d'accesso). */
    @Volatile var suRifiuto: ((AccessoRifiutato) -> Unit)? = null

    open suspend fun accedi(): JSONObject = withContext(Dispatchers.IO) { rete {
        val corpo = JSONObject().put("utente", utente).put("password", password)
        val c = apri("/api/accesso", "POST")
        scrivi(c, corpo.toString())
        val codice = c.responseCode
        val sc = c.headerFields.entries.firstOrNull { it.key.equals("Set-Cookie", true) }?.value.orEmpty()
        val j = analizza(leggiTesto(c), codice) as? JSONObject ?: JSONObject()
        if (codice != 200 || !j.optBoolean("ok")) throw ErrorePannello(j.optString("errore").ifBlank { "accesso non riuscito (errore $codice)" }, codice)
        val intestazione = sc.firstOrNull { it.startsWith("$COOKIE=") } ?: throw ErrorePannello("il pannello non ha dato la sessione")
        val nuovo = intestazione.substringBefore(';')
        cookie = nuovo
        suNuovaSessione?.invoke(nuovo, scadenzaCookie(intestazione, System.currentTimeMillis()))
        j
    } }

    open suspend fun esci() = withContext(Dispatchers.IO) {
        try { richiesta("POST", "/api/uscita", "{}", riprova = false) } catch (_: Exception) {}
        cookie = null
    }

    /** GET: un oggetto o un elenco JSON, come lo manda il pannello. */
    open suspend fun leggi(percorso: String, parametri: Map<String, Any?> = emptyMap()): Any =
        withContext(Dispatchers.IO) { richiesta("GET", percorso + query(parametri), null) }

    suspend fun oggetto(percorso: String, parametri: Map<String, Any?> = emptyMap()): JSONObject =
        leggi(percorso, parametri) as? JSONObject ?: throw ErrorePannello("risposta inattesa da $percorso")

    suspend fun elenco(percorso: String, parametri: Map<String, Any?> = emptyMap()): JSONArray =
        leggi(percorso, parametri) as? JSONArray ?: throw ErrorePannello("risposta inattesa da $percorso")

    /** POST JSON. [secondi]: quanto aspettare la risposta (COSTRUISCIMONDO può durare minuti). */
    open suspend fun post(percorso: String, corpo: JSONObject = JSONObject(), secondi: Int = 30): JSONObject =
        withContext(Dispatchers.IO) {
            richiesta("POST", percorso, corpo.toString(), timeout = secondi * 1000) as? JSONObject ?: JSONObject()
        }

    /** Un'azione dell'API di regia (POST /api/azione): stesso corpo della pagina web, `{tipo, ...}`. */
    suspend fun azione(corpo: JSONObject): JSONObject =
        post("/api/azione", corpo, secondi = if (corpo.optString("tipo") in AZIONI_LUNGHE) 620 else 30)

    private fun richiesta(metodo: String, percorso: String, corpo: String?, riprova: Boolean = true, timeout: Int = 30_000): Any = rete {
        rifiutato?.let { throw it }
        if (cookie == null && riprova) rientra(null)
        val usato = cookie
        val c = apri(percorso, metodo, timeoutLettura = timeout)
        if (corpo != null) scrivi(c, corpo)
        val codice = c.responseCode
        val testo = leggiTesto(c)
        if (codice == 401 && riprova) {
            rientra(usato)
            return@rete richiesta(metodo, percorso, corpo, riprova = false, timeout = timeout)
        }
        val j = analizza(testo, codice)
        if (codice !in 200..299 || (j is JSONObject && j.has("ok") && !j.optBoolean("ok"))) {
            val err = (j as? JSONObject)?.optString("errore").orEmpty()
            throw ErrorePannello(err.ifBlank { "errore $codice" }, codice)
        }
        j
    }

    /**
     * Audit del 15 dicembre 2026 (APP-18): gli errori di rete arrivavano grezzi e in inglese
     * («Cleartext HTTP traffic to … not permitted», «no protocol: …»): qui diventano un
     * [ErrorePannello] con una spiegazione.
     */
    private inline fun <R> rete(blocco: () -> R): R = try { blocco() } catch (e: ErrorePannello) { throw e } catch (e: IOException) {
        throw ErrorePannello(spiegaErrore(e))
    }

    private val lucchetto = Any()

    /**
     * Rifà l'accesso se la sessione è ancora quella scaduta ([scaduto]): se un'altra richiesta l'ha
     * già rinnovata nel frattempo, usa quella (un solo accesso nel registro, non uno per richiesta).
     */
    private fun rientra(scaduto: String?) = synchronized(lucchetto) {
        rifiutato?.let { throw it }
        if (cookie == scaduto) {
            cookie = null
            try {
                kotlinx.coroutines.runBlocking { accedi() }
            } catch (e: ErrorePannello) {
                if (e.codice == 401 || e.codice == 429) {
                    val r = AccessoRifiutato(
                        if (e.codice == 401) "La regia non accetta più la password salvata (è stata cambiata?): rientra."
                        else e.message ?: "Troppi tentativi sbagliati: riprova più tardi.", e.codice)
                    rifiutato = r
                    suRifiuto?.invoke(r)
                    throw r
                }
                throw e
            }
        }
    }

    // ------------------------------------------------------------------ flusso dal vivo
    @Volatile private var connessioneFlusso: HttpURLConnection? = null

    /** Chiude il flusso aperto: la lettura bloccata in [flusso] esce subito con un errore. */
    fun chiudiFlusso() { connessioneFlusso?.let { try { it.disconnect() } catch (_: Exception) {} }; connessioneFlusso = null }

    /**
     * Server-Sent Events di /api/flusso: chiama [evento] con nome e dati di ogni evento (stato,
     * evento, log, campione, azione, registro). Blocca finché la connessione resta aperta; va
     * lanciato su Dispatchers.IO. Il pannello manda un battito ogni 15 secondi.
     */
    open fun flusso(evento: (String, String) -> Unit) = rete {
        rifiutato?.let { throw it }
        if (cookie == null) rientra(null)
        val usato = cookie
        var c = apri("/api/flusso", "GET", timeoutLettura = 40_000, accetta = "text/event-stream")
        connessioneFlusso = c
        if (c.responseCode == 401) {
            c.disconnect(); rientra(usato)
            c = apri("/api/flusso", "GET", timeoutLettura = 40_000, accetta = "text/event-stream"); connessioneFlusso = c
        }
        if (c.responseCode != 200) throw ErrorePannello("flusso: errore ${c.responseCode}", c.responseCode)
        BufferedReader(InputStreamReader(c.inputStream, Charsets.UTF_8)).use { r ->
            var nome = "message"
            val dati = StringBuilder()
            while (true) {
                if (Thread.currentThread().isInterrupted) break
                val riga = r.readLine() ?: break
                when {
                    riga.isEmpty() -> {
                        if (dati.isNotEmpty()) evento(nome, dati.toString())
                        nome = "message"; dati.setLength(0)
                    }
                    riga.startsWith(":") -> {}
                    riga.startsWith("event:") -> nome = riga.substring(6).trim()
                    riga.startsWith("data:") -> { if (dati.isNotEmpty()) dati.append('\n'); dati.append(riga.substring(5).trimStart()) }
                }
            }
        }
        c.disconnect()
    }

    // ------------------------------------------------------------------ HTTP
    private fun apri(percorso: String, metodo: String, timeoutLettura: Int = 30_000, accetta: String = "application/json"): HttpURLConnection {
        val c = URL(base + percorso).openConnection() as HttpURLConnection
        c.requestMethod = metodo
        c.connectTimeout = 10_000
        c.readTimeout = timeoutLettura
        c.instanceFollowRedirects = false
        c.useCaches = false
        c.setRequestProperty("Accept", accetta)
        c.setRequestProperty("User-Agent", "RegiaCthulhuMUD-Android/" + BuildConfig.VERSION_NAME)
        cookie?.let { c.setRequestProperty("Cookie", it) }
        return c
    }

    private fun scrivi(c: HttpURLConnection, corpo: String) {
        c.doOutput = true
        c.setRequestProperty("Content-Type", "application/json")
        c.outputStream.use { it.write(corpo.toByteArray(Charsets.UTF_8)) }
    }

    private fun leggiTesto(c: HttpURLConnection): String = try {
        val s = if (c.responseCode >= 400) c.errorStream else c.inputStream
        s?.use { it.readBytes().toString(Charsets.UTF_8) } ?: ""
    } finally { c.disconnect() }

    private fun analizza(testo: String, codice: Int): Any = try {
        if (testo.isBlank()) JSONObject() else JSONTokener(testo).nextValue().let { if (it is JSONObject || it is JSONArray) it else JSONObject() }
    } catch (_: Exception) {
        when (codice) {
            502, 503, 504 -> throw ErrorePannello("il pannello non risponde (errore $codice)", codice)
            in 300..399 -> throw ErrorePannello("il pannello rimanda altrove (errore $codice): controlla l'indirizzo", codice)
            else -> throw ErrorePannello("risposta inattesa dal pannello (errore $codice): è l'indirizzo giusto?", codice)
        }
    }

    companion object {
        const val COOKIE = "cthulhumud_regia"
        /** Azioni che possono durare minuti (il pannello aspetta fino a 600 s). */
        val AZIONI_LUNGHE = setOf("costruisci_mondo", "comando")

        fun query(p: Map<String, Any?>): String {
            val v = p.filterValues { it != null }
            if (v.isEmpty()) return ""
            return "?" + v.entries.joinToString("&") { (k, x) -> k + "=" + URLEncoder.encode(x.toString(), "UTF-8") }
        }
        fun enc(s: String): String = URLEncoder.encode(s, "UTF-8").replace("+", "%20")

        /** Audit del 15 dicembre 2026 (APP-18): senza schema si intende https:// (prima: «no protocol»). */
        fun normalizzaIndirizzo(s: String): String {
            val t = s.trim().trimEnd('/')
            return if (t.isEmpty() || Regex("^[a-zA-Z][a-zA-Z0-9+.-]*://").containsMatchIn(t)) t else "https://$t"
        }

        /** Quando scade il cookie (millisecondi), dal Max-Age di Set-Cookie; 12 ore se manca. */
        fun scadenzaCookie(setCookie: String, adessoMs: Long): Long {
            val s = Regex("(?i);\\s*max-age=(\\d+)").find(setCookie)?.groupValues?.get(1)?.toLongOrNull() ?: 43_200L
            return adessoMs + s * 1000
        }

        /** Un errore di rete detto in parole: quello che si può fare, non il nome dell'eccezione. */
        fun spiegaErrore(e: Throwable): String {
            val m = e.message.orEmpty()
            return when {
                m.contains("cleartext", true) -> T(
                    "In chiaro (http://) si parla solo con Balthasar in casa o in VPN: per gli altri indirizzi serve https://.",
                    "Plain http:// is allowed only towards Balthasar at home or over the VPN: other addresses need https://.")
                e is MalformedURLException -> T("Indirizzo non valido: controlla com'è scritto.", "Invalid address: check how it is written.")
                e is UnknownHostException -> T("Nome sconosciuto o nessuna rete: controlla l'indirizzo e la connessione del telefono.",
                    "Unknown host or no network: check the address and the phone's connection.")
                e is SocketTimeoutException -> T("Tempo scaduto: la regia non risponde.", "Timed out: the admin panel is not answering.")
                e is ConnectException || e is NoRouteToHostException -> T("Connessione rifiutata: a questo indirizzo la regia non risponde.",
                    "Connection refused: the admin panel is not answering at this address.")
                e is SSLException -> T("Connessione sicura non riuscita (certificato non valido?).", "Secure connection failed (invalid certificate?).")
                else -> T("Errore di rete", "Network error") + (m.takeIf { it.isNotBlank() }?.let { ": $it" } ?: ": " + e.javaClass.simpleName)
            }
        }
    }
}

// ------------------------------------------------------------------- piccoli aiuti per org.json
fun JSONObject.str(k: String, def: String = ""): String = if (!has(k) || isNull(k)) def else optString(k, def)
fun JSONObject.numOrNull(k: String): Double? = if (!has(k) || isNull(k)) null else optDouble(k).takeIf { !it.isNaN() }
fun JSONObject.intOrNull(k: String): Int? = numOrNull(k)?.toInt()
fun JSONObject.longOrNull(k: String): Long? = numOrNull(k)?.toLong()
fun JSONObject.obj(k: String): JSONObject = optJSONObject(k) ?: JSONObject()
fun JSONObject.arr(k: String): JSONArray = optJSONArray(k) ?: JSONArray()
fun JSONArray.oggetti(): List<JSONObject> = (0 until length()).mapNotNull { optJSONObject(it) }
fun JSONArray.stringhe(): List<String> = (0 until length()).map { optString(it) }
/** Valori numerici di un elenco con i buchi (null dove manca il campione). */
fun JSONArray.numeri(): List<Double?> = (0 until length()).map { if (isNull(it)) null else optDouble(it).takeIf { v -> !v.isNaN() } }
