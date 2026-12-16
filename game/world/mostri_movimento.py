"""
IA di movimento/pattugliamento per i mostri ostili (Fase H, terza
tornata).

Confermato dalla fonte (immhelp_flags.txt: SENTINEL = "doesn't do
random movement"; STAY-AREA = "will not leave its area") che un mob
vaga casualmente tra le stanze della propria area a meno di essere
SENTINEL (fermo). Il meccanismo di innesco documentato
(immhelp_conditions.txt: una condizione "random 0..1023" valutata ad
ogni evento "pulse", cioe' un tick periodico) e' esattamente "ad ogni
tick, una probabilita' casuale di spostarsi in un'uscita a caso" - non
un pathfinding. STAY-AREA vieta di lasciare la propria zona: qui
applicato restringendo le uscite valide alle sole stanze che
condividono una delle categorie di tag della zona di origine del
mostro (vedi world/popola_mostri.py:ZONA_CATEGORIE). Le stanze fuori
da queste categorie (hub newbie compresi, tag category "start_room",
mai condivisa con le zone di gioco) sono percio' gia' escluse per
costruzione, senza bisogno di un equivalente esplicito del flag
NO_MOB.

Frequenza del tick e probabilita' di movimento non sono mai
pubblicate dalla fonte (dipendevano dal file .are originale, mai reso
pubblico): 30 secondi reali e 25% sono scelte di design esplicite.

Quando un mostro NON si sposta in un dato tick, ha anche una piccola
probabilita' di recitare una battuta ambientale (world/mostri.py,
campo frasi_ambiente) - l'equivalente in spirito del comando MPECHO
della fonte (immhelp_mobcommands.txt: "issues the text string as an
echo event"), qui come semplice testo di colore invece di un vero
motore di scripting generico (scelta di design condivisa con
l'utente: comportamenti scritti direttamente in Python invece di una
VM MOBprogram-like, dato che non esistono altri builder che
scriverebbero contenuti in un linguaggio di scripting).
"""

import random

from evennia.objects.models import ObjectDB

from world.popola_mostri import ZONA_CATEGORIE
from world.colori import AMBIENTE, RESET
from world.lingua import T, N, Testo, verso

PROBABILITA_MOVIMENTO = 0.25
PROBABILITA_FRASE_AMBIENTE = 0.15


def zona_vincolante(npc):
    """Vero se npc appartiene a una zona con categorie di stanze note
    (STAY-AREA): vale per i mostri del bestiario creati da crea_mostro."""
    db = getattr(npc, "db", None)
    return bool(db is not None and ZONA_CATEGORIE.get(db.zona))


def destinazione_nella_zona(npc, destinazione):
    """Vero se destinazione appartiene alla zona di npc (o se npc non ha
    una zona). Audit del 15 dicembre 2026 (CMB-23): usata anche per
    l'inseguimento (world/mostri.py), la fuga (world/combat.py) e GROWL."""
    categorie = ZONA_CATEGORIE.get(getattr(npc.db, "zona", None))
    if not categorie:
        return True
    return bool(destinazione) and any(destinazione.tags.get(category=cat) for cat in categorie)


def _stanza_di_ritorno(npc):
    """La stanza dove il mostro e' nato (db.stanza_origine, scritta da
    world/mostri.py:crea_mostro) o, per i mostri creati prima, la sua
    stanza della tabella di reset."""
    origine = npc.db.stanza_origine
    if origine is not None and getattr(origine, "pk", None):
        return origine
    from evennia.utils import search
    from world.popola_mostri import TABELLA_RESET

    for chiave, tag_stanza, categoria, zona in TABELLA_RESET:
        if chiave == npc.db.bestiario_chiave and zona == npc.db.zona:
            stanze = search.search_tag(tag_stanza, category=categoria)
            if stanze:
                return stanze[0]
    return None


def riporta_nella_zona(npc):
    """Audit del 15 dicembre 2026 (CMB-23): un mostro trascinato fuori
    dalla propria zona (inseguimento, fuga, prima della correzione) non
    aveva uscite valide e restava fermo per sempre, attaccando chi
    entrava. Se e' fuori zona e non combatte, torna alla stanza d'origine.
    Ritorna True se l'ha spostato."""
    if not zona_vincolante(npc) or npc.db.combat_target or not npc.location or controllato(npc):
        return False
    if destinazione_nella_zona(npc, npc.location):
        return False
    ritorno = _stanza_di_ritorno(npc)
    if not ritorno or ritorno == npc.location:
        return False
    npc.location.msg_contents(T("{mostro} si allontana furtivo/a.", "{mostro} slinks away.").format(
        mostro=N(npc)), exclude=[])
    npc.move_to(ritorno, quiet=True, move_type="teleport")
    return True


def _npc_del_tick():
    """Una sola interrogazione, due insiemi.

    - "mostri": le creature del bestiario, che vagano e parlano;
    - "scenografia": gli NPC non ostili (bottegai, sacerdoti, custodi...)
      a cui e' stata data una lista di frasi_ambiente. Prima non
      esisteva alcun modo perche' costoro dicessero o facessero nulla:
      restavano fermi e muti in ogni stanza del gioco. Qui ricevono le
      stesse battute atmosferiche delle creature, senza pero' vagare -
      un bottegaio che si allontanasse dalla propria bottega sarebbe un
      guaio, non un abbellimento."""
    # Audit del 15 dicembre 2026 (CMB-35): si scorrevano tutti i PNG del
    # database (con il percorso esatto della classe, che escludeva le
    # sottoclassi) leggendo attributi per ciascuno. Ora il filtro sulla
    # chiave dell'attributo e' in SQL, come per i cristalli focus.
    from typeclasses.npcs import NPC

    mostri, scenografia, visti = [], [], set()
    for o in ObjectDB.objects.get_by_attribute(key="bestiario_chiave"):
        if o.id in visti or not isinstance(o, NPC) or (o.db.hp or 0) <= 0:
            continue
        visti.add(o.id)
        mostri.append(o)
    for o in ObjectDB.objects.get_by_attribute(key="frasi_ambiente"):
        if o.id in visti or not isinstance(o, NPC) or (o.db.hp or 0) <= 0:
            continue
        if o.db.frasi_ambiente:
            visti.add(o.id)
            scenografia.append(o)
    return mostri, scenografia


def _mostri_vivi():
    """Compatibilita' con il codice e i test che gia' la usavano."""
    return _npc_del_tick()[0]


def controllato(npc):
    """Vero se qualcuno controlla il PNG: un padrone (Ammaliare, seguaci,
    evocati), una mente dentro (MINDTRANSFER, Possessione) o una sessione.
    Revisione della tornata 3: il rientro nella zona di CMB-23 spostava
    anche questi, portando via il giocatore che li controllava."""
    try:
        from world.pk import responsabile

        if responsabile(npc) is not npc:
            return True
        if npc.db.yithian_originale is not None or npc.db.mente_altrove is not None:
            return True
        return bool(npc.sessions.count())
    except Exception:
        return True


def tenta_movimento_mostro(npc):
    """Ritorna True se il mostro si e' spostato in questo tick."""
    if npc.db.combat_target or not npc.location or controllato(npc):
        return False
    if riporta_nella_zona(npc):
        return True
    if npc.db.sentinella:
        return False
    if random.random() > PROBABILITA_MOVIMENTO:
        return False

    categorie = ZONA_CATEGORIE.get(npc.db.zona)
    if not categorie:
        return False

    candidati = []
    for uscita in npc.location.exits:
        dest = uscita.destination
        # Analisi del 13 dicembre 2026: i mostri attraversavano anche le
        # porte chiuse (world/porte.py), che per i giocatori sono un
        # ostacolo vero.
        if uscita.db.chiusa:
            continue
        if dest and any(dest.tags.get(category=cat) for cat in categorie):
            candidati.append((uscita, dest))
    if not candidati:
        return False

    uscita, dest = random.choice(candidati)
    origine = npc.location
    origine.msg_contents(
        # Audit del 15 dicembre 2026 (LIN-11d): «leaves toward ...» per le uscite non cardinali
        T("{mostro} se ne va verso {uscita}.", "{mostro} leaves {uscita}.").format(
            mostro=N(npc), uscita=verso(uscita)), exclude=[])
    npc.move_to(dest, quiet=True)
    dest.msg_contents(T("{mostro} arriva.", "{mostro} arrives.").format(mostro=N(npc)), exclude=[])

    # Bug reale trovato in audit (Fase K, pre-release): move_to() non
    # passa da at_object_receive lato NPC, quindi un mostro aggressivo
    # che vagava in una stanza gia' occupata da giocatori non li
    # attaccava mai. world.mostri.tenta_aggro e' la stessa logica gia'
    # usata quando e' il personaggio a entrare (typeclasses/rooms.py),
    # qui applicata nel verso opposto.
    from world.mostri import tenta_aggro

    for personaggio in dest.contents:
        if personaggio.is_typeclass("typeclasses.characters.Character", exact=False):
            if tenta_aggro(npc, personaggio):
                break
    return True


def tenta_frase_ambiente(npc):
    """MPECHO-equivalente: una battuta atmosferica nella stanza corrente."""
    frasi = npc.db.frasi_ambiente or []
    if not frasi or not npc.location:
        return False
    if random.random() > PROBABILITA_FRASE_AMBIENTE:
        return False
    npc.location.msg_contents(AMBIENTE + frase_bilingue(npc, random.randrange(len(frasi))) + RESET,
                              exclude=[])
    return True


def frase_bilingue(npc, indice):
    """La battuta ambientale numero `indice` di un NPC come Testo
    bilingue: db.frasi_ambiente (italiano) accanto a db.frasi_ambiente_en
    (inglese, stesso ordine; vedi world/mostri.py:imposta_frasi_ambiente).
    Senza la frase inglese resta italiana per tutti."""
    frasi = npc.db.frasi_ambiente or []
    frasi_en = npc.db.frasi_ambiente_en or []
    it = frasi[indice]
    en = frasi_en[indice] if len(frasi_en) == len(frasi) else None
    return Testo(it, en)


def tick_movimento_mostri():
    """Chiamata dal tick di MostriMovimentoScript (typeclasses/scripts.py)."""
    mostri, scenografia = _npc_del_tick()
    for npc in mostri:
        if npc.db.combat_target:
            continue
        if not tenta_movimento_mostro(npc):
            tenta_frase_ambiente(npc)
    # gli NPC di scenografia non si spostano mai: parlano e basta
    for npc in scenografia:
        tenta_frase_ambiente(npc)


def avvia_movimento_mostri():
    """Avvia lo script globale di movimento, se non gia' attivo
    (idempotente, stesso pattern di world/repop.py:avvia_repop)."""
    from evennia.scripts.models import ScriptDB
    from evennia.utils import create

    esistente = ScriptDB.objects.filter(db_key="mostri_movimento")
    if esistente:
        return esistente[0]
    return create.create_script("typeclasses.scripts.MostriMovimentoScript")
