"""
Comandi DEED e QUEST (Fase K, prima tornata): confermati dalla fonte
(helps/deed.txt = helps/quest.txt = helps/quests.txt - stessa pagina
"DEED / QUEST"). Sintassi della fonte: DEED, DEED <character>,
DEED BRAG <deed number>, QUEST.

QUEST START/COMPLETE <id> sono un'estensione nostra (la fonte descrive
solo QUEST come comando di sola lettura, poiche' l'avanzamento vero
avviene tramite MPQUEST lato mob/script - non replicato qui, vedi la
discussione con l'utente su mob programs in Fase H) - il modo piu'
diretto, dato che non abbiamo un motore di dialogo NPC generico, per
far avanzare le quest costruite in world/quest.py.
"""

from evennia import Command

from world.lingua import T, unisci

from world import caso_harlow, indagini
from world.imprese import elenco_imprese, rendi_pubblica
from world.quest import (
    inizia_risveglio, completa_risveglio, QUEST_RISVEGLIO_ID,
    completa_quest_semplice, QUESTS_SEMPLICI, elenco_quest, id_quest, nome_id_quest,
)


def _numero_deed(deed_id):
    return deed_id.split("_", 1)[1] if "_" in deed_id else deed_id


class CmdDeed(Command):
    """
    mostra le imprese compiute da te o da un altro personaggio

    Uso:
      deed
      deed <personaggio>
      deed brag <numero>
    """

    help_en = """
    show the deeds accomplished by you or by another character

    Usage:
      deed
      deed <character>
      deed brag <number>
    """

    key = "deed"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        args = self.args.strip()

        if args.lower().startswith("brag"):
            resto = args[4:].strip()
            if not resto.isdigit():
                caller.msg(T("Uso: deed brag <numero>", "Usage: deed brag <number>"))
                return
            ok, messaggio = rendi_pubblica(caller, f"deed_{resto}")
            caller.msg(messaggio)
            return

        if not args:
            voci = elenco_imprese(caller)
            if not voci:
                caller.msg(T("Non hai ancora compiuto imprese degne di nota.", "You have not yet accomplished any noteworthy deeds."))
                return
            righe = [f"  #{_numero_deed(did):<6} {titolo}" for did, titolo, _, _ in voci]
            caller.msg(T("Le tue imprese:", "Your deeds:") + "\n" + unisci("\n", righe))
            return

        bersaglio = caller.search(args)
        if not bersaglio:
            return
        voci = elenco_imprese(bersaglio, per_altri=True)
        if not voci:
            caller.msg(T("{nome} non ha imprese pubbliche note.", "{nome} has no known public deeds.").format(
                nome=bersaglio.get_display_name(caller)))
            return
        righe = [f"  #{_numero_deed(did):<6} {titolo}" for did, titolo, _, _ in voci]
        caller.msg(T("Le imprese di {nome}:", "The deeds of {nome}:").format(nome=bersaglio.get_display_name(caller))
                   + "\n" + unisci("\n", righe))


class CmdQuest(Command):
    """
    mostra le quest in corso, o ne avvia/completa una

    Uso:
      quest
      quest list
      quest start <id>
      quest complete <id>

    QUEST LIST elenca tutte le quest, con l'id da usare, l'impresa che
    assegnano e che cosa ti manca per completarle. Gli id si possono
    scrivere in italiano o in inglese.
    """

    help_en = """
    show your quests in progress, or start/complete one

    Usage:
      quest
      quest list
      quest start <id>
      quest complete <id>

    QUEST LIST shows every quest, with the id to use, the deed it grants
    and what you still lack to complete it. Ids can be written in English
    or in Italian.
    """

    key = "quest"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        args = self.args.strip()

        if not args:
            progresso = caller.db.quest_progress or {}
            attuale = caso_harlow.tappa(caller)
            caso_aperto = caso_harlow.NON_INIZIATO < attuale < caso_harlow.CONCLUSO
            if caso_aperto:
                caller.msg(caso_harlow.taccuino(caller))
            in_corso = indagini.casi_in_corso(caller)
            for caso in in_corso:
                caller.msg(caso.taccuino(caller))
            if not progresso:
                if caso_aperto or in_corso:
                    return
                if attuale == caso_harlow.NON_INIZIATO:
                    caller.msg(caso_harlow.taccuino(caller))
                caller.msg(T("Non hai quest in corso. QUEST LIST elenca tutte le quest.",
                             "You have no quests in progress. QUEST LIST shows every quest."))
                return
            righe = ["  " + T("{quest}: tappa {tappa}", "{quest}: stage {tappa}").format(
                quest=nome_id_quest(quest_id), tappa=tappa) for quest_id, tappa in progresso.items()]
            caller.msg(T("Le tue quest in corso:", "Your quests in progress:") + "\n" + unisci("\n", righe))
            return

        sotto, _, resto = args.partition(" ")
        sotto = sotto.lower()
        # Audit del 15 dicembre 2026 (ECO-11): id anche in inglese
        resto = id_quest(resto) or resto.strip().lower()

        if sotto == "list":
            righe = [T("Quest (id, impresa, stato):", "Quests (id, deed, status):")]
            for quest_id, titolo, stato in elenco_quest(caller):
                righe.append(unisci("", ["  |w", nome_id_quest(quest_id), "|n - ", titolo]))
                righe.append(unisci("", ["      ", stato]))
            caller.msg(unisci("\n", righe))
            return

        if sotto in ("start", "complete") and resto == caso_harlow.QUEST_ID:
            # si gioca parlando e guardando: il taccuino dice il prossimo passo
            caller.msg(caso_harlow.taccuino(caller))
            return
        caso = indagini.caso_con_id(resto)
        if sotto in ("start", "complete") and caso is not None:
            aperto = caso.stato(caller).fase != indagini.NON_INIZIATO
            caller.msg(caso.taccuino(caller) if aperto else caso.inizio)
            return
        if sotto == "start" and resto == QUEST_RISVEGLIO_ID:
            _, messaggio = inizia_risveglio(caller)
            caller.msg(messaggio)
            return
        if sotto == "complete":
            if resto == QUEST_RISVEGLIO_ID:
                _, messaggio = completa_risveglio(caller)
                caller.msg(messaggio)
                return
            if resto in QUESTS_SEMPLICI:
                _, messaggio = completa_quest_semplice(caller, resto)
                caller.msg(messaggio)
                return

        caller.msg(T("Uso: quest | quest list | quest start <id> | quest complete <id>",
                     "Usage: quest | quest list | quest start <id> | quest complete <id>"))
