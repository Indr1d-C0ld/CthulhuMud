"""
Sistema economico di base (Fase F, prima tornata): mercanti con un
inventario in vendita, comandi per comprare e vendere, valuta in Oro
(gia' esistente su Character come db.gold, mostrato su SCORE).

Un "mercante" e' semplicemente un NPC (typeclasses.npcs.NPC) con
l'attributo db.negozio impostato: una lista di dizionari

    {"chiave": "pane", "nome": "una pagnotta di pane",
     "prezzo": 5, "descrizione": "..."}

"chiave" e' quello che il giocatore digita con BUY/COMPRA; "nome" e'
il nome dell'oggetto creato quando viene comprato; "prezzo" e' in Oro.
Ogni oggetto acquistato porta con se' db.valore = prezzo, cosi' che
SELL/VENDI possa ricomprarlo a meta' prezzo (convenzione classica da
MUD) senza dover consultare l'inventario specifico del mercante da cui
proveniva - funziona con qualunque oggetto marcato con un valore,
anche in futuro bottino di mostri.

I mercanti non sono ostili e non insegnano skill (a differenza degli
NPC gia' usati in M2): sono NPC "civili" dedicati alla sola vendita.
"""

from evennia.utils import create

from world.lingua import Testo, imposta_bilingue, imposta_inglese, lingua_attiva

# Due lingue (dicembre 2026). Nei dati dei negozi (i moduli
# popola_negozi_*.py) i testi di una voce si scrivono con T():
#
#     {"chiave": T("pesce", "fish"), "nome": T("un pesce fresco", "a fresh fish"),
#      "prezzo": 3, "descrizione": T("...", "..."), "cibo": 20}
#
# Un T() pero' non si salva nel database (vedi TRADUZIONE.md 3.4): prima
# di finire in db.negozio ogni voce passa da voce_per_db(), che scrive
# l'italiano nel campo e l'inglese nel gemello <campo>_en ("chiave_en",
# "nome_en", "descrizione_en"). BUY accetta la chiave nelle due lingue;
# LIST mostra quella di chi legge; l'oggetto comprato riceve nome,
# descrizione e alias inglesi (imposta_inglese).


def crea_mercante(location, nome, descrizione, inventario):
    """
    Crea (o ritrova, se gia' presente per nome in quella stanza) un
    mercante NPC con l'inventario dato. Non e' pensato per essere
    invocato piu' volte sulla stessa stanza con lo stesso nome in modo
    massiccio: i moduli di building lo chiamano una volta per negozio,
    con lo stesso pattern idempotente (_get_or_create) gia' visto
    altrove, controllando prima se un mercante con quel tag esiste
    gia'.
    """
    mercante = create.create_object(
        "typeclasses.npcs.NPC",
        key=_italiano(nome),
        location=location,
    )
    imposta_bilingue(mercante, "desc", descrizione)
    if isinstance(nome, Testo):
        imposta_inglese(mercante, nome=nome.per("en"))
    mercante.db.negozio = inventario_per_db(inventario)
    mercante.db.ostile = False
    mercante.db.is_practice_trainer = False
    mercante.locks.add("get:false()")
    return mercante


def trova_mercante(stanza):
    """Ritorna il primo NPC nella stanza che abbia un attributo 'negozio' impostato."""
    for obj in stanza.contents:
        if obj.attributes.has("negozio") and obj.db.negozio:
            return obj
    return None


# ------------------------------------------------------------ due lingue


def _italiano(testo):
    return testo.per("it") if isinstance(testo, Testo) else testo


def voce_per_db(voce):
    """Una voce di negozio pronta per db.negozio: ogni T() diventa il
    campo italiano piu' il gemello <campo>_en. Il resto passa com'e'."""
    fuori = {}
    for campo, valore in voce.items():
        if isinstance(valore, Testo):
            fuori[campo] = valore.per("it")
            fuori[f"{campo}_en"] = valore.per("en")
        else:
            fuori[campo] = valore
    return fuori


def inventario_per_db(inventario):
    """Come voce_per_db(), per un intero inventario."""
    return [voce_per_db(voce) for voce in (inventario or [])]


def testo_voce(voce, campo):
    """Il campo di una voce salvata (nome, descrizione, chiave) come
    Testo bilingue, per i messaggi."""
    return Testo(voce.get(campo, "") or "", voce.get(f"{campo}_en") or None)


def chiave_voce(voce, lingua=None):
    """La chiave da scrivere con BUY nella lingua data (default: quella
    attiva)."""
    lingua = lingua or lingua_attiva()
    if lingua == "en" and voce.get("chiave_en"):
        return voce["chiave_en"]
    return voce["chiave"]


def trova_voce(negozio, parola):
    """La voce del negozio che ha come chiave `parola`, in italiano o in
    inglese (prima l'italiano: le chiavi italiane non cambiano)."""
    parola = (parola or "").strip().lower()
    voci = list(negozio or [])
    for voce in voci:
        if str(voce.get("chiave", "")).lower() == parola:
            return voce
    for voce in voci:
        if str(voce.get("chiave_en") or "").lower() == parola:
            return voce
    return None


def imposta_inglese_da_voce(oggetto, voce):
    """Nome, descrizione e alias inglesi di un oggetto nato da una voce di
    negozio (gia' passata da voce_per_db). Idempotente."""
    if not voce.get("nome_en"):
        return oggetto
    imposta_inglese(
        oggetto,
        nome=voce["nome_en"],
        desc=voce.get("descrizione_en"),
        alias=(voce.get("chiave_en"),),
    )
    return oggetto


def allinea_mercante(mercante, nome=None, descrizione=None, inventario=None):
    """Porta un mercante gia' esistente alle due lingue: nome e
    descrizione inglesi (solo se quelli italiani sono ancora quelli dei
    dati) e i gemelli inglesi delle voci del suo negozio, ritrovate per
    chiave italiana. Non cambia prezzi, voci o altro. Idempotente."""
    if isinstance(nome, Testo) and mercante.key == nome.per("it"):
        imposta_inglese(mercante, nome=nome.per("en"))
    if isinstance(descrizione, Testo) and mercante.db.desc == descrizione.per("it"):
        mercante.db.desc_en = descrizione.per("en")
    if not inventario:
        return mercante
    dati = {str(v["chiave"]): voce_per_db(v) for v in inventario}
    negozio = [dict(v) for v in (mercante.db.negozio or [])]
    cambiato = False
    for voce in negozio:
        modello = dati.get(str(voce.get("chiave")))
        if not modello:
            continue
        for campo in ("chiave", "nome", "descrizione"):
            gemello = f"{campo}_en"
            if gemello not in modello or voce.get(campo) != modello.get(campo):
                continue
            if voce.get(gemello) != modello[gemello]:
                voce[gemello] = modello[gemello]
                cambiato = True
    if cambiato:
        mercante.db.negozio = negozio
    return mercante


def cataloghi_negozi():
    """Tutti i negozi dei dati, come (tag_categoria, tag_chiave, nome,
    descrizione, inventario). Importa i moduli solo quando serve (loro
    importano questo modulo)."""
    from world.popola_negozi import NEGOZI_DA_POPOLARE
    from world.popola_negozi_abbigliamento import NEGOZI as ABBIGLIAMENTO
    from world.popola_negozi_cairo import NEGOZI as CAIRO
    from world.popola_negozi_cibo import NEGOZI as CIBO
    from world.popola_negozi_generici import NEGOZI as GENERICI
    from world.popola_negozi_zoog import NEGOZI as ZOOG
    from world.popola_forgiatura import MARO, MATERIALI_MARO
    from world.rooms_ulthar import FUCINA_MARO_TAG, TAG_CATEGORY as ULTHAR_TAG_CATEGORY

    tutti = list(NEGOZI_DA_POPOLARE)
    for categoria, elenco in (
        ("arkham_building", ABBIGLIAMENTO), ("arkham_building", CIBO),
        ("arkham_building", GENERICI), ("cairo_room", CAIRO),
        ("zoogvillage_room", ZOOG),
    ):
        tutti.extend((categoria, tag, nome, desc, inv) for tag, nome, desc, inv in elenco)
    tutti.append((ULTHAR_TAG_CATEGORY, FUCINA_MARO_TAG, MARO[0], MARO[1], MATERIALI_MARO))
    return tutti


def allinea_inglese():
    """Allinea alle due lingue cio' che esiste gia' nel mondo (TRADUZIONE.md
    3.4): i mercanti dei negozi e i loro inventari, e gli oggetti gia'
    comprati (negli inventari dei giocatori, nelle stanze, negli
    armadietti), ritrovati per nome italiano. Idempotente. La chiama
    COSTRUISCIMONDO (fase "lingua inglese")."""
    from evennia.objects.models import ObjectDB
    from evennia.utils import search

    mercanti = 0
    per_nome = {}
    for categoria, tag, nome, descrizione, inventario in cataloghi_negozi():
        for voce in inventario_per_db(inventario):
            per_nome.setdefault(voce["nome"], voce)
        for stanza in search.search_tag(tag, category=categoria)[:1]:
            mercante = trova_mercante(stanza)
            if mercante:
                allinea_mercante(mercante, nome, descrizione, inventario)
                mercanti += 1

    # anche gli inventari gia' salvati sugli NPC (per esempio i mercanti
    # degli hub alieni, che non stanno nei cataloghi qui sopra)
    for venditore in ObjectDB.objects.get_by_attribute(key="negozio"):
        for voce in venditore.attributes.get("negozio", default=None) or []:
            if hasattr(voce, "get") and voce.get("nome") and voce.get("nome_en"):  # anche _SaverDict
                per_nome.setdefault(str(voce["nome"]), voce)

    oggetti = 0
    for oggetto in ObjectDB.objects.filter(
        db_key__in=list(per_nome), db_typeclass_path__startswith="typeclasses.objects."
    ):
        voce = per_nome[oggetto.db_key]
        if not voce.get("nome_en"):
            continue
        # la descrizione inglese solo se quella italiana e' ancora quella
        # del negozio (un oggetto ritoccato dallo staff non si tocca)
        desc_en = voce.get("descrizione_en") if oggetto.db.desc == voce.get("descrizione") else None
        imposta_inglese(oggetto, nome=voce["nome_en"], desc=desc_en, alias=(voce.get("chiave_en"),))
        oggetti += 1
    return {"mercanti": mercanti, "oggetti": oggetti}
