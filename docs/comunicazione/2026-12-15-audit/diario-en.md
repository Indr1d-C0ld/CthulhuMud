**CthulhuMUD under the magnifying glass**

After the two languages, the [control room](/?post=68) and the [app](/?post=69), [CthulhuMUD](/cthulhumud/) went through the widest audit in its history. Ten reviewers, each with its own test server on Melchior and the world rebuilt from scratch, put everything to the test: combat, magic, the economy, both languages, the control room, the Android app, the website, the Mudlet package, both Codex editions, deployment and dependencies. The result is a list of nearly two hundred findings, between defects, improvements and updates, each with its evidence and a proposed fix.

**First of all, the front door.** The most urgent fixes concerned whoever comes from outside, even without an account. They are already live:

- **the telnet port defends itself**: an abnormal telnet negotiation closes the connection instead of making the game's memory grow without end (a flaw in Twisted, Evennia's networking library, fixed upstream only in a version Evennia cannot use yet); at most eight connections from the same address, and whoever sits at the login screen for more than three minutes without logging in is disconnected;
- **a single game command can no longer stop the server**: a specially crafted text kept the game frozen for everyone for almost fourteen seconds;
- **website logins have an attempt limit**, the same as telnet: after five wrong passwords the address waits a few minutes;
- **bans really work**, by name and by address, IPv6 and whole networks included, on telnet, web client and website, and they close already open sessions at once. Before, for three different reasons, they stopped no one.

The game service also has a memory cap and more room for connections, so a fault stays inside CthulhuMUD instead of weighing on the rest of Balthasar.

The rest of the list, from game rules to documentation, gets sorted out in the coming days.

In the pictures: before-and-after measurements on the test server, the telnet port turning away the ninth connection, a ban closing a player's web client on the spot, the new description of BAN in both Codex editions.
