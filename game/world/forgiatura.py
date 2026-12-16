"""
Forgiatura: FORGE/FIX/REFIT (Fase G, terza tornata) - sostituisce il
precedente REPAIR a pagamento in Oro (commands/cthulhu_equip.py,
CmdRepair, rimosso), risultato non fedele alla fonte una volta letta
per intero (research/REPORT.md). Confermato verbatim dalla fonte
(guides_forging.txt, helps/forging.txt):

    "You must be holding the raw material you wish to use, and you
    must be standing in a room that contains an anvil or a forge...
    Using the FORGE command costs 200 movement points... FIX...
    costs 80 movement points... REFIT... costs 100 movement points."

Anche confermato: FORGE non puo' creare un oggetto di livello superiore
al proprio; la qualita' dipende da livello, qualita' del materiale e
rating in Forgiatura; FIX rischia di rompere l'oggetto (rischio che
scende salendo di rating); un blacksmith con incudine (es. Maro a
Ulthar, citato esplicitamente dalla fonte) permette di forgiare senza
sapere l'incantesimo Greater Creation per crearsi un'incudine.

NON specificato dalla fonte (scelte di design esplicite): le formule
numeriche esatte di danno/classe armatura risultanti, le percentuali
di successo/rottura, i tipi esatti di materiale e il loro valore.
GUNSMITH (armi da fuoco/munizioni, richiede anche Esplosivi e Chimica)
e' costruito a parte in world/munizioni.py (Fase K, settima tornata),
con lo stesso schema di rischio/qualita' legato al rating.
"""

import random

from world.equipment import CONDIZIONE_INIZIALE
from world.lingua import N, T, imposta_bilingue, imposta_inglese

COSTO_FORGE = 200
COSTO_FIX = 80
COSTO_REFIT = 100
# Audit del 15 dicembre 2026 (ECO-19): REFIT accettava qualunque livello
# (anche 10^22, e l'oggetto non era piu' indossabile da nessuno). Ora al
# massimo il livello del personaggio piu' questo margine.
MARGINE_LIVELLO_REFIT = 10

# tipo (come da FORGE <tipo>) -> (slot, tipo_arma/None, dado_min, dado_max, bonus_danno_base, classe_armatura_base)
TIPI_FORGIABILI = {
    "dagger": ("arma", "dagger", 1, 4, 0, 0),
    "sword": ("arma", "sword", 2, 6, 0, 0),
    "mace": ("arma", "mace", 1, 5, 0, 0),
    "spear": ("arma", "spear", 2, 5, 0, 0),
    "whip": ("arma", "whip", 1, 4, 0, 0),
    "flail": ("arma", "flail", 2, 6, 0, 0),
    "axe": ("arma", "axe", 2, 6, 0, 0),
    "polearm": ("arma", "polearm", 2, 7, 0, 0),
    "bow": ("arma", "bow", 1, 6, 0, 0),
    "armor": ("corpo", None, 0, 0, 0, 4),
    "shield": ("scudo", None, 0, 0, 0, 3),
    "helmet": ("testa", None, 0, 0, 0, 2),
}

# chiave materiale -> (nome, qualita')
MATERIALI = {
    "cristallo": (T("un cristallo grezzo", "a raw crystal"), 10),
    "oro": (T("una pepita d'oro", "a gold nugget"), 20),
    "diamante": (T("un diamante grezzo", "a rough diamond"), 35),
    "mithril": (T("una scheggia di mithril", "a mithril shard"), 50),
}

# Il nome dell'oggetto forgiato: la chiave italiana resta quella di
# sempre (il tipo e' gia' inglese, come nella fonte), l'inglese va in
# db.nome_en (vedi forgia() e allinea_inglese()).
NOME_FORGIATO = "{tipo} forgiato da {autore}"  # non tradurre
NOME_FORGIATO_EN = "{tipo} forged by {autore}"  # non tradurre
FATTURA = {"pregiata": T("pregiata", "fine"), "robusta": T("robusta", "sturdy")}
DESC_FORGIATO = T("Un oggetto forgiato a mano, di fattura {fattura}.",
                  "A hand-forged item of {fattura} workmanship.")


def c_e_incudine(stanza):
    """C'e' un'incudine o una forgia in questa stanza?"""
    if not stanza:
        return False
    return any(obj.db.incudine for obj in stanza.contents)


def _rating_forgiatura(personaggio):
    return personaggio.skill_rating("forging")


def scegli_materiale(personaggio, nome=None):
    """Il materiale da lavorare fra quelli che il personaggio ha addosso.
    Con `nome` quello che corrisponde (None se non c'e'); senza, il meno
    pregiato. Ritorna (materiale_o_None, scelto_da_solo: bool).

    Audit del 15 dicembre 2026 (ECO-19): FORGE e GUNSMITH consumavano il
    primo materiale che trovavano, anche il mithril da 150 oro, senza
    possibilita' di scelta."""
    materiali = [o for o in personaggio.contents if o.db.materiale_forgiatura]
    if nome:
        trovati = personaggio.search(nome, candidates=materiali, quiet=True) if materiali else []
        return (trovati[0] if trovati else None), False
    if not materiali:
        return None, False
    materiali.sort(key=lambda o: o.db.materiale_forgiatura or 0)
    tipi_diversi = len({o.db.materiale_forgiatura for o in materiali}) > 1
    return materiali[0], tipi_diversi


def forgia(personaggio, tipo, materiale, livello=None):
    """FORGE <tipo> [livello]: crea un'arma o un pezzo d'armatura dal
    materiale tenuto in mano. Ritorna (ok, messaggio, oggetto_o_None)."""
    from evennia.utils import create

    tipo = tipo.lower()
    if tipo not in TIPI_FORGIABILI:
        tipi = ", ".join(TIPI_FORGIABILI)
        return False, T("Tipo sconosciuto. Scegli tra: {tipi}.",
                        "Unknown type. Choose from: {tipi}.").format(tipi=tipi), None
    if not c_e_incudine(personaggio.location):
        return False, T("Ti serve un'incudine o una forgia per forgiare qualcosa.",
                        "You need an anvil or a forge to forge anything."), None
    if _rating_forgiatura(personaggio) <= 0:
        return False, T("Non conosci la skill Forgiatura.", "You don't know the Forging skill."), None
    if (personaggio.db.move or 0) < COSTO_FORGE:
        return False, T("Sei troppo stanco per forgiare (serve piu' movimento).",
                        "You are too tired to forge (you need more movement)."), None
    if not materiale or not materiale.db.materiale_forgiatura:
        return False, T("Devi tenere in mano un materiale da forgiare.",
                        "You must be holding a material to forge."), None

    livello_proprio = personaggio.livello_per_equip()
    if livello is None:
        livello = livello_proprio
    if livello > livello_proprio:
        return False, T("Non puoi forgiare qualcosa di livello superiore al tuo ({livello}).",
                        "You can't forge anything above your own level ({livello}).").format(
            livello=livello_proprio), None

    personaggio.db.move -= COSTO_FORGE
    slot, tipo_arma, dado_min, dado_max, bonus_base, classe_base = TIPI_FORGIABILI[tipo]
    qualita = materiale.db.materiale_forgiatura
    rating = _rating_forgiatura(personaggio)

    scala = livello // 10 + qualita // 10 + rating // 25
    materiale.delete()

    oggetto = create.create_object(
        "typeclasses.objects.Object",
        key=NOME_FORGIATO.format(tipo=tipo, autore=personaggio.key),
        location=personaggio,
    )
    fattura = FATTURA["pregiata" if qualita >= 35 else "robusta"]
    imposta_bilingue(oggetto, "desc", DESC_FORGIATO.format(fattura=fattura))
    imposta_inglese(oggetto, nome=NOME_FORGIATO_EN.format(tipo=tipo, autore=personaggio.key), alias=(tipo,))
    oggetto.db.slot = slot
    oggetto.db.livello = livello
    oggetto.db.condizione = CONDIZIONE_INIZIALE
    if tipo_arma:
        oggetto.db.tipo_arma = tipo_arma
        oggetto.db.dado_min = dado_min
        oggetto.db.dado_max = dado_max
        oggetto.db.bonus_danno = bonus_base + scala
    else:
        oggetto.db.classe_armatura = classe_base + scala

    return True, T("Forgi {oggetto}.", "You forge {oggetto}.").format(oggetto=N(oggetto)), oggetto


def ripara(personaggio, oggetto):
    """FIX <oggetto>: ripara un pezzo di equipaggiamento danneggiato,
    con rischio di romperlo (rischio che scende salendo di rating in
    Forgiatura). Ritorna (ok, messaggio)."""
    from world.equipment import e_equipaggiabile, condizione_di

    if not e_equipaggiabile(oggetto):
        return False, T("{oggetto} non e' il genere di oggetto che si ripara.",
                        "{oggetto} is not the kind of item that can be repaired.").format(oggetto=N(oggetto))
    if not c_e_incudine(personaggio.location):
        return False, T("Ti serve un'incudine o una forgia per riparare qualcosa.",
                        "You need an anvil or a forge to repair anything.")
    if condizione_di(oggetto) >= CONDIZIONE_INIZIALE:
        return False, T("{oggetto} e' gia' in perfette condizioni.",
                        "{oggetto} is already in perfect condition.").format(oggetto=N(oggetto))
    if (personaggio.db.move or 0) < COSTO_FIX:
        return False, T("Sei troppo stanco per tentare una riparazione.",
                        "You are too tired to attempt a repair.")

    personaggio.db.move -= COSTO_FIX
    rating = _rating_forgiatura(personaggio)

    rischio_rottura = max(2, 20 - rating // 5)
    if random.randint(1, 100) <= rischio_rottura:
        nome = N(oggetto)
        oggetto.delete()
        return False, T("Il tentativo va storto: {nome} si spezza in mille pezzi!",
                        "The attempt goes wrong: {nome} shatters into a thousand pieces!").format(nome=nome)

    recupero = 30 + rating // 5
    oggetto.db.condizione = min(CONDIZIONE_INIZIALE, condizione_di(oggetto) + recupero)
    return True, T("Ripari parzialmente {oggetto} (condizione ora {condizione}).",
                   "You partially repair {oggetto} (condition now {condizione}).").format(
        oggetto=N(oggetto), condizione=oggetto.db.condizione)


def refit(personaggio, oggetto, nuovo_livello):
    """REFIT <oggetto> <livello>: adatta il livello minimo richiesto da
    un pezzo di equipaggiamento, con rischio di romperlo. Ritorna
    (ok, messaggio)."""
    from world.equipment import e_equipaggiabile

    if not e_equipaggiabile(oggetto):
        return False, T("{oggetto} non e' il genere di oggetto che si adatta.",
                        "{oggetto} is not the kind of item that can be refitted.").format(oggetto=N(oggetto))
    if not c_e_incudine(personaggio.location):
        return False, T("Ti serve un'incudine o una forgia per adattare qualcosa.",
                        "You need an anvil or a forge to refit anything.")
    if (personaggio.db.move or 0) < COSTO_REFIT:
        return False, T("Sei troppo stanco per tentare un adattamento.",
                        "You are too tired to attempt a refit.")
    if nuovo_livello < 1:
        return False, T("Il livello deve essere almeno 1.", "The level must be at least 1.")
    massimo = personaggio.livello_per_equip() + MARGINE_LIVELLO_REFIT
    if nuovo_livello > massimo:
        return False, T("Non sai adattare un oggetto oltre il livello {massimo}.",
                        "You cannot refit an item beyond level {massimo}.").format(massimo=massimo)

    personaggio.db.move -= COSTO_REFIT
    rating = _rating_forgiatura(personaggio)

    rischio_rottura = max(3, 25 - rating // 4)
    if random.randint(1, 100) <= rischio_rottura:
        nome = N(oggetto)
        oggetto.delete()
        return False, T("L'adattamento fallisce: {nome} si rompe!",
                        "The refit fails: {nome} breaks!").format(nome=nome)

    oggetto.db.livello = nuovo_livello
    return True, T("Adatti {oggetto} al livello {livello}.", "You refit {oggetto} to level {livello}.").format(
        oggetto=N(oggetto), livello=nuovo_livello)


def allinea_inglese():
    """Nome, descrizione e alias inglesi degli oggetti gia' forgiati
    (chiave "<tipo> forgiato da <autore>"). Idempotente. La chiama
    COSTRUISCIMONDO (fase "lingua inglese")."""
    import re

    from evennia.objects.models import ObjectDB

    forma = re.compile(r"^(?P<tipo>[a-z]+) forgiato da (?P<autore>.+)$")
    descrizioni = {DESC_FORGIATO.format(fattura=f).per("it"): DESC_FORGIATO.format(fattura=f)
                   for f in FATTURA.values()}
    contati = 0
    for oggetto in ObjectDB.objects.filter(db_key__contains=" forgiato da "):
        trovato = forma.match(oggetto.db_key or "")
        if not trovato or trovato["tipo"] not in TIPI_FORGIABILI:
            continue
        desc = descrizioni.get(oggetto.db.desc)
        imposta_inglese(
            oggetto,
            nome=NOME_FORGIATO_EN.format(tipo=trovato["tipo"], autore=trovato["autore"]),
            desc=desc.per("en") if desc is not None else None,
            alias=(trovato["tipo"],),
        )
        contati += 1
    return contati
