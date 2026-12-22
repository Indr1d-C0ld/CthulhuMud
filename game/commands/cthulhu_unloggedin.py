"""
Localizzazione dei comandi della schermata di pre-login (Fase C, terza
tornata): sono le primissime cose che un nuovo giocatore vede prima
ancora di autenticarsi.

Le CHIAVI dei comandi (connect, create, quit, look, help, encoding,
screenreader, info) restano in inglese, seguendo la stessa convenzione
gia' adottata per i comandi da builder: sono parole-comando universali
nella tradizione MUD/telnet, note anche a chi non conosce l'italiano e
riportate cosi' in ogni guida esterna. Cio' che traduciamo sono i
messaggi e i testi di aiuto mostrati al nuovo utente.
"""

import datetime
import re
from codecs import lookup as codecs_lookup

from django.conf import settings

import evennia
from evennia.commands.cmdhandler import CMD_LOGINSTART
from evennia.commands.default.muxcommand import MuxCommand
from evennia.utils import class_from_module, gametime, utils

from world.lingua import T, lingua_di

CONNECTION_SCREEN_MODULE = settings.CONNECTION_SCREEN_MODULE


class CmdUnconnectedConnect(MuxCommand):
    """
    connettiti al gioco

    Uso (alla schermata di login):
      connect nomeaccount password
      connect "nome account" "pass word"

    Usa il comando create per creare prima un account, se non ne hai
    ancora uno.

    Se il tuo nome contiene spazi, racchiudilo tra virgolette doppie.
    """

    help_en = """
    connect to the game

    Usage (at login screen):
      connect accountname password
      connect "account name" "pass word"

    Use the create command to first create an account before logging in,
    if you don't have one yet.

    If your name contains spaces, put it in double quotes.
    """

    key = "connect"
    aliases = ["conn", "con", "co"]
    locks = "cmd:all()"
    arg_regex = r"\s.*?|$"

    def func(self):
        """
        Usa l'API admin di Django. Nota che i comandi non ancora
        autenticati hanno una posizione particolare: il loro func()
        riceve un oggetto Session invece di un source_object come tutti
        gli altri comandi (perche' non esiste ancora nessun oggetto
        prima che l'account abbia effettuato il login).
        """
        session = self.caller
        address = session.address

        args = self.args
        parts = [part.strip() for part in re.split(r"\"", args) if part.strip()]
        if len(parts) == 1:
            parts = parts[0].split(None, 1)

            if len(parts) == 1 and parts[0].lower() == "guest":
                Guest = class_from_module(settings.BASE_GUEST_TYPECLASS)

                account, errors = Guest.authenticate(ip=address)
                if account:
                    session.sessionhandler.login(session, account)
                    return
                else:
                    session.msg("|R%s|n" % "\n".join(errors))
                    return

        if len(parts) != 2:
            session.msg(T("\n\r Uso (senza <>): connect <nome> <password>",
                          "\n\r Usage (without <>): connect <name> <password>"))
            return

        Account = class_from_module(settings.BASE_ACCOUNT_TYPECLASS)

        name, password = parts
        account, errors = Account.authenticate(
            username=name, password=password, ip=address, session=session
        )
        if account:
            # Fase K, ventesima tornata: WIZLOCK (helps/wizlock.txt) -
            # "prevents all non-Immortals from connecting to the game".
            from evennia.server.models import ServerConfig
            if ServerConfig.objects.conf("wizlock", default=False) and not account.check_permstring("Builder"):
                session.msg(T(
                    "|RIl gioco e' temporaneamente chiuso a chiunque non sia dello staff (WIZLOCK).|n",
                    "|RThe game is temporarily closed to anyone who is not staff (WIZLOCK).|n",
                ))
                return
            session.sessionhandler.login(session, account)
        else:
            session.msg("|R%s|n" % "\n".join(errors))


class CmdUnconnectedCreate(MuxCommand):
    """
    crea un nuovo account

    Uso (alla schermata di login):
      create <nomeaccount> <password>
      create "nome account" "pass word"

    Crea un nuovo account.

    Se il tuo nome contiene spazi, racchiudilo tra virgolette doppie.
    """

    help_en = """
    create a new account

    Usage (at login screen):
      create <accountname> <password>
      create "account name" "pass word"

    Creates a new account.

    If your name contains spaces, put it in double quotes.
    """

    key = "create"
    aliases = ["cre", "cr"]
    locks = "cmd:all()"
    arg_regex = r"\s.*?|$"

    def at_pre_cmd(self):
        """Verifica che la creazione di account sia abilitata."""
        if not settings.NEW_ACCOUNT_REGISTRATION_ENABLED:
            self.msg(T("La registrazione e' al momento disabilitata.", "Registration is currently disabled."))
            return True

        return super().at_pre_cmd()

    def func(self):
        """Esegue i controlli e crea l'account."""

        session = self.caller
        args = self.args.strip()

        address = session.address

        Account = class_from_module(settings.BASE_ACCOUNT_TYPECLASS)

        parts = [part.strip() for part in re.split(r"\"", args) if part.strip()]
        if len(parts) == 1:
            parts = parts[0].split(None, 1)
        if len(parts) != 2:
            string = T(
                "\n Uso (senza <>): create <nome> <password>"
                "\nSe <nome> o <password> contengono spazi, racchiudili tra virgolette doppie.",
                "\n Usage (without <>): create <name> <password>"
                "\nIf <name> or <password> contains spaces, put them in double quotes.",
            )
            session.msg(string)
            return

        username, password = parts

        non_normalized_username = username
        username = Account.normalize_username(username)
        if non_normalized_username != username:
            session.msg(T(
                "Nota: il tuo nome utente e' stato normalizzato per togliere gli spazi e "
                "rimuovere caratteri che potrebbero risultare visivamente ambigui.",
                "Note: your username was normalized to strip spaces and remove characters "
                "that could be visually confusing.",
            ))

        answer = yield T(
            "Vuoi creare un account '{nome}' con password '{password}'."
            "\nE' quello che intendevi? [S]/N?",
            "You want to create an account '{nome}' with password '{password}'."
            "\nIs this what you intended? [Y]/N?",
        ).format(nome=username, password=password)
        if answer.lower() in ("n", "no"):
            session.msg(T(
                "Annullato. Se il tuo nome utente contiene spazi, racchiudilo tra virgolette.",
                "Aborted. If your username contains spaces, put it in quotes.",
            ))
            return

        # Dopo la risposta il comando riprende fuori dall'ingresso di testo,
        # con la lingua predefinita: gli errori di Evennia (nome occupato,
        # password debole) uscivano in italiano anche a chi legge in inglese.
        from world.lingua import con_lingua, lingua_di

        with con_lingua(lingua_di(session)):
            account, errors = Account.create(
                username=username, password=password, ip=address, session=session
            )
            errors = [str(errore) for errore in errors or []]
        if account:
            # Audit del 15 dicembre 2026 (LIN-8): la lingua scelta alla
            # schermata d'ingresso (LANGUAGE ENGLISH) diventa subito quella
            # del nuovo account. Prima si perdeva: chi si ricollegava piu'
            # tardi, da una connessione nuova, trovava il gioco in italiano.
            scelta = getattr(session.ndb, "lingua", None)
            if scelta:
                from world.lingua import imposta_lingua_account

                imposta_lingua_account(account, scelta)
            from world.notifiche import notifica_nuovo_account
            notifica_nuovo_account(username, address)
            nome = f'"{username}"' if " " in username else username
            session.msg(T("E' stato creato un nuovo account '{utente}'. Benvenuto!\n"
                          "La prossima volta entra con: connect {nome} <la tua password>",
                          "A new account '{utente}' was created. Welcome!\n"
                          "Next time, log in with: connect {nome} <your password>").format(
                utente=username, nome=nome))
            # Si entra subito, senza riscrivere nome e password appena scelti.
            # Ban e WIZLOCK valgono anche qui: Account.at_post_login.
            session.sessionhandler.login(session, account)
        else:
            session.msg("|R%s|n" % "\n".join(errors))


class CmdUnconnectedQuit(MuxCommand):
    """
    esci quando sei nello stato non autenticato

    Uso:
      quit

    Manteniamo qui una versione diversa del comando quit per gli
    account non ancora connessi, per semplicita'. La versione per chi
    ha gia' effettuato il login e' un po' piu' complessa.
    """

    help_en = """
    quit when in unlogged-in state

    Usage:
      quit

    We maintain a different version of the quit command here for
    unconnected accounts for the sake of simplicity. The logged-in
    version is a bit more complicated.
    """

    key = "quit"
    aliases = ["q", "qu"]
    locks = "cmd:all()"

    def func(self):
        """Chiude semplicemente la connessione."""
        session = self.caller
        # Il motivo va al portale, non passa da data_out: si sceglie qui la
        # lingua, come str normale.
        session.sessionhandler.disconnect(
            session, T("Arrivederci! Disconnessione in corso.", "Good bye! Disconnecting.").per(lingua_di(session)))


class CmdUnconnectedLook(MuxCommand):
    """
    guarda quando sei nello stato non autenticato

    Uso:
      look

    Questa e' una versione non autenticata del comando look, per
    semplicita'.

    Viene chiamata dal server e mette in moto tutto quanto. Il suo unico
    compito e' mostrare la schermata di connessione.
    """

    help_en = """
    look when in unlogged-in state

    Usage:
      look

    This is an unconnected version of the look command for simplicity.

    This is called by the server and kicks everything in gear. All it
    does is display the connect screen.
    """

    key = CMD_LOGINSTART
    aliases = ["look", "l"]
    locks = "cmd:all()"

    def func(self):
        """Mostra la schermata di connessione."""

        callables = utils.callables_from_module(CONNECTION_SCREEN_MODULE)
        if "schermata_connessione" in callables:
            # Le due lingue: bilingue finche' la sessione non ha scelto.
            connection_screen = callables["schermata_connessione"](
                getattr(self.caller.ndb, "lingua", None))
        elif "connection_screen" in callables:
            connection_screen = callables["connection_screen"]()
        else:
            connection_screen = utils.random_string_from_module(CONNECTION_SCREEN_MODULE)
            if not connection_screen:
                connection_screen = T("Nessuna schermata di connessione trovata. Contatta un admin.",
                                      "No connection screen found. Please contact an admin.")
        self.msg(connection_screen)


class CmdUnconnectedHelp(MuxCommand):
    """
    ottieni aiuto quando sei nello stato non connesso

    Uso:
      help

    Questa e' una versione non autenticata del comando help, per
    semplicita'. Mostra un riquadro informativo.
    """

    help_en = """
    get help when in unconnected-in state

    Usage:
      help

    This is an unconnected version of the help command, for simplicity.
    It shows a pane of info.
    """

    key = "help"
    aliases = ["h", "?"]
    locks = "cmd:all()"

    def func(self):
        """Mostra l'aiuto."""

        string = T("""
Non hai ancora effettuato il login al gioco. Comandi disponibili a questo punto:

  |wcreate|n - crea un nuovo account
  |wconnect|n - connettiti con un account esistente
  |wlook|n - mostra di nuovo la schermata di connessione
  |whelp|n - mostra questo aiuto
  |wencoding|n - cambia la codifica del testo per farla corrispondere al tuo client
  |wscreenreader|n - rendi il server piu' adatto all'uso con screen reader
  |wquit|n - interrompi la connessione

Prima crea un account, es. con |wcreate Anna c67jHL8p|n
(Se il tuo nome contiene spazi, usa le virgolette doppie: |wcreate "Anna la Barbara" c67jHL8p|n)
Entri subito; le volte dopo: |wconnect Anna c67jHL8p|n

Puoi usare il comando |wlook|n se vuoi rivedere la schermata di connessione.

""", """
You are not yet logged into the game. Commands available at this point:

  |wcreate|n - create a new account
  |wconnect|n - connect with an existing account
  |wlook|n - show the connection screen again
  |whelp|n - show this help
  |wencoding|n - change the text encoding to match your client
  |wscreenreader|n - make the server more suitable for use with screen readers
  |wquit|n - abort the connection

First create an account, e.g. with |wcreate Anna c67jHL8p|n
(If your name contains spaces, use double quotes: |wcreate "Anna the Barbarian" c67jHL8p|n)
You are logged in at once; from then on: |wconnect Anna c67jHL8p|n

You can use the |wlook|n command if you want to see the connection screen again.

""")

        if settings.STAFF_CONTACT_EMAIL:
            string += T("Per assistenza, contatta: %s", "For support, please contact: %s") % settings.STAFF_CONTACT_EMAIL
        self.msg(string)


class CmdUnconnectedEncoding(MuxCommand):
    """
    imposta quale codifica del testo usare nello stato non connesso

    Uso:
      encoding/switch [<codifica>]

    Switch:
      clear - cancella la tua codifica personalizzata

    Imposta la codifica del testo per comunicare con Evennia. E' un
    problema soprattutto se vuoi usare caratteri non-ASCII (cioe'
    lettere/simboli non presenti nell'inglese). Se vedi che i tuoi
    caratteri sembrano strani (o ricevi errori di codifica), dovresti
    usare questo comando per impostare la codifica del server sulla
    stessa usata dal tuo programma client.

    Codifiche comuni sono utf-8 (default), latin-1, ISO-8859-1 ecc.

    Se non indichi una codifica, verra' mostrata quella attuale.
    """

    help_en = """
    set which text encoding to use in unconnected-in state

    Usage:
      encoding/switches [<encoding>]

    Switches:
      clear - clear your custom encoding

    This sets the text encoding for communicating with Evennia. This is
    mostly an issue only if you want to use non-ASCII characters (i.e.
    letters/symbols not found in English). If you see that your
    characters look strange (or you get encoding errors), you should use
    this command to set the server encoding to be the same used in your
    client program.

    Common encodings are utf-8 (default), latin-1, ISO-8859-1 etc.

    If you don't submit an encoding, the current encoding will be
    displayed instead.
    """

    key = "encoding"
    aliases = "encode"
    locks = "cmd:all()"

    def func(self):
        """Imposta la codifica."""

        if self.session is None:
            return

        sync = False
        if "clear" in self.switches:
            old_encoding = self.session.protocol_flags.get("ENCODING", None)
            if old_encoding:
                string = T("La tua codifica del testo personalizzata ('%s') e' stata cancellata.",
                           "Your custom text encoding ('%s') was cleared.") % (
                    old_encoding
                )
            else:
                string = T("Non era impostata nessuna codifica personalizzata.",
                           "No custom encoding was set.")
            self.session.protocol_flags["ENCODING"] = "utf-8"
            sync = True
        elif not self.args:
            pencoding = self.session.protocol_flags.get("ENCODING", None)
            string = ""
            if pencoding:
                string += (
                    T("Codifica predefinita: |g%s|n (cambiala con |wencoding <codifica>|n)",
                      "Default encoding: |g%s|n (change with |wencoding <encoding>|n)")
                    % pencoding
                )
            encodings = settings.ENCODINGS
            if encodings:
                string += (
                    T("\nCodifiche alternative del server (provate in quest'ordine):\n   |g%s|n",
                      "\nServer's alternative encodings (tested in this order):\n   |g%s|n")
                    % ", ".join(encodings)
                )
            if not string:
                string = T("Nessuna codifica trovata.", "No encodings found.")
        else:
            old_encoding = self.session.protocol_flags.get("ENCODING", None)
            encoding = self.args
            try:
                codecs_lookup(encoding)
            except LookupError:
                string = T(
                    "|rLa codifica '|w%s|r' non e' valida. Mantengo la codifica precedente"
                    " '|w%s|r'.|n",
                    "|rThe encoding '|w%s|r' is invalid. Keeping the previous encoding"
                    " '|w%s|r'.|n",
                ) % (encoding, old_encoding)
            else:
                self.session.protocol_flags["ENCODING"] = encoding
                string = T("La tua codifica del testo personalizzata e' cambiata da '|w%s|n' a '|w%s|n'.",
                           "Your custom text encoding was changed from '|w%s|n' to '|w%s|n'.") % (
                    old_encoding,
                    encoding,
                )
                sync = True
        if sync:
            self.session.sessionhandler.session_portal_sync(self.session)
        self.msg(string.strip())


class CmdUnconnectedScreenreader(MuxCommand):
    """
    attiva la modalita' screenreader

    Uso:
        screenreader

    Usato per attivare/disattivare la modalita' screenreader prima del
    login (una volta autenticato, usa option screenreader on).
    """

    help_en = """
    activate screenreader mode

    Usage:
        screenreader

    Used to flip screenreader mode on and off before logging in (when
    logged in, use option screenreader on).
    """

    key = "screenreader"

    def func(self):
        """Inverte l'impostazione screenreader."""
        new_setting = not self.session.protocol_flags.get("SCREENREADER", False)
        self.session.protocol_flags["SCREENREADER"] = new_setting
        string = T("Modalita' screenreader %s.", "Screenreader mode %s.") % (
            T("attivata", "turned on") if new_setting else T("disattivata", "turned off"))
        self.msg(string)
        self.session.sessionhandler.session_portal_sync(self.session)


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): lo scopo del
# canale CHAT e' confermato dalla fonte originale (helps/ooc.txt).
class CmdUnconnectedChat(MuxCommand):
    """
    parla con chiunque sia connesso, anche prima di autenticarti

    Uso:
      chat <messaggio>

    Il canale CHAT serve a
    rispondere alle domande di chi sta ancora decidendo se giocare, prima
    ancora di aver creato un account. Raggiunge chiunque sia connesso in
    quel momento, autenticato o no.
    """

    help_en = """
    talk with anyone connected, even before logging in

    Usage:
      chat <message>

    The CHAT channel is there to answer the questions of those who are
    still deciding whether to play, before they have even created an
    account. It reaches anyone connected at that moment, logged in or
    not.
    """

    key = "chat"
    locks = "cmd:all()"

    def func(self):
        if not self.args.strip():
            self.msg(T("Uso: chat <messaggio>", "Usage: chat <message>"))
            return
        from world.chat_pre_login import invia_chat
        errore = invia_chat(self.session, self.args.strip())
        if errore:
            self.msg(errore)


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): testo e codice
# vengono da Evennia. La specifica MUDINFO sembra sparita dalla rete, ma e'
# ancora usata da alcuni crawler; questa implementazione e' stata creata
# guardando quelle di MUX2, TinyMUSH, Rhost e PennMUSH.
class CmdUnconnectedInfo(MuxCommand):
    """
    mostra le informazioni MUDINFO del server

    Uso:
      info

    Fornisce l'output MUDINFO (nome, attivo da, connessi, versione),
    cosi' il gioco puo' essere aggiunto a elenchi di MUD come
    Mudconnector e Mudstats.
    """

    help_en = """
    show the server's MUDINFO information

    Usage:
      info

    Provides MUDINFO output (name, uptime, connected, version), so that
    the game can be added to MUD listings such as Mudconnector and
    Mudstats.
    """

    key = "info"
    locks = "cmd:all()"

    def func(self):
        self.msg(
            "## BEGIN INFO 1.1\nName: %s\nUptime: %s\nConnected: %d\nVersion: Evennia %s\n## END"  # non tradurre: formato MUDINFO
            " INFO"
            % (
                settings.SERVERNAME,
                datetime.datetime.fromtimestamp(gametime.SERVER_START_TIME).ctime(),
                evennia.SESSION_HANDLER.account_count(),
                utils.get_evennia_version(),
            )
        )
