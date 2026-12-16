package army.dns.timrouter.cthulhumud.regia

import androidx.core.content.edit
import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import androidx.work.*
import org.json.JSONObject
import java.util.concurrent.TimeUnit

/**
 * Controllo in secondo piano, ogni 15 minuti (il minimo di WorkManager): chiede lo stato alla
 * regia e avvisa con una notifica se il gioco si è acceso, spento o è giù (processi vivi ma l'API
 * tace), se è entrato qualcuno e degli eventi importanti del registro del gioco (morti, PK,
 * remort, errori, nuovi account), e se la regia stessa non risponde. Usa le stesse credenziali e
 * la stessa sessione dell'app; senza rete non fa niente.
 */
class Sentinella(ctx: Context, p: WorkerParameters) : CoroutineWorker(ctx, p) {

    override suspend fun doWork(): Result {
        val ctx = applicationContext
        val a = Credenziali.leggi(ctx) ?: return Result.success()
        val pref = ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE)
        return try {
            if (ReteLocale.manca(ctx, a.indirizzo)) throw ErrorePannello(ReteLocale.spiegazione)
            // Audit del 15 dicembre 2026 (APP-4): la sessione salvata, non un accesso nuovo a ogni giro
            val p = Pannello(a.indirizzo, a.utente, a.password).apply {
                cookie = Credenziali.sessione(ctx, a.indirizzo, a.utente)
                suNuovaSessione = { c, scade -> Credenziali.salvaSessione(ctx, a.indirizzo, a.utente, c, scade) }
            }
            val s = p.oggetto("/api/stato")
            // Audit del 15 dicembre 2026 (APP-16): la regia risponde di nuovo
            if (pref.getInt("fallimenti", 0) >= 2) NotificationManagerCompat.from(ctx).cancel(5)
            pref.edit { putInt("fallimenti", 0) }
            // durante avvii e arresti decisi dalla regia non si dice niente: si guarda al giro dopo
            if (s.optJSONObject("in_corso") != null) return Result.success()
            val fase = infoStato(s).chiave
            val nomi = if (fase == "acceso" && (s.optJSONObject("api")?.optInt("sessioni") ?: 0) > 0)
                p.elenco("/api/sessioni").oggetti().map { it.str("personaggio").ifBlank { it.str("account") } }.filter { it.isNotBlank() }.toSet()
            else emptySet()
            val faseVecchia = pref.getString("fase", null)
            val nomiVecchi = pref.getStringSet("giocatori", emptySet()) ?: emptySet()
            if (faseVecchia != null) {
                if (fase != faseVecchia && fase in setOf("acceso", "spento", "giu"))
                    notifica(ctx, 1, when (fase) {
                        "acceso" -> "CthulhuMUD è acceso"
                        "spento" -> "CthulhuMUD si è spento"
                        else -> "CthulhuMUD è giù"
                    }, when (fase) {
                        "giu" -> "I processi ci sono ma l'API di regia non risponde" + (s.str("api_errore").takeIf { it.isNotBlank() }?.let { ": $it" } ?: "")
                        "spento" -> testoSpento(s)
                        else -> "Arkham è di nuovo aperta"
                    })
                val entrati = nomi - nomiVecchi
                if (entrati.isNotEmpty())
                    notifica(ctx, 2, if (entrati.size == 1) "${entrati.first()} è entrato ad Arkham" else "Sono entrati ${entrati.size} giocatori",
                        "Connessi: " + nomi.sorted().joinToString(", "))
            }
            // eventi importanti dal registro del gioco, solo quelli dopo l'ultimo già visto
            if (fase == "acceso") {
                val dopo = eventiDopo(pref)
                val ev = p.elenco("/api/eventi", mapOf("dopo" to (dopo ?: (System.currentTimeMillis() / 1000.0 - 1)), "limite" to 100)).oggetti()
                // Audit del 15 dicembre 2026 (APP-3): il limite si conserva intero (il Double così
                // com'è) e si riconfronta qui, perché un arrotondamento per difetto (prima in
                // millisecondi, e a tre decimali nel pannello) rimandava sempre l'ultimo evento, che
                // veniva rinotificato a ogni giro. In più si ricorda l'ultimo evento notificato.
                val nuovi = eventiNuovi(ev, dopo)
                val giaDetto = pref.getString("ultimo_notificato", null)
                val importanti = nuovi.filter { it.str("tipo") in IMPORTANTI && chiaveEvento(it) != giaDetto }
                if (dopo != null && importanti.isNotEmpty()) {
                    val ultimo = importanti.last()
                    notifica(ctx, 3,
                        if (importanti.size == 1) titoloEvento(ultimo.str("tipo")) else "${importanti.size} eventi importanti nel gioco",
                        importanti.takeLast(4).joinToString("\n") { pulisci(it.str("testo")) })
                    pref.edit { putString("ultimo_notificato", chiaveEvento(ultimo)) }
                }
                val massimo = nuovi.maxOfOrNull { it.optDouble("ts") } ?: dopo ?: (System.currentTimeMillis() / 1000.0 - 1)
                pref.edit { putLong("eventi_dopo_bits", massimo.toRawBits()).remove("eventi_dopo_ms") }
            }
            pref.edit { putString("fase", fase).putStringSet("giocatori", nomi) }
            Result.success()
        } catch (e: AccessoRifiutato) {
            // APP-1: con la password cambiata, ritentare a ogni giro allungava il blocco dei
            // tentativi per sempre. Si dimentica la password e si chiede di rientrare; con un
            // blocco (429) si aspetta il giro dopo, che non lo allunga.
            if (e.codice == 401) {
                Credenziali.dimentica(ctx)
                notifica(ctx, 4, "La regia non accetta più la password",
                    "È stata cambiata? Apri l'app e rientra: fino ad allora le notifiche restano ferme.")
            }
            Result.success()
        } catch (e: Exception) {
            // Audit del 15 dicembre 2026 (APP-16): proprio nel caso più grave (Balthasar o la regia
            // irraggiungibili) la Sentinella taceva. Al secondo giro fallito di fila lo dice, una volta.
            val n = pref.getInt("fallimenti", 0) + 1
            pref.edit { putInt("fallimenti", n) }
            if (n == 2) notifica(ctx, 5, T("La regia non risponde", "The admin panel is not answering"),
                T("Due controlli di fila non sono riusciti", "Two checks in a row failed") +
                    (e.message?.takeIf { it.isNotBlank() }?.let { ": $it" } ?: ".") +
                    T(" Balthasar è acceso e raggiungibile?", " Is Balthasar up and reachable?"))
            Result.success()   // il prossimo giro riprova; non serve accumulare tentativi
        }
    }

    companion object {
        private const val NOME = "sentinella-cthulhumud"
        private const val CANALE = "gioco"
        private const val PREF = "sentinella"
        /** Tipi di evento che meritano una notifica. */
        val IMPORTANTI = setOf("morte", "pk", "remort", "errore", "nuovo_account")

        fun titoloEvento(tipo: String) = when (tipo) {
            "morte" -> "Una morte ad Arkham"; "pk" -> "Un giocatore ne ha ucciso un altro"; "remort" -> "Un remort"
            "errore" -> "Un errore nel gioco"; "nuovo_account" -> "Un nuovo account"; else -> "Evento nel gioco"
        }

        /** Il limite degli eventi già visti, com'era (null al primo giro). */
        private fun eventiDopo(pref: android.content.SharedPreferences): Double? {
            if (pref.contains("eventi_dopo_bits")) return Double.fromBits(pref.getLong("eventi_dopo_bits", 0L))
            // dalla 1.0.1 (millisecondi): +1 perché il valore era troncato
            return pref.getLong("eventi_dopo_ms", -1L).takeIf { it >= 0 }?.let { (it + 1) / 1000.0 }
        }

        /** Gli eventi davvero successivi a [dopo] (APP-3): il pannello può arrotondare il limite. */
        fun eventiNuovi(ev: List<JSONObject>, dopo: Double?): List<JSONObject> =
            if (dopo == null) ev else ev.filter { it.optDouble("ts") > dopo }

        fun chiaveEvento(e: JSONObject) = "${e.optDouble("ts")}|${e.str("tipo")}|${e.str("testo")}"

        /**
         * Audit del 15 dicembre 2026 (APP-16): dopo un «Ferma» riuscito dalla regia non si parla
         * del watchdog, che in quel caso non lo riaccende.
         */
        fun testoSpento(s: JSONObject): String {
            val ua = s.optJSONObject("ultima_azione")
            return when {
                s.optBoolean("motore_spento") -> "Spento con l'interruttore motore di Balthasar"
                s.optBoolean("fermato_dal_pannello") || (ua?.str("azione") == "ferma" && ua.optBoolean("ok")) ->
                    T("Fermato dalla regia: resta spento finché non lo riavvii.", "Stopped from the admin panel: it stays down until you start it.")
                else -> "Il watchdog di Balthasar lo riaccende entro pochi minuti"
            }
        }

        fun attivata(ctx: Context) = ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE).getBoolean("attiva", true)

        /**
         * Revisione della 1.0.2 (APP-5): la 1.0.1, all'uscita, spegneva le notifiche (attiva=false) e
         * dimenticava le credenziali. Chi aveva fatto «Esci» le avrebbe trovate spente anche dopo il
         * nuovo accesso. Una volta sola: notifiche spente e nessuna credenziale = uscita della 1.0.1,
         * e si riaccendono; spente con le credenziali salvate = scelta dell'utente, e restano spente.
         */
        fun migraDalla101(ctx: Context) {
            val pref = ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE)
            if (pref.getBoolean("migrata_102", false)) return
            val riaccendi = !pref.getBoolean("attiva", true) && Credenziali.leggi(ctx) == null
            pref.edit {
                if (riaccendi) putBoolean("attiva", true)
                putBoolean("migrata_102", true)
            }
        }

        fun attiva(ctx: Context, si: Boolean) {
            ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE).edit { putBoolean("attiva", si) }
            val wm = WorkManager.getInstance(ctx)
            if (!si) { wm.cancelUniqueWork(NOME); return }
            val req = PeriodicWorkRequestBuilder<Sentinella>(15, TimeUnit.MINUTES)
                .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
                .build()
            wm.enqueueUniquePeriodicWork(NOME, ExistingPeriodicWorkPolicy.KEEP, req)
        }

        /**
         * Audit del 15 dicembre 2026 (APP-5): all'uscita si ferma solo il lavoro, senza toccare la
         * scelta dell'utente; al rientro le notifiche ripartono da sole. [dimenticaStato] (APP-17)
         * toglie dal telefono i nomi dei connessi e gli ultimi eventi visti.
         */
        fun ferma(ctx: Context) { WorkManager.getInstance(ctx).cancelUniqueWork(NOME) }

        fun dimenticaStato(ctx: Context) {
            ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE).edit { remove("fase").remove("giocatori").remove("eventi_dopo_ms")
                .remove("eventi_dopo_bits").remove("ultimo_notificato").remove("fallimenti") }
        }

        /** Audit del 15 dicembre 2026 (APP-12): le notifiche possono uscire davvero? */
        fun permessoNotifiche(ctx: Context): Boolean = android.os.Build.VERSION.SDK_INT < 33 ||
            ContextCompat.checkSelfPermission(ctx, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED

        fun notifica(ctx: Context, id: Int, titolo: String, testo: String) {
            if (!permessoNotifiche(ctx)) return
            val nm = ctx.getSystemService(NotificationManager::class.java)
            nm.createNotificationChannel(NotificationChannel(CANALE, "CthulhuMUD", NotificationManager.IMPORTANCE_DEFAULT).apply {
                description = "Gioco acceso, spento o giù, giocatori che entrano, eventi importanti"
            })
            val apri = PendingIntent.getActivity(ctx, 0, Intent(ctx, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),
                PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
            val n = NotificationCompat.Builder(ctx, CANALE).setSmallIcon(R.drawable.ic_notifica)
                .setContentTitle(titolo).setContentText(testo.lineSequence().firstOrNull().orEmpty()).setContentIntent(apri).setAutoCancel(true)
                .setStyle(NotificationCompat.BigTextStyle().bigText(testo)).setColor(0xFFC9A24A.toInt()).build()
            // il permesso è controllato sopra, ma l'utente può toglierlo in qualunque momento
            try { NotificationManagerCompat.from(ctx).notify(id, n) } catch (_: SecurityException) {}
        }
    }
}
