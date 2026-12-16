# Note della sottosessione `sistema`

Ramo: `claude/traduzione-sistema-eec2e6` (cavato da `inglese`, f1db953).

Tutti i 31 file della sezione `sistema` di `traduzione/incarichi.md` sono
tradotti. Controllo (`controlla_traduzioni.py --soglia 1`): zero ERRORE, DA
TRADURRE e AIUTO in tutti i file; un solo DUBBIO voluto (`posizione.py`, la
cornice `"{chi} {verbo}."` uguale nelle due lingue). `importa_moduli.py`
passa su tutti i 31 moduli. L'italiano e' stato confrontato con HEAD
frammento per frammento: nessuna stringa italiana per il giocatore e'
cambiata (sono cambiate solo docstring per chi sviluppa).

## Per il referente: decisioni comuni e problemi fuori dal mio incarico

1. **Motore (`world/lingua.py`), difetto.** `Testo.format_map(mappa)` chiama
   `self.format(**mappa)`: una mappa con la chiave `"self"` (quella di
   `at_say`) da' `TypeError: format() got multiple values for argument
   'self'`. In `typeclasses/living.py` l'ho aggirato (`_riempi_cornice`).
   Correzione proposta:

       def format_map(self, mappa):
           sorgente = self
           return Testo._da(lambda l: sorgente.per(l).format_map(rendi(mappa, l)))

2. **`world/colori.py`, corretto qui** (su richiesta di `magia` e trovato
   anche nel combattimento): `colora()` era una f-string e appiattiva un
   Testo nella lingua attiva (l'italiano nei tick). Ora somma
   `colore + testo + RESET` e resta bilingue. Vale per circa 300 usi.
3. **SAY/WHISPER**: le cornici di Evennia passavano da gettext nella lingua
   di chi parla. Ora `LivingMixin.at_say` (living.py) le ha bilingui, con
   l'italiano copiato dal nostro `game/locale/it/LC_MESSAGES/django.po`.
   Se l'incarico `web` ritocca quei msgstr, vanno ritoccate anche le
   costanti `CORNICE_*`.
4. **Script degli effetti** (`typeclasses/scripts.py`): `messaggio_scadenza`,
   `messaggio_tick`, `messaggio_fine` si leggono con `attributo_T`. Chi crea
   gli script (`magia`: effetti, sottorazze, magic) li salva con
   `imposta_bilingue`.
5. **Ricerca degli incantesimi**: `commands/cthulhu.py` usa
   `world.spells.trova_incantesimo` (di `magia`) se c'e'; finche' i rami non
   sono uniti, la ricerca locale.
6. **Nomi dei dati scritti dal giocatore** (skill, professioni, incantesimi):
   `cthulhu.py` accetta l'italiano e l'inglese quando i campi `nome`,
   `nome_m`, `nome_f`, `nome_originale` sono `T` (dipende da `personaggio`
   e `magia`).
7. **`alloggia`** (`commands/cthulhu_inn.py`, incarico `economia`): chiave
   italiana, nessun nome inglese. Serve un alias inglese (per esempio
   `lodge`).
8. **EXPERIENCE** mostra le chiavi dei tipi di orrore
   (`db.resistenze_paura`) cosi' come sono: la loro traduzione spetta a
   `personaggio` (`sanita.py`).
9. Le categorie delle skill (`world/skills.py`, chiavi italiane) si
   traducono solo nella visualizzazione con `_CATEGORIE_EN` in
   `cthulhu.py`. Se `personaggio` le traduce in `skills.py`, conviene
   prendere quelle e togliere il dizionario locale.

## Aiuto, prontuario, GMCP, alias italiani

File: `commands/cthulhu_help.py`, `world/help_entries.py`,
`commands/cthulhu_prontuario.py`, `world/gmcp.py`, `world/comandi_italiano.py`.

### HELP

- Il testo d'aiuto di un comando arriva gia' da `help_en` grazie
  all'aggancio `Command.get_help` del motore (`lingua.installa`).
- **Categorie.** Restano quelle italiane nel codice (`help_category`). Chi
  gioca in inglese le vede in inglese, e cinque si uniscono alla categoria
  di Evennia omonima (`CATEGORIE_EN` in `cthulhu_help.py`):

  | Italiano | Inglese |
  |---|---|
  | generale | general |
  | costruzione | building |
  | comunicazioni | comms |
  | sistema | system |
  | amministrazione | admin |

  `cthulhumud`, `staff` e le categorie di Evennia hanno lo stesso nome
  nelle due lingue. Indice, ricerca di una categoria (`help building`) e
  filtro usano tutti `categoria_per(categoria, lingua)`. Per l'italiano non
  cambia nulla.
- **Voci su file** (`world/help_entries.py`): il testo inglese sta nella
  chiave `"text_en"` accanto a `"text"`. Evennia la ignora; la legge HELP
  (`testo_voce`). I due testi nascono da un solo `T(...)` (`_EVENNIA`), cosi'
  il controllo li vede come coppia. Regola per chi aggiunge voci: `"text"`
  e `"text_en"` da un `T`.
- **Voci nel database** (SETHELP): sono in una lingua sola. Non ce n'e'
  nessuna creata dai costruttori del mondo.
- La ricerca a testo libero di Evennia (i suggerimenti) indicizza la
  docstring italiana dei comandi: i suggerimenti per parole inglesi che
  stanno solo nel corpo dell'aiuto sono meno buoni. Le chiavi dei comandi
  sono inglesi, quindi la ricerca per nome funziona. Da migliorare solo se
  serve.

### Prontuario (COMANDI)

- Nuovo alias inglese **`commands`** (accanto a `comandi` e `prontuario`);
  sottocomandi inglesi `commands all` e `commands search <word>` accanto a
  `tutto`/`cerca`. I nomi delle categorie si accettano nelle due lingue.
- In inglese la riga mostra la chiave inglese e la prima riga di `help_en`
  (`aiuto_di`); niente colonna del nome italiano.
- Etichette inglesi: General, Adventure, Communication, Staff,
  Administration, Building, Building (Evennia).

### GMCP

- `Room.Info` si compone per sessione, nella lingua della sessione: nome
  della stanza (`nome_per`), area (`AREE` bilingue, "Elsewhere" se nessuna)
  e chiavi delle uscite con nome proprio (`specials`, nome inglese, che e'
  anche alias). Le uscite cardinali non cambiano (sigle n/s/e/w...).
- Aree in inglese: Arkham - Streets / Buildings / Places, Cairo, Wreck of
  the U-29, Ulthar, Zoog Village, Dreamlands, Non-human Realms, Starting
  Places.
- Per il pacchetto Mudlet (incarico `web`): il nome dell'area cambia con la
  lingua; un client che passa da una lingua all'altra vede due aree
  distinte. Le stanze restano le stesse (`num`).

### comandi_italiano.py

- Solo `# non tradurre` sui messaggi di `verifica_collisioni()`: li legge
  chi sviluppa, non chi gioca.

### Da segnalare (fuori dal mio incarico)

- `alloggia` (`commands/cthulhu_inn.py`, incarico `economia`) ha la chiave
  italiana e nessun nome inglese: chi gioca in inglese lo vede come
  "alloggia". Serve un alias inglese (per esempio `lodge`).
- Prontuario, difetto antico (non corretto, cambierebbe l'italiano): le
  categorie `generale` (8 comandi, fra cui COMANDI stesso), `sistema`,
  `system` e `comms` non sono in `CATEGORIE`, quindi quei comandi non
  compaiono nel prontuario in nessuna lingua.
- Nell'indice di HELP in italiano escono due gruppi, "General" (categoria
  di Evennia, 300 comandi) e "Generale" (8), e lo stesso per
  "System"/"Sistema", "Comms"/"Comunicazioni", "Building"/"Costruzione".
  In inglese si uniscono. Per l'italiano si puo' fare la stessa cosa con
  una mappa inversa: decisione del referente.

## Comandi generali (`commands/cthulhu.py`)

Controllo finale: T()=170, ERRORE 0, DA TRADURRE 0, AIUTO 0, DUBBI 0, anche con `--soglia 1`
(5 righe marcate `# non tradurre`: `<Superuser>` x2, `Account |c..|n:`, `Mana: x/y`, `|wHost`,
identiche nelle due lingue). `importa_moduli.py commands.cthulhu`: ok.
`help_en` su tutti i 34 comandi (NumberedTargetCommand e' solo una classe base senza aiuto).

### Termini nuovi (it -> en)

- Movimento (nella riga HP/Mana) -> Moves; "train hp|mana|movimento" -> "train hp|mana|moves"
- train / practice (i punti) -> trains / practices (come l'originale)
- rating -> rating
- Livello effettivo -> Effective level; Livello talento -> Talent level
- Luogo di partenza -> Starting location; Attributo primario -> Primary attribute;
  Modificatori -> Modifiers (FOR./CAR. -> LUCK/CHA)
- Albero skill/incantesimi -> skill/spell tree
- Duello Magico -> Magical Duel; classe armatura -> armor class
- Wimpy -> Wimpy (invariato)
- "Casa, dolce casa..." -> "There's no place like home..."
- WHO: Nome Account / Connesso da / Inattivo da / Comandi -> Account name / On for / Idle / Cmds
  (le intestazioni originali di Evennia)
- categorie delle skill (chiavi italiane di world/skills.py, mostrate in RESEARCH e SKILL):
  accademica academic, arma weapon, artigianato crafting, combattimento combat,
  conoscenza knowledge, furtiva stealth, lingua language, musicale musical,
  occulta occult, sociale social, sopravvivenza survival, utilita utility
  (dizionario `_CATEGORIE_EN` locale al file: se `personaggio` le traduce altrove,
  conviene unificarle li').

### Decisioni

- Ricerca per nome (skill, professioni newbie e avanzate, incantesimi): con l'helper
  `_varianti()` accetta sia l'italiano sia l'inglese quando i dati sono T bilingui
  (dipende da `personaggio`/`magia` che rendono T i campi `nome`, `nome_m`, `nome_f`).
- TRAIN accetta anche strength/intelligence/wisdom/dexterity/constitution/charisma
  (luck c'era gia') e movement/moves.
- GIVE accetta anche `give <oggetto> to <bersaglio>` (rhs_split con " to ").
- Messaggi alla stanza (KILL, GET, GET da contenitore, DROP) con `msg_contents` +
  mapping: ognuno vede il nome dell'attore e dell'oggetto nella sua lingua. Per piu'
  oggetti uguali, `_nome_numerato()` passa "N " + N(obj).
- GIVE: il messaggio al ricevente usa get_numbered_name(..., target), quindi il nome
  dell'oggetto nella lingua del ricevente.
- @about inglese: aggiunto "now playable in English too" alla frase finale.

### Dubbi / per altri file

- SAY/WHISPER passano dall'`at_say` di Evennia (DefaultObject): il messaggio alla stanza
  ("X dice, ...") e' tradotto con gettext nella lingua di CHI PARLA, quindi gli altri lo
  leggono nella lingua del parlante. Va sistemato in `typeclasses/characters.py`
  (override di at_say con T e msg_contents per destinatario) - incarico sistema, altro pezzo.
  FATTO: `LivingMixin.at_say` in `typeclasses/living.py` (vedi piu' sotto).
- EXPERIENCE mostra le chiavi di `db.resistenze_paura` (tipi di orrore, italiani) cosi'
  come sono: la traduzione dei tipi di orrore spetta a `personaggio` (sanita.py).
- I messaggi di train/practice/learn/debate/cambio professione arrivano da metodi di
  `typeclasses/characters.py`; CONSIDER e FLEE da `world/combat.py`; CAST da
  `world/magic.py` (altri incarichi/pezzi).
- Italiano: nessun errore evidente trovato.

## Combattimento, PK, typeclass, posizione, tempo

File: world/combat.py, world/pk.py, commands/cthulhu_pk.py,
typeclasses/living.py, characters.py, npcs.py, scripts.py, rooms.py,
objects.py (nessun testo da tradurre: solo agganci e docstring),
world/posizione.py, commands/cthulhu_posizione.py, world/tempo.py,
commands/cthulhu_tempo.py.

### world/colori.py (CORRETTO in questo ramo, vedi sopra)

`colora()` e' scritta `return f"{colore}{testo}{RESET}"`: l'f-string
riduce un Testo bilingue alla lingua ATTIVA. Nei tick di combattimento
(CombatRoundScript) la lingua attiva e' l'italiano, quindi
`pericolo(T(...))` / `orrore(T(...))` escono in italiano anche a chi gioca
in inglese. Verificato:

    pericolo(T("a","b"))  -> str (italiano)
    "|300" + T("a","b") + "|n" -> T(...) bilingue

Correzione (una riga, vale per tutti i ~300 usi nel gioco):

    def colora(testo, colore):
        return colore + testo + RESET

(str + Testo passa da Testo.__radd__ e resta bilingue; con una str
normale il risultato non cambia). Tutti i messaggi di combattimento dei
miei file usano gia' `pericolo(T(...))` / `orrore(T(...))`: con la
correzione escono nella lingua di ciascuno.

### Decisioni

- Messaggi alla stanza del combattimento (colpi, mancati, fughe, morte,
  scudo elementale, allucinazioni, riposo/sonno, risveglio, cadavere che
  arriva o si dissolve): `msg_contents(T(...), mapping={...})`. Ogni
  osservatore riceve la sua lingua e il nome visto da lui
  (get_display_name: maschere, nome inglese). Effetto collaterale voluto:
  prima si usava `.key`, quindi un personaggio mascherato veniva nominato
  col vero nome nei messaggi di combattimento; ora si vede la maschera.
  Valori non-oggetto nel mapping (danni, N(uscita), verbi T) passano da
  `rendi` dentro msg_contents.
- Messaggi a un solo destinatario fuori dai comandi: `T(...).format(nome=N(x))`.
- Cadavere (combat.crea_cadavere): key italiana invariata
  ("il cadavere di X"); `imposta_inglese(nome="the corpse of <nome_en>",
  alias=("corpse",))` e `imposta_bilingue(desc)`. Cosi' GET x CORPSE
  funziona in inglese.
- Oggetti di missione (pk.genera_missione): nomi inglesi "a wanted
  fugitive" (alias fugitive), "a sealed package" (package, parcel),
  "a stolen object" (object, stolen); descrizioni gemelle.
- Missione di corriere: nel dizionario db.missione si aggiungono
  `destinatario_nome_en` e `destinatario_luogo_en` (str). info_missione e
  DELIVER li usano, con ripiego sull'italiano per le missioni gia' in corso.
- Tipi di missione: chiavi italiane invariate; NOMI_TIPI_MISSIONE per la
  visualizzazione (courier / retrieval / hunt).
- typeclasses/scripts.py: i messaggi salvati sugli script da altri moduli
  (`messaggio_scadenza`, `messaggio_tick`, `messaggio_fine`) si rileggono
  con `attributo_T(self, "...")`: se chi crea lo script li salva con
  `imposta_bilingue(script, "messaggio_scadenza", T(...))` escono in
  inglese, altrimenti restano italiani come oggi. -> da dire alla
  sottosessione `magia` (world/effetti.py, world/sottorazze.py,
  world/magic.py creano questi script).
- characters.scheda(): righe T e `unisci("\n", righe)`; il confronto con
  "nessuno" di stato_bisogno ora passa da `rendi(x, "it")`, cosi' non si
  rompe quando `economia` rendera' bilingue stato_bisogno.
- TIME: in inglese date all'americana (%m/%d/%Y), ore 24h.
- "Ora sei {nome}." (cambio professione) -> "Your profession is now {nome}."
  (evita il problema a/an davanti al nome della professione).

### Termini nuovi (it -> en)

| Italiano | Inglese |
|---|---|
| criminale | criminal |
| Ufficio Taglie (di Dylath-Leen) | Bounty Office (in Dylath-Leen) |
| Cacciatori di Taglie / Gilda dei Cacciatori di Taglie | Bounty Hunters / Bounty Hunters' Guild |
| missione di corriere / recupero / caccia | courier / retrieval / hunt mission |
| Fama, punti Fama | Fame, Fame points |
| Pieta' | Piety |
| Divinita' (nella scheda) | God |
| intoccabile | untouchable |
| corpo astrale | astral body |
| Benedizione | Blessing |
| Dibattito (skill debating) | Debating |
| Movimento (scheda) | Movement |
| FOR./CAR. (scheda) | LUCK / CHA |
| HP massimi / Mana massimo / Movimento massimo / Sanity massima | Max HP / Max mana / Max movement / Max sanity |
| attivo / disattivo (toggle AUTO*) | on / off |
| funzioni automatiche | automatic functions |
| ora di gioco | game time |

### Errori dell'italiano notati (lasciati identici)

- world/posizione.py, tenta_stand: il messaggio alla stanza e'
  "{nome} ti svegli e ti alzi in piedi." / "{nome} ti alzi in piedi."
  (seconda persona nel messaggio agli altri: dovrebbe essere "si sveglia e
  si alza in piedi" / "si alza in piedi"). L'inglese e' corretto
  ("wakes up and gets to their feet").

### Dubbi

- Il controllo segnala "% s" come segnaposto in "oltre {cap}% senza":
  l'inglese e' stato scritto "beyond {cap}% solo: you need a teacher" per
  avere anche li' "% s" (falso positivo del controllo).
- Le note di implementazione nelle docstring dei comandi AUTO* (che il
  giocatore vede in HELP) sono state tradotte anche in help_en, piu'
  brevi.
- nome_professione, nome_skill, nome_razza, NOMI_VALUTE, stato_bisogno,
  perdi_xp_morte, guadagna_xp vengono da moduli di altri incarichi: la
  scheda e i messaggi li inseriscono con .format(), quindi escono bilingui
  appena quei moduli restituiscono T.

### Aggiunte richieste dal coordinatore

1. typeclasses/scripts.py: SottorazzaBuffExpireScript, StatoScadenzaScript
   ed EffettoPeriodicoScript leggono `attributo_T(self, "messaggio_scadenza")`,
   `attributo_T(self, "messaggio_tick").format(danno=...)` e
   `attributo_T(self, "messaggio_fine")`. Il controllo `if self.db.messaggio_*`
   resta davanti: attributo mancante/None -> nessun messaggio, come prima;
   senza gemello `_en` esce l'italiano.

2. SAY/WHISPER: `LivingMixin.at_say` (typeclasses/living.py, quindi vale per
   Character e NPC) ricalca DefaultObject.at_say di Evennia 6.1 con le cornici
   bilingui (costanti di classe CORNICE_*). Oggi l'italiano esce dal NOSTRO
   locale (game/locale/it/LC_MESSAGES/django.po, prima in LOCALE_PATHS), via
   gettext nella lingua attiva = quella di chi parla; le cornici italiane
   copiano carattere per carattere i msgstr:
     - '{self} dici, "|n{speech}|n"' con self = "Tu"
     - '{object} dice, "{speech}"' (stanza)
     - '{self} sussurri a {all_receivers}, "|n{speech}|n"'
     - '{object} sussurra: "|n{speech}|n"' (riceventi)
   e l'inglese sono i msgid originali di Evennia. Stanza: msg_contents con
   mapping (ognuno nella sua lingua, nome visto da lui); a se' e ai riceventi
   del sussurro: la cornice riempita nelle due lingue (Testo) che data_out
   rende per ciascuna sessione. Messaggi personalizzati (str) passati dal
   chiamante restano invariati. CmdSay/CmdWhisper di commands/cthulhu.py non
   vanno toccati.

### Problema nel motore (world/lingua.py, del referente)

`Testo.format_map(mappa)` e' `self.format(**mappa)`: una mappa con la chiave
"self" (quella di at_say!) da' "TypeError: format() got multiple values for
argument 'self'". In living.py l'ho aggirato (`_riempi_cornice`, riempie le
due lingue a parte). Correzione proposta in lingua.py:

    def format_map(self, mappa):
        sorgente = self
        return Testo._da(lambda l: sorgente.per(l).format_map(rendi(mappa, l)))

(e, per lo stesso motivo, `def format(self, *args, **kwargs)` non accetta
una chiave "self": si potrebbe scrivere `def format(*args, **kwargs)` con
`self = args[0]`, ma basta la format_map.)

### Altre aggiunte dal coordinatore (da `magia`)

- characters.py, get_display_name: la maschera (MASK SELF, INCOGNITO,
  VAMPIRE) si mostra con `desc_per(self, lingua_di(looker), "maschera")`,
  cioe' db.maschera_en per chi guarda in inglese; senza gemello resta
  db.maschera come prima.
- characters.py, at_post_move: `interrompi_lancio(self, T("Ti allontani,
  interrompendo il tuo incantesimo.", "You move away, interrupting your
  spell."))` - testo inglese allineato a quello di `magia`; arriva com'e' a
  caster.msg.

## Account, login, schermata d'ingresso, configurazione

File: `commands/cthulhu_account.py`, `commands/cthulhu_unloggedin.py`,
`typeclasses/accounts.py`, `server/conf/connection_screens.py`; controllati e
senza testi da tradurre: `typeclasses/exits.py`, `server/conf/inputfuncs.py`,
`cmdparser.py`, `at_search.py`, `lockfuncs.py`, `inlinefuncs.py`,
`commands/command.py`, `world/colori.py` (template di Evennia o solo codici).

Controllo: zero ERRORE, DA TRADURRE, AIUTO, DUBBI (anche con `--soglia 1`);
`importa_moduli.py` ok per tutti i 12 moduli.

### Termini scelti (it -> en)

| Italiano | Inglese |
|---|---|
| fuori dal personaggio (OOC) | out-of-character (OOC) |
| entrare in gioco / IC | go in-character (IC) |
| possedere (puppet) | puppet |
| sessioni connesse | connected sessions |
| codifica del testo | text encoding |
| modalita' screenreader | screenreader mode |
| quelling dei permessi | quelling (lasciato come in Evennia) |
| illimitato | unlimited |

L'inglese dei comandi account/login riprende i testi originali di Evennia
dove l'italiano li traduceva (aiuti di `ic`, `ooc`, `quell`, `option`,
`encoding`...).

### Decisioni

- Lo splash OOC (`Account.at_look`) ora si compone tutto come Testo bilingue
  (T + `unisci`), con un gemello del template, `ooc_appearance_template_en`.
  Esce nella lingua della sessione anche quando lo chiama Evennia da solo
  (`at_post_login`).
- `QUIT` prima del login: il motivo della disconnessione va al portale via
  AMP e non passa da `data_out`, quindi si rende subito come str normale
  (`T(...).per(lingua_di(session))`). Un Testo li' finirebbe in un pickle
  verso il portale.
- Conferma di `create`: in inglese "[Y]/N?"; la risposta accetta gia' n/no in
  tutte e due le lingue. Conferma di `chardelete`: "Continue yes/[no]?"; il
  callback accetta gia' si/s/yes/y.
- La schermata d'ingresso era gia' scritta dal referente in tre versioni
  (it, en, bilingue): marcate `# non tradurre`. Il promemoria della lingua in
  `_allinea_lingua` (gia' bilingue in una riga) e' marcato allo stesso modo;
  gli agganci non sono stati toccati.
- `INFO` (MUDINFO) resta com'e': e' un formato per i crawler.

### Difetti dell'italiano/codice notati (non corretti: fuori incarico)

- `CmdSessions.func`: il `self.msg(...)` con la tabella e' dentro il ciclo
  `for`, quindi la tabella esce una volta per sessione (a ogni giro con una
  riga in piu'). Viene cosi' da una svista di indentazione; si corregge
  togliendo un livello di rientro.
- `CmdOption.validate_encoding` restituisce `val` invece di `new_encoding`
  (difetto ereditato da Evennia; funziona solo perche' `val` e' la stessa
  stringa nella closure).
