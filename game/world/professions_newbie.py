"""
Registro delle 16 professioni newbie di CthulhuMUD ITA Redux (il sito
originale dichiara "15" in info_newbieprofs.txt, ma la sua stessa
tabella ne elenca 16 - refuso del sito, non nostro: verificato
contando le righe della tabella "PROFESSION/RACE/STARTING LOCATION/
PRIMARY ATTRIBUTE").

Ogni voce riproduce fedelmente i dati catalogati dal sito originale
(vedi il Dossier Miskatonic): razza compatibile, luogo di partenza,
modificatori ai 7 attributi (aggiunti a un tiro di base 3d6, scelta di
design non documentata dal sito originale) e le skill assegnate per
livello di professione (livello 0 = skill disponibili subito a rating 0,
pronte per essere allenate con PRACTICE).

"start_tag" punta alla stanza di RECALL creata da world/rooms_newbie.py.
"""

from world.lingua import T

NEWBIE_PROFESSIONS = {
    "apprendista": {
        "nome_m": T("Apprendista", "Apprentice"), "nome_f": T("Apprendista", "Apprentice"),
        "razza": "human",
        "luogo": T("Universita' Miskatonic, Arkham", "Miskatonic University, Arkham"),
        "start_tag": "arkham_miskatonic",
        "descrizione": T(
            "Un giovane che lavora e studia sotto un maestro di un mestiere "
            "particolare. Background misto tra skill pratiche ed educative.",
            "A young person who works and studies under a master of a "
            "particular trade. A mixed background of practical and "
            "educational skills.",
        ),
        "attributi": {"str": 3, "int": 2, "wis": 3, "dex": 3, "con": 2, "luck": 2, "cha": 2,
                      "primario": "dex"},
        "skill_per_livello": {
            0: ["arkham", "dodge", "english", "hand_to_hand", "mace", "recall", "shield_block"],
            1: ["education", "streetwise"],
            3: ["haggle", "hide"],
            4: ["climb", "search"],
            5: ["accounting", "sneak"],
            6: ["german", "swim"],
            7: ["detection", "world_affairs"],
            8: ["pick_lock"],
            9: ["physics"],
            10: ["chemistry"],
            13: ["forging"],
        },
    },
    "cacciatore_di_cervelli": {
        "nome_m": T("Cacciatore di Cervelli", "Brain Hunter"), "nome_f": T("Cacciatrice di Cervelli", "Brain Hunter"),
        "razza": "mi_go",
        "luogo": T("Nave Madre della Forza di Spedizione Mi-Go", "Mothership of the Mi-Go Expeditionary Force"),
        "start_tag": "migo_mothership",
        "descrizione": T(
            "Giovane esploratore Mi-Go incaricato di trovare cervelli umani "
            "freschi per scopi sperimentali. Addestrato nel travestimento e "
            "nella chirurgia cerebrale.",
            "A young Mi-Go explorer charged with finding fresh human brains"
            " for experimental purposes. Trained in disguise and brain "
            "surgery.",
        ),
        "attributi": {"str": 2, "int": 3, "wis": 2, "dex": 2, "con": 2, "luck": 2, "cha": 2,
                      "primario": "int"},
        "skill_per_livello": {
            0: ["chinese", "dagger", "dodge", "english", "hand_to_hand", "recall", "yuggoth"],
            1: ["education", "spell_casting"],
            2: ["arabic"],
            3: ["japanese"],
            4: ["occult", "spear"],
            5: ["mask_self", "meditation"],
            6: ["astronomy", "scrolls"],
            7: ["ancient_history", "biology"],
            8: ["anthropology", "armor", "geology"],
            9: ["ancient_geography", "cure_light", "fast_healing"],
            10: ["staves", "wands"],
            12: ["bandage"],
            15: ["handgun"],
            25: ["sound_crystal"],
        },
    },
    "cadetto": {
        "nome_m": T("Cadetto", "Cadet"), "nome_f": T("Cadetta", "Cadet"),
        "razza": "human",
        "luogo": T("Universita' Miskatonic, Arkham", "Miskatonic University, Arkham"),
        "start_tag": "arkham_miskatonic",
        "descrizione": T(
            "Un giovane in addestramento per le forze armate o le forze "
            "dell'ordine. Skill fisiche senza trascurare l'educazione.",
            "A young person in training for the armed forces or law "
            "enforcement. Physical skills, without neglecting education.",
        ),
        "attributi": {"str": 3, "int": 2, "wis": 2, "dex": 2, "con": 3, "luck": 2, "cha": 2,
                      "primario": "con"},
        "skill_per_livello": {
            0: ["arkham", "dodge", "english", "hand_to_hand", "mace", "recall", "shield_block"],
            1: ["education", "parry", "streetwise"],
            3: ["search", "swim"],
            4: ["brawling", "kick"],
            5: ["climb", "dagger", "hide"],
            6: ["german", "sneak"],
            7: ["handgun", "trip"],
            8: ["martial_arts"],
            9: ["second_attack"],
            10: ["gun"],
            11: ["detection"],
            12: ["disarm"],
            13: ["enhanced_damage"],
            14: ["riding"],
        },
    },
    "cacciatore_di_molluschi": {
        "nome_m": T("Cacciatore di Molluschi", "Clam Hunter"), "nome_f": T("Cacciatrice di Molluschi", "Clam Hunter"),
        "razza": "deep_one",
        "luogo": T("Nido dei Profondi, Y'ha-nthlei", "Nest of the Deep Ones, Y'ha-nthlei"),
        "start_tag": "yhanthlei",
        "descrizione": T(
            "Giovane Profondo in addestramento per diventare un forte "
            "guerriero. Skill fisiche.",
            "A young Deep One in training to become a strong warrior. "
            "Physical skills.",
        ),
        "attributi": {"str": 3, "int": 1, "wis": 2, "dex": 2, "con": 3, "luck": 2, "cha": 1,
                      "primario": "str"},
        "skill_per_livello": {
            0: ["atlantean", "dagger", "dodge", "english", "hand_to_hand", "innsmouth", "recall", "swim"],
            1: ["education", "streetwise"],
            3: ["search", "spear"],
            4: ["brawling", "kick"],
            5: ["climb", "hide", "mace"],
            6: ["shield_block", "sneak"],
            7: ["parry", "sword"],
            8: ["martial_arts"],
            9: ["second_attack", "trip"],
            10: ["disarm"],
            12: ["enhanced_damage"],
            14: ["strong_grip"],
        },
    },
    "studentessa_conventuale": {
        "nome_m": T("Studente Conventuale", "Convent Undergraduate"), "nome_f": T("Studentessa Conventuale", "Convent Undergraduate"),
        "razza": "human",
        "luogo": T("Universita' Miskatonic, Arkham", "Miskatonic University, Arkham"),
        "start_tag": "arkham_miskatonic",
        "descrizione": T(
            "Giovane che studia alla Miskatonic University con un'educazione "
            "precedente ricevuta in convento. Skill oscure ed esoteriche.",
            "A young person studying at Miskatonic University after an "
            "earlier education received in a convent. Dark and esoteric "
            "skills.",
        ),
        "attributi": {"str": 2, "int": 2, "wis": 3, "dex": 2, "con": 3, "luck": 3, "cha": 1,
                      "primario": "wis"},
        "skill_per_livello": {
            0: ["arkham", "dodge", "english", "hand_to_hand", "mace", "recall"],
            1: ["education", "streetwise"],
            2: ["latin"],
            3: ["french", "german"],
            4: ["theology"],
            5: ["modern_history", "world_geography"],
            6: ["meditation", "old_english"],
            7: ["greek", "scrolls"],
            8: ["astronomy", "occult"],
            9: ["ancient_geography", "ancient_history"],
            10: ["staves", "wands"],
            15: ["debating"],
        },
    },
    "teppista": {
        "nome_m": T("Teppista", "Hoodlum"), "nome_f": T("Teppista", "Hoodlum"),
        "razza": "human",
        "luogo": T("Universita' Miskatonic, Arkham", "Miskatonic University, Arkham"),
        "start_tag": "arkham_miskatonic",
        "descrizione": T(
            "Giovane cresciuto per strada, tra bande e ambienti criminali. "
            "Buon background di skill fisiche.",
            "A young person raised on the streets, among gangs and criminal"
            " circles. A good background of physical skills.",
        ),
        "attributi": {"str": 3, "int": 1, "wis": 2, "dex": 3, "con": 3, "luck": 2, "cha": 1,
                      "primario": "str"},
        "skill_per_livello": {
            0: ["arkham", "dodge", "english", "hand_to_hand", "mace", "recall"],
            1: ["education", "streetwise"],
            2: ["climb", "haggle"],
            3: ["search", "swim"],
            4: ["dagger", "kick"],
            5: ["dirt_kicking", "hide", "steal"],
            6: ["german", "sneak"],
            7: ["backstab", "parry"],
            8: ["second_attack"],
            9: ["handgun"],
            10: ["circle"],
            15: ["strangle"],
        },
    },
    "iniziato": {
        "nome_m": T("Iniziato", "Initiate"), "nome_f": T("Iniziata", "Initiate"),
        "razza": "human",
        "luogo": T("Tempio di Ulthar, Dreamlands", "Temple of Ulthar, Dreamlands"),
        "start_tag": "ulthar_temple",
        "descrizione": T(
            "Giovane che studia le arti arcane nella citta' di Ulthar. "
            "Skill oscure ed esoteriche.",
            "A young person studying the arcane arts in the city of Ulthar."
            " Dark and esoteric skills.",
        ),
        "attributi": {"str": 2, "int": 3, "wis": 3, "dex": 2, "con": 1, "luck": 1, "cha": 2,
                      "primario": "wis"},
        "skill_per_livello": {
            0: ["dodge", "english", "hand_to_hand", "mace", "recall", "ulthar"],
            1: ["education", "streetwise"],
            2: ["latin"],
            3: ["french", "spanish"],
            4: ["spear", "theology"],
            5: ["greek", "meditation"],
            6: ["scrolls"],
            7: ["occult"],
            8: ["astronomy"],
            9: ["ancient_geography", "ancient_history"],
            10: ["staves", "wands"],
            15: ["debating"],
        },
    },
    "maghetto": {
        "nome_m": T("Maghetto", "Mageling"), "nome_f": T("Maghetta", "Mageling"),
        "razza": "zoog",
        "luogo": T("Villaggio degli Zoog, Bosco Incantato, Dreamlands", "Zoog Village, Enchanted Wood, Dreamlands"),
        "start_tag": "zoog_village",
        "descrizione": T(
            "Giovane Zoog che studia le arti arcane. Skill oscure ed "
            "esoteriche.",
            "A young Zoog studying the arcane arts. Dark and esoteric "
            "skills.",
        ),
        "attributi": {"str": 1, "int": 3, "wis": 2, "dex": 3, "con": 2, "luck": 4, "cha": 1,
                      "primario": "int"},
        "skill_per_livello": {
            0: ["cthonic", "dagger", "dodge", "dreamlands", "english", "hand_to_hand", "recall"],
            1: ["education", "streetwise"],
            2: ["latin"],
            3: ["spanish"],
            4: ["mace", "occult"],
            5: ["greek", "meditation"],
            6: ["climb", "scrolls"],
            7: ["hide", "theology"],
            8: ["astronomy", "detect_evil", "spell_casting"],
            9: ["ancient_geography", "ancient_history", "detect_good"],
            10: ["refresh", "staves", "wands"],
        },
    },
    "scienziato_migo": {
        # Audit del 15 dicembre 2026 (LIN-11a): Mi-Go, come nel resto del gioco
        "nome_m": T("Scienziato Mi-Go", "Mi-Go Scientist"), "nome_f": T("Scienziata Mi-Go", "Mi-Go Scientist"),
        "razza": "mi_go",
        "luogo": T("Struttura di Addestramento Primario, Yuggoth", "Primary Training Facility, Yuggoth"),
        "start_tag": "yuggoth_training",
        "descrizione": T(
            "Giovane Mi-Go che preferisce restare sul pianeta natale invece "
            "di cacciare cervelli nelle aree coloniali. Fornisce le basi per "
            "diventare chirurgo cerebrale.",
            "A young Mi-Go who prefers to stay on the home planet rather "
            "than hunt brains in the colonial areas. Provides the basis for"
            " becoming a brain surgeon.",
        ),
        "attributi": {"str": 1, "int": 4, "wis": 2, "dex": 2, "con": 1, "luck": 2, "cha": 3,
                      "primario": "int"},
        "skill_per_livello": {
            0: ["chinese", "dagger", "dodge", "english", "hand_to_hand", "recall", "yuggoth"],
            1: ["education", "spell_casting"],
            2: ["arabic"],
            3: ["japanese", "occult"],
            4: ["biology", "meditation"],
            5: ["cthonic", "dreaming"],
            6: ["astronomy", "scrolls"],
            7: ["ancient_history", "bandage", "bless"],
            8: ["anthropology", "geology"],
            9: ["ancient_geography", "cure_light", "music"],
            10: ["mask_self", "staves", "wands"],
            11: ["theology"],
            12: ["lore"],
            14: ["detect_magic"],
            15: ["mayan"],
            16: ["surgery"],
            18: ["sound_crystal"],
            20: ["shocking_grasp"],
        },
    },
    "scudiero": {
        "nome_m": T("Scudiero", "Squire"), "nome_f": T("Scudiera", "Squire"),
        "razza": "human",
        "luogo": T("Tempio di Ulthar, Dreamlands", "Temple of Ulthar, Dreamlands"),
        "start_tag": "ulthar_temple",
        "descrizione": T(
            "Giovane in addestramento per diventare un guerriero nella citta' "
            "di Ulthar. Skill fisiche.",
            "A young person in training to become a warrior in the city of "
            "Ulthar. Physical skills.",
        ),
        "attributi": {"str": 2, "int": 2, "wis": 2, "dex": 2, "con": 3, "luck": 1, "cha": 3,
                      "primario": "con"},
        "skill_per_livello": {
            0: ["dodge", "english", "hand_to_hand", "mace", "recall", "ulthar"],
            1: ["education", "shield_block", "streetwise"],
            2: ["swim"],
            3: ["dagger", "search"],
            4: ["kick", "martial_arts"],
            5: ["climb", "hide", "spear"],
            6: ["sneak", "spanish"],
            7: ["parry", "sword"],
            8: ["second_attack", "trip"],
            9: ["disarm"],
            10: ["enhanced_damage"],
            12: ["riding"],
            15: ["forging"],
            18: ["strong_grip"],
        },
    },
    "melma": {
        "nome_m": T("Melma", "Slime"), "nome_f": T("Melma", "Slime"),
        "razza": "shuggoth",
        "luogo": T("Nido dei Profondi, Y'ha-nthlei", "Nest of the Deep Ones, Y'ha-nthlei"),
        "start_tag": "yhanthlei",
        "descrizione": T(
            "Gli Shoggoth Melma sono ex servitori degli Old Ones divenuti "
            "indipendenti; inglobano vittime stordite per assorbirne skill "
            "e abilita'.",
            "Slime Shoggoths are former servants of the Old Ones who have "
            "become independent; they engulf stunned victims to absorb "
            "their skills and abilities.",
        ),
        "attributi": {"str": 3, "int": 2, "wis": 1, "dex": 2, "con": 4, "luck": 1, "cha": 1,
                      "primario": "con"},
        "skill_per_livello": {
            0: ["atlantean", "dodge", "english", "hand_to_hand", "recall"],
            3: ["trip"],
            4: ["bash"],
            5: ["fast_healing"],
            6: ["second_attack"],
            8: ["enhanced_damage"],
            10: ["crush"],
            12: ["disarm"],
            15: ["berserk"],
            17: ["martial_arts"],
            20: ["parry"],
            25: ["third_attack"],
            30: ["ultra_damage"],
            40: ["lethal_damage"],
            45: ["fourth_attack"],
            55: ["form_mastery"],
            70: ["black_belt"],
        },
    },
    "tentacolo_di_dagon": {
        "nome_m": T("Tentacolo di Dagon", "Tentacle of Dagon"), "nome_f": T("Tentacolo di Dagon", "Tentacle of Dagon"),
        "razza": "deep_one",
        "luogo": T("Nido dei Profondi, Y'ha-nthlei", "Nest of the Deep Ones, Y'ha-nthlei"),
        "start_tag": "yhanthlei",
        "descrizione": T(
            "Giovane Profondo che studia per diventare Sacerdote di Dagon.",
            "A young Deep One studying to become a Priest of Dagon.",
        ),
        "attributi": {"str": 2, "int": 2, "wis": 3, "dex": 2, "con": 3, "luck": 2, "cha": 2,
                      "primario": "wis"},
        "skill_per_livello": {
            0: ["atlantean", "dagger", "dodge", "english", "hand_to_hand", "innsmouth", "recall"],
            1: ["education", "streetwise"],
            2: ["latin"],
            3: ["german"],
            4: ["spear", "theology"],
            5: ["greek", "meditation"],
            6: ["scrolls"],
            7: ["occult"],
            8: ["astronomy"],
            9: ["ancient_geography", "ancient_history"],
            10: ["staves", "wands"],
            15: ["debating"],
        },
    },
    "universitario": {
        "nome_m": T("Universitario", "Undergraduate"), "nome_f": T("Universitaria", "Undergraduate"),
        "razza": "human",
        "luogo": T("Universita' Miskatonic, Arkham", "Miskatonic University, Arkham"),
        "start_tag": "arkham_miskatonic",
        "descrizione": T(
            "Giovane che studia alla Miskatonic University. Buon background "
            "generalista in svariate skill.",
            "A young person studying at Miskatonic University. A good all-"
            "round background in a variety of skills.",
        ),
        "attributi": {"str": 2, "int": 3, "wis": 2, "dex": 2, "con": 3, "luck": 2, "cha": 2,
                      "primario": "int"},
        "skill_per_livello": {
            0: ["arkham", "dagger", "dodge", "english", "german", "hand_to_hand", "recall"],
            1: ["education", "streetwise"],
            2: ["kick"],
            3: ["french"],
            4: ["modern_history", "world_geography"],
            5: ["italian", "spanish"],
            6: ["biology", "world_affairs"],
            7: ["chemistry", "physics", "rescue"],
            8: ["latin"],
            9: ["occult", "scrolls"],
            10: ["hide"],
            12: ["riding"],
            15: ["debating"],
        },
    },
    "monello": {
        "nome_m": T("Monello", "Urchin"), "nome_f": T("Monella", "Urchin"),
        "razza": "human",
        "luogo": T("Riformatorio Minorile, Dylath-Leen, Dreamlands", "Youth Reformatory, Dylath-Leen, Dreamlands"),
        "start_tag": "dylath_reformatory",
        "descrizione": T(
            "Giovane cresciuto per strada nella citta' onirica di "
            "Dylath-Leen, tra bande e criminalita'. Skill fisiche.",
            "A young person raised on the streets of the dream city of "
            "Dylath-Leen, among gangs and crime. Physical skills.",
        ),
        "attributi": {"str": 3, "int": 1, "wis": 1, "dex": 3, "con": 3, "luck": 2, "cha": 1,
                      "primario": "str"},
        "skill_per_livello": {
            0: ["english", "dagger", "dodge", "dylath", "hand_to_hand", "recall"],
            1: ["education", "streetwise"],
            2: ["climb", "haggle"],
            3: ["hide", "swim"],
            4: ["kick", "mace"],
            5: ["search", "steal"],
            6: ["sneak", "spanish"],
            7: ["parry", "spear"],
            8: ["backstab", "dirt_kicking"],
            9: ["second_attack"],
            10: ["circle"],
            12: ["detection"],
            14: ["gambling"],
            16: ["tame"],
            18: ["strangle"],
        },
    },
    "esploratore_yithiano": {
        "nome_m": T("Esploratore Yithiano", "Yithian Explorer"), "nome_f": T("Esploratrice Yithiana", "Yithian Explorer"),
        "razza": "yithian",
        "luogo": T("Grande Biblioteca Yithiana", "Great Library of the Yithians"),
        "start_tag": "yithian_library",
        "descrizione": T(
            "Membro della Grande Razza di Yith che aspira a scoprire i "
            "segreti dell'universo. Forte background scientifico. "
            "Professione con progressione molto lunga (fino al 60esimo "
            "livello).",
            "A member of the Great Race of Yith who aspires to discover the"
            " secrets of the universe. A strong scientific background. A "
            "profession with a very long progression (up to level 60).",
        ),
        "attributi": {"str": 2, "int": 3, "wis": 3, "dex": 2, "con": 1, "luck": 1, "cha": 2,
                      "primario": "wis"},
        "skill_per_livello": {
            0: ["dodge", "english", "hand_to_hand", "recall", "stygian"],
            1: ["arabic"],
            2: ["education"],
            3: ["chinese", "dagger", "japanese"],
            4: ["ancient_history"],
            5: ["occult"],
            6: ["astronomy", "latin"],
            7: ["spell_casting"],
            8: ["biology", "greek", "hebrew"],
            9: ["anthropology", "scrolls"],
            10: ["old_english"],
            11: ["geology"],
            12: ["meditation"],
            13: ["chemistry"],
            14: ["ancient_geography"],
            16: ["hieroglyphics"],
            17: ["physics"],
            18: ["german"],
            19: ["gaelic"],
            20: ["clairvoyance", "cthonic"],
            21: ["spanish"],
            23: ["world_geography"],
            25: ["french", "spear"],
            27: ["fast_healing"],
            29: ["italian"],
            30: ["parry"],
            33: ["modern_history"],
            36: ["world_affairs"],
            40: ["polish"],
            45: ["self_discipline"],
            50: ["romany"],
            60: ["teach"],
        },
    },
    "zefiro": {
        "nome_m": T("Zefiro", "Zephyr"), "nome_f": T("Zefiro", "Zephyr"),
        "razza": "zoog",
        "luogo": T("Villaggio degli Zoog, Bosco Incantato, Dreamlands", "Zoog Village, Enchanted Wood, Dreamlands"),
        "start_tag": "zoog_village",
        "descrizione": T(
            "Giovane Zoog che impara i modi delle selvagge foreste delle "
            "Dreamlands. Skill fisiche.",
            "A young Zoog learning the ways of the wild forests of the "
            "Dreamlands. Physical skills.",
        ),
        "attributi": {"str": 2, "int": 2, "wis": 2, "dex": 4, "con": 2, "luck": 3, "cha": 1,
                      "primario": "dex"},
        "skill_per_livello": {
            0: ["cthonic", "dagger", "dodge", "dreamlands", "english", "hand_to_hand", "recall"],
            1: ["education", "streetwise"],
            2: ["climb", "hide"],
            3: ["kick", "tracking"],
            4: ["martial_arts", "search", "steal"],
            5: ["mace", "swim"],
            6: ["parry", "sneak"],
            7: ["second_attack", "spanish"],
            8: ["spear"],
            9: ["dirt_kicking", "haggle"],
            10: ["backstab", "detection"],
            13: ["tame"],
            15: ["traps"],
            18: ["tailor"],
        },
    },
}


def nome_professione(prof_id, genere="m"):
    entry = NEWBIE_PROFESSIONS.get(prof_id)
    if not entry:
        return prof_id
    return entry["nome_f"] if genere == "f" else entry["nome_m"]


def skill_fino_al_livello(prof_id, livello):
    """Ritorna l'insieme di skill sbloccate dal livello 0 al `livello` incluso."""
    entry = NEWBIE_PROFESSIONS.get(prof_id)
    if not entry:
        return set()
    skills = set()
    for lvl, lista in entry["skill_per_livello"].items():
        if lvl <= livello:
            skills.update(lista)
    return skills
