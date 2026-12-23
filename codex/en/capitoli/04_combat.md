# Combat, Survival and Dangers

## 1. Combat

### How combat starts

The direct way to start a fight is the `kill <target>` command (`commands/cthulhu.py:CmdKill`), which starts combat by calling `avvia_combattimento()` on the caller. If the target is an NPC flagged as **protected** (`db.protetto`, typically law enforcement: police officers, border guards, sentries), `KILL` refuses and points you to `murder <target>`: `MURDER` always works, but if the target was protected it turns the attacker into a **criminal** (see §4). This KILL/MURDER distinction and its consequences are confirmed by the source (*helps/murder.txt*, *helps/criminal.txt*): *"Players who use MURDER to kill protected NPCs will automatically become criminals"*.

**Anyone who provides a service to players is untouchable** (a design choice of the port, not of the source): trainers, merchants, therapists, innkeepers and the clerk of the Bounty Office. No player can harm them or take control of them, by any means: `KILL` and `MURDER` refuse (unlike protected NPCs, not even at the price of becoming a criminal), and so do special moves, the vampire's bite, the voodoo doll, `TAME`, Yithian possession, the Lich's domination and **any spell** aimed at them, even harmless ones (Charm Person would turn them into followers and lead them away from their shop, Teleport would move them elsewhere). Area spells hit everyone else in the room, but not them, and an untouchable never enters combat. The refusal comes before the cast, so no mana is spent.

The reason is practical: the game depends on them. Kill a merchant and their shop disappears; kill Dr. Armitage and the Arkham starting room is left without its only spell trainer; kill a therapist and nobody in that town can treat sanity anymore. The protection is derived from the **role** (whoever has a shop, teaches, treats the mind, runs an inn or the Bounty Office), so it applies automatically to anyone added in the future as well. Staff still have `SLAY`.

Before anyone can attack a **newbie** (a non-remorted character between level 0 and 14), both `KILL` and `MURDER` are blocked unconditionally (`world/pk.py:uccidi_o_murder`, `e_newbie()`), a protection confirmed by the source: *"you cannot attack them for ANY reason"*. The source (*helps/newbie.txt*/*helps/newbies.txt*) protects levels 3-14, because levels 1-2 are spent in the newbie school; here there is no school and characters are born at level 0, so since 16 December 2026 the protection starts at level 0 (constants `LIVELLO_NEWBIE_MIN`/`LIVELLO_NEWBIE_MAX` in `world/pk.py`). In return **a newbie cannot attack other players** (monsters yes): before, a newbie could attack anyone and, once the fight was over, could not be attacked back. Automatic counterattacks remain free.

Besides deliberate attacks, combat can start automatically:

- **Aggro on sight**: a monster with `db.attacca_a_vista` attacks a character as soon as the character enters its room (`typeclasses/rooms.py:at_object_receive`), or when the monster itself wanders into an already occupied room (`world/mostri_movimento.py`, through the same shared function `world/mostri.py:tenta_aggro`). See §7 for the details of the level margin.
- **Automatic counterattack**: if a blow lands and the defender did not yet have a combat target of its own, it counterattacks automatically (`world/combat.py:_esegui_attacco`), even though it was not the one who typed `KILL` first.
- **AUTOASSIST**: if a member of your group is attacked, anyone who has turned on `AUTOASSIST` automatically jumps into the fray (`world/gruppo.py:assist_automatico`), as confirmed by the source (*helps/follow.txt*: *"If one member of the group is attacked, all the members of the group will automatically join the fight"*).
- **ASSIST between monsters**: when a bestiary monster is attacked, every other hostile monster in the same room that is not already engaged joins in against the same aggressor (`world/mostri.py:tenta_assist`, the equivalent of the source's `ASSIST-ALL` flag, *immhelp_flags.txt*). See §7 for the details and for what is **not** implemented from this family of flags.

`avvia_combattimento()` (`typeclasses/living.py`) also handles a few side effects of engaging: a body on an **Astral Walk** (`db.stati["astrale"]`) cannot be engaged normally (*"most mobs cannot attack astral bodies"*, confirmed by the source; only the Astral Blast spell can hit it); normal magical invisibility wears off when entering combat (confirmed by the source), but **True Invis** does not (*"does not immediately wear off when a character engages in combat"*, confirmed); anyone who was in `REST`/`SLEEP` gets back on their feet to fight; and facing a target with `db.orrore` set (that is, a frightening monster) immediately costs **sanity**, a real mechanic, not a cosmetic one, confirmed by the source (see §5).

**Resting and sleeping** (`world/posizione.py`). `REST` and `SLEEP` multiply regeneration (×3 and ×6) but make you easier to hit, and since 16 December 2026 they really restrict you: they cannot be used in combat; someone resting gets up on their own to walk away; **someone asleep** cannot walk and can only use `WAKE`, `STAND` and the information commands (`LOOK`, `SCORE`, `HELP`, `WHO`, `INVENTORY`, `EQUIPMENT`, `AFFECTS`…), plus every command outside the character (`OOC`, `QUIT`, `PAGE`, the channels). Anything else gets *"You are asleep: wake up first (WAKE or STAND)"*. Before, you could sleep while walking, talking and fighting, with six times the regeneration. Death puts you back on your feet.

**Magical sleep** (decision of 17 December 2026). Someone put to sleep by a spell (**Sleep**, **Enchanted Sleep**, **Accursed Sleep**) has the same restrictions as someone sleeping with SLEEP, but cannot wake on their own: `WAKE`, `STAND`, `REST` and `SLEEP` answer *"Your sleep is not natural: you cannot wake yourself up"* (in the Dreamlands too, where WAKE would otherwise take you back to the waking world), and other commands *"You are in a magical sleep..."*. The sleep ends on its own when the spell runs out (30 or 60 seconds), or when another character wakes them with `WAKE <name>`, which succeeds one time in two.

### Round resolution

Every combat round is governed by `world/combat.py:risolvi_round()`, run periodically by a script (`CombatRoundScript`) for each combatant. In order:

1. **Target check**: if the target no longer exists, is not alive, or is no longer in the same room, combat stops.
2. **States that block the turn completely**: if the character is **asleep** or **paralyzed** (`db.stati`), it simply loses its turn and cannot even try to flee (*"Phase K, sixth round: Sleep/immobilizing spells"*, a design choice of the port, consistent with the general logic of status effects).
3. **Frightened**: equivalent to a forced flight, through the same `tenta_fuga()` function used by `FLEE` (an effect of the Fear spell; a design choice of the port).
4. **Hallucinating**: 40% of the time (a design choice), the blow veers onto a random target in the room, allies included. This is confirmed in principle by the source for the Hallucinate spell, described as *"dangerous to both the caster and anyone else who encounters them"*; the exact percentage (40%) is a design choice.
5. **Erratic action from low sanity**: if the character's sanity is below the threshold, an automatic erratic action may fire instead of the normal attack (grumbling, laughing, crying, wandering, attacking at random, fleeing), a real mechanic confirmed by the source (see §5). If the action is `attacca_a_caso`, `fugge` or `vaga`, the round ends there.
6. **Firearm out of ammunition**: if the equipped weapon is a firearm with no rounds chambered, the round resolves as a dry fire, without using the turn for anything else.
7. **Basic blow**: `_esegui_attacco()` runs (see below). If the defender dies, the round ends.
8. **Second/Third/Fourth Attack**: up to 3 extra blows in the same round (see below).

### Hit chance and damage

The hit formula (`typeclasses/living.py:calcola_hit_chance`) and the damage formula (`calcola_danno`) **are not documented by the original site** (no help page gives exact percentages or dice): they are explicitly declared in the code as design choices of the port, meant to be easy to retune. What **is confirmed by the source** (see `world/equipment.py`) is that a wielded weapon uses the skill of its own type (e.g. `sword`, not a generic `hand_to_hand`) and that the armor worn by the defender really counts in combat.

The chance to hit (capped between 5 and 95%) starts from a base of 50 and is modified by:

| Factor | Effect |
|---|---|
| Skill of the wielded weapon (or `hand_to_hand` when unarmed) | adds its rating |
| Defender's Dodge skill + Armor Class (half value) | subtracted as defense |
| Temporary hit bonuses (`db.bonus_colpire`, e.g. Bless) | added |
| Group bonus (`+2` per living ally present in the room) | added (`world/gruppo.py:bonus_gruppo_colpire`; no exact formula given by the source) |
| Serious or critical hunger/thirst | penalty (confirmed by the source: *"seriously weaken your character"*; see §6) |
| Blind | −25 (Blindness spell) |
| Off balance (failed KICK) | −10 |
| Fatigued (interrupted cast) | −8 |
| Mistform (attacker) | −60 (Vampire Mistform: *"cannot perform any actions that require physical interaction"*, confirmed) |
| Mistform (defender) | −40 (*"cannot easily be hurt"*, confirmed) |
| Defender in a vulnerable position (REST/SLEEP) | bonus in the attacker's favor (confirmed by the source, *helps/rest.txt*) |
| Defender knocked down (BASH/TRIP) | +20 (*"increasing their vulnerability to attack"*, confirmed, *helps/trip.txt*) |

All the numerical values above (except where marked "confirmed") are explicit design choices of the port.

The damage of a blow (`calcola_danno`) is: the wielded weapon's die (min-max, or 1-4 when unarmed) + the weapon's fixed bonus + a Strength bonus (Strength // 5) + a bonus from the `enhanced_damage` skill (rating // 25) + any temporary damage bonuses from spells. The final damage taken by the defender is reduced by their total Armor Class (reduction = AC // 4, with a minimum of 1 damage always dealt). Hitting and being hit wears down the equipment involved (the attacker's weapon, all of the defender's gear). A **moon-sensitive** monster (`db.sensibile_luna`) gets a fixed damage bonus during the full moon (see §7).

### Second/Third/Fourth Attack

Confirmed by the source (*helps/second_attack.txt*): *"These skills enable a character to launch more attacks during each round of combat... automatic skills that do not require any specific special commands... A high rating in the Dexterity attribute also assists in launching additional attacks."* The port implements them as up to **3 extra blows in the same round**, one each for `second_attack`, `third_attack` and `fourth_attack`: after the basic blow, for each of these skills a `random(1,100)` is rolled against `rating_skill + (Destrezza // 10)` (skill rating plus Dexterity divided by 10; the divisor 10 is a design choice, the source gives no exact coefficient); if the roll fails, the chain stops (no third blow if the second did not fire, a design choice consistent with the idea of "chained attacks"). Each extra attack reuses the same `_esegui_attacco()` as the single blow, so it too can kill the target.

Declared simplification: checking and spending a firearm's ammunition remain tied to the **first** blow of the round only, and are not repeated for each extra attack (the source does not specify how the two systems should interact).

### Status effects that block action

To sum up the above, the states that alter or prevent action in combat are:

| State | Effect |
|---|---|
| Asleep / Paralyzed | loses the turn, cannot even flee |
| Frightened | forced flight (as with `FLEE`) |
| Hallucinating | 40% chance that the blow veers onto a random target in the room |
| Critical/erratic sanity | may trigger automatic erratic actions instead of the attack (see §5) |
| Knocked down (by BASH/TRIP) | cannot flee until back on their feet; more vulnerable to blows |
| Blind | heavy penalty to hit |
| Mistform | very heavy penalty to hit (active) and to being hit (passive) |

## 2. WIMPY and FLEE

### WIMPY

The `wimpy` command (`commands/cthulhu.py:CmdWimpy`) sets the HP percentage below which you automatically try to flee. The syntax and default behavior are confirmed verbatim by the source (*helps/wimpy.txt*):

```
wimpy
wimpy <percent>
wimpy <percent> <direction>
wimpy off
```

Used on its own, it sets the threshold to **20%** of maximum HP (default value confirmed by the source). With an explicit value the threshold is clamped between 0 and 99; `wimpy off` turns it off entirely. The check (`world/combat.py:_controlla_wimpy`) happens after every blow taken: if the percentage of remaining HP drops below the threshold, `tenta_fuga()` fires, in the direction set with `WIMPY` if there is one. The source also describes a few limits that the port respects: while you are casting a spell or performing `TRIP`/`BASH` you do not try to flee until those commands have resolved, and when **knocked down** you cannot flee until you get back up.

**Monsters** can also have a WIMPY threshold (`db.wimpy_soglia` in the bestiary, see §7): the equivalent of the source's `WIMPY` flag (*immhelp_flags.txt*: *"The mob will flee if seriously hurt"*), it reuses the same mechanism as player characters.

An erratic action from low sanity can set `wimpy_soglia_ignorata_temp`, making the character **refuse to flee** for one turn even below the threshold (see §5, *"refuse to flee from a fight they are losing"*, confirmed by the source).

### FLEE

The `flee [direction]` command (`CmdFlee`) requires you to be in combat. The logic (`world/combat.py:tenta_fuga`) is:

- If the character is **knocked down**, fleeing is impossible until they get back up (confirmed by the source, *helps/wimpy.txt*).
- If there are no free exits (none at all, or all blocked by closed doors), the flight fails.
- If a valid, free direction is given, that one is tried; otherwise (no direction given, direction not found, or blocked) **a random exit is chosen**, as confirmed by the source (*helps/wimpy.txt*: *"if your character cannot flee in the specified direction for some reason (no exit, closed door, etc.), another direction will be chosen at random"*).
- Fleeing has a **25% chance of failing** (an explicit design choice: the source only confirms that *"An attempt to flee is not always successful"*, without giving a percentage, *helps/flee.txt*).
- A successful flight **stops combat**, moves the character into the destination room and automatically runs `look`.
- A fleeing **monster** (WIMPY) only picks exits towards rooms of its own zone.
- It costs a **fixed 5 XP** (`XP_PERSA_PER_FUGA`, a design choice; the source only confirms *"a small loss of experience"*, with no exact figure, *helps/flee.txt*) and **damages a random piece of equipment** among those worn (confirmed in principle by the source: *"a small loss of experience and/or some minor damage to your equipment"*). Unlike the XP loss from death (§3), this fixed loss never makes you drop a level.

A monster with `insegue_chi_fugge` (the equivalent of the source's `HUNTER`/`TRACKER` flags) can pursue its victim into the destination room: this behavior has been generalized (see §7) to **any** departure from the room, not just an explicit `FLEE`, through `typeclasses/rooms.py:at_object_leave`, so even the plain `move_to()` of a successful flight triggers it automatically, without any need to duplicate the logic inside `tenta_fuga()`.

### No other way out

`FLEE` is the only way to leave a fight. Since 16 December 2026 `QUIT`, `DREAM` and `WAKE` (from the Dreamlands, also on another character) are **refused in combat** with a message suggesting `FLEE`: before, they let you leave at no cost, and `DREAM` followed by `WAKE` took you to your recall room from anywhere in the world. `SLEEP` and `REST` are refused while fighting too. The same goes for `OOC`, `IC` on another character and `CHARDELETE`.

**Losing the connection in combat** (since 17 December 2026, `world/grazia.py`). If the connection closes while the character is fighting (it has a target, or someone in the room has it as their target), the character **does not leave the world**: it stays in the room for a **grace period of 30 seconds** (`TEMPO_DI_GRAZIA_SECONDI`, adjustable from the admin panel; 0 turns it off) and keeps fighting on its own, with the automatic attack of the rounds: it hits, takes damage, can flee with `WIMPY` and can die. The others read *"X seems absent, but keeps fighting on instinct."*. Then:
- **whoever reconnects in time** with the same account comes in outside the character, as always, with a notice that the character is still fighting; with `IC` they take it back where it is, in the middle of the fight (*"X comes back to their senses."*);
- **when the time runs out** the character leaves the world as on any exit, and the fight closes;
- **if the fight ends earlier** (opponent dead or fled, flight with `WIMPY`) it leaves at once: the grace period only exists so that nobody escapes a fight;
- **if it dies** the death of a disconnected character applies (§3): it comes back in the respawn room at the next login.

During the grace period the character does not show as connected (`WHO`, admin panel), and **only those who were already fighting it** can attack it, special moves and spells included: for everyone else it *"is not in the game right now"*. Since 22 December 2026 monsters do not start a new fight with it either: they do not come to the aid of the one it is fighting. The deadline survives `reload` and restarts: if the server stays down longer than 30 seconds, the character leaves as soon as it is back up. If it is instead **the server shutting down** that disconnects a player in combat, there is no grace period: the fight closes and the character leaves at once. `BOOT` and bans count as a dropped connection. Outside combat nothing changes: a dropped connection makes you leave at once. Before the grace period, a dropped connection was a free escape.

## 3. Death

When an entity's HP drop to 0 or below, `subisci_danno()` reports the death and the caller invokes `world/combat.py:gestisci_morte(vittima, uccisore)`. This function stops combat on both sides and then branches: NPCs have their own `at_death()`; player characters follow the procedure described below (`_morte_personaggio`).

### Death of a player character

Confirmed by the source (*helps/death.txt*), on death:

- **No loss of money**: *"You keep all of your money after death"*, confirmed; money never ends up in the corpse.
- **All magical effects are removed immediately** (*"all spell affects are instantly removed at the instant of death"*, confirmed). "All" is meant literally, and covers four distinct categories: active **states** (blindness, sleep, fear, paralysis..., that is, the entries in `db.stati`); ongoing **damage over time** such as poison and plague, which stops hitting; **temporary numerical bonuses and penalties** (to hit, damage, armor class...), reset *together with their expiry timers*, because otherwise those timers would have fired later and restored the pre-death values; and **magical invisibility**, which lives in a field separate from the states and therefore used to survive death, making you come back invisible. The last two categories were brought into line with this rule during the audit that preceded the beta release.
- **Criminal status is always removed** (*helps/criminal.txt*: *"Death removes a character's criminal status"*, confirmed).
- If the victim had an active **bounty**, whoever killed them **collects** it in gold (`world/pk.py:incassa_taglia`).
- The **corpse** is created with all of the victim's inventory and equipment inside, and is normally carried to the **MORGUE room** of the victim's profession (assigned at character creation). This is confirmed by the source as a general principle (*"Your character's corpse is transported to the area's MORGUE room"*), although the port ties the morgue to the character's *profession* rather than to the *area* of death (a design choice: the source describes a zone/area concept which, in the port, has no ready-built 1:1 counterpart for every location).
  - **The `no_morgue` exception**: if the room where you die has `db.no_morgue=True`, the corpse stays there instead of being moved, as confirmed by the source (*helps/death.txt*: *"some areas are flagged as no_morgue, which means your character's corpse stays in the room where you died"*, checkable in game with `RAFFECTS`). No area of the current world has this flag set yet: the mechanism is ready for when it is applied to some zone.
- **A player's corpse is protected**: only its owner or their group can loot it, confirmed by the source (*"Only you or someone from your group can retrieve the objects from your corpse"*). **Monster** corpses, on the other hand, remain open to anyone (the source only speaks of "your" corpse, so there is no reason to extend the protection to monsters).
- The corpse **decays** after about **15 real minutes** (confirmed by the source: *"Player corpses last approximately 30 game-hours (15 minutes of real time)"*); when it decays, its contents drop into the room instead of vanishing on the spot, which is also confirmed (*"once your corpse decays, your items will be left in the same room, where they can be picked up by anyone who finds them"*).
- **Experience loss** tied to level (see below).
- **Respawn at full health** (HP, mana and movement restored to maximum) in the RESPAWN room associated with the character. Someone who dies **while disconnected** is not put back into the world as a lifeless body: they come back in the respawn room at their next login. Poison and plague stay suspended while the character is out of the game and resume when they return.
- The **position** goes back to standing (before, you were reborn asleep), and besides the magical effects the temporary attributes (`mod_temp_*`) and the subrace powers in progress (EMPOWER, ENHANCE, MAJESTY, MISTFORM, RAGE) are reset too. If there is no killer (poison, hunger), the bounty goes away together with the criminal status.

### XP loss on death

`world/esperienza.py:perdi_xp_morte()` applies the rule confirmed by the source (*helps/death.txt*, *helps/experience.txt*): *"As a low-level character, you will not lose much experience from dying. However, after a certain point, you will lose a set amount of experience from each death, so it is possible to lose a level from dying."* In the port: below level 10 (`SOGLIA_LIVELLO_PERDITA_MORTE`, a design choice) you lose nothing; from there on you lose a fixed 200 XP (`XP_PERSA_PER_MORTE`, a design choice), which can make you drop a level if your accumulated XP is not enough to cover it. The exact threshold and amount are not specified by the source. A Yithian possessing an NPC that dies loses half the usual amount (confirmed by the source for Yithians, see *guides_yithianfaq.txt*).

### PERMAPK

`world/pk.py:permapk_attivo()` reads a global toggle that an Immortal of IMPLEMENTOR level can switch on, confirmed by the source (*helps/permapk.txt*): *"This command toggles the permadeath PK mode throughout the entire game. With this option toggled, a player's death will result in the deletion of their character from the database."*

When PERMAPK is active, the death of a player character does **not** follow the normal procedure above: no respawn; the character is **permanently deleted from the database** (`vittima.delete()`). It is therefore an explicitly destructive and irreversible mechanic. Before the deletion the killer collects any bounty, and what the character carried stays in a **corpse on the spot**, free for anyone (since 16 December 2026: before, the bounty was lost and the items went back to their `home`). The principle (deletion) is confirmed by the source; the surrounding details are a design choice.

## 4. The PK system and criminals

CthulhuMUD is openly *"a full PK game"* (confirmed by the source): consistent with this principle, the port imposes no general technical ban on combat between players. Whether a given PK is legitimate in character (a clan war, revenge for a theft, and so on) remains a matter of human moderation by the staff, not something the code can arbitrate.

### Special moves and hostile actions

KICK, BASH, TRIP, DISARM, DIRT and BACKSTAB require you to **know the skill** of the same name (DIRT: Dirt Kicking), and you can make **one per round** (3 seconds), like the Vampires' bite. Special moves, the bite, CUT and voodoo dolls, subrace powers and hostile spells follow the **same rules as KILL**: a newbie cannot be attacked for any reason, a protected NPC only with MURDER, and someone who is not connected is not a target. A follower sent with ORDER, a summoned creature or a monster unleashed by magic answers to the rules of whoever controls it, who becomes a criminal in its place. Until 15 December 2026 these rules applied only to KILL and MURDER.

You cannot search anyone: `GET <object> <container>` works on corpses, not on living characters or NPCs, and GIVE hands things only to someone.

### Becoming a criminal

Confirmed by the source (*helps/criminal.txt*): killing a **protected** NPC (e.g. a police officer) requires the `MURDER` command instead of `KILL`; using `MURDER` to do it automatically makes the character a **criminal** (`world/pk.py:diventa_criminale`). Being a criminal is a purely in-character distinction, not against the rules of the MUD: *"there is no rule against being a criminal on CthulhuMUD"*. But it carries real mechanical consequences:

- Some NPCs (the **guards**, flagged `db.protetto`) attack a criminal on sight (confirmed by the source: *"There are some NPCs that will automatically attack a criminal on sight"*; see §7 for the implementation).
- Other players can put a **bounty** on their head.
- Death always removes criminal status (see §3).

### Bounties (BOUNTY)

The `bounty` command (`commands/cthulhu_pk.py:CmdBounty`) implements the syntax confirmed by the source (*helps/bounty.txt*):

```
bounty
bounty <player> <amount>
bounty bribe
```

- `BOUNTY` on its own shows the list of bounties **currently on online players** (`world/pk.py:metti_taglia`/list), as confirmed by the source: *"a list of online players who have a bounty on their heads"*.
- `BOUNTY <player> <amount>` puts a bounty in gold on a target, but **only if that target is already flagged as a criminal** (the source frames the bounty as a tool *"to deal with players who are criminals"*).
- `BOUNTY BRIBE` removes the bounty from your own head by paying **twice** its amount (confirmed by the source: *"the cost is twice as much as the amount of your bounty"*).
- Whoever kills a criminal with an active bounty **collects it automatically** in gold (`world/pk.py:incassa_taglia`).

The exact amounts of bounties and rewards are not specified by the source: they are design choices of the port.

### Missions (MISSION) and the AUTO* commands

The mission system of the **Dylath-Leen Bounty Hunters Guild** (`commands/cthulhu_pk.py:CmdMission`, `CmdDeliver`) implements `mission request|info|time|complete|abort|points|list|buy` as confirmed by the source (*helps/bounty.txt*), with three random types: **courier** (deliver a package, with `DELIVER <npc>`), **retrieval** (recover a stolen object) and **hunting** (kill a criminal NPC spawned for the purpose). Details confirmed by the source: `MISSION COMPLETE` requires returning to the Bounty Office **except** for courier missions, where the delivery itself pays the reward; a request can come back with *"no missions available"*, with a 5-minute wait before trying again; after completing a mission you wait 30 real minutes before the next one; `MISSION ABORT` costs 5 Fame points. Reward amounts, mission durations and success percentages are not specified by the source (design choices). Declared simplification: the target of a hunting mission is always a criminal NPC spawned ad hoc, never a player or a wild monster already present in the world.

Since 16 December 2026 (audit of 15 December, ECO-4, ECO-5, CMB-22): `MISSION REQUEST` works only at the Bounty Office; the fugitive and the stolen object appear in a room 2 to 8 steps away from the Office (never a starting room or one with a shop), which the mission names and `MISSION INFO` repeats; an expired mission closes on its own (at the first `MISSION`, `SCORE` or request) with a 5-minute wait; `MISSION ABORT` imposes the same 5-minute wait; abandoning, expiring and completing all remove the fugitive, the package and the stolen object from the world. `MISSION BUY` also accepts `gold` for gold.

The combat/PK-related `AUTO*` commands, all confirmed as a list by the source (*helps/autokill.txt*, the `AUTO COMMANDS` list), are implemented in `commands/cthulhu_pk.py` as simple boolean toggles, viewable with `AUTOLIST`:

| Command | Status in the port |
|---|---|
| `AUTOGOLD` | the gold of a slain monster goes straight into your purse (with `AUTOSPLIT`, shared with the group present); without it, it stays in the corpse as coins to pick up with `get gold corpse` (since 16 December 2026, see chapter 5) |
| `AUTOLOOT` | tracked but **has no effect yet**: NPCs do not put equipment in their own corpse (no monster loot system) |
| `AUTOKILL` | tracked but **has no effect on the outcome yet**: the port has never had a "stun without killing" resolution; 0 HP always means real death, a design choice since the earliest stages of the combat system |
| `NOLOOT` | **fully functional**: the corpse is already protected by default (owner/group only), and with `NOLOOT` on even your own group is excluded |
| `AUTOSAC` | the **toggle** exists and is tracked, but the feature **is not implemented**: it depends on a whole WORSHIP/god/piety system that this port has never built, declared out of scope |
| `AUTOASSIST` | fully functional (see §1) |
| `AUTOSPLIT` | tracked in `AUTOLIST` (how it splits among the group is not covered in this chapter) |

## 5. Sanity

Sanity has real mechanical consequences, confirmed by the exhaustive scan of the source (*helps/sanity.txt*, *helps/therapy.txt*, *helps/psychology.txt*); it is not a mere cosmetic stat:

> *"As your character's sanity erodes, they will begin to act strangely. They will perform random actions without your commands. They may randomly attack an NPC for no reason, or randomly flee from a fight they are winning. Conversely, they may refuse to flee from a fight they are losing. They may grumble, mutter, laugh, cry, or simply wander around."*

### How sanity is lost

`world/sanita.py:perdi_sanita()` is called when a character engages a monster with `db.orrore` set (`typeclasses/living.py:avvia_combattimento`). The amount lost is softened by a **resistance per type of horror** (`db.resistenze_paura`, a dictionary), which grows slightly with every exposure (habituation), as confirmed by the source: *"as your character is exposed to certain horrors, they eventually build up a resistance to that particular type of fear"*, viewable in game with `EXPERIENCE`. The horror types used (`db.tipo_orrore` in the bestiary, see §7) are: `non_morti` (undead), `profondi` (Deep Ones), `esterni` (outer entities), `antichi` (ancient ones), `onirici` (dream creatures), or `sconosciuto` (unknown) as a fallback. The **Relax** spell (`db.stati["rilassato"]`) halves the loss further while it lasts.

The source also confirms other ways sanity can change, all of them hooked up in the port:

- **Training Intelligence** lowers it; **training Wisdom** raises it (confirmed: *"Training your Intelligence decreases your sanity, while training your Wisdom increases it"*).
- **Gaining a level** raises it (confirmed: *"Gaining a level increases your sanity"*; `world/esperienza.py:sale_di_livello` calls `bonus_sanita_livello`).
- **Casting certain spells** lowers it (confirmed in principle: *"casting certain spells decreases it"*). The exact list of "forbidden" magic families that lower it (Necromancy, Elder Magic, Chaos Magic, Way of the Conjurer, Voodoo, Divine Magic) is not given by the source and is a design choice of the port.

The exact thresholds, the size of the loss for each horror and the costs/percentages of THERAPY/PSYCHOLOGY **are not specified by the source**: they are explicit design choices.

### Critical thresholds and erratic actions

Below **30 sanity points** (`SOGLIA_ERRATICO`, a design choice) there is a 7% risk of an erratic action per combat round; below **10** (`SOGLIA_GRAVE`) the risk doubles to 15%. When it fires, the erratic action **replaces** the normal attack for that round. The possible actions (`world/sanita.py:applica_azione_erratica`), all listed word for word by the source:

| Action | Effect |
|---|---|
| `borbotta` (mutter) | flavor message, no mechanical effect |
| `ride` (laugh) | flavor message (added in a later audit to match the source, which explicitly mentions "laugh") |
| `piange` (cry) | flavor message |
| `vaga` (wander) | the character moves through a random exit of the room |
| `attacca_a_caso` (attack at random) | attacks a random living target in the room (even an innocent one) |
| `fugge` (flee) | attempts a forced flight, even if the character is winning the fight |
| `non_fugge` (refuse to flee) | refuses to flee for one turn even if the WIMPY threshold would be crossed |

Below the severe threshold (≤10), the character also gets a text warning (*"Your mind teeters on the brink of the abyss"*).

### Hallucinations

The source has a HALLUCINATING flag (*immhelp_flags.txt*: *"The character is hallucinating (annoying!)"*) and a spell that *"brings figments of their imagination to life"* (*helps/hallucinate.txt*). Since 23 December 2026, below the same two thresholds, the character also begins to hear and see things that are not there. When and what is a design choice.

- **Only they can see them.** No one else in the room receives anything. They can be sounds (different in Arkham, in Cairo, in the Dreamlands and indoors), voices that belong to no one, a passer-by who for an instant looks wrong, or a **presence**: someone who appears among those listed by `LOOK`, and who vanishes as soon as you look closely, touch them or walk away.
- **Every minute** the chance is 20% below 30 sanity and 45% below 10 (adjustable from the control room). The spell **Hallucinate** brings one on at once, and while it lasts it counts as severe madness.
- **They take nothing away and do not deceive you about the game**: exits, map and bars always tell the truth, and no voice is attributed to a player or a character. They are silent in combat, in sleep, in menus and in places where an open investigation still has something to say.
- The first time, the game explains what is happening and how it is cured.

### Recovery: THERAPY and PSYCHOLOGY

**THERAPY** (`world/sanita.py:esegui_therapy`): paid, at a therapist NPC, with three treatments (basic/intensive/complete, with increasing costs and recovery). The source confirms that there are several paid treatments and that the result **is not guaranteed** (*"the therapist will not give you a refund if it fails"*); in the port there is a 20% chance that the session has no effect at all (a design choice; the percentage is not given by the source). The names of the treatments, the exact costs and the amounts recovered are design choices.

**PSYCHOLOGY** (`world/sanita.py:esegui_psychology`): it only works on someone who has a sanity (a character, not a monster or an object: before, the session gave the monster one, dooming it to erratic actions); a free skill, but it costs **300 movement points** and takes about **30 seconds** to resolve (both confirmed by the source: *"Each psychology session costs 300 movement points, and it takes approximately 30 seconds to complete"*). The outcome depends on the skill rating (or that of `self_discipline`) and on the sanity gap between healer and patient; a failure can **backfire on the healer**, costing them sanity (confirmed: *"a failed attempt could even damage the sanity of the player"*). The source does not describe the session being interrupted (unlike spell casting): the port does not invent an undocumented equivalent.

## 6. Hunger and thirst

Confirmed by the source (*helps/eat.txt*): *"hunger and/or thirst can seriously weaken your character, eventually leading to death"*; not a mere common-sense tip, but a real mechanic with concrete consequences. In the port the attributes are named **`appetito`** (appetite) and **`sete`** (thirst), where 0 = sated/hydrated and 100 = dying; the Italian word for hunger, *fame*, was not used because `Character.db.fame` already holds Fame points (reputation, a distinct concept in the original).

### Thresholds

| Threshold | Value | Effect |
|---|---|---|
| Warning | 50 | just a message ("you are hungry"/"you are thirsty"), no penalty |
| Penalty | 80 | mechanical penalty to hit |
| Critical | 100 | damage over time and no HP regeneration |

The exact thresholds, the rate of increase and the size of the penalty/damage **are not specified by the source**: they are explicit design choices, easy to retune.

### Mechanical consequences

- **Penalty to hit**: a +15 penalty in `calcola_hit_chance` for each of hunger and thirst that is in a "serious" or "critical" state (up to −30 cumulative if both are critical), confirmed in principle by the source (*"seriously weaken your character"*).
- **Damage over time**: past the critical threshold, 3 damage per tick for each of hunger and thirst (up to 6 cumulative), applied as non-physical damage; it can lead all the way to death, confirmed by the source (*"eventually leading to death"*).
- **No healing**: since 16 December 2026, past the critical threshold of hunger or thirst **HP stop regenerating** (mana and movement do not; constant `FAME_SETE_FERMANO_RIGENERAZIONE_HP` in `world/sopravvivenza.py`). Before, standing regeneration always outpaced the damage, and hunger and thirst never killed. The warnings come first: at 80 (*"if you don't eat soon you will stop healing, and starvation will kill you"*) and at 100 (*"your wounds no longer heal"*).
- The **Asceticism** spell suspends the need for food and water entirely while it lasts.

### The EAT/DRINK/FEED/FEEDME commands

Syntax confirmed verbatim by the source (*helps/eat.txt*): `DRINK <object> / EAT <object> / FEED <character> <object>`.

- `eat <object>` (`CmdEat`): consumes an object with nutritional value (`db.cibo`), reducing hunger; it also works on objects with `db.mana_ripristino` (mana pills).
- `drink <object>` (`CmdDrink`): consumes an object with hydrating value (`db.bevanda`), reducing thirst; if the object has been blessed, it also applies the benefit of Bless (or damages the drinker if undead).
- Both **refuse during combat**, as confirmed by the source: *"You can eat and drink while debating and casting spells, but not during combat"*.
- `feed <character> <object>` (`CmdFeed`): force-feeds another character, but only if that character has turned on forced feeding, as confirmed by the source (*"assuming that character has that option toggled"*, without describing the option). In the port the option is turned on with `feedme` (`CmdFeedMe`), a simple personal toggle: its exact name and command are a design choice, since the source does not specify them.

## 7. The bestiary and monster AI

### Origin of the bestiary

The original site **never published** a bestiary or monster sheets (which is normal: a site does not reveal the stats of its own enemies). The only Mythos creatures mentioned in the entire corpus appear in passing inside spell descriptions (e.g. *Curse of the Hunter* summons a "Hunting Horror"). The bestiary in `world/mostri.py` is therefore openly **built from scratch** by the porting team, at the user's explicit request, in the spirit of the Lovecraftian setting and calibrated on the mechanics that already existed (level, skills, alignment, horror). Every entry is an original design choice, not a transcription from the source.

### The bestiary (BESTIARIO in world/mostri.py)

| Key | Name | Level | Max HP | Alignment | Horror | Horror type | Behaviors |
|---|---|---|---|---|---|---|---|
| `ghoul` | a ghoul | 8 | 79 | −400 | 8 | non_morti | attacks on sight, undead |
| `cultista` | a hooded cultist | 5 | 55 | −600 | 4 | occulto | passive (reacts only if attacked) |
| `ibrido_profondo` | a Deep One hybrid | 10 | 95 | −300 | 6 | profondi | wimpy 25% |
| `mummia_custode` | a guardian mummy | 12 | 111 | −200 | 9 | non_morti | attacks on sight, undead, sentinel (does not wander) |
| `sciacallo_mutato` | a mutated jackal | 6 | 63 | −100 | 3 | sconosciuto | attacks on sight, wimpy 25% |
| `cane_di_tindalos` | a Hound of Tindalos | 20 | 175 | −800 | 18 | esterni | attacks on sight, pursues those who flee |
| `byakhee` | a byakhee | 15 | 135 | −500 | 12 | esterni | attacks on sight |
| `shoggoth_minore` | a lesser shoggoth | 25 | 223 | −700 | 20 | antichi | attacks on sight, sentinel |
| `gug` | a gug | 18 | 159 | −450 | 14 | onirici | attacks on sight |
| `bestia_lunare` | a moon-beast | 16 | 143 | −550 | 13 | onirici | passive, sensitive to the full moon |
| `cacciatore_notturno` | a nightgaunt | 14 | 127 | −350 | 15 | onirici | attacks on sight, pursues those who flee |
| `marinaio_annegato` | a drowned sailor | 7 | 71 | −250 | 7 | non_morti | attacks on sight |

Each entry also includes a text description, a set of combat skills and a few flavor lines (see below). None of the entries above has `sentinella=True` together with `attacca_a_vista=False`, except where shown in the table.

### Aggro on sight

A monster with `attacca_a_vista=True` automatically attacks a character who enters its room, but only if the character's **effective level** does not exceed the monster's level by more than a margin (`MARGINE_AGGRESSIONE = 5`, a design choice): this translates the source's `AGGRESSIVE` flag (*immhelp_flags.txt*: *"The mob will attack everyone who's not very superior in level"*), so a character much stronger than the monster is not attacked. The logic is centralized in `world/mostri.py:tenta_aggro()`, reused both when the **character** enters the room (`typeclasses/rooms.py:at_object_receive`) and when the **monster** wanders into an already occupied room (`world/mostri_movimento.py`). This fixed a real bug found in the audit: `move_to()` does not go through `at_object_receive` on the NPC side, so before this fix an aggressive monster wandering into a room with idle players never attacked them.

A monster only attacks someone it **can see**: not someone invisible (unless the monster is of a much higher level or sees the invisible, as for players), not staff in `WIZINVIS` nor staff without a profession, who are there to observe (since 16 December 2026: before, a night-gaunt attacked even the invisible administrator, who with PERMAPK active risked having the character deleted).

### Guards against criminals

The same `tenta_aggro()` function also handles the guard case: an NPC flagged `db.protetto` attacks on sight a character flagged `db.criminale`, regardless of its own `attacca_a_vista` flag, as confirmed by the source (*helps/criminal.txt*: *"There are some NPCs that will automatically attack a criminal on sight"*).

### Assist between monsters

`world/mostri.py:tenta_assist()` implements the source's `ASSIST-ALL` flag (*immhelp_flags.txt*: *"The mob assists all mobs against players"*): when a bestiary monster is attacked, every other hostile monster in the same room that is not already engaged joins in against the same aggressor. Declared scope choice: the source also distinguishes `ASSIST-ALIGN`/`ASSIST-RACE`/`ASSIST-GUARD` (assistance restricted by alignment/race/guard group), which are **not implemented separately**, because `ASSIST-ALL` (the broadest) already covers the most visible gameplay case. To avoid monster-against-monster cascades (e.g. a tamed familiar attacking a hostile monster and triggering an assist that recursively calls further assists), the function only fires if the aggressor is **not** itself a bestiary monster.

### Movement and patrolling

`world/mostri_movimento.py` implements a wandering AI inspired by the source's `SENTINEL` flag (*immhelp_flags.txt*: *"doesn't do random movement"*) and by the trigger mechanism documented for generic mobs (*immhelp_conditions.txt*: a condition evaluated on every periodic tick, not real pathfinding). A monster **not** flagged `sentinella` has, on every tick (30 real seconds, a design choice), a 25% chance (a design choice) of moving through a random exit; if it does not move, it instead has a 15% chance of delivering a flavor line taken from `db.frasi_ambiente`. This is the equivalent in spirit of the source's `MPECHO` command (*immhelp_mobcommands.txt*: *"issues the text string as an echo event"*), here plain text instead of a real general-purpose scripting engine (a shared design choice: no MOBprogram-like VM, since there are no other builders who would write content in a dedicated language). A **sentinel** monster (e.g. the guardian mummy, the lesser shoggoth) never wanders, and is reserved for the guardians of a specific place.

Wandering is bound to the monster's home **area**: the candidate exits are restricted to rooms that share a tag category with the monster's zone (`world/popola_mostri.py:ZONA_CATEGORIE`), the equivalent of the source's `STAY-AREA` flag (*"The mob will not leave its area"*). The same constraint applies to the pursuit and the flight of monsters: a monster neither pursues nor flees outside its zone, and one that ends up there anyway (for instance dragged there before the 16 December 2026 fix) goes back to the room where it was born on the next tick.

Repopulation (`world/repop.py`) considers a zone **occupied** if a connected player is in any of its rooms (before, only the rooms where monsters are born counted, and a player standing elsewhere made the zone repopulate every 5 minutes instead of every 30).

### Hunter/Tracker

A monster with `insegue_chi_fugge=True` (e.g. the Hound of Tindalos, the nightgaunt) is the equivalent of the source's `HUNTER`/`TRACKER` flags (*immhelp_flags.txt*: *"Basic mob memory. The mob remembers who attacked it"* / *"A hunter who tracks his enemy"*). An important point: this behavior has been **generalized** to any departure of the victim from the room, not just an explicit flight with `FLEE`. It is implemented through `typeclasses/rooms.py:at_object_leave`, which calls `world/mostri.py:tenta_inseguimento()` for every character leaving a room. Before this generalization, a player could shake off a predator simply by walking away normally (without `FLEE`), since the logic lived only inside `tenta_fuga()`: a real gap found in the audit. Pursuit nonetheless remains **"one hop at a time"** (the monster moves into the destination room, and that is all): it does **not** implement the source's more extreme `TELETRACKER`/`TELEHUNTER` variants (monsters that pursue by teleporting), a proportionate scope choice given the already high impact of the multi-room extension alone.

### Full moon damage bonus

A monster with `sensibile_luna=True` (in the current bestiary, only the moon-beast) gets a fixed damage bonus (`BONUS_DANNO_LUNA_PIENA = 4`, a design choice) when the moon is full (`world/sottorazze.py:luna_piena()`). The concept of the lunar phase as a world condition is confirmed by the source (*immhelp_conditions.txt*), but applying it to monsters (rather than only to the playable Were subraces, where it was already wired in) is a design choice of the port, motivated by the fact that the bestiary already includes creatures explicitly tied to the moon.

### Source behaviors NOT implemented

The code explicitly declares out of scope, for this bestiary, the following variants described in *immhelp_flags.txt*:

| Source flag | Why not implemented |
|---|---|
| `ASSIST-ALIGN` / `ASSIST-RACE` / `ASSIST-GUARD` | `ASSIST-ALL` (broader) already covers the most visible gameplay case |
| `NIGHT_ACTIVE` (the mob disappears during the day) | not implemented in this bestiary |
| `SCAVENGER` (the mob picks up objects from the ground) | not implemented |
| `STAY-SUBAREA` | implemented only at the area level (`STAY-AREA`), not the sub-area level |
| `SOCIAL` (mobs tend to gather with their own kind, pack behavior) | not implemented |
| `HUNTER`/`TRACKER` with teleportation (`TELETRACKER`/`TELEHUNTER`) | the implemented pursuit remains "one hop at a time"; the teleporting variants are declared out of scope |

## Summary of the main design choices in this chapter

For clarity, the main figures and mechanics that are **not** confirmed by the original source and are therefore explicit design choices of the port:

- The exact hit chance and damage formulas (general structure and all numerical coefficients).
- The Dexterity divisor for extra attacks (10) for Second/Third/Fourth Attack.
- The FLEE failure rate (25%) and its fixed XP cost (5).
- The sanity thresholds for erratic actions (30/10) and their probabilities (7%/15%); the frequency and the texts of the hallucinations.
- The Saturday invasion: day, themes, waves, strength and rewards (see *The World and Its Places*).
- The hunger/thirst thresholds (50/80/100) and the size of the penalty/damage.
- THERAPY costs and percentages (treatments, failure rates).
- The thresholds and amounts of XP loss on death (level 10, 200 XP).
- Bounty amounts, mission rewards, and the percentages/timings of the mission system.
- The entire bestiary (creatures, stats, assigned skills) and the parameters of its AI (aggression margin, probability/frequency of movement and flavor lines, full moon damage bonus).
