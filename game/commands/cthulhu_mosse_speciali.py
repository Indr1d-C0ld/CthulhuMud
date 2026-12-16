"""
KICK/BASH/TRIP/DISARM/DIRT/BACKSTAB (Fase K, ventiduesima tornata):
vedi world/mosse_speciali.py per le note sulla fonte e le scelte di
design. Ognuna richiede una skill gia' presente nel registro
(world/skills.py) e gia' assegnata a molte professioni, ma priva di
comando/effetto fino a questa tornata.
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.lingua import T
from world.mosse_speciali import (
    tenta_kick, tenta_bash, tenta_trip, tenta_disarm,
    tenta_dirt_kicking, tenta_backstab,
)


# Una mossa speciale per round (il round di combattimento dura 3 secondi,
# typeclasses/scripts.py:CombatRoundScript).
ATTESA_FRA_MOSSE = 3.0


def _trova_bersaglio(caller, testo, skill_id):
    """Bersaglio di una mossa speciale, dopo i controlli comuni.

    Audit del 15 dicembre 2026 (CMB-2, CMB-3): le mosse non chiedevano la
    skill (che il modulo dichiarava necessaria), non avevano attesa (60
    calci in 4 secondi, tutti eseguiti) e non consultavano le regole PK
    (un newbie, immune a KILL, si uccideva a calci). Ora: la skill deve
    essere conosciuta, una mossa per round, e il bersaglio passa da
    world.pk.aggredisci, come ogni azione ostile volontaria."""
    import time

    from world.pk import aggredisci, e_intoccabile, messaggio_intoccabile

    if skill_id not in (getattr(caller.db, "skills", None) or {}):
        caller.msg(T("Non conosci questa tecnica.", "You don't know this technique."))
        return None
    if not testo:
        caller.msg(T("Contro chi?", "Against whom?"))
        return None
    bersaglio = caller.search(testo.strip())
    if not bersaglio:
        return None
    # NPC di servizio (NPC.intoccabile): fermati qui, prima della mossa. Piu' a valle
    # il danno verrebbe comunque annullato, ma la mossa annuncerebbe "per 5
    # danni!" senza infliggerne nessuno; e sgambetto, disarmo e terra negli
    # occhi colpiscono senza fare danno.
    if e_intoccabile(bersaglio):
        caller.msg(messaggio_intoccabile(bersaglio))
        return None
    if not hasattr(bersaglio, "avvia_combattimento"):
        caller.msg(T("Non puoi farlo a questo.", "You can't do that to this."))
        return None
    if not aggredisci(caller, bersaglio):
        return None
    adesso = time.time()
    if (caller.ndb.prossima_mossa or 0) > adesso:
        caller.msg(T("Non hai ancora ritrovato la posizione per un'altra mossa.",
                     "You haven't yet found your footing for another move."))
        return None
    caller.ndb.prossima_mossa = adesso + ATTESA_FRA_MOSSE
    return bersaglio


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): fonte
# originale helps/kick.txt.
class CmdKick(MuxCommand):
    """
    sferra un calcio extra al tuo avversario

    Uso:
      kick <bersaglio>

    Un tentativo fallito ti sbilancia, penalizzando i tuoi prossimi
    colpi.
    """

    help_en = """
    deliver an extra kick to your opponent

    Usage:
      kick <target>

    A failed attempt throws you off balance, penalizing your next
    blows.
    """
    key = "kick"
    locks = "cmd:all()"

    def func(self):
        bersaglio = _trova_bersaglio(self.caller, self.args, "kick")
        if bersaglio:
            tenta_kick(self.caller, bersaglio)


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): fonte
# originale helps/bash.txt.
class CmdBash(MuxCommand):
    """
    tenta di mandare in ginocchio il tuo avversario

    Uso:
      bash <bersaglio>

    Se riesce, il bersaglio finisce a terra: piu' vulnerabile e
    incapace di fuggire finche' non si rialza.
    """

    help_en = """
    try to bash your opponent to their knees

    Usage:
      bash <target>

    If it works, the target ends up on the ground: more vulnerable and
    unable to flee until they get back up.
    """
    key = "bash"
    locks = "cmd:all()"

    def func(self):
        bersaglio = _trova_bersaglio(self.caller, self.args, "bash")
        if bersaglio:
            tenta_bash(self.caller, bersaglio)


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): fonte
# originale helps/trip.txt.
class CmdTrip(MuxCommand):
    """
    fai cadere a terra il tuo avversario

    Uso:
      trip <bersaglio>

    Se riesce, il bersaglio finisce a terra: piu' vulnerabile e
    incapace di fuggire finche' non si rialza.
    """

    help_en = """
    knock your opponent to the ground

    Usage:
      trip <target>

    If it works, the target ends up on the ground: more vulnerable and
    unable to flee until they get back up.
    """
    key = "trip"
    locks = "cmd:all()"

    def func(self):
        bersaglio = _trova_bersaglio(self.caller, self.args, "trip")
        if bersaglio:
            tenta_trip(self.caller, bersaglio)


class CmdDisarm(MuxCommand):
    """
    fai cadere l'arma di mano al tuo avversario

    Uso:
      disarm <bersaglio>
    """

    help_en = """
    knock the weapon out of your opponent's hand

    Usage:
      disarm <target>
    """
    key = "disarm"
    locks = "cmd:all()"

    def func(self):
        bersaglio = _trova_bersaglio(self.caller, self.args, "disarm")
        if bersaglio:
            tenta_disarm(self.caller, bersaglio)


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): fonte
# originale helps/dirt_kicking.txt.
class CmdDirtKicking(MuxCommand):
    """
    tira della terra negli occhi del tuo avversario

    Uso:
      dirt <bersaglio>

    Lo acceca temporaneamente, un piccolo vantaggio finche' non si
    ripulisce gli occhi.
    """

    help_en = """
    kick dirt into your opponent's eyes

    Usage:
      dirt <target>

    Blinds them temporarily, a slight advantage until they clear
    their eyes.
    """
    key = "dirt"
    aliases = ["dirtkick"]
    locks = "cmd:all()"

    def func(self):
        bersaglio = _trova_bersaglio(self.caller, self.args, "dirt_kicking")
        if bersaglio:
            tenta_dirt_kicking(self.caller, bersaglio)


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): fonte
# originale helps/backstab.txt.
class CmdBackstab(MuxCommand):
    """
    pugnala alle spalle il tuo avversario

    Uso:
      backstab <bersaglio>

    Un danno molto piu' alto del normale, che scala con il tuo
    livello e le tue skill.
    """

    help_en = """
    stab your opponent in the back

    Usage:
      backstab <target>

    Much higher damage than normal, scaling with your level and
    your skills.
    """
    key = "backstab"
    locks = "cmd:all()"

    def func(self):
        bersaglio = _trova_bersaglio(self.caller, self.args, "backstab")
        if bersaglio:
            tenta_backstab(self.caller, bersaglio)
