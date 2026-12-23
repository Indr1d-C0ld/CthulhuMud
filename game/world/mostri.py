"""
Bestiario di NPC ostili (Fase H, prima tornata): finora tutte le zone
costruite (Arkham, Cairo, Zoog Village, Ulthar, Dreamlands, sommergibile)
erano scenograficamente vive (negozianti, NPC di ambientazione) ma senza
un solo nemico - "un mondo navigabile ma inerte", come notato nel primo
elenco di lacune di questo progetto.

Confermato dalla scansione esaustiva del sito originale
(research/REPORT.md): il database di help e' tutto materiale rivolto al
giocatore (skill/incantesimi/comandi/social) - NESSUN bestiario o
scheda mostri e' mai stato pubblicato (normale: un sito non svela le
statistiche dei propri nemici). Le uniche creature del Mythos citate
nell'intero corpus sono di striscio, dentro descrizioni di incantesimi
(es. CURSE OF THE HUNTER evoca una "Hunting Horror", helps/breath_magic
parla di soffi elementali, ecc.) - non abbastanza per ricostruire un
bestiario vero.

Per esplicita richiesta dell'utente, qui il bestiario e' costruito di
sana pianta nello spirito dell'ambientazione lovecraftiana, radicato
nelle creature canoniche del Mythos (Ghoul, Profondi, Cani di Tindalos,
Byakhee, Shoggoth, Gug, Bestie Lunari, Cacciatori Notturni...) e
calibrato sulle meccaniche gia' costruite in questa sessione (livello,
skill di combattimento, allineamento per world/esperienza.py, orrore
per world/sanita.py). Ogni voce e' quindi una scelta di design
originale, non una trascrizione da fonte - il contrario delle tornate
precedenti, ed e' dichiarato esplicitamente qui invece che spacciato
per materiale originale.

db.attacca_a_vista (vedi typeclasses/rooms.py) distingue i predatori
che aggrediscono chi entra nella stanza dai mostri piu' passivi che
reagiscono solo se attaccati (db.ostile gestisce gia' il contrattacco).

Fase H, terza tornata - IA di movimento/pattugliamento e "mob
programs": vedi world/mostri_movimento.py per la logica di
vagabondaggio/battute ambientali. I campi aggiunti qui sotto
traducono in dati i flag della fonte (immhelp_flags.txt):
- "sentinella": equivalente al flag SENTINEL - il mostro non vaga mai
  (riservato ai guardiani di un luogo preciso).
- "wimpy_soglia": equivalente al flag WIMPY - percentuale di HP sotto
  la quale il mostro tenta di fuggire (0 = non fugge mai, riutilizza
  il meccanismo gia' esistente per i personaggi giocanti, vedi
  typeclasses/living.py/world/combat.py:_controlla_wimpy).
- "insegue_chi_fugge": equivalente ai flag HUNTER/TRACKER - il mostro
  insegue nella stanza di destinazione un bersaglio che gli fugge da
  sotto (vedi world/combat.py:tenta_fuga).
- "frasi_ambiente": battute atmosferiche recitate a caso quando il
  mostro non si sposta - l'equivalente in spirito del comando MPECHO
  della fonte (immhelp_mobcommands.txt), qui semplice testo invece di
  un vero motore di scripting generico (scelta di design condivisa
  con l'utente: niente VM MOBprogram-like, comportamenti scritti
  direttamente in Python dato che non esistono altri builder che
  scriverebbero script).

MARGINE_AGGRESSIONE traduce la semantica del flag AGGRESSIVE della
fonte ("The mob will attack everyone who's not very superior in
level"): un mostro con attacca_a_vista non aggredisce piu' un
personaggio il cui livello effettivo superi il proprio di oltre
questo margine. Il valore numerico non e' specificato dalla fonte -
scelta di design esplicita.

"sensibile_luna" (Fase K, pre-release): il sistema di fase lunare
(world/sottorazze.py:luna_piena(), gia' confermato dalla fonte per
immhelp_conditions.txt) era finora cablato solo sulle sottorazze Were
giocanti. Trovato in audit come gap reale: la fonte tratta "moon" come
una condizione di mondo generica, utilizzabile da qualunque mob, e il
nostro stesso bestiario include gia' creature esplicitamente legate
alla luna ("bestia lunare", al servizio dei "mercanti lunari"). Un
mostro con sensibile_luna=True riceve un bonus al danno durante la
luna piena (BONUS_DANNO_LUNA_PIENA sotto) - valore e meccanismo non
specificati dalla fonte, scelta di design esplicita che rispecchia lo
stesso tema gia' usato per i buff temporanei Were.
"""

from world.colori import PERICOLO, RESET
from world.lingua import T, N, imposta_bilingue, imposta_inglese, rendi


def _pericolo(testo):
    """Come world.colori.pericolo(), ma il Testo resta bilingue (colora()
    lo renderebbe una str piatta nella lingua attiva)."""
    return PERICOLO + testo + RESET

MARGINE_AGGRESSIONE = 5

# Prova con gli occhi di un nuovo giocatore (22 dicembre 2026): fuori dalla
# Miskatonic, unica uscita verso Arkham, c'erano quattro sciacalli di
# livello 6 e chi aveva 20 punti ferita moriva al primo passo. Sotto questo
# livello i mostri non attaccano per primi (se li si attacca, si difendono).
# 0 = come prima. Si regola dal pannello di regia.
LIVELLO_PRIMI_PASSI = 3
BONUS_DANNO_LUNA_PIENA = 4

BESTIARIO = {
    "ghoul": {
        "nome": T("un ghoul", "a ghoul"),
        "alias_en": ("ghoul",),
        "descrizione": T(
            "Una creatura canina e umanoide insieme, la pelle grigiastra tesa "
            "sulle ossa, le unghie annerite e spezzate dallo scavare tra le "
            "tombe. Ringhia sommessamente, mostrando denti troppo numerosi "
            "per una bocca umana.",
            "A creature at once canine and humanoid, its grayish skin stretched "
            "over the bones, its nails blackened and broken from digging among the "
            "graves. It growls softly, baring more teeth than a human mouth "
            "should hold."
        ),
        "livello": 8, "hp_max": 79, "allineamento": -400, "orrore": 8, "tipo_orrore": "non_morti",
        "attacca_a_vista": True, "non_morto": True,
        "skills": {"hand_to_hand": 45, "dodge": 25, "strangle": 20, "crush": 15},
        "frasi_ambiente": [
            T("Il ghoul scava con le unghie annerite tra la terra smossa.",
              "The ghoul digs through the loose earth with its blackened nails."),
            T("Un ringhio sommesso sale dalla gola del ghoul.",
              "A low growl rises from the ghoul's throat."),
        ],
    },
    "cultista": {
        "nome": T("un cultista incappucciato", "a hooded cultist"),
        "alias_en": ("cultist", "hooded cultist"),  # non tradurre
        "descrizione": T(
            "Una figura avvolta in una tonaca scura, il volto nascosto da un "
            "cappuccio. Stringe tra le mani un pugnale ricurvo inciso con "
            "simboli che feriscono la vista a fissarli troppo a lungo.",
            "A figure wrapped in a dark robe, its face hidden by a hood. It "
            "clutches a curved dagger engraved with symbols that hurt the eyes "
            "if you stare at them too long."
        ),
        "livello": 5, "hp_max": 55, "allineamento": -600, "orrore": 4, "tipo_orrore": "occulto",
        "attacca_a_vista": False,
        "skills": {"hand_to_hand": 30, "dodge": 20, "dagger": 35},
        "frasi_ambiente": [
            T("Il cultista mormora un cantico in una lingua che ferisce l'orecchio.",
              "The cultist murmurs a chant in a tongue that wounds the ear."),
            T("Il cultista traccia simboli nell'aria con un dito tremante.",
              "The cultist traces symbols in the air with a trembling finger."),
        ],
    },
    "ibrido_profondo": {
        "nome": T("un ibrido dei Profondi", "a Deep One hybrid"),
        "alias_en": ("hybrid", "deep one hybrid"),  # non tradurre
        "descrizione": T(
            "Un uomo dagli occhi sporgenti e privi di palpebre, la pelle "
            "squamosa e umida attorno al collo, dove qualcosa che assomiglia "
            "a delle branchie si apre e si chiude a ogni respiro affannoso.",
            "A man with bulging, lidless eyes, the skin around his neck scaly "
            "and damp, where something that looks like gills opens and closes "
            "with every labored breath."
        ),
        "livello": 10, "hp_max": 95, "allineamento": -300, "orrore": 6, "tipo_orrore": "profondi",
        "attacca_a_vista": False,
        "skills": {"hand_to_hand": 50, "dodge": 20, "crush": 30, "strong_grip": 25},
        "wimpy_soglia": 25,
        "frasi_ambiente": [
            T("L'ibrido dei Profondi annusa l'aria umida, in cerca dell'odore del mare.",
              "The Deep One hybrid sniffs the damp air, searching for the smell of the sea."),
            T("Un suono gutturale, quasi un canto, sfugge alle sue branchie.",
              "A guttural sound, almost a song, escapes from its gills."),
        ],
    },
    "mummia_custode": {
        "nome": T("una mummia custode", "a guardian mummy"),
        "alias_en": ("mummy", "guardian mummy"),  # non tradurre
        "descrizione": T(
            "Bende ingiallite dai millenni avvolgono un corpo che non "
            "dovrebbe piu' potersi muovere, eppure cammina, lento e "
            "inesorabile, gli occhi due pozzi di ambra scura nel volto avvolto.",
            "Bandages yellowed by the millennia wrap a body that should no "
            "longer be able to move, and yet it walks, slow and relentless, its "
            "eyes two pools of dark amber in the wrapped face."
        ),
        "livello": 12, "hp_max": 111, "allineamento": -200, "orrore": 9, "tipo_orrore": "non_morti",
        "attacca_a_vista": True, "non_morto": True,
        "skills": {"hand_to_hand": 55, "crush": 35, "dodge": 10, "enhanced_damage": 20},
        "sentinella": True,
        "frasi_ambiente": [
            T("La mummia custode volge lo sguardo verso l'ingresso, immobile.",
              "The guardian mummy turns its gaze toward the entrance, motionless."),
            T("Un fruscio di bende accompagna ogni suo minimo movimento.",
              "A rustle of bandages accompanies its every slightest movement."),
        ],
    },
    "sciacallo_mutato": {
        "nome": T("uno sciacallo mutato", "a mutated jackal"),
        "alias_en": ("jackal", "mutated jackal"),  # non tradurre
        "descrizione": T(
            "Uno sciacallo dal pelo rado e a chiazze, con un secondo paio di "
            "occhi vestigiali che si aprono appena sopra i primi. Si muove a "
            "scatti innaturali, come se il proprio corpo gli fosse estraneo.",
            "A jackal with thin, patchy fur and a second pair of vestigial eyes "
            "opening just above the first. It moves in unnatural jerks, as if "
            "its own body were a stranger to it."
        ),
        "livello": 6, "hp_max": 63, "allineamento": -100, "orrore": 3, "tipo_orrore": "sconosciuto",
        "attacca_a_vista": True,
        "skills": {"hand_to_hand": 35, "dodge": 30, "second_attack": 15},
        "wimpy_soglia": 25,
        "frasi_ambiente": [
            T("Lo sciacallo mutato fiuta il terreno con il suo secondo paio di occhi.",
              "The mutated jackal sniffs the ground with its second pair of eyes."),
            T("Uno scatto innaturale attraversa il corpo dello sciacallo.",
              "An unnatural jerk runs through the jackal's body."),
        ],
    },
    "cane_di_tindalos": {
        "nome": T("un cane di Tindalos", "a Hound of Tindalos"),
        "alias_en": ("hound", "hound of tindalos"),  # non tradurre
        "descrizione": T(
            "Una forma sottile e angolosa emerge dall'angolo piu' vicino della "
            "stanza, come se lo spigolo stesso si fosse aperto per lasciarla "
            "passare. Non ha una forma fissa: solo linee spezzate e una fame "
            "che viene da fuori del tempo.",
            "A thin, angular shape emerges from the nearest corner of the room, "
            "as if the angle itself had opened to let it through. It has no "
            "fixed form: only broken lines and a hunger that comes from outside "
            "of time."
        ),
        "livello": 20, "hp_max": 175, "allineamento": -800, "orrore": 18, "tipo_orrore": "esterni",
        "attacca_a_vista": True,
        "skills": {"hand_to_hand": 70, "dodge": 50, "backstab": 40, "enhanced_damage": 40},
        "insegue_chi_fugge": True,
        "frasi_ambiente": [
            T("Il cane di Tindalos scivola da un angolo all'altro della stanza.",
              "The Hound of Tindalos slips from one corner of the room to another."),
            T("Uno stridio che viene da fuori del tempo increspa l'aria.",
              "A screech from outside of time ripples the air."),
        ],
    },
    "byakhee": {
        "nome": T("un byakhee", "a byakhee"),
        "alias_en": ("byakhee",),
        "descrizione": T(
            "Un'enorme forma alata, in parte uccello e in parte insetto e in "
            "parte qualcos'altro che la mente rifiuta di catalogare, plana "
            "silenziosa sopra la testa prima di ripiegare le ali e planare "
            "all'attacco.",
            "A huge winged shape, part bird and part insect and part something "
            "else the mind refuses to classify, glides silently overhead before "
            "folding its wings and swooping in to attack."
        ),
        "livello": 15, "hp_max": 135, "allineamento": -500, "orrore": 12, "tipo_orrore": "esterni",
        "attacca_a_vista": True,
        "skills": {"hand_to_hand": 60, "dodge": 45, "circle": 30, "second_attack": 20},
        "frasi_ambiente": [
            T("Il byakhee piega le ali enormi, scrutando l'orizzonte.",
              "The byakhee folds its huge wings, scanning the horizon."),
            T("Un frullio secco e innaturale accompagna ogni suo movimento.",
              "A dry, unnatural whirring accompanies its every movement."),
        ],
    },
    "shoggoth_minore": {
        "nome": T("un piccolo shoggoth", "a small shoggoth"),
        "alias_en": ("shoggoth",),
        "descrizione": T(
            "Una massa nera e lucida, grande quanto un carro, che scorre "
            "sul pavimento formando e riassorbendo occhi e bocche a caso "
            "sulla propria superficie. \"Tekeli-li\", sembra mormorare, "
            "in una parodia delle voci che ha divorato.",
            "A black, glistening mass as large as a wagon, flowing across the "
            "floor and forming and reabsorbing eyes and mouths at random on its "
            "surface. \"Tekeli-li\", it seems to murmur, in a parody of the "
            "voices it has devoured."
        ),
        "livello": 25, "hp_max": 223, "allineamento": -700, "orrore": 20, "tipo_orrore": "antichi",
        "attacca_a_vista": True,
        "skills": {"hand_to_hand": 75, "crush": 60, "strangle": 40, "enhanced_damage": 45},
        "sentinella": True,
        "frasi_ambiente": [
            T("\"Tekeli-li\", mormora la massa nera, riassorbendo un'altra bocca casuale.",
              "\"Tekeli-li\", murmurs the black mass, reabsorbing another random mouth."),
            T("Il piccolo shoggoth scorre lentamente sul pavimento, lasciando una scia lucida.",
              "The small shoggoth flows slowly across the floor, leaving a glistening trail."),
        ],
    },
    "gug": {
        "nome": T("un gug", "a gug"),
        "alias_en": ("gug",),
        "descrizione": T(
            "Un gigante peloso alto quanto due uomini, con una bocca verticale "
            "che si apre dall'attaccatura dei capelli al mento, orlata di "
            "zanne. Le braccia enormi terminano in artigli capaci di aprire "
            "in due un corpo umano con un solo colpo.",
            "A hairy giant twice the height of a man, with a vertical mouth "
            "that opens from the hairline to the chin, rimmed with fangs. Its "
            "huge arms end in claws that can split a human body in two with a "
            "single blow."
        ),
        "livello": 18, "hp_max": 159, "allineamento": -450, "orrore": 14, "tipo_orrore": "onirici",
        "attacca_a_vista": True,
        "skills": {"hand_to_hand": 65, "crush": 50, "bash": 35, "enhanced_damage": 30},
        "frasi_ambiente": [
            T("Il gug apre la sua bocca verticale in un ringhio silenzioso.",
              "The gug opens its vertical mouth in a silent snarl."),
            T("Le enormi braccia del gug raschiano contro le pareti di pietra.",
              "The gug's huge arms scrape against the stone walls."),
        ],
    },
    "bestia_lunare": {
        "nome": T("una bestia lunare", "a moon-beast"),
        "alias_en": ("moon-beast", "moonbeast", "beast"),  # non tradurre
        "descrizione": T(
            "Una forma grigiastra e informe, vagamente a forma di rospo, che "
            "grugnisce con una voce che ricorda troppo da vicino il riso di "
            "un uomo. Serve i mercanti lunari in luoghi che nessun essere "
            "sano vorrebbe visitare.",
            "A grayish, shapeless form, vaguely toadlike, that grunts in a voice "
            "far too reminiscent of a man's laughter. It serves the moon "
            "merchants in places no sane being would wish to visit."
        ),
        "livello": 16, "hp_max": 143, "allineamento": -550, "orrore": 13, "tipo_orrore": "onirici",
        "attacca_a_vista": False,
        "sensibile_luna": True,
        "skills": {"hand_to_hand": 58, "dodge": 20, "crush": 40, "strong_grip": 30},
        "frasi_ambiente": [
            T("La bestia lunare grugnisce con un suono che ricorda una risata umana.",
              "The moon-beast grunts with a sound like human laughter."),
            T("Un tremito percorre la sua forma grigiastra e informe.",
              "A shudder runs through its grayish, shapeless form."),
        ],
    },
    "cacciatore_notturno": {
        "nome": T("un cacciatore notturno", "a night-gaunt"),
        "alias_en": ("night-gaunt", "nightgaunt", "gaunt"),  # non tradurre
        "descrizione": T(
            "Una figura alata nera e senza volto, la pelle liscia e lucida "
            "come corno levigato. Non emette suono alcuno, nemmeno quando "
            "afferra la sua preda tra le braccia e si solleva in volo.",
            "A black, winged, faceless figure, its skin smooth and slick as "
            "polished horn. It makes no sound at all, not even when it seizes its "
            "prey in its arms and rises into flight."
        ),
        "livello": 14, "hp_max": 127, "allineamento": -350, "orrore": 15, "tipo_orrore": "onirici",
        "attacca_a_vista": True,
        "skills": {"hand_to_hand": 55, "dodge": 40, "strong_grip": 35, "circle": 25},
        "insegue_chi_fugge": True,
        "frasi_ambiente": [
            T("Il cacciatore notturno dispiega le ali nere senza il minimo rumore.",
              "The night-gaunt spreads its black wings without the slightest sound."),
            T("Una presenza silenziosa aleggia nell'aria, in attesa.",
              "A silent presence hovers in the air, waiting."),
        ],
    },
    "marinaio_annegato": {
        "nome": T("un marinaio annegato", "a drowned sailor"),
        "alias_en": ("sailor", "drowned sailor"),  # non tradurre
        "descrizione": T(
            "Un cadavere gonfio d'acqua, l'uniforme marcia incollata alla "
            "pelle livida. Si muove a scatti, come se ancora obbedisse a "
            "ordini impartiti da un ufficiale morto da tempo.",
            "A waterlogged, bloated corpse, its rotting uniform stuck to the "
            "livid skin. It moves in jerks, as if still obeying orders given "
            "by an officer long dead."
        ),
        "livello": 7, "hp_max": 71, "allineamento": -250, "orrore": 7, "tipo_orrore": "non_morti",
        "attacca_a_vista": True,
        "skills": {"hand_to_hand": 38, "crush": 25, "dodge": 10},
        "frasi_ambiente": [
            T("Il marinaio annegato ripete un ordine incomprensibile, con voce gorgogliante.",
              "The drowned sailor repeats an incomprehensible order in a gurgling voice."),
            T("Acqua scura gocciola dall'uniforme marcia del marinaio annegato.",
              "Dark water drips from the drowned sailor's rotting uniform."),
        ],
    },
}


def crea_mostro(chiave_bestiario, location, zona=None):
    """Crea un'istanza del mostro chiave_bestiario in location. Non
    idempotente per design (i mostri, a differenza di negozianti/NPC di
    ambientazione, sono pensati per essere uccisi e ricomparire tramite
    il repop, vedi world/repop.py): chiamare una sola volta per
    popolamento iniziale o dal sistema di reset. zona (es. "arkham",
    vedi world/popola_mostri.py) e' usata da world/mostri_movimento.py
    per vincolare il vagabondare del mostro alla propria area
    (equivalente al flag STAY-AREA della fonte)."""
    from evennia.utils import create

    dati = BESTIARIO.get(chiave_bestiario)
    if not dati:
        raise KeyError(f"Mostro sconosciuto: {chiave_bestiario}")  # non tradurre

    mostro = create.create_object("typeclasses.npcs.NPC", key=rendi(dati["nome"], "it"), location=location)
    imposta_bilingue(mostro, "desc", dati["descrizione"])
    imposta_inglese(mostro, nome=rendi(dati["nome"], "en"), alias=dati.get("alias_en", ()))
    mostro.db.livello = dati["livello"]
    mostro.db.hp_max = dati["hp_max"]
    mostro.db.hp = dati["hp_max"]
    mostro.db.alignment = dati["allineamento"]
    mostro.db.orrore = dati["orrore"]
    mostro.db.tipo_orrore = dati.get("tipo_orrore", "sconosciuto")
    mostro.db.ostile = True
    mostro.db.attacca_a_vista = dati.get("attacca_a_vista", False)
    mostro.db.skills = dict(dati["skills"])
    mostro.db.bestiario_chiave = chiave_bestiario
    mostro.db.zona = zona
    # Audit del 15 dicembre 2026 (CMB-23): dove tornare se finisce fuori
    # zona (world/mostri_movimento.py:riporta_nella_zona)
    mostro.db.stanza_origine = location
    mostro.db.sentinella = dati.get("sentinella", False)
    mostro.db.wimpy_soglia = dati.get("wimpy_soglia", 0)
    mostro.db.insegue_chi_fugge = dati.get("insegue_chi_fugge", False)
    imposta_frasi_ambiente(mostro, dati.get("frasi_ambiente", []))
    mostro.db.non_morto = dati.get("non_morto", False)
    mostro.db.sensibile_luna = dati.get("sensibile_luna", False)
    return mostro


def imposta_frasi_ambiente(npc, frasi):
    """Salva le battute ambientali di un NPC in due liste gemelle:
    db.frasi_ambiente (italiano) e db.frasi_ambiente_en (inglese, stesso
    ordine). Le frasi possono essere T(...) o str (solo italiano).
    world/mostri_movimento.py:tenta_frase_ambiente le ricompone in un
    Testo bilingue. Idempotente: riscrive solo se qualcosa cambia."""
    it = [rendi(f, "it") for f in frasi]
    en = [rendi(f, "en") for f in frasi]
    if list(npc.db.frasi_ambiente or []) != it:
        npc.db.frasi_ambiente = it
    if list(npc.db.frasi_ambiente_en or []) != en:
        npc.db.frasi_ambiente_en = en
    return npc


def allinea_inglese():
    """Da' nome, descrizione, alias e battute inglesi ai mostri gia' vivi
    nel database (nati prima delle due lingue), riconoscendoli dal
    bestiario_chiave. Non tocca HP, zona, posizione o altro stato.
    Idempotente; la chiama COSTRUISCIMONDO. Ritorna quanti ne ha toccati."""
    from evennia.objects.models import ObjectDB

    toccati = 0
    for mostro in ObjectDB.objects.get_by_attribute(key="bestiario_chiave"):
        dati = BESTIARIO.get(mostro.db.bestiario_chiave)
        if not dati:
            continue
        imposta_inglese(mostro, nome=rendi(dati["nome"], "en"), alias=dati.get("alias_en", ()))
        # la descrizione inglese solo se quella italiana e' ancora quella
        # del bestiario (non riscritta a mano da uno staff)
        if mostro.db.desc == rendi(dati["descrizione"], "it"):
            imposta_bilingue(mostro, "desc", dati["descrizione"])
        frasi = dati.get("frasi_ambiente", [])
        if list(mostro.db.frasi_ambiente or []) in ([], [rendi(f, "it") for f in frasi]):
            imposta_frasi_ambiente(mostro, frasi)
        toccati += 1
    return toccati


def _puo_notare(npc, personaggio):
    """Audit del 15 dicembre 2026 (CMB-24): i mostri aggressivi attaccavano
    anche chi era invisibile e lo staff in WIZINVIS (che con PERMAPK attiva
    rischiava la cancellazione del personaggio). Un mostro attacca solo chi
    puo' vedere (il lock "view" del personaggio: invisibilita' magica,
    WIZINVIS, CLOAK, Rilevare l'Invisibile - server/conf/lockfuncs.py), e
    mai lo staff senza professione, che e' li' per osservare."""
    db = getattr(personaggio, "db", None)
    if db is None:
        return False
    if db.wizinvis:
        return False
    account = getattr(personaggio, "account", None)
    if account is not None and not db.active_profession:
        try:
            if account.permissions.check("Builder") or account.is_superuser:
                return False
        except Exception:
            pass
    try:
        return personaggio.access(npc, "view", default=True)
    except Exception:
        return True


def tenta_aggro(npc, personaggio):
    """Se npc e' ostile "a vista" (o guardia protetta) e le condizioni
    di aggro sono soddisfatte contro personaggio, avvia il combattimento
    e ritorna True. Fattorizzata qui (Fase K, pre-release) per essere
    riusata sia quando e' il PERSONAGGIO a entrare nella stanza
    (typeclasses/rooms.py:at_object_receive) sia quando e' il MOSTRO a
    vagare in una stanza gia' occupata (world/mostri_movimento.py) -
    bug reale trovato in audit: prima di questa modifica un mostro
    aggressivo che vagava dentro una stanza con giocatori fermi non li
    attaccava mai, perche' move_to() non passa da at_object_receive lato
    NPC. Stessa semantica gia' dichiarata in rooms.py, solo centralizzata."""
    if not getattr(npc, "vivo", False) or npc.db.combat_target:
        return False
    if not _puo_notare(npc, personaggio):
        return False
    from world.esperienza import livello_effettivo
    from world.pk import e_scollegato, puo_aggredire, responsabile

    # Revisione della tornata 7: nessun mostro comincia un combattimento con
    # un giocatore che non c'e' (scollegato, o nel tempo di grazia dopo la
    # caduta della linea: world/grazia.py). Prima solo i PNG controllati
    # passavano da questa regola.
    if e_scollegato(personaggio, npc):
        return False

    if responsabile(npc) is not npc:
        # Audit del 15 dicembre 2026 (MAG-5): un Guardiano degli Antichi,
        # gli zombie di Inquietudine o i rivoltosi attaccavano i newbie (e
        # chi li aveva evocati). Un PNG controllato segue le regole PK di
        # chi lo controlla, e non si rivolta contro di lui.
        ok, _ = puo_aggredire(npc, personaggio)
        if not ok:
            return False

    if (
        npc.db.attacca_a_vista
        and livello_effettivo(personaggio) >= LIVELLO_PRIMI_PASSI
        and livello_effettivo(personaggio) <= (npc.db.livello or 1) + MARGINE_AGGRESSIONE
        and not _si_nasconde(npc)
    ):
        npc.location.msg_contents(
            _pericolo(T("{npc} si avventa su {pg}!", "{npc} lunges at {pg}!").format(
                npc=N(npc), pg=N(personaggio))), exclude=[])
        npc.avvia_combattimento(personaggio)
        return True
    if personaggio.db.criminale and npc.db.protetto:
        npc.location.msg_contents(
            _pericolo(T("{npc} riconosce {pg} come un criminale e lo attacca!",
                        "{npc} recognizes {pg} as a criminal and attacks!").format(
                npc=N(npc), pg=N(personaggio))), exclude=[]
        )
        npc.avvia_combattimento(personaggio)
        return True
    return False


def _si_nasconde(npc):
    """Durante un'invasione (world/invasione.py) i mostri dell'area colpita
    si tengono alla larga, e non attaccano per primi: chi scende in strada
    da solo ha gia' abbastanza da fare."""
    if not npc.db.bestiario_chiave:
        return False
    from world import invasione

    zona = invasione.zona_invasa()
    return zona is not None and invasione.nella_zona(npc, zona)


def tenta_assist(npc_attaccato, attaccante):
    """ASSIST-ALL (immhelp_flags.txt): se un mostro ostile viene
    attaccato, ogni altro mostro ostile presente nella stessa stanza, non
    gia' impegnato altrove, si unisce contro lo stesso aggressore. Scelta
    di design (Fase K, pre-release): la fonte distingue anche
    ASSIST-ALIGN/RACE/GUARD (assistenza solo tra mob dello stesso
    allineamento/razza/gruppo di guardia) - qui non implementate
    separatamente, dato che ASSIST-ALL (la piu' ampia) copre gia' il
    caso di gameplay piu' visibile: un gruppo di mostri nella stessa
    stanza che reagisce in blocco quando uno di loro viene attaccato.

    Bug reale trovato testando questa stessa funzione (Fase K,
    pre-release): se l'aggressore e' A SUA VOLTA un mostro del
    bestiario (es. un famiglio addomesticato, world/seguaci.py, che
    attacca un mostro ostile), l'assist puo' scatenare una cascata
    mostro-contro-mostro (il secondo mostro che assiste richiama a sua
    volta avvia_combattimento, che richiama ancora tenta_assist,
    trattando l'aggressore come se fosse lui stesso sotto attacco).
    Per restare fedele allo spirito della fonte (mob che si coalizzano
    contro UN aggressore esterno, tipicamente un giocatore) l'assist
    scatta solo se l'aggressore NON e' un mostro del bestiario."""
    if attaccante.attributes.has("bestiario_chiave"):
        return
    # Decisione dell'utente del 22 dicembre 2026: chi e' nel tempo di grazia
    # (world/grazia.py) finisce lo scontro che aveva, senza prenderne altri.
    # Contrattaccando richiamava contro di se' i mostri della stanza.
    from world.grazia import in_grazia
    if in_grazia(attaccante):
        return
    if not npc_attaccato.attributes.has("bestiario_chiave") or not npc_attaccato.location:
        return
    for altro in list(npc_attaccato.location.contents):
        if (
            altro is not npc_attaccato
            and altro is not attaccante
            and altro.attributes.has("bestiario_chiave")
            and getattr(altro, "vivo", False)
            and altro.db.ostile
            and not altro.db.combat_target
        ):
            altro.location.msg_contents(
                _pericolo(T("{altro} si unisce alla difesa di {difeso}!",
                            "{altro} joins in the defense of {difeso}!").format(
                    altro=N(altro), difeso=N(npc_attaccato))), exclude=[]
            )
            altro.avvia_combattimento(attaccante)


def tenta_inseguimento(cacciatore, vittima, destinazione):
    """HUNTER/TRACKER (immhelp_flags.txt: db.insegue_chi_fugge) esteso a
    QUALUNQUE movimento della vittima fuori dalla stanza, non solo alla
    fuga esplicita col comando FLEE - Fase K, pre-release, chiude un gap
    trovato in audit: prima di questa modifica bastava camminare
    normalmente (senza usare FLEE) per seminare un predatore che aveva
    gia' agganciato l'inseguimento, perche' la logica viveva solo dentro
    world/combat.py:tenta_fuga. Richiamata da
    typeclasses/rooms.py:at_object_leave per ogni personaggio che esce da
    una stanza. Resta comunque un inseguimento "a un salto per volta"
    (non teletrasporto): non implementa le varianti piu' estreme
    TELETRACKER/TELEHUNTER della fonte, scelta di design proporzionata
    dato l'impatto gia' alto della sola estensione multi-stanza."""
    if not (
        getattr(cacciatore, "db", None)
        and cacciatore.db.insegue_chi_fugge
        and cacciatore.db.combat_target == vittima
        and getattr(cacciatore, "vivo", False)
    ):
        return False
    # Audit del 15 dicembre 2026 (CMB-23): l'inseguimento portava il
    # mostro fuori dalla sua zona, dove poi restava fermo per sempre.
    from world.mostri_movimento import destinazione_nella_zona
    if not destinazione_nella_zona(cacciatore, destinazione):
        return False
    cacciatore.location.msg_contents(
        _pericolo(T("{cacciatore} insegue {vittima}!", "{cacciatore} chases {vittima}!").format(
            cacciatore=N(cacciatore), vittima=N(vittima))), exclude=[])
    cacciatore.move_to(destinazione, quiet=True)
    destinazione.msg_contents(
        _pericolo(T("{cacciatore} arriva all'inseguimento!", "{cacciatore} arrives in pursuit!").format(
            cacciatore=N(cacciatore))), exclude=[])
    cacciatore.avvia_combattimento(vittima)
    return True


# ---------------------------------------------------------------------
# Oro dei mostri
# ---------------------------------------------------------------------
# Audit del 15 dicembre 2026 (ECO-17), decisione dell'utente: l'oro
# entrava nel gioco solo dalle missioni, e i 52 negozi restavano
# inutilizzabili per ore. Ora ogni mostro del bestiario lascia, morendo
# per mano di un giocatore, un po' d'oro proporzionato al suo livello:
# fra ORO_MOSTRO_MIN_PER_LIVELLO e ORO_MOSTRO_MAX_PER_LIVELLO per livello
# (un ghoul di livello 8: 8-24 oro; uno shoggoth di livello 25: 25-75).
ORO_MOSTRO_MIN_PER_LIVELLO = 1
ORO_MOSTRO_MAX_PER_LIVELLO = 3


def oro_del_mostro(npc):
    """Quanto oro lascia `npc` morendo: 0 se non e' un mostro del
    bestiario (PNG di ambientazione, fuggitivi delle missioni,
    evocati)."""
    import random

    if not getattr(npc.db, "bestiario_chiave", None):
        return 0
    livello = max(1, int(npc.db.livello or 1))
    minimo = max(0, ORO_MOSTRO_MIN_PER_LIVELLO) * livello
    massimo = max(minimo, ORO_MOSTRO_MAX_PER_LIVELLO * livello)
    return random.randint(minimo, massimo)


def lascia_oro_mostro(npc, uccisore, cadavere):
    """L'oro di un mostro ucciso: con AUTOGOLD va dritto nella borsa di
    chi l'ha ucciso (diviso con il gruppo presente, se ha anche
    AUTOSPLIT); senza, resta nel cadavere come monete da raccogliere (GET
    ORO CADAVERE). Solo per uccisioni di un personaggio giocante (o di un
    suo seguace/evocato: l'oro va al padrone). Ritorna l'oro lasciato."""
    from world.pk import responsabile

    if uccisore is None:
        return 0
    chi = responsabile(uccisore)
    if not hasattr(chi, "is_typeclass") or not chi.is_typeclass("typeclasses.characters.Character", exact=False):
        return 0
    oro = oro_del_mostro(npc)
    if oro <= 0:
        return 0

    if chi.db.autogold or cadavere is None:
        gruppo = [chi]
        if chi.db.autosplit:
            from world.gruppo import membri_gruppo
            gruppo += [m for m in membri_gruppo(chi) if m is not chi and m.location == chi.location]
        quota, resto = divmod(oro, len(gruppo))
        for membro in gruppo:
            parte = quota + (resto if membro is chi else 0)
            if parte <= 0:
                continue
            membro.db.gold = (membro.db.gold or 0) + parte
            if membro is chi:
                membro.msg(T("Prendi {oro} oro da {nome}.", "You take {oro} gold from {nome}.").format(
                    oro=parte, nome=N(npc)))
            else:
                membro.msg(T("{chi} divide il bottino: ricevi {oro} oro.",
                             "{chi} splits the loot: you receive {oro} gold.").format(chi=chi.key, oro=parte))
        return oro

    from evennia.utils import create
    monete = create.create_object("typeclasses.objects.Monete", key=f"{oro} monete d'oro",  # non tradurre
                                  location=cadavere)
    monete.aliases.add(["monete", "oro"])
    imposta_inglese(monete, nome=f"{oro} gold coins", alias=("coins", "gold"))  # non tradurre
    imposta_bilingue(monete, "desc", T("Monete d'oro, ancora sporche del loro vecchio padrone.",
                                       "Gold coins, still grimy from their former owner."))
    monete.db.oro = oro
    chi.msg(T("Nel cadavere luccicano {oro} monete d'oro (GET ORO CADAVERE, o attiva AUTOGOLD).",
              "{oro} gold coins glint in the corpse (GET GOLD CORPSE, or turn on AUTOGOLD).").format(oro=oro))
    return oro
