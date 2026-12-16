# Note della sottosessione `web`

Ramo: `claude/traduzione-web-4b0e1d` (da `inglese`, f1db953).

## Cosa c'è

| Parte | File |
|---|---|
| Lingua del sito, tag e filtri dei template, cambio lingua | `game/web/lingua_web.py` (nuovo) |
| Impostazioni del sito bilingue | `game/server/conf/settings.py` |
| Registrazione e voce d'aiuto bilingui | `game/web/website/views/bilingue.py` (nuovo), `game/web/website/urls.py` |
| Client web nella lingua del sito | `game/web/webclient/views.py` (nuovo), `game/web/webclient/urls.py`, `game/web/templates/webclient/webclient.html` (nuovo), `game/web/static/webclient/js/plugins/cthulhu_lingua.js` (nuovo) |
| Template del sito | tutti quelli in `game/web/templates/website/` (17 nuovi: le pagine di Evennia che non erano sovrascritte) |
| MSSP | `game/server/conf/mssp.py`: `"LANGUAGE": "Italian, English"` |
| Mudlet | `client/mudlet/cthulhumud_mapper.lua`, `CthulhuMudRedux.xml`, `prova_mapper.lua` |
| README | `README.en.md` (nuovo), sezione "Due lingue" e collegamento in `README.md` |

`game/server/conf/web_plugins.py` e `game/locale/` non sono serviti.

Controlli: `controlla_traduzioni.py` pulito (anche `--soglia 1`) su
`lingua_web.py`, `bilingue.py`, `webclient/views.py`, `settings.py`,
`mssp.py` e sugli `urls.py`; import con `strumenti/importa_moduli.py` ok.

## Come si sceglie la lingua nel sito

`LinguaMiddleware` (dopo `AuthenticationMiddleware`), per ogni richiesta:

1. `?lang=en` / `?lang=it` nell'indirizzo, e la scelta viene ricordata;
2. il cookie `cthulhumud_lingua` (un anno), scritto dal selettore;
3. per chi ha fatto l'accesso al sito, `account.db.lingua`;
4. l'italiano.

**Decisione:** `Accept-Language` del browser non conta. L'incarico chiede
l'italiano predefinito, e il sito resta italiano finché il visitatore non
sceglie. Se si volesse l'inglese automatico per i browser stranieri, basta
un passo in più in `scegli_lingua()`.

La lingua attiva Django con `translation.override` solo per la durata
della richiesta. Il sito gira in thread separati da quello del gioco e la
lingua di Django è per thread: la "lingua attiva" di `world.lingua` (global
del gioco) qui non si tocca mai.

Il selettore *Italiano | English* è nella barra in alto, fuori dal menu
che si chiude sui telefoni, quindi sempre visibile. È un collegamento a
`lingua/<codice>/?next=<pagina>`, vista `cambia_lingua`. Scrive il cookie
e torna alla stessa pagina, togliendo un eventuale `?lang=` rimasto.
Rifiuta i `next` verso altri siti.

**Decisione:** il selettore del sito non cambia la lingua di gioco
dell'account. Solo un account che **non ha mai scelto** adotta la lingua
scelta sul sito (`adotta_lingua_se_manca`), e solo se è una scelta
esplicita: selettore o `?lang=`, non l'italiano predefinito. Così chi non ha
mai scelto continua a ricevere in gioco il promemoria bilingue. Succede in
due momenti:

- quando si registra dal sito;
- quando apre il client web dopo aver fatto l'accesso al sito.

### Nei template

Libreria "builtin": nessun `{% load %}`.

- `{% T "italiano" "english" %}` per i testi brevi.
- `{% if en %}…{% else %}…{% endif %}` per i blocchi.
- `{{ lingua }}`, `{{ slogan }}`, `{{ url_codex }}`.
- Il filtro `traduci_evennia`, per i testi fissi in inglese di Evennia:
  titoli delle viste, messaggi dopo un'azione, etichette dei form. La
  tabella è `TESTI_EVENNIA`, fatta di `T(...)`. Evennia questi testi non
  li passa da gettext, quindi il catalogo `game/locale/it` non li
  copriva: **fino a oggi login, registrazione, gestione dei personaggi,
  voce d'aiuto, 404 ecc. uscivano in inglese anche nel sito italiano.**
- I filtri `nome_l` e `desc_l`, per nome e descrizione di un oggetto
  del gioco (`db.nome_en`, `db.desc_en`).
- Il filtro `categoria_aiuto`, per le categorie dei comandi (tabella
  `CATEGORIE_AIUTO`).
- Il filtro `conta`, vedi sotto.

I testi di Django e di Evennia che passano da gettext (campi dei form,
errori di validazione, date, `timesince`, amministrazione) seguono da
soli la lingua scelta.

### Le pagine

Tutte provate con il client di test di Django, su una copia del database,
in tutte e due le lingue: home, personaggi, creazione/gestione/scheda/eliminazione di un personaggio, canali, indice e voce d'aiuto,
accesso, registrazione (riuscita e con errori), password dimenticata,
404, `tbi`, client web.

La voce d'aiuto in inglese mostra:

- `help_en` per i comandi (provato con `language`);
- `text_en` per le voci su file, tramite `world.help_entries.testo_inglese()`
  del ramo `sistema`: se la funzione non c'è, resta l'italiano;
- l'attributo `entrytext_en` per le voci del database scritte con
  SETHELP. È una **convenzione proposta**: oggi nessuno lo scrive.

## Il Codex

La pagina d'aiuto del sito porta a `codex_cthulhumud_en.pdf` chi legge in
inglese, **se il file c'è** in `game/web/static/website/codex/`. Lo copia lì
`codex/en/build.sh` dell'incarico `codex-a`. Finché manca, chi legge in
inglese riceve il PDF italiano con l'avviso che l'edizione inglese è in
preparazione. La scelta avviene da sola: nessun passo in più dopo l'unione
dei rami. In esercizio, dopo il `git pull`, il PDF nuovo deve arrivare
negli statici: `evennia collectstatic`, o il riavvio che lo fa.

## Il client web

- **Sito in inglese, visitatore senza accesso al sito.** Il plugin
  `cthulhu_lingua.js` riconosce la schermata d'ingresso bilingue (contiene
  "LINGUA ITALIANO" e "LANGUAGE ENGLISH"), la trattiene e manda
  `language english`. Il gioco risponde con la schermata inglese. Se entro
  4 secondi non arriva nulla, mostra quella trattenuta. Lo rifà a ogni
  riconnessione.
- **Visitatore con accesso al sito.** Il client entra in gioco da solo
  (login condiviso di Evennia) e non manda niente: vale la preferenza
  dell'account. Se l'account non ne ha e il sito è in inglese per
  scelta, la vista del client gliela dà prima del login.
- **Sito in italiano.** I testi dell'interfaccia del client (opzioni,
  titoli e suggerimenti dei riquadri, pulsanti, "The connection was
  closed or lost.", la conferma di riconnessione) Evennia li scrive in
  inglese nei suoi plugin. Il plugin li traduce quando compaiono
  (MutationObserver, tabella `INTERFACCIA`) e non tocca il testo di gioco
  nei riquadri dei messaggi. Provato in un browser vero su una pagina di
  prova. Il messaggio senza JavaScript (`#noscript`) è in italiano
  tramite un `<noscript>` nel blocco `connecting`.
- In inglese l'interfaccia di Evennia è già inglese.

**Da decidere (referente).** Con `typeclasses/accounts.py` com'è oggi
(`_allinea_lingua`), la scelta fatta alla schermata d'ingresso vince
**sempre** sulla preferenza dell'account. Quindi chi apre il client dal sito
in inglese e fa `connect` con un account impostato in italiano passa
all'inglese. È coerente con "ha scelto l'inglese sul sito", ma non con la
lettera di "dopo il login vale la preferenza dell'account". Se si vuole la
seconda, serve una scelta "debole" della sessione, che valga solo per gli
account senza preferenza: per esempio un `session.ndb.lingua_suggerita`
letto da `_allinea_lingua`. Il client potrebbe impostarla con un comando
o un inputfunc apposito. Sono tutti file di altri incarichi (`sistema`,
referente).

## MSSP

`"LANGUAGE": "Italian, English"`. Le chiavi MSSP sono marcate
`# non tradurre` dove il controllo le segnalava.

## settings.py

- `LinguaMiddleware`, `LANGUAGE_COOKIE_NAME = "cthulhumud_lingua"`, il
  context processor e la libreria builtin. Per non toccare le liste di
  `evennia.settings_default`, si lavora su una copia di `TEMPLATES`.
- **Fuori dal sito, da confermare (referente):** le descrizioni delle
  opzioni di STYLE (`OPTIONS_ACCOUNT_DEFAULT`) erano solo italiane e
  sono testo per il giocatore. Ora sono `T(italiano, originale inglese di
  Evennia)`, con `T` importato da `world.lingua` e un ripiego se l'import
  fallisce. Ho provato `account.options` più EvTable con `con_lingua`: esce
  la lingua giusta. Se si preferisce non avere `world.lingua` nelle
  impostazioni, basta togliere il blocco: torna l'italiano.
- `SERVERNAME`, `GAME_SLOGAN` e l'email dello staff sono marcati
  `# non tradurre`. Lo slogan inglese è `SLOGAN` in `lingua_web.py`.

## Mudlet

- Messaggi, diagnostica ed etichette delle barre nella lingua del
  giocatore (`cthulhu.T`). Il pacchetto non può chiederla al server, quindi
  la ricava:
  - dai comandi digitati (`language english`, `lingua italiano`,
    `english`…);
  - in mancanza, dall'alias usato (`map` → inglese, `mappa` → italiano).

  La ricorda in `cthulhumud_lingua.lua`, nella cartella del profilo.
  Finché non la sa, parla tutte e due le lingue.
- Alias inglesi `map`, `mapdiag`, `bars on|off`, accanto a quelli
  italiani. Nessun comando del gioco si chiama così.
- Mappa in tutte e due le lingue:
  - le stanze si riconoscono da `num`, e il nome segue la lingua;
  - le direzioni inglesi digitate (north, u, d…) piazzano le stanze nuove;
  - un'area già disegnata con il nome dell'altra lingua viene **rinominata**
    (`setAreaName`), non sdoppiata;
  - un'uscita speciale rinominata sostituisce la vecchia verso la stessa
    stanza (`getSpecialExitsSwap`, `removeSpecialExit`).
- **Da tenere allineato:** `cthulhu.mapper.aree_gemelle` ripete i nomi
  di `AREE` in `game/world/gmcp.py`, come li ha scritti il ramo `sistema`
  (Arkham - Streets, Non-human Realms, Starting Places, Elsewhere…). Se
  cambiano lì, vanno cambiati qui. Altrimenti, cambiando lingua, nasce una
  seconda copia dell'area. Proposta per `sistema`: un campo stabile in
  `Room.Info` (per esempio `zone`, il tag della zona) renderebbe inutile
  la tabella.
- **Non provato qui:** su questa macchina non c'è un interprete Lua
  (`texlua` compreso). Il codice l'ho riletto e ne ho controllato a
  macchina l'equilibrio di blocchi e parentesi. Il banco di prova ha una
  seconda passata in inglese: va lanciato dove c'è Lua.
  ```bash
  cd client/mudlet && texlua prova_mapper.lua cthulhumud_mapper.lua stanze_prova.lua
  ```
  Poi va provato in Mudlet dal vivo.

## Correzioni trovate per strada (anche sul lato italiano)

- Riquadro "Account" della home: per i conteggi a zero Evennia passa
  "none" (non solo "no one"), e il sito italiano scriveva "none sono stati
  creati". Ora c'è il filtro `conta`.
- Elenco dei canali, "I più seguiti": mostrava `Channel 'gossip' (…)`, in
  inglese, perché stampava l'oggetto. Ora mostra il nome.
- Pulsanti "Amministrazione" di canali e aiuto: puntavano a `/admin/…`,
  fuori da `/cthulhumud/` dietro il proxy. Ora usano `{% url 'admin:index' %}`.
- Uscita dal sito, 404 e 500: rimandavano a `/`, cioè fuori dal gioco.
  Ora usano `{% url 'index' %}`.
- Gestione e scheda del personaggio: tolta l'immagine segnaposto di
  Evennia (`http://placehold.jp`), contenuto misto che il browser blocca
  in una pagina HTTPS.
- Pagina di eliminazione: Evennia la intitolava "Character Detail". Ora
  è "Elimina: <nome>" / "Delete: <nome>".
- Nuova password da email: il pulsante diceva "Login". Ora è
  "Salva" / "Save".

## Dubbi e cose per altri incarichi

- **Creazione del personaggio dal sito** (menu utente → Crea Personaggio):
  crea un personaggio con il solo nome e la descrizione, saltando la
  creazione guidata (razza, professione) del gioco. Il difetto c'era già:
  andrebbe tolta la voce o rimandata al gioco. Da decidere con il
  referente.
- **Canali** (`comunicazione`): il sito mostra la descrizione con
  `desc_l`, quindi legge `db.desc_en` se c'è. Oggi le descrizioni dei
  canali sono solo italiane.
- **Categorie dell'aiuto** (`sistema`): il sito le traduce con
  `CATEGORIE_AIUTO` in `lingua_web.py`: Generale → General,
  Comunicazioni → Communication, Costruzione → Building,
  Amministrazione → Admin, Sistema → System. Da allineare con i nomi che
  il comando HELP userà in gioco.
- Le immagini del README (`docs/immagini/`) mostrano il gioco in
  italiano. Il README inglese lo dice. Schermate inglesi si potranno
  aggiungere dopo le prove dal vivo.

## Termini nuovi (proposte per il glossario)

| Italiano | Inglese |
|---|---|
| Accedi / Esci (sito) | Log In / Log Out |
| Registrati | Register |
| Gioca Online / Gioca dal browser | Play Online / Play in your browser |
| Amministrazione (pulsanti del sito) | Admin |
| Iscritti (canale) | Subscribers |
| Gestisci Personaggi / Crea Personaggio | Manage Characters / Create Character |
| uscite cardinali / uscite con nome proprio | compass exits / named exits |
| barre di stato: Vita, Movimento, Sanità | HP, Moves, Sanity |
| mappa, diagnostica | map, diagnostics |

## Cosa va provato dal vivo (dopo l'unione)

1. **Sito via Apache.** Il selettore, che ricorda la scelta fra le pagine e
   dopo la chiusura del browser. `?lang=en` da un collegamento esterno.
   Accesso, uscita (ritorno sotto `/cthulhumud/`), registrazione in
   inglese → al primo login in gioco si è in inglese.
2. **Client web dal sito in inglese, senza accesso.** La schermata
   d'ingresso arriva già in inglese, senza lampeggiare quella bilingue.
   `connect` porta in gioco in inglese.
3. **Client web dopo l'accesso al sito.** Si entra in gioco da soli nella
   lingua dell'account. Con un account mai impostato e il sito in inglese,
   in inglese.
4. **Client web dal sito in italiano.** Le opzioni (⚙), i titoli dei
   riquadri e l'avviso di connessione caduta sono in italiano.
5. **Pagina d'aiuto.** In inglese, il Codex inglese una volta che
   `codex/en/build.sh` ha messo il PDF negli statici (`collectstatic`).
6. **Mudlet.**
   - Installare il pacchetto; `map`/`mappa`.
   - Camminare in italiano, poi `language english` e ripassare dalle
     stesse stanze: niente aree o uscite doppie.
   - `mapdiag`, `bars on`.
7. **STYLE in gioco, nelle due lingue.** Le descrizioni delle opzioni.
8. **Elenchi dei MUD.** Il valore MSSP `LANGUAGE` lo leggeranno al
   prossimo passaggio.
