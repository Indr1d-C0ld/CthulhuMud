"""
At_initial_setup module template

Custom at_initial_setup method. This allows you to hook special
modifications to the initial server startup process. Note that this
will only be run once - when the server starts up for the very first
time! It is called last in the startup process and can thus be used to
overload things that happened before it.

The module must contain a global function at_initial_setup().  This
will be called without arguments. Note that tracebacks in this module
will be QUIETLY ignored, so make sure to check it well to make sure it
does what you expect it to.

"""

from world.lingua import T

# Audit del 15 dicembre 2026 (ACC-8): il Limbo (#2) teneva la descrizione
# di Evennia per gli amministratori («Benvenuto nel tuo nuovo gioco basato
# su Evennia! ... batchcommand tutorial_world.build»), e chi ci finiva la
# leggeva. Ora ha una descrizione di gioco, nelle due lingue.
DESC_LIMBO = T(
    "Un vuoto grigio e senza confini, fuori dal tempo. Qui non arriva nessuna "
    "strada e nessuna ne parte: se ti ci trovi, qualcosa e' andato storto. "
    "Chiedi aiuto allo staff (|wgossip|n) per tornare nel mondo.",
    "A grey, boundless void, outside of time. No road leads here and none "
    "leaves: if you find yourself in it, something went wrong. Ask the staff "
    "for help (|wgossip|n) to go back to the world.",
)


def descrivi_limbo():
    """Da' al Limbo la descrizione di gioco, se ha ancora quella di
    Evennia (o nessuna). Una descrizione scritta dallo staff resta."""
    from evennia.objects.models import ObjectDB

    from world.lingua import imposta_bilingue

    limbo = ObjectDB.objects.filter(id=2).first()
    if limbo is None or limbo.location is not None:
        return False
    attuale = limbo.attributes.get("desc", default=None) or ""
    if attuale and "Evennia" not in attuale:
        return False
    imposta_bilingue(limbo, "desc", DESC_LIMBO)
    return True


def at_initial_setup():
    descrivi_limbo()
