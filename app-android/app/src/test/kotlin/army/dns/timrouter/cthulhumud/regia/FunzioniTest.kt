package army.dns.timrouter.cthulhumud.regia

import org.json.JSONArray
import org.json.JSONObject
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import java.net.ConnectException
import java.net.MalformedURLException
import java.net.SocketTimeoutException
import java.net.UnknownHostException
import java.net.UnknownServiceException
import java.util.Locale

/**
 * Audit del 15 dicembre 2026 (APP-21): prove JVM delle funzioni pure dell'app, comprese quelle
 * delle correzioni della 1.0.2. Si lanciano con `./gradlew testDebugUnitTest`.
 */
class FunzioniTest {
    private lateinit var lingua: Locale

    @Before fun italiano() { lingua = Locale.getDefault(); Locale.setDefault(Locale.ITALY) }
    @After fun ripristina() { Locale.setDefault(lingua) }

    // ------------------------------------------------------------------ testi del gioco
    @Test fun pulisceICodiciColore() {
        assertEquals("Arkham di notte", pulisci("|wArkham|n di |[r|#ff0000notte|n"))
        assertEquals("verde e 100%", pulisci("|gverde|n e 100%"))
        assertEquals("", pulisci(null))
    }

    @Test fun accentiDallApostrofo() {
        assertEquals("Università, più su: perchè", accenti("Universita', piu' su: perche'"))
        assertEquals("l'ombra", accenti("l'ombra"))
    }

    @Test fun avvolgeInDueRighe() {
        assertEquals(listOf("Via Water"), avvolgi("Via Water", 18, 2))
        assertEquals(listOf("La Biblioteca Orne", "dell'Università Mi…"), avvolgi("La Biblioteca Orne dell'Università Miskatonic", 19, 2))
        assertTrue(avvolgi("Supercalifragilistichespiralidoso", 10, 2).all { it.length <= 10 })
    }

    @Test fun massimoTondo() {
        assertEquals(4.0, massimoTondo(0.0, true), 0.0)
        assertEquals(8.0, massimoTondo(7.0, true), 0.0)
        assertEquals(100.0, massimoTondo(83.0, false), 0.0)
    }

    @Test fun statoDelGioco() {
        assertEquals("?", infoStato(null).chiave)
        assertEquals("spento", infoStato(JSONObject().put("acceso", false)).chiave)
        assertEquals("giu", infoStato(JSONObject().put("acceso", true).put("api_ok", false)).chiave)
        assertEquals("acceso", infoStato(JSONObject().put("acceso", true).put("api_ok", true)).chiave)
        assertEquals("attesa", infoStato(JSONObject().put("acceso", true).put("in_corso", JSONObject().put("azione", "ferma"))).chiave)
    }

    // ------------------------------------------------------------------ Pannello
    @Test fun query() {
        assertEquals("", Pannello.query(mapOf("a" to null)))
        assertEquals("?limite=60&cerca=a+b", Pannello.query(mapOf("limite" to 60, "cerca" to "a b", "x" to null)))
        // APP-3: il Double passa intero, senza arrotondamenti (il pannello lo rilegge con float())
        assertEquals("?dopo=1.797365100492732E9", Pannello.query(mapOf("dopo" to 1797365100.492732)))
    }

    @Test fun indirizzoSenzaSchema() {   // APP-18
        assertEquals("https://esempio.invalid/regia", Pannello.normalizzaIndirizzo(" esempio.invalid/regia/ "))
        assertEquals("http://192.168.178.27/cthulhumud-admin", Pannello.normalizzaIndirizzo("http://192.168.178.27/cthulhumud-admin"))
        assertEquals("", Pannello.normalizzaIndirizzo("  "))
    }

    @Test fun scadenzaDelCookie() {   // APP-4
        assertEquals(1_000L + 43_200_000L, Pannello.scadenzaCookie("cthulhumud_regia=x; HttpOnly; Max-Age=43200; Path=/", 1_000L))
        assertEquals(1_000L + 3_600_000L, Pannello.scadenzaCookie("cthulhumud_regia=x; max-age=3600", 1_000L))
        assertEquals(43_200_000L, Pannello.scadenzaCookie("cthulhumud_regia=x", 0L))
    }

    @Test fun erroriDiReteInParole() {   // APP-18
        assertTrue(Pannello.spiegaErrore(UnknownServiceException("Cleartext HTTP traffic to 192.0.2.1 not permitted")).startsWith("In chiaro"))
        assertTrue(Pannello.spiegaErrore(MalformedURLException("no protocol: x")).startsWith("Indirizzo non valido"))
        assertTrue(Pannello.spiegaErrore(UnknownHostException("x")).startsWith("Nome sconosciuto"))
        assertTrue(Pannello.spiegaErrore(SocketTimeoutException("x")).startsWith("Tempo scaduto"))
        assertTrue(Pannello.spiegaErrore(ConnectException("x")).startsWith("Connessione rifiutata"))
        Locale.setDefault(Locale.UK)
        assertTrue(Pannello.spiegaErrore(SocketTimeoutException("x")).startsWith("Timed out"))
    }

    @Test fun reteLocale() {   // APP-26
        assertTrue(ReteLocale.locale("http://192.168.178.27/cthulhumud-admin"))
        assertTrue(ReteLocale.locale("http://10.77.0.1/cthulhumud-admin"))
        assertTrue(ReteLocale.locale("balthasar.local:8080"))
        assertFalse(ReteLocale.locale("https://timrouter.dns.army/cthulhumud-admin"))
        assertFalse(ReteLocale.locale("https://172.32.0.1/"))
    }

    // ------------------------------------------------------------------ correzioni della 1.0.2
    @Test fun logInOrdineDiTempo() {   // APP-7
        val righe = mutableListOf(
            "server" to "2026-12-15 19:49:07 [..] Logged in", "server" to "Traceback (most recent call last):",
            "server" to "2026-12-15 19:50:00 [..] dopo",
            "portal" to "|Portal| 2026-12-15 19:48:58 [..] Connection", "portal" to "|Portal| 2026-12-15 19:49:30 [..] closed")
        ordinaLog(righe)
        assertEquals(listOf("|Portal| 2026-12-15 19:48:58 [..] Connection", "2026-12-15 19:49:07 [..] Logged in",
            "Traceback (most recent call last):", "|Portal| 2026-12-15 19:49:30 [..] closed", "2026-12-15 19:50:00 [..] dopo"),
            righe.map { it.second })
    }

    @Test fun staffSenzaMaiuscole() {   // APP-8
        assertFalse(staff(JSONObject().put("permessi", JSONArray(listOf("player")))))
        assertTrue(staff(JSONObject().put("permessi", JSONArray(listOf("developer", "player")))))
        assertTrue(staff(JSONObject().put("superuser", true).put("permessi", JSONArray())))
        assertEquals("Developer", livelloAttuale(listOf("developer", "player")))
        assertEquals("Player", livelloAttuale(listOf("player")))
        assertEquals("Player", livelloAttuale(emptyList()))
    }

    @Test fun regolazioniSoloNumeriFiniti() {   // APP-11
        assertNull(valoreRegolazione("NaN", "float"))
        assertNull(valoreRegolazione("1e999", "float"))
        assertNull(valoreRegolazione("-Infinity", "float"))
        assertNull(valoreRegolazione("1.5", "int"))
        assertEquals(1.5, valoreRegolazione("1,5", "float"))
        assertEquals(7L, valoreRegolazione(" 7 ", "int"))
    }

    @Test fun sessioniAutenticate() {   // APP-14
        val api = JSONObject().put("sessioni", 3).put("connessi_lingue", JSONObject().put("it", 1).put("en", 1))
        assertEquals(2, autenticati(api))
        assertEquals(3, autenticati(JSONObject().put("sessioni", 3)))
        assertFalse(autenticata(JSONObject().put("autenticato", false)))
        assertTrue(autenticata(JSONObject().put("autenticato", true)))
        assertTrue(autenticata(JSONObject()))
    }

    @Test fun eventiGiaVistiNonTornano() {   // APP-3
        val ultimo = 1797365100.492732
        val ev = listOf(JSONObject().put("ts", 1797365000.1).put("tipo", "morte").put("testo", "a"),
            JSONObject().put("ts", ultimo).put("tipo", "nuovo_account").put("testo", "Nuovo account: tester3"))
        assertEquals(2, Sentinella.eventiNuovi(ev, null).size)
        // il pannello vecchio arrotonda «dopo» a 1797365100.492 e rimanda l'ultimo evento: va scartato
        assertTrue(Sentinella.eventiNuovi(ev, ultimo).isEmpty())
        assertEquals(1, Sentinella.eventiNuovi(ev, 1797365100.0).size)
        // il limite salvato come bit del Double torna identico
        assertEquals(ultimo, Double.fromBits(ultimo.toRawBits()), 0.0)
        assertEquals("1.797365100492732E9|nuovo_account|Nuovo account: tester3", Sentinella.chiaveEvento(ev[1]))
    }

    @Test fun spentoDallaRegiaNonDalWatchdog() {   // APP-16
        assertTrue(Sentinella.testoSpento(JSONObject()).contains("watchdog"))
        assertTrue(Sentinella.testoSpento(JSONObject().put("ultima_azione", JSONObject().put("azione", "ferma").put("ok", true))).startsWith("Fermato"))
        assertTrue(Sentinella.testoSpento(JSONObject().put("fermato_dal_pannello", true)).startsWith("Fermato"))
        assertTrue(Sentinella.testoSpento(JSONObject().put("motore_spento", true)).contains("motore"))
    }

    @Test fun testiNelleDueLingue() {
        assertEquals("ciao", T("ciao", "hello"))
        Locale.setDefault(Locale.US)
        assertEquals("hello", T("ciao", "hello"))
    }
}
