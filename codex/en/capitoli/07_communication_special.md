# Communication, Faith and Special Powers

## OOC communication channels

All the communication described in this section is **out of character** (OOC): the original source (*helps/ooc.txt*) is explicit on this point — messages sent with these commands are to be taken as though they came "from someone sitting at their computer", not from the character in the game world.

The following table lists every channel confirmed by the source, with its shortcut and who has access to it:

| Channel | Shortcut | Who can use it | Notes |
|---|---|---|---|
| `GOSSIP` | `.` | Everyone | The game's primary OOC channel. |
| `INVESTIGATORTALK` | `-` | Level 51 and up | |
| `HERO` | `+` | Level 101 and up | |
| `REMTALK` | `&` | Only those who have completed at least one remort | |
| `IMMTALK` | — | Immortals/staff only | In the port: `Builder` permission or higher. |
| `QUESTION` / `ANSWER` | — | Everyone | They are the **same channel**, with two different names for the same purpose (asking and answering questions about the game). |
| `MUSIC` | — | Everyone | For those who want to sing or play OOC. |
| `CHAT` | — | Everyone, including sessions that have not yet logged in | Confirmed by the source as meant for answering "the questions of curious people who are checking out the game" even before they log in. |

All of these channels (except CHAT) are confirmed verbatim by the source, level thresholds included. In the port, each channel has a **dedicated command** (`gossip`, `investigatortalk`, `hero`, etc. — `commands/cthulhu_canali.py`) instead of relying on Evennia's generic channel alias system: this guarantees that the source's exact syntax works out of the box, with no manual setup required from the player.

**The GOSSIP/OOC alias is not replicated**: the source also lets you write to GOSSIP with the command `OOC <message>`. In the port this alias was deliberately **left out**: `ooc` is already the command used to step out of your character (`commands/cthulhu_account.py`), a more fundamental use that we did not want to break.

**Socials and emotes on OOC channels (not carried over to the port)**: the source specifies that GOSSIP, INVESTIGATORTALK, HERO and REMTALK allow socials and emotes to be used directly on the channel, by putting a hash sign (`#<social>`) or a comma (`,<emote>`) in front of the text (*helps/ooc.txt*, *helps/socials.txt*: "`GOSSIP #<social>`", "`HERO #<social>`"...). This shortcut was not implemented in the port's channel commands, which always forward the raw text to the channel: socials therefore remain usable only through their own dedicated command (see the next section), not with the `#` prefix on OOC channels.

The `@channel` command (aliases `@chan`, `@channels`) remains available for advanced management: personal aliases, mute/unmute, history, administration (ban/boot). Creating new channels is up to the staff (`Builder` permission or higher): the game's channels are the ones in the table. `channels` shows the state of your own subscriptions.

**Flood limits.** On the channels, anyone who is not staff can write at most one message per second and ten every thirty seconds; beyond that the message is not sent and a warning arrives. CHAT, open even to those who have not logged in, allows one message every three seconds and six per minute per address, and twenty per minute in total for guests. In every player's messages (channels, `say`, `pose`, whispers, CHAT) colours work, but line breaks (`|/`), clickable links (MXP) and control characters are removed: they were used to fake system lines or to make whoever clicked run commands. Staff keep line breaks.

### QUIET, REPLY, IGNORE

- **`QUIET`**: silences **all** the OOC channels you are subscribed to in one stroke (the equivalent of a mass `mute`). Confirmed by the source: "the QUIET command will silence all of your OOC channels".
- **`REPLY <message>`**: automatically answers the last person who sent your character a `TELL`/`PAGE`, even if you don't know their name. Confirmed by the source. In the port it reuses the existing `PAGE` logic (see below) instead of duplicating it.
- **`IGNORE <name>`** / **`IGNORE <name> CLEAR`**: blocks `TELL`s/`PAGE`s coming from an account; the `CLEAR` option lifts the block later. Confirmed by the source. In the port the ignore list lives on the **account** (not on the character), because the PAGE/TELL system communicates between accounts, not between characters — a player who ignores another ignores them regardless of which character the latter happens to be playing.

### NOTIFY

`NOTIFY` chooses which notices you receive, like the source's own command (*helps/notify.txt*). On its own it lists the notices and shows which are on; `NOTIFY <name>` turns one off or back on, `NOTIFY ALL` and `NOTIFY NONE` change them all at once. In this port there are three: **weather**, changes in the weather while you are outdoors; **newspaper**, a new issue of the Observer; **invasions**, those of Saturday night.

## The Arkham Observer

In the source the town newspaper is only an address, 209 East College Street. Here, since 23 December 2026, it really comes out: **one issue a day, at six in the morning** (Italian time). It is original content of this port.

- `NEWS` shows today's issue, `NEWS LIST` the last thirty, `NEWS <number>` one of those.
- **The town news is real**: deaths, creatures slain, closed investigations, who gained a level and who has just arrived, in the previous twenty-four hours. It never names the killer when one player kills another, and it never tells how an investigation ended.
- **The sky** reports the weather in the three areas and the times of the full moon.
- **The Saturday invasion** is announced on Friday and Saturday, and on Sunday you can read how it ended (see *The World and Its Places*).
- The rest (the streets of Arkham, the letters, the classified ads) is made up, and different every day. One box gives a tip to those who have just arrived.

The same newspaper can be read on the website, under *Newspaper*. The website is public, so **the names of the characters do not appear there**.

## Private communication: PAGE/TELL

The `page` command (alias `tell`) sends a private message to another account, wherever it may be in the world:

```
page <account> <message>
page <account>,<account>,... = <message>
tell <account> <message>
page <number>
page/last
```

Features of the port (`commands/cthulhu_comms.py`):

- **History**: with no arguments, `page` shows the history of the latest messages sent and received, formatted differently for outgoing (`>`) and incoming (`<`) messages; a number as the argument (`page 20`) limits the history shown to the last N entries.
- **`page/last`**: shows whom you wrote to last.
- **Multiple recipients**: you can name several recipients, separated by commas, before the `=` sign (`page Carter,Pickman = message`).
- **Offline recipient notice**: if the recipient has no connected sessions, the sender is warned that the message will be seen only when the other player comes back to check their received messages — the message is saved all the same and can be retrieved from the history.
- **IGNORE is respected**: if the recipient has put the sender on their IGNORE list, the message is not delivered and the sender is told so.

## Socials

A **social** (also called a *social emote*) is a command that produces a predefined, in-setting message describing an action or expression of the character (for example smiling, waving, applauding, insulting): it changes no statistic and has no mechanical effect; it serves only for roleplay and for the social interaction visible to whoever is in the same room.

**Total count**: the port implements **204 socials** (`world/socials.py`), against the **203 "official"** ones listed in the source's index (*info_socials.txt*). The extra social comes from two entries (`HIGHFIVE` and `SLOBBER`) that exist as real pages in the downloaded corpus but are not counted in the original index: they were included anyway. Missing, on the other hand, is `TWEAK`, which appears in the source's index but is absent from the corpus actually scanned — a hole in the available scan, not an omission of the port.

Each social can have up to three forms of use, each with its own message for the actor and for onlookers (and, where applicable, for the target):

- **with no target** (e.g. `SMILE` alone);
- **on yourself** (e.g. `SMILE` aimed at your own character);
- **on a target** (e.g. `SMILE <character>`).

Not every social supports all three forms (some actions, such as sobbing, make no sense directed at another person).

The 204 socials are divided into **four categories**, in line with the source:

| Category | Socials in the port |
|---|---|
| Neutral | 115 |
| Friendly | 47 |
| Hostile | 23 |
| Sexual | 19 |

**The `vietato_newbie` flag**: the source is explicit about the "sexual" category — although these socials stay in an allusive register and are never explicitly obscene ("*Sexual socials do not include any graphic or explicitly obscene content*"), their use is restricted (*"their use is slightly restricted in that newbies cannot use them"*, info_socials.txt). In the port this becomes the `vietato_newbie` flag on every entry in the sexual category, checked at runtime against the character's active profession (`world.professions_newbie.NEWBIE_PROFESSIONS`): a character with an active newbie profession is refused when trying to use one of these socials. In all, 20 socials carry this flag: the 19 in the sexual category plus `KISS`, which the source explicitly classifies among the "Sexual Socials", even though the first draft of the port had mistakenly treated it as an unrestricted friendly social (later corrected).

**How to discover socials in the game**: this Codex does not list the 204 names one by one (a list of names would be excessive and of little use on paper). The intended way to explore them is directly in the game: typing `help <social name>` (e.g. `help smile`, `help bow`, `help slobber`) gives an answer in the form "*social emote: `<name>`*" with the syntax of use, since every social command generates its own help automatically from its entry in `world/socials.py`. Unlike the original source, there is no `SOCIALS` command (yet) that prints the complete list on screen.

### CmdGender

Since social messages use third-person pronouns that depend on the character's gender (e.g. "looks at himself in the mirror" versus "looks at herself"), the `gender` command sets the gender used in these messages:

```
gender m
gender f
```

The value is stored in `Character.db.genere` (default `"m"`) and is read by every social when it composes its third-person messages.

## WORSHIP and SACRIFICE

The source confirms the faith system as a single help page shared by three different names (*helps/sacrifice.txt*, *helps/worship.txt*, *helps/piety.txt* are, verbatim, the same "SACRIFICE / WORSHIP" page).

### The seven gods

The port adopts a roster of **seven gods** (`world/worship.py:DIVINITA`):

| God | Alignment | Description |
|---|---|---|
| Marduk | +700 | The warrior god who slew Tiamat: hero of the Warriors of Light, he awaits the awakening of Great Cthulhu. |
| Bast | +400 | The cat goddess of Ancient Egypt, silent protector of those who walk in shadow with grace and cunning. |
| Foxbird | 0 | The God of Magic, patron of those who seek arcane knowledge for its own sake, with no allegiance to good or evil. |
| Thanatos | 0 | The keeper of the natural cycle of life and death: he neither rewards nor punishes those who live and die according to nature. |
| Yog-Sothoth | -600 | The Gate and the Key: all-knowing and alien, his forbidden knowledge corrupts those who pursue it too long. |
| Dagon | -700 | The god of the Deep Ones, worshiped in Innsmouth: he promises power to those who agree to mingle their blood with the sea. |
| Shub-Niggurath | -800 | The Black Goat of the Woods with a Thousand Young: monstrous fertility and endless proliferation, indifferent to order. |

**Stated design choice**: the source does not specify a fixed list of active gods — it only says to use `WIZLIST` to see them, a *dynamic* list tied to which staff members were actively playing a god in the original game (a concept that cannot be reproduced in a smaller-scale port). The roster above simply reuses the "priest_of_*" priestly professions that already existed in the port (`world/professions_avanzate.py`), without inventing new ones; the numerical alignments were assigned for thematic consistency with the Mythos and with the profession descriptions already present (e.g. Marduk is explicitly the anti-Cthulhu hero of the "Warriors of Light" in `world/societies.py`).

### Choosing a god: WORSHIP

```
worship                    → lists the available gods with their alignment
worship <god>              → changes your faith
worship info <god>         → shows the god's extended description and current mana
```

Changing gods resets the piety built up with the previous one: the source does not state this behavior explicitly, but it is the reading most consistent with piety being defined as devotion to your *current* god — so it is a **design choice** stated in the code, not a certain fact from the source.

### Piety

Piety measures how faithful and generous a character has been toward their god. It grows **only** by sacrificing valuable objects with `SACRIFICE` (not with `AUTOSAC`, see below), and the source warns explicitly that it grows slowly: "*it takes some time and patience to raise your piety, so do not get discouraged by slow progress*" — the source gives no exact figure. Your current god and piety appear on `SCORE`, as confirmed by the source.

### SACRIFICE

```
sacrifice <object>
sacrifice all
```

`SACRIFICE` offers an object to the god you currently worship, who *may* (but need not) reward the offering. Unlike `OFFER`, it does not require a physical altar or idol to be present — a detail confirmed by the source. `SACRIFICE ALL` sacrifices everything the character is carrying.

Reward mechanics (parameters the source does not give in numbers, and therefore design choices stated in the code):

- the object must be worth at least **30** (`SOGLIA_RICOMPENSA_VALORE`);
- the character's alignment must lean in the same direction (sign) as the god's;
- if both conditions are met, there is a **15%** chance of receiving a reward in gold, equal to a random amount between half and the full value of the sacrificed object.

### The gods' mana

Every sacrifice (even an automatic one, through AUTOSAC) feeds a global "mana pool" for the god involved, as confirmed by the source ("*the mana pool of active deities increases with regular sacrifices*"). In the port this mana is a persistent counter for each god (saved via `ServerConfig`), which grows by a random amount between 1 and 5 with every sacrifice and is shown by `worship info <god>`.

### AUTOSAC

The `AUTOSAC` toggle (already tracked in `world/pk.py`/`commands/cthulhu_pk.py`) makes the character automatically sacrifice the corpse of every NPC they kill. Confirmed by the source: **automatic sacrifices do not count toward piety**, but they still feed the god's mana.

### What is declared out of scope

The code explicitly declares the following **not implemented** in this port:

- **`OFFER`/`PRAY`**: these would require physical altars or idols placed in the world for each god, the tracking of deeds tied to specific offerings for the priestly professions, and above all the mechanic whereby "*an active God or Goddess will [occasionally] make a personal response to a prayer*" — in the source, this literally assumes a staff member playing that god and answering by hand. Building a believable automatic substitute for this part is considered a system in its own right, not a simple extension of WORSHIP/SACRIFICE.

## Yithians and Mindtransfer

The **Yithians** (the Great Race of Yith) are, according to the source (*guides_yithianfaq.txt*, *helps/yithian.txt*), an advanced alien race that has learned to travel through time and space by exchanging their minds with those of other creatures, gathering knowledge to be stored in the Great Library. Physically they have cone-shaped bodies with four tentacles (two clawed, one shaped like a trumpet, one bearing a spherical sensory organ) — and they are, by the source's own admission, "*the hardest race to play on CthulhuMUD*", not recommended for beginners.

Being physically weak, Yithians spend most of their time possessing NPC bodies instead of exploring in their own. The port implements this subsystem in `commands/cthulhu_yithian.py` and `world/yithian.py`.

### MINDTRANSFER

```
mindtransfer <npc>
```

Transfers the Yithian character's mind into a target NPC body. Confirmed by the source:

- **Cost**: mana **and** movement, each equal to **10 times the NPC's level**.
- It is very difficult, nearly impossible, to possess an NPC of a higher level than your own.
- If the attempt fails against a stronger NPC, the NPC wakes up hostile and attacks.
- While you possess an NPC, your original Yithian body stays motionless and deprived of all sensory information in the room where it was — anyone could steal its equipment, talk to it without getting an answer, or even kill it, and the Yithian would not know until returning.
- Experience from kills, while you possess an NPC, is split in half between the Yithian body and the possessed body: both gain levels, but more slowly.
- Protected guards cannot be possessed. With `RETURN` the NPC stays where it is (until 15 December 2026 it vanished from the world for good); if you disconnect while possessing, your mind goes back to your own body, which leaves the game as at every logout.

The exact success formula (`possibilita_successo_mindtransfer`, a function of the level gap) is not given in numbers by the source, which speaks only of "very difficult, if not impossible": it is therefore a design choice of the port.

### RETURN

```
return
```

Brings your mind back to the original Yithian body at any time. In the port, the same command has been extended (rather than creating a new, conflicting one) to also handle the return from Astral Walk (*helps/astral_walk.txt* confirms that `RETURN` is used to go back to your physical body) and the staff's return after a `SWITCH` (*helps/switch.txt*).

### If the possessed body dies

Confirmed by the source:

- the mind automatically returns to the Yithian body;
- the experience loss on death is **smaller** than usual (in the port: halved, `PENALITA_XP_MORTE_YITHIAN = 0.5`);
- the NPC's corpse is **not** carried to the morgue (it stays where it died — the default behavior already in place for NPCs);
- the objects the NPC was carrying stay on the corpse: they do not return to the Yithian body, so they can be lost if someone else loots or sacrifices them first.

### YITH ADAPT

```
yith adapt
yith adapt <skill> [count]
```

Available only while possessing an NPC. It spends the *practices* of the Yithian body (not those of the possessed vessel) to raise a skill of the Yithian body. The base rating available is the **average** of the NPC's rating and the Yithian's rating in that skill, then modified by the average Teach rating of both bodies; only skills with a final rating above **25** appear in the list — all details confirmed by the source.

### YITH ABDUCT

```
yithabduct
```

Available only while possessing an NPC: it transports the NPC to the Great Library, letting you equip it or work on it in a relatively safe place. Confirmed by the source.

## Voodoo

The voodoo system (`commands/cthulhu_voodoo.py`) is confirmed verbatim by the source (*helps/consecrate_doll.txt*, *helps/voodoo.txt*) as part of the Voodoo skill, which covers the creation and manipulation of personalized voodoo dolls.

Procedure confirmed by the source:

1. **`CUT <target>`**: cuts a lock of hair from the target (needed for the next spell).
2. **`CAST 'CONSECRATE DOLL' <target>`**: combines a blank doll with the lock of hair, creating a personalized voodoo doll bound to that target.
3. Once ready, the doll acts **at a distance**, wherever the victim may be, through `VOODOO STAB/TWIST/TEAR`:

| Command | Effect on the victim | Effect on the doll |
|---|---|---|
| `VOODOO STAB <doll>` | Only a painful warning, no real damage | None |
| `VOODOO TWIST <doll>` | Damage (in the port: 8-16 points) | Deteriorates (loses integrity, 5-10 points); if integrity reaches zero it crumbles |
| `VOODOO TEAR <doll>` | Severe, potentially lethal damage (in the port: 30-55 points) | Destroyed immediately |

CUT, STAB, TWIST and TEAR require the Voodoo skill, and the doll answers only to whoever consecrated it. TWIST costs 5 mana and TEAR 15, and the doll needs 10 seconds between one use and the next. Cutting someone's hair is an aggression: the KILL rules apply (no newbies), and a victim who is not connected does not suffer. Until 15 December 2026 anyone holding a doll could use it with no skill, no cost and no wait.

The numerical ranges for damage and deterioration are not given by the source (which speaks only of "warning"/"damage"/"severe pain and injury, perhaps even to the point of death") and are therefore design choices of the port.

## Focus Crystal

Yithian Focus Crystals (`world/focus_crystal.py`, `commands/cthulhu_focus_crystal.py`) are confirmed by the source (*guides_yithianfaq.txt*) as objects designed for Yithians, which let them absorb skills from the creatures around them.

- **Passive absorption**: a crystal held in hand or carried in the inventory gradually "soaks up" skills from NPCs or players in the same room, through their mere presence (the source specifies that actively using a skill increases its absorption; the port simplifies this with a uniform passive tick, with no bonus for a skill "just used" — a stated design choice).
- **`LORE <crystal>`**: requires the Lore skill and shows the skills absorbed by the crystal with their internal level.
- **`USE <crystal>`**: transfers a random subset of the absorbed skills to the character using it — if the character does not know a skill, they learn it; if they already know it, they improve it. There is always a random element, as confirmed by the source.
- **Penalty for non-Yithians**: the crystals are designed for Yithians; anyone else (including a Yithian who is possessing a non-Yithian body) suffers a heavy penalty to success when using them — confirmed by the source.

The exact absorption and transfer percentages, the maximum number of skills per crystal and the pace of the passive tick are not given by the source and are therefore explicit design choices of the port.

`LORE` also works on any other object (not just crystals), showing the same information as the Identify spell: as confirmed by the source, each attempt costs **100 movement points**, and unlike the Identify spell it depends only on the rating in the Lore skill, not also on the Spell Casting skill. `USE`, on the other hand, remains specific to Focus Crystals and to the figurines made with the Create Figurine spell; on any other object it answers with an honest message instead of pretending to work.

## Doors and locks

The `OPEN`/`CLOSE`/`LOCK`/`UNLOCK`/`PICK` system (`world/porte.py`, `commands/cthulhu_porte.py`) is confirmed by the source (*helps/open.txt*), with one stated simplification: the source also mentions "trunks, chest, lockers" as objects that can be opened and closed, but the port is limited to **doors** (exits), because no container of that kind exists in the game world yet — building a whole system of lockable containers without a single real use case would have meant adding more than necessary.

Confirmed by the source: "*for doors, players must specify the direction of the door, not its name*" — so `OPEN NORTH` works and `OPEN DOOR` does not. The port's commands therefore always accept a direction and nothing else:

```
open <direction>
close <direction>
lock <direction>       (you must be holding the right key; the door must already be closed)
unlock <direction>     (you must be holding the right key)
pick <direction>       (picking the lock without a key; requires the Pick Lock skill)
```

Details of the port:

- Only exits marked as doors (`db.porta`, on either side: the staff creates them with `world/porte.py:rendi_porta` or `@set <exit>/porta = True`) are doors, and `OPEN`/`CLOSE`/`LOCK`/`UNLOCK`/`PICK` act on **both sides at once**. Until 16 December 2026 any exit became a door the first time it was `CLOSE`d, and only on that side: anyone could bar any passage, and the door stayed open from the other side. Keys are objects with `db.e_chiave` created by the staff. The built world has no keys, so `LOCK`/`UNLOCK`/`PICK` are ready but not in use for now; since 17 December 2026 it does have four doors without locks, in the Arkham buildings the source describes with a door (see chapter 6, "The building doors"): they are born open and, once closed, open again on their own after five minutes.
- `LOCK`/`UNLOCK` require holding the right key, as confirmed by the source ("*the player must have the appropriate key to do this*"); in the port, each key is tied to a single lock (`chiave.db.apre`).
- `PICK <direction>` (Pick Lock skill) attempts to pick the lock without a key: in the port it costs 50 movement points per attempt and has a chance of success tied to the skill rating (a 20-90% range). These numbers are not given by the source and are therefore explicit design choices.

The source also points to `HELP SMASH` as an alternative for forcing closed doors or objects: that command is not covered in this chapter.
