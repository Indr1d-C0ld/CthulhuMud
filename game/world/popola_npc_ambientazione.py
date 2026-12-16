"""
Popolamento NPC di ambientazione (Fase F, ottava tornata): edifici
civici, religiosi e altri luoghi che non hanno una vera funzione di
compravendita ricevono comunque un NPC di presenza, per non restare
scenografia vuota. Nessuna meccanica speciale (a differenza di
mercanti/banca/locanda): solo un personaggio con cui la stanza prende
vita, esaminabile e con cui interagire tramite i comandi generali gia'
tradotti (say, whisper, pose...).

Copre: municipale (7), culto (7), altro senza negozio (15), aperto (3)
= 32 edifici. (Il Teatro Comunale era stato dimenticato nella prima
stesura: aggiunto in una correzione successiva.)
"""

from evennia.utils import create, search

from world.lingua import T, imposta_bilingue, imposta_inglese

# (tag_chiave, categoria_tag, nome_npc, descrizione), nome e descrizione
# in italiano e in inglese
NPC_DA_CREARE = [
    # --- Municipale (7) ---
    ("building_city_courthouse", "arkham_building", T("un usciere del tribunale", "a court usher"),
     T("Un uomo dall'aria severa, che controlla i documenti dei visitatori "
       "con una lentezza esasperante, come se il tempo non gli importasse affatto.",
       "A severe-looking man who checks visitors' papers with "
       "exasperating slowness, as if time meant nothing to him at all.")),
    ("building_city_hall", "arkham_building", T("un impiegato comunale", "a city clerk"),
     T("Un uomo dietro una scrivania sommersa di moduli, che risponde a "
       "ogni domanda proponendo un altro modulo da compilare.",
       "A man behind a desk buried in forms, who answers every "
       "question by offering yet another form to fill out.")),
    ("building_fire_department", "arkham_building", T("un vigile del fuoco di turno", "a firefighter on duty"),
     T("Un uomo in uniforme, che lucida l'ottone della pompa antincendio "
       "con una cura quasi devota.",
       "A man in uniform polishing the brass of the fire engine with "
       "almost devout care.")),
    ("building_medical_center", "arkham_building", T("un'infermiera di turno", "a nurse on duty"),
     T("Una donna dall'aria stanca ma gentile, che controlla una cartella "
       "clinica senza alzare lo sguardo.",
       "A tired but kind-looking woman checking a patient's chart "
       "without looking up.")),
    ("building_miskatonic_university", "arkham_building", T("uno studente universitario", "a university student"),
     T("Un giovane con una pila di libri sotto il braccio, sempre di corsa "
       "verso la prossima lezione.",
       "A young man with a stack of books under his arm, always "
       "hurrying to the next lecture.")),
    ("building_police_station", "arkham_building", T("un sergente di polizia", "a police sergeant"),
     T("Un uomo corpulento dietro la scrivania, che osserva ogni visitatore "
       "con sospetto professionale.",
       "A stout man behind the desk, who eyes every visitor with "
       "professional suspicion.")),
    ("building_post_office", "arkham_building", T("un impiegato delle poste", "a postal clerk"),
     T("Un uomo minuto che timbra buste con un ritmo meccanico, quasi "
       "ipnotico.",
       "A slight man stamping envelopes with a mechanical, almost "
       "hypnotic rhythm.")),

    # --- Luoghi di culto (7) ---
    ("building_asbury_methodist", "arkham_building", T("il pastore Asbury", "Pastor Asbury"),
     T("Un uomo anziano dalla voce profonda, che sistema gli inni sul "
       "leggio prima della funzione.",
       "An elderly man with a deep voice, arranging the hymnals on the "
       "lectern before the service.")),
    ("building_convent_st_teresa", "arkham_building", T("suor Agnese", "Sister Agnes"),
     T("Una suora dagli occhi gentili, che prega in silenzio, muovendo "
       "appena le labbra.",
       "A nun with gentle eyes, praying in silence, her lips barely "
       "moving.")),
    ("building_first_baptist", "arkham_building", T("il reverendo Miller", "Reverend Miller"),
     T("Un uomo energico, che prova il sermone della domenica a voce alta, "
       "da solo nella navata vuota.",
       "An energetic man rehearsing Sunday's sermon aloud, alone in "
       "the empty nave.")),
    ("building_miskatonic_synagogue", "arkham_building", T("il rabbino Cohen", "Rabbi Cohen"),
     T("Un uomo anziano immerso nella lettura di un antico testo, che alza "
       "lo sguardo solo per un attimo.",
       "An elderly man absorbed in reading an ancient text, who looks "
       "up for only a moment.")),
    ("building_st_genisius", "arkham_building", T("un sacerdote", "a priest"),
     T("Un uomo in tonaca nera, che accende candele votive una a una, con "
       "gesti lenti e misurati.",
       "A man in a black cassock lighting votive candles one by one, "
       "with slow, measured gestures.")),
    ("building_st_stanislaus", "arkham_building", T("padre Wojcik", "Father Wojcik"),
     T("Un sacerdote dall'accento marcato, molto amato dalla comunita' "
       "polacca della citta'.",
       "A priest with a heavy accent, much loved by the town's Polish "
       "community.")),
    ("building_st_toads_mission", "arkham_building", T("un volontario della missione", "a mission volunteer"),
     T("Un uomo dall'aria stanca ma paziente, che serve una zuppa calda "
       "senza fare domande.",
       "A tired but patient-looking man who serves hot soup without "
       "asking questions.")),

    # --- Altri luoghi senza negozio (14) ---
    ("building_historical_society", "arkham_building", T("un archivista", "an archivist"),
     T("Un uomo con gli occhiali spessi, che maneggia documenti ingialliti "
       "con guanti di cotone bianco.",
       "A man in thick spectacles handling yellowed documents with "
       "white cotton gloves.")),
    ("building_home_elderly", "arkham_building", T("un'infermiera dell'ospizio", "a nurse from the home"),
     T("Una donna paziente, che ascolta i racconti degli ospiti anche "
       "quando li ha gia' sentiti decine di volte.",
       "A patient woman who listens to the residents' stories even "
       "when she has already heard them dozens of times.")),
    ("building_institute_of_art", "arkham_building", T("un curatore", "a curator"),
     T("Un uomo elegante, che osserva ogni visitatore con la stessa "
       "attenzione critica riservata ai quadri.",
       "An elegant man who studies every visitor with the same "
       "critical attention he reserves for the paintings.")),
    ("building_museum_history", "arkham_building", T("una guida del museo", "a museum guide"),
     T("Una donna che recita la stessa spiegazione ai visitatori con un "
       "entusiasmo sempre identico, giorno dopo giorno.",
       "A woman who recites the same explanation to visitors with an "
       "enthusiasm that never changes, day after day.")),
    ("building_observatory", "arkham_building", T("un astronomo", "an astronomer"),
     T("Un uomo con gli occhi arrossati dalle troppe notti passate al "
       "telescopio, che annota posizioni celesti su un taccuino.",
       "A man with eyes reddened by too many nights at the telescope, "
       "noting celestial positions in a notebook.")),
    ("building_arkham_observer", "arkham_building", T("un giornalista", "a reporter"),
     T("Un uomo con le maniche arrotolate e le dita macchiate d'inchiostro, "
       "sempre alla ricerca della prossima notizia.",
       "A man with rolled-up sleeves and ink-stained fingers, always "
       "on the hunt for the next story.")),
    ("building_passenger_docks", "arkham_building", T("un marinaio", "a sailor"),
     T("Un uomo dal passo ondeggiante, che carica casse fischiettando una "
       "melodia straniera.",
       "A man with a rolling gait, loading crates while whistling a "
       "foreign tune.")),
    ("building_pugilists_club", "arkham_building", T("un allenatore di pugilato", "a boxing trainer"),
     T("Un uomo con il naso rotto piu' di una volta, che osserva gli "
       "incontri immaginari con occhio esperto.",
       "A man whose nose has been broken more than once, watching "
       "imaginary bouts with an expert eye.")),
    ("building_skeptical_minds", "arkham_building", T("un membro della società", "a member of the society"),
     T("Un uomo dall'aria compita, pronto a spiegare con dovizia di "
       "dettagli perche' l'ultimo fantasma avvistato in citta' sia solo un "
       "trucco di luce.",
       "A prim-looking man, ready to explain in painstaking detail why "
       "the latest ghost sighted in town is nothing but a trick of the "
       "light.")),
    ("building_town_auction_hall", "arkham_building", T("il banditore", "the auctioneer"),
     T("Un uomo dalla voce potente, che batte il martelletto con gesti "
       "teatrali anche quando la sala e' vuota.",
       "A man with a booming voice, who bangs his gavel with "
       "theatrical gestures even when the hall is empty.")),
    ("building_train_station", "arkham_building", T("un capostazione", "a stationmaster"),
     T("Un uomo con un orologio da tasca sempre in mano, che controlla gli "
       "orari con precisione ossessiva.",
       "A man with a pocket watch always in hand, checking the "
       "timetables with obsessive precision.")),
    ("building_old_guild_hall", "arkham_building", T("un custode", "a caretaker"),
     T("Un uomo anziano che spazza il pavimento della sala, ricordando ad "
       "alta voce tempi che nessun altro sembra ricordare.",
       "An old man sweeping the floor of the hall, recalling aloud "
       "times nobody else seems to remember.")),
    ("building_christmas_grotto", "arkham_building", T("uno degli elfi di Pearson", "one of Pearson's elves"),
     T("Una figura vestita di rosso e verde, che sorride sempre un po' "
       "troppo a lungo per essere del tutto rassicurante.",
       "A figure dressed in red and green, who always smiles a little "
       "too long to be entirely reassuring.")),
    ("building_whpl_radio", "arkham_building", T("uno speaker radiofonico", "a radio announcer"),
     T("Un uomo con una voce impostata da professionista, che prova le "
       "battute di apertura del notiziario serale davanti al microfono spento.",
       "A man with a professionally trained voice, rehearsing the "
       "opening lines of the evening news in front of the switched-off "
       "microphone.")),
    ("building_community_theatre", "arkham_building", T("un attore di passaggio", "a traveling actor"),
     T("Un uomo che recita da solo un monologo sul palco vuoto, provando "
       "gesti ampi per una platea che questa sera non c'e' ancora.",
       "A man reciting a monologue alone on the empty stage, trying "
       "out sweeping gestures for an audience that has not yet arrived "
       "tonight.")),

    # --- Luoghi all'aperto (3) ---
    ("building_municipal_park", "arkham_building", T("un giardiniere", "a gardener"),
     T("Un uomo che pota le siepi con calma, ignorando i pettegolezzi che "
       "i passanti si scambiano nei suoi pressi.",
       "A man calmly trimming the hedges, ignoring the gossip "
       "passersby trade around him.")),
    ("building_assyrian_gardens", "arkham_building", T("un custode dei giardini", "a garden keeper"),
     T("Un uomo silenzioso che innaffia le piante esotiche con un "
       "innaffiatoio consumato dal tempo.",
       "A silent man watering the exotic plants with a time-worn "
       "watering can.")),
    ("building_olde_towne_cemetery", "arkham_building", T("il custode del cimitero", "the cemetery caretaker"),
     T("Un uomo curvo dagli anni, che conosce ogni nome inciso sulle "
       "lapidi meglio dei propri parenti.",
       "A man bent with age, who knows every name carved on the "
       "headstones better than those of his own relatives.")),
]


# Alias inglesi in piu' oltre all'ultima parola del nome inglese
# ("a court usher" -> "usher"), che si aggiunge da sola.
ALIAS_EN_EXTRA = {
    "building_medical_center": ("nurse",),
    "building_home_elderly": ("nurse",),
    "building_christmas_grotto": ("elf",),
    "building_skeptical_minds": ("member", "skeptic"),
    "building_fire_department": ("firefighter", "fireman"),
    "building_passenger_docks": ("sailor",),
    "building_whpl_radio": ("announcer",),
    "building_community_theatre": ("actor",),
    "building_assyrian_gardens": ("keeper",),
}


def _allinea(npc, tag_chiave, nome, descrizione):
    """Nome e descrizione inglesi dell'NPC (idempotente). Un NPC con un
    nome diverso da quello previsto (un mercante, o cambiato a mano) non
    si tocca."""
    if npc.key != nome.per("it"):
        return
    nome_en = nome.per("en")
    alias = (nome_en.split()[-1].lower(),) + ALIAS_EN_EXTRA.get(tag_chiave, ())
    imposta_inglese(npc, nome=nome_en, alias=alias)
    imposta_bilingue(npc, "desc", descrizione)


def _crea_npc_ambientazione(location, nome, descrizione, tag_chiave=None):
    npc = create.create_object(
        "typeclasses.npcs.NPC",
        key=nome.per("it"),
        location=location,
    )
    _allinea(npc, tag_chiave, nome, descrizione)
    npc.db.ostile = False
    npc.db.is_practice_trainer = False
    return npc


def popola_npc_ambientazione():
    """
    Crea (se non esiste gia' un NPC in quella stanza) un NPC di
    ambientazione per ognuno dei 31 edifici elencati. Idempotente:
    controlla se la stanza ha gia' un NPC prima di crearne uno nuovo
    (a prescindere che sia un mercante o un NPC di ambientazione - una
    stanza non deve avere piu' di un abitante fisso). A quello gia'
    presente, se e' il suo NPC di ambientazione, da' nome e descrizione
    inglesi.
    """
    creati = []
    saltati = []
    for tag_chiave, categoria, nome, descrizione in NPC_DA_CREARE:
        stanze = search.search_tag(tag_chiave, category=categoria)
        if not stanze:
            continue
        stanza = stanze[0]
        esistente = [
            obj for obj in stanza.contents
            if obj.is_typeclass("typeclasses.npcs.NPC", exact=False)
        ]
        if esistente:
            for npc in esistente:
                _allinea(npc, tag_chiave, nome, descrizione)
            saltati.append((stanza.key, esistente[0].key))
            creati.append(esistente[0])
            continue
        creati.append(_crea_npc_ambientazione(stanza, nome, descrizione, tag_chiave))
    return creati, saltati
