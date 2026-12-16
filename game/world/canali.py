"""
Canali OOC (Fase K, settima tornata): confermati dalla fonte
(helps/ooc.txt) - "l'ultima grande lacuna esplicitamente rimandata"
(vedi commands/cthulhu_channels.py, Fase C, quarta tornata: la
localizzazione del comando @channel di Evennia era gia' pronta, ma
nessun canale reale esisteva).

Canali confermati verbatim dalla fonte, con soglie/permessi:
- GOSSIP: il canale primario, aperto a tutti (alias "."; nella fonte
  anche OOC, che qui e' il comando per uscire dal personaggio: vedi
  ALIAS_DISMESSI).
- INVESTIGATORTALK: solo dal 51o livello (alias "-").
- HERO: solo dal 101o livello (alias "+").
- REMTALK: riservato a chi ha completato un remort (alias "&") - il
  sistema di remort e' stato costruito in Fase K, nona tornata (comando
  staff REMORT, vedi world/remort.py): il canale e' ora davvero
  raggiungibile da chi ha remortato almeno una volta.
- IMMTALK: riservato agli Immortali (qui: permesso Builder+).
- QUESTION/ANSWER: stesso canale, due nomi diversi per lo stesso scopo.
- MUSIC: canale per chi vuole cantare (si lega bene alla skill Musica
  gia' esistente).
- CHAT (pre-login, "used for answering questions of curious people who
  are checking out the game"): risolto in Fase K, nona tornata - non e'
  un vero Canale Evennia (impossibile prima del login) ma un broadcast
  diretto a livello di Session (vedi world/chat_pre_login.py,
  commands/cthulhu_unloggedin.py:CmdUnconnectedChat per la schermata di
  login, commands/cthulhu_canali.py:CmdChat per chi e' gia' in gioco).

TELL/REPLY/IGNORE non sono canali Evennia ma messaggistica diretta
(vedi commands/cthulhu_channels_extra.py).
"""

from world.lingua import T, imposta_bilingue

CANALI = [
    # Audit del 15 dicembre 2026 (LIN-4): niente piu' alias "ooc". Evennia
    # trasforma gli alias di un canale in nick di chi e' iscritto, e il nick
    # vince sul comando: OOC non faceva piu' uscire dal personaggio, apriva
    # il canale. verifica_collisioni() (world/comandi_italiano.py) ora
    # controlla anche i canali.
    ("gossip", ["."], T("Il canale primario per chiacchierare con tutti i giocatori.",
                                "The main channel for chatting with all the players."),
     "send:all();listen:all()"),
    ("investigatortalk", ["-"], T("Canale riservato ai personaggi di almeno 51o livello.",
                                  "Channel for characters of level 51 and up."),
     "send:livello_minimo(51);listen:livello_minimo(51)"),
    ("hero", ["+"], T("Canale riservato ai personaggi di almeno 101o livello.",
                      "Channel for characters of level 101 and up."),
     "send:livello_minimo(101);listen:livello_minimo(101)"),
    ("remtalk", ["&"], T("Canale riservato a chi ha completato un remort.",
                         "Channel for those who have completed a remort."),
     "send:e_remortato();listen:e_remortato()"),
    ("immtalk", [], T("Canale riservato agli Immortali.", "Channel for the Immortals."),
     "send:perm(Builder);listen:perm(Builder)"),
    ("question", ["answer"], T("Canale per fare domande sul gioco (e rispondere).",
                               "Channel for asking (and answering) questions about the game."),
     "send:all();listen:all()"),
    ("music", [], T("Canale per chi non resiste all'impulso di cantare.",
                    "Channel for those who cannot resist the urge to sing."),
     "send:all();listen:all()"),
]


# Audit del 15 dicembre 2026 (DOC-20): i due canali che Evennia crea da
# solo al primo avvio (settings DEFAULT_CHANNELS e CHANNEL_MUDINFO) hanno
# la descrizione inglese di Evennia, che il sito mostrava anche nella
# pagina italiana. allinea_inglese() da' loro le due lingue, se la
# descrizione e' ancora quella di Evennia.
CANALI_DI_EVENNIA = [
    ("public", "Public discussion", T("Discussione pubblica", "Public discussion")),  # non tradurre: il testo di Evennia
    ("mudinfo", "Connection log", T("Registro degli accessi", "Connection log")),  # non tradurre: il testo di Evennia
]


def crea_canali():
    """Idempotente: crea tutti i canali se non esistono gia'."""
    from evennia.comms.models import ChannelDB
    from evennia.utils import create

    creati = []
    for nome, alias, descrizione, lock in CANALI:
        if ChannelDB.objects.filter(db_key__iexact=nome):
            continue
        canale = create.create_channel(nome, aliases=alias, desc=descrizione.per("it"), locks=lock)
        imposta_bilingue(canale, "desc", descrizione)
        creati.append(canale)
    return creati


# Alias tolti da CANALI, da ripulire nei database gia' esistenti: dal
# canale e dai nick di ogni iscritto. {canale: [alias]}
ALIAS_DISMESSI = {"gossip": ["ooc"]}


def togli_alias_dismessi():
    """Toglie gli ALIAS_DISMESSI dai canali gia' creati e dai nick dei
    loro iscritti (account e personaggi). Idempotente; la chiamano
    allinea_inglese() (quindi COSTRUISCIMONDO) e l'avvio del server.
    Ritorna quanti nick ha tolto."""
    tolti = 0
    for nome, alias in ALIAS_DISMESSI.items():
        canale = trova_canale(nome)
        if canale is None:
            continue
        for a in alias:
            if a in [x.lower() for x in canale.aliases.all()]:
                canale.aliases.remove(a)
            for iscritto in canale.subscriptions.all():
                if iscritto.nicks.get(a, category="channel") is not None:
                    tolti += 1
                canale.remove_user_channel_alias(iscritto, a)
    return tolti


def allinea_inglese():
    """Da' la descrizione inglese (db.desc_en) ai canali gia' esistenti,
    se la loro descrizione e' ancora quella di partenza (una cambiata
    con channel/desc si rispetta). Idempotente; la chiama COSTRUISCIMONDO.
    Toglie anche gli alias dismessi (LIN-4)."""
    togli_alias_dismessi()
    contati = 0
    for nome, _alias, descrizione, _lock in CANALI:
        canale = trova_canale(nome)
        if canale and canale.db.desc == descrizione.per("it"):
            imposta_bilingue(canale, "desc", descrizione)
            contati += 1
    for nome, originale, descrizione in CANALI_DI_EVENNIA:
        canale = trova_canale(nome)
        if canale and canale.db.desc in (originale, descrizione.per("it")):
            imposta_bilingue(canale, "desc", descrizione)
            contati += 1
    return contati


def trova_canale(nome):
    from evennia.comms.models import ChannelDB
    return ChannelDB.objects.filter(db_key__iexact=nome).first()


def iscrivi_a_gossip(account):
    """Iscrive automaticamente un account al canale GOSSIP, il canale
    'primario' secondo la fonte - da chiamare dalla chargen. Crea i
    canali al volo se non esistono ancora (idempotente): evita di dover
    ricordare un passaggio di bootstrap manuale separato, a differenza
    di altri sistemi globali di questo progetto.

    NOTA IMPORTANTE: i canali di Evennia si basano sull'ACCOUNT, non sul
    Character (solo Account implementa l'hook at_pre_channel_msg
    richiesto da Channel.msg()) - per questo la funzione vuole
    direttamente un Account, non un personaggio.

    Bug reale scoperto testando dal vivo via telnet (Fase K,
    ventunesima tornata): in precedenza si passava il personaggio
    appena creato e si leggeva il suo .account - ma durante il chargen
    (world/chargen_menu.py:menunode_fine) il personaggio non e' ancora
    "puppettato" da nessuno (lo diventa solo DOPO che il menu si
    chiude, vedi ContribCmdCharCreate.finish_char_callback), quindi
    personaggio.account era sempre None e l'iscrizione non avveniva
    mai - ne' con questa implementazione ne' con quella precedente
    (commands/cthulhu_account.py, rimossa nella ventesima tornata) che
    soffriva dello stesso problema. Il chiamante nel chargen ora passa
    l'account della SESSIONE (sempre valido, dato che si e' gia'
    autenticati) invece del personaggio."""
    crea_canali()
    canale = trova_canale("gossip")
    if canale and account and not canale.has_connection(account):
        canale.connect(account)
