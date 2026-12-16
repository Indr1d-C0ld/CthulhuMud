"""
FOLLOW/GROUP (Fase K, tredicesima tornata): vedi world/gruppo.py per le
note sulla fonte e sulle scelte di design.
"""

from evennia import Command

from world.lingua import T
from world.gruppo import (
    tenta_follow, tenta_nofollow, tenta_group, gtell, dividi_oro,
)


class CmdFollow(Command):
    """
    segui un altro personaggio

    Uso:
      follow <personaggio>
      follow me

    Ti mette al seguito di un altro personaggio, spostandoti con lui/lei
    da una stanza all'altra. FOLLOW ME (o te stesso/a) per smettere.
    """

    help_en = """
    follow another character

    Usage:
      follow <character>
      follow me

    Makes you tag along behind another character, following them from
    room to room. FOLLOW ME (or yourself) to stop.
    """

    key = "follow"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        ok, messaggio = tenta_follow(caller, self.args.strip())
        if messaggio:
            caller.msg(messaggio)


class CmdNofollow(Command):
    """
    rifiuta nuovi seguaci, o allontana chi ti segue

    Uso:
      nofollow
      nofollow <personaggio>

    Senza argomenti, alterna se accetti o meno nuovi FOLLOW su di te
    (congedando anche chi gia' ti segue). Con un nome, allontana solo
    quel seguace.
    """

    help_en = """
    refuse new followers, or send away someone who follows you

    Usage:
      nofollow
      nofollow <character>

    Without arguments, toggles whether you accept new FOLLOWs (also
    dismissing those already following you). With a name, sends away
    only that follower.
    """

    key = "nofollow"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        ok, messaggio = tenta_nofollow(caller, self.args.strip())
        if messaggio:
            caller.msg(messaggio)


class CmdGroup(Command):
    """
    gestisci il tuo gruppo

    Uso:
      group
      group <personaggio>

    Senza argomenti, mostra chi fa parte del tuo gruppo. Con un nome,
    aggiunge al gruppo un personaggio che ti sta gia' seguendo, o lo
    espelle se ne fa gia' parte.
    """

    help_en = """
    manage your group

    Usage:
      group
      group <character>

    Without arguments, shows who is in your group. With a name, adds to
    the group a character who is already following you, or removes them
    if they are already a member.
    """

    key = "group"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        ok, messaggio = tenta_group(caller, self.args.strip())
        if messaggio:
            caller.msg(messaggio)


class CmdGtell(Command):
    """
    parla con il tuo gruppo

    Uso:
      gtell <messaggio>
    """

    help_en = """
    talk to your group

    Usage:
      gtell <message>
    """

    key = "gtell"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: gtell <messaggio>", "Usage: gtell <message>"))
            return
        ok, messaggio = gtell(caller, self.args.strip())
        if messaggio:
            caller.msg(messaggio)


class CmdSplit(Command):
    """
    dividi il tuo oro con il gruppo

    Uso:
      split
    """

    help_en = """
    split your gold with the group

    Usage:
      split
    """

    key = "split"
    locks = "cmd:all()"
    help_category = "CthulhuMud"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        ok, messaggio = dividi_oro(caller)
        caller.msg(messaggio)


class CmdAutosplit(Command):
    """
    alterna la divisione automatica del bottino nel gruppo

    Uso:
      autosplit
    """

    help_en = """
    toggle automatic splitting of loot within the group

    Usage:
      autosplit
    """

    key = "autosplit"
    locks = "cmd:all()"
    help_category = "CthulhuMud"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        caller.db.autosplit = not caller.db.autosplit
        stato = T("attivo", "on") if caller.db.autosplit else T("disattivo", "off")
        caller.msg(T("Autosplit ora {stato}.", "Autosplit is now {stato}.").format(stato=stato))


class CmdAutoassist(Command):
    """
    alterna l'assistenza automatica ai compagni di gruppo

    Uso:
      autoassist
    """

    help_en = """
    toggle automatically assisting your group mates

    Usage:
      autoassist
    """

    key = "autoassist"
    locks = "cmd:all()"
    help_category = "CthulhuMud"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        caller.db.autoassist = not caller.db.autoassist
        stato = T("attivo", "on") if caller.db.autoassist else T("disattivo", "off")
        caller.msg(T("Autoassist ora {stato}.", "Autoassist is now {stato}.").format(stato=stato))
