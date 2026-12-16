"""
Registro incantesimi di CthulhuMUD ITA Redux.

Come per le professioni newbie (§Dossier Miskatonic, sezione 4): il sito
originale non documenta le formule esatte di successo/danno/guarigione di
nessun incantesimo - solo che il successo dipende da rating in Spell
Casting, rating nello skill specifico, salute e fattori ambientali. Le
percentuali/quantita' qui sono scelte di design esplicite (vedi
world/magic.py), facili da ritarare.

Ogni incantesimo richiede: la skill "spell_casting" (generica) + la skill
specifica con lo stesso id dell'incantesimo (entrambe in world/skills.py).

Fase G, quinta tornata: aggiunti 44 incantesimi emersi dagli alberi
Mage/Occult Master (world/professions_avanzate.py) durante la scansione
esaustiva del sito originale - descrizioni tradotte verbatim dalle
rispettive pagine helps/*.txt dove trovate (vedi research/site_corpus/),
altrimenti segnalate esplicitamente come scelta di design (pagina
originale vuota/non significativa: cancellation, dispel_magic,
elemental_shield). NON tutti hanno ancora un effetto meccanico
implementato in world/magic.py (es. invisibilita' vera, portali,
possessione NPC, evocazione famigli: sistemi di supporto che non
esistono ancora) - _esegui_effetto() gestisce il caso con un messaggio
di fallback onesto invece di fallire silenziosamente.

Fase K, quarta tornata: aggiunti altri 51 incantesimi emersi dalle
tabelle di livello delle 37 professioni avanzate completate in Fase K,
terza tornata (world/skills.py aveva gia' tutti questi ID come skill,
ma senza renderli lanciabili con CAST). Verificato pagina per pagina in
research/site_corpus/helps/: 47 hanno una pagina reale con "Syntax: CAST
'<NOME>' ..." che cita il nome ESATTO dell'ID (quindi genuinamente
lanciabili sotto quel nome); 4 ID che sembravano incantesimi a prima
vista (clerical_magic, dream_magic, elemental_combat, protective_magic)
si sono rivelati invece SKILL-prerequisito per una famiglia di
incantesimi con nomi DIVERSI (es. la pagina di "dream_magic" descrive
CAST TRANCE/TRUE DREAMING/RUDE AWAKENING/..., mai CAST 'DREAM MAGIC') -
lasciati fuori da questo registro in questa tornata (Fase K, ottava
tornata ha aggiunto i "fratelli" di dream_magic assieme a molte altre
famiglie, ma per una svista non ha controllato anche clerical_magic/
elemental_combat/protective_magic, corretto solo nella nona tornata -
vedi piu' sotto), coerenti con necromancy/natural_magic/way_of_nature,
allo stesso modo non ancora affrontate qui. 4 incantesimi (earthquake, heal, lesser_protection,
vision) sono un caso particolare: "heal" ha una pagina reale ma
condivisa con l'intera famiglia CURE LIGHT/SERIOUS/CRITICAL (testo
riusato correttamente); gli altri 3 non hanno alcuna pagina nel corpus
scansionato (un buco della scansione originale, come gia' capitato per
TWEAK/guides_beamage) - dichiarati esplicitamente come scelta di
design per analogia con incantesimi simili gia' esistenti. Come per la
tornata precedente, nessuno di questi 51 ha ancora un effetto meccanico
dedicato in world/magic.py - stesso fallback onesto.
"""

from world.lingua import T

SPELLS = {
    "cure_light": {
        "nome": T("Cura Leggera", "Cure Light"),
        "skill_richiesta": "cure_light",
        "costo_mana": 8,
        "bersaglio_richiesto": True,
        "descrizione": T("Un incantesimo di guarigione di base.", "A basic healing spell."),
    },
    "shocking_grasp": {
        "ostile": True,
        "nome": T("Presa Folgorante", "Shocking Grasp"),
        "skill_richiesta": "shocking_grasp",
        "costo_mana": 10,
        "bersaglio_richiesto": True,
        "descrizione": T("Scarica un fulmine attraverso il tocco, danneggiando il bersaglio.",
                         "Discharges a bolt of lightning through the caster's touch, damaging the target."),
    },
    "bless": {
        "nome": T("Benedizione", "Bless"),
        "skill_richiesta": "bless",
        "costo_mana": 6,
        "bersaglio_richiesto": True,
        "descrizione": T("Migliora temporaneamente la capacita' di colpire in combattimento.",
                         "Temporarily improves the ability to hit in combat."),
    },
    "detect_magic": {
        "nome": T("Rilevare la Magia", "Detect Magic"),
        "skill_richiesta": "detect_magic",
        "costo_mana": 5,
        "bersaglio_richiesto": False,
        "descrizione": T("Percepisce la presenza di magia nei dintorni.",
                         "Senses the presence of magic nearby."),
    },
    "mask_self": {
        "nome": T("Maschera di Se'", "Mask Self"),
        "skill_richiesta": "mask_self",
        "costo_mana": 6,
        "bersaglio_richiesto": False,
        "descrizione": T("Offusca il proprio aspetto con un'illusione (si lancia di nuovo per toglierla).",
                         "Veils the caster's appearance with an illusion (cast it again to remove it)."),
    },
    "clairvoyance": {
        "nome": T("Chiaroveggenza", "Clairvoyance"),
        "skill_richiesta": "clairvoyance",
        "costo_mana": 10,
        "bersaglio_richiesto": False,
        "richiede_testo": True,
        "descrizione": T("Vede a distanza in una direzione, senza spostarsi.",
                         "Sees into the distance in one direction, without moving."),
    },

    # --- Fase G, quinta tornata: 44 incantesimi da Mage/Occult Master ---
    "absorb_magic": {
        "nome": T("Assorbimento Magico", "Absorb Magic"), "skill_richiesta": "absorb_magic", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Concede protezione extra dagli attacchi magici, assorbendo e "
                         "dissipando parte degli incantesimi diretti contro il lanciatore.",
                         "Grants extra protection from magical attacks, absorbing and dispersing part of the "
                         "spells aimed at the caster."),
    },
    "blindness": {
        "ostile": True,
        "nome": T("Accecamento", "Blindness"), "skill_richiesta": "blindness", "costo_mana": 12,
        "bersaglio_richiesto": True,
        "descrizione": T("Rende il bersaglio incapace di vedere. Trattato come incantesimo d'attacco.",
                         "Leaves the target unable to see. Treated as an attack spell."),
    },
    "brand": {
        "nome": T("Marchiatura", "Brand"), "skill_richiesta": "brand", "costo_mana": 25,
        "bersaglio_richiesto": True,
        "descrizione": T("Imprime su un'arma non ancora marchiata un elemento scelto a caso "
                         "(Fiamma, Gelo, Acido o Fulmine), permanente se il tentativo riesce - "
                         "ma l'arma rischia di essere distrutta nel tentativo.",
                         "Imbues a weapon not yet branded with a randomly chosen element (Flame, Frost, Acid "
                         "or Lightning), permanently if the attempt succeeds - but the weapon may be "
                         "destroyed in the attempt."),
    },
    "burning_hands": {
        "ostile": True,
        "nome": T("Mani Ardenti", "Burning Hands"), "skill_richiesta": "burning_hands", "costo_mana": 12,
        "bersaglio_richiesto": True,
        "descrizione": T("Scaglia una vampata di fiamme dalle mani, infliggendo danno da fuoco.",
                         "Hurls a gout of flame from the caster's hands, dealing fire damage."),
    },
    "call_lightning": {
        "ostile": True,
        "nome": T("Richiamo del Fulmine", "Call Lightning"), "skill_richiesta": "call_lightning", "costo_mana": 20,
        "bersaglio_richiesto": False,
        "descrizione": T("Richiama un fulmine su ogni personaggio all'aperto nella stessa area "
                         "del lanciatore - funziona solo all'aperto, con il maltempo.",
                         "Calls a bolt of lightning down on every character outdoors in the caster's area - "
                         "it works only outdoors, in foul weather."),
    },
    "calm": {
        "nome": T("Calma", "Calm"), "skill_richiesta": "calm", "costo_mana": 10,
        "bersaglio_richiesto": False,
        "descrizione": T("Riduce paura e furia, puo' interrompere un combattimento e riduce "
                         "temporaneamente la capacita' di colpire e il danno.",
                         "Soothes fear and fury, can break up a fight, and temporarily lowers the ability to "
                         "hit and the damage dealt."),
    },
    "cancellation": {
        "nome": T("Cancellazione", "Cancellation"), "skill_richiesta": "cancellation", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Rimuove gli effetti magici attivi su un bersaglio (pagina originale "
                         "priva di dettagli: effetto qui scelto per analogia con Dissolvere la Magia).",
                         "Removes the magical effects active on a target (the original page gives no "
                         "details: the effect here was chosen by analogy with Dispel Magic)."),
    },
    "charm_person": {
        "ostile": True,
        "nome": T("Ammaliare", "Charm Person"), "skill_richiesta": "charm_person", "costo_mana": 18,
        "bersaglio_richiesto": True,
        "descrizione": T("Asservisce una vittima, che seguira' e obbedira' agli ordini del "
                         "lanciatore se l'incantesimo riesce. Solo creature non giocanti, al "
                         "massimo tre ammaliate alla volta.",
                         "Enslaves a victim, who will follow and obey the caster's orders if the spell "
                         "succeeds. Non-player creatures only, at most three entranced at a time."),
    },
    "continual_light": {
        "nome": T("Luce Continua", "Continual Light"), "skill_richiesta": "continual_light", "costo_mana": 8,
        "bersaglio_richiesto": False,
        "descrizione": T("Crea una sfera di luce arcana che non si spegne mai, fornendo "
                         "illuminazione indefinita.",
                         "Creates a sphere of arcane light that never goes out, giving light indefinitely."),
    },
    "create_food": {
        "nome": T("Creare Cibo", "Create Food"), "skill_richiesta": "create_food", "costo_mana": 10,
        "bersaglio_richiesto": False,
        "descrizione": T("Forma un fagotto di frutta e verdura commestibile dal nulla.",
                         "Forms a bundle of edible fruit and vegetables out of thin air."),
    },
    "create_spring": {
        "nome": T("Creare Sorgente", "Create Spring"), "skill_richiesta": "create_spring", "costo_mana": 12,
        "bersaglio_richiesto": False,
        "descrizione": T("Evoca una sorgente magica d'acqua scintillante, non permanente.",
                         "Calls forth a magical spring of sparkling water, not permanent."),
    },
    "detect_hidden": {
        "nome": T("Rilevare il Nascosto", "Detect Hidden"), "skill_richiesta": "detect_hidden", "costo_mana": 8,
        "bersaglio_richiesto": False,
        "descrizione": T("Permette di vedere oggetti e creature nascosti o occultati, di "
                         "livello pari o inferiore al lanciatore.",
                         "Lets the caster see hidden or concealed objects and creatures of the caster's "
                         "level or lower."),
    },
    "detect_invis": {
        "nome": T("Rilevare l'Invisibile", "Detect Invis"), "skill_richiesta": "detect_invis", "costo_mana": 8,
        "bersaglio_richiesto": False,
        "descrizione": T("Permette di vedere oggetti e creature invisibili, di livello pari o "
                         "inferiore al lanciatore.",
                         "Lets the caster see invisible objects and creatures of the caster's level or "
                         "lower."),
    },
    "dispel_magic": {
        "nome": T("Dissolvere la Magia", "Dispel Magic"), "skill_richiesta": "dispel_magic", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Rimuove gli effetti magici attivi su un bersaglio (pagina originale "
                         "priva di dettagli: effetto qui scelto per coerenza col nome).",
                         "Removes the magical effects active on a target (the original page gives no "
                         "details: the effect here was chosen to fit the name)."),
    },
    "elemental_shield": {
        "nome": T("Scudo Elementale", "Elemental Shield"), "skill_richiesta": "elemental_shield", "costo_mana": 18,
        "bersaglio_richiesto": False,
        "descrizione": T("Avvolge il lanciatore in una protezione contro un elemento (pagina "
                         "originale priva di dettagli: scelta di design in analogia con le "
                         "altre magie difensive elementali).",
                         "Wraps the caster in protection against an element (the original page gives no "
                         "details: a design choice by analogy with the other elemental defensive spells)."),
    },
    "enchant_armor": {
        "nome": T("Incantare Armatura", "Enchant Armor"), "skill_richiesta": "enchant_armor", "costo_mana": 20,
        # Audit pre-beta: non serve indicare un bersaglio - l'effetto agisce
        # sull'arma impugnata / sull'armatura indossata da chi lancia (vedi
        # world/magic.py). Dichiararlo obbligava a nominare un bersaglio che
        # veniva poi ignorato, e senza il quale il lancio era rifiutato.
        "bersaglio_richiesto": False,
        "descrizione": T("Potenzia un'armatura con magia protettiva: ogni lancio riuscito ne "
                         "alza il livello di 1 e ne migliora la classe armatura di 1-2 punti, ma "
                         "un tentativo fallito rischia di danneggiarla o distruggerla (il rischio "
                         "sale a ogni lancio riuscito successivo).",
                         "Strengthens a piece of armor with protective magic: each successful casting raises "
                         "its level by 1 and improves its armor class by 1-2 points, but a failed attempt "
                         "may damage or destroy it (the risk grows with each further successful casting)."),
    },
    "enchant_weapon": {
        "nome": T("Incantare Arma", "Enchant Weapon"), "skill_richiesta": "enchant_weapon", "costo_mana": 20,
        # Audit pre-beta: non serve indicare un bersaglio - l'effetto agisce
        # sull'arma impugnata / sull'armatura indossata da chi lancia (vedi
        # world/magic.py). Dichiararlo obbligava a nominare un bersaglio che
        # veniva poi ignorato, e senza il quale il lancio era rifiutato.
        "bersaglio_richiesto": False,
        "descrizione": T("Potenzia un'arma con magia: ogni lancio riuscito ne migliora colpire "
                         "e danno e ne alza il livello di 1; piu' lanci sono possibili sulla "
                         "stessa arma, ma il rischio di danneggiarla sale a ogni successo.",
                         "Strengthens a weapon with magic: each successful casting improves its hit and "
                         "damage bonuses and raises its level by 1; it can be cast several times on the same "
                         "weapon, but the risk of damaging it grows with each success."),
    },
    "faerie_fire": {
        "ostile": True,
        "nome": T("Fuoco Fatato", "Faerie Fire"), "skill_richiesta": "faerie_fire", "costo_mana": 10,
        "bersaglio_richiesto": True,
        "descrizione": T("Incantesimo d'attacco che alza la classe armatura della vittima (la "
                         "rende piu' facile da colpire) di 2 punti per livello del lanciatore.",
                         "An attack spell that raises the victim's armor class (making it easier to hit) by "
                         "2 points per caster level."),
    },
    "faerie_fog": {
        "nome": T("Nebbia Fatata", "Faerie Fog"), "skill_richiesta": "faerie_fog", "costo_mana": 10,
        "bersaglio_richiesto": False,
        "descrizione": T("Rivela personaggi e oggetti invisibili o nascosti nella stanza.",
                         "Reveals invisible or hidden characters and objects in the room."),
    },
    "fire_breath": {
        "ostile": True,
        "nome": T("Soffio di Fuoco", "Fire Breath"), "skill_richiesta": "fire_breath", "costo_mana": 22,
        "bersaglio_richiesto": True,
        "descrizione": T("Un potente soffio infuocato contro un bersaglio (parte della "
                         "famiglia 'Magie del Soffio': Acido/Fuoco/Gelo/Gas, ognuna piu' o meno "
                         "efficace contro immunita' naturali diverse).",
                         "A powerful fiery breath against a target (part of the 'Breath Magic' family: "
                         "Acid/Fire/Frost/Gas, each more or less effective against different natural "
                         "immunities)."),
    },
    "fireball": {
        "ostile": True,
        "nome": T("Palla di Fuoco", "Fireball"), "skill_richiesta": "fireball", "costo_mana": 25,
        "bersaglio_richiesto": True,
        "descrizione": T("Crea una grande sfera di fuoco lanciata contro il bersaglio: il danno "
                         "viene sia dall'impatto sia dal calore delle fiamme.",
                         "Creates a great sphere of fire hurled at the target: the damage comes both from "
                         "the impact and from the heat of the flames."),
    },
    "fly": {
        "nome": T("Volo", "Fly"), "skill_richiesta": "fly", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Permette di fluttuare in aria: il movimento diventa piu' facile e "
                         "meno faticoso, ma non si puo' volare sott'acqua.",
                         "Lets the target float in the air: moving becomes easier and less tiring, but one "
                         "cannot fly underwater."),
    },
    "frost_breath": {
        "ostile": True,
        "nome": T("Soffio Gelido", "Frost Breath"), "skill_richiesta": "frost_breath", "costo_mana": 22,
        "bersaglio_richiesto": True,
        "descrizione": T("Un potente soffio gelido contro un bersaglio (famiglia 'Magie del "
                         "Soffio', vedi Soffio di Fuoco).",
                         "A powerful freezing breath against a target ('Breath Magic' family, see Fire "
                         "Breath)."),
    },
    "greater_possession": {
        "ostile": True,
        "nome": T("Possessione Maggiore", "Greater Possession"), "skill_richiesta": "greater_possession", "costo_mana": 30,
        "bersaglio_richiesto": True,
        "descrizione": T("Come Possessione Minore, ma funziona anche su NPC piu' potenti: "
                         "sposta la mente del lanciatore nel corpo di un NPC, utilizzabile come "
                         "proprio finche' non torna con il comando RETURN o quel corpo muore.",
                         "Like Lesser Possession, but it works on more powerful NPCs too: it moves the "
                         "caster's mind into an NPC's body, to be used as one's own until the caster returns "
                         "with the RETURN command or that body dies."),
    },
    "harden_skin": {
        "nome": T("Pelle Indurita", "Harden Skin"), "skill_richiesta": "harden_skin", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Il primo di una serie di incantesimi difensivi (Pelle di Corteccia / "
                         "di Pietra / di Ferro / d'Acciaio) che induriscono la pelle del "
                         "lanciatore, rendendolo piu' resistente ai danni; ciascuno della serie "
                         "e' piu' difficile e costoso in mana del precedente.",
                         "The first of a series of defensive spells (Bark Skin / Stone Skin / Iron Skin / "
                         "Steel Skin) that harden the caster's skin, making the caster more resistant to "
                         "damage; each one in the series is harder to cast and costs more mana than the one "
                         "before."),
    },
    "haste": {
        "nome": T("Fretta", "Haste"), "skill_richiesta": "haste", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Aumenta temporaneamente la Destrezza del bersaglio, rendendolo piu' "
                         "rapido e agile in combattimento (l'opposto, Lentezza, la riduce).",
                         "Temporarily raises the target's Dexterity, making the target quicker and nimbler "
                         "in combat (its opposite, Slow, lowers it)."),
    },
    "identify": {
        "nome": T("Identificare", "Identify"), "skill_richiesta": "identify", "costo_mana": 12,
        "bersaglio_richiesto": True,
        "descrizione": T("Rivela le statistiche grezze di un oggetto, eventuali effetti "
                         "magici, flag speciali e le zone d'origine - le stesse informazioni "
                         "della skill Sapienza Arcana (LORE), ma dipende anche dal Lancio degli Incantesimi.",
                         "Reveals an object's raw statistics, any magical effects, special flags and areas "
                         "of origin - the same information as the Lore skill (LORE), but it also depends on "
                         "Spell Casting."),
    },
    "invis": {
        "nome": T("Invisibilita'", "Invis"), "skill_richiesta": "invis", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Rende invisibile il bersaglio; l'effetto svanisce entrando in "
                         "combattimento, e i personaggi di livello piu' alto possono comunque vederlo.",
                         "Turns the target invisible; the effect fades on entering combat, and higher-level "
                         "characters can still see the target."),
    },
    "lesser_possession": {
        "ostile": True,
        "nome": T("Possessione Minore", "Lesser Possession"), "skill_richiesta": "lesser_possession", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Sposta la mente del lanciatore nel corpo di un NPC debole, "
                         "utilizzabile come proprio; se il corpo posseduto muore la mente torna "
                         "incolume al proprio corpo (anche a comando, con RETURN).",
                         "Moves the caster's mind into the body of a weak NPC, to be used as one's own; if "
                         "the possessed body dies, the mind returns unharmed to its own body (also on "
                         "command, with RETURN)."),
    },
    "magic_missile": {
        "ostile": True,
        "nome": T("Missile Magico", "Magic Missile"), "skill_richiesta": "magic_missile", "costo_mana": 10,
        "bersaglio_richiesto": True,
        "descrizione": T("Scaglia numerosi proiettili di energia contro il bersaglio (versione "
                         "intermedia della famiglia Zap/Missile Magico/Zappatore Magico, in "
                         "ordine crescente di potenza).",
                         "Hurls a volley of energy bolts at the target (the middle step of the Zap/Magic "
                         "Missile/Magic Zapper family, in increasing order of power)."),
    },
    "mass_invis": {
        "nome": T("Invisibilita' di Massa", "Mass Invis"), "skill_richiesta": "mass_invis", "costo_mana": 30,
        "bersaglio_richiesto": False,
        "descrizione": T("Rende invisibile ogni personaggio nel gruppo del lanciatore, "
                         "lanciatore incluso.",
                         "Turns every character in the caster's group invisible, the caster included."),
    },
    "mute": {
        "ostile": True,
        "nome": T("Ammutolire", "Mute"), "skill_richiesta": "mute", "costo_mana": 12,
        "bersaglio_richiesto": True,
        "descrizione": T("Rende muta la vittima, impedendole di lanciare incantesimi con "
                         "componente verbale e di usare le comunicazioni IC finche' l'effetto non svanisce.",
                         "Strikes the victim mute, preventing spells with a verbal component and IC "
                         "communication until the effect fades."),
    },
    "negate_alignment": {
        "nome": T("Negare l'Allineamento", "Negate Alignment"), "skill_richiesta": "negate_alignment", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Rimuove le aure legate all'allineamento su un oggetto, permettendo "
                         "ad altri personaggi di usarlo.",
                         "Removes the alignment auras from an object, allowing other characters to use it."),
    },
    "pass_door": {
        "nome": T("Attraversare le Porte", "Pass Door"), "skill_richiesta": "pass_door", "costo_mana": 12,
        "bersaglio_richiesto": False,
        "descrizione": T("Permette al lanciatore di attraversare la maggior parte delle porte chiuse.",
                         "Lets the caster pass through most closed doors."),
    },
    "portal": {
        "nome": T("Portale", "Portal"), "skill_richiesta": "portal", "costo_mana": 25,
        "bersaglio_richiesto": False,
        "descrizione": T("Crea un varco arcano bidirezionale nello spazio, simile per funzione "
                         "all'incantesimo Gate ma piu' comodo per chi deve fare la spola tra due luoghi.",
                         "Creates a two-way arcane rift in space, similar in function to the Gate spell but "
                         "handier for those who must shuttle back and forth between two places."),
    },
    "remove_invis": {
        "nome": T("Rimuovere Invisibilita'", "Remove Invis"), "skill_richiesta": "remove_invis", "costo_mana": 10,
        "bersaglio_richiesto": True,
        "descrizione": T("Rimuove l'invisibilita' da un oggetto nell'inventario del lanciatore, "
                         "rendendolo di nuovo visibile a tutti.",
                         "Removes invisibility from an object in the caster's inventory, making it visible "
                         "to everyone again."),
    },
    "shield": {
        "nome": T("Scudo Magico", "Shield"), "skill_richiesta": "shield", "costo_mana": 20,
        "bersaglio_richiesto": False,
        "descrizione": T("Versione piu' potente di Scudo di Mana: avvolge il lanciatore in una "
                         "sfera di energia arcana che migliora la classe armatura e riduce il "
                         "danno subito (non si puo' avere entrambi gli scudi attivi insieme).",
                         "A more powerful version of Mana Shield: it wraps the caster in a sphere of arcane "
                         "energy that improves armor class and reduces the damage taken (the two shields "
                         "cannot be active at the same time)."),
    },
    "sleep": {
        "ostile": True,
        "nome": T("Sonno", "Sleep"), "skill_richiesta": "sleep", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Fa sprofondare il bersaglio in un sonno profondo, da cui puo' essere "
                         "molto difficile risvegliarlo.",
                         "Plunges the target into a deep sleep, from which it may be very hard to wake."),
    },
    "strength": {
        "nome": T("Forza (incantesimo)", "Strength (spell)"), "skill_richiesta": "strength", "costo_mana": 12,
        "bersaglio_richiesto": True,
        "descrizione": T("Aumenta temporaneamente la Forza del bersaglio.",
                         "Temporarily raises the target's Strength."),
    },
    "summon": {
        "ostile": True,
        "nome": T("Evocazione", "Summon"), "skill_richiesta": "summon", "costo_mana": 25,
        "bersaglio_richiesto": True,
        "descrizione": T("Trasporta un personaggio da un'altra stanza fino alla posizione del "
                         "lanciatore; e' molto difficile evocare un personaggio di livello "
                         "superiore, e alcune stanze non permettono di essere evocati ne' di evocare.",
                         "Brings a character from another room to the caster's location; it is very hard to "
                         "summon a higher-level character, and some rooms allow neither being summoned nor "
                         "summoning."),
    },
    "summon_familier": {
        "nome": T("Evocare Famiglio", "Summon Familier"), "skill_richiesta": "summon_familier", "costo_mana": 25,
        "bersaglio_richiesto": False,
        "descrizione": T("Richiama una creatura al servizio del lanciatore, completamente "
                         "obbediente ai suoi ordini; il tipo di creatura dipende dall'allineamento del lanciatore.",
                         "Calls forth a creature to serve the caster, completely obedient to the caster's "
                         "orders; the kind of creature depends on the caster's alignment."),
    },
    "ventriloquate": {
        "nome": T("Ventriloquio", "Ventriloquate"), "skill_richiesta": "ventriloquate", "costo_mana": 10,
        "bersaglio_richiesto": True,
        "richiede_testo": True,
        "descrizione": T("Getta la voce del lanciatore, facendo sembrare che sia stato un "
                         "altro personaggio a dire il messaggio specificato.",
                         "Throws the caster's voice, making it seem that another character spoke the given "
                         "message."),
    },
    "water_breathing": {
        "nome": T("Respirare in Acqua", "Water Breathing"), "skill_richiesta": "water_breathing", "costo_mana": 10,
        "bersaglio_richiesto": True,
        "descrizione": T("Permette a chi non e' nativo di ambienti acquatici di respirare "
                         "sott'acqua senza subire danni per mancanza d'ossigeno.",
                         "Lets those not native to aquatic surroundings breathe underwater without taking "
                         "damage from lack of air."),
    },
    "word_of_recall": {
        "nome": T("Parola di Richiamo", "Word of Recall"), "skill_richiesta": "word_of_recall", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Funziona insieme a Ancora Psichica o Ancora Materiale: una volta "
                         "ancorata una stanza, questo incantesimo trasporta il lanciatore li'.",
                         "Works together with Psychic Anchor or Material Anchor: once a room has been "
                         "anchored, this spell carries the caster there."),
    },
    "teleport": {
        "ostile": True,
        "nome": T("Teletrasporto", "Teleport"), "skill_richiesta": "teleport", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Trasporta il bersaglio in un luogo casuale del mondo: un modo "
                         "interessante, e potenzialmente letale, di esplorare. Mai nei luoghi "
                         "privati, nelle Dreamlands o nella Biblioteca Yithiana, dove si arriva "
                         "solo in altri modi.",
                         "Carries the target to a random place in the world: an interesting, and potentially "
                         "deadly, way to explore. Never to private places, the Dreamlands or the Yithian "
                         "Library, which are reached only in other ways."),
    },

    # --- Fase K, quarta tornata: 51 incantesimi dalle tabelle delle 37 professioni ---
    "acid_blast": {
        "ostile": True,
        "nome": T("Getto Acido", "Acid Blast"), "skill_richiesta": "acid_blast", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Scaglia un potente getto d'acido contro un nemico, causando gravi "
                         "ustioni chimiche e danno.",
                         "Hurls a powerful jet of acid at a foe, causing severe chemical burns and damage."),
    },
    "acid_breath": {
        "ostile": True,
        "nome": T("Soffio Acido", "Acid Breath"), "skill_richiesta": "acid_breath", "costo_mana": 22,
        "bersaglio_richiesto": True,
        "descrizione": T("Un potente soffio d'acido contro un bersaglio (famiglia 'Magie del "
                         "Soffio': Acido/Fuoco/Gelo/Gas/Fulmine, ognuna piu' o meno efficace "
                         "contro immunita' naturali diverse - vedi Soffio di Fuoco/Gelo/Gas).",
                         "A powerful acid breath against a target ('Breath Magic' family: "
                         "Acid/Fire/Frost/Gas/Lightning, each more or less effective against different "
                         "natural immunities - see Fire Breath/Frost Breath/Gas Breath)."),
    },
    "gas_breath": {
        "ostile": True,
        "nome": T("Soffio di Gas", "Gas Breath"), "skill_richiesta": "gas_breath", "costo_mana": 22,
        "bersaglio_richiesto": False,
        "descrizione": T("A differenza degli altri Soffi (mirati a un bersaglio), questo "
                         "colpisce chiunque nella stanza tranne il lanciatore.",
                         "Unlike the other Breaths (aimed at one target), this one strikes everyone in the "
                         "room except the caster."),
    },
    "lightning_breath": {
        "ostile": True,
        "nome": T("Soffio Fulminante", "Lightning Breath"), "skill_richiesta": "lightning_breath", "costo_mana": 22,
        "bersaglio_richiesto": True,
        "descrizione": T("Un potente soffio elettrico contro un bersaglio (famiglia 'Magie del "
                         "Soffio', vedi Soffio Acido/di Fuoco/Gelo/Gas).",
                         "A powerful electric breath against a target ('Breath Magic' family, see Acid "
                         "Breath/Fire Breath/Frost Breath/Gas Breath)."),
    },
    "age": {
        "ostile": True,
        "nome": T("Invecchiamento", "Age"), "skill_richiesta": "age", "costo_mana": 18,
        "bersaglio_richiesto": True,
        "descrizione": T("Aumenta l'eta' del bersaglio: dato che a CthulhuMUD si puo' morire "
                         "di vecchiaia, e' trattato come un incantesimo d'attacco vero e "
                         "proprio, e la vittima si difende.",
                         "Increases the target's age: since in CthulhuMUD one can die of old age, it is "
                         "treated as a true attack spell, and the victim fights back."),
    },
    "youth": {
        "nome": T("Giovinezza", "Youth"), "skill_richiesta": "youth", "costo_mana": 18,
        "bersaglio_richiesto": True,
        "descrizione": T("Riduce l'eta' del bersaglio: l'opposto di Invecchiamento.",
                         "Reduces the target's age: the opposite of Age."),
    },
    "aura": {
        "nome": T("Aura", "Aura"), "skill_richiesta": "aura", "costo_mana": 10,
        "bersaglio_richiesto": False,
        "descrizione": T("Circonda il lanciatore di un bagliore che riflette il proprio "
                         "allineamento attuale; puo' incutere paura in chi ha un allineamento "
                         "diverso dal proprio.",
                         "Surrounds the caster with a glow that reflects the caster's current alignment; it "
                         "can strike fear into those whose alignment differs."),
    },
    "cause_light": {
        "ostile": True,
        "nome": T("Causa Ferita Leggera", "Cause Light"), "skill_richiesta": "cause_light", "costo_mana": 10,
        "bersaglio_richiesto": True,
        "descrizione": T("Il piu' debole della famiglia Causa Ferita: un'esplosione di dolore "
                         "che danneggia gli organi interni della vittima dall'interno.",
                         "The weakest of the Cause Wounds family: a burst of pain that damages the victim's "
                         "internal organs from within."),
    },
    "cause_serious": {
        "ostile": True,
        "nome": T("Causa Ferita Grave", "Cause Serious"), "skill_richiesta": "cause_serious", "costo_mana": 16,
        "bersaglio_richiesto": True,
        "descrizione": T("Versione intermedia della famiglia Causa Ferita: piu' dolorosa di "
                         "Causa Ferita Leggera, ma anche piu' difficile da lanciare.",
                         "The middle step of the Cause Wounds family: more painful than Cause Light, but "
                         "also harder to cast."),
    },
    "cause_critical": {
        "ostile": True,
        "nome": T("Causa Ferita Critica", "Cause Critical"), "skill_richiesta": "cause_critical", "costo_mana": 22,
        "bersaglio_richiesto": True,
        "descrizione": T("Il piu' potente della famiglia Causa Ferita prima di Danno Divino: "
                         "gravi danni interni, molto difficile da lanciare con successo.",
                         "The most powerful of the Cause Wounds family before Harm: severe internal damage, "
                         "very hard to cast successfully."),
    },
    "harm": {
        "ostile": True,
        "nome": T("Danno Divino", "Harm"), "skill_richiesta": "harm", "costo_mana": 28,
        "bersaglio_richiesto": True,
        "descrizione": T("Il culmine della famiglia Causa Ferita (dopo Leggera/Grave/Critica): "
                         "la piu' potente e la piu' difficile da lanciare con successo.",
                         "The pinnacle of the Cause Wounds family (after Light/Serious/Critical): the most "
                         "powerful and the hardest to cast successfully."),
    },
    "chain_lightning": {
        "ostile": True,
        "nome": T("Fulmine a Catena", "Chain Lightning"), "skill_richiesta": "chain_lightning", "costo_mana": 25,
        "bersaglio_richiesto": False,
        "descrizione": T("Crea un fulmine che rimbalza per la stanza, colpendo ripetutamente "
                         "ogni presente (lanciatore incluso) finche' non esaurisce la carica.",
                         "Creates a bolt of lightning that bounces around the room, striking everyone "
                         "present (the caster included) again and again until its charge is spent."),
    },
    "chill_touch": {
        "ostile": True,
        "nome": T("Tocco Gelido", "Chill Touch"), "skill_richiesta": "chill_touch", "costo_mana": 14,
        "bersaglio_richiesto": True,
        "descrizione": T("Infligge danno alla vittima e ne riduce contemporaneamente la Forza "
                         "con un tocco gelido.",
                         "Damages the victim and at the same time saps the victim's Strength with an icy "
                         "touch."),
    },
    "colour_spray": {
        "ostile": True,
        "nome": T("Spruzzo Cromatico", "Colour Spray"), "skill_richiesta": "colour_spray", "costo_mana": 18,
        "bersaglio_richiesto": True,
        "descrizione": T("Spara vividi lampi di colore dalle dita del lanciatore, abbagliando "
                         "il nemico e infliggendo il tipo di danno elementale a cui e' piu' "
                         "vulnerabile.",
                         "Shoots vivid flashes of color from the caster's fingertips, dazzling the enemy and "
                         "dealing the type of elemental damage it is most vulnerable to."),
    },
    "control_weather": {
        "nome": T("Controllo del Tempo", "Control Weather"), "skill_richiesta": "control_weather", "costo_mana": 15,
        "bersaglio_richiesto": False, "richiede_testo": True,
        "descrizione": T("Altera le condizioni meteo attuali, rendendole MIGLIORI (sereno e "
                         "soleggiato) o PEGGIORI (nuvoloso e tempestoso) a seconda "
                         "dell'indicazione fornita.",
                         "Alters the current weather, making it BETTER (clear and sunny) or WORSE (cloudy "
                         "and stormy) as directed."),
    },
    "create_buffet": {
        "nome": T("Crea Banchetto", "Create Buffet"), "skill_richiesta": "create_buffet", "costo_mana": 18,
        "bersaglio_richiesto": False,
        "descrizione": T("Versione potenziata di Creare Cibo: forma numerosi fagotti di frutta "
                         "e verdura commestibile, tanti quanto piu' alta e' la skill del "
                         "lanciatore.",
                         "A stronger version of Create Food: forms many bundles of edible fruit and "
                         "vegetables, the more the higher the caster's skill."),
    },
    "create_water": {
        "nome": T("Crea Acqua", "Create Water"), "skill_richiesta": "create_water", "costo_mana": 8,
        "bersaglio_richiesto": True,
        "descrizione": T("Riempie un contenitore vuoto con acqua pura.",
                         "Fills an empty container with pure water."),
    },
    "cure_blindness": {
        "nome": T("Cura Cecita'", "Cure Blindness"), "skill_richiesta": "cure_blindness", "costo_mana": 14,
        "bersaglio_richiesto": True,
        "descrizione": T("Rimuove la cecita' da un personaggio, permettendogli di vedere di "
                         "nuovo.",
                         "Removes blindness from a character, letting the character see again."),
    },
    "cure_critical": {
        "nome": T("Cura Ferita Critica", "Cure Critical"), "skill_richiesta": "cure_critical", "costo_mana": 22,
        "bersaglio_richiesto": True,
        "descrizione": T("Il piu' potente dei classici incantesimi di guarigione prima di "
                         "Guarigione: ripristina grandi quantita' di punti ferita, ma costa "
                         "piu' mana e richiede piu' tempo di Cura Leggera/Grave.",
                         "The most powerful of the classic healing spells before Heal: it restores large "
                         "amounts of hit points, but costs more mana and takes longer than Cure "
                         "Light/Serious."),
    },
    "heal": {
        "nome": T("Guarigione", "Heal"), "skill_richiesta": "heal", "costo_mana": 28,
        "bersaglio_richiesto": True,
        "descrizione": T("Il culmine della famiglia Cura Leggera/Grave/Critica: ripristina la "
                         "maggior quantita' possibile di punti ferita tra questi incantesimi, "
                         "ma e' anche il piu' difficile da lanciare con successo.",
                         "The pinnacle of the Cure Light/Serious/Critical family: it restores the most hit "
                         "points of all these spells, but it is also the hardest to cast successfully."),
    },
    "cure_disease": {
        "nome": T("Cura Malattia", "Cure Disease"), "skill_richiesta": "cure_disease", "costo_mana": 16,
        "bersaglio_richiesto": True,
        "descrizione": T("Rimuove una malattia infettiva da un personaggio, guarendo gli "
                         "effetti debilitanti di un incantesimo come Peste.",
                         "Removes an infectious disease from a character, healing the crippling effects of a "
                         "spell such as Plague."),
    },
    "cure_poison": {
        "nome": T("Cura Veleno", "Cure Poison"), "skill_richiesta": "cure_poison", "costo_mana": 12,
        "bersaglio_richiesto": True,
        "descrizione": T("Guarisce un personaggio avvelenato, rimuovendone gli effetti "
                         "negativi.",
                         "Cures a poisoned character, removing the harmful effects."),
    },
    "cure_serious": {
        "nome": T("Cura Ferita Grave", "Cure Serious"), "skill_richiesta": "cure_serious", "costo_mana": 16,
        "bersaglio_richiesto": True,
        "descrizione": T("Versione intermedia della famiglia di guarigione: piu' efficace di "
                         "Cura Leggera, ma anche piu' difficile da lanciare.",
                         "The middle step of the healing family: more effective than Cure Light, but also "
                         "harder to cast."),
    },
    "curse": {
        "ostile": True,
        "nome": T("Maledizione", "Curse"), "skill_richiesta": "curse", "costo_mana": 18,
        "bersaglio_richiesto": True,
        "descrizione": T("Rende impura e indebolita l'anima della vittima, riducendone la "
                         "capacita' di colpire e la resistenza agli incantesimi.",
                         "Taints and weakens the victim's soul, lowering the victim's ability to hit and "
                         "resistance to spells."),
    },
    "demonfire": {
        "ostile": True,
        "nome": T("Fuoco Demoniaco", "Demonfire"), "skill_richiesta": "demonfire", "costo_mana": 25,
        "bersaglio_richiesto": True,
        "descrizione": T("Evoca un'orda di demoni dagli abissi infernali per infliggere gravi "
                         "danni al bersaglio.",
                         "Calls up a horde of demons from the infernal depths to deal grievous damage to the "
                         "target."),
    },
    "detect_poison": {
        "nome": T("Rileva Veleno", "Detect Poison"), "skill_richiesta": "detect_poison", "costo_mana": 6,
        "bersaglio_richiesto": False,
        "descrizione": T("Percepisce la presenza di veleno in cibo o bevande a portata di mano.",
                         "Senses the presence of poison in food or drink close at hand."),
    },
    "dispel_evil": {
        "ostile": True,
        "nome": T("Dissolvi Male", "Dispel Evil"), "skill_richiesta": "dispel_evil", "costo_mana": 18,
        "bersaglio_richiesto": True,
        "descrizione": T("Richiama la collera divina per infliggere danno a un nemico "
                         "malvagio (vedi anche Dissolvi Bene, la controparte).",
                         "Calls down divine wrath to damage an evil foe (see also Dispel Good, its "
                         "counterpart)."),
    },
    "dispel_good": {
        "ostile": True,
        "nome": T("Dissolvi Bene", "Dispel Good"), "skill_richiesta": "dispel_good", "costo_mana": 18,
        "bersaglio_richiesto": True,
        "descrizione": T("Richiama la collera divina per infliggere danno a un nemico "
                         "benevolo (vedi anche Dissolvi Male, la controparte).",
                         "Calls down divine wrath to damage a good foe (see also Dispel Evil, its "
                         "counterpart)."),
    },
    "earthquake": {
        "ostile": True,
        "nome": T("Terremoto", "Earthquake"), "skill_richiesta": "earthquake", "costo_mana": 28,
        "bersaglio_richiesto": False,
        "descrizione": T("Scuote violentemente il terreno sotto ogni presente nella stanza, "
                         "lanciatore escluso, infliggendo danno da impatto a tutti (pagina "
                         "originale assente dal corpus scansionato: effetto scelto per "
                         "analogia con Fulmine a Catena/Richiamo del Fulmine, altri incantesimi "
                         "d'area gia' documentati).",
                         "Violently shakes the ground beneath everyone in the room, the caster excepted, "
                         "dealing bash damage to all (original page missing from the scanned corpus: effect "
                         "chosen by analogy with Chain Lightning/Call Lightning, other area spells already "
                         "documented)."),
    },
    "energy_drain": {
        "ostile": True,
        "nome": T("Drenaggio d'Energia", "Energy Drain"), "skill_richiesta": "energy_drain", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Assorbe esperienza, mana e movimento dal bersaglio.",
                         "Drains experience, mana and movement from the target."),
    },
    "gate": {
        "nome": T("Varco Dimensionale", "Gate"), "skill_richiesta": "gate", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Trasporta istantaneamente il lanciatore nella stessa stanza di un "
                         "personaggio bersaglio (alcune stanze private o Immortali non sono "
                         "raggiungibili in questo modo).",
                         "Instantly carries the caster into the same room as a target character (some "
                         "private or Immortal rooms cannot be reached this way)."),
    },
    "holy_word": {
        "nome": T("Parola Sacra", "Holy Word"), "skill_richiesta": "holy_word", "costo_mana": 28,
        "bersaglio_richiesto": False,
        "descrizione": T("Evoca un potente angelo che combatte al fianco del lanciatore contro "
                         "un nemico malvagio.",
                         "Calls forth a mighty angel that fights at the caster's side against an evil foe."),
    },
    "know_alignment": {
        "nome": T("Percepisci Allineamento", "Know Alignment"), "skill_richiesta": "know_alignment", "costo_mana": 8,
        "bersaglio_richiesto": True,
        "descrizione": T("Rivela l'allineamento attuale del bersaglio.",
                         "Reveals the target's current alignment."),
    },
    "lesser_protection": {
        "nome": T("Protezione Minore", "Lesser Protection"), "skill_richiesta": "lesser_protection", "costo_mana": 10,
        "bersaglio_richiesto": False,
        "descrizione": T("Una difesa magica di base, precedente e piu' economica di Globo di "
                         "Protezione/Santuario (pagina originale assente dal corpus "
                         "scansionato: effetto scelto per analogia con la serie Pelle "
                         "Indurita, altri incantesimi difensivi 'a gradini' gia' documentati).",
                         "A basic magical defense, earlier and cheaper than Globe of Protection/Sanctuary "
                         "(original page missing from the scanned corpus: effect chosen by analogy with the "
                         "Harden Skin series, other 'stepped' defensive spells already documented)."),
    },
    "lightning_bolt": {
        "ostile": True,
        "nome": T("Fulmine", "Lightning Bolt"), "skill_richiesta": "lightning_bolt", "costo_mana": 18,
        "bersaglio_richiesto": True,
        "descrizione": T("Scaglia un fulmine crepitante contro il bersaglio.",
                         "Hurls a crackling bolt of lightning at the target."),
    },
    "locate_object": {
        "nome": T("Localizza Oggetto", "Locate Object"), "skill_richiesta": "locate_object", "costo_mana": 12,
        # Audit pre-beta: dichiarava "bersaglio_richiesto" ed era quindi
        # ROTTO. L'effetto cerca per NOME nel mondo intero (world/magic.py),
        # ma il comando CAST valorizza "testo" solo per gli incantesimi con
        # richiede_testo: qui restava None e la ricerca nel database falliva
        # con "Cannot use None as a query value" a ogni lancio. Per giunta
        # obbligava a indicare un bersaglio presente nella stanza, cioe' un
        # oggetto che per definizione non c'e' bisogno di localizzare.
        "bersaglio_richiesto": False, "richiede_testo": True,
        "descrizione": T("Rivela la posizione di tutti gli oggetti che corrispondono al nome "
                         "specificato, ovunque nel mondo (non specifica se sono trasportati da "
                         "qualcuno, e alcuni oggetti sono invisibili a questo incantesimo).",
                         "Reveals the location of every object matching the given name, anywhere in the "
                         "world (it does not say whether someone is carrying them, and some objects are "
                         "hidden from this spell)."),
    },
    "magefire": {
        "ostile": True,
        "nome": T("Fuoco Arcano", "Magefire"), "skill_richiesta": "magefire", "costo_mana": 25,
        "bersaglio_richiesto": True,
        "descrizione": T("Scaglia una o piu' scariche di energia arcana, ciascuna capace di "
                         "rimuovere le protezioni magiche attive sul bersaglio.",
                         "Hurls one or more bolts of arcane energy, each capable of stripping away the "
                         "magical protections active on the target."),
    },
    "mass_healing": {
        "nome": T("Guarigione di Massa", "Mass Healing"), "skill_richiesta": "mass_healing", "costo_mana": 30,
        "bersaglio_richiesto": False,
        "descrizione": T("Invia energia curativa che guarisce tutti gli alleati e amici del "
                         "lanciatore in una vasta area.",
                         "Sends out healing energy that heals all of the caster's allies and friends over a "
                         "wide area."),
    },
    "plague": {
        "ostile": True,
        "nome": T("Peste", "Plague"), "skill_richiesta": "plague", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Infetta la vittima con una malattia altamente contagiosa: riduce le "
                         "sue capacita' di combattimento e rischia di diffondersi ad altri.",
                         "Infects the victim with a highly contagious disease: it weakens the victim's "
                         "fighting ability and may spread to others."),
    },
    "poison": {
        "ostile": True,
        "nome": T("Veleno (incantesimo)", "Poison (spell)"), "skill_richiesta": "poison", "costo_mana": 12,
        "bersaglio_richiesto": True,
        "descrizione": T("Indebolisce la vittima e ne riduce le capacita' di combattimento "
                         "infliggendole il veleno.",
                         "Weakens the victim and lowers the victim's fighting ability by inflicting poison."),
    },
    "protection_evil": {
        "nome": T("Protezione dal Male", "Protection Evil"), "skill_richiesta": "protection_evil", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Protegge il lanciatore dagli attacchi di nemici malvagi, riducendo "
                         "di un quarto il danno subito da quell'allineamento (vedi anche "
                         "Protezione dal Bene, la controparte).",
                         "Protects the caster from the attacks of evil foes, reducing the damage taken from "
                         "that alignment by a quarter (see also Protection Good, its counterpart)."),
    },
    "protection_good": {
        "nome": T("Protezione dal Bene", "Protection Good"), "skill_richiesta": "protection_good", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Protegge il lanciatore dagli attacchi di nemici benevoli, riducendo "
                         "di un quarto il danno subito da quell'allineamento (vedi anche "
                         "Protezione dal Male, la controparte).",
                         "Protects the caster from the attacks of good foes, reducing the damage taken from "
                         "that alignment by a quarter (see also Protection Evil, its counterpart)."),
    },
    "psychic_anchor": {
        "nome": T("Ancora Psichica", "Psychic Anchor"), "skill_richiesta": "psychic_anchor", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Lascia parte dell'essenza psichica del lanciatore in una stanza, "
                         "creando un'ancora a cui tornare con Parola di Richiamo (le stanze "
                         "private non si possono ancorare; l'ancora si spezza alla morte, alla "
                         "disconnessione o non appena viene usata).",
                         "Leaves part of the caster's psychic essence in a room, creating an anchor to "
                         "return to with Word of Recall (private rooms cannot be anchored; the anchor breaks "
                         "on death, on disconnection, or as soon as it is used)."),
    },
    "regeneration": {
        "nome": T("Rigenerazione", "Regeneration"), "skill_richiesta": "regeneration", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Aumenta la velocita' di guarigione naturale del bersaglio per tutta "
                         "la durata dell'incantesimo.",
                         "Speeds up the target's natural healing for the duration of the spell."),
    },
    "remove_curse": {
        "nome": T("Rimuovi Maledizione", "Remove Curse"), "skill_richiesta": "remove_curse", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Rimuove una maledizione attiva su un personaggio.",
                         "Removes an active curse from a character."),
    },
    "remove_fear": {
        "nome": T("Rimuovi Paura", "Remove Fear"), "skill_richiesta": "remove_fear", "costo_mana": 12,
        "bersaglio_richiesto": True,
        "descrizione": T("Annulla gli effetti dell'incantesimo Paura su un personaggio, che "
                         "altrimenti fuggirebbe (o resterebbe incapace di attaccare) finche' "
                         "l'effetto non svanisce da solo.",
                         "Cancels the effects of the Fear spell on a character, who would otherwise flee (or "
                         "be left unable to attack) until the effect wore off on its own."),
    },
    "vision": {
        "nome": T("Visione", "Vision"), "skill_richiesta": "vision", "costo_mana": 12,
        "bersaglio_richiesto": False,
        "descrizione": T("Concede al lanciatore un breve scorcio, sfocato ma reale, di un "
                         "luogo lontano (pagina originale assente dal corpus scansionato: "
                         "effetto scelto per analogia con Chiaroveggenza/Scrutare, altri "
                         "incantesimi di percezione a distanza gia' documentati).",
                         "Grants the caster a brief glimpse, blurred but real, of a distant place (original "
                         "page missing from the scanned corpus: effect chosen by analogy with "
                         "Clairvoyance/Scrying, other far-seeing spells already documented)."),
    },
    "weaken": {
        "ostile": True,
        "nome": T("Indebolisci", "Weaken"), "skill_richiesta": "weaken", "costo_mana": 14,
        "bersaglio_richiesto": True,
        "descrizione": T("Riduce temporaneamente la Forza del bersaglio, indebolendone le "
                         "capacita' offensive in combattimento.",
                         "Temporarily lowers the target's Strength, weakening the target's offense in "
                         "combat."),
    },
    "frenzy": {
        "nome": T("Frenesia", "Frenzy"), "skill_richiesta": "frenzy", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Manda il bersaglio in una furia insana durante il combattimento: "
                         "effetti simili a Furia Berserk, con un grande incremento delle "
                         "capacita' di combattimento e resistenza alla magia, ma anche "
                         "incapacita' di ritirarsi anche quando in fin di vita.",
                         "Drives the target into an insane fury during combat: effects similar to Berserk, "
                         "with a great boost to fighting ability and resistance to magic, but also an "
                         "inability to retreat even when near death."),
    },
    "create_potion": {
        "nome": T("Crea Pozione", "Create Potion"), "skill_richiesta": "create_potion", "costo_mana": 20,
        "bersaglio_richiesto": False,
        "descrizione": T("Mescola erbe e ingredienti nella speranza di ottenere qualcosa di "
                         "utile: crea una pozione magica casuale con effetti casuali, senza "
                         "possibilita' di scegliere quali. La pozione racchiude uno degli "
                         "incantesimi non ostili che conosci, e lo libera su chi la beve (DRINK).",
                         "Mixes herbs and ingredients in the hope of brewing something useful: creates a "
                         "random magical potion with random effects, with no way to choose which. The potion "
                         "holds one of the non-hostile spells you know, and releases it on whoever drinks it "
                         "(DRINK)."),
    },
    "vocalize": {
        "nome": T("Vocalizzo", "Vocalize"), "skill_richiesta": "vocalize", "costo_mana": 10,
        "bersaglio_richiesto": True,
        "descrizione": T("Permette al bersaglio di lanciare incantesimi senza componente "
                         "verbale: anche se reso muto, potra' continuare a lanciarli finche' "
                         "possiede anche questo effetto.",
                         "Lets the target cast spells without a verbal component: even if struck mute, the "
                         "target can keep casting them as long as this effect lasts too."),
    },

    # --- Fase K, settima tornata: i "dieci sotto-incantesimi" citati dalla
    # descrizione stessa della skill Controllo del Corpo (world/skills.py) -
    # ognuna delle rispettive pagine helps/*.txt conferma "requires the BODY
    # CONTROL skill" verbatim, quindi condividono tutti lo stesso
    # skill_richiesta invece di avere ciascuno una skill dedicata.
    "asceticism": {
        "nome": T("Ascetismo", "Asceticism"), "skill_richiesta": "body_control", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Sospende temporaneamente il bisogno di cibo e acqua del lanciatore, "
                         "che non soffrira' gli effetti di fame o sete per la durata dell'effetto.",
                         "Temporarily suspends the caster's need for food and water: the caster will not "
                         "suffer from hunger or thirst for the duration of the effect."),
    },
    "burden_of_blubber": {
        "ostile": True,
        "nome": T("Fardello di Ciccia", "Burden of Blubber"), "skill_richiesta": "body_control", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Fa ingrassare immediatamente il bersaglio, infliggendogli una serie "
                         "di effetti negativi tipici dell'obesita'.",
                         "Makes the target instantly fat, inflicting a series of harmful effects typical of "
                         "obesity."),
    },
    "burning_thirst": {
        "ostile": True,
        "nome": T("Sete Ardente", "Burning Thirst"), "skill_richiesta": "body_control", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Estrae gran parte dell'umidita' dal corpo della vittima, "
                         "disidratandola e infliggendole una sete terribile.",
                         "Draws most of the moisture out of the victim's body, dehydrating the victim and "
                         "inflicting a terrible thirst."),
    },
    "change_size": {
        "nome": T("Cambia Taglia", "Change Size"), "skill_richiesta": "body_control", "costo_mana": 12,
        "bersaglio_richiesto": False, "richiede_testo": True,
        "descrizione": T("Permette al lanciatore di aumentare o diminuire la taglia del "
                         "proprio corpo fisico.",
                         "Lets the caster increase or decrease the size of the caster's physical body."),
    },
    "free_grog": {
        "ostile": True,
        "nome": T("Grog Libero", "Free Grog"), "skill_richiesta": "body_control", "costo_mana": 12,
        "bersaglio_richiesto": True,
        "descrizione": T("Rende immediatamente ubriaco il bersaglio.", "Makes the target instantly drunk."),
    },
    "ghastly_sobriety": {
        "ostile": True,
        "nome": T("Sobrieta' Spettrale", "Ghastly Sobriety"), "skill_richiesta": "body_control", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Rimuove immediatamente ogni alcol dal sangue e dal cervello del "
                         "bersaglio, annullando all'istante gli effetti dell'ubriachezza - "
                         "lasciandolo pero' con un violento mal di testa.",
                         "Instantly removes all alcohol from the target's blood and brain, ending the "
                         "effects of drunkenness at once - but leaving a violent headache behind."),
    },
    "gnawing_hunger": {
        "ostile": True,
        "nome": T("Fame Rodente", "Gnawing Hunger"), "skill_richiesta": "body_control", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Infligge al bersaglio una fame potente e feroce, causandogli grave "
                         "debolezza e altri effetti negativi.",
                         "Afflicts the target with a powerful, ravenous hunger, causing severe weakness and "
                         "other harmful effects."),
    },
    "hallucinate": {
        "ostile": True,
        "nome": T("Allucina", "Hallucinate"), "skill_richiesta": "body_control", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Confonde gravemente la mente del bersaglio, dando vita a figmenti "
                         "della sua immaginazione con la magia arcana: le allucinazioni possono "
                         "essere pericolose sia per lui sia per chiunque gli sia vicino.",
                         "Badly confuses the target's mind, giving life to figments of the target's "
                         "imagination through arcane magic: the hallucinations can be dangerous both to the "
                         "target and to anyone nearby."),
    },
    "relax": {
        "nome": T("Rilassati", "Relax"), "skill_richiesta": "body_control", "costo_mana": 12,
        "bersaglio_richiesto": True,
        "descrizione": T("Aumenta la resistenza del bersaglio alla perdita di sanity.",
                         "Increases the target's resistance to sanity loss."),
    },
    "slender_lines": {
        "nome": T("Linee Snelle", "Slender Lines"), "skill_richiesta": "body_control", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Rimuove una grande quantita' di grasso dal bersaglio, curandone "
                         "l'obesita' e rimuovendone gli effetti negativi.",
                         "Removes a great deal of fat from the target, curing obesity and removing its "
                         "harmful effects."),
    },

    # --- Fase K, ottava tornata: i "fratelli" delle famiglie di
    # incantesimi Necromanzia/Magia Divina/Magia Onirica/Magia Mentale/
    # Via della Natura/Via del Duellante/Taumaturgia/Magia degli Antichi -
    # confermati dalla fonte come skill-prerequisito condiviso (stesso
    # pattern gia' visto per Controllo del Corpo), scoperti durante
    # quella tornata ma non ancora costruiti. Magia Naturale (Natural
    # Magic) resta l'unica esclusa: la sua stessa pagina in
    # world/skills.py conferma "non collegata direttamente a una skill
    # specifica" - nessun incantesimo la richiede.

    # -- Necromanzia (10) --
    "animate_dead": {
        "nome": T("Anima Morto", "Animate Dead"), "skill_richiesta": "necromancy", "costo_mana": 25,
        "bersaglio_richiesto": True,
        "descrizione": T("Rianima un cadavere, creando uno zombie senz'anima e totalmente "
                         "obbediente al lanciatore.",
                         "Reanimates a corpse, creating a soulless zombie wholly obedient to the caster."),
    },
    "lich": {
        "nome": T("Lich", "Lich"), "skill_richiesta": "necromancy", "costo_mana": 40,
        "bersaglio_richiesto": False,
        "descrizione": T("Trasformerebbe permanentemente il lanciatore in un Lich non-morto. "
                         "La fonte stessa segnala questo incantesimo come DISABILITATO "
                         "(\"NOTE: This spell is currently disabled\") - diventare un Lich "
                         "resta possibile solo tramite il comando SUBRACE riservato allo "
                         "staff (vedi world/sottorazze.py), mai lanciando questo incantesimo.",
                         "Would permanently transform the caster into an undead Lich. The source itself "
                         "marks this spell as DISABLED (\"NOTE: This spell is currently disabled\") - "
                         "becoming a Lich is possible only through the staff-only SUBRACE command (see "
                         "world/sottorazze.py), never by casting this spell."),
    },
    "darkness": {
        "ostile": True,
        "nome": T("Oscurita'", "Darkness"), "skill_richiesta": "necromancy", "costo_mana": 18,
        "bersaglio_richiesto": False,
        "descrizione": T("Riempie l'intera stanza di un'ondata magica di oscurita' per "
                         "30 secondi: chi vi si trova non riesce piu' a vedere la stanza "
                         "(LOOK), a meno di avere con se' una fonte di luce accesa o "
                         "l'incantesimo Infravisione (vedi world/illuminazione.py).",
                         "Fills the whole room with a magical wave of darkness for 30 seconds: those inside "
                         "can no longer see the room (LOOK), unless they carry a lit light source or have "
                         "the Infravision spell (see world/illuminazione.py)."),
    },
    "mummify": {
        "nome": T("Mummifica", "Mummify"), "skill_richiesta": "necromancy", "costo_mana": 25,
        "bersaglio_richiesto": True,
        "descrizione": T("Rianima un cadavere, creando una mummia senz'anima e totalmente "
                         "obbediente al lanciatore.",
                         "Reanimates a corpse, creating a soulless mummy wholly obedient to the caster."),
    },
    "desecrate": {
        "ostile": True,
        "nome": T("Profana", "Desecrate"), "skill_richiesta": "necromancy", "costo_mana": 20,
        "bersaglio_richiesto": False,
        "descrizione": T("Riempie l'intera stanza di un'aura malvagia, trasformandola "
                         "temporaneamente in terra sconsacrata: i personaggi di allineamento "
                         "buono presenti subiscono danno per il solo fatto di trovarcisi.",
                         "Fills the whole room with an evil aura, temporarily turning it into unhallowed "
                         "ground: good-aligned characters present take damage merely for being there."),
    },
    "soul_blade": {
        "nome": T("Lama dell'Anima", "Soul Blade"), "skill_richiesta": "necromancy", "costo_mana": 22,
        "bersaglio_richiesto": False,
        "descrizione": T("Crea una spada magica incantata, forgiata dalla stessa anima "
                         "del lanciatore.",
                         "Creates an enchanted magical sword, forged from the caster's very soul."),
    },
    "doppelganger": {
        "nome": T("Sosia", "Doppelganger"), "skill_richiesta": "necromancy", "costo_mana": 25,
        "bersaglio_richiesto": False,
        "descrizione": T("Crea una replica non-morta del lanciatore, utilizzabile come "
                         "un famiglio al suo fianco.",
                         "Creates an undead replica of the caster, to be used like a familiar at the "
                         "caster's side."),
    },
    "spring_of_blood": {
        "nome": T("Sorgente di Sangue", "Spring of Blood"), "skill_richiesta": "necromancy", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Evoca una fontana magica di sangue fresco. Non e' permanente: "
                         "col tempo si prosciughera' e sparira'.",
                         "Calls forth a magical fountain of fresh blood. It is not permanent: in time it "
                         "will dry up and vanish."),
    },
    "fist_of_azathoth": {
        "ostile": True,
        "nome": T("Pugno di Azathoth", "Fist of Azathoth"), "skill_richiesta": "necromancy", "costo_mana": 40,
        "bersaglio_richiesto": True,
        "descrizione": T("Un potente incantesimo d'attacco capace di uccidere istantaneamente "
                         "il bersaglio. Anche quando non uccide, infligge comunque un danno "
                         "considerevole.",
                         "A powerful attack spell capable of killing the target outright. Even when it does "
                         "not kill, it still deals considerable damage."),
    },
    "unrest": {
        "ostile": True,
        "nome": T("Inquietudine", "Unrest"), "skill_richiesta": "necromancy", "costo_mana": 22,
        "bersaglio_richiesto": False,
        "descrizione": T("Diffonde un'aura malvagia nell'area, aumentando la probabilita' "
                         "che i cadaveri presenti si rianimino spontaneamente in mostri "
                         "non-morti. L'effetto non e' permanente e svanira' col tempo.",
                         "Spreads an evil aura through the area, making it more likely that the corpses "
                         "there rise of their own accord as undead monsters. The effect is not permanent and "
                         "will fade in time."),
    },

    # -- Magia Divina (3 di 9 - le altre 6 non hanno lasciato traccia nel
    # corpus scaricato, stesso tipo di buco gia' incontrato piu' volte in
    # questa sessione: TWEAK, guides_beamage, alcuni incantesimi minori) --
    "mortalize": {
        "ostile": True,
        "nome": T("Mortalizza", "Mortalize"), "skill_richiesta": "divine_magic", "costo_mana": 35,
        "bersaglio_richiesto": True,
        # Audit del 15 dicembre 2026 (LIN-11f): lo staff e' «Immortale», non «Antico» (si confonde coi Grandi Antichi)
        "descrizione": T("Rimuove la natura divina e invulnerabile di un Immortale (staff). "
                         "Anche se e' davvero possibile uccidere un Immortale dopo questo "
                         "incantesimo, sarebbe bene riflettere a lungo sulle possibili "
                         "conseguenze prima di tentarlo.",
                         "Strips an Immortal (staff) of their divine, invulnerable nature. While an Immortal "
                         "can truly be killed after this spell, one would do well to think long and hard "
                         "about the possible consequences before trying."),
    },
    "summon_old": {
        "ostile": True,
        "nome": T("Evoca Antico", "Summon Old"), "skill_richiesta": "divine_magic", "costo_mana": 30,
        "bersaglio_richiesto": True,
        # Audit del 15 dicembre 2026 (LIN-11f): «Immortale», come sopra
        "descrizione": T("Teletrasporta un Immortale (staff) specifico nella posizione attuale "
                         "del lanciatore. Conviene pensarci bene prima di spostare un Immortale "
                         "per motivi personali.",
                         "Teleports a specific Immortal (staff) to the caster's current location. Think it "
                         "over carefully before moving an Immortal around for personal reasons."),
    },
    "soul_guard": {
        "nome": T("Guardia dell'Anima", "Soul Guard"), "skill_richiesta": "divine_magic", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Protegge l'anima del bersaglio dagli effetti delle proprie azioni: "
                         "il suo allineamento non verra' influenzato, ad esempio uccidendo "
                         "personaggi di vari allineamenti.",
                         "Shields the target's soul from the effects of the target's own deeds: the target's "
                         "alignment will not be affected, for instance by killing characters of various "
                         "alignments."),
    },

    # -- Magia Onirica (6) - si aggancia al sistema Dreamlands gia'
    # esistente (commands/cthulhu_dream.py, Fase E) --
    "trance": {
        "nome": T("Trance", "Trance"), "skill_richiesta": "dream_magic", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Migliora la capacita' onirica del bersaglio, rendendo piu' "
                         "probabile scivolare nelle Dreamlands sognando.",
                         "Improves the target's dreaming ability, making it more likely to slip into the "
                         "Dreamlands while dreaming."),
    },
    "true_dreaming": {
        "ostile": True,
        "nome": T("Vera Dormienza", "True Dreaming"), "skill_richiesta": "dream_magic", "costo_mana": 25,
        "bersaglio_richiesto": True,
        "descrizione": T("Trascina il bersaglio interamente nel mondo dei propri sogni: il "
                         "corpo fisico viene proiettato nelle Dreamlands, recidendo il "
                         "legame col mondo reale.",
                         "Pulls the target wholly into the world of the target's own dreams: the physical "
                         "body is projected into the Dreamlands, severing the bond with the real world."),
    },
    "rude_awakening": {
        "nome": T("Risveglio Brusco", "Rude Awakening"), "skill_richiesta": "dream_magic", "costo_mana": 18,
        "bersaglio_richiesto": True,
        "descrizione": T("Respinge un bersaglio addormentato fuori dal proprio sogno, "
                         "svegliandolo di soprassalto e riportandolo nel mondo reale.",
                         "Thrusts a sleeping target out of their dream, waking them with a start and "
                         "bringing them back to the real world."),
    },
    "recurring_dream": {
        "ostile": True,
        "nome": T("Sogno Ricorrente", "Recurring Dream"), "skill_richiesta": "dream_magic", "costo_mana": 18,
        "bersaglio_richiesto": True,
        "descrizione": T("Rimanda un bersaglio sveglio al punto esatto in cui si trovava "
                         "l'ultima volta che sognava.",
                         "Sends a waking target back to the exact spot where they were the last time they "
                         "dreamed."),
    },
    "enchanted_sleep": {
        "ostile": True,
        "nome": T("Sonno Incantato", "Enchanted Sleep"), "skill_richiesta": "dream_magic", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Immerge il bersaglio in un sonno profondissimo, che lo fa "
                         "attraversare immediatamente nel regno dei propri sogni. Questi "
                         "sogni sono normalmente sicuri e privi di incubi.",
                         "Plunges the target into the deepest sleep, carrying them at once into the realm of "
                         "their own dreams. These dreams are normally safe and free of nightmares."),
    },
    "accursed_sleep": {
        "ostile": True,
        "nome": T("Sonno Maledetto", "Accursed Sleep"), "skill_richiesta": "dream_magic", "costo_mana": 22,
        "bersaglio_richiesto": True,
        "descrizione": T("Come Sonno Incantato, immerge il bersaglio in un sonno profondo e "
                         "immediato - ma lo scaraventa in un incubo pericoloso invece che "
                         "in un sogno sicuro.",
                         "Like Enchanted Sleep, it plunges the target into a deep and immediate sleep - but "
                         "hurls them into a dangerous nightmare instead of a safe dream."),
    },

    # -- Magia Mentale (3 - Mind Meld e' una scoperta di questa tornata:
    # la sua pagina reale nel corpus e' identica a quella condivisa
    # "mental.txt", mai notata prima come terzo incantesimo della coppia
    # gia' documentata) --
    "astral_walk": {
        "nome": T("Cammino Astrale", "Astral Walk"), "skill_richiesta": "mental_magic", "costo_mana": 20,
        "bersaglio_richiesto": False,
        "descrizione": T("Distacca la mente del lanciatore dal corpo fisico, trasferendola "
                         "nel proprio corpo astrale. Esplorare in forma astrale e' "
                         "estremamente sicuro, dato che la maggior parte delle creature non "
                         "puo' attaccare un corpo astrale - ma resta vulnerabile a Esplosione "
                         "Astrale. Per tornare al proprio corpo fisico si usa il comando RETURN.",
                         "Detaches the caster's mind from the physical body, moving it into the caster's "
                         "astral body. Exploring in astral form is extremely safe, since most creatures "
                         "cannot attack an astral body - but it remains vulnerable to Astral Blast. To "
                         "return to the physical body, use the RETURN command."),
    },
    "astral_blast": {
        "ostile": True,
        "nome": T("Esplosione Astrale", "Astral Blast"), "skill_richiesta": "mental_magic", "costo_mana": 22,
        "bersaglio_richiesto": True,
        "descrizione": T("Infligge danno a un corpo astrale - l'unico modo per colpire "
                         "qualcuno mentre e' distaccato nel Cammino Astrale.",
                         "Damages an astral body - the only way to strike someone while they are detached in "
                         "Astral Walk."),
    },
    "mind_meld": {
        "ostile": True,
        "nome": T("Fusione Mentale", "Mind Meld"), "skill_richiesta": "mental_magic", "costo_mana": 22,
        "bersaglio_richiesto": True,
        "descrizione": T("Un potente incantesimo d'attacco che sferra un possente colpo "
                         "psionico alla mente del bersaglio, azzoppandola temporaneamente: "
                         "infligge una penalita' di -5 all'Intelligenza e rende difficile "
                         "ogni attivita' che richieda concentrazione profonda finche' "
                         "l'effetto non svanisce.",
                         "A powerful attack spell that deals a mighty psionic blow to the target's mind, "
                         "crippling it for a time: it inflicts a -5 penalty to Intelligence and hampers any "
                         "activity that requires deep concentration until the effect fades."),
    },

    # -- Via della Natura (4) --
    "create_seed": {
        "nome": T("Crea Seme", "Create Seed"), "skill_richiesta": "way_of_nature", "costo_mana": 10,
        "bersaglio_richiesto": False,
        "descrizione": T("Crea il seme di un albero. Nella fonte puo' essere piantato col "
                         "comando PLANT: nessun sistema di coltivazione esiste ancora in "
                         "questo porting (scelta di design dichiarata), quindi qui il seme "
                         "resta un oggetto reale ma puramente di scena.",
                         "Creates the seed of a tree. In the source it can be planted with the PLANT "
                         "command: no farming system exists in this port yet (a stated design choice), so "
                         "here the seed remains a real object, but purely for show."),
    },
    "drain_vitality": {
        "nome": T("Drena Vitalita'", "Drain Vitality"), "skill_richiesta": "way_of_nature", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Drena mana da un albero, trasferendolo al lanciatore.",
                         "Drains mana from a tree, transferring it to the caster."),
    },
    "insect_curse": {
        "ostile": True,
        "nome": T("Maledizione degli Insetti", "Insect Curse"), "skill_richiesta": "way_of_nature", "costo_mana": 18,
        "bersaglio_richiesto": False,
        "descrizione": T("Evoca numerosi sciami di insetti di basso livello a infestare "
                         "l'area attuale, tormentando chiunque vi si trovi.",
                         "Calls up countless swarms of low-level insects to infest the current area, "
                         "tormenting anyone there."),
    },
    "wolfbite": {
        "ostile": True,
        "nome": T("Morso di Lupo", "Wolfbite"), "skill_richiesta": "way_of_nature", "costo_mana": 30,
        "bersaglio_richiesto": True,
        "descrizione": T("Trasforma il bersaglio in un licantropo. Riusa lo stesso sistema "
                         "di generazioni condiviso di WERE BITE (world/sottorazze.py): il "
                         "bersaglio diventa un Licantropo di prima generazione rispetto al "
                         "lanciatore, se il lanciatore stesso lo e' gia'. Si dona solo a un "
                         "altro giocatore che sia nel tuo gruppo (FOLLOW e GROUP valgono come "
                         "consenso): mai a se stessi, mai a un PNG.",
                         "Turns the target into a werewolf. It reuses the same shared bloodline system as "
                         "WERE BITE (world/sottorazze.py): the target becomes a Werewolf one generation "
                         "after the caster, if the caster already is one. It can be given only to another "
                         "player who is in your group (FOLLOW and GROUP count as consent): never to "
                         "yourself, never to an NPC."),
    },

    # -- Via del Duellante (7) --
    "magical_duel": {
        "ostile": True,
        "nome": T("Duello Magico", "Magical Duel"), "skill_richiesta": "way_of_the_duellant", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Avvia un duello arcano con un nemico: invece delle normali tecniche "
                         "di combattimento, i due contendenti usano la pura forza dei propri "
                         "poteri magici per sopraffarsi a vicenda. Durante il duello si puo' "
                         "usare il comando DUEL OFF/DEF <mana> per rafforzare attacco o difesa.",
                         "Starts an arcane duel with a foe: instead of ordinary fighting techniques, the two "
                         "opponents use the sheer force of their magical powers to overwhelm each other. "
                         "During the duel, the DUEL OFF/DEF <mana> command strengthens attack or defense."),
    },
    "mental_shield": {
        "nome": T("Scudo Mentale", "Mental Shield"), "skill_richiesta": "way_of_the_duellant", "costo_mana": 18,
        "bersaglio_richiesto": False,
        "descrizione": T("Avvolge il lanciatore in un'aura mistica che assorbe alcune forme "
                         "di attacco mentale e magico.",
                         "Wraps the caster in a mystic aura that absorbs some forms of mental and magical "
                         "attack."),
    },
    "psi_twister": {
        "ostile": True,
        "nome": T("Psi Twister", "Psi Twister"), "skill_richiesta": "way_of_the_duellant", "costo_mana": 28,
        "bersaglio_richiesto": False,
        "descrizione": T("Un potente incantesimo d'attacco che scatena la forza della mente "
                         "del lanciatore, infliggendo danno significativo a chiunque altro "
                         "si trovi nella stanza.",
                         "A powerful attack spell that unleashes the force of the caster's mind, dealing "
                         "significant damage to everyone else in the room."),
    },
    "telekinesis": {
        "nome": T("Telecinesi", "Telekinesis"), "skill_richiesta": "way_of_the_duellant", "costo_mana": 15,
        "bersaglio_richiesto": False, "richiede_testo": True,
        "descrizione": T("Usa la forza della mente per spostare un oggetto da una stanza "
                         "adiacente fino alla propria posizione attuale. Non funziona su "
                         "oggetti che normalmente non si possono prendere (fontane, mobili, "
                         "ecc.) ne' attraverso porte chiuse. Sintassi: CAST TELECINESI "
                         "<oggetto> <direzione>.",
                         "Uses the power of the mind to move an object from an adjacent room to the caster's "
                         "current location. It does not work on objects that normally cannot be picked up "
                         "(fountains, furniture, etc.), nor through closed doors. Syntax: CAST TELEKINESIS "
                         "<object> <direction>."),
    },
    "terror_of_the_old": {
        "ostile": True,
        "nome": T("Terrore degli Antichi", "Terror of the Old"), "skill_richiesta": "way_of_the_duellant", "costo_mana": 22,
        "bersaglio_richiesto": True,
        "descrizione": T("Crea l'immagine terrificante di Hastur l'Innominabile. Anche se "
                         "e' solo un'illusione, la sua sola vista e' capace di colpire il "
                         "bersaglio con una paura terribile.",
                         "Conjures the terrifying image of Hastur the Unspeakable. Though it is only an "
                         "illusion, the mere sight of it can strike the target with a terrible fear."),
    },
    "wrath_of_cthugha": {
        "ostile": True,
        "nome": T("Ira di Cthugha", "Wrath of Cthugha"), "skill_richiesta": "way_of_the_duellant", "costo_mana": 35,
        "bersaglio_richiesto": True,
        "descrizione": T("Scatena una potente palla di fuoco contro il bersaglio. La fonte "
                         "descrive la possibilita' di raccoglierla e lanciarla con THROW in "
                         "un'altra stanza (nessun comando THROW esiste in questo porting: "
                         "semplificazione dichiarata, colpisce direttamente il bersaglio "
                         "indicato). Il danno dipende da livello e rating del lanciatore ed "
                         "e' capace di infliggere quantita' di danno estremamente alte - "
                         "attenzione, piu' di un giocatore si e' fatto saltare in aria da "
                         "solo cercando di padroneggiarlo.",
                         "Unleashes a mighty fireball against the target. The source describes the option of "
                         "picking it up and hurling it with THROW into another room (no THROW command exists "
                         "in this port: a stated simplification, it strikes the given target directly). The "
                         "damage depends on the caster's level and rating and can reach extremely high "
                         "amounts - beware, more than one player has blown themselves up trying to master "
                         "it."),
    },
    "wrath_of_ithaqua": {
        "ostile": True,
        "nome": T("Ira di Ithaqua", "Wrath of Ithaqua"), "skill_richiesta": "way_of_the_duellant", "costo_mana": 30,
        "bersaglio_richiesto": True,
        "descrizione": T("Molto simile a Ira di Cthugha, ma crea una grande palla di neve "
                         "che infligge danno stordente invece che letale: mette fuori "
                         "combattimento invece di uccidere.",
                         "Much like Wrath of Cthugha, but it creates a great snowball that deals stunning "
                         "rather than lethal damage: it knocks foes out instead of killing them."),
    },

    # -- Taumaturgia (5) + Personalizza Arma (skill Incantare Arma, gia'
    # esistente e gia' usata da CAST ENCHANT WEAPON - qui aggiunta come
    # suo prerequisito naturale, confermato dalla fonte di Anima Arma
    # stessa: "the weapon in question must first be personalized
    # through use of the PERSONALIZE WEAPON spell") --
    "animate_weapon": {
        "nome": T("Anima Arma", "Animate Weapon"), "skill_richiesta": "taumathurgy", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "solo_oggetti": True,
        "descrizione": T("Richiama un'arma al suo proprietario, particolarmente utile se "
                         "l'arma e' stata persa o il proprietario e' morto di recente. Perche' "
                         "funzioni, l'arma deve prima essere stata personalizzata con "
                         "Personalizza Arma. C'e' anche una probabilita' che l'incantesimo "
                         "distrugga l'arma nel tentativo. Nota tecnica: essendo una ricerca "
                         "globale (l'arma puo' trovarsi ovunque nel mondo), Evennia richiede "
                         "di scriverne il nome ESATTO e completo, articolo incluso "
                         "(es. 'un pugnale forgiato da Carter').",
                         "Calls a weapon back to its owner, especially useful if the weapon was lost or the "
                         "owner died recently. For it to work, the weapon must first have been personalized "
                         "with Personalize Weapon. There is also a chance that the spell destroys the weapon "
                         "in the attempt. Technical note: since this is a global search (the weapon may be "
                         "anywhere in the world), Evennia requires its EXACT and complete name, article "
                         "included (e.g. 'a dagger forged by Carter')."),
    },
    # "solo_oggetti": l'incantesimo lavora su un oggetto (e puo' distruggerlo).
    # world/magic.py:lancia_incantesimo rifiuta qualunque bersaglio che non
    # sia un oggetto inanimato prima di scalare il mana. Introdotto
    # nell'audit totale: senza, CAST CONSISTENCE senza argomenti poteva
    # cancellare dal database il personaggio stesso che lo lanciava.
    "consistence": {
        "nome": T("Consistenza", "Consistence"), "skill_richiesta": "taumathurgy", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "solo_oggetti": True,
        "descrizione": T("Stabilizza un oggetto in decomposizione, impedendogli di "
                         "deperire ulteriormente: un cadavere ricomincia da capo il suo tempo "
                         "prima di dissolversi. Come gli altri incantesimi di Taumaturgia, "
                         "c'e' una probabilita' di distruggere l'oggetto nel tentativo (non su "
                         "cio' che non sta deperendo, dove l'incantesimo si ferma prima).",
                         "Stabilizes a decaying object, keeping it from deteriorating any further: a corpse "
                         "starts its time before crumbling over again. As with the other Thaumaturgy spells, "
                         "there is a chance of destroying the object in the attempt (not on something that "
                         "is not decaying, where the spell stops first)."),
    },
    "permanence": {
        "nome": T("Permanenza", "Permanence"), "skill_richiesta": "taumathurgy", "costo_mana": 25,
        "bersaglio_richiesto": True,
        "solo_oggetti": True,
        "descrizione": T("Rende un oggetto magico resistente a ogni forma di danno, "
                         "quasi indistruttibile: non si consuma piu' in combattimento, non lo "
                         "corrodono gli incantesimi e non si rompe piu' negli altri incantesimi "
                         "di Taumaturgia. C'e' una probabilita' di distruggere l'oggetto nel "
                         "tentativo.",
                         "Makes a magical object resistant to every form of damage, nearly indestructible: it "
                         "no longer wears out in combat, spells do not corrode it, and it no longer breaks "
                         "under the other Thaumaturgy spells. There is a chance of destroying the object in "
                         "the attempt."),
    },
    "recharge": {
        "nome": T("Ricarica", "Recharge"), "skill_richiesta": "taumathurgy", "costo_mana": 18,
        "bersaglio_richiesto": True,
        "solo_oggetti": True,
        "descrizione": T("Riempie di nuove cariche un oggetto magico a cariche finite "
                         "(come alcune bacchette o alcuni bastoni), rendendolo di nuovo "
                         "utilizzabile.",
                         "Restores fresh charges to a magical object that has only a limited number of them "
                         "(such as some wands or staves), making it usable again."),
    },
    "universality": {
        "nome": T("Universalita'", "Universality"), "skill_richiesta": "taumathurgy", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "solo_oggetti": True,
        "descrizione": T("Permette a un oggetto di esistere in ogni zona e area. Questo "
                         "porting non impone alcuna restrizione di zona sul trasporto di "
                         "oggetti: l'incantesimo non ha percio' alcun effetto meccanico "
                         "reale da rimuovere, resta puramente di scena (scelta di design "
                         "dichiarata). C'e' comunque una probabilita' di distruggere "
                         "l'oggetto nel tentativo, come per gli altri due incantesimi della "
                         "stessa famiglia.",
                         "Allows an object to exist in every zone and area. This port imposes no zone "
                         "restriction on carrying objects, so the spell has no real mechanical effect to "
                         "remove and remains purely for show (a stated design choice). There is still a "
                         "chance of destroying the object in the attempt, as with the other two spells of "
                         "the same family."),
    },
    "personalize_weapon": {
        "nome": T("Personalizza Arma", "Personalize Weapon"), "skill_richiesta": "enchant_weapon", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "solo_oggetti": True,
        "descrizione": T("Imbue un'arma con parte della forza vitale del lanciatore, "
                         "impedendo a chiunque altro di poterla usare. C'e' una probabilita' "
                         "che l'incantesimo distrugga l'arma nel tentativo.",
                         "Imbues a weapon with part of the caster's life force, preventing anyone else from "
                         "using it. There is a chance that the spell destroys the weapon in the attempt."),
    },

    # -- Magia degli Antichi (2) --
    "armor_of_ygolonac": {
        "nome": T("Armatura di Ygolonac", "Armor of Ygolonac"), "skill_richiesta": "elder_magic", "costo_mana": 25,
        "bersaglio_richiesto": True,
        "descrizione": T("Crea uno scudo arcano attorno al bersaglio, che riduce del 75% "
                         "il danno fisico da combattimento (semplificazione dichiarata: la "
                         "fonte limita la riduzione ai soli danni da taglio/perforazione/"
                         "impatto, ma questo porting non distingue i tipi di danno fisico).",
                         "Creates an arcane shield around the target that reduces physical damage by 75% in "
                         "combat (a stated simplification: the source limits the reduction to slash, pierce "
                         "and bash damage only, but this port does not distinguish types of physical "
                         "damage)."),
    },
    "curse_of_the_hunter": {
        "ostile": True,
        "nome": T("Maledizione del Cacciatore", "Curse of the Hunter"), "skill_richiesta": "elder_magic", "costo_mana": 35,
        "bersaglio_richiesto": True,
        "descrizione": T("Evoca un Orrore Cacciatore a combattere contro i nemici del "
                         "lanciatore. Puo' pero' essere usato solo contro un nemico piu' "
                         "forte e potente del lanciatore stesso.",
                         "Summons a Hunting Horror to fight against the caster's enemies. It can only be "
                         "used, however, against a foe stronger and more powerful than the caster."),
    },

    # --- Fase K, nona tornata: le famiglie clerical_magic/elemental_combat/
    # protective_magic, mancate per una svista durante l'audit della
    # ottava tornata (stesso identico pattern "requires the X skill" gia'
    # visto per le altre famiglie di quella tornata) - vedi la nota
    # aggiornata in cima a questo file.
    "clerical_symbol": {
        "nome": T("Simbolo Clericale", "Clerical Symbol"), "skill_richiesta": "clerical_magic", "costo_mana": 12,
        "bersaglio_richiesto": True,
        # Audit del 15 dicembre 2026 (MAG-19): prima si consacrava anche un personaggio
        "solo_oggetti": True,
        "descrizione": T("Trasforma un comune gioiello in un simbolo sacro. Chi lo porta con "
                         "se' infligge con Esorcismo un quarto di danno in piu'.",
                         "Turns an ordinary piece of jewelry into a holy symbol. Whoever carries it deals a "
                         "quarter more damage with Exorcism."),
    },
    "revenge_of_cthugha": {
        "ostile": True,
        "nome": T("Vendetta di Cthugha", "Revenge of Cthugha"), "skill_richiesta": "elemental_combat", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Rende il bersaglio piu' vulnerabile al danno di fuoco.",
                         "Makes the target more vulnerable to fire damage."),
    },
    "revenge_of_ithaqua": {
        "ostile": True,
        "nome": T("Vendetta di Ithaqua", "Revenge of Ithaqua"), "skill_richiesta": "elemental_combat", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Rende il bersaglio piu' vulnerabile al danno da freddo.",
                         "Makes the target more vulnerable to cold damage."),
    },
    "revenge_of_tsathoggua": {
        "ostile": True,
        "nome": T("Vendetta di Tsathoggua", "Revenge of Tsathoggua"), "skill_richiesta": "elemental_combat", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Rende il bersaglio piu' vulnerabile al danno da armi.",
                         "Makes the target more vulnerable to weapon damage."),
    },
    "revenge_of_yog": {
        "ostile": True,
        "nome": T("Vendetta di Yog", "Revenge of Yog"), "skill_richiesta": "elemental_combat", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Rende il bersaglio piu' vulnerabile al danno da fulmine.",
                         "Makes the target more vulnerable to lightning damage."),
    },
    "globe_of_protection": {
        "nome": T("Globo di Protezione", "Globe of Protection"), "skill_richiesta": "protective_magic", "costo_mana": 25,
        "bersaglio_richiesto": False,
        "descrizione": T("Avvolge il lanciatore in una sfera di energia protettiva che "
                         "migliora drasticamente la classe armatura. Cumulativo con Santuario "
                         "se lanciati entrambi sullo stesso personaggio.",
                         "Wraps the caster in a sphere of protective energy that greatly improves armor "
                         "class. Stacks with Sanctuary if both are cast on the same character."),
    },
    "sanctuary": {
        "nome": T("Santuario", "Sanctuary"), "skill_richiesta": "protective_magic", "costo_mana": 25,
        "bersaglio_richiesto": True,
        "descrizione": T("Riduce del 50% tutto il danno subito dal bersaglio. Cumulativo con "
                         "Globo di Protezione se lanciati entrambi sullo stesso personaggio.",
                         "Reduces all damage taken by the target by 50%. Stacks with Globe of Protection if "
                         "both are cast on the same character."),
    },
    "armor": {
        "nome": T("Incantesimo d'Armatura", "Armor"), "skill_richiesta": "protective_magic", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Migliora la classe armatura complessiva del bersaglio. La pagina "
                         "originale non specifica una skill richiesta (unico caso tra gli "
                         "incantesimi difensivi): raggruppato per analogia sotto Magia "
                         "Protettiva, la stessa famiglia di Globo di Protezione/Santuario, "
                         "scelta di design dichiarata. Nome italiano diverso dalla skill "
                         "mondana 'Uso dell'Armatura' (stesso nome inglese 'Armor' nella "
                         "fonte, ma tutt'altro significato) per evitare ambiguita'.",
                         "Improves the target's overall armor class. The original page names no required "
                         "skill (the only such case among the defensive spells): grouped by analogy under "
                         "Protective Magic, the same family as Globe of Protection/Sanctuary, a stated "
                         "design choice. The Italian name differs from that of the mundane skill 'Uso "
                         "dell'Armatura' (the source calls both 'Armor', with entirely different meanings) "
                         "to avoid ambiguity."),
    },

    # ==========================================================================
    # Fase K, decima tornata: ~79 incantesimi scoperti tramite l'indice
    # completo ALLSPELLS (helps/allspells.txt, 234 nomi) mai controllato
    # prima d'ora - molti erano gia' impliciti nelle descrizioni delle
    # skill/incantesimi "capostipite" gia' costruiti (es. Pelle Indurita
    # gia' diceva "il primo di una serie", Scudo Magico "versione piu'
    # potente di Scudo di Mana") ma le loro sorelle non erano mai state
    # aggiunte. Organizzati per famiglia come le pagine sorgente.
    # ==========================================================================

    # -- Pelle Indurita: veri quattro livelli (Corteccia/Pietra/Ferro/Acciaio) --
    "bark_skin": {
        "nome": T("Pelle di Corteccia", "Bark Skin"), "skill_richiesta": "harden_skin", "costo_mana": 10,
        "bersaglio_richiesto": False,
        "descrizione": T("Il piu' debole ed economico dei quattro incantesimi di indurimento "
                         "della pelle (Corteccia/Pietra/Ferro/Acciaio), ciascuno piu' difficile "
                         "e costoso del precedente.",
                         "The weakest and cheapest of the four skin-hardening spells "
                         "(Bark/Stone/Iron/Steel), each harder and costlier than the one before."),
    },
    "stone_skin": {
        "nome": T("Pelle di Pietra", "Stone Skin"), "skill_richiesta": "harden_skin", "costo_mana": 18,
        "bersaglio_richiesto": False,
        "descrizione": T("Il secondo livello di indurimento della pelle, piu' efficace di "
                         "Pelle di Corteccia.",
                         "The second level of skin hardening, more effective than Bark Skin."),
    },
    "iron_skin": {
        "nome": T("Pelle di Ferro", "Iron Skin"), "skill_richiesta": "harden_skin", "costo_mana": 26,
        "bersaglio_richiesto": False,
        "descrizione": T("Il terzo livello di indurimento della pelle, piu' efficace di "
                         "Pelle di Pietra.",
                         "The third level of skin hardening, more effective than Stone Skin."),
    },
    "steel_skin": {
        "nome": T("Pelle d'Acciaio", "Steel Skin"), "skill_richiesta": "harden_skin", "costo_mana": 34,
        "bersaglio_richiesto": False,
        "descrizione": T("Il quarto e piu' potente livello di indurimento della pelle.",
                         "The fourth and most powerful level of skin hardening."),
    },

    # -- Benedizione: le due sorelle di Benedizione (bless) --
    "dark_blessing": {
        "ostile": True,
        "nome": T("Benedizione Oscura", "Dark Blessing"), "skill_richiesta": "bless", "costo_mana": 6,
        "bersaglio_richiesto": True,
        "descrizione": T("Come Benedizione, ma per i non-morti: se lanciata su un vivente "
                         "agisce invece come incantesimo d'attacco, infliggendo danno.",
                         "Like Bless, but for the undead: cast on a living being, it acts instead as an "
                         "attack spell, dealing damage."),
    },
    "bestow_blessing": {
        "nome": T("Elargisci Benedizione", "Bestow Blessing"), "skill_richiesta": "bless", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Pone una benedizione su una fontana o sorgente: chiunque vi beva "
                         "riceve il beneficio di Benedizione, ma un non-morto che beve subisce "
                         "danno.",
                         "Lays a blessing on a fountain or spring: anyone who drinks from it receives the "
                         "benefit of Bless, but an undead creature that drinks takes damage."),
    },

    # -- Frenesia --
    "blade_of_fury": {
        "nome": T("Lama della Furia", "Blade of Fury"), "skill_richiesta": "frenzy", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "solo_oggetti": True,
        "descrizione": T("Avvolge un'arma in fiamme magiche furiose, aumentandone di molto il "
                         "danno inflitto. Non permanente; c'e' una probabilita' che l'arma "
                         "venga distrutta.",
                         "Wreathes a weapon in raging magical flames, greatly increasing the damage it "
                         "deals. Not permanent; there is a chance that the weapon is destroyed."),
    },

    # -- Scudo Elementale: i tre scudi-riflesso, le quattro benedizioni di
    # immunita', le quattro parole di resistenza. Solo uno scudo, una
    # benedizione E una parola alla volta (ma una parola e una benedizione
    # insieme si', confermato dalla fonte). --
    "fire_shield": {
        "nome": T("Scudo di Fuoco", "Fire Shield"), "skill_richiesta": "elemental_shield", "costo_mana": 20,
        "bersaglio_richiesto": False,
        "descrizione": T("Crea una barriera elementale che infligge danno a chiunque colpisca "
                         "il lanciatore in combattimento. Solo uno scudo elementale alla volta.",
                         "Creates an elemental barrier that damages anyone who strikes the caster in combat. "
                         "Only one elemental shield at a time."),
    },
    "frost_shield": {
        "nome": T("Scudo di Gelo", "Frost Shield"), "skill_richiesta": "elemental_shield", "costo_mana": 20,
        "bersaglio_richiesto": False,
        "descrizione": T("Come Scudo di Fuoco, ma di ghiaccio. Solo uno scudo elementale alla volta.",
                         "Like Fire Shield, but of ice. Only one elemental shield at a time."),
    },
    "lightning_shield": {
        "nome": T("Scudo di Fulmine", "Lightning Shield"), "skill_richiesta": "elemental_shield", "costo_mana": 20,
        "bersaglio_richiesto": False,
        "descrizione": T("Come Scudo di Fuoco, ma di fulmini. Solo uno scudo elementale alla volta.",
                         "Like Fire Shield, but of lightning. Only one elemental shield at a time."),
    },
    "blessing_of_cthugha": {
        "nome": T("Benedizione di Cthugha", "Blessing of Cthugha"), "skill_richiesta": "elemental_shield", "costo_mana": 28,
        "bersaglio_richiesto": False,
        "descrizione": T("Dimezza il danno di fuoco: il porting non distingue i tipi di danno, quindi vale per "
                         "ogni danno magico. Solo una benedizione elementale alla volta (ma si puo' "
                         "combinare con una Parola).",
                         "Halves fire damage: the port does not tell damage types apart, so it applies to "
                         "all magical damage. Only one elemental blessing at a time (but it can be combined "
                         "with a Word)."),
    },
    "blessing_of_ithaqua": {
        "nome": T("Benedizione di Ithaqua", "Blessing of Ithaqua"), "skill_richiesta": "elemental_shield", "costo_mana": 28,
        "bersaglio_richiesto": False,
        "descrizione": T("Dimezza il danno da freddo: il porting non distingue i tipi di danno, quindi vale per "
                         "ogni danno magico. Solo una benedizione elementale alla volta (ma si puo' "
                         "combinare con una Parola).",
                         "Halves cold damage: the port does not tell damage types apart, so it applies to "
                         "all magical damage. Only one elemental blessing at a time (but it can be combined "
                         "with a Word)."),
    },
    "blessing_of_yog": {
        "nome": T("Benedizione di Yog", "Blessing of Yog"), "skill_richiesta": "elemental_shield", "costo_mana": 28,
        "bersaglio_richiesto": False,
        "descrizione": T("Dimezza il danno da fulmine: il porting non distingue i tipi di danno, quindi vale per "
                         "ogni danno magico. Solo una benedizione elementale alla volta (ma si puo' "
                         "combinare con una Parola).",
                         "Halves lightning damage: the port does not tell damage types apart, so it applies to "
                         "all magical damage. Only one elemental blessing at a time (but it can be combined "
                         "with a Word)."),
    },
    "blessing_of_tsathoggua": {
        "nome": T("Benedizione di Tsathoggua", "Blessing of Tsathoggua"), "skill_richiesta": "elemental_shield", "costo_mana": 28,
        "bersaglio_richiesto": False,
        "descrizione": T("Dimezza il danno da armi: il porting non distingue i tipi di danno, quindi vale per "
                         "ogni danno fisico. Solo una benedizione elementale alla volta (ma si puo' "
                         "combinare con una Parola).",
                         "Halves weapon damage: the port does not tell damage types apart, so it applies to "
                         "all physical damage. Only one elemental blessing at a time (but it can be combined "
                         "with a Word)."),
    },
    "word_of_cthugha": {
        "nome": T("Parola di Cthugha", "Word of Cthugha"), "skill_richiesta": "elemental_shield", "costo_mana": 18,
        "bersaglio_richiesto": False,
        "descrizione": T("Concede resistenza (non immunita' completa) al danno di fuoco. Solo "
                         "una parola elementale alla volta (ma si puo' combinare con una Benedizione).",
                         "Grants resistance (not complete immunity) to fire damage. Only one elemental word "
                         "at a time (but it can be combined with a Blessing)."),
    },
    "word_of_ithaqua": {
        "nome": T("Parola di Ithaqua", "Word of Ithaqua"), "skill_richiesta": "elemental_shield", "costo_mana": 18,
        "bersaglio_richiesto": False,
        "descrizione": T("Concede resistenza al danno da freddo. Solo una parola elementale "
                         "alla volta (ma si puo' combinare con una Benedizione).",
                         "Grants resistance to cold damage. Only one elemental word at a time (but it can be "
                         "combined with a Blessing)."),
    },
    "word_of_yog": {
        "nome": T("Parola di Yog", "Word of Yog"), "skill_richiesta": "elemental_shield", "costo_mana": 18,
        "bersaglio_richiesto": False,
        "descrizione": T("Concede resistenza al danno da fulmine. Solo una parola elementale "
                         "alla volta (ma si puo' combinare con una Benedizione).",
                         "Grants resistance to lightning damage. Only one elemental word at a time (but it "
                         "can be combined with a Blessing)."),
    },
    "word_of_tsathoggua": {
        "nome": T("Parola di Tsathoggua", "Word of Tsathoggua"), "skill_richiesta": "elemental_shield", "costo_mana": 18,
        "bersaglio_richiesto": False,
        "descrizione": T("Concede resistenza al danno da armi. Solo una parola elementale "
                         "alla volta (ma si puo' combinare con una Benedizione).",
                         "Grants resistance to weapon damage. Only one elemental word at a time (but it can "
                         "be combined with a Blessing)."),
    },

    # -- Magia del Soffio: Acido/Fuoco/Gelo/Gas/Fulmine erano gia' stati
    # costruiti in Fase K, sesta tornata (world/magic.py li ha gia' tutti) -
    # qui si aggiunge solo il sesto mancante, Stordente. --
    "stun_breath": {
        "ostile": True,
        "nome": T("Soffio Stordente", "Stun Breath"), "skill_richiesta": "stun_breath", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Esala un soffio concussivo che stordisce il bersaglio invece di "
                         "infliggere danno diretto.",
                         "Exhales a concussive breath that stuns the target instead of dealing direct "
                         "damage."),
    },

    # -- Via dell'Evocatore (nuova famiglia) --
    "call_pet": {
        "nome": T("Richiama Animale", "Call Pet"), "skill_richiesta": "way_of_the_conjurer", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Richiama al proprio fianco un seguace perso o separato dal lanciatore.",
                         "Calls back to the caster's side a follower that was lost or separated from the "
                         "caster."),
    },
    "create_figurine": {
        "nome": T("Crea Statuetta", "Create Figurine"), "skill_richiesta": "way_of_the_conjurer", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Trasforma un seguace del lanciatore in una piccola statuetta, "
                         "comoda da trasportare. USE sulla statuetta per farlo tornare in vita.",
                         "Turns one of the caster's followers into a small figurine, easy to carry. USE the "
                         "figurine to bring the follower back to life."),
    },
    "dimensional_pouch": {
        "nome": T("Sacca Dimensionale", "Dimensional Pouch"), "skill_richiesta": "way_of_the_conjurer", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Apre uno squarcio nello spazio che da' accesso immediato al "
                         "contenuto del proprio armadietto.",
                         "Tears open a rift in space that gives immediate access to the contents of the "
                         "caster's locker."),
    },
    "elder_watcher": {
        "ostile": True,
        "nome": T("Guardiano degli Antichi", "Elder Watcher"), "skill_richiesta": "way_of_the_conjurer", "costo_mana": 30,
        "bersaglio_richiesto": False,
        "descrizione": T("Evoca un potente Guardiano a sorvegliare la stanza, che attacchera' "
                         "il primo personaggio che vi entra.",
                         "Summons a powerful Watcher to guard the room, which will attack the first "
                         "character who enters."),
    },
    "summon_spirit": {
        "nome": T("Evoca Spirito", "Summon Spirit"), "skill_richiesta": "way_of_the_conjurer", "costo_mana": 25,
        "bersaglio_richiesto": False,
        "descrizione": T("Evoca uno spirito magico e senziente al proprio servizio, capace di "
                         "lanciare incantesimi.",
                         "Summons a magical, sentient spirit into the caster's service, able to cast spells."),
    },
    "lesser_creation": {
        "nome": T("Creazione Minore", "Lesser Creation"), "skill_richiesta": "way_of_the_conjurer", "costo_mana": 12,
        "bersaglio_richiesto": False, "richiede_testo": True,
        "descrizione": T("Forma dal nulla un oggetto a scelta tra una barca, una sacca o un "
                         "attrezzo (una vanga). Nessuno degli oggetti creati e' permanente.",
                         "Forms out of thin air one object of the caster's choice: a boat, a sack or a tool "
                         "(a spade). None of the objects created is permanent."),
    },
    "greater_creation": {
        "nome": T("Creazione Maggiore", "Greater Creation"), "skill_richiesta": "way_of_the_conjurer", "costo_mana": 25,
        "bersaglio_richiesto": False, "richiede_testo": True,
        "descrizione": T("Come Creazione Minore, ma con una lista diversa di oggetti: "
                         "un'incudine, una scaglia d'ambra, delle catene o uno scudo.",
                         "Like Lesser Creation, but with a different list of objects: an anvil, a shard of "
                         "amber, some chains or a shield."),
    },

    # -- Magia del Caos (nuova famiglia) --
    "cause_riot": {
        "ostile": True,
        "nome": T("Causa Rivolta", "Cause Riot"), "skill_richiesta": "chaos_magic", "costo_mana": 30,
        "bersaglio_richiesto": False,
        "descrizione": T("Scatena le forze del caos nell'intera area, facendo impazzire gli "
                         "NPC e rendendoli aggressivamente pericolosi.",
                         "Unleashes the forces of chaos over the whole area, driving the NPCs mad and making "
                         "them aggressively dangerous."),
    },
    "change_sex": {
        "nome": T("Cambia Sesso", "Change Sex"), "skill_richiesta": "chaos_magic", "costo_mana": 10,
        "bersaglio_richiesto": True,
        "descrizione": T("Cambia temporaneamente il genere della vittima.",
                         "Temporarily changes the victim's gender."),
    },
    "chaos": {
        "ostile": True,
        "nome": T("Caos", "Chaos"), "skill_richiesta": "chaos_magic", "costo_mana": 28,
        "bersaglio_richiesto": False,
        "descrizione": T("Apre un canale verso le pure forze arcane dell'universo, che "
                         "lacerano il lanciatore e l'intera stanza: facile da lanciare, "
                         "difficilissimo da cui proteggersi. Ferisce chiunque, lanciatore incluso.",
                         "Opens a channel to the pure arcane forces of the universe, which tear at the "
                         "caster and the whole room: easy to cast, extremely hard to guard against. It "
                         "wounds everyone, the caster included."),
    },
    "entropy": {
        "ostile": True,
        "nome": T("Entropia", "Entropy"), "skill_richiesta": "chaos_magic", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Avvolge il bersaglio in un campo di energia che danneggia il suo "
                         "equipaggiamento, rendendolo meno utile o del tutto inservibile.",
                         "Wraps the target in an energy field that damages the target's equipment, making it "
                         "less useful or wholly unusable."),
    },

    # -- Causa Ferite/Paura: gia' costruiti in Fase K, sesta tornata --

    # -- singoli, senza famiglia condivisa --
    "acid_rain": {
        "ostile": True,
        "nome": T("Pioggia Acida", "Acid Rain"), "skill_richiesta": "acid_blast", "costo_mana": 30,
        "bersaglio_richiesto": False,
        "descrizione": T("Crea un acquazzone acido sull'intera area, danneggiando sia i "
                         "personaggi sia il loro equipaggiamento. Funziona solo se l'area sta "
                         "gia' soffrendo di maltempo (vedi Controlla Meteo).",
                         "Brings an acid downpour over the whole area, damaging both characters and their "
                         "equipment. It works only if the area is already suffering foul weather (see "
                         "Control Weather)."),
    },
    "agony": {
        "ostile": True,
        "nome": T("Agonia", "Agony"), "skill_richiesta": "manipulation", "costo_mana": 25,
        "bersaglio_richiesto": True,
        "descrizione": T("Un potente incantesimo d'attacco capace di infliggere danno "
                         "significativo a un personaggio nella stessa stanza del lanciatore. La "
                         "fonte parla di \"area\", ma nel porting raggiungeva chiunque nel mondo, "
                         "anche chi non era collegato: ora colpisce nella stanza, come gli altri attacchi.",
                         "A powerful attack spell able to deal significant damage to a character in the "
                         "caster's room. The source speaks of an \"area\", but in the port it reached "
                         "anyone in the world, even players who were not connected: it now strikes in the "
                         "room, like every other attack."),
    },
    "fear": {
        "ostile": True,
        "nome": T("Paura", "Fear"), "skill_richiesta": "manipulation", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Puo' essere lanciato solo su chi e' impegnato in combattimento: se "
                         "riesce, la vittima smette di combattere e fugge in preda al terrore "
                         "(o, se non puo' fuggire, resta comunque incapace di attaccare).",
                         "Can only be cast on someone engaged in combat: if it succeeds, the victim stops "
                         "fighting and flees in terror (or, if unable to flee, is still left unable to "
                         "attack)."),
    },
    "paralysis": {
        "ostile": True,
        "nome": T("Paralisi", "Paralysis"), "skill_richiesta": "manipulation", "costo_mana": 28,
        "bersaglio_richiesto": True,
        "descrizione": T("Riduce drasticamente la mobilita' del bersaglio, che potra' solo "
                         "difendersi, mai attaccare.",
                         "Drastically reduces the target's mobility: the target can only defend, never "
                         "attack."),
    },
    "confuse_hunters": {
        "nome": T("Confondi Cacciatori", "Confuse Hunters"), "skill_richiesta": "invis", "costo_mana": 12,
        "bersaglio_richiesto": False,
        "descrizione": T("Nasconde le proprie tracce, impedendo a chiunque di seguirle con "
                         "successo.",
                         "Hides the caster's tracks, preventing anyone from following them successfully."),
    },
    "consecrate_doll": {
        "ostile": True,
        "nome": T("Consacra Bambola", "Consecrate Doll"), "skill_richiesta": "voodoo", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Combina una bambola voodoo vuota con dei capelli del bersaglio "
                         "(vedi CUT) per creare una bambola personalizzata, che potra' poi "
                         "essere usata con VOODOO STAB/TWIST/TEAR per infliggere dolore e danno "
                         "alla vittima ovunque essa si trovi.",
                         "Combines a blank voodoo doll with some of the target's hair (see CUT) to create a "
                         "personalized doll, which can then be used with VOODOO STAB/TWIST/TEAR to inflict "
                         "pain and damage on the victim wherever they are."),
    },
    "counter_magic": {
        "nome": T("Contromagia", "Counter Magic"), "skill_richiesta": "cancellation", "costo_mana": 15,
        # Audit pre-beta: "richiede_testo" era dichiarato ma l'effetto non
        # usa alcun testo (sceglie a caso uno degli effetti attivi, vedi la
        # nota in world/magic.py). Il giocatore era costretto a digitare
        # parole qualsiasi, altrimenti il lancio veniva rifiutato.
        "bersaglio_richiesto": True,
        "descrizione": T("Dissolve un singolo effetto magico attivo sul bersaglio (a differenza "
                         "di Cancellazione/Dissolvere la Magia, che li rimuovono tutti insieme).",
                         "Dispels a single magical effect active on the target (unlike Cancellation/Dispel "
                         "Magic, which remove them all at once)."),
    },
    "dispel_room": {
        "nome": T("Dissolvi Stanza", "Dispel Room"), "skill_richiesta": "cancellation", "costo_mana": 25,
        "bersaglio_richiesto": False,
        "descrizione": T("Tenta di rimuovere gli effetti magici attivi sull'intera stanza "
                         "(verificabili con RAFFECTS).",
                         "Attempts to remove the magical effects active on the whole room (which can be "
                         "checked with RAFFECTS)."),
    },
    "create_grimoire": {
        "nome": T("Crea Grimorio", "Create Grimoire"), "skill_richiesta": "spell_casting", "costo_mana": 10,
        "bersaglio_richiesto": False,
        "descrizione": T("Crea un libro magico su cui annotare le Discipline che si trovano "
                         "in giro per il mondo (nessun sistema di Discipline esiste ancora in "
                         "questo porting: il grimorio resta per ora un oggetto reale ma di "
                         "scena, pronto per quando verra' costruito). Si riceve automaticamente "
                         "raggiungendo un rating sufficiente in Lancio degli Incantesimi.",
                         "Creates a magical book in which to record the Disciplines found around the world "
                         "(no Discipline system exists in this port yet: for now the grimoire remains a real "
                         "object but just for show, ready for when one is built). It is granted "
                         "automatically on reaching a high enough rating in Spell Casting."),
    },
    "curse_of_the_mummy": {
        "ostile": True,
        "nome": T("Maledizione della Mummia", "Curse of the Mummy"), "skill_richiesta": "curse", "costo_mana": 28,
        "bersaglio_richiesto": True,
        "descrizione": T("Una versione molto piu' potente dell'incantesimo Maledizione.",
                         "A much more powerful version of the Curse spell."),
    },
    "destroy_portal": {
        "nome": T("Distruggi Portale", "Destroy Portal"), "skill_richiesta": "portal", "costo_mana": 10,
        "bersaglio_richiesto": True,
        "descrizione": T("Chiude un singolo portale.", "Closes a single portal."),
    },
    "dispel_portals": {
        "nome": T("Dissolvi Portali", "Dispel Portals"), "skill_richiesta": "portal", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Chiude tutti i portali presenti nella stanza.", "Closes every portal in the room."),
    },
    "divine_portal": {
        "nome": T("Portale Divino", "Divine Portal"), "skill_richiesta": "portal", "costo_mana": 35,
        "bersaglio_richiesto": False,
        "descrizione": T("Come Portale, ma capace di attraversare i confini di zona per "
                         "raggiungere il bersaglio. Costa 10 punti Fama.",
                         "Like Portal, but able to cross zone boundaries to reach the target. It costs 10 "
                         "Fame points."),
    },
    "personalize_portal": {
        "nome": T("Personalizza Portale", "Personalize Portal"), "skill_richiesta": "portal", "costo_mana": 10,
        "bersaglio_richiesto": True,
        "descrizione": T("Blocca un portale, impedendo a chiunque tranne il lanciatore di "
                         "attraversarlo.",
                         "Locks a portal, preventing anyone but the caster from passing through it."),
    },
    "detect_evil": {
        "nome": T("Rilevare il Male", "Detect Evil"), "skill_richiesta": "detect_evil", "costo_mana": 5,
        "bersaglio_richiesto": False,
        "descrizione": T("Rivela l'allineamento di chi si trova nei dintorni: i personaggi "
                         "malvagi appaiono avvolti da un'aura rossa.",
                         "Reveals the alignment of those nearby: evil characters appear wrapped in a red "
                         "aura."),
    },
    "detect_good": {
        "nome": T("Rilevare il Bene", "Detect Good"), "skill_richiesta": "detect_good", "costo_mana": 5,
        "bersaglio_richiesto": False,
        "descrizione": T("Rivela l'allineamento di chi si trova nei dintorni: i personaggi "
                         "buoni appaiono avvolti da un'aura verde.",
                         "Reveals the alignment of those nearby: good characters appear wrapped in a green "
                         "aura."),
    },
    "exorcism": {
        "ostile": True,
        "nome": T("Esorcismo", "Exorcism"), "skill_richiesta": "clerical_magic", "costo_mana": 30,
        "bersaglio_richiesto": True,
        "descrizione": T("Un potente incantesimo d'attacco pensato per danneggiare "
                         "gravemente i non-morti: evoca una raffica di energia sacra. Non ha "
                         "effetto su un bersaglio vivente.",
                         "A powerful attack spell meant to grievously harm the undead: it calls forth a "
                         "blast of holy energy. It has no effect on a living target."),
    },
    "farsight": {
        "nome": T("Vista Lunga", "Farsight"), "skill_richiesta": "vision", "costo_mana": 10,
        "bersaglio_richiesto": True,
        "descrizione": T("Rivela per un istante le uscite delle stanze adiacenti a quella del "
                         "bersaglio, come se lo sguardo si estendesse oltre le mura.",
                         "Reveals for an instant the exits of the rooms next to the target's, as if one's "
                         "gaze reached beyond the walls."),
    },
    "fatigue": {
        "ostile": True,
        "nome": T("Fatica", "Fatigue"), "skill_richiesta": "harm", "costo_mana": 18,
        "bersaglio_richiesto": True,
        "descrizione": T("Un incantesimo d'attacco che prosciuga la vitalita' del bersaglio, "
                         "drenandone il movimento e indebolendone la Forza.",
                         "An attack spell that saps the target's vitality, draining the target's movement "
                         "and weakening the target's Strength."),
    },
    "flamestrike": {
        "ostile": True,
        "nome": T("Colonna di Fuoco", "Flamestrike"), "skill_richiesta": "flamestrike", "costo_mana": 30,
        "bersaglio_richiesto": True,
        "descrizione": T("Evoca un'enorme colonna di fiamme intense che si abbatte sulla "
                         "vittima, infliggendo gravi danni da fuoco.",
                         "Calls down a huge column of intense flame upon the victim, dealing severe fire "
                         "damage."),
    },
    "giant_strength": {
        "nome": T("Forza del Gigante", "Giant Strength"), "skill_richiesta": "strength", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Una versione piu' potente dell'incantesimo Forza.",
                         "A more powerful version of the Strength spell."),
    },
    "godlike_strength": {
        "nome": T("Forza Divina", "Godlike Strength"), "skill_richiesta": "strength", "costo_mana": 32,
        "bersaglio_richiesto": True,
        "descrizione": T("Una versione ancora piu' potente di Forza del Gigante.",
                         "An even more powerful version of Giant Strength."),
    },
    "heatstrike": {
        "ostile": True,
        "nome": T("Colpo di Calore", "Heatstrike"), "skill_richiesta": "fireball", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Dirige un potente getto di calore contro le armi impugnate "
                         "dall'avversario, danneggiandole e con una probabilita' di fargliele "
                         "cadere di mano.",
                         "Directs a powerful blast of heat at the weapons the opponent is wielding, damaging "
                         "them, with a chance of making the opponent drop them."),
    },
    "incognito": {
        "nome": T("Incognito", "Incognito"), "skill_richiesta": "mask_self", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Come Maschera di Se', ma l'NPC scelto come aspetto non deve trovarsi "
                         "nella stessa stanza del lanciatore.",
                         "Like Mask Self, but the NPC chosen as the disguise need not be in the same room as "
                         "the caster."),
    },
    "metamorphosis": {
        "nome": T("Metamorfosi", "Metamorphosis"), "skill_richiesta": "mask_self", "costo_mana": 20,
        "bersaglio_richiesto": False,
        "descrizione": T("Travestirebbe il lanciatore da oggetto inanimato. La fonte segnala "
                         "esplicitamente questo incantesimo come DISABILITATO (\"THIS SPELL HAS "
                         "BEEN TEMPORARILY DISABLED\") - onorato qui lasciandolo sempre fallire, "
                         "come gia' fatto per Lich.",
                         "Would disguise the caster as an inanimate object. The source explicitly marks this "
                         "spell as DISABLED (\"THIS SPELL HAS BEEN TEMPORARILY DISABLED\") - honored here by "
                         "having it always fail, as already done for Lich."),
    },
    "infravision": {
        "nome": T("Infravisione", "Infravision"), "skill_richiesta": "vision", "costo_mana": 8,
        "bersaglio_richiesto": True,
        "descrizione": T("Permette di vedere nell'oscurita' piu' totale, incluso quella "
                         "provocata dall'incantesimo Oscurita'.",
                         "Lets the caster see in the deepest darkness, including that brought on by the "
                         "Darkness spell."),
    },
    "lesser_oracle": {
        "nome": T("Oracolo Minore", "Lesser Oracle"), "skill_richiesta": "clairvoyance", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Evoca uno spirito oracolare che porta al lanciatore un messaggio "
                         "criptico dagli Dei.",
                         "Summons an oracular spirit that brings the caster a cryptic message from the Gods."),
    },
    "mage_light": {
        "nome": T("Luce del Mago", "Mage Light"), "skill_richiesta": "continual_light", "costo_mana": 5,
        "bersaglio_richiesto": False,
        "descrizione": T("Raccoglie la luce attorno al lanciatore in una piccola sfera, una "
                         "fonte di luce che dura a lungo (ma non indefinitamente, a differenza "
                         "di Luce Continua).",
                         "Gathers the light around the caster into a small sphere, a light source that lasts "
                         "a long time (but not indefinitely, unlike Continual Light)."),
    },
    "zap": {
        "ostile": True,
        "nome": T("Zap", "Zap"), "skill_richiesta": "magic_missile", "costo_mana": 6,
        "bersaglio_richiesto": True,
        "descrizione": T("Il piu' debole della famiglia Zap/Missile Magico/Zappatore Magico: "
                         "scaglia un singolo proiettile di energia viola contro il bersaglio.",
                         "The weakest of the Zap/Magic Missile/Magic Zapper family: hurls a single bolt of "
                         "violet energy at the target."),
    },
    "magic_zapper": {
        "ostile": True,
        "nome": T("Zappatore Magico", "Magic Zapper"), "skill_richiesta": "magic_missile", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Il piu' potente della famiglia Zap/Missile Magico/Zappatore Magico: "
                         "scaglia tanti proiettili quanto Missile Magico, ma il doppio piu' "
                         "potenti ciascuno.",
                         "The most powerful of the Zap/Magic Missile/Magic Zapper family: hurls as many "
                         "bolts as Magic Missile, but each one twice as powerful."),
    },
    "magical_campfire": {
        "nome": T("Falo' Magico", "Magical Campfire"), "skill_richiesta": "spell_casting", "costo_mana": 15,
        "bersaglio_richiesto": False,
        "descrizione": T("Crea un falo' arcano che accelera il recupero di chi vi si riposa "
                         "accanto, a differenza del comando CAMP funziona anche nelle stanze "
                         "interne.",
                         "Creates an arcane campfire that speeds the recovery of those resting beside it; "
                         "unlike the CAMP command, it also works indoors."),
    },
    "mana_shield": {
        "nome": T("Scudo di Mana", "Mana Shield"), "skill_richiesta": "shield", "costo_mana": 12,
        "bersaglio_richiesto": False,
        "descrizione": T("Avvolge il lanciatore in una sfera di energia arcana che migliora la "
                         "classe armatura e riduce il danno subito: una versione piu' debole ed "
                         "economica di Scudo Magico. Non si possono avere entrambi attivi insieme.",
                         "Wraps the caster in a sphere of arcane energy that improves armor class and "
                         "reduces the damage taken: a weaker and cheaper version of Shield. Both cannot be "
                         "active at the same time."),
    },
    "mana_storage": {
        "nome": T("Riserva di Mana", "Mana Storage"), "skill_richiesta": "brew", "costo_mana": 0,
        "bersaglio_richiesto": False,
        "descrizione": T("Consuma tutto il mana del lanciatore per crearne una piccola pillola "
                         "(circa un quinto del totale), da mangiare in seguito per recuperarlo.",
                         "Consumes all of the caster's mana to create a small pill of it (about a fifth of "
                         "the total), to be eaten later to recover it."),
    },
    "mana_transfer": {
        "nome": T("Trasferisci Mana", "Mana Transfer"), "skill_richiesta": "spell_casting", "costo_mana": 10,
        "bersaglio_richiesto": True,
        "descrizione": T("Trasferisce parte del mana del lanciatore a un altro personaggio. "
                         "Si riceve automaticamente insieme a Lancio degli Incantesimi.",
                         "Transfers part of the caster's mana to another character. It is granted "
                         "automatically together with Spell Casting."),
    },
    "material_anchor": {
        "nome": T("Ancora Materiale", "Material Anchor"), "skill_richiesta": "psychic_anchor", "costo_mana": 25,
        "bersaglio_richiesto": False,
        "descrizione": T("Come Ancora Psichica, ma crea un fulcro magico che sopravvive a "
                         "morte, disconnessione e persino all'uso di Parola di Richiamo - "
                         "utilizzabile piu' volte. Se sono attive entrambe le ancore, Parola di "
                         "Richiamo cerca prima quella materiale. Come l'Ancora Psichica, non "
                         "si crea nei luoghi privati.",
                         "Like Psychic Anchor, but it creates a magical focus that survives death, "
                         "disconnection and even the use of Word of Recall - usable more than once. If both "
                         "anchors are active, Word of Recall looks for the material one first. Like Psychic "
                         "Anchor, it cannot be made in private places."),
    },
    "power_word": {
        "nome": T("Parola di Potere", "Power Word"), "skill_richiesta": "spell_casting", "costo_mana": 8,
        "bersaglio_richiesto": False, "richiede_testo": True,
        "descrizione": T("Un incantesimo generico il cui effetto dipende dalla parola "
                         "pronunciata e dal contesto esatto (di solito parte di una quest): da "
                         "solo non fa nulla. Nessuna quest di questo porting lo richiede ancora "
                         "- pronto per quando servira'. Si riceve automaticamente insieme a "
                         "Lancio degli Incantesimi.",
                         "A generic spell whose effect depends on the word spoken and the exact context "
                         "(usually part of a quest): on its own it does nothing. No quest in this port "
                         "requires it yet - ready for when it is needed. It is granted automatically "
                         "together with Spell Casting."),
    },
    "primal_scream": {
        "ostile": True,
        "nome": T("Urlo Primordiale", "Primal Scream"), "skill_richiesta": "voice", "costo_mana": 22,
        "bersaglio_richiesto": True,
        "descrizione": T("Usa energia arcana per amplificare la voce del lanciatore in un "
                         "urlo che infligge danno al bersaglio.",
                         "Uses arcane energy to amplify the caster's voice into a scream that damages the "
                         "target."),
    },
    "refresh": {
        "nome": T("Ristoro (incantesimo)", "Refresh (spell)"), "skill_richiesta": "refresh", "costo_mana": 8,
        "bersaglio_richiesto": True,
        "descrizione": T("Ripristina una piccola quantita' di movimento.",
                         "Restores a small amount of movement."),
    },
    "restore_limb": {
        "nome": T("Ripristina Arto", "Restore Limb"), "skill_richiesta": "restore_limb", "costo_mana": 20,
        "bersaglio_richiesto": True,
        "descrizione": T("Ripristina la funzionalita' di un arto ferito. Semplificazione "
                         "dichiarata: questo porting non ha un sistema di danno separato per "
                         "arto, quindi l'effetto qui e' una guarigione aggiuntiva.",
                         "Restores the use of a wounded limb. A stated simplification: this port has no "
                         "separate damage system for each limb, so here the effect is some extra healing."),
    },
    "silence": {
        "ostile": True,
        "nome": T("Silenzio", "Silence"), "skill_richiesta": "mute", "costo_mana": 20,
        "bersaglio_richiesto": False,
        "descrizione": T("Come Ammutolire, ma per l'intera stanza: chiunque vi si trovi ne "
                         "soffre gli effetti finche' non se ne va.",
                         "Like Mute, but for the whole room: everyone in it suffers the effects until they "
                         "leave."),
    },
    "slow": {
        "ostile": True,
        "nome": T("Lentezza", "Slow"), "skill_richiesta": "haste", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("L'opposto di Fretta: riduce temporaneamente la Destrezza del "
                         "bersaglio, rallentandolo in combattimento. Considerato un incantesimo "
                         "d'attacco.",
                         "The opposite of Haste: temporarily lowers the target's Dexterity, slowing the "
                         "target down in combat. Considered an attack spell."),
    },
    "step_lightly": {
        "nome": T("Passo Leggero", "Step Lightly"), "skill_richiesta": "refresh", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Come Ristoro, ma ripristina una quantita' di movimento molto maggiore.",
                         "Like Refresh, but it restores a far greater amount of movement."),
    },
    "true_invis": {
        "nome": T("Vera Invisibilita'", "True Invis"), "skill_richiesta": "true_invis", "costo_mana": 40,
        "bersaglio_richiesto": False,
        "descrizione": T("Una versione molto piu' potente di Invisibilita': dura di piu', "
                         "resta attiva anche entrando in combattimento, e nasconde il "
                         "lanciatore anche da chi puo' Rilevare l'Invisibile. Puo' essere "
                         "lanciata solo su se stessi.",
                         "A much more powerful version of Invis: it lasts longer, stays active even on "
                         "entering combat, and hides the caster even from those who can Detect Invis. It can "
                         "only be cast on oneself."),
    },
    "true_sight": {
        "nome": T("Vera Vista", "True Sight"), "skill_richiesta": "detect_magic", "costo_mana": 15,
        "bersaglio_richiesto": True,
        "descrizione": T("Permette di vedere attraverso gli effetti di Maschera di Se'/"
                         "Incognito, rivelando la vera identita' di chi li ha usati.",
                         "Lets the caster see through the effects of Mask Self/Incognito, revealing the true "
                         "identity of whoever used them."),
    },
}


def nome_incantesimo(spell_id):
    """Il nome dell'incantesimo come T bilingue (o l'id se sconosciuto)."""
    entry = SPELLS.get(spell_id)
    return entry["nome"] if entry else spell_id


def _normalizza_nome(testo):
    return " ".join(str(testo).strip().strip("'\"").replace("_", " ").replace("-", " ").lower().split())


def trova_incantesimo(testo):
    """L'id di un incantesimo da cio' che scrive il giocatore, in
    qualunque lingua: l'id ("shocking_grasp"), l'id con gli spazi
    ("shocking grasp"), il nome italiano ("Presa Folgorante") o il nome
    inglese ("Shocking Grasp"), senza badare a maiuscole, apici,
    trattini e trattini bassi (TRADUZIONE.md 3.6). None se non c'e'."""
    cercato = _normalizza_nome(testo)
    if not cercato:
        return None
    if cercato.replace(" ", "_") in SPELLS:
        return cercato.replace(" ", "_")
    for sid, dati in SPELLS.items():
        nome = dati["nome"]
        nomi = (nome.per("it"), nome.per("en")) if hasattr(nome, "per") else (nome,)
        if any(_normalizza_nome(n) == cercato for n in nomi):
            return sid
    return None
