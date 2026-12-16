**CthulhuMUD sotto la lente**

Dopo le due lingue, la [regia](/?post=68) e l'[app](/?post=69), [CthulhuMUD](/cthulhumud/) è passato per l'audit più ampio della sua storia. Dieci revisori, ognuno con un proprio server di prova su Melchior e il mondo ricostruito da zero, hanno messo alla prova tutto: combattimento, magia, economia, le due lingue, il pannello di regia, l'app Android, il sito, il pacchetto Mudlet, i due Codex, il deploy e le dipendenze. Ne è uscito un elenco di quasi duecento voci fra difetti, miglioramenti e aggiornamenti, ciascuna con la prova e la correzione proposta.

**Prima di tutto, la porta d'ingresso.** Le correzioni più urgenti riguardavano chi arriva da fuori, anche senza un account. Sono già in esercizio:

- **la porta telnet si difende da sola**: una negoziazione telnet anomala chiude la connessione invece di far crescere senza fine la memoria del gioco (un difetto di Twisted, la libreria di rete di Evennia, corretto a monte solo in una versione che Evennia non può ancora usare); al massimo otto connessioni dallo stesso indirizzo, e chi resta alla schermata d'ingresso per più di tre minuti senza entrare viene chiuso;
- **un solo comando di gioco non può più fermare il server**: un testo costruito apposta teneva il gioco bloccato per tutti per quasi quattordici secondi;
- **il login dal sito ha un limite ai tentativi**, lo stesso del telnet: dopo cinque password sbagliate l'indirizzo aspetta qualche minuto;
- **i ban funzionano davvero**, per nome e per indirizzo, anche IPv6 e reti intere, su telnet, client web e sito, e chiudono subito le sessioni già aperte. Prima, per tre motivi diversi, non fermavano nessuno.

Il servizio del gioco ha anche un tetto di memoria e più margine per le connessioni, così un guasto resta dentro CthulhuMUD invece di pesare sul resto di Balthasar.

Il resto dell'elenco, dalle regole di gioco alla documentazione, si sistema nei prossimi giorni.

Nelle immagini: le misure prima e dopo sul server di prova, la porta telnet che respinge la nona connessione, un ban che chiude all'istante il client web del giocatore, la descrizione nuova di BAN nei due Codex.
