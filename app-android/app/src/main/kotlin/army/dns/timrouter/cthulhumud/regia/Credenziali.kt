package army.dns.timrouter.cthulhumud.regia

import androidx.core.content.edit
import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/**
 * Indirizzo della regia, utente e password.
 *
 * La password non è mai scritta in chiaro: la cifra una chiave AES del Keystore di Android, che
 * non esce dal telefono e non finisce nei backup (l'app li esclude del tutto).
 */
data class Accesso(val indirizzo: String, val utente: String, val password: String)

object Credenziali {
    private const val ALIAS = "regia-cthulhumud-accesso"
    private const val PREF = "accesso"

    const val INDIRIZZO_PREDEFINITO = "https://timrouter.dns.army/cthulhumud-admin"

    fun leggi(ctx: Context): Accesso? {
        val p = ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE)
        val ind = p.getString("indirizzo", null) ?: return null
        val ut = p.getString("utente", null) ?: return null
        val cif = p.getString("password", null) ?: return null
        return try { Accesso(ind, ut, decifra(cif)) } catch (_: Exception) { null }
    }

    fun indirizzoSalvato(ctx: Context): String =
        ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE).getString("indirizzo", null) ?: INDIRIZZO_PREDEFINITO

    fun utenteSalvato(ctx: Context): String =
        ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE).getString("utente", null) ?: "admin"

    fun salva(ctx: Context, a: Accesso) {
        ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE).edit { this
            .putString("indirizzo", a.indirizzo).putString("utente", a.utente)
            .putString("password", cifra(a.password)) }
    }

    /** Dimentica la password (restano indirizzo e utente, per riaccedere più in fretta). */
    fun dimentica(ctx: Context) {
        ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE).edit { remove("password") }
        dimenticaSessione(ctx)
    }

    // ------------------------------------------------------------------ sessione della regia
    // Audit del 15 dicembre 2026 (APP-4): il cookie di sessione si conserva (cifrato come la
    // password, con la sua scadenza) e lo usano sia l'app sia la Sentinella: un accesso nuovo solo
    // quando la regia risponde 401, non uno a ogni giro della Sentinella o a ogni apertura.

    /** Il cookie salvato per questo indirizzo e utente, se non è scaduto (con un minuto di margine). */
    fun sessione(ctx: Context, indirizzo: String, utente: String): String? {
        val p = ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE)
        if (p.getString("sessione_per", null) != "$indirizzo|$utente") return null
        if (p.getLong("sessione_scade", 0L) < System.currentTimeMillis() + 60_000) return null
        val cif = p.getString("sessione", null) ?: return null
        return try { decifra(cif) } catch (_: Exception) { null }
    }

    fun salvaSessione(ctx: Context, indirizzo: String, utente: String, cookie: String, scadeMs: Long) {
        try {
            ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE).edit { putString("sessione_per", "$indirizzo|$utente")
                .putString("sessione", cifra(cookie)).putLong("sessione_scade", scadeMs) }
        } catch (_: Exception) {}
    }

    fun dimenticaSessione(ctx: Context) {
        ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE).edit { remove("sessione").remove("sessione_per").remove("sessione_scade") }
    }

    /**
     * Cifra e decifra un testo qualunque con la chiave del Keystore. Audit del 15 dicembre 2026
     * (APP-17): la cronologia dei comandi della Console era in chiaro nelle preferenze.
     */
    fun cifraTesto(testo: String): String = cifra(testo)
    fun decifraTesto(testo: String): String? = try { decifra(testo) } catch (_: Exception) { null }

    private fun chiave(): SecretKey {
        val ks = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (ks.getKey(ALIAS, null) as? SecretKey)?.let { return it }
        val g = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        g.init(KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
            .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setKeySize(256).build())
        return g.generateKey()
    }

    private fun cifra(testo: String): String {
        val c = Cipher.getInstance("AES/GCM/NoPadding")
        c.init(Cipher.ENCRYPT_MODE, chiave())
        val iv = c.iv
        val dati = c.doFinal(testo.toByteArray(Charsets.UTF_8))
        return Base64.encodeToString(iv, Base64.NO_WRAP) + ":" + Base64.encodeToString(dati, Base64.NO_WRAP)
    }

    private fun decifra(s: String): String {
        val (iv, dati) = s.split(":", limit = 2).map { Base64.decode(it, Base64.NO_WRAP) }
        val c = Cipher.getInstance("AES/GCM/NoPadding")
        c.init(Cipher.DECRYPT_MODE, chiave(), GCMParameterSpec(128, iv))
        return String(c.doFinal(dati), Charsets.UTF_8)
    }
}
