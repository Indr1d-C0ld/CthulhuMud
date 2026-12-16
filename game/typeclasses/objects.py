"""
Object

The Object is the class for general items in the game world.

Use the ObjectParent class to implement common features for *all* entities
with a location in the game world (like Characters, Rooms, Exits).

"""

import re
import string

from evennia.objects.objects import DefaultObject
from evennia.objects.objects import _MSG_CONTENTS_PARSER
from evennia.utils.utils import is_iter, make_iter

from world.lingua import desc_per, lingua_di, rendi


class _FormattatoreSicuro(string.Formatter):
    """Le sostituzioni {chiave} dei messaggi di stanza, senza i rischi di
    str.format_map quando nel testo c'e' qualcosa scritto da un giocatore.

    Audit del 15 dicembre 2026 (ACC-3, CMB-18): POSE ed EMOTE passavano il
    testo del giocatore come stringa di formato. `pose {you:>50000000}`
    fermava l'intero gioco per 13-14 secondi e gonfiava la memoria del
    Portal di centinaia di MB; `pose {boom}` dava KeyError, `emote fa {`
    ValueError. Qui:
    - larghezze e precisioni oltre LARGHEZZA_MASSIMA non si applicano;
    - niente accesso ad attributi o indici (`{you.__class__}`, `{you[0]}`);
    - chiavi assenti e graffe spaiate lasciano il testo com'e'.
    """

    LARGHEZZA_MASSIMA = 200
    _NUMERI = re.compile(r"\d+")

    def get_field(self, field_name, args, kwargs):
        if "." in field_name or "[" in field_name:
            raise KeyError(field_name)
        return super().get_field(field_name, args, kwargs)

    def format_field(self, value, format_spec):
        if any(int(n) > self.LARGHEZZA_MASSIMA for n in self._NUMERI.findall(format_spec or "")):
            raise ValueError("format_spec")
        return super().format_field(value, format_spec)

    def sostituisci(self, testo, valori):
        if "{" not in testo and "}" not in testo:
            return testo
        try:
            return self.vformat(testo, (), valori)
        except (KeyError, IndexError, ValueError, TypeError, AttributeError):
            return testo


_FORMATTATORE = _FormattatoreSicuro()


class ObjectParent:
    """
    This is a mixin that can be used to override *all* entities inheriting at
    some distance from DefaultObject (Objects, Exits, Characters and Rooms).

    Just add any method that exists on `DefaultObject` to this class. If one
    of the derived classes has itself defined that same hook already, that will
    take precedence.

    """

    # ------------------------------------------------- le due lingue
    # (world/lingua.py). Ogni oggetto del mondo puo' avere un nome e una
    # descrizione in inglese (db.nome_en, db.desc_en, vedi
    # world.lingua.imposta_inglese): chi gioca in inglese vede quelli.

    def get_display_name(self, looker=None, **kwargs):
        nome = super().get_display_name(looker, **kwargs)
        if looker is not None and lingua_di(looker) == "en":
            nome_en = self.attributes.get("nome_en", default=None)
            if nome_en and self.key and self.key in nome:
                nome = nome.replace(self.key, nome_en, 1)
        return nome

    def return_appearance(self, looker, **kwargs):
        """L'aspetto di qualunque cosa si compone nella lingua di chi
        guarda, anche quando non lo chiede un comando (il risveglio dopo
        la morte, un teletrasporto, un tick): fuori dai comandi la lingua
        attiva sarebbe l'italiano."""
        from world.lingua import con_lingua

        with con_lingua(lingua_di(looker)):
            return super().return_appearance(looker, **kwargs)

    def get_display_desc(self, looker, **kwargs):
        desc = desc_per(self, lingua_di(looker))
        return desc or self.default_description

    def msg_contents(self, text=None, exclude=None, from_obj=None, mapping=None,
                     raise_funcparse_errors=False, **kwargs):
        """Come quello di Evennia, ma ogni destinatario riceve il
        messaggio nella sua lingua: un Testo bilingue (world.lingua.T)
        nel messaggio o nei valori di `mapping` si rende destinatario per
        destinatario, PRIMA delle sostituzioni ($You(), {nome})."""
        is_outcmd = text and is_iter(text)
        inmessage = text[0] if is_outcmd else text
        outkwargs = text[1] if is_outcmd and len(text) > 1 else {}
        mapping = mapping or {}
        you = from_obj or self

        if "you" not in mapping:
            mapping["you"] = you

        contents = self.contents
        if exclude:
            exclude = make_iter(exclude)
            contents = [obj for obj in contents if obj not in exclude]

        for receiver in contents:
            lingua = lingua_di(receiver)
            messaggio = rendi(inmessage, lingua)
            outmessage = _MSG_CONTENTS_PARSER.parse(
                messaggio,
                raise_errors=raise_funcparse_errors,
                return_string=True,
                caller=you,
                receiver=receiver,
                mapping=mapping,
            )
            outmessage = _FORMATTATORE.sostituisci(
                outmessage,
                {
                    key: (
                        obj.get_display_name(looker=receiver)
                        if hasattr(obj, "get_display_name")
                        else rendi(obj, lingua)
                    )
                    for key, obj in mapping.items()
                },
            )
            receiver.msg(text=(outmessage, rendi(outkwargs, lingua)), from_obj=from_obj, **kwargs)

    def get_numbered_name(self, count, looker, **kwargs):
        """
        Evennia usa di serie la libreria inglese `inflect` per anteporre
        "a"/"an" e per pluralizzare (es. "an apple", "three apples"): non e'
        traducibile via gettext perche' non passa da stringhe di sistema, e
        l'inglese non ha comunque il genere che servirebbe in italiano
        ("un pugnale" / "una spada"). Piu' semplice ed efficace: niente
        articolo automatico, il nome nudo (comune anche in molti MUD
        italiani per liste di oggetti).

        Audit del 15 dicembre 2026 (LIN-11c): piu' oggetti uguali (cadaveri,
        cibo) si mostravano come "2 the corpse of ..." / "6 a bundle of
        ...", perche' il nome porta gia' l'articolo. Ora il numero va in
        fondo: "the corpse of ... (x2)", "il cadavere di ... (x2)".
        """
        key = kwargs.get("key", self.get_display_name(looker))
        singolare = key
        plurale = key if count <= 1 else f"{key} (x{count})"
        if kwargs.get("return_string"):
            return singolare if count in (0, 1) else plurale
        return singolare, plurale


class Object(ObjectParent, DefaultObject):
    """
    This is the root Object typeclass, representing all entities that
    have an actual presence in-game. DefaultObjects generally have a
    location. They can also be manipulated and looked at. Game
    entities you define should inherit from DefaultObject at some distance.

    It is recommended to create children of this class using the
    `evennia.create_object()` function rather than to initialize the class
    directly - this will both set things up and efficiently save the object
    without `obj.save()` having to be called explicitly.

    Note: Check the autodocs for complete class members, this may not always
    be up-to date.

    * Base properties defined/available on all Objects

     key (string) - name of object
     name (string)- same as key
     dbref (int, read-only) - unique #id-number. Also "id" can be used.
     date_created (string) - time stamp of object creation

     account (Account) - controlling account (if any, only set together with
                       sessid below)
     sessid (int, read-only) - session id (if any, only set together with
                       account above). Use `sessions` handler to get the
                       Sessions directly.
     location (Object) - current location. Is None if this is a room
     home (Object) - safety start-location
     has_account (bool, read-only)- will only return *connected* accounts
     contents (list, read only) - returns all objects inside this object
     exits (list of Objects, read-only) - returns all exits from this
                       object, if any
     destination (Object) - only set if this object is an exit.
     is_superuser (bool, read-only) - True/False if this user is a superuser
     is_connected (bool, read-only) - True if this object is associated with
                            an Account with any connected sessions.
     has_account (bool, read-only) - True is this object has an associated account.
     is_superuser (bool, read-only): True if this object has an account and that
                        account is a superuser.

    * Handlers available

     aliases - alias-handler: use aliases.add/remove/get() to use.
     permissions - permission-handler: use permissions.add/remove() to
                   add/remove new perms.
     locks - lock-handler: use locks.add() to add new lock strings
     scripts - script-handler. Add new scripts to object with scripts.add()
     cmdset - cmdset-handler. Use cmdset.add() to add new cmdsets to object
     nicks - nick-handler. New nicks with nicks.add().
     sessions - sessions-handler. Get Sessions connected to this
                object with sessions.get()
     attributes - attribute-handler. Use attributes.add/remove/get.
     db - attribute-handler: Shortcut for attribute-handler. Store/retrieve
            database attributes using self.db.myattr=val, val=self.db.myattr
     ndb - non-persistent attribute handler: same as db but does not create
            a database entry when storing data

    * Helper methods (see src.objects.objects.py for full headers)

     get_search_query_replacement(searchdata, **kwargs)
     get_search_direct_match(searchdata, **kwargs)
     get_search_candidates(searchdata, **kwargs)
     get_search_result(searchdata, attribute_name=None, typeclass=None,
                       candidates=None, exact=False, use_dbref=None, tags=None, **kwargs)
     get_stacked_result(results, **kwargs)
     handle_search_results(searchdata, results, **kwargs)
     search(searchdata, global_search=False, use_nicks=True, typeclass=None,
            location=None, attribute_name=None, quiet=False, exact=False,
            candidates=None, use_locks=True, nofound_string=None,
            multimatch_string=None, use_dbref=None, tags=None, stacked=0)
     search_account(searchdata, quiet=False)
     execute_cmd(raw_string, session=None, **kwargs))
     msg(text=None, from_obj=None, session=None, options=None, **kwargs)
     for_contents(func, exclude=None, **kwargs)
     msg_contents(message, exclude=None, from_obj=None, mapping=None,
                  raise_funcparse_errors=False, **kwargs)
     move_to(destination, quiet=False, emit_to_obj=None, use_destination=True)
     clear_contents()
     create(key, account, caller, method, **kwargs)
     copy(new_key=None)
     at_object_post_copy(new_obj, **kwargs)
     delete()
     is_typeclass(typeclass, exact=False)
     swap_typeclass(new_typeclass, clean_attributes=False, no_default=True)
     access(accessing_obj, access_type='read', default=False,
            no_superuser_bypass=False, **kwargs)
     filter_visible(obj_list, looker, **kwargs)
     get_default_lockstring()
     get_cmdsets(caller, current, **kwargs)
     check_permstring(permstring)
     get_cmdset_providers()
     get_display_name(looker=None, **kwargs)
     get_extra_display_name_info(looker=None, **kwargs)
     get_numbered_name(count, looker, **kwargs)
     get_display_header(looker, **kwargs)
     get_display_desc(looker, **kwargs)
     get_display_exits(looker, **kwargs)
     get_display_characters(looker, **kwargs)
     get_display_things(looker, **kwargs)
     get_display_footer(looker, **kwargs)
     format_appearance(appearance, looker, **kwargs)
     return_apperance(looker, **kwargs)

    * Hooks (these are class methods, so args should start with self):

     basetype_setup()     - only called once, used for behind-the-scenes
                            setup. Normally not modified.
     basetype_posthook_setup() - customization in basetype, after the object
                            has been created; Normally not modified.

     at_object_creation() - only called once, when object is first created.
                            Object customizations go here.
     at_object_delete() - called just before deleting an object. If returning
                            False, deletion is aborted. Note that all objects
                            inside a deleted object are automatically moved
                            to their <home>, they don't need to be removed here.

     at_init()            - called whenever typeclass is cached from memory,
                            at least once every server restart/reload
     at_first_save()
     at_cmdset_get(**kwargs) - this is called just before the command handler
                            requests a cmdset from this object. The kwargs are
                            not normally used unless the cmdset is created
                            dynamically (see e.g. Exits).
     at_pre_puppet(account)- (account-controlled objects only) called just
                            before puppeting
     at_post_puppet()     - (account-controlled objects only) called just
                            after completing connection account<->object
     at_pre_unpuppet()    - (account-controlled objects only) called just
                            before un-puppeting
     at_post_unpuppet(account) - (account-controlled objects only) called just
                            after disconnecting account<->object link
     at_server_reload()   - called before server is reloaded
     at_server_shutdown() - called just before server is fully shut down

     at_access(result, accessing_obj, access_type) - called with the result
                            of a lock access check on this object. Return value
                            does not affect check result.

     at_pre_move(destination)             - called just before moving object
                        to the destination. If returns False, move is cancelled.
     announce_move_from(destination)         - called in old location, just
                        before move, if obj.move_to() has quiet=False
     announce_move_to(source_location)       - called in new location, just
                        after move, if obj.move_to() has quiet=False
     at_post_move(source_location)          - always called after a move has
                        been successfully performed.
     at_pre_object_leave(leaving_object, destination, **kwargs)
     at_object_leave(obj, target_location, move_type="move", **kwargs)
     at_object_leave(obj, target_location)   - called when an object leaves
                        this object in any fashion
     at_pre_object_receive(obj, source_location)
     at_object_receive(obj, source_location, move_type="move", **kwargs) - called when this object receives
                        another object
     at_post_move(source_location, move_type="move", **kwargs)

     at_traverse(traversing_object, target_location, **kwargs) - (exit-objects only)
                              handles all moving across the exit, including
                              calling the other exit hooks. Use super() to retain
                              the default functionality.
     at_post_traverse(traversing_object, source_location) - (exit-objects only)
                              called just after a traversal has happened.
     at_failed_traverse(traversing_object)      - (exit-objects only) called if
                       traversal fails and property err_traverse is not defined.

     at_msg_receive(self, msg, from_obj=None, **kwargs) - called when a message
                             (via self.msg()) is sent to this obj.
                             If returns false, aborts send.
     at_msg_send(self, msg, to_obj=None, **kwargs) - called when this objects
                             sends a message to someone via self.msg().

     return_appearance(looker) - describes this object. Used by "look"
                                 command by default
     at_desc(looker=None)      - called by 'look' whenever the
                                 appearance is requested.
     at_pre_get(getter, **kwargs)
     at_get(getter)            - called after object has been picked up.
                                 Does not stop pickup.
     at_pre_give(giver, getter, **kwargs)
     at_give(giver, getter, **kwargs)
     at_pre_drop(dropper, **kwargs)
     at_drop(dropper, **kwargs)          - called when this object has been dropped.
     at_pre_say(speaker, message, **kwargs)
     at_say(message, msg_self=None, msg_location=None, receivers=None, msg_receivers=None, **kwargs)

     at_look(target, **kwargs)
     at_desc(looker=None)

    """

    pass


class OggettoLuce(Object):
    """
    Oggetto-luce (torcia/lanterna/candela - Fase K, sedicesima tornata,
    vedi world/illuminazione.py). helps/light.txt: "While holding a
    light object automatically ignites it, and removing it
    automatically extinguishes it" - i due hook sotto riproducono
    esattamente questo comportamento di default; i comandi LIGHT/
    EXTINGUISH (commands/cthulhu_illuminazione.py) permettono di
    scavalcarlo manualmente (es. lasciarlo acceso a terra come fonte
    fissa, o spegnerlo mentre lo si tiene in mano).

    Semplificazione dichiarata: "holding" e' qui semplicemente
    "presente nell'inventario del personaggio", senza richiedere che
    sia impugnato/indossato in uno slot (coerente con come gia'
    funzionano cibo/bevande in questo porting, world/sopravvivenza.py)
    - la fonte non descrive un vincolo piu' stretto. Passare l'oggetto
    con GIVE non lo spegne (non passa da at_get/at_drop): resta acceso
    o spento cosi' com'era, dato che non e' mai stato davvero "rimosso"
    da una mano nel mezzo del passaggio.
    """

    def at_object_creation(self):
        super().at_object_creation()
        self.db.luce = True
        self.db.luce_accesa = True  # "holding it automatically ignites it" - appena comprato/creato e' gia' in mano

    def at_get(self, getter, **kwargs):
        super().at_get(getter, **kwargs)
        self.db.luce_accesa = True

    def at_drop(self, dropper, **kwargs):
        super().at_drop(dropper, **kwargs)
        self.db.luce_accesa = False


class Corpse(ObjectParent, DefaultObject):
    """
    Cadavere lasciato da un personaggio o da un NPC morto (M3). Decade da
    solo dopo 15 minuti reali (world.combat.DURATA_DECADIMENTO_MINUTI,
    confermato dalla fonte). Alla morte di un giocatore (world/combat.py,
    _morte_personaggio) il cadavere viene creato nella stanza MORGUE della
    professione della vittima (non dove e' morta, salvo che non abbia una
    morgue assegnata) e contiene tutto cio' che portava addosso: se non lo
    recuperi (GET <oggetto> CADAVERE) prima che decada, il contenuto cade
    comunque nella stanza (non sparisce) - da li' in poi e' libero per
    chiunque lo trovi, come confermato dal sito originale.
    """

    def at_object_creation(self):
        super().at_object_creation()
        # world/combat.py:crea_cadavere() lo sovrascrive sempre subito dopo
        # con DURATA_DECADIMENTO_MINUTI (15, il valore confermato dalla
        # fonte) - questo e' solo un default di sicurezza per un Corpse
        # creato senza passare da li' (nessun caso reale in questo
        # porting, vedi il docstring della classe).
        self.db.decadimento_minuti = 15
        self.locks.add("get:false()")  # non raccoglibile come oggetto qualsiasi
        self.scripts.add("typeclasses.scripts.CorpseDecayScript", key="decadimento")


class Monete(Object):
    """
    Oro lasciato da un mostro ucciso (Audit del 15 dicembre 2026, ECO-17:
    l'oro entrava nel gioco solo dalle missioni). Nasce nel cadavere
    (world/mostri.py:lascia_oro_mostro) quando chi uccide non ha AUTOGOLD;
    appena finisce addosso a un personaggio giocante (GET dal cadavere o
    da terra, GIVE) diventa oro nella sua borsa (db.gold) e l'oggetto
    sparisce. db.oro = quante monete.
    """

    def at_post_move(self, source_location, move_type="move", **kwargs):
        super().at_post_move(source_location, move_type=move_type, **kwargs)
        portatore = self.location
        oro = self.db.oro or 0
        if oro <= 0 or portatore is None or not portatore.is_typeclass(
                "typeclasses.characters.Character", exact=False):
            return
        from world.lingua import T

        self.db.oro = 0
        portatore.db.gold = (portatore.db.gold or 0) + oro
        portatore.msg(T("Intaschi {oro} oro.", "You pocket {oro} gold.").format(oro=oro))
        # cancellato subito dopo il comando: GET usa ancora il nome per il
        # suo messaggio
        from evennia.utils import delay
        delay(0, self._dissolvi)

    def _dissolvi(self):
        if self.pk:
            self.delete()
