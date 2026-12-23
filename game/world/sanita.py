"""
Sanity con conseguenze meccaniche vere (Fase G, sesta tornata).
Confermato dalla scansione esaustiva (helps/sanity.txt, helps/therapy.txt,
helps/psychology.txt) che la sanity NON era un semplice stat cosmetico
come nel porting fino a questo punto:

    "As your character's sanity erodes, they will begin to act
    strangely. They will perform random actions without your
    commands. They may randomly attack an NPC for no reason, or
    randomly flee from a fight they are winning. Conversely, they may
    refuse to flee from a fight they are losing. They may grumble,
    mutter, laugh, cry, or simply wander around."

Il recupero era via THERAPY (NPC dedicato, a pagamento, non garantito)
o la skill PSYCHOLOGY (costa 300 movimento, ~30 secondi, puo' ritorcersi
contro chi la usa).

NON specificato dalla fonte (scelte di design esplicite): le soglie
esatte di sanity per ogni comportamento erratico, quanto scende la
sanity vedendo un orrore, i costi/percentuali di THERAPY/PSYCHOLOGY.

Fase K, venticinquesima tornata - chiusi 4 gap trovati nell'audit,
tutti confermati dalla fonte (helps/sanity.txt, psychology.txt):
- Mancava "ridere" tra le reazioni erratiche elencate dalla fonte
  ("grumble, mutter, laugh, cry, or simply wander").
- "Training your Intelligence decreases your sanity, while training
  your Wisdom increases it" - mai agganciato a TRAIN (vedi
  typeclasses/characters.py:train_attributo).
- "Gaining a level increases your sanity" - mai agganciato a
  sale_di_livello() (world/esperienza.py).
- "casting certain spells decreases it" - vedi
  FAMIGLIE_MAGIA_PROIBITA in world/magic.py: nessuna lista dalla
  fonte, qui una scelta dichiarata (le famiglie di incantesimi piu'
  esplicitamente orrorifiche/proibite del registro: Negromanzia,
  Magia degli Antichi, Magia del Caos, Via dell'Evocatore, Voodoo,
  Magia Divina - quest'ultima per via di Evoca Antico).
- PSYCHOLOGY ora impiega davvero i ~30 secondi dichiarati dalla fonte
  invece di risolversi all'istante (world/skills.py aveva gia' la
  costante DURATA_PSYCHOLOGY_SECONDI, mai usata). La fonte descrive
  un'interruzione (STAND/uscire dalla stanza/colpo subito) solo per lo
  SPELL CASTING, non per PSYCHOLOGY: qui non se ne inventa una
  analoga non descritta, si aggiunge solo il ritardo.
- Resistenza alla paura ora PER TIPO (db.resistenze_paura, un dict)
  invece di un singolo contatore generico, come richiede la fonte
  ("resistance to CERTAIN TYPES of fear"). Il "tipo" viene dal nuovo
  campo dati["tipo_orrore"] di ogni mostro in world/mostri.py (bestiario
  gia' dichiarato come invenzione originale in quel modulo, quindi
  categorizzarlo per tipo di orrore Mythos e' nello stesso spirito):
  non_morti, profondi, esterni, antichi, onirici, o "sconosciuto" come
  ripiego per chi non ha ancora un tipo assegnato.
"""

import random

from world.colori import ORRORE_MAGIA, RESET
from world.lingua import N, T

# Non world.colori.orrore(): la sua f-string ridurrebbe un testo bilingue
# alla lingua attiva (chi ha dato il comando), anche nei messaggi alla
# stanza e in quelli che arrivano fuori dai comandi.


def _orrore(testo):
    return ORRORE_MAGIA + testo + RESET

SOGLIA_ERRATICO = 30      # sotto questa sanity, rischio di azioni erratiche
SOGLIA_GRAVE = 10         # sotto questa, il rischio raddoppia

COSTO_PSYCHOLOGY_MOVIMENTO = 300
DURATA_PSYCHOLOGY_SECONDI = 30

BONUS_SANITA_LIVELLO = 2          # + (saggezza // 10), coerente con bonus_practice
DELTA_SANITA_TRAIN_INT = -2       # allenare Intelligenza riduce la sanity
DELTA_SANITA_TRAIN_WIS = 2        # allenare Saggezza la aumenta


def perdi_sanita(personaggio, quantita, fonte=None, tipo=None):
    """Riduce la sanity di `personaggio` per aver visto/affrontato
    qualcosa di orrorifico. La resistenza accumulata PER TIPO (vedi
    db.resistenze_paura) attutisce leggermente il colpo, e cresce un
    po' a ogni esposizione (assuefazione). `tipo` e' una delle chiavi
    usate da world/mostri.py (o None/"generico" per chi non lo indica)."""
    tipo = tipo or "generico"
    resistenze = personaggio.db.resistenze_paura or {}
    resistenza = resistenze.get(tipo, 0)
    quantita_effettiva = max(1, quantita - resistenza // 10)
    if (personaggio.db.stati or {}).get("rilassato"):
        # Fase K, settima tornata: incantesimo Relax - aumenta la
        # resistenza alla perdita di sanity per la sua durata.
        quantita_effettiva = max(1, quantita_effettiva // 2)
    personaggio.db.sanity = max(0, (personaggio.db.sanity or 0) - quantita_effettiva)
    resistenze[tipo] = min(100, resistenza + 1)
    personaggio.db.resistenze_paura = resistenze

    if fonte:
        personaggio.msg(_orrore(T("Guardi {fonte}, e qualcosa ti scuote nel profondo.",
                                   "The sight of {fonte} shakes you to the core.").format(fonte=fonte)))
    if (personaggio.db.sanity or 0) <= SOGLIA_GRAVE:
        personaggio.msg(_orrore(T("La tua mente vacilla sull'orlo del baratro.",
                                   "Your mind teeters on the brink of the abyss.")))


def sanita_da_train_attributo(personaggio, attr):
    """Da chiamare da Character.train_attributo() dopo un TRAIN riuscito
    su INT o WIS (helps/sanity.txt, vedi nota di modulo)."""
    if attr == "int":
        delta = DELTA_SANITA_TRAIN_INT
    elif attr == "wis":
        delta = DELTA_SANITA_TRAIN_WIS
    else:
        return
    massimo = personaggio.db.sanity_max or 100
    personaggio.db.sanity = max(0, min(massimo, (personaggio.db.sanity or 0) + delta))


def bonus_sanita_livello(saggezza):
    """Quanta sanity (massima e attuale) si guadagna salendo di livello
    (helps/sanity.txt: "Gaining a level increases your sanity") - stessa
    forma delle altre ricompense di livello in world/esperienza.py, che
    gia' legano Saggezza a bonus_practice."""
    return BONUS_SANITA_LIVELLO + saggezza // 10


def azione_erratica_possibile(personaggio):
    """Controlla se scatta un'azione erratica in questo round di
    combattimento (vedi world/combat.py). Ritorna una stringa che
    descrive l'azione da eseguire, o None."""
    sanity = personaggio.db.sanity or 0
    if sanity > SOGLIA_ERRATICO:
        return None

    rischio = 15 if sanity <= SOGLIA_GRAVE else 7
    if random.randint(1, 100) > rischio:
        return None

    return random.choice([
        "attacca_a_caso", "fugge", "non_fugge", "borbotta", "ride", "piange", "vaga",
    ])


def applica_azione_erratica(personaggio, azione):
    """Esegue l'azione erratica scelta da azione_erratica_possibile."""
    if azione == "borbotta":
        personaggio.location.msg_contents(
            _orrore(T("{nome} borbotta qualcosa di incomprensibile.", "{nome} mutters something unintelligible.")),
            mapping={"nome": personaggio})
    elif azione == "ride":
        personaggio.location.msg_contents(
            _orrore(T("{nome} scoppia in una risata isterica.", "{nome} bursts into hysterical laughter.")),
            mapping={"nome": personaggio})
    elif azione == "piange":
        personaggio.location.msg_contents(
            _orrore(T("{nome} scoppia improvvisamente in lacrime.", "{nome} suddenly bursts into tears.")),
            mapping={"nome": personaggio})
    elif azione == "vaga":
        stanza = personaggio.location
        # Analisi del 13 dicembre 2026: anche la follia passava attraverso
        # le porte chiuse. Si vaga solo per le uscite aperte.
        uscite = [u for u in stanza.exits if not u.db.chiusa] if stanza else []
        if uscite:
            uscita = random.choice(uscite)
            personaggio.msg(_orrore(T("Vaghi senza meta e finisci per andare verso {uscita}.",
                                       "You wander aimlessly and end up heading {uscita}.").format(uscita=N(uscita))))
            personaggio.move_to(uscita.destination, quiet=True)
    elif azione == "attacca_a_caso":
        from world.pk import e_scollegato
        stanza = personaggio.location
        candidati = [
            o for o in stanza.contents
            if o is not personaggio and getattr(o, "vivo", False)
            # chi non e' in gioco, o e' nel tempo di grazia, non si attacca
            # (decisione dell'utente del 22 dicembre 2026)
            and not e_scollegato(o, personaggio)
        ] if stanza else []
        if candidati:
            bersaglio = random.choice(candidati)
            personaggio.location.msg_contents(
                _orrore(T("{nome}, sopraffatto/a dalla follia, attacca {bersaglio} senza motivo!",
                          "{nome}, overcome by madness, attacks {bersaglio} for no reason!")),
                mapping={"nome": personaggio, "bersaglio": bersaglio},
            )
            personaggio.avvia_combattimento(bersaglio)
    elif azione == "fugge":
        from world.combat import tenta_fuga
        personaggio.msg(_orrore(T("Un panico improvviso ti spinge a fuggire, anche se stai vincendo.",
                                   "A sudden panic drives you to flee, even though you are winning.")))
        tenta_fuga(personaggio)
    elif azione == "non_fugge":
        personaggio.db.wimpy_soglia_ignorata_temp = True
        personaggio.msg(_orrore(T("Qualcosa dentro di te rifiuta di fuggire, qualunque cosa succeda.",
                                   "Something within you refuses to flee, whatever happens.")))


def terapia_disponibile(stanza):
    """C'e' un terapeuta in questa stanza?"""
    if not stanza:
        return []
    return [o for o in stanza.contents if o.db.terapeuta]


TRATTAMENTI_THERAPY = {
    "base": (T("una seduta di base", "a basic session"), 20, 15),
    "intensiva": (T("una seduta intensiva", "an intensive session"), 60, 40),
    "completa": (T("una seduta completa", "a full session"), 150, 100),
}

# Il nome del trattamento che scrive chi gioca in inglese (THERAPY basic).
TRATTAMENTI_INGLESE = {"base": "basic", "intensiva": "intensive", "completa": "full"}


def trova_trattamento(testo):
    """La chiave di un trattamento dal nome italiano o inglese."""
    testo = (testo or "").strip().lower()
    if testo in TRATTAMENTI_THERAPY:
        return testo
    for tid, nome_en in TRATTAMENTI_INGLESE.items():
        if testo == nome_en:
            return tid
    return None


def esegui_therapy(personaggio, terapeuta, trattamento_id):
    """THERAPY <trattamento>: a pagamento, non garantita."""
    trattamento = TRATTAMENTI_THERAPY.get(trova_trattamento(trattamento_id))
    if not trattamento:
        return False, T("Trattamento sconosciuto. Usa THERAPY per vedere la lista.",
                        "Unknown treatment. Use THERAPY to see the list.")
    nome, costo, recupero_max = trattamento
    oro = personaggio.db.gold or 0
    if oro < costo:
        return False, T("{nome} costa {costo} oro: non ne hai abbastanza.",
                         "{nome} costs {costo} gold: you don't have enough.").format(
            nome=nome.capitalize(), costo=costo)

    personaggio.db.gold = oro - costo
    if random.randint(1, 100) <= 20:
        return False, T("{terapeuta} fa del proprio meglio, ma {nome} non sortisce alcun effetto.",
                         "{terapeuta} does their best, but {nome} has no effect.").format(
            terapeuta=N(terapeuta), nome=nome)

    recupero = random.randint(recupero_max // 2, recupero_max)
    personaggio.db.sanity = min(personaggio.db.sanity_max or 100, (personaggio.db.sanity or 0) + recupero)
    return True, T("{terapeuta} ti somministra {nome}: recuperi {recupero} sanity.",
                   "{terapeuta} gives you {nome}: you recover {recupero} sanity.").format(
        terapeuta=N(terapeuta), nome=nome, recupero=recupero)


def esegui_psychology(guaritore, bersaglio):
    """PSYCHOLOGY <personaggio>: gratuita ma costa 300 movimento. Fase 1:
    valida e avvia la seduta, che si risolve da sola dopo
    DURATA_PSYCHOLOGY_SECONDI (~30s, confermato dalla fonte - la
    costante esisteva gia' ma non era mai stata usata). Ritorna
    (ok, messaggio_immediato); l'esito finale arriva via guaritore.msg()
    da _completa_psychology. La fonte non descrive un'interruzione per
    PSYCHOLOGY (a differenza dello spell casting): qui non se ne inventa
    una non documentata."""
    if guaritore.skill_rating("self_discipline") <= 0 and guaritore.skill_rating("psychology") <= 0:
        return False, T("Non conosci la skill Psicologia.", "You don't know the Psychology skill.")
    # Audit del 15 dicembre 2026 (CMB-21): su un PNG senza sanita' (un
    # mostro) la seduta gliene assegnava una, sotto la soglia grave: da li'
    # perdeva il 15% dei round in azioni erratiche. Valeva anche su uscite
    # e oggetti. Solo chi ha davvero una sanita'.
    if bersaglio is None or getattr(getattr(bersaglio, "db", None), "sanity", None) is None:
        return False, T("{nome} non ha una mente che tu possa aiutare.",
                        "{nome} has no mind you can help.").format(nome=N(bersaglio) if bersaglio else "?")
    if guaritore.db.sessione_psicologia_in_corso:
        return False, T("Stai gia' conducendo una seduta di psicologia.", "You are already conducting a psychology session.")
    if (guaritore.db.move or 0) < COSTO_PSYCHOLOGY_MOVIMENTO:
        return False, T("Non hai abbastanza movimento per una seduta di psicologia.",
                        "You don't have enough movement for a psychology session.")

    guaritore.db.move -= COSTO_PSYCHOLOGY_MOVIMENTO
    guaritore.db.sessione_psicologia_in_corso = {"bersaglio": bersaglio}

    from evennia.utils import delay
    delay(DURATA_PSYCHOLOGY_SECONDI, _completa_psychology, guaritore)
    return True, T("Cominci una seduta di psicologia con {nome}...",
                   "You begin a psychology session with {nome}...").format(nome=N(bersaglio))


def _completa_psychology(guaritore):
    # callback programmata: chi cura puo' non esistere piu' quando arriva
    if not guaritore.pk:
        return
    dati = guaritore.db.sessione_psicologia_in_corso
    if not dati:
        return
    guaritore.db.sessione_psicologia_in_corso = None
    bersaglio = dati["bersaglio"]
    if not bersaglio or not bersaglio.pk or bersaglio.db.sanity is None:
        guaritore.msg(T("Il bersaglio della tua seduta di psicologia non e' piu' disponibile.",
                        "The subject of your psychology session is no longer available."))
        return

    rating = max(guaritore.skill_rating("psychology"), guaritore.skill_rating("self_discipline"))

    sanity_guaritore = guaritore.db.sanity or 0
    sanity_bersaglio = bersaglio.db.sanity or 0
    percentuale_successo = max(5, min(95, rating - max(0, sanity_guaritore - sanity_bersaglio) // 5))

    if random.randint(1, 100) > percentuale_successo:
        contraccolpo = random.randint(2, 8)
        guaritore.db.sanity = max(0, sanity_guaritore - contraccolpo)
        guaritore.msg(T(
            "Il tentativo di aiutare {nome} ti si ritorce contro: "
            "perdi {contraccolpo} sanity.",
            "Your attempt to help {nome} backfires on you: "
            "you lose {contraccolpo} sanity.",
        ).format(nome=N(bersaglio), contraccolpo=contraccolpo))
        return

    recupero = random.randint(5, 15)
    bersaglio.db.sanity = min(bersaglio.db.sanity_max or 100, sanity_bersaglio + recupero)
    guaritore.msg(T("Aiuti {nome} a recuperare {recupero} sanity.",
                     "You help {nome} recover {recupero} sanity.").format(nome=N(bersaglio), recupero=recupero))
