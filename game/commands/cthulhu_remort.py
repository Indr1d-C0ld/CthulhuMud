"""
Comando REMORT (Fase K, nona tornata): vedi world/remort.py per le note
sulla fonte e sulle scelte di design. Confermato come comando IMMORTAL,
non self-service (helps/remort2.txt) - stesso pattern gia' usato per
SUBRACE (commands/cthulhu_sottorazze.py).
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.lingua import T
from world.remort import remort


class CmdRemort(MuxCommand):
    """
    (staff) remorta un personaggio che ha raggiunto il livello richiesto

    Uso:
      remort <personaggio>

    Riporta il personaggio al livello 3, dimezzandone HP/mana/movimento
    massimi, intaccando leggermente qualche skill a caso, ma mantenendo
    oro/equipaggiamento/clan e sbloccando l'accesso al canale REMTALK.
    Disconnette la sessione del giocatore al termine: come da fonte, alla
    riconnessione il personaggio si ritrova di nuovo al livello 3.
    """

    help_en = """
    (staff) remort a character who has reached the required level

    Usage:
      remort <character>

    Takes the character back to level 3, halving their maximum
    HP/mana/movement and slightly wearing down a few random skills, but
    keeping gold/equipment/clan and unlocking access to the REMTALK channel.
    Disconnects the player's session at the end: as in the source, on
    reconnecting the character finds themselves at level 3 again.
    """

    key = "remort"
    locks = "cmd:perm(Builder)"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: remort <personaggio>", "Usage: remort <character>"))
            return
        bersaglio = caller.search(self.args.strip())
        if not bersaglio:
            return
        # Audit del 15 dicembre 2026 (ACC-11): `remort here` (o un PNG)
        # finiva in un traceback; il remort vale solo per chi gioca.
        if not bersaglio.is_typeclass("typeclasses.characters.Character", exact=False):
            caller.msg(T("{nome} non e' un personaggio giocante: REMORT vale solo per i giocatori.",
                         "{nome} is not a player character: REMORT only works on players.").format(
                nome=bersaglio.key))
            return
        ok, messaggio = remort(bersaglio)
        caller.msg(messaggio)
        if not ok:
            return
        from commands.cthulhu_staff import staff_evento

        staff_evento(self, f"remort {bersaglio.key} (#{bersaglio.id})", bersaglio_id=bersaglio.id)  # non tradurre
        bersaglio.msg(T(
            "|mQualcosa dentro di te si spezza e si riforma: la tua carriera ricomincia, "
            "piu' leggera ma non da zero. Sarai disconnesso/a a breve.|n",
            "|mSomething within you breaks and re-forms: your career begins anew, "
            "lighter but not from nothing. You will be disconnected shortly.|n",
        ))
        account = bersaglio.account
        if account:
            for sessione in list(account.sessions.all()):
                sessione.msg(T("Il processo di remort e' completo. Riconnettiti per continuare.",
                                "The remort process is complete. Reconnect to continue."))
                account.disconnect_session_from_account(sessione)
