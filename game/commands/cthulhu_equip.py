"""
Comandi di equipaggiamento (Fase F, decima tornata): wear/indossa,
wield/impugna, remove/rimuovi, equipment/eq.

Vedi world/equipment.py per la logica e le scelte di design (slot
disponibili, formule di livello/condizione) e la nota sulla fonte
originale che ha ispirato questa milestone. FORGE/FIX/REFIT vivono in
commands/cthulhu_forgiatura.py (Fase G, terza tornata).
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.equipment import (
    SLOT_ARMA, SLOTS, e_arma, e_equipaggiabile, nome_slot,
    puo_equipaggiare, puo_usare_oggetto, descrizione_condizione,
)
from world.lingua import N, T

NIENTE_SLOT = T("Il tuo corpo non ha slot per l'equipaggiamento.",
                "Your body has no slots for equipment.")
NON_HAI = T("Non hai '{oggetto}'.", "You don't have '{oggetto}'.")
TROPPO_ALTO = T("{oggetto} e' di livello troppo alto per te (richiede livello {livello}).",
                "{oggetto} is too high level for you (requires level {livello}).")


class CmdWear(MuxCommand):
    """
    indossa un'armatura

    Uso:
      wear <oggetto>
      indossa <oggetto>

    Funziona solo con oggetti pensati per essere indossati (armature,
    scudi, amuleti...). Per le armi vedi WIELD.
    """

    help_en = """
    wear a piece of armor

    Usage:
      wear <item>
      indossa <item>

    Only works with items meant to be worn (armor, shields,
    amulets...). For weapons see WIELD.
    """

    key = "wear"
    aliases = ["indossa"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Indossare cosa?", "Wear what?"))
            return
        if not puo_equipaggiare(caller):
            caller.msg(NIENTE_SLOT)
            return

        oggetto = caller.search(self.args, location=caller, quiet=True)
        oggetto = oggetto[0] if oggetto else None
        if not oggetto:
            caller.msg(NON_HAI.format(oggetto=self.args))
            return
        if not e_equipaggiabile(oggetto) or e_arma(oggetto):
            caller.msg(T("{oggetto} non e' qualcosa che puoi indossare.",
                         "{oggetto} is not something you can wear.").format(oggetto=N(oggetto)))
            return
        if not puo_usare_oggetto(caller, oggetto):
            caller.msg(TROPPO_ALTO.format(oggetto=N(oggetto), livello=oggetto.db.livello))
            return

        slot = oggetto.db.slot
        equip = caller.db.equip or {}
        attuale = equip.get(slot)
        if attuale:
            caller.msg(T("Devi prima togliere {attuale} ({slot}).",
                         "You must first remove {attuale} ({slot}).").format(
                attuale=N(attuale), slot=nome_slot(slot)))
            return

        equip[slot] = oggetto
        caller.db.equip = equip
        oggetto.db.indossato = True
        caller.msg(T("Indossi {oggetto}.", "You wear {oggetto}.").format(oggetto=N(oggetto)))
        if caller.location:
            caller.location.msg_contents(
                T("{chi} indossa {oggetto}.", "{chi} wears {oggetto}."),
                mapping={"chi": caller, "oggetto": oggetto}, exclude=caller
            )


class CmdWield(MuxCommand):
    """
    impugna un'arma

    Uso:
      wield <oggetto>
      impugna <oggetto>
    """

    help_en = """
    wield a weapon

    Usage:
      wield <item>
      impugna <item>
    """

    key = "wield"
    aliases = ["impugna"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Impugnare cosa?", "Wield what?"))
            return
        if not puo_equipaggiare(caller):
            caller.msg(NIENTE_SLOT)
            return

        oggetto = caller.search(self.args, location=caller, quiet=True)
        oggetto = oggetto[0] if oggetto else None
        if not oggetto:
            caller.msg(NON_HAI.format(oggetto=self.args))
            return
        if not e_arma(oggetto):
            caller.msg(T("{oggetto} non e' un'arma impugnabile.",
                         "{oggetto} is not a weapon you can wield.").format(oggetto=N(oggetto)))
            return
        if not puo_usare_oggetto(caller, oggetto):
            caller.msg(TROPPO_ALTO.format(oggetto=N(oggetto), livello=oggetto.db.livello))
            return

        equip = caller.db.equip or {}
        attuale = equip.get(SLOT_ARMA)
        if attuale:
            caller.msg(T("Devi prima riporre {attuale}.", "You must first put away {attuale}.").format(
                attuale=N(attuale)))
            return

        equip[SLOT_ARMA] = oggetto
        caller.db.equip = equip
        oggetto.db.indossato = True
        caller.msg(T("Impugni {oggetto}.", "You wield {oggetto}.").format(oggetto=N(oggetto)))
        if caller.location:
            caller.location.msg_contents(
                T("{chi} impugna {oggetto}.", "{chi} wields {oggetto}."),
                mapping={"chi": caller, "oggetto": oggetto}, exclude=caller
            )


class CmdRemove(MuxCommand):
    """
    togli qualcosa che indossi o impugni

    Uso:
      remove <oggetto>
      rimuovi <oggetto>
    """

    help_en = """
    take off something you are wearing or wielding

    Usage:
      remove <item>
      rimuovi <item>
    """

    key = "remove"
    aliases = ["rimuovi"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Togliere cosa?", "Remove what?"))
            return

        equip = caller.db.equip or {}
        oggetto = caller.search(
            self.args, location=caller, quiet=True,
            candidates=[o for o in equip.values() if o],
        )
        oggetto = oggetto[0] if oggetto else None
        if not oggetto:
            caller.msg(T("Non stai indossando/impugnando nulla chiamato '{nome}'.",
                         "You are not wearing or wielding anything called '{nome}'.").format(
                nome=self.args))
            return

        slot = next((s for s, o in equip.items() if o == oggetto), None)
        if slot:
            equip[slot] = None
            caller.db.equip = equip
        oggetto.db.indossato = False
        caller.msg(T("Ti togli {oggetto}.", "You remove {oggetto}.").format(oggetto=N(oggetto)))
        if caller.location:
            caller.location.msg_contents(
                T("{chi} si toglie {oggetto}.", "{chi} removes {oggetto}."),
                mapping={"chi": caller, "oggetto": oggetto}, exclude=caller
            )


class CmdEquipment(MuxCommand):
    """
    mostra cosa indossi e impugni

    Uso:
      equipment
      eq
    """

    help_en = """
    show what you are wearing and wielding

    Usage:
      equipment
      eq
    """

    key = "equipment"
    aliases = ["eq"]
    locks = "cmd:all()"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        equip = caller.db.equip or {}
        righe = [T("|wIndossi/impugni:|n", "|wYou are wearing/wielding:|n")]
        for slot, etichetta in SLOTS.items():
            oggetto = equip.get(slot)
            if oggetto:
                righe.append(
                    f"  <{etichetta}> {N(oggetto)}{descrizione_condizione(oggetto)}"
                )
            else:
                righe.append(T("  <{etichetta}> niente", "  <{etichetta}> nothing").format(etichetta=etichetta))
        caller.msg("\n".join(righe))


## CmdRepair (a pagamento in Oro, self-service ovunque) e' stato RIMOSSO
## (Fase G, terza tornata): non era fedele alla fonte, che descrive FIX
## come parte della skill Forgiatura, con incudine e costo in movimento,
## non oro. Vedi commands/cthulhu_forgiatura.py (CmdFix) per la versione
## allineata alla fonte.
