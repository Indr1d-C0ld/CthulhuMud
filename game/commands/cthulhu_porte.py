"""
OPEN/CLOSE/LOCK/UNLOCK/PICK (Fase K, nona tornata): vedi world/porte.py
per le note sulla fonte e sulla semplificazione dichiarata (solo porte/
uscite, non contenitori - nessuno esiste ancora nel nostro mondo).

Confermato dalla fonte (helps/open.txt): "players must specify the
direction of the door, not its name" - qui i comandi accettano quindi
sempre e solo una direzione, mai un nome di stanza o di oggetto.
"""

from evennia import Command

from world.lingua import T
# Audit del 15 dicembre 2026 (CMB-31): «la porta verso nord», non solo «nord»
from world.porte import porta, trova_uscita, apri, chiudi, blocca, sblocca, tenta_scasso


class CmdOpenPorta(Command):
    """
    apri una porta

    Uso:
      open <direzione>
    """

    help_en = """
    open a door

    Usage:
      open <direction>
    """

    key = "open"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: open <direzione>", "Usage: open <direction>"))
            return
        uscita = trova_uscita(caller, self.args.strip())
        if not uscita:
            caller.msg(T("Non c'e' nessuna porta in quella direzione.", "There is no door in that direction."))
            return
        ok, messaggio = apri(caller, uscita)
        if ok:
            caller.location.msg_contents(
                T("{attore} apre {porta}.", "{attore} opens {porta}."),
                # Audit del 15 dicembre 2026 (LIN-11d): «the door to ...» per le uscite non cardinali
                mapping={"attore": caller, "porta": porta(uscita)}, exclude=[caller])
        caller.msg(messaggio)


class CmdClosePorta(Command):
    """
    chiudi una porta

    Uso:
      close <direzione>
    """

    help_en = """
    close a door

    Usage:
      close <direction>
    """

    key = "close"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: close <direzione>", "Usage: close <direction>"))
            return
        uscita = trova_uscita(caller, self.args.strip())
        if not uscita:
            caller.msg(T("Non c'e' nessuna porta in quella direzione.", "There is no door in that direction."))
            return
        ok, messaggio = chiudi(caller, uscita)
        if ok:
            caller.location.msg_contents(
                T("{attore} chiude {porta}.", "{attore} closes {porta}."),
                # Audit del 15 dicembre 2026 (LIN-11d): «the door to ...» per le uscite non cardinali
                mapping={"attore": caller, "porta": porta(uscita)}, exclude=[caller])
        caller.msg(messaggio)


class CmdLockPorta(Command):
    """
    chiudi a chiave una porta

    Uso:
      lock <direzione>

    Devi tenere in mano la chiave e la porta deve essere gia' chiusa.
    """

    help_en = """
    lock a door

    Usage:
      lock <direction>

    You must hold the key, and the door must already be closed.
    """

    key = "lock"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: lock <direzione>", "Usage: lock <direction>"))
            return
        uscita = trova_uscita(caller, self.args.strip())
        if not uscita:
            caller.msg(T("Non c'e' nessuna porta in quella direzione.", "There is no door in that direction."))
            return
        chiave = next((o for o in caller.contents if o.db.e_chiave), None)
        ok, messaggio = blocca(caller, uscita, chiave)
        caller.msg(messaggio)


class CmdUnlockPorta(Command):
    """
    apri la serratura di una porta

    Uso:
      unlock <direzione>

    Devi tenere in mano la chiave giusta.
    """

    help_en = """
    unlock a door

    Usage:
      unlock <direction>

    You must hold the right key.
    """

    key = "unlock"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: unlock <direzione>", "Usage: unlock <direction>"))
            return
        uscita = trova_uscita(caller, self.args.strip())
        if not uscita:
            caller.msg(T("Non c'e' nessuna porta in quella direzione.", "There is no door in that direction."))
            return
        # Audit del 15 dicembre 2026 (CMB-31): la chiave apre la porta da
        # entrambi i lati
        from world.porte import lato_opposto
        lati = [lato for lato in (uscita, lato_opposto(uscita)) if lato is not None]
        chiave = next((o for o in caller.contents if o.db.e_chiave and o.db.apre in lati), None)
        ok, messaggio = sblocca(caller, uscita, chiave)
        caller.msg(messaggio)


class CmdPick(Command):
    """
    scassina una serratura senza chiave

    Uso:
      pick <direzione>

    Richiede la skill Scasso. STAND per interrompere il tentativo (non
    e' un'azione che si prolunga nel tempo in questo porting).
    """

    help_en = """
    pick a lock without a key

    Usage:
      pick <direction>

    Requires the Pick Lock skill. STAND to stop the attempt (in this
    port it is not an action that lasts over time).
    """

    key = "pick"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: pick <direzione>", "Usage: pick <direction>"))
            return
        uscita = trova_uscita(caller, self.args.strip())
        if not uscita:
            caller.msg(T("Non c'e' nessuna porta in quella direzione.", "There is no door in that direction."))
            return
        ok, messaggio = tenta_scasso(caller, uscita)
        caller.msg(messaggio)
