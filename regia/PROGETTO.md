# Regia di CthulhuMUD: il progetto

Il pannello di amministrazione di CthulhuMUD, sullo stesso schema dei pannelli
degli altri giochi di Balthasar (Zomboid, Minecraft, Ultima): un servizio a
parte con il suo login, pubblicato da Apache sotto `/cthulhumud-admin/`,
riservato all'admin. Solo in italiano (è dell'admin, come la console della
landing).

Questo documento è il **contratto** fra le tre parti. Chi lavora a una parte
tocca solo i suoi file; se il contratto deve cambiare, lo dice al referente.

## Le tre parti

```
 browser ──https──> Apache /cthulhumud-admin/ ──> pannello (aiohttp, 127.0.0.1:8106)
                                                    │   login, sessioni, archivio telemetria,
                                                    │   avvio/arresto del gioco, log, mappa
                                                    └──http + token──> API di regia dentro Evennia
                                                                        (Twisted, 127.0.0.1:4010)
                                                                        dati vivi, azioni, eventi,
                                                                        regolazioni
```

| Parte | Dove | Chi |
|---|---|---|
| A. API di regia, eventi, regolazioni | `game/world/regia/` (pacchetto nuovo), `game/server/conf/server_services_plugins.py`, piccoli agganci nei moduli di gioco | sottoagente A |
| B. Pannello: server, pagine, telemetria, deploy | `regia/pannello/` (tranne `mappa.py`), `regia/static/` (tranne `js/mappa.js`, `css/mappa.css`), `regia/deploy/`, `regia/tests/` (tranne `test_mappa.py`), `regia/LEGGIMI.md` | sottoagente B |
| C. Mappa | `regia/pannello/mappa.py`, `regia/static/js/mappa.js`, `regia/static/css/mappa.css`, `regia/tests/test_mappa.py` | sottoagente C |

## A. L'API di regia (dentro Evennia)

Un servizio Twisted Web avviato da `start_plugin_services` nel processo
**Server** di Evennia (quello con il mondo vivo, la cache degli oggetti e le
sessioni). Ascolta **solo** su `127.0.0.1`, porta `settings.REGIA_PORTA`
(predefinita 4010; sul server di prova di Melchior 4810).

**Autenticazione.** Ogni richiesta porta l'intestazione `X-Regia-Token`. Il
token sta in `game/server/regia.token` (32 byte esadecimali, permessi 600,
creato al primo avvio se manca, mai in git: aggiungere a `.gitignore`).
Senza token giusto: 403. Confronto a tempo costante.

**Formato.** JSON UTF-8. Errori: `{"errore": "testo"}` con codice 4xx/5xx.
Tutti gli orari sono epoch in secondi. Ogni lettura del database e ogni
azione gira nel thread del reattore (niente `deferToThread` sugli oggetti di
Evennia).

### Letture

| Metodo e percorso | Risposta |
|---|---|
| `GET /stato` | `{"avviato": ts, "ora": ts, "versione_evennia", "commit": "abc1234" o null, "wizlock": bool, "newlock": bool, "sessioni": n, "account": n, "personaggi": n, "stanze": n, "uscite": n, "npc": n, "mostri_vivi": n, "oggetti": n, "lingue": {"it": n, "en": n} (account per lingua), "connessi_lingue": {"it": n, "en": n}, "script": [{"chiave", "tipo" (la classe), "intervallo", "prossimo_s" (time_until_next_repeat, null se fermo), "attivo": bool, "ripetizioni"}], "ora_di_gioco": "08:00", "luna": "piena"/... se disponibile}` |
| `GET /sessioni` | `[{"sessid", "account", "account_id", "personaggio", "personaggio_id", "stanza_id", "stanza", "area", "protocollo" ("telnet"/"websocket"/...), "client" (nome del client se noto), "indirizzo", "lingua", "connesso_da" ts, "inattivo_s", "autenticato": bool}]` (anche le sessioni ancora alla schermata d'ingresso) |
| `GET /account` | `[{"id", "nome", "email" (o null), "creato" ts, "ultimo_accesso" ts o null, "lingua", "permessi": [...], "superuser": bool, "bannato": bool, "connesso": bool, "personaggi": [{"id", "nome"}]}]` |
| `GET /account/<id>` | come sopra più `"indirizzi_recenti": [...]` se disponibili |
| `GET /personaggi` | `[{"id", "nome", "account", "account_id", "connesso": bool, "stanza_id", "stanza", "livello", "razza", "professione", "hp", "hp_max", "mana", "mana_max", "mv", "mv_max", "sanita", "sanita_max", "xp", "oro", "banca", "remort", "allineamento", "congelato": bool, "in_combattimento": bool, "lingua"}]` (nomi di razza e professione in italiano) |
| `GET /personaggio/<id>` | la voce sopra più `"attributi"`, `"abilita": [{"id","nome","valore"}]`, `"incantesimi"`, `"inventario": [{"id","nome"}]`, `"equipaggiamento": {slot: nome}`, `"effetti"`, `"seguaci"`, `"clan"`, `"divinita"`, `"creato"` |
| `GET /mondo` | dati statici del mondo per la mappa, **esattamente** nel formato di `regia/tests/dati/mondo.json` (vedi sotto). Si può tenere in cache e ricalcolare quando cambia il numero di stanze/uscite |
| `GET /posizioni` | dati vivi per la mappa, ogni pochi secondi: `{"ora": ts, "giocatori": [{"personaggio_id", "nome", "account", "stanza_id", "lingua", "livello", "hp", "hp_max", "in_combattimento": bool, "inattivo_s"}], "mostri": [{"id", "nome", "stanza_id", "livello", "hp", "hp_max", "aggressivo": bool, "specie"}], "npc": [{"id", "nome", "stanza_id", "ruolo"}]}`. Letta dalle tabelle con poche query, senza caricare i PNG (REG-7) |
| `GET /stanza/<id>` | `{"id", "nome", "nome_en", "area", "desc", "desc_en", "uscite": [...come in mondo...], "contenuto": [{"id", "nome", "tipo": "giocatore"/"npc"/"mostro"/"oggetto"}], "buio": bool}` |
| `GET /eventi?dopo=<ts>&limite=<n>&tipo=<tipo>` | `[{"ts", "tipo", "testo", "dati": {...}}]` dal registro degli eventi, più recenti per ultimi; con `tipo`, solo quel tipo (il pannello lo inoltra da `/api/eventi`, REG-13) |
| `GET /statistiche` | aggregati: `{"account": {"totale", "per_lingua", "nuovi_7g", "nuovi_30g", "attivi_7g"}, "personaggi": {"totale", "per_razza", "per_professione", "per_livello" (fasce), "remort"}, "economia": {"oro_in_tasca", "oro_in_banca", "piu_ricchi": [...]}, "classifiche": {"livello": [...], "xp": [...], "uccisioni": [...], "morti": [...]}, "eventi": {"morti_7g", "livelli_7g", "accessi_7g", "uccisioni_mostri_7g", "pk_7g"}, "mostri": {"vivi", "per_specie": {...}}, "mondo": {"stanze_per_area": {...}}}` |
| `GET /regolazioni` | `[{"chiave", "modulo", "gruppo", "nome", "descrizione", "tipo" ("int"/"float"/"bool"/"percento"), "min", "max", "predefinito", "valore"}]` |
| `GET /canali` | `[{"nome", "alias", "descrizione", "iscritti": n, "silenziati": [...], "banditi": [...], "zittiti_da_se": [...]}]` (`silenziati`: dall'amministrazione; `zittiti_da_se`: chi ha spento il canale per conto suo) |
| `GET /canale/<nome>/storia?righe=<n>` | `[{"ts", "testo"}]` dal log del canale |
| `GET /ban` | `{"account": [...], "indirizzi": [...]}` |

### Azioni

`POST /azione` con `{"tipo": ..., ...}`. Risposta `{"ok": true, "testo": "esito leggibile", ...}` o errore. Ogni azione finisce nel registro degli eventi (tipo `admin`).

**Tipi dei campi** (audit del 15 dicembre 2026, REG-11). Gli id (`personaggio_id`, `account_id`, `stanza_id`, `sessid`) sono interi JSON o testi di sole cifre ASCII: `true`, `1.9`, `"١"` o `Infinity` non valgono 1 ma non trovano nulla (404, o 400 per `sessid`). I campi di testo (`testo`, `it`, `en`, `motivo`, `indirizzo`, `livello`, `nuova`, `lingua`, `chiave`, `canale`) devono essere stringhe JSON: un numero, una lista o un oggetto danno 400. `wizlock.attivo` e `password.disconnetti` sono booleani JSON (`"false"` non vale falso: 400). `tipo` non stringa o JSON illeggibile (anche annidato migliaia di volte): 400.

| `tipo` | Campi | Effetto |
|---|---|---|
| `annuncio` | `it`, `en` (facoltativo: senza, il testo italiano a tutti) | messaggio di sistema a tutti i connessi, ciascuno nella sua lingua (`T(it, en)`) |
| `messaggio` | `personaggio_id`, `it`, `en` | messaggio privato dall'amministrazione |
| `espelli` | `account_id` o `sessid`, `motivo` | disconnette (come BOOT) |
| `congela` / `scongela` | `personaggio_id` | FREEZE |
| `banna` / `sbanna` | `account_id` oppure `indirizzo`, `motivo` | ban come il comando BAN, con le stesse regole (`game/world/ban.py`): IPv4 anche con `*`, reti CIDR, IPv6; il superutente e gli indirizzi locali non si bandiscono; `banna` chiude subito le sessioni connesse che ci ricadono e risponde anche `sessioni_chiuse` |
| `teletrasporta` | `personaggio_id`, `stanza_id` | sposta e mostra la stanza |
| `ristora` | `personaggio_id` | HP, mana, movimento e sanità al massimo, fuori dal combattimento |
| `wizlock` | `attivo: bool` | come il comando WIZLOCK |
| `permesso` | `account_id`, `livello` ("Player"/"Helper"/"Builder"/"Admin"/"Developer") | imposta il permesso; rifiutato (403) sul superutente; il pannello chiede una seconda conferma per Developer (audit del 15 dicembre 2026, REG-12) |
| `password` | `account_id`, `nuova`, `disconnetti` (facoltativo, predefinito vero) | cambia la password dell'account e chiude le sue sessioni aperte, avvisandole; risponde anche `sessioni_chiuse` (REG-12) |
| `lingua` | `account_id`, `lingua` ("it"/"en") | `world.lingua.imposta_lingua_account` |
| `riarma_script` | `chiave` | riavvia uno script globale fermo |
| `regolazione` | `chiave`, `valore` | cambia una regolazione (vedi sotto), subito attiva |
| `ripristina_regolazione` | `chiave` | torna al predefinito |
| `costruisci_mondo` | — | lancia `COSTRUISCIMONDO` e restituisce il riepilogo. Il gioco resta fermo finché non ha finito (decine di secondi): se una costruzione è già in corso (dal pannello o dal comando nel gioco) risponde 409, e il pannello rifiuta un secondo clic con un 409 suo (REG-7) |
| `comando` | `testo` | esegue un comando di gioco come l'account superuser #1, restituisce `{"uscita": "..."}` (l'output catturato, senza codici ANSI). **Rifiutati** (confrontando anche il comando risolto, con alias e prefissi): `py`, `!`, `batchcode`, `batchcommand(s)`, `shutdown`, `reset`, `reload`, `force` (che farebbe eseguire uno qualunque di questi, anche attraverso un nick), `service`, `spawn`/`olc` con la chiave `exec`, i comandi che cambiano personaggio (`ic`, `ooc`, `puppet`, `quit`, `charcreate`, `chardelete`), quelli che chiedono conferme e quelli che aprono un editor o un menu. Il filtro protegge da errori e da comandi che bloccherebbero o fermerebbero il gioco scavalcando l'annuncio del pannello; **non e' un confine di sicurezza**: chi entra nel pannello ha comunque i poteri pieni (azioni `permesso` e `password`). Per spegnere, ricaricare o riavviare si usano i pulsanti del pannello (audit del 15 dicembre 2026, REG-1) |
| `canale_silenzia` / `canale_riabilita` | `canale`, `account_id` | silenzia/riabilita sul canale |
| `canale_annuncio` | `canale`, `testo` | messaggio sul canale come "Regia" |

### Il registro degli eventi

`game/world/regia/eventi.py`: `registra(tipo, testo, **dati)` scrive in un
sqlite a parte, `game/server/regia_eventi.sqlite` (fuori da git), tabella
`eventi(ts, tipo, testo, dati_json)`. Tipi: `accesso`, `uscita`,
`nuovo_account`, `nuovo_personaggio`, `morte` (personaggio, uccisore,
stanza), `uccisione` (un personaggio uccide un mostro: specie, livello),
`caso` (una tappa del caso Harlow, da 1 a 6, o di un'indagine di
`world/indagini/`: personaggio, che cosa è successo, finale),
`pk`, `livello` (nuovo livello), `remort`, `admin` (azioni del pannello e dei
comandi di staff), `errore` (tracce dello script/heartbeat), `server`
(avvio, reload), `accesso_fallito` (password sbagliate al login).

Gli eventi `admin` dei comandi di staff dati nel gioco (dal 16 dicembre 2026,
REG-13) hanno il testo `Staff <account>: ...` e nei dati `origine: "gioco"`,
`staff`, `comando`: BOOT, BAN, UNBAN, USERPASSWORD (senza la password), PERM
(dato e tolto), FORCE, SLAY, FREEZE, RESTORE, ADVANCE, REMORT, SWITCH,
WIZLOCK, NEWLOCK, PERMAPK, COSTRUISCIMONDO. Un comando dato dalla Console del
pannello lascia quindi due eventi: quello dell'azione `comando` e quello del
comando di staff.

Conservazione: gli eventi più vecchi di 180 giorni si tolgono all'avvio e
poi una volta al giorno (alla prima scrittura dopo 24 ore). Accessi e uscite
contengono l'indirizzo IP; le tracce degli errori possono contenere il testo
dei comandi. Il registro della regia nel pannello (`archivio.sqlite`) tiene
le azioni dell'admin per 365 giorni. Accessi, uscite e nuovi account dai segnali di Evennia
(`evennia.server.signals`); il resto con chiamate di una riga nei punti
giusti dei moduli di gioco, protette da `try/except` (il registro non deve
mai rompere il gioco).

### Le regolazioni

`game/world/regia/regolazioni.py`: un registro di costanti di gioco
modificabili dal pannello, salvate in `ServerConfig` (chiave
`regia_regolazioni`, un dizionario) e applicate **sovrascrivendo la costante
nel suo modulo** all'avvio del server e a ogni cambio. Funziona solo se il
codice legge la costante dal modulo al momento dell'uso: chi la importa per
valore (`from world.x import COSTANTE`) va corretto. Ogni voce: modulo,
nome della costante, gruppo, nome leggibile, descrizione, tipo, minimo,
massimo; il predefinito è il valore del codice. Prima tornata, almeno:
esperienza (`XP_BASE_PER_LIVELLO`, `XP_PERSA_PER_MORTE`,
`SOGLIA_LIVELLO_PERDITA_MORTE`, `TRAINS_PER_LIVELLO`), mostri
(`PROBABILITA_MOVIMENTO`, `PROBABILITA_FRASE_AMBIENTE`,
`MARGINE_AGGRESSIONE`, `BONUS_DANNO_LUNA_PIENA`), PK (`LIVELLO_NEWBIE_MIN`,
`LIVELLO_NEWBIE_MAX`, durate delle missioni), magia (`TEMPO_LANCIO_SECONDI`,
`PROBABILITA_INTERRUZIONE_COMBATTIMENTO`), sanità (`SOGLIA_ERRATICO`,
`SOGLIA_GRAVE`), economia (`TASSO_INTERESSE`, costi di forgiatura e
riparazione), equipaggiamento (`LIVELLO_MASSIMO_RELATIVO`), remort, chat
prima del login (limiti), durata del cadavere, più un **moltiplicatore
globale dell'esperienza** (1.0 predefinito) applicato dove si assegna l'XP.

### Formato di `/mondo`

È quello di `regia/tests/dati/mondo.json`, estratto dal mondo vero:

```json
{"generato": 1797290000,
 "aree": [{"id": "arkham_street", "nome": "Arkham - Vie", "nome_en": "Arkham - Streets"}, ...],
 "stanze": [{"id": 45, "nome": "Via ...", "nome_en": "... Street", "area": "arkham_street" o null,
             "desc": "primi 400 caratteri", "desc_en": "..." o null,
             "uscite": [{"id": 120, "nome": "nord", "nome_en": "north", "alias": ["n", "north"],
                         "verso": 46, "chiusa": false}],
             "npc": 1, "oggetti": 0}]}
```

## B. Il pannello

Python 3 con **aiohttp** e **psutil** (dal 16 dicembre 2026 in un venv suo,
`regia/venv`, dal lock `regia/requirements.txt`: aiohttp 3.14.5, psutil 7.2.2,
Python 3.13 di Debian; prima i pacchetti Debian, aiohttp 3.11), nessun'altra dipendenza. Servizio
**utente** `cthulhumud-regia` su `127.0.0.1:8106`, che gira da
`~/Claude/balthasar-cthulhumud/regia`. Apache lo pubblica sotto
`/cthulhumud-admin/` (file `regia/deploy/cthulhumud-regia.conf`, installato con
`sudo`). Configurazione e dati in `regia/dati/` (fuori da git):
`config.json` (porta, utente admin e hash della password, percorso del gioco e
del venv, porta e file del token dell'API), `archivio.sqlite` (telemetria),
`sessioni.json`.

- **Accesso**: utente `admin`, password impostata con
  `python3 -m pannello --imposta-password` (hash scrypt o pbkdf2 della
  libreria standard, mai la password in chiaro su disco o in git). Cookie di
  sessione HttpOnly, SameSite=Strict, Secure dietro https
  (`X-Forwarded-Proto`), 12 ore. Limite ai tentativi falliti per indirizzo
  (`X-Forwarded-For` da Apache). Tutte le API del pannello richiedono la
  sessione, tranne `/api/sonda`.
- **Sonda**: `GET /api/sonda` 200 se il gioco risponde, 503 altrimenti (per la
  card della landing).
- **Pagine**: Panoramica, Giocatori (connessi, account, personaggi con
  scheda), Mappa (parte C), Statistiche, Telemetria, Console (log dal vivo di
  server e portal, comandi di gioco), Moderazione (canali, ban, annunci,
  messaggi), Regolazioni, Mondo (script, COSTRUISCIMONDO, stanze), Eventi,
  Impostazioni (password del pannello, campionamento).
- **Avvio e arresto del gioco**: `evennia start|stop|reload|reboot` nella
  cartella del gioco con il venv nel PATH, con annuncio ai giocatori prima di
  stop/reload/riavvio (via `annuncio` dell'API) e un attesa configurabile.
  Dal 16 dicembre 2026 (REG-14) avvio e riavvio passano da un'unità systemd
  utente transitoria, `cthulhumud-gioco.service` (`systemd-run --user
  --collect`, `Type=forking`, `GuessMainPID=no`), con le restrizioni di
  `deploy/systemd/cthulhumud.service`: il gioco non nasce più come figlio del
  pannello e non ne eredita cgroup, namespace e restrizioni. Il riavvio è
  `evennia stop` più l'avvio nell'unità; reload e arresto restano comandi
  diretti (il gioco resta nella sua unità). Se il gestore utente non risponde
  o l'unità non parte, avvio diretto come prima (l'esito lo dice).
  Configurazione: `avvio_gioco` (`auto`, `systemd`, `diretto`),
  `unita_gioco`, `unita_gioco_proprieta`.
  Tiene conto dell'interruttore `motore` di Balthasar
  (`/var/lib/balthasar/interruttori/motore/cthulhumud`): se c'è, lo mostra e
  non avvia.
- **Telemetria**: ogni 30 s campiona connessi (per lingua), CPU e RAM dei
  processi `server` e `portal` di Evennia, oggetti, mostri vivi, carico di
  Balthasar; tiene 2 ore a piena risoluzione, poi medie per 24 ore, 7 e 30
  giorni (come Zomboid).
- **Dal vivo**: Server-Sent Events per stato, connessi, eventi e log.
- **Registro**: ogni azione dell'admin con ora, indirizzo ed esito.
- Interfaccia scura, curata, coerente con il tema di CthulhuMUD (anni Venti,
  Lovecraft), leggibile anche da telefono.

Montaggio della mappa: `index.html` ha `<section id="pagina-mappa">` con
`<div id="mappa"></div>`, carica `css/mappa.css` e `js/mappa.js`, e alla prima
apertura della pagina chiama `Mappa.monta(document.getElementById("mappa"),
{base: "<prefisso>"})`. Il server registra le rotte della parte C chiamando
`mappa.registra_rotte(app, chiama_api)` (vedi sotto).

## C. La mappa

- `regia/pannello/mappa.py`:
  - `calcola_layout(mondo: dict) -> dict`: dalle stanze e dalle uscite di
    `/mondo` calcola una disposizione a griglia **per area**: le uscite
    direzione (nord/sud/est/ovest/su/giu/nordest/...; nomi italiani, con gli
    inglesi in `nome_en`) danno la posizione relativa; le stanze raggiunte da
    uscite con nome (edifici, "atrio", "armeria"...) si dispongono vicino alla
    stanza da cui si entra, senza sovrapporsi; i piani (su/giu) diventano
    livelli. Risultato: `{"aree": [{"id", "nome", "stanze": [{"id", "x", "y",
    "z", "nome", "nome_en", "tipo": "via"/"edificio"/"stanza"}],
    "collegamenti": [{"da", "a", "tipo": "direzione"/"nome"/"verticale",
    "chiuso": bool}], "uscite_esterne": [{"da", "a", "area_a"}]}]}`. Deve
    essere deterministica, senza sovrapposizioni, e veloce (meno di un
    secondo su 240 stanze).
  - `registra_rotte(app, chiama_api)`: `GET /api/mappa` (layout, in cache
    finché `/mondo` non cambia) e `GET /api/posizioni` (passa `/posizioni`).
    `chiama_api(metodo, percorso, corpo=None)` è la funzione asincrona del
    pannello che parla con l'API di regia.
- `regia/static/js/mappa.js`: `window.Mappa.monta(elemento, opzioni)`.
  Disegno SVG curato (stile da carta antica/mappa d'archivio della Miskatonic,
  leggibile su fondo scuro): una scheda per area più una vista d'insieme delle
  aree collegate; zoom e trascinamento (rotella, dita); stanze come riquadri
  con il nome (italiano, con l'inglese nel dettaglio), colori per tipo;
  collegamenti; **giocatori dal vivo** (ogni 5 s da `/api/posizioni`) come
  segnalini con nome e salute, mostri e NPC attivabili/disattivabili; ricerca
  di una stanza o di un giocatore; clic su una stanza: pannello laterale con
  `/api/stanza/<id>` (il pannello B passa quella rotta all'API) con
  descrizione, uscite, contenuto, e i pulsanti "teletrasporta qui un
  giocatore" e "vai al giocatore". Le azioni chiamano `POST
  <base>/api/azione` (rotta del pannello B, stesso corpo dell'API di regia).
- `regia/tests/test_mappa.py`: con `regia/tests/dati/mondo.json`, nessuna
  sovrapposizione, tutte le 240 stanze disposte, determinismo, tempi.

## Prove

- Parte A: sul server di prova di Melchior (porte 48xx, API 4810), avviato
  con lo script del referente; prove dell'API con `curl` e test in
  `game/world/regia/tests.py` se servono.
- Parti B e C: test con un'API finta (`regia/tests/`), senza Evennia.
  Ambiente: un venv installato da `regia/requirements.txt` (aiohttp 3.14.5,
  psutil 7.2.2); prima del 16 dicembre 2026 `aiohttp==3.11.16`, che non va
  piu' usata (AGG-3).
- Il referente unisce e prova tutto insieme sul server di prova, poi su
  Balthasar.
