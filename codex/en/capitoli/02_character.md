# The Character

This chapter covers everything that defines a player character in *CthulhuMud ITA Redux*: the playable races, the seven attributes, the three permanent subraces (Lich, Vampire, Werewolf), the professions (newbie and advanced) and the system of skills, experience and progression, including REMORT.

As the Introduction explains, every rule and every number given below is labeled either as **confirmed by the source** (citing the `helps/...` or `info_...` file of the original corpus) or as a **design choice of the port** (when the source does not specify a detail needed to make the mechanic playable).

## Playable races

The original site lists six playable races (`research/site_corpus/info_races.txt`). **Confirmed by the source**: none of them gets direct numeric bonuses or penalties to attributes; those depend solely on the starting profession you choose (see the Professions section), not on the race itself. The race registry lives in `world/races.py`.

| Race | Plural name | Recommended difficulty | Description |
|---|---|---|---|
| **Human** (`human`) | Humans | Recommended for new players | Descendants of the apes, proud of their tiny technological advances. |
| **Deep One** (`deep_one`) | Deep Ones | Normal | Amphibious race in the service of Father Dagon and Mother Hydra, with strong ties to Cthulhu as well. Unknown in fresh water, they live in sunken cities such as Y'ha-nthlei; they often use Shoggoths as servants. |
| **Mi-Go** (`mi_go`) | Mi-Go | Normal | "Fungi from Yuggoth", an interstellar species in search of rare minerals. Great engineers and surgeons: it is said that human brains are shipped alive to Yuggoth to work as slaves in the mines. |
| **Shoggoth** (`shuggoth`) | Shoggoths | Hard | Amorphous shapeshifting beings created by the Elder Things as servants, who later rebelled. Their bodies offer no equipment slots: they rely on unarmed combat alone. |
| **Yithian** (`yithian`) | Yithians | Very hard | Members of the Great Race of Yith, time travelers who occupy the bodies of other hosts. Switching bodies (MINDTRANSFER) is complex and the original body is frail: not recommended for absolute beginners. |
| **Zoog** (`zoog`) | Zoogs | Normal | Small blue humanoids of the Dreamlands, noisy and mischievous. It is said that naughty children who die in their sleep become Zoogs. |

All six sets of data (name, description, difficulty) are **confirmed by the source** (`info_races.txt`): the original corpus literally describes Humans as "recommended for players brand new to the mud", the Deep Ones as tied to Dagon/Hydra/Cthulhu and to Shoggoths as servants, the Mi-Go as interstellar engineers who ship human brains to Yuggoth, the Shoggoths as rebellious former servants of the Elder Things with no equipment slots, the Yithians as mental time travelers who are "extremely hard to play", and the Zoogs as small mischievous humanoids of the Dreamlands.

Each race is tied to one or more starting newbie professions (see below), which determine its actual starting location in the game.

## Attributes

The seven attributes (`world/races.py` does not touch them; they are handled by `typeclasses/characters.py` and used by `typeclasses/living.py`) are, in the order used internally by the code: **STR** (Strength), **INT** (Intelligence), **WIS** (Wisdom), **DEX** (Dexterity), **CON** (Constitution), **LUCK** (Luck), **CHA** (Charisma). There is no "Fortitude" attribute among the seven: the abbreviation `FOR.` that the code shows on screen in the Italian interface stands for **Fortuna**, the Italian word for Luck, not for a hypothetical "Fortitude".

The final value of an attribute (`Character.valore_attributo()`) is: **the raw value rolled at creation** (3d6, via `tira_3d6()`) + **the sum of the modifiers of the active profession and of those in which at least one level has been earned** (consistent with the cumulative multi-classing model, see below; a profession taken and dropped at once does not count: until 15 December 2026 it did, and three quick changes gave +5/+8 to every attribute) + any **temporary modifiers** from spells (Strength, Weaken, Age, Youth, Haste, and the subrace buffs such as LICH ENHANCE).

**Confirmed by the source** (`helps/attributes.txt`): what each attribute affects:

| Attribute | Effects confirmed by the source |
|---|---|
| **STR** (Strength) | Increases the chance to hit in combat, the damage dealt, the maximum weapon size you can use, and carrying capacity. |
| **DEX** (Dexterity) | Helps you attack more often, with increased damage, with better weapons, and make better use of weapon mastery skills; helps you dodge/parry; gives more movement per level and regenerates it faster while resting/sleeping. |
| **INT** (Intelligence) | Makes learning and practicing skills more effective; increases the chance of improving a skill through normal use; at very high values gives more experience per kill; helps the Spell Casting skill; gives more mana per level. |
| **WIS** (Wisdom) | Determines how many *practices* you get per level (NOT *trains*, the source says so explicitly); gives more mana per level; improves the Dreaming skill. |
| **CON** (Constitution) | Determines how many HP you get per level. |
| **LUCK** (Luck) | Adds extra damage when shooting a firearm; high Luck gives a chance to identify whoever is trying to scry you (SCRY). The only attribute that **cannot be trained** with TRAIN. |
| **CHA** (Charisma) | Increases the chance of successfully charming NPCs and other characters. |

In the code, these relationships are implemented in specific places: `Character.costo_train_attributo()`/`train_attributo()` (`typeclasses/characters.py`) for training; `Character.calcola_hit_chance()`/`calcola_danno()` (`typeclasses/living.py`) for STR/DEX in combat (the wielded weapon uses the skill of its type, e.g. `sword`, not `hand_to_hand`, confirmed by the source); `world/esperienza.py:sale_di_livello()` for CON→HP, INT+WIS→mana, DEX→movement, WIS→practices per level; `world/esperienza.py:xp_da_uccisione()` for the XP bonus from very high INT (threshold 16, a **design choice**: the exact threshold and the divisor of the bonus are not specified by the source).

**Design choice of the port**: the base roll (3d6 per attribute, average 10.5) and the anti-min-maxing cap `SOMMA_MASSIMA_ATTRIBUTI = 85` (the expected sum of seven 3d6 rolls is 73.5; 85 leaves room for a good roll without letting every attribute be high at once) are not documented by the original site, which does, however, explicitly confirm the *principle* (`guides_newbieschool.txt`: "The MUD is coded to prevent any new character from having high scores in all attributes").

## Permanent subraces

Besides the six base races, a character can become, **permanently and irreversibly**, a **Lich**, a **Vampire** or a **Werewolf** (Were). The system is documented in `world/sottorazze.py` (logic) and `commands/cthulhu_sottorazze.py` (commands), and it is confirmed point by point by the source (`helps/subraces.txt`, `helps/liches.txt`/`lich.txt`, `helps/vampires.txt`, `helps/weres.txt`/`were.txt`, `helps/lineage.txt`).

### Common mechanics

**Confirmed by the source** (`helps/subraces.txt`):

- The transformation is **permanent**: "Once you decide to make your character undead [or were], there is no going back, no turning around, and absolutely no way to remove it." A player must be clearly warned before choosing it, which the game commands do explicitly.
- You always start at the **4th generation**. An existing member of the subrace can "initiate" a new member with their own dedicated command (**LICH BESTOW**, **VAMPIRE EMBRACE**, **WERE BITE**): the new member receives `generation = master's generation + 1` and inherits the master's house/guild. These commands **do not create** a subrace out of nothing: they only act on someone who is already of that type. Since 16 December 2026 they only work if they **bring** the victim closer to the 1st generation, never on yourself, and they are an **offer** the victim must accept with `lich accept` / `vampire accept` / `were accept` within two minutes: before, anyone could permanently worsen the generation of another member in the room, at no cost and without consent.
- The closer you get to the 1st generation (the "purer" you are), the stronger your abilities and the more resources (blood/lumen/power) you can accumulate: "the closer to the being the purest of your subrace you get, the stronger your abilities will become and the more blood and power you can accumulate."
- **LINEAGE** shows the race, subrace, generation and ancestry of **all** characters currently connected (not just those in your room), with this terminology from the source:

| Type | Lesser descendant | Group |
|---|---|---|
| Werewolf (Were) | Progeny | Kin |
| Vampire | Blood | House |
| Lich | Scion | Dynasty |
| Base race | Child | People |

- **PRIVACY**: whoever turns it on disappears from other players' LINEAGE list (`helps/lineage.txt`: "If you don't want this information displayed, use the PRIVACY command to hide it").

**Not specified by the source for Liches and Vampires**: no page describes a ritual or an entry quest for becoming a Lich or a Vampire *for the first time*. **Design choice of the port**: here it is an action reserved to the staff, through the command `SUBRACE <character> <lich|vampire|were>` (Builder+ permission, `commands/cthulhu_sottorazze.py:CmdSubrace`); players then spread on their own with BESTOW/EMBRACE/BITE.

An important exception for **Weres**: the source also describes an ordinary, playable route, the spell **CAST WOLFBITE** (`helps/wolfbite.txt`: "The spell turns the target character into a werewolf. It requires the WAY OF NATURE skill."), unlike the CAST LICH spell, which the source explicitly flags as "currently disabled" and which therefore remains unimplemented in this port. WOLFBITE, on the other hand, is actually built (`world/magic.py:_effetto_wolfbite`): since 17 December 2026 it is an offer, which whoever receives it accepts with `WERE ACCEPT` within two minutes (see chapter 3). SUBRACE nonetheless remains available as a staff shortcut for Weres too.

The maximum pool of each subrace (`pool_massimo()`) is tied to generation: it is **confirmed by the source** that a cap exists ("the more blood and power you can accumulate"); the exact formula, `max(20, 150 - generazione * 10)`, is an explicit **design choice**, linear, with a floor so as not to punish too harshly those far from the 1st generation. Likewise, the generation multiplier (`moltiplicatore_generazione()`, used to scale the effects of the various commands) is a design choice: 1st generation = x2, each additional generation lowers the multiplier by 10%, minimum x0.5.

### Lich

Command: `LICH`, `LICH <subcommand> [arguments]`.

| Subcommand | Syntax | Effect |
|---|---|---|
| `TOUCH` | `lich touch <victim>` | Drains mana from a **sleeping** victim (in this port: natural or magical sleep) to fill the Power pool. The victim must not already be undead. |
| `DOMINATE` | `lich dominate <npc>` | Turns an undead, non-hostile NPC into a loyal follower. The chance of success depends on the level gap: the more the victim's level exceeds the Lich's, the harder it is. |
| `EMPOWER` | `lich empower <amount>` | Boosts all your spells (casting success percentage) for a duration proportional to the amount spent; while it is active, you cannot use weapons. |
| `STRIKE` | `lich strike <victim> <amount>` | Raw direct damage to the victim, with no resistances applied, proportional to the Power spent. |
| `ENHANCE` | `lich enhance <amount>` | Temporarily boosts Intelligence and Wisdom. |
| `BESTOW` | `lich bestow <victim>` | Offers an existing Lich to come closer to you in the generation chain (see above); they accept with `lich accept`. |

All the mechanics above are **confirmed by the source** (`helps/liches.txt`), including the "sleeping or STUNNED victim" requirement for TOUCH. **Design choice of the port**: this port has never had a real stun mechanic (as declared elsewhere in `world/pk.py` for AUTOKILL), so here only sleep is checked, the only one of the two states that actually exists. The **exact numeric formulas** (how much mana is drained, DOMINATE's base chance of 70% with -5% per level of gap, the EMPOWER/ENHANCE bonuses) are not specified by the source and are explicit design choices, documented in the individual commands.

### Vampire

Command: `VAMPIRE`, `VAMPIRE <subcommand> [arguments]`.

| Subcommand | Syntax | Effect |
|---|---|---|
| `SUCK` | `vampire suck <victim>` | Drains blood from a **sleeping** victim, damaging them, and adds it to the Blood pool. The amount depends on the level gap. |
| `FANGS` | `vampire fangs` | Shows/hides your fangs (needed to use BITE, see below). |
| `MESMERIZE` | `vampire mesmerize <npc> <command>` | Controls an NPC's actions with a single command. **A more cautious design choice than the source**: here it is limited to NPCs only and to harmless commands (say/pose/look), never to other players nor to destructive commands; the original source theoretically allowed it even between vampires. It costs 5 blood, does not work on untouchable NPCs (trainers, merchants…), strips color codes, and the room sees who is mesmerizing the NPC. |
| `ENHANCE` | `vampire enhance <blood>` | Boosts strength and wisdom; the size of the boost depends on generation, the duration on the amount of blood spent. |
| `MAJESTY` | `vampire majesty <blood>` | Wraps the vampire in an aura that genuinely improves armor class and frightens away the weaker NPC enemies present (hostile creatures only, not untouchable or guard NPCs). At least 5 blood must be spent. |
| `MISTFORM` | `vampire mistform <blood>` | Turns the vampire into mist: while it lasts, the vampire can neither easily perform nor easily suffer physical actions. |
| `EMBRACE` | `vampire embrace <victim>` | Offers an existing Vampire to come closer to you in the generation chain; they accept with `vampire accept`. |

In addition, **BITE** (`bite <target>`, `commands/cthulhu_sottorazze.py:CmdBite`) is a combat command in its own right, available to anyone whose fangs are showing (not only to Vampires "in character" with VAMPIRE FANGS active), based on the Hand to Hand skill, **confirmed by the source** (`helps/bite.txt`).

All the basic mechanics are **confirmed by the source** (`helps/vampires.txt`). The exact formulas (amount of blood drained, size of the bonuses) are design choices.

### Werewolf (Were)

Command: `WERE`, `WERE <subcommand> [arguments]`.

| Subcommand | Syntax | Effect |
|---|---|---|
| `CHANGE` | `were change` | Switches between human form and animal form. You cannot turn back into a human during the full moon or while in a rage (WERE RAGE active). |
| `RAGE` | `were rage <lumen>` (at least 1) | Frenzied fury: bonus to hit and to damage (HR and DR in the source's terminology), usable only in animal form; it traps you in animal form while it lasts. |
| `GROWL` | `were growl` | A menacing growl (5 lumen): the weaker hostile creatures present may flee in terror, within their own zone. Trainers, merchants, guards and non-hostile NPCs are not frightened. |
| `DESC` | `were desc <short\|long\|desc> <text>` | Customizes the descriptions of your animal form (they apply from your next change of form). |
| `BITE` | `were bite <victim>` | Offers an existing Werewolf to come closer to you in the generation chain; they accept with `were accept`. |
| `FURY` | `were fury <lumen>` | Increases combat abilities; the size of the boost scales both with the lumen spent and with generation. |
| `HEAL` | `were heal [lumen]` | Heals HP; the base cost is 1/3 of your level, and it is confirmed by the source that any amount above the base **is not spent**. |
| `REGEN` | `were regen <lumen>` | Applies a regeneration-over-time effect, similar to the Regeneration spell. |
| `SENSE` | `were sense` | Reveals the current phase of the moon, even if it is not visible. |
| `ACCEPT` | `were accept` | Accepts the offer received within two minutes: another Werewolf's lineage (`were bite`) or, for someone with no subrace yet, the **Wolfbite** (since 17 December 2026 it is an offer: you become a Werewolf only by accepting). It is the only WERE subcommand you can use without being a Werewolf. |

**Boosts and renewals.** Every power of the three subraces costs at least 1 power, blood or lumen. Temporary boosts (subraces and spells) **do not stack**: renewing one that is still active brings it back to the original value plus the new bonus and restarts the duration. Until 15 December 2026 they stacked on every renewal, even when spending 0: 40 `were rage` gave +400 to hit.

All these mechanics are **confirmed by the source** (`helps/weres.txt`). A few details deserve a note:

- **Changing at will**: the source says that "more experienced and powerful weres can perform this change at will", implying that the others must wait for the full moon. **Design choice**: here "experience/power" is translated into the same "purity" metric already used for the generation multiplier: generation ≤ 5 can change freely, the others only at the full moon.
- **Recharging the lumen pool**: it is confirmed by the source that it happens "in your were form and in moonlight... every 10 seconds... approximately 3 lumens". **Design choice**: it is hooked to the existing regeneration tick (variable, 15-45 seconds) instead of a dedicated timer of exactly 10 seconds. Since 23 December 2026 "moonlight" really means moonlight: it takes night (from 20 to 6, game time), a place **outdoors**, a moon that is not new and a sky without bad weather; clouds and fog let enough of it through ("any amount will do"). Before, any night would do, even in a cellar. `WEATHER` tells you what the sky is like.

**Moon phase**: computed on a cycle of **28 game days**, **confirmed by the source** (`immhelp_conditions.txt`: "standard 28 day cycle", in the same paragraph that anchors every other time condition to game time, with "1 hour gametime is 30 seconds real time"). A full cycle therefore lasts 28×24×30 = 20,160 real seconds (about 5.6 real hours), **not** the ~29.5 *real* days used by mistake in a first implementation and later corrected. The reference epoch (the real moment at which the game calendar marks "new moon") is not specified by the source and is an arbitrary design choice. The eight phases are: new, waxing crescent, first quarter, waxing gibbous, **full**, waning gibbous, last quarter, waning crescent.

## Professions

Unlike races, which give no direct bonuses, it is the **professions** that determine attribute modifiers, starting location, and the set of skills available over time. The system draws a sharp line between two categories.

### Newbie professions

These are the professions available at **character creation**, with no access conditions other than race. The original site (`info_newbieprofs.txt`) states "15 newbie professions", but its own table lists 16: a typo in the source, not in the port, verified by counting the rows of the "PROFESSION/RACE/STARTING LOCATION/PRIMARY ATTRIBUTE" table. The registry (`world/professions_newbie.py`) reproduces all 16:

| Profession | Race | Starting location | Primary attribute | Description |
|---|---|---|---|---|
| Apprentice | Human | Miskatonic University, Arkham | DEX | Works and studies under a master of a craft; practical and educational skills. |
| Brain Hunter | Mi-Go | Mothership of the Mi-Go Expeditionary Force | INT | A Mi-Go scout in search of fresh human brains; trained in disguise and brain surgery. |
| Cadet | Human | Miskatonic University, Arkham | CON | In military or law enforcement training; physical skills and education. |
| Clam Hunter | Deep One | Nest of the Deep Ones, Y'ha-nthlei | STR | A Deep One in training as a warrior; physical skills. |
| Convent Undergraduate | Human | Miskatonic University, Arkham | WIS | Educated in a convent; dark and esoteric skills. |
| Hoodlem | Human | Miskatonic University, Arkham | STR | Grew up on the streets among criminal gangs; physical skills. |
| Initiate | Human | Temple of Ulthar, Dreamlands | WIS | Studies the arcane arts in Ulthar; dark and esoteric skills. |
| Mageling | Zoog | Zoog Village, Enchanted Wood | INT | A Zoog who studies the arcane arts. |
| Mi-Go Scientist | Mi-Go | Primary Training Facility, Yuggoth | INT | Stays on Yuggoth instead of hunting brains; the basis for becoming a brain surgeon. |
| Squire | Human | Temple of Ulthar, Dreamlands | CON | In training as a warrior in Ulthar; physical skills. |
| Slime | Shoggoth | Nest of the Deep Ones, Y'ha-nthlei | CON | A Shoggoth, a former servant of the Old Ones, now independent; they engulf victims to absorb their skills. |
| Tentacle of Dagon | Deep One | Nest of the Deep Ones, Y'ha-nthlei | WIS | A Deep One studying to become a Priest of Dagon. |
| Undergraduate | Human | Miskatonic University, Arkham | INT | A general student at the Miskatonic; a good background in a wide range of skills. |
| Urchin | Human | Youth Reformatory, Dylath-Leen, Dreamlands | STR | Grew up on the streets of Dylath-Leen among criminal gangs; physical skills. |
| Yithian Explorer | Yithian | Great Yithian Library | WIS | Aspires to uncover the secrets of the universe; strong scientific background; very long progression (up to 60th level). |
| Zephyr | Zoog | Zoog Village, Enchanted Wood | DEX | Learns the ways of the wild forests of the Dreamlands; physical skills. |

Each entry faithfully reproduces the data of the original site (compatible race, starting location, and the whole skill tree by profession level, where level 0 marks the skills available right away, at rating 0, ready to be trained with PRACTICE). The **modifiers to the seven attributes** (added to the 3d6 base roll) are also taken point by point from the original site; applying them to a 3d6 base roll rather than to a fixed value is the only **design choice** in this section not documented by the source.

### Advanced professions

There are 39 further professions (the in-game command, through a historical counting typo inherited from the internal documentation, sometimes presents them as "40" in the text help; the data registry contains exactly 39), and **access to them is not free**: they require meeting conditions checked by `valuta_condizioni()` (`world/professions_avanzate.py`), combinations of minimum level, race, cult, alignment range, minimum rating in certain skills, and sometimes completed deeds. All the data (description, primary attribute, attribute modifiers, conditions and the whole skill/spell tree by level) are taken point by point from the source (`info_profs.txt`).

| Profession | Registry key | Primary attribute | Theme |
|---|---|---|---|
| Adventurer | `adventurer` | CON | Exploration and hidden secrets; physical abilities with some education. |
| Arms Master | `arms_master` | STR | Armed and unarmed combat at the highest levels. |
| Artist | `artist` | LUCK | The creative arts; educational and occult focus. |
| Druid | `druid` | WIS | Magical powers tied to nature. |
| Evil Avatar | `evil_avatar` | WIS | A priest/priestess who is the mortal incarnation of a dark god. |
| Forest Ghost | `forest_ghost` | DEX | A Zoog skilled at survival in the Dreamlands. |
| Gangster | `gangster` | DEX | An authority in the criminal underworld. |
| Ghost Walker | `ghost_walker` | INT | A Zoog devoted to magic, occultism and spells. |
| Good Avatar | `good_avatar` | WIS | A priest/priestess who is the mortal incarnation of a benevolent god. |
| Journeyman | `journeyman` | DEX | Moderate experience in a craft, in pursuit of excellence. |
| Mage | `mage` | INT | Magical powers, occultism and spells. |
| Master of the Deep | `master_of_the_deep` | STR | The elite of Deep One fighters, assassins and warlords. |
| Medic | `medic` | INT | The art of healing; medical and academic abilities. |
| Mentalist | `mentalist` | WIS | Magic woven with the mind alone; advanced mental spells. |
| Mi-Go Surgeon | `migo_surgeon` | INT | A Mi-Go expert in raw materials; a capable doctor and a ruthless killer. |
| Musician | `musician` | DEX | Musical performance and the secret power of incantations. |
| Necromancer | `necromancer` | INT | Powers to raise and command the dead. |
| Occult Master | `occult_master` | INT | Advanced occult studies; arcane skills and spells. |
| Occultist | `occultist` | INT | Awakened magical powers; magical and arcane knowledge. |
| Officer | `officer` | STR | Command of a military unit; physical fitness and leadership. |
| Paladin | `paladin` | WIS | Combat in the service of good; righteous and lawful. |
| Policeman | `policeman` | CON | Law enforcement; physical focus with educational abilities. |
| Postgraduate | `postgraduate` | INT | Continues university studies after graduating; academic focus. |
| Priest of Bast | `priest_of_bast` | WIS | Service to the Goddess Bast; religious knowledge and spells. |
| Priest of Dagon | `priest_of_dagon` | WIS | Service to the God Dagon; religious knowledge and spells. |
| Priest of Foxbird | `priest_of_foxbird` | INT | Service to Foxbird, God of Magic; magical knowledge and spells. |
| Priest of Marduk | `priest_of_marduk` | WIS | Service to the God Marduk; religious knowledge and spells. |
| Priest of Shub-Niggurath | `priest_of_shub_niggurath` | WIS | Service to the God Shub-Niggurath; religious knowledge and spells. |
| Priest of Thanatos | `priest_of_thanatos` | WIS | Service to Thanatos and the natural cycle of life; a balance of the mundane and the mystical. |
| Priest of Yog-Sothoth | `priest_of_yog_sothoth` | WIS | Service to the God Yog-Sothoth; religious knowledge and spells. |
| Private Investigator | `private_investigator` | CON | A detective in the style of Raymond Chandler. |
| Professor | `professor` | INT | Faculty of Miskatonic University; an extremely strict selection. |
| Ranger | `ranger` | DEX | Combat in the wild forests of the Dreamlands. |
| Scout | `scout` | DEX | Tracking, exploration, combat and crime. |
| Soldier | `soldier` | STR | The art of battle, armed and unarmed. |
| Spirit Summoner | `spirit_summoner` | WIS | A Zoog master of advanced arcane magic. |
| Squid Hunter | `squid_hunter` | STR | A Deep One warrior highly trained in battle. |
| Thief | `thief` | DEX | Refined thieving abilities; physical focus with some education. |
| Warrior | `warrior` | STR | The art of battle, armed and unarmed, with a strong physical and combat focus. |

Some access conditions mention deeds, e.g. Deed 59, "The Awakening", which can all be tracked in the game through the quest system (`world/quest.py`, `world/imprese.py`): none of the 39 advanced professions is left out of reach for lack of the deed system. Nor for skills: since 17 December 2026 every skill threshold of the advanced professions can be reached with PRACTICE or with a teacher (see "The teachers" below).

**`QUEST LIST`** shows every quest (the guided investigation *The Harlow Case*, played with `ASK` and `NOTEBOOK`, the investigations *Tomorrow's Obituary*, *The Dead Frequency* and *The Sleeper*, the Awakening and the 17 simple quests) with the id to use in `QUEST START`/`QUEST COMPLETE`, the deed it grants and what you still lack to complete it. Every quest has an Italian and an English id, both valid (for example `laurea` and `graduation`, `primo_caso` and `first_case`, `cavaliere_di_ulthar` and `knight_of_ulthar`): before, the ids appeared nowhere (audit of 15 December 2026, ECO-11). The "cult" condition (the Priest of Thanatos) is met by worshipping that god with `WORSHIP` (ECO-9: it used to check a field that nobody set, and the profession was out of reach).

### The PROF commands

Confirmed by the source (`helps/prof.txt`):

- **`PROF LIST`**: lists all professions; those compatible with your race appear in a different color from those that are not.
- **`PROF LIST <profession>`**: details of a profession: description, conditions (colored according to whether they are met), and the skill tree by level (the number next to each skill is the profession level at which it becomes available for PRACTICE).
- **`PROF CHANGE <profession>`**: changes your active profession. Confirmed by the source: it costs **3 practices** and is available "at any time or any place", provided you have already reached "a minimum number of levels" in your current profession; the source does not specify that minimum number, set here to **1 level** (`LIVELLO_MINIMO_CAMBIO_PROFESSIONE`), an explicit design choice (it only prevents changing profession at level 0, right after creation). The name must be written: in full, or at least 3 letters that match a single profession (until 15 December 2026 `prof change` with no name switched to the first profession in the list and spent 3 practices).
- **`PROF ADVANCED [profession]`**: an additional command of this port for browsing the advanced professions specifically (the source presents them in a single list with PROF LIST; here they are separated for ease of reference, but PROF CHANGE works in both cases).
- **`SKILL PROFS <skill>`**: lists which professions offer a given skill and at what level (implemented as `SKILL PROFS`, confirmed by the source).

When **PROF CHANGE** changes your profession, it applies a continuity rule **confirmed by the source**: skills already raised above rating 0 stay forever; only the skills still at rating 0 that were granted exclusively by the profession you are leaving disappear from the available list. Profession levels are **cumulative**: going back to a profession you played in the past picks up its level where you left off (see "multi-classing" below). A **new** profession always starts at level 0, newbie or advanced alike (until 15 December 2026 an advanced profession started at the level of the one you left, and the character level doubled with every change).

## Skills and progression

### The five growth commands

| Command | Usage | Cost | Effect |
|---|---|---|---|
| **TRAIN** | `train`, `train <attribute>`, `train hp\|mana\|move\|practice\|sanity` | *Trains* (earned by gaining levels) | Raises an attribute by 1 point (the cost goes up by 1 train each time you train the same attribute: 1 train the 1st time, 2 the 2nd time, and so on, confirmed by the source, `helps/train.txt`), or raises maximum HP/mana/movement/practices/sanity. **Luck cannot be trained** (confirmed by the source: "Luck cannot even be trained"). |
| **PRACTICE** | `practice`, `practice <skill>` | 1 *practice* | Improves on your own a skill you already have (even at rating 0), with no teacher. Random gain (in this port, 1-5 points), up to a cap of **75%** (`CAP_PRACTICE`), beyond which you need a teacher. |
| **LEARN** | `learn <teacher> [skill]` | 1 *practice* | Learns or improves a skill from an NPC teacher present in the room (or from another player with the Teach skill, according to the source). Without a skill argument, it lists what the teacher can teach and how far. It can introduce skills you never had before. Cap in this port: **90%** (`CAP_LEARN`), but every teacher has their own cap per skill (the source: "An NPC can only teach a skill up to their own level in the skill"): the Arkham gunsmith takes weapons to **85%**, Master Atal of Ulthar takes occult to **95%**. |
| **DEBATE** | `debate <character> <skill>` | Free in practices, but **drains movement** (15 points per round in this port) | A free debate with another character/NPC in the room about a skill both already know; **both** must know the Debating skill: the source warns that "not every character or NPC is capable of debating". You cannot debate with yourself, the room or an object (until 15 December 2026 you could, and they counted as Debating 0: free experience). Whoever has the higher Debating rating wins (with a random component); the winner gains XP and practices the skill, the loser loses a little of it. Cap in this port: **50%** (`CAP_DEBATE`). |
| **RESEARCH** | `research <skill>` | Free | Shows the name, category, your current rating and the description of a skill: no growth, reference only. |

**The teachers** (audit of 15 December 2026, ECO-10). Eight advanced professions asked for skills beyond the reachable maximum (sword, axe, dagger, spear and handgun 80-85, theology 80, occult 95), and nobody taught them: there are now three more teachers, and all 39 advanced professions can be reached.

| Teacher | Where | Teaches | Up to |
|---|---|---|---|
| Dr. Henry Armitage | Miskatonic University, common room | 13 basic skills of the hub, occult and spells included | 90% |
| Charles Browning, the gunsmith | Arkham, his shop on South Garrison Street | sword, axe, dagger, spear, handgun | 85% |
| the temple priest | Ulthar, the temple fountain | theology | 90% |
| Master Atal | Ulthar, the Great Temple | occult; spell casting | 95%; 90% |
| Maro, the smith | Ulthar, his forge | forging, lore | 90% |

Atal is the teacher the source names: "talk to Atal at the Temple of Bast in Ulthar... The foremost of these is probably Atal" (`guides_beamage.txt`). The raised cap applies only to occult and only with him.

The three numeric caps (75/90/50%) and the random gains for PRACTICE/LEARN are not given as exact figures by the source (which does confirm that a hierarchy of effectiveness PRACTICE < LEARN < teaching between players exists) and are **design choices of the port**, easy to retune.

The starting allotments of *practices* and *trains* (`PRACTICES_INIZIALI = 5`, `TRAINS_INIZIALI = 5`) are design choices too: the source does not specify the starting allotment.

### SCORE, EXPERIENCE and level

The **`SCORE`** command (alias `sc`) shows the full character sheet: race, active profession and its level, overall character level, the seven attributes, HP/mana/movement, temporary hit/damage bonuses, sanity, fame, local currency, bounty mission status, the god you worship (if any) and your piety, hunger/thirst status, and available practices and trains.

The **`EXPERIENCE`** command (alias `xp`) shows your level, **effective level** (for combat) and **talent level** (for the items you can use; see the chapter on Equipment), the percentage of experience toward the next level, and your resistance to fear/sanity loss by type. It is **confirmed by the source** (`helps/experience.txt`) that level, effective level and talent level are conceptually distinct; in this port, however, effective level and talent level **both coincide** with `livello_personaggio()`: a real distinction (e.g. temporary buffs/debuffs on the "fighting level" alone) is declared as not yet implemented.

The **"character level"** (`livello_personaggio()`) is the **sum of the levels accumulated in all the professions ever played**: a true cumulative multi-classing system. Switching from one profession to another with PROF CHANGE never wipes out the progress made in the one you left: if you go back to playing it in the future, it picks up from the level where you left it.

**Experience gained by killing** (`world/esperienza.py`, `xp_da_uccisione()`), **confirmed by the source** (`helps/experience.txt`):

- XP depends on the **gap in effective level** between killer and victim, not on absolute levels: "a level-10 player killing a level-25 NPC will receive the same amount of XP as a level-150 player killing a level-165 NPC" (a gap of 15 in both cases).
- The XP needed for the next level **grows** with level (in this port: `XP_BASE_PER_LIVELLO * (livello + 1)`, with `XP_BASE_PER_LIVELLO = 100`; the exact formula is a design choice, the principle of growth is confirmed).
- **Alignment**: an XP bonus for killing the opposite alignment, a penalty for killing the same alignment; the effects are more pronounced for a "good" character than for an "evil" one (confirmed word for word by the source).
- **RIGHTEOUSKILL** (an option toggled with the command of the same name): if on, killing evil NPCs shifts your alignment toward good and vice versa; if off, every kill shifts your alignment toward evil, and the XP gained is "slightly lower" (in this port: -5%, `RIDUZIONE_XP_SENZA_RIGHTEOUSKILL`).
- **Very high INT** gives a fixed XP bonus per kill (threshold and divisor are design choices).

A relevant **design choice** flagged in the code: until a recent fix, alignment never changed after character creation, which in practice made the alignment XP bonus/penalty inert for anyone who had not set it by hand; now every kill really does shift alignment (`sposta_allineamento()`), consistent with `helps/righteouskill.txt`.

### Losing XP: death and fleeing

**On death** (`world/esperienza.py:perdi_xp_morte()`), **confirmed by the source** (`helps/death.txt`, `helps/experience.txt`): "As a low-level character, you will not lose much experience from dying. However, after a certain point, you will lose a set amount of experience from each death, so it is possible to lose a level from dying." The level threshold below which you lose nothing (10) and the fixed amount lost (200 XP) are explicit **design choices**, not specified by the source. If the loss exceeds the XP accumulated in the current level, you drop back one level. A Yithian possessing an NPC who dies loses **half** the normal amount (`world/yithian.py`).

**On fleeing** (`world/combat.py:tenta_fuga()`, the **FLEE** command), confirmed by the source (`helps/flee.txt`): "a small loss of experience and/or some minor damage to your equipment." In this port: a fixed loss of 5 XP (`XP_PERSA_PER_FUGA`, a design choice) plus possible wear on a random piece of equipment, **never** costing you a level (unlike death), because the source gives no hint that fleeing could go that far. FLEE also has a 25% base chance of failing, and if the chosen direction cannot be taken, a random one is picked among the available exits.

### REMORT

**REMORT** (`world/remort.py`, command `commands/cthulhu_remort.py:CmdRemort`) is the "reincarnation" system that lets a character who has reached a very high level start their career over while keeping part of their progress. It is **confirmed by the source** (`helps/remort1.txt`, descriptive, for players; `helps/remort2.txt`, the actual immortal command) that this is a **staff-mediated** process, never self-service: as with subraces and with Societies/Clans, implementing it as a free player command would have been unfaithful to the source, not a gap to fill.

**Rules confirmed verbatim by the source:**

- Eligible at **level 201** the first time, then again every time you reach **level 300** (not cumulative: you always start over from 3, so the threshold stays at 300 and not "201 + 300×n").
- The character goes back to **level 3**; current and maximum HP, mana and movement are **halved**.
- You keep **more than 95%** of your skills at the same ratings: in this port, a 5% chance **for each individual skill** of losing a small number of points (1-10, a random value).
- You keep **gold, equipment and clan membership**.
- Not recommended (but not forbidden) on a hungry/thirsty or "switched" character (for example a Yithian who is possessing someone else's body): in this port the second case is **explicitly blocked** (the levels gained would be applied to the wrong body), while the first remains only a text warning, as the source itself says ("should not have any negative effects").
- At the end, the account is **disconnected**: "When the player reconnects, they will once again find themselves at level 3 and the remort process will be complete."
- The remorted character keeps access to the Hero channel and **unlocks access to the REMTALK channel**.

**Not specified by the source (explicit design choices)**: how to reconcile the post-remort "level 3" with this port's multi-classing model, where the character level is the sum of all the professions ever played. Here the remort **wipes the history of every profession except the active one**, which is set to 3: a true "start from scratch", consistent with the spirit of the source even though the technical detail is a necessary interpretation. The custom "immtitle" mentioned by the source (a title freely chosen by the remorted player) **is not implemented yet**: there is no custom title infrastructure in this port; the concrete benefit already available is real access to the REMTALK channel.

The staff-only command is:

```
remort <character>
```

(Builder+ permission in this port; the source classifies it as a "Lesser God" command). There is no self-service equivalent at all: a player can never remort themselves without the intervention of a staff member.

The REMORT system is covered in more depth, for the aspects that go beyond character creation and progression (channels, titles, the game culture around remorts), in a later dedicated chapter.
