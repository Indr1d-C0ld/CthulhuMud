# Magic and Spells

## How magic works

### Requirements for casting a spell

To cast any spell at all, you need all of the following at once (confirmed by *helps/spell_casting.txt*):

1. a rating above zero in the general skill **Spell Casting** (`spell_casting`): without it the character cannot cast anything, period;
2. a rating above zero in the spell's **specific** skill (almost always named after the spell itself: to cast Cure Light you need the "Cure Light" skill; some skills, however, cover whole families of spells whose names differ from their own; see the box further below);
3. enough mana to pay its cost.

Not every spell needs a target: those that do and cannot find one (no target given and no default target available) fail immediately without consuming anything. During combat, if you do not specify a target for a hostile spell, the game automatically selects the enemy you are already fighting (`combat_target`); the source itself nonetheless advises always naming the target by hand, to be sure of hitting whoever you mean to hit. Non-hostile spells with no target specified affect the caster by default. A **hostile** spell with no target, **outside combat**, no longer takes the caster: the game asks you to name a target (before, for example, `cast Wolfbite` turned you into a werewolf on your own). Hostile spells strike or move a living being: on an object, a corpse or an exit the cast is refused before it begins and the mana stays where it is (before, it was lost without any message).

Some spells (e.g. Clairvoyance, Ventriloquate, Control Weather, Change Size, Telekinesis, Lesser/Greater Creation) instead require **free text** in place of, or in addition to, the target (a direction, a message, a BETTER/WORSE choice, an object to create): without it the cast is refused up front. **Ventriloquate** is the only one that wants both, a target *and* a message: you write `cast ventriloquate <target> <message>` (the first word is the target, the rest is what the target will appear to say). Before the full audit this combination was not handled, and the spell could not be cast in any way.

Three spells (Gate, Summon, Teleport), plus others added in later rounds for the same reason (Summon Old, Animate Weapon, Incognito), search for their target across the whole game world rather than only in the caster's room, because their very nature demands it; for every other spell that takes a target, the search remains limited to the room.

### Skills that cover several spells

The source (*helps/spell_casting.txt*) confirms that, while most spells share their name with their own skill, there are also skills that cover several at once. The port has found and catalogued all of these shared families: **Body Control** (10 spells), **Necromancy** (10), **Divine Magic** (3), **Dream Magic** (6), **Mental Magic** (3), **Way of Nature** (4), **Way of the Duellant** (7), **Taumathurgy** (5), **Elder Magic** (2), **Clerical Magic** (2), **Elemental Combat** (4), **Protective Magic** (3, one of which is grouped by analogy; see the table), **Elemental Shield** (11, the largest family: three shields, four blessings of immunity and four words of resistance), **Way of the Conjurer** (7), **Chaos Magic** (4), along with several smaller pairs and triplets (e.g. Harden Skin with its four levels, Magic Missile with Zap and Magic Zapper, Haste with Slow, Strength with its two boosted versions, and others shown in the table below through the "Required skill" column). In all of these cases the "Required skill" column of the catalog table gives the skill that is actually needed, which may have a different name from the spell's.

### CAST versus RITUAL

The basic command for casting any spell is `cast <spell> [target]`. The name can be written in Italian, in English or as the id, between single quotes, between double quotes or with nothing: the **longest** name that matches a spell wins, so `cast summon spirit` casts Summon Spirit (not Summon) and `cast curse of the mummy ghoul` casts Curse of the Mummy (not Curse), and Italian names with an apostrophe such as `cast 'Lama dell'Anima' ghoul` or `cast Falo' Magico` work too. If you open a quote, the point where you close it stays the boundary of the name. Characters who have the **Ritual Mastery** skill (`ritual_mastery`) can use `ritual <spell> [target]` instead: normally there is no practical difference between the two commands (confirmed by *helps/ritual_mastery.txt* and *helps/cast.txt*), but if the caster is grouped (`GROUP`) with other holders of the same skill who are present in the room, a cast made with RITUAL is more powerful, all the more so the more allies with the right rating there are. The port turns this bonus (never quantified by the source) into a fixed additional success percentage for each qualified ally present (`BONUS_RITUALE_PER_MEMBRO`, a design choice declared in `world/magic.py`), applied only to the success of the cast, not to the mana cost or the size of the effect.

The commands `spell <spell>` and `spells` (with no arguments, equivalent to typing `cast` on its own) are both confirmed by *helps/spell_casting.txt*: the first shows the details of a specific spell (required skill, current rating, mana cost, whether it needs a target, the description), the second lists all known spells with their current mana cost, a cost that, as explained below, drops as the rating in the specific skill rises.

### The mana cost

The "list price" of each spell ("Mana cost" column in the catalog) is the cost for a caster with a rating of 0 in the specific skill. The source confirms that the cost drops as the rating in that skill rises; it does not, however, publish an exact formula. The port applies a linear reduction down to 50% of the base cost (`RIDUZIONE_MANA_MASSIMA`, a design choice), reached at a rating of 100 or more: a declared design choice, like all the exact numerical formulas not published by the original source (see the Miskatonic Dossier, Professions chapter). The mana is charged at the start of the cast (the channeling phase, see below) and **is not refunded** if the cast fails or is interrupted, in keeping with the classic convention of DikuMUD-derived MUDs.

### Casting is not instantaneous: channeling and interruption

Confirmed by *helps/spell_casting.txt*, yet left unimplemented for a long time even though it was already described: casting a spell requires a short "channeling" interval (**`TEMPO_LANCIO_SECONDI` = 2 seconds** in the port; the source does not give the value, so it is a design choice) before the effect actually resolves. During this interval the cast can be interrupted in three ways, all confirmed by the source:

- by using the `stand` command;
- by changing rooms (leaving, fleeing, being dragged elsewhere);
- by taking a hit in combat, with a declared probability of **40%** (`PROBABILITA_INTERRUZIONE_COMBATTIMENTO`, a design choice: the source confirms that it can happen but does not quantify how often).

**Leaving the game** during channeling also interrupts the cast, just like changing rooms. And you cannot even start casting while **asleep**, **paralyzed** or in your **astral body** (go back to your body with `return`): the same states that make you lose your turn in combat.

An interruption, whatever its cause, also has a declared **50%** probability (`PROBABILITA_AFFATICAMENTO_SU_INTERRUZIONE`, a design choice) of leaving the character **fatigued** for 60 seconds (`DURATA_AFFATICAMENTO_SECONDI`): a temporary state with negative effects, which can be cured early with the Refresh spell (or its boosted version, Step Lightly). Not to be confused with the offensive spell **Fatigue** (`fatigue`, Harm family), which weakens an enemy by draining their Strength and movement: the two share a name, not a mechanism.

The mana spent during channeling is not refunded if the cast is interrupted, exactly as when the cast fails at the end of channeling.

### When the target moves away

If during channeling it is the **target** that leaves (it flees, is dragged elsewhere, changes rooms for any reason), the spell dissipates: at the end of the two seconds the game checks that the target is still in the caster's room (or among the objects the caster is carrying), and if it is not, the energy is lost, along with the mana already spent.

Until the full audit this was not the case: the spell reached the target wherever it had gone, and you could end up hitting someone who had already run away with a bolt of fire. The rule is the same one the source applies to the caster (who interrupts the cast by leaving the room), extended to the target as a declared design choice.

The exceptions, by their very nature, are the spells meant to reach someone far away: **Gate**, **Summon**, **Teleport**, **Summon Old**, **Animate Weapon** and **Incognito**. Agony was on this list until 15 December 2026: an "area" spell for the source, but in the port it searched the whole world for its target and killed from afar even players who were not connected. It now strikes in the room. **Gate** always takes you to the target's room: aimed at an object in someone's pocket, it used to make the caster appear *inside* that character. **Teleport** does not move an object someone is carrying.

No hostile spell reaches a character who is **not connected**: out of the game, they can neither defend themselves nor flee.

**Summoned creatures.** Each caster keeps at most **three summoned creatures alive** (familiars, doubles, angels, spirits, zombies, the Elder Watcher): summoning a fourth makes the oldest fade away. Killing a summoned creature, yours or someone else's, gives no experience. A summoned creature follows the PK rules of whoever summoned it (it does not attack a newbie) and never turns on its master; the rioters of **Cause Riot** calm down after two minutes, and protected guards do not join in.

**Entranced creatures.** With **Charm Person** you keep at most **three** entranced creatures at a time, the same cap as RECRUIT followers; beyond that the cast is refused before you pay. **Create Figurine** really encloses the NPC: it disappears from the room and comes back only when the figurine is used.

**Wolfbite.** It is no longer a hostile spell but an **offer**, like BESTOW and EMBRACE (decision of 17 December 2026): you cast it on another player who has no subrace yet, and they become a Werewolf (generation 4) only if they accept with **`WERE ACCEPT`** within two minutes, in the same room as whoever offered it. Never on yourself or on an NPC; no PK rules and no saving throw, and you no longer need to be in the same group. Whoever declines, or lets the two minutes pass, stays as they are (the caster's mana is spent).

**Silence** and the corrosion of **Acid Rain**, like area damage, spare whoever cannot be attacked (newbies, merchants and the other service NPCs).

### Spells that depend on the sky

Three spells have to do with the [weather](#the-weather), which since 23 December 2026 is the real weather of the area:

- **Control Weather** changes it over the whole area, and everyone outdoors sees it. `BETTER` brings clear skies, `WORSE` brings bad weather (in Cairo, sand). It holds for twenty real minutes, then the sky goes its own way again. It can be cast indoors too, as long as there is a sky above.
- **Call Lightning** asks for what the source says: being outdoors (*"must also be outside to cast this spell"*) and bad weather (*"there must be bad weather in the area"*). Declared simplification: it strikes the room, not the whole area.
- **Acid Rain** has the same two conditions.

If a condition is missing, the game says which one.

### Private and out-of-reach places

Some rooms are **private** (tag `privata`, category `restrizioni_stanza`): you cannot create a **Psychic Anchor** or a **Material Anchor** there, **Gate** does not take you there, and **Teleport** and **Vision** never choose them. An anchor left in a room that later became private dissolves at the moment of the recall. COSTRUISCIMONDO marks **Limbo** private, the technical room where Evennia parks whoever is left without a room; staff can mark others with `tag <room> = privata:restrizioni_stanza`.

Other rooms are **out of reach** (tag `fuori_portata`): the **Dreamlands** (Ulthar, Zoog Village, Dylath-Leen with the Bounty Office, the dream paths) and the **Yithian Library**, which you reach only through a mechanic (dreaming, abduction by the Yithians). **Teleport** and **Vision** never choose them. Since 17 December 2026 (the user's decision) **you enter the dream only by dreaming**: in an out-of-reach room you cannot create a **Psychic Anchor** or a **Material Anchor**, and you cannot open a **Portal** or a **Divine Portal** from there; **Gate** and **Summon** do not take anyone into an out-of-reach room from outside (within the same zone, for example between two places in the Dreamlands, they work). An anchor created earlier in one of those rooms dissolves at the moment of the recall, and the other one counts if there is one. The refusals come before you pay the mana. Since 22 December 2026 there is one exception: a **Yithian**, in their own body, can anchor the **Yithian Library**, their home, and return there with **Word of Recall**; no Portal opens towards that anchor, though, because it would let anyone in. You enter the Dreamlands, as always, with SLEEP and DREAM and with the Dream Magic spells.

### Spells that work only on objects

Seven spells work on an object and, according to the source, risk destroying it: **Consistence**, **Permanence**, **Universality**, **Blade of Fury**, **Recharge**, **Animate Weapon** and **Personalize Weapon**. **Clerical Symbol**, which risks nothing, joins them. They accept **only an inanimate object** as a target: on a character, an NPC, a room or an exit the cast is refused before it begins, and no mana is spent.

The rule exists for a precise reason, documented in the staff chapter: before the full audit, `CAST CONSISTENCE` with no arguments targeted the caster, and the risk of "destroying the object" could **delete the character from the database**: your own, or that of another player who was present.

Since 15 December 2026 these spells also have a real effect. **Permanence** makes the object indestructible: it no longer wears out in combat, Entropy, Heatstrike and Acid Rain do not corrode it, and it no longer breaks under the other Thaumaturgy spells. **Consistence** acts on what decays, that is corpses: the countdown before they crumble starts over; on an object that does not decay, the spell stops before the risk and says so. **Clerical Symbol** consecrates a piece of jewelry: whoever carries it deals a quarter more damage with **Exorcism** (`MOLTIPLICATORE_ESORCISMO_CON_SIMBOLO`). **Create Potion** encloses one of the non-hostile spells you know, and the potion releases it on whoever drinks it with `drink`.

### Success percentage and the target's saving roll

At the end of channeling (if it was not interrupted) the game rolls for the spell's success. The percentage depends on the average of the rating in Spell Casting and the rating in the specific skill, with a small additional contribution from the **Spell Mastery** skill (`spell_mastery`); the source publishes no exact formula, so this too is a design choice (clamped between a minimum of 5% and a maximum of 95%, so that a cast is never either impossible or guaranteed).

For spells marked as **hostile** (an unwilling target, flagged with ⚔ in the catalog) a **saving roll** by the target is then applied, confirmed by *helps/spell_casting.txt*: the character who is hit tries to resist with their own **Self Discipline** skill (already described elsewhere as a general source of "magic resistance") plus half of their Wisdom score, against the same skill average that decided the caster's success. The port implements this roll as all-or-nothing (resisted = no effect, failed = full effect) instead of the continuous percentage reduction suggested by the source: a declared simplification, needed to avoid adding a "partial effectiveness" parameter to every one of the 235 effect functions the spell registry now contains.

### The sanity cost of forbidden magic

*helps/sanity.txt* confirms that casting certain spells is among the many factors that wear down a character's sanity but, as with much of the sanity system, it does not specify which spells or by how much. The port chose to apply a small sanity cost (1 to 3 points, at random) to every spell whose **required skill** belongs to one of the families explicitly tied to forbidden knowledge or cosmic horror: **Necromancy**, **Elder Magic**, **Chaos Magic**, **Way of the Conjurer**, **Voodoo** and **Divine Magic**. The choice is made at the level of the whole family (skill), not of the single spell (unlike the "hostile" tag, which is per spell), and it is explicitly declared as such in the source code. The cost is paid as soon as channeling begins (together with the mana), not when the effect succeeds: exactly the same logic as mana being spent even on a failure.

### Catalog table legend

In the catalog that follows, the **⚔** symbol before a name marks a **hostile** spell (an unwilling target, subject to the saving roll described above); the **🚫** symbol marks a spell that the original source explicitly declares **disabled** and that therefore, in this port, always fails honestly instead of producing its effect (see the dedicated section further below). The "Target" column shows whether the spell requires an explicit target in order to be cast.

## Complete spell catalog

The complete registry (`world/spells.py`) counts **235 spells**, each with a dedicated effect function in `world/magic.py` (none is left without an implemented mechanical effect: the generic safety net in `_esegui_effetto()` exists only for some future spell added to the registry before it has a function of its own). The following tables group them according to the family/skill organization already present in the source file, which in turn reflects the order of discovery during the exhaustive scan of the original site, from the six "historic" spells of the first implementation to the prerequisite-skill families discovered later in the project.

#### Fundamental spells

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Cure Light | Cure Light | 8 | yes | A basic healing spell. |
| ⚔ Shocking Grasp | Shocking Grasp | 10 | yes | Discharges lightning through the caster's touch, damaging the target. |
| Bless | Bless | 6 | yes | Temporarily improves the ability to hit in combat. |
| Detect Magic | Detect Magic | 5 | no | Senses the presence of magic nearby. |
| Mask Self | Mask Self | 6 | no | Disguises the caster's appearance with an illusion (cast it again to remove it). |
| Clairvoyance | Clairvoyance | 10 | no | Sees from afar in one direction, without moving. |

#### Mage and Occult Master ("Mage/Occult Master" family)

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Absorb Magic | Absorb Magic | 15 | no | Grants extra protection against magical attacks, absorbing and dissipating part of the spells aimed at the caster. |
| ⚔ Blindness | Blindness | 12 | yes | Leaves the target unable to see. |
| Brand | Brand | 25 | yes | Imprints a randomly chosen element (Flame, Frost, Acid or Lightning) on a weapon that is not yet branded, permanently if the attempt succeeds - but the weapon may be destroyed in the attempt. |
| ⚔ Burning Hands | Burning Hands | 12 | yes | Hurls a burst of flame from the hands, dealing fire damage. |
| ⚔ Call Lightning | Call Lightning | 20 | no | Calls lightning down on every character outdoors in the same area as the caster - works only outdoors, in bad weather. |
| Calm | Calm | 10 | no | Reduces fear and rage, can stop a fight, and temporarily reduces the ability to hit and damage. |
| Cancellation | Cancellation | 20 | yes | Removes the active magical effects on a target (the original page gives no details: effect chosen here by analogy with Dispel Magic). |
| ⚔ Charm Person | Charm Person | 18 | yes | Enslaves a victim, who will follow and obey the caster's orders if the spell succeeds. Non-player creatures only, at most three entranced at a time. |
| Continual Light | Continual Light | 8 | no | Creates a sphere of arcane light that never goes out, providing light indefinitely. |
| Create Food | Create Food | 10 | no | Forms a bundle of edible fruit and vegetables out of thin air. |
| Create Spring | Create Spring | 12 | no | Summons a magical spring of sparkling water, not permanent. |
| Detect Hidden | Detect Hidden | 8 | no | Lets the caster see hidden or concealed objects and creatures of the caster's level or lower. |
| Detect Invis | Detect Invis | 8 | no | Lets the caster see invisible objects and creatures of the caster's level or lower. |
| Dispel Magic | Dispel Magic | 20 | yes | Removes the active magical effects on a target (the original page gives no details: effect chosen here to fit the name). |
| Elemental Shield | Elemental Shield | 18 | no | Wraps the caster in protection against an element (the original page gives no details: a design choice by analogy with the other elemental defensive magic). |
| Enchant Armor | Enchant Armor | 20 | no | Strengthens a piece of armor with protective magic: each successful cast raises its level by 1 and improves its armor class by 1-2 points, but a failed attempt may damage or destroy it (the risk rises with each further successful cast). |
| Enchant Weapon | Enchant Weapon | 20 | no | Strengthens a weapon with magic: each successful cast improves its hit and damage and raises its level by 1; several casts are possible on the same weapon, but the risk of damaging it rises with each success. |
| ⚔ Faerie Fire | Faerie Fire | 10 | yes | Attack spell that raises the victim's armor class (making the victim easier to hit) by 2 points per caster level. |
| Faerie Fog | Faerie Fog | 10 | no | Reveals invisible or hidden characters and objects in the room. |
| ⚔ Fire Breath | Fire Breath | 22 | yes | A powerful breath of fire against a target (part of the 'Breath Magic' family: Acid/Fire/Frost/Gas, each more or less effective against different natural immunities). |
| ⚔ Fireball | Fireball | 25 | yes | Creates a large sphere of fire hurled at the target: the damage comes both from the impact and from the heat of the flames. |
| Fly | Fly | 15 | no | Lets the caster float in the air: moving becomes easier and less tiring, but you cannot fly underwater. |
| ⚔ Frost Breath | Frost Breath | 22 | yes | A powerful freezing breath against a target ('Breath Magic' family, see Fire Breath). |
| ⚔ Greater Possession | Greater Possession | 30 | yes | Like Lesser Possession, but it also works on more powerful NPCs: moves the caster's mind into the body of an NPC, usable as their own until they return with the RETURN command or that body dies. |
| Harden Skin | Harden Skin | 15 | no | The first of a series of defensive spells (Bark / Stone / Iron / Steel Skin) that harden the caster's skin, making them more resistant to damage; each in the series is harder and more mana-costly than the one before. |
| Haste | Haste | 15 | yes | Temporarily raises the target's Dexterity, making them faster and more agile in combat (its opposite, Slow, lowers it). |
| Identify | Identify | 12 | yes | Reveals an object's raw statistics, any magical effects, special flags and areas of origin - the same information as the Lore skill (LORE), but it also depends on Spell Casting. |
| Invis | Invis | 15 | yes | Makes the target invisible; the effect vanishes on entering combat, and higher-level characters can still see them. |
| ⚔ Lesser Possession | Lesser Possession | 20 | yes | Moves the caster's mind into the body of a weak NPC, usable as their own; if the possessed body dies, the mind returns unharmed to its own body (also on command, with RETURN). |
| ⚔ Magic Missile | Magic Missile | 10 | yes | Hurls numerous bolts of energy at the target (the middle version of the Zap/Magic Missile/Magic Zapper family, in increasing order of power). |
| Mass Invis | Mass Invis | 30 | no | Makes every character in the caster's group invisible, the caster included. |
| ⚔ Mute | Mute | 12 | yes | Leaves the victim speechless, preventing them from casting spells with a verbal component and from using IC communication until the effect wears off. |
| Negate Alignment | Negate Alignment | 15 | yes | Removes alignment-based auras from an object, letting other characters use it. |
| Pass Door | Pass Door | 12 | no | Lets the caster pass through most closed doors. |
| Portal | Portal | 25 | no | Creates a two-way arcane rift in space, similar in function to the Gate spell but handier for anyone who has to shuttle back and forth between two places. |
| Remove Invis | Remove Invis | 10 | yes | Removes invisibility from an object in the caster's inventory, making it visible to everyone again. |
| Shield | Shield | 20 | no | A more powerful version of Mana Shield: surrounds the caster with a sphere of arcane energy that improves armor class and reduces damage taken (you cannot have both shields active at once). |
| ⚔ Sleep | Sleep | 15 | yes | Plunges the target into a deep sleep from which it can be very hard to wake them: like someone sleeping with SLEEP, they can use only information commands, and cannot wake on their own (see chapter 4). |
| Strength (spell) | Strength (spell) | 12 | yes | Temporarily raises the target's Strength. |
| ⚔ Summon | Summon | 25 | yes | Transports a character from another room to the caster's location; it is very hard to summon a higher-level character, and some rooms allow neither being summoned nor summoning. |
| Summon Familier | Summon Familier | 25 | no | Calls up a creature to serve the caster, completely obedient to their orders; the kind of creature depends on the caster's alignment. |
| Ventriloquate | Ventriloquate | 10 | yes | Throws the caster's voice, making it seem that another character spoke the given message. |
| Water Breathing | Water Breathing | 10 | yes | Lets those who are not native to underwater environments breathe underwater without taking damage from lack of oxygen. |
| Word of Recall | Word of Recall | 15 | no | Works together with Psychic Anchor or Material Anchor: once a room has been anchored, this spell transports the caster there. |
| ⚔ Teleport | Teleport | 20 | yes | Transports the target to a random place in the world: an interesting, and potentially lethal, way to explore. Never to private places, the Dreamlands or the Yithian Library. |

#### Spells of the advanced professions

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| ⚔ Acid Blast | Acid Blast | 20 | yes | Hurls a powerful blast of acid at an enemy, causing severe chemical burns and damage. |
| ⚔ Acid Breath | Acid Breath | 22 | yes | A powerful breath of acid against a target ('Breath Magic' family: Acid/Fire/Frost/Gas/Lightning, each more or less effective against different natural immunities - see Fire/Frost/Gas Breath). |
| ⚔ Gas Breath | Gas Breath | 22 | no | Unlike the other Breaths (aimed at a single target), this one strikes everyone in the room except the caster. |
| ⚔ Lightning Breath | Lightning Breath | 22 | yes | A powerful electric breath against a target ('Breath Magic' family, see Acid/Fire/Frost/Gas Breath). |
| ⚔ Age | Age | 18 | yes | Increases the target's age: since in CthulhuMUD you can die of old age, it is treated as a true attack spell, and the victim defends itself. |
| Youth | Youth | 18 | yes | Reduces the target's age: the opposite of Age. |
| Aura | Aura | 10 | no | Surrounds the caster with a glow that reflects their current alignment; it can strike fear into those whose alignment differs from the caster's. |
| ⚔ Cause Light | Cause Light | 10 | yes | The weakest of the Cause Wounds family: a burst of pain that damages the victim's internal organs from the inside. |
| ⚔ Cause Serious | Cause Serious | 16 | yes | The middle version of the Cause Wounds family: more painful than Cause Light, but also harder to cast. |
| ⚔ Cause Critical | Cause Critical | 22 | yes | The most powerful of the Cause Wounds family before Harm: severe internal damage, very hard to cast successfully. |
| ⚔ Harm | Harm | 28 | yes | The peak of the Cause Wounds family (after Light/Serious/Critical): the most powerful and the hardest to cast successfully. |
| ⚔ Chain Lightning | Chain Lightning | 25 | no | Creates a bolt of lightning that bounces around the room, striking everyone present (caster included) over and over until its charge is spent. |
| ⚔ Chill Touch | Chill Touch | 14 | yes | Damages the victim and at the same time lowers their Strength with an icy touch. |
| ⚔ Colour Spray | Colour Spray | 18 | yes | Shoots vivid flashes of color from the caster's fingers, dazzling the enemy and dealing the type of elemental damage it is most vulnerable to. |
| Control Weather | Control Weather | 15 | no | Alters the weather of the whole area, making it BETTER (clear and sunny) or WORSE (cloudy and stormy) depending on the choice given. |
| Create Buffet | Create Buffet | 18 | no | A boosted version of Create Food: forms numerous bundles of edible fruit and vegetables, more of them the higher the caster's skill. |
| Create Water | Create Water | 8 | yes | Fills an empty container with pure water. |
| Cure Blindness | Cure Blindness | 14 | yes | Removes blindness from a character, letting them see again. |
| Cure Critical | Cure Critical | 22 | yes | The most powerful of the classic healing spells before Heal: restores large amounts of hit points, but costs more mana and takes more time than Cure Light/Serious. |
| Heal | Heal | 28 | yes | The peak of the Cure Light/Serious/Critical family: restores the greatest amount of hit points among these spells, but is also the hardest to cast successfully. |
| Cure Disease | Cure Disease | 16 | yes | Removes an infectious disease from a character, curing the debilitating effects of a spell such as Plague. |
| Cure Poison | Cure Poison | 12 | yes | Heals a poisoned character, removing the harmful effects. |
| Cure Serious | Cure Serious | 16 | yes | The middle version of the healing family: more effective than Cure Light, but also harder to cast. |
| ⚔ Curse | Curse | 18 | yes | Makes the victim's soul unclean and weakened, lowering their ability to hit and their resistance to spells. |
| ⚔ Demonfire | Demonfire | 25 | yes | Summons a horde of demons from the infernal depths to inflict severe damage on the target. |
| Detect Poison | Detect Poison | 6 | no | Senses the presence of poison in food or drink close at hand. |
| ⚔ Dispel Evil | Dispel Evil | 18 | yes | Calls down divine wrath to damage an evil enemy (see also Dispel Good, its counterpart). |
| ⚔ Dispel Good | Dispel Good | 18 | yes | Calls down divine wrath to damage a good enemy (see also Dispel Evil, its counterpart). |
| ⚔ Earthquake | Earthquake | 28 | no | Violently shakes the ground beneath everyone in the room, caster excluded, dealing impact damage to all (original page missing from the scanned corpus: effect chosen by analogy with Chain Lightning/Call Lightning, other area spells that are already documented). |
| ⚔ Energy Drain | Energy Drain | 20 | yes | Drains experience, mana and movement from the target. |
| Gate | Gate | 20 | yes | Instantly transports the caster to the same room as a target character (it does not take you into private rooms, nor into the Dreamlands or the Yithian Library from outside). |
| Holy Word | Holy Word | 28 | no | Summons a powerful angel that fights at the caster's side against an evil enemy. |
| Know Alignment | Know Alignment | 8 | yes | Reveals the target's current alignment. |
| Lesser Protection | Lesser Protection | 10 | no | A basic magical defense, coming before Globe of Protection/Sanctuary and cheaper than them (original page missing from the scanned corpus: effect chosen by analogy with the Harden Skin series, other "stepped" defensive spells that are already documented). |
| ⚔ Lightning Bolt | Lightning Bolt | 18 | yes | Hurls a crackling bolt of lightning at the target. |
| Locate Object | Locate Object | 12 | no | Reveals the location of all objects matching the given name, anywhere in the world (it does not say whether someone is carrying them, and some objects are invisible to this spell). |
| ⚔ Magefire | Magefire | 25 | yes | Hurls one or more blasts of arcane energy, each able to strip away the magical protections active on the target. |
| Mass Healing | Mass Healing | 30 | no | Sends out healing energy that heals all of the caster's allies and friends across a wide area. |
| ⚔ Plague | Plague | 20 | yes | Infects the victim with a highly contagious disease: it lowers their fighting abilities and may spread to others. |
| ⚔ Poison (spell) | Poison (spell) | 12 | yes | Weakens the victim and lowers their fighting abilities by inflicting poison on them. |
| Protection Evil | Protection Evil | 15 | no | Protects the caster from attacks by evil enemies, reducing damage taken from that alignment by a quarter (see also Protection Good, its counterpart). |
| Protection Good | Protection Good | 15 | no | Protects the caster from attacks by good enemies, reducing damage taken from that alignment by a quarter (see also Protection Evil, its counterpart). |
| Psychic Anchor | Psychic Anchor | 15 | no | Leaves part of the caster's psychic essence in a room, creating an anchor to return to with Word of Recall (private and out-of-reach rooms, such as the Dreamlands, cannot be anchored, except the Yithian Library by a Yithian; the anchor breaks on death, on disconnection, or as soon as it is used). |
| Regeneration | Regeneration | 15 | yes | Increases the target's natural healing rate for as long as the spell lasts. |
| Remove Curse | Remove Curse | 15 | yes | Removes an active curse from a character. |
| Remove Fear | Remove Fear | 12 | yes | Cancels the effects of the Fear spell on a character, who would otherwise flee (or remain unable to attack) until the effect wears off on its own. |
| Vision | Vision | 12 | no | Grants the caster a brief glimpse, blurred but real, of a distant place (original page missing from the scanned corpus: effect chosen by analogy with Clairvoyance/Scrying, other remote-perception magic that is already documented). |
| ⚔ Weaken | Weaken | 14 | yes | Temporarily lowers the target's Strength, weakening their offensive capabilities in combat. |
| Frenzy | Frenzy | 20 | yes | Sends the target into an insane rage during combat: effects similar to Berserk, with a great boost to fighting ability and magic resistance, but also the inability to retreat even when on the brink of death. |
| Create Potion | Create Potion | 20 | no | Mixes herbs and ingredients in the hope of getting something useful: creates a random magic potion with random effects, with no way to choose which. The potion releases on whoever drinks it (DRINK) one of the caster's non-hostile spells. |
| Vocalize | Vocalize | 10 | yes | Lets the target cast spells without a verbal component: even if muted, they can keep casting as long as they also have this effect. |

#### Body Control

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Asceticism | Body Control | 15 | no | Temporarily suspends the caster's need for food and water: for the duration of the effect, they will not suffer the effects of hunger or thirst. |
| ⚔ Burden of Blubber | Body Control | 15 | yes | Makes the target grow fat on the spot, inflicting a series of negative effects typical of obesity. |
| ⚔ Burning Thirst | Body Control | 15 | yes | Draws most of the moisture out of the victim's body, dehydrating them and inflicting a terrible thirst. |
| Change Size | Body Control | 12 | no | Lets the caster increase or decrease the size of their own physical body. |
| ⚔ Free Grog | Body Control | 12 | yes | Makes the target drunk on the spot. |
| ⚔ Ghastly Sobriety | Body Control | 15 | yes | Instantly removes all alcohol from the target's blood and brain, canceling the effects of drunkenness at once - but leaving them with a violent headache. |
| ⚔ Gnawing Hunger | Body Control | 15 | yes | Inflicts a powerful, ferocious hunger on the target, causing severe weakness and other negative effects. |
| ⚔ Hallucinate | Body Control | 20 | yes | Badly confuses the target's mind, bringing figments of their imagination to life through arcane magic: the hallucinations can be dangerous both to the target and to anyone near them. |
| Relax | Body Control | 12 | yes | Increases the target's resistance to sanity loss. |
| Slender Lines | Body Control | 15 | yes | Removes a large amount of fat from the target, curing their obesity and removing its negative effects. |

#### Necromancy

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Animate Dead | Necromancy | 25 | yes | Reanimates a corpse, creating a soulless zombie that is completely obedient to the caster. |
| 🚫 Lich | Necromancy | 40 | no | Would permanently transform the caster into an undead Lich. |
| ⚔ Darkness | Necromancy | 18 | no | Fills the entire room with a magical wave of darkness for 30 seconds: anyone inside can no longer see the room (LOOK) unless they carry a lit light source or have the Infravision spell (see world/illuminazione.py). |
| Mummify | Necromancy | 25 | yes | Reanimates a corpse, creating a soulless mummy that is completely obedient to the caster. |
| ⚔ Desecrate | Necromancy | 20 | no | Fills the entire room with an evil aura, temporarily turning it into unholy ground: characters of good alignment who are present take damage simply for being there. |
| Soul Blade | Necromancy | 22 | no | Creates an enchanted magic sword, forged from the caster's very soul. |
| Doppelganger | Necromancy | 25 | no | Creates an undead replica of the caster, usable as a familiar at their side. |
| Spring of Blood | Necromancy | 15 | no | Conjures a magic fountain of fresh blood. |
| ⚔ Fist of Azathoth | Necromancy | 40 | yes | A powerful attack spell that can kill the target instantly. |
| ⚔ Unrest | Necromancy | 22 | no | Spreads an evil aura through the area, increasing the chance that the corpses there rise spontaneously as undead monsters. |

#### Divine Magic

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| ⚔ Mortalize | Divine Magic | 35 | yes | Removes the divine, invulnerable nature of an Immortal (staff). |
| ⚔ Summon Old | Divine Magic | 30 | yes | Teleports a specific Immortal (staff) to the caster's current location. |
| Soul Guard | Divine Magic | 20 | yes | Shields the target's soul from the effects of their own actions: their alignment will not be affected, for example by killing characters of various alignments. |

#### Dream Magic (the Dreamlands)

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Trance | Dream Magic | 15 | yes | Improves the target's dreaming ability, making it more likely that they slip into the Dreamlands while dreaming. |
| ⚔ True Dreaming | Dream Magic | 25 | yes | Drags the target wholly into the world of their own dreams: the physical body is projected into the Dreamlands, severing its tie to the real world. |
| Rude Awakening | Dream Magic | 18 | yes | Thrusts a sleeping target out of their dream, waking them with a start and bringing them back to the real world. |
| ⚔ Recurring Dream | Dream Magic | 18 | yes | Sends a waking target back to the exact spot where they were the last time they dreamed. |
| ⚔ Enchanted Sleep | Dream Magic | 20 | yes | Plunges the target into a very deep sleep that carries them straight across into the realm of their own dreams. |
| ⚔ Accursed Sleep | Dream Magic | 22 | yes | Like Enchanted Sleep, it plunges the target into a deep, immediate sleep - but hurls them into a dangerous nightmare instead of a safe dream. |

#### Mental Magic / Astral Walk

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Astral Walk | Mental Magic | 20 | no | Detaches the caster's mind from their physical body, transferring it into their astral body. |
| ⚔ Astral Blast | Mental Magic | 22 | yes | Deals damage to an astral body - the only way to strike someone while they are detached in Astral Walk. |
| ⚔ Mind Meld | Mental Magic | 22 | yes | A powerful attack spell that delivers a mighty psionic blow to the target's mind, temporarily crippling it: it imposes a -5 penalty to Intelligence and makes any activity requiring deep concentration difficult until the effect wears off. |

#### Way of Nature

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Create Seed | Way of Nature | 10 | no | Creates the seed of a tree. |
| Drain Vitality | Way of Nature | 15 | yes | Drains mana from a real tree, transferring it to the caster; the tree then rests for ten minutes. |
| ⚔ Insect Curse | Way of Nature | 18 | no | Summons numerous swarms of low-level insects to infest the current area, tormenting anyone who is there. |
| Wolfbite | Way of Nature | 30 | yes | Offers the target the wolf's bite: they become a Werewolf if they accept with WERE ACCEPT within two minutes. Only another player with no subrace: never yourself, never an NPC. |

#### Way of the Duellant

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| ⚔ Magical Duel | Way of the Duellant | 20 | yes | Starts an arcane duel with an enemy: instead of the usual combat techniques, the two contenders use the sheer force of their magical powers to overwhelm each other. |
| Mental Shield | Way of the Duellant | 18 | no | Wraps the caster in a mystic aura that absorbs some forms of mental and magical attack. |
| ⚔ Psi Twister | Way of the Duellant | 28 | no | A powerful attack spell that unleashes the force of the caster's mind, dealing significant damage to everyone else in the room. |
| Telekinesis | Way of the Duellant | 15 | no | Uses the power of the mind to move an object from an adjacent room to the caster's current location. |
| ⚔ Terror of the Old | Way of the Duellant | 22 | yes | Creates a terrifying image of Hastur the Unspeakable. |
| ⚔ Wrath of Cthugha | Way of the Duellant | 35 | yes | Unleashes a powerful ball of fire against the target. |
| ⚔ Wrath of Ithaqua | Way of the Duellant | 30 | yes | Much like Wrath of Cthugha, but creates a large snowball that deals stun damage instead of lethal damage: it knocks the victim out instead of killing them. |

#### Taumathurgy

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Animate Weapon | Taumathurgy | 20 | yes | Calls a weapon back to its owner, especially useful if the weapon was lost or the owner recently died. |
| Consistence | Taumathurgy | 15 | yes | Stabilizes a decaying object, preventing it from rotting any further: a corpse starts its time before crumbling over again. |
| Permanence | Taumathurgy | 25 | yes | Makes a magic object resistant to every form of damage, almost indestructible: it does not wear out in combat and spells do not corrode it. |
| Recharge | Taumathurgy | 18 | yes | Refills a magic object that has a limited number of charges (such as some wands or staves), making it usable again. |
| Universality | Taumathurgy | 15 | yes | Allows an object to exist in every zone and area. |
| Personalize Weapon | Enchant Weapon | 15 | yes | Imbues a weapon with part of the caster's life force, preventing anyone else from using it. |

#### Elder Magic

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Armor of Ygolonac | Elder Magic | 25 | yes | Creates an arcane shield around the target that reduces physical combat damage by 75% (declared simplification: the source limits the reduction to slashing/piercing/bludgeoning damage only, but this port does not distinguish between types of physical damage). |
| ⚔ Curse of the Hunter | Elder Magic | 35 | yes | Summons a Hunting Horror to fight against the caster's enemies. |

#### Clerical Magic, Elemental Combat and Protective Magic

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Clerical Symbol | Clerical Magic | 12 | yes | Turns an ordinary piece of jewelry into a holy symbol. Whoever carries it deals a quarter more damage with Exorcism. |
| ⚔ Revenge of Cthugha | Elemental Combat | 20 | yes | Makes the target more vulnerable to fire damage. |
| ⚔ Revenge of Ithaqua | Elemental Combat | 20 | yes | Makes the target more vulnerable to cold damage. |
| ⚔ Revenge of Tsathoggua | Elemental Combat | 20 | yes | Makes the target more vulnerable to weapon damage. |
| ⚔ Revenge of Yog | Elemental Combat | 20 | yes | Makes the target more vulnerable to lightning damage. |
| Globe of Protection | Protective Magic | 25 | no | Wraps the caster in a sphere of protective energy that drastically improves their armor class. |
| Sanctuary | Protective Magic | 25 | yes | Reduces all damage taken by the target by 50%. |
| Armor | Protective Magic | 15 | yes | Improves the target's overall armor class. |

#### Harden Skin: the four levels

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Bark Skin | Harden Skin | 10 | no | The weakest and cheapest of the four skin-hardening spells (Bark/Stone/Iron/Steel), each one harder to cast and more expensive than the one before. |
| Stone Skin | Harden Skin | 18 | no | The second level of skin hardening, more effective than Bark Skin. |
| Iron Skin | Harden Skin | 26 | no | The third level of skin hardening, more effective than Stone Skin. |
| Steel Skin | Harden Skin | 34 | no | The fourth and most powerful level of skin hardening. |

#### The Bless Family

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| ⚔ Dark Blessing | Bless | 6 | yes | Like Bless, but for the undead: cast on a living being, it acts instead as an attack spell and deals damage. |
| Bestow Blessing | Bless | 15 | yes | Places a blessing on a fountain or spring: anyone who drinks from it receives the benefit of Bless, but an undead creature that drinks takes damage. |

#### Frenzy

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Blade of Fury | Frenzy | 20 | yes | Wreathes a weapon in furious magical flames, greatly increasing the damage it deals. |

#### Elemental Shield: shields, blessings and words

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Fire Shield | Elemental Shield | 20 | no | Creates an elemental barrier that damages anyone who hits the caster in combat. |
| Frost Shield | Elemental Shield | 20 | no | Like Fire Shield, but made of ice. |
| Lightning Shield | Elemental Shield | 20 | no | Like Fire Shield, but made of lightning. |
| Blessing of Cthugha | Elemental Shield | 28 | no | Halves fire damage (in the port: all magical damage). One elemental Blessing at a time. |
| Blessing of Ithaqua | Elemental Shield | 28 | no | Halves cold damage (in the port: all magical damage). One elemental Blessing at a time. |
| Blessing of Yog | Elemental Shield | 28 | no | Halves lightning damage (in the port: all magical damage). One elemental Blessing at a time. |
| Blessing of Tsathoggua | Elemental Shield | 28 | no | Halves weapon damage (all physical damage). One elemental Blessing at a time. |
| Word of Cthugha | Elemental Shield | 18 | no | Grants resistance (not full immunity) to fire damage. |
| Word of Ithaqua | Elemental Shield | 18 | no | Grants resistance to cold damage. |
| Word of Yog | Elemental Shield | 18 | no | Grants resistance to lightning damage. |
| Word of Tsathoggua | Elemental Shield | 18 | no | Grants resistance to weapon damage. |

#### Breath Magic: the sixth breath

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| ⚔ Stun Breath | Stun Breath | 20 | yes | Exhales a concussive breath that stuns the target instead of dealing direct damage. |

#### Way of the Conjurer

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| Call Pet | Way of the Conjurer | 15 | no | Calls back to the caster's side a follower that has been lost or separated from them. |
| Create Figurine | Way of the Conjurer | 15 | yes | Turns one of the caster's followers into a small figurine, easy to carry around. |
| Dimensional Pouch | Way of the Conjurer | 15 | no | Opens a rift in space that gives immediate access to the contents of the caster's locker. |
| ⚔ Elder Watcher | Way of the Conjurer | 30 | no | Summons a powerful Watcher to guard the room; it will attack the first character who enters. |
| Summon Spirit | Way of the Conjurer | 25 | no | Summons a magical, sentient spirit into the caster's service, capable of casting spells. |
| Lesser Creation | Way of the Conjurer | 12 | no | Forms out of thin air an object chosen from a boat, a bag or a tool (a shovel). |
| Greater Creation | Way of the Conjurer | 25 | no | Like Lesser Creation, but with a different list of objects: an anvil, a lump of amber, a set of chains or a shield. |

#### Chaos Magic

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| ⚔ Cause Riot | Chaos Magic | 30 | no | Unleashes the forces of chaos over the entire area, driving the NPCs mad and making them aggressively dangerous. |
| Change Sex | Chaos Magic | 10 | yes | Temporarily changes the victim's gender. |
| ⚔ Chaos | Chaos Magic | 28 | no | Opens a channel to the pure arcane forces of the universe, which tear at the caster and the entire room: easy to cast, extremely hard to protect yourself from. |
| ⚔ Entropy | Chaos Magic | 20 | yes | Wraps the target in an energy field that damages their equipment, making it less useful or entirely unusable. |

#### Single spells

| Name | Required skill | Mana cost | Target | Effect |
|---|---|---|---|---|
| ⚔ Acid Rain | Acid Blast | 30 | no | Creates an acid downpour over the entire area, damaging both the characters and their equipment. |
| ⚔ Agony | Manipulation | 25 | yes | A powerful attack spell that can deal significant damage to a character in the caster's room. |
| ⚔ Fear | Manipulation | 20 | yes | Can only be cast on someone engaged in combat: if it succeeds, the victim stops fighting and flees in terror (or, if they cannot flee, is still left unable to attack). |
| ⚔ Paralysis | Manipulation | 28 | yes | Drastically reduces the target's mobility: they can only defend themselves, never attack. |
| Confuse Hunters | Invis | 12 | no | Hides the caster's tracks, preventing anyone from following them successfully. |
| ⚔ Consecrate Doll | Voodoo | 20 | yes | Combines a blank voodoo doll with some of the target's hair (see CUT) to create a personalized doll, which can then be used with VOODOO STAB/TWIST/TEAR to inflict pain and damage on the victim wherever they are. |
| Counter Magic | Cancellation | 15 | yes | Dispels a single active magical effect on the target (unlike Cancellation/Dispel Magic, which remove them all at once). |
| Dispel Room | Cancellation | 25 | no | Attempts to remove the active magical effects on the entire room (which can be checked with RAFFECTS). |
| Create Grimoire | Spell Casting | 10 | no | Creates a magic book in which to record the Disciplines found around the world (no Discipline system exists yet in this port: for now the grimoire remains a real but purely decorative object, ready for when that system is built). |
| ⚔ Curse of the Mummy | Curse | 28 | yes | A much more powerful version of the Curse spell. |
| Destroy Portal | Portal | 10 | yes | Closes a single portal. |
| Dispel Portals | Portal | 15 | no | Closes all the portals in the room. |
| Divine Portal | Portal | 35 | no | Like Portal, but able to cross zone boundaries to reach the target. |
| Personalize Portal | Portal | 10 | yes | Locks a portal, preventing anyone but the caster from passing through it. |
| Detect Evil | Detect Evil | 5 | no | Reveals the alignment of those nearby: evil characters appear wrapped in a red aura. |
| Detect Good | Detect Good | 5 | no | Reveals the alignment of those nearby: good characters appear wrapped in a green aura. |
| ⚔ Exorcism | Clerical Magic | 30 | yes | A powerful attack spell designed to do grievous harm to the undead: it calls down a burst of holy energy. |
| Farsight | Vision | 10 | yes | Briefly reveals the exits of the rooms adjacent to the target's, as if their gaze reached beyond the walls. |
| ⚔ Fatigue | Harm | 18 | yes | An attack spell that saps the target's vitality, draining their movement and weakening their Strength. |
| ⚔ Flamestrike | Flamestrike | 30 | yes | Calls down a huge column of intense flame on the victim, dealing heavy fire damage. |
| Giant Strength | Strength (spell) | 20 | yes | A more powerful version of the Strength spell. |
| Godlike Strength | Strength (spell) | 32 | yes | An even more powerful version of Giant Strength. |
| ⚔ Heatstrike | Fireball | 20 | yes | Directs a powerful blast of heat at the opponent's wielded weapons, damaging them, with a chance of making the opponent drop them. |
| Incognito | Mask Self | 15 | yes | Like Mask Self, but the NPC chosen as the disguise does not have to be in the same room as the caster. |
| 🚫 Metamorphosis | Mask Self | 20 | no | Would disguise the caster as an inanimate object. |
| Infravision | Vision | 8 | yes | Lets you see in the most complete darkness, including the darkness created by the Darkness spell. |
| Lesser Oracle | Clairvoyance | 15 | no | Summons an oracular spirit that brings the caster a cryptic message from the Gods. |
| Mage Light | Continual Light | 5 | no | Gathers the light around the caster into a small sphere, a light source that lasts a long time (but not indefinitely, unlike Continual Light). |
| ⚔ Zap | Magic Missile | 6 | yes | The weakest of the Zap/Magic Missile/Magic Zapper family: hurls a single bolt of purple energy at the target. |
| ⚔ Magic Zapper | Magic Missile | 20 | yes | The most powerful of the Zap/Magic Missile/Magic Zapper family: hurls as many bolts as Magic Missile, but each one twice as powerful. |
| Magical Campfire | Spell Casting | 15 | no | Creates an arcane campfire that speeds up the recovery of those resting beside it; unlike the CAMP command, it also works in indoor rooms. It restores hit points and movement, not mana. |
| Mana Shield | Shield | 12 | no | Wraps the caster in a sphere of arcane energy that improves armor class and reduces damage taken: a weaker, cheaper version of Shield. |
| Mana Storage | Brew | 0 | no | Consumes all of the caster's mana to create a small pill from it (about one fifth of the total), to be eaten later to recover it. |
| Mana Transfer | Spell Casting | 10 | yes | Transfers part of the caster's mana to another character. |
| Material Anchor | Psychic Anchor | 25 | no | Like Psychic Anchor, but creates a magical focal point that survives death, disconnection and even the use of Word of Recall - and can be used more than once. Like Psychic Anchor, it cannot be made in private or out-of-reach places, except the Yithian Library by a Yithian. |
| Power Word | Spell Casting | 8 | no | A generic spell whose effect depends on the word spoken and on the exact context (usually part of a quest): on its own it does nothing. |
| ⚔ Primal Scream | Voice | 22 | yes | Uses arcane energy to amplify the caster's voice into a scream that damages the target. |
| Refresh (spell) | Refresh | 8 | yes | Restores a small amount of movement. |
| Restore Limb | Restore Limb | 20 | yes | Restores the use of an injured limb. |
| ⚔ Silence | Mute | 20 | no | Like Mute, but for the entire room: anyone inside suffers its effects until they leave. |
| ⚔ Slow | Haste | 15 | yes | The opposite of Haste: temporarily lowers the target's Dexterity, slowing them down in combat. |
| Step Lightly | Refresh | 15 | yes | Like Refresh, but restores a much larger amount of movement. |
| True Invis | True Invis | 40 | no | A much more powerful version of Invis: it lasts longer, stays active even when entering combat, and hides the caster even from those who can Detect Invis. |
| True Sight | Detect Magic | 15 | yes | Lets you see through the effects of Mask Self/Incognito, revealing the true identity of whoever used them. |

## Setting notes for the more unusual spells

Some spells are not mere numerical variants of "damage" or "healing": they hook into entire game systems or carry a particular narrative weight. They deserve a closer look of their own.

### Astral Walk and Astral Blast

**Astral Walk** (Mental Magic skill) is probably the most distinctive exploration spell in the game: it detaches the caster's mind from their physical body and transfers it into an astral body, leaving the original body helpless (but safe) where it stood. Exploring in astral form is deliberately made almost risk-free - most of the world's creatures cannot even perceive an astral body, let alone strike it - with a single, precise exception: **Astral Blast**, the only spell that can damage someone in this state. To return to your body you use the `return` command. Together, the two spells form a small sub-game of calculated risk: whoever masters both can explore the unknown in relative safety, but a duel between two mages who are both in astral form is a contest of its own, almost invisible to anyone else in the room.

### The Dream family and the Dreamlands

The six spells of the **Dream Magic** skill - Trance, True Dreaming, Rude Awakening, Recurring Dream, Enchanted Sleep and Accursed Sleep - hook into the Dreamlands system, the Lovecraftian dream dimension already present in the port (see the chapter on Places). **Trance** merely makes it more likely to slip spontaneously into the Dreamlands while dreaming naturally; **True Dreaming**, by contrast, is a direct and immediate leap that severs the target's tie to the real world, dragging their entire physical body into the realm of dreams. **Enchanted Sleep** and **Accursed Sleep** share the same "instant sleep that turns into a dream" mechanism, but with opposite narrative outcomes: the first guarantees a safe dream free of nightmares, the second hurls the victim into a dangerous nightmare - the difference between the two lies purely in the intent (healing or hostile) of the caster, not in the mechanism. Finally, **Rude Awakening** and **Recurring Dream** handle the way back: the first tears a dreamer away, bringing them abruptly back to reality, while the second does the opposite, sending a waking sleeper back to the exact spot of their last dream.

### Necromancy: creating and controlling the undead

The **Necromancy** skill gathers ten spells tied to death and the undead, the darkest thematic core of the magic system. **Animate Dead** and **Mummify** reanimate a corpse as a soulless zombie or mummy, completely obedient to the caster - the difference between the two is purely cosmetic/lore, not mechanical. **Doppelganger** goes further, creating an undead replica of the caster themselves, usable as a familiar at their side. **Desecrate** and **Unrest** fill a whole area with an evil influence: the first turns the room into unholy ground that damages anyone of good alignment who is there, the second increases the chance that the corpses in the area rise on their own as hostile monsters, without anyone needing to cast anything on them. **Fist of Azathoth**, the pinnacle of the family together with **Lich** (see below), is an attack spell that can kill the target instantly - and it still deals heavy damage even when the instant kill does not trigger.

### Voodoo: the personalized doll

The only spell of the **Voodoo** skill, **Consecrate Doll**, is the centerpiece of an entire subsystem that reaches beyond a simple `CAST`. To create the doll you need: a sufficient rating in the skill, a blank voodoo doll and some of the target's hair (obtained with the `cut` command); casting Consecrate Doll on those two components then yields a personalized doll bound to that specific victim. Once it is ready, the doll is handled with dedicated commands outside `CAST`: `voodoo stab` is little more than a painful warning, `voodoo twist` damages both the doll and the victim, while `voodoo tear` destroys the doll, inflicting very severe pain and damage - potentially lethal - on the victim, wherever they are in the world. It is the only way in the game to strike a target regardless of their location without needing a locating or travel spell.

### Possession: inhabiting other bodies

**Lesser Possession** and **Greater Possession** (the latter also able to work on more powerful NPCs) literally move the caster's mind into an NPC's body, which becomes usable exactly like your own character until you leave it with the `return` command or until that body dies - in which case the caster's mind returns unharmed to its original body. It is one of the few mechanics in the game that lets you temporarily "become" someone else.

### The magical duel and the Way of the Duellant

**Magical Duel** opens a dedicated arcane contest between two opponents, who for its duration stop using normal physical combat techniques and face each other with the sheer force of their powers: the dedicated command `duel off/def <mana>` lets you invest extra mana to temporarily strengthen your attack or defense over the course of the fight. It is the centerpiece of the entire **Way of the Duellant** skill, which also gathers the most devastating (and most dangerous to master) offensive spells in the game: **Wrath of Cthugha**, which can deal some of the highest damage in the whole registry - so much so that the source itself warns that more than one caster has been seriously hurt trying to master it - and its counterpart **Wrath of Ithaqua**, which delivers the same kind of power as stun damage rather than lethal damage.

### Elder Magic and Divine Magic: touching the power of the Immortals

Two distinct families share an unusual trait: they interact directly with the Immortals (the game's staff). **Mortalize** (Divine Magic) removes an Immortal's divine, invulnerable nature, making them - in theory - killable; **Summon Old** teleports a specific one to the caster's location. The source itself, and the port in turn, urges the utmost caution in using either: they are spells meant more for exceptional narrative situations agreed upon with the staff than for everyday use.

### Chaos Magic

The four spells of the skill of the same name share an aesthetic of pure instability. **Chaos** is described as easy to cast but extremely hard to protect yourself from: it opens a channel to the raw arcane forces of the universe, which wound everyone in the room, caster included. **Cause Riot** unleashes the same forces on an area-wide scale, driving the NPCs present mad and making them uncontrollably aggressive.

## Spells declared disabled or out of scope

### Explicitly disabled by the original source

Two spells in the registry are declared **disabled directly by the original site**, not by a choice of the port: the code still implements them as castable (they get through channeling and consume mana like any other spell), but their effect function always makes them fail with an honest narrative message, instead of producing the effect their name promises.

- **Lich** (Necromancy skill): would permanently transform the caster into an undead Lich. The original page states explicitly: *"NOTE: This spell is currently disabled"*. In this port, becoming a Lich remains possible **only** through the staff-only `subrace` command (see `world/sottorazze.py`), never by casting this spell - consistent with what the source itself declares.
- **Metamorphosis** (Mask Self skill): would disguise the caster as an inanimate object. The original page flags it just as explicitly as temporarily disabled. The port honors this disabling exactly as it does for Lich.

In both cases, trying to cast the spell produces an in-character message alluding to a power that "stalls halfway" - a way of making visible in the game, without breaking immersion with a technical error, that this power is deliberately kept out of reach.

### "Decorative" spells: no real mechanical effect to remove

A second, smaller group is not disabled by the source but declared by the port to be **purely decorative**: the spell is cast and succeeds normally, and in most cases it still produces a real object in the game world, but its "true" mechanical function depends on a supporting system that this port has not built (yet).

- **Create Seed** (Way of Nature): in the source, the seed created can be planted with the `plant` command, giving rise to a farming system. No such system exists yet in this port: the seed remains a real but purely decorative object.
- **Create Grimoire** (Spell Casting, received automatically on reaching a sufficient rating): in the source it is used to record the "Disciplines" that can be found around the world. No Discipline system exists yet in this port: the grimoire is a real object, ready for when that system may eventually be built.
- **Power Word** (Spell Casting, also automatic): its effect depends on the word spoken and on the exact context, normally part of a specific quest. No quest in this port requires it yet: on its own, today, it does nothing.
- **Universality** (Taumathurgy): would allow an object to exist in every zone and area of the world. This port imposes no zone restrictions on carrying objects, so there is no real limitation to remove: the spell remains castable (with the same chance of destroying the object in the attempt as the other Taumathurgy spells) but with no mechanical effect to cancel.

These four cases are the exception, not the rule: apart from these and the two disabled spells above, **all the other 229 spells in the registry have a real, verifiable mechanical effect** in `world/magic.py` - no silent gaps, no spell that "pretends" to work while doing nothing.
