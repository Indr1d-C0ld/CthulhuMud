"""
Il comando DREAM (Fase E, quinta tornata; formula/gap completati nella
ventiseiesima tornata - vedi world/dreamlands.py per la logica e le
citazioni della fonte): l'accesso alle Dreamlands tramite il sogno,
citato nel Dossier Miskatonic ("Dreamlands: Dimensione onirica
parallela, raggiungibile via DREAM WALK, con rischi propri - morte in
sogno puo' disallineare respawn/cadavere").

Il rischio scelto col committente e' quello "lieve", che si scopre
essere gia' il comportamento di default del sistema di morte (M3,
world/combat.py:_morte_personaggio): il cadavere resta sempre dove si
muore, il respawn va sempre alla propria stanza RESPAWN nel mondo
reale. Morire nelle Dreamlands lascia quindi gia' naturalmente il
cadavere li' dentro, irraggiungibile finche' non si torna a sognare.
Non serve nessuna modifica al sistema di morte: serve solo il modo di
entrare e uscire dal sogno.

Sintassi: il comando qui si chiama DREAM/WAKE (non DREAM WALK/DREAM
AWAKEN come nella sintassi letterale della fonte) - deviazione minore
mai discussa esplicitamente col committente, lasciata com'era per non
rompere l'uso gia' consolidato in questo porting.
"""

import random

from evennia import Command

from world.dreamlands import (
    in_dreamlands, get_crocevia, get_destinazione_ingresso, sveglia_da_sogno,
    fluttua_skill_casuali, PROBABILITA_INCUBO_SENZA_SKILL, BONUS_TRANCE,
)
from world.colori import DREAMLANDS, ORRORE_MAGIA, RESET
from world.lingua import T


class CmdDream(Command):
    """
    prova ad addormentarti e a scivolare nelle Dreamlands

    Uso:
      dream

    Tenta di farti addormentare e proiettarti nelle Dreamlands, la
    dimensione onirica parallela. La probabilita' di riuscita dipende
    dalla skill Sognare (Dreaming, aiutata dalla Saggezza) e dalla tua
    Sanity: piu' la tua mente e' provata, piu' facilmente scivola nel
    sogno - ma senza la skill rischi di finire intrappolato/a in un
    incubo pericoloso invece che in un sogno normale.

    Non puoi usare questo comando se sei gia' nelle Dreamlands (usa
    invece wake per svegliarti).

    Attenzione: se muori nelle Dreamlands, ti risveglierai comunque
    sano e salvo nel mondo reale - ma il tuo cadavere e i tuoi
    oggetti resteranno nel sogno, raggiungibili solo tornandoci.
    """

    help_en = """
    try to fall asleep and slip into the Dreamlands

    Usage:
      dream

    Tries to put you to sleep and project you into the Dreamlands, the
    parallel dream dimension. Your chance of success depends on the
    Dreaming skill (helped by Wisdom) and on your Sanity: the more your
    mind is strained, the more easily it slips into dream - but without
    the skill you risk ending up trapped in a dangerous nightmare
    instead of an ordinary dream.

    You cannot use this command if you are already in the Dreamlands
    (use wake instead to wake up).

    Beware: if you die in the Dreamlands, you will still wake up safe
    and sound in the waking world - but your corpse and your
    belongings will stay in the dream, reachable only by going back.
    """

    key = "dream"
    aliases = ["sogna"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller

        if getattr(caller, "in_combattimento", False):
            # Audit del 15 dicembre 2026 (CMB-9): DREAM (e poi WAKE) era una
            # fuga gratuita dal combattimento e un richiamo da ovunque.
            caller.msg(T("Non puoi abbandonarti al sogno nel mezzo di uno scontro! (Prova FLEE.)",
                         "You can't drift off into a dream in the middle of a fight! (Try FLEE.)"))
            return
        if in_dreamlands(caller.location):
            caller.msg(T("Sei gia' immerso in un sogno. Usa |wwake|n per svegliarti.",
                         "You are already deep in a dream. Use |wwake|n to wake up."))
            return

        destinazione = get_destinazione_ingresso(caller.location)
        if not destinazione:
            caller.msg(T(
                "Chiudi gli occhi, ma il sogno non prende forma. "
                "(le Dreamlands non sono ancora state costruite)",
                "You close your eyes, but the dream does not take shape. "
                "(the Dreamlands have not been built yet)"
            ))
            return

        sanity = caller.db.sanity if caller.db.sanity is not None else 100
        sanity_max = caller.db.sanity_max or 100
        percentuale_sanity = max(0, min(100, (sanity / sanity_max) * 100))

        rating_dreaming = caller.skill_rating("dreaming")
        # Stesso difetto corretto in world/magic.py:tiro_salvezza: db.wis
        # non viene mai scritto, la Saggezza si legge con valore_attributo()
        # - prima valeva sempre 10 e non incideva su nulla.
        saggezza = (caller.valore_attributo("wis")
                    if hasattr(caller, "valore_attributo") else 10)

        # helps/dreaming.txt: la skill (aiutata dalla Saggezza) rende il
        # viaggio piu' facile; la Sanity bassa lo facilita comunque un
        # po' (coerente con lo spirito cosmic horror gia' scelto in
        # questo porting: e' la follia ad aprire la porta).
        probabilita = 15 + rating_dreaming * 0.4 + saggezza * 0.5 + (100 - percentuale_sanity) * 0.3
        from world.effetti import ha_stato
        if ha_stato(caller, "trance"):
            probabilita += BONUS_TRANCE
        probabilita = max(5, min(95, probabilita))

        caller.msg(T("Chiudi gli occhi e ti lasci scivolare nel sonno...",
                     "You close your eyes and let yourself slip into sleep..."))

        if random.uniform(0, 100) <= probabilita:
            # colore composto a mano: world.colori.onirico() appiattirebbe il T
            caller.msg(
                DREAMLANDS + T(
                    "Il mondo si dissolve in vortici di colore. Quando riapri gli occhi, "
                    "sei altrove - in un luogo che esiste solo quando qualcuno lo sogna.",
                    "The world dissolves in swirls of color. When you open your eyes again, "
                    "you are elsewhere - in a place that exists only while someone dreams it."
                ) + RESET
            )
            caller.db.ultimo_sogno = destinazione
            caller.move_to(destinazione, quiet=True, move_type="teleport")
            fluttua_skill_casuali(caller)
            caller.msg(caller.at_look(caller.location))
            return

        if rating_dreaming <= 0 and random.randint(1, 100) <= PROBABILITA_INCUBO_SENZA_SKILL:
            # helps/dreaming.txt: "characters who attempt to travel in
            # their dreams without developing this skill will often
            # find themselves trapped in terrible nightmares that can
            # be both dangerous and deadly."
            from world.sanita import perdi_sanita
            from world.effetti import applica_stato

            caller.msg(ORRORE_MAGIA + T("Ti ritrovi intrappolato/a in un incubo terrificante!",
                                        "You find yourself trapped in a terrifying nightmare!") + RESET)
            perdi_sanita(caller, random.randint(5, 15))
            applica_stato(caller, "impaurito", 60,
                          T("L'incubo svanisce, lasciandoti scosso/a ma sveglio/a.",
                            "The nightmare fades, leaving you shaken but awake."))
            caller.db.ultimo_sogno = destinazione
            caller.move_to(destinazione, quiet=True, move_type="teleport")
            caller.msg(caller.at_look(caller.location))
            return

        caller.msg(T(
            "Il sonno ti sfugge, agitato e superficiale. Resti sveglio, "
            "con la vaga sensazione di aver sfiorato qualcos'altro.",
            "Sleep eludes you, restless and shallow. You stay awake, "
            "with the vague feeling of having brushed against something else."
        ))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): il sistema di
# posizione REST/SLEEP/STAND e' in world/posizione.py (Fase K,
# quattordicesima tornata); la difficolta' maggiore contro il sonno
# magico viene dalla fonte originale.
class CmdWake(Command):
    """
    svegliati dal sogno, o alzati/sveglia qualcuno (REST/SLEEP/STAND/WAKE)

    Uso:
      wake
      wake <personaggio>

    Se sei nelle Dreamlands, questo comando ti sveglia di soprassalto,
    riportandoti alla tua stanza di RECALL nel mondo reale. Funziona
    anche su un altro personaggio addormentato nelle Dreamlands: lo
    riporta a SUA volta al mondo reale, non solo in piedi sul posto.

    Altrimenti, WAKE fa parte del sistema di posizione REST/SLEEP/STAND:
    senza argomenti equivale a STAND (ti alzi); con un bersaglio, provi
    a svegliare un altro personaggio addormentato - se il suo sonno e'
    di origine magica, riuscirci e' molto piu' difficile.
    """

    help_en = """
    wake from the dream, or stand up/wake someone (REST/SLEEP/STAND/WAKE)

    Usage:
      wake
      wake <character>

    If you are in the Dreamlands, this command wakes you with a start,
    taking you back to your RECALL room in the waking world. It also
    works on another character asleep in the Dreamlands: it brings them
    back to the waking world too, not just to their feet where they are.

    Otherwise, WAKE is part of the REST/SLEEP/STAND position system:
    without arguments it is the same as STAND (you get up); with a
    target, you try to wake another sleeping character - if their sleep
    is of magical origin, it is much more difficult to succeed.
    """

    key = "wake"
    aliases = ["svegliati", "sveglia"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller

        if not self.args.strip():
            # Audit del 15 dicembre 2026 (CMB-15): dal sonno magico (anche il
            # sogno di Sonno Incantato e Sonno Maledetto) non ci si sveglia da
            # soli: passa alla scadenza, o qualcuno ci sveglia con WAKE <nome>.
            from world.posizione import addormentato_magicamente
            if addormentato_magicamente(caller):
                from world.posizione import tenta_stand
                caller.msg(tenta_stand(caller)[1])
                return
            if getattr(caller, "in_combattimento", False) and in_dreamlands(caller.location):
                # Audit del 15 dicembre 2026 (CMB-9): vedi CmdDream. Chi dorme
                # nel sogno pero' si puo' alzare in piedi (senza uscire dal
                # sogno): FLEE e' bloccato finche' si dorme, e WAKE rimandava a
                # FLEE in un giro chiuso (revisione della tornata 3).
                from world.posizione import dorme, tenta_wake
                if dorme(caller):
                    messaggio = tenta_wake(caller, "")
                    if messaggio:
                        caller.msg(messaggio)
                    return
                caller.msg(T("Non riesci a svegliarti nel mezzo di uno scontro! (Prova FLEE.)",
                             "You can't wake up in the middle of a fight! (Try FLEE.)"))
                return
            if sveglia_da_sogno(caller, T("|mTi svegli di soprassalto, il cuore che batte forte.|n",
                                          "|mYou wake with a start, your heart pounding.|n")):
                caller.msg(caller.at_look(caller.location))
                return
            from world.posizione import tenta_wake
            messaggio = tenta_wake(caller, "")
            if messaggio:
                caller.msg(messaggio)
            return

        from world.posizione import tenta_wake
        messaggio = tenta_wake(caller, self.args.strip())
        if messaggio:
            caller.msg(messaggio)
