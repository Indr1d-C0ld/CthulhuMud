"""
ASK, NOTEBOOK, COMBINE e CHOOSE: parlare con i personaggi del mondo e
condurre un'indagine (22 dicembre 2026, vedi world/caso_harlow.py per il
caso guidato e world/indagini/ per tutti gli altri).

Comandi NUOVI del porting: la fonte faceva reagire i PNG solo alle parole
dette con SAY (world/events.py), che resta com'era.
"""

import re

from commands.command import Command
from world import indagini
from world.lingua import N, T, nome_per, unisci

# Parole che non contano ne' per trovare il PNG ne' per l'argomento
_VUOTE = {
    "a", "ad", "al", "alla", "allo", "all", "di", "del", "della", "dello", "dei", "delle", "dell",
    "su", "sul", "sulla", "sui", "il", "lo", "la", "i", "gli", "le", "l", "un", "una", "con", "per",
    "about", "the", "to", "of", "an", "with", "for", "his", "dr", "dottor", "doctor", "uno", "in",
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
                    and not o.db.bestiario_chiave and not o.db.invasore and not o.db.caso_di
                    and o.access(caller, "view", default=True)]
        parole = _parole(self.args)
        if not parole:
            if not presenti:
                caller.msg(T("Qui non c'e' nessuno con cui parlare.", "There is no one to talk to here."))
                return
            caller.msg(T("Uso: ask <personaggio> [argomento]. Qui c'e': {nomi}.",
                         "Usage: ask <character> [topic]. Here you find: {nomi}.").format(
                nomi=unisci(", ", [N(p) for p in presenti])))
            return
        # Il PNG che riconosce piu' parole; a pari merito quello nominato per
        # primo: in ASK PRUETT MAN l'uomo e' l'argomento
        punti = []
        for png in presenti:
            posti = [i for i, parola in enumerate(parole) if parola in _nomi(png)]
            punti.append((len({parole[i] for i in posti}), -posti[0] if posti else 0, png))
        punti = [(quante, png) for quante, _posto, png in sorted(punti, key=lambda v: v[:2], reverse=True)]
        migliore = punti[0] if punti else (0, None)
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

        if parla_con(caller, png, argomento) or indagini.parla_con(caller, png, argomento):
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
    il tuo taccuino: indizi, deduzioni e casi aperti

    Uso:
      notebook
      notebook <caso>
      notebook hint

    Mostra a che punto sono le tue indagini: gli indizi trovati guardando i
    luoghi e parlando con la gente, e quello che ne hai dedotto. La parola
    in evidenza davanti a ogni indizio e' quella da usare con COMBINE. Con
    NOTEBOOK HINT hai un suggerimento, se non sai piu' dove andare.
    """

    help_en = """
    your notebook: clues, deductions and open cases

    Usage:
      notebook
      notebook <case>
      notebook hint

    Shows how your investigations stand: the clues you found by looking at
    places and talking with people, and what you deduced from them. The
    highlighted word before each clue is the one to use with COMBINE.
    NOTEBOOK HINT gives you a suggestion if you no longer know where to go.
    """

    key = "notebook"
    aliases = ["clues"]
    locks = "cmd:all()"

    def func(self):
        from world import caso_harlow

        caller = self.caller
        testo = self.args.strip().lower()
        harlow_aperto = caso_harlow.NON_INIZIATO < caso_harlow.tappa(caller) < caso_harlow.CONCLUSO
        in_corso = indagini.casi_in_corso(caller)

        if testo in ("hint", "help", "aiuto", "suggerimento"):
            suggerimenti = [unisci("", ["|y", c.titolo, "|n: ", c.aiuto(caller)]) for c in in_corso]
            if harlow_aperto:
                # Il caso guidato dice sempre il prossimo passo
                suggerimenti.insert(0, unisci("", ["|y", caso_harlow.TITOLO, "|n: ",
                                                   caso_harlow.OBIETTIVI[caso_harlow.tappa(caller)]]))
            if not suggerimenti:
                suggerimenti = [T("Non hai indagini aperte. |wINCARICHI LIST|n dice dove cominciarne una.",
                                  "You have no open investigations. |wQUEST LIST|n says where to begin one.")]
            caller.msg(unisci("\n", suggerimenti))
            return

        if testo:
            parole = set(_parole(testo))
            if parole & set(_parole(str(caso_harlow.TITOLO.per("it"))) + _parole(str(caso_harlow.TITOLO.per("en")))) \
                    - {"caso", "case"}:
                caller.msg(caso_harlow.taccuino(caller))
                return
            for caso in indagini.casi():
                nomi = set(_parole(str(caso.titolo.per("it"))) + _parole(str(caso.titolo.per("en"))))
                if parole & nomi and caso.stato(caller).fase != indagini.NON_INIZIATO:
                    caller.msg(caso.taccuino(caller))
                    return
            caller.msg(T("Nel taccuino non c'e' nessun caso con quel nome.",
                         "There is no case by that name in your notebook."))
            return

        if in_corso:
            if harlow_aperto:
                caller.msg(caso_harlow.taccuino(caller))
            for caso in in_corso:
                caller.msg(caso.taccuino(caller))
            return
        caller.msg(caso_harlow.taccuino(caller))
        if caso_harlow.tappa(caller) == caso_harlow.CONCLUSO:
            nuovi = [c for c in indagini.casi() if c.stato(caller).fase == indagini.NON_INIZIATO]
            for caso in nuovi:
                caller.msg(unisci("", ["\n|y", caso.titolo, "|n. ", caso.inizio]))


class CmdCombine(Command):
    """
    unisce due indizi del taccuino, per capire che cosa li lega

    Uso:
      combine <indizio> <indizio>

    Gli indizi si chiamano con la parola in evidenza nel taccuino. Se fra i
    due c'e' un nesso nasce una deduzione, e le deduzioni aprono la strada
    alla soluzione. Se il nesso non c'e', la mente vacilla un poco: meglio
    pensarci, prima di provarli tutti.
    """

    help_en = """
    link two clues in your notebook, to see what binds them

    Usage:
      combine <clue> <clue>

    Name each clue with the word highlighted in your notebook. If the two
    are linked you make a deduction, and deductions open the way to the
    solution. If they are not, your mind falters a little: better to think
    it over before trying them all.
    """

    key = "combine"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        aperti = [c for c in indagini.casi() if c.stato(caller).aperto]
        if not aperti:
            caller.msg(T("Non hai indagini aperte su cui ragionare.", "You have no open investigations to think over."))
            return
        parole = _parole(self.args)
        nominati = []
        for caso in aperti:
            nominati = caso.indizi_nominati(caso.stato(caller), parole)
            if len(nominati) == 2:
                caso.collega(caller, *nominati)
                return
        caller.msg(T("Uso: combine <indizio> <indizio>, con le parole in evidenza nel taccuino (NOTEBOOK).",
                     "Usage: combine <clue> <clue>, with the words highlighted in your NOTEBOOK."))


class CmdChoose(Command):
    """
    decide come finisce un'indagine, quando sai abbastanza

    Uso:
      choose
      choose <scelta>

    Da solo mostra le possibilita' che hai davanti. Funziona solo nel luogo
    in cui il caso si decide, e solo dopo averne capito l'essenziale. Una
    scelta non si puo' rifare.
    """

    help_en = """
    decide how an investigation ends, once you know enough

    Usage:
      choose
      choose <option>

    On its own it shows the options before you. It only works in the place
    where the case is decided, and only once you have understood what
    matters. A choice cannot be made again.
    """

    key = "choose"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        for caso in indagini.casi():
            stato = caso.stato(caller)
            scelte = caso.scelte(caso, caller, stato) if caso.scelte else None
            if scelte is None:
                continue
            parole = _parole(self.args)
            if parole:
                caso.scegli(caso, caller, stato, parole)
            else:
                caller.msg(scelte)
            return
        caller.msg(T("Qui, adesso, non hai niente da decidere.", "There is nothing for you to decide here and now."))
