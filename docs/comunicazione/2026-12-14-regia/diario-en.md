**The CthulhuMUD control room**

[CthulhuMUD](/cthulhumud/) now has its own control room, like Balthasar's other game servers: a panel reserved for administration, from which you can watch and run the world while people play.

**The map.** The game's 240 rooms are drawn area by area like an archive chart from Miskatonic: Arkham with its streets and buildings, Cairo, the wreck of the U-29, the non-human realms, the Dreamlands with Ulthar and the Zoog Village. An overview shows how the areas connect. On top of it the players move live, each with their language and health; monsters and non-player characters can be shown on demand. Click a room to read its description and exits, in both languages, and teleport a player there.

**The rest of the panel:**

- starting, reloading and stopping the game, with a warning to players in Italian and English;
- accounts and characters with the full sheet, and the admin actions: messages, restoring, freezing, bans, permissions, passwords, language;
- channels and moderation, announcements to everyone;
- forty game settings (experience, monsters, PK, magic, sanity, economy) that take effect at once, without a restart;
- statistics and leaderboards, the event log (logins, deaths, levels, kills, PK), telemetry up to thirty days;
- live logs, staff commands and the heartbeat of the scripts that keep the world alive.

The panel talks to the game through an internal service that only answers from Balthasar itself. Building it brought to light a bug in Evennia: after every game restart, the script that restores hit points, mana and movement showed as stopped and had to be set going again. It is fixed now.

In the pictures, with two test players: the live map of Arkham, the overview, the statistics and the settings.
