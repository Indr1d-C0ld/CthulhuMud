# Note della sottosessione `arkham`

Ramo: `claude/traduzione-arkham-2c51a6` (da `inglese`, f1db953).

## Fatto

Tutti i 17 file della sezione `arkham` di `incarichi.md`:

| File | T() | Note |
|---|---|---|
| `world/rooms_arkham.py` | 72 | 36 vie, nome e descrizione; uscite-direzione allineate |
| `world/rooms_arkham_edifici.py` | 216 | 73 edifici: nome, descrizione, uscita dalla via (+ `ALIAS_USCITE_EN`) |
| `world/arkham_catalog.py` | 0 | solo riferimento, mai mostrato: righe `# non tradurre` |
| `world/popola_scenografia_arkham.py` | 168 | ED di vie ed edifici |
| `world/popola_scenografia.py` | 54 | ED di U-29, Dreamlands, Ulthar |
| `world/scenografia.py` | 1 | ED bilingui (vedi sotto) |
| `commands/cthulhu_scenografia.py` | 13 | ED, nuovo sottocomando `ed english` |
| `world/rooms_newbie.py` | 48 | 8 hub, nomi originali; `allinea_inglese()` |
| `world/rooms_bounty_office.py` | 4 | ufficio, impiegato, uscite |
| `world/npcs_newbie.py` | 5 | Armitage (desc e battute), topo di prova |
| `world/popola_npc_ambientazione.py` | 64 | 32 NPC |
| `world/popola_terapeuti.py` | 18 | 8 terapeuti + generico |
| `world/popola_alberghi.py` | 8 | 4 albergatori (anche quello del Cairo, che sta in questo file) |
| `world/porte.py`, `commands/cthulhu_porte.py` | 19 + 12 | messaggi e `help_en` |
| `world/illuminazione.py`, `commands/cthulhu_illuminazione.py` | 0 + 12 | messaggi e `help_en` |

Controllo: zero ERRORE, DA TRADURRE e AIUTO in tutti i file; con `--soglia 1`
niente (le parole singole il controllo le salta: le ho cercate a mano nei
`msg`). Restano 2 DUBBIO voluti in `rooms_arkham_edifici.py` (uscite "jazz
club" e "grand hotel": l'inglese e' uguale all'italiano).

Italiano: verificato con un confronto `ast` contro HEAD che ogni stringa
italiana esista ancora identica. Sono cambiate solo docstring di funzioni
e moduli (per descrivere l'inglese), e i messaggi di porte e luce sono
passati da f-string a `T(...).format(...)` con lo stesso testo reso.
Unica aggiunta all'italiano visibile: il comando `ed` ha il nuovo
sottocomando `ed english` (aiuto e riga d'uso).

Prova (senza server, su una COPIA del database della cartella `game/`):
tutte le fasi dei miei moduli lanciate due volte sul mondo gia'
costruito; nessun oggetto o ED duplicato; tutte le stanze di vie, edifici
e hub hanno `nome_en`; nessuna stanza ha due uscite con lo stesso nome o
alias; nessun nome o alias inglese di uscita coincide con un comando;
`verifica_collisioni()` vuota; `trova_ed(via, "bridge")` e
`trova_ed(via, "ponte")` rendono lo stesso Testo bilingue.

## Meccanismi

- **Costruttori "trova o crea"**: `_get_or_create_street`,
  `_get_or_create_building`, `_get_or_create_room` (hub), ufficio taglie,
  NPC (Armitage, topo, terapeuti, albergatori, NPC di ambientazione)
  applicano `imposta_inglese`/`imposta_bilingue` anche all'oggetto
  ritrovato. Gli NPC si allineano solo se il loro `key` e' ancora quello
  previsto (un NPC rinominato a mano non si tocca).
- **`rooms_newbie.allinea_inglese()`**: hub e loro uscite (anche quelle
  create da `collega_hub_al_mondo` e `collega_ruoli_isolati_agli_hub`).
- **Uscite-direzione** delle vie e "fuori" degli edifici: le allineo gia'
  nei costruttori con `lingua.DIREZIONI` (oltre ad `allinea_uscite()`).
- **ED** (`world/scenografia.py`): ogni voce puo' avere `parole_en` e
  `testo_en`. `aggiungi_ed(stanza, parole, testo, parole_en=())` accetta
  `testo` come `T(...)`. `trova_ed()` accetta parole delle due lingue e
  rende `T(testo, testo_en)`: `commands/cthulhu.py` (LOOK) non va
  toccato. Rilanciare il popolamento sostituisce la voce (le parole si
  confrontano lingua con lingua). Nuovi: `imposta_ed_inglese()` e il
  comando `ed english <parola> = <words> = <text>` per i builder.
  `elenca_eds()` ora rende 4-tuple (la usa solo il comando ED).
- **Porte**: `trova_uscita` confronta chiave e alias, quindi accetta gia'
  "open north" e i nomi inglesi delle uscite. Messaggi: "The {porta}
  door ..." ("The north door is locked.", "The courthouse door...").

## Nomi scelti (italiano -> inglese)

Vie (nomi del catalogo originale; la direzione c'e' dove c'e' in italiano):
Via Garrison Nord/Sud -> North/South Garrison Street; Viale Peabody
Nord/Sud -> North/South Peabody Avenue; Via West Nord/Sud -> North/South
West Street; Via Derby Ovest/Est -> West/East Derby Street; Via Curwen,
Hyde, Armitage Ovest -> West Curwen/Hyde/Armitage Street; Via Federal,
Fishe, Jenkin Nord -> North Federal/Fishe/Jenkin Street; Via Whatley ->
Whatley Street; Vicolo Goode/Apple -> Goode/Apple Lane; Via Water -> Water
Street; Via River/Main/Crane Ovest -> West River/Main/Crane Street; Via
Church/College/Pickman/Washington Ovest/Est -> West/East ... Street; Viale
Miskatonic Ovest -> West Miskatonic Avenue; Strada Bad Water -> Bad Water
Road; Via Boundary/Lich/Powder Mill/Parsonage/French Hill -> Boundary/
Lich/Powder Mill/Parsonage/French Hill Street.

Edifici: il nome originale del catalogo (`arkham_catalog.py`, primo campo),
anche per i 4 rinominati in italiano ("Bottega di Hans Yodin, Mastro
Calzolaio" -> "Hans Yodin, Master Cobbler"; "Charles Browning - Master Gun
Smith" com'e' nell'originale). "Ingresso della Miskatonic University" ->
"Miskatonic University Entrance". "Il Cimitero della Citta' Vecchia" ->
"Olde Towne Cemetery". "citta' vecchia" nelle descrizioni -> "the old town".

Hub (nomi originali da `research/site_corpus/info_newbieprofs.txt`):
Sala Comune -> Miskatonic University - Common Room; Mortis & Carver ->
Mortis & Carver, Undertakers; Il Nido dei Profondi -> Nest of the Deep
Ones; Corridoio della Nave Madre Mi-Go -> Corridor of the Mi-Go
Mothership; Impianto di Riciclaggio -> Recycling Plant; Struttura di
Addestramento Primario -> Primary Training Facility; Camera Medica... ->
Training Center Medical Chamber; Tempio di Ulthar - La Fontana/Obitorio ->
Temple of Ulthar - The Fountain/Morgue; Dylath-Leen - Riformatorio
Minorile -> Dylath-Leen - Youth Reformatory; Riformatorio - Infermeria /
Camera Mortuaria -> Reformatory Sick Ward / Embalming Chamber; Sotto le
Radici -> Beneath the Roots; La Radura Aperta -> Open Glade; Sulla Cima
del Ceppo -> Atop the Tree Stump; Centro del Giardino a Cupola -> Center
of the Domed Garden.
Dubbi: "Universita' Miskatonic - Infermeria" -> "Miskatonic University -
Infirmary" (l'originale la chiama "Miskatonic University - Morgue", ma
l'italiano e la descrizione dicono infermeria); "Infermeria della Grande
Biblioteca" -> "Great Library Infirmary" (l'originale: solo "Infirmary").

Uscite non-direzione (nome inglese, alias): atrio -> entrance hall
(entrance); sala comune -> common room (common); infermeria -> infirmary;
obitorio -> morgue; taglie -> bounty office (office); impresa funebre ->
undertakers (funeral home); per gli edifici vedi `ALIAS_USCITE_EN` in
`rooms_arkham_edifici.py`. Evitati perche' sono comandi: `bounty`,
`gunsmith` (-> "gun shop"), `mission` (-> "st. toad's mission"), `home`
(-> "old folks' home").

NPC: il dottor Wilmarth -> Dr. Wilmarth; suor Agnese -> Sister Agnes;
padre Wojcik -> Father Wojcik; il pastore Asbury -> Pastor Asbury; il
reverendo Miller -> Reverend Miller; il rabbino Cohen -> Rabbi Cohen;
l'impiegato della gilda -> the guild clerk; Signora Dombrowski, la
locandiera -> Mrs. Dombrowski, the landlady; un topo enorme -> a giant rat.
Gli NPC ricevono come alias anche una parola sola ("usher", "priest",
"therapist"...).

Termini per il glossario: Scasso (skill pick_lock) -> Pick Lock;
oggetto di scena -> scenery detail (extra description, ED); terapeuta ->
therapist; albergatore -> hotelkeeper. "torcia" -> torch (come da
glossario; un agente aveva scritto "flashlight", corretto).

## Modifiche necessarie in file di altri incarichi

1. **`world/events.py` (comunicazione)**: `_esegui_dice` usa `trig["dice"]`
   e `npc.key`. Le voci dei trigger di Armitage ora hanno anche
   `"dice_en"`. Proposta:
   `testo = T(dice, trig.get("dice_en") or dice).format(attore=...)` e
   `npc.location.msg_contents(T('{npc} dice, "{testo}"', '{npc} says, "{testo}"'), mapping={"npc": npc, ...})`
   (o `N(npc)`), cosi' la battuta esce nella lingua di chi ascolta.
2. **`altri_mondi`** (`popola_scenografia_cairo.py`, `popola_scenografia_zoog.py`):
   per gli ED bilingui usare `aggiungi_ed(stanza, parole, T(it, en), parole_en)`.
   Nota lasciata anche nella cartella condivisa (`arkham-api-scenografia.md`).
3. **`typeclasses/objects.py` (sistema)**: nulla da fare, solo da sapere:
   i messaggi alla stanza di porte e luce usano `msg_contents(T(...),
   mapping={"attore": caller, "porta": uscita})`, che `msg_contents`
   rende destinatario per destinatario (l'uscita esce col suo nome
   inglese a chi gioca in inglese, tramite `get_display_name`).
4. **`world/costruisci_mondo.py` (staff)**: niente da cambiare;
   `rooms_newbie.allinea_inglese()` viene trovata da sola dalla fase
   "lingua inglese".
5. **Orari dei negozi** (`world/tempo.py`, sistema): restano le stringhe
   originali inglesi del catalogo ("9am-9pm", "Always Open"), che quindi
   escono in inglese anche a chi gioca in italiano. Non e' cosa mia.

## Errori dell'italiano notati (non corretti)

- `popola_alberghi.py`: "offre te alla menta" -> dovrebbe essere "tè".
- `rooms_arkham_edifici.py` (Macelleria Barlow): "Carcasse appese ad ganci
  di ferro" -> "appese a ganci".
- `popola_scenografia.py`: un agente segnala che in una voce del
  sommergibile (stanza 12) "sfatte come se nessuno le avesse mai toccate"
  e' un po' contraddittorio; tradotto alla lettera.
