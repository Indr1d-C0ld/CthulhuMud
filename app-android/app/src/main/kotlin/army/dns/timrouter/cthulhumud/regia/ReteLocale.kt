package army.dns.timrouter.cthulhumud.regia

import android.content.Context
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.content.ContextCompat

/**
 * Audit del 15 dicembre 2026 (APP-26): con targetSdk 37, su Android 17 e successivi il traffico verso
 * la rete locale (Balthasar in casa, http://192.168.178.27) passa solo con il permesso
 * ACCESS_LOCAL_NETWORK, chiesto all'utente; senza, le connessioni scadono in silenzio. Qui si
 * decide quando serve, per chiederlo prima dell'accesso e per dire perché la regia non risponde.
 */
object ReteLocale {
    const val PERMESSO = "android.permission.ACCESS_LOCAL_NETWORK"

    /** Vero se l'indirizzo della regia è sulla rete locale (o su una VPN con indirizzi privati). */
    fun locale(indirizzo: String): Boolean {
        val host = Regex("^[a-zA-Z][a-zA-Z0-9+.-]*://([^/:?#]+|\\[[^\\]]+])").find(Pannello.normalizzaIndirizzo(indirizzo))
            ?.groupValues?.get(1)?.trim('[', ']')?.lowercase() ?: return false
        if (listOf(".local", ".lan", ".home.arpa", ".internal").any { host.endsWith(it) } || host == "localhost") return true
        val n = host.split('.').map { it.toIntOrNull() ?: -1 }
        if (n.size == 4 && n.all { it in 0..255 }) {
            return n[0] == 10 || (n[0] == 172 && n[1] in 16..31) || (n[0] == 192 && n[1] == 168) ||
                (n[0] == 169 && n[1] == 254) || (n[0] == 100 && n[1] in 64..127) || n[0] == 127
        }
        if (':' in host) return host.startsWith("fc") || host.startsWith("fd") || host.startsWith("fe8") || host == "::1"
        return false
    }

    /** Vero se su questo telefono, per questo indirizzo, serve il permesso e non c'è ancora. */
    fun manca(ctx: Context, indirizzo: String): Boolean =
        Build.VERSION.SDK_INT >= 37 && ctx.applicationInfo.targetSdkVersion >= 37 && locale(indirizzo) &&
            ContextCompat.checkSelfPermission(ctx, PERMESSO) != PackageManager.PERMISSION_GRANTED

    val spiegazione: String get() = T(
        "Per parlare con la regia sulla rete di casa o in VPN, Android chiede il permesso «Dispositivi nelle vicinanze» (rete locale). Concedilo dalla finestra di Android o dalle impostazioni dell'app.",
        "To reach the admin panel on the home network or the VPN, Android needs the «Nearby devices» (local network) permission. Grant it from Android's prompt or from the app settings.")
}
