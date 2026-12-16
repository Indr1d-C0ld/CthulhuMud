# Note della sottosessione `personaggio`

Ramo: `claude/traduzione-personaggio-aba70a` (cavato da `inglese`, f1db953).

## File fatti

Tutti i 18 file dell'incarico. Controllo (`controlla_traduzioni.py`, anche
`--soglia 1`): zero ERRORE, DA TRADURRE e AIUTO; restano 2 DUBBI attesi in
`races.py` (Mi-Go, uguale nelle due lingue). `importa_moduli.py`: tutti ok.
`personaggi_preimpostati.py` e `generazione_casuale.py` non avevano testi
(prendono nomi e descrizioni dalle professioni, ora bilingui).

Prova fatta sul menu di creazione: i 14 nodi, resi in italiano dal vecchio
e dal nuovo `chargen_menu.py` con un finto personaggio, danno **testo e
opzioni identici**; in inglese tutto il percorso esce in inglese.

## Termini scelti (italiano -> inglese)

**Professioni per principianti** (nomi originali di `info_newbieprofs.txt`):
Apprendista = Apprentice; Cacciatore/Cacciatrice di Cervelli = Brain Hunter;
Cadetto/a = Cadet; Cacciatore di Molluschi = Clam Hunter; Studente/ssa
Conventuale = Convent Undergraduate; Teppista = **Hoodlum** (il sito scrive
"Hoodlem", refuso); Iniziato/a = Initiate; Maghetto/a = Mageling;
Scienziato Mi-Go = **Migo Scientist** (grafia originale); Scudiero/a = Squire;
Melma = Slime; Tentacolo di Dagon = Tentacle of Dagon; Universitario/a =
Undergraduate; Monello/a = Urchin; Esploratore Yithiano = Yithian Explorer;
Zefiro = Zephyr. In inglese il nome e' uno solo (nome_m e nome_f uguali).

**Professioni avanzate**: l'inglese e' il campo `nome_originale` gia'
presente (Arms Master, Migo Surgeon, Journeyman...).

**Luoghi di partenza**: Miskatonic University, Arkham; Mothership of the
Mi-Go Expeditionary Force; Nest of the Deep Ones, Y'ha-nthlei; Temple of
Ulthar, Dreamlands; Zoog Village, Enchanted Wood, Dreamlands; Primary
Training Facility, Yuggoth; Youth Reformatory, Dylath-Leen, Dreamlands;
Great Library of the Yithians. (Bosco Incantato = Enchanted Wood.)

**Razze**: come il glossario. Difficolta': consigliata ai nuovi giocatori =
recommended for new players; normale = normal; difficile = hard; molto
difficile = very hard.

**Imprese (deed)**: titoli originali di `info_profs.txt` ("Something has
awakened within!", "Graduated from Miskatonic University"...). Unico
ritocco: "Completed a Masters Piece" -> "Completed a Master's Piece".

**Abilita'**: nome originale = chiave del dizionario in Title Case, o il
titolo della pagina `helps/`. Grafie originali tenute, come nel Codex
(`codex-a`): Colour Spray, Summon Familier, Taumathurgy, Detect Invis /
Invis / Mass Invis, Protection Evil / Good. Skill di luogo: il nome del
luogo (Arkham, Ulthar, Yuggoth, Dylath). Disambiguazioni dell'italiano
tenute: "Strength (spell)", "Poison (spell)". Antico Dio = Great Old One
(come helps/bash.txt), Antichi = Old Ones.

**Altro**: sbilanciato = off balance; a terra = on the ground; seduta di
base / intensiva / completa = basic / intensive / full session (anche come
parola da scrivere: `THERAPY basic`); terapeuta = therapist; tappa (di una
quest) = stage; culto (requisito) = worship; epiteti dei nomi generati
tradotti (il Randagio = the Stray, delle Vele Nere = of the Black Sails...).

## Decisioni

- `RACES`, `NEWBIE_PROFESSIONS`, `PROFESSIONI_AVANZATE`, `SKILLS`,
  `REGISTRO_IMPRESE`, `QUESTS_SEMPLICI`, `TRATTAMENTI_THERAPY`: i testi sono
  `T()` nel dizionario; le chiavi non cambiano.
- Funzioni nuove per cio' che scrive il giocatore (TRADUZIONE.md 3.6):
  - `world.skills.trova_skill(testo)`: chiave (anche con spazi), nome
    italiano o inglese, intero o parziale;
  - `world.races.trova_razza(testo)`: chiave, singolare o plurale, nelle due lingue;
  - `world.sanita.trova_trattamento(testo)`.
- Creazione del personaggio: ogni opzione si sceglie col numero (come prima,
  il numero e' cio' che si vede) ma anche scrivendo il nome in italiano o
  in inglese: razza, professione, preset, genere (m/f, maschio/femmina,
  male/female), "indietro/back", "si'/yes". I nodi si compongono nella
  lingua di chi crea il personaggio (la lingua attiva del comando).
- `valuta_condizioni()` (professioni avanzate) e `_verifica_requisiti()`
  (quest) restituiscono motivi bilingui (T).
- Messaggi alla stanza delle mosse speciali e delle azioni erratiche della
  follia: `msg_contents(T(...), mapping={...})`, cosi' nomi e testo arrivano
  a ciascuno nella sua lingua.
- `world.colori.pericolo()/orrore()` riducono un T alla lingua attiva (gia'
  segnalato da `altri_mondi`): nei miei file compongo `COLORE + T(...) + RESET`.

## Modifiche necessarie in file di altri incarichi

Per **sistema**:
1. `commands/cthulhu.py:_trova_skill_per_nome` -> usare
   `world.skills.trova_skill` (ora un giocatore inglese trova solo i nomi
   inglesi, uno italiano solo quelli italiani, per effetto della lingua
   attiva su `Testo.lower()`; la funzione nuova accetta tutte e due).
   Stesso discorso per `_trova_professione_per_nome` (NEWBIE_PROFESSIONS:
   confrontare `nome_m/nome_f.per("it")` e `.per("en")`).
2. `commands/cthulhu.py` righe ~566 e ~580: `{prof['nome']} ({prof['nome_originale']})`
   in inglese diventa "Adventurer (Adventurer)": mostrare la parentesi solo
   in italiano. Riga ~551 confronta gia' anche `nome_originale`: ok.
3. TRAIN: accettare i nomi inglesi degli attributi (Strength/STR, Luck,
   Charisma/CHA...). Il menu di creazione mostra ora LUCK/CHA in inglese al
   posto di FOR./CAR.
4. `typeclasses/characters.py`: i messaggi di PRACTICE/LEARN/DEBATE
   (righe ~468-530) e "Ora sei {professione}" usano f-string: vanno in T;
   in DEBATE il messaggio all'avversario va nella sua lingua.
   `scheda()` e' mostrata alla fine della creazione.
5. `world/colori.py`: `colora()` come `colore + testo + RESET` (vedi nota
   `altri_mondi-colori.md`).
6. `typeclasses/living.py` (~148) e, per `altri_mondi`,
   `commands/cthulhu_dream.py` (~117): `perdi_sanita(..., fonte=...)`
   dovrebbe ricevere `N(mostro)` invece di `mostro.key`, cosi' "The sight of
   ..." nomina il mostro in inglese.

Per **magia**:
7. `world/effetti.applica_stato(..., messaggio_scadenza)` salva il messaggio
   in `script.db`: un T si riduce all'italiano. Le mosse speciali ora
   passano T ("You regain your balance.", "You finally manage to clear your
   eyes."...). Proposta: `imposta_bilingue(script, "messaggio_scadenza", m)`
   e, in `typeclasses/scripts.py` (sistema), `obj.msg(attributo_T(self,
   "messaggio_scadenza"))`.
8. `world.skills.descrizione_skill()` per le skill che sono anche
   incantesimi legge `SPELLS[id]["descrizione"]`: diventa inglese quando
   `spells.py` e' tradotto, nient'altro da fare.

## Refusi e dubbi nell'italiano (non corretti)

- `skills.py`: `dagger_master` cita "Flagello" ma la skill e' "Mazzafrusto";
  `chaos_magic` dice "Necromanzia" (altrove "Negromanzia"); `polearm_master`
  "dell'arma in Asta"; `brew` "e evaporano" (ed evaporano); il docstring dice
  282 skill, il dizionario ne ha 289.
- `nomi_generazione.py`: "delle Colline Grige" (Grigie).
- `mosse_speciali.py` (DISARM): "Non riesci a strappare ... dalle mani di
  ..." va a tutta la stanza, in seconda persona; tradotto com'e'.
- `chargen_menu.py`: in italiano le professioni con nome uguale nei due
  generi mostrano "Apprendista / Apprendista" (lasciato com'era; in inglese
  il nome e' uno solo).
- I messaggi a scadenza delle mosse dicono "{nome} si rialza in piedi."
  in terza persona allo stesso personaggio: tradotto com'e'.
