"""Numeri scritti dai giocatori.

Audit del 15 dicembre 2026 (CMB-17, ECO-15): molti comandi facevano
`if testo.isdigit(): n = int(testo)`. Ma isdigit() vale anche per le cifre
Unicode in apice o di altri alfabeti («²», «٣»), e int() su «²» va in
errore: il traceback finiva al giocatore. Qui si accettano solo le cifre
0-9, con il segno se richiesto."""

import re

# Al massimo 18 cifre: abbastanza per ogni quantita' del gioco, e lontano
# dal limite di Python (int() rifiuta le stringhe di oltre 4300 cifre).
_INTERO = re.compile(r"[0-9]{1,18}")
_INTERO_CON_SEGNO = re.compile(r"[+-]?[0-9]{1,18}")


def e_intero(testo, con_segno=False):
    """Vero se testo e' un intero scritto con le cifre 0-9."""
    modello = _INTERO_CON_SEGNO if con_segno else _INTERO
    return isinstance(testo, str) and bool(modello.fullmatch(testo.strip()))


def intero(testo, predefinito=None, con_segno=False, massimo=None):
    """L'intero scritto in testo (solo cifre 0-9), o `predefinito` se testo
    non e' un numero. Con `massimo`, un valore piu' grande vale come non
    valido (evita i numeri da milioni di cifre nei cicli)."""
    if not e_intero(testo, con_segno=con_segno):
        return predefinito
    valore = int(testo.strip())
    if massimo is not None and abs(valore) > massimo:
        return predefinito
    return valore
