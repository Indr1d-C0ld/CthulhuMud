"""
Popolamento dei 4 alberghi (Fase K, quattordicesima tornata): fino a
questa tornata i 4 edifici albergo (Dombrowski's Boarding House,
Grand Hotel, Miskatonic Hotel ad Arkham; Anubis Hotel al Cairo)
restavano senza alcun NPC, per scelta deliberata documentata in
world/popola_negozi.py/world/popola_negozi_cairo.py legata
all'assenza di una meccanica di alloggio - ora costruita (vedi
commands/cthulhu_inn.py ALLOGGIA e world/posizione.py REST/SLEEP/
STAND/WAKE). Coerenza con tutti gli altri edifici del gioco (che
hanno gia' un NPC a tema): qui un albergatore per edificio, puro NPC
di ambientazione senza inventario in vendita (nessun db.negozio -
ALLOGGIA non richiede la presenza dell'NPC, controlla solo il tag
della stanza, ma la fonte non descrive comunque un vero commercio in
albergo).
"""

from evennia.utils import create, search

from world.lingua import T, imposta_bilingue, imposta_inglese
from world.posizione import ALBERGHI_TAGS

# stesso ordine di ALBERGHI_TAGS (world/posizione.py) -> (nome, descrizione),
# in italiano e in inglese
NOMI_DESCRIZIONI = [
    (
        T("Signora Dombrowski, la locandiera", "Mrs. Dombrowski, the landlady"),
        T("Una donna anziana dallo sguardo severo ma non scortese, che "
          "tiene un registro degli ospiti sempre aperto sul bancone e "
          "un mazzo di chiavi appeso alla cintola.",
          "An elderly woman with a stern but not unkind gaze, who keeps a "
          "guest register always open on the counter and a bunch of keys "
          "hanging from her belt."),
    ),
    (
        T("Un portiere in livrea", "A liveried doorman"),
        T("Un uomo dai modi impeccabili, in una livrea leggermente "
          "lisa ai gomiti, che accoglie ogni ospite con un inchino "
          "appena percettibile.",
          "A man of impeccable manners, in livery slightly worn at the "
          "elbows, who greets every guest with a barely perceptible bow."),
    ),
    (
        T("Un impiegato alla reception", "A desk clerk"),
        T("Un giovane con gli occhiali storti, che passa piu' tempo a "
          "leggere riviste accademiche dietro il bancone che a badare "
          "agli ospiti.",
          "A young man with crooked spectacles, who spends more time "
          "reading academic journals behind the counter than minding the "
          "guests."),
    ),
    (
        T("Un albergatore dal turbante bianco", "A hotelkeeper in a white turban"),
        T("Un uomo dai modi cordiali, che offre te alla menta a ogni "
          "ospite prima ancora di chiedere il nome, e tiene un occhio "
          "sempre vigile sulle valigie dei viaggiatori stranieri.",
          "A man of cordial manners, who offers mint tea to every guest "
          "before even asking their name, and keeps an ever-watchful eye "
          "on the luggage of foreign travelers."),
    ),
]

# alias inglesi di una parola, nello stesso ordine
ALIAS_EN = [
    ("dombrowski", "landlady"),
    ("doorman", "porter"),
    ("clerk",),
    ("hotelkeeper", "innkeeper"),
]


def _allinea(albergatore, nome, descrizione, alias):
    """Nome e descrizione inglesi dell'albergatore (idempotente); non
    tocca un NPC che ha un nome diverso da quello previsto."""
    if albergatore.key != nome.per("it"):
        return
    imposta_inglese(albergatore, nome=nome.per("en"), alias=alias)
    imposta_bilingue(albergatore, "desc", descrizione)


def popola_alberghi():
    """
    Crea (se non esiste gia') un albergatore NPC in ognuno dei 4
    alberghi. Idempotente: controlla per ogni stanza se esiste gia'
    un NPC con l'attributo albergatore=True prima di crearne uno
    nuovo.
    """
    creati = []
    for (tag_chiave, tag_categoria), (nome, descrizione), alias in zip(ALBERGHI_TAGS, NOMI_DESCRIZIONI, ALIAS_EN):
        stanze = search.search_tag(tag_chiave, category=tag_categoria)
        if not stanze:
            continue
        stanza = stanze[0]
        esistente = [
            obj for obj in stanza.contents
            if obj.attributes.has("albergatore") and obj.db.albergatore
        ]
        if esistente:
            _allinea(esistente[0], nome, descrizione, alias)
            creati.append(esistente[0])
            continue
        albergatore = create.create_object(
            "typeclasses.npcs.NPC",
            key=nome.per("it"),
            location=stanza,
        )
        _allinea(albergatore, nome, descrizione, alias)
        albergatore.db.albergatore = True
        albergatore.db.ostile = False
        albergatore.db.is_practice_trainer = False
        albergatore.locks.add("get:false()")
        creati.append(albergatore)
    return creati
