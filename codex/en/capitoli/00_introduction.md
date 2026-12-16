# Introduction

## What CthulhuMud is

*CthulhuMud ITA Redux* is a complete port, in Italian, of the classic English-language MUD *CthulhuMUD* (cthulhumud.com), a multiplayer text world set in the fictional universe of H. P. Lovecraft. Today it can be played in English as well: each player chooses their own language. The port is built on the open-source **Evennia** engine (Python) and aims for the closest possible fidelity to the mechanics, content and spirit of the original, while being a work written entirely from scratch: not a single file, not a single line of code from the original CthulhuMUD has been copied or reused. Only its public documentation (help files, guides, pages for Immortals and builders) was studied exhaustively in order to rebuild its rules faithfully.

## The philosophy of the port

Every mechanic described in this Codex falls into one of two categories, always declared explicitly in the source code and, where relevant, in this document as well:

- **Confirmed by the source**: the rule, the number or the behavior is attested by a help file, a guide or an Immortal page of the original site. In these cases the Codex cites the source (e.g. *helps/wimpy.txt*) and, when useful, quotes the original wording next to the way the port applies it.
- **Design choice of the port**: the source does not specify a detail (an exact number, a probability, a threshold) that is needed to implement the mechanic in a playable way anyway. In these cases the Codex flags it explicitly as such, instead of passing it off as original material.

This distinction is the guiding principle that has accompanied the entire development, and it makes this Codex not only a game manual but also an honest account of what comes from the source and what was invented to complete it.

## The game world

The game is set in the 1920s, in Lovecraft's universe of cosmic horror. The explorable settings include, among others:

- **Arkham**, Massachusetts: the college town of the Miskatonic, the beating heart of Lovecraft's fiction, with dozens of buildings to visit (shops, Miskatonic University, the Second Bank, homes, alleys).
- **Cairo**: including the Bazaar with its merchants, the Pyramids of Giza and the Sphinx, reachable from Arkham by ship.
- **The Dreamlands**: Lovecraft's dream dimension, reachable through the Dreaming skill or dedicated spells, which includes places such as Ulthar (the city of cats) and the Zoog Village.
- A submarine and other minor settings.

## The philosophy of the mechanics

CthulhuMud is a **classless** game: a character grows by freely acquiring *skills* through PRACTICE, LEARN, DEBATE, TRAIN and RESEARCH, not by following a predetermined class tree. At creation you choose a starting *profession* (newbie or advanced), but over time the character can learn skills outside their own profession.

**Sanity** is not a merely cosmetic number: dropping below certain thresholds triggers automatic erratic actions (fleeing for no reason, random attacks, mumbling, hysterical weeping) that the player does not directly control. It is a mechanic faithful to the spirit of Lovecraftian cosmic horror, where a character's mind is never entirely under their own control.

The game supports **unlimited reincarnations** through the REMORT system, and lets you permanently become something not entirely human through the three subraces that can be acquired in play: **Lich** (an undead spellcaster), **Vampire** and **Were** (werewolf), each with its own discipline of powers.

## How to read this Codex

The chapters that follow are organized by area of play (races, magic, combat, economy, places, and so on) and not necessarily in the order in which a new player would encounter them in the game. If you are connecting for the first time, you can focus on chapters 1 (Getting Started), 2 (Races and Subraces) and 3 (Professions and Skills) before venturing into the rest.

The command sections always give the exact syntax to type in the game, in `code` format, and each chapter states, where relevant, which mechanics are already present in the current version and which are explicitly left out of the scope of the port (with the reason why).
