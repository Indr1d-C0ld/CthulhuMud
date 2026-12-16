# CthulhuMUD in due lingue: regole della traduzione

Dal dicembre 2026 CthulhuMud ITA Redux si gioca in **italiano** o in
**inglese**, a scelta di ogni giocatore, sullo stesso server e nello stesso
mondo. Questo documento dice come si traduce, e vale per chiunque metta
mano ai testi del gioco: le sottosessioni della traduzione di oggi e chi
scriverà testi nuovi domani.

L'italiano resta la lingua di partenza: ogni testo nasce in italiano e ha
l'inglese **accanto**, nello stesso punto del codice.

## 1. Come funziona

Il motore sta in [`game/world/lingua.py`](game/world/lingua.py). In breve:

- La lingua è una preferenza dell'**account** (`account.db.lingua`, `"it"`
  o `"en"`). Si sceglie alla schermata d'ingresso (`LANGUAGE ENGLISH`,
  `LINGUA ITALIANO`) o in gioco con `LANGUAGE`/`LINGUA`. La scelta fatta
  all'ingresso diventa la preferenza dell'account che si crea (`CREATE`) o
  con cui si entra (`CONNECT`); chi non sceglie nulla tiene la sua.
- `T("italiano", "english")` crea un **Testo**: una stringa che ricorda
  tutte e due le versioni. Esce nella lingua di chi lo legge:
  - quando arriva alla sessione di un giocatore (`ServerSession.data_out`);
  - nei messaggi alla stanza (`msg_contents`), destinatario per destinatario.
- Mentre un comando gira, la **lingua attiva** è quella di chi l'ha
  scritto: `ServerSession.data_in` la imposta per ogni ingresso dal client
  (testo, GMCP, client web) e la ripristina alla fine; l'accesso
  (`at_post_login`) fa lo stesso. Fuori dai comandi (tick, script,
  ritardi) la lingua attiva è l'italiano.
- Seguono la lingua attiva: `str()`, `format`, i metodi che restituiscono
  una stringa (`.upper()`, `.strip()`...: il risultato resta un Testo), lo
  slicing (anche dentro `utils.crop`), `len()`, `in`, l'iterazione, gli
  ordinamenti e `split`/`startswith`/`find` e simili. **Non** la seguono:
  l'uguaglianza e l'hash (un `T` nato all'avvio vale come l'italiano nei
  confronti e come chiave) e ciò che legge la stringa senza passare dai
  metodi (espressioni regolari, `strip_ansi`, il parser dei colori, json):
  lì si passa prima da `str(testo)`.
- Gli oggetti del mondo hanno nome e descrizione inglesi in attributi
  gemelli: `db.nome_en`, `db.desc_en` (e in generale `db.<attr>_en`).
  `get_display_name(looker)` e `get_display_desc(looker)` scelgono da soli.
- I nomi inglesi sono anche **alias**: chi gioca in inglese scrive
  `get sword` e trova la "spada".
- L'aiuto dei comandi: la docstring resta italiana, l'inglese va
  nell'attributo di classe `help_en`, subito sotto.
- I messaggi di Evennia stesso (gettext) sono `Testo` bilingui anche loro
  e seguono chi li riceve: italiano dal catalogo `game/locale/it`, inglese
  nell'originale. Anche quelli che Evennia traduce una volta sola al
  caricamento (costanti di modulo e di classe come la descrizione
  predefinita «This is a character.», argomenti predefiniti come il motivo
  di uno scollegamento) si rifanno bilingui all'avvio
  (`costanti_evennia_bilingui`). Gli agganci sono contati e controllati
  (`AGGANCI`, `MINIMI_AGGANCI`, `game/tests/test_agganci_evennia.py`).

## 2. Gli strumenti

```python
from world.lingua import T, N, unisci, imposta_inglese, imposta_bilingue, attributo_T, lingua_di, con_lingua
```

| Strumento | A cosa serve |
|---|---|
| `T(it, en)` | ogni testo per il giocatore |
| `T(it, en).format(x=...)` | testi con valori; i valori possono essere a loro volta `T(...)` |
| `TN(n, it1, itN, en1, enN)` | testi con un numero, al singolare o al plurale ("1 experience point") |
| `verso(uscita)`, `porta(uscita)` | un'uscita dopo un verbo di movimento ("flees north" / "flees toward the hall") e la sua porta ("the north door" / "the door to the hall") |
| `N(obj)` | il nome di un oggetto del mondo, bilingue (`key` / `db.nome_en`) |
| `obj.get_display_name(looker)` | il nome come lo vede `looker` (rispetta maschere, [TARGET]...) |
| `unisci(sep, parti)` | come `sep.join(parti)`, ma il risultato resta bilingue |
| `imposta_inglese(obj, nome=, desc=, alias=())` | nome/descrizione/alias inglesi di un oggetto del mondo (idempotente) |
| `imposta_bilingue(obj, "attr", T(...))` | salva `db.attr` e `db.attr_en` |
| `attributo_T(obj, "attr")` | rilegge un attributo e il suo gemello come `T` |
| `lingua_di(x)` | `"it"`/`"en"` di un account, sessione o personaggio |
| `con_lingua(l)` | blocco `with` con un'altra lingua attiva |
| `scegli(lingua, dato_it, dato_en)` | per scegliere dati interi, non solo testi |

Il controllo automatico:

```bash
python3 strumenti/controlla_traduzioni.py                 # riepilogo di tutto
python3 strumenti/controlla_traduzioni.py game/world/x.py # dettaglio di un file
python3 strumenti/controlla_traduzioni.py --soglia 1 game/world/x.py  # anche le parole singole
```

Un file è tradotto quando ERRORE, DA TRADURRE e AIUTO sono a zero, e la
revisione con `--soglia 1` non trova parole singole visibili al giocatore
ancora solo in italiano (il riepilogo le conta nella colonna «singole»).

Lo strumento non vede tutto: i template HTML del sito, il Codex e
`locale/` restano fuori, e i nomi presi da `obj.key` dentro un
`T(...).format()` sono solo un DUBBIO nel dettaglio del file (per un
oggetto del mondo va usato `N(obj)`). Un riepilogo a zero è una garanzia
sui file Python, non su tutto ciò che il giocatore legge.

## 3. Le regole, con esempi

### 3.1 Messaggi

```python
# prima
caller.msg("Non sei in una banca.")
caller.msg(f"Depositi {n} oro. Saldo in banca: {saldo} oro.")

# dopo
caller.msg(T("Non sei in una banca.", "You are not in a bank."))
caller.msg(T("Depositi {n} oro. Saldo in banca: {saldo} oro.",
             "You deposit {n} gold. Bank balance: {saldo} gold.").format(n=n, saldo=saldo))
```

- **Mai f-string dentro `T()`**: l'f-string si calcola prima e la
  traduzione non avrebbe più niente da scegliere. Si usa `.format()`.
- Segnaposto `{x}`, `%s` e codici colore `|r ... |n` uguali nelle due
  versioni (il controllo lo verifica).
- I nomi dei segnaposto restano quelli italiani del codice: non vanno
  tradotti.

### 3.2 Messaggi ad altri e alla stanza

```python
bersaglio.msg(T("{nome} ti colpisce.", "{nome} hits you.").format(nome=N(caller)))
caller.location.msg_contents(
    T("{attore} apre la porta.", "{attore} opens the door."),
    mapping={"attore": caller}, exclude=[caller])
```

- Con `mapping` il nome si adatta a chi guarda: è la forma migliore.
- Al posto di `obj.key` nei testi si usa `N(obj)`, oppure
  `obj.get_display_name(destinatario)`.
- Testo composto a mano per un destinatario diverso da chi ha dato il
  comando: o tutto con `T`/`unisci`, o dentro `with con_lingua(lingua_di(dest)):`.

### 3.3 Dati nei dizionari

I testi dei dati (razze, abilità, incantesimi, social, stanze, negozi...)
diventano `T(...)` direttamente nel dizionario:

```python
"disarm": {"nome": T("Disarmo", "Disarm"),
           "descrizione": T("Permette di far cadere ...", "Lets you knock ...")},
```

Un `T` creato al caricamento del modulo vale come la stringa italiana
nei confronti e come chiave (`T("Umano","Human") == "Umano"`), quindi il
codice che confronta i dati continua a funzionare. Prima di cambiare un
dato usato come chiave, controllare chi lo usa (`grep`).

### 3.4 Nel database: attributi gemelli

**Un `T` non va mai salvato in un attributo** (`obj.db.x = T(...)`, e
nemmeno dentro una lista o un dizionario salvati: `obj.db.lista.append(T(...))`,
`obj.db.diz[k] = T(...)`): il database di Evennia lo ridurrebbe
all'italiano (lo fa `_proteggi_salvataggi`, per non perdere il dato; prima
dell'audit del 15 dicembre 2026 dentro una collezione già salvata lo
smontava lettera per lettera). Il controllo lo segnala come ERRORE. Si
scrivono due attributi:

```python
stanza = create.create_object("typeclasses.rooms.Room", key=nome.per("it"))
imposta_bilingue(stanza, "desc", descrizione)      # db.desc e db.desc_en
imposta_inglese(stanza, nome=nome.per("en"))       # db.nome_en + alias
```

**I costruttori del mondo devono allineare anche ciò che esiste già.**
Le funzioni "trova o crea" (`_get_or_create_*`) applicano
`imposta_inglese`/`imposta_bilingue` sia all'oggetto nuovo sia a quello
ritrovato: così un mondo già in esercizio diventa inglese rilanciando
`COSTRUISCIMONDO`, senza ricostruirlo. Ciò che non nasce da un
costruttore (oggetti già negli inventari, mostri ripopolati, dati salvati
sui personaggi) si allinea in una funzione `allinea_inglese()` del proprio
modulo `world/`: COSTRUISCIMONDO la trova e la chiama da sola (fase
"lingua inglese"). Deve essere idempotente e non toccare altro.

Gli attributi che il codice legge per mostrarli (`db.desc`, `db.messaggio_ingresso`,
`db.ed`...) si leggono con `desc_per(obj, lingua, "attr")` o
`attributo_T(obj, "attr")`.

### 3.5 Uscite

Le direzioni (nord, sud, est, ovest, su, giu, fuori, dentro...) prendono
da sole nome e alias inglesi (north/n, up/u, out). Le altre uscite
("navata", "armeria di abdul") ricevono `imposta_inglese(uscita,
nome="nave", alias=(...))` dal costruttore della loro zona. Attenzione:
l'alias di un'uscita **vince su un comando** con lo stesso nome (vedi
`world/comandi_italiano.py`). Un'uscita non deve chiamarsi `look`, `get`,
`north`... controllare con `verifica_collisioni()`. Lo stesso vale per
nomi e alias dei **canali**: Evennia ne fa un nick di ogni iscritto, che
vince su qualunque comando (l'alias `ooc` del canale gossip rubava il
comando OOC). `verifica_collisioni()` guarda i cmdset del personaggio e
dell'account, le uscite del mondo e i canali.

### 3.6 Ciò che scrive il giocatore

Ovunque il gioco confronta un argomento scritto dal giocatore con un
nome italiano (attributi da allenare, valute, razze e professioni nella
creazione del personaggio, nomi di incantesimi e abilità, materiali,
slot dell'equipaggiamento...) deve accettare **anche** il nome inglese.
I comandi hanno il nome inglese e un alias italiano (tabella
`ALIAS_ITALIANI` in `world/comandi_italiano.py`, applicata al cmdset del
personaggio e a quello dell'account): un comando nuovo va aggiunto lì.

### 3.7 Aiuto dei comandi

```python
class CmdDeposit(MuxCommand):
    """
    deposita denaro in banca

    Uso:
      deposit <quantita>
    ...
    """

    help_en = """
    deposit money in the bank

    Usage:
      deposit <amount>
    ...
    """

    key = "deposit"
```

Stessa struttura e stesse righe di sintassi; `help_category` resta com'è
(le categorie si traducono nel comando HELP e nella pagina d'aiuto del
sito; quelle di Evennia, `general`, `comms`, `building`, `admin`,
`system`, si uniscono alle italiane corrispondenti).

- La **prima riga** è il riassunto che il prontuario (`commands`) mostra
  accanto al nome: una frase intera, su una riga sola.
- L'aiuto è per chi gioca: niente percorsi di file (`helps/*.txt`,
  `world/...`), «Fase K», «confermato dalla fonte», «versione
  semplificata». Le note per chi sviluppa vanno in un commento `#` sopra
  la classe.
- I comandi di Evennia rimasti nei cmdset hanno l'aiuto italiano in
  `commands/cthulhu_evennia_tradotti.py` (sottoclassi con lo stesso
  codice): un comando di Evennia nuovo nei cmdset va aggiunto lì.

### 3.8 Cosa NON si traduce

- I nomi dei comandi (già bilingui) e le parole chiave della sintassi.
- I nomi propri dei personaggi dei giocatori, e ciò che scrivono.
- Messaggi solo per il log del server o per il terminale di chi lancia
  COSTRUISCIMONDO: si marcano `# non tradurre`.
- Chiavi di dizionario, nomi di attributi, tag, lock, percorsi: se il
  controllo li segnala, `# non tradurre` sulla riga.
- Le docstring di moduli e funzioni (sono note per chi sviluppa).

## 4. Lo stile dell'inglese

- Inglese naturale da MUD, seconda persona, presente: "You see nothing
  special.", "The door is locked."
- Ambientazione anni Venti, tono lovecraftiano: descrizioni evocative,
  mai anacronistiche. Ortografia **americana** (Arkham è nel
  Massachusetts): color, armor, gray.
- I nomi originali vincono sempre: il gioco è il porting di un MUD
  inglese. Dove l'italiano è una traduzione dell'originale (abilità,
  incantesimi, professioni, luoghi, mostri, social), l'inglese è
  **l'originale**: lo si ritrova nelle chiavi dei dizionari
  (`"shocking_grasp"` → *Shocking Grasp*), nei commenti che citano la
  fonte, e nel sito originale in `research/site_corpus/` (solo come
  riferimento per i nomi e i termini, non da copiare).
- Nomi di Lovecraft nella forma canonica inglese: Miskatonic University,
  Deep Ones, Yithians, Mi-Go, Shoggoths, the Dreamlands, Ulthar, Kadath.
- Terminologia **identica ovunque**: si usa il
  [glossario](traduzione/glossario.md). Un termine nuovo che altri
  potrebbero incontrare va nelle note della propria sottosessione (sotto),
  non deciso due volte in due modi.

## 5. Come si lavora (sottosessioni)

- Ogni sottosessione ha i **suoi file** (elencati in
  [traduzione/incarichi.md](traduzione/incarichi.md)) e tocca solo quelli.
  Se un file di un altro incarico va cambiato, lo si scrive nelle note e lo
  si dice al referente (la sessione principale).
- Non si modificano: `game/world/lingua.py`, `TRADUZIONE.md`,
  `traduzione/glossario.md`, `traduzione/incarichi.md`,
  `strumenti/controlla_traduzioni.py`. Proposte e problemi vanno nelle
  note e al referente.
- Note della sottosessione: `traduzione/note/<incarico>.md`, con i termini
  nuovi scelti (italiano → inglese), le decisioni, i dubbi, cosa resta.
- Verifiche prima di ogni commit:
  - `python3 strumenti/controlla_traduzioni.py <i propri file>`;
  - compilazione: `venv/bin/python -m py_compile <file>`;
  - import dei moduli toccati con Django pronto:
    `cd game && ../venv/bin/python ../strumenti/importa_moduli.py <moduli>`.
- Niente server avviati dalle sottosessioni: le prove dal vivo le fa il
  referente dopo aver unito i rami.
- Commit piccoli e frequenti sul proprio ramo, messaggi in italiano.
