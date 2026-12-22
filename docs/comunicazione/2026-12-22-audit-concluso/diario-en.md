**CthulhuMUD, the audit is complete**

A week ago [CthulhuMUD](/cthulhumud/) was [under the magnifying glass](/?post=73): nearly two hundred findings on the list, and a promise to sort out the rest in the following days. The list is closed. Seven rounds of fixes, each one reviewed and tried on a separate server before landing here, with plenty of news for players along the way.

**In the game**

- **Every advanced profession can be reached.** Eight out of thirty-nine required skills beyond the attainable maximum. Now there are people to teach them: the gunsmith Charles Browning, the priest of Ulthar and, for the occult, old Master Atal, in the Great Temple of Ulthar.
- **You start with something in your pocket**: fifty gold coins, handed to existing characters too, and monsters leave some more.
- **Hunger and thirst are serious**: ignore them for too long and they can kill you. In return, newcomers are protected from other players from level 0 to 14, though they cannot attack them either.
- **If your connection drops in combat, your character stays** for thirty seconds and keeps fighting: reconnect, type IC and take it back where it was. Leaving on purpose to escape a fight no longer works.
- **Arkham's first doors** open and close, from the Miskatonic to Barlow's butcher shop.
- More than fifty fixes across combat, magic, missions, clans and trade.

**In both languages**, English players no longer run into leftover Italian, and the commands outside the character have Italian names too: `CHI`, `GIOCA`, `ESCI`. The Codex is up to date in both.

**Behind the scenes**, the game moved to a new version of Twisted, its networking library, and the website no longer loads anything from outside servers. The control room is faster and its Android app reaches 1.0.2. There are 237 automated tests that did not exist before, and two flaws found in Evennia, the game's engine, have been reported to its developers.

The code, without the server's data, is up to date again on [GitHub](https://github.com/Indr1d-C0ld/CthulhuMud), under the GPL.

Play [in the browser](/cthulhumud/), by telnet to `timrouter.dns.army` port 8889, or with Mudlet.

In the pictures: the audit in figures, Master Atal and a door seen by two players in two languages, a fight resumed after the connection dropped, the control room app in demo mode.
