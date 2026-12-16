"""
La regia di CthulhuMUD: l'API di amministrazione dentro il processo
Server di Evennia (vedi regia/PROGETTO.md nella radice del repository,
parte A).

- servizio.py     il servizio Twisted Web su 127.0.0.1 (porta
                  settings.REGIA_PORTA), con il token X-Regia-Token
- dati.py         le letture (stato, sessioni, account, personaggi,
                  mondo, posizioni, statistiche, canali, ban)
- azioni.py       le azioni (POST /azione)
- eventi.py       il registro degli eventi (sqlite a parte)
- regolazioni.py  le costanti di gioco modificabili dal pannello

Tutto e' solo per l'amministratore, quindi solo in italiano. I testi che
arrivano ai GIOCATORI (annunci, messaggi privati, avvisi) sono invece
bilingui, con T() di world.lingua.

Il pacchetto non deve mai rompere il gioco: l'avvio e' protetto (se la
regia non parte, il gioco parte lo stesso) e le chiamate di registro
sparse nei moduli di gioco sono tutte dentro try/except.
"""
