"""
Sistema di quest (Fase K, prima tornata).

Confermato dalla fonte (helps/quest.txt): il comando QUEST mostra le
quest in corso con la tappa attuale, e "not every quest ends with a
deed, and not every deed must be obtained through a quest" - qui, per
questa prima tornata, costruiamo l'infrastruttura generica a tappe
(quest_progress sul personaggio, vedi typeclasses/characters.py) e UNA
quest completa e giocabile: "Il Risveglio", che assegna deed_59
("Qualcosa si e' risvegliato dentro di te!" - titolo REALE dalla
fonte, vedi world/imprese.py), l'impresa richiesta da ben 8 delle 39
professioni avanzate - tutte quelle magiche/occulte (Druido,
Camminatore Spettrale, Mago, Mentalista, Negromante, Maestro
dell'Occulto, Occultista, Evocatore di Spiriti - vedi
world/professions_avanzate.py) - quindi la singola impresa con il
maggior numero di professioni sbloccate a parita' di lavoro.

La fonte conferma CHE questa impresa esiste e il suo titolo esatto, ma
non descrive in nessuna pagina la quest che porta a ottenerla: le
tappe qui sotto sono percio' materiale originale, costruito nello
spirito occulto/cosmico dell'ambientazione - esattamente la stessa
situazione (e la stessa soluzione) gia' affrontata per il bestiario
quando la fonte non forniva un riferimento diretto (vedi
world/mostri.py). La quest riusa deliberatamente meccaniche gia'
esistenti (skill Occult, sanity, la posizione del vecchio cimitero di
Arkham con il suo ghoul residente) invece di introdurne di nuove.

Fase K, seconda tornata: le altre 17 imprese hanno ora tutte una
quest. A differenza del Risveglio (un vero percorso in due tappe),
queste sono "achievement" a tappa singola - coerente con la fonte
stessa: "not every mission or puzzle is coded as an official quest,
especially if it is a relatively easy or brief quest to complete".
QUEST COMPLETE <id> verifica i requisiti e assegna l'impresa in un
solo passo, senza bisogno di un QUEST START separato. Ogni requisito
riusa meccaniche gia' esistenti (skill, allineamento, luogo, clan,
oggetti forgiati, o uno dei tre nuovi contatori permanenti aggiunti
apposta: db.mostri_uccisi in typeclasses/npcs.py, db.omicidi_pk in
world/combat.py, db.ha_mindtransferito in
commands/cthulhu_yithian.py) invece di introdurre nuovi sistemi. Come
per il Risveglio, la fonte conferma titolo ed esistenza di ciascuna
impresa (vedi world/imprese.py) ma non descrive mai la prova che porta
a ottenerla: le condizioni sotto sono percio' materiale originale,
scelto per calzare il tema del titolo reale e per sfruttare luoghi/
meccaniche gia' presenti nel porting invece di inventarne di nuovi.
"""

from world.lingua import T, unisci

# {quest_id: {"deed": ..., "requisiti": {...}, "messaggio_ok": ...}}
QUESTS_SEMPLICI = {
    "laurea": {
        "deed": "deed_56",
        "requisiti": {
            "skill": {"education": 60},
            "stanza_tag": ("building_miskatonic_university", "arkham_building"),
        },
        "messaggio_ok": T(
            "Davanti al cancello in ferro battuto dell'universita', qualcosa "
            "dentro di te si allinea: anni di studio trovano finalmente una "
            "forma compiuta. Sei ora un laureato/a della Miskatonic University.",
            "Before the wrought-iron gate of the university, something within"
            " you falls into place: years of study at last take on a finished"
            " shape. You are now a graduate of Miskatonic University.",
        ),
    },
    "marduk": {
        "deed": "deed_57",
        "requisiti": {
            "skill": {"theology": 40},
            "allineamento_max": -400,
            "stanza_tag": ("cairo_sphinx", "cairo_room"),
        },
        "messaggio_ok": T(
            "Davanti al volto consumato dalla Sfinge, pronunci un giuramento "
            "che nessun dio umano vorrebbe sentire. Marduk accetta la tua "
            "devozione.",
            "Before the weathered face of the Sphinx, you swear an oath no "
            "human god would wish to hear. Marduk accepts your devotion.",
        ),
    },
    "capolavoro": {
        "deed": "deed_60",
        "requisiti": {"oggetto_forgiato_min": 8},
        "messaggio_ok": T(
            "L'oggetto che tieni tra le mani non e' solo forgiato: e' un "
            "capolavoro, e lo sai. Il tuo nome tra gli artigiani di Arkham non "
            "sara' piu' lo stesso.",
            "The object you hold in your hands is not merely forged: it is a "
            "masterpiece, and you know it. Your name among the craftsmen of "
            "Arkham will never be the same.",
        ),
    },
    "ammiraglio": {
        "deed": "deed_81",
        "requisiti": {
            "livello_min": 20,
            "stanza_tag": ("sub_9", "submarine_room"),
        },
        "messaggio_ok": T(
            "Nella Torretta di Comando del relitto, tra le ossa di un "
            "equipaggio che non torno' mai a casa, comprendi cosa significhi "
            "davvero comandare. Un Ammiraglio, ovunque sia, prende nota del "
            "tuo valore.",
            "In the Conning Tower of the wreck, among the bones of a crew "
            "that never made it home, you understand what it truly means to "
            "command. An Admiral, wherever he may be, takes note of your "
            "worth.",
        ),
    },
    "primo_caso": {
        "deed": "deed_82",
        "requisiti": {
            "skill": {"streetwise": 40},
            "stanza_tag": ("building_police_station", "arkham_building"),
        },
        "messaggio_ok": T(
            "Deponi le tue conclusioni sulla scrivania del tenente di turno, "
            "che per una volta alza lo sguardo con vero interesse. Hai "
            "risolto il tuo primo caso.",
            "You lay your conclusions on the desk of the lieutenant on duty, "
            "who for once looks up with genuine interest. You have solved "
            "your first case.",
        ),
    },
    "oltre_i_confini": {
        "deed": "deed_83",
        "requisiti": {"flag_true": "ha_mindtransferito"},
        "messaggio_ok": T(
            "Hai gia' abitato una mente che non era la tua. Qualcosa in te "
            "sa ora, con certezza, che i confini dell'esperienza umana sono "
            "soltanto un'illusione di comodo.",
            "You have already dwelt in a mind that was not your own. "
            "Something in you now knows, with certainty, that the boundaries "
            "of human experience are nothing but a comfortable illusion.",
        ),
    },
    "druido": {
        "deed": "deed_84",
        "requisiti": {
            "skill": {"biology": 40},
            "stanza_tag": ("zv_tree_of_souls", "zoogvillage_room"),
        },
        "messaggio_ok": T(
            "Sotto i rami contorti dell'Albero delle Anime, lasci la tua "
            "offerta insieme a quelle degli Zoog. Qualcosa nel bosco, per la "
            "prima volta, ti riconosce come uno dei suoi.",
            "Beneath the twisted branches of the Tree of Souls, you leave "
            "your offering alongside those of the Zoogs. Something in the "
            "wood, for the first time, recognizes you as one of its own.",
        ),
    },
    "avatar_del_sole": {
        "deed": "deed_85",
        "requisiti": {
            "allineamento_min": 700,
            "stanza_tag": ("building_st_genisius", "arkham_building"),
        },
        "messaggio_ok": T(
            "La luce che filtra dalle vetrate policrome della basilica ti "
            "avvolge per un istante piu' a lungo del dovuto. Sei diventato/a "
            "un Avatar del Sole.",
            "The light filtering through the stained-glass windows of the "
            "basilica enfolds you for a moment longer than it should. You "
            "have become an Avatar of the Sun.",
        ),
    },
    "avatar_di_dagon": {
        "deed": "deed_86",
        "requisiti": {
            "allineamento_max": -700,
            "stanza_tag": ("cairo_docks", "cairo_room"),
        },
        "messaggio_ok": T(
            "Sulle banchine fangose del Nilo, qualcosa di antico e sommerso "
            "riconosce la tua devozione. Sei diventato/a un Avatar di Dagon.",
            "On the muddy wharves of the Nile, something ancient and sunken "
            "recognizes your devotion. You have become an Avatar of Dagon.",
        ),
    },
    "sacerdote_yog_sothoth": {
        "deed": "deed_1309",
        "requisiti": {
            "skill": {"occult": 70},
            "stanza_tag": ("sub_8", "submarine_room"),
        },
        "messaggio_ok": T(
            "Nello snodo dove ogni corridoio del relitto si dirama, comprendi "
            "che ogni porta, ogni soglia, ogni angolo e' in realta' la STESSA "
            "soglia. Yog-Sothoth e' il Cancello e la Chiave, e tu ne sei ora "
            "sacerdote/essa.",
            "At the junction where every corridor of the wreck branches off, "
            "you understand that every door, every threshold, every corner is"
            " in truth the SAME threshold. Yog-Sothoth is the Gate and the "
            "Key, and you are now its priest.",
        ),
    },
    "sacerdote_dagon": {
        "deed": "deed_1319",
        "requisiti": {"clan": ("esoteric_order_of_dagon", 2)},
        "messaggio_ok": T(
            "L'Ordine Esoterico di Dagon ti riconosce non piu' come semplice "
            "membro, ma come sacerdote/essa del suo culto sommerso.",
            "The Esoteric Order of Dagon recognizes you no longer as a mere "
            "member, but as a priest of its sunken cult.",
        ),
    },
    "sacerdote_shub_niggurath": {
        "deed": "deed_1329",
        "requisiti": {
            "skill": {"biology": 60},
            "stanza_tag": ("dlo_verso_bosco", "dreamlands_overworld"),
        },
        "messaggio_ok": T(
            "Al margine del Bosco Incantato, tra il chiacchiericcio distante "
            "degli Zoog, senti la presenza informe della Capra Nera dei "
            "Boschi con i Suoi Mille Cuccioli. Sei ora sacerdote/essa di "
            "Shub-Niggurath.",
            "At the edge of the Enchanted Wood, amid the distant chatter of "
            "the Zoogs, you feel the formless presence of the Black Goat of "
            "the Woods with a Thousand Young. You are now a priest of Shub-"
            "Niggurath.",
        ),
    },
    "sacrificio_thanatos": {
        "deed": "deed_3796",
        "requisiti": {"flag_min": ("omicidi_pk", 1)},
        "messaggio_ok": T(
            "Il sangue versato con le tue mani non e' passato inosservato. "
            "Thanatos accetta il tuo sacrificio.",
            "The blood shed by your hands has not gone unnoticed. Thanatos "
            "accepts your sacrifice.",
        ),
    },
    "sentiero_degli_eletti": {
        "deed": "deed_4316",
        "requisiti": {
            "livello_min": 25,
            "skill": {"occult": 50},
        },
        "messaggio_ok": T(
            "Non c'e' un luogo, ne' un rito preciso, per il Sentiero degli "
            "Eletti - solo il peso accumulato di cio' che hai imparato e "
            "affrontato. Lo hai completato.",
            "There is no place, nor any precise rite, for the Path of the "
            "Chosen - only the accumulated weight of all you have learned and"
            " faced. You have completed it.",
        ),
    },
    "seguace_di_bast": {
        "deed": "deed_9004",
        "requisiti": {
            "skill": {"occult": 20},
            "stanza_tag": ("street_calico_cross", "ulthar_room"),
        },
        "messaggio_ok": T(
            "Al crepuscolo, circondato/a da decine di gatti maculati riuniti "
            "su Calico Cross, senti su di te lo sguardo antico e felino di "
            "Bast.",
            "At dusk, surrounded by dozens of spotted cats gathered on Calico"
            " Cross, you feel the ancient, feline gaze of Bast upon you.",
        ),
    },
    "valore_in_combattimento": {
        "deed": "deed_9061",
        "requisiti": {"flag_min": ("mostri_uccisi", 5)},
        "messaggio_ok": T(
            "Le cicatrici e i ricordi di ogni scontro affrontato parlano da "
            "soli. Ti sei dimostrato/a valoroso/a in combattimento.",
            "The scars and memories of every battle you have fought speak for"
            " themselves. You have proven worthy in combat.",
        ),
    },
    "cavaliere_di_ulthar": {
        "deed": "deed_9071",
        "requisiti": {
            "allineamento_min": 500,
            "stanza_tag": ("ulthar_temple_interior", "ulthar_room"),
        },
        "messaggio_ok": T(
            "Tra le statue di gatti accovacciati del Grande Tempio, senti il "
            "peso di un giuramento cavalleresco posarsi sulle tue spalle. Sei "
            "un Cavaliere di Ulthar!",
            "Among the statues of crouching cats in the Great Temple, you "
            "feel the weight of a knightly oath settle upon your shoulders. "
            "You are a Knight of Ulthar!",
        ),
    },
}


def _verifica_requisiti(personaggio, requisiti):
    """Ritorna (ok: bool, motivi_mancanti: list[str])."""
    mancanti = []

    for skill_id, soglia in requisiti.get("skill", {}).items():
        rating = personaggio.skill_rating(skill_id)
        if rating < soglia:
            from world.skills import nome_skill
            mancanti.append(T("{skill} {soglia}% (hai {rating}%)", "{skill} {soglia}% (you have {rating}%)").format(
                skill=nome_skill(skill_id), soglia=soglia, rating=rating))

    if "livello_min" in requisiti:
        livello = personaggio.livello_personaggio() if hasattr(personaggio, "livello_personaggio") else 0
        if livello < requisiti["livello_min"]:
            mancanti.append(T("livello {minimo} (hai {livello})", "level {minimo} (you have {livello})").format(
                minimo=requisiti["livello_min"], livello=livello))

    if "allineamento_min" in requisiti:
        if (personaggio.db.alignment or 0) < requisiti["allineamento_min"]:
            mancanti.append(T("un allineamento di almeno {soglia}", "an alignment of at least {soglia}").format(
                soglia=requisiti["allineamento_min"]))

    if "allineamento_max" in requisiti:
        if (personaggio.db.alignment or 0) > requisiti["allineamento_max"]:
            mancanti.append(T("un allineamento non superiore a {soglia}", "an alignment no higher than {soglia}").format(
                soglia=requisiti["allineamento_max"]))

    if "stanza_tag" in requisiti:
        tag, categoria = requisiti["stanza_tag"]
        stanza = personaggio.location
        if not stanza or not stanza.tags.get(tag, category=categoria):
            mancanti.append(T("trovarti nel luogo giusto", "to be in the right place"))

    if "clan" in requisiti:
        clan_id, rango_minimo = requisiti["clan"]
        from world.societies import ha_rango
        if not ha_rango(personaggio, clan_id, rango_minimo):
            mancanti.append(T("appartenere al clan giusto, con il rango adeguato", "to belong to the right clan, with the proper rank"))

    if "flag_min" in requisiti:
        campo, soglia = requisiti["flag_min"]
        valore = getattr(personaggio.db, campo, 0) or 0
        if valore < soglia:
            mancanti.append(T("non hai ancora fatto abbastanza per dimostrartelo", "you have not yet done enough to prove it"))

    if "flag_true" in requisiti:
        campo = requisiti["flag_true"]
        if not getattr(personaggio.db, campo, False):
            mancanti.append(T("non hai ancora vissuto l'esperienza necessaria", "you have not yet lived through the necessary experience"))

    if "oggetto_forgiato_min" in requisiti:
        soglia = requisiti["oggetto_forgiato_min"]
        trovato = any(
            (oggetto.db.bonus_danno or 0) >= soglia or (oggetto.db.classe_armatura or 0) >= soglia
            for oggetto in personaggio.contents
        )
        if not trovato:
            mancanti.append(T("non possiedi ancora un capolavoro di fattura sufficiente", "you do not yet own a masterpiece of sufficient craftsmanship"))

    return not mancanti, mancanti


def completa_quest_semplice(personaggio, quest_id):
    """QUEST COMPLETE <id> per una delle QUESTS_SEMPLICI. Ritorna
    (ok, messaggio)."""
    voce = QUESTS_SEMPLICI.get(quest_id)
    if not voce:
        return False, T("Quest sconosciuta.", "Unknown quest.")
    if voce["deed"] in (personaggio.db.imprese or set()):
        return False, T("Hai gia' completato questa impresa.", "You have already completed this deed.")
    ok, mancanti = _verifica_requisiti(personaggio, voce["requisiti"])
    if not ok:
        return False, T("Non sei ancora pronto/a: {motivi}.", "You are not ready yet: {motivi}.").format(
            motivi=unisci("; ", mancanti))
    from world.imprese import assegna_impresa
    assegna_impresa(personaggio, voce["deed"])
    return True, voce["messaggio_ok"]

SOGLIA_OCCULT_INIZIO = 20
SOGLIA_SANITY_COMPLETAMENTO = 70

QUEST_RISVEGLIO_ID = "risveglio"
QUEST_RISVEGLIO_DEED = "deed_59"
QUEST_RISVEGLIO_TAG = "building_olde_towne_cemetery"
QUEST_RISVEGLIO_TAG_CATEGORY = "arkham_building"


def inizia_risveglio(personaggio):
    """QUEST START RISVEGLIO. Ritorna (ok, messaggio)."""
    if QUEST_RISVEGLIO_DEED in (personaggio.db.imprese or set()):
        return False, T("Hai gia' completato questa impresa.", "You have already completed this deed.")
    progresso = personaggio.db.quest_progress or {}
    if QUEST_RISVEGLIO_ID in progresso:
        return False, T("Hai gia' iniziato questa quest.", "You have already started this quest.")
    if personaggio.skill_rating("occult") < SOGLIA_OCCULT_INIZIO:
        return False, T(
            "Non senti ancora nulla di insolito dentro di te. Forse "
            "approfondire i tuoi studi occulti ti aiuterebbe a percepirlo.",
            "You do not yet feel anything unusual within you. Perhaps "
            "deepening your occult studies would help you sense it.",
        )
    progresso[QUEST_RISVEGLIO_ID] = 1
    personaggio.db.quest_progress = progresso
    return True, T(
        "Una vertigine improvvisa ti coglie, come se qualcosa di sopito "
        "avesse socchiuso un occhio dentro di te. Senti che il velo tra i "
        "mondi si assottiglia - ma solo dove i confini della citta' vecchia "
        "sfumano nell'ombra, tra le tombe piu' antiche, potresti scoprire "
        "davvero cosa si e' destato.",
        "A sudden vertigo seizes you, as if something dormant had half "
        "opened an eye within you. You feel the veil between the worlds "
        "growing thin - but only where the edges of the old town fade "
        "into shadow, among the most ancient graves, might you truly "
        "discover what has awakened.",
    )


def completa_risveglio(personaggio):
    """QUEST COMPLETE RISVEGLIO. Ritorna (ok, messaggio)."""
    progresso = personaggio.db.quest_progress or {}
    if progresso.get(QUEST_RISVEGLIO_ID) != 1:
        return False, T("Non hai ancora iniziato questa quest (o l'hai gia' completata).",
                         "You have not started this quest yet (or you have already completed it).")
    stanza = personaggio.location
    if not stanza or not stanza.tags.get(QUEST_RISVEGLIO_TAG, category=QUEST_RISVEGLIO_TAG_CATEGORY):
        return False, T("Non e' qui che troverai le risposte che cerchi.", "This is not where you will find the answers you seek.")
    if (personaggio.db.sanity if personaggio.db.sanity is not None else 105) > SOGLIA_SANITY_COMPLETAMENTO:
        return False, T(
            "Ti fermi tra le lapidi, in attesa. Ma la tua mente e' ancora "
            "troppo salda, troppo integra: qualunque cosa si sia risvegliata "
            "in te non e' ancora pronta a mostrarsi. Forse dovrai prima "
            "guardare negli occhi qualcosa che nessuno dovrebbe vedere.",
            "You pause among the headstones, waiting. But your mind is still "
            "too steady, too whole: whatever has awakened within you is not "
            "yet ready to show itself. Perhaps you must first look into the "
            "eyes of something no one should ever see.",
        )
    from world.imprese import assegna_impresa
    assegna_impresa(personaggio, QUEST_RISVEGLIO_DEED)
    del progresso[QUEST_RISVEGLIO_ID]
    personaggio.db.quest_progress = progresso
    return True, T(
        "Tra le lapidi consumate dal tempo, per un solo istante, senti gli "
        "occhi di qualcosa di antico posarsi su di te - e ritrarsi, quasi "
        "soddisfatto. Qualcosa si e' risvegliato dentro di te, e non "
        "tornera' piu' a dormire.",
        "Among the time-worn headstones, for a single instant, you feel the "
        "eyes of something ancient settle upon you - and withdraw, almost "
        "satisfied. Something has awakened within you, and it will never "
        "sleep again.",
    )


# ---------------------------------------------------------------------
# Elenco delle quest e id nelle due lingue
# ---------------------------------------------------------------------
# Audit del 15 dicembre 2026 (ECO-11): le 17 quest semplici non erano
# elencate da nessuna parte, e i loro id erano solo italiani. Ogni quest
# ha ora anche un id inglese (QUEST START/COMPLETE accettano l'uno e
# l'altro) e QUEST LIST le mostra tutte con lo stato dei requisiti.
ID_QUEST_EN = {
    "caso_harlow": "harlow_case",
    "necrologio_di_domani": "tomorrows_obituary",
    "frequenza_morta": "dead_frequency",
    "il_dormiente": "the_sleeper",
    QUEST_RISVEGLIO_ID: "awakening",
    "laurea": "graduation",
    "marduk": "marduk",
    "capolavoro": "masterpiece",
    "ammiraglio": "admiral",
    "primo_caso": "first_case",
    "oltre_i_confini": "beyond_the_frontiers",
    "druido": "druid",
    "avatar_del_sole": "avatar_of_the_sun",
    "avatar_di_dagon": "avatar_of_dagon",
    "sacerdote_yog_sothoth": "priest_of_yog_sothoth",
    "sacerdote_dagon": "priest_of_dagon",
    "sacerdote_shub_niggurath": "priest_of_shub_niggurath",
    "sacrificio_thanatos": "sacrifice_to_thanatos",
    "sentiero_degli_eletti": "path_of_the_chosen",
    "seguace_di_bast": "follower_of_bast",
    "valore_in_combattimento": "worthy_in_combat",
    "cavaliere_di_ulthar": "knight_of_ulthar",
}
_ID_DA_INGLESE = {en: it for it, en in ID_QUEST_EN.items()}


def id_quest(testo):
    """L'id interno (italiano) di una quest scritta dal giocatore con
    l'id italiano o con quello inglese; spazi e trattini valgono come
    «_». None se non corrisponde a nessuna quest."""
    chiave = (testo or "").strip().lower().replace("-", "_").replace(" ", "_")
    from world import indagini
    caso = indagini.caso_con_id(chiave)
    if caso is not None:
        return caso.id
    if chiave in (QUEST_RISVEGLIO_ID, "caso_harlow") or chiave in QUESTS_SEMPLICI:
        return chiave
    return _ID_DA_INGLESE.get(chiave)


def nome_id_quest(quest_id):
    """L'id di una quest come lo legge il giocatore, nella sua lingua."""
    return T(quest_id, ID_QUEST_EN.get(quest_id, quest_id))


def elenco_quest(personaggio):
    """QUEST LIST: [(quest_id, titolo dell'impresa, stato)] per tutte le
    quest, le indagini e il Risveglio per primi. Lo stato dice se la quest e' gia'
    completata, se si puo' completare subito o che cosa manca."""
    from world.imprese import REGISTRO_IMPRESE

    imprese = personaggio.db.imprese or set()
    fatto = T("completata", "completed")
    righe = []

    from world import caso_harlow
    righe.append((caso_harlow.QUEST_ID, REGISTRO_IMPRESE[caso_harlow.DEED][0], caso_harlow.stato_quest(personaggio)))
    from world import indagini
    for caso in indagini.casi():
        righe.append((caso.id, caso.titolo, caso.stato_quest(personaggio)))

    titolo = REGISTRO_IMPRESE[QUEST_RISVEGLIO_DEED][0]
    if QUEST_RISVEGLIO_DEED in imprese:
        stato = fatto
    elif (personaggio.db.quest_progress or {}).get(QUEST_RISVEGLIO_ID) == 1:
        stato = T("in corso: cerca il luogo giusto (QUEST COMPLETE {id})",
                  "in progress: find the right place (QUEST COMPLETE {id})").format(
            id=nome_id_quest(QUEST_RISVEGLIO_ID))
    elif personaggio.skill_rating("occult") < SOGLIA_OCCULT_INIZIO:
        from world.skills import nome_skill
        stato = T("per iniziarla: {skill} {soglia}%", "to start it: {skill} {soglia}%").format(
            skill=nome_skill("occult"), soglia=SOGLIA_OCCULT_INIZIO)
    else:
        stato = T("puoi iniziarla (QUEST START {id})", "you can start it (QUEST START {id})").format(
            id=nome_id_quest(QUEST_RISVEGLIO_ID))
    righe.append((QUEST_RISVEGLIO_ID, titolo, stato))

    for quest_id, voce in QUESTS_SEMPLICI.items():
        titolo = REGISTRO_IMPRESE[voce["deed"]][0]
        if voce["deed"] in imprese:
            stato = fatto
        else:
            ok, mancanti = _verifica_requisiti(personaggio, voce["requisiti"])
            if ok:
                stato = T("pronta (QUEST COMPLETE {id})", "ready (QUEST COMPLETE {id})").format(
                    id=nome_id_quest(quest_id))
            else:
                stato = T("manca: {motivi}", "missing: {motivi}").format(motivi=unisci("; ", mancanti))
        righe.append((quest_id, titolo, stato))
    return righe
