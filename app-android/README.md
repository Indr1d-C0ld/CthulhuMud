# Regia CthulhuMUD: app Android della regia

App Android nativa (Kotlin e Jetpack Compose, Material 3) per la [regia di CthulhuMUD](../regia/LEGGIMI.md),
il pannello di amministrazione del MUD lovecraftiano su Balthasar. Parla con la stessa API della pagina
web, con lo stesso accesso, e non apre nessun servizio nuovo. In italiano, con i colori della
pagina web: inchiostro, carta e ottone; dalla 1.0.2 i testi nuovi hanno anche la versione inglese, che
compare se il telefono è in inglese (funzione `T("it", "en")` in `Ui.kt`, come nel gioco).

<p align="center">
  <img src="docs/a-panoramica.png" width="24%" alt="Panoramica: gioco acceso, ora di gioco e luna, pulsanti Avvia, Reload, Riavvia e Ferma, connessi con la lingua">
  <img src="docs/b-mappa.png" width="24%" alt="Mappa di Arkham: vie e edifici, tre giocatori dal vivo, una in combattimento con un cultista">
  <img src="docs/c-personaggio.png" width="24%" alt="Scheda di un personaggio: salute, mana, movimento e sanità, azioni sul personaggio e sull'account">
  <img src="docs/d-regolazioni.png" width="24%" alt="Regolazioni: il moltiplicatore dell'esperienza modificato, con predefinito e limiti">
</p>

Le immagini sono della **modalità dimostrativa** («Prova con dati dimostrativi» nella schermata di
accesso), riconoscibile dalla striscia ambra «DIMOSTRAZIONE» sotto il titolo. Il mondo è quello vero del gioco (le 240 stanze, le uscite e la disposizione della mappa,
preparati da `mondo_dimostrativo.py` con il codice del pannello); giocatori, account, mostri, eventi,
log e numeri sono inventati, con gli indirizzi riservati alla documentazione (192.0.2.0/24,
198.51.100.0/24). Serve per provare l'app senza server e per le immagini pubbliche.

## Cosa fa

| Sezione | Contenuto |
|---|---|
| **Panoramica** | Stato dal vivo (acceso, spento, «acceso ma l'API tace», interruttore motore), da quanto, ora di gioco e luna, commit, Evennia, wizlock; Avvia / Reload / Riavvia / Ferma con preavviso scelto (subito … 10 min), avviso ai giocatori in due lingue con un'aggiunta facoltativa, e «Annulla» durante l'attesa; connessi con la lingua (IT/EN) e la stanza; numeri del mondo; risorse di server, portal e Balthasar; le ultime due ore; ultimi eventi; annuncio a tutti in italiano e in inglese; battito degli script globali con «Riarma» |
| **Mappa** | La carta delle aree disegnata dall'app (Canvas) dal layout già calcolato dal pannello: vista d'insieme con i continenti (veglia, oltre l'umano, Terre del Sogno) e i passaggi fra le aree, una vista per area con vie, edifici, ambienti interni, strade, ingressi, porte chiuse e uscite verso le altre aree; piani (scale ↑ ↓); zoom con due dita, doppio tocco, trascinamento, + / −, «tutto in vista»; giocatori dal vivo ogni 5 secondi (colore della lingua, anello della salute, bagliore in combattimento); mostri e PNG accendibili. Tocco su una stanza → la sua scheda; su un giocatore → la sua scheda |
| **Scheda della stanza** | Nome e descrizione in italiano e in inglese, area, buio, uscite (tocco → la stanza di là), contenuto (giocatori, mostri, PNG, oggetti); «Teletrasporta qui un giocatore», «Sulla mappa» |
| **Giocatori** | Connessi (stanza, client, indirizzo, inattività, «Espelli» della singola sessione; chi è fermo alla schermata d'ingresso compare come «in attesa di accesso»), account (ricerca e filtri: connessi, staff, bannati, lingua, assenti) e personaggi (ricerca e filtri: in combattimento, congelati, sanità bassa) |
| **Scheda del personaggio** | Livello, razza, sottorazza, professioni, salute, mana, movimento e sanità, oro, taglia, stanza, clan, divinità, attributi, abilità, incantesimi, equipaggiamento, inventario, effetti; azioni: messaggio in italiano e in inglese, teletrasporto (scelta della stanza per nome, area o numero), ristora, congela/scongela, sulla mappa; sull'account: permessi, lingua, nuova password (due volte), espelli, banna/togli il ban |
| **Console** | Log dal vivo di server e portal mescolati in ordine di tempo (filtro, fonte, segui, «a capo» spento per le tabelle larghe), errori e avvisi colorati; comandi di gioco come l'account #1 con la risposta e la cronologia (cifrata); quelli che possono cambiare qualcosa chiedono conferma |
| **Moderazione** | Canali con la storia, annuncio sul canale come «Regia», silenzia e riabilita; ban di account e indirizzi (anche con i jolly); annuncio a tutti, messaggio privato, teletrasporto d'urgenza |
| **Regolazioni** | Le costanti del gioco per gruppo, con descrizione, valore, predefinito e limiti; modifica con «da … a …» e ripristino del predefinito |
| **Statistiche** | Account, la settimana, personaggi per razza, professione, livello e lingua, economia, classifiche, mostri per specie, stanze per area |
| **Telemetria** | Grafici disegnati dall'app su 2 ore, 24 ore, 7 e 30 giorni: connessi (totale, IT, EN), CPU e memoria di server e portal, CPU, memoria e carico di Balthasar, mostri, oggetti, tempo acceso |
| **Eventi** | Il registro del gioco (filtri per tipo e testo, con i dati) e quello delle azioni della regia (ricerca) |
| **Mondo** | Script globali con «Riarma», wizlock, `COSTRUISCIMONDO` con il riepilogo, ricerca delle stanze |
| **Impostazioni** | Attesa predefinita prima di fermare e campionamento della telemetria; notifiche dell'app (con il rimando alle impostazioni di Android se il permesso manca); indirizzo; uscita |

Ogni azione che cambia qualcosa chiede conferma (nella dimostrazione il titolo della conferma comincia
con «Dimostrazione ·») e finisce nel registro della regia come quelle fatte dalla pagina web; mentre
aspetta la risposta una linea sottile scorre sotto il titolo, e gli errori della regia (per esempio «Il
gioco è spento.») compaiono in basso. La password della regia si cambia dalla pagina web.

In orizzontale la barra in basso diventa una colonna a sinistra e titolo e stato stanno su una riga:
Console e Mappa hanno l'altezza per lavorare. Girando il telefono il testo scritto e le finestre aperte
restano. Se la regia non risponde l'app riprova da sola, sempre più di rado (4, 8, 16… fino a 60
secondi), e dopo due tentativi falliti lo dice: «La regia non risponde · ultimo stato alle HH:MM».

**Notifiche.** Ogni 15 minuti (il minimo di WorkManager) l'app chiede lo stato alla regia e avvisa se il
gioco si è acceso, spento o è giù (processi vivi ma l'API tace), se è entrato qualcuno e degli eventi
importanti del registro (morti, PK, remort, errori, nuovi account), ognuno una volta sola. Durante un
avvio o un arresto decisi dalla regia tace, e dopo un «Ferma» dalla regia dice «Fermato dalla regia»
(non parla del watchdog). Se due controlli di fila falliscono avvisa «La regia non risponde»; la
notifica sparisce quando torna. Usa la sessione salvata dall'app: nessun accesso nuovo a ogni giro.
Si spengono in Impostazioni; «Esci» le ferma e il rientro le fa ripartire.

## Come parla con la regia

- Indirizzo predefinito `https://timrouter.dns.army/cthulhumud-admin` (certificato valido); dalla rete
  di casa o dalla VPN anche `http://192.168.178.27/cthulhumud-admin` o `http://10.77.0.1/cthulhumud-admin`.
  Un indirizzo scritto senza `https://` lo riceve da solo. In chiaro sono permessi solo gli indirizzi
  di Balthasar e `10.0.2.2` (l'emulatore), in `res/xml/network_security_config.xml`; sotto un
  indirizzo `http://` l'app ricorda che password e sessione viaggiano in chiaro. Gli errori di rete
  sono spiegati in parole («Nome sconosciuto o nessuna rete», «Tempo scaduto», «In chiaro si parla
  solo con Balthasar…»).
- Rete locale: con targetSdk 37, su Android 17 e successivi la rete di casa e la VPN chiedono il
  permesso «Dispositivi nelle vicinanze» (`ACCESS_LOCAL_NETWORK`); l'app lo chiede prima di entrare,
  solo per quegli indirizzi (`ReteLocale.kt`).
- Accesso: `POST /api/accesso` con `{utente, password}`, poi il cookie `cthulhumud_regia` (12 ore),
  conservato cifrato con la sua scadenza e usato anche dalla Sentinella: alla riapertura dell'app e a
  ogni giro delle notifiche non si rifà l'accesso. Se scade o la regia lo chiude, l'app rientra da sola
  (un solo nuovo accesso anche se più richieste trovano la sessione scaduta insieme) e ripete la
  richiesta; se la password è cambiata torna alla schermata d'accesso. Le POST sono sempre JSON.
- Letture: `/api/stato`, `/api/io`, `/api/sessioni`, `/api/account[/<id>]`, `/api/personaggi`,
  `/api/personaggio/<id>`, `/api/stanza/<id>`, `/api/eventi`, `/api/statistiche`, `/api/regolazioni`,
  `/api/canali`, `/api/canale/<nome>/storia`, `/api/ban`, `/api/log`, `/api/telemetria`,
  `/api/registro`, `/api/impostazioni`; mappa da `/api/mappa` (aree, stanze con x, y, z e tipo,
  collegamenti, uscite esterne: il layout lo calcola il pannello) e `/api/posizioni`.
- Azioni: `POST /api/azione` con lo stesso corpo della pagina web (`{tipo, ...}`; `COSTRUISCIMONDO`
  e i comandi aspettano fino a 10 minuti); avvio e arresto con `POST /api/gioco`
  (`{azione, attesa_s, annuncio, testo_it, testo_en}`) e `POST /api/gioco/annulla`;
  `POST /api/impostazioni`.
- Tempo reale: lo stesso flusso SSE della pagina web (`/api/flusso`: `stato`, `evento`, `log`,
  `azione`); se cade, un aggiornamento ogni 15 secondi finché non torna. Le posizioni della mappa si
  leggono ogni 5 secondi, i connessi ogni 10, solo mentre la pagina è aperta. In secondo piano si
  ferma tutto e riparte al ritorno.
- Il riferimento dell'API è il codice del pannello (`regia/pannello/app.py`, `regia/pannello/mappa.py`)
  e il contratto in [`regia/PROGETTO.md`](../regia/PROGETTO.md).

## Sicurezza

- La password è cifrata con una chiave AES-GCM del Keystore di Android, che non esce dal telefono;
  sul disco dell'app c'è solo il testo cifrato. Con la stessa chiave sono cifrati il cookie della
  sessione e la cronologia dei comandi della Console. «Esci» cancella password, sessione, cronologia e
  i nomi dei connessi visti dalle notifiche.
- Le schermate dell'app non si possono catturare né registrare, e fra le app recenti l'anteprima è
  nera (`FLAG_SECURE`); fa eccezione la dimostrazione, che ha solo dati inventati e serve per le
  immagini di questo README.
- Non c'è un blocco dell'app con impronta o PIN: chi ha in mano il telefono sbloccato può aprirla.
  Si può aggiungere (`BiometricPrompt` con una chiave del Keystore che chiede l'autenticazione), ma è
  una scelta: per ora vale il blocco del telefono.
- Backup dell'app disattivati (`allowBackup=false`, e niente backup nel cloud né trasferimento fra
  dispositivi su Android 12+).
- HTTPS ovunque tranne gli indirizzi di Balthasar in LAN/VPN e l'emulatore.
- L'app non ha segreti propri: niente token dell'API di regia (resta su Balthasar), solo la sessione
  della regia come la pagina web, con il limite ai tentativi e il registro delle azioni del pannello.
- Le password nuove degli account non compaiono nel registro (le oscura il pannello) né nella console.

## Compilare

```bash
cd app-android
./compila.sh            # dist/RegiaCthulhuMUD-Android-<versione>.apk, ridotta con R8 e firmata
```

Serve la toolchain di Melchior (`~/Android/env.sh`: JDK 21, SDK con la piattaforma 37.0 e i
build-tools 37.0.0, fissati in `compila.sh`). Lo script si ferma se il `versionCode` non è più alto di
quello degli APK già in `dist/`, e alla fine mostra il certificato (SHA-256
`52e35983…ea79121e`, sempre lo stesso) e lo SHA-256 dell'APK.

Prove JVM delle funzioni pure (testi del gioco, indirizzi, errori di rete, ordine del log, eventi della
Sentinella, permessi, regolazioni, sessioni):

```bash
./gradlew testDebugUnitTest lintDebug && ./gradlew --stop
```

**Toolchain** (16 dicembre 2026, ultime stabili su Google Maven, Maven Central, plugins.gradle.org e
services.gradle.org):

| Componente | Versione |
|---|---|
| Gradle (wrapper, SHA-256 fissato) | 9.9.4 |
| Android Gradle Plugin | 9.5.3 |
| Kotlin (plugin Compose) | 2.5.0 |
| Compose BOM | 2026.09.00 (ui 1.12.1, material3 1.4.0) |
| androidx.core / lifecycle / activity / work | 1.20.0 / 2.11.1 / 1.13.0 / 2.12.0 |
| kotlinx-coroutines-android | 1.11.0 (dichiarata) |
| compileSdk / targetSdk / minSdk | 37.0 / 37 / 28 |

Il BOM non è l'ultimo (2026.12.00, Compose 1.13): Compose 1.13 chiede compileSdk 37.1 o più, e la
toolchain ha la piattaforma 37.0. Per passarci: `sdkmanager "platforms;android-37.2"`, poi
`compileSdk { version = release(37) { minorApiLevel = 2 } }`. Le icone non vengono più da
`material-icons-core` (ferma alla 1.7.8): sono vettori dell'app in `res/drawable/ic_*.xml`.
La chiave di firma sta **fuori dal repository**, in `~/.config/regia-cthulhumud-android/`
(`regia-cthulhumud.keystore`, alias `regia-cthulhumud`, e `keystore.env` con le password, cartella 700
e file 600). Va conservata: senza, gli aggiornamenti non si installano sopra l'app già presente.

Prova sul telefono (debug wireless) o sull'emulatore `pixel_a36`:

```bash
adb install -r dist/RegiaCthulhuMUD-Android-1.0.2.apk
```

Per provarla contro una regia vera senza toccare Balthasar: un gioco di prova (porte 48xx, API di regia
4810) e una copia locale del pannello con una config di prova fuori dal repo (`http_port` per
esempio 8196, `api_porta` 4810, `gioco_dir` e `token_file` del gioco di prova, una password di prova
con `pannello.config.hash_password`): `python3 -m pannello --config <config di prova>`. Dall'emulatore
l'indirizzo è `http://10.0.2.2:8196`. Le schermate della regia vera escono nere (`FLAG_SECURE`): per
le prove si legge l'interfaccia con `adb shell uiautomator dump`.

Il mondo della modalità dimostrativa si rigenera, se cambia la mappa, con
`python3 app-android/mondo_dimostrativo.py` (scrive `app/src/main/res/raw/mondo_dimostrativo.json`).

## Struttura

| File | Contenuto |
|---|---|
| `Pannello.kt` | Client HTTP: accesso, rientro automatico, GET (oggetti ed elenchi JSON), POST JSON, azioni lunghe, flusso SSE, errori di rete in parole |
| `Credenziali.kt` | Indirizzo, utente, password e sessione cifrate nel Keystore |
| `ReteLocale.kt` | Quando serve il permesso per la rete locale (targetSdk 37) |
| `Regia.kt` | ViewModel: sessione, stato dal vivo, eventi, log, layout della mappa, navigazione (sezioni e schede), azioni con esito, COSTRUISCIMONDO |
| `MainActivity.kt` | Accesso, struttura (barra in basso, «Altro»), ciclo di vita (flusso fermo in secondo piano) |
| `SchermatePrincipali.kt` | Panoramica (avvio e arresto con preavviso, annuncio, script) e Console |
| `SchermataMappa.kt` | La carta: vista d'insieme e per area, gesti, giocatori, mostri, PNG; la scheda della stanza |
| `SchermateGiocatori.kt` | Connessi, account, personaggi; schede del personaggio e dell'account; finestre delle azioni; scelta di stanze e personaggi |
| `SchermateAltro.kt` | Moderazione, Regolazioni, Statistiche, Telemetria, Eventi, Mondo, Impostazioni |
| `Grafici.kt` | Grafici disegnati in Compose: linee nel tempo, scintille, barre |
| `Sentinella.kt` | Controllo periodico e notifiche (WorkManager) |
| `Dimostrazione.kt` | La regia finta della modalità dimostrativa |
| `Ui.kt` | Tema (i colori di `pannello.css`), `T("it", "en")`, formati, componenti comuni, ripetizioni legate al ciclo di vita |
| `res/drawable/ic_*.xml` | Le icone (vettori Material, Apache 2.0) |
| `src/test/…/FunzioniTest.kt` | Prove JVM delle funzioni pure |

## Versioni

| Versione | Data | Novità |
|---|---|---|
| 1.0.0 | 15 dic 2026 | Prima versione: tutte le sezioni sopra, mappa disegnata dall'app, notifiche, modalità dimostrativa |
| 1.0.1 | 16 dic 2026 | Se la regia rifiuta la password salvata (perché è stata cambiata) l'app torna alla schermata d'accesso e la dimentica, invece di ritentare a raffica e far scattare il blocco dei tentativi anche per la password giusta; la Sentinella smette di provare e lo dice con una notifica (audit del 15 dicembre 2026, APP-1) |
| 1.0.2 | 16 dic 2026 | Le altre voci dell'audit del 15 dicembre 2026 (APP-2…APP-26). **Difetti**: un accesso lento non sostituisce più la dimostrazione (durante l'accesso il pulsante è «Annulla l'accesso»); la Sentinella non rinotifica lo stesso evento a ogni giro e non fa più un accesso a ogni giro (sessione conservata, anche per l'app); dopo «Esci» e un nuovo accesso le notifiche ripartono; scheda della stanza e Telemetria si aggiornano da sole; Console con server e portal in ordine di tempo; filtro «Staff» e finestra dei permessi corretti; orizzontale usabile (colonna di navigazione, Console e Mappa compatte) e niente più testo perso girando il telefono; striscia fissa «DIMOSTRAZIONE»; «NaN» e «1e999» nelle regolazioni non chiudono più l'app; con il permesso delle notifiche negato l'interruttore è spento e c'è il rimando alle impostazioni; messaggio privato dalla Moderazione con la lingua giusta; sessioni in attesa di accesso mostrate ed espellibili. **Migliorie**: la mappa di un'area non si ridisegna più a ogni fotogramma senza combattimenti; regia irraggiungibile detta in alto e con attesa crescente, e dalla Sentinella con una notifica; niente catture dello schermo, cronologia dei comandi cifrata e cancellata all'uscita; avviso per gli indirizzi `http://` e `https://` aggiunto da solo; errori di rete in parole; linea di «azione in corso»; newlock, sottorazza, professioni e taglia; accessibilità (righe da 48 dp, descrizione della mappa per TalkBack, log senza a capo); 17 prove JVM; `compila.sh` con build-tools fissati e controlli. **Toolchain**: Gradle 9.9.4, AGP 9.5.3, Kotlin 2.5.0, Compose BOM 2026.09.00, AndroidX aggiornate, targetSdk 37 (con il permesso per la rete locale), icone dell'app al posto di material-icons-core. I testi nuovi sono anche in inglese. **Dopo la revisione**: un accesso annullato non azzera più quello partito dopo (che poteva prendere il posto della dimostrazione); la password salvata rifiutata si dimentica anche senza sessione salvata; su Android 17, con la password salvata, «Concedi il permesso e riprova» per la rete locale; «Esci» toglie anche la notifica «La regia non risponde»; chi aveva fatto «Esci» con la 1.0.1 ritrova le notifiche accese al nuovo accesso. Aggiornamento dalla 1.0.1 provato sull'emulatore: credenziali e cronologia conservate (la cronologia ora cifrata), nessun accesso in più della Sentinella |

Distribuzione: FileGator di Balthasar, cartella `APKs` (`RegiaCthulhuMUD-Android-<versione>.apk`).
L'APK firmato della versione corrente è anche in `dist/`.
