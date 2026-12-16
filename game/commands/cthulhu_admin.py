"""
Localizzazione dei comandi da admin/moderazione (Fase C, quarta tornata):
boot, ban/unban, emit/pemit/remit, userpassword, perm, wall, force.

Usati solo da chi modera il gioco (te), ma tradotti per coerenza e
completezza con tutto il resto gia' fatto.
"""


from django.conf import settings

import evennia
from evennia.commands.default.muxcommand import MuxCommand
from evennia.server.models import ServerConfig
from evennia.utils import logger, search

from commands.cthulhu_staff import rifiuta_non_vivente, staff_evento
from world.lingua import N, T, unisci

PERMISSION_HIERARCHY = [p.lower() for p in settings.PERMISSION_HIERARCHY]


def indirizzo_sessione(cmd):
    """L'indirizzo da scrivere nel registro di sicurezza. Un comando
    forzato (FORCE, ORDER, la regia) non ha sessione: prima andava in
    errore DOPO aver fatto l'azione, e la riga del registro non veniva
    scritta (audit del 15 dicembre 2026, ACC-10)."""
    session = getattr(cmd, "session", None)
    return getattr(session, "address", None) or "nessuna sessione"  # non tradurre


def grado(obj):
    """Il grado di obj nella gerarchia dei permessi (PERMISSION_HIERARCHY):
    il piu' alto fra i suoi permessi e quelli del suo account. Il
    superutente sta sopra tutti. -1 per chi non ne ha nessuno."""
    if obj is None:
        return -1
    massimo = -1
    soggetti = [obj]
    account = getattr(obj, "account", None) or getattr(obj, "db_account", None)
    if account is not None and account is not obj:
        soggetti.append(account)
    for soggetto in soggetti:
        if getattr(soggetto, "is_superuser", False):
            return len(PERMISSION_HIERARCHY)
        try:
            permessi = soggetto.permissions.all()
        except Exception:
            permessi = []
        for perm in permessi:
            perm = perm.lower()
            if perm in PERMISSION_HIERARCHY:
                massimo = max(massimo, PERMISSION_HIERARCHY.index(perm))
    return massimo


def supera(chi, bersaglio):
    """Vero se chi sta sopra bersaglio nella gerarchia (il superutente
    supera tutti). Audit del 15 dicembre 2026 (ACC-1, ACC-2): FORCE e
    USERPASSWORD non controllavano la gerarchia, e un Builder o un Admin
    arrivavano ai poteri di un Developer o del superutente."""
    if getattr(chi, "is_superuser", False) or getattr(getattr(chi, "account", None), "is_superuser", False):
        return True
    return grado(chi) > grado(bersaglio)



def list_bans(cmd, banlist):
    """Funzione di supporto per mostrare l'elenco dei ban attivi."""
    if not banlist:
        return T("Non e' stato trovato nessun ban attivo.", "No active bans were found.")

    table = cmd.styled_table("|wid", T("|wnome/ip", "|wname/ip"), T("|wdata", "|wdate"), T("|wmotivo", "|wreason"))  # non tradurre: "|wid" e' uguale
    for inum, ban in enumerate(banlist):
        table.add_row(str(inum + 1), ban[0] and ban[0] or ban[1], ban[3], ban[4])
    return T("|wBan attivi:|n\n{tabella}", "|wActive bans:|n\n{tabella}").format(tabella=table)


class CmdBoot(MuxCommand):
    """
    espelli un account dal server

    Uso
      boot[/switch] <account> [: motivo]

    Switch:
      quiet - espelle senza avvisare l'account
      sid - espelle per id di sessione invece che per nome o dbref

    Espelle un account dal server. Se viene fornito un motivo, verra'
    mostrato all'utente a meno che non sia impostato /quiet.
    """

    help_en = """
    kick an account from the server

    Usage
      boot[/switch] <account> [: reason]

    Switches:
      quiet - boot silently, without informing the account
      sid - boot by session id instead of by name or dbref

    Boots an account from the server. If a reason is supplied it will
    be shown to the user unless /quiet is set.
    """

    key = "boot"
    switch_options = ("quiet", "sid")
    locks = "cmd:perm(boot) or perm(Admin)"
    help_category = "Amministrazione"

    def func(self):
        """Implementa la funzione."""
        caller = self.caller
        args = self.args

        if not args:
            caller.msg(T("Uso: boot[/switch] <account> [:motivo]", "Usage: boot[/switch] <account> [:reason]"))
            return

        if ":" in args:
            args, reason = [a.strip() for a in args.split(":", 1)]
        else:
            args, reason = args, ""

        boot_list = []
        # Analisi del 13 dicembre 2026, due difetti ereditati da Evennia:
        # con /sid `pobj` restava indefinito e, dopo aver gia' espulso la
        # sessione, il comando moriva con UnboundLocalError senza scrivere
        # il registro di sicurezza; e un id non numerico faceva sollevare
        # int() senza alcun messaggio.
        pobj = None

        if "sid" in self.switches:
            try:
                sessid = int(args)
            except ValueError:
                caller.msg(T("Con /sid serve il numero della sessione (lo mostra WHO per lo staff).",
                             "With /sid you need the session number (WHO shows it to the staff)."))
                return
            sessions = evennia.SESSION_HANDLER.get_sessions(True)
            for sess in sessions:
                if sess.sessid == sessid:
                    boot_list.append(sess)
                    pobj = sess.account
                    break
        else:
            pobj = search.account_search(args)
            if not pobj:
                caller.msg(T("L'account {nome} non e' stato trovato.", "Account {nome} was not found.").format(nome=args))
                return
            pobj = pobj[0]
            if not pobj.access(caller, "boot"):
                caller.msg(T("Non hai il permesso di espellere {nome}.", "You don't have permission to boot {nome}.").format(
                    nome=pobj.key))
                return
            matches = evennia.SESSION_HANDLER.sessions_from_account(pobj)
            for match in matches:
                boot_list.append(match)

        if not boot_list:
            caller.msg(T("Nessuna sessione corrispondente trovata. L'account non sembra essere online.",
                         "No matching session found. The account does not seem to be online."))
            return

        feedback = None
        if "quiet" not in self.switches:
            # un Testo: session.msg lo rende nella lingua di chi viene espulso
            feedback = T("Sei stato disconnesso da {nome}.\n", "You have been disconnected by {nome}.\n").format(
                nome=caller.name)
            if reason:
                feedback += T("\nMotivo indicato: {motivo}", "\nReason given: {motivo}").format(motivo=reason)

        for session in boot_list:
            session.msg(feedback)
            if session.account:
                session.account.disconnect_session_from_account(session)
            else:
                # una sessione ancora alla schermata di login non ha account
                session.sessionhandler.disconnect(session, reason or "")

        if boot_list:
            logger.log_sec(
                f"Booted: {pobj or 'sessione non autenticata'} (Reason: {reason}, "  # non tradurre
                f"Caller: {caller}, IP: {indirizzo_sessione(self)})."
            )
            staff_evento(self, f"boot {pobj or 'sessione non autenticata'}" + (f" ({reason})" if reason else ""))  # non tradurre


class CmdBan(MuxCommand):
    """
    banna un account dal server

    Uso:
      ban [<nome o ip> [: motivo]]

    Senza argomenti, mostra l'elenco numerato dei ban attivi.

    Questo comando impedisce a un utente di accedere al gioco. Fornisci
    opzionalmente un motivo per poterti ricordare in seguito perche' e'
    stato messo in atto il ban.

    Spesso e' preferibile bannare un account dal server piuttosto che
    eliminarlo con accounts/delete. Se bannato per nome, quell'account
    non potra' piu' effettuare il login.

    Il ban per indirizzo IP permette di bloccare tutti gli accessi da un
    indirizzo o una sottorete specifica. Usa un asterisco (*) come
    carattere jolly.

    Esempi:
      ban thomas                 - banna l'account 'thomas'
      ban thomas : insulti       - lo stesso, con il motivo
      ban/ip 134.233.2.111       - banna un indirizzo ip specifico
      ban/ip 134.233.2.*         - banna un'intera sottorete
      ban/ip 134.233.0.0/16      - una rete, nella notazione CIDR
      ban/ip 2001:db8::7         - un indirizzo IPv6 (anche 2001:db8::/48)

    Il ban vale per il telnet, il client web e il sito, e chiude subito
    le sessioni gia' connesse che ci ricadono. Un indirizzo locale
    (127.0.0.1, ::1) non si puo' bandire: da li' passano tutti i
    giocatori del sito e del client web.

    Un singolo filtro IP puo' essere facilmente aggirato cambiando
    computer o richiedendo un nuovo indirizzo IP. Impostare un filtro IP
    ampio con caratteri jolly puo' essere allettante, ma ricorda che
    potrebbe bloccare per errore anche utenti innocenti che si
    connettono dallo stesso paese o regione.
    """

    help_en = """
    ban an account from the server

    Usage:
      ban [<name or ip> [: reason]]

    Without arguments, shows the numbered list of active bans.

    This command bans a user from accessing the game. Optionally supply
    a reason, so you can later remember why the ban was put in place.

    It is often preferable to ban an account from the server rather
    than delete it with accounts/delete. If banned by name, that
    account can no longer log in.

    Banning by IP address blocks all access from a specific address or
    subnet. Use an asterisk (*) as a wildcard.

    Examples:
      ban thomas                 - ban the account 'thomas'
      ban thomas : insults       - the same, with the reason
      ban/ip 134.233.2.111       - ban a specific ip address
      ban/ip 134.233.2.*         - ban a whole subnet
      ban/ip 134.233.0.0/16      - a network, in CIDR notation
      ban/ip 2001:db8::7         - an IPv6 address (also 2001:db8::/48)

    The ban applies to telnet, the web client and the website, and it
    closes at once the connected sessions it covers. A local address
    (127.0.0.1, ::1) cannot be banned: every website and web client
    player comes through it.

    A single IP filter can easily be circumvented by changing computers
    or requesting a new IP address. Setting a wide IP filter with
    wildcards might be tempting, but remember that it may also
    accidentally block innocent users connecting from the same country
    or region.
    """

    key = "ban"
    aliases = ["bans"]
    locks = "cmd:perm(ban) or perm(Developer)"
    help_category = "Amministrazione"

    def func(self):
        """
        I ban sono salvati in ServerConfig("server_bans") come lista di
        tuple (nome, ip, ipregex, data, motivo), nel formato di Evennia.
        Interpretazione, confronto e disconnessione stanno in world/ban.py
        (audit del 15 dicembre 2026: SIS-2, ACC-7), condivisi con la regia.
        """
        from world import ban as bandi

        banlist = bandi.lista()

        if not self.args or (
            self.switches and not any(switch in ("ip", "name") for switch in self.switches)
        ):
            self.msg(list_bans(self, banlist))
            return

        bersaglio, reason = bandi.interpreta_argomento(self.args)
        indirizzo = bandi.interpreta_indirizzo(bersaglio)
        if "name" in self.switches:
            indirizzo = None
        elif not indirizzo and ("ip" in self.switches or set(bersaglio.lower()) <= set("0123456789abcdef.:*/")
                                 and any(c in bersaglio for c in ".:")):
            self.msg(T("|w{testo}|n non e' un indirizzo valido. Esempi: 203.0.113.7, 203.0.113.*, "
                       "203.0.113.0/24, 2001:db8::7, 2001:db8::/48.",
                       "|w{testo}|n is not a valid address. Examples: 203.0.113.7, 203.0.113.*, "
                       "203.0.113.0/24, 2001:db8::7, 2001:db8::/48.").format(testo=bersaglio))
            return

        if indirizzo:
            if bandi.e_loopback(indirizzo):
                self.msg(T("Non si bandisce un indirizzo locale: da li' passano tutti i giocatori del "
                           "sito e del client web.",
                           "A local address cannot be banned: every website and web client player "
                           "comes through it."))
                return
            typ = "IP"
            ban = indirizzo
            bantup = bandi.nuova_voce(indirizzo=indirizzo, motivo=reason)
        else:
            typ = T("Nome", "Name")
            ban = bandi.normalizza_nome(bersaglio)
            account = search.search_account(ban)
            if account and getattr(account[0], "is_superuser", False):
                self.msg(T("Il superutente non si puo' bandire.", "The superuser cannot be banned."))
                return
            bantup = bandi.nuova_voce(nome=ban, motivo=reason)

        if bandi.gia_presente(nome=bantup[0], indirizzo=bantup[1], voci=banlist):
            self.msg(T("|w{ban}|n e' gia' bandito.", "|w{ban}|n is already banned.").format(ban=ban))
            return

        ret = yield (T("Sei sicuro di voler bannare per {tipo} '|w{ban}|n' [S]/N?",
                       "Are you sure you want to ban by {tipo} '|w{ban}|n' [Y]/N?").format(tipo=typ, ban=ban))
        if str(ret).lower() in ("no", "n"):
            self.msg(T("Annullato.", "Aborted."))
            return

        banlist.append(bantup)
        bandi.salva(banlist)
        chiuse = bandi.disconnetti_banditi()
        self.msg(T("Il ban per {tipo} '|w{ban}|n' e' stato aggiunto. Usa |wunban|n per rimuoverlo.",
                   "Ban by {tipo} '|w{ban}|n' added. Use |wunban|n to remove it.").format(tipo=typ, ban=ban))
        if chiuse:
            self.msg(T("Sessioni connesse chiuse: {n}.", "Connected sessions closed: {n}.").format(n=chiuse))
        logger.log_sec(
            f"Banned {typ}: {ban} (Caller: {self.caller}, IP: {indirizzo_sessione(self)})."  # non tradurre
        )
        staff_evento(self, f"ban per {typ} {ban}", sessioni_chiuse=chiuse)  # non tradurre


class CmdUnban(MuxCommand):
    """
    rimuove un ban da un account

    Uso:
      unban <idban>

    Rimuove un ban su nome/ip account precedentemente impostato con il
    comando ban. Usa questo comando senza argomenti per vedere l'elenco
    numerato dei ban. Usa i numeri di questo elenco per scegliere quale
    rimuovere.
    """

    help_en = """
    remove a ban from an account

    Usage:
      unban <banid>

    Removes an account name/ip ban previously set with the ban command.
    Use this command without arguments to see the numbered list of
    bans. Use the numbers in this list to choose which one to remove.
    """

    key = "unban"
    locks = "cmd:perm(unban) or perm(Developer)"
    help_category = "Amministrazione"

    def func(self):
        """Implementa la rimozione del ban."""

        banlist = ServerConfig.objects.conf("server_bans")

        if not self.args:
            self.msg(list_bans(self, banlist))
            return

        try:
            num = int(self.args)
        except Exception:
            self.msg(T("Devi fornire un id di ban valido da rimuovere.", "You must supply a valid ban id to remove."))
            return

        if not banlist:
            self.msg(T("Non ci sono ban da rimuovere.", "There are no bans to remove."))
        elif not (0 < num < len(banlist) + 1):
            self.msg(T("Il ban con id |w{id}|n non e' stato trovato.", "Ban id |w{id}|n was not found.").format(id=self.args))
        else:
            ban = banlist[num - 1]
            value = (" ".join([s for s in ban[:2]])).strip()

            ret = yield (T("Sei sicuro di voler rimuovere il ban {num}: '|w{valore}|n' [S]/N?",
                           "Are you sure you want to remove ban {num}: '|w{valore}|n' [Y]/N?").format(
                num=num, valore=value))
            if str(ret).lower() in ("n", "no"):
                self.msg(T("Annullato.", "Aborted."))
                return

            del banlist[num - 1]
            ServerConfig.objects.conf("server_bans", banlist)
            self.msg(T("Rimosso il ban {num}: '{valore}'", "Removed ban {num}: '{valore}'").format(num=num, valore=value))
            logger.log_sec(
                f"Unbanned: {value.strip()} (Caller: {self.caller}, IP: {indirizzo_sessione(self)})."
            )
            staff_evento(self, f"unban {value.strip()}")  # non tradurre


class CmdEmit(MuxCommand):
    """
    comando da admin per emettere un messaggio verso piu' oggetti

    Uso:
      emit[/switch] [<obj>, <obj>, ... =] <messaggio>
      remit           [<obj>, <obj>, ... =] <messaggio>
      pemit           [<obj>, <obj>, ... =] <messaggio>

    Switch:
      room     -  limita l'emissione alle sole stanze (default)
      accounts -  limita l'emissione ai soli account
      contents -  invia anche al contenuto degli oggetti trovati

    Emette un messaggio verso gli oggetti selezionati o verso i tuoi
    immediati dintorni. Se l'oggetto e' una stanza, lo invia al suo
    contenuto. remit e pemit sono solo forme limitate di emit, per
    inviare rispettivamente a stanze e ad account.
    """

    help_en = """
    admin command for emitting a message to multiple objects

    Usage:
      emit[/switch] [<obj>, <obj>, ... =] <message>
      remit           [<obj>, <obj>, ... =] <message>
      pemit           [<obj>, <obj>, ... =] <message>

    Switches:
      room     -  limit the emit to rooms only (default)
      accounts -  limit the emit to accounts only
      contents -  send to the contents of the matched objects too

    Emits a message to the selected objects or to your immediate
    surroundings. If the object is a room, sends to its contents.
    remit and pemit are just limited forms of emit, for sending to
    rooms and to accounts respectively.
    """

    key = "emit"
    aliases = ["pemit", "remit"]
    switch_options = ("room", "accounts", "contents")
    locks = "cmd:perm(emit) or perm(Builder)"
    help_category = "Amministrazione"

    def func(self):
        """Implementa il comando."""

        caller = self.caller
        args = self.args

        if not args:
            string = T("Uso: ", "Usage: ")
            string += T("\nemit[/switch] [<obj>, <obj>, ... =] <messaggio>",
                        "\nemit[/switch] [<obj>, <obj>, ... =] <message>")
            string += T("\nremit           [<obj>, <obj>, ... =] <messaggio>",
                        "\nremit           [<obj>, <obj>, ... =] <message>")
            string += T("\npemit           [<obj>, <obj>, ... =] <messaggio>",
                        "\npemit           [<obj>, <obj>, ... =] <message>")
            caller.msg(string)
            return

        # Analisi del 13 dicembre 2026: lo switch dichiarato e' "room", ma
        # qui si cercava "rooms": emit/room non funzionava mai.
        rooms_only = "room" in self.switches
        accounts_only = "accounts" in self.switches
        send_to_contents = "contents" in self.switches

        if self.cmdstring == "remit":
            rooms_only = True
            send_to_contents = True
        elif self.cmdstring == "pemit":
            accounts_only = True

        # Senza destinatari si emette nella stanza in cui ci si trova. Prima
        # la si cercava per NOME, che falliva appena due stanze del mondo si
        # chiamano allo stesso modo, e senza una stanza il comando cadeva.
        if not self.rhs:
            if not caller.location:
                caller.msg(T("Non sei in nessuna stanza: indica a chi emettere (<obj> = <messaggio>).",
                             "You are not in any room: say whom to emit to (<obj> = <message>)."))
                return
            message = self.args
            bersagli = [(N(caller.location), caller.location)]
        else:
            message = self.rhs
            bersagli = [(nome, None) for nome in self.lhslist]

        for objname, obj in bersagli:
            if obj is None:
                obj = caller.search(objname, global_search=True)
            if not obj:
                return
            if rooms_only and obj.location is not None:
                caller.msg(T("{nome} non e' una stanza. Ignorato.", "{nome} is not a room. Ignored.").format(nome=objname))
                continue
            if accounts_only and not obj.has_account:
                caller.msg(T("{nome} non ha un account attivo. Ignorato.", "{nome} has no active account. Ignored.").format(
                    nome=objname))
                continue
            if obj.access(caller, "tell"):
                obj.msg(message)
                if send_to_contents and hasattr(obj, "msg_contents"):
                    obj.msg_contents(message)
                    caller.msg(T("Emesso verso {nome} e il suo contenuto:\n{messaggio}",
                                 "Emitted to {nome} and its contents:\n{messaggio}").format(
                        nome=objname, messaggio=message))
                else:
                    caller.msg(T("Emesso verso {nome}:\n{messaggio}", "Emitted to {nome}:\n{messaggio}").format(
                        nome=objname, messaggio=message))
            else:
                caller.msg(T("Non hai il permesso di emettere verso {nome}.",
                             "You don't have permission to emit to {nome}.").format(nome=objname))


class CmdNewPassword(MuxCommand):
    """
    cambia la password di un account

    Uso:
      userpassword <oggetto utente> = <nuova password>

    Imposta la password di un account.
    """

    help_en = """
    change the password of an account

    Usage:
      userpassword <user object> = <new password>

    Sets an account's password.
    """

    key = "userpassword"
    locks = "cmd:perm(newpassword) or perm(Admin)"
    help_category = "Amministrazione"

    def func(self):
        """Implementa la funzione."""

        caller = self.caller

        if not self.rhs:
            self.msg(T("Uso: userpassword <oggetto utente> = <nuova password>",
                       "Usage: userpassword <user object> = <new password>"))
            return

        if hasattr(caller, "search_account"):
            account = caller.search_account(self.lhs)
        else:
            # fuori dal personaggio chi chiama e' l'account, che non ha search_account
            trovati = search.search_account(self.lhs.strip())
            account = trovati[0] if len(trovati) == 1 else None
            if account is None:
                self.msg(T("Nessun account '{nome}'.", "No account '{nome}'.").format(nome=self.lhs.strip()))
        if not account:
            return
        if account is not getattr(self, "account", None) and not supera(self.account or caller, account):
            self.msg(T("Non puoi cambiare la password di chi ha un grado pari o superiore al tuo.",
                       "You can't change the password of someone of equal or higher rank."))
            return

        newpass = self.rhs

        validated, error = account.validate_password(newpass)
        if not validated:
            errors = [e for suberror in error.messages for e in error.messages]
            string = "\n".join(errors)
            caller.msg(string)
            return

        account.set_password(newpass)
        account.save()
        # la password non si ripete: resterebbe nello scorrimento del client
        # e, dalla regia, nei registri (audit del 15 dicembre 2026, ACC-2, REG-2)
        self.msg(T("{nome} - nuova password impostata.", "{nome} - new password set.").format(nome=account.name))
        if account.character != caller:
            account.msg(T("{nome} ha cambiato la tua password.", "{nome} has changed your password.").format(
                nome=caller.name))
        logger.log_sec(
            f"Password Changed: {account} (Caller: {caller}, IP: {indirizzo_sessione(self)})."
        )
        staff_evento(self, f"password cambiata per l'account {account}", account_id=account.id)  # non tradurre


class CmdPerm(MuxCommand):
    """
    imposta i permessi di un account/oggetto

    Uso:
      perm[/switch] <oggetto> [= <permesso>[,<permesso>,...]]
      perm[/switch] *<account> [= <permesso>[,<permesso>,...]]

    Switch:
      del     -  elimina il permesso indicato da <oggetto> o <account>.
      account -  imposta il permesso su un account (equivale ad
                 aggiungere * al nome)

    Questo comando imposta/rimuove singole stringhe di permesso su un
    oggetto o account. Se non viene indicato nessun permesso, elenca
    tutti i permessi su <oggetto>.
    """

    help_en = """
    set the permissions of an account/object

    Usage:
      perm[/switch] <object> [= <permission>[,<permission>,...]]
      perm[/switch] *<account> [= <permission>[,<permission>,...]]

    Switches:
      del     -  delete the given permission from <object> or <account>.
      account -  set the permission on an account (same as adding * to
                 the name)

    This command sets/clears individual permission strings on an
    object or account. If no permission is given, lists all the
    permissions on <object>.
    """

    key = "perm"
    aliases = "setperm"
    switch_options = ("del", "account")
    locks = "cmd:perm(perm) or perm(Developer)"
    help_category = "Amministrazione"

    def func(self):
        """Implementa la funzione."""

        caller = self.caller
        switches = self.switches
        lhs, rhs = self.lhs, self.rhs

        if not self.args:
            string = T("Uso: perm[/switch] oggetto [ = permesso, permesso, ...]",
                       "Usage: perm[/switch] object [ = permission, permission, ...]")
            caller.msg(string)
            return

        accountmode = "account" in self.switches or lhs.startswith("*")
        lhs = lhs.lstrip("*")

        if accountmode:
            obj = caller.search_account(lhs)
        else:
            obj = caller.search(lhs, global_search=True)
        if not obj:
            return

        if not rhs:
            if not obj.access(caller, "examine"):
                caller.msg(T("Non hai il permesso di esaminare questo oggetto.",
                             "You don't have permission to examine this object."))
                return

            string = T("Permessi su |w{nome}|n: ", "Permissions on |w{nome}|n: ").format(nome=obj.key)
            if not obj.permissions.all():
                string += T("<Nessuno>", "<None>")
            else:
                string += ", ".join(obj.permissions.all())
                if (
                    hasattr(obj, "account")
                    and hasattr(obj.account, "is_superuser")
                    and obj.account.is_superuser
                ):
                    string += T("\n(... ma questo oggetto e' attualmente controllato da un SUPERUSER! ",
                                "\n(... but this object is currently controlled by a SUPERUSER! ")
                    string += T("Tutti i controlli di accesso vengono superati automaticamente.)",
                                "All access checks are passed automatically.)")
            caller.msg(string)
            return

        locktype = "edit" if accountmode else "control"
        if not obj.access(caller, locktype):
            accountstr = T("account", "account") if accountmode else T("oggetto", "object")
            caller.msg(T("Non hai il permesso di modificare i permessi di questo {tipo}.",
                         "You don't have permission to edit the permissions of this {tipo}.").format(
                tipo=accountstr))
            return

        caller_result = []
        target_result = []
        if "del" in switches:
            for perm in self.rhslist:
                obj.permissions.remove(perm)
                if obj.permissions.get(perm):
                    caller_result.append(
                        T("\nNon e' stato possibile rimuovere il permesso {perm} da {nome}.",
                          "\nCould not remove permission {perm} from {nome}.").format(perm=perm, nome=obj.name)
                    )
                else:
                    caller_result.append(
                        T("\nPermesso {perm} rimosso da {nome} (se esisteva).",
                          "\nPermission {perm} removed from {nome} (if it existed).").format(perm=perm, nome=obj.name)
                    )
                    target_result.append(
                        T("\n{nome} ti revoca il/i permesso/i {perm}.",
                          "\n{nome} revokes your permission(s) {perm}.").format(nome=caller.name, perm=perm)
                    )
                    logger.log_sec(
                        f"Permissions Deleted: {perm}, {obj} (Caller: {caller}, IP: {indirizzo_sessione(self)})."
                    )
                    staff_evento(self, f"permesso {perm} tolto a {obj}")  # non tradurre
        else:
            permissions = obj.permissions.all()

            for perm in self.rhslist:
                if perm.lower() in PERMISSION_HIERARCHY and not obj.locks.check_lockstring(
                    caller, f"dummy:perm({perm})"
                ):
                    caller.msg(
                        T("Non puoi assegnare un permesso superiore a quello che hai tu stesso.",
                          "You cannot assign a permission higher than your own.")
                    )
                    return

                if perm in permissions:
                    caller_result.append(T("\nIl permesso '{perm}' e' gia' definito su {nome}.",
                                           "\nPermission '{perm}' is already defined on {nome}.").format(
                        perm=perm, nome=obj.name))
                else:
                    obj.permissions.add(perm)
                    plystring = T("l'Account", "the Account") if accountmode else T("l'Oggetto/Personaggio",
                                                                                     "the Object/Character")
                    caller_result.append(
                        T("\nPermesso '{perm}' assegnato a {nome} ({tipo}).",
                          "\nPermission '{perm}' given to {nome} ({tipo}).").format(
                            perm=perm, nome=obj.name, tipo=plystring)
                    )
                    target_result.append(
                        T("\n{chi} ti da' ({nome}, {tipo}) il permesso '{perm}'.",
                          "\n{chi} gives you ({nome}, {tipo}) the permission '{perm}'.").format(
                            chi=caller.name, nome=obj.name, tipo=plystring, perm=perm)
                    )
                    logger.log_sec(
                        f"Permissions Added: {perm}, {obj} (Caller: {caller}, IP: {indirizzo_sessione(self)})."
                    )
                    staff_evento(self, f"permesso {perm} dato a {obj}")  # non tradurre

        caller.msg(unisci("", caller_result).strip())
        if target_result:
            # un Testo: arriva nella lingua di chi riceve il permesso
            obj.msg(unisci("", target_result).strip())


class CmdWall(MuxCommand):
    """
    fai un annuncio a tutti

    Uso:
      wall <messaggio>

    Annuncia un messaggio a tutte le sessioni connesse, incluse quelle
    non ancora autenticate.
    """

    help_en = """
    make an announcement to everyone

    Usage:
      wall <message>

    Announces a message to all connected sessions, including those not
    yet logged in.
    """

    key = "wall"
    locks = "cmd:perm(wall) or perm(Admin)"
    help_category = "Amministrazione"

    def func(self):
        """Implementa il comando."""
        if not self.args:
            self.msg(T("Uso: wall <messaggio>", "Usage: wall <message>"))
            return
        message = T('{nome} urla "{testo}"', '{nome} shouts "{testo}"').format(nome=self.caller.name, testo=self.args)
        self.msg(T("Annuncio a tutte le sessioni connesse...", "Announcing to all connected sessions..."))
        # Non SESSION_HANDLER.announce_all(): manda direttamente al portal
        # e salterebbe ServerSession.data_out, dove il Testo bilingue si
        # rende nella lingua di ciascuna sessione (anche prima del login).
        for sessione in evennia.SESSION_HANDLER.values():
            sessione.data_out(text=message)


class CmdForce(MuxCommand):
    """
    costringe un personaggio o un PNG a eseguire un comando

    Uso:
        force <personaggio>=<stringa di comando>

    Esempio:
        force bob=get bastone
    """

    help_en = """
    force a character or an NPC to execute a command

    Usage:
        force <character>=<command string>

    Example:
        force bob=get stick
    """

    key = "force"
    locks = "cmd:perm(spawn) or perm(Builder)"
    help_category = "Costruzione"
    perm_used = "edit"

    def func(self):
        """Implementa il comando force."""
        if not self.lhs or not self.rhs:
            self.msg(T("Devi fornire un bersaglio e una stringa di comando da eseguire.",
                       "You must supply a target and a command string to execute."))
            return
        targ = self.caller.search(self.lhs)
        if not targ:
            return
        # Audit del 15 dicembre 2026 (ACC-11): stanze, uscite e oggetti non
        # hanno comandi ("force here = look" scriveva "No cmdsets found").
        if rifiuta_non_vivente(self.caller, targ, "force"):
            return
        if not targ.access(self.caller, self.perm_used):
            self.msg(T("Non hai il permesso di costringere {nome} a eseguire comandi.",
                       "You don't have permission to force {nome} to execute commands.").format(nome=N(targ)))
            return
        # Audit del 15 dicembre 2026 (ACC-1): il comando forzato gira con i
        # permessi del bersaglio. Un Builder generava con SPAWN un oggetto
        # con il permesso Developer e gli faceva eseguire "py" o "perm". Ora
        # si forza solo chi sta sotto nella gerarchia (o non ha permessi).
        if targ is not self.caller and not supera(self.account or self.caller, targ):
            self.msg(T("Non puoi costringere {nome}: ha un grado pari o superiore al tuo.",
                       "You can't force {nome}: they are of equal or higher rank.").format(nome=N(targ)))
            return
        # nel registro non finiscono password (userpassword, password)
        comando_log = self.rhs.split(None, 1)[0] + " ..." if "password" in self.rhs.lower() else self.rhs
        logger.log_sec(  # non tradurre
            f"Forced: {targ} to '{comando_log}' (Caller: {self.caller}, IP: {indirizzo_sessione(self)})."
        )
        staff_evento(self, f"force {targ.key} (#{targ.id}) = {comando_log}", bersaglio_id=targ.id)  # non tradurre
        targ.execute_cmd(self.rhs)
        self.msg(T("Hai costretto {nome} a: {comando}", "You have forced {nome} to: {comando}").format(
            nome=N(targ), comando=self.rhs))
