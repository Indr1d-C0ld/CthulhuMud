# Getting Started

## Connecting

CthulhuMud is played through a telnet client (or through the built-in web client, if the server you connect to offers it). When you connect you see the welcome screen, which explains the two basic commands:

```
connect <username> <password>
```

to log in to an existing account, or

```
create <username> <password>
```

to create a new one. If the username or the password contains spaces, it must be enclosed in double quotes.

`create` logs you in at once: there is no need to type your name and password again (`connect` is for the following times). From there **`play`** is all you need to begin: if you have no character yet, it makes one ready for you, an investigator at Miskatonic University in Arkham, and puts you in the game; `play <name>` gives them the name you like. If you would rather choose everything yourself, use `charcreate`.

Before you enter the game with a character you are **OOC** (Out Of Character): from here you can create a new character with `charcreate`, delete one with `chardelete <name>`, or enter the game with an existing one through `ic <name>` (or simply `ic` to pick up the last character you played). One account can manage several characters. A character whose creation you have not finished shows up in the list marked "creation to finish": it cannot be played until you complete it with `charcreate`. In the middle of a fight you cannot leave your character (`ooc`), switch to another or delete it: you have to `flee` first.

## Choosing your language

CthulhuMud can be played in **English** or in **Italian**, on the same server and in the same world: other players may be reading the same events in the other language. The language is a setting of your **account**, and it applies to all your characters.

- At the welcome screen, before logging in, type `LANGUAGE ENGLISH` to see the game in English (`LINGUA ITALIANO` switches it back to Italian). That choice becomes your account's language, whether you create the account right then (`create`) or log in to one you already have (`connect`). If you choose nothing, the account keeps the language it has.
- In the game, `LANGUAGE` on its own shows the language in use, and `LANGUAGE ENGLISH` or `LANGUAGE ITALIAN` changes it, right away.

Commands work in both languages whatever language you have chosen (see *Commands in two languages* below).

## Creating a character

The `charcreate` command starts a guided, multi-step menu, which you can interrupt and resume at any time by calling `charcreate` again. The first screen also offers **Play now**, which does the same as `play`: a random profession among the five of Miskatonic, ready-made attributes, a plausible name. Otherwise you are offered three modes:

- **Guided**: you choose, step by step, first your race and then your starting profession (the professions on offer are filtered according to the race you chose, since not every race/profession combination makes narrative sense).
- **Premade**: you choose from a set of ready-made characters, one for each available starting profession: a quick way to start playing right away without going through every choice.
- **Random**: race, profession, attributes and name are rolled at random for you. If you don't like the result you can regenerate everything from scratch as many times as you like, before accepting it for good.

In all three cases, at the end of the process you are always offered a name for the character: you can accept the suggested one or choose your own. The name must have 3 to 20 letters of the Latin alphabet (accented letters are fine, digits, spaces and hyphens are not), cannot be one of the names reserved for staff and the system (`admin`, `staff`, `system`, `immortal`, channel names and the like, even when written with accents or with digits in place of letters), and must not already be taken, and "taken" does not only mean by another player: **you cannot name yourself after a non-player character that already exists in the world**. If you pick, say, the name of Arkham's jeweler, the game will turn it down with a dedicated message. The reason is practical: in a text world people are referred to by name, and two inhabitants with the same name would make every `look`, `kill` or `give` aimed at that name ambiguous. This also applies to the names proposed by the random mode, which are checked against the same rule before they are offered to you.

Your **starting profession** determines not only your starting point in the world (each profession has its own respawn room or area and, in many cases, its own MORGUE room where your corpses end up) but also your initial set of trainable skills. Changing profession later in the game is still always possible (see the chapter *The Character* for the PROF command).

At the end of creation the character starts with a small package of starting resources (HP, mana, movement, a few Practice/Train points), ready to be trained right away.

## The first useful commands

Once you are in the game, a few commands will come in handy right away:

- `look`: shows the room you are in again.
- `score`: your complete character sheet (attributes, HP/mana/movement, sanity, local currency, your god and piety if you have already chosen a faith, your subrace if any).
- `help`: while your character is below level 5, a short page with your first steps; after that the index of help topics, which `help all` always shows.
- `ask <who> [topic]`: talks with a character in the game.
- `notebook`: the clues of the current investigation and the next step.
- `help <command>`: the specific help on a command.
- `who`: who else is connected right now.
- `quit`: leaves the current session (or all your sessions, depending on the syntax used).

The following chapters of this Codex go into every game system in detail: races and subraces, professions and skill progression, magic, combat, the economy, communication and the places of the world.

## The first investigation: The Harlow Case

Those who begin at Miskatonic University find Dr. Armitage in the common room: `ASK ARMITAGE` opens **The Harlow Case**. A student has been missing for three nights, and something is whistling under the university. The investigation teaches the everyday commands as you play (moving, looking at the details of a room, talking, using a light, fighting), and the `NOTEBOOK` always tells you what to do next.

- It takes about fifteen minutes, and you can stop whenever you like.
- It has **two endings**, depending on how you face the last scene.
- The reward is 100 experience points (your first level), 60 gold pieces, 2 practices and a deed (no. 20001).
- Anyone who reaches the university can play it, once per character. Each player has their own.

It is original content of this port: it does not come from the original CthulhuMUD.

**Protection for your first steps.** Below level 3, monsters do not attack you first. If you attack them they defend themselves, so `CONSIDER` before you `KILL`.

## The Arkham investigations

The Harlow Case takes you by the hand; the other investigations do not. You solve them by reasoning, and the clues can be found in any order.

| Command | What it is for |
|---|---|
| `LOOK <thing>`, `ASK <who> <topic>` | finding clues; the highlighted words are the ones that get an answer |
| `NOTEBOOK` | reading your clues and deductions again |
| `COMBINE <clue> <clue>` | linking two clues: if the link is there, you make a deduction |
| `CHOOSE` | deciding the ending, in the right place and once you have understood enough |
| `NOTEBOOK HINT` | a suggestion, if you are stuck |

A wrong link costs one point of sanity (only once per pair, and never below 30 points). Skills open a few shortcuts, but none is required.

**Tomorrow's Obituary** begins at the Arkham Observer, on East College Street: `ASK REPORTER`. Four people died the day after the newspaper received their obituary, and the fifth bears your name.

- There is no fighting: it suits any character, even at level 0.
- It has **three endings**. One requires finding out a name that the game will not tell you.
- The reward is 300 experience points, 150 gold pieces, 3 practices and a deed (no. 20002), once per character.

**The Dead Frequency** begins at WHPL Radio, on North Peabody Avenue: `ASK ANNOUNCER`. The station signs off at midnight, but at three it goes on the air all the same, with the voice of Wanda Kowalski, the night engineer, who fell from the roof and died.

- It is a murder with four suspects, and **the culprit is not the same for everyone**: it changes from player to player, and so does the evidence. The name a friend gives you may be wrong for you.
- `COMBINE` also compares a piece of evidence with a suspect: `COMBINE ASH ACTOR`. On its own, one piece of evidence is never enough.
- You can ask **only one** of the four to confess (`ASK <whom> CONFESSION`). If you are wrong, one ending is closed for good.
- It has **four endings**, and accusing the wrong person is one of them.
- The reward is 400 experience points, 200 gold pieces, 4 practices and a deed (no. 20003), once per character.

**The Sleeper** begins at the Arkham Home for the Elderly, on East Derby Street: `ASK NURSE`. In room nine a man has been asleep for thirty-five years and has not aged a day. This morning he had dark circles under his eyes.

- The house has **two sides**. In room nine, `DREAM` always takes you to the other one: no rolls, no nightmares and no monsters. `WAKE` brings you back to the foot of the bed.
- Every link joins **one clue found awake and one found in the dream**. If two clues come from the same side, the game tells you so.
- Once the case is closed, the people who live there change: you see them as your story left them, another player as theirs did.
- It has **four endings**. Three are in plain sight; the fourth is a word that someone in town almost told you.
- The reward is 400 experience points, 200 gold pieces, 4 practices and a deed (no. 20004), once per character.

The other residents of Arkham's buildings answer `ASK` too: their trade, the rumors going round, a piece of advice or two.

## Commands in two languages

Every command in the game can be typed **in English or in Italian**: they are the same command. `LOOK` and `GUARDA` do the same thing, as do `HUG` and `ABBRACCIA`, `KILL` and `ATTACCA`, `SCORE` and `SCHEDA`. This holds for the account commands you use outside your character too: `WHO` (`CHI`), `QUIT` (`ESCI`), `PAGE` (`SCRIVI`), `IC` (`GIOCA`), `OOC` (`FUORIPERSONAGGIO`), `CHARCREATE` (`CREAPERSONAGGIO`), `CHARDELETE` (`ELIMINAPERSONAGGIO`), `SESSIONS` (`SESSIONI`), `OPTION` (`OPZIONI`), `COLOR` (`COLORI`), `STYLE` (`STILE`), `PASSWORD` (`CAMBIAPASSWORD`), `@CHANNEL` (`CANALE`), `HELP` (`AIUTO`), `LANGUAGE` (`LINGUA`).

The English names come from the original source and are the ones this Codex uses. The Italian names were added by the port for Italian-speaking players: you don't need to learn them, but don't be surprised if you see another player use them.

### The quick reference

Nearly a hundred and fifty commands (staff have more) plus two hundred socials are a lot, and the help page of one command at a time won't give you the big picture. That is what the quick reference is for:

| command | what it shows |
|---|---|
| `commands` | the available categories |
| `commands <category>` | all the commands in that category, with a description |
| `commands all` | the complete list |
| `commands search <word>` | searches command names and descriptions |

For each command the quick reference shows its English name and a one-line description (in Italian it shows the Italian name, with the English one in parentheses).

`HELP <name>` still gives the full help for a single command: the quick reference gives you the map, HELP gives you the detail.

### Socials

The two hundred and four socials have Italian names too, besides the original English ones: `SMILE` (`SORRIDI`), `BOW` (`INCHINATI`), `RASPBERRY` (`PERNACCHIA`), `YAWN` (`SBADIGLIA`), `HUG` (`ABBRACCIA`). They are not listed in the quick reference (they would outnumber everything else put together) and you look them up with `HELP`.

## Playing with a graphical client: the automatic map

CthulhuMUD Redux plays perfectly well with plain telnet, but with a graphical client the map draws itself as you walk and four bars (Health, Mana, Movement and Sanity) are always up to date.

### Arkham, the recommended client

**Arkham** is the client made for this game, for PC (built on [Mudlet](https://www.mudlet.org/)) and for Android. Besides the map and the bars, it walks you back to places you have visited, keeps a journal with notes and favourites, and opens the map offline too.

| | |
|---|---|
| download the latest version | [github.com/Indr1d-C0ld/CthulhuMUD-Mudlet/releases/latest](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet/releases/latest) |
| Windows manual | [PC · Windows x64 portatile](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#pc--windows-x64-portatile) |
| Linux manual | [PC · Avvio su Linux](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#pc--avvio-su-linux) |
| macOS, or a Mudlet you already have | [Usare un altro Mudlet](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#usare-un-altro-mudlet) |
| Android manual | [Android](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#android) |
| client commands | [Comandi locali](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#comandi-locali) |
| repository | [github.com/Indr1d-C0ld/CthulhuMUD-Mudlet](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet) |

The manuals are in Italian; the client and its command table are in both languages. Arkham connects by plain Telnet: use a password you use nowhere else.

### In the browser

The website's web client also has the map, the bars and buttons for exits and the most used commands, handy on a phone. The map stays in that browser's memory. Tap a neighbouring room to go there; guided routes, notes and the offline map are only in Arkham.

### The simple Mudlet package

If you only want the map and the bars in your own Mudlet, import the package in `client/mudlet/` in the game's repository. Don't use it in the same profile as Arkham: the two mappers get in each other's way.

1. **Toolbox → Package Manager → Install**, and choose `CthulhuMudRedux.xml`.
2. Reconnect. The line *"CthulhuMUD Redux: package active"* should appear.
3. Type `map` (or `mappa`) to open the map window.

GMCP is enabled by default in Mudlet 5: there is nothing to turn on. The proof that it works is immediate: if after connecting you see your Health and Mana values in the side panel, the data is already coming in.

### The package's commands

| command | what it does |
|---|---|
| `map` (`mappa`) | opens (or reattaches) the map window |
| `mapdiag` (`mappadiag`) | diagnostics: tells you what is arriving and where it got stuck |
| `bars on` (`barre on`) | status bars at the bottom, **with Sanity** |
| `bars off` (`barre off`) | hides them (the default setting) |

Upper or lower case makes no difference: `MAP` works as well as `map`.

The bars at the bottom are off by default because Mudlet's side panel already shows Health, Mana and Movement, and bars at the bottom would cover the last line of text. They remain available for one reason only: the side panel knows nothing about Sanity.

### What it does

The server sends two out-of-band packages: the current room at every move (number, name, area, exits and language) and your vital stats when you connect and whenever they change. The package turns them into a map that builds itself and into four bars: Health, Mana, Movement and Sanity.

### Why part of the map stays crooked

In the world of CthulhuMUD about a third of the exits (200 of 518) have a **proper name** (`courthouse`, `nave`) instead of a compass direction, and 154 rooms out of 252 have only compass exits, `in` and `out` included. This is a feature of the original MUD, and this port has kept it.

Mudlet can only lay out compass directions on its grid. So the server sends the exits **split into two groups**, and the package treats them accordingly: the compass exits go on the grid, while the ones with a proper name become special links, clickable and usable for speedwalking, but without a geometric position.

In practice the streets of Arkham and the wreck of the U-29 are drawn neatly, while building interiors hang off to one side. You can drag rooms by hand wherever you prefer: Mudlet saves their position.

A link is drawn only when **both** rooms have already been visited: until you have set foot in the destination, the exit exists in the game but not yet on the map.
