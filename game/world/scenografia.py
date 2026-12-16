"""
Oggetti di scena (Fase I, prima tornata): dettagli d'arredo esaminabili
ma non reali oggetti raccoglibili/in vendita.

Confermato dalla fonte (immhelp_roombuilding.txt, sezione "ED" - Extra
Descriptions): "This is where you make your money as a builder.
Extended descriptions add depth and flavor to your rooms. Players,
especially those exploring your area for the first time, will want to
look around and examine everything. Prominent features in your room
description should be given their own extended description... There
can be, and often warranted, multiple keywords for an extended
description" (l'esempio della fonte: "memo" e "pads" come sinonimi
dello stesso ED). Lato giocatore, EXAMINE e' confermato sinonimo di
LOOK (helps/look.txt, helps/examine.txt).

Storage: room.db.eds = [{"parole": [...], "testo": "..."}, ...] - una
lista di voci, ciascuna con una o piu' parole chiave che puntano allo
stesso testo, esattamente come il modello a sinonimi della fonte.

Due lingue (dicembre 2026): ogni voce puo' avere anche "parole_en" (le
parole chiave inglesi) e "testo_en" (il testo inglese). trova_ed()
accetta le parole di tutte e due le lingue e restituisce un Testo
bilingue, che esce nella lingua di chi guarda.
"""

from world.lingua import T, Testo


def _parole(voce, lingua="it"):
    """Le parole chiave di una voce in una lingua, in minuscolo."""
    chiave = "parole_en" if lingua == "en" else "parole"
    return [p.lower() for p in (voce.get(chiave) or [])]


def trova_ed(stanza, parola):
    """Cerca parola (case-insensitive) tra le parole chiave di ogni ED
    della stanza, italiane e inglesi. Ritorna il testo come Testo
    bilingue (italiano e, se c'e', inglese) se trovato, altrimenti None."""
    if not stanza or not stanza.db.eds:
        return None
    parola = parola.strip().lower()
    for voce in stanza.db.eds:
        if parola in _parole(voce, "it") or parola in _parole(voce, "en"):
            return T(voce.get("testo"), voce.get("testo_en"))
    return None


def aggiungi_ed(stanza, parole, testo, parole_en=()):
    """Aggiunge un ED alla stanza (parole: lista di stringhe). Se una
    delle parole coincide con un ED gia' esistente, quella voce viene
    sovrascritta (stesso comportamento di ED CHANGE nella fonte).

    Due lingue: `testo` puo' essere un T(italiano, inglese) - l'inglese
    va in "testo_en" - e `parole_en` sono le parole chiave inglesi
    (chi gioca in inglese scrive "look bridge"). Le parole si
    confrontano lingua con lingua, cosi' rilanciare il popolamento
    sostituisce la voce invece di duplicarla."""
    eds = stanza.db.eds or []
    parole_lower = [p.lower() for p in parole]
    parole_en_lower = [p.lower() for p in parole_en]
    eds = [
        v for v in eds
        if not any(p in parole_lower for p in _parole(v, "it"))
        and not any(p in parole_en_lower for p in _parole(v, "en"))
    ]
    voce = {"parole": list(parole)}
    if isinstance(testo, Testo):
        voce["testo"] = testo.per("it")
        voce["testo_en"] = testo.per("en")
    else:
        voce["testo"] = testo
    if parole_en:
        voce["parole_en"] = list(parole_en)
    eds.append(voce)
    stanza.db.eds = eds


def imposta_ed_inglese(stanza, parola, parole_en, testo_en):
    """Da' parole chiave e testo inglesi all'ED che contiene `parola`
    (italiana o inglese). Ritorna True se l'ha trovato."""
    eds = stanza.db.eds or []
    parola = parola.strip().lower()
    for voce in eds:
        if parola in _parole(voce, "it") or parola in _parole(voce, "en"):
            if parole_en:
                voce["parole_en"] = list(parole_en)
            if testo_en:
                voce["testo_en"] = testo_en
            stanza.db.eds = eds
            return True
    return False


def rimuovi_ed(stanza, parola):
    """Rimuove l'ED che contiene parola (italiana o inglese). Ritorna
    True se ne ha rimosso uno."""
    eds = stanza.db.eds or []
    parola = parola.strip().lower()
    nuovi = [v for v in eds if parola not in _parole(v, "it") and parola not in _parole(v, "en")]
    if len(nuovi) == len(eds):
        return False
    stanza.db.eds = nuovi
    return True


def elenca_eds(stanza):
    """Lista di (parole, testo, parole_en, testo_en) per ogni ED della
    stanza - usata da ED LIST."""
    return [
        (v.get("parole", []), v.get("testo", ""), v.get("parole_en") or [], v.get("testo_en") or "")
        for v in (stanza.db.eds or [])
    ]
