# Post per X: l'audit di CthulhuMUD

Testo pronto da incollare (tutto quello che sta fra le due righe `---`), con le quattro immagini nell'ordine indicato più sotto.

---

🔍 CthulhuMUD sotto la lente!

Il MUD lovecraftiano di Balthasar è passato per l'audit più ampio della sua storia: dieci revisori, dieci server di prova, il mondo ricostruito da zero. Gioco, magia, economia, due lingue, pannello di regia, app Android, sito, Mudlet, Codex: quasi duecento voci, ognuna con la sua prova.

Già in esercizio le correzioni più urgenti, quelle della porta d'ingresso:

🛡️ La porta telnet si difende da sola: negoziazioni anomale chiuse, al massimo 8 connessioni per indirizzo, e chi non entra in 3 minuti viene chiuso
⏱️ Un solo comando costruito apposta fermava il gioco per tutti per 14 secondi: ora non più
🔐 Il login dal sito ha un limite ai tentativi, come il telnet
🚫 I ban funzionano davvero: per nome e per indirizzo, IPv6 e reti comprese, su telnet, client web e sito

▶️ Si gioca qui: https://timrouter.dns.army/cthulhumud/

— 🇬🇧 —

🔍 CthulhuMUD under the magnifying glass!

Balthasar's Lovecraftian MUD went through the widest audit in its history: ten reviewers, ten test servers, the world rebuilt from scratch. Game, magic, economy, two languages, control room, Android app, website, Mudlet, Codex: nearly two hundred findings, each with its evidence.

The most urgent fixes, the ones at the front door, are already live:

🛡️ The telnet port defends itself: abnormal negotiations closed, at most 8 connections per address, and whoever does not log in within 3 minutes is disconnected
⏱️ A single crafted command froze the game for everyone for 14 seconds: not anymore
🔐 Website logins have an attempt limit, just like telnet
🚫 Bans really work: by name and by address, IPv6 and networks included, on telnet, web client and website

▶️ Play here: https://timrouter.dns.army/cthulhumud/

#CthulhuMUD #MUD #Lovecraft #CthulhuMythos #Evennia #Python #Twisted #Security #CodeAudit #SelfHosted #TextBasedGame #RPG #GiocoDiRuolo #IndieGame #Horror

---

## Immagini, nell'ordine

| # | File | Testo alternativo |
|---|---|---|
| 1 | `immagini/1-prima-dopo.jpg` | Quattro riquadri con le misure prima e dopo le correzioni, sul server di prova: memoria del Portal dopo 50 MB di negoziazione telnet da +401 MB a +0 MB; gioco fermo per un solo comando da 13,5 secondi a 0; connessioni telnet da un indirizzo da nessun limite a 8; password sbagliate dal sito da nessun limite a 5. · Four panels with before-and-after measurements on the test server: Portal memory after 50 MB of telnet negotiation from +401 MB to +0 MB; game frozen by a single command from 13.5 seconds to 0; telnet connections from one address from no limit to 8; wrong website passwords from no limit to 5. |
| 2 | `immagini/2-porta-telnet.jpg` | Due sessioni telnet verso la porta 8889 del gioco in esercizio: la nona connessione dallo stesso indirizzo viene respinta con un messaggio in italiano e in inglese, e una connessione rimasta alla schermata d'ingresso viene chiusa dopo tre minuti. · Two telnet sessions to the live game's port 8889: the ninth connection from the same address is turned away with a message in Italian and English, and a connection left at the login screen is closed after three minutes. |
| 3 | `immagini/3-ban.jpg` | A sinistra l'amministratore banna l'account caio dal telnet e vede l'elenco dei ban, con un indirizzo IPv6 e una rete; a destra, nello stesso istante, il client web di caio riceve «Sei stato bandito da CthulhuMUD.» e la connessione si chiude. · On the left the admin bans the account caio over telnet and sees the ban list, with an IPv6 address and a network; on the right, at the same moment, caio's web client receives "You have been banned from CthulhuMUD." and the connection closes. |
| 4 | `immagini/4-codex.jpg` | La riga del comando BAN nella tabella dei comandi di staff dei due Codex, a pagina 126 in italiano e 123 in inglese, con i nuovi tipi di indirizzo. · The BAN command row in the staff commands table of both Codex editions, page 126 in Italian and 123 in English, with the new address types. |
