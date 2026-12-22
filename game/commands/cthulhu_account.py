"""
Localizzazione dei comandi Account (OOC) di account.py - Fase C, terza
tornata: sono i comandi con cui ogni giocatore interagisce piu' spesso
fuori dal gioco vero e proprio (creazione/cancellazione personaggi,
entrare/uscire dal personaggio, opzioni client, password, stili).

Questi comandi vivono sull'Account, quindi self.caller e' sempre un
Account, non un Object/Character (a differenza della maggior parte dei
comandi altrove tradotti). Usano self.account per essere sicuri di
lavorare sempre sull'account anche quando invocati mentre si controlla
un personaggio.

`MuxAccountLookCommand` e' riusata cosi' com'e' da Evennia: e' solo
parsing (imposta la proprieta' `playable`), nessuna stringa rivolta al
giocatore.
"""

from codecs import lookup as codecs_lookup

from django.conf import settings

from evennia.commands.default.account import MuxAccountLookCommand
from evennia.commands.default.muxcommand import MuxCommand
from evennia.contrib.rpg.character_creator.character_creator import ContribCmdCharCreate
from evennia.utils import logger, search, utils

from commands.cthulhu_admin import indirizzo_sessione
from world.lingua import T, unisci

_MAX_NR_CHARACTERS = settings.MAX_NR_CHARACTERS
_AUTO_PUPPET_ON_LOGIN = settings.AUTO_PUPPET_ON_LOGIN


def in_combattimento(personaggio):
    """Vero se il personaggio sta combattendo (vale anche per i PNG
    impersonati dallo staff o con MINDTRANSFER).

    Revisione della tornata 7: anche chi e' attaccato e finora solo
    mancato, che non ha ancora un bersaglio suo. E' la stessa condizione
    del tempo di grazia (world.grazia.combatte): prima OOC, IC e CHARDELETE
    passavano, e il personaggio restava nel mondo a combattere da solo."""
    if personaggio is None:
        return False
    if getattr(personaggio, "in_combattimento", False):
        return True
    from world.grazia import combatte

    return combatte(personaggio)


# Audit del 15 dicembre 2026 (ACC-18): lo stesso divieto di QUIT (CMB-9)
# per OOC/UNPUPPET, IC su un altro personaggio e CHARDELETE.
MSG_IN_COMBATTIMENTO = T(
    "Non puoi lasciare il personaggio nel mezzo di un combattimento! Prova prima a fuggire (FLEE).",
    "You can't leave your character in the middle of a fight! Try to FLEE first.",
)


class CmdOOCLook(MuxAccountLookCommand):
    """
    guarda mentre sei fuori dal personaggio (OOC)

    Uso:
      look

    Guarda nello stato OOC.
    """

    help_en = """
    look while out-of-character (OOC)

    Usage:
      look

    Look around while in the OOC state.
    """

    key = "look"
    aliases = ["l", "ls"]
    locks = "cmd:all()"
    help_category = "Generale"

    account_caller = True

    def func(self):
        """implementa il comando look OOC"""

        if self.session.puppet:
            self.msg(T("Al momento non hai la possibilita' di guardarti attorno.",
                       "You are unable to look around right now."))
            return

        if _AUTO_PUPPET_ON_LOGIN and _MAX_NR_CHARACTERS == 1 and self.playable:
            self.msg(T("Sei fuori dal personaggio (OOC).\nUsa |wic|n per rientrare nel gioco.",
                       "You are out-of-character (OOC).\nUse |wic|n to get back into the game."))
            return

        self.msg(self.account.at_look(target=self.playable, session=self.session))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): i passi della
# creazione guidata sono in world/chargen_menu.py.
class CmdCharCreate(ContribCmdCharCreate):
    """
    crea un nuovo personaggio (o riprendi quello in corso)

    Uso:
      charcreate

    Ti guida passo per passo nella creazione di un nuovo personaggio
    (razza, professione, nome). Se avevi
    gia' iniziato e non hai finito, riprende da dove eri rimasto/a.
    """

    help_en = """
    create a new character (or resume the one in progress)

    Usage:
      charcreate

    Guides you step by step through the creation of a new character
    (race, profession, name). If you had already started and did not
    finish, it picks up where you left off.
    """

    # Fase K, ventesima tornata: sottoclasse invece di riusare
    # ContribCmdCharCreate direttamente solo per aggiungere il
    # controllo NEWLOCK (helps/wizlock.txt) - stesso schema di
    # "aggiungi un controllo, poi richiama super()" gia' visto altrove
    # in questo porting, invece di reimplementare la creazione (l'aver
    # duplicato/rimpiazzato questa logica in una tornata precedente
    # aveva reso l'intero chargen_menu.py IRRAGGIUNGIBILE - vedi la
    # nota nella stessa tornata che ha corretto il problema).
    def func(self):
        in_progress = any(char.db.chargen_step for char in self.account.characters)
        blocco = creazione_bloccata(self.account, in_progress)
        if blocco:
            self.msg(blocco)
            return
        super().func()


def creazione_bloccata(account, in_progress=False):
    """Il motivo per cui ora non si puo' creare un personaggio, o None. Vale
    per CHARCREATE e per «Gioca subito» (GIOCA senza un personaggio)."""
    from evennia.server.models import ServerConfig
    if (
        not in_progress
        and ServerConfig.objects.conf("newlock", default=False)
        and not account.check_permstring("Builder")
    ):
        # NEWLOCK blocca solo la creazione di personaggi DAVVERO
        # nuovi (helps/wizlock.txt) - riprendere un chargen gia'
        # iniziato non e' "creare un nuovo personaggio".
        return T("La creazione di nuovi personaggi e' temporaneamente bloccata (NEWLOCK).",
                   "The creation of new characters is temporarily locked (NEWLOCK).")
    # Analisi del 13 dicembre 2026: su un database appena creato, prima
    # di COSTRUISCIMONDO, le stanze di partenza non esistono. Il
    # personaggio nasceva allora nella START_LOCATION di Evennia, il
    # Limbo (#2), che non ha uscite: bloccato per sempre senza l'aiuto
    # dello staff. Meglio non farlo nascere affatto.
    from world.rooms_newbie import TAG_CATEGORY
    from evennia.objects.models import ObjectDB
    if not ObjectDB.objects.filter(db_tags__db_category=TAG_CATEGORY).exists():
        return T(
            "Il mondo di gioco non e' ancora stato costruito, quindi non c'e' un luogo "
            "in cui far nascere il personaggio. Avvisa lo staff (comando COSTRUISCIMONDO).",
            "The game world has not been built yet, so there is no place for the "
            "character to be born. Tell the staff (command COSTRUISCIMONDO).",
        )
    return None


class CmdCharDelete(MuxCommand):
    """
    elimina un personaggio - non si puo' annullare!

    Uso:
        chardelete <nomepersonaggio>

    Elimina permanentemente uno dei tuoi personaggi. Non si puo'
    eliminare un personaggio nel mezzo di un combattimento.
    """

    help_en = """
    delete a character - this cannot be undone!

    Usage:
        chardelete <charactername>

    Permanently deletes one of your characters. A character cannot be
    deleted in the middle of a fight.
    """

    key = "chardelete"
    locks = "cmd:pperm(Player)"
    help_category = "Generale"

    def func(self):
        """elimina il personaggio"""
        account = self.account

        if not self.args:
            self.msg(T("Uso: chardelete <nomepersonaggio>", "Usage: chardelete <charactername>"))
            return

        match = [
            char
            for char in utils.make_iter(account.characters)
            if char.key.lower() == self.args.lower()
        ]
        if not match:
            self.msg(T("Non hai nessun personaggio con questo nome da eliminare.",
                       "You have no character with that name to delete."))
            return
        elif len(match) > 1:
            self.msg(T(
                "Annullato - ci sono due personaggi con lo stesso nome. Chiedi a un admin di "
                "eliminare quello giusto.",
                "Aborted - there are two characters with the same name. Ask an admin to "
                "delete the right one.",
            ))
            return
        else:
            from evennia.utils.evmenu import get_input

            def _callback(caller, callback_prompt, result):
                if result.lower() in ("si", "s", "yes", "y") and in_combattimento(caller.ndb._char_to_delete):
                    # il combattimento puo' essere cominciato durante la domanda
                    self.msg(MSG_IN_COMBATTIMENTO)
                elif result.lower() in ("si", "s", "yes", "y"):
                    delobj = caller.ndb._char_to_delete
                    key = delobj.key
                    caller.characters.remove(delobj)
                    delobj.delete()
                    self.msg(T("Il personaggio '{nome}' e' stato eliminato permanentemente.",
                               "The character '{nome}' has been permanently deleted.").format(nome=key))
                    logger.log_sec(
                        f"Character Deleted: {key} (Caller: {account}, IP: {indirizzo_sessione(self)})."
                    )
                else:
                    self.msg(T("Eliminazione annullata.", "Deletion aborted."))
                del caller.ndb._char_to_delete

            match = match[0]
            # Audit del 15 dicembre 2026 (ACC-18): cancellare chi combatte
            # era una fuga dalla morte (come QUIT, CMB-9).
            if in_combattimento(match):
                self.msg(MSG_IN_COMBATTIMENTO)
                return
            account.ndb._char_to_delete = match

            if not match.access(account, "delete"):
                self.msg(T("Non hai il permesso di eliminare questo personaggio.",
                           "You do not have permission to delete this character."))
                return

            prompt = T(
                "|rQuesto distruggera' permanentemente '%s'. Non si puo' annullare.|n"
                " Continuare si/[no]?",
                "|rThis will permanently destroy '%s'. This cannot be undone.|n"
                " Continue yes/[no]?",
            )
            get_input(account, prompt % match.key, _callback)


class CmdIC(MuxCommand):
    """
    controlla un oggetto che hai il permesso di possedere (puppet)

    Uso:
      ic
      ic <personaggio>

    Entra in gioco (IC) come il personaggio indicato; senza nome, con
    l'ultimo che hai giocato. Se non hai ancora un personaggio te ne
    prepara subito uno, un investigatore ad Arkham: GIOCA e' tutto quello
    che serve per cominciare (GIOCA <nome> gli da' il nome che vuoi).

    Questo tentera' di farti "diventare" un oggetto diverso, ammesso che
    tu ne abbia il diritto. Nota che e' l'ACCOUNT a possedere i
    personaggi/oggetti, ed e' lui ad aver bisogno del permesso corretto!

    Non puoi diventare un oggetto gia' controllato da un altro account,
    ne' un personaggio di cui non hai finito la creazione (CHARCREATE la
    riprende). Non puoi cambiare personaggio nel mezzo di un
    combattimento: prima FLEE.
    In linea di principio <personaggio> puo' essere qualsiasi oggetto di
    gioco, purche' tu come account abbia il diritto di possederlo.
    """

    help_en = """
    control an object you have permission to puppet

    Usage:
      ic
      ic <character>

    Go in-character (IC) as the given character; with no name, as the last
    one you played. If you have no character yet, one is made ready for you
    at once, an investigator in Arkham: PLAY is all you need to begin
    (PLAY <name> gives them the name you like).

    This will attempt to "become" a different object, assuming you have
    the right to do so. Note that it's the ACCOUNT that puppets
    characters/objects, and it is the account that needs the correct
    permission!

    You cannot become an object that is already controlled by another
    account, nor a character whose creation you have not finished
    (CHARCREATE resumes it). You cannot switch character in the middle
    of a fight: FLEE first. In principle <character> can be any in-game object, as long
    as you, as an account, have the right to puppet it.
    """

    key = "ic"
    locks = "cmd:all()"
    aliases = ["puppet", "play"]
    help_category = "Generale"

    account_caller = True

    def func(self):
        """Metodo principale di possesso (puppet)."""
        account = self.account
        session = self.session

        new_character = None
        character_candidates = []

        pronti = [p for p in account.characters.all()
                  if p and not p.attributes.get("chargen_step", default=None)]
        a_meta = [p for p in account.characters.all() if p and p not in pronti]
        nome = self.args.strip()
        if (not pronti and session is not None and not session.puppet
                and not account.check_permstring("Builder")
                and not any(p.key.lower() == nome.lower() for p in a_meta)):
            self._gioca_subito(nome, bool(a_meta))
            return

        if not self.args:
            character_candidates = [account.db._last_puppet] if account.db._last_puppet else []
            if not character_candidates and len(pronti) == 1:
                character_candidates = pronti
            if not character_candidates:
                self.msg(T("Uso: ic <personaggio>", "Usage: ic <character>"))
                return
        else:
            if playables := account.characters:
                character_candidates.extend(
                    utils.make_iter(
                        account.search(
                            self.args,
                            candidates=playables,
                            search_object=True,
                            quiet=True,
                        )
                    )
                )

            if account.locks.check_lockstring(account, "perm(Builder)"):
                if session.puppet:
                    character_candidates = [
                        char
                        for char in session.puppet.search(self.args, quiet=True)
                        if char.access(account, "puppet")
                    ]
                if not character_candidates:
                    character_candidates.extend(
                        [
                            char
                            for char in search.object_search(self.args)
                            if char.access(account, "puppet")
                        ]
                    )

        if not character_candidates:
            self.msg(T("Non e' una scelta di personaggio valida.", "That is not a valid character choice."))
            return
        if len(character_candidates) > 1:
            self.msg(
                T("Piu' bersagli con lo stesso nome:\n %s", "Multiple targets with the same name:\n %s")
                % ", ".join("%s(#%s)" % (obj.key, obj.id) for obj in character_candidates)
            )
            return
        else:
            new_character = character_candidates[0]

        # Audit del 15 dicembre 2026 (ACC-8): il contrib crea il personaggio
        # al primo passo del menu, con un nome casuale. Con IC ci si entrava
        # a meta' creazione: niente razza, professione e attributi, nel Limbo.
        if new_character.attributes.get("chargen_step", default=None):
            self.msg(T("|w{nome}|n non e' ancora finito: scrivi |wcharcreate|n per completarne la creazione.",
                       "|w{nome}|n is not finished yet: type |wcharcreate|n to complete its creation.").format(
                nome=new_character.key))
            return
        # Audit del 15 dicembre 2026 (ACC-18): passare a un altro personaggio
        # lasciava quello in combattimento, come QUIT (CMB-9).
        attuale = session.puppet if session else None
        if attuale is not None and attuale != new_character and in_combattimento(attuale):
            self.msg(MSG_IN_COMBATTIMENTO)
            return

        try:
            account.puppet_object(session, new_character)
            account.db._last_puppet = new_character
            logger.log_sec(
                f"Puppet Success: (Caller: {account}, Target: {new_character}, IP:"
                f" {indirizzo_sessione(self)})."
            )
        except RuntimeError as exc:
            self.msg(T("|rNon puoi diventare |C{nome}|n: {errore}",
                       "|rYou cannot become |C{nome}|n: {errore}").format(nome=new_character.name, errore=exc))
            logger.log_sec(
                f"Puppet Failed: %s (Caller: {account}, Target: {new_character}, IP:"
                f" {indirizzo_sessione(self)})."
            )

    def _gioca_subito(self, nome, in_corso):
        """Nessun personaggio pronto: se ne crea uno (world/gioca_subito.py)."""
        from world.gioca_subito import crea

        blocco = creazione_bloccata(self.account, in_corso)
        if blocco:
            self.msg(blocco)
            return
        personaggio, errore = crea(self.account, self.session, nome or None)
        if personaggio is None:
            self.msg(errore)
            return
        from world.professions_newbie import NEWBIE_PROFESSIONS

        prof = NEWBIE_PROFESSIONS[personaggio.db.active_profession]
        self.msg(T("|wSei {nome}|n, {professione} alla Miskatonic University di Arkham. "
                   "(|wSCHEDA|n dice chi sei.)",
                   "|wYou are {nome}|n, {professione} at Miskatonic University in Arkham. "
                   "(|wSCORE|n tells who you are.)").format(
            nome=personaggio.key,
            professione=prof["nome_f"] if personaggio.db.genere == "f" else prof["nome_m"]))
        self.account.puppet_object(self.session, personaggio)
        self.account.db._last_puppet = personaggio


class CmdOOC(MuxAccountLookCommand):
    """
    smetti di possedere il personaggio e torna OOC

    Uso:
      ooc

    Esci dal personaggio, andando fuori dal personaggio (OOC).

    Questo ti fara' lasciare il tuo personaggio attuale, mettendoti in
    uno stato OOC incorporeo. Non si puo' uscire nel mezzo di un
    combattimento: prima FLEE.
    """

    help_en = """
    stop puppeting and go OOC

    Usage:
      ooc

    Go out-of-character (OOC).

    This will leave your current character and put you in an incorporeal
    OOC state. You cannot leave in the middle of a fight: FLEE first.
    """

    key = "ooc"
    locks = "cmd:pperm(Player)"
    aliases = "unpuppet"
    help_category = "Generale"

    account_caller = True

    def func(self):
        """Implementa la funzione."""

        account = self.account
        session = self.session

        old_char = account.get_puppet(session)
        if not old_char:
            string = T("Sei gia' fuori dal personaggio (OOC).", "You are already out-of-character (OOC).")
            self.msg(string)
            return
        # Audit del 15 dicembre 2026 (ACC-18): come QUIT (CMB-9), uscire dal
        # personaggio toglieva il corpo dal combattimento senza costi.
        if in_combattimento(old_char):
            self.msg(MSG_IN_COMBATTIMENTO)
            return

        account.db._last_puppet = old_char

        try:
            account.unpuppet_object(session)
            self.msg(T("\n|GSei uscito dal personaggio (OOC).|n\n", "\n|GYou go out-of-character (OOC).|n\n"))

            if _AUTO_PUPPET_ON_LOGIN and _MAX_NR_CHARACTERS == 1 and self.playable:
                self.msg(T("Sei fuori dal personaggio (OOC).\nUsa |wic|n per rientrare nel gioco.",
                           "You are out-of-character (OOC).\nUse |wic|n to get back into the game."))
                return

            self.msg(account.at_look(target=self.playable, session=session))

        except RuntimeError as exc:
            self.msg(T("|rImpossibile uscire da |c{nome}|n: {errore}",
                       "|rCould not unpuppet from |c{nome}|n: {errore}").format(nome=old_char, errore=exc))


class CmdSessions(MuxCommand):
    """
    controlla le tue sessioni connesse

    Uso:
      sessions

    Elenca le sessioni attualmente connesse al tuo account.
    """

    help_en = """
    check your connected sessions

    Usage:
      sessions

    Lists the sessions currently connected to your account.
    """

    key = "sessions"
    locks = "cmd:all()"
    help_category = "Generale"

    account_caller = True

    def func(self):
        """Implementa la funzione."""
        account = self.account
        sessions = account.sessions.all()
        table = self.styled_table(
            "|wsessid", T("|wprotocollo", "|wprotocol"), "|whost",  # non tradurre: sessid e host uguali nelle due lingue
            T("|wpuppet/personaggio", "|wpuppet/character"), T("|wposizione", "|wlocation"),
        )
        for sess in sorted(sessions, key=lambda x: x.sessid):
            char = account.get_puppet(sess)
            table.add_row(
                str(sess.sessid),
                str(sess.protocol_key),
                isinstance(sess.address, tuple) and sess.address[0] or sess.address,
                char and str(char) or T("Nessuno", "None"),
                char and str(char.location) or T("N/D", "N/A"),
            )
            self.msg(T("|wLe tue sessioni attuali:|n\n{tabella}",
                       "|wYour current sessions:|n\n{tabella}").format(tabella=str(table)))


class CmdOption(MuxCommand):
    """
    imposta un'opzione dell'account

    Uso:
      option[/save] [nome = valore]

    Switch:
      save - salva le impostazioni attuali per i prossimi login.
      clear - cancella le opzioni salvate.

    Questo comando permette di vedere e impostare le opzioni
    dell'interfaccia client. Nota che le opzioni salvate potrebbero non
    essere utilizzabili se in seguito ti connetti con un client dalle
    capacita' diverse.
    """

    help_en = """
    set an account option

    Usage:
      option[/save] [name = value]

    Switches:
      save - save the current settings for later logins.
      clear - clear the saved options.

    This command allows you to view and set client interface options.
    Note that saved options may not be usable if you later connect with
    a client with different capabilities.
    """

    key = "option"
    aliases = "options"
    switch_options = ("save", "clear")
    locks = "cmd:all()"

    account_caller = True

    def func(self):
        """Implementa il comando."""
        if self.session is None:
            return

        flags = self.session.protocol_flags

        if not self.args:
            if "save" in self.switches:
                self.caller.db._saved_protocol_flags = flags
                self.msg(T("|gTutte le opzioni sono state salvate. Usa option/clear per rimuoverle.|n",
                           "|gAll options have been saved. Use option/clear to remove them.|n"))
            if "clear" in self.switches:
                self.caller.db._saved_protocol_flags = {}
                self.msg(T("|gTutte le opzioni salvate sono state cancellate.",
                           "|gAll saved options have been cleared."))

            options = dict(flags)
            saved_options = dict(self.caller.attributes.get("_saved_protocol_flags", default={}))

            if "SCREENWIDTH" in options:
                if len(options["SCREENWIDTH"]) == 1:
                    options["SCREENWIDTH"] = options["SCREENWIDTH"][0]
                else:
                    options["SCREENWIDTH"] = "  \n".join(
                        "%s : %s" % (screenid, size)
                        for screenid, size in options["SCREENWIDTH"].items()
                    )
            if "SCREENHEIGHT" in options:
                if len(options["SCREENHEIGHT"]) == 1:
                    options["SCREENHEIGHT"] = options["SCREENHEIGHT"][0]
                else:
                    options["SCREENHEIGHT"] = "  \n".join(
                        "%s : %s" % (screenid, size)
                        for screenid, size in options["SCREENHEIGHT"].items()
                    )
            options.pop("TTYPE", None)

            header = (
                (T("Nome", "Name"), T("Valore", "Value"), T("Salvata", "Saved"))
                if saved_options
                else (T("Nome", "Name"), T("Valore", "Value"))
            )
            table = self.styled_table(*header)
            for key in sorted(options):
                row = [key, options[key]]
                if saved_options:
                    saved = T(" |YSi|n", " |YYes|n") if key in saved_options else ""
                    changed = (
                        "|y*|n" if key in saved_options and flags[key] != saved_options[key] else ""
                    )
                    row.append("%s%s" % (saved, changed))
                table.add_row(*row)
            self.msg(T("|wImpostazioni client ({protocollo}):|n\n{tabella}|n",
                       "|wClient settings ({protocollo}):|n\n{tabella}|n").format(
                protocollo=self.session.protocol_key, tabella=str(table)))

            return

        if not self.rhs:
            self.msg(T("Uso: option [nome = [valore]]", "Usage: option [name = [value]]"))
            return

        def validate_encoding(new_encoding):
            try:
                codecs_lookup(new_encoding)
            except LookupError:
                raise RuntimeError(T("La codifica '|w{codifica}|n' non e' valida. ",
                                     "The encoding '|w{codifica}|n' is invalid. ").format(codifica=new_encoding))
            return val

        def validate_size(new_size):
            return {0: int(new_size)}

        def validate_bool(new_bool):
            return True if new_bool.lower() in ("true", "on", "1") else False

        def update(new_name, new_val, validator):
            try:
                old_val = flags.get(new_name, False)
                new_val = validator(new_val)
                if old_val == new_val:
                    self.msg(T("L'opzione |w{nome}|n e' rimasta '|w{vecchio}|n'.",
                               "Option |w{nome}|n was kept as '|w{vecchio}|n'.").format(
                        nome=new_name, vecchio=old_val))
                else:
                    flags[new_name] = new_val

                    if new_name in ["SCREENWIDTH", "SCREENHEIGHT"]:
                        flags["AUTORESIZE"] = False

                    self.msg(T(
                        "L'opzione |w{nome}|n e' cambiata da '|w{vecchio}|n' a '|w{nuovo}|n'.",
                        "Option |w{nome}|n was changed from '|w{vecchio}|n' to '|w{nuovo}|n'.",
                    ).format(nome=new_name, vecchio=old_val, nuovo=new_val))
                return {new_name: new_val}
            except Exception as err:
                self.msg(T("|rImpossibile impostare l'opzione |w{nome}|r:|n {errore}",
                           "|rCould not set option |w{nome}|r:|n {errore}").format(nome=new_name, errore=err))
                return False

        validators = {
            "ANSI": validate_bool,
            "CLIENTNAME": utils.to_str,
            "ENCODING": validate_encoding,
            "MCCP": validate_bool,
            "NOGOAHEAD": validate_bool,
            "NOPROMPTGOAHEAD": validate_bool,
            "MXP": validate_bool,
            "NOCOLOR": validate_bool,
            "NOPKEEPALIVE": validate_bool,
            "OOB": validate_bool,
            "RAW": validate_bool,
            "SCREENHEIGHT": validate_size,
            "SCREENWIDTH": validate_size,
            "AUTORESIZE": validate_bool,
            "SCREENREADER": validate_bool,
            "TERM": utils.to_str,
            "UTF-8": validate_bool,
            "XTERM256": validate_bool,
            "INPUTDEBUG": validate_bool,
            "FORCEDENDLINE": validate_bool,
            "LOCALECHO": validate_bool,
            "TRUECOLOR": validate_bool,
            "ISTYPING": validate_bool,
        }

        name = self.lhs.upper()
        val = self.rhs.strip()
        optiondict = False
        if val and name in validators:
            optiondict = update(name, val, validators[name])
        else:
            self.msg(T("|rNessuna opzione chiamata '|w%s|r'.", "|rNo option named '|w%s|r'.") % name)
        if optiondict:
            if "save" in self.switches:
                saved_options = self.account.attributes.get("_saved_protocol_flags", default={})
                saved_options.update(optiondict)
                self.account.attributes.add("_saved_protocol_flags", saved_options)
                for key in optiondict:
                    self.msg(T("|gOpzione {chiave} salvata.|n", "|gSaved option {chiave}.|n").format(chiave=key))
            if "clear" in self.switches:
                for key in optiondict:
                    self.account.attributes.get("_saved_protocol_flags", {}).pop(key, None)
                    self.msg(T("|g{chiave} rimossa dai salvataggi.", "|gCleared saved {chiave}.").format(chiave=key))
            self.session.update_flags(**optiondict)


class CmdPassword(MuxCommand):
    """
    cambia la tua password

    Uso:
      password <vecchia password> = <nuova password>

    Cambia la tua password. Assicurati di sceglierne una sicura.
    """

    help_en = """
    change your password

    Usage:
      password <old password> = <new password>

    Changes your password. Make sure to pick a safe one.
    """

    key = "password"
    locks = "cmd:pperm(Player)"

    account_caller = True

    def func(self):
        """funzione hook."""

        account = self.account
        if not self.rhs:
            self.msg(T("Uso: password <vecchiapass> = <nuovapass>", "Usage: password <oldpass> = <newpass>"))
            return
        oldpass = self.lhslist[0]
        newpass = self.rhslist[0]

        validated, error = account.validate_password(newpass)

        if not account.check_password(oldpass):
            self.msg(T("La vecchia password indicata non e' corretta.", "The specified old password isn't correct."))
        elif not validated:
            errors = [e for suberror in error.messages for e in error.messages]
            string = "\n".join(errors)
            self.msg(string)
        else:
            account.set_password(newpass)
            account.save()
            self.msg(T("Password cambiata.", "Password changed."))
            logger.log_sec(
                f"Password Changed: {account} (Caller: {account}, IP: {indirizzo_sessione(self)})."
            )


class CmdColorTest(MuxCommand):
    """
    verifica quali colori supporta il tuo client

    Uso:
      color ansi | xterm256 | truecolor

    Stampa una mappa colori insieme ai codici colore interni al mud da
    usare per produrli. Verifica anche cosa e' supportato dal tuo
    client. Le scelte sono: ansi a 16 colori (supportato dalla
    maggior parte dei mud), lo standard xterm256 a 256 colori, oppure
    truecolor. Non viene fatto nessun controllo per determinare se il
    tuo client supporta i colori - in caso contrario vedrai caratteri
    senza senso.
    """

    help_en = """
    test which colors your client supports

    Usage:
      color ansi | xterm256 | truecolor

    Prints a color map along with the in-mud color codes to use to
    produce them. It also tests what is supported by your client. The
    choices are 16-color ansi (supported by most muds), the 256-color
    xterm256 standard, or truecolor. No checking is done to determine
    whether your client supports color - if not, you will see garbled
    characters.
    """

    key = "color"
    locks = "cmd:all()"
    help_category = "Generale"

    account_caller = True

    slice_bright_fg = slice(13, 21)
    slice_dark_fg = slice(21, 29)
    slice_dark_bg = slice(-8, None)
    slice_bright_bg = slice(None, None)

    def table_format(self, table):
        """Metodo di supporto per formattare le tabelle ansi/xterm256."""
        if not table:
            return [[]]

        extra_space = 1
        max_widths = [max([len(str(val)) for val in col]) for col in table]
        ftable = []
        for irow in range(len(table[0])):
            ftable.append(
                [
                    str(col[irow]).ljust(max_widths[icol]) + " " * extra_space
                    for icol, col in enumerate(table)
                ]
            )
        return ftable

    def make_hex_color_from_column(self, column_number, count):
        r = 255 - column_number * 255 / count
        g = column_number * 510 / count
        b = column_number * 255 / count

        if g > 255:
            g = 510 - g

        return (
            f"#{hex(round(r))[2:].zfill(2)}{hex(round(g))[2:].zfill(2)}{hex(round(b))[2:].zfill(2)}"
        )

    def func(self):
        """Mostra le tabelle colore."""

        if self.args.startswith("a"):
            from evennia.utils import ansi

            ap = ansi.ANSI_PARSER
            bright_fg = [
                "%s%s|n" % (code, code.replace("|", "||"))
                for code, _ in ap.ansi_map[self.slice_bright_fg]
            ]
            dark_fg = [
                "%s%s|n" % (code, code.replace("|", "||"))
                for code, _ in ap.ansi_map[self.slice_dark_fg]
            ]
            dark_bg = [
                "%s%s|n" % (code.replace("\\", ""), code.replace("|", "||").replace("\\", ""))
                for code, _ in ap.ansi_map[self.slice_dark_bg]
            ]
            bright_bg = [
                "%s%s|n" % (code.replace("\\", ""), code.replace("|", "||").replace("\\", ""))
                for code, _ in ap.ansi_xterm256_bright_bg_map[self.slice_bright_bg]
            ]
            dark_fg.extend(["" for _ in range(len(bright_fg) - len(dark_fg))])
            table = utils.format_table([bright_fg, dark_fg, bright_bg, dark_bg])
            string = str(T("Colori ANSI:", "ANSI colors:"))
            for row in table:
                string += "\n " + " ".join(row)
            self.msg(string)
            self.msg(T(
                "||X : nero. ||/ : a capo, ||- : tab, ||_ : spazio, ||* : inverti, ||u :"
                " sottolineato\n"
                "Per combinare sfondo e primo piano, aggiungi il marcatore di sfondo per ultimo,"
                " es. ||r||[B.\n"
                "Nota: gli sfondi vivaci come ||[r richiedono che il tuo client gestisca i colori"
                " Xterm256.",
                "||X : black. ||/ : line break, ||- : tab, ||_ : space, ||* : invert, ||u :"
                " underline\n"
                "To combine background and foreground, add the background marker last,"
                " e.g. ||r||[B.\n"
                "Note: bright backgrounds like ||[r require your client to handle Xterm256"
                " colors.",
            ))

        elif self.args.startswith("x"):
            table = [[], [], [], [], [], [], [], [], [], [], [], []]
            for ir in range(6):
                for ig in range(6):
                    for ib in range(6):
                        table[ir].append("|%i%i%i%s|n" % (ir, ig, ib, "||%i%i%i" % (ir, ig, ib)))
                        table[6 + ir].append(
                            "|%i%i%i|[%i%i%i%s|n"
                            % (5 - ir, 5 - ig, 5 - ib, ir, ig, ib, "||[%i%i%i" % (ir, ig, ib))
                        )
            table = self.table_format(table)
            string = str(T(
                "Colori Xterm256 (se non vedi tutte le sfumature, il tuo client potrebbe non"
                " segnalare di gestire xterm256):",
                "Xterm256 colors (if not all hues show, your client might not report that it"
                " can handle xterm256):",
            ))
            string += "\n" + "\n".join("".join(row) for row in table)
            table = [[], [], [], [], [], [], [], [], [], [], [], []]
            for ibatch in range(4):
                for igray in range(6):
                    letter = chr(97 + (ibatch * 6 + igray))
                    inverse = chr(122 - (ibatch * 6 + igray))
                    table[0 + igray].append("|=%s%s |n" % (letter, "||=%s" % letter))
                    table[6 + igray].append("|=%s|[=%s%s |n" % (inverse, letter, "||[=%s" % letter))
            for igray in range(6):
                if igray < 2:
                    letter = chr(121 + igray)
                    inverse = chr(98 - igray)
                    fg = "|=%s%s |n" % (letter, "||=%s" % letter)
                    bg = "|=%s|[=%s%s |n" % (inverse, letter, "||[=%s" % letter)
                else:
                    fg, bg = " ", " "
                table[0 + igray].append(fg)
                table[6 + igray].append(bg)
            table = self.table_format(table)
            string += "\n" + "\n".join("".join(row) for row in table)
            self.msg(string)

        elif self.args.startswith("t"):
            string = str(T(
                "\n"
                "Truecolor (se non vedi una transizione arcobaleno fluida, il tuo client potrebbe"
                " non segnalare di gestire il truecolor): \n",
                "\n"
                "Truecolor (if you don't see a smooth rainbow transition, your client might"
                " not report that it can handle truecolor): \n",
            ))
            display_width = self.client_width()
            num_colors = display_width * 1
            color_block = [
                f"|[{self.make_hex_color_from_column(i, num_colors)} " for i in range(num_colors)
            ]
            color_block = [
                "".join(color_block[iline : iline + display_width])
                for iline in range(0, num_colors, display_width)
            ]
            string += "\n".join(color_block)

            string += str(T(
                "\n|nfg: |#FF0000||#FF0000|n (|#F00||#F00|n) fino a |#0000FF||#0000FF|n"
                " (|#00F||#00F|n)"
                "\n|nbg: |[#FF0000||[#FF0000|n (|[#F00||[#F00|n) fino a"
                " |n|[#0000FF||[#0000FF |n(|[#00F||[#00F|n)",
                "\n|nfg: |#FF0000||#FF0000|n (|#F00||#F00|n) to |#0000FF||#0000FF|n"
                " (|#00F||#00F|n)"
                "\n|nbg: |[#FF0000||[#FF0000|n (|[#F00||[#F00|n) to"
                " |n|[#0000FF||[#0000FF |n(|[#00F||[#00F|n)",
            ))

            self.msg(string)

        else:
            self.msg(T("Uso: color ansi || xterm256 || truecolor", "Usage: color ansi || xterm256 || truecolor"))


class CmdQuell(MuxCommand):
    """
    usa i permessi del personaggio invece di quelli dell'account

    Uso:
      quell
      unquell

    Normalmente, quando possiedi (puppet) un Personaggio/Oggetto, viene
    usato il livello di permesso dell'Account per determinare l'accesso.
    Questo comando passa il sistema di lock a usare invece i permessi
    dell'oggetto posseduto. E' utile soprattutto per fare test.
    Il quelling dei permessi gerarchici funziona solo verso il basso,
    quindi un Account non puo' usare un Personaggio con permessi
    superiori per elevare il proprio livello di permesso.
    Usa il comando unquell per tornare al funzionamento normale.
    """

    help_en = """
    use character's permissions instead of account's

    Usage:
      quell
      unquell

    Normally the permission level of the Account is used when puppeting a
    Character/Object to determine access. This command will switch the
    lock system to make use of the puppeted Object's permissions instead.
    This is useful mainly for testing.
    Hierarchical permission quelling only works downwards, thus an Account
    cannot use a higher-permission Character to escalate their permission
    level.
    Use the unquell command to revert back to normal operation.
    """

    key = "quell"
    aliases = ["unquell"]
    locks = "cmd:pperm(Player)"
    help_category = "Generale"

    account_caller = True

    def _recache_locks(self, account):
        """Metodo di supporto per azzerare la cache dei lock su un oggetto gia' posseduto."""
        if self.session:
            char = self.session.puppet
            if char:
                char.locks.reset()
        account.locks.reset()

    def func(self):
        """Esegue il comando."""
        account = self.account
        permstr = (
            account.is_superuser and "(superuser)" or "(%s)" % ", ".join(account.permissions.all())  # non tradurre
        )
        if self.cmdstring in ("unquell", "unquell"):
            if not account.attributes.get("_quell"):
                self.msg(T("Stai gia' usando i normali permessi dell'Account {permessi}.",
                           "Already using normal Account permissions {permessi}.").format(permessi=permstr))
            else:
                account.attributes.remove("_quell")
                self.msg(T("Permessi dell'Account {permessi} ripristinati.",
                           "Account permissions {permessi} restored.").format(permessi=permstr))
        else:
            if account.attributes.get("_quell"):
                self.msg(T("Stai gia' facendo il quelling dei permessi dell'Account {permessi}.",
                           "Already quelling Account {permessi} permissions.").format(permessi=permstr))
                return
            account.attributes.add("_quell", True)
            puppet = self.session.puppet if self.session else None
            if puppet:
                cpermstr = "(%s)" % ", ".join(puppet.permissions.all())
                cpermstr = T(
                    "Quelling ai permessi del puppet attuale {permessi_puppet}."
                    "\n(Nota: se questi sono superiori ai permessi dell'Account {permessi},"
                    " verra' usato il piu' basso dei due.)"
                    "\nUsa unquell per tornare all'uso normale dei permessi.",
                    "Quelling to current puppet's permissions {permessi_puppet}."
                    "\n(Note: If this is higher than Account permissions {permessi},"
                    " the lowest of the two will be used.)"
                    "\nUse unquell to return to normal permission usage.",
                ).format(permessi_puppet=cpermstr, permessi=permstr)
                self.msg(cpermstr)
            else:
                self.msg(T(
                    "Quelling dei permessi dell'Account {permessi}. Usa unquell per riaverli.",
                    "Quelling Account permissions {permessi}. Use unquell to get them back.",
                ).format(permessi=permstr))
        self._recache_locks(account)


class CmdStyle(MuxCommand):
    """
    opzioni di stile in gioco

    Uso:
      style
      style <opzione> = <valore>

    Configura lo stile di elementi visivi in gioco come i bordi delle
    tabelle, le voci di help, ecc. Usa senza argomenti per vedere tutte
    le opzioni disponibili.
    """

    help_en = """
    in-game style options

    Usage:
      style
      style <option> = <value>

    Configure stylings for in-game display elements like table borders,
    help entries etc. Use without arguments to see all available options.
    """

    key = "style"
    switch_options = ["clear"]

    def func(self):
        if not self.args:
            self.list_styles()
            return
        self.set()

    def list_styles(self):
        table = self.styled_table(
            T("Opzione", "Option"), T("Descrizione", "Description"), T("Tipo", "Type"),
            T("Valore", "Value"), width=78,
        )
        for op_key in self.account.options.options_dict.keys():
            op_found = self.account.options.get(op_key, return_obj=True)
            table.add_row(
                op_key, op_found.description, op_found.__class__.__name__, op_found.display()
            )
        self.msg(str(table))

    def set(self):
        try:
            result = self.account.options.set(self.lhs, self.rhs)
        except ValueError as e:
            self.msg(str(e))
            return
        self.msg(T("Stile {chiave} impostato a {valore}", "Style {chiave} set to {valore}").format(
            chiave=result.key, valore=result.display()))
