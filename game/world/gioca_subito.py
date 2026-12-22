"""
«Gioca subito»: un personaggio pronto con un comando solo (22 dicembre 2026).

Chi arriva per provare il gioco doveva attraversare sei schermate di menu
prima di vedere una stanza. IC (GIOCA) senza un personaggio, o la voce del
menu di CHARCREATE, crea un investigatore umano alla Miskatonic University
di Arkham, dove comincia l'indagine guidata (world/caso_harlow.py):
professione a caso fra le cinque di quel campus, attributi curati a mano
(world/personaggi_preimpostati.py) e un nome plausibile, o quello scelto.
La creazione completa resta quella di CHARCREATE.
"""

import random

from world.lingua import T

HUB = "arkham_miskatonic"
TENTATIVI_NOME = 30


def professioni():
    """Le professioni umane che partono dalla Miskatonic."""
    from world.professions_newbie import NEWBIE_PROFESSIONS

    return [pid for pid, p in NEWBIE_PROFESSIONS.items() if p["start_tag"] == HUB]


def _nome_libero(prof_id, genere):
    from world.chargen_menu import _errore_validita_nome
    from world.nomi_generazione import genera_nome

    for _ in range(TENTATIVI_NOME):
        nome = genera_nome(prof_id, genere=genere)
        if not _errore_validita_nome(None, nome):
            return nome
    return None


def prepara(personaggio, account, nome=None):
    """Completa un personaggio appena creato, o lasciato a meta'. Ritorna
    (ok, errore)."""
    from world.chargen_menu import _errore_validita_nome, concludi_creazione
    from world.personaggi_preimpostati import applica_preset

    if nome:
        errore = _errore_validita_nome(None, nome)
        if errore:
            return False, errore
    prof_id, genere = random.choice(professioni()), random.choice(("m", "f"))
    nome = nome or _nome_libero(prof_id, genere)
    if not nome:
        return False, T("Non trovo un nome libero: scrivi GIOCA <nome>",
                        "I cannot find a free name: type PLAY <name>")
    personaggio.db.genere = genere
    applica_preset(personaggio, prof_id, genere=genere)
    personaggio.key = nome
    concludi_creazione(personaggio, account)
    return True, None


def crea(account, session, nome=None):
    """Crea (o completa) il personaggio. Ritorna (personaggio, errore)."""
    from world.chargen_menu import _errore_validita_nome

    if nome:
        # prima di creare qualunque cosa
        nome = account.normalize_username(nome.strip())
        nome = nome[:1].upper() + nome[1:]
        errore = _errore_validita_nome(None, nome)
        if errore:
            return None, errore
    a_meta = [p for p in account.characters.all() if p and p.attributes.get("chargen_step", default=None)]
    if a_meta:
        personaggio = a_meta[0]
    else:
        personaggio, errori = account.create_character(
            key="".join(random.choices("abcdefghijklmnopqrstuvwxyz", k=16)), location=None,
            ip=getattr(session, "address", None))
        if not personaggio:
            return None, "\n".join(str(e) for e in errori or [])
        personaggio.db.chargen_step = "menunode_welcome"
    ok, errore = prepara(personaggio, account, nome)
    return (personaggio, None) if ok else (None, errore)
