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
