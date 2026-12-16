# Note della sottosessione `comunicazione`

Ramo: `claude/traduzione-comunicazione-6876b9` (cavato da `inglese`, f1db953).

## File fatti

Tutti i 15 file dell'incarico: `controlla_traduzioni.py` dà 0 ERRORE, 0 DA
TRADURRE e 0 AIUTO su ciascuno. Restano solo DUBBI accettabili, come
"CLAP! CLAP!..." uguale nelle due lingue. Anche la revisione con
`--soglia 1` è pulita: restano solo `|rNo|n`, `{options}`, `Nick-%s` e
`|y[CHAT]`, che sono uguali in inglese o tecnici.
`importa_moduli.py` importa senza errori tutti e 15 i moduli.

- `world/socials.py`: 1178 frasi inglesi accanto alle italiane (204
  social), più i messaggi di `esegui_social`.
- `commands/cthulhu_socials.py`: `help_en` generato per ogni social;
  GENDER tradotto.
- `commands/cthulhu_channels.py` (`@channel`): tradotto per intero.
  `help_en` riprende il testo originale di Evennia.
- `commands/cthulhu_canali.py`: GOSSIP, INVESTIGATORTALK, HERO,
  REMTALK, IMMTALK, QUESTION, MUSIC, CHAT, CHANNELS, QUIET, REPLY e
  IGNORE.
- `world/canali.py`: le descrizioni dei canali sono bilingui
  (`db.desc` + `db.desc_en`). C'è anche una nuova `allinea_inglese()`
  per i canali già esistenti.
- `commands/cthulhu_comms.py`: PAGE/TELL.
- `commands/cthulhu_nick.py`: NICK.
- `world/chat_pre_login.py`: la chat prima del login.
- `world/gruppo.py` e `commands/cthulhu_gruppo.py`: FOLLOW, NOFOLLOW,
  GROUP, GTELL, SPLIT, AUTOSPLIT e AUTOASSIST.
- `commands/cthulhu_clan.py`: CLAN.
- `world/events.py`: la battuta degli NPC con trigger.
- `world/notifiche.py`: l'email allo staff resta in italiano, marcata
  `# non tradurre`.
- `world/socials_italiano.py`, `typeclasses/channels.py`: niente di
  visibile da tradurre.

## Decisioni

### Social: genere e pronomi in inglese

L'italiano evita il genere con le barre ("stesso/a", "strangolarlo/a").
L'inglese ha bisogno di he/she, his/her. Il controllo vuole gli stessi
segnaposto `{...}` nelle due lingue, quindi non si potevano aggiungere
segnaposto solo inglesi. Nei testi inglesi di `SOCIALS` ci sono invece
dei **segni** che `esegui_social` sostituisce secondo `db.genere` ("m"/"f",
comando GENDER):

| segno | m | f | di chi |
|---|---|---|---|
| `$he` / `$him` / `$his` / `$himself` | he / him / his / himself | she / her / her / herself | chi agisce |
| `$t_he` / `$t_him` / `$t_his` / `$t_himself` | idem | idem | il bersaglio |

Nell'italiano i segni non ci sono, quindi la sostituzione lì non fa
nulla. La sostituzione avviene prima di `msg_contents`, quindi il
funcparser di Evennia non li vede mai. Un NPC senza `db.genere` vale "m".

**`{rif}`** ora è bilingue: in inglese "himself"/"herself", in italiano
"se". Tutti e sei i testi italiani lo usano come "{rif} stesso/a". Prima
`pronomi()` restituiva "se stesso" e usciva "contro **se stesso
stesso/a**". Era un difetto del codice, non del testo, e l'ho corretto:
è l'unico cambiamento all'italiano che si vede in gioco.

### Social: fonte dell'inglese

L'inglese segue il **significato dell'italiano**, così le due lingue
giocano lo stesso gioco. Dove l'italiano traduce fedelmente l'originale
(`research/site_corpus/socials/`), si riprende la frase originale: è il
tono classico dei social Diku/ROM. Dove l'italiano se ne discosta, si
segue l'italiano. Sono stati corretti anche i refusi dell'originale
("as hard as hard as", "breath" per "breathe", i codici `@a4self`
rimasti nel testo).

I nomi in `{attore}`/`{bersaglio}` ora passano da `N()`: un NPC
bersaglio mostra il suo `nome_en` a chi gioca in inglese.

Il percorso fino ai destinatari è stato verificato:
- `attore.msg(T)` e `bersaglio.msg(T)` arrivano a ciascuna sessione;
- `stanza.msg_contents(T)` rende il testo destinatario per
  destinatario (typeclasses/objects.py).

Ognuno legge quindi nella sua lingua, anche chi agisce in inglese verso
un bersaglio che gioca in italiano. È stato provato con oggetti finti.

### Canali

- Ciò che i giocatori scrivono sui canali, su PAGE, GTELL, CLAN TELL e
  CHAT non si traduce. Si traducono solo le cornici ("scrive:"/"pages:",
  "[gruppo]"/"[group]", il nome della società).
- `channel/desc` scrive solo `db.desc` e **toglie** `db.desc_en`: chi
  gioca in inglese vede la descrizione nuova, in italiano, invece di
  una vecchia traduzione.
- Il messaggio di distruzione di un canale ha `senders=caller`. Così
  Evennia (`Account.at_pre_channel_msg`) lo compone con una f-string, e
  arriva a tutti nella lingua di chi lo distrugge. Il messaggio di
  espulsione (boot) è senza mittente e resta bilingue. È raro e non va
  corretto: per farlo servirebbe un `at_pre_channel_msg` bilingue in
  `typeclasses/accounts.py`, file di `sistema`.

### Termini nuovi (italiano → inglese)

| italiano | inglese |
|---|---|
| social (emote sociale) | social (social emote) |
| silenziare / silenziato (canale) | mute / muted |
| iscriversi / iscrizione (canale) | subscribe / subscription |
| espellere (dal canale) | boot |
| bannare | ban |
| scrive: (PAGE) | pages: |
| seguire / seguace | follow / follower |
| dividere il bottino | split the loot |
| leader, consiglio (clan) | leader, council |
| guidato da | led by |
| ospite (chat prima del login) | guest |

## Correzioni di comportamento (nei miei file)

- `CmdChat` (in gioco) ignorava il messaggio d'errore di `invia_chat`
  (troppo lungo, troppi messaggi, IP bandito). Ora lo mostra.
- `CmdClan._trova` cerca la società anche per nome inglese, se
  `world/societies.py` dà il nome come `T()`.

## Per altri incarichi

- **`magia` (`world/societies.py`):** CLAN usa questi dati di
  `societies.py`:
  - `SOCIETA[...]["nome"]` e `["descrizione"]`;
  - `NOMI_RANGO`;
  - `nome_societa()`;
  - i messaggi di `lascia()`.

  Vanno resi `T(...)` direttamente nei dizionari, come da regola 3.3.
  CLAN li compone già senza appiattirli (format/unisci) e `_trova`
  accetta entrambi i nomi.
- **`arkham` (`world/npcs_newbie.py`):** i trigger degli NPC
  (`npc.db.triggers`) ora accettano la chiave `"dice_en"`, la battuta in
  inglese. Senza quella chiave, chi gioca in inglese legge la battuta in
  italiano. Siccome i trigger stanno nel database, i costruttori devono
  riscriverli con `dice_en` anche sugli NPC già esistenti. Le battute di
  oggi sono le due di `npcs_newbie.py`: bibliotecario e guardia.
- **`sistema` (`commands/cthulhu_unloggedin.py`):** `invia_chat()` ora
  restituisce un `T()` come messaggio d'errore. `CmdUnconnectedChat` lo
  manda alla sessione con `session.msg`, e funziona così com'è.
- **Referente:** `world/canali.allinea_inglese()` viene trovata da sola
  da COSTRUISCIMONDO (fase "lingua inglese").

## Errori nell'italiano (segnalati, non corretti)

Trovati durante la traduzione dei social. L'italiano è rimasto identico,
e l'inglese segue il senso giusto.

- `beg` senza bersaglio, attore: "**Imploro** gli Dei pieta'!" è in
  prima persona. Dovrebbe essere "Implori".
- `twiddle` senza bersaglio, attore: "**Gira** i pollici
  pazientemente." Dovrebbe essere "Giri".
- `curse` su bersaglio, attore: "**Impreca** contro {bersaglio} e
  getta...". Dovrebbe essere "Imprechi ... e getti".
- `accuse` senza bersaglio, osservatori: "sembra avere la coscienza
  sporca" è preso dalla forma "su se stesso" dell'originale.
  L'originale dice "is in an accusing mood".
- `babble`, `ramble` su bersaglio, osservatori: "alla povera
  {bersaglio}", "la povera {bersaglio} e la bombarda" sono solo al
  femminile.
- `pie` su bersaglio: "la colpisci"/"la colpisce" sono solo al
  femminile. "ti colpisce **dritta** in FACCIA" dovrebbe essere
  "dritto".
- `dance` su bersaglio: "la fai/fa volteggiare" è ambiguo (la mano? un
  bersaglio femminile?).
- `headbutt` su bersaglio: "le/gli SBATTI la testa" sembra la testa del
  bersaglio, non quella di chi colpisce.
- `tag` su bersaglio: "IT" è rimasto in inglese ("{bersaglio} e' IT!").
  L'italiano naturale sarebbe "ce l'ha!".
- `caress` su se stesso, osservatori: il soggetto cambia a metà frase
  ("Le mani di {attore} ... poi si accarezza").
- `handshake` su se stesso, osservatori: "si rende conto di essersi
  gia' presentato/a da solo/a" è contorto.
- `whistle` su bersaglio, bersaglio: "fischia alla vista di te" non è
  idiomatico (meglio "vedendoti").
- `apologize` su se stesso, osservatori: mescola `{rif} stesso/a` e
  "se stesso/a" scritto a mano. Non è sbagliato, ma è incoerente.

## Cosa resta

- Prova dal vivo (referente), soprattutto:
  - un social fra un giocatore in inglese e uno in italiano, con
    osservatori di tutte e due le lingue;
  - `@channel/all` e `channels`, dopo COSTRUISCIMONDO, per vedere le
    descrizioni dei canali in inglese.
- `dice_en` dei trigger degli NPC (incarico `arkham`).
- Nomi e ranghi delle società (incarico `magia`).
