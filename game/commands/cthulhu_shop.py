"""
Comandi di compravendita (Fase F, prima tornata): list/lista, buy/compra,
sell/vendi. Funzionano cercando un mercante (NPC con db.negozio
impostato, vedi world/economia.py) nella stanza attuale.

Fase K, quindicesima tornata: LIST/BUY/SELL rispettano ora gli orari
di apertura (world/tempo.py) - confermato dalla fonte, che elenca
HOURS/LIST/APPRAISE/BUY/SELL come un unico gruppo di comandi negozio
(helps/buy.txt/list.txt/sell.txt). HOURS stesso (commands/
cthulhu_tempo.py) resta sempre disponibile, per poter controllare
quando il negozio riapre.
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.economia import (
    chiave_voce, imposta_inglese_da_voce, testo_voce, trova_mercante, trova_voce,
)
from world.lingua import N, T, lingua_attiva
from world.tempo import negozio_aperto

NESSUN_MERCANTE = T("Non c'e' nessun mercante qui.", "There is no merchant here.")
BOTTEGA_CHIUSA = T("{mercante} ha chiuso bottega. Usa HOURS per sapere quando riapre.",
                   "{mercante} has closed up shop. Use HOURS to find out when it reopens.")


class CmdList(MuxCommand):
    """
    mostra la merce in vendita da un mercante

    Uso:
      list
      lista

    Se nella stanza e' presente un mercante, mostra cosa vende e a
    quale prezzo in Oro.
    """

    help_en = """
    show the goods a merchant has for sale

    Usage:
      list
      lista

    If there is a merchant in the room, shows what they sell and at
    what price in Gold.
    """

    key = "list"
    aliases = ["lista"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        mercante = trova_mercante(caller.location) if caller.location else None
        if not mercante:
            caller.msg(NESSUN_MERCANTE)
            return
        if not negozio_aperto(caller.location):
            caller.msg(BOTTEGA_CHIUSA.format(mercante=N(mercante)))
            return

        lingua = lingua_attiva()
        righe = [T("|w{mercante} vende:|n", "|w{mercante} sells:|n").format(mercante=N(mercante))]
        for voce in mercante.db.negozio:
            righe.append(T("  {chiave:<20s} {nome:<40s} {prezzo} oro",
                           "  {chiave:<20s} {nome:<40s} {prezzo} gold").format(
                chiave=chiave_voce(voce, lingua), nome=testo_voce(voce, "nome").per(lingua),
                prezzo=voce["prezzo"]))
        caller.msg("\n".join(righe))


class CmdBuy(MuxCommand):
    """
    compra un oggetto da un mercante

    Uso:
      buy <chiave>
      compra <chiave>

    Compra l'oggetto <chiave> dal mercante presente nella stanza, se
    hai abbastanza Oro. Usa list/lista per vedere cosa e' in vendita.
    """

    help_en = """
    buy an item from a merchant

    Usage:
      buy <key>
      compra <key>

    Buys the item <key> from the merchant in the room, if you have
    enough Gold. Use list/lista to see what is for sale.
    """

    key = "buy"
    aliases = ["compra"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: buy <chiave> (vedi 'list' per la merce disponibile)",
                         "Usage: buy <key> (see 'list' for the goods available)"))
            return

        mercante = trova_mercante(caller.location) if caller.location else None
        if not mercante:
            caller.msg(NESSUN_MERCANTE)
            return
        if not negozio_aperto(caller.location):
            caller.msg(BOTTEGA_CHIUSA.format(mercante=N(mercante)))
            return

        chiave = self.args.strip().lower()
        voce = trova_voce(mercante.db.negozio, chiave)
        if not voce:
            caller.msg(T("{mercante} non vende nulla chiamato '{chiave}'.",
                         "{mercante} sells nothing called '{chiave}'.").format(
                mercante=N(mercante), chiave=chiave))
            return

        oro = caller.db.gold or 0
        if oro < voce["prezzo"]:
            caller.msg(
                T("Non hai abbastanza oro per {nome} ({prezzo} oro, ne hai {oro}).",
                  "You don't have enough gold for {nome} ({prezzo} gold, you have {oro}).").format(
                    nome=testo_voce(voce, "nome"), prezzo=voce["prezzo"], oro=oro)
            )
            return

        caller.db.gold = oro - voce["prezzo"]

        oggetto = create_object_from_voce(voce, caller)
        caller.msg(T("Compri {oggetto} per {prezzo} oro.", "You buy {oggetto} for {prezzo} gold.").format(
            oggetto=N(oggetto), prezzo=voce["prezzo"]))
        if caller.location:
            caller.location.msg_contents(
                T("{compratore} compra {oggetto} da {mercante}.",
                  "{compratore} buys {oggetto} from {mercante}."),
                mapping={"compratore": caller, "oggetto": oggetto, "mercante": mercante},
                exclude=caller,
            )


class CmdSell(MuxCommand):
    """
    vendi un oggetto a un mercante

    Uso:
      sell <oggetto>
      vendi <oggetto>

    Vende l'oggetto al mercante presente nella stanza, per meta' del
    suo valore originale. Funziona solo con oggetti che hanno un
    valore in oro assegnato (di norma, quelli comprati da un
    mercante).
    """

    help_en = """
    sell an item to a merchant

    Usage:
      sell <item>
      vendi <item>

    Sells the item to the merchant in the room, for half of its
    original value. Only works with items that have a value in gold
    (as a rule, those bought from a merchant).
    """

    key = "sell"
    aliases = ["vendi"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: sell <oggetto>", "Usage: sell <item>"))
            return

        mercante = trova_mercante(caller.location) if caller.location else None
        if not mercante:
            caller.msg(NESSUN_MERCANTE)
            return
        if not negozio_aperto(caller.location):
            caller.msg(BOTTEGA_CHIUSA.format(mercante=N(mercante)))
            return

        oggetto = caller.search(self.args, location=caller, quiet=True)
        oggetto = oggetto[0] if oggetto else None
        if not oggetto:
            caller.msg(T("Non hai '{oggetto}'.", "You don't have '{oggetto}'.").format(oggetto=self.args))
            return

        valore = oggetto.db.valore
        if not valore:
            caller.msg(T("{mercante} non e' interessato a {oggetto}.",
                         "{mercante} is not interested in {oggetto}.").format(
                mercante=N(mercante), oggetto=N(oggetto)))
            return

        prezzo_vendita = max(1, valore // 2)
        caller.db.gold = (caller.db.gold or 0) + prezzo_vendita
        caller.msg(T("Vendi {oggetto} per {prezzo} oro.", "You sell {oggetto} for {prezzo} gold.").format(
            oggetto=N(oggetto), prezzo=prezzo_vendita))
        oggetto.delete()


# Chiavi opzionali (equipaggiamento o cibo/bevanda) che una "voce" di
# negozio puo' portare (vedi world/equipment.py e world/sopravvivenza.py):
# copiate sull'oggetto solo se presenti, cosi' i negozi che vendono pura
# ambientazione non cambiano.
_CHIAVI_EQUIPAGGIAMENTO = (
    "slot", "tipo_arma", "dado_min", "dado_max", "bonus_danno",
    "classe_armatura", "livello", "bonus_livello_equip",
    "cibo", "bevanda", "materiale_forgiatura",
)


def create_object_from_voce(voce, caller):
    """Crea l'oggetto acquistato nell'inventario del compratore. Se la
    voce ha "luce": True (Fase K, sedicesima tornata - torce/lanterne/
    candele gia' in vendita in alcuni negozi, mai state oggetti-luce
    veri finora), usa typeclasses.objects.OggettoLuce invece del
    generico Object, cosi' si accende/spegne da sola tenendola/
    lasciandola (vedi world/illuminazione.py)."""
    from evennia.utils import create
    from world.equipment import CONDIZIONE_INIZIALE

    typeclass = "typeclasses.objects.OggettoLuce" if voce.get("luce") else "typeclasses.objects.Object"
    oggetto = create.create_object(
        typeclass,
        key=voce["nome"],
        location=caller,
    )
    oggetto.db.desc = voce.get("descrizione", "")
    imposta_inglese_da_voce(oggetto, voce)
    oggetto.db.valore = voce["prezzo"]
    for chiave in _CHIAVI_EQUIPAGGIAMENTO:
        if chiave in voce:
            oggetto.attributes.add(chiave, voce[chiave])
    if "slot" in voce:
        oggetto.db.condizione = CONDIZIONE_INIZIALE
    return oggetto
