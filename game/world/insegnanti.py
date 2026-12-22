"""
Insegnanti delle skill avanzate (audit del 15 dicembre 2026, ECO-10).

Otto professioni avanzate chiedevano skill oltre il massimo ottenibile:
PRACTICE arriva a 75 (CAP_PRACTICE), LEARN a 90 (CAP_LEARN), e nessuno
insegnava le armi, la teologia o l'occultismo oltre quei tetti:

    arms_master        sword 80, axe 80
    evil_avatar        theology 80
    good_avatar        theology 80
    master_of_the_deep dagger 80, spear 80
    occult_master      occult 95
    officer            handgun 80
    paladin            sword 80
    ranger             axe 85

Decisione dell'utente (17 dicembre 2026): insegnanti nuovi, senza toccare
le soglie della fonte (info_profs.txt).

- L'armaiolo di Arkham, Charles Browning (gia' mercante in Via Garrison
  Sud), insegna le skill d'arma richieste fino a 85.
- Il sacerdote del tempio di Ulthar (gia' terapeuta, sulla piazza della
  fontana) insegna la teologia fino al tetto normale di LEARN (90).
- Il Maestro Atal, nel Grande Tempio di Ulthar, insegna l'occultismo fino
  a 95 e le basi degli incantesimi. E' l'insegnante che la fonte nomina:
  "talk to Atal at the Temple of Bast in Ulthar... The foremost of these
  is probably Atal" (guides_beamage.txt), "the room where Master Atal
  stands (in the Temple of Atal...)" (guides_avoidstarving.txt).

Il tetto di LEARN di un insegnante per una skill sta in
db.tetti_insegnamento = {skill: tetto}; senza voce vale CAP_LEARN. La
fonte lo dice cosi': "An NPC can only teach a skill up to their own level
in the skill" (helps/learn.txt). Alzare il tetto per l'occultismo solo
con Atal non lo alza per nessun'altra skill ne' con nessun altro.

La fase di COSTRUISCIMONDO e' insegna_skill_avanzate(), idempotente.
professioni_irraggiungibili() calcola i massimi raggiungibili sul database
vivo e dice quali professioni avanzate restano chiuse (come lo script del
revisore citato in ECO-10).
"""

from evennia.utils import create, search

from world.lingua import T, imposta_bilingue, imposta_inglese

TAG_CATEGORIA = "insegnante_avanzato"

# Audit del 15 dicembre 2026 (ECO-10), decisione dell'utente
TETTO_ARMI_ARMAIOLO = 85
TETTO_OCCULTISMO_ATAL = 95

# Le skill d'arma che le professioni avanzate chiedono oltre il tetto di
# PRACTICE (75): sono queste, e solo queste, a servire davvero.
SKILL_ARMAIOLO = ("sword", "axe", "dagger", "spear", "handgun")

NOME_ATAL = T("Maestro Atal", "Master Atal")
DESC_ATAL = T(
    "Un vecchissimo sacerdote dalla veste bianca, il patriarca del tempio. Da "
    "giovane sali' con Barzai il Saggio sulle vette proibite di Hatheg-Kla, e "
    "fu l'unico a tornare. Parla piano, scegliendo le parole come se ciascuna "
    "potesse svegliare qualcosa: di cio' che sta oltre il velo sa piu' di "
    "chiunque altro nelle Dreamlands, e lo insegna a chi e' pronto.",
    "A very old priest in a white robe, the patriarch of the temple. In his "
    "youth he climbed the forbidden peaks of Hatheg-Kla with Barzai the Wise, "
    "and he alone came back. He speaks softly, choosing his words as if each "
    "might wake something: he knows more than anyone in the Dreamlands about "
    "what lies beyond the veil, and he teaches it to those who are ready.")


def tetto_learn(insegnante, skill_id):
    """Fin dove `insegnante` puo' portare `skill_id` con LEARN."""
    from typeclasses.characters import CAP_LEARN
    tetti = getattr(getattr(insegnante, "db", None), "tetti_insegnamento", None) or {}
    tetto = tetti.get(skill_id)
    return tetto if isinstance(tetto, int) and not isinstance(tetto, bool) and tetto > 0 else CAP_LEARN


def _insegna(npc, skill, tetti=None):
    """Aggiunge a npc le skill da insegnare e i loro tetti, senza togliere
    quelle che ha gia' (idempotente)."""
    insegnabili = list(npc.db.skills_insegnabili or [])
    for sid in skill:
        if sid not in insegnabili:
            insegnabili.append(sid)
    if insegnabili != list(npc.db.skills_insegnabili or []):
        npc.db.skills_insegnabili = insegnabili
    if tetti:
        attuali = dict(npc.db.tetti_insegnamento or {})
        nuovi = dict(attuali, **tetti)
        if nuovi != attuali:
            npc.db.tetti_insegnamento = nuovi
    # come gli altri insegnanti: nessun giocatore puo' fargli del male
    # (typeclasses/npcs.py: RUOLI_INTOCCABILI)
    if not npc.db.is_practice_trainer:
        npc.db.is_practice_trainer = True
    return npc


def _armaiolo():
    """Charles Browning, nella sua armeria di Arkham."""
    from world.economia import trova_mercante
    stanze = search.search_tag("building_browning_gunsmith", category="arkham_building")
    return trova_mercante(stanze[0]) if stanze else None


def _sacerdote_ulthar():
    """Il sacerdote del tempio di Ulthar (il terapeuta della piazza)."""
    from world.rooms_newbie import stanza_per_ruolo
    piazza = stanza_per_ruolo("ulthar_temple", "recall")
    if not piazza:
        return None
    return next((o for o in piazza.contents if o.attributes.get("terapeuta")), None)


def _atal():
    """Il Maestro Atal nel Grande Tempio di Ulthar: lo crea se manca."""
    from world.rooms_ulthar import TAG_CATEGORY as CATEGORIA_ULTHAR, TEMPLE_KEY
    esistente = search.search_tag("atal", category=TAG_CATEGORIA)
    if esistente:
        npc = esistente[0]
    else:
        tempio = search.search_tag(TEMPLE_KEY, category=CATEGORIA_ULTHAR)
        if not tempio:
            return None
        npc = create.create_object("typeclasses.npcs.NPC", key=NOME_ATAL.per("it"), location=tempio[0])
        npc.aliases.add("atal")
        npc.aliases.add("maestro")
        npc.db.ostile = False
        npc.db.livello = 60
        npc.tags.add("atal", category=TAG_CATEGORIA)
    if npc.key == NOME_ATAL.per("it"):
        imposta_inglese(npc, nome=NOME_ATAL.per("en"), alias=("atal", "master"))
        imposta_bilingue(npc, "desc", DESC_ATAL)
    return npc


def insegna_skill_avanzate():
    """Fase di COSTRUISCIMONDO (audit del 15 dicembre 2026, ECO-10): da' le
    skill avanzate ai tre insegnanti (e crea Atal se manca). Idempotente.
    Ritorna {ruolo: dbref o None se la stanza manca}."""
    esito = {}
    armaiolo = _armaiolo()
    if armaiolo:
        _insegna(armaiolo, SKILL_ARMAIOLO, {sid: TETTO_ARMI_ARMAIOLO for sid in SKILL_ARMAIOLO})
    esito["armaiolo"] = armaiolo.dbref if armaiolo else None
    sacerdote = _sacerdote_ulthar()
    if sacerdote:
        _insegna(sacerdote, ("theology",))
    esito["sacerdote"] = sacerdote.dbref if sacerdote else None
    atal = _atal()
    if atal:
        _insegna(atal, ("occult", "spell_casting"), {"occult": TETTO_OCCULTISMO_ATAL})
    esito["atal"] = atal.dbref if atal else None
    return esito


def massimi_raggiungibili():
    """{skill: valore massimo raggiungibile} sul database vivo: CAP_PRACTICE
    per le skill che una professione concede (PRACTICE le alza da sole),
    e per ogni insegnante il suo tetto di LEARN."""
    from evennia.objects.models import ObjectDB
    from typeclasses.characters import CAP_PRACTICE
    from world.professions_avanzate import PROFESSIONI_AVANZATE
    from world.professions_newbie import NEWBIE_PROFESSIONS

    massimi = {}
    for professione in list(NEWBIE_PROFESSIONS.values()) + list(PROFESSIONI_AVANZATE.values()):
        for skill in (professione.get("skill_per_livello") or {}).values():
            for sid in skill:
                massimi[sid] = max(massimi.get(sid, 0), CAP_PRACTICE)
    for npc in ObjectDB.objects.get_by_attribute(key="skills_insegnabili"):
        for sid in (npc.db.skills_insegnabili or []):
            massimi[sid] = max(massimi.get(sid, 0), tetto_learn(npc, sid))
    return massimi


def professioni_irraggiungibili():
    """{professione avanzata: [(skill, soglia, massimo)]} delle professioni
    che chiedono una skill oltre il massimo raggiungibile. Vuoto se tutte
    sono ottenibili."""
    from world.professions_avanzate import PROFESSIONI_AVANZATE

    massimi = massimi_raggiungibili()
    chiuse = {}
    for pid, professione in PROFESSIONI_AVANZATE.items():
        guai = [(sid, soglia, massimi.get(sid, 0))
                for sid, soglia in (professione["condizioni"].get("skill") or {}).items()
                if massimi.get(sid, 0) < soglia]
        if guai:
            chiuse[pid] = guai
    return chiuse
