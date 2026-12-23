# Appendix: Tools for Staff and Builders

This chapter documents the commands reserved for staff (the three Evennia permission levels used in this port: **Builder**, **Admin**, **Developer**, from least to most powerful) and the philosophy behind how the game's hostile content (the bestiary) is built. It is a technical appendix, not meant for ordinary players, but it is an integral part of the Codex because it describes mechanics that really exist in the code.

The original source (`research/site_corpus/immhelp_commands.txt`) lists six nominal ranks for Immortals — Hero, Creator, Lesser God, God, Greater God, Implementor — plus a handful of cross-cutting "flags" (admin, builder, enforcer, questor) that granted access to specific commands regardless of rank. This port has a single real administrator, not a staff of several people: replicating the whole six-step ladder would have added complexity with no practical benefit. The stated design choice (`world/staff.py`) is to map each command onto the closest Evennia level **by power**, not by name: what matters is what each command does, not the exact label of its original rank. For the same reason, many commands translated from `evennia/commands/default/` still carry a lock of the form `cmd:perm(commandname) or perm(Level)`: the command-specific permission (`perm(boot)`, `perm(dig)`, etc.) is never assigned individually in this installation, so in practice the actual requirement is always just the generic level permission shown in the "Permission" column of the tables below.

## Moderation and account management

Commands from `commands/cthulhu_admin.py`, translated from Evennia's standard admin set for completeness, even though in this deployment they are used by a single moderator.

| Command | Syntax | Permission | What it does |
|---|---|---|---|
| `boot` | `boot[/switch] <account> [: reason]` | Admin | Kicks an account off the server, disconnecting all its active sessions. Switches `quiet` (does not notify the user) and `sid` (targets by session id instead of by name). Records the action in the security log. |
| `ban` | `ban [<name or ip> [: reason]]` (alias `bans`) | Developer | Prevents an account from logging in by name, or blocks an address: IPv4 (also a whole subnet with the `*` wildcard), a network in CIDR notation (`203.0.113.0/24`) or an IPv6. It applies to telnet, the web client and the website, and closes at once the connected sessions it covers. The superuser and local addresses cannot be banned. With no arguments, shows the numbered list of active bans. Asks for confirmation before applying the ban. |
| `unban` | `unban <banid>` | Developer | Removes a previously set ban, identified by the numeric id shown by `ban`. Asks for confirmation. |
| `userpassword` | `userpassword <account> = <new password>` | Admin | Resets an account's password, with the standard Django/Evennia password validation. Only for accounts of lower rank than yours (the superuser outranks everyone); the new password is not echoed back. It also works out of character. |
| `perm` | `perm[/switch] <object or *account> [= <permission>[,<permission>...]]` (alias `setperm`) | Developer | Assigns or removes (`/del`) individual permission strings on an object or, with `*name`/`/account`, on an account. Without a right-hand side, lists the permissions already present. Does not let you assign a permission higher than your own. |
| `wall` | `wall <message>` | Admin | Sends an announcement to every session connected to the server, including those not yet logged in. |

## Builder communication and forcing

Commands still in `cthulhu_admin.py`, but with a lower permission threshold because they are also useful during ordinary content building (to test NPC reactions, send scene messages, and so on).

| Command | Syntax | Permission | What it does |
|---|---|---|---|
| `emit` | `emit[/switch] [<obj>, <obj>, ... =] <message>` (aliases `pemit`, `remit`) | Builder | Emits an arbitrary message to one or more rooms/accounts, or to your own surroundings if no target is given. The `contents` switch also sends it to the contents of the target objects; `remit` and `pemit` are forms already restricted to rooms and to accounts, respectively. |
| `force` | `force <character>=<command string>` | Builder | Forces a character or an NPC to execute a command as if it had typed it itself — useful for making a monster or an NPC act for testing or for a scene, without writing dedicated logic. Only on someone of lower rank than yours (or with no permissions): the forced command runs with the target's permissions. Every FORCE goes into the security log and into the control room's events. Rooms, exits and objects cannot be forced (they have no commands). |

## World building: rooms and exits

The essential core of `commands/cthulhu_building.py`. The source (`evennia/commands/default/building.py`) offers 25 building commands totaling more than 4,600 lines: only the core that is really needed to build rooms/exits/objects by hand was translated here; the rest (attributes, typeclasses, locks, searching, prototypes...) is in `cthulhu_building_advanced.py` (next section).

| Command | Syntax | Permission | What it does |
|---|---|---|---|
| `@create` | `create[/drop] <name>[;alias;alias...][:typeclass]` | Builder | Creates one or more new objects, optionally as an instance of a specific typeclass. `/drop` puts it straight into your current location instead of your inventory. |
| `@desc` | `desc[/edit] [<obj> =] <description>` | Builder | Sets the description of an object (or of the current room, if omitted). `/edit` opens a persistent line editor (EvEditor) for long texts. |
| `@destroy` (`@delete`, `@del`) | `destroy[/override/force] [obj, obj2, [dbref-dbref], ...]` | Builder | Permanently deletes one or more objects, including ranges of dbrefs. Asks for confirmation unless `/force` is given; by default it refuses to delete objects owned by an active account (that takes `/override`) and always protects `settings.DEFAULT_HOME`. |
| `@dig` | `dig[/teleport] <room>[;alias][:typeclass] [= <exit>[,<return_exit>]]` | Builder | Creates a new room and, optionally, an exit to it and a return exit from your current location. `/teleport` moves the caller into the newly created room right away. |
| `@tunnel` (`@tun`) | `tunnel[/oneway/tel] <direction>[:typeclass] [= <roomname>]` | Builder | A shortcut for `@dig` limited to the compass, vertical and in/out directions (north, south, up, down, in, out...). The exits it creates have Italian names (`nord`, `sud`, `su`, `giu`, `dentro`, `fuori`...) and, like every direction exit, automatically get their English name and aliases (north/n, up/u, out...). `/oneway` does not create the return exit. |
| `@link` | `link[/twoway] <object> [= <target>]` | Builder | Sets the destination of an existing exit. Without a right-hand side, shows the current destination; with an empty `=`, clears it (like `unlink`). `/twoway` links two already existing exits both ways. |
| `unlink` | `unlink <object>` | Builder | Unlinks an exit from its destination (a subclass of `@link` with the right-hand side forced to empty). |
| `@sethome` | `sethome <obj> [= <home_location>]` | Builder | Sets an object's safety "home": the location it gets sent back to if its current location ceases to exist. |
| `@name` (`@rename`) | `name <obj> = <newname>;alias1;alias2` | Builder | Renames an object and/or assigns it aliases. With `*accountname` it renames an account instead. |
| `@open` | `open <exit>[;alias][:typeclass][,<return_exit>] = <destination>` | Builder | Opens a new exit from the current room to the given destination, with an optional return exit. |

### English names and descriptions

Every room, exit and object in the world has, next to its Italian name and description, an English name and description stored in twin attributes: `nome_en` and `desc_en` (and, in general, `db.<attr>_en` for any text attribute that has an English version). Players who play in English see those; if the English attribute is missing, they see the Italian text instead. The English name also works as an **alias**: a player who types `get sword` finds the "spada".

The world builders take care of this on their own: `costruiscimondo` ("build world"; see "Rebuilding the world from code" below) gives the English name and description not only to what it creates but also to everything it finds already in place, so a running world is aligned simply by running the command again. Exits that are directions (`nord`, `su`, `fuori`...) get their English name and aliases automatically when they are created.

For content built by hand:

- **The English name in square brackets**, right after the Italian one, in `create`, `dig` (room and exits), `open` (exits), `tunnel` (room) and `name`:

  ```
  dig cucina[kitchen];cuc = nord, dispensa[pantry];disp
  open navata[nave];nav, sagrestia[sacristy] = #123
  create spada[sword];lama
  tunnel n = casa di mike[Mike's house]
  name lanterna = lanterna rotta[broken lantern];rotta
  ```

  The bracketed name goes into `nome_en` and becomes an alias. Directions (`nord`, `su`, `fuori`...) get their English name on their own.
- **The `/en` switch** for what already exists:
  - `desc/en [<obj> =] <English description>` writes `desc_en`; `desc/en <obj> =` with no text removes it, and the Italian description applies again;
  - `desc/edit/en <obj>` opens the editor on `desc_en`;
  - `name/en <obj> = <English name>[;alias;alias]` sets `nome_en` and the English aliases, replacing the English ones given before; `name/en <obj> =` with no name removes them.
- **`@set`** works for any other text attribute, which has its `_en` twin (`@set here/desc_en = ...`). For names prefer `name/en`: `@set obj/nome_en` does not add the alias.

`@examine` shows whether `nome_en` and `desc_en` are present. As with Italian names, an exit's English name or alias must never match a command (`look`, `get`, `north`...): an exit always wins over a command (see "The risk: an exit always wins over a command" below).

## World building: attributes, typeclasses and prototypes

More advanced commands, from `commands/cthulhu_building_advanced.py`.

| Command | Syntax | Permission | What it does |
|---|---|---|---|
| `@alias` (`setobjalias`) | `alias[/category/delete] <obj> [= alias[,alias,...]]` | Builder | Manages an object's permanent aliases (different from the personal nicks created with `nick`: these change the object itself and are visible to everyone). `/category` groups them under a category; `/delete` removes a specific alias. |
| `@copy` | `copy <original> [= <newname>[;alias][:location][,<newname2>...]]` | Builder | Duplicates an object and its properties. Without an explicit target, it creates a copy named `*_copy`. |
| `@cpattr` | `cpattr[/move] <obj>/<attr> = <obj1>/<attr1>[,...]` | Builder | Copies an attribute from one object to one or more others. `/move` deletes it from the source after copying (equivalent to `@mvattr`). |
| `@mvattr` | `mvattr[/copy] <obj>/<attr> = <obj1>/<attr1>[,...]` | Builder | Moves an attribute between objects; it is a simple wrapper around `@cpattr`/move. |
| `@set` | `set[/switch] <obj>/<attr>[:category] = <value>` | Builder | Sets, deletes (empty `=`) or shows (no `=`) an attribute on an object or, with `*account`, on an account. Also accepts primitive Python structures (lists, dictionaries, tuples) and references to objects via `$dbref(#nn)` or `$search(key)`. Dedicated switches for scripts, channels, accounts and global search by room/exit/character. |
| `@typeclass` (`@type`, `@parent`, `@swap`, `@update`, `@typeclasses`) | `typeclass[/switch] <object> [= typeclass.path]` | Builder | Shows or changes an object's typeclass. `/update` reruns only the initial creation; `/reset` wipes all attributes, effectively making it new; `/prototype` overwrites it with a saved prototype; `/list` lists the available typeclasses. |
| `@wipe` | `wipe <object>[/<attr>[/<attr>...]]` | Builder | Deletes all of an object's attributes, or only the ones given. |
| `@lock` (`@locks`) | `lock <object or *account> [= <lock_string>]` | Builder | Sets or shows the lock strings (the access permissions, e.g. `get: id(25) or perm(Admin)`) of an object or account. Multiple access types are separated with `;`. `/del` removes an access type. |
| `@spawn` (`@olc`) | `spawn[/switch] <prototype_key>` or `spawn <prototype_dict>` | Builder | Spawns objects from a saved or inline prototype. Includes a whole sub-set of switches to search (`/search`), list (`/list`), inspect (`/show`), save (`/save`), update already spawned objects (`/update`) or open a menu editor (`/edit`, alias `olc`). The `exec`, `permissions` and `locks` keys (inherited from a parent prototype too) and the OLC menu are reserved for Developers. |

## Debugging and development

Also from `cthulhu_building_advanced.py`: tools for inspecting the database and the server state, more useful during development/debugging than in everyday building.

| Command | Syntax | Permission | What it does |
|---|---|---|---|
| `@examine` (`@ex`, `@exam`) | `examine [<object>[/attribute]]` | Builder | Shows detailed information about an object (attributes, permissions, locks, typeclass, cmdsets...) and, optionally, about a single attribute. With `*account` it examines an account; switches for scripts and channels. With no arguments it examines the current room. |
| `@find` (`@search`, `@locate`) | `find[/switch] <name or dbref or *account> [= dbrefmin[-dbrefmax]]` | Builder | Searches the database for an object by name (partial or exact) or dbref, optionally restricted to a range of dbrefs. Filters by type (`room`, `exit`, `char`); `/loc` also shows the location of the result. |
| `@tag` (`@tags`) | `tag[/del/search] <obj> [= <tag>[:category]]` | Builder | Assigns, lists or removes grouping tags on an object; `/search` finds every object with a given tag. Also used internally by the zone population system (`world/popola_mostri.py`). |
| `@scripts` (`@script`) | `script[/switch] [object, key, script.path]` | Builder | Lists all the scripts (timers) active in the game, or those assigned to a specific object. Lets you create, start, stop, pause or delete global scripts or scripts tied to an object. |
| `@objects` | `objects [<nr>]` | Builder | Rough database statistics: how many characters, rooms, exits and other objects exist (as a percentage of the total) and the list of the last `<nr>` objects created (default 10). |
| `@teleport` (`@tel`) | `tel[/switch] [<object> to||=] <target location>` | Builder | Teleports an object (or yourself, if none is given) somewhere else. Respects the `teleport` locks (on the object being moved) and `teleport_here` (on the destination), but Admin and higher permissions always override them. `/tonone` moves the object out of any location (recoverable only by dbref). |

## Immortal powers and conveniences

Commands specific to CthulhuMUD (not to Evennia's generic toolkit), from `commands/cthulhu_staff.py`, confirmed by the source's official catalog by immortal level (`immhelp_commands.txt`) and by the individual `helps/<command>.txt` pages. See the note at the start of the chapter about the choice to map the source's six nominal ranks onto Evennia's three permissions.

| Command | Syntax | Permission | What it does |
|---|---|---|---|
| `holylight` | `holylight` | Builder | Toggles a staff convenience: while it is on, no darkness or invisibility hides anything from the user any longer. |
| `invade` | `invade` \| `invade <theme>` \| `invade stop` | Admin | Starts an invasion at once, in the area of its theme; `stop` ends it, without rewards. On its own it lists the six themes and tells how things stand. In the source (*helps/invade.txt*) it belonged to the *Questors*. The Saturday one starts on its own (see *The World and Its Places*). |
| `restore` | `restore` \| `restore room` \| `restore <character>` \| `restore all` | Admin (`all` requires Developer) | Restores HP/mana/movement to maximum and cures poison, plague and blindness. With no arguments (or with `room`) it affects everyone present in the room; with a target, only that character; `all` affects every character currently connected. In the source (`helps/restore.txt`) it was reserved for level 300 Immortals only: here it is reserved for the highest permission out of the same caution. |
| `advance` | `advance <character> <level>` | Developer | Raises or lowers a character's level, granting (or taking back) the train/practice/HP/mana/movement/skill gains normally earned by leveling up. |
| `slay` | `slay <character>` | Admin | Kills a target instantly: no roll, armor class or defensive magic can save it. Only for characters and NPCs (not rooms, exits or objects), not on yourself. |
| `freeze` | `freeze <character>` | Admin | Toggles the blocking of a character's incoming commands: a frozen character keeps seeing what happens around them but can no longer act, until unfrozen by running the command again. The block also applies outside the character (PAGE, channels, entering with another character) and to the body of a Yithian possessing an NPC; only `QUIT` stays allowed. Only for characters and NPCs, and not on yourself (you would lock yourself out). |
| `peace` | `peace` | Builder | Immediately stops all the fighting in the current room. |
| `wizinvis` | `wizinvis` | Builder | Toggles total invisibility to mortals, anywhere in the game (turns off `cloak` if it was on). |
| `cloak` | `cloak` | Builder | Toggles invisibility to anyone not sharing the same room (turns off `wizinvis` if it was on). |
| `wizlock` | `wizlock` | Admin | Toggles restricting logins to accounts with Builder permission or higher — to be used in case of serious bugs, while they are being fixed. |
| `newlock` | `newlock` | Admin | Toggles blocking the creation of new characters. |
| `switch` | `switch <npc>` | Admin | Temporarily takes direct control of an NPC (never of a player character, by explicit choice of the source). `return` to go back to your own character. The puppet lock is restricted to the calling account alone, so as not to leave the NPC "open" to others by mistake — the same pattern used for MINDTRANSFER (`commands/cthulhu_yithian.py`). |
| `incarnate` | `incarnate` | Admin | Toggles a roleplay state: turns off `wizinvis`/`cloak` and announces your entry into the game "as a mortal." A declared simplification compared to the source: here there is no automatic staff invulnerability to remove, so the command does not take away protections that do not exist. |
| `goto` | `goto <room or character>` | Builder | Instant teleport to the given room, or to the room where the given character or object is, with arrival/departure messages that can be customized with `bamfin`/`bamfout` if set. Only those who can see the staff member see the messages: under `wizinvis` no mortal notices anything. |
| `bamfin` / `bamfout` | `bamfin [<text>]` / `bamfout [<text>]` | Builder | Set the custom arrival/departure message others see when you use `goto`. With no arguments they restore the default message. The text is shown as it is (braces included). |
| `permapk` | `permapk` | Developer | Turns permadeath mode on or off for the whole game: while it is on, the death of a **player** erases their character from the database forever. In the source it was reserved for Implementor-level authority; handle with extreme care. |

## PK management: bounties, missions and automatic toggles

The PK/crime/bounty system lives in `world/pk.py` and `commands/cthulhu_pk.py`. The only command of *that* family that requires a staff permission is `permapk`, already described above: it turns permadeath on or off for the entire game. Everything else in `cthulhu_pk.py` (`murder`, `bounty`, `mission`, `deliver`) is normal gameplay, open to everyone (`cmd:all()`), and falls outside this appendix.

It is still worth pointing out to staff the personal **AUTO\*** toggles — also `cmd:all()`, so any player can set them on themselves, not staff commands — because they are part of the same death/PK subsystem and because their state affects what staff sees happening to characters:

| Command | Syntax | What it does |
|---|---|---|
| `autogold` | `autogold` | Toggles automatically taking the gold from your kills (`helps/autokill.txt`): when on, the gold of slain monsters goes straight into your purse; when off, it stays in the corpse as coins to pick up (see chapter 5). |
| `autoloot` | `autoloot` | Toggles automatically taking the equipment from your kills. Same declared simplification: NPCs do not yet put their equipment in their corpse when they die. |
| `autokill` | `autokill` | Toggles whether to try to kill rather than stun enemies in combat. Declared simplification: this port has never had a "stun without killing" resolution — 0 HP is always real death, regardless of the toggle. |
| `noloot` | `noloot` | Toggles whether your corpse can be looted even by your own group (by default it is already protected from everyone else, per `helps/death.txt`). |
| `autosac` | `autosac` | Toggles automatically sacrificing the corpses of your kills. Confirmed by the source (`helps/autokill.txt`/`helps/sacrifice.txt`): it requires already worshipping a god (`worship <god>`); automatic sacrifices do not increase piety. |
| `autolist` | `autolist` | Shows the current state of all of the character's automatic toggles (including `autosplit` and `autoassist`, handled elsewhere in the code). |

## Bestiary building philosophy

CthulhuMUD's original source built every NPC behavior with a real generic scripting engine built into the server: **MOBprograms**. A builder without access to the mud's C code could, through the OLC (*On-Line Creation*, the in-game text editor), write **scripts** made of dedicated commands (the dozens of `MPxxx` instructions documented in `immhelp_mobcommands.txt` — `MPECHO`, `MPKILL`, `MPTRANSFER`, `MPQUEST`, `MPHURT`, `MPSANITY` and many more) and hook them to **triggers** (`immhelp_triggers.txt`): "challenge" events (which could prevent someone else's action) or "reaction" events (which fired after something had already happened), in turn filterable with **conditions** (`immhelp_conditions.txt`: comparisons on level, alignment, moon phase, game time, the target's inventory...) evaluated against a **context** (`immhelp_contexts.txt`) derived from an **event** (`immhelp_events.txt`) generated and routed by the mud engine on every relevant action. To complete the picture, **flags** (`immhelp_flags.txt`) set the mob's basic behaviors (sentinel, aggressive, wanders the area...) without writing any script at all, and **resets** (`immhelp_resets.txt`) governed when and how many specimens reappeared in an area after players had cleared it.

This port **does not reimplement that engine**. There is no scripting language dedicated to mobs, no in-game OLC editor for writing triggers/conditions/scripts, and no separate data format that describes a monster without touching Python code. Enemy behaviors are written directly in Python, in two files:

- **`world/mostri.py`**: contains the `BESTIARIO` dictionary, with one entry for each type of monster (a text key, e.g. `"ghoul"`, `"cane_di_tindalos"`). Each entry defines name, description, level, HP, alignment, horror/horror type, combat skills and a handful of fields that turn the source's flags into data: `attacca_a_vista` (equivalent to AGGRESSIVE), `non_morto` (undead), `sentinella` (equivalent to SENTINEL), `wimpy_soglia` (equivalent to WIMPY), `insegue_chi_fugge` (equivalent to HUNTER/TRACKER), `sensibile_luna` (a bonus if summoned under the world condition of the same name, `moon`, already used elsewhere) and `frasi_ambiente` — the equivalent in spirit of `MPECHO`, but as a simple list of text lines instead of an instruction in a generic script. The `crea_mostro()` function in the same file instantiates an NPC from a dictionary key.
- **`world/mostri_movimento.py`**: implements periodic patrolling/wandering (equivalent to the source's "non-SENTINEL" behavior: on every tick, a random chance of moving through a valid exit) and the occasional recital of a `frase_ambiente` (ambient line) when the monster does not move.

The choice is deliberate, not a compromise born of lack of time: the source's MOBprogram/trigger/condition engine exists to serve an audience of **builders who do not touch the mud's source code** — often volunteers with access only to the OLC, never to the C underneath. This project does not have that audience: there is a single developer, who is also the only possible "builder," and who already has full access to the game's Python code. Building an entire data scripting language (parser, VM, dedicated OLC editor) only to be the sole person writing content in it would be pure overhead, with no practical benefit at all: the same result is achieved by adding an entry to a Python dictionary.

**Practical implication for anyone who wants to add a new monster in the future**: there is no (and there is no plan for an) in-game command like `MEDIT` or an OLC equivalent for creating enemies. Instead you need to:

1. Open `world/mostri.py` and add a new entry to the `BESTIARIO` dictionary, following the pattern of the existing entries (name, description, stats, skills, and any of the optional behavior fields listed above).
2. If the monster needs a movement or reaction behavior that the existing fields do not already cover (something more elaborate than "wanders, chases whoever flees, recites random lines, is sensitive to the full moon"), extend `world/mostri_movimento.py` directly (or the relevant spot in the combat code) with the new logic in Python — there is no data-only way to do it.
3. Populate the world with the new monster through the area population/reset system (`world/popola_mostri.py` and related modules), which calls `crea_mostro()` with the new key.

In other words: **adding a monster is a code change**, subject to the same review/deploy cycle as any other game feature, not a separate "content" activity reserved for a builder role without access to the source — because that role, in this project, simply does not exist.

## Server health: the "heartbeat" check

Ten seconds after every startup, the game checks on its own that the six
**global scripts** — the ones that literally keep the world's heart
beating — are really running: regeneration of HP/mana/movement,
hunger and thirst, monster repopulation, monster wandering,
focus crystals and bank interest. If it finds one stopped, it restarts it
and leaves a warning line like this one in the log:

```
[WW] battito: RigenerazioneScript era fermo (nessun timer armato) ed e' stato riavviato.
```

(The server log is in Italian: "heartbeat: RigenerazioneScript was stopped
(no timer armed) and has been restarted.")

**Seeing this line is not an alarm in itself**: it is the check
doing its job. In the current configuration it appears
systematically for `RigenerazioneScript` after every restart, because that
script re-arms itself with a random interval (15-45 seconds, as
in the source) and the engine does not restore it on its own after a restart.
If instead the line appeared for **other** global scripts, it would be worth
investigating: it would mean that something else has jammed.

The reason this check exists deserves to be known by
whoever runs the game. A defect of this family is **silent**:
a script can show up as "active" in every database query and
at the same time have no timer running, and therefore never
execute. Before the beta release, that was exactly the condition
regeneration was in: no character recovered HP, mana or
movement, and nothing in the interface flagged it.

Hence two practical rules for anyone diagnosing problems:

- **A script's "active" field is not proof that it is running.**
  The only reliable check is that its next firing is coming up
  (`time_until_next_repeat()` other than "none").
- **Checks on scripts must be done inside the running server**
  (for example with `@py` from a game session), not from a separate
  shell: a shell does not share the server process's timers and
  would show perfectly healthy scripts as stopped.

At the same startup the game also deletes ephemeral scripts left
orphaned by their object (for example those of a corpse that has
since been removed), which would otherwise produce errors when they fire.

## Rebuilding the world from code

CthulhuMUD's world was built over time by calling by hand, one
by one, dozens of functions scattered across the `world/` modules. As long as the
database exists, nobody notices; but if the database were lost,
the order of those calls would exist only in the memory of whoever made
them. The `costruiscimondo` command puts that order in writing, in
executable form:

- `costruiscimondo` runs all the building and population phases (the game stands still for a few tens of seconds; a second build requested in the meantime, from the game or the control room, is refused);
- `costruiscimondo/elenco` ("list") shows the phases without running them;
- `costruiscimondo/verifica` ("check") checks the world's consistency without changing anything: rooms without a description or without English, exits without a destination or a way back, NPCs without a room or with invalid hit points or level, incomplete shop entries or invalid prices.

The command is **idempotent**: on an already built world it creates nothing.
That also makes it a verification tool, because any
object it creates signals something missing from the world compared to what
the code expects. On its first run, for example, it made
a police sergeant appear who had never been in the Police Station.

The world was rebuilt in full starting from an empty database,
yielding **253 rooms and 518 exits identical** to those of the live
world, without a single error. The few remaining differences are leftovers
from play and testing (test objects, equipment generated
during tests, a monster that had wandered out of its own room),
not missing content.

### Three traps the module defuses

Anyone who had to rebuild the world by hand would run into three pitfalls, all
documented in `world/costruisci_mondo.py`:

1. There are **three different functions called `popola_tutto()`**, in
   `popola_mostri`, `popola_scenografia` and `popola_scenografia_arkham`,
   and they cover different things. Calling just one of them looks like it did everything.
2. `popola_mostri.popola_tutto()` **is not idempotent**: it regenerates
   the entire reset table on every call, adding seventy-odd
   monsters each time. To repopulate an existing world you use
   `repop.popola_tutte_le_zone_mancanti()`, which creates only what is missing.
3. The ambient NPC populators skip a room if it already contains
   **any NPC at all** — and monsters are NPCs. So they must run
   *before* the monsters, otherwise the ambient NPCs of the contested
   rooms are never born.

The order of the phases also accounts for dependencies between zones: the newbie
hubs first, the Dreamlands after Ulthar and the Zoog Village that connect to them,
hooking the hubs up to the world last. A second pass over the
topology closes any deferred links; if it creates anything,
it means the order needs revising, and the command reports it.

## In-depth audit: three silent defects

An audit following the world rebuild systematically searched
for the classes of defect the port had already run into
in the past. Three turned up, all invisible in normal use: none
produced an error message, and each required being in a
specific situation to notice it.

### The Dylath-Leen Youth Reformatory trap

Seven birth hubs out of eight gave their respawn and morgue rooms at least
one exit. The Dylath-Leen Youth Reformatory did not: having no
area module to connect them, the Reformatory Sick Ward and the Reformatory Embalming Chamber
had been left **without any exit at all**. There were two consequences:

- anyone who died with a Dylath-Leen profession was teleported
  into the Sick Ward and stayed locked in there forever — there is no
  RECALL command, and the only way out would have been Word of Recall, which a
  newbie who has just died does not know and would not have the mana to cast;
- the corpse ended up in the Embalming Chamber, just as unreachable:
  everything the character was carrying vanished from the game.

The fix is not a patch for Dylath-Leen but a general invariant
(`world/rooms_newbie.py:collega_ruoli_isolati_agli_hub`): no room
to which the game can send a player or their corpse may be without
exits. The function steps in only where there is *no* exit at all,
so it does not disturb hubs that are already connected, and it also applies to hubs that
will be added in the future.

### The Wisdom that counted for nothing

The saving roll against spells is described as "Self-Discipline
plus half of Wisdom." It read `db.wis`, however, an attribute that
nobody ever writes: character attributes live in
`attributes.get("stat_<nome>", category="cthulhu")` and are read with
`valore_attributo()`. The fallback meant that Wisdom was
**always 10 for everyone**: a character with Wisdom 18 resisted
magic exactly like one with Wisdom 3. The same error was present
in dream travel (`commands/cthulhu_dream.py`).

After the fix, measured live over 600 rolls each: 414
resistances with Wisdom 18 against 382 with Wisdom 3.

### Nine cures that left dead rows

The rule "use `.delete()` and NEVER `.stop()`" — in Evennia 6.1 `.stop()`
deactivates the script but leaves its row in the database — was already
documented and applied in `world/effetti.py`, `world/sottorazze.py` and
`typeclasses/living.py`. In `world/magic.py`, however, it had gone
unheeded in nine places, and in `world/staff.py` in two: every Cure Poison,
Cure Disease, Remove Curse, Youth, Dispel Magic and every staff
RESTORE left an inert row behind, forever.

### What was NOT a defect

The false alarms are worth recording too, because they will look like
defects again to whoever rereads the code:

- the skills without a `descrizione` are the ones that are also spells: the
  text comes from `SPELLS` via `descrizione_skill()`;
- `db.negozio` **is** the merchant's price list, not a flag, and Evennia
  returns it as a `_SaverList`, which is not a subclass of `list`;
- `NOFOLLOW` does not stop you following someone: it refuses new followers. To
  stop, you use `FOLLOW ME`, as in the DikuMUD convention;
- experience from kills depends on `active_profession`, so
  a character created by hand without a profession earns none: that is an
  intended guard;
- Limbo stays exitless and unreachable: it is Evennia's default room,
  deliberately outside the game world.

## The Italian command layer, and the risk it hides

The Italian names of the commands live in two tables:
`world/comandi_italiano.py` (an Italian name for every command that
did not already have one) and
`world/socials_italiano.py` (204, one per social). The aliases are
applied at the end of `at_cmdset_creation()`, when all the commands have already
been added.

Appending to `cmd.aliases` is not enough: from the key and aliases, Evennia builds
two lookup structures (`_matchset` and `_keyaliases`) when the
class is defined, and matching happens against those.
That is why `applica_alias_italiani()` calls `_init_command()` after
adding the names. Without that step the aliases would show up
in the list and never be recognized — a fault that seems to
work until you actually try it.

### The risk: an exit always wins over a command

In Evennia an exit's cmdset has priority **101**, the
character's **0**. An alias with the same name as an exit in the world is
therefore shadowed in every room that has that exit — and silently,
without any error message.

This is not theory: the first round of translation proposed `taglie` ("bounties") for BOUNTY and
`missione` ("mission") for MISSION, and those are exactly the names of two exits (toward
the Bounty Office in the Dylath-Leen Youth Reformatory, and on North Federal Street).
Both would have broken the command without saying so. They became
`cacciataglie` and `missioni`.

That is why `verifica_collisioni()` exists: it compares all 331
aliases against the names of the exits actually present in the world, against the names
already taken in the cmdsets, and against each other. The audit runs it: if one day
someone builds an exit called `guarda` ("look"), the check flags it
before it becomes a defect.

## GMCP data for graphical clients

The server sends two out-of-band packages (`world/gmcp.py`):

- `Room.Info` on every room change — number, name, area and exits;
- `Char.Vitals` at login and on every change in vitals — HP, mana,
  movement and sanity.

`session.msg(room_info=((), dati))` becomes the GMCP package `Room.Info`
on its own: Evennia turns underscores into dots and capitalizes the
initials. No change to Evennia is needed; you just have to pick the right
name for the outputfunc.

Exits are sent **split into two fields**, `exits` for the compass
ones and `specials` for those with a proper name, because in our
world about a third (200 of 518) are of the second kind and a client has
no way to tell them apart on its own. `dentro` and `fuori` (in and out)
count as compass exits (`DIREZIONI_CARDINALI` in `world/gmcp.py`). The
Mudlet package in `client/mudlet/` lays out the former on the grid and
treats the latter as special links.

`Room.Info` also carries `lingua` (`it` or `en`), the language of the
session receiving it: the Mudlet package uses it for its own messages.
The area (`area`) comes from the room's zone tags, with the priority given
by the order of `AREE` in `world/gmcp.py`: an Arkham street, which has
both the streets tag and the places tag, goes in "Arkham - Streets".

## Full audit: running everything, not just reading it

Previous audits checked data structures, metadata and a sample
of mechanics live. This one went a step further: **actually
running** every part of the game inside the server, and reading the logs of the
real game.

| what | how many runs | outcome |
|---|---|---|
| every command, socials included, with no arguments and on a target | 768 | a single remaining traceback, intended (see below) |
| every spell, in every situation reachable from CAST | 696 | zero failures |
| birth of a character for each starting profession | 16 | all in a complete, walkable hub |
| mechanics touched by the fixes | 35 checks | all passed |
| rebuilding the world from an empty database | — | 253 rooms and 518 exits identical |
| static analysis of all the code (pyflakes) | — | zero undefined names |

Each run takes place in a temporary room with throwaway characters,
notes the highest database id before starting and at the end deletes
everything with a higher id; then it compares the number of scripts, help
entries, channels and accounts, plus a fingerprint of ServerConfig, with the starting
ones. A deleted room moves its contents to Limbo instead
of destroying them: without the cleanup by id, the test leftovers would have
ended up there.

### The defects found

**Spells that deleted characters.** The most serious of all the
audits. Consistence, Permanence, Universality and Blade of Fury have
`bersaglio_richiesto=True` and did not check the type of target;
the function simulating the risk of "destroying the object" called
`delete()` on whatever it received. `CAST CONSISTENCE` with no arguments
targeted the caster, and with a probability between 5 and 35% the
character was **deleted from the database**; with a name, it could
delete another player, with no saving roll and no PK protection. It
came to light because the test character vanished halfway through the run.
Fixed on two levels: the `solo_oggetti` flag in SPELLS, checked by
`lancia_incantesimo` before deducting mana, and the function
`e_oggetto_inanimato()` as a last line of defense inside the destroying
function — also used by `sacrifica()`, which was not reachable from the
command (it only searches the inventory) but is also called by other code paths.

**Duplicable equipment.** Nothing removed an object
from the equipment when it left the character. Verified live:
a breastplate dropped with DROP kept counting toward armor class,
a sword handed over with GIVE stayed wielded by the one who had given it away, too.
Fixed in a single place, `LivingMixin.at_object_leave`, which Evennia
calls whenever an object leaves — DROP, GIVE, thefts, containers,
and any future code path.

**Ventriloquate could not be cast.** It is the only spell that asks for
both a target and a text, but CAST handled only one or the other:
everything after the name became text, the target stayed empty,
and the casting was refused. Now the first word is the target.

**The fleeing target got hit anyway.** If the target left
the room during the two seconds of channeling, the spell
reached it wherever it was. Now it dissipates, except for spells with
world range (the same list CAST uses to decide to look for the
target throughout the world).

**Dr. Armitage without hit points.** The only spell trainer
in the starting room is among the very first objects in the world (`#29`),
created before the NPC default values existed: he had
`hp=None`. Every heal on him raised an error, and `subisci_danno`
would have killed him with the first blow — all it took was a newbie trying *Shocking
Grasp*, which Armitage himself teaches, on Armitage himself. The trigger
"No violence in the reading room" blocks only KILL. Fixed with
`completa_default_mancanti()`, which assigns the default values only to the fields
that are missing without touching the others, and which is now a phase of
`costruiscimondo`: it completed 183 entities born before certain defaults existed.

**Six spells broken on NPCs.** Refresh, Step Lightly, Mana
Transfer, Cure Light, Magical Campfire and Drain Vitality did
`min(bersaglio.db.X_max, …)`, but NPCs have no maximum mana, movement or
sanity. `CAST REFRESH <npc>` ended in an error. The helper
`_ricarica()` treats a missing maximum as "this pool does not exist."
The same defect was in the magic food given to an NPC with FEED and in the
regeneration script.

**Scheduled callbacks on vanished objects.** Five `delay(N, x.delete)`
tried to delete an object that was already gone — a summoned ally that had been killed,
food created by magic and then eaten before its thirty minutes were up — and
three callbacks (the end of Charm Person, the completion of a casting, the end of a
Psychology session) did not check that the character still
existed. It all ended up in the log as "Unhandled error in Deferred".

**A typo inside Evennia.** In `evennia/server/inputfuncs.py` the function
for the MSDP `REPORT` contains `kwargs["outputfunc_name":"report"]`, with a
colon instead of `] =`. Mudlet invokes it on every connection: 14 errors in the
log in one week. Fixed in our `server/conf/inputfuncs.py`, which
Evennia loads after its own and which replaces the functions of the same name — a
patch inside the library would vanish at the first update. The same
file now also handles the four messages Mudlet sends on connecting
that Evennia did not recognize.

**Minor.** IGNORE and REPLY run by an NPC via ORDER (with no account);
the random character screen that did not show the profession's
modifiers; a guard against an arrival with no arguments on the same
screen.

### A mistake by the audit itself

To launch the runs I logged in as admin and puppeted him. `ic admin`
made him reappear where he had been — a street in Arkham with wandering monsters — and
while the server was executing the runs they attacked him: 45 hit points, 11
sanity and 5 experience lost. He was restored to his previous values,
and since then the runs are launched **out of character**: `@py` also works
at the account level, and the character never enters the game. The
three suites from previous rounds that need to puppet him take a snapshot
of admin's state first and restore it afterward, with a field-by-field check.

### What was not a defect

- `@scripts dummy` logs a traceback **on purpose**:
  "dummy" is not a known script, so the command tries to create one with
  that path, fails and records it with `log_trace()` before replying.
- The 183 entities without `posizione` and `stati`, and the 78 without `equip`, were not
  at any risk: every read of those fields is guarded with `or {}`.
- `/accounts/login/` and `/password-reset/` return 404 because they do not
  exist: Evennia's login is at `/auth/login/`. All 11 links
  actually present on the public pages respond.

### Checks that keep these defects from coming back

The static audit now has a regression section: every spell that
can destroy its target must be marked `solo_oggetti`; every
living entity must have hit points; a spell that asks for
a target and a text must find CAST ready to handle it; and no
scheduled deletion may be a bare `delay(N, x.delete)` — this last one
analyzed on the syntax tree, because a docstring describing the
old defect must not trip the check.

## Untouchable service NPCs: where the rule lives

The protection is the `NPC.intoccabile` property (`typeclasses/npcs.py`),
derived from the role and not from a flag someone has to remember: it is true for anyone with one
of the attributes listed in `NPC.RUOLI_INTOCCABILI`, each one set
by its own population script.

| Role | Attribute | Who sets it | In the world |
|---|---|---|---|
| shopkeeper | `db.negozio` | the `popola_negozi*` scripts | 52 |
| trainer | `db.is_practice_trainer` | Dr. Armitage, Maro the blacksmith | 2 |
| therapist | `db.terapeuta` | `world/popola_terapeuti.py` | 8 |
| innkeeper | `db.albergatore` | `world/popola_alberghi.py` | 4 |
| Bounty Office clerk | `db.impiegato_taglie` | `world/rooms_bounty_office.py` | 1 |

Today there are 66 untouchables, because Maro the blacksmith is both a shopkeeper and a
trainer. None of the bestiary's 79 monsters is one. The first version
of the rule covered only trainers and shopkeepers; therapists, innkeepers and
the bounty clerk were added right afterward, for the same
reason: without them, one of the game's services disappears. A new service
role is protected by adding its attribute to `RUOLI_INTOCCABILI`;
any single NPC, by setting `db.intoccabile = True` from within the game,
without touching the code.

Instead of blocking commands one by one, the rule sits at the **mandatory
chokepoints**, so it also covers the code paths that will be added later:

- `LivingMixin.subisci_danno` — every death in the game passes through here
  (weapons, spells, special moves, voodoo, area effects, damage
  over time), except staff `SLAY`;
- `LivingMixin.avvia_combattimento` — an untouchable is never engaged and never
  engages anyone;
- `world/pk.py:uccidi_o_murder` — the gate for `KILL` and `MURDER`;
- `world/magic.py:lancia_incantesimo` — no spell cast by someone else, before
  deducting mana; and `_infliggi_danno_magico`, the helper for some thirty
  attack spells, which skips them in area effects.

The few extra points are there to give a clear message instead of damage that is
announced and then canceled: `_trova_bersaglio` for special moves (which
also covers trip, disarm and dirt kicking, which do no damage),
`tenta_bite`, voodoo `CUT`, `TAME`, `MINDTRANSFER`, `LICH DOMINATE`, and
Cause Riot, which without the guard would have made the shopkeeper hostile forever.

Testing found a case that only running the code could reveal:
`_infliggi_danno_magico`, after the damage, makes the target counterattack.
With the damage canceled but the counterattack still active, an Earthquake
dragged the shopkeeper into combat against the player. Hence the
rule that an untouchable never engages anyone.

## The control room: the administration panel

Since 14 December 2026 CthulhuMud has a web administration panel, the **control room** (*regia*), at `/cthulhumud-admin/` on the same server, reserved for the admin with its own login (separate from the game's accounts). There is also an Android app, *Regia CthulhuMUD*, that talks to the same panel.

| Section | What it does |
|---|---|
| Overview | game status, with the weather in the three areas and the invasion under way or the next one; start, reload, restart and shutdown with a warning to players in both languages and a chosen delay; online players with their language; resources; the heartbeat of the global scripts, with "re-arm" |
| Players | sessions, accounts and characters with the full sheet; messages in two languages, teleport, restore, freeze, kick, ban, permissions, password, language |
| Map | every room, area by area, with players live, monsters and NPCs; tapping a room shows its description and exits and lets you teleport a player there |
| Statistics | accounts, characters by race, profession, level and language, economy, leaderboards, events of the week |
| Telemetry | online players, server and portal CPU and memory, machine load: two hours, a day, a week, a month |
| Console | live logs; staff commands with their output (except those that run code, stop or reload the game, or make others run them, like `force`: the buttons are there to stop and reload) |
| Moderation | channels with their history, mute and unmute, announcements; account and address bans |
| Settings | 55 game constants (experience, monsters, Saturday invasion, PK, magic, sanity and hallucinations, economy, remort, pre-login chat) that take effect at once, without a restart |
| World, Events | global scripts and `costruiscimondo`; the log of game events (logins, deaths, levels, kills, PK), of the control room's own actions and of the staff commands given in the game (BAN, BOOT, PERM, FORCE, SLAY, FREEZE…), with a filter by type |

How it works: the panel is a separate service, and it talks to the game through an internal API that runs inside Evennia's Server process and only answers from the machine itself, protected by a token. Settings are stored in the game's database and survive restarts. The panel refuses commands that run code on the server (`py` and the like) and those that open menus or editors.

The game started from the panel ("Start", "Restart") runs in a systemd unit of its own, `cthulhumud-gioco`, with the same restrictions as the system service: it no longer depends on the panel, which can be restarted or isolated without touching the game.

Two consequences for staff:

- a shutdown requested from the panel is respected by the automatic check, which will not restart the game until the same panel starts it again;
- the event log brought to light a bug in Evennia 6.1: when the interval of a running script was changed (the regeneration script does it on every tick, with a random interval), Evennia marked it as stopped in the database, and did not resume it at the next restart. The heartbeat check set it going again (see *Server health*). Now the script corrects that flag itself.
