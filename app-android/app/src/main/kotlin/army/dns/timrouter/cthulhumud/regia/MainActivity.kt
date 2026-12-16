package army.dns.timrouter.cthulhumud.regia

import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat

class MainActivity : ComponentActivity() {
    private val regia: Regia by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // Audit del 15 dicembre 2026 (APP-17): niente catture, registrazioni né anteprime fra le app
        // recenti, che mostravano email e indirizzi dei giocatori. Solo la dimostrazione (dati
        // inventati) si può fotografare, per le immagini del README: vedi App().
        window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        enableEdgeToEdge(
            statusBarStyle = androidx.activity.SystemBarStyle.dark(android.graphics.Color.TRANSPARENT),
            navigationBarStyle = androidx.activity.SystemBarStyle.dark(android.graphics.Color.TRANSPARENT))
        setContent { TemaRegia { App(regia) } }
    }

    // in secondo piano il flusso dal vivo si chiude; riparte al ritorno
    override fun onStart() { super.onStart(); if (regia.pannello != null) regia.avviaFlusso() }
    override fun onStop() { super.onStop(); regia.fermaFlusso() }
}

@Composable
fun App(r: Regia) {
    val finestra = androidx.activity.compose.LocalActivity.current?.window
    LaunchedEffect(r.dimostrazione) {
        if (r.dimostrazione) finestra?.clearFlags(WindowManager.LayoutParams.FLAG_SECURE)
        else finestra?.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
    }
    if (r.pannello == null) SchermataAccesso(r) else Principale(r)
}

// ------------------------------------------------------------------------------------------ accesso
@Composable
fun SchermataAccesso(r: Regia) {
    val ctx = LocalContext.current
    // APP-9: il testo scritto resta anche se l'attività viene ricreata
    var indirizzo by rememberSaveable { mutableStateOf(Credenziali.indirizzoSalvato(ctx)) }
    var utente by rememberSaveable { mutableStateOf(Credenziali.utenteSalvato(ctx)) }
    var password by remember { mutableStateOf("") }
    fun entra() = r.accedi(Accesso(indirizzo.trim(), utente.trim(), password))
    // APP-26: con targetSdk 37 la rete locale chiede il permesso prima dell'accesso
    val permessoRete = androidx.activity.compose.rememberLauncherForActivityResult(
        androidx.activity.result.contract.ActivityResultContracts.RequestPermission()) { entra() }
    Surface(Modifier.fillMaxSize(), color = Colori.inchiostro) {
        Column(
            Modifier.fillMaxSize().systemBarsPadding().imePadding().scorre().padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Spacer(Modifier.height(12.dp))
            Image(painterResource(R.drawable.ic_launcher_foreground), null, Modifier.size(120.dp).align(Alignment.CenterHorizontally))
            Text("Regia di CthulhuMUD", fontFamily = Serif, fontSize = 30.sp, fontWeight = FontWeight.SemiBold, color = Colori.ottoneChiaro,
                modifier = Modifier.fillMaxWidth(), textAlign = TextAlign.Center)
            Text("Solo per chi custodisce le chiavi.", color = Colori.carta3, fontStyle = FontStyle.Italic, fontFamily = Serif,
                modifier = Modifier.fillMaxWidth(), textAlign = TextAlign.Center)
            Spacer(Modifier.height(4.dp))
            OutlinedTextField(indirizzo, { indirizzo = it }, label = { Text("Indirizzo della regia") }, singleLine = true,
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Uri, imeAction = ImeAction.Next), modifier = Modifier.fillMaxWidth())
            OutlinedTextField(utente, { utente = it }, label = { Text("Utente") }, singleLine = true,
                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Next), modifier = Modifier.fillMaxWidth())
            OutlinedTextField(password, { password = it }, label = { Text("Password") }, singleLine = true,
                visualTransformation = PasswordVisualTransformation(),
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password, imeAction = ImeAction.Done), modifier = Modifier.fillMaxWidth())
            // Audit del 15 dicembre 2026 (APP-17): con http:// la password viaggia in chiaro
            if (indirizzo.trim().startsWith("http://", ignoreCase = true)) Text(
                T("http://: password e sessione viaggiano in chiaro. Solo dalla rete di casa o dalla VPN.",
                    "http://: password and session travel unencrypted. Only from the home network or the VPN."),
                color = Colori.ambra, fontSize = 12.sp)
            r.erroreAccesso?.let { Text(it, color = Colori.ruggine) }
            // Revisione della 1.0.2: password salvata ma permesso della rete locale mancante (Android 17)
            val permessoPerLeSalvate = androidx.activity.compose.rememberLauncherForActivityResult(
                androidx.activity.result.contract.ActivityResultContracts.RequestPermission()) { r.riprovaConLeCredenzialiSalvate() }
            if (!r.accedendo && password.isEmpty() && r.soloPermessoReteManca()) OutlinedButton(
                onClick = { permessoPerLeSalvate.launch(ReteLocale.PERMESSO) }, modifier = Modifier.fillMaxWidth()
            ) { Text(T("Concedi il permesso e riprova", "Grant the permission and retry")) }
            Button(
                onClick = { if (ReteLocale.manca(ctx, indirizzo)) permessoRete.launch(ReteLocale.PERMESSO) else entra() },
                enabled = !r.accedendo && indirizzo.isNotBlank() && utente.isNotBlank() && password.isNotEmpty(),
                modifier = Modifier.fillMaxWidth().height(52.dp)
            ) { if (r.accedendo) CircularProgressIndicator(Modifier.size(22.dp), strokeWidth = 2.dp) else Text("Entra", fontSize = 16.sp) }
            Text(
                "Dalla rete di casa o dalla VPN si può usare anche http://192.168.178.27/cthulhumud-admin. " +
                    "La password resta sul telefono, cifrata con una chiave del Keystore di Android.",
                color = Colori.carta3, fontSize = 12.sp
            )
            Spacer(Modifier.weight(1f))
            // Audit del 15 dicembre 2026 (APP-2): durante un accesso il pulsante lo annulla; prima apriva
            // la dimostrazione e, finito l'accesso, il server vero prendeva il suo posto senza avviso.
            if (r.accedendo) TextButton(onClick = { r.annullaAccesso() }, modifier = Modifier.align(Alignment.CenterHorizontally)) {
                Text(T("Annulla l'accesso", "Cancel sign-in"), color = Colori.carta2)
            } else TextButton(onClick = { r.avviaDimostrazione() }, modifier = Modifier.align(Alignment.CenterHorizontally)) {
                Text("Prova con dati dimostrativi", color = Colori.carta2)
            }
        }
    }
}

// ------------------------------------------------------------------------------------------ struttura
private data class VoceNav(val sezione: Sezione, val icona: Int)

// APP-26: le icone sono vettori dell'app (res/drawable), non più material-icons-core
private val NAV = listOf(
    VoceNav(Sezione.Panoramica, R.drawable.ic_casa),
    VoceNav(Sezione.Mappa, R.drawable.ic_segnaposto),
    VoceNav(Sezione.Giocatori, R.drawable.ic_persona),
    VoceNav(Sezione.Console, R.drawable.ic_matita),
    VoceNav(Sezione.Altro, R.drawable.ic_menu),
)

@Composable
private fun IconaNav(r: Regia, v: VoceNav, descrizione: String? = null) {
    val n = if (v.sezione == Sezione.Giocatori) r.connessi else 0
    if (n > 0) BadgedBox(badge = { Badge(containerColor = Colori.ottone, contentColor = Color.Black) { Text("$n") } }) { Icon(painterResource(v.icona), descrizione) }
    else Icon(painterResource(v.icona), descrizione)
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun Principale(r: Regia) {
    val snack = remember { SnackbarHostState() }
    val ctx = LocalContext.current
    LaunchedEffect(r.messaggio) { r.messaggio?.let { snack.showSnackbar(it); r.messaggio = null } }
    BackHandler(enabled = !(r.sezione == Sezione.Panoramica && r.dettaglio == null)) { r.indietro() }

    // permesso per le notifiche (Android 13+), chiesto quando si entra con le notifiche attive
    val permesso = androidx.activity.compose.rememberLauncherForActivityResult(
        androidx.activity.result.contract.ActivityResultContracts.RequestPermission()) { ok -> if (ok) Sentinella.attiva(ctx, true) }
    LaunchedEffect(r.pannello) {
        if (!r.dimostrazione && Sentinella.attivata(ctx)) {
            if (Build.VERSION.SDK_INT >= 33 && ContextCompat.checkSelfPermission(ctx, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED)
                permesso.launch(Manifest.permission.POST_NOTIFICATIONS)
            else Sentinella.attiva(ctx, true)
        }
    }

    // Audit del 15 dicembre 2026 (APP-9): in orizzontale la barra in basso diventa una colonna a
    // sinistra (NavigationRail), e la Console e la Mappa hanno di nuovo l'altezza per lavorare.
    val orizzontale = orizzontale()
    val corrente = if (!r.sezione.radice) Sezione.Altro else r.sezione
    val st = if (r.statoVecchio) InfoStato(infoStato(r.stato).etichetta, Colori.carta3, "vecchio") else infoStato(r.stato)
    CompositionLocalProvider(LocalDimostrazione provides r.dimostrazione) {
    Scaffold(
        containerColor = Colori.inchiostro,
        snackbarHost = { SnackbarHost(snack) { Snackbar(it, containerColor = Colori.inchiostro4, contentColor = Colori.carta) } },
        topBar = {
          Column {
            TopAppBar(
                title = {
                    // APP-9: in orizzontale titolo e stato su una riga, in una barra più bassa
                    if (orizzontale) Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        Text(r.dettaglio?.titolo ?: r.sezione.titolo, fontFamily = Serif, fontWeight = FontWeight.SemiBold, fontSize = 19.sp,
                            maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f, fill = false))
                        Spia(st.colore, 8)
                        Text(rigaStato(r, st), fontSize = 12.sp, color = Colori.carta3, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    } else Column {
                        Text(r.dettaglio?.titolo ?: r.sezione.titolo, fontFamily = Serif, fontWeight = FontWeight.SemiBold, fontSize = 21.sp,
                            maxLines = 1, overflow = TextOverflow.Ellipsis)
                        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            Spia(st.colore, 8)
                            Text(rigaStato(r, st), fontSize = 12.sp, color = Colori.carta3, maxLines = 1, overflow = TextOverflow.Ellipsis)
                        }
                    }
                },
                expandedHeight = if (orizzontale) 48.dp else TopAppBarDefaults.TopAppBarExpandedHeight,
                navigationIcon = {
                    if (!r.radice) IconButton(onClick = { r.indietro() }) { Icon(painterResource(R.drawable.ic_indietro), "Indietro") }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = Colori.inchiostro, titleContentColor = Colori.carta)
            )
            // Audit del 15 dicembre 2026 (APP-10): la dimostrazione si riconosce a colpo d'occhio, con una
            // striscia fissa; prima era una parola in fondo a una riga che si troncava.
            if (r.dimostrazione) Text(T("DIMOSTRAZIONE · dati inventati, nessun server", "DEMO · made-up data, no server"),
                color = Color(0xFF1C1405), fontSize = 12.sp, fontWeight = FontWeight.Bold, maxLines = 1, overflow = TextOverflow.Ellipsis,
                textAlign = TextAlign.Center, modifier = Modifier.fillMaxWidth().background(Colori.ambra).padding(vertical = 3.dp))
            // Audit del 15 dicembre 2026 (APP-19): un'azione è partita e la risposta non è ancora arrivata
            if (r.inCorso > 0) LinearProgressIndicator(Modifier.fillMaxWidth().height(2.dp), color = Colori.ottone, trackColor = Colori.inchiostro)
          }
        },
        bottomBar = {
            if (!orizzontale) NavigationBar(containerColor = Colori.inchiostro2) {
                NAV.forEach { v ->
                    NavigationBarItem(
                        selected = corrente == v.sezione,
                        onClick = { r.vai(v.sezione) },
                        icon = { IconaNav(r, v) },
                        label = { Text(v.sezione.titolo, fontSize = 11.sp) },
                        colors = NavigationBarItemDefaults.colors(selectedIconColor = Colori.inchiostro, selectedTextColor = Colori.ottoneChiaro,
                            indicatorColor = Colori.ottone, unselectedIconColor = Colori.carta3, unselectedTextColor = Colori.carta3)
                    )
                }
            }
        }
    ) { pad ->
      Row(Modifier.padding(pad).consumeWindowInsets(pad).fillMaxSize()) {
        if (orizzontale) NavigationRail(containerColor = Colori.inchiostro2, windowInsets = WindowInsets.navigationBars.only(WindowInsetsSides.Start)) {
            NAV.forEach { v ->
                NavigationRailItem(
                    selected = corrente == v.sezione,
                    onClick = { r.vai(v.sezione) },
                    // l'etichetta c'è solo per la voce scelta: TalkBack legge il nome dall'icona
                    icon = { IconaNav(r, v, if (corrente == v.sezione) null else v.sezione.titolo) },
                    label = { Text(v.sezione.titolo, fontSize = 11.sp) },
                    alwaysShowLabel = false,
                    colors = NavigationRailItemDefaults.colors(selectedIconColor = Colori.inchiostro, selectedTextColor = Colori.ottoneChiaro,
                        indicatorColor = Colori.ottone, unselectedIconColor = Colori.carta3, unselectedTextColor = Colori.carta3)
                )
            }
        }
        // APP-20: consumeWindowInsets, perché imePadding() dentro le pagine non conti due volte la barra in basso
        Box(Modifier.weight(1f).fillMaxHeight()) {
            when (val d = r.dettaglio) {
                is Dettaglio.Personaggio -> SchermataPersonaggio(r, d.id)
                is Dettaglio.Account -> SchermataAccount(r, d.id)
                is Dettaglio.Stanza -> SchermataStanza(r, d.id)
                null -> when (r.sezione) {
                    Sezione.Panoramica -> SchermataPanoramica(r)
                    Sezione.Mappa -> SchermataMappa(r)
                    Sezione.Giocatori -> SchermataGiocatori(r)
                    Sezione.Console -> SchermataConsole(r)
                    Sezione.Altro -> SchermataAltro(r)
                    Sezione.Moderazione -> SchermataModerazione(r)
                    Sezione.Regolazioni -> SchermataRegolazioni(r)
                    Sezione.Statistiche -> SchermataStatistiche(r)
                    Sezione.Telemetria -> SchermataTelemetria(r)
                    Sezione.Eventi -> SchermataEventi(r)
                    Sezione.Mondo -> SchermataMondo(r)
                    Sezione.Impostazioni -> SchermataImpostazioni(r)
                }
            }
        }
      }
    }
    }
}

/** La riga sotto il titolo: stato del gioco, ora di Arkham, dal vivo o no, stato vecchio (APP-16). */
private fun rigaStato(r: Regia, st: InfoStato): String {
    if (r.statoVecchio) return T("La regia non risponde · ultimo stato alle ", "The admin panel is not answering · last state at ") + quando(r.statoAlle)
    val n = r.connessi
    return (if (st.chiave == "acceso") "Acceso · $n ${if (n == 1) "connesso" else "connessi"}" else st.etichetta) +
        r.api.str("ora_di_gioco").takeIf { it.isNotBlank() && r.apiOk }?.let { " · ad Arkham le $it" }.orEmpty() +
        (if (!r.dimostrazione && !r.collegato) " · non dal vivo" else "")
}

@Composable
fun SchermataAltro(r: Regia) {
    val voci = listOf(
        Triple(Sezione.Moderazione, R.drawable.ic_avviso, "Canali con la storia, silenzia e riabilita, annunci sul canale, ban"),
        Triple(Sezione.Regolazioni, R.drawable.ic_chiave_inglese, "Le costanti del gioco per gruppo: valore, predefinito, limiti"),
        Triple(Sezione.Statistiche, R.drawable.ic_stella, "Account, personaggi per razza e professione, economia, classifiche"),
        Triple(Sezione.Telemetria, R.drawable.ic_info, "Connessi, CPU e memoria di server e portal, mostri, nel tempo"),
        Triple(Sezione.Eventi, R.drawable.ic_elenco, "Il registro del gioco e quello delle azioni della regia"),
        Triple(Sezione.Mondo, R.drawable.ic_luogo, "Script globali, wizlock, COSTRUISCIMONDO, ricerca delle stanze"),
        Triple(Sezione.Impostazioni, R.drawable.ic_ingranaggio, "Notifiche, attesa prima di fermare, indirizzo, uscita"),
    )
    Pagina {
        Scheda {
            voci.forEach { (sez, ic, sotto) ->
                VoceElenco(sez.titolo, sotto, sinistra = { Icon(painterResource(ic), null, tint = Colori.ottone) }, onClick = { r.vai(sez) })
            }
        }
        Scheda("La regia") {
            Valore("Indirizzo", r.pannello?.base ?: "—")
            Valore("Utente", r.utente.ifBlank { "—" })
            Valore("Versione della regia", r.versionePannello.ifBlank { "—" })
            Valore("Evennia", r.api.str("versione_evennia").ifBlank { "—" })
            Valore("Commit del gioco", r.api.str("commit").ifBlank { "—" })
            Valore("App", BuildConfig.VERSION_NAME)
        }
    }
}
