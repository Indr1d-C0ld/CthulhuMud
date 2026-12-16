"""
Comandi dei canali OOC e della messaggistica privata (Fase K, settima
tornata): confermati verbatim dalla fonte (helps/ooc.txt) - vedi
world/canali.py per la creazione dei canali e le note sulle soglie.

Ogni canale ha un comando dedicato invece di affidarsi al sistema di
alias personali di Evennia (channel/alias): garantisce che la sintassi
esatta della fonte (es. "GOSSIP <messaggio>", "- <messaggio>") funzioni
subito per chiunque, senza bisogno di configurazione manuale.

TELL: la fonte lo descrive come comando a se' per la messaggistica
privata, ma il nostro porting ha GIA' un PAGE/TELL completo (con
cronologia, invio multiplo, notifica di destinatario offline -
commands/cthulhu_comms.py, Fase C) con "tell" gia' registrato come suo
alias - costruirne uno nuovo qui avrebbe creato un comando duplicato in
conflitto (scoperto testando: Evennia segnalava un'ambiguita' "tell-1/
tell-2" all'invocazione). Qui si aggiungono solo REPLY (mancante) e
IGNORE (mancante), entrambi pensati per lavorare CON il PAGE esistente.
"""

from evennia import Command
from evennia.commands.default.muxcommand import MuxCommand

from world.canali import trova_canale
from world.lingua import T


class _CmdCanale(MuxCommand):
    """Base per i comandi-scorciatoia dei singoli canali OOC.

    I canali di Evennia funzionano a livello di ACCOUNT (solo Account
    implementa l'hook at_pre_channel_msg richiesto da Channel.msg() -
    un Character no): iscrizione e controllo d'accesso usano quindi
    caller.account, mentre "senders" resta il Character per mostrare il
    nome del personaggio invece del nome dell'account nel messaggio."""

    nome_canale = None
    locks = "cmd:all()"
    help_category = "Comunicazioni"

    def func(self):
        caller = self.caller
        account = caller.account
        testo = self.args.strip()
        if not testo:
            self.msg(T("Uso: {comando} <messaggio>", "Usage: {comando} <message>").format(comando=self.key))
            return
        canale = trova_canale(self.nome_canale)
        if not canale:
            self.msg(T("Il canale {canale} non esiste.", "The {canale} channel does not exist.").format(
                canale=self.nome_canale.upper()))
            return
        if not canale.access(account, "send"):
            self.msg(T("Non hai accesso a questo canale (livello insufficiente o non ancora disponibile).",
                       "You don't have access to this channel (level too low, or not available yet)."))
            return
        if not canale.has_connection(account):
            canale.connect(account)
        canale.msg(testo, senders=caller)


# Nota per lo sviluppo: la fonte usa anche "OOC <messaggio>" come alias, ma
# qui OOC e' il comando per uscire dal personaggio (commands/cthulhu_account.py):
# l'alias non c'e', ne' qui ne' sul canale (world/canali.py, audit del 15
# dicembre 2026, LIN-4 e LIN-12).
class CmdGossip(_CmdCanale):
    """
    parla sul canale GOSSIP, il canale principale fuori dal personaggio

    Uso:
      gossip <messaggio>
      . <messaggio>

    E' aperto a tutti i giocatori. Per parlare con chi e' nella tua
    stanza usa SAY; per uscire dal personaggio, OOC.
    """

    help_en = """
    talk on GOSSIP, the game's main out-of-character (OOC) channel

    Usage:
      gossip <message>
      . <message>

    It is open to all players. To talk to the people in your room use
    SAY; to step out of your character, OOC.
    """

    key = "gossip"
    aliases = ["."]
    nome_canale = "gossip"


class CmdInvestigatorTalk(_CmdCanale):
    """
    parla sul canale INVESTIGATORTALK (riservato al 51o livello+)

    Uso:
      investigatortalk <messaggio>
      - <messaggio>
    """

    help_en = """
    talk on the INVESTIGATORTALK channel (level 51 and up)

    Usage:
      investigatortalk <message>
      - <message>
    """

    key = "investigatortalk"
    aliases = ["-"]
    nome_canale = "investigatortalk"


class CmdHero(_CmdCanale):
    """
    parla sul canale HERO (riservato al 101o livello+)

    Uso:
      hero <messaggio>
      + <messaggio>
    """

    help_en = """
    talk on the HERO channel (level 101 and up)

    Usage:
      hero <message>
      + <message>
    """

    key = "hero"
    aliases = ["+"]
    nome_canale = "hero"


class CmdRemTalk(_CmdCanale):
    """
    parla sul canale REMTALK (riservato a chi ha completato un remort)

    Uso:
      remtalk <messaggio>
      & <messaggio>
    """

    help_en = """
    talk on the REMTALK channel (for those who have completed a remort)

    Usage:
      remtalk <message>
      & <message>
    """

    key = "remtalk"
    aliases = ["&"]
    nome_canale = "remtalk"


class CmdImmTalk(_CmdCanale):
    """
    parla sul canale IMMTALK (riservato allo staff)

    Uso:
      immtalk <messaggio>
    """

    help_en = """
    talk on the IMMTALK channel (staff only)

    Usage:
      immtalk <message>
    """

    key = "immtalk"
    nome_canale = "immtalk"


class CmdQuestion(_CmdCanale):
    """
    fai una domanda sul gioco (canale condiviso con ANSWER)

    Uso:
      question <messaggio>
      answer <messaggio>
    """

    help_en = """
    ask a question about the game (channel shared with ANSWER)

    Usage:
      question <message>
      answer <message>
    """

    key = "question"
    aliases = ["answer"]
    nome_canale = "question"


class CmdMusic(_CmdCanale):
    """
    parla/canta sul canale MUSIC

    Uso:
      music <messaggio>
    """

    help_en = """
    talk/sing on the MUSIC channel

    Usage:
      music <message>
    """

    key = "music"
    nome_canale = "music"


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): Fase K, nona
# tornata. A differenza degli altri canali OOC di questo file, CHAT non e'
# un vero Canale Evennia (che richiederebbe un account autenticato):
# raggiunge ogni sessione connessa tramite world/chat_pre_login.py; la
# controparte pre-login e' in commands/cthulhu_unloggedin.py. Lo scopo del
# canale e' confermato dalla fonte originale.
class CmdChat(MuxCommand):
    """
    parla con chiunque sia connesso, anche chi non si e' ancora autenticato

    Uso:
      chat <messaggio>

    A differenza degli altri canali OOC, CHAT raggiunge OGNI sessione
    connessa, comprese quelle ancora alla schermata di login. Il suo
    scopo e' rispondere alle domande di chi sta ancora decidendo se
    giocare.
    """

    help_en = """
    talk to everyone connected, even those not logged in yet

    Usage:
      chat <message>

    Unlike the other OOC channels, CHAT reaches EVERY connected session,
    including those still at the login screen. Its purpose is answering
    the questions of people who are still deciding whether to play.
    """

    key = "chat"
    locks = "cmd:all()"
    help_category = "Comunicazioni"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: chat <messaggio>", "Usage: chat <message>"))
            return
        sessioni = caller.sessions.get()
        if not sessioni:
            return
        from world.chat_pre_login import invia_chat
        errore = invia_chat(sessioni[0], self.args.strip())
        if errore:
            caller.msg(errore)


class CmdChannels(Command):
    """
    mostra lo stato dei canali di comunicazione

    Uso:
      channels
    """

    help_en = """
    show the status of the communication channels

    Usage:
      channels
    """

    key = "channels"
    aliases = ["canali"]
    locks = "cmd:all()"
    help_category = "Comunicazioni"

    def func(self):
        self.caller.execute_cmd("channel/all")


class CmdQuiet(Command):
    """
    silenzia tutti i tuoi canali OOC in un colpo solo

    Uso:
      quiet
    """

    help_en = """
    mute all your OOC channels at once

    Usage:
      quiet
    """

    key = "quiet"
    locks = "cmd:all()"
    help_category = "Comunicazioni"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        account = caller.account
        from evennia.comms.models import ChannelDB
        canali = [c for c in ChannelDB.objects.get_all_channels() if c.has_connection(account)]
        if not canali:
            caller.msg(T("Non sei iscritto a nessun canale.", "You are not subscribed to any channel."))
            return
        for canale in canali:
            canale.mute(account)
        caller.msg(T("Hai silenziato tutti i tuoi canali OOC.", "You muted all your OOC channels."))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): scorciatoia
# confermata dalla fonte originale (helps/ooc.txt). Riusa il comando
# PAGE/TELL gia' esistente (commands/cthulhu_comms.py, Fase C) invece di
# duplicarne la logica.
class CmdReply(MuxCommand):
    """
    rispondi all'ultima persona che ti ha scritto (PAGE/TELL)

    Uso:
      reply <messaggio>

    Scorciatoia: risponde all'ultima persona che ti ha inviato un TELL,
    attraverso il comando PAGE/TELL.
    """

    help_en = """
    reply to the last person who wrote to you (PAGE/TELL)

    Usage:
      reply <message>

    Shortcut: replies to the last person who sent you a TELL, through
    the PAGE/TELL command.
    """

    key = "reply"
    locks = "cmd:all()"
    help_category = "Comunicazioni"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: reply <messaggio>", "Usage: reply <message>"))
            return
        from evennia.comms.models import Msg
        account = caller.account
        if account is None:
            # un NPC comandato con ORDER: non riceve messaggi privati
            caller.msg(T("Solo un giocatore puo' rispondere a un messaggio privato.",
                         "Only a player can reply to a private message."))
            return
        ricevuti = Msg.objects.get_messages_by_receiver(account).order_by("-db_date_created")
        ultimo = next((m for m in ricevuti if m.senders), None)
        if not ultimo:
            caller.msg(T("Non hai ancora ricevuto nessun messaggio a cui rispondere.",
                         "You haven't received any message to reply to yet."))
            return
        mittente = ultimo.senders[0]
        caller.execute_cmd(f"page {mittente.key} = {self.args.strip()}")


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): confermato
# dalla fonte originale (helps/ooc.txt). Il PAGE/TELL esistente
# (commands/cthulhu_comms.py) e' comunicazione tra ACCOUNT, per questo la
# lista IGNORE vive sull'account e non sul personaggio.
class CmdIgnore(MuxCommand):
    """
    blocca (o sblocca) i PAGE/TELL di un altro account

    Uso:
      ignore <nome>
      ignore <nome> clear
      ignore

    Blocca i messaggi di un account, con possibilita' di rimuovere il
    blocco in seguito se lo desideri. PAGE/TELL e' comunicazione tra
    ACCOUNT, non tra personaggi: la lista IGNORE vale quindi per il tuo
    account, qualunque personaggio tu stia usando.
    """

    help_en = """
    block (or unblock) PAGE/TELL messages from another account

    Usage:
      ignore <name>
      ignore <name> clear
      ignore

    Blocks an account's messages, and lets you lift the block later if
    you wish. PAGE/TELL is communication between ACCOUNTS, not
    characters, so the IGNORE list applies to your account, whichever
    character you are playing.
    """

    key = "ignore"
    locks = "cmd:all()"
    help_category = "Comunicazioni"
    account_caller = True

    def func(self):
        caller = self.caller
        # account_caller=True: il chiamante e' l'account. Un NPC comandato
        # con ORDER non ne ha uno, e caller sarebbe None (audit totale).
        if caller is None:
            # self.msg scriverebbe proprio a self.caller (None): si risponde
            # all'entita' su cui il comando e' definito
            if self.obj:
                self.obj.msg(T("Solo un giocatore puo' ignorare qualcuno.", "Only a player can ignore someone."))
            return
        ignorati = caller.db.ignora or set()
        if not self.args:
            if not ignorati:
                caller.msg(T("Non stai ignorando nessuno.", "You are not ignoring anyone."))
            else:
                caller.msg(T("Stai ignorando: ", "You are ignoring: ") + ", ".join(sorted(ignorati)))
            return
        parti = self.args.split()
        # Analisi del 13 dicembre 2026: il nome si salvava cosi' come era
        # scritto, e "ignore bob" non bloccava "Bob". Ora si salva in
        # minuscolo, e in minuscolo si confronta (commands/cthulhu_comms.py).
        nome = parti[0].lower()
        if len(parti) > 1 and parti[1].lower() == "clear":
            ignorati.discard(nome)
            caller.db.ignora = ignorati
            caller.msg(T("Non ignori piu' '{nome}'.", "You are no longer ignoring '{nome}'.").format(nome=nome))
            return
        ignorati.add(nome)
        caller.db.ignora = ignorati
        caller.msg(T("Ora ignori '{nome}'.", "You are now ignoring '{nome}'.").format(nome=nome))
