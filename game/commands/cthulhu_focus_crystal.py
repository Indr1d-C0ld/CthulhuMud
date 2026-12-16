"""
LORE e USE (Fase K, settima tornata): confermati dalla fonte
(world/skills.py, skill "lore" - "Ogni tentativo di LORE un oggetto
costa 100 movimento"; guides_yithianfaq.txt per USE sui Cristalli Focus
Yithiani - vedi world/focus_crystal.py). LORE funziona su qualunque
oggetto (non solo cristalli): mostra le stesse informazioni
dell'incantesimo Identificare, ma dipende solo dal rating nella skill
Lore, non anche da Lancio degli Incantesimi (confermato dalla fonte).

USE resta per ora specifico dei Cristalli Focus (l'unico oggetto della
fonte con un verbo USE dedicato, come RECITE per le pergamene o
BRANDISH per i bastoni) - su qualunque altro oggetto risponde con un
messaggio onesto invece di far finta di funzionare.
"""

from evennia import Command

from world.focus_crystal import e_cristallo, descrivi_cristallo, usa_cristallo
from world.lingua import N, T
from world.magic import nome_marchio


class CmdLore(Command):
    """
    Scopre informazioni dettagliate su un oggetto.

    Uso:
      lore <oggetto>

    Richiede la skill Lore; ogni tentativo costa 100 movimento,
    indipendentemente dal successo.
    """

    help_en = """
    Reveals detailed information about an object.

    Usage:
      lore <object>

    Requires the Lore skill; each attempt costs 100 movement,
    whether it succeeds or not.
    """

    key = "lore"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    COSTO_MOVIMENTO = 100

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: lore <oggetto>", "Usage: lore <object>"))
            return
        if caller.skill_rating("lore") <= 0:
            caller.msg(T("Non conosci la skill Sapienza Arcana (Lore).", "You don't know the Lore skill."))
            return
        if (caller.db.move or 0) < self.COSTO_MOVIMENTO:
            caller.msg(T("Ti servono almeno {costo} movimento per usare LORE.",
                         "You need at least {costo} movement to use LORE.").format(costo=self.COSTO_MOVIMENTO))
            return
        bersaglio = caller.search(self.args)
        if not bersaglio:
            return
        caller.db.move -= self.COSTO_MOVIMENTO

        if e_cristallo(bersaglio):
            caller.msg("|w" + N(bersaglio) + "|n\n" + descrivi_cristallo(bersaglio))
            return

        righe = ["|w" + N(bersaglio) + "|n"]
        if bersaglio.db.tipo_arma:
            righe.append(T("Arma ({tipo}): {dado_min}-{dado_max} danni, "
                           "bonus {bonus}",
                           "Weapon ({tipo}): {dado_min}-{dado_max} damage, "
                           "bonus {bonus}").format(
                tipo=bersaglio.db.tipo_arma, dado_min=bersaglio.db.dado_min,
                dado_max=bersaglio.db.dado_max, bonus=bersaglio.db.bonus_danno or 0))
        if bersaglio.db.classe_armatura:
            righe.append(T("Armatura: classe {classe}", "Armor: class {classe}").format(
                classe=bersaglio.db.classe_armatura))
        if bersaglio.db.livello:
            righe.append(T("Livello oggetto: {livello}", "Item level: {livello}").format(
                livello=bersaglio.db.livello))
        if bersaglio.db.condizione is not None:
            righe.append(T("Condizione: {condizione}/100", "Condition: {condizione}/100").format(
                condizione=bersaglio.db.condizione))
        if bersaglio.db.marchio:
            righe.append(T("Marchio: {marchio}", "Brand: {marchio}").format(marchio=nome_marchio(bersaglio.db.marchio)))
        if len(righe) == 1:
            righe.append(T("Nessuna proprieta' magica o di combattimento rilevabile.",
                           "No detectable magical or combat properties."))
        caller.msg("\n".join(righe))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): le statuette
# di Crea Statuetta sono in world/seguaci.py (Fase K, decima tornata).
class CmdUse(Command):
    """
    usa un oggetto che richiede un'attivazione dedicata

    Uso:
      use <oggetto>

    Funziona sui Cristalli Focus Yithiani e sulle statuette create con
    l'incantesimo Crea Statuetta.
    """

    help_en = """
    use an object that requires a dedicated activation

    Usage:
      use <object>

    Works on Yithian Focus Crystals and on the figurines made with
    the Create Figurine spell.
    """

    key = "use"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: use <oggetto>", "Usage: use <object>"))
            return
        bersaglio = caller.search(self.args)
        if not bersaglio:
            return
        if bersaglio.db.seguace_racchiuso is not None:
            seguace = bersaglio.db.seguace_racchiuso
            if not seguace or not seguace.pk:
                caller.msg(T("La statuetta si sgretola: non conteneva piu' nulla.",
                             "The figurine crumbles: there was nothing left inside it."))
                bersaglio.delete()
                return
            seguace.move_to(caller.location, quiet=True)
            seguaci = caller.db.seguaci or []
            if seguace not in seguaci:
                seguaci.append(seguace)
            caller.db.seguaci = seguaci
            caller.location.msg_contents(
                T("{statuetta} si anima e si trasforma di nuovo in {seguace}!",
                  "{statuetta} comes to life and turns back into {seguace}!"),
                mapping={"statuetta": bersaglio, "seguace": seguace})
            bersaglio.delete()
            return
        if not e_cristallo(bersaglio):
            caller.msg(T("Non sai come usare questo oggetto.", "You don't know how to use this object."))
            return
        ok, messaggio = usa_cristallo(caller, bersaglio)
        caller.msg(messaggio)
