"""
TAME/ORDER (Fase K, nona tornata): vedi world/seguaci.py per le note
sulla fonte. RECRUIT non ha un comando dedicato (funziona da solo,
agganciato a typeclasses/rooms.py).
"""

from evennia import Command

from world.lingua import T
from world.seguaci import tenta_tame, ordina


class CmdTame(Command):
    """
    prova ad addomesticare una creatura

    Uso:
      tame <bersaglio>

    Funziona solo su creature non senzienti, non-morte o prive di una
    seppur minima intelligenza naturale - nessun mostro del bestiario
    lo e'. Costa 200 movimento.
    """

    help_en = """
    try to tame a creature

    Usage:
      tame <target>

    Works only on creatures that are not sentient, not undead and
    without even a small amount of natural intelligence - no monster of
    the bestiary qualifies. Costs 200 movement.
    """

    key = "tame"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: tame <bersaglio>", "Usage: tame <target>"))
            return
        bersaglio = caller.search(self.args.strip())
        if not bersaglio:
            return
        ok, messaggio = tenta_tame(caller, bersaglio)
        caller.msg(messaggio)
        if ok:
            caller.location.msg_contents(
                T("{bersaglio} si acquieta e inizia a seguire {padrone}.",
                  "{bersaglio} calms down and starts following {padrone}."),
                mapping={"bersaglio": bersaglio, "padrone": caller}, exclude=[caller])


class CmdOrder(Command):
    """
    comanda i tuoi seguaci

    Uso:
      order <seguace> <comando>
      order all <comando>

    Sei responsabile delle azioni dei tuoi seguaci.
    """

    help_en = """
    command your followers

    Usage:
      order <follower> <command>
      order all <command>

    You are responsible for the actions of your followers.
    """

    key = "order"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: order <seguace>/all <comando>", "Usage: order <follower>/all <command>"))
            return
        ok, messaggio = ordina(caller, self.args.strip())
        caller.msg(messaggio)
