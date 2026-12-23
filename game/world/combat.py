"""
Combattimento minimo (M3): risoluzione dei round, fuga, morte, cadaveri.
Armi/armatura (Fase F, decima tornata): vedi world/equipment.py.

Vedi typeclasses/living.py per le formule di colpire/danno (anch'esse
scelte di design non documentate dal sito originale).

Fase K, ventiduesima tornata: Second/Third/Fourth Attack (helps/
second_attack.txt - "automatic skills... if you have the skill at a
sufficiently high rating, you will automatically perform additional
attacks. A high rating in Dexterity also assists") sono ora vere:
risolvi_round() puo' concedere fino a 3 colpi extra nello stesso round,
riusando _esegui_attacco() per ciascuno invece di duplicare la logica
del colpo singolo. Semplificazione dichiarata: il controllo/consumo
munizioni di un'arma da fuoco resta legato solo al PRIMO colpo del
round, non ripetuto per ogni attacco extra (la fonte non specifica
come i due sistemi interagiscano).
"""

import random

from evennia.utils import create
from world.colori import pericolo, orrore
from world.lingua import N, T, imposta_bilingue, imposta_inglese, nome_per, verso

# "A high rating in the Dexterity attribute also assists in launching
# additional attacks" (helps/second_attack.txt) - nessun coefficiente
# esatto dato dalla fonte, scelta di design esplicita.
BONUS_DEX_ATTACCHI_EXTRA_DIVISORE = 10


def risolvi_round(attaccante):
    """Un round di combattimento di `attaccante` contro il suo bersaglio.
    Bassa sanity puo' scatenare un'azione erratica al posto del normale
    attacco (confermato dalla fonte, vedi world/sanita.py)."""
    from world.equipment import arma_equipaggiata
    from world.sanita import azione_erratica_possibile, applica_azione_erratica

    difensore = attaccante.db.combat_target
    # Analisi del 13 dicembre 2026: prima si controllava solo che fosse
    # vivo il difensore, e un attaccante rimasto a 0 HP (morte non
    # processata) continuava a colpire round dopo round.
    if not getattr(attaccante, "vivo", True):
        attaccante.ferma_combattimento()
        return
    # Audit del 15 dicembre 2026 (CMB-8): con entrambi fuori dal gioco
    # (location None) il confronto qui sotto era vero, e lo script del
    # round andava in errore ogni 3 secondi su msg_contents di None.
    if attaccante.location is None:
        attaccante.ferma_combattimento()
        return
    if not difensore or not getattr(difensore, "vivo", True) or \
            difensore.location != attaccante.location:
        attaccante.ferma_combattimento()
        return

    stati = attaccante.db.stati or {}
    if stati.get("addormentato") or stati.get("paralizzato"):
        # Fase K, sesta tornata: Sonno/incantesimi immobilizzanti - il
        # personaggio perde semplicemente il turno, non puo' nemmeno fuggire.
        attaccante.location.msg_contents(
            pericolo(T("{chi} non riesce a fare nulla!", "{chi} is unable to do anything!")),
            mapping={"chi": attaccante}, exclude=[attaccante]
        )
        attaccante.msg(pericolo(T("Non riesci a muoverti!", "You cannot move!")))
        return
    if stati.get("impaurito"):
        # Fase K, sesta tornata: incantesimo Paura - stesso trattamento
        # della fuga forzata da azione erratica (world/sanita.py).
        tenta_fuga(attaccante)
        return

    if stati.get("allucinato") and random.randint(1, 100) <= 40:
        # Fase K, settima tornata: incantesimo Allucina - confermato
        # pericoloso "per il lanciatore e per chiunque incontri le
        # allucinazioni": il colpo devia su un bersaglio a caso presente
        # nella stanza, alleati inclusi.
        altri = [
            o for o in attaccante.location.contents
            if o is not attaccante and getattr(o, "vivo", None)
        ]
        if altri:
            bersaglio_reale = random.choice(altri)
            attaccante.location.msg_contents(
                pericolo(T("{chi}, in preda alle allucinazioni, attacca {bersaglio} a caso!",
                           "{chi}, in the grip of hallucinations, lashes out at {bersaglio}!")),
                mapping={"chi": attaccante, "bersaglio": bersaglio_reale},
            )
            difensore = bersaglio_reale

    if attaccante.db.sanity is not None:
        azione = azione_erratica_possibile(attaccante)
        if azione:
            applica_azione_erratica(attaccante, azione)
            if azione in ("attacca_a_caso", "fugge", "vaga"):
                return

    arma_da_fuoco = arma_equipaggiata(attaccante)
    if arma_da_fuoco:
        from world.munizioni import e_arma_da_fuoco
        if e_arma_da_fuoco(arma_da_fuoco):
            if (arma_da_fuoco.db.munizioni_caricate or 0) <= 0:
                # Fase K, settima tornata: GUNSMITH/RELOAD hanno senso solo se
                # restare senza colpi ha davvero un effetto in combattimento.
                attaccante.location.msg_contents(
                    pericolo(T("{chi} preme il grilletto: solo uno scatto a vuoto!",
                               "{chi} pulls the trigger: only an empty click!")),
                    mapping={"chi": attaccante},
                )
                return
            arma_da_fuoco.db.munizioni_caricate -= 1

    morto = _esegui_attacco(attaccante, difensore)
    if morto:
        return

    # Fase K, ventiduesima tornata: Second/Third/Fourth Attack - fino a
    # 3 colpi extra nello stesso round, ciascuno condizionato al
    # successo del precedente (coerente con l'idea di "attacchi in
    # catena": se non scatta il secondo, il terzo/quarto non hanno
    # senso di essere tirati).
    destrezza = attaccante.valore_attributo("dex") if hasattr(attaccante, "valore_attributo") else 0
    bonus_dex = destrezza // BONUS_DEX_ATTACCHI_EXTRA_DIVISORE
    for skill_attacco_extra in ("second_attack", "third_attack", "fourth_attack"):
        if not getattr(difensore, "vivo", False) or difensore.location != attaccante.location:
            break
        chance = attaccante.skill_rating(skill_attacco_extra) + bonus_dex
        if chance <= 0 or random.randint(1, 100) > chance:
            break
        morto = _esegui_attacco(attaccante, difensore)
        if morto:
            return


def _esegui_attacco(attaccante, difensore):
    """Un singolo colpo (base o extra da Second/Third/Fourth Attack) di
    attaccante contro difensore. Ritorna True se il round deve finire:
    il difensore e' morto per questo colpo, oppure e' morto l'attaccante
    per il danno respinto da uno scudo."""
    from world.equipment import arma_equipaggiata, classe_armatura_totale, degrada

    if random.uniform(0, 100) <= attaccante.calcola_hit_chance(difensore):
        danno_grezzo = attaccante.calcola_danno()
        if getattr(attaccante.db, "sensibile_luna", False):
            from world.sottorazze import luna_piena
            from world.mostri import BONUS_DANNO_LUNA_PIENA
            if luna_piena():
                danno_grezzo += BONUS_DANNO_LUNA_PIENA
        ca_difensore = classe_armatura_totale(difensore) + (difensore.db.bonus_ca_temp or 0)
        riduzione = ca_difensore // 4
        danno = max(1, danno_grezzo - riduzione)
        attaccante.location.msg_contents(
            pericolo(T("{att} colpisce {dif} per {danno} danni!", "{att} hits {dif} for {danno} damage!")),
            mapping={"att": attaccante, "dif": difensore, "danno": danno},
        )

        arma = arma_equipaggiata(attaccante)
        if arma:
            degrada(arma)
        for oggetto in (difensore.db.equip or {}).values():
            if oggetto:
                degrada(oggetto)

        riflesso = difensore.db.riflesso_danno_temp or 0
        if riflesso:
            # Fase K, decima tornata: Scudo di Fuoco/Gelo/Fulmine
            # (elemental_shield) - "inflicts a small amount of damage to a
            # foe every time the foe strikes the caster".
            attaccante.location.msg_contents(
                T("Lo scudo di {dif} respinge parte del colpo su {att}!",
                  "{dif}'s shield turns part of the blow back on {att}!"),
                mapping={"att": attaccante, "dif": difensore},
            )
            # Analisi del 13 dicembre 2026: il valore di ritorno era
            # ignorato, e chi moriva sullo scudo restava a 0 HP senza
            # morire davvero (niente cadavere, niente respawn, nessuna
            # rigenerazione) continuando per giunta a combattere.
            if attaccante.subisci_danno(riflesso, fisico=False):
                gestisci_morte(attaccante, difensore)
                return True

        morto = difensore.subisci_danno(danno)
        if morto:
            gestisci_morte(difensore, attaccante)
            return True
        if not difensore.db.combat_target:
            # contrattacco automatico, anche se non e' stato il difensore a
            # digitare "kill" per primo
            difensore.avvia_combattimento(attaccante)
        _controlla_wimpy(difensore)
        return False
    else:
        attaccante.location.msg_contents(
            pericolo(T("{att} manca {dif}.", "{att} misses {dif}.")),
            mapping={"att": attaccante, "dif": difensore},
        )
        return False


def _controlla_wimpy(personaggio):
    if personaggio.db.wimpy_soglia_ignorata_temp:
        # azione erratica da bassa sanity: "refuse to flee from a fight
        # they are losing" - vedi world/sanita.py
        personaggio.db.wimpy_soglia_ignorata_temp = False
        return
    soglia = personaggio.db.wimpy_soglia or 0
    if soglia <= 0:
        return
    hp_max = personaggio.db.hp_max or 1
    hp_pct = 100 * (personaggio.db.hp or 0) / hp_max
    if hp_pct <= soglia:
        tenta_fuga(personaggio, personaggio.db.wimpy_direzione)


XP_PERSA_PER_FUGA = 5  # "a small loss of experience" (helps/flee.txt) - nessuna cifra esatta data


def tenta_fuga(personaggio, direzione=None):
    """FLEE: 25% di possibilita' di fallire; scappa per un'uscita scelta
    (o casuale se non specificata/non trovata/bloccata da una porta
    chiusa - helps/wimpy.txt: "if your character cannot flee in the
    specified direction for some reason (no exit, closed door, etc.),
    another direction will be chosen at random"). Una fuga riuscita
    costa un po' di esperienza e puo' danneggiare l'equipaggiamento
    (helps/flee.txt: "a small loss of experience and/or some minor
    damage to your equipment"). Ritorna True se riuscita."""
    stanza = personaggio.location
    if (personaggio.db.stati or {}).get("a_terra"):
        # Fase K, ventiduesima tornata: BASH/TRIP (helps/wimpy.txt: "if
        # the character has been knocked down... they will not be able
        # to FLEE until they stand back up").
        personaggio.msg(T("Sei a terra: non puoi fuggire finche' non ti rialzi!",
                          "You are on the ground: you cannot flee until you stand up!"))
        return False

    uscite = [e for e in (stanza.exits if stanza else []) if not (getattr(e, "db", None) and e.db.chiusa)]
    # Audit del 15 dicembre 2026 (CMB-23): un mostro in fuga (WIMPY)
    # usciva dalla propria zona e non sapeva piu' rientrare. Fugge solo
    # verso stanze della sua zona.
    from world.mostri_movimento import destinazione_nella_zona, zona_vincolante
    if zona_vincolante(personaggio):
        uscite = [e for e in uscite if destinazione_nella_zona(personaggio, e.destination)]
    if not uscite:
        personaggio.msg(T("Non c'e' via di fuga da qui!", "There is no way to flee from here!"))
        return False

    uscita = None
    if direzione:
        direzione = direzione.lower()
        for e in uscite:
            nomi = [e.key.lower()] + [a.lower() for a in e.aliases.all()]
            if direzione in nomi:
                uscita = e
                break
    if not uscita:
        uscita = random.choice(uscite)

    if random.randint(1, 100) <= 25:
        personaggio.msg(T("Provi a fuggire ma non ci riesci!", "You try to flee, but fail!"))
        return False

    personaggio.ferma_combattimento()
    stanza.msg_contents(
        pericolo(T("{chi} fugge verso {uscita}!", "{chi} flees {uscita}!")),
        # Audit del 15 dicembre 2026 (LIN-11d): «flees entrance hall!» -> «flees toward ...»
        mapping={"chi": personaggio, "uscita": verso(uscita)}, exclude=[personaggio],
    )
    personaggio.msg(pericolo(T("Fuggi verso {uscita}!", "You flee {uscita}!").format(uscita=verso(uscita))))

    if personaggio.db.active_profession:
        # Solo una piccola perdita fissa, senza cascata di retrocessione
        # di livello (a differenza della perdita da morte, world/
        # esperienza.py:perdi_xp_morte - la fonte non lascia intendere
        # che fuggire possa mai far perdere un livello).
        personaggio.db.xp = max(0, (personaggio.db.xp or 0) - XP_PERSA_PER_FUGA)
    equipaggiati = [o for o in (personaggio.db.equip or {}).values() if o]
    if equipaggiati:
        from world.equipment import degrada
        degrada(random.choice(equipaggiati))

    # db.insegue_chi_fugge (world/mostri.py:tenta_inseguimento): equivalente
    # ai flag HUNTER/TRACKER della fonte (immhelp_flags.txt) - Fase K,
    # pre-release: la logica e' stata generalizzata in
    # typeclasses/rooms.py:at_object_leave (scatta per QUALUNQUE uscita
    # dalla stanza, non solo per una FLEE esplicita come qui), quindi
    # questo stesso move_to la innesca automaticamente senza bisogno di
    # duplicarla in questa funzione. La stanza d'arrivo la mostra gia'
    # move_to (at_post_move): qui un LOOK la faceva comparire due volte.
    personaggio.move_to(uscita.destination, quiet=True)
    return True


def valuta_forza_relativa(osservatore, bersaglio):
    """Testo qualitativo per CONSIDER, basato su HP massimi + somma delle skill."""
    potenza_o = (osservatore.db.hp_max or 1) + sum((osservatore.db.skills or {}).values())
    potenza_b = (bersaglio.db.hp_max or 1) + sum((bersaglio.db.skills or {}).values())
    rapporto = potenza_b / max(1, potenza_o)

    nome = N(bersaglio)
    if rapporto < 0.5:
        return T("{nome} sembra una preda facile.", "{nome} looks like easy prey.").format(nome=nome)
    if rapporto < 0.8:
        return T("{nome} sembra alla tua portata.", "{nome} looks like a fair match for you.").format(nome=nome)
    if rapporto < 1.2:
        return T("{nome} sembra un avversario alla pari.", "{nome} looks like an even opponent.").format(nome=nome)
    if rapporto < 1.8:
        return T("{nome} sembra piu' forte di te. Attenzione.",
                 "{nome} looks stronger than you. Careful.").format(nome=nome)
    return T("{nome} ti farebbe a pezzi. Scappa finche' puoi.",
             "{nome} would tear you to pieces. Run while you can.").format(nome=nome)


DURATA_DECADIMENTO_MINUTI = 15  # confermato dalla fonte: "~30 game-hours (15 minuti reali)"


def crea_cadavere(entita, contenuto_da=None, location=None):
    """Crea un cadavere (decade da solo dopo DURATA_DECADIMENTO_MINUTI - vedi
    typeclasses.scripts.CorpseDecayScript) nella stanza indicata (default: la
    stanza dell'entita' morta). Se contenuto_da e' dato, vi sposta dentro
    tutto cio' che quell'entita' ha addosso (inventario ed equipaggiamento):
    come da sito originale, se non lo recuperi prima che il cadavere decada
    lo perdi - ma non del tutto: quando il cadavere si dissolve, il suo
    contenuto cade nella stanza (chiunque puo' raccoglierlo), non sparisce
    all'istante. Non si perde mai denaro, che resta sul personaggio."""
    cadavere = create.create_object(
        "typeclasses.objects.Corpse",
        key=f"il cadavere di {entita.key}",
        location=location or entita.location,
    )
    cadavere.db.desc = f"I resti senza vita di {entita.key}."  # non tradurre (l'inglese qui sotto)
    # Le due lingue: nome e descrizione inglesi del cadavere (attributi
    # gemelli, vedi world/lingua.py). "corpse" resta un alias, cosi' chi
    # gioca in inglese lo trova con GET <oggetto> CORPSE.
    nome_en_entita = nome_per(entita, "en")
    imposta_inglese(cadavere, nome=f"the corpse of {nome_en_entita}", alias=("corpse",))  # non tradurre
    imposta_bilingue(cadavere, "desc", T("I resti senza vita di {nome}.",
                                         "The lifeless remains of {nome}.").format(nome=N(entita)))
    cadavere.db.decadimento_minuti = DURATA_DECADIMENTO_MINUTI
    if entita.is_typeclass("typeclasses.characters.Character", exact=False):
        # Fase K, ventiseiesima tornata: helps/death.txt - "Only you or
        # someone from your group can retrieve the objects from your
        # corpse." Solo i cadaveri di GIOCATORI sono protetti cosi': i
        # cadaveri di mostri restano liberi per chiunque, come da
        # convenzione MUD (la fonte parla solo del "TUO" cadavere).
        cadavere.db.proprietario = entita
    if contenuto_da:
        for oggetto in list(contenuto_da.contents):
            oggetto.move_to(cadavere, quiet=True, move_type="drop")
        contenuto_da.db.equip = {}
    return cadavere


def gestisci_morte(vittima, uccisore=None):
    """Dispatcher di morte: gli NPC hanno un proprio at_death(); i
    personaggi giocanti seguono la procedura di respawn qui sotto."""
    vittima.ferma_combattimento()
    if uccisore:
        uccisore.ferma_combattimento()
    # Analisi del 13 dicembre 2026: si liberavano solo vittima e uccisore.
    # Chiunque altro avesse la vittima come bersaglio (un mostro
    # cacciatore, se la morte veniva dal veleno o da un terzo) restava
    # agganciato e la inseguiva fino alla stanza di respawn, attaccandola
    # appena risorta.
    if vittima.location:
        for presente in list(vittima.location.contents):
            if presente is vittima or presente is uccisore:
                continue
            if getattr(getattr(presente, "db", None), "combat_target", None) is vittima:
                presente.ferma_combattimento()

    if hasattr(vittima, "at_death"):
        vittima.at_death(uccisore)
    else:
        _morte_personaggio(vittima, uccisore)


def _morte_personaggio(vittima, uccisore=None):
    """Morte di un personaggio giocante: come da sito originale
    (helps/death.txt), il cadavere viene "trasportato" nella stanza MORGUE
    della propria professione (assegnata in chargen, vedi
    Character.applica_professione_newbie) - non resta sul posto. Nessuna
    perdita di denaro. Respawn a piena salute nella stanza di RESPAWN della
    propria professione.

    La morte rimuove sempre lo status di criminale (helps/criminal.txt);
    se la vittima aveva una taglia, chi l'ha uccisa la incassa
    (world/pk.py). Perdita di XP legata al livello: vedi
    world/esperienza.py, perdi_xp_morte().

    Fase K, nona tornata: il flag "no_morgue" (confermato dalla fonte,
    helps/death.txt: "some areas are flagged as no_morgue, which means
    your character's corpse stays in the room where you died", verificabile
    con RAFFECTS - vedi commands/cthulhu_affects.py) e' ora rispettato: se
    la STANZA dove si muore ha db.no_morgue=True, il cadavere resta li'
    invece di essere spostato nella morgue. Nessuna area del nostro mondo
    ha ancora questo flag impostato (la fonte non specifica quali zone lo
    abbiano): pronto per quando decideremo di applicarlo a qualche zona."""
    from world.esperienza import perdi_xp_morte
    from world.pk import incassa_taglia, rimuovi_status_criminale, permapk_attivo
    from world.effetti import rimuovi_tutti_gli_effetti_magici

    try:  # regia: registro degli eventi (non deve mai rompere il gioco)
        from world.regia import eventi; eventi.morte(vittima, uccisore)
    except Exception:
        pass

    if permapk_attivo():
        # helps/permapk.txt: "a player's death will result in the
        # deletion of their character from the database." Niente respawn.
        # Audit del 15 dicembre 2026 (CMB-30): la taglia si perdeva e
        # l'inventario tornava alle `home` degli oggetti. Ora chi uccide
        # incassa la taglia e cio' che il personaggio portava resta in un
        # cadavere sul posto (libero per tutti: il proprietario non c'e' piu').
        if uccisore is not None and uccisore is not vittima and hasattr(uccisore, "db"):
            incassa_taglia(uccisore, vittima)
        if vittima.location:
            crea_cadavere(vittima, contenuto_da=vittima, location=vittima.location)
            vittima.location.msg_contents(
                pericolo(T("{chi} muore, per sempre.", "{chi} dies, forever.")),
                mapping={"chi": vittima}, exclude=[vittima],
            )
        vittima.msg(pericolo(T("PERMAPK e' attiva: la tua morte e' permanente. Il personaggio viene cancellato.",
                               "PERMAPK is active: your death is permanent. Your character is being deleted.")))
        vittima.delete()
        return

    rimuovi_status_criminale(vittima)
    rimuovi_tutti_gli_effetti_magici(vittima)
    # Audit del 15 dicembre 2026 (CMB-15): chi moriva dormendo rinasceva
    # dormendo (con la rigenerazione moltiplicata).
    vittima.db.posizione = None
    if uccisore is not None and uccisore is not vittima and hasattr(uccisore, "db"):
        incassa_taglia(uccisore, vittima)
        if uccisore.db.active_profession:
            # world/quest.py: contatore per l'impresa deed_3796 ("Ha
            # compiuto un sacrificio degno a Thanatos") - solo le uccisioni
            # di un altro personaggio giocante contano.
            uccisore.db.omicidi_pk = (uccisore.db.omicidi_pk or 0) + 1
    # Audit del 15 dicembre 2026 (CMB-30): morendo senza un uccisore
    # (veleno, fame) lo status di criminale cadeva ma la taglia restava,
    # su qualcuno che non era piu' un criminale. Cadono insieme.
    vittima.db.taglia_oro = 0

    luogo_morte = vittima.location
    if luogo_morte and luogo_morte.db.no_morgue:
        destinazione_cadavere = luogo_morte
    else:
        destinazione_cadavere = vittima.db.morgue_room or luogo_morte
    cadavere = crea_cadavere(vittima, contenuto_da=vittima, location=destinazione_cadavere)
    if luogo_morte:
        if destinazione_cadavere != luogo_morte:
            luogo_morte.msg_contents(
                pericolo(T("{chi} muore! Il corpo viene portato via.", "{chi} dies! The body is carried away.")),
                mapping={"chi": vittima},
            )
        else:
            luogo_morte.msg_contents(pericolo(T("{chi} muore!", "{chi} dies!")), mapping={"chi": vittima})

    messaggio_xp = perdi_xp_morte(vittima)
    if messaggio_xp:
        vittima.msg(messaggio_xp)
    if destinazione_cadavere and destinazione_cadavere != luogo_morte:
        destinazione_cadavere.msg_contents(T("{cadavere} arriva.", "{cadavere} arrives."),
                                           mapping={"cadavere": cadavere})

    vittima.msg(orrore(T("Sei morto! Il mondo si dissolve in un vortice di follia...",
                         "You are dead! The world dissolves into a whirlpool of madness...")))

    vittima.db.hp = vittima.db.hp_max
    vittima.db.mana = vittima.db.mana_max
    vittima.db.move = vittima.db.move_max

    destinazione = vittima.db.respawn_room or vittima.db.recall_room
    if _fuori_dal_gioco(vittima):
        # Audit del 15 dicembre 2026 (CMB-11): chi moriva da scollegato
        # (veleno, peste) veniva rimesso nella stanza di respawn senza
        # nessuno a guidarlo: un corpo inerte, attaccabile e derubabile.
        # Resta fuori dal gioco e rientra li' al prossimo collegamento.
        if destinazione:
            vittima.db.prelogout_location = destinazione
        if vittima.location is not None:
            vittima.location = None
        return
    vittima.msg(T("Ti risvegli, vivo ma scosso.", "You wake up, alive but shaken."))
    if destinazione:
        vittima.move_to(destinazione, quiet=True)   # mostra gia' la stanza d'arrivo
    else:
        vittima.execute_cmd("look")


def _fuori_dal_gioco(personaggio):
    """Vero per un personaggio giocante senza sessioni collegate, a meno
    che la sua mente non stia possedendo un PNG (MINDTRANSFER: il corpo
    resta nella stanza di proposito)."""
    if getattr(personaggio.db, "mente_altrove", None) is not None:
        return False
    try:
        return not personaggio.sessions.count()
    except Exception:
        return False
