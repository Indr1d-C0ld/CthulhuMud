"""
ASK e NOTEBOOK: parlare con i personaggi del mondo e tenere il filo di
un'indagine (22 dicembre 2026, vedi world/caso_harlow.py).

Comandi NUOVI del porting: la fonte faceva reagire i PNG solo alle parole
dette con SAY (world/events.py), che resta com'era.
"""

import re

from commands.command import Command
from world.lingua import N, T, nome_per, unisci

# Parole che non contano ne' per trovare il PNG ne' per l'argomento
_VUOTE = {
    "a", "ad", "al", "alla", "allo", "all", "di", "del", "della", "dello", "dei", "delle", "dell",
    "su", "sul", "sulla", "sui", "il", "lo", "la", "i", "gli", "le", "l", "un", "una", "con", "per",
    "about", "the", "to", "of", "an", "with", "for", "his", "dr", "dottor", "doctor", "uno",
}  # non tradurre


def _parole(testo):
    return [p for p in re.findall(r"[^\W_]+", (testo or "").lower()) if p not in _VUOTE]


def _nomi(png):
    nomi = set()
    for nome in [png.key, nome_per(png, "en")] + list(png.aliases.all()):
        nomi.update(p for p in _parole(str(nome)) if len(p) > 2)
    return nomi


class CmdAsk(Command):
    """
    parla con un personaggio del mondo

    Uso:
      ask <personaggio>
      ask <personaggio> <argomento>

    Senza argomento, il personaggio ti dice quello che ha da dirti; con un
    argomento, risponde su quello. Per esempio: CHIEDI ARMITAGE, CHIEDI PYM
    CANTINE. Non tutti hanno qualcosa da raccontare. Quello che dici con
    SAY lo sentono invece tutti i presenti.
    """

    help_en = """
    talk with a character of the world

    Usage:
      ask <character>
      ask <character> <topic>

    With no topic, the character tells you whatever they have to say; with
    a topic, they answer about that. For example: ASK ARMITAGE, ASK PYM
    CELLARS. Not everyone has a story to tell. What you say with SAY, on
    the other hand, is heard by everyone present.
    """

    key = "ask"
    aliases = ["talk"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        stanza = caller.location
        if stanza is None:
            return
        presenti = [o for o in stanza.contents
                    if o is not caller and o.is_typeclass("typeclasses.npcs.NPC", exact=False)
                    and not o.db.bestiario_chiave and not o.db.caso_di and o.access(caller, "view", default=True)]
        parole = _parole(self.args)
        if not parole:
            if not presenti:
                caller.msg(T("Qui non c'e' nessuno con cui parlare.", "There is no one to talk to here."))
                return
            caller.msg(T("Uso: ask <personaggio> [argomento]. Qui c'e': {nomi}.",
                         "Usage: ask <character> [topic]. Here you find: {nomi}.").format(
                nomi=unisci(", ", [N(p) for p in presenti])))
            return
        # Il PNG che riconosce piu' parole
        punti = [(len(set(parole) & _nomi(p)), p) for p in presenti]
        migliore = max(punti, key=lambda v: v[0], default=(0, None))
        if not migliore[0]:
            caller.msg(T("Qui non c'e' nessuno con quel nome a cui chiedere.",
                         "There is no one by that name to ask here."))
            return
        png = migliore[1]
        if (caller.db.stati or {}).get("muto"):
            caller.msg(T("Non riesci a emettere alcun suono!", "You can't make a sound!"))
            return
        argomento = [p for p in parole if p not in _nomi(png)]
        stanza.msg_contents(T("{chi} parla a bassa voce con {png}.", "{chi} talks quietly with {png}."),
                            mapping={"chi": caller, "png": png}, exclude=[caller])

        from world.caso_harlow import parla_con

        if parla_con(caller, png, argomento):
            return
        if png.attributes.get("negozio"):
            caller.msg(T("{png} indica la merce. (LIST la mostra, BUY compra.)",
                         "{png} points at the goods. (LIST shows them, BUY buys.)").format(png=N(png)))
        elif png.attributes.get("terapeuta"):
            caller.msg(T("{png} ti osserva con attenzione professionale. (THERAPY mostra le cure.)",
                         "{png} studies you with professional care. (THERAPY shows the treatments.)").format(png=N(png)))
        elif png.attributes.get("skills_insegnabili"):
            caller.msg(T("{png} puo' insegnarti qualcosa. (HELP LEARN spiega come.)",
                         "{png} can teach you something. (HELP LEARN explains how.)").format(png=N(png)))
        else:
            caller.msg(T("{png} non ha niente da dirti su questo.",
                         "{png} has nothing to tell you about that.").format(png=N(png)))


class CmdNotebook(Command):
    """
    il tuo taccuino: gli indizi raccolti e il prossimo passo

    Uso:
      notebook

    Mostra a che punto e' la tua indagine: gli indizi trovati guardando i
    luoghi e parlando con la gente, e che cosa fare adesso.
    """

    help_en = """
    your notebook: the clues you gathered and the next step

    Usage:
      notebook

    Shows how your investigation stands: the clues you found by looking at
    places and talking with people, and what to do next.
    """

    key = "notebook"
    aliases = ["clues"]
    locks = "cmd:all()"

    def func(self):
        from world.caso_harlow import taccuino

        self.caller.msg(taccuino(self.caller))
