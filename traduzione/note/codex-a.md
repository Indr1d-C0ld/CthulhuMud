# Note della sottosessione `codex-a`

Incarico: Codex inglese, capitoli 00-04 (`codex/en/capitoli/`), frontespizio
e compilazione (`codex/en/build.sh`).

## Compilazione

- `bash codex/en/build.sh` compila **tutti** i capitoli di
  `codex/en/capitoli/` (in ordine di nome: i 05-08 di `codex-b` entrano da
  soli) in `codex/codex_cthulhumud_en.pdf` e lo copia in
  `game/web/static/website/codex/`. Usa lo stesso `codex/stile_stampa.css`
  dell'italiano; `documento.html` intermedio si crea in `codex/en/` e si
  cancella a fine compilazione (non è nel `.gitignore`, che non è mio).
- Su Melchior **pandoc e WeasyPrint non sono installati** (e manca
  `python3-venv`). Per la prova li ho messi in un venv con `uv`:
  ```bash
  uv venv strumenti && VIRTUAL_ENV=$PWD/strumenti uv pip install weasyprint pypandoc-binary
  ln -s $PWD/strumenti/lib/python3*/site-packages/pypandoc/files/pandoc strumenti/bin/pandoc
  PATH=$PWD/strumenti/bin:$PATH bash codex/en/build.sh
  ```
  (WeasyPrint 70.0, pandoc 3.9). Il venv era nella scratchpad della
  sessione: per la compilazione finale va rifatto.
- Il frontespizio usa lo stesso banner del sito, che porta la scritta
  italiana "il gioco di ruolo online basato sui miti di cthulhu": se
  l'incarico `web` prepara un banner inglese, basta cambiare `src` in
  `codex/en/frontespizio.html`.

## Da riallineare ai testi del gioco

- Capitolo 01, prontuario: ho scritto `commands`, `commands <category>`,
  `commands all`, `commands search <word>`. Oggi il comando è solo
  `comandi`/`prontuario` (incarico `sistema`, `cthulhu_prontuario.py`), con
  i sottocomandi `tutto` e `cerca`. Serve un nome inglese (`commands`) e i
  sottocomandi `all`/`search`, oppure si corregge il Codex.
- Capitolo 01, prontuario: "il nome, quello nell'altra lingua fra
  parentesi": da verificare su come lo mostra la versione inglese.
- Capitolo 01, Mudlet: i comandi del pacchetto (`mappa`, `mappadiag`,
  `barre on/off`) e la riga "CthulhuMUD Redux: package active" sono
  lasciati come sono oggi (il messaggio tradotto). Se l'incarico `web` dà
  al pacchetto nomi inglesi (`map`, `bars on`...), vanno aggiornati qui.
- Capitolo 01, uscite con nome proprio: `tribunale`, `navata`, `fuori`
  resi con `courthouse`, `nave`, `out` (nave come in TRADUZIONE.md 3.5;
  courthouse da confermare con l'incarico `arkham`).

## Scelte e adattamenti

- Capitolo 00: aggiunta mezza frase ("Today it can be played in English as
  well: each player chooses their own language").
- Capitolo 00, "Come leggere questo Codex": l'italiano rimanda ai capitoli
  "2 (Razze e Sottorazze) e 3 (Professioni e Skill)", che non
  corrispondono ai capitoli veri (2 è *Il Personaggio*, 3 la *Magia*).
  Tradotto fedelmente; andrebbe corretto in tutte e due le lingue.
- Capitolo 01: nuova sezione **Choosing Your Language** (`LANGUAGE ENGLISH`
  alla schermata d'ingresso, `LANGUAGE` in gioco).
- Capitolo 01: "I comandi si scrivono in italiano" diventa **Commands in
  Two Languages**, dal punto di vista di chi gioca in inglese (i nomi
  inglesi sono quelli del Codex, gli italiani un'aggiunta del porting). I
  social: nome inglese con l'italiano fra parentesi.
- Capitolo 01, modalità di creazione: Guidata/Preimpostato/Casuale →
  Guided/Premade/Random (da allineare a `chargen_menu.py`, incarico
  `personaggio`).

## Termini (italiano → inglese)

| Italiano | Inglese |
|---|---|
| porting | port |
| la fonte | the source |
| scelta di design (dichiarata) | (declared) design choice |
| prontuario | quick reference |
| pacchetto (Mudlet) | package |
| barre di stato | status bars |
| Vita (barra) | Health |

## Capitoli consegnati

| Capitolo | File | Parole (it → en) |
|---|---|---|
| 00 | `00_introduction.md` | 631 → 677 |
| 01 | `01_getting_started.md` | 1.275 → 1.468 (con la sezione sulla lingua) |
| 02 | `02_character.md` | 5.599 → 5.765 |
| 03 | `03_magic.md` | 10.629 → 10.728 |
| 04 | `04_combat.md` | 6.093 → 6.243 |

Stessi titoli (stessi livelli), stesse tabelle con le stesse righe, stessi
⚔/🚫. Titoli: il capitolo in Title Case, i sottotitoli con la sola
iniziale maiuscola (come `codex-b`); i nomi propri restano maiuscoli.

## Nomi (regola e scelte)

Nome originale = chiave del dizionario in Title Case, parole piccole
minuscole ("Word of Recall", "Way of the Conjurer", "Hand to Hand"),
grafia del sito originale anche quando è un refuso. Da allineare con le
scelte degli incarichi `magia` e `personaggio` (stessa nota anche nella
cartella condivisa, `codex-a-nomi-magia.md`).

| Italiano | Inglese | Nota |
|---|---|---|
| Lancio degli Incantesimi | Spell Casting | |
| Controllo del Corpo | Body Control | |
| Negromanzia | Necromancy | |
| Magia Divina | Divine Magic | |
| Magia Onirica | Dream Magic | |
| Magia Mentale | Mental Magic | |
| Via della Natura | Way of Nature | |
| Via del Duellante | **Way of the Duellant** | sic, chiave e sito |
| Taumaturgia | **Taumathurgy** | sic, chiave `taumathurgy`; se si preferisce l'inglese corretto, "Thaumaturgy" (8 occorrenze nel cap. 03) |
| Magia degli Antichi | Elder Magic | |
| Magia Clericale / Combattimento Elementale / Magia Protettiva | Clerical Magic / Elemental Combat / Protective Magic | |
| Scudo Elementale | Elemental Shield | |
| Via dell'Evocatore | Way of the Conjurer | |
| Magia del Caos | Chaos Magic | |
| Magia del Soffio | Breath Magic | |
| Vudù | Voodoo | |
| Pelle Indurita | Harden Skin | |
| Maestria nei Rituali / negli Incantesimi | Ritual Mastery / Spell Mastery | |
| Autodisciplina | Self Discipline | |
| Sapienza Arcana | Lore | |
| Ristoro | Refresh | |
| Danno Divino (famiglia) | Harm | |
| Invisibilità / Vera Invisibilità | Invis / True Invis | grafia del sito |
| Evoca Famiglio | Summon Familier | sic |
| Spruzzo di Colori | Colour Spray | sic, grafia britannica del sito |
| Consistenza | Consistence | sic |
| Antico (staff) / gli Antichi | Immortal / the Immortals | |
| Orrore Cacciatore | Hunting Horror | |
| Teppista | **Hoodlem** | sic, `info_newbieprofs.txt`; da decidere se normalizzare in Hoodlum |
| professioni newbie | Apprentice, Brain Hunter, Cadet, Clam Hunter, Convent Undergraduate, Initiate, Mageling, Migo Scientist, Squire, Slime, Tentacle of Dagon, Undergraduate, Urchin, Yithian Explorer, Zephyr | `info_newbieprofs.txt` |
| professioni avanzate | i `nome_originale` di `professions_avanzate.py` | |
| Progenie, Branco, Sangue, Casata, Dinastia, Figlio, Popolo (LINEAGE) | Progeny, Kin, Blood, House, Dynasty, Child, People | |
| Forma di Nebbia | Mistform | |
| Ufficio Taglie | Bounty Office | |
| Gilda dei Cacciatori di Taglie di Dylath-Leen | Dylath-Leen Bounty Hunters Guild | |
| missione (sistema MISSION) | **mission** | non "quest" come nel glossario: è il sistema delle taglie, comando MISSION |
| punti Fama | Fame points | |
| un cane di Tindalos | a Hound of Tindalos | |
| un cacciatore notturno | a nightgaunt | |
| una bestia lunare | a moon-beast | |
| un piccolo shoggoth | a lesser shoggoth | dalla chiave `shoggoth_minore`; il gioco potrebbe dire "a small shoggoth": allineare con `altri_mondi` |
| un ibrido dei Profondi | a Deep One hybrid | |
| tiro salvezza | saving roll | `helps/spell_casting.txt` |
| canalizzazione | channeling | non confondere con la skill Channeling |
| affaticato, sbilanciato, impaurito, allucinato | fatigued, off balance, frightened, hallucinating | |
| a terra (BASH/TRIP) | knocked down | |
| aggro a vista, sentinella | aggro on sight, sentinel | |
| frasi ambientali | flavor lines | |
| classe armatura (CA) | Armor Class (AC) | |
| di scena (incantesimi) | decorative | |

## Altri passi da riallineare ai testi del gioco

- Cap. 02: `train hp|mana|move|practice|sanity`. Oggi il gioco accetta
  `movimento`: serve la parola chiave inglese `move` (incarico
  `personaggio`), o si corregge il Codex.
- Cap. 02, riga 26: il paragrafo su "FOR." (Fortuna, non "Fortitude") è
  adattato ("l'abbreviazione che il codice mostra nell'interfaccia
  italiana"). In inglese l'interfaccia mostrerà LUCK: il paragrafo
  potrebbe diventare superfluo.
- Cap. 02, colonna "Nome originale" delle professioni avanzate: in inglese
  sarebbe identica al nome, quindi diventa "Registry key" con la chiave
  (`adventurer`).
- Cap. 02: l'impresa "Il Risveglio" (Deed 59) resa "The Awakening"; il sito
  la chiama "Something has awakened within!". Allineare con `imprese.py`.
- Cap. 04, messaggi citati: "Your mind teeters on the brink of the abyss"
  (`sanita.py:89`); "you are hungry" / "you are thirsty" (i messaggi veri di
  `sopravvivenza.py` sono più lunghi); "no missions available".
- Cap. 04: gli alias italiani (`mangia`, `bevi`, `nutri`, `accettafeed`)
  tolti, restano `eat`, `drink`, `feed`, `feedme`.
- Cap. 04: gli identificativi delle azioni erratiche (`borbotta`, `ride`,
  `piange`, `vaga`...) e dei tipi d'orrore restano nel codice italiano, con
  una glossa inglese fra parentesi.
- Cap. 04, fame: l'italiano spiega che l'attributo non si chiama `fame`
  perché `db.fame` sono i punti Fama; adattato spiegando che *fame* è la
  parola italiana per "hunger".
- Cap. 03: il messaggio di fallimento degli incantesimi disabilitati
  (Lich, Metamorphosis) è parafrasato come "stalls halfway".
- Cap. 02 e 04: dove l'italiano parafrasava in italiano una frase della
  fonte inglese, si è rimessa la frase originale (`info_races.txt`,
  `helps/hallucinate.txt`).

## Difetti del Codex italiano notati (non toccati)

- `03_magia.md`: manca la riga vuota fra la tabella "Incantesimi singoli" e
  `## Note di ambientazione per gli incantesimi più insoliti`; nell'inglese
  l'ho aggiunta.
- `00_introduzione.md`: il rimando ai capitoli 2 e 3 (vedi sopra).
- Cap. 03, "Magia degli Antichi e Magia Divina": in italiano "Antichi" vale
  sia per Elder Magic sia per gli Immortali (lo staff), e il paragrafo gioca
  su questo; in inglese il gioco di parole si perde. Tradotto fedelmente.

## Cosa resta

- Ricompilare il PDF dopo l'unione con `codex-b` (05-08):
  `bash codex/en/build.sh` con pandoc e WeasyPrint disponibili.
- Riallineare i passi sopra ai testi definitivi del gioco.
