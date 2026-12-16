"""
Localizzazione del nucleo essenziale dei comandi da builder (Fase C).

evennia/commands/default/building.py e' enorme (4600+ righe, 25 comandi):
tradurlo tutto in blocco non e' realistico ne' utile adesso. Qui copriamo
il nucleo che serve davvero per costruire stanze/uscite/oggetti a mano:
create, desc, destroy, dig, tunnel, link/unlink, sethome, name, open.

CmdSetAttribute (@set), CmdExamine (@examine), CmdTypeclass, CmdLock,
CmdFind, CmdTeleport, CmdTag, CmdSpawn, CmdCopy, CmdCpAttr, CmdMvAttr,
CmdSetObjAlias, CmdWipe, CmdScripts, CmdObjects sono stati tradotti a
parte in commands/cthulhu_building_advanced.py (Fase C, seconda
tornata) - qui restava solo il nucleo essenziale. L'unico comando
davvero mai tradotto e' CmdListCmdSets, ma non ha comunque testo da
tradurre.

Riusiamo `ObjManipCommand` di Evennia cosi' com'e' per il parsing
(nome;alias;alias:typeclass) - non contiene stringhe rivolte al
giocatore, solo logica.
"""

import re

from django.conf import settings

from evennia import InterruptCommand
from evennia.commands.default.building import ObjManipCommand
from evennia.commands.default.muxcommand import MuxCommand
from evennia.utils import utils as evennia_utils
from evennia.utils.eveditor import EvEditor
from evennia.utils.utils import variable_from_module

from world.lingua import T, imposta_inglese

# Le due lingue nei comandi di costruzione: il nome inglese si scrive fra
# parentesi quadre subito dopo quello italiano, "cucina[kitchen];cuc".
# Diventa db.nome_en (e un alias) con world.lingua.imposta_inglese.
_NOME_EN = re.compile(r"^(?P<it>.*?)\s*\[(?P<en>[^\[\]]*)\]\s*$")


def separa_inglese(nome):
    """'cucina[kitchen]' -> ('cucina', 'kitchen'); 'cucina' -> ('cucina', None)."""
    trovato = _NOME_EN.match(nome or "")
    if not trovato:
        return nome, None
    return trovato.group("it").strip(), (trovato.group("en").strip() or None)


def estrai_inglese(objdefs):
    """Toglie il [nome inglese] dalle definizioni di ObjManipCommand
    (lhs_objs/rhs_objs) e lo mette in objdef["name_en"]."""
    for objdef in objdefs:
        objdef["name"], objdef["name_en"] = separa_inglese(objdef.get("name"))
    return objdefs


def da_inglese(obj, nome_en):
    """Da' a un oggetto appena creato o rinominato il suo nome inglese,
    senza togliere gli altri alias inglesi gia' messi."""
    if obj and nome_en:
        imposta_inglese(obj, nome=nome_en, sostituisci_alias=False)


def nota_inglese(nome_en):
    if not nome_en:
        return ""
    return T(" Nome inglese: {nome_en}.", " English name: {nome_en}.").format(nome_en=nome_en)


class CmdCreate(ObjManipCommand):
    """
    crea nuovi oggetti

    Uso:
      create[/drop] <nomeoggetto>[;alias;alias...][:typeclass], <nomeoggetto>...

    switch:
       drop - deposita automaticamente il nuovo oggetto nella tua
              posizione attuale (senza messaggio). Imposta anche la
              home del nuovo oggetto sulla posizione attuale invece
              che su di te.

    Crea uno o piu' nuovi oggetti. Se viene indicata una typeclass,
    l'oggetto viene creato come figlio di quella classe.

    Il nome inglese si scrive fra parentesi quadre subito dopo quello
    italiano: create spada[sword];lama
    """

    help_en = """
    create new objects

    Usage:
      create[/drop] <objname>[;alias;alias...][:typeclass], <objname>...

    switch:
       drop - automatically drop the new object into your current
              location (this is not echoed). This also sets the new
              object's home to the current location rather than to you.

    Creates one or more new objects. If typeclass is given, the object
    is created as a child of this typeclass.

    The English name goes in square brackets right after the Italian
    one: create spada[sword];lama
    """

    key = "@create"
    switch_options = ("drop",)
    locks = "cmd:perm(create) or perm(Builder)"
    help_category = "Costruzione"

    def func(self):
        caller = self.caller

        if not self.args:
            self.msg(T("Uso: create[/drop] <nuovonome>[;alias;alias...] [:percorso.typeclass]",
                       "Usage: create[/drop] <newname>[;alias;alias...] [:typeclass.path]"))
            return

        for objdef in estrai_inglese(self.lhs_objs):
            string = ""
            name = objdef["name"]
            aliases = objdef["aliases"]

            obj_typeclass, errors = self.get_object_typeclass(
                obj_type="object", typeclass=objdef["option"]
            )
            if errors:
                self.msg(errors)
            if not obj_typeclass:
                continue

            obj, errors = obj_typeclass.create(
                name,
                account=caller.account,
                location=caller,
                home=caller,
                aliases=aliases,
                report_to=caller,
                caller=caller,
            )
            if errors:
                self.msg(errors)
            if not obj:
                continue

            da_inglese(obj, objdef["name_en"])
            if aliases:
                string = T("Crei un nuovo {tipo}: {nome} (alias: {alias}).",
                           "You create a new {tipo}: {nome} (aliases: {alias}).").format(
                    tipo=obj.typename, nome=obj.name, alias=", ".join(aliases))
            else:
                string = T("Crei un nuovo {tipo}: {nome}.",
                           "You create a new {tipo}: {nome}.").format(tipo=obj.typename, nome=obj.name)
            string += nota_inglese(objdef["name_en"])

            if "drop" in self.switches:
                if caller.location:
                    obj.home = caller.location
                    obj.move_to(caller.location, quiet=True, move_type="drop")
        if string:
            caller.msg(string)


def _desc_attributo(caller):
    """L'attributo che l'editor di desc sta modificando: "desc", o
    "desc_en" con desc/edit/en."""
    return caller.attributes.get("evmenu_target_attr", default=None) or "desc"


def _desc_load(caller):
    return caller.db.evmenu_target.attributes.get(_desc_attributo(caller), default=None) or ""


def _desc_save(caller, buf):
    caller.db.evmenu_target.attributes.add(_desc_attributo(caller), buf)
    caller.msg(T("Salvato.", "Saved."))
    return True


def _desc_quit(caller):
    caller.attributes.remove("evmenu_target")
    caller.attributes.remove("evmenu_target_attr")
    caller.msg(T("Editor chiuso.", "Exited editor."))


class CmdDesc(MuxCommand):
    """
    descrivi un oggetto o la stanza attuale

    Uso:
      desc [<obj> =] <descrizione>

    Switch:
      edit - apre un editor di riga per modifiche piu' avanzate
      en   - scrive la descrizione inglese (desc_en) invece di quella
             italiana; si combina con edit (desc/edit/en). Con
             "desc/en <obj> =" senza testo la descrizione inglese si
             toglie e torna a valere quella italiana.

    Imposta l'attributo "desc" su un oggetto. Se non viene indicato un
    oggetto, descrive la stanza attuale.
    """

    help_en = """
    describe an object or the current room

    Usage:
      desc [<obj> =] <description>

    Switches:
      edit - open up a line editor for more advanced editing
      en   - write the English description (desc_en) instead of the
             Italian one; it combines with edit (desc/edit/en). With
             "desc/en <obj> =" and no text, the English description is
             removed and the Italian one is shown again.

    Sets the "desc" attribute on an object. If an object is not given,
    describe the current room.
    """

    key = "@desc"
    switch_options = ("edit", "en")
    locks = "cmd:perm(desc) or perm(Builder)"
    help_category = "Costruzione"

    def edit_handler(self):
        if self.rhs:
            self.msg(T("|rPuoi specificare un valore, oppure usare lo switch edit, ma non entrambi.|n",
                       "|rYou may specify a value, or use the edit switch, but not both.|n"))
            return
        if self.args:
            obj = self.caller.search(self.args)
        else:
            obj = self.caller.location or self.msg(T("|rNon puoi descrivere il nulla.|n",
                                                     "|rYou can't describe oblivion.|n"))
        if not obj:
            return

        if not (obj.access(self.caller, "control") or obj.access(self.caller, "edit")):
            self.msg(T("Non hai il permesso di modificare la descrizione di {nome}.",
                       "You don't have permission to edit the description of {nome}.").format(nome=obj.key))
            return

        self.caller.db.evmenu_target = obj
        self.caller.db.evmenu_target_attr = "desc_en" if "en" in self.switches else "desc"
        EvEditor(
            self.caller,
            loadfunc=_desc_load,
            savefunc=_desc_save,
            quitfunc=_desc_quit,
            key="desc",
            persistent=True,
        )
        return

    def func(self):
        caller = self.caller
        if not self.args and "edit" not in self.switches:
            caller.msg(T("Uso: desc [<obj> =] <descrizione>", "Usage: desc [<obj> =] <description>"))
            return

        if "edit" in self.switches:
            self.edit_handler()
            return

        if "=" in self.args:
            obj = caller.search(self.lhs)
            if not obj:
                return
            desc = self.rhs or ""
        else:
            obj = caller.location or self.msg(T("|rNon hai una posizione da descrivere.|n",
                                                "|rYou don't have a location to describe.|n"))
            if not obj:
                return
            desc = self.args
        if obj.access(self.caller, "control") or obj.access(self.caller, "edit"):
            if "en" in self.switches:
                if desc:
                    obj.db.desc_en = desc
                    caller.msg(T("La descrizione inglese e' stata impostata su {nome}.",
                                 "The English description was set on {nome}.").format(
                        nome=obj.get_display_name(caller)))
                else:
                    obj.attributes.remove("desc_en")
                    caller.msg(T("Tolta la descrizione inglese di {nome}: vale quella italiana.",
                                 "Removed the English description of {nome}: the Italian one applies.").format(
                        nome=obj.get_display_name(caller)))
                return
            obj.db.desc = desc
            caller.msg(T("La descrizione e' stata impostata su {nome}.",
                         "The description was set on {nome}.").format(nome=obj.get_display_name(caller)))
        else:
            caller.msg(T("Non hai il permesso di modificare la descrizione di {nome}.",
                         "You don't have permission to edit the description of {nome}.").format(nome=obj.key))


class CmdDestroy(MuxCommand):
    """
    elimina definitivamente degli oggetti

    Uso:
       destroy[/switch] [obj, obj2, obj3, [dbref-dbref], ...]

    Switch:
       override - di norma destroy evita di eliminare per errore gli
                  oggetti degli account; questo switch forza comunque
                  l'eliminazione.
       force - elimina senza chiedere conferma.

    Esempi:
       destroy casa, tetto, porta, 44-78
       destroy 5-10, fiore, 45
       destroy/force nord
    """

    help_en = """
    permanently delete objects

    Usage:
       destroy[/switch] [obj, obj2, obj3, [dbref-dbref], ...]

    Switches:
       override - the destroy command will usually avoid accidentally
                  destroying account objects. This switch overrides
                  this safety.
       force - destroy without confirmation.

    Examples:
       destroy house, roof, door, 44-78
       destroy 5-10, flower, 45
       destroy/force north
    """

    key = "@destroy"
    aliases = ["@delete", "@del"]
    switch_options = ("override", "force")
    locks = "cmd:perm(destroy) or perm(Builder)"
    help_category = "Costruzione"

    confirm = True
    default_confirm = "si"

    def func(self):
        caller = self.caller
        delete = True

        if not self.args or not self.lhslist:
            caller.msg(T("Uso: destroy[/switch] [obj, obj2, obj3, [dbref-dbref], ...]",
                         "Usage: destroy[/switch] [obj, obj2, obj3, [dbref-dbref], ...]"))
            delete = False

        def delobj(obj):
            string = ""
            if not obj.pk:
                string = T("\nL'oggetto {nome} era gia' stato eliminato.",
                           "\nObject {nome} was already deleted.").format(nome=obj.db_key)
            else:
                objname = obj.name
                if not (obj.access(caller, "control") or obj.access(caller, "delete")):
                    return T("\nNon hai il permesso di eliminare {nome}.",
                             "\nYou don't have permission to delete {nome}.").format(nome=objname)
                if obj.account and "override" not in self.switches:
                    return T(
                        "\nL'oggetto {nome} e' controllato da un account attivo. Usa "
                        "/override per eliminarlo comunque.",
                        "\nObject {nome} is controlled by an active account. Use "
                        "/override to delete it anyway.",
                    ).format(nome=objname)
                if obj.dbid == int(settings.DEFAULT_HOME.lstrip("#")):
                    return T(
                        "\nStai cercando di eliminare |c{nome}|n, impostato come "
                        "DEFAULT_HOME. Reindirizza settings.DEFAULT_HOME a un altro oggetto "
                        "prima di continuare.",
                        "\nYou are trying to delete |c{nome}|n, which is set as "
                        "DEFAULT_HOME. Re-point settings.DEFAULT_HOME to another object "
                        "before continuing.",
                    ).format(nome=objname)

                obj_exits = obj.exits if hasattr(obj, "exits") else ()
                obj_contents = obj.contents if hasattr(obj, "contents") else ()
                had_exits = bool(obj_exits)
                had_objs = any(entity for entity in obj_contents if entity not in obj_exits)

                okay = obj.delete()
                if not okay:
                    string += T(
                        "\nERRORE: {nome} non eliminato, probabilmente perche' delete() "
                        "ha restituito False.",
                        "\nERROR: {nome} not deleted, probably because delete() "
                        "returned False.",
                    ).format(nome=objname)
                else:
                    string += T("\n{nome} e' stato distrutto.",
                                "\n{nome} was destroyed.").format(nome=objname)
                    if had_exits:
                        string += T(" Anche le uscite da e verso {nome} sono state distrutte.",
                                    " Exits to and from {nome} were destroyed as well.").format(nome=objname)
                    if had_objs:
                        string += T(" Gli oggetti dentro {nome} sono stati spostati alle loro home.",
                                    " Objects inside {nome} were moved to their homes.").format(nome=objname)
            return string

        objs = []
        for objname in self.lhslist:
            if not delete:
                continue

            if "-" in objname:
                dmin, dmax = [
                    evennia_utils.dbref(part, reqhash=False) for part in objname.split("-", 1)
                ]
                if dmin and dmax:
                    for dbref in range(int(dmin), int(dmax + 1)):
                        obj = caller.search("#" + str(dbref))
                        if obj:
                            objs.append(obj)
                    continue
                else:
                    obj = caller.search(objname)
            else:
                obj = caller.search(objname)

            if obj is None:
                self.msg(T(
                    " (Gli oggetti da distruggere devono essere locali o specificati con un "
                    "#dbref univoco.)",
                    " (Objects to destroy must either be local or specified with a unique "
                    "#dbref.)",
                ))
            elif obj not in objs:
                objs.append(obj)

        if objs and ("force" not in self.switches and type(self).confirm):
            confirm = T("Sei sicuro di voler distruggere ", "Are you sure you want to destroy ")
            if len(objs) == 1:
                confirm += objs[0].get_display_name(caller)
            elif len(objs) < 5:
                confirm += ", ".join([obj.get_display_name(caller) for obj in objs])
            else:
                confirm += ", ".join(["#{}".format(obj.id) for obj in objs])
            confirm += T(" [si]/no?", " [yes]/no?") if self.default_confirm == "si" else T(" si/[no]", " yes/[no]")
            answer = yield (confirm)
            answer = self.default_confirm if answer == "" else answer

            if answer and answer.strip().lower() not in ("si", "s", "yes", "y", "no", "n"):
                caller.msg(T(
                    "Annullato: premi invio per accettare il valore predefinito, oppure "
                    "specifica si/no.",
                    "Canceled: either accept the default by pressing return, or "
                    "specify yes/no.",
                ))
                delete = False
            elif answer.strip().lower() in ("n", "no"):
                caller.msg(T("Annullato: nessun oggetto e' stato distrutto.",
                             "Canceled: no object was destroyed."))
                delete = False

        if delete:
            results = []
            for obj in objs:
                results.append(delobj(obj))
            if results:
                caller.msg("".join(results).strip())


class CmdDig(ObjManipCommand):
    """
    costruisci nuove stanze e collegale alla posizione attuale

    Uso:
      dig[/switch] <nomestanza>[;alias;alias...][:typeclass]
            [= <uscita_verso_la>[;alias][:typeclass]]
               [, <uscita_verso_qui>[;alias][:typeclass]]

    Switch:
       tel o teleport - spostati nella nuova stanza

    Esempi:
       dig cucina = nord;n, sud;s
       dig casa:miestanze.MiaCasaTypeclass
       dig scogliera scoscesa;scogliera = sali su, scendi giu'

    Il nome inglese di stanze e uscite si scrive fra parentesi quadre
    subito dopo quello italiano (le direzioni come nord o su lo
    prendono da sole):
       dig cucina[kitchen];cuc = nord, dispensa[pantry];disp
    """

    help_en = """
    build new rooms and connect them to the current location

    Usage:
      dig[/switch] <roomname>[;alias;alias...][:typeclass]
            [= <exit_to_there>[;alias][:typeclass]]
               [, <exit_to_here>[;alias][:typeclass]]

    Switches:
       tel or teleport - move yourself to the new room

    Examples:
       dig cucina = nord;n, sud;s
       dig casa:myrooms.MyHouseTypeclass
       dig scogliera scoscesa;scogliera = sali su, scendi giu'

    Rooms and exits are named in Italian, the game's base language. The
    English name of a room or exit goes in square brackets right after
    the Italian one (directions such as nord or su get theirs
    automatically):
       dig cucina[kitchen];cuc = nord, dispensa[pantry];disp
    """

    key = "@dig"
    switch_options = ("teleport",)
    locks = "cmd:perm(dig) or perm(Builder)"
    help_category = "Costruzione"

    method_type = "cmd_dig"

    new_room_lockstring = (
        "control:id({id}) or perm(Admin); "
        "delete:id({id}) or perm(Admin); "
        "edit:id({id}) or perm(Admin)"
    )

    def func(self):
        caller = self.caller

        if not self.lhs:
            string = T("Uso: dig[/teleport] <nomestanza>[;alias;alias...][:parent] [= <uscita_verso>",
                       "Usage: dig[/teleport] <roomname>[;alias;alias...][:parent] [= <exit_there>")
            string += "[;alias;alias..][:parent]] "  # non tradurre
            string += T("[, <uscita_di_ritorno>[;alias;alias..][:parent]]",
                        "[, <exit_back>[;alias;alias..][:parent]]")
            caller.msg(string)
            return

        estrai_inglese(self.lhs_objs)
        estrai_inglese(self.rhs_objs)
        room = self.lhs_objs[0]

        if not room["name"]:
            caller.msg(T("Devi fornire un nome per la nuova stanza.",
                         "You must supply a new room name."))
            return
        location = caller.location

        room_typeclass, errors = self.get_object_typeclass(
            obj_type="room", typeclass=room["option"], method=self.method_type
        )
        if errors:
            self.msg(T("|rErrore nella creazione della stanza:|n %s", "|rError creating room:|n %s") % errors)
        if not room_typeclass:
            return

        new_room, errors = room_typeclass.create(
            room["name"],
            aliases=room["aliases"],
            report_to=caller,
            caller=caller,
            method=self.method_type,
        )
        if errors:
            self.msg(T("|rErrore nella creazione della stanza:|n %s", "|rError creating room:|n %s") % errors)
        if not new_room:
            return
        da_inglese(new_room, room["name_en"])

        alias_string = ""
        if new_room.aliases.all():
            alias_string = " (%s)" % ", ".join(new_room.aliases.all())

        room_string = T(
            "Creata la stanza {stanza}({dbref}){alias} di tipo {tipo}.",
            "Created room {stanza}({dbref}){alias} of type {tipo}.",
        ).format(stanza=new_room, dbref=new_room.dbref, alias=alias_string,
                 tipo=new_room.typeclass_path)
        room_string += nota_inglese(room["name_en"])

        exit_to_string = ""
        exit_back_string = ""

        if self.rhs_objs:
            to_exit = self.rhs_objs[0]
            if not to_exit["name"]:
                exit_to_string = T("\nNessuna uscita creata verso la nuova stanza.",
                                   "\nNo exit created to new room.")
            elif not location:
                exit_to_string = T("\nNon puoi creare un'uscita da una posizione inesistente.",
                                   "\nYou cannot create an exit from a None-location.")
            else:
                exit_typeclass, errors = self.get_object_typeclass(
                    obj_type="exit", typeclass=to_exit["option"], method=self.method_type
                )
                if errors:
                    self.msg(T("|rErrore nella creazione dell'uscita:|n %s", "|rError creating exit:|n %s") % errors)
                if not exit_typeclass:
                    return

                new_to_exit, errors = exit_typeclass.create(
                    to_exit["name"],
                    location=location,
                    destination=new_room,
                    aliases=to_exit["aliases"],
                    report_to=caller,
                    caller=caller,
                    method=self.method_type,
                )
                if errors:
                    self.msg(T("|rErrore nella creazione dell'uscita:|n %s", "|rError creating exit:|n %s") % errors)
                if not new_to_exit:
                    return
                da_inglese(new_to_exit, to_exit["name_en"])

                alias_string = ""
                if new_to_exit.aliases.all():
                    alias_string = " (%s)" % ", ".join(new_to_exit.aliases.all())
                exit_to_string = T(
                    "\nCreata l'uscita da {da} a {a}: {uscita}({dbref}){alias}.",
                    "\nCreated exit from {da} to {a}: {uscita}({dbref}){alias}.",
                ).format(da=location.name, a=new_room.name, uscita=new_to_exit,
                         dbref=new_to_exit.dbref, alias=alias_string)
                exit_to_string += nota_inglese(to_exit["name_en"])

        if len(self.rhs_objs) > 1:
            back_exit = self.rhs_objs[1]
            if not back_exit["name"]:
                exit_back_string = T("\nNessuna uscita di ritorno creata.",
                                     "\nNo back exit created.")
            elif not location:
                exit_back_string = T("\nNon puoi creare un'uscita di ritorno verso una posizione inesistente.",
                                     "\nYou cannot create an exit back to a None-location.")
            else:
                exit_typeclass, errors = self.get_object_typeclass(
                    obj_type="exit", typeclass=back_exit["option"], method=self.method_type
                )
                if errors:
                    self.msg(T("|rErrore nella creazione dell'uscita:|n %s", "|rError creating exit:|n %s") % errors)
                if not exit_typeclass:
                    return
                new_back_exit, errors = exit_typeclass.create(
                    back_exit["name"],
                    location=new_room,
                    destination=location,
                    aliases=back_exit["aliases"],
                    report_to=caller,
                    caller=caller,
                    method=self.method_type,
                )
                if errors:
                    self.msg(T("|rErrore nella creazione dell'uscita:|n %s", "|rError creating exit:|n %s") % errors)
                if not new_back_exit:
                    return
                da_inglese(new_back_exit, back_exit["name_en"])
                alias_string = ""
                if new_back_exit.aliases.all():
                    alias_string = " (%s)" % ", ".join(new_back_exit.aliases.all())
                exit_back_string = T(
                    "\nCreata l'uscita di ritorno da {da} a {a}: {uscita}({dbref}){alias}.",
                    "\nCreated exit back from {da} to {a}: {uscita}({dbref}){alias}.",
                ).format(da=new_room.name, a=location.name, uscita=new_back_exit,
                         dbref=new_back_exit.dbref, alias=alias_string)
                exit_back_string += nota_inglese(back_exit["name_en"])
        caller.msg(room_string + exit_to_string + exit_back_string)
        if new_room and "teleport" in self.switches:
            caller.move_to(new_room, move_type="teleport")


class CmdTunnel(MuxCommand):
    """
    crea nuove stanze solo nelle direzioni cardinali

    Uso:
      tunnel[/switch] <direzione>[:typeclass] [= <nomestanza>[;alias;...][:typeclass]]

    Switch:
      oneway - non creare un'uscita di ritorno verso la posizione attuale
      tel - teletrasportati nella nuova stanza

    Esempio:
      tunnel n
      tunnel n = casa di mike;casotto verde

    Direzioni comprese: n,ne,e,se,s,sw,w,nw (punti cardinali), u,d (su/giu'), i,o (dentro/fuori).

    Il nome inglese della stanza si scrive fra parentesi quadre:
      tunnel n = casa di mike[Mike's house];casotto verde
    """

    help_en = """
    create new rooms in cardinal directions only

    Usage:
      tunnel[/switch] <direction>[:typeclass] [= <roomname>[;alias;...][:typeclass]]

    Switches:
      oneway - do not create an exit back to the current location
      tel - teleport to the newly created room

    Example:
      tunnel n
      tunnel n = casa di mike[Mike's house];casotto verde

    Directions understood: n, ne, e, se, s, sw (or so), w (or o),
    nw (or no), u/up (or su), d/down (or giu), in (or de), out (or fu).
    The exits are named in Italian (nord, su...) and get their English
    names (north, up...) automatically. The English name of the room
    goes in square brackets right after the Italian one.
    """

    key = "@tunnel"
    aliases = ["@tun"]
    switch_options = ("oneway", "tel")
    locks = "cmd: perm(tunnel) or perm(Builder)"
    help_category = "Costruzione"

    method_type = "cmd_tunnel"

    # nomi delle uscite in italiano (non solo i messaggi): sono quello che i
    # giocatori digiteranno davvero per muoversi, quindi vanno tradotti al
    # pari di qualunque altro comando - non solo i testi di errore attorno.
    directions = {
        "n": ("nord", "s"),
        "ne": ("nordest", "so"),
        "e": ("est", "o"),
        "se": ("sudest", "no"),
        "s": ("sud", "n"),
        "so": ("sudovest", "ne"),
        "o": ("ovest", "e"),
        "no": ("nordovest", "se"),
        "su": ("su", "giu"),
        "giu": ("giu", "su"),
        "de": ("dentro", "fu"),
        "fu": ("fuori", "de"),
    }

    # le abbreviazioni inglesi che non coincidono con quelle italiane
    # (n, ne, e, se, s sono uguali; "o" resta ovest, non "out")
    directions_en = {
        "sw": "so",
        "w": "o",
        "nw": "no",
        "u": "su",
        "up": "su",
        "d": "giu",
        "down": "giu",
        "in": "de",
        "out": "fu",
    }

    def func(self):
        if not self.args or not self.lhs:
            string = T(
                "Uso: tunnel[/switch] <direzione>[:typeclass] [= <nomestanza>"
                "[;alias;alias;...][:typeclass]]",
                "Usage: tunnel[/switch] <direction>[:typeclass] [= <roomname>"
                "[;alias;alias;...][:typeclass]]",
            )
            self.msg(string)
            return

        exitshort = self.lhs.split(":")[0].strip().lower()
        exitshort = self.directions_en.get(exitshort, exitshort)

        if exitshort not in self.directions:
            string = T("tunnel comprende solo le seguenti direzioni: %s.",
                       "tunnel can only understand the following directions: %s.") % ",".join(
                sorted(set(self.directions.keys()) | set(self.directions_en.keys()))
            )
            string += T("\n(usa dig per maggiore liberta')", "\n(use dig for more freedom)")
            self.msg(string)
            return

        exitname, backshort = self.directions[exitshort]
        backname = self.directions[backshort][0]

        if ":" in self.lhs:
            exit_typeclass = ":" + self.lhs.split(":", 1)[-1]
            exitshort += exit_typeclass
            backshort += exit_typeclass

        luogo = T("Un luogo qualsiasi", "Some place")
        roomname = "{}[{}]".format(luogo.per("it"), luogo.per("en"))
        if self.rhs:
            roomname = self.rhs

        telswitch = ""
        if "tel" in self.switches:
            telswitch = "/teleport"
        backstring = ""
        if "oneway" not in self.switches:
            backstring = f", {backname};{backshort}"

        digstring = f"@dig{telswitch} {roomname} = {exitname};{exitshort}{backstring}"  # non tradurre
        self.execute_cmd(digstring)


class CmdLink(MuxCommand):
    """
    collega stanze esistenti tra loro con delle uscite

    Uso:
      link[/switch] <oggetto> = <bersaglio>
      link[/switch] <oggetto> =
      link[/switch] <oggetto>

    Switch:
      twoway - collega due uscite. Perche' funzioni, sia <oggetto> che
               <bersaglio> devono essere uscite.

    Se <oggetto> e' un'uscita, ne imposta la destinazione su <bersaglio>.
    La seconda forma (solo =) azzera la destinazione (come unlink), la
    terza (senza =) mostra solo la destinazione attuale.
    """

    help_en = """
    link existing rooms together with exits

    Usage:
      link[/switch] <object> = <target>
      link[/switch] <object> =
      link[/switch] <object>

    Switch:
      twoway - connect two exits. For this to work, both <object> and
               <target> must be exits.

    If <object> is an exit, set its destination to <target>. The second
    form (= only) clears the destination (like unlink), the third
    (without =) just shows the current destination.
    """

    key = "@link"
    locks = "cmd:perm(link) or perm(Builder)"
    help_category = "Costruzione"

    def func(self):
        caller = self.caller

        if not self.args:
            caller.msg(T("Uso: link[/twoway] <oggetto> = <bersaglio>",
                         "Usage: link[/twoway] <object> = <target>"))
            return

        object_name = self.lhs

        results = caller.search(object_name, quiet=True)
        if len(results) > 1:
            _AT_SEARCH_RESULT = variable_from_module(*settings.SEARCH_AT_RESULT.rsplit(".", 1))
            return _AT_SEARCH_RESULT(results, caller, query=object_name)
        elif len(results) == 1:
            obj = results[0]
        else:
            obj = caller.search(object_name, global_search=True)
            if not obj:
                return

        if self.rhs:
            target = caller.search(self.rhs, global_search=True)
            if not target:
                return

            if target == obj:
                self.msg(T("Non puoi collegare un oggetto a se stesso.",
                           "Cannot link an object to itself."))
                return

            string = ""
            note = T(
                "Nota: %s(%s) non aveva una destinazione impostata in precedenza. Assicurati "
                "di aver collegato la cosa giusta.",
                "Note: %s(%s) did not have a destination set before. Make sure you linked "
                "the right thing.",
            )
            if not obj.destination:
                string = note % (obj.name, obj.dbref)
            if "twoway" in self.switches:
                if not (target.location and obj.location):
                    string = T(
                        "Per creare un collegamento a due vie, {obj} e {bersaglio} devono "
                        "entrambi avere una posizione",
                        "To create a two-way link, {obj} and {bersaglio} must both have "
                        "a location",
                    ).format(obj=obj, bersaglio=target)
                    string += T(" (cioe' non possono essere stanze, ma devono essere uscite).",
                                " (i.e. they cannot be rooms, but must be exits).")
                    self.msg(string)
                    return
                if not target.destination:
                    string += note % (target.name, target.dbref)
                obj.destination = target.location
                target.destination = obj.location
                string += T(
                    "\nCollegamento creato {nome} (in {posizione}) <-> {bersaglio} (in"
                    " {posizione_b}) (a due vie).",
                    "\nLink created {nome} (in {posizione}) <-> {bersaglio} (in"
                    " {posizione_b}) (two-way).",
                ).format(nome=obj.name, posizione=obj.location, bersaglio=target.name,
                         posizione_b=target.location)
            else:
                obj.destination = target
                string += T("\nCollegamento creato {nome} -> {bersaglio} (a senso unico).",
                            "\nLink created {nome} -> {bersaglio} (one way).").format(
                    nome=obj.name, bersaglio=target)

        elif self.rhs is None:
            dest = obj.destination
            if dest:
                string = T("{nome} e' un'uscita verso {dest}.",
                           "{nome} is an exit to {dest}.").format(nome=obj.name, dest=dest.name)
            else:
                string = T("{nome} non e' un'uscita. La sua home e' {home}.",
                           "{nome} is not an exit. Its home location is {home}.").format(
                    nome=obj.name, home=obj.home)

        else:
            if obj.destination:
                obj.destination = None
                string = T("L'ex uscita {nome} non porta piu' da nessuna parte.",
                           "Former exit {nome} no longer links anywhere.").format(nome=obj.name)
            else:
                string = T("{nome} non aveva nessuna destinazione da scollegare.",
                           "{nome} had no destination to unlink.").format(nome=obj.name)
        caller.msg(string.strip())


class CmdUnLink(CmdLink):
    """
    rimuove il collegamento tra due stanze

    Uso:
      unlink <oggetto>

    Scollega un oggetto (tipicamente un'uscita) da qualsiasi cosa fosse
    collegato.
    """

    help_en = """
    remove exit-connections between rooms

    Usage:
      unlink <object>

    Unlinks an object (typically an exit) from whatever it was
    connected to.
    """

    key = "unlink"
    locks = "cmd:perm(unlink) or perm(Builder)"
    help_key = "Building"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: unlink <oggetto>", "Usage: unlink <object>"))
            return
        self.rhs = ""
        super().func()


class CmdSetHome(CmdLink):
    """
    imposta la home di un oggetto

    Uso:
      sethome <obj> [= <posizione_home>]
      sethome <obj>

    La "home" e' una posizione di sicurezza per un oggetto: ci verra'
    spostato se la sua posizione attuale smette di esistere. Senza
    argomenti, mostra solo la home attuale.
    """

    help_en = """
    set an object's home location

    Usage:
      sethome <obj> [= <home_location>]
      sethome <obj>

    The "home" location is a "safety" location for objects; they will
    be moved there if their current location ceases to exist. Without
    arguments, it just shows the current home.
    """

    key = "@sethome"
    locks = "cmd:perm(sethome) or perm(Builder)"
    help_category = "Costruzione"

    def func(self):
        if not self.args:
            self.msg(T("Uso: sethome <obj> [= <posizione_home>]",
                       "Usage: sethome <obj> [= <home_location>]"))
            return

        obj = self.caller.search(self.lhs, global_search=True)
        if not obj:
            return
        if not self.rhs:
            home = obj.home
            if not home:
                string = T("Questo oggetto non ha una home impostata!",
                           "This object has no home location set!")
            else:
                string = T("La home attuale di {obj} e' {home}({dbref}).",
                           "{obj}'s current home is {home}({dbref}).").format(
                    obj=obj, home=home, dbref=home.dbref)
        else:
            new_home = self.caller.search(self.rhs, global_search=True)
            if not new_home:
                return
            old_home = obj.home
            obj.home = new_home
            if old_home:
                string = T(
                    "La home di {obj} e' cambiata da {vecchia}({dbref_v}) a"
                    " {nuova}({dbref_n}).",
                    "{obj}'s home location was changed from {vecchia}({dbref_v}) to"
                    " {nuova}({dbref_n}).",
                ).format(obj=obj, vecchia=old_home, dbref_v=old_home.dbref,
                         nuova=new_home, dbref_n=new_home.dbref)
            else:
                string = T("La home di {obj} e' stata impostata su {nuova}({dbref_n}).",
                           "{obj}'s home location was set to {nuova}({dbref_n}).").format(
                    obj=obj, nuova=new_home, dbref_n=new_home.dbref)
        self.msg(string)


class CmdName(ObjManipCommand):
    """
    cambia il nome e/o gli alias di un oggetto

    Uso:
      name <obj> = <nuovonome>;alias1;alias2
      name/en <obj> = <nome inglese>[;alias;alias...]

    Rinomina un oggetto. Usa *obj per rinominare un account.

    Il nome inglese (db.nome_en, quello che vede chi gioca in inglese)
    si da' con lo switch en: diventa anche un alias, come gli alias
    inglesi scritti dopo, che prendono il posto di quelli dati prima.
    "name/en <obj> =" senza nome lo toglie. In alternativa si scrive fra
    parentesi quadre subito dopo il nome italiano:
      name lanterna = lanterna rotta[broken lantern];rotta
    """

    help_en = """
    change the name and/or aliases of an object

    Usage:
      name <obj> = <newname>;alias1;alias2
      name/en <obj> = <english name>[;alias;alias...]

    Rename an object. Use *obj to rename an account.

    The English name (db.nome_en, shown to whoever plays in English) is
    set with the en switch: it also becomes an alias, like the English
    aliases written after it, which replace those given before.
    "name/en <obj> =" with no name removes it. Otherwise, write it in
    square brackets right after the Italian name (the object's key):
      name lanterna = lanterna rotta[broken lantern];rotta
    """

    key = "@name"
    aliases = ["@rename"]
    locks = "cmd:perm(rename) or perm(Builder)"
    help_category = "Costruzione"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: name <obj> = <nuovonome>[;alias;alias;...]",
                         "Usage: name <obj> = <newname>[;alias;alias;...]"))
            return

        obj = None
        if self.lhs_objs:
            objname = self.lhs_objs[0]["name"]
            if objname.startswith("*") and caller.account:
                obj = caller.account.search(objname.lstrip("*"))
                if obj:
                    if self.rhs_objs[0]["aliases"]:
                        caller.msg(T("Gli account non possono avere alias.",
                                     "Accounts can't have aliases."))
                        return
                    newname = self.rhs
                    if not newname:
                        caller.msg(T("Nessun nome definito!", "No name defined!"))
                        return
                    if not (obj.access(caller, "control") or obj.access(caller, "edit")):
                        caller.msg(T("Non hai il diritto di modificare questo account {obj}.",
                                     "You don't have right to edit this account {obj}.").format(obj=obj))
                        return
                    obj.username = newname
                    obj.save()
                    caller.msg(T("Nome dell'account cambiato in '{nome}'.",
                                 "Account's name changed to '{nome}'.").format(nome=newname))
                    return
            obj = caller.search(objname)
            if not obj:
                return
        if "en" in self.switches:
            self.nome_inglese(obj)
            return
        newname_en = None
        if self.rhs_objs:
            newname, newname_en = separa_inglese(self.rhs_objs[0]["name"])
            aliases = self.rhs_objs[0]["aliases"]
        else:
            newname = self.rhs
            aliases = None
        if not newname and not aliases:
            caller.msg(T("Nessun nome o alias definito!", "No names or aliases defined!"))
            return
        if not (obj.access(caller, "control") or obj.access(caller, "edit")):
            caller.msg(T("Non hai il diritto di modificare {obj}.",
                         "You don't have the right to edit {obj}.").format(obj=obj))
            return
        if newname:
            obj.key = newname
        if newname_en:
            imposta_inglese(obj, nome=newname_en)
        astring = ""
        if aliases:
            [obj.aliases.add(alias) for alias in aliases]
            astring = " (%s)" % ", ".join(aliases)
        if obj.destination:
            obj.flush_from_cache(force=True)
        caller.msg(T("Nome dell'oggetto cambiato in '{nome}'{alias}.",
                     "Object's name changed to '{nome}'{alias}.").format(nome=newname, alias=astring)
                   + nota_inglese(newname_en))

    def nome_inglese(self, obj):
        """name/en: il nome inglese (db.nome_en) e i suoi alias."""
        caller = self.caller
        if not (obj.access(caller, "control") or obj.access(caller, "edit")):
            caller.msg(T("Non hai il diritto di modificare {obj}.",
                         "You don't have the right to edit {obj}.").format(obj=obj))
            return
        if self.rhs_objs and self.rhs_objs[0]["name"]:
            nome_en = self.rhs_objs[0]["name"]
            alias_en = self.rhs_objs[0]["aliases"]
            imposta_inglese(obj, nome=nome_en, alias=alias_en)
            astring = " (%s)" % ", ".join(alias_en) if alias_en else ""
            caller.msg(T("Nome inglese di {obj} impostato su '{nome}'{alias}.",
                         "English name of {obj} set to '{nome}'{alias}.").format(
                obj=obj, nome=nome_en, alias=astring))
        else:
            imposta_inglese(obj, alias=())
            obj.attributes.remove("nome_en")
            caller.msg(T("Tolto il nome inglese di {obj}: vale quello italiano.",
                         "Removed the English name of {obj}: the Italian one applies.").format(obj=obj))
        if obj.destination:
            obj.flush_from_cache(force=True)


class CmdOpen(ObjManipCommand):
    """
    apri una nuova uscita dalla stanza attuale

    Uso:
      open <nuova_uscita>[;alias;alias..][:typeclass] [,<uscita_di_ritorno>[;alias..][:typeclass]]] = <destinazione>

    Crea un'uscita verso la destinazione indicata. L'argomento opzionale
    <uscita_di_ritorno> crea anche un'uscita nella destinazione che
    riporta qui.

    Il nome inglese dell'uscita si scrive fra parentesi quadre subito
    dopo quello italiano (le direzioni come nord o su lo prendono da
    sole):
      open navata[nave];nav, sagrestia[sacristy] = #123
    """

    help_en = """
    open a new exit from the current room

    Usage:
      open <new exit>[;alias;alias..][:typeclass] [,<return exit>[;alias..][:typeclass]]] = <destination>

    Handles the creation of exits. If a destination is given, the exit
    will point there. The optional <return exit> argument also creates
    an exit in the destination that leads back here.

    Exits are named in Italian, the game's base language. The English
    name of an exit goes in square brackets right after the Italian one
    (directions such as nord or su get theirs automatically):
      open navata[nave];nav, sagrestia[sacristy] = #123
    """

    key = "@open"
    locks = "cmd:perm(open) or perm(Builder)"
    help_category = "Costruzione"

    method_type = "cmd_open"

    new_obj_lockstring = "control:id({id}) or perm(Admin);delete:id({id}) or perm(Admin)"

    def create_exit(self, exit_name, location, destination, exit_aliases=None, typeclass=None,
                    exit_name_en=None):
        caller = self.caller
        string = ""
        exit_obj = caller.search(exit_name, location=location, quiet=True, exact=True)
        if len(exit_obj) > 1:
            caller.search(exit_name, location=location, exact=True)
            return None
        if exit_obj:
            exit_obj = exit_obj[0]
            if not exit_obj.destination:
                caller.msg(T(
                    "'{nome}' esiste gia' e non e' un'uscita!\nSe vuoi convertirlo in "
                    "un'uscita, devi prima assegnargli una 'destination'.",
                    "'{nome}' already exists and is not an exit!\nIf you want to convert it "
                    "to an exit, you must assign an object to the 'destination' property first.",
                ).format(nome=exit_name))
                return None
            old_destination = exit_obj.destination
            if old_destination:
                string = T("L'uscita {nome} esiste gia'.",
                           "Exit {nome} already exists.").format(nome=exit_name)
                if old_destination.id != destination.id:
                    exit_obj.destination = destination
                    if exit_aliases:
                        [exit_obj.aliases.add(alias) for alias in exit_aliases]
                    string += T(
                        " Reindirizzata dalla vecchia destinazione '{vecchia}' a"
                        " '{nuova}' e alias aggiornati.",
                        " Redirecting it from its old destination '{vecchia}' to"
                        " '{nuova}' and updating aliases.",
                    ).format(vecchia=old_destination.name, nuova=destination.name)
                else:
                    string += T(" Punta gia' al posto giusto.",
                                " It already points to the correct place.")
                if exit_name_en:
                    da_inglese(exit_obj, exit_name_en)
                    string += nota_inglese(exit_name_en)

        else:
            exit_typeclass, errors = self.get_object_typeclass(
                obj_type="exit", typeclass=typeclass, method=self.method_type
            )
            if errors:
                self.msg(T("|rErrore nella creazione dell'uscita:|n %s", "|rError creating exit:|n %s") % errors)
            if not exit_typeclass:
                return
            exit_obj, errors = exit_typeclass.create(
                exit_name,
                location=location,
                aliases=exit_aliases,
                report_to=caller,
                caller=caller,
                method=self.method_type,
            )
            if errors:
                self.msg(T("|rErrore nella creazione dell'uscita:|n %s", "|rError creating exit:|n %s") % errors)
            if not exit_obj:
                return
            if exit_obj:
                exit_obj.destination = destination
                da_inglese(exit_obj, exit_name_en)
                string = (
                    ""
                    if not exit_aliases
                    else " (alias: %s)" % ", ".join([str(e) for e in exit_aliases])  # non tradurre
                )
                string = T(
                    "Creata la nuova uscita '{nome}' da {da} a {a}{alias}.",
                    "Created new exit '{nome}' from {da} to {a}{alias}.",
                ).format(nome=exit_name, da=location.name, a=destination.name, alias=string)
                string += nota_inglese(exit_name_en)
            else:
                string = T("Errore: uscita non creata.", "Error: exit not created.")
        caller.msg(string)
        return exit_obj

    def parse(self):
        super().parse()
        estrai_inglese(self.lhs_objs)
        self.location = self.caller.location
        if not self.args or not self.rhs:
            self.msg(T(
                "Uso: open <nuova_uscita>[;alias...][:typeclass]"
                "[,<uscita_di_ritorno>[;alias..][:typeclass]]] "
                "= <destinazione>",
                "Usage: open <new exit>[;alias...][:typeclass]"
                "[,<return exit>[;alias..][:typeclass]]] "
                "= <destination>",
            ))
            raise InterruptCommand
        if not self.location:
            self.msg(T("Non puoi creare un'uscita da una posizione inesistente.",
                       "You cannot create an exit from a None-location."))
            raise InterruptCommand
        self.destination = self.caller.search(self.rhs, global_search=True)
        if not self.destination:
            raise InterruptCommand
        self.exit_name = self.lhs_objs[0]["name"]
        self.exit_aliases = self.lhs_objs[0]["aliases"]
        self.exit_typeclass = self.lhs_objs[0]["option"]
        self.exit_name_en = self.lhs_objs[0]["name_en"]

    def func(self):
        ok = self.create_exit(
            self.exit_name, self.location, self.destination, self.exit_aliases, self.exit_typeclass,
            exit_name_en=self.exit_name_en,
        )
        if not ok:
            return
        if len(self.lhs_objs) > 1:
            back_exit_name = self.lhs_objs[1]["name"]
            back_exit_aliases = self.lhs_objs[1]["aliases"]
            back_exit_typeclass = self.lhs_objs[1]["option"]
            self.create_exit(
                back_exit_name,
                self.destination,
                self.location,
                back_exit_aliases,
                back_exit_typeclass,
                exit_name_en=self.lhs_objs[1]["name_en"],
            )
