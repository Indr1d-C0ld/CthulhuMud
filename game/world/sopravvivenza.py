"""
Fame e sete (Fase G, prima tornata): confermato dalla scansione
esaustiva del sito originale (research/REPORT.md, helps/eat.txt) come
meccanica REALE, non solo un consiglio di buon senso come pensavamo
prima di leggere la fonte per intero:

    "hunger and/or thirst can seriously weaken your character,
    eventually leading to death."

La fonte non specifica pero' i numeri esatti (soglie, velocita' di
aumento, entita' della penalita', danno da fame/sete acuta): quelli
qui sotto sono scelte di design esplicite, facili da ritarare.

Nomi degli attributi: NON "fame" (gia' usato da Character.db.fame per
i punti Fama/reputazione, un concetto completamente diverso
nell'originale) - qui si usa "appetito" (bisogno di cibo) e "sete"
(bisogno di acqua), entrambi 0 (sazio/idratato) - 100 (morente).

Incantesimi confermati dalla fonte, poi implementati in tornate
successive (world/magic.py): CREATE FOOD/CREATE BUFFET, CREATE
WATER/CREATE SPRING (Fase K, sesta tornata); ASCETICISM (sospende il
bisogno), BURNING THIRST/GNAWING HUNGER (infliggono fame/sete al
bersaglio - Fase K, settima tornata).
"""

from world.colori import PERICOLO, RESET
from world.lingua import N, T

SOGLIA_AVVISO = 50       # "hai fame"/"hai sete" - solo messaggio
SOGLIA_PENALITA = 80     # penalita' meccanica (vedi typeclasses/living.py)
SOGLIA_CRITICA = 100     # inizia il danno periodico

PENALITA_COLPIRE = 15    # malus a calcola_hit_chance oltre SOGLIA_PENALITA
DANNO_CRITICO = 3        # danno per tick oltre SOGLIA_CRITICA (per fame E sete)

AUMENTO_PER_TICK = 5     # quanto sale appetito/sete a ogni tick di sopravvivenza

# Audit del 15 dicembre 2026 (CMB-20, decisione dell'utente): fame e sete
# devono poter uccidere, come nella fonte ("eventually leading to death").
# Il danno critico (fino a 6 ogni 10 minuti) era sempre inferiore alla
# rigenerazione in piedi: con questa regola, oltre SOGLIA_CRITICA di fame
# o di sete gli HP smettono di rigenerarsi (mana e movimento no), e il
# danno porta alla morte. Gli avvisi arrivano prima, a SOGLIA_PENALITA.
FAME_SETE_FERMANO_RIGENERAZIONE_HP = True


def blocca_rigenerazione_hp(personaggio):
    """Vero se fame o sete sono critiche e la rigenerazione degli HP e'
    sospesa (usato da world/posizione.py:applica_tick_rigenerazione)."""
    if not FAME_SETE_FERMANO_RIGENERAZIONE_HP:
        return False
    if (personaggio.db.stati or {}).get("ascetismo"):
        return False
    return ((personaggio.db.appetito or 0) >= SOGLIA_CRITICA
            or (personaggio.db.sete or 0) >= SOGLIA_CRITICA)


# Creati al caricamento del modulo (in italiano: vedi world/lingua.py,
# precarica_moduli): valgono come la parola italiana nei confronti
# (SCORE controlla `!= "nessuno"`) ed escono nella lingua di chi legge.
STATI_BISOGNO = {
    "critico": T("critico", "critical"),
    "grave": T("grave", "severe"),
    "presente": T("presente", "present"),
    "nessuno": T("nessuno", "none"),
}


def stato_bisogno(valore):
    """Descrizione testuale di un livello di appetito/sete (0-100)."""
    if valore >= SOGLIA_CRITICA:
        return STATI_BISOGNO["critico"]
    if valore >= SOGLIA_PENALITA:
        return STATI_BISOGNO["grave"]
    if valore >= SOGLIA_AVVISO:
        return STATI_BISOGNO["presente"]
    return STATI_BISOGNO["nessuno"]


def penalita_fame_sete(personaggio):
    """Malus totale a calcola_hit_chance per fame e/o sete gravi/critiche
    (usato da typeclasses/living.py)."""
    malus = 0
    if (personaggio.db.appetito or 0) >= SOGLIA_PENALITA:
        malus += PENALITA_COLPIRE
    if (personaggio.db.sete or 0) >= SOGLIA_PENALITA:
        malus += PENALITA_COLPIRE
    return malus


def applica_tick_sopravvivenza(personaggio):
    """Fa avanzare fame/sete di un personaggio di un tick; applica danno
    critico se necessario. Ritorna True se il personaggio e' morto per
    fame/sete in questo tick (per lasciare che il chiamante gestisca la
    morte con world.combat.gestisci_morte)."""
    if (personaggio.db.stati or {}).get("ascetismo"):
        # Fase K, settima tornata: incantesimo Ascetismo - sospende del
        # tutto il bisogno di cibo/acqua per la sua durata.
        return False
    appetito = min(100, (personaggio.db.appetito or 0) + AUMENTO_PER_TICK)
    sete = min(100, (personaggio.db.sete or 0) + AUMENTO_PER_TICK)
    appetito_prima = personaggio.db.appetito or 0
    sete_prima = personaggio.db.sete or 0
    personaggio.db.appetito = appetito
    personaggio.db.sete = sete

    if appetito_prima < SOGLIA_AVVISO <= appetito:
        personaggio.msg(T("Ti brontola lo stomaco: hai fame.", "Your stomach growls: you are hungry."))
    if sete_prima < SOGLIA_AVVISO <= sete:
        personaggio.msg(T("Hai la gola secca: hai sete.", "Your throat is dry: you are thirsty."))
    # Audit del 15 dicembre 2026 (CMB-20): avvisi chiari prima che fame e
    # sete fermino la guarigione e comincino a uccidere.
    if appetito_prima < SOGLIA_PENALITA <= appetito:
        personaggio.msg(PERICOLO + T(
            "La fame ti indebolisce. Se non mangi presto smetterai di guarire, e il digiuno ti uccidera'.",
            "Hunger is weakening you. If you don't eat soon you will stop healing, and starvation will kill you.")
            + RESET)
    if sete_prima < SOGLIA_PENALITA <= sete:
        personaggio.msg(PERICOLO + T(
            "La sete ti indebolisce. Se non bevi presto smetterai di guarire, e la sete ti uccidera'.",
            "Thirst is weakening you. If you don't drink soon you will stop healing, and thirst will kill you.")
            + RESET)
    if FAME_SETE_FERMANO_RIGENERAZIONE_HP and (
        (appetito_prima < SOGLIA_CRITICA <= appetito) or (sete_prima < SOGLIA_CRITICA <= sete)
    ):
        personaggio.msg(PERICOLO + T(
            "Le ferite non si rimarginano piu': mangia e bevi, o morirai.",
            "Your wounds no longer heal: eat and drink, or you will die.") + RESET)

    danno = 0
    if appetito >= SOGLIA_CRITICA:
        # PERICOLO + T + RESET e non pericolo(T(...)): colora() e' una
        # f-string e ridurrebbe il testo alla lingua attiva (qui, fuori
        # dai comandi, l'italiano)
        personaggio.msg(PERICOLO + T("Lo stomaco vuoto ti sta divorando dal di dentro.",
                                     "Your empty stomach is devouring you from within.") + RESET)
        danno += DANNO_CRITICO
    if sete >= SOGLIA_CRITICA:
        personaggio.msg(PERICOLO + T("La sete ti sta prosciugando.", "Thirst is draining you dry.") + RESET)
        danno += DANNO_CRITICO

    if danno:
        return personaggio.subisci_danno(danno, fisico=False)
    return False


def mangia(personaggio, oggetto):
    """EAT: consuma un oggetto con db.cibo impostato (valore nutritivo), o
    con db.mana_ripristino (Fase K, decima tornata: Riserva di Mana -
    pillola di mana creata da CAST 'MANA STORAGE'). Ritorna (ok, messaggio).
    Confermato dalla fonte (helps/eat.txt): "You can eat and drink while
    debating and casting spells, but not during combat" - da qui il
    controllo qui sotto, condiviso anche da FEED (commands/
    cthulhu_sopravvivenza.py) dato che entrambi passano da questa
    funzione."""
    nome = N(oggetto)  # prima di delete(): poi il nome inglese non si legge piu'
    if getattr(personaggio, "in_combattimento", False):
        return False, T("Non puoi mangiare mentre sei in combattimento.", "You can't eat while in combat.")
    if oggetto.db.mana_ripristino:
        # FEED puo' far mangiare un NPC, che non ha mana_max: in quel caso
        # l'oggetto si consuma senza effetto invece di sollevare TypeError.
        if personaggio.db.mana_max is not None:
            personaggio.db.mana = min(personaggio.db.mana_max, (personaggio.db.mana or 0) + oggetto.db.mana_ripristino)
        oggetto.delete()
        return True, T("Mangi {oggetto} e senti il mana rifluire in te.",
                       "You eat {oggetto} and feel mana flowing back into you.").format(oggetto=nome)
    valore = oggetto.db.cibo
    if not valore:
        return False, T("{oggetto} non si puo' mangiare.", "{oggetto} is not edible.").format(oggetto=nome)
    personaggio.db.appetito = max(0, (personaggio.db.appetito or 0) - valore)
    oggetto.delete()
    return True, T("Mangi {oggetto}.", "You eat {oggetto}.").format(oggetto=nome)


def bevi(personaggio, oggetto):
    """DRINK: consuma un oggetto con db.bevanda impostato (valore
    idratante). Se l'oggetto e' stato benedetto (Fase K, decima tornata:
    CAST 'BESTOW BLESSING') applica anche il beneficio di Benedizione, o
    danno se chi beve e' non-morto. Ritorna (ok, messaggio). Stesso
    controllo di mangia() sul combattimento (helps/eat.txt)."""
    nome = N(oggetto)  # prima di delete(): poi il nome inglese non si legge piu'
    if getattr(personaggio, "in_combattimento", False):
        return False, T("Non puoi bere mentre sei in combattimento.", "You can't drink while in combat.")
    valore = oggetto.db.bevanda
    if not valore:
        return False, T("{oggetto} non si puo' bere.", "{oggetto} is not drinkable.").format(oggetto=nome)
    personaggio.db.sete = max(0, (personaggio.db.sete or 0) - valore)
    messaggio_extra = ""
    if oggetto.db.benedizione:
        e_non_morto = bool(
            getattr(personaggio, "db", None)
            and (personaggio.db.non_morto or personaggio.db.sottorazza in ("lich", "vampire"))
        )
        if e_non_morto:
            import random
            danno = random.randint(10, 18)
            messaggio_extra = T(" La benedizione ti brucia dall'interno!", " The blessing burns you from within!")
            # Analisi del 13 dicembre 2026: la morte non veniva gestita e
            # il non morto restava a 0 HP, senza morire ne' rigenerarsi.
            if personaggio.subisci_danno(danno, fisico=False):
                oggetto.delete()
                from world.combat import gestisci_morte
                gestisci_morte(personaggio)
                return True, T("Bevi l'acqua benedetta.{extra}", "You drink the blessed water.{extra}").format(
                    extra=messaggio_extra)
        else:
            # Stesso difetto e stessa correzione della Benedizione in
            # world/magic.py:_effetto_bless (vedi la nota li').
            from world.sottorazze import applica_buff_temporaneo
            applica_buff_temporaneo(personaggio, "bonus_colpire", 15, 60,
                                    T("L'effetto della Benedizione svanisce.",
                                      "The effect of the Blessing fades."))
            messaggio_extra = T(" Ti senti improvvisamente benedetto/a.", " You suddenly feel blessed.")
    if oggetto.db.pozione_spell:
        # Audit del 15 dicembre 2026 (MAG-19): le pozioni di Crea Pozione
        # liberano il loro incantesimo, subito dopo «Bevi ...»
        from evennia.utils import delay
        from world.magic import effetto_pozione
        delay(0.2, effetto_pozione, personaggio, oggetto.db.pozione_spell)
    oggetto.delete()
    return True, T("Bevi {oggetto}.{extra}", "You drink {oggetto}.{extra}").format(
        oggetto=nome, extra=messaggio_extra)


def avvia_sopravvivenza():
    """Crea lo script globale del tick fame/sete se non e' gia' in
    esecuzione (idempotente, come tutti i builder di questa fase)."""
    from evennia.scripts.models import ScriptDB

    esistente = ScriptDB.objects.filter(db_key="sopravvivenza")
    if esistente:
        return esistente[0]

    from evennia.utils import create
    return create.create_script("typeclasses.scripts.SopravvivenzaScript")
