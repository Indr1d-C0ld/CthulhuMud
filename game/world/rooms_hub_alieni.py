"""
Le quattro aree dei punti di partenza non umani (audit pre-beta).

Perche' esiste questo modulo. Le stanze di RECALL/RESPAWN/MORGUE create
da world/rooms_newbie.py nascevano senza alcuna uscita, e la creazione
del personaggio vi colloca il giocatore: chi sceglieva una professione
legata a Profondi, Mi-Go, Yuggoth o Yithiani nasceva in una stanza da
cui era letteralmente impossibile muoversi. L'hub umano della Miskatonic
e' stato agganciato alla Arkham gia' costruita (vedi
world/rooms_newbie.py:collega_hub_al_mondo); questi quattro invece non
avevano alcuna area a cui agganciarsi, e vengono costruiti qui.

NOTA DI METODO, come per Arkham, Ulthar e il sottomarino: il sito
originale non pubblica alcuna mappa di queste zone. Le stanze sono
percio' una scelta di design di questo porting, costruita sui testi di
Lovecraft invece che su materiale della fonte:

- Y'ha-nthlei e' la citta' ciclopica sommersa al largo della Barriera
  del Diavolo, davanti a Innsmouth, dove regnano Padre Dagon e Madre
  Hydra ("La maschera di Innsmouth").
- I Mi-Go sono i funghi di Yuggoth che trasportano cervelli umani dentro
  cilindri metallici, e operano in luoghi appartati ("Colui che
  sussurrava nelle tenebre"): da qui l'attracco sopra un cimitero.
- Yuggoth e' il loro mondo d'origine ai margini del sistema solare, di
  terrazze nere, fiumi di pece e torri senza finestre (Fungi from
  Yuggoth).
- La Grande Razza di Yith custodisce negli archivi della propria citta'
  la storia di ogni epoca, e sotto alcune botole sigillate tiene chiuso
  cio' che non ha mai saputo sconfiggere ("L'ombra venuta dal tempo").

Gli agganci al resto del mondo sono anch'essi scelte dichiarate: la
Barriera del Diavolo emerge nel mare aperto gia' costruito fra Arkham e
il Cairo; la nave madre staziona sopra il cimitero della Citta' Vecchia
di Arkham; Yuggoth si raggiunge dalla nave, come vuole la sua stessa
natura di vascello interplanetario; la biblioteca Yithiana, che nel
tempo profondo non sarebbe raggiungibile a piedi, si apre invece sulle
Dreamlands - l'unico luogo del gioco in cui la distanza e' mentale
prima che fisica.
"""

from evennia.utils import create, search

from world.altri_mondi_lingua import allinea, it
from world.lingua import T

TAG_CATEGORY = "hub_alieno_room"

# ---------------------------------------------------------------------
# Definizione delle quattro aree
#
# Ogni area dichiara:
#   "stanze":  chiave_tag -> (nome, descrizione)
#   "collegamenti": (chiave_a, chiave_b, nome_uscita_a_b, nome_uscita_b_a)
#       dove una chiave puo' essere anche "hub:<ruolo>" per riferirsi
#       alla stanza di recall/respawn/morgue gia' creata in rooms_newbie
#   "ancora": (nome della stanza del mondo, chiave locale,
#              nome uscita verso il mondo, nome uscita di ritorno)
# ---------------------------------------------------------------------

AREE = {
    # -----------------------------------------------------------------
    "yhanthlei": {
        "stanze": {
            "terrazze": (
                T("Le Terrazze Ciclopiche di Y'ha-nthlei",
                  "The Cyclopean Terraces of Y'ha-nthlei"),
                T("Gradoni di basalto troppo vasti per mani umane scendono nel buio "
                  "verde dell'oceano, incrostati di conchiglie e di un oro che non "
                  "annerisce mai. Sagome pallide sciamano fra le colonne, e nessuna "
                  "di esse ha piu' bisogno di risalire a respirare.",
                  "Basalt tiers too vast for human hands descend into the green "
                  "darkness of the ocean, crusted with shells and with a gold that "
                  "never tarnishes. Pale shapes swarm among the columns, and none of "
                  "them needs to rise for air anymore."),
            ),
            "tempio_dagon": (
                T("Il Tempio di Padre Dagon", "The Temple of Father Dagon"),
                T("Una sala sommersa dove l'acqua stessa sembra piu' densa. "
                  "Sull'altare, offerte di pesce e di cose che pesce non sono. "
                  "Qualcosa di enorme si muove appena, oltre il limite della luce, "
                  "e preferiresti credere che sia una corrente.",
                  "A sunken hall where the water itself seems denser. On the altar, "
                  "offerings of fish and of things that are not fish. Something "
                  "enormous stirs faintly, just beyond the edge of the light, and you "
                  "would rather believe it is a current."),
            ),
            "tempio_hydra": (
                T("Il Tempio di Madre Hydra", "The Temple of Mother Hydra"),
                T("Gemello del tempio di Dagon, ma tappezzato di uova opalescenti "
                  "disposte in file ordinate come in un archivio. Chi nasce qui "
                  "somiglia a un uomo per i primi anni, poi sempre meno.",
                  "Twin to the temple of Dagon, but lined with opalescent eggs set out "
                  "in tidy rows as in an archive. Those born here look like men for "
                  "their first years, then less and less."),
            ),
            "giardini": (
                T("I Giardini di Corallo Nero", "The Black Coral Gardens"),
                T("Rami di corallo scuro come ferro battuto formano un labirinto "
                  "lento, dove i Profondi coltivano molluschi grandi quanto un "
                  "uomo. Fra i rami si intravedono ossa, alcune con ancora "
                  "addosso brandelli di lana cerata.",
                  "Branches of coral as dark as wrought iron form a slow labyrinth, "
                  "where the Deep Ones farm mollusks as large as a man. Among the "
                  "branches you glimpse bones, some still wearing shreds of oilskin."),
            ),
            "barriera": (
                T("La Barriera del Diavolo", "Devil Reef"),
                T("La cresta rocciosa che affiora appena sotto la superficie, al "
                  "largo di Innsmouth. Da qui l'acqua sale verso la luce e il "
                  "rumore delle onde; verso il basso, invece, si apre il pozzo "
                  "scuro che porta alla citta'. I pescatori del continente sanno "
                  "di non gettare le reti da queste parti.",
                  "The rocky ridge that lies just beneath the surface, off Innsmouth. "
                  "From here the water rises toward the light and the noise of the "
                  "waves; downward, instead, opens the dark shaft that leads to the "
                  "city. The fishermen of the mainland know not to cast their nets "
                  "around here."),
            ),
            "mercato": (
                T("Il Mercato delle Conchiglie", "The Shell Market"),
                T("Banchi di pietra levigata dove i Profondi barattano cio' che "
                  "l'oceano concede e cio' che le navi perdono. L'oro di Innsmouth "
                  "e' ammucchiato con la noncuranza che si riserva alla sabbia: "
                  "qui vale come ornamento, non come ricchezza.",
                  "Stalls of polished stone where the Deep Ones barter what the ocean "
                  "grants and what ships lose. Innsmouth gold is heaped with the "
                  "carelessness one keeps for sand: here it counts as ornament, not as "
                  "wealth."),
            ),
            "consiglio": (
                T("La Sala del Consiglio dei Vecchi", "The Hall of the Council of Elders"),
                T("Seggi di basalto disposti in cerchio, quasi tutti occupati da "
                  "figure cosi' antiche e cosi' immobili che le incrostazioni le "
                  "hanno saldate al proprio posto. Nessuno di loro dorme: "
                  "semplicemente, non hanno piu' nulla da dirsi in fretta.",
                  "Basalt seats set in a circle, almost all occupied by figures so "
                  "ancient and so still that the encrustations have welded them to "
                  "their places. None of them sleeps: they simply no longer have "
                  "anything to say to one another in a hurry."),
            ),
            "pozzo": (
                T("Il Pozzo Cieco", "The Blind Shaft"),
                T("Un varco circolare nella roccia, oltre il quale la "
                  "bioluminescenza della citta' non arriva. I Profondi vi hanno "
                  "inciso attorno un segno che, in qualunque lingua lo si legga, "
                  "vuol dire la stessa cosa: piu' in la' non si torna a nuoto. "
                  "Chi attraversa ha gia' deciso.",
                  "A circular opening in the rock, beyond which the bioluminescence of "
                  "the city does not reach. The Deep Ones have carved around it a sign "
                  "that, in whatever language you read it, means the same thing: "
                  "beyond here you do not swim back. Whoever crosses has already "
                  "decided."),
            ),
            "rovine": (
                T("Le Rovine Pre-Umane", "The Pre-Human Ruins"),
                T("Cio' che resta di una citta' che era antica quando Y'ha-nthlei "
                  "fu fondata sopra di essa. Gli angoli delle mura non tornano, "
                  "come se la geometria di chi le innalzo' non fosse la stessa "
                  "che regge quest'acqua. Qualcosa qui sotto e' rimasto.",
                  "What remains of a city that was ancient when Y'ha-nthlei was "
                  "founded on top of it. The angles of the walls do not add up, as if "
                  "the geometry of those who raised them were not the same that holds "
                  "up this water. Something down here has stayed behind."),
            ),
            "abisso": (
                T("L'Orlo dell'Abisso", "The Edge of the Abyss"),
                T("Oltre l'ultima terrazza il fondale finisce di colpo e comincia "
                  "una fossa senza fondo conosciuto. Dal basso sale un tepore che "
                  "l'acqua profonda non dovrebbe avere, e un suono lentissimo, "
                  "regolare, che somiglia troppo a un respiro.",
                  "Beyond the last terrace the seabed ends abruptly and a trench with "
                  "no known bottom begins. From below rises a warmth that deep water "
                  "should not have, and a very slow, regular sound that resembles a "
                  "breath far too closely."),
            ),
        },
        "collegamenti": [
            ("hub:recall", "terrazze", "terrazze", "nido"),  # non tradurre
            ("terrazze", "tempio_dagon", "tempio di dagon", "terrazze"),  # non tradurre
            ("terrazze", "tempio_hydra", "tempio di hydra", "terrazze"),  # non tradurre
            ("terrazze", "giardini", "giardini", "terrazze"),  # non tradurre
            ("terrazze", "barriera", "su", "giu"),  # non tradurre
            ("terrazze", "mercato", "mercato", "terrazze"),  # non tradurre
            ("terrazze", "consiglio", "consiglio", "terrazze"),  # non tradurre
            ("giardini", "pozzo", "pozzo cieco", "indietro"),  # non tradurre
            ("pozzo", "abisso", "abisso", "pozzo"),  # non tradurre
            ("pozzo", "rovine", "rovine", "pozzo"),  # non tradurre
            ("hub:respawn", "terrazze", "fuori", "infermeria"),  # non tradurre
            ("hub:morgue", "terrazze", "fuori", "obitorio"),  # non tradurre
        ],
        "ancora": ("In Mare Aperto", "barriera", "emergi", "immergiti"),  # non tradurre
    },
    # -----------------------------------------------------------------
    "migo_mothership": {
        "stanze": {
            "volta_cilindri": (
                T("La Volta dei Cilindri", "The Vault of Cylinders"),
                T("Scaffalature metalliche salgono oltre la portata dello sguardo, "
                  "ciascuna piena di cilindri lucidi grandi quanto un secchio. A "
                  "ognuno sono avvitati tre strumenti: uno per udire, uno per "
                  "parlare, uno per vedere. Quasi tutti sono spenti. Quasi.",
                  "Metal shelving rises beyond the reach of sight, each shelf full of "
                  "shiny cylinders as large as a bucket. Three instruments are screwed "
                  "to each one: one to hear, one to speak, one to see. Almost all of "
                  "them are switched off. Almost."),
            ),
            "sala_chirurgica": (
                T("Sala Chirurgica Mi-Go", "Mi-Go Surgery"),
                T("Un tavolo inclinato, scanalature per il drenaggio, e strumenti "
                  "posati in ordine perfetto - tutti pensati per chele, non per "
                  "dita. L'operazione, assicurano i ronzii, non e' fatale: il "
                  "corpo e' semplicemente la parte che non viene portata via.",
                  "A tilted table, drainage grooves, and instruments laid out in "
                  "perfect order - all designed for claws, not for fingers. The "
                  "operation, the buzzing assures you, is not fatal: the body is "
                  "simply the part that is not taken away."),
            ),
            "blister": (
                T("Blister di Osservazione", "Observation Blister"),
                T("Una bolla trasparente sporgente dallo scafo. Sotto, la campagna "
                  "del Massachusetts di notte; sopra, stelle che da qui non "
                  "formano piu' le costellazioni che credevi di conoscere. Una di "
                  "esse, molto fioca e molto lontana, e' casa per chi pilota.",
                  "A transparent bubble jutting out from the hull. Below, the "
                  "Massachusetts countryside at night; above, stars that from here no "
                  "longer form the constellations you thought you knew. One of them, "
                  "very faint and very far, is home to those who fly this ship."),
            ),
            "deposito": (
                T("Il Deposito dei Congegni", "The Device Depot"),
                T("File di contenitori aperti, ciascuno con dentro strumenti che "
                  "non hanno un nome umano. Un Mi-Go tiene il registro di cio' che "
                  "entra e di cio' che esce, e talvolta scambia volentieri: la "
                  "Terra produce materiali che su Yuggoth non crescono.",
                  "Rows of open containers, each holding instruments that have no "
                  "human name. A Mi-Go keeps a record of what comes in and what goes "
                  "out, and sometimes trades willingly: Earth produces materials that "
                  "do not grow on Yuggoth."),
            ),
            "camera_ali": (
                T("La Camera delle Ali", "The Wing Chamber"),
                T("Qui i Mi-Go riparano le proprie membrane dopo i passaggi "
                  "nell'etere. L'aria sa di ozono e di qualcosa di organico che "
                  "brucia piano. Sulle rastrelliere, ali di ricambio - e non tutte "
                  "appartenevano a chi le indossera'.",
                  "Here the Mi-Go mend their membranes after their passages through "
                  "the ether. The air smells of ozone and of something organic slowly "
                  "burning. On the racks, spare wings - and not all of them belonged "
                  "to those who will wear them."),
            ),
            "condotto": (
                T("Il Condotto Inferiore", "The Lower Duct"),
                T("Un passaggio stretto che scende verso la stiva. Il ronzio "
                  "cambia tono qui: diventa piu' basso, quasi un avvertimento. "
                  "Sulla paratia, simboli incisi che l'equipaggio evita di "
                  "guardare mentre passa.",
                  "A narrow passage that descends toward the hold. The buzzing changes "
                  "pitch here: it becomes lower, almost a warning. On the bulkhead, "
                  "carved symbols that the crew avoids looking at as they pass."),
            ),
            "stiva": (
                T("La Stiva dei Campioni", "The Specimen Hold"),
                T("Gabbie e vasche allineate, alcune vuote, alcune no. I campioni "
                  "provengono da mondi diversi e sono tenuti vivi perche' morti "
                  "non servirebbero. Qualcuno di loro, dietro il vetro, ti guarda "
                  "con un'espressione che riconosci troppo bene.",
                  "Cages and tanks in rows, some empty, some not. The specimens come "
                  "from different worlds and are kept alive because dead they would be "
                  "of no use. One of them, behind the glass, looks at you with an "
                  "expression you recognize all too well."),
            ),
            "baia": (
                T("Baia di Attracco", "Docking Bay"),
                T("Il portellone inferiore della nave madre, aperto sul vuoto. Le "
                  "ali membranose non servono qui dentro: ci si lascia semplicemente "
                  "cadere verso il basso, o si entra nel condotto che porta altrove "
                  "nel sistema solare.",
                  "The lower hatch of the mothership, open onto the void. Membranous "
                  "wings are of no use in here: you simply let yourself drop downward, "
                  "or enter the duct that leads elsewhere in the solar system."),
            ),
        },
        "collegamenti": [
            ("hub:recall", "volta_cilindri", "volta", "corridoio"),  # non tradurre
            ("volta_cilindri", "sala_chirurgica", "sala chirurgica", "volta"),  # non tradurre
            ("volta_cilindri", "blister", "blister", "volta"),  # non tradurre
            ("hub:recall", "baia", "baia", "corridoio"),  # non tradurre
            ("volta_cilindri", "deposito", "deposito", "volta"),  # non tradurre
            ("volta_cilindri", "camera_ali", "camera delle ali", "volta"),  # non tradurre
            ("baia", "condotto", "condotto inferiore", "baia"),  # non tradurre
            ("condotto", "stiva", "stiva", "condotto"),  # non tradurre
            ("hub:morgue", "volta_cilindri", "fuori", "riciclaggio"),  # non tradurre
        ],
        "ancora": ("Il Cimitero della Citta' Vecchia", "baia", "discendi", "risali"),  # non tradurre
    },
    # -----------------------------------------------------------------
    "yuggoth_training": {
        "stanze": {
            "terrazze_nere": (
                T("Le Terrazze Nere di Yuggoth", "The Black Terraces of Yuggoth"),
                T("Gradinate di pietra scura si rincorrono fino all'orizzonte "
                  "vicinissimo di un mondo piccolo e freddo. Il sole e' una stella "
                  "fra le altre, appena piu' luminosa. Nulla qui e' stato "
                  "costruito per essere guardato da occhi.",
                  "Tiers of dark stone chase one another to the very near horizon of a "
                  "small, cold world. The sun is a star among the others, only "
                  "slightly brighter. Nothing here was built to be looked at by eyes."),
            ),
            "fiume_pece": (
                T("Il Fiume di Pece", "The River of Pitch"),
                T("Un corso nero e lentissimo attraversa le terrazze, cosi' freddo "
                  "che scorrere sembra una sua concessione. Sulla superficie "
                  "galleggiano forme che si disfano e si ricompongono, e non e' "
                  "chiaro se siano vive o soltanto molto pazienti.",
                  "A black, sluggish stream crosses the terraces, so cold that flowing "
                  "seems a concession on its part. On its surface float shapes that "
                  "come apart and re-form, and it is not clear whether they are alive "
                  "or merely very patient."),
            ),
            "giardini_fungini": (
                T("I Giardini Fungini", "The Fungus Gardens"),
                T("Distese di funghi alti come alberi, coltivati in file "
                  "geometriche. Alcuni emettono una luce debole e pulsante; altri "
                  "si voltano piano al tuo passaggio, benche' non abbiano nulla "
                  "con cui voltarsi.",
                  "Expanses of mushrooms as tall as trees, grown in geometric rows. "
                  "Some give off a faint, pulsing light; others turn slowly as you "
                  "pass, though they have nothing to turn with."),
            ),
            "mercato_fungino": (
                T("Il Mercato Fungino", "The Fungus Market"),
                T("Sotto una volta di miceli intrecciati, i Mi-Go scambiano "
                  "colture, utensili e sostanze. Nessuno contratta a voce: il "
                  "prezzo viene ronzato, e chi non sa ronzare paga quello che gli "
                  "viene detto.",
                  "Under a vault of woven mycelium, the Mi-Go trade cultures, tools "
                  "and substances. No one haggles out loud: the price is buzzed, and "
                  "whoever cannot buzz pays what they are told."),
            ),
            "miniere": (
                T("Le Miniere di Tok'l", "The Mines of Tok'l"),
                T("Gallerie scavate nella pietra nera per estrarre il metallo con "
                  "cui i Mi-Go costruiscono i loro cilindri. Il minerale non "
                  "riflette la luce: la assorbe, e restituisce al suo posto un "
                  "leggero tepore che sulle dita resta per ore.",
                  "Tunnels dug into the black stone to extract the metal from which "
                  "the Mi-Go build their cylinders. The ore does not reflect light: it "
                  "absorbs it, and gives back in its place a faint warmth that lingers "
                  "on the fingers for hours."),
            ),
            "cava": (
                T("La Cava Esterna", "The Outer Quarry"),
                T("L'imboccatura a cielo aperto delle miniere, dove il vento "
                  "sottile di Yuggoth solleva polvere nera. Le squadre di "
                  "estrazione si fermano sempre qui prima di scendere, e chi "
                  "risale conta i compagni prima di togliersi la maschera.",
                  "The open-air mouth of the mines, where the thin wind of Yuggoth "
                  "raises black dust. The mining crews always stop here before going "
                  "down, and those who come back up count their companions before "
                  "taking off their masks."),
            ),
            "fondo": (
                T("Il Fondo della Miniera", "The Bottom of the Mine"),
                T("L'ultimo livello, dove lo scavo si e' fermato di colpo e non e' "
                  "mai ripreso. La parete di fondo non e' pietra: e' liscia, "
                  "curva, e cede appena sotto la mano, come se dall'altra parte "
                  "qualcosa respirasse contro di essa.",
                  "The last level, where the digging stopped abruptly and never "
                  "resumed. The far wall is not stone: it is smooth, curved, and "
                  "yields slightly under the hand, as if something on the other side "
                  "were breathing against it."),
            ),
            "torre": (
                T("La Torre Senza Finestre", "The Windowless Tower"),
                T("Un cilindro di pietra nera che sale per centinaia di metri, "
                  "senza un'apertura, senza una giuntura. Chi la abita non ha "
                  "bisogno di vedere fuori: sa gia' cosa c'e', avendolo in gran "
                  "parte messo li'.",
                  "A cylinder of black stone rising for hundreds of feet, without an "
                  "opening, without a seam. Those who dwell in it have no need to look "
                  "outside: they already know what is there, having put most of it "
                  "there themselves."),
            ),
        },
        "collegamenti": [
            ("hub:recall", "terrazze_nere", "fuori", "struttura"),  # non tradurre
            ("terrazze_nere", "fiume_pece", "fiume", "terrazze"),  # non tradurre
            ("terrazze_nere", "giardini_fungini", "giardini", "terrazze"),  # non tradurre
            ("terrazze_nere", "torre", "torre", "terrazze"),  # non tradurre
            ("terrazze_nere", "mercato_fungino", "mercato", "terrazze"),  # non tradurre
            ("terrazze_nere", "cava", "cava", "terrazze"),  # non tradurre
            ("cava", "miniere", "miniere", "cava"),  # non tradurre
            ("miniere", "fondo", "fondo", "miniere"),  # non tradurre
            ("hub:morgue", "terrazze_nere", "fuori", "camera medica"),  # non tradurre
        ],
        # Yuggoth si raggiunge dalla nave madre: e' il vascello a fare la
        # spola, come nei testi.
        # Il nome dell'uscita e' "yuggoth" e non "condotto": nella baia esiste
        # gia' un "condotto inferiore" che porta alla stiva, e due uscite dal
        # nome quasi identico nella stessa stanza si scambiano per sbaglio.
        "ancora_interna": ("migo_mothership", "baia", "terrazze_nere", "yuggoth", "nave madre"),  # non tradurre
    },
    # -----------------------------------------------------------------
    "yithian_library": {
        "stanze": {
            "navata": (
                T("La Grande Biblioteca - Navata Centrale", "The Great Library - Central Nave"),
                T("Corridoi di basalto larghi come strade, fiancheggiati da casse "
                  "metalliche alte tre volte un uomo. Ogni cassa contiene il "
                  "resoconto di un'epoca, scritto da qualcuno che quell'epoca "
                  "l'ha visitata di persona, occupando corpi presi in prestito.",
                  "Basalt corridors as wide as streets, lined with metal cases three "
                  "times the height of a man. Each case holds the account of an age, "
                  "written by someone who visited that age in person, occupying "
                  "borrowed bodies."),
            ),
            "archivi": (
                T("Gli Archivi delle Ere", "The Archives of the Ages"),
                T("Qui sono raccolti i volumi delle ere che non sono ancora "
                  "avvenute. Alcuni dorsi portano date che riconosceresti; uno di "
                  "essi, se lo cercassi, porterebbe la tua. La Grande Razza "
                  "considera scortese impedirtelo, e altrettanto scortese "
                  "avvertirti.",
                  "Here are gathered the volumes of the ages that have not yet come to "
                  "pass. Some spines bear dates you would recognize; one of them, if "
                  "you looked for it, would bear yours. The Great Race considers it "
                  "rude to stop you, and just as rude to warn you."),
            ),
            "torre_basalto": (
                T("La Torre di Basalto", "The Basalt Tower"),
                T("Dall'alto della torre si vede la citta' estendersi fino al "
                  "deserto: cupole, rampe curve al posto delle scale, e non una "
                  "sola linea retta dove un essere umano ne metterebbe una. Il "
                  "cielo ha un colore che non ricorderai bene, dopo.",
                  "From the top of the tower you can see the city stretching out to "
                  "the desert: domes, curved ramps instead of stairs, and not a single "
                  "straight line where a human being would put one. The sky is a color "
                  "you will not remember well, afterward."),
            ),
            "curatori": (
                T("Il Banco dei Curatori", "The Curators' Counter"),
                T("Un lungo piano di metallo dove la Grande Razza fornisce a chi "
                  "consulta gli strumenti necessari: lastre vergini, stili, "
                  "lenti. Nulla viene regalato - ogni cosa e' annotata, e "
                  "l'annotazione durera' piu' di te.",
                  "A long metal counter where the Great Race provides those who "
                  "consult with the tools they need: blank plates, styluses, lenses. "
                  "Nothing is given away - everything is noted down, and the note will "
                  "outlast you."),
            ),
            "macchine": (
                T("La Sala delle Macchine Ronzanti", "The Hall of Humming Machines"),
                T("Congegni alti come case, di funzione ignota, che ronzano a un "
                  "ritmo lentissimo e regolare. Un Yithiano vi si accosta ogni "
                  "tanto per correggere qualcosa di impercettibile. Si dice che "
                  "misurino quanto manca.",
                  "Devices as tall as houses, of unknown function, humming to a very "
                  "slow, regular rhythm. Now and then a Yithian approaches to correct "
                  "something imperceptible. It is said that they measure how much time "
                  "is left."),
            ),
            "discesa": (
                T("Il Corridoio Discendente", "The Descending Corridor"),
                T("Una rampa curva che scende sotto il livello degli archivi. Le "
                  "lastre alle pareti, qui, non raccontano ere: sono avvisi. La "
                  "Grande Razza non usa avvisi per le cose che sa di poter "
                  "gestire.",
                  "A curved ramp that descends below the level of the archives. The "
                  "plates on the walls, here, do not tell of ages: they are warnings. "
                  "The Great Race does not use warnings for things it knows it can "
                  "handle."),
            ),
            "livelli_inferiori": (
                T("I Livelli Inferiori", "The Lower Levels"),
                T("Corridoi che la citta' ha murato e riaperto piu' volte, sempre "
                  "dall'alto. L'aria si muove senza che ci sia una corrente, e in "
                  "alcuni punti la polvere sul pavimento e' stata spostata da "
                  "qualcosa di largo che non ha lasciato impronte.",
                  "Corridors that the city has walled up and reopened many times, "
                  "always from above. The air moves without there being any draft, and "
                  "in some places the dust on the floor has been shifted by something "
                  "broad that left no footprints."),
            ),
            "botola": (
                T("La Botola Sigillata", "The Sealed Trapdoor"),
                T("Una lastra circolare di pietra chiusa da sigilli piu' antichi "
                  "della citta' stessa, in un corridoio che nessuno percorre "
                  "volentieri. La Grande Razza ha vinto ogni guerra tranne una, e "
                  "quella che non ha vinto e' stata soltanto rinchiusa. Di tanto "
                  "in tanto, da sotto, arriva un soffio d'aria.",
                  "A circular slab of stone closed with seals older than the city "
                  "itself, in a corridor no one walks willingly. The Great Race has "
                  "won every war but one, and the one it did not win was merely locked "
                  "away. Every so often, from below, comes a breath of air."),
            ),
        },
        "collegamenti": [
            ("hub:recall", "navata", "biblioteca", "giardino"),  # non tradurre
            ("navata", "archivi", "archivi", "navata"),  # non tradurre
            ("navata", "torre_basalto", "torre", "navata"),  # non tradurre
            ("navata", "curatori", "curatori", "navata"),  # non tradurre
            ("navata", "macchine", "macchine", "navata"),  # non tradurre
            ("navata", "discesa", "corridoio discendente", "navata"),  # non tradurre
            ("discesa", "botola", "botola", "discesa"),  # non tradurre
            ("discesa", "livelli_inferiori", "livelli inferiori", "discesa"),  # non tradurre
            ("hub:morgue", "navata", "fuori", "infermeria"),  # non tradurre
        ],
        "ancora": ("Il Crocevia delle Dreamlands", "torre_basalto", "varco", "biblioteca yithiana"),  # non tradurre
    },
}


# Le uscite che non sono direzioni, in inglese: nome italiano ->
# (nome inglese, alias inglesi in piu'). "fuori", "su", "giu" prendono
# l'inglese da sole (typeclasses/exits.py). Controllati contro i comandi
# del gioco (world/comandi_italiano.py:verifica_collisioni): nessuna
# collisione.
USCITE_EN = {
    # Y'ha-nthlei
    "terrazze": ("terraces", ()),
    "nido": ("nest", ()),
    "tempio di dagon": ("temple of dagon", ("dagon",)),  # non tradurre
    "tempio di hydra": ("temple of hydra", ("hydra",)),  # non tradurre
    "giardini": ("gardens", ()),
    "mercato": ("market", ()),
    "consiglio": ("council", ()),
    "pozzo cieco": ("blind shaft", ("shaft",)),  # non tradurre
    "indietro": ("back", ()),
    "abisso": ("abyss", ()),
    "pozzo": ("shaft", ()),
    "rovine": ("ruins", ()),
    "infermeria": ("infirmary", ()),
    "obitorio": ("morgue", ()),
    "emergi": ("surface", ()),
    "immergiti": ("dive", ()),
    # nave madre dei Mi-Go
    "volta": ("vault", ()),
    "corridoio": ("corridor", ()),
    "sala chirurgica": ("surgery", ()),  # non tradurre
    "blister": ("blister", ()),
    "baia": ("bay", ()),
    "deposito": ("depot", ()),
    "camera delle ali": ("wing chamber", ("wings",)),  # non tradurre
    "condotto inferiore": ("lower duct", ("duct",)),  # non tradurre
    "stiva": ("hold", ()),
    "condotto": ("duct", ()),
    "riciclaggio": ("recycling", ()),
    "discendi": ("descend", ()),
    "risali": ("ascend", ()),
    # Yuggoth
    "struttura": ("structure", ()),
    "fiume": ("river", ()),
    "torre": ("tower", ()),
    "cava": ("quarry", ()),
    "miniere": ("mines", ()),
    "fondo": ("bottom", ()),
    "camera medica": ("medical chamber", ("medical",)),  # non tradurre
    "yuggoth": ("yuggoth", ()),
    "nave madre": ("mothership", ()),  # non tradurre
    # la Grande Biblioteca
    "biblioteca": ("library", ()),
    "giardino": ("garden", ()),
    "navata": ("nave", ()),
    "archivi": ("archives", ()),
    "curatori": ("curators", ()),
    "macchine": ("machines", ()),
    "corridoio discendente": ("descending corridor", ("descent",)),  # non tradurre
    "botola": ("trapdoor", ("hatch",)),
    "livelli inferiori": ("lower levels", ("lower",)),  # non tradurre
    "discesa": ("descent", ()),
    "varco": ("gateway", ()),
    "biblioteca yithiana": ("yithian library", ("library",)),  # non tradurre
}


def _inglese_uscita(uscita, nome):
    """Nome e alias inglesi di un'uscita dell'area (anche gia' esistente).
    Le uscite rinominate "<nome> 2" (omonime nella stessa stanza) prendono
    lo stesso inglese con lo stesso suffisso."""
    suffisso = ""
    base = nome
    if uscita.key != nome:
        return uscita
    if base.endswith(" 2") and base[:-2] in USCITE_EN:
        base, suffisso = base[:-2], " 2"
    voce = USCITE_EN.get(base)
    if not voce:
        return uscita
    nome_en, alias_en = voce
    return allinea(uscita, nome=T(nome, nome_en + suffisso), alias=alias_en)


# ---------------------------------------------------------------------
# Costruzione (idempotente)
# ---------------------------------------------------------------------

def _get_or_create_room(hub_id, chiave, nome, descrizione):
    tag_key = f"{hub_id}_{chiave}"
    esistenti = search.search_tag(tag_key, category=TAG_CATEGORY)
    if esistenti:
        return allinea(esistenti[0], nome=nome, desc=descrizione)
    room = create.create_object("typeclasses.rooms.Room", key=it(nome))
    room.db.desc = it(descrizione)
    room.tags.add(tag_key, category=TAG_CATEGORY)
    return allinea(room, nome=nome, desc=descrizione)


def _get_or_create_exit(origine, destinazione, nome):
    """Non duplica un'uscita gia' esistente verso la stessa destinazione.
    Evita anche i nomi omonimi nella stessa stanza, che renderebbero
    ambiguo il comando di movimento."""
    for e in origine.exits:
        if e.destination and e.destination.id == destinazione.id:
            _inglese_uscita(e, nome if e.key == nome else f"{nome} 2")
            return e, False
    if any(e.key == nome for e in origine.exits):
        nome = f"{nome} 2"
    uscita = create.create_object(
        "typeclasses.exits.Exit", key=nome,
        location=origine, destination=destinazione,
    )
    _inglese_uscita(uscita, nome)
    return uscita, True


def _risolvi(hub_id, chiave, stanze_create):
    """Risolve una chiave di collegamento in una stanza vera."""
    if chiave.startswith("hub:"):
        from world.rooms_newbie import stanza_per_ruolo
        return stanza_per_ruolo(hub_id, chiave.split(":", 1)[1])
    return stanze_create.get(chiave)


def costruisci_hub_alieni():
    """Costruisce le quattro aree e le collega agli hub e al mondo.

    Idempotente: si puo' rilanciare senza duplicare nulla. Ritorna un
    riepilogo (stanze create, uscite create) per i log di popolamento."""
    from evennia.objects.models import ObjectDB

    stanze_tot, uscite_tot = 0, 0
    per_area = {}

    for hub_id, area in AREE.items():
        create_qui = {}
        for chiave, (nome, desc) in area["stanze"].items():
            prima = search.search_tag(f"{hub_id}_{chiave}", category=TAG_CATEGORY)
            room = _get_or_create_room(hub_id, chiave, nome, desc)
            create_qui[chiave] = room
            if not prima:
                stanze_tot += 1
        per_area[hub_id] = create_qui

        for a, b, nome_ab, nome_ba in area["collegamenti"]:
            ra = _risolvi(hub_id, a, create_qui)
            rb = _risolvi(hub_id, b, create_qui)
            if not ra or not rb:
                continue
            _, nuova1 = _get_or_create_exit(ra, rb, nome_ab)
            _, nuova2 = _get_or_create_exit(rb, ra, nome_ba)
            uscite_tot += int(nuova1) + int(nuova2)

    # agganci al mondo gia' costruito
    for hub_id, area in AREE.items():
        if "ancora" in area:
            nome_mondo, chiave_locale, verso_mondo, ritorno = area["ancora"]
            ancora = ObjectDB.objects.filter(
                db_key=nome_mondo, db_typeclass_path="typeclasses.rooms.Room"
            ).first()
            locale = per_area[hub_id].get(chiave_locale)
            if ancora and locale:
                _, n1 = _get_or_create_exit(locale, ancora, verso_mondo)
                _, n2 = _get_or_create_exit(ancora, locale, ritorno)
                uscite_tot += int(n1) + int(n2)
        if "ancora_interna" in area:
            altro_hub, chiave_altro, chiave_locale, verso, ritorno = area["ancora_interna"]
            a = per_area.get(altro_hub, {}).get(chiave_altro)
            b = per_area[hub_id].get(chiave_locale)
            if a and b:
                _, n1 = _get_or_create_exit(a, b, verso)
                _, n2 = _get_or_create_exit(b, a, ritorno)
                uscite_tot += int(n1) + int(n2)

    return {"stanze_create": stanze_tot, "uscite_create": uscite_tot}
