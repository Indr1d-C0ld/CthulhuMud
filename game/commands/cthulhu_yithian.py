"""
Comandi Yithiani (Fase G, nona tornata): MINDTRANSFER, RETURN, YITH
ADAPT, YITH ABDUCT. Vedi world/yithian.py per la logica e le citazioni
della fonte originale (guides_yithianfaq.txt).
"""

import random

from evennia.commands.default.muxcommand import MuxCommand

from world.lingua import N, T
from world.yithian import (
    costo_mindtransfer, possibilita_successo_mindtransfer, puo_adattare,
)


class CmdMindtransfer(MuxCommand):
    """
    sposta la tua mente Yithiana nel corpo di un NPC

    Uso:
      mindtransfer <npc>

    Solo per personaggi Yithiani. Costa mana E movimento, entrambi pari
    a 10 volte il livello dell'NPC. Molto difficile (quasi impossibile)
    su un NPC di livello superiore al tuo; se fallisci contro un NPC
    piu' forte, l'NPC si risveglia ostile e ti attacca. Il tuo corpo
    Yithiano originale resta immobile finche' non usi RETURN.
    """

    help_en = """
    move your Yithian mind into the body of an NPC

    Usage:
      mindtransfer <npc>

    Yithians only. It costs mana AND movement, both equal to 10 times
    the NPC's level. Very hard (almost impossible) on an NPC of a
    higher level than yours; if you fail against a stronger NPC, the
    NPC wakes up hostile and attacks you. Your original Yithian body
    stays motionless until you use RETURN.
    """

    key = "mindtransfer"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if caller.db.race != "yithian":
            caller.msg(T("Solo uno Yithiano puo' usare MINDTRANSFER.", "Only a Yithian can use MINDTRANSFER."))
            return
        if not self.args:
            caller.msg(T("Uso: mindtransfer <npc>", "Usage: mindtransfer <npc>"))
            return
        npc = caller.search(self.args, quiet=True)
        npc = npc[0] if npc else None
        if not npc or not npc.is_typeclass("typeclasses.npcs.NPC", exact=False):
            caller.msg(T("Bersaglio non valido.", "Invalid target."))
            return
        if npc.db.yithian_originale or npc.account:
            caller.msg(T("{npc} e' gia' occupato/a da qualcun altro.",
                         "{npc} is already occupied by someone else.").format(npc=N(npc)))
            return
        # NPC di servizio (NPC.intoccabile): possederli li porterebbe via dal loro
        # posto (e YITHABDUCT fino alla Biblioteca Yithiana)
        from world.pk import e_intoccabile, messaggio_intoccabile
        if e_intoccabile(npc):
            caller.msg(messaggio_intoccabile(npc))
            return
        if npc.mente_custodita:
            # Audit del 15 dicembre 2026 (MAG-7): le guardie protette si
            # potevano possedere (e poi far sparire).
            caller.msg(T("La mente di {npc} e' saldamente custodita: non riesci a entrarvi.",
                         "{npc}'s mind is firmly guarded: you cannot get in.").format(npc=N(npc)))
            return

        costo = costo_mindtransfer(npc)
        if (caller.db.mana or 0) < costo or (caller.db.move or 0) < costo:
            caller.msg(T("Ti servono {costo} mana e {costo} movimento per tentare il trasferimento.",
                         "You need {costo} mana and {costo} movement to attempt the transfer.").format(costo=costo))
            return
        caller.db.mana -= costo
        caller.db.move -= costo

        percentuale = possibilita_successo_mindtransfer(caller, npc)
        if random.uniform(0, 100) > percentuale:
            caller.msg(T("Il tentativo di possedere {npc} fallisce.",
                         "Your attempt to possess {npc} fails.").format(npc=N(npc)))
            if npc.livello_per_equip() > caller.livello_per_equip():
                npc.db.ostile = True
                caller.location.msg_contents(
                    T("{npc} si risveglia furioso/a e attacca {attore}!",
                      "{npc} awakens in a fury and attacks {attore}!"),
                    mapping={"npc": npc, "attore": caller},
                )
                npc.avvia_combattimento(caller)
            return

        sessioni = caller.sessions.get()
        if not sessioni:
            caller.msg(T("Errore interno: nessuna sessione attiva.", "Internal error: no active session."))
            return
        account = caller.account

        npc.db.yithian_originale = caller
        npc.locks.add(f"puppet:id({account.id}) or perm(Developer)")
        # il corpo resta nella stanza mentre la mente e' altrove (MAG-7)
        caller.db.mente_altrove = npc
        # world/quest.py: impresa deed_83 ("Andato oltre le frontiere
        # della natura umana") - basta averlo fatto una volta.
        caller.db.ha_mindtransferito = True
        caller.msg(
            T("La tua mente scivola nel corpo di {npc}. Il tuo corpo Yithiano "
              "resta immobile e privo di sensi finche' non torni.",
              "Your mind slips into the body of {npc}. Your Yithian body "
              "lies motionless and senseless until you return.").format(npc=N(npc))
        )
        account.puppet_object(sessioni[0], npc)


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): RETURN nasce
# per MINDTRANSFER (Fase G, terza tornata) ed e' stato esteso al Cammino
# Astrale (la fonte originale, helps/astral_walk.txt, usa RETURN per
# tornare al corpo fisico) invece di creare un comando nuovo in conflitto.
# Fase K, ventesima tornata: esteso ancora per lo staff che ha usato SWITCH
# (commands/cthulhu_staff.py), come conferma helps/switch.txt.
class CmdReturn(MuxCommand):
    """
    torna al tuo corpo originale

    Uso:
      return

    Riporta la tua mente al tuo corpo Yithiano originale dopo un
    MINDTRANSFER, o al tuo corpo fisico se sei in viaggio astrale
    (incantesimo Cammino Astrale). Lo staff lo usa anche per tornare al
    proprio corpo dopo uno SWITCH.
    """

    help_en = """
    return to your original body

    Usage:
      return

    Takes your mind back to your original Yithian body after a
    MINDTRANSFER, or to your physical body if you are travelling on the
    astral plane (Astral Walk spell). Staff also use it to return to
    their own body after a SWITCH.
    """

    key = "return"
    locks = "cmd:all()"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        from world.effetti import ha_stato, rimuovi_stato
        if ha_stato(caller, "astrale"):
            rimuovi_stato(caller, "astrale")
            caller.msg(T("|mLa tua mente rientra bruscamente nel tuo corpo fisico.|n",
                         "|mYour mind snaps abruptly back into your physical body.|n"))
            return
        proprietario_switch = caller.db.switchato_da
        if proprietario_switch:
            sessioni = caller.sessions.get()
            if not sessioni:
                caller.msg(T("Errore interno: nessuna sessione attiva.", "Internal error: no active session."))
                return
            account = caller.account
            caller.attributes.remove("switchato_da")
            caller.locks.add("puppet:false()")
            account.puppet_object(sessioni[0], proprietario_switch)
            proprietario_switch.msg(T("Torni al tuo corpo, lasciando {corpo}.",
                                      "You return to your body, leaving {corpo}.").format(corpo=N(caller)))
            return
        yithiano = caller.db.yithian_originale
        if not yithiano:
            caller.msg(T("Non stai possedendo nessun corpo, ne' vagando in astrale.",
                         "You are not possessing any body, nor wandering the astral plane."))
            return
        sessioni = caller.sessions.get()
        if not sessioni:
            caller.msg(T("Errore interno: nessuna sessione attiva.", "Internal error: no active session."))
            return
        account = caller.account
        veicolo = caller

        veicolo.db.yithian_originale = None
        account.puppet_object(sessioni[0], yithiano)
        yithiano.db.mente_altrove = None
        veicolo.locks.add("puppet:false()")
        yithiano.msg(T("La tua mente torna al tuo corpo Yithiano.", "Your mind returns to your Yithian body."))


class CmdYithAdapt(MuxCommand):
    """
    adatta al tuo corpo Yithiano una skill dell'NPC che possiedi

    Uso:
      yith adapt
      yith adapt <skill> [volte]

    Disponibile solo mentre possiedi un NPC (MINDTRANSFER). Spende le
    practice del tuo corpo Yithiano, non quelle del veicolo. Il rating
    di base e' la media tra il tuo e quello dell'NPC in quella skill,
    modificato dalla media del vostro rating in Insegnamento; solo le
    skill con un rating finale sopra il 25% compaiono nella lista.
    """

    help_en = """
    adapt a skill of the NPC you possess to your Yithian body

    Usage:
      yith adapt
      yith adapt <skill> [times]

    Only available while you possess an NPC (MINDTRANSFER). It spends
    the practices of your Yithian body, not those of the vessel. The
    base rating is the average of yours and the NPC's in that skill,
    modified by the average of your ratings in Teach; only skills with
    a final rating above 25% appear in the list.
    """

    key = "yith"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        yithiano = caller.db.yithian_originale
        if not yithiano:
            caller.msg(T("Devi possedere un NPC (MINDTRANSFER) per usare questo comando.",
                         "You must be possessing an NPC (MINDTRANSFER) to use this command."))
            return
        parti = self.args.split() if self.args else []
        if not parti or parti[0].lower() != "adapt":
            caller.msg(T("Uso: yith adapt [skill] [volte]", "Usage: yith adapt [skill] [times]"))
            return
        resto = parti[1:]

        skill_npc = caller.db.skills or {}
        skill_yithian = yithiano.db.skills or {}
        teach_npc = skill_npc.get("teach", 0)
        teach_yithian = skill_yithian.get("teach", 0)

        if not resto:
            righe = [T("Skill adattabili da questo NPC:", "Skills you can adapt from this NPC:")]
            from world.skills import nome_skill
            for skill_id, rating_npc in skill_npc.items():
                rating_yithian = skill_yithian.get(skill_id, 0)
                finale = puo_adattare(rating_npc, rating_yithian, teach_npc, teach_yithian)
                if finale is not None:
                    righe.append("  " + nome_skill(skill_id) + f": {finale:.0f}%")
            if len(righe) == 1:
                righe.append(T("  (nessuna, per ora - serve piu' Insegnamento da una parte o dall'altra)",
                               "  (none for now - more Teach is needed on one side or the other)"))
            caller.msg("\n".join(righe))
            return

        skill_id = resto[0].lower()
        volte = int(resto[1]) if len(resto) > 1 and resto[1].isdigit() else 1

        if skill_id not in skill_npc:
            caller.msg(T("{npc} non conosce questa skill.", "{npc} doesn't know this skill.").format(npc=N(caller)))
            return
        finale = puo_adattare(skill_npc[skill_id], skill_yithian.get(skill_id, 0), teach_npc, teach_yithian)
        if finale is None:
            caller.msg(T("Questa skill non e' ancora adattabile (serve piu' Insegnamento).",
                         "This skill can't be adapted yet (more Teach is needed)."))
            return

        from world.skills import nome_skill
        speso = 0
        for _ in range(volte):
            if (yithiano.db.practices or 0) < 1:
                break
            attuale = skill_yithian.get(skill_id, 0)
            if attuale >= finale:
                break
            yithiano.db.practices -= 1
            guadagno = min(int(finale) - attuale, random.randint(3, 8))
            skill_yithian[skill_id] = attuale + max(1, guadagno)
            speso += 1
        yithiano.db.skills = skill_yithian

        if speso == 0:
            caller.msg(T("Non hai potuto adattare nulla (practice esaurite o gia' al limite).",
                         "You couldn't adapt anything (out of practices, or already at the limit)."))
        else:
            caller.msg(
                T("Il tuo corpo Yithiano adatta {skill}: ora al "
                  "{rating}% (speso {speso} practice).",
                  "Your Yithian body adapts {skill}: now at "
                  "{rating}% ({speso} practices spent).").format(
                    skill=nome_skill(skill_id), rating=skill_yithian[skill_id], speso=speso)
            )


class CmdYithAbduct(MuxCommand):
    """
    trasporta l'NPC che possiedi alla Biblioteca Yithiana

    Uso:
      yithabduct
    """

    help_en = """
    carry the NPC you possess off to the Yithian Library

    Usage:
      yithabduct
    """

    key = "yithabduct"
    locks = "cmd:all()"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        if not caller.db.yithian_originale:
            caller.msg(T("Devi possedere un NPC (MINDTRANSFER) per usare questo comando.",
                         "You must be possessing an NPC (MINDTRANSFER) to use this command."))
            return
        from world.rooms_newbie import stanza_per_ruolo

        destinazione = stanza_per_ruolo("yithian_library", "respawn")
        if not destinazione:
            caller.msg(T("La Biblioteca Yithiana non e' ancora stata costruita.",
                         "The Yithian Library has not been built yet."))
            return
        caller.location.msg_contents(T("{attore} svanisce in un lampo di luce.", "{attore} vanishes in a flash of light."),
                                     mapping={"attore": caller}, exclude=caller)
        caller.msg(T("Vieni trasportato/a nella Biblioteca Yithiana.", "You are carried off to the Yithian Library."))
        caller.move_to(destinazione, quiet=True)   # mostra gia' la stanza d'arrivo
