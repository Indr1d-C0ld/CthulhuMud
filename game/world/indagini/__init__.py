"""
Le indagini di Arkham: l'elenco dei casi e i punti d'aggancio con il gioco.
Il funzionamento e' spiegato in world/indagini/motore.py.

AGGANCI
-------
- commands/cthulhu_indagine.py: ASK, NOTEBOOK, COMBINE, CHOOSE;
- commands/cthulhu.py: LOOK sui dettagli dei casi;
- typeclasses/exits.py: le uscite che si aprono solo a chi indaga;
- world/quest.py e commands/cthulhu_imprese.py: QUEST;
- world/costruisci_mondo.py: crea_indagini().

I moduli dei casi si importano dentro le funzioni: questo pacchetto e'
caricato anche da moduli che i casi stessi usano.
"""

from world.indagini.motore import APERTO, CONCLUSO, NON_INIZIATO, RITORNO, e_giocatore, luogo_di  # noqa: F401


def casi():
    from world.indagini.frequenza import CASO as frequenza
    from world.indagini.necrologio import CASO as necrologio

    return (necrologio, frequenza)


def caso_con_id(testo):
    """Un caso dal suo id italiano o inglese."""
    return next((c for c in casi() if testo in (c.id, c.id_en)), None)


def casi_in_corso(personaggio):
    return [c for c in casi() if c.stato(personaggio).fase in (APERTO, RITORNO)]


def crea_indagini():
    """Stanze e uscite di tutti i casi (COSTRUISCIMONDO). Idempotente."""
    return sum(caso.costruisci() for caso in casi())


def parla_con(personaggio, png, parole):
    """ASK con un personaggio di Arkham: prima i casi, poi quello che il
    personaggio sa del suo mestiere e della citta' (world/indagini/voci.py).
    Ritorna False se non ha niente di suo da dire."""
    from world.indagini.motore import dice, scegli_battuta
    from world.indagini.voci import NON_SO, VOCI, luogo_del_png

    if not e_giocatore(personaggio):
        return False
    luogo = luogo_del_png(png)
    if luogo is None:
        return False
    # Un argomento che nessuno riconosce vale come nessun argomento, ma il
    # personaggio prima lo dice
    for argomento in ((parole, []) if parole else ([],)):
        if parole and not argomento:
            dice(png, personaggio, NON_SO)
        # Chi c'entra con piu' casi risponde per tutti
        risposte = [(caso, caso.battuta(personaggio, luogo, argomento)) for caso in casi()]
        risposte = [(caso, battuta) for caso, battuta in risposte if battuta is not None]
        for caso, battuta in risposte:
            caso.recita(personaggio, png, battuta)
        if risposte:
            return True
        battuta = scegli_battuta(VOCI.get(luogo, ()), None, argomento)
        if battuta is not None:
            dice(png, personaggio, battuta.testo)
            return True
    return False


def dettaglio_guardato(personaggio, parola):
    """LOOK su un dettaglio di un caso. True se ha risposto."""
    if not e_giocatore(personaggio):
        return False
    luogo = luogo_di(personaggio)
    parola = parola.strip().lower()
    return bool(luogo) and any(caso.guarda(personaggio, luogo, parola) for caso in casi())


def uscita_permessa(uscita, personaggio):
    caso = caso_con_id(uscita.db.indagine)
    return caso is None or caso.uscita_permessa(uscita, personaggio)
