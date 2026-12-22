"""
Account

The Account represents the game "account" and each login has only one
Account object. An Account is what chats on default channels but has no
other in-game-world existence. Rather the Account puppets Objects (such
as Characters) in order to actually participate in the game world.


Guest

Guest accounts are simple low-level accounts that are created/deleted
on the fly and allows users to test the game without the commitment
of a full registration. Guest accounts are deactivated by default; to
activate them, add the following line to your settings file:

    GUEST_ENABLED = True

You will also need to modify the connection screen to reflect the
possibility to connect with a guest account. The setting file accepts
several more options for customizing the Guest account system.

"""

from django.conf import settings

from evennia.accounts.accounts import DefaultGuest
from evennia.contrib.rpg.character_creator.character_creator import ContribChargenAccount
from evennia.utils.utils import is_iter

from world.lingua import T, unisci

_MAX_NR_CHARACTERS = settings.MAX_NR_CHARACTERS


class Account(ContribChargenAccount):
    """
    An Account is the actual OOC player entity. It doesn't exist in the game,
    but puppets characters.

    This is the base Typeclass for all Accounts. Accounts represent
    the person playing the game and tracks account info, password
    etc. They are OOC entities without presence in-game. An Account
    can connect to a Character Object in order to "enter" the
    game.

    Account Typeclass API:

    * Available properties (only available on initiated typeclass objects)

     - key (string) - name of account
     - name (string)- wrapper for user.username
     - aliases (list of strings) - aliases to the object. Will be saved to
            database as AliasDB entries but returned as strings.
     - dbref (int, read-only) - unique #id-number. Also "id" can be used.
     - date_created (string) - time stamp of object creation
     - permissions (list of strings) - list of permission strings
     - user (User, read-only) - django User authorization object
     - obj (Object) - game object controlled by account. 'character' can also
                     be used.
     - is_superuser (bool, read-only) - if the connected user is a superuser

    * Handlers

     - locks - lock-handler: use locks.add() to add new lock strings
     - db - attribute-handler: store/retrieve database attributes on this
                              self.db.myattr=val, val=self.db.myattr
     - ndb - non-persistent attribute handler: same as db but does not
                                  create a database entry when storing data
     - scripts - script-handler. Add new scripts to object with scripts.add()
     - cmdset - cmdset-handler. Use cmdset.add() to add new cmdsets to object
     - nicks - nick-handler. New nicks with nicks.add().
     - sessions - session-handler. Use session.get() to see all sessions connected, if any
     - options - option-handler. Defaults are taken from settings.OPTIONS_ACCOUNT_DEFAULT
     - characters - handler for listing the account's playable characters

    * Helper methods (check autodocs for full updated listing)

     - msg(text=None, from_obj=None, session=None, options=None, **kwargs)
     - execute_cmd(raw_string)
     - search(searchdata, return_puppet=False, search_object=False, typeclass=None,
                      nofound_string=None, multimatch_string=None, use_nicks=True,
                      quiet=False, **kwargs)
     - is_typeclass(typeclass, exact=False)
     - swap_typeclass(new_typeclass, clean_attributes=False, no_default=True)
     - access(accessing_obj, access_type='read', default=False, no_superuser_bypass=False, **kwargs)
     - check_permstring(permstring)
     - get_cmdsets(caller, current, **kwargs)
     - get_cmdset_providers()
     - uses_screenreader(session=None)
     - get_display_name(looker, **kwargs)
     - get_extra_display_name_info(looker, **kwargs)
     - disconnect_session_from_account()
     - puppet_object(session, obj)
     - unpuppet_object(session)
     - unpuppet_all()
     - get_puppet(session)
     - get_all_puppets()
     - is_banned(**kwargs)
     - get_username_validators(validator_config=settings.AUTH_USERNAME_VALIDATORS)
     - authenticate(username, password, ip="", **kwargs)
     - normalize_username(username)
     - validate_username(username)
     - validate_password(password, account=None)
     - set_password(password, **kwargs)
     - get_character_slots()
     - get_available_character_slots()
     - create_character(*args, **kwargs)
     - create(*args, **kwargs)
     - delete(*args, **kwargs)
     - channel_msg(message, channel, senders=None, **kwargs)
     - idle_time()
     - connection_time()

    * Hook methods

     basetype_setup()
     at_account_creation()

     > note that the following hooks are also found on Objects and are
       usually handled on the character level:

     - at_init()
     - at_first_save()
     - at_access()
     - at_cmdset_get(**kwargs)
     - at_password_change(**kwargs)
     - at_first_login()
     - at_pre_login()
     - at_post_login(session=None)
     - at_failed_login(session, **kwargs)
     - at_disconnect(reason=None, **kwargs)
     - at_post_disconnect(**kwargs)
     - at_message_receive()
     - at_message_send()
     - at_server_reload()
     - at_server_shutdown()
     - at_look(target=None, session=None, **kwargs)
     - at_post_create_character(character, **kwargs)
     - at_post_add_character(char)
     - at_post_remove_character(char)
     - at_pre_channel_msg(message, channel, senders=None, **kwargs)
     - at_post_chnnel_msg(message, channel, senders=None, **kwargs)

    """

    # Localizzazione italiana dello splash OOC (Fase C, quarta tornata).
    # Sovrascriviamo sia il template sia at_look() perche' l'header, il
    # blocco sessioni e l'elenco personaggi sono costruiti come stringhe
    # dirette dentro at_look() nell'originale, non solo nel template.
    ooc_appearance_template = """
--------------------------------------------------------------------
{header}

{sessions}

  |whelp|n - altri comandi
  |wpublic <testo>|n - parla sul canale pubblico
  |wcharcreate <nome> [=descrizione]|n - crea un nuovo personaggio
  |wchardelete <nome>|n - elimina un personaggio
  |wic <nome>|n - entra in gioco come quel personaggio (|wooc|n per tornare qui)
  |wic|n - entra in gioco con l'ultimo personaggio controllato.

{characters}
{footer}
--------------------------------------------------------------------
""".strip()

    # Senza personaggi (22 dicembre 2026): la schermata piena di comandi non
    # diceva quale serviva.
    primo_accesso_template = """
--------------------------------------------------------------------
Benvenuto/a, |g{nome}|n. Non hai ancora un personaggio.

  |wgioca|n         entra subito: un investigatore pronto, ad Arkham
  |wgioca <nome>|n  lo stesso, con il nome che scegli tu
  |wcharcreate|n    crealo tu: 6 razze, 16 professioni

  |whelp|n          l'aiuto
--------------------------------------------------------------------
""".strip()

    primo_accesso_template_en = """
--------------------------------------------------------------------
Welcome, |g{nome}|n. You don't have a character yet.

  |wplay|n          jump right in: a ready-made investigator, in Arkham
  |wplay <name>|n   the same, with a name of your choice
  |wcharcreate|n    make your own: 6 races, 16 professions

  |whelp|n          the help
--------------------------------------------------------------------
""".strip()

    # Le due lingue: lo stesso splash per chi gioca in inglese.
    ooc_appearance_template_en = """
--------------------------------------------------------------------
{header}

{sessions}

  |whelp|n - more commands
  |wpublic <text>|n - talk on the public channel
  |wcharcreate <name> [=description]|n - create a new character
  |wchardelete <name>|n - delete a character
  |wic <name>|n - enter the game as that character (|wooc|n to come back here)
  |wic|n - enter the game with the last character you played.

{characters}
{footer}
--------------------------------------------------------------------
""".strip()

    def at_disconnect(self, reason=None, **kwargs):
        """Chi si scollega mentre possiede un PNG (MINDTRANSFER,
        Possessione) torna al proprio corpo, che esce dal gioco come a
        ogni logout; il PNG resta libero nella sua stanza.

        Audit del 15 dicembre 2026 (MAG-7): il PNG restava "occupato" per
        sempre (yithian_originale valorizzato, lock intestato all'account)
        e il corpo vero restava nel mondo, indifeso, a giocatore assente."""
        super().at_disconnect(reason=reason, **kwargs)
        # Il corpo originale tiene in db.mente_altrove il PNG posseduto
        # (Evennia non aggiorna _last_puppet quando si cambia corpo).
        for originale in self.characters.all():
            veicolo = originale.db.mente_altrove if originale else None
            if veicolo is None:
                continue
            if getattr(veicolo, "pk", None) and veicolo.sessions.count():
                continue
            if getattr(veicolo, "pk", None):
                veicolo.db.yithian_originale = None
                veicolo.locks.add("puppet:false()")
            originale.db.mente_altrove = None
            self.db._last_puppet = originale
            if originale.location is not None and not originale.sessions.count():
                # Audit del 15 dicembre 2026 (CMB-9): se il corpo vero sta
                # combattendo resta per il tempo di grazia, come chiunque
                # perda la linea in combattimento (world/grazia.py); al
                # rientro IC (senza argomenti) torna a questo corpo.
                from world.grazia import avvia_grazia

                if avvia_grazia(originale):
                    continue
                originale.db.prelogout_location = originale.location
                originale.location = None

    @classmethod
    def is_banned(cls, **kwargs):
        """Il controllo dei ban di Evennia (usato da CONNECT, dalla chat
        prima del login e dal login del sito) con le regole di world/ban.py:
        nomi ripuliti, indirizzi `::ffff:` del telnet dual-stack, IPv6 e
        reti, indirizzi confrontati per intero (audit del 15 dicembre
        2026, SIS-2, ACC-7, REG-9)."""
        from world.ban import e_bandito

        return e_bandito(nome=kwargs.get("username"), indirizzo=kwargs.get("ip"))

    def at_post_login(self, session=None, **kwargs):
        """WIZLOCK applicato a ogni via d'accesso.

        Analisi del 13 dicembre 2026: il controllo stava solo nel comando
        CONNECT di telnet. Restavano fuori il login automatico del client
        web (che riprende la sessione del sito) e il ramo "connect guest".
        Questo hook scatta alla fine di OGNI login, da qualunque parte
        arrivi, quindi e' il posto giusto. Il controllo in CONNECT resta:
        li' il messaggio arriva prima ancora di entrare."""
        from evennia.server.models import ServerConfig
        # Audit del 15 dicembre 2026 (SIS-2): il ban era controllato solo
        # da CONNECT; il login automatico del client web, che riprende la
        # sessione del sito, entrava anche con l'account o l'indirizzo
        # banditi. Qui vale per ogni via d'accesso, come il WIZLOCK.
        if session is not None and not self.is_superuser:
            from world.ban import e_bandito

            if e_bandito(nome=self.key, indirizzo=getattr(session, "address", None)):
                session.msg(T("|rSei stato bandito da CthulhuMUD.|n", "|rYou have been banned from CthulhuMUD.|n"))
                session.sessionhandler.disconnect(session, "ban")
                return
        if (
            session is not None
            and ServerConfig.objects.conf("wizlock", default=False)
            and not self.check_permstring("Builder")
        ):
            session.msg(T("|RIl gioco e' temporaneamente chiuso a chiunque non sia dello staff (WIZLOCK).|n",
                          "|RThe game is temporarily closed to anyone who is not staff (WIZLOCK).|n"))
            session.sessionhandler.disconnect(session, "WIZLOCK")
            return
        self._allinea_lingua(session)
        # Audit del 15 dicembre 2026 (LIN-1): la lingua dell'account vale
        # per tutto l'accesso (splash, messaggi di Evennia) e poi si
        # ripristina. Prima restava attiva anche dopo, fino al primo comando
        # di testo di un giocatore qualunque: il login automatico del client
        # web e quello via GMCP non passano dall'inputfunc `text`, e tick,
        # script e combattimento lavoravano intanto in inglese.
        from world.lingua import con_lingua, lingua_di

        with con_lingua(lingua_di(self)):
            super().at_post_login(session=session, **kwargs)
        # Audit del 15 dicembre 2026 (CMB-9): si entra fuori dal personaggio
        # (AUTO_PUPPET_ON_LOGIN = False); se il personaggio sta ancora
        # combattendo nel tempo di grazia, lo si dice e si suggerisce IC.
        from world.grazia import avviso_al_rientro

        avviso_al_rientro(self, session)

    def _allinea_lingua(self, session):
        """Le due lingue (world/lingua.py). Se la sessione ha scelto una
        lingua alla schermata d'ingresso (LANGUAGE ENGLISH, LINGUA
        ITALIANO), quella diventa la preferenza dell'account, come se
        l'avesse scelta con LANGUAGE dopo l'accesso. Chi non ha mai scelto
        resta in italiano e riceve un promemoria in tutte e due le lingue.

        Audit del 15 dicembre 2026 (LIN-8): la scelta all'ingresso e' un
        comando esplicito, quindi cambia sempre la preferenza (lo dice ora
        anche l'aiuto di LANGUAGE); chi non sceglie nulla tiene la sua.
        Anche CREATE salva la scelta, sul nuovo account."""
        from world.lingua import imposta_lingua_account

        scelta = getattr(session.ndb, "lingua", None) if session is not None else None
        if scelta:
            imposta_lingua_account(self, scelta)
        elif not self.attributes.get("lingua", default=None):
            if session is not None:
                session.msg(
                    "|wLINGUA|n: giochi in italiano. "  # non tradurre: e' gia' in tutte e due le lingue
                    "|wLANGUAGE ENGLISH|n: play in English."
                )
        else:
            imposta_lingua_account(self, self.attributes.get("lingua"))

    def at_look(self, target=None, session=None, **kwargs):
        """Versione italiana dello splash out-of-character.

        Le due lingue: lo splash si compone come Testo bilingue (T,
        unisci), quindi esce nella lingua della sessione che lo riceve
        anche quando Evennia lo chiama da solo (at_post_login)."""

        # Evennia passa al login il gestore dei personaggi (self.characters),
        # che non si scorre come una lista: senza .all() la schermata diceva
        # sempre "Non hai ancora un personaggio" (difetto trovato nel
        # collaudo delle due lingue, 14 dicembre 2026).
        if target is not None and callable(getattr(target, "all", None)) and not hasattr(target, "return_appearance"):
            target = target.all()
        if target and not is_iter(target):
            if hasattr(target, "return_appearance"):
                return target.return_appearance(self)
            else:
                return T("{bersaglio} non ha un aspetto di gioco.",
                         "{bersaglio} has no in-game appearance.").format(bersaglio=str(target))

        characters = list(tar for tar in target if tar) if target else []
        ncars = len(characters)
        sessions = self.sessions.all()
        nsess = len(sessions)

        if not nsess:
            return ""

        if not characters:
            # Chi e' appena arrivato: una scelta sola, niente elenco di comandi
            return T(self.primo_accesso_template, self.primo_accesso_template_en).format(nome=self.name)

        txt_header = T("Account |g{nome}|n (sei fuori dal personaggio, OOC)",
                       "Account |g{nome}|n (you are Out-of-Character, OOC)").format(nome=self.name)

        sess_strings = []
        for isess, sess in enumerate(sessions):
            ip_addr = sess.address[0] if isinstance(sess.address, tuple) else sess.address
            addr = f"{sess.protocol_key} ({ip_addr})"
            sess_str = (
                f"|w* {isess + 1}|n"
                if session and session.sessid == sess.sessid
                else f"  {isess + 1}"
            )
            sess_strings.append(f"{sess_str} {addr}")

        txt_sessions = T("|wSessioni connesse:|n\n", "|wConnected sessions:|n\n") + "\n".join(sess_strings)

        if not characters:
            txt_characters = T("Non hai ancora un personaggio. Usa |wcharcreate|n.",
                               "You don't have a character yet. Use |wcharcreate|n.")
        else:
            max_chars = (
                T("illimitato", "unlimited")
                if self.is_superuser or _MAX_NR_CHARACTERS is None
                else _MAX_NR_CHARACTERS
            )

            char_strings = []
            for char in characters:
                csessions = char.sessions.all()
                if csessions:
                    for sess in csessions:
                        sid = sess in sessions and sessions.index(sess) + 1
                        if sess and sid:
                            char_strings.append(
                                T(" - |G{nome}|n [{permessi}] (giocato da te nella sessione {sid})",
                                  " - |G{nome}|n [{permessi}] (played by you in session {sid})").format(
                                    nome=char.name, permessi=", ".join(char.permissions.all()), sid=sid)
                            )
                        else:
                            char_strings.append(
                                T(" - |R{nome}|n [{permessi}] (giocato da qualcun altro)",
                                  " - |R{nome}|n [{permessi}] (played by someone else)").format(
                                    nome=char.name, permessi=", ".join(char.permissions.all()))
                            )
                elif char.attributes.get("chargen_step", default=None):
                    # Audit del 15 dicembre 2026 (ACC-8): il personaggio a meta'
                    # creazione ha un nome provvisorio e non si puo' giocare.
                    char_strings.append(T(" - {nome} |y(creazione da finire: |wcharcreate|y)|n",
                                          " - {nome} |y(creation to finish: |wcharcreate|y)|n").format(nome=char.name))
                else:
                    char_strings.append(f" - {char.name} [{', '.join(char.permissions.all())}]")

            txt_characters = T(
                "Personaggio/i disponibile/i ({n}/{massimo}, |wic <nome>|n per giocare):|n\n",
                "Available character(s) ({n}/{massimo}, |wic <name>|n to play):|n\n",
            ).format(n=ncars, massimo=max_chars) + unisci("\n", char_strings)
        return T(self.ooc_appearance_template, self.ooc_appearance_template_en).format(
            header=txt_header,
            sessions=txt_sessions,
            characters=txt_characters,
            footer="",
        )


class Guest(DefaultGuest):
    """
    This class is used for guest logins. Unlike Accounts, Guests and their
    characters are deleted after disconnection.
    """

    pass
