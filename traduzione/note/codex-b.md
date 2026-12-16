# Note della sottosessione `codex-b`

Il Codex inglese, seconda parte: capitoli 05–08 tradotti in
`codex/en/capitoli/`. Il PDF lo compila `codex-a` (`codex/en/build.sh`).

| Capitolo italiano | Capitolo inglese |
|---|---|
| `05_economia_societa.md` | `05_economy_society.md` — *Economy, Societies and Groups* |
| `06_mondo_luoghi.md` | `06_world_places.md` — *The World and Its Places* |
| `07_comunicazione_speciali.md` | `07_communication_special.md` — *Communication and Special Systems* |
| `08_staff_building.md` | `08_staff_building.md` — *Appendix: Tools for Staff and Builders* |

## Criteri

- Nei blocchi di comandi l'italiano mostrava `comando / alias_italiano`:
  in inglese resta solo il comando inglese.
- Le citazioni del sito originale (già in inglese) restano identiche.
- Identificatori del codice (`db.dollari`, `db.banca`, percorsi) invariati.
- I messaggi di gioco citati sono tradotti in modo naturale: vanno
  riallineati ai testi definitivi (vedi sotto).

## Termini scelti (italiano → inglese)

### Capitolo 05

| Italiano | Inglese | Fonte / perché |
|---|---|---|
| Furto (skill) | Steal | chiave `steal` in `skills.py` |
| Forgiatura | Forging | chiave `forging` |
| Esplosivi, Chimica | Explosives, Chemistry | chiavi `explosives`, `chemistry` |
| Addomesticamento | Tame | chiave `tame` |
| Reclutare | Recruit | chiave `recruit` |
| Contrattazione | Haggle | chiave `haggle` |
| Fucina di Chorl | Chorl's Forge | analogia con "Maro" della fonte |
| Riformatorio (Minorile) di Dylath-Leen | the Dylath-Leen Youth Reformatory | `research/site_corpus` ("reformatory") |
| Nave madre dei Mi-Go | the Mi-Go Mothership | corpus ("Mothership of the Mi-Go Expeditionary Force") |
| addestramento a Yuggoth | the Training Facility on Yuggoth | |
| Biblioteca Yithiana | the Great Library of the Yithians | glossario |
| Loggia Massonica di Arkham | Arkham Masonic Lodge | `societies_list.txt` |
| Ordine Esoterico di Dagon | Esoteric Order of Dagon | idem |
| Squarciatori del Velo | Renders of the Veil | idem |
| Arcanuum di Ulthar | Ulthar Arcanuum | idem |
| Guerrieri della Luce | Warriors of Light | idem |
| ranghi: invitato, membro, consiglio, leader | invited, member, council, leader | |
| armadietto deposita/preleva | `locker store` / `locker retrieve` | sottocomandi già inglesi |
| condizione (dell'equipaggiamento) | condition | |
| degrado | wear and tear | |
| Bestie Lunari | Moon-beasts | Lovecraft |

### Capitolo 06

| Italiano | Inglese | Fonte / perché |
|---|---|---|
| Moli Passeggeri di Arkham | Arkham Passenger Docks | `arkham_catalog.py` |
| edifici, indirizzi e orari di Arkham | nomi originali del catalogo ("250 West College Street", "Olde Towne Cemetery", "Always Open"...) | `arkham_catalog.py` |
| Via Derby Est/Ovest, Vicolo Goode | East/West Derby Street, Goode Lane | catalogo, `rooms_arkham.py` |
| Arkham Nord / Sud | North Arkham / South Arkham | |
| Sala Comune della Miskatonic | Miskatonic University Common Room | `info_newbieprofs.txt` |
| I Moli sul Nilo | the Docks (of Cairo) | `guides_cairo.txt` |
| Le Porte della Città, La Cittadella Britannica, La Strada Rialzata, La Grande Moschea | The City Gates, The British Citadel, The Causeway, The Great Mosque | idem |
| Armeria di Abdul | Abdul's Armoury | originale, grafia britannica conservata come nome proprio |
| Fucina di Maro / di Chorl | Maro's Forge / Chorl's Forge | |
| La Piazza con la Fontana | The Fountain Square | |
| Tempio di Ulthar - La Fontana / Obitorio | Temple of Ulthar – The Fountain / Morgue | `info_newbieprofs.txt` |
| il saggio Barzai, gli Dei della Terra | Barzai the Wise, the Gods of Earth | Lovecraft |
| Il Crocevia delle Dreamlands | The Dreamlands Crossroads | mio |
| Il Margine del Bosco Incantato, Lungo il Fiume Skai | The Edge of the Enchanted Wood, Along the River Skai | |
| Ufficio della Gilda dei Cacciatori di Taglie | Bounty Hunters Guild Office (Bounty Office) | `helps/bounty.txt` |
| luoghi di Zoog Village | The North Gate, The Tree of Souls, The High Temple, The Chamber of Elders, Slorril's Home, Jhilorin's Burrow, Durnith's Log, At Goryth's, The Gem Cavern, The Zoog Storehouse, Open Glade, Atop the Tree Stump, Beneath the Roots | chiavi di `rooms_zoogvillage.py`, `info_newbieprofs.txt`; "Zoog Storehouse" è mio (chiave italiana `deposito`) |
| luoghi dello U-29 | Portside of the U-29, Cramped Torpedo Tube Bow... | docstring di `rooms_submarine.py` |
| Barriera del Diavolo, Padre Dagon, Madre Hydra | Devil Reef, Father Dagon, Mother Hydra | Lovecraft |
| luoghi delle aree non umane (Pozzo Cieco, Volta dei Cilindri, Cava Esterna, Archivi delle Ere, Banco dei Curatori...) | Blind Pit, Vault of Cylinders, Outer Quarry, Archives of the Ages, Curators' Counter... | nomi di design, nessun originale |
| il più vecchio dei Vecchi | the eldest of the Elders | evitato "Old Ones" |
| Il Crocevia, Parola di Richiamo, Ancora Psichica | Crossroads, Word of Recall, Psychic Anchor | chiavi di `spells.py` |
| uscite "nave", "largo" | "ship", "offshore" | mie: il codice non ha ancora i nomi inglesi |

### Capitolo 07

| Italiano | Inglese | Fonte / perché |
|---|---|---|
| canali GOSSIP, INVESTIGATORTALK, HERO, REMTALK, IMMTALK, QUESTION/ANSWER, MUSIC, CHAT | invariati | `cthulhu_canali.py`, `helps/ooc.txt` |
| fuori personaggio | out of character (OOC) | |
| emote sociale | social emote | |
| categorie dei social Neutro/Amichevole/Ostile/Sessuale | Neutral/Friendly/Hostile/Sexual | `info_socials.txt` |
| pietà | piety | `helps/piety.txt` |
| Colui-che-è-la-Porta (Yog-Sothoth) | The Gate and the Key | Lovecraft |
| La Capra Nera dei Boschi dai Mille Cuccioli | The Black Goat of the Woods with a Thousand Young | Lovecraft |
| veicolo (NPC posseduto dagli Yithiani) | vessel | `helps/yith*` |
| Vudù, Consacra Bambola, bambola vuota, ciocca di capelli | Voodoo, Consecrate Doll, blank doll, lock of hair | chiavi di `skills.py`/`spells.py` |
| Insegnamento, Sapienza Arcana, Scasso, Identificare, Crea Statuetta, Cammino Astrale | Teach, Lore, Pick Lock, Identify, Create Figurine, Astral Walk | chiavi |

### Capitolo 08

| Italiano | Inglese | Fonte / perché |
|---|---|---|
| Appendice: Strumenti per Staff e Builder | Appendix: Tools for Staff and Builders | titolo del file |
| Builder / Admin / Developer, flag admin/builder/enforcer/questor | invariati | Evennia, `immhelp_commands.txt` |
| gradi degli Immortali | Hero, Creator, Lesser God, God, Greater God, Implementor | fonte |
| `costruiscimondo` | `costruiscimondo` ("build world") | nessuna chiave inglese nel codice |
| battito (controllo) | heartbeat (check) | |
| NPC di servizio, intoccabile | service NPCs, untouchable | |
| istruttore, terapeuta, albergatore, impiegato dell'Ufficio Taglie | trainer, therapist, innkeeper, Bounty Office clerk | |
| NPC di ambientazione | ambient NPCs | |
| hub di nascita / newbie | birth hubs / newbie hubs | |
| Riformatorio: Infermeria, Camera Mortuaria | Reformatory Sick Ward, Reformatory Embalming Chamber | `info_newbieprofs.txt` |
| Commissariato, Via Federal Nord | Police Station, North Federal Street | `arkham_catalog.py` |
| tiro salvezza | saving roll | come `codex-a` |
| Spezza Maledizione, Dissolvi Magie | Remove Curse, Dispel Magic | chiavi `remove_curse`, `dispel_magic` (i nomi italiani del Codex non corrispondono a quelli del codice) |
| Presa Folgorante, Lama della Furia, Passo Leggero, Falò Magico, Sommossa... | Shocking Grasp, Blade of Fury, Step Lightly, Magical Campfire, Cause Riot... | chiavi di `spells.py` |

**Aggiunta al capitolo 08**: la sottosezione *English names and
descriptions* (dopo la tabella delle stanze e delle uscite) spiega
`nome_en`/`desc_en`, il ripiego sull'italiano, il nome inglese come alias,
l'allineamento di `costruiscimondo`. Al posto del comando c'è
`<!-- DA ALLINEARE: comando /en -->`; nell'attesa mostra `@set here/nome_en`,
`@set here/desc_en` e `@alias spada = sword` (il `@set` del progetto non crea
l'alias inglese).

## Da riallineare ai testi del gioco

- Cap. 05, EXCHANGE: l'esempio inglese è `exchange 50 dollars gold`. Il
  comando oggi confronta con `NOMI_VALUTE` (nomi italiani): l'incarico
  `economia` deve far accettare anche `dollars`, `gold`, `crowns`,
  `copper` (regola 3.6). Se sceglie altri nomi, correggere l'esempio.
- Cap. 05, gli slot dell'equipaggiamento (weapon, shield, head, body,
  hands, legs, feet, amulet): controllare i nomi inglesi definitivi
  scelti da `economia` in `equipment.py`.
- Cap. 05, RECRUIT: i seguaci citati (a stray dog, a beggar, a half-wild
  cat, an aimless sailor) e "a huge rat" per TAME vanno allineati ai nomi
  inglesi dati da `altri_mondi`/`arkham`.
- Cap. 06, `ALLOGGIA`: `commands/cthulhu_inn.py` ha chiave e alias solo
  italiani (`alloggia`, `affittacamera`). Il testo inglese dice ancora
  `ALLOGGIA`: serve un nome inglese (proposta: `LODGE` o `RENT`, incarico
  `economia`), poi si corregge il capitolo.
- Cap. 06, uscite "nave" → "ship" e "largo" → "offshore": da allineare ai
  nomi che daranno `arkham`/`altri_mondi`.
- Cap. 06, nomi di Zoog Village, U-29 e aree non umane: allineare ai
  `nome_en` dei costruttori di zona (`altri_mondi`).
- Cap. 06, sezione "Translation conventions": descrive le regole della
  versione italiana (Street → Via); tradotta presentandola come tale.
  Il referente può preferire riscriverla.
- Cap. 07, la risposta di `help <social>` ("emote sociale: <nome>",
  `cthulhu_socials.py:33`) è resa "social emote: <name>".
- Cap. 07, le descrizioni delle sette divinità sono tradotte
  dall'italiano: `worship.py` (incarico `magia`) non ha ancora testi inglesi.
- Cap. 08, marcatore `<!-- DA ALLINEARE: comando /en -->`: sostituire il
  blocco `@set .../nome_en` con il comando dell'incarico `staff`.
- Cap. 08, `@tunnel` accetta solo abbreviazioni italiane (n, ne, e, se, s,
  so, o, no, su, giu, de, fu): un builder inglese che scrive `@tunnel w`
  riceve un errore. Il capitolo non elenca le abbreviazioni; se `staff`
  aggiunge w/sw/nw/d/in/out, si possono citare.
- Cap. 08, la riga di log del battito resta italiana (è il log reale), con
  la traduzione sotto. La battuta di Armitage "No violence in the reading
  room" va allineata a `npcs_newbie.py:56`.
- Capitoli 05–08: i percorsi `/data/claude/CthulhuMud/...` sono copiati
  dall'italiano così come sono (forse vecchi anche lì).
