<p align="center">
  <img src="game/web/static/website/images/banner_cthulhumud.webp" alt="CthulhuMud Redux: the online role-playing game based on the Cthulhu Mythos" width="100%">
</p>

<h1 align="center">CthulhuMud ITA Redux</h1>

<p align="center">
  <b>The open-source Italian port of the classic Lovecraftian MUD CthulhuMUD</b><br>
  rebuilt from scratch on the Evennia engine, playable in Italian and in English
</p>

<p align="center">
  🇮🇹 <a href="README.md">Versione italiana</a> · 🇬🇧 English
</p>

<p align="center">
  <img alt="Evennia 6.1.0" src="https://img.shields.io/badge/Evennia-6.1.0-4b8bbe?style=for-the-badge">
  <img alt="Python 3.13" src="https://img.shields.io/badge/Python-3.13-3776ab?style=for-the-badge&logo=python&logoColor=white">
  <img alt="Django 6.0" src="https://img.shields.io/badge/Django-6.0-0c4b33?style=for-the-badge&logo=django&logoColor=white">
  <img alt="License GPL-3.0" src="https://img.shields.io/badge/license-GPL--3.0-blue?style=for-the-badge">
  <br>
  <img alt="Languages: Italian and English" src="https://img.shields.io/badge/languages-italiano%20%C2%B7%20English-009246?style=flat-square">
  <img alt="Telnet on port 8889" src="https://img.shields.io/badge/telnet-8889-555?style=flat-square">
  <img alt="Web client" src="https://img.shields.io/badge/client-web%20%2B%20telnet-6f42c1?style=flat-square">
  <img alt="GMCP for Mudlet" src="https://img.shields.io/badge/GMCP-Mudlet-e05d44?style=flat-square">
  <img alt="World rebuildable from code" src="https://img.shields.io/badge/world-rebuildable%20from%20code-2ea44f?style=flat-square">
  <img alt="Running on Balthasar" src="https://img.shields.io/badge/running%20on-Balthasar-2ea44f?style=flat-square">
  <img alt="Control room" src="https://img.shields.io/badge/control%20room-%2Fcthulhumud--admin-8a6d3b?style=flat-square">
  <img alt="Android app" src="https://img.shields.io/badge/app-Android-3ddc84?style=flat-square&logo=android&logoColor=white">
</p>

> [!NOTE]
> **This is the public version of the project**: all the code of the game, the website, the control-room panel and the Android app, the Codex and the Mudlet package. It does not contain the secrets, the database of the live game or the research corpus (a mirror of cthulhumud.com's documentation, which is not ours). It is updated with `strumenti/esporta_pubblico.py` from the private working repository.
>
> Play at `timrouter.dns.army`, port 8889 (telnet), or in the browser at [timrouter.dns.army/cthulhumud](https://timrouter.dns.army/cthulhumud/?lang=en).
>
> [Arkham](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet) is a cross-platform client for Windows, Linux, macOS and Android. [Download the client](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet/releases/latest).

## Contents

- [What it is](#what-it-is)
- [Two languages](#two-languages)
- [Start in a minute](#start-in-a-minute)
- [The Arkham investigations](#the-arkham-investigations)
- [The living world](#the-living-world)
- [The game in numbers](#the-game-in-numbers)
- [What it looks like](#what-it-looks-like)
- [The world](#the-world)
- [Game systems](#game-systems)
- [The Codex](#the-codex)
- [Playing with Arkham, in the browser or with Mudlet](#playing-with-arkham-in-the-browser-or-with-mudlet)
- [Repository layout](#repository-layout)
- [Restore and re-initialization](#restore-and-re-initialization)
- [Running on Balthasar](#running-on-balthasar)
- [The control room](#the-control-room)
- [The control room's Android app](#the-control-rooms-android-app)
- [Status, audits and known defects](#status-audits-and-known-defects)
- [Timeline](#timeline)
- [License and credits](#license-and-credits)

## What it is

*CthulhuMud ITA Redux* is a MUD: a text-based, multiplayer role-playing game set in the 1920s of H. P. Lovecraft's Mythos. It is a complete Italian port of the classic English-language [CthulhuMUD](https://www.cthulhumud.com/), a MUD derived from Merc 2.1 by way of ROM 2.3 and SunderMud 1.0. Since December 2026 it can be played in English too, on the same server and in the same world.

It contains not a single line of the original code. It was written from scratch in Python on the [Evennia](https://www.evennia.com/) engine, through an exhaustive study of the original site's public documentation: 1040 pages of help files, guides and manuals for the Immortals. Every rule in the code and in the manual is labeled in one of two ways:

- **confirmed by the source**, with a reference to the corpus file it comes from;
- **design choice of the port**, when the source is silent on a detail needed to make the mechanic playable.

You play via telnet on `timrouter.dns.army`, port 8889, with our own client **[Arkham](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet/releases/latest)** for PC and Android (the recommended way: [manual, in Italian](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#readme)), or from the browser at [timrouter.dns.army/cthulhumud](https://timrouter.dns.army/cthulhumud/?lang=en). In both the map draws itself. Every command can be typed in Italian or in English: `LOOK` and `GUARDA`, `KILL` and `ATTACCA`, `SCORE` and `SCHEDA` are the same command, and so are, outside the character, `WHO` and `CHI`, `QUIT` and `ESCI`, `IC` and `GIOCA`.

## Two languages

Each player chooses their own language, Italian or English, and can change it at any time. Everyone shares the same world: an Italian player and an English player in the same room each read the room, the objects, the fights and the messages in their own language.

| Where | How to choose English |
|---|---|
| **Telnet and Mudlet** | at the login screen, type `language english` (the screen is in both languages until you choose); the choice becomes your account's language, both when you create it and when you connect |
| **In game** | `language` shows the current language, `language english` / `lingua italiano` changes it, right away and for all your characters |
| **Website** | the *Italiano · English* selector at the top right, remembered by the browser; links ending in `?lang=en` open the site in English |
| **Web client** | it opens in the website's language: from the English site, the login screen is already in English |
| **Codex** | the website offers the English Codex to whoever reads it in English |

Italian remains the source language of the port: every text is born in Italian and has its English version right next to it, in the same place in the code. Where the Italian translated a name from the original game (skills, spells, professions, places, monsters, socials), the English is the original name. The rules of the translation are in [TRADUZIONE.md](TRADUZIONE.md) (in Italian), the shared terminology in [traduzione/glossario.md](traduzione/glossario.md).

![The same scene seen at the same moment by a player in English and one in Italian](docs/comunicazione/2026-12-14-due-lingue/immagini/3-stessa-scena-due-lingue.jpg)

<sub>The same scene in the Miskatonic Common Room, seen at the same moment by Ellery, who plays in English, and by Bruno, who plays in Italian: even Dr. Armitage answers each of them in their own language.</sub>

The code holds **8,601 bilingual texts** (`T(italian, english)`), none left in Italian only according to the checker [`strumenti/controlla_traduzioni.py`](strumenti/controlla_traduzioni.py); rooms, exits, objects and NPCs carry their English name and description in the `nome_en` and `desc_en` attributes.

## Start in a minute

1. **`create <name> <password>`**: the account is created and you are in at once, with nothing to type again.
2. **`play`**: a ready-made investigator at Miskatonic University in Arkham ([`game/world/gioca_subito.py`](game/world/gioca_subito.py)). To choose race, profession and name, use `charcreate`.
3. **`ask armitage`**: **The Harlow Case** begins ([`game/world/caso_harlow.py`](game/world/caso_harlow.py)), a guided investigation of about fifteen minutes that teaches the game as you play. Four rooms, two witnesses, five clues, one creature and **two endings**; `notebook` remembers the clues and the next step.

Beginners also get a short help page (`help`; the full index is `help all`) and some protection: below level 3, monsters do not attack first (adjustable from the control room). The final fight is tuned for a level 0 character: with fixed-seed dice it is won 58 times out of 60.

## The Arkham investigations

After the Harlow Case, which teaches, come the real investigations: you solve them by reasoning, and the game does not spell out every next step. The engine ([`game/world/indagini/`](game/world/indagini/)) is shared by all cases.

- **`look`** and **`ask`** gather the clues, in any order, from the places and people of the town.
- **`notebook`** keeps them. **`combine <clue> <clue>`** draws a deduction from two of them, if the link is there; a wrong link costs one point of sanity.
- **`choose`** decides the ending, in the right place and once you have understood enough.
- **`notebook hint`** gives a suggestion to those who are stuck. Skills open shortcuts, but none is required and there is no fighting.

The first case is **Tomorrow's Obituary**: the Arkham Observer is receiving obituaries of people who are still alive, and the latest bears the player's name. Twelve clues, four deductions, three new places and **three endings**. It begins with `ask reporter`, in the newsroom. The reward is 300 experience points, 150 gold pieces, 3 practices and a deed. It is original content of this port.

The second is **The Dead Frequency**: WHPL Radio signs off at midnight, but at three in the morning it goes on the air all the same, with the voice of its night engineer, dead these three weeks. Four people had a reason to kill her, and **the culprit changes from player to player**: the game draws one when the case opens, and the evidence changes to match. Thirteen clues, five deductions, two new places and **four endings**; there is only one confession you can ask for, and whom you ask matters. It begins with `ask announcer`, at WHPL Radio. The reward is 400 experience points, 200 gold pieces, 4 practices and a deed. This too is original content.

The third is **The Sleeper**: in room nine of the Home for the Elderly a man has been asleep for thirty-five years without aging, and one morning he has dark circles under his eyes. The house has **two sides, the waking one and the dreamed one**: at the foot of the bed `dream` takes you to the other, with no rolls and no nightmares, and `wake` brings you back; every deduction links a clue from up here with one from down there. Thirteen clues, five deductions, four new places with four characters who exist only there, and **four endings**, one of which is a word you have to find. It begins with `ask nurse`, at the Home for the Elderly on East Derby Street. The reward is the same as for the second case. Original content again.

The 33 residents of Arkham's buildings also answer `ask`, from the archivist to the cemetery caretaker: each has a trade, some rumors and a piece of advice or two.

## The living world

Since 23 December 2026 things happen in Arkham even when nobody is playing.

- **The sky changes** ([`game/world/meteo.py`](game/world/meteo.py)). Arkham, Cairo and the Dreamlands each have their own climate, only outdoors and with the seasons of the real calendar: at Christmas it snows in Arkham. The room description has one more line, different by day and by night, and a message arrives when the weather changes. `weather` reports it on demand.
- **It matters.** Control Weather acts on the whole area; Call Lightning and Acid Rain ask for open air and bad weather, as in the source; Werewolves recharge only under the moon.
- **A newspaper comes out**, *The Arkham Observer* ([`game/world/giornale.py`](game/world/giornale.py)): one issue a day, at six in the morning (Italian time). The town news is real (deaths, hunts, closed investigations and new arrivals of the previous twenty-four hours), with the weather and the times of the full moon; the rest is made up and changes every day. Read it in the game with `news`, or on the website under *Newspaper*, in both languages. On the website, which is public, **the names of the characters do not appear**; whoever kills another player is never named, and the endings of the investigations are never told.
- **On Saturday night something invades** ([`game/world/invasione.py`](game/world/invasione.py)): at 9 p.m., Italian time, each week in a different area among Arkham, Cairo and the Dreamlands. Six themes, three waves, one leader. **It can be faced alone**: how many creatures come, and how strong they are, depends on who is there. They stay outdoors, the residents are left alone, and if time runs out no one loses anything. The newspaper announces it from Friday and on Sunday tells how it went; `invasion` says where the fighting is, or when the next one will be.
- **Those who lose their reason see things that are not there** ([`game/world/allucinazioni.py`](game/world/allucinazioni.py)): below 30 sanity come sounds, voices and presences that only that player can see, more often below 10. They take nothing away, and exits, map, bars and investigations always tell the truth.
- **`notify`** turns the weather, newspaper and invasion messages off and on.

<p align="center">
  <img src="docs/immagini/giornale_en.png" alt="An issue of the Arkham Observer on the website: news, sky, letters and classified ads" width="80%">
  <br><sub>The Arkham Observer on the website, from the test server.</sub>
</p>

<p align="center">
  <img src="docs/immagini/invasione_en.png" alt="The Black Tide in the web client: where the creatures are, and a fight in Goode Lane under the snow" width="80%">
  <br><sub>The Black Tide, a Saturday invasion, from the test server.</sub>
</p>

## The game in numbers

| | | | |
|---:|:---|---:|:---|
| **253** | rooms | **518** | exits |
| **222** | NPCs in the live world | **12** | monster types in the bestiary |
| **6** | playable races | **3** | permanent subraces (Lich, Vampire, Werewolf) |
| **16** | starting professions | **39** | advanced professions |
| **289** | skills | **235** | spells |
| **204** | socials | **410** | commands (socials included) |
| **6** | secret societies | **20** | quests, plus 20 deeds |
| **≈ 77,000** | lines of Python, tests excluded (81,000 with the control room) | **164 + 159** | pages of Codex, in Italian and in English |
| **8,601** | bilingual texts | **55** | game settings from the control room |

The races are Humans, Deep Ones, Mi-Go, Shoggoths, Yithians and Zoogs. The societies include the Masonic Lodge of Arkham, the Esoteric Order of Dagon and the Warriors of Light.

## What it looks like

<p align="center">
  <img src="docs/immagini/sito.png" alt="The home page of the game website" width="88%">
  <br><sub>The game website: registration, character list, channels, guide, newspaper and web client. A selector at the top right switches it between Italian and English.</sub>
</p>

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/immagini/sessione_telnet.svg" alt="A game session via telnet">
      <p align="center"><sub>Via telnet: entering the game, leaving the Common Room of Miskatonic University, checking the character sheet.</sub></p>
    </td>
    <td width="50%" valign="top">
      <img src="docs/immagini/client_web.png" alt="The web client with map, status bars, exits and commands to tap">
      <p align="center"><sub>The web client, with nothing to install: map, bars and buttons, with the links to Arkham at the top.</sub></p>
    </td>
  </tr>
</table>

The images come from real games on a test server, in Italian except the newspaper: telnet is from 13 December 2026, website and web client from the 22nd, the newspaper from the 23rd.

## The world

<p align="center">
  <img src="docs/immagini/mappa_mondo.svg" alt="Map of the areas: the waking world and the Dreamlands" width="94%">
</p>

The world is split into two halves, waking and dreaming, which touch at a single point: the Great Library of the Yithians.

- **The waking world** (209 rooms, counting the 10 of the Great Library) revolves around **Arkham**: 36 streets and 72 buildings, from Miskatonic University to the police station. It also includes the sunken **wreck of the U-29**, **Cairo** with its Bazaar and the Sphinx, and the **non-human realms**: the sunken city of Y'ha-nthlei, the Mi-Go Mothership and Yuggoth.
- **The Dreamlands** (43 rooms) are reached by dreaming, with the `DREAM` command. They hold **Ulthar**, the **Zoog Village**, the Reformatory and the Bounty Office of **Dylath-Leen**, and the paths between them. Two rooms can only be reached by following the investigation *The Sleeper*.
- **The Great Library** of the Yithians (10 rooms, already counted in the waking world) is an area of its own: players of a Yithian are born there, and from there a gate leads on foot to the Dreamlands Crossroads. For the dream rules (`DREAM`, `WAKE`) it belongs to the waking world.

Each starting profession has its own **recall** room, its own **respawn** room and, almost always, its own **morgue**. These are the "starting places" on the map, plus the four rooms of the Harlow Case, the three of *Tomorrow's Obituary*, the two of *The Dead Frequency* and the two waking ones of *The Sleeper*.

About a third of the exits (200 of 518) have a proper name (in Italian `tribunale`, `navata`; each one has its English name too) instead of a direction, as in the original MUD; 154 rooms out of 252 have only compass exits, counting `in` and `out` too. The figures are those of the world rebuilt from scratch.

## Game systems

What follows is the list of implemented systems. Each one is described in full in the [Codex](#the-codex), with its sources.

<details>
<summary><b>Character and progression</b></summary>

- `PLAY` to begin at once, or character creation: guided, preset (16 ready-made characters) or random. You can't take the name of an existing NPC.
- Seven attributes, races with a recommended difficulty, starting professions filtered by race.
- Advanced professions with entry requirements and required *deeds*, profession change with `PROF`.
- Skills trained with `PRACTICE`, `LEARN`, `TRAIN` and `DEBATE`, levels, XP loss on death, `REMORT`.
- Permanent subraces with their own resource pools: blood for Vampires, power for Liches, lumen for Werewolves.

</details>

<details>
<summary><b>Magic</b></summary>

- 235 spells, from healing to necromancy, from portals to chaos magic.
- `CAST` and `RITUAL`, mana cost, non-instant casting with channeling and interruption.
- Portals, summonings, curses, wards, shapechanging, focus crystals, voodoo dolls.
- Spells that depend on the sky: Control Weather, Call Lightning, Acid Rain.

</details>

<details>
<summary><b>Combat and dangers</b></summary>

- Combat rounds, `WIMPY`, `FLEE`, special moves (`DISARM`, `BASH`, `KICK`…), ammunition.
- Player killing with `KILL` and `MURDER`, bounties, newbie protection, `PERMAPK` mode.
- **Real sanity**: horror wears it away and, as it drops, the character performs actions nobody ordered. It is recovered through therapy or the Psychology skill.
- Hunger and thirst, decaying corpses, morgues.
- Monsters with a bestiary, aggression, pursuit of those who flee, autonomous movement and repopulation.

</details>

<details>
<summary><b>Economy, societies and groups</b></summary>

- Five regional currencies: Dollars, Gold, Crowns, Copper and Yuggos.
- Shops with opening hours, hotels, a bank with interest, lockers, forging of weapons and armor on an anvil.
- Secret societies with ranks and clan founding, worship of the gods with piety, groups and followers with `ORDER`.
- Bounty Office missions, deeds and quests, with a guided investigation for beginners.

</details>

<details>
<summary><b>Communication and interface</b></summary>

- Game channels, `TELL`, socials (204), ignore, chat before login.
- The whole interface in Italian or in English, the player's choice, including Evennia's Italian translation, completed by hand (it was originally at 24%).
- Command reference, in-game help, GMCP (`Room.Info`, `Char.Vitals`) for MUD clients.
- Game clock with Merc's pace: one game day every 30 real minutes. A moon with a cycle of 28 game days, about five and a half real hours.
- `WEATHER`, `NEWS` and `NOTIFY`: the weather, the daily newspaper and which notices to receive.

</details>

<details>
<summary><b>Staff tools</b></summary>

- Complete, translated building: `@dig`, `@open`, `@create`, `@set`, `@lock`…
- `FREEZE`, `BOOT`, `BAN`, `WIZLOCK`, `SLAY`, `RESTORE`, `SWITCH`, `PEACE`.
- `COSTRUISCIMONDO` to rebuild or check the whole world from the code.

</details>

## The Codex

<p align="center">
  <img src="docs/immagini/codex.png" alt="Cover, table of contents and races chapter of the Codex" width="94%">
</p>

The [CthulhuMud Codex](codex/codex_cthulhumud_en.pdf) is the complete game manual, as a PDF. The English edition's Markdown sources are in [`codex/en/capitoli/`](codex/en/capitoli); the Italian original, 160 pages, is [`codex/codex_cthulhumud.pdf`](codex/codex_cthulhumud.pdf), with its sources in [`codex/capitoli/`](codex/capitoli).

| Chapter | Contents |
|---|---|
| [Introduction](codex/en/capitoli/00_introduction.md) | what the port is and how to read it |
| [Getting Started](codex/en/capitoli/01_getting_started.md) | connecting, choosing the language, character creation, first commands, Mudlet |
| [The Character](codex/en/capitoli/02_character.md) | races, attributes, subraces, professions, skills |
| [Magic and Spells](codex/en/capitoli/03_magic.md) | casting, mana, saving rolls, every spell |
| [Combat, Survival and Dangers](codex/en/capitoli/04_combat.md) | combat, PK, sanity, death |
| [Economy, Societies and Groups](codex/en/capitoli/05_economy_society.md) | currencies, shops, bank, societies, groups |
| [The World and Its Places](codex/en/capitoli/06_world_places.md) | the areas, one by one |
| [Communication, Faith and Special Powers](codex/en/capitoli/07_communication_special.md) | channels, gods, powers |
| [Appendix for the staff](codex/en/capitoli/08_staff_building.md) | staff and building commands |

To rebuild them you need pandoc 3.9 and WeasyPrint 70.0, the versions that made the PDFs: they are pinned with their hashes in [`codex/requirements.txt`](codex/requirements.txt) (pandoc comes inside `pypandoc-binary`). In a throwaway venv, from the repo root:

```bash
uv venv -p 3.13 /tmp/venv-codex
uv pip sync --python /tmp/venv-codex/bin/python --require-hashes codex/requirements.txt
P=$(dirname "$(find /tmp/venv-codex -name pandoc -type f | head -1)")
PATH=$P:/tmp/venv-codex/bin:$PATH bash codex/build.sh       # Italian
PATH=$P:/tmp/venv-codex/bin:$PATH bash codex/en/build.sh    # English
```

The scripts print the versions they use and warn if they differ from the lock; they also copy the PDF into the website's static files (then `evennia collectstatic`). `CODEX_DATA=YYYY-MM-DD` in front of the command rebuilds an edition with its own date.

The website's help page links to the Codex in the reader's language.

## Playing with Arkham, in the browser or with Mudlet

### Arkham for desktop and Android

This is the recommended client, featured on the website's home page, in the web client and in the Codex. The addresses used by the website live in one place, `ARKHAM` in [`game/web/lingua_web.py`](game/web/lingua_web.py).

[Arkham](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet) uses the game’s GMCP messages to draw your map, update four status bars and guide you between visited rooms. Search your journal notes to find a place again.

The [Arkham releases](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet/releases/latest) include a **portable Windows x64 ZIP** with Mudlet bundled (extract it and run `Arkham.cmd`), a Linux launcher, a Mudlet package for macOS, Windows and Linux, and an Android APK. The manuals are in its repository, in Italian: [Windows](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#pc--windows-x64-portatile), [Linux](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#pc--avvio-su-linux), [macOS and any Mudlet](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#usare-un-altro-mudlet), [Android](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#android), [map](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#pc--mappa-e-movimento), [commands (both languages)](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#comandi-locali). Telnet is unencrypted, so use a dedicated password.

If you use Arkham, keep the package below in a separate profile to prevent the two mappers from interfering with each other.

### The web client

Next to the game text, browser players get the map, the four bars, the exits and the most used commands as buttons. On a phone the bars sit at the top, the buttons at the bottom, and the map opens over the text.

<p align="center">
  <img src="docs/immagini/client_web_telefono.png" alt="The web client on a phone (Italian interface): the text with exits to tap, and the open map" width="60%">
</p>

- The map follows Arkham's rules (neighbours vote, the 36 streets have their place) and stays in the browser's memory. Tap a neighbouring room to go there. Guided routes, journal and offline atlas remain exclusive to Arkham, whose links sit at the top of the panel.
- The plugin is [`cthulhu_pannello.js`](game/web/static/webclient/js/plugins/cthulhu_pannello.js), styled by [`cthulhu_pannello.css`](game/web/static/webclient/css/cthulhu_pannello.css). On connecting it sends `client_grafico`: only from then on does the game send it `Room.Info` and `Char.Vitals` ([`game/world/gmcp.py`](game/world/gmcp.py)). An old page left in a browser cache does not receive them, and prints no errors.
- The bars, Arkham's and Mudlet's included, now update after every command and at every regeneration tick, if something changed. Before, they only moved with a step or a wound.

### Mudlet package included in this repository

The package in [`client/mudlet/`](client/mudlet) adds to [Mudlet](https://www.mudlet.org/) a map that draws itself as you walk, and four status bars: Health, Mana, Movement and Sanity.

1. In Mudlet: **Toolbox → Package Manager → Install**, then choose `CthulhuMudRedux.xml`.
2. Reconnect: the line *"CthulhuMUD Redux: package active"* should appear (in both languages, until the package learns which one you play in).
3. Type `map` to open the map window (upper or lower case makes no difference: `MAP` works too).

| Command | What it does |
|---|---|
| `map` (or `mappa`) | opens or re-docks the map window |
| `mapdiag` (or `mappadiag`) | diagnostics: says what arrives and where things got stuck |
| `bars on` / `bars off` (or `barre on` / `barre off`) | shows or hides the bars at the bottom, Sanity included |

Mudlet version: 4 or 5 will do, the latest (5.1.2, November 2026) is recommended. The package only uses long-standing functions of the map API, GMCP and Geyser's gauges; if `openMapWidget` is missing (older Mudlets) it opens the map in the docked pane. It is tested with the test bench below, not yet live with 5.1.2.

The package speaks the player's language: the server sends it with every room (the `lingua` field of `Room.Info`); with an older server the package learns it from the `language`/`lingua` commands and from the aliases you use. It remembers it between sessions. The map works in both languages: rooms are recognized by their number, an area already drawn under its Italian name is renamed rather than duplicated, and named exits follow the language you play in. A new room never lands on top of another one in the same area (it used to happen with `out` after logging in indoors).

The server sends exits in two groups: compass exits go on the grid, named exits become clickable special links. [`prova_mapper.lua`](client/mudlet/prova_mapper.lua) is a test bench that runs the mapper outside Mudlet, with real `Room.Info` packets, also replayed in English.

## Repository layout

```
game/                         the game (Evennia game folder)
├── commands/                 49 command modules: game, staff, building, socials
├── typeclasses/              characters, NPCs, rooms, objects, scripts
├── tests/                    automated tests (evennia test) and the permission table
├── requirements.in           direct dependencies; requirements.txt is the lock with hashes
├── requirements-override.txt Twisted 26.10 over Evennia 6.1.0's twisted<25 constraint
├── world/                    113 modules: rules, registries, world building
│   ├── lingua.py             the two languages: T(italian, english), account language
│   ├── ban.py                bans: one rule for BAN, the control room and every way in
│   ├── regia/                the control room's internal API, events, settings
│   ├── costruisci_mondo.py   single entry point to rebuild the world
│   ├── verifica_mondo.py     consistency checks (costruiscimondo/verifica)
│   ├── gioca_subito.py       a ready-made character with a single command
│   ├── caso_harlow.py        the guided investigation for beginners
│   ├── indagini/             the investigation engine, the cases and the voices of Arkham's people
│   ├── meteo.py              the weather, the climates and the moonlight
│   ├── giornale*.py          The Arkham Observer: composition and texts
│   ├── invasione*.py         the Saturday night invasion: waves, strength, rewards and texts
│   ├── allucinazioni.py      what characters with little sanity see
│   ├── avvisi.py             the notices each player chooses to receive
│   ├── grazia.py             the grace period when the connection drops in combat
│   ├── insegnanti.py         who teaches what, and up to which level
│   ├── rooms_*.py            area topology
│   ├── popola_*.py           NPCs, monsters, shops, scenery
│   ├── spells.py, magic.py   spells and their effects
│   ├── skills.py             skills and skill groups
│   └── professions_*.py      starting and advanced professions
├── server/
│   ├── conf/                 settings, secret_settings, startup hooks, inputfuncs,
│   │                         telnet.py (telnet port defences)
├── web/                      website and web client, in two languages (lingua_web.py), accesso.py (website login);
│                             static/vendor/: jQuery, Bootstrap, GoldenLayout, favico.js served locally;
│                             static/webclient/: language, map, bars and buttons of the web client
└── locale/it/                Italian translation of Evennia (.po and .mo)
codex/                        the manual: Markdown chapters, PDF, build.sh, requirements.txt (pandoc, WeasyPrint)
└── en/                       the English Codex
regia/                        the control room panel (aiohttp, own venv): code, pages, map, tests, deploy, lock
app-android/                  the Regia CthulhuMUD Android app, with the signed APK in dist/
client/mudlet/                Mudlet package and mapper test bench
deploy/
├── systemd/                  service, watchdog and timer, with install.sh
└── apache/                   HTTPS proxy on /cthulhumud/, with install.sh
docs/immagini/                the images of this README
docs/comunicazione/           landing logbook notes and X posts, with their images
traduzione/                   English translation: glossary, assignments, notes
strumenti/                    translation checker and module import tool
TRADUZIONE.md                 the rules of the translation
README.en.md                  this README
```

## Restore and re-initialization

From a clone of this repository the world is rebuilt from the code, with all its inhabitants. Tested on 13 December 2026 on a test environment with Evennia 6.1.0, Django 6.0.11 and Python 3.13.5.

### Common environment

```bash
uv venv -p 3.13 venv          # or: python3 -m venv venv
source venv/bin/activate
uv pip sync --require-hashes game/requirements.txt     # or: pip install --no-deps --require-hashes -r game/requirements.txt
```

### First start

First create `secret_settings.py` from the template and put a long random `SECRET_KEY` in it; then create the database.

```bash
cd game
cp server/conf/secret_settings.esempio.py server/conf/secret_settings.py   # then set your own SECRET_KEY
mkdir -p server/logs
evennia migrate
evennia collectstatic --noinput
EVENNIA_SUPERUSER_USERNAME=admin \
EVENNIA_SUPERUSER_PASSWORD='<password>' \
evennia start
```

Then, in game, with the `admin` account:

```
ic admin
costruiscimondo/elenco     lists the phases without running them
costruiscimondo            builds the world and starts the global scripts
```

`COSTRUISCIMONDO` is idempotent: run again on an already built world, it creates nothing and confirms *"Nulla da creare: il mondo e' allineato al codice."* (nothing to create: the world matches the code). It also gives the existing world its English names and descriptions, so a world already in play becomes bilingual without being rebuilt.

> [!TIP]
> The rebuilt world is more up to date than the live one. In the real database 70 monsters out of 79 were born before the bestiary had a horror type and moon sensitivity, and they lack them. In the rebuilt world they all have them.

## Running on Balthasar

Since 13 December 2026 the game runs on Balthasar, restarted from this backup's database and aligned with the code through `COSTRUISCIMONDO`.

| | |
|---|---|
| **Website and web client** | [https://timrouter.dns.army/cthulhumud/](https://timrouter.dns.army/cthulhumud/), through Apache over HTTPS |
| **Telnet** | `timrouter.dns.army`, port 8889 (forwarded by the Fritz!Box) |
| **Folder** | `~/Claude/balthasar-cthulhumud`: a copy of this repository, with the venv in `venv/` |
| **Startup** | `cthulhumud.service`, plus `cthulhumud-watchdog.timer`, which restarts it every 5 minutes if it has gone down |
| **Landing** | "CthulhuMUD" card, with the close, shut down and restart switches; private "CthulhuMUD · Regia" card |
| **Control room** | [https://timrouter.dns.army/cthulhumud-admin/](https://timrouter.dns.army/cthulhumud-admin/), admin only (see [The control room](#the-control-room)) |
| **Backup** | nightly, in `/var/backups/balthasar/cthulhumud/` (14 snapshots) |

### Ports

| Port | Service | Listening on |
|---:|---|---|
| 8889 | telnet | `::`, that is IPv4 and IPv6; at most 8 connections per address, closed if they do not log in within 3 minutes |
| 4001 | website | `127.0.0.1` only: from the public only Apache reaches it |
| 4002 | web client websocket | `127.0.0.1` only, forwarded by Apache on `/cthulhumud/ws` |
| 4005 / 4006 | internal Portal↔Server ports | `127.0.0.1` |
| 4010 | the control room's internal API (token) | `127.0.0.1` only, inside the Server process |
| 8106 | the control room panel | `127.0.0.1` only, forwarded by Apache on `/cthulhumud-admin/` |

Website and websocket listen only locally because Apache exposes them over HTTPS, and because the landing's "port" switch lives in Apache's vhost. Opened to the network, ports 4001 and 4002 would bypass it.

### Day-to-day management

```bash
servizio stato cthulhumud     # how it's doing
servizio chiudi cthulhumud    # closes website and web client; telnet stays open
servizio spegni cthulhumud    # really stops the game: the watchdog won't restart it
servizio accendi cthulhumud   # turns it back on
```

The watchdog has an `ExecCondition` on the switch `/var/lib/balthasar/interruttori/motore/cthulhumud` and on the flag `regia/dati/fermato-dal-pannello`: when the game is shut down on purpose, from the landing or from the panel, it does not restart it.

### The Evennia game index

Since 22 December 2026 the game has been listed in the [Evennia Game Index](http://games.evennia.com/), the public list of games built with Evennia. Texts and addresses are in `GAME_INDEX_LISTING`, in [`settings.py`](game/server/conf/settings.py), but nothing is sent unless the file `game/server/indice-evennia.attivo` exists. That file is kept out of git, so that a copy of the code does not list itself in our name. It is switched on and off without sudo, from `game/`:

```bash
touch server/indice-evennia.attivo && ../venv/bin/evennia reload   # on
rm server/indice-evennia.attivo && ../venv/bin/evennia reload      # off
```

At startup and then every half hour it sends, over plain http: the texts, the contact email address (which the index does not publish), the number of connected and total accounts, the versions of Evennia, Python and Django, and the operating system.

### Updating the code

The private repository is no longer on GitHub (since 22 December 2026): the full history is on Melchior and on Balthasar, and commits travel directly over ssh. From Melchior:

```bash
bash strumenti/invia_balthasar.sh
```

The script moves `main` forward on Balthasar only if the history is linear, then says what is needed. If the game changed, on Balthasar:

```bash
cd ~/Claude/balthasar-cthulhumud/game && ../venv/bin/evennia reload
```

If files under `regia/` changed: `systemctl --user restart cthulhumud-regia` (the game keeps running). If `regia/requirements.txt` changed, or the panel's venv does not exist yet: `bash regia/deploy/installa.sh`, which creates it or brings it in line with the lock, runs the tests and restarts the service (no `sudo`).

`evennia reload` restarts only the Server process. If the Portal changes (for example [`game/server/conf/telnet.py`](game/server/conf/telnet.py) or the telnet settings) a full restart is needed, which also drops players' connections: `sudo systemctl restart cthulhumud`. Not `evennia restart` from a shell: the game would come back outside its unit, with no sandbox and no limits. "Restart" in the control room panel is fine instead: since 16 December 2026 the panel brings the game back up in a systemd user unit of its own, `cthulhumud-gioco`, with the same restrictions (see [`regia/LEGGIMI.md`](regia/LEGGIMI.md)). If the units in `deploy/systemd/` change, first `sudo bash deploy/systemd/install.sh`. If the static files change (for example the Codex PDFs), `../venv/bin/evennia collectstatic --noinput`. If `game/requirements.txt` changes, first `uv pip sync --python ../venv/bin/python --require-hashes requirements.txt` (see "Dependencies and tests" below).

The live database, `game/server/evennia.db3`, is in the repo as a historical snapshot and is no longer updated. On Balthasar git must not touch it: `git update-index --skip-worktree game/server/evennia.db3` (already done), so an update that changed it would stop instead of overwriting the game in progress. Do not use `git checkout .`, `git stash` or `git reset --hard` in that folder. Secret files are `600` (`secret_settings.py`, the databases) and the project folder is `750`.

### Dependencies and tests

Library versions are pinned, with their hashes, in [`game/requirements.txt`](game/requirements.txt): 46 packages, and a new installation gets exactly those. The direct dependencies are in [`game/requirements.in`](game/requirements.in) (today only `evennia==6.1.0`).

**Twisted 26.10.** Evennia 6.1.0 declares `twisted<25`, but Twisted 24.11 has a telnet port flaw that lets the Portal run out of memory (CVE-2026-115778) and eight more advisories. Since 16 December 2026 the lock installs Twisted 26.10.0 over that constraint, with [`game/requirements-override.txt`](game/requirements-override.txt); every other package stayed at its previous version. It is tested with the full suite and on a live instance: telnet with GMCP, web client, website with login, `reload` and full restart, control room API and panel, and the three telnet port defences. The game's own subnegotiation defence ([`game/server/conf/telnet.py`](game/server/conf/telnet.py)) stays: it protects an installation made without the lock and writes the address to the security log. With pip the lock is installed with `--no-deps` (pip would refuse the conflict declared by Evennia; `pip check` reports it, as expected); `uv pip sync` installs it as it is. When a new Evennia accepts Twisted 26, the override goes away (upstream: PR evennia/evennia#4011).

To update a library, change `requirements.in` (or the override) and regenerate the lock. uv keeps the versions already in the lock, so only what is needed changes:

```bash
cd game && uv pip compile requirements.in --python-version 3.13 --generate-hashes \
    --override requirements-override.txt -o requirements.txt
```

The control room panel has its own lock, [`regia/requirements.txt`](regia/requirements.txt) (aiohttp 3.14.5 and psutil 7.2.2, from [`regia/requirements.in`](regia/requirements.in)), and its own venv in `regia/venv`, created by `regia/deploy/installa.sh`: it no longer uses the Debian packages `python3-aiohttp` (3.11, with CVEs still open) and `python3-psutil`. The Codex tools have [`codex/requirements.txt`](codex/requirements.txt) (see "The Codex").

The website and the web client no longer load anything from outside: jQuery 3.8.0, Bootstrap 4.6.2 (with Popper), GoldenLayout 1.5.8 and favico.js 0.3.10 live in [`game/web/static/vendor/`](game/web/static/vendor/), taken from npm with their integrity checked and loaded with their hash (`integrity`); the web client's fonts no longer come from Google Fonts. Versions, sources and hashes in [`VERSIONI.txt`](game/web/static/vendor/VERSIONI.txt). They stay on the same major series: Bootstrap 5 and jQuery 4 change classes and attributes in every template and in Evennia's web client.

Before putting an update live (of Evennia, Django, Twisted or any library) and after every significant change, run the automated tests from `game/` (they take six to eight minutes; the `server/logs/` folder must exist):

```bash
../venv/bin/evennia test --settings settings.py tests
```

The tests ([`game/tests/`](game/tests/), 442) use a test database that they create and delete on their own: the real database is not touched. They cover:

- the game's hooks into Evennia: two languages, saving, input functions, internal names;
- the permission matrix of 439 commands for five roles, compared with [`game/tests/permessi_attesi.json`](game/tests/permessi_attesi.json), and the staff hierarchy;
- the defences of the public edge: players' text, bans, chat, names, channels, `pose`;
- the magic catalogue and one cast of every spell;
- moves that are not a step (fleeing, dying, teleports, dreams): the room you arrive in is shown only once, after the text that tells of the move;
- combat, subraces, sleep, hunger and thirst, doors, missions, clans, forging, bank and gold;
- the PK rules, currency exchange, the control room's filters and settings;
- the living world: climates, outdoor rooms, spells of the sky, moonlight, and the newspaper, which on the website must never contain a character's name;
- the hallucinations, which only the one who has them can see and which take nothing away, and the Saturday invasion: calendar, waves, strength according to who is there, rewards, safe places;
- the world's consistency and the translation checker;
- the web client's map and bars, and the links to Arkham on the home page;
- the way into the game and the Harlow Case, with both endings and the difficulty of the fight;
- the investigations: the cases played through in both languages, every ending, the hints, the doors, the highlighted words that must always get an answer; for *The Dead Frequency*, all four culprits, found by reading nothing but the notebook; for *The Sleeper*, the way down into the dream, the way back, and what each player sees once the story is over;
- the dependencies: the lock's Twisted, the telnet defence with Twisted 24.11 and 26.10, the panel's and the Codex's locks, the website libraries with their hashes, no deprecated Python calls.

A known finding not yet fixed can be documented with a test marked `@unittest.expectedFailure`: once fixed it becomes an "unexpected success", and the mark has to go (as happened with MAG-1 and MAG-13 in the third round). If a lock changes on purpose, the permission table is regenerated by putting `CTHULHU_AGGIORNA_PERMESSI=1` in front of the test command.

On the live world, `costruiscimondo/verifica` checks, read-only, for rooms without English, exits without a way back, NPCs without a room and incomplete shop entries.

### Installing from scratch

The two scripts must be run with `sudo`, once only:

```bash
sudo bash deploy/systemd/install.sh   # service at boot + watchdog every 5 minutes
sudo bash deploy/apache/install.sh    # proxy in the existing HTTPS vhost
```

The Apache script first saves a copy of the vhost. If `configtest` fails, it puts it back on its own and reloads nothing.

> [!IMPORTANT]
> Some deployment parameters are written in the code. If they change, they must be updated **together**:
>
> - the path `/home/randolph/Claude/balthasar-cthulhumud` and the user `randolph` in the systemd units;
> - the public name `timrouter.dns.army` in `CSRF_TRUSTED_ORIGINS`, in `WEBSOCKET_CLIENT_URL`, in `HOSTNAME` and `WEBSITE` of `mssp.py` (what MUD listings read) and in the Apache proxy;
> - the ports in `settings.py` and in the proxy.

Email notifications to the staff about new accounts go through the Brevo SMTP relay, in a separate thread with a 15-second timeout. The credentials go only in `secret_settings.py`; if the password is empty, sending is skipped without blocking registration.

## The control room

Since 14 December 2026 CthulhuMUD has an administration panel, like Balthasar's other game servers: [https://timrouter.dns.army/cthulhumud-admin/](https://timrouter.dns.army/cthulhumud-admin/), reserved for the admin, with its own login. The design is in [`regia/PROGETTO.md`](regia/PROGETTO.md), usage and installation in [`regia/LEGGIMI.md`](regia/LEGGIMI.md) (both in Italian, like the panel).

![The Arkham map in the control room, with two test players](docs/comunicazione/2026-12-14-regia/immagini/1-mappa-arkham.jpg)

| Section | What it does |
|---|---|
| Overview | game status, with the weather in the three areas and the invasion under way or the next one; start, reload, restart and shutdown with a warning to players in both languages; online players; resources; heartbeat of the global scripts |
| Players | sessions, accounts and characters with the full sheet; messages, teleport, restore, freeze, kick, ban, permissions, password, language |
| Map | the 253 rooms area by area, like an archive chart, with players live, monsters and NPCs; click a room for details and teleport |
| Statistics | accounts, characters by race, profession, level and language, economy, leaderboards, events of the week, monsters by species |
| Telemetry | online players, server and portal CPU and RAM, Balthasar's load: 2 hours, 24 hours, 7 and 30 days |
| Console | live server and portal logs; staff commands (those that run code, such as `py`, are refused) |
| Moderation | channels with their history, mute and unmute, channel announcements; account and address bans |
| Settings | 55 game constants (experience, monsters, Saturday invasion, PK, magic, sanity, economy, remort, pre-login chat...) that take effect at once, without a restart |
| World, Events, Options | global scripts and `COSTRUISCIMONDO`; the log of game events and of the control room's actions; panel password |

How it is built:

- **inside the game**, `game/world/regia/`: a JSON API started in the Server process (`server_services_plugins.py`), on `127.0.0.1:4010` only, protected by a token in `game/server/regia.token`; the event log (`game/server/regia_eventi.sqlite`) and the settings, stored in Evennia's database;
- **outside the game**, `regia/`: the panel (Python, aiohttp and psutil in its own venv, `regia/venv`, from the lock `regia/requirements.txt`), user service `cthulhumud-regia` on `127.0.0.1:8106`, with login (password only as a scrypt hash in `regia/dati/config.json`, outside git), sessions, a limit on failed attempts, the telemetry archive and starting/stopping the game with `evennia`;
- **Apache** publishes the panel under `/cthulhumud-admin/` (`regia/deploy/`): over https from anywhere, over http only from the home network and the VPN; from outside an http request goes to https.

To update it after sending from Melchior: `systemctl --user restart cthulhumud-regia` (the game is reloaded separately, with `evennia reload`, when `game/` changes).

Building the control room brought to light a bug in Evennia 6.1: when the interval of a running script was changed, Evennia marked it as stopped in the database and did not resume it after a restart. The regeneration script, which changes its interval on every tick, now corrects that flag itself.

## The control room's Android app

**Regia CthulhuMUD** is the native Android app of the control room (Kotlin and Jetpack Compose, on the model of *Regia Zomboid* and *Regia Minecraft*): it talks to the same panel, with the same login, and opens no new service. Sources, security and build in [`app-android/README.md`](app-android/README.md) (in Italian).

<p align="center">
  <img src="app-android/docs/a-panoramica.png" width="24%" alt="Overview: game running, start and stop, online players with their language">
  <img src="app-android/docs/b-mappa.png" width="24%" alt="Map of Arkham with live players">
  <img src="app-android/docs/c-personaggio.png" width="24%" alt="A character sheet with the admin actions">
  <img src="app-android/docs/d-regolazioni.png" width="24%" alt="Game settings, Experience group">
</p>

<sub>Pictures from the demo mode: the real game world, made-up players.</sub>

- **What it does:** live overview with start, reload and shutdown; a map of every room with pinch zoom and teleport; players, accounts and characters with the actions; console, moderation, settings, statistics, telemetry, events, world. Every action that changes something asks for confirmation.
- **Security:** password, session and command history encrypted with an Android Keystore key, screens that cannot be captured, app backups disabled, plain HTTP only to Balthasar's addresses.
- **Notifications:** every 15 minutes, if the game stops or restarts, if someone joins, for important events and if the control room is not answering; without signing in again at every round.
- **Distribution:** the signed APK is in the repository (`app-android/dist/RegiaCthulhuMUD-Android-1.0.2.apk`) and on Balthasar's FileGator, `APKs` folder. The signing key lives outside the repository, on Melchior, in `~/.config/regia-cthulhumud-android/`: it must be kept, or updates will not install over the app already present.

## Status, audits and known defects

The code has been through four successive audits. The last one, on 13 December 2026, combined a complete reading of the code with a live test: the world was rebuilt from an empty database and compared with the live one.

> [!WARNING]
> **Global audit of 15 December 2026.** Ten reviewers, each with a test server on Melchior, went through the game, both languages, the control room, the Android app, the website, the Codex, deployment and dependencies: **199 findings**, of which 147 defects (1 critical and 26 high), 39 improvements and 13 updates. The most urgent were **fixed the same day** (see below): those on the public edge and those about unfair advantages (theft between players, money, mana and XP from nothing, bypassed PK protections). The next day the staff hierarchy (no more escalation from Builder or Admin to Developer powers) and the most serious control room and app findings were closed too. On 16 and 17 December the minor findings were closed too, in six rounds: remaining security; automated tests and the dependency lock; game defects; two languages and documentation; Android app 1.0.2; dependencies and leftovers. Only two choices remain open: the public repository (SIS-9) and the control room also published over http (REG-10). Some game-design choices listed in the report remain open too. Full report, with evidence, files and lines and proposed fixes: ANALISI_2026-12-15.md (in Italian, with an English summary at the end).

**Fixed on 15 December 2026**, after the audit, retested on a test server and then on the live game (§ 6 of the report):

- the telnet port now defends itself ([`game/server/conf/telnet.py`](game/server/conf/telnet.py)): a subnegotiation over 4096 bytes closes the connection (a Twisted 24.11 flaw, CVE-2026-115778, that let the Portal run out of memory), at most 8 connections per address, and a connection that does not log in within 3 minutes is closed; the systemd units have `LimitNOFILE=8192` and a 1 GB memory cap;
- a `pose` with a huge width froze the game for everyone: room messages are now composed without using players' text as a format string;
- website logins have the same attempt limit as telnet, bans and the security log ([`game/web/accesso.py`](game/web/accesso.py));
- bans really work ([`game/world/ban.py`](game/world/ban.py)): by name even with a reason, by address even on the dual-stack telnet, with CIDR networks and IPv6, on telnet, web client and website, and they close connected sessions at once. The rules are the same for the BAN command and the control room.

**Fixed right after** the unfair advantages and the harm to players (§ 7 of the report, 40 checks passed):

- a single entry point for voluntary hostile actions (`world.pk.aggredisci`): special moves, bites, voodoo, subrace powers and spells follow the KILL rules, followers and summoned creatures those of whoever controls them, and someone who is not connected is not a target; special moves require the skill and you can make one per round;
- no more theft: GET searches only corpses, and Gate no longer lands you inside another character;
- no more money, mana, XP and levels from nothing: `EXCHANGE 0`, Magical Campfire, Drain Vitality on the seed, summoned creatures killed in a loop (now at most three, with no experience), group XP based on the strongest member, profession changes that multiplied the level;
- boosts no longer stack on renewal, elemental Blessings halve damage instead of cancelling it, and the overall reduction stops at 75%;
- NPCs no longer vanish: they stay in the world after a possession, killed ambient NPCs come back, and protected guards exist in a rebuilt world too.

**Fixed on 16 December 2026**: the staff hierarchy (§ 8 of the report). The prototype keys that grant powers (`exec`, `permissions`, `locks`) and the OLC menu are Developer-only; FORCE and USERPASSWORD only work on lower ranks; forced commands go into the security log without passwords; the control room console also refuses `force`, `service` and SPAWN with `exec`.

**Also fixed on 16 December 2026**: the control room and app findings (§ 9 of the report): no passwords in the panel logs, a login attempt limit that holds against parallel requests, only finite numbers in the game settings, waits that apply even without warning the players, the flag that stops the watchdog cleared when the game is back up, and Android app 1.0.1, which goes back to the login screen after a password change instead of retrying in a loop.

**Minor findings, first round** (§ 10 of the report, 16 December 2026, live the same afternoon), the remaining security:

- players' text is cleaned in one place ([`game/server/conf/inputfuncs.py`](game/server/conf/inputfuncs.py)): no more hidden MXP links that made whoever clicked run commands, system lines faked with `|/`, escape sequences that cleared other players' screens. Colours stay;
- pre-login CHAT has per-address limits and a cap for all guests together, channels have a rate limit; creating channels is up to the staff;
- character names have 3 to 20 Latin letters, with no mixed alphabets and no reserved names;
- the website has its own cookies, `Secure` and restricted to `/cthulhumud/`, security headers and a list of allowed hosts; expired sessions are deleted every day;
- the control room does not change the superuser's rank, asks for confirmation before granting Developer and closes sessions when it changes a password; the panel no longer answers 500 to compressed bodies;
- the game's systemd units are sandboxed: they only see the project folder and cannot gain privileges.

**Minor findings, second round** (§ 11 of the report, 16 December 2026, live the same afternoon): automated tests and the dependency lock. 50 tests in [`game/tests/`](game/tests/) (Evennia hooks, permission matrix, public-edge defences, magic, PK, economy, control room, world, translations), a `requirements.txt` with hashes identical to what runs on Balthasar, the Evennia hooks counted at startup with an error in the log if any is missing, `costruiscimondo/verifica` for the live world, and Vision and Teleport choosing a room in SQL instead of loading every room. See "Dependencies and tests".

**Minor findings, third round** (§ 12 of the report, 16 December 2026, live the same evening): the 51 medium and low game defects.

- **Combat:**
  - no more free escapes with QUIT, DREAM and WAKE;
  - FOLLOW only takes along those walking together, never disconnected players;
  - those who die while disconnected no longer stand in the room;
  - sleepers don't walk or fight;
  - GROWL, MESMERIZE and MAJESTY have a cost and leave teachers and merchants alone;
  - BESTOW, EMBRACE and WERE BITE ask for consent;
  - doors work from both sides (the world has four of them since the seventh round);
  - monsters go back to their zone and don't see invisible characters.
- **Magic:**
  - spells whose Italian name has an apostrophe can be cast;
  - hostile spells on objects or without a target are refused before spending mana;
  - no casting while asleep;
  - at most three charmed followers;
  - private and out-of-reach rooms (Dreamlands, Yithian Library) are excluded from Teleport and Vision;
  - AFFECTS is in English for those playing in English.
- **Economy:**
  - missions are requested at the Bounty Office and clean up the world when they end;
  - DEBATE and PROF CHANGE have the checks they lacked;
  - clans have invitations to accept and a handover;
  - the Priest of Thanatos can be reached;
  - QUEST LIST lists the quests;
  - forging picks the material.
- **Game decisions**, each adjustable from the control room:
  - 50 gold at birth and gold from monsters;
  - interest of at most 10 gold a day, and no interest after 30 days away;
  - hunger and thirst can kill;
  - newbie protection from level 0 to 14, and newbies don't attack other players.

Command errors no longer show players the traceback.

**Minor findings, fourth round** (§ 13 of the report, 16 December 2026, live the same evening): two languages and documentation.

- **Two languages:**
  - the language of an English player no longer stays active for others after a web-client or GMCP login;
  - Evennia's texts left in Italian (default descriptions, notices, disconnection reasons) are bilingual;
  - a text added to a saved list no longer falls apart;
  - outside the character the help is the game's own, and account commands have Italian names;
  - gossip's `ooc` alias no longer steals the OOC command;
  - the website's help has single categories and is entirely in the chosen language;
  - developer notes are gone from the help of 43 commands, and the English is reviewed.
- **Documentation:**
  - README and Dreamlands figures corrected, map included;
  - the command reference lists every command, and `LODGE` and `COMMANDS` have English keys;
  - the Mudlet package ignores case, and IN and OUT no longer stack rooms;
  - Arkham's streets reach Mudlet with their own area, and the MSSP values match the game;
  - channel pages are in both languages, and a reserved channel returns 404 instead of 500;
  - the Codex has no stale paths, and the PDFs carry their edition date.

**Minor findings, sixth round** (§ 15 of the report, 16-17 December 2026, live the same night): dependencies and leftovers.

- **Dependencies** (see "Dependencies and tests"):
  - Twisted 26.10 instead of 24.11, and the telnet-port defence stays;
  - the control-room panel in its own venv, with aiohttp 3.14.5;
  - website and web client with no scripts or fonts from outside servers;
  - a lock for the Codex tools too.
- **Accounts:**
  - no more entering the game with a half-created character;
  - SLAY, FREEZE, FORCE and REMORT refuse rooms and exits;
  - GOTO no longer gives away invisible staff;
  - OOC, IC into another character and CHARDELETE no longer work as escapes from combat.
- **Control room:**
  - the cold map goes from 4 seconds to 5 hundredths;
  - one world build at a time;
  - type checks in actions;
  - staff actions taken in game end up in the log;
  - the game started from the panel runs in its own sandboxed unit.

**The game choices** (§ 16 of the report, 17 December 2026), decided by the user and applied in the seventh round, live since 19 December:

- the eight advanced professions that required skills beyond the maximum can be reached: Charles Browning teaches weapons up to 85, the priest of Ulthar theology, Master Atal occultism up to 95;
- characters born before 16 December also receive the 50 starting gold, once;
- four doors without keys (Miskatonic, Synagogue, Barlow's Butcher Shop, Wingham), which open, close and reopen on their own after five minutes;
- those asleep because of a spell have the same limits as those sleeping with SLEEP;
- Werewolf Bite is an offer to accept with `were accept`;
- the Dreamlands and the Yithian Library cannot be reached with anchors, Gate or Summon: you enter the dream only by dreaming;
- if the connection drops during a fight, the character stays for 30 seconds and keeps fighting; reconnecting, you take it back with IC (`TEMPO_DI_GRAZIA_SECONDI`, adjustable from the control room). Outside combat a dropped connection logs you out at once, as before.

**The minor choices** (22 December 2026), decided by the user, live since the same day:

- during the grace period monsters do not start a new fight either, and a server shutdown gives no grace: the fight closes and the character leaves at once;
- a Yithian can anchor the Yithian Library and return there with Word of Recall, but cannot open a Portal to it;
- `LOOK` marks closed doors, and the control room sets how long they take to reopen (`SECONDI_PORTA_CHIUSA`, 5 minutes).

**Live since 13 December 2026** on Balthasar, with all the fixes below. Acceptance testing in production covered:

- the public website and web client;
- telnet from the public address;
- startup under systemd and the watchdog;
- closing and shutting down from the landing;
- a test copy of the nightly backup.

Only telnet over IPv6 from outside remains to be tested.

**Fixed on 13 December 2026**, and retested on the test server:

- `COSTRUISCIMONDO` did not start the global scripts;
- `FREEZE` did not freeze the player;
- from the second Blessing on, the bonus became permanent;
- in character creation, going back from Random to Guided added up two professions;
- the web client printed `Error or Unhandled event` at every move, because it received the GMCP packets meant for Mudlet.

**Fixed in the second round, the same day**, that is all the defects the analysis had left open:

- unhandled deaths and double death;
- player-killing rules now applied to hostile and area spells, Liches, voodoo and vampire bites too;
- Charm limited to NPCs;
- temporary effects that now survive restarts;
- level bonuses no longer repeatable by dying;
- hunters no longer follow teleports;
- a cap on RECRUIT;
- BOOT, EMIT, SWITCH and CLAN INVITE;
- limits on the chat before login;
- WIZLOCK on every way in;
- email out of the game thread;
- no more characters in Limbo;
- seven minor defects: broken objects, ghost weapons, closed doors, crystals, IGNORE, locker and courier.

`COSTRUISCIMONDO` now also realigns monsters born before the newest bestiary fields. Every fix was tested on a test server: 20 automated checks and a series of live tests with real sessions, all passed. The details, with files and lines, are in ANALISI_2026-12-13.md (in Italian).

## Timeline

| Date | Milestone |
|---|---|
| 11 September 2026 | The Evennia game folder is born |
| 12 September 2026 | Exhaustive scan of the original site: 1040 pages (`research/REPORT.md`) |
| 14 September 2026 | First full private backup; the Codex lands on the `/help/` page |
| 15 September 2026 | systemd and watchdog, telnet over IPv6, website over HTTPS behind Apache, email notifications |
| 15-16 September 2026 | The four non-human realms: built, populated, with automatic repopulation |
| 16 September 2026 | `COSTRUISCIMONDO`: the world becomes rebuildable from the code |
| 22 September 2026 | Italian interface, command reference, GMCP and Mudlet package |
| 23 September 2026 | Full audit: every command and every spell run live, eight defects fixed |
| 13 December 2026 | Full analysis, rebuild from scratch verified and all defects found fixed |
| 13 December 2026 | Live on Balthasar: public website, web client and telnet, watchdog, nightly backup and landing card |
| 14 December 2026 | Two languages: the game, the website, the web client, the Mudlet package and the Codex in English too |
| 14 December 2026 | The control room: administration panel with a live map, statistics, telemetry and settings |
| 15 December 2026 | The *Regia CthulhuMUD* Android app; both Codex editions updated with the language choice and the control room |
| 15 December 2026 | Global audit with ten test servers: 199 findings (ANALISI_2026-12-15.md) |
| 15 December 2026 | The five most urgent audit findings fixed: telnet port defences, the `pose` that froze the game, website login attempt limit, bans that work everywhere |
| 15 December 2026 | The audit's unfair advantages fixed: theft, money, mana and XP from nothing, unbounded boosts, PK rules in a single place, vanishing NPCs |
| 16 December 2026 | The staff hierarchy fixed: no more escalation from Builder or Admin to Developer powers |
| 16 December 2026 | Control room and app fixed: passwords out of the logs, attempt limit under parallel requests, finite settings, waits and watchdog; Android app 1.0.1 |
| 23 December 2026 | [Logbook note 174](https://timrouter.dns.army/?post=174&lang=en): hallucinations and the Saturday invasion |
| 23 December 2026 | The living world, second round: the hallucinations of those who lose their reason and the Saturday night invasion, announced by the newspaper (live the same night) |
| 23 December 2026 | [Logbook note 169](https://timrouter.dns.army/?post=169&lang=en): *The Arkham Observer* and the changing weather |
| 23 December 2026 | The living world, first round: weather, moonlight and *The Arkham Observer*, in the game and on the website (live the same evening) |
| 23 December 2026 | Fleeing, dying, Teleport, Gate, Word of Recall, `goto` and `yithabduct` show the room you arrive in only once (live the same evening) |
| 23 December 2026 | Five dream spells (True Dreaming, Recurring Dream, Rude Awakening, Enchanted Sleep, Accursed Sleep) show the room you arrive in only once (live the same evening) |
| 23 December 2026 | [Logbook note 160](https://timrouter.dns.army/?post=160&lang=en): *The Sleeper* |
| 23 December 2026 | The Arkham investigations: the third case, *The Sleeper*, to be solved partly awake and partly in a dream; `dream` and `wake` no longer show the room you arrive in twice (live the same day) |
| 23 December 2026 | [Logbook note 157](https://timrouter.dns.army/?post=157&lang=en): *The Dead Frequency* |
| 23 December 2026 | The Arkham investigations: the second case, *The Dead Frequency*, with a culprit that changes from player to player (live the same night) |
| 22 December 2026 | The private repository leaves GitHub: the code goes from Melchior to Balthasar over ssh ([`strumenti/invia_balthasar.sh`](strumenti/invia_balthasar.sh)) |
| 22 December 2026 | The minor choices: grace period, Yithian anchors, closed doors in `LOOK` |
| 22 December 2026 | [Logbook note 99](https://timrouter.dns.army/?post=99&lang=en): the Arkham client (1.0.0 checked against today's game) and the latest touches |
| 22 December 2026 | The front door: `create` logs in at once, `play`, help for beginners, a home page with link previews, and the guided investigation *The Harlow Case* (live the same evening) |
| 22 December 2026 | [Logbook note 109](https://timrouter.dns.army/?post=109&lang=en): the Harlow Case and the three commands to begin |
| 22 December 2026 | The game in the [Evennia game index](http://games.evennia.com/); the home page credits and links the original CthulhuMUD, from which this project is independent |
| 22 December 2026 | Database in WAL mode: fewer writes to the SSD and no risk of ruining it in a power cut; copies with the game running are made only with `.backup` |
| 22 December 2026 | [Logbook note 130](https://timrouter.dns.army/?post=130&lang=en): the Arkham investigations and *Tomorrow's Obituary* |
| 22 December 2026 | The Arkham investigations: a shared engine, `combine` and `choose`, 33 residents who answer `ask`, and the first case, *Tomorrow's Obituary* (live the same evening) |
| 22 December 2026 | [Logbook note 120](https://timrouter.dns.army/?post=120&lang=en): the map in the browser and Arkham in the foreground |
| 22 December 2026 | Arkham featured on the home page, with downloads, releases and manuals; map, bars and buttons in the web client too (live the same evening) |
| 22 December 2026 | The audit is complete: [logbook note 83](https://timrouter.dns.army/?post=83&lang=en) and X post |
| 17 December 2026 | The game choices: teachers for the eight advanced professions, 50 gold for older characters too, four doors, magical sleep, Werewolf Bite to accept, no anchors in the dream, a 30-second grace period when the connection drops in combat |
| 17 December 2026 | Minor findings, sixth round: Twisted 26.10, control-room panel in its own venv with aiohttp 3.14.5, website without external scripts, Codex lock; account and control-room leftovers |
| 16 December 2026 | Android app 1.0.2 (live the same evening): the remaining app findings (APP-2…APP-26), updated toolchain (Gradle 9.9.4, AGP 9.5.3, Kotlin 2.5.0, targetSdk 37) |
| 16 December 2026 | Minor findings, fourth round: two languages (active language, Evennia's texts, help outside the character and on the website, Italian account commands), README, command reference, Mudlet, GMCP, MSSP and dated Codex |
| 16 December 2026 | Minor findings, third round: 51 combat, magic and economy defects; starting gold and gold from monsters, capped interest, hunger and thirst that kill, newbies from level 0 |
| 16 December 2026 | Minor findings, second round: 50 automated tests, dependency lock with hashes, `costruiscimondo/verifica` |
| 16 December 2026 | Minor findings, first round: players' text cleaned, chat and channel limits, names, website cookies and headers, control room, sandboxed systemd units |

## License and credits

The code of the port is distributed under the **GNU GPL v3**: see [LICENSE](LICENSE).

- **CthulhuMUD**, the original English-language MUD, and its public documentation belong to their respective authors. The rules come from there, not the code. The mirror in `research/` is only a study reference and must not be redistributed.
- **[Evennia](https://www.evennia.com/)** is the engine the game is built on.
- The **Cthulhu Mythos** springs from the work of H. P. Lovecraft.
