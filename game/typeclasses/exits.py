"""
Exits

Exits are connectors between Rooms. An exit always has a destination property
set and has a single command defined on itself with the same name as its key,
for allowing Characters to traverse the exit to its destination.

"""

from evennia.objects.objects import DefaultExit

from .objects import ObjectParent


class Exit(ObjectParent, DefaultExit):
    """
    Exits are connectors between rooms. Exits are normal Objects except
    they defines the `destination` property and overrides some hooks
    and methods to represent the exits.

    See mygame/typeclasses/objects.py for a list of
    properties and methods available on all Objects child classes like this.

    """

    def at_object_creation(self):
        """Le due lingue: un'uscita che e' una direzione (nord, su,
        fuori...) prende da sola nome e alias inglesi (north/n, up/u,
        out). Le altre li ricevono dal costruttore della loro zona, con
        world.lingua.imposta_inglese."""
        super().at_object_creation()
        from world.lingua import DIREZIONI, imposta_inglese

        voce = DIREZIONI.get((self.key or "").strip().lower())
        if voce:
            imposta_inglese(self, nome=voce[0], alias=voce[1])

    def get_display_name(self, looker=None, elenco_uscite=False, **kwargs):
        """Nell'elenco delle uscite di una stanza (typeclasses/rooms.py:
        get_display_exits) una porta chiusa si vede: «fuori (chiusa)».
        Altrove il nome resta quello."""
        nome = super().get_display_name(looker, **kwargs)
        if elenco_uscite and self.db.chiusa:
            from world.lingua import T, lingua_di
            nome += T(" (chiusa)", " (closed)").per(lingua_di(looker))
        return nome

    def at_traverse(self, traversing_object, target_location, **kwargs):
        """Le uscite dell'indagine guidata (world/caso_harlow.py): la porta
        delle cantine, chiusa finche' il custode non da' la chiave, e i tre
        archi. Lo stato e' di ogni giocatore, quindi non basta db.chiusa."""
        if self.db.caso_harlow:
            from world.caso_harlow import uscita_permessa
            if not uscita_permessa(self, traversing_object):
                return
        if self.db.indagine:
            # Le uscite che si aprono solo a chi indaga (world/indagini/)
            from world import indagini
            if not indagini.uscita_permessa(self, traversing_object):
                return
        super().at_traverse(traversing_object, target_location, **kwargs)

    def at_failed_traverse(self, traversing_object, **kwargs):
        """Audit del 15 dicembre 2026 (CMB-31): ora che il mondo ha porte
        vere (world/porte.py), chi va contro una porta chiusa riceveva il
        generico «You cannot go there.» di Evennia, senza capire perche' ne'
        come passare. Ora sa che e' una porta chiusa e come aprirla."""
        if self.db.chiusa:
            from world.lingua import T, Testo, nome_per
            from world.porte import porta
            traversing_object.msg(T("{Porta} e' chiusa (OPEN {uscita} per aprirla).",
                                    "{Porta} is closed (OPEN {uscita} to open it).").format(
                Porta=porta(self, True), uscita=Testo(self.key, nome_per(self, "en"))))
            return
        super().at_failed_traverse(traversing_object, **kwargs)
