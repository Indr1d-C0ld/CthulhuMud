"""
I comandi di Evennia rimasti nei cmdset, con l'aiuto in italiano.

Audit del 15 dicembre 2026 (DOC-18, LIN-5): questi comandi di sistema e da
costruttore di Evennia restano quelli originali (non c'e' niente da
cambiare nel loro funzionamento), ma il loro aiuto era solo in inglese,
in gioco e sul sito, anche per chi gioca in italiano. Qui ogni comando e'
una sottoclasse minima dell'originale: stessa chiave, stessi alias, stessi
lock, stesso codice; cambia solo l'aiuto, che diventa la docstring
italiana, mentre l'originale inglese di Evennia diventa `help_en` (vedi
world/lingua.py e TRADUZIONE.md).

Sono quasi tutti comandi riservati allo staff; `@time` e' aperto a tutti.
"""

from evennia.commands.default import batchprocess, building, comms, system

from world.lingua import T


class CmdReload(system.CmdReload):
    """
    riavvia il server

    Uso:
      reload [motivo]

    Riavvia il Server. Il Portal non e' toccato, quindi nessuno viene
    scollegato. Gli script non persistenti sopravvivono a un reload (per
    cancellarli usa reset) e vengono chiamati gli hook at_reload().
    """

    help_en = system.CmdReload.__doc__


class CmdReset(system.CmdReset):
    """
    azzera e riavvia il server

    Uso:
      reset

    Note:
      Per i normali aggiornamenti conviene usare reload invece di questo
      comando. Per fermare tutto del tutto usa shutdown.

    Simula un riavvio "a freddo" del Server di Evennia. La differenza con
    shutdown e' che il Server ripartira' da solo e che il Portal non e'
    toccato, quindi nessun giocatore viene scollegato. A differenza di
    reload, pero', vengono chiamati tutti gli hook di spegnimento, e
    script non salvati nel database, attributi ndb, cmdset e simili
    vengono cancellati.
    """

    help_en = system.CmdReset.__doc__


class CmdShutdown(system.CmdShutdown):
    """
    ferma del tutto il server

    Uso:
      shutdown [annuncio]

    Spegne in modo ordinato sia il Server sia il Portal.
    """

    help_en = system.CmdShutdown.__doc__


class CmdPy(system.CmdPy):
    """
    esegui un frammento di codice Python

    Uso:
      py [codice]
      py/edit
      py/time <codice>
      py/clientraw <codice>
      py/noecho

    Switch:
      time - mostra un tempo di esecuzione approssimativo di <codice>
      edit - apre un editor per provare codice su piu' righe
      clientraw - disattiva ogni adattamento al client. L'uscita puo'
        cambiare secondo il protocollo (per esempio le parentesi angolari
        diventano HTML nel client web ma non nei client telnet)
      noecho - nella console Python, non ripete quello che scrivi (se lo
        fa gia' il tuo client)

    Senza argomento apre una console Python dentro il gioco: una console
    completa, che accetta codice su piu' righe per prove e debug. Scrivi
    `exit()` per tornare al gioco. Un reload di Evennia chiude la console.

    Una riga di istruzioni scritta dopo 'py' si esegue subito. Separa piu'
    comandi con ';' oppure apri l'editor con lo switch /edit (le righe
    scritte nell'editor si eseguono tutte alla chiusura, o con il comando
    di esecuzione dell'editor).

    Per comodita' sono disponibili alcune variabili (altre le puoi
    importare durante l'esecuzione):
      self, me                   : chi esegue il comando
      here                       : la sua posizione (caller.location)
      evennia                    : l'API di Evennia
      inherits_from(obj, parent) : controlla l'ereditarieta' di un oggetto

    Puoi esplorare l'API di Evennia dal gioco leggendo la proprieta'
    `__doc__` delle sue parti:
        py evennia.__doc__
        py evennia.managers.__doc__

    |rAttenzione: nelle mani sbagliate questo comando e' un grave rischio
    per la sicurezza. Deve restare solo agli amministratori fidati.|n
    """

    help_en = system.CmdPy.__doc__


class CmdAccounts(system.CmdAccounts):
    """
    gestisci gli account registrati

    Uso:
      accounts [n]
      accounts/delete <nome o #id> [: motivo]

    Switch:
      delete    - elimina un account dal server

    Senza switch mostra le statistiche degli account registrati e gli
    ultimi <n> account creati (10 se non indichi un numero).
    """

    help_en = system.CmdAccounts.__doc__


class CmdService(system.CmdService):
    """
    gestisci i servizi del sistema

    Uso:
      service[/switch] <servizio>

    Switch:
      list   - mostra tutti i servizi disponibili (predefinito)
      start  - attiva o riattiva un servizio
      stop   - ferma o disattiva un servizio (di solito si puo' riavviare)
      delete - prova a rimuovere un servizio per sempre

    Elenca, avvia e ferma i servizi del server. Senza switch mostra
    l'elenco. Per agire su un servizio devi scriverne il nome completo
    (verde o rosso) come compare nell'elenco.
    """

    help_en = system.CmdService.__doc__


class CmdTime(system.CmdTime):
    """
    mostra le statistiche di tempo del server

    Uso:
      @time

    Mostra da quanto tempo il server e' acceso, l'ora attuale e il tempo
    di gioco. L'ora del mondo di gioco, con il giorno e la stagione, si
    vede con TIME (ORA).
    """

    help_en = """
    show server time statistics

    Usage:
      @time

    Shows how long the server has been running, the current time and the
    game time. The time of the game world, with the day and the season,
    is shown by TIME.
    """

    def func(self):
        """Come l'originale, con le etichette nelle due lingue (e' l'unico
        di questi comandi aperto ai giocatori)."""
        import datetime

        from django.conf import settings
        from evennia.utils import gametime, utils

        tabella1 = self.styled_table(str(T("|wTempo del server", "|wServer time")), "", align="l", width=78)
        tabella1.add_row(str(T("Acceso da", "Current uptime")), utils.time_format(gametime.uptime(), 3))
        tabella1.add_row(str(T("Portal acceso da", "Portal uptime")), utils.time_format(gametime.portal_uptime(), 3))
        tabella1.add_row(str(T("Tempo di funzionamento totale", "Total runtime")), utils.time_format(gametime.runtime(), 2))
        tabella1.add_row(str(T("Primo avvio", "First start")), datetime.datetime.fromtimestamp(gametime.server_epoch()))
        tabella1.add_row(str(T("Ora attuale", "Current time")), datetime.datetime.now())
        tabella1.reformat_column(0, width=30)
        tabella2 = self.styled_table(
            str(T("|wTempo di gioco", "|wIn-Game time")),
            str(T("|wTempo reale x {fattore}", "|wReal time x {fattore}").format(fattore="%g" % gametime.TIMEFACTOR)),
            align="l",
            width=78,
            border_top=0,
        )
        if settings.TIME_GAME_EPOCH:
            epoca = T("Inizio (dalle impostazioni)", "Epoch (from settings)")
        else:
            epoca = T("Inizio (avvio del server)", "Epoch (server start)")
        tabella2.add_row(str(epoca), datetime.datetime.fromtimestamp(gametime.game_epoch()))
        tabella2.add_row(str(T("Tempo trascorso:", "Total time passed:")), utils.time_format(gametime.gametime(), 2))
        tabella2.add_row(
            str(T("Ora attuale", "Current time")),
            datetime.datetime.fromtimestamp(gametime.gametime(absolute=True)),
        )
        tabella2.reformat_column(0, width=30)
        self.msg(str(tabella1) + "\n" + str(tabella2))


class CmdServerLoad(system.CmdServerLoad):
    """
    mostra il carico del server e l'uso della memoria

    Uso:
       server[/mem]

    Switch:
        mem - mostra solo l'uso attuale della memoria
        flushmem - svuota la cache degli oggetti (idmapper)

    Mostra il carico del server e la memoria usata, e permette di svuotare
    la cache degli oggetti del database gia' letti.

    Le voci principali della tabella:

    |wCarico del server|n (server load) e' una media dell'uso del
    processore: di solito fra 0 (fermo) e 1 (100%), ma puo' superare 1 per
    qualche momento se il computer ha piu' core.

    La |wmemoria residente/virtuale|n e' la memoria totale usata dal
    processo del server.

    Evennia tiene in |wcache|n tutti gli oggetti del database che legge
    (idmapper): cosi' ogni oggetto resta la stessa istanza in memoria, e
    si possono tenere dati non persistenti. La tabella mostra quanti
    oggetti ci sono in cache, divisi per tipo.

    Lo switch |wflushmem|n svuota la cache degli oggetti. Per come Python
    gestisce la memoria, dopo averla svuotata la memoria residente o
    virtuale puo' non scendere: quella liberata viene riusata dal
    programma.
    """

    help_en = system.CmdServerLoad.__doc__


class CmdTickers(system.CmdTickers):
    """
    mostra i ticker attivi

    Uso:
      tickers

    Nota: i ticker si creano, fermano e modificano dal codice Python con
    il TickerHandler. Questo comando serve solo a vederne lo stato.
    """

    help_en = system.CmdTickers.__doc__


class CmdTasks(system.CmdTasks):
    """
    mostra o interrompe le operazioni in attesa (delay)

    Uso:
        tasks[/switch] [id dell'operazione o nome della funzione]

    Switch:
        pause   - mette in pausa la funzione di un'operazione
        unpause - esegue le funzioni accumulate durante la pausa
        do_task - esegue l'operazione (chiama la sua funzione)
        call    - chiama la funzione dell'operazione
        remove  - toglie un'operazione senza eseguirla
        cancel  - impedisce che un'operazione parta da sola

    Note:
        Un'operazione in attesa e' una chiamata a funzione rimandata, creata
        dal codice con `evennia.utils.delay`. Vedi
        |luhttps://www.evennia.com/docs/latest/Command-Duration.html|ltla documentazione|le.

        Le operazioni annullate e mai eseguite si ripuliscono da sole
        dopo un minuto.

    Esempi:
        - `tasks/cancel move_callback` - annulla tutte le operazioni con
          quella funzione
        - `tasks/cancel 2` - annulla l'operazione numero 2
    """

    help_en = system.CmdTasks.__doc__


class CmdListCmdSets(building.CmdListCmdSets):
    """
    elenca i cmdset di un oggetto

    Uso:
      cmdsets <oggetto>

    Mostra tutti i cmdset (gruppi di comandi) assegnati a un oggetto o a
    un giocatore. Senza argomento, i tuoi.
    """

    help_en = building.CmdListCmdSets.__doc__


class CmdBatchCommands(batchprocess.CmdBatchCommands):
    """
    costruisci da un file di comandi

    Uso:
     batchcommands[/interactive] <percorso.python.del.file>

    Switch:
       interactive - permette di controllare l'esecuzione del file: passo
                     per passo, saltando comandi, ricaricando e cosi' via.

    Esegue in sequenza i comandi di un file di testo di comandi (*.ev).
    """

    help_en = batchprocess.CmdBatchCommands.__doc__


class CmdBatchCode(batchprocess.CmdBatchCode):
    """
    costruisci da un file di codice

    Uso:
     batchcode[/interactive] <percorso python del file>

    Switch:
       interactive - permette di controllare l'esecuzione del file: passo
                     per passo, saltando blocchi, ricaricando e cosi' via.
       debug - cancella da solo gli oggetti marcati come cancellabili nel
               file (vedi i file d'esempio per la sintassi): utile per non
               lasciare copie degli oggetti quando si prova lo script.

    Esegue in sequenza i blocchi di codice di un file Python (*.py).
    """

    help_en = batchprocess.CmdBatchCode.__doc__


class CmdIRC2Chan(comms.CmdIRC2Chan):
    """
    collega un canale del gioco a un canale IRC esterno

    Uso:
      irc2chan[/switch] <canale> = <rete irc> <porta> <#canaleirc> <nomebot>[:typeclass]
      irc2chan/delete nomebot|#dbid

    Switch:
      /delete     - elimina il bot e il collegamento IRC del canale. Vuole
                    il nome del bot o il suo #dbid.
      /remove     - come /delete
      /disconnect - come /delete
      /list       - mostra tutti i collegamenti IRC <-> gioco
      /ssl        - usa una connessione cifrata (SSL)

    Esempio:
      irc2chan mioirc = irc.dalnet.net 6667 #miocanale evennia-bot

    Crea un bot che si collega alla rete e al canale IRC indicati (con un
    typeclass diverso, se lo scrivi). Il bot riporta sul canale IRC tutto
    quello che si dice sul canale del gioco, e viceversa. Si ricollega da
    solo all'avvio del server, quindi il comando serve una volta sola.
    /disconnect elimina il bot per sempre; per sospenderlo usa |wservice|n.
    Funziona solo se IRC e' attivo nelle impostazioni (IRC_ENABLED).
    """

    help_en = comms.CmdIRC2Chan.__doc__


class CmdIRCStatus(comms.CmdIRCStatus):
    """
    controlla e riavvia un bot IRC

    Uso:
        ircstatus [#dbref ping | nicklist | reconnect]

    Senza argomenti mostra tutti i bot (come irc2chan/list). 'ping'
    controlla se la rete IRC risponde ancora; 'nicklist' (o 'who', 'users')
    mostra chi c'e' sul canale IRC; 'reconnect' scollega e ricollega il
    bot, come ultima risorsa se ha perso la connessione senza accorgersene.
    I messaggi mandati durante la riconnessione vanno persi.
    """

    help_en = comms.CmdIRCStatus.__doc__


class CmdRSS2Chan(comms.CmdRSS2Chan):
    """
    collega un canale del gioco a un feed RSS esterno

    Uso:
      rss2chan[/switch] <canale> = <url del feed>

    Switch:
      /disconnect - ferma il feed e toglie il collegamento al canale
      /remove     - come /disconnect
      /list       - mostra tutti i collegamenti RSS -> gioco

    Esempio:
      rss2chan notizie = https://esempio.it/feed.rss

    Crea un lettore RSS: ogni novita' del feed arriva sul canale come
    titolo e collegamento. La frequenza si regola con RSS_UPDATE_INTERVAL
    nelle impostazioni (predefinito: ogni 10 minuti). Per scollegare un
    feed indica di nuovo sia il canale sia l'indirizzo. Funziona solo se
    l'RSS e' attivo nelle impostazioni (RSS_ENABLED).
    """

    help_en = comms.CmdRSS2Chan.__doc__


class CmdGrapevine2Chan(comms.CmdGrapevine2Chan):
    """
    collega un canale del gioco a un canale Grapevine esterno

    Uso:
      grapevine2chan[/switch] <canale> = <canale grapevine>
      grapevine2chan/disconnect <#id del collegamento>

    Switch:
        /list     - (o nessuno switch) mostra i collegamenti esistenti e i
                    canali Grapevine disponibili
        /remove   - come /disconnect
        /delete   - come /disconnect

    Esempio:
        grapevine2chan miogv = gossip

    Collega un canale del gioco a un canale della rete Grapevine. Il gioco
    deve essere registrato su Grapevine (https://grapevine.haus) e le
    credenziali GRAPEVINE_* devono stare nelle impostazioni.
    """

    help_en = comms.CmdGrapevine2Chan.__doc__


class CmdDiscord2Chan(comms.CmdDiscord2Chan):
    """
    collega un canale del gioco a un canale Discord esterno

    Uso:
      discord2chan[/switch]
      discord2chan[/switch] <canale> [= <id del canale discord>]

    Switch:
        /list    - (o nessuno switch) mostra i collegamenti gioco <-> Discord
        /remove  - toglie un collegamento, dato il suo numero
        /delete  - come /remove
        /guild   - mostra o nasconde il nome del server Discord
        /channel - mostra o nasconde i nomi dei canali
        /start   - fa ripartire il bot, se ha perso la connessione

    Esempio:
        discord2chan miodiscord = 555555555555555

    Collega un canale del gioco a un canale Discord. Serve
    un'applicazione bot di Discord valida
    ( https://discord.com/developers/applications ) e il suo
    DISCORD_BOT_TOKEN nelle impostazioni (nelle secret_settings!).
    """

    help_en = comms.CmdDiscord2Chan.__doc__
