# The World and Its Places

## Overview of the world

The game world is set in the 1920s. To date, the zones actually built in the game (real rooms, not just reference material) are the following:

- **Arkham**, Massachusetts — the university town of the Miskatonic: a grid of 36 streets and its **73 cataloged buildings** (shops, municipal buildings, places of worship, banks, hotels, outdoor locations and more), all built and connected. Source: `world/arkham_catalog.py`, official guide *cthulhumud.com/guides_arkham* (surveyed September 2026).
- **Cairo** — 12 city areas plus the 7 shops of the Bazaar, reachable from Arkham by ship from the Passenger Docks. Source: `world/rooms_cairo.py`, official guide *guides_cairo*.
- **The Dreamlands** — the dream dimension, comprising:
  - **Ulthar**, the city of cats (5 streets, the fountain square, the temple, Maro's Forge);
  - **Zoog Village**, the village of the Zoogs in the Enchanted Wood (19 named locations);
  - a **regional network** of paths linking the two zones and a stretch of Dylath-Leen (the crossroads, the paths toward Ulthar/the Wood/the River Skai, and two waypoints - Nir and Hatheg - named but not yet explorable).
- **The wreck of the U-29** ("Nightmare Submarine"), a small self-contained dungeon of 23 rooms off the coast of Arkham, plus the open sea you reach it from.
- **The Bounty Hunters Guild Office** in Dylath-Leen.

To these are added four **non-human starting areas** — the Deep Ones' Y'ha-nthlei, the Mi-Go Mothership, the Training Facility on Yuggoth and the Great Library of the Yithians — described further below in their own section. Unlike Arkham, Cairo, Ulthar, Zoog Village and the submarine, the original site publishes no map at all for these four: they are therefore a **design choice of this port**, built directly on Lovecraft's stories.

Arkham itself also contains the RECALL/RESPAWN/MORGUE hub of the university profession (Miskatonic University Common Room / campus Infirmary / Mortis & Carver): unlike the four hubs above, here the area is fully integrated into the city proper, not an isolated room.

## Arkham

Arkham is the most detailed zone in the game: the official guide catalogs **73 buildings with exact addresses**, all translated and built (`world/arkham_catalog.py`, confirmed: `assert len(ARKHAM_BUILDINGS) == 73`). The source specifies: *"Almost all the streets in Arkham run north/south or east/west. For the streets that run north/south, the Miskatonic River serves as the dividing point between north and south [...] For streets that run east/west, the dividing line is Garrison Street"* — the city's street-numbering convention.

### Translation conventions (design choice)

- The proper names of the streets (Derby, Curwen, Hyde, Armitage, Garrison, Peabody, Federal, Fishe, Marsh, Whatley, Water, Goode, Apple, West, Jenkin, River, Main, Church, Crane, Boundary, Bad Water, Lich, Powder Mill, Parsonage, French Hill, College, Pickman, Miskatonic, Washington) are left unchanged: many are direct Lovecraftian literary references (Curwen from *The Case of Charles Dexter Ward*, Armitage and Whatley from *The Dunwich Horror*, Pickman from *Pickman's Model*).
- In the Italian version, the generic street suffix is Italianized: Street → Via, Avenue → Viale, Road → Strada, Lane → Vicolo. The English version uses the original names as they are.
- The personal names in business names (Giovanni, Hans Yodin, Margaret, Marvin, McHugh, Dombrowski...) are left unchanged; in the Italian version only the descriptive part of the name is translated.
- Opening hours are kept as the original English string (e.g. "9am-9pm", "Always Open"), then interpreted by the actual hours engine (see further below, §6).

### The street grid (design choice)

The agreed scheme is "one room per street": every named street becomes a single walkable room. Where the catalog shows buildings on both sides of a reference line (Garrison Street for East/West, the Miskatonic River for North/South), the street is split into two rooms (e.g. "East Derby Street" and "West Derby Street"). The result, reconstructed by analyzing the catalog (`world/rooms_arkham.py`):

- **16 one-sided streets**: Armitage (W), Bad Water Road (S), Boundary (S), Crane (W), Curwen (W), Federal (N), Fishe (N), French Hill (S), Hyde (W), Jenkin (N), Lich (E), Main (W), Miskatonic Avenue (W), Parsonage (S), Powder Mill (S), River (W).
- **8 two-sided streets** (16 rooms): Church, College, Derby, Garrison, Peabody Avenue, Pickman, Washington, West Street.
- **4 pure connector streets** with no cataloged businesses, but needed to keep the grid walkable: Whatley, Goode Lane, Apple Lane, Water Street.

Total: **36 street rooms**. The three streets that cross the river by bridge — Garrison, Peabody Avenue, West Street (the only ones to which the catalog assigns addresses both North and South) — form the backbone that holds North Arkham and South Arkham together, consistent with the three bridges visible on the official maps (*arkham.gif* / *arkham-new.jpg*). The internal layout of the streets (which street borders which) is a reasonable reconstruction based on the catalog and on inspection of the maps, not a block-by-block topology attested by the source.

Each building is a single room reached by a dedicated exit from the street, with an "out" exit leading back (`world/rooms_arkham_edifici.py`).

### Municipal buildings (7)

| Name | Address | Notes |
|---|---|---|
| City Courthouse | 250 West College Street | Seat of the city's justice. |
| City Hall | 1000 South West Street | The most imposing building in the old town, with a copper dome. |
| Fire Department | 200 South Garrison Street | Fire engines and the firemen's dormitories. |
| Miskatonic Regional Medical Center | 850 South West Street | The city hospital. |
| Miskatonic University (entrance) | 450 West Church Street | Main gate of the campus; it is also the RECALL/RESPAWN hub of the university profession (Common Room / campus Infirmary). |
| Police Station | 201 South Peabody Avenue | Headquarters of the city police. |
| U.S. Post Office | 1012 West Church Street | Post office boxes and counters. |

Inside and beneath the campus there are also four rooms of the investigation *The Harlow Case* (chapter *Getting Started*): the **dormitory** and the **cellars**, from the entrance, then the **tunnels** and the **walled chamber**. The cellars stay locked until the night porter, Ezra Pym, trusts you; cellars and tunnels are always dark.

Three places open only to those who follow the investigation *Tomorrow's Obituary*: the **composing room** below the Arkham Observer, the **printer's grave** behind the hedge of Olde Towne Cemetery and **Tobias Reed's room** in Dombrowski's Boarding House. Two more open with *The Dead Frequency*: the **control room** of WHPL Radio and, up the ladder, the **roof**. *The Sleeper* opens the **residents' hallway** and **room nine** of the Home for the Elderly, and the same two places as seen in a dream.

### Clothing shops (6)

| Name | Address | Hours |
|---|---|---|
| Arkham Bridal Boutique | 302 West River Street | 11am–10pm |
| Giovanni's Clothing for Men | 780 North West Street | 10am–9pm |
| Hans Yodin, Master Cobbler | 215 North Fishe Street | 9am–10pm |
| Miss Ann's Fashions for Ladies | 319 West Church Street | 9am–9pm |
| V. Carrington, Expert Milliner | 707 West Main Street | 9am–9pm |
| Watkins' Formal Wear | 242 West River Street | 9am–9pm |

### Food and nightlife (6)

| Name | Address | Hours |
|---|---|---|
| Arkham Fish Market | 362 West Derby Street | Always Open |
| Barlow's Butcher Shop | 461 West Church Street | 9am–10pm |
| Black Dahlia Jazz Club | 279 North Jenkin Street | Not specified (a nightclub, said to hold "much more than just bootlegging") |
| The Blue Ballroom | 719 West Washington Street | 8pm–4am |
| The Cat and Fiddle Pub | 224 East Derby Street | 11am–Midnight |
| Dover's Groceries | 577 West Church Street | 6am–10pm |

### Other shops (23)

| Name | Address | Hours |
|---|---|---|
| Arkham Leatherworks | 486 West College Street | Noon–Midnight |
| Arkham Medical Supplies | 494 East Derby Street | 9am–10pm |
| Burns Agricultural Goods | 843 West Main Street | 6am–Midnight |
| Carla's Collectibles | 673 South West Street | 6am–7pm |
| Charles Browning - Master Gun Smith | 650 South Garrison Street | 9am–Midnight |
| Clarke and Sons Quality Furniture | 215 West Hyde Street | 8am–10pm |
| Eddie's Bike Emporium | 690 South Peabody Street | 8am–7pm |
| Garrick's Knick-knacks | 245 West Crane Street | Always Open |
| Jamison's Hunting Supplies | 867 South Boundary Street | 8am–7pm |
| Janson Family Hardware and Supplies | 242 West Derby Street | 8am–10pm |
| Harold Wingham - Master Shipwright | 132 South French Hill Street | 10am–8pm |
| Heaple's Toys and Games | 485 West Washington Street | 10am–7pm |
| Margaret's Curio Shop | 394 West Curwen Street | 9am–10pm |
| Marvin's Tattoo Parlor | 203 North Fishe Street | Always Open |
| McHugh's Antiques | 898 West Church Street | Always Open |
| McNally Motor Vehicles | 412 South Peabody Street | 8am–7pm |
| Peabody Pets | 218 South Peabody Avenue | Always Open |
| Prentice's Books and Tomes | 656 West Derby Street | 8am–7pm |
| Prescott's Gem Shop | 207 East Washington Street | 7am–8pm |
| Prince's Jewelry Galleria | 490 West River Street | 9am–6pm |
| Salter's Antiques | 760 West Derby Street | 8am–10pm |
| Strausberg's Fine Tobacco Shop | 295 West Armitage Street | 8am–11pm |
| Zimmerman Luggage Shop | 373 West Armitage Street | 8am–10pm |

### Places of worship (7 denominations)

| Name | Address |
|---|---|
| Asbury Methodist-Episcopal Church | 401 South Boundary Street |
| The Convent of St. Teresa | 1472 South West Street |
| First Baptist Church of Arkham | 207 East Church Street |
| Miskatonic Synagogue | 247 West Church Street |
| St. Genisius' Basilica | 700 South Parsonage Street |
| St. Stanislaus' Church | 600 East Derby Street |
| St. Toad's Mission | 362 North Federal Street |

None of the seven has opening hours given by the source: they can always be visited.

### Banks (2)

| Name | Address | Notes |
|---|---|---|
| First Bank of Arkham | 425 East College Street | The city bank. |
| Second Bank of Arkham | 450 West Church Street | Located *inside* the Miskatonic University campus, used mostly by faculty and students. |

### Hotels (3, plus 1 in Cairo)

| Name | Address |
|---|---|
| Dombrowski's Boarding House | 667 East Pickman Street |
| The Grand Hotel of Arkham | 452 North Jenkin Street |
| Miskatonic Hotel | 742 West Pickman Street |

Each of the game's four hotels (the three in Arkham plus the Anubis Hotel in Cairo) houses a setting NPC innkeeper (with no inventory for sale: the source describes no actual trade in hotels), and the `LODGE` command (`ALLOGGIA` in Italian, `commands/cthulhu_inn.py`) lets you rent a room — a design mechanic built to give the hotel buildings a concrete use, in the absence of a detailed mechanical description in the source.

### Outdoor locations (3)

| Name | Address |
|---|---|
| Arkham Municipal Park | 1200 South Garrison Street |
| Assyrian Gardens | 643 South Powder Mill Street |
| Olde Towne Cemetery | 431 East Lich Street |

### Other locations (16)

| Name | Address | Notes |
|---|---|---|
| Arkham Community Theatre | 396 North Garrison Street | Touring productions and school plays. |
| The Arkham Historical Society | 759 West Church Street | Colonial documents and portraits. |
| Arkham Home for the Elderly | 359 East Derby Street | A home for the aged. |
| Arkham Institute of Art | 869 West Washington Street | The city gallery. |
| Arkham Museum of History | 550 West College Street | Colonial and maritime relics. |
| Arkham Observatory | 268 West Miskatonic Avenue | The university telescope. |
| The Arkham Observer | 209 East College Street | The city newspaper. |
| Arkham Passenger Docks | 800 South French Hill Street | Boarding point for Cairo (the "ship" exit) and for the wreck of the submarine (the "offshore" exit). |
| Arkham Pugilists' Club | 723 North West Street | A boxing gym. |
| Arkham Society of Skeptical Minds | 332 West College Street | A club of anti-occult rationalists. |
| Arkham Town Auction Hall | 193 South Bad Water Road | Auctions of goods, often of "insistent" provenance. |
| Arkham Train Station | 400 West Armitage Street | Connections to Boston and Providence. |
| Mortis & Carver, Undertakers | 647 East Lich Street | Reuses the MORGUE room already created for the university hub: not duplicated, just connected to the street. |
| Old Guild Hall | 339 West Main Street | Once the seat of the craft guilds. |
| Pearson and Sons' Christmas Grotto | 523 North Garrison Street | A seasonal shop, decked out all year round. |
| WHPL Arkham Radio | 722 North Peabody Avenue | The city radio station. |

**Verified total: 7 + 6 + 6 + 23 + 7 + 2 + 3 + 3 + 16 = 73/73**, all built (`world/rooms_arkham_edifici.py:crea_tutti_edifici()`).

### The building doors

Since 17 December 2026 (the user's decision, audit of 15 December, CMB-31) four buildings have a **real door** between the inside and the street, those where the source or the room description names one: **Miskatonic University** (*"when you leave Miskatonic U. from the northern door"*, `guides_avoidstarving.txt`; the gate of the main entrance), the **Miskatonic Synagogue** (the carved wooden doorway), **Barlow's Butcher Shop** (the carcasses sway "every time the door opens") and **Harold Wingham's shop** (the smell "right at the door"). The bank vault door and the hospital's unmarked door are scenery, not exits; the city gates of Cairo and the gate of Zoog Village are not buildings: they stay open passages.

The doors have **no locks and no keys**: you open and close them with `OPEN` and `CLOSE` and a direction (`close out`, `open university`), on both sides at once. They are born **open**: they are shops and public places, and the university's is every new character's way into the city. A closed door **opens again on its own after five minutes** (`SECONDI_PORTA_CHIUSA`, adjustable from the admin panel; like the doors of an area at reset in the MUDs of the source's family), even after a restart: so nobody, player or wandering monster, stays shut out or in for good. `LOOK` marks closed doors in the list of exits: *"out (closed)"*. Whoever walks into a closed door reads *"The front door is closed (OPEN out to open it)"*. Wandering monsters, madness, FOLLOW and fleeing do not go through closed doors; a monster that has left its zone goes back on its own anyway (not through exits), and all four doors are inside the Arkham zone (streets and buildings). COSTRUISCIMONDO places them (`world/porte.py:metti_porte_degli_edifici`).

## Cairo

Cairo is reconstructed from the official text guide (*cthulhumud.com/guides_cairo*), not from a visual map (that one, *cairo.gif*, was never found during research): *"Cairo is divided into 4 main areas: The Docks, The Bazaar, The Administrative Area, The Residential Area, The Slums."* Unlike Arkham, the source speaks of **areas**, not of individual buildings with addresses: the achievable fidelity is therefore at the district level (a single room per area), with the exception of the Bazaar, which the guide explicitly lists with 7 named businesses.

### The city areas (12)

| Area | Description/function |
|---|---|
| **The Cairo Bazaar** | The bustling heart of the city, crowded with vendors and merchants; home to the 7 shops listed below. |
| The Docks | Terminus for local fishing and for vessels bound for America and England, on the banks of the Nile — it is the link to Arkham. |
| The City Gates | The northern boundary, toward the Giza Plateau. |
| The Pyramids of Giza | North of the city, on the Giza Plateau (reached through the Gates). |
| The Sphinx | Southeast of the Pyramids. |
| The Administrative Area | The Khedive's colonial offices. |
| The British Citadel | Headquarters of the Khedive's forces, east of the city. |
| Northeast Residential Area | Houses of wealthy merchants and traders. |
| Southeast Residential Area | A similar, quieter district of officials and small property owners. |
| The Slums | To the southwest, the poorest districts; home to a Coptic mission. |
| The Causeway | A raised road heading south, beyond the city limits. |
| The Great Mosque | At the end of the Causeway; the call to prayer echoes there five times a day. |

### The 7 shops of the Bazaar

All confirmed by name in the official guide (*"Notable merchants include..."*); the stock they sell is this port's own design.

| Shop | What it sells |
|---|---|
| Anubis Hotel | Lodging (no merchant: the same design choice as the Arkham hotels). |
| Cloth Merchant | Egyptian linen. |
| Farmers' Stall | Fresh fruit and vegetables (dates, pomegranates, lentils, figs, spices, lemons, chickpeas). |
| Abdul's Armory | Sabers, daggers, shields, spears, soldiers' breastplates. |
| Winemaker's Shop | Local wines and beers. |
| Falcon Armory | Modern European firearms (pistols, rifles, ammunition). |
| Bazaar Bakery | Fresh-baked bread and honey sweets. |

### Getting there

Cairo is connected to Arkham by ship, consistent with the official guide (*"vessels traveling to America and England"*): from the Arkham Passenger Docks, the **"ship"** exit leads to "On the Open Sea" (a transit room representing weeks of sailing), from which you continue on to the Docks of Cairo, and vice versa. The intermediate room and the two exact connection points are a design choice; the sea link between Egypt and America itself is confirmed by the source.

## The Dreamlands

The Dreamlands are the Lovecraftian dream dimension. The source describes them thus (*helps/dreamlands.txt*): *"The Dreamlands are a separate reality from Earth with slightly different laws of physics and existence, rumored to have been formed from the collective unconscious dreams of humanity."*

### Getting in: the DREAM command

The in-game command is `DREAM` — a minor departure from the literal syntax of the source (`DREAM WALK` / `DREAM AWAKEN`, cited in *helps/dreaming.txt*), never explicitly discussed with the commissioner and left as is so as not to break usage already established in the port.

Success depends on the **Dreaming** skill and the **Wisdom** attribute — confirmed by the source: *"attempts to make this journey become easier as a character's rating in this skill increases [...] This skill is modified by the WISDOM attribute"* — and on the character's **Sanity**: the more strained the mind, the more easily one slips into dream, in keeping with the port's cosmic-horror spirit. The exact formula (`commands/cthulhu_dream.py`) is a design choice:

```
chance = 15 + dreaming_rating × 0.4 + wisdom × 0.5 + (100 − sanity_percent) × 0.3
```

with a +20 bonus if the character is under the effect of the **Trance** spell (which, according to the source, *"improves a character's dreaming ability"*), and a cap between 5% and 95%.

**The risk of nightmare.** The source is explicit: *"characters who attempt to travel in their dreams without developing this skill will often find themselves trapped in terrible nightmares that can be both dangerous and deadly."* Anyone who tries to dream without any rating in the Dreaming skill and fails the roll risks (a 25% chance — a value not specified by the source, a design choice) being trapped in a nightmare: a loss of Sanity (5–15 points) and a temporary state of fear, before being cast into the Dreamlands all the same.

**The destination depends on where you fall asleep.** Confirmed by the source: *"Dream walking from different locations will often result in traveling to different destinations."* The port implements this with a map (partial, limited to the zones already built) between the starting zone in the real world and the point of entry into the Dreamlands: whoever falls asleep in a zone associated with Ulthar lands on the path toward Ulthar, whoever does so in a zone associated with Zoog Village lands at the edge of the Enchanted Wood, whoever does so in Dylath-Leen lands along the River Skai; everyone else lands at the Dreamlands Crossroads, the central junction.

**Skill fluctuation.** The source adds: *"a character's rating in various skills may fluctuate up or down while traveling between worlds."* The source gives no formula: the port randomly shifts 2 skills the character already has (rating > 0) by a value between −2 and +3, never below zero.

### Getting out: the WAKE command

`WAKE` brings the character back from the Dreamlands to their own RECALL room in the real world. The exception is the dream of the investigation *The Sleeper*, from which you wake in the room where you fell asleep. It also works on another character asleep in the Dreamlands, fixing a real bug in the first implementation (the waking logic lived only inside the automatic wake-up). Outside the Dreamlands, `WAKE` with no target instead means getting back on your feet (it is part of the REST/SLEEP/STAND system; see the chapter on movement and position). Neither `DREAM` nor `WAKE` from the Dreamlands can be used in the middle of a fight (since 16 December 2026: they were a free escape and a recall from anywhere in the world).

**Dying in the Dreamlands.** The port introduces no special rule: the game's standard death behavior (the corpse stays where you die, respawn always brings you back to your own RESPAWN room in the real world) already produces the desired effect naturally — dying in a dream leaves your corpse and belongings in the Dreamlands, out of reach until you dream your way back there.

**Anchoring.** Anyone who wants to return to a precise spot in the Dreamlands (or in the real world) without leaving it to chance can use the **Psychic Anchor** spell (which marks a place) and **Word of Recall** (which opens a passage to it): the mechanical details of these spells are covered in the chapter on magic.

### Ulthar, the City of Cats

Confirmed by the source (*helps/ulthar.txt*): *"The city rests in the magical realm of the Dreamlands, standing atop a tall hill on the banks of the River Skai. It is the largest city in the Kingdom of Skai [...] its extremely large population of cats, who lie under the protection of Bast, the Patron Goddess of Ulthar."*

The street plan is reconstructed from the official map (*ulthar.jpg*): a walled city with five streets around a central square with a fountain, dominated by a great red-roofed temple.

| Street/Place | Notes |
|---|---|
| Hatheg Way | The northern street; connection point with the regional path toward the Dreamlands crossroads. |
| Barzai Street | Named after Barzai the Wise (mentioned in Lovecraft's *The Other Gods*), who climbed too high to ever return. |
| Xarnes Street | The eastern commercial street; Maro's Forge opens onto it. |
| Atal Way | Named after Barzai's companion, the only one who came back to tell what lies beyond the forbidden peaks. |
| Calico Cross | The southern street, crowded with calico cats at dusk; the temple looms over it to the north. |
| The Fountain Square | The central hub; it coincides with the RECALL/RESPAWN room of the newbie hub (Temple of Ulthar – The Fountain). |
| The Great Temple of Ulthar | The temple interior, between the square and the crypt below. |
| The crypt | Coincides with the MORGUE room of the newbie hub (Temple of Ulthar – Morgue). |
| Maro's Forge | The workshop of Maro the blacksmith, with an anvil for forging without the Greater Creation spell — confirmed by the source (*guides_forging.txt*/*guides_better.txt*) as the actual home of this mechanic, even though it is not among the streets drawn on the original map (added as a side shop on Xarnes Street). |

The names Barzai and Atal are no accident: both are Lovecraftian characters tied to the cult of cats and to the Gods of Earth right in Ulthar. The exact layout of the connections between the streets (which borders which, beyond the central hub) is a reconstruction by the port, not attested building by building by the source.

### Zoog Village

Reconstructed from the official site map (*new_zoogville.gif*, credited to "Aemilia"), the village is the starting point of the newbie professions tied to the Zoog race (Mageling and Zephyr). The original map is a dense grid with many generic, unnamed cells; the port faithfully keeps all **19 named locations** legible on the map, connected in a leaner structure than the original cell-by-cell grid (the same reasoned simplification already used for Arkham and the submarine):

| Location | Function |
|---|---|
| The North Gate | Entrance to the village; connected to the regional path toward the Crossroads. |
| In the Pond / The Cozy Pond | Common areas, glades and ponds. |
| The Tree of Souls | A place of offerings for kin lost in the dream. |
| The High Temple | The village temple. |
| The Chamber of Elders | Where the community makes its decisions. |
| Slorril's Home / Jhilorin's Burrow / Durnith's Log / At Goryth's | Private dwellings of named Zoogs (Slorril, Jhilorin, Durnith, Goryth). |
| Thussis's Shop, Klorl's Shop, Flaerr's Shop, Silaer's Bakery, Chorl's Forge, The Gem Cavern | The 6 commercial locations, each with a Zoog merchant and themed stock (mushrooms and healing roots at Klorl's, amulets and trinkets at Thussis's, repairs at Flaerr's, dream sweets at Silaer's, miniature blades at Chorl's, dream crystals at the Gem Cavern). |
| In the Fungus | The solitary dwelling of Hok, who "talks to the mushrooms". |
| The Zoog Storehouse | Kept by Merith. |
| The Empty House | Deliberately uninhabited and without NPCs — its own description ("no Zoog will readily admit to knowing where it leads") means it to be unsettling, not forgotten; its burrow (zoogtunnel) vanishes into the dark without, for now, leading anywhere. |

"Open Glade" and "Tree Stump" on the original map correspond to the names already used for the newbie hub's RESPAWN ("Open Glade") and MORGUE ("Atop the Tree Stump") rooms: not duplicated, just hooked into the new structure. "Beneath the Roots" (RECALL) does not correspond to a specific cell on the map and was placed next to the other private burrows — a design choice.

### The regional network and Dylath-Leen

The territory linking the Dreamlands zones is reconstructed from the official regional map (*dlands1.jpg*, credited to "Ithaqua"), drawn in a stylized runic font far harder to read with certainty than the other maps. The port keeps only the names read with reasonable confidence:

- **The Dreamlands Crossroads** — the central junction, the default landing point for anyone who dreams without a dedicated entrance.
- **The Path to Ulthar** — toward the walls of Ulthar (Hatheg Way).
- **The Edge of the Enchanted Wood** — toward the North Gate of Zoog Village.
- **Along the River Skai** — heading south, toward Dylath-Leen "of the black basalt towers".
- **Near Nir** and **Near Hatheg** — named waypoints (confirmed by Lovecraft's canon and by the map), but **not yet explorable towns**: they remain marked as a declared gap, not built.

**Dylath-Leen** already has a complete newbie hub (the Youth Reformatory with RECALL/RESPAWN/MORGUE) connected to the regional road network and to the **Bounty Hunters Guild Office** (see below), but the rest of the city has not been built: the same approach of explicit deferral used for Nir and Hatheg.

## Other places

### The wreck of the U-29 ("Nightmare Submarine")

A small self-contained dungeon reconstructed from the official map (*submarine.gif*, credited to "Morgan"): a Great War U-boat sunk off the coast, in keeping with the game's 1920s tone. All **23 room names** (library, captain's quarters, bow and stern torpedo tubes, conning tower, engine rooms, infirmary...) are taken verbatim from the map (and translated in the Italian version), as are the starting point (Portside of the U-29), the dedicated resurrection point (the Infirmary) and the fixed corpse in the dark (the Cramped Torpedo Tube Bow, the only room in the game described by the source as inherently dark: *"It's pitch black in here"*).

The exact topology of the connections between the 23 rooms was revised and corrected during an audit (September 13, 2026) after a new, careful comparison with the original map, which had revealed some real errors in the first draft (not just inaccuracies of detail): a torpedo tube hooked to the wrong room, a missing connection between two engine rooms, the direction of the central spine reversed, one branch mistakenly merged with another. Two points of interpretation remain admittedly uncertain (a connection treated as a side corridor rather than a change of deck, and a dotted line on the map whose mechanical meaning is unclear).

The wreck is reached from the Arkham Passenger Docks by the **"offshore"** exit, which leads to the Dark Waters off the Coast and from there, through the two hatches (stern and bow), into the wreck.

### The Bounty Hunters Guild Office (Dylath-Leen)

Confirmed by the source (*helps/bounty.txt*): *"players can go on missions for the Dylath-Leen Bounty Hunters Guild."* The office, with its NPC clerk who keeps a register of bounties and missions, is connected to the RECALL room of the Dylath-Leen Youth Reformatory, following the same satellite-shop pattern already used for Maro's Forge in Ulthar.

### The four non-human starting areas

These four areas grew out of a gap found in the audit before the beta release: the RECALL/RESPAWN/MORGUE rooms of these hubs had been created **without any exits**, and since character creation places the player there, anyone who chose one of these professions was born in a room from which it was literally impossible to move. They are now walkable areas, connected to the rest of the world.

The original site publishes no map of these zones: their geography is admittedly a **design choice of this port**, built on Lovecraft's stories rather than on source material.

**Y'ha-nthlei**, the sunken city of the Deep Ones (*The Shadow over Innsmouth*), stretches beneath Devil Reef: the Cyclopean Terraces serve as its square, with the twin temples of Father Dagon and Mother Hydra, the Black Coral Gardens where mollusks as large as a man are cultivated, and the Edge of the Abyss, from which rises a breathing of infinite slowness. It is reached by surfacing in the open sea between Arkham and Cairo — or by diving into it.

**The Mi-Go Mothership** (*The Whisperer in Darkness*) hovers above Arkham's Olde Towne Cemetery, where it lowers its hatch. On board: the Vault of Cylinders, where human brains are preserved in metal canisters with three instruments screwed onto them — one to hear, one to speak, one to see — the Surgical Chamber, and an observation blister looking out on the stars.

**Yuggoth** is the Mi-Go home world at the rim of the solar system: black terraces, a river of pitch too cold for its flowing to be anything but a concession, fungal gardens grown in geometric rows, and a windowless tower. It is reached from the mothership, the only vessel that makes the crossing.

**The Great Library of the Yithians** (*The Shadow Out of Time*) keeps in the Archives of the Ages the record of every era, including those yet to come, and, in a little-traveled corridor, a sealed trapdoor from which, now and then, comes a breath of air. Since the city of the Great Race lies in deep time and could not be reached on foot, the way in passes through the Dreamlands — the only place in the game where distance is a matter of the mind before it is one of the body. This too is a declared choice.

#### How they are laid out: safe core and depths

All four follow the same plan, and the reason is one of design as well as narrative. Around the room where the character is born stretches a **safe core**: temples, shops, council halls, laboratories, inhabited only by creatures that do not attack. Somewhere on its edges there is a **threshold room** whose description warns in no uncertain terms — the Blind Pit of Y'ha-nthlei ("past this point there is no swimming back: whoever crosses has already decided"), the mothership's Lower Duct, the Outer Quarry of Yuggoth, the library's Descending Corridor. Beyond that threshold begin the **depths**, and there the creatures behave exactly as what they are: they attack on sight, as every predator in the bestiary does.

The separation is therefore spatial, not an exception to monster behavior. A newly created character meets nothing lethal until they deliberately choose to cross a passage that has been described to them as one of no return. The creatures of the depths do not wander: they stay where they are, because otherwise they could climb back up through the threshold and undo the entire arrangement.

These areas have their own **automatic repopulation**, hooked into the same cycle that regenerates the monsters of Arkham and the other zones: a slain creature reappears after a few minutes, with the fixed statistics the bestiary assigns it — its level never changes, nor does it scale with the player's.

#### Who lives there, and what they sell

Each area has its own inhabitants, who do not just stand still: they talk, work, watch. The priest of Father Dagon lays down offerings and awaits an answer; the Mi-Go archivist touches a cylinder and a metallic voice pleads before being silenced; the scribe of the Great Race engraves a date you would rather not have read; the eldest of the Elders remembers Innsmouth when it still had a harbor.

Each area also hosts a shop, with goods that belong to its own culture and no other:

| place | merchant | sample goods |
|---|---|---|
| The Shell Market | a Deep One hung with gold jewelry | Innsmouth gold tiaras, deep-water harpoons, lucky pearls for those who go down beyond the Blind Pit |
| The Device Depot | a Mi-Go registrar | empty cylinders, lenses for seeing elsewhere, Mi-Go scalpels, regenerating resin |
| The Fungal Market | an elderly Mi-Go grower | glowing fungi, soporific spores, extraction masks for the mines |
| The Curators' Counter | a curator of the Great Race | blank metal plates, engraving styluses, indexes of the ages |

## Day, night and lighting

### The game clock

The game reuses Evennia's native clock (`evennia.utils.gametime`), governed by `TIME_FACTOR` (`server/conf/settings.py`). The value chosen is:

```
TIME_FACTOR = 48.0   # 3600 game seconds / 75 real seconds
```

that is, one game hour every 75 real seconds, a full game day roughly every 30 real minutes. This is the classic default pace of the **Merc** engine — the source confirms that *CthulhuMUD* is based on Merc 2.2 (*helps/merc.txt*: *"This mud is based on Merc 2.2"*) — reproduced in the absence of more specific data on any different pace the original CthulhuMUD may have chosen: a declared design choice, not a value confirmed point by point by the source.

The `TIME` command (confirmed: *helps/time.txt*, *"The TIME command displays the current game time..."*) shows the current game time.

### Shop hours

Confirmed by the source as a real mechanic, not mere color: *helps/buy.txt* / *helps/list.txt* / *helps/sell.txt* state that *"The HOURS command will show you when the shop is open"*, and therefore that buying, selling and checking the price list are subject to opening hours.

The hours of the individual Arkham shops (strings like "9am-9pm", "8pm-4am", "Always Open" seen in the tables above) are taken from the official catalog and attached to the building's **room** (not to the merchant, so as not to touch the shop-population modules). The `HOURS` command interprets these hours and tells you whether the shop is open right now.

**Important note on missing data**: the shops of Cairo and Zoog Village **have never had hours in the source material gathered so far** (the Cairo guide is purely descriptive, without the address/hours table that the Arkham guide has) — so they remain always open. This is honesty about missing data, declared in the code, not a silent invention: no shop outside Arkham has "made-up" hours.

### The weather

Since 23 December 2026 the sky changes. The source confirms that every area has its own climate (*helps/aedit.txt*: *"CLIMATE <type> - sets the area's weather climate"*) and that weather does not come indoors (*immhelp_flags.txt*, INSIDE: *"No weather effect"*). It does not say which climates, or how long they last: what follows is a design choice.

- **Three climates**: Arkham (snow in winter, thunderstorms in summer, fog in autumn), Cairo (clear skies, haze, sandstorms, very rare rain) and the Dreamlands, which have no seasons. The seasons are those of the real calendar: at Christmas it snows in Arkham.
- **Outdoors** the room description has one more line, different by day and by night, and a message arrives when the weather changes. It changes every 12-35 real minutes. `WEATHER` (`METEO`) reports it on demand, and at night adds the moon.
- **Where there is no sky** there is no weather: the sea floor, the wreck of the U-29, the Mi-Go Mothership, Yuggoth and the Great Library.
- **What it is for**: three spells depend on the sky, and Werewolves recharge only under the moon. Bad weather does not hurt, slow or blind anyone.

Those who do not want the messages can turn them off with `NOTIFY WEATHER` (see *Communication*).

### The Saturday night invasion

The source gives *Questors* the `INVADE` command (*helps/invade.txt*): *"This command schedules an invasion for the area. During an invasion, several mobs are summoned to random points in the area to attack players and NPCs."* Here invasions also have a regular appointment: **every Saturday at 9 p.m., Italian time**. Everything else is a design choice.

| Week | Invasion | Area | The leader waits |
|---|---|---|---|
| 1 | The Black Tide | Arkham | at the Passenger Docks |
| 2 | The Procession of the Nameless | Cairo | before the Sphinx |
| 3 | The Black Galley | Dreamlands | along the Skai |
| 4 | The Ghouls' Banquet | Arkham | in the Olde Towne Cemetery |
| 5 | The Flood of the Wrong River | Cairo | at the Nile docks |
| 6 | The Night of Wings | Dreamlands | at the Crossroads |

Then it starts over; the first was set for 26 December 2026.

- **Three waves**: the second arrives when the first is over, the third brings a leader. After an hour and a half the remaining creatures leave, and no one loses anything.
- **It can be faced alone.** How many there are and how strong depends on who is in the area while the wave is still untouched: three creatures for one player, two more for each one who joins. They are scattered and do not help each other.
- **They stay outdoors.** Shops, buildings and starting rooms are safe, the residents are left alone, and the local monsters do not attack first while it lasts. Below level 3 the invaders do not attack first either.
- **`INVASION`** (`INVASIONE`) tells when the next one will be and how to get there; while one is under way, where the remaining creatures are. The Observer announces it on Friday and Saturday, and on Sunday tells how it went.
- **The reward** goes to those who have brought down at least one, in a group too, and are in the game at the end: two fifths of the experience of their level (at least 100), 50 gold plus 5 per level, 5 Fame points and up to 10 sanity.

The minds of the invaders cannot be possessed. The notices are turned off with `NOTIFY INVASIONS`.

### Darkness and light

Confirmed by the source as a real mechanic: the **Darkness** spell (*helps/darkness.txt*) *"fills an entire room with a magical wave of darkness"*; the `LIGHT`/`EXTINGUISH` commands (*helps/light.txt*) control a light object (*"holding a light object automatically ignites it, and removing it automatically extinguishes it"*); the **Infravision** spell (*helps/infravision.txt*) *"enables a character to see in the dark [...] provides the infrared affect, which allows you to see in pitch-black conditions"*; and the official FAQ confirms the link: *"The room is dark and there's all these glowing red eyes!? [...] The room is affected by magical darkness. Get the spell infravision."*

**No ambient day/night cycle is confirmed by the source material gathered so far** (no page on dawn/dusk or daytime/nighttime lighting): darkness in the port is therefore **only magical** (the Darkness spell, temporary) or **inherent to specific rooms** already described as such in the original text — the only real case found is the Cramped Torpedo Tube Bow in the submarine ("It's pitch black in here"). There is no universal mechanism tied to the game time: not inventing a solar cycle unconfirmed by the source is an explicit design choice.

**Who can see in the dark:**

- Anyone with the **Infravision** effect active (`vede_al_buio`).
- Anyone in a room where **Continual Light** or **Mage Light** is active (spells, permanent and temporary respectively), or where a lit light object is present (on the ground, or carried/held by someone present).
- Staff with `HOLYLIGHT` active (an Immortal command) always bypass darkness.

**What darkness blocks.** A declared simplification (`world/illuminazione.py`, the same principle already adopted for the blind/mute states): darkness blocks only the general room description (LOOK/EXAMINE with no arguments) — looking at a specific object or character by name, if already known, remains possible even in the dark. No source specifies an exhaustive list of commands blocked by darkness, and the port does not extend it beyond this base case so as to stay within the declared scope. Darkness does **not** affect combat: no source confirms a to-hit penalty for darkness.
