"""
Server startstop hooks

This module contains functions called by Evennia at various
points during its startup, reload and shutdown sequence. It
allows for customizing the server operation as desired.

This module must contain at least these global functions:

at_server_init()
at_server_start()
at_server_stop()
at_server_reload_start()
at_server_reload_stop()
at_server_cold_start()
at_server_cold_stop()

"""


def at_server_init():
    """
    This is called first as the server is starting up, regardless of how.

    Le due lingue: aggancia a Evennia l'aiuto inglese dei comandi
    (world/lingua.installa).
    """
    from world.lingua import installa

    installa()


def at_server_start():
    """
    This is called every time the server starts up, regardless of
    how it was shut down.

    Storia di questa funzione (importante per non reintrodurre il bug).

    In Fase K, nona tornata, costruendo AFFECTS si era notato per caso che
    si accumulavano decine di Script di scadenza a colpo singolo
    (StatoScadenzaScript, SottorazzaBuffExpireScript, EffettoPeriodicoScript)
    con is_active=False e time_until_next_repeat()=None: mai piu' schedulati,
    quindi incapaci sia di ripristinare il valore precedente sia di rimuovere
    lo stato che rappresentavano. All'epoca la causa non fu indagata
    (dichiarata fuori scope) e si ripiego' su un workaround: RIATTIVARLI
    tutti a ogni avvio.

    L'audit globale pre-beta ha trovato la causa vera, che era in
    world/effetti.py: assegnare `script.interval` come semplice attributo
    non arma il timer del reattore, quindi quegli script nascevano gia'
    morti (la stessa classe di bug gia' corretta per RigenerazioneScript e
    per i buff delle sottorazze). Corretta la causa, il workaround non solo
    e' diventato inutile: era diventato DANNOSO, perche' riattivava
    indiscriminatamente anche gli script fermati di proposito - una cecita'
    gia' curata, i buff azzerati alla morte del personaggio - facendoli
    scattare di nuovo su uno stato ormai superato. E' all'origine degli
    errori sporadici "FOREIGN KEY constraint failed" visti nei log.

    Al suo posto qui si fa ora l'opposto: una PULIZIA, ma deliberatamente
    CONSERVATIVA. Vengono eliminati solo gli script effimeri rimasti
    ORFANI, cioe' agganciati a un oggetto nel frattempo cancellato: una
    condizione non ambigua, perche' un tale script non potra' mai piu'
    fare nulla di utile e, se scatta, produce gli errori
    "FOREIGN KEY constraint failed" gia' visti nei log.

    NON si filtra invece su `is_active`, benche' sarebbe stato comodo per
    ripulire anche le righe lasciate indietro da `.stop()`: l'audit ha
    verificato dal vivo che `is_active` e' un flag inaffidabile, che puo'
    restare False su uno script il cui timer e' in realta' regolarmente
    armato e funzionante (succede dopo un ri-armo con force_restart).
    Cancellare in base a quel flag rischierebbe di distruggere script
    perfettamente sani - una cura peggiore del male. L'accumulo di righe
    e' quindi affrontato alla fonte, usando `.delete()` invece di
    `.stop()` nei punti in cui siamo noi a scartare uno script (vedi
    world/effetti.py, world/sottorazze.py, typeclasses/living.py)."""
    from evennia.scripts.models import ScriptDB
    from evennia.utils import logger
    from twisted.internet import reactor

    tipi_effimeri = (
        "typeclasses.scripts.StatoScadenzaScript",
        "typeclasses.scripts.SottorazzaBuffExpireScript",
        "typeclasses.scripts.EffettoPeriodicoScript",
        "typeclasses.scripts.CombatRoundScript",
        "typeclasses.scripts.BlessExpireScript",
    )
    rimossi = 0
    for script in ScriptDB.objects.filter(db_typeclass_path__in=tipi_effimeri):
        obj = script.obj
        if obj is None or not obj.pk:
            script.delete()
            rimossi += 1
    if rimossi:
        logger.log_info(
            f"at_server_start: rimossi {rimossi} script effimeri rimasti "
            "orfani del proprio oggetto."
        )

    # Stati "in corso" rimasti appesi (analisi del 13 dicembre 2026).
    # Il lancio di un incantesimo e la seduta di PSYCHOLOGY si chiudono
    # con un delay() che vive solo in memoria: se il server si riavvia
    # nel mezzo, la callback si perde e il flag resta per sempre. Il
    # personaggio risultava "gia' impegnato in un lancio" o "gia' in una
    # seduta" senza alcun modo di uscirne (PSYCHOLOGY bloccata a vita).
    # Qui non si riprende l'azione - dopo un riavvio non avrebbe senso -
    # ma la si annulla, come se fosse stata interrotta.
    from evennia.objects.models import ObjectDB
    annullati = 0
    for chiave in ("incantesimo_in_corso", "sessione_psicologia_in_corso"):
        for obj in ObjectDB.objects.get_by_attribute(key=chiave):
            # Audit del 15 dicembre 2026 (MAG-20): un lancio finito lasciava
            # l'attributo a None, e qui veniva contato come azione «rimasta
            # in corso». Si tolgono tutti, ma si contano solo quelli veri.
            if obj.attributes.get(chiave):
                annullati += 1
            obj.attributes.remove(chiave)
    if annullati:
        logger.log_info(
            f"at_server_start: annullate {annullati} azioni rimaste in corso "
            "dal riavvio precedente (lanci di incantesimi, sedute di psicologia)."
        )

    # Audit del 15 dicembre 2026 (LIN-4): l'alias "ooc" del canale gossip
    # era diventato un nick di ogni iscritto e rubava il comando OOC. Tolto
    # da world/canali.py, va ripulito anche nei database gia' esistenti:
    # e' idempotente e costa una query, quindi si fa a ogni avvio.
    try:
        from world.canali import togli_alias_dismessi

        tolti = togli_alias_dismessi()
        if tolti:
            logger.log_info(f"at_server_start: tolti {tolti} alias di canale dismessi (ooc).")  # non tradurre
    except Exception:
        logger.log_trace("at_server_start: pulizia degli alias di canale non riuscita")  # non tradurre

    # Audit del 15 dicembre 2026 (ACC-8): il Limbo dei database gia'
    # esistenti ha ancora la descrizione di Evennia per gli amministratori.
    # Idempotente: tocca solo quella (o una vuota).
    try:
        from server.conf.at_initial_setup import descrivi_limbo

        if descrivi_limbo():
            logger.log_info("at_server_start: descrizione di gioco data al Limbo.")  # non tradurre
    except Exception:
        logger.log_trace("at_server_start: descrizione del Limbo non riuscita")  # non tradurre

    # Controllo del "battito cardiaco" (audit globale pre-beta).
    # Motivo: l'audit ha trovato RigenerazioneScript fermo in produzione
    # con is_active=True ma nessun timer armato - la rigenerazione di
    # HP/mana/movimento era del tutto assente, e un semplice reload non
    # bastava a farlo ripartire (Evennia non riavvia uno script che il
    # database dichiara gia' attivo). Un difetto del genere e' silenzioso
    # e pericoloso su un server destinato a restare acceso per mesi:
    # qui si verifica esplicitamente che ogni script globale abbia un
    # timer davvero armato e, se non ce l'ha, lo si fa ripartire.
    # Il controllo e' rinviato di qualche secondo perche' al momento di
    # at_server_start Evennia non ha ancora finito di riavviare gli
    # script persistenti, e li vedremmo tutti (falsamente) fermi.
    #
    # Audit del 15 dicembre 2026 (CMB-9): qui c'era delay(10, ...). Ma
    # at_server_start gira PRIMA che Evennia ricarichi i compiti
    # persistenti (TASK_HANDLER.load, in at_post_portal_sync), e load()
    # riscrive i compiti con lo stesso numero: il delay(10) prendeva il
    # numero 1, il compito persistente salvato col numero 1 (la fine di un
    # incantesimo, di un tempo di grazia) gli si sovrapponeva e scattava
    # dopo 10 secondi invece che alla sua ora, e il battito non partiva
    # piu'. Provato dal vivo con il tempo di grazia: uscita anticipata di
    # 30 secondi dopo un reload. Si usa il reattore, fuori dal TaskHandler.
    # Segnalato a monte il 22 dicembre 2026: evennia/evennia#4035.
    reactor.callLater(10, _verifica_battito_script_globali)

    # Audit del 15 dicembre 2026 (CMB-9): rete di sicurezza del tempo di
    # grazia (world/grazia.py). La scadenza e' un compito persistente che
    # il TaskHandler esegue da solo alla ripartenza; se fosse andato perso,
    # qui esce chi e' rimasto in grazia oltre la scadenza. Rinviato come
    # il battito, dopo i compiti persistenti scaduti.
    reactor.callLater(15, _ripulisci_grazie)


def _ripulisci_grazie():
    from evennia.utils import logger

    try:
        from world.grazia import ripulisci_all_avvio

        usciti = ripulisci_all_avvio()
        if usciti:
            logger.log_info(f"at_server_start: {usciti} personaggi usciti dal mondo a tempo di grazia scaduto.")  # non tradurre
    except Exception:
        logger.log_trace("at_server_start: pulizia del tempo di grazia non riuscita")  # non tradurre


def _verifica_battito_script_globali():
    """Riavvia gli script globali il cui timer non risulta armato.

    Volutamente NON usa `is_active` come criterio (flag inaffidabile, vedi
    la nota in at_server_start): l'unica prova attendibile che uno script
    stia davvero girando e' che `time_until_next_repeat()` non sia None."""
    from evennia.scripts.models import ScriptDB
    from evennia.utils import logger

    globali = (
        "typeclasses.scripts.RigenerazioneScript",
        "typeclasses.scripts.SopravvivenzaScript",
        "typeclasses.scripts.RepopScript",
        "typeclasses.scripts.MostriMovimentoScript",
        "typeclasses.scripts.CristalliFocusScript",
        "typeclasses.scripts.InteresseBancarioScript",
        "typeclasses.scripts.MeteoScript",
        "typeclasses.scripts.GiornaleScript",
        "typeclasses.scripts.AllucinazioniScript",
        "typeclasses.scripts.InvasioneScript",
    )
    for script in ScriptDB.objects.filter(db_typeclass_path__in=globali):
        if script.time_until_next_repeat() is None:
            nome = script.db_typeclass_path.split(".")[-1]
            # interval=None conserva quello gia' impostato sullo script,
            # cosi' non si azzera per errore il conto alla rovescia lungo
            # di InteresseBancarioScript a ogni riavvio.
            script.start(force_restart=True)
            logger.log_warn(
                f"battito: {nome} era fermo (nessun timer armato) ed e' stato riavviato."
            )

    # Script di combattimento "zombie": timer non armato E nessun bersaglio.
    # Sono inservibili per definizione (non scatteranno mai, e non hanno
    # nulla da fare nemmeno se scattassero) e, non potendo scattare, non
    # riescono nemmeno ad auto-ripulirsi passando da ferma_combattimento().
    # La doppia condizione rende il criterio non ambiguo, al contrario del
    # solo `is_active` che l'audit ha dimostrato inaffidabile.
    zombie = 0
    for script in ScriptDB.objects.filter(
        db_typeclass_path="typeclasses.scripts.CombatRoundScript"
    ):
        obj = script.obj
        senza_timer = script.time_until_next_repeat() is None
        senza_bersaglio = obj is None or not obj.pk or not obj.db.combat_target
        if senza_timer and senza_bersaglio:
            script.delete()
            zombie += 1
    if zombie:
        logger.log_info(
            f"battito: rimossi {zombie} script di combattimento inservibili "
            "(nessun timer armato e nessun bersaglio)."
        )


def at_server_stop():
    """
    This is called just before the server is shut down, regardless
    of it is for a reload, reset or shutdown.
    """
    pass


def at_server_reload_start():
    """
    This is called only when server starts back up after a reload.
    """
    pass


def at_server_reload_stop():
    """
    This is called only time the server stops before a reload.
    """
    pass


def at_server_cold_start():
    """
    This is called only when the server starts "cold", i.e. after a
    shutdown or a reset.
    """
    pass


def at_server_cold_stop():
    """
    This is called only when the server goes down due to a shutdown or
    reset.
    """
    pass
