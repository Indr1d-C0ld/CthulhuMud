# Regia di CthulhuMUD

Il pannello di amministrazione di CthulhuMUD, sullo stesso schema dei pannelli
degli altri giochi di Balthasar (Project Zomboid, Minecraft, Ultima): un
servizio a parte, con il suo login, pubblicato da Apache sotto
`/cthulhumud-admin/` e riservato all'admin. È tutto in italiano.

Il contratto fra le parti (API dentro Evennia, pannello, mappa) è in
[`PROGETTO.md`](PROGETTO.md). Questo file descrive il pannello (parte B).

## Cosa fa

Una pagina sola, con undici sezioni:

| Sezione | Cosa c'è |
|---|---|
| **Panoramica** | stato del gioco (acceso/spento, da quanto, commit, versione di Evennia, ora di gioco e luna, wizlock), pulsanti Avvia/Reload/Riavvia/Ferma con conferma, connessi ora per lingua, numeri del mondo, risorse di server, portal e macchina, mini-grafici delle ultime due ore, ultimi eventi dal vivo, annuncio a tutti in due lingue, battito degli script globali con «Riarma» |
| **Giocatori** | sessioni connesse (messaggio, mappa, espulsione); account con filtri e scheda (permessi, lingua, nuova password, ban, espulsione); personaggi con filtri e scheda completa (attributi, abilità, inventario, equipaggiamento, effetti) e azioni: messaggio, teletrasporto in una stanza scelta, ristora, congela/scongela, vai sulla mappa |
| **Mappa** | la monta `js/mappa.js` (parte C); se non c'è, la sezione lo dice e il resto funziona |
| **Statistiche** | account, settimana, distribuzioni per razza, professione, livello, lingua, mostri per specie, stanze per area, economia, classifiche |
| **Telemetria** | grafici su 2 ore, 24 ore, 7 e 30 giorni: connessi (totale, italiano, inglese), CPU e memoria di server e portal, CPU, memoria e carico della macchina, mostri vivi, oggetti, quota di tempo acceso |
| **Console** | log di `server.log` e `portal.log` dal vivo, con filtro e pausa; comandi di gioco (come l'account #1) con storia |
| **Moderazione** | canali con storia recente, annuncio sul canale, silenzia/riabilita; ban di account e indirizzi; annunci e messaggi privati |
| **Regolazioni** | le costanti del gioco per gruppo, con descrizione, valore, predefinito e limiti; modifica con conferma e ripristino |
| **Mondo** | script globali, wizlock, COSTRUISCIMONDO con il riepilogo (il gioco resta fermo mentre lavora; un secondo clic è rifiutato), ricerca delle stanze con il dettaglio (uscite, contenuto, teletrasporto qui, vedi sulla mappa) |
| **Eventi** | il registro del gioco, filtrabile per tipo (il filtro lo chiede al gioco, quindi trova anche gli eventi rari vecchi), data e testo, che si aggiorna dal vivo, con le azioni di staff fatte nel gioco (BAN, BOOT, PERM, FORCE…); il registro delle azioni fatte dal pannello |
| **Impostazioni** | password del pannello, intervallo di campionamento, attesa prima di fermare o ricaricare |

Grafici e icone sono disegnati in SVG dal pannello stesso: nessuna libreria,
nessun CDN, nessun font esterno. L'interfaccia è scura (inchiostro, carta e
ottone, anni Venti) e si legge anche da telefono.

## Come parla col gioco

```
 browser ──https──> Apache /cthulhumud-admin/ ──> pannello (aiohttp, 127.0.0.1:8106)
                                                    └──http + X-Regia-Token──> API di regia (Evennia, 127.0.0.1:4010)
```

- **API di regia.** Il pannello legge il token da `game/server/regia.token`
  (lo crea il gioco; lo rilegge quando il file cambia) e lo manda in
  `X-Regia-Token`. Le letture del pannello (`/api/sessioni`, `/api/account`,
  `/api/account/<id>`, `/api/personaggi`, `/api/personaggio/<id>`,
  `/api/stanza/<id>`, `/api/eventi`, `/api/statistiche`,
  `/api/regolazioni`, `/api/canali`, `/api/canale/<nome>/storia`, `/api/ban`,
  `/api/mondo`, `/api/posizioni`) passano all'API con lo stesso percorso
  (`/api/eventi` anche con `?tipo=`); `/api/mappa` lo calcola il pannello
  (parte C); `POST /api/azione`
  passa a `POST /azione` con lo stesso corpo e finisce nel registro del
  pannello (ora, indirizzo, utente, esito; le password mai). Con l'API spenta
  le letture rispondono 503.
- **Processi.** Server e Portal di Evennia si trovano dai pidfile
  (`game/server/server.pid`, `portal.pid`), o in mancanza cercando con psutil
  i processi `twistd` di Evennia nella cartella del gioco. Da lì CPU e memoria.
- **Avvio e arresto.** `evennia start|stop|reload|reboot` nella cartella del
  gioco, con il venv nel PATH. Prima di fermare, ricaricare o riavviare il
  pannello annuncia ai giocatori, in italiano e in inglese, «il mondo si
  spegnerà fra N…», aspetta l'attesa scelta (con un secondo avviso a 10
  secondi) e intanto si può annullare. Senza l'avviso ai giocatori l'attesa
  vale lo stesso, e si può annullare allo stesso modo. «Riavvia» ferma e
  riaccende server e portal: in Evennia 6 `restart` è lo stesso di `reload`.
- **Il gioco in un'unità sua** (audit del 15 dicembre 2026, REG-14). Prima
  `evennia start` lanciato dal pannello demonizzava Portal e Server dentro il
  servizio del pannello: il gioco ne ereditava cgroup e restrizioni, e girava
  in un contenitore diverso a seconda di chi l'aveva acceso. Ora «Avvia» e
  «Riavvia» chiedono al gestore systemd dell'utente un'unità transitoria,
  `cthulhumud-gioco.service`:

  ```
  systemd-run --user --collect --unit=cthulhumud-gioco.service \
    -p Type=forking -p GuessMainPID=no -p <restrizioni> … evennia start
  ```

  con le stesse restrizioni di `deploy/systemd/cthulhumud.service` (in
  `/home` si vede e si scrive solo la cartella del progetto, `/tmp` privato,
  niente nuovi privilegi, 1 GB di memoria al massimo). L'unità resta attiva
  finché Portal o Server sono vivi, anche attraverso i reload, e sparisce da
  sola quando il gioco si ferma. «Riavvia» è `evennia stop` più l'avvio
  nell'unità; «Reload» e «Ferma» restano comandi diretti. Si guarda con
  `systemctl --user status cthulhumud-gioco`; l'uscita dell'ultimo avvio è in
  `dati/avvio-gioco.log`. Se il gestore utente non risponde o l'unità non
  parte, il pannello avvia il gioco direttamente, come prima, e l'esito lo
  dice. In `config.json`: `avvio_gioco` (`auto`, predefinito; `systemd`;
  `diretto`), `unita_gioco` (il nome), `unita_gioco_proprieta` (le
  restrizioni, una lista di `Chiave=valore`; `null` = quelle predefinite).
  Il gioco acceso al boot o dal watchdog resta in `cthulhumud.service`.
- **Interruttore motore.** Se esiste
  `/var/lib/balthasar/interruttori/motore/cthulhumud` (gioco spento di
  proposito dalla landing con `servizio spegni cthulhumud`), il pannello lo
  mostra e non avvia il gioco.
- **Log.** Coda di `game/server/logs/server.log` e `portal.log`, che regge la
  rotazione dei file.
- **Dal vivo.** `GET /api/flusso` (Server-Sent Events) manda `stato` ogni 5 s,
  `evento` per ogni nuovo evento del registro del gioco, `log` per le righe
  nuove, `campione` per la telemetria, `azione` alla fine di avvii e arresti.
- **Telemetria.** Ogni 30 s (regolabile) un campione in `dati/archivio.sqlite`:
  connessi per lingua, CPU e memoria di server e portal, CPU, memoria e carico
  della macchina, mostri vivi, oggetti. Due ore a piena risoluzione, poi medie
  di 5 minuti (con il picco dei connessi) tenute 31 giorni; i grafici di 24
  ore, 7 e 30 giorni usano passi di 5 minuti, mezz'ora e due ore.
- **Sonda.** `GET /api/sonda`, pubblica: 200 `{"ok": true, "connessi": n}` se
  il gioco risponde, 503 altrimenti. Per la card della landing.
- **Mappa.** Se c'è `pannello/mappa.py`, il server chiama
  `mappa.registra_rotte(app, chiama_api)`, che registra `/api/mappa` e
  `/api/posizioni`; altrimenti passa almeno `/api/posizioni`. La pagina, alla prima apertura della sezione, chiama
  `Mappa.monta(document.getElementById("mappa"), {base})`, dove `base` è il
  prefisso del pannello senza barra finale (`"/cthulhumud-admin"` dietro
  Apache, `""` in locale). «Vai sulla mappa» dalle altre sezioni manda l'evento
  `regia:mappa-vai` su `window` (con `{personaggio_id, stanza_id}`) e chiama
  `Mappa.vai(...)` se la mappa la offre.

## File

```
regia/
  pannello/            il server (python3 -m pannello)
    __main__.py        avvio e --imposta-password
    app.py             rotte, sessioni, flusso, compiti di fondo
    api.py             client dell'API di regia (chiama_api)
    gioco.py           processi, comandi evennia, interruttore, code dei log
    archivio.py        telemetria e registro delle azioni (sqlite)
    config.py          configurazione, password, limitatore
    mappa.py           parte C
  static/              la pagina (index.html, css/, js/, img/)
  deploy/              servizio utente, conf di Apache, installatori
  tests/               test con un'API finta (api_finta.py)
  config.esempio.json  la configurazione di partenza
  dati/                fuori da git: config.json, archivio.sqlite, sessioni.json
```

## Installazione su Balthasar

Serve il Python 3 di Debian (`/usr/bin/python3`) e `uv` (o, in mancanza, il
pacchetto `python3-venv`). Le librerie non vengono più da Debian: il pannello
ha un venv suo, `regia/venv` (fuori da git), con le versioni e gli hash di
[`requirements.txt`](requirements.txt) (aiohttp 3.14.5, psutil 7.2.2; le
dipendenze dirette in [`requirements.in`](requirements.in)). I pacchetti Debian
`python3-aiohttp` e `python3-psutil` non servono più (audit del 15 dicembre
2026, AGG-3: l'aiohttp 3.11 di Debian ha ancora decine di CVE aperte).
Il codice arriva con il repo in `~/Claude/balthasar-cthulhumud` (da Melchior, `bash strumenti/invia_balthasar.sh`).

1. Servizio utente, senza sudo (crea o allinea il venv al lock, crea `dati/` e
   la configurazione dall'esempio, lancia i test, installa e avvia
   `cthulhumud-regia`):

   ```
   bash ~/Claude/balthasar-cthulhumud/regia/deploy/installa.sh
   ```
2. Utente e password del pannello (la password non si vede mentre la scrivi):

   ```
   cd ~/Claude/balthasar-cthulhumud/regia
   venv/bin/python -m pannello --imposta-password
   systemctl --user restart cthulhumud-regia
   ```
3. Apache, una volta, con sudo:

   ```
   sudo bash ~/Claude/balthasar-cthulhumud/regia/deploy/installa-apache.sh
   ```

Il pannello sarà su `https://<Balthasar>/cthulhumud-admin/`.
Per aggiornarlo: l'invio da Melchior, poi `systemctl --user restart cthulhumud-regia`
(il gioco non si ferma). Se è cambiato `requirements.txt`, al posto del
riavvio si rilancia `bash deploy/installa.sh`, che allinea il venv e riavvia.
Per aggiornare una libreria: cambiare `requirements.in` e rigenerare il lock
dalla cartella `regia/` con
`uv pip compile requirements.in --python-version 3.13 --generate-hashes -o requirements.txt`. Log del pannello: `journalctl --user -u cthulhumud-regia -f`.

`dati/config.json` (permessi 600) ha i valori predefiniti di Balthasar: porta
8106, gioco in `~/Claude/balthasar-cthulhumud/game`, venv in
`~/Claude/balthasar-cthulhumud/venv`, API su 4010. Sul server di prova di
Melchior basta cambiare `api_porta` (4810) e i percorsi.

## Sicurezza

- Il pannello ascolta solo su `127.0.0.1`; da fuori si passa da Apache.
- In http il pannello risponde solo a Balthasar stesso, alla rete di casa
  (`192.168.178.0/24`) e alla VPN (`10.77.0.0/24`): l'app lo usa apposta in
  http da lì, perché il certificato vale solo per il nome. Da ogni altro
  indirizzo una richiesta in http viene mandata su
  `https://timrouter.dns.army` (audit del 15 dicembre 2026, REG-10; la regola
  è in `deploy/cthulhumud-regia.conf`). Niente HSTS: varrebbe per tutto il
  nome `timrouter.dns.army` e per tutte le sue porte, anche per servizi di
  Balthasar che non sono di questo progetto.
- Password con hash **scrypt** e sale (libreria standard), mai in chiaro su
  disco né in git. Nuova password: almeno 10 caratteri; cambiandola dal
  pannello si chiudono le altre sessioni.
- Sessioni di 12 ore con un cookie casuale di 256 bit, `HttpOnly`,
  `SameSite=Strict`, `Secure` quando Apache dice che la richiesta è in https;
  su disco (`dati/sessioni.json`, 600) c'è solo l'hash del cookie. Apache
  limita il cookie al percorso `/cthulhumud-admin/`.
- Al massimo 8 tentativi di accesso sbagliati in 10 minuti per indirizzo (il
  vero indirizzo è l'ultimo di `X-Forwarded-For`, quello scritto da Apache).
  Il tentativo si conta prima di verificare la password, quindi il limite
  regge anche le richieste mandate in parallelo.
- Tutte le API del pannello vogliono la sessione, tranne `/api/sonda` e
  l'accesso. Le richieste che cambiano qualcosa devono essere JSON (niente
  moduli da altri siti).
- Intestazioni: `Content-Security-Policy` (solo risorse del pannello),
  `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy`, niente cache per le API.
- Il token dell'API resta sulla macchina: il browser non lo vede mai.
- Ogni azione dell'admin (accessi compresi, anche falliti) finisce nel
  registro con ora, indirizzo ed esito; le password vengono oscurate. La
  Console rifiuta i comandi con una password (`userpassword`, `password`): per
  quelle c'è l'azione Password nella scheda dell'account.
- Le regolazioni accettano solo numeri finiti (niente `nan` o `inf`).
- Tipi controllati (REG-11): id solo interi, testi solo stringhe, interruttori
  solo `true`/`false`; numeri infiniti nella query (`?limite=inf`) danno 400,
  non più un errore interno.
- Conservazione dei dati personali: il registro degli eventi del gioco tiene
  180 giorni (accessi e uscite con l'indirizzo IP; potatura all'avvio e una
  volta al giorno), il registro delle azioni del pannello 365.

## Da sapere

- **Il watchdog.** Il gioco ha anche `cthulhumud-watchdog.timer`, che ogni 5
  minuti lo riaccende se è spento. Non lo fa se esiste l'interruttore motore
  o il file `dati/fermato-dal-pannello`, che il pannello scrive quando ferma
  il gioco (la `ExecCondition` dell'unità controlla tutti e due). Il file
  sparisce quando il pannello riavvia il gioco, e anche quando lo vede acceso
  senza essere stato lui (un riavvio di Balthasar, `systemctl`, `evennia
  start`): prima restava, e il watchdog smetteva in silenzio di rialzare il
  gioco. Finché c'è, la Panoramica lo dice.
- Riavviare il pannello non ferma il gioco: il gioco acceso dal pannello sta
  nella sua unità (`cthulhumud-gioco`), e per l'avvio diretto di riserva il
  servizio del pannello ha `KillMode=process`.

## Prove

```
cd regia
venv/bin/python -B -m unittest discover -s tests
```

I test (`tests/test_pannello.py`) girano contro `tests/api_finta.py`, un'API di
regia finta che risponde come da contratto, e coprono accesso giusto e
sbagliato, limite ai tentativi, rotte protette, passaggio delle letture e
delle azioni con il registro, token sbagliato, API spenta, telemetria e
medie, avvio con interruttore motore, reload con annuncio, arresto annullato,
code dei log con rotazione, flusso dal vivo, impostazioni e cambio password,
avvio e riavvio nell'unità systemd (con `systemd-run` e `systemctl` finti) e
il ripiego diretto, tipi dei campi, filtro degli eventi per tipo, una sola
costruzione del mondo alla volta.

Per provarlo dal vivo senza Evennia:

```
venv/bin/python tests/api_finta.py --porta 4899 --token-file /tmp/prova.token &
# config di prova con "api_porta": 4899, "token_file": "/tmp/prova.token", "http_port": 8196
venv/bin/python -m pannello --config /tmp/prova/config.json
```
