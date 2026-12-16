"""
GUNSMITH/RELOAD (Fase K, settima tornata): confermati dalla fonte
(helps/forging.txt: "The GUNSMITH command is used to create guns and
ammunition... GUNSMITH <gun> <caliber> [level] / GUNSMITH AMMO
<caliber>"; helps/reload.txt: "RELOAD... perform the REMOVE and WIELD
actions necessary to load and/or clean a gun weapon... If a character
has a clip of the wrong size, this command will only partially load
the weapon") - dichiarati esplicitamente rimandati in
world/forgiatura.py fin dalla Fase G, terza tornata ("il nostro
sistema non modella ancora calibro/munizioni").

Riusa lo stesso schema di world/forgiatura.py (incudine richiesta,
costo in movimento, rischio/qualita' legati al rating) invece di un
sistema separato. NON specificato dalla fonte (scelte di design
esplicite): calibri concreti, capacita' dei caricatori, quantita' di
colpi per tentativo di GUNSMITH AMMO, ed EFFETTIVAMENTE far si' che le
armi da fuoco restino senza colpi in combattimento (la fonte descrive
solo la creazione/ricarica, non se e come le munizioni si esauriscono
in combattimento - qui si e' scelto di renderlo un vincolo vero,
altrimenti GUNSMITH/RELOAD sarebbero pura scenografia senza alcun
impatto di gioco).
"""

import random

from world.equipment import CONDIZIONE_INIZIALE
from world.lingua import N, T, imposta_bilingue, imposta_inglese

COSTO_GUNSMITH = 200
COSTO_GUNSMITH_AMMO = 120
COSTO_RELOAD = 20

CALIBRI_VALIDI = (".22", ".38", ".45", "9mm", "12 gauge")  # non tradurre (codici dei calibri)

# tipo -> (tipo_arma/skill, dado_min, dado_max, bonus_danno_base, capacita_caricatore)
TIPI_ARMI_DA_FUOCO = {
    "handgun": ("handgun", 2, 6, 0, 6),
    "gun": ("gun", 2, 8, 1, 5),
    "machinegun": ("machinegun", 2, 6, 0, 30),
    "submachinegun": ("submachinegun", 1, 5, 0, 20),
}


# Nomi e descrizioni degli oggetti costruiti con GUNSMITH: la chiave
# italiana resta quella di sempre, l'inglese va in db.nome_en (vedi
# gunsmith_arma(), gunsmith_munizioni() e allinea_inglese()).
NOME_ARMA = "{tipo} calibro {calibro} di {autore}"  # non tradurre
NOME_ARMA_EN = "{autore}'s {calibro} caliber {tipo}"  # non tradurre
DESC_ARMA = T("Un'arma da fuoco forgiata a mano, camerata per munizioni calibro {calibro}.",
              "A hand-forged firearm, chambered for {calibro} caliber ammunition.")
NOME_CARICATORE = "un caricatore calibro {calibro}"  # non tradurre
NOME_CARICATORE_EN = "a {calibro} caliber clip"  # non tradurre
DESC_CARICATORE = T("Un caricatore di munizioni artigianali, calibro {calibro}.",
                    "A clip of handmade ammunition, {calibro} caliber.")
ALIAS_CARICATORE = ("clip", "magazine", "ammo")
CALIBRO_SCONOSCIUTO = T("Calibro sconosciuto. Scegli tra: {calibri}.",
                        "Unknown caliber. Choose from: {calibri}.")
TROPPO_STANCO = T("Sei troppo stanco per lavorare al banco (serve piu' movimento).",
                  "You are too tired to work at the bench (you need more movement).")


def e_arma_da_fuoco(oggetto):
    return bool(getattr(oggetto, "db", None) and oggetto.db.tipo_arma in TIPI_ARMI_DA_FUOCO)


def _rating(personaggio, skill_id):
    return personaggio.skill_rating(skill_id)


def gunsmith_arma(personaggio, tipo, calibro, materiale, livello=None):
    """GUNSMITH <tipo> <calibro> [livello]. Ritorna (ok, messaggio, oggetto_o_None)."""
    from evennia.utils import create
    from world.forgiatura import c_e_incudine

    tipo = tipo.lower()
    if tipo not in TIPI_ARMI_DA_FUOCO:
        return False, T("Tipo sconosciuto. Scegli tra: {tipi}.", "Unknown type. Choose from: {tipi}.").format(
            tipi=", ".join(TIPI_ARMI_DA_FUOCO)), None
    calibro = calibro.lower()
    if calibro not in CALIBRI_VALIDI:
        return False, CALIBRO_SCONOSCIUTO.format(calibri=", ".join(CALIBRI_VALIDI)), None
    if not c_e_incudine(personaggio.location):
        return False, T("Ti serve un'incudine o una forgia per costruire un'arma da fuoco.",
                        "You need an anvil or a forge to build a firearm."), None
    if _rating(personaggio, "forging") <= 0:
        return False, T("Non conosci la skill Forgiatura.", "You don't know the Forging skill."), None
    if (personaggio.db.move or 0) < COSTO_GUNSMITH:
        return False, TROPPO_STANCO, None
    if not materiale or not materiale.db.materiale_forgiatura:
        return False, T("Devi tenere in mano un materiale grezzo da lavorare.",
                        "You must be holding a raw material to work."), None

    livello_proprio = personaggio.livello_per_equip()
    if livello is None:
        livello = livello_proprio
    if livello > livello_proprio:
        return False, T("Non puoi costruire qualcosa di livello superiore al tuo ({livello}).",
                        "You can't build anything above your own level ({livello}).").format(
            livello=livello_proprio), None

    personaggio.db.move -= COSTO_GUNSMITH
    tipo_arma, dado_min, dado_max, bonus_base, capacita = TIPI_ARMI_DA_FUOCO[tipo]
    qualita = materiale.db.materiale_forgiatura
    rating = _rating(personaggio, "forging")
    scala = livello // 10 + qualita // 10 + rating // 25
    materiale.delete()

    arma = create.create_object(
        "typeclasses.objects.Object",
        key=NOME_ARMA.format(tipo=tipo, calibro=calibro, autore=personaggio.key),
        location=personaggio,
    )
    imposta_bilingue(arma, "desc", DESC_ARMA.format(calibro=calibro))
    imposta_inglese(arma, nome=NOME_ARMA_EN.format(tipo=tipo, calibro=calibro, autore=personaggio.key),
                    alias=(tipo,))
    arma.db.slot = "arma"
    arma.db.livello = livello
    arma.db.condizione = CONDIZIONE_INIZIALE
    arma.db.tipo_arma = tipo_arma
    arma.db.dado_min = dado_min
    arma.db.dado_max = dado_max
    arma.db.bonus_danno = bonus_base + scala
    arma.db.calibro = calibro
    arma.db.capacita_caricatore = capacita
    arma.db.munizioni_caricate = 0
    return True, T("Assembli {arma}. E' scarica: usa GUNSMITH AMMO e RELOAD prima di impugnarla.",
                   "You assemble {arma}. It is unloaded: use GUNSMITH AMMO and RELOAD before wielding it.").format(
        arma=N(arma)), arma


def gunsmith_munizioni(personaggio, calibro, materiale):
    """GUNSMITH AMMO <calibro>. Ritorna (ok, messaggio, oggetto_o_None)."""
    from evennia.utils import create
    from world.forgiatura import c_e_incudine

    calibro = calibro.lower()
    if calibro not in CALIBRI_VALIDI:
        return False, CALIBRO_SCONOSCIUTO.format(calibri=", ".join(CALIBRI_VALIDI)), None
    if not c_e_incudine(personaggio.location):
        return False, T("Ti serve un'incudine o una forgia per fabbricare munizioni.",
                        "You need an anvil or a forge to make ammunition."), None
    if _rating(personaggio, "explosives") <= 0 or _rating(personaggio, "chemistry") <= 0:
        return False, T("Ti servono sia Esplosivi sia Chimica per fabbricare munizioni.",
                        "You need both Explosives and Chemistry to make ammunition."), None
    if (personaggio.db.move or 0) < COSTO_GUNSMITH_AMMO:
        return False, TROPPO_STANCO, None
    if not materiale or not materiale.db.materiale_forgiatura:
        return False, T("Devi tenere in mano della polvere da sparo (o materiale grezzo equivalente).",
                        "You must be holding some gunpowder (or an equivalent raw material)."), None

    personaggio.db.move -= COSTO_GUNSMITH_AMMO
    qualita = materiale.db.materiale_forgiatura
    rating_medio = (_rating(personaggio, "explosives") + _rating(personaggio, "chemistry")) // 2
    colpi = 4 + qualita // 10 + rating_medio // 20
    materiale.delete()

    clip = create.create_object(
        "typeclasses.objects.Object", key=NOME_CARICATORE.format(calibro=calibro), location=personaggio,
    )
    imposta_bilingue(clip, "desc", DESC_CARICATORE.format(calibro=calibro))
    imposta_inglese(clip, nome=NOME_CARICATORE_EN.format(calibro=calibro), alias=ALIAS_CARICATORE)
    clip.db.tipo_oggetto = "munizioni"
    clip.db.calibro = calibro
    clip.db.colpi = colpi
    return True, T("Fabbrichi {clip} ({colpi} colpi).", "You make {clip} ({colpi} rounds).").format(
        clip=N(clip), colpi=colpi), clip


def ricarica(personaggio):
    """RELOAD: trova un'arma da fuoco impugnata e un caricatore dello
    stesso calibro nell'inventario, trasferisce i colpi (parzialmente
    se il caricatore ne contiene piu' della capacita' residua)."""
    arma = (personaggio.db.equip or {}).get("arma")
    if not arma or not e_arma_da_fuoco(arma):
        return False, T("Non stai impugnando un'arma da fuoco.", "You are not wielding a firearm.")

    spazio = (arma.db.capacita_caricatore or 0) - (arma.db.munizioni_caricate or 0)
    if spazio <= 0:
        return False, T("{arma} e' gia' carica.", "{arma} is already loaded.").format(arma=N(arma))

    caricatore = next(
        (o for o in personaggio.contents
         if o.db.tipo_oggetto == "munizioni" and o.db.calibro == arma.db.calibro and (o.db.colpi or 0) > 0),
        None,
    )
    if not caricatore:
        return False, T("Non hai un caricatore calibro {calibro} da usare.",
                        "You have no {calibro} caliber clip to use.").format(calibro=arma.db.calibro)

    trasferiti = min(spazio, caricatore.db.colpi)
    arma.db.munizioni_caricate = (arma.db.munizioni_caricate or 0) + trasferiti
    caricatore.db.colpi -= trasferiti
    if caricatore.db.colpi <= 0:
        caricatore.delete()

    # confermato dalla fonte: un caricatore piu' piccolo della capacita'
    # residua dell'arma la ricarica solo parzialmente.
    nota = "" if arma.db.munizioni_caricate >= arma.db.capacita_caricatore else \
        T(" Il caricatore era troppo piccolo per riempirla del tutto.",
          " The clip was too small to fill it completely.")
    return True, T("Ricarichi {arma}: ora {caricate}/{capacita} colpi.{nota}",
                   "You reload {arma}: now {caricate}/{capacita} rounds.{nota}").format(
        arma=N(arma), caricate=arma.db.munizioni_caricate, capacita=arma.db.capacita_caricatore, nota=nota)


def allinea_inglese():
    """Nome, descrizione e alias inglesi delle armi da fuoco e dei
    caricatori gia' costruiti con GUNSMITH. Idempotente. La chiama
    COSTRUISCIMONDO (fase "lingua inglese")."""
    import re

    from evennia.objects.models import ObjectDB

    calibri = "|".join(re.escape(c) for c in CALIBRI_VALIDI)
    forma_arma = re.compile(rf"^(?P<tipo>[a-z]+) calibro (?P<calibro>{calibri}) di (?P<autore>.+)$")
    forma_clip = re.compile(rf"^un caricatore calibro (?P<calibro>{calibri})$")
    contati = 0
    for oggetto in ObjectDB.objects.filter(db_key__contains=" calibro "):
        chiave = oggetto.db_key or ""
        arma = forma_arma.match(chiave)
        clip = forma_clip.match(chiave)
        if arma and arma["tipo"] in TIPI_ARMI_DA_FUOCO:
            desc = DESC_ARMA.format(calibro=arma["calibro"])
            imposta_inglese(
                oggetto, nome=NOME_ARMA_EN.format(**arma.groupdict()),
                desc=desc.per("en") if oggetto.db.desc == desc.per("it") else None,
                alias=(arma["tipo"],),
            )
        elif clip:
            desc = DESC_CARICATORE.format(calibro=clip["calibro"])
            imposta_inglese(
                oggetto, nome=NOME_CARICATORE_EN.format(calibro=clip["calibro"]),
                desc=desc.per("en") if oggetto.db.desc == desc.per("it") else None,
                alias=ALIAS_CARICATORE,
            )
        else:
            continue
        contati += 1
    return contati
