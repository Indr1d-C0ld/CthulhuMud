"""
Che cosa racconta la gente di Arkham (22 dicembre 2026): il mestiere, le
voci in giro, qualche consiglio pratico. Si sente con ASK, con o senza un
argomento; le parole in evidenza sono argomenti da chiedere.

I casi (world/indagini/) passano avanti: qui si arriva solo se nessun caso
ha qualcosa da far dire a quel personaggio. Testi ORIGINALI del porting.

Le chiavi sono i tag degli edifici: ogni edificio ha un abitante fisso
(world/popola_npc_ambientazione.py; la locandiera viene da
world/popola_alberghi.py). Le voci devono dire il vero sul gioco: se un
personaggio manda in un luogo, quel luogo esiste.
"""

from world.indagini.motore import Battuta, luogo_di
from world.lingua import T

NON_SO = T("Di questo non so niente.", "I know nothing about that.")

# Chi non e' in NPC_DA_CREARE ma ha qualcosa da dire
ALTRI_PNG = {"building_dombrowski_boarding": "Signora Dombrowski, la locandiera"}  # non tradurre: chiave


def _abitanti():
    from world.popola_npc_ambientazione import NPC_DA_CREARE

    return {tag: nome.per("it") for tag, _categoria, nome, _desc in NPC_DA_CREARE} | ALTRI_PNG


def luogo_del_png(png):
    """Il tag dell'edificio, se `png` e' il suo abitante, o la chiave del
    personaggio di un caso; None per tutti gli altri (mostri, animali e
    seguaci di passaggio compresi)."""
    if png.db.indagine:
        return png.db.indagine
    luogo = luogo_di(png)
    return luogo if luogo and _abitanti().get(luogo) == png.key else None


VOCI = {
    # --- Municipale ---
    "building_city_courthouse": (
        Battuta(("cella", "celle", "criminale", "criminali", "cells", "cell", "criminal", "criminals"), T(
            "Chi mena la gente per bene finisce ricercato, e le guardie lo riconoscono a vista. Ci pensi, "
            "prima di alzare le mani.",
            "Anyone who lays hands on decent folk ends up wanted, and the guards know them on sight. Think "
            "about that before you raise your fists.")),
        Battuta((), T(
            "Documenti. Bene. Il giudice riceve fra tre settimane. Qui passano |wcriminali|n meno pazienti "
            "di lei.",
            "Papers. Good. The judge will see you in three weeks. We get |wcriminals|n less patient than you.")),
    ),
    "building_city_hall": (
        Battuta(("tubo", "tubi", "lavori", "pipe", "pipes", "works"), T(
            "I lavori di settembre? Tutto in regola. Abbiamo spostato una sola tomba. Modulo 12.",
            "The September works? All in order. We only moved one grave. Form 12.")),
        Battuta((), T(
            "Per protestare c'e' il modulo 7. Per protestare contro il modulo 7, il modulo 9. Per i "
            "|wlavori|n in corso non c'e' modulo: si aspetta.",
            "To complain there is form 7. To complain about form 7, form 9. For the road |wworks|n there is no "
            "form: you wait.")),
    ),
    "building_fire_department": (
        Battuta(("incendio", "incendi", "fuoco", "fire", "fires"), T(
            "L'ultimo era in una casa vuota. Fiamme verdi, fredde. L'acqua le faceva crescere. Le abbiamo "
            "guardate finche' non si sono annoiate.",
            "The last one was in an empty house. Green flames, and cold. Water made them grow. We watched them "
            "until they got bored.")),
        Battuta((), T(
            "L'ottone va lucidato ogni giorno. Cosi', quando suona la campana per un |wincendio|n, almeno "
            "qualcosa brilla per colpa nostra.",
            "Brass wants polishing every day. That way, when the bell rings for a |wfire|n, at least something "
            "shines because of us.")),
    ),
    "building_medical_center": (
        Battuta(("mente", "sanita", "follia", "wilmarth", "mind", "sanity", "madness"), T(
            "Per le ferite ci siamo noi. Per la testa chieda del dottor Wilmarth, alla Miskatonic. Non aspetti "
            "di sentire le voci: a quel punto danno consigli.",
            "For wounds, there is us. For the mind, ask for Dr. Wilmarth, at Miskatonic. Do not wait until you "
            "hear voices: by then they are giving advice.")),
        Battuta((), T(
            "Se sta sanguinando si sieda. Se invece e' la |wmente|n, non e' questo il reparto.",
            "If you are bleeding, sit down. If it is your |wmind|n, this is not the ward.")),
    ),
    "building_miskatonic_university": (
        Battuta(("armitage", "biblioteca", "library"), T(
            "Il Dr. Armitage sta in sala comune. Se ha l'aria preoccupata, gli chieda perche': a noi non lo "
            "dice.",
            "Dr. Armitage is in the common room. If he looks worried, ask him why: he will not tell us.")),
        Battuta((), T(
            "Scusi, ho lezione. Se cerca |wArmitage|n, e' dentro. Se cerca i dormitori, si tappi le orecchie.",
            "Sorry, I have a class. If you want |wArmitage|n, he is inside. If you want the dormitory, cover your "
            "ears.")),
    ),
    "building_police_station": (
        Battuta(("osservatore", "giornale", "necrologi", "observer", "newspaper", "obituaries"), T(
            "Quattro morti naturali e un giornalista che beve. Se vuole perdere tempo, l'Osservatore e' in via "
            "College Est.",
            "Four natural deaths and a reporter who drinks. If you want to waste your time, the Observer is on "
            "East College Street.")),
        Battuta(("taglie", "ricercati", "bounty", "bounties", "wanted"), T(
            "Per i ricercati c'e' l'Ufficio della Gilda, i cacciatori di taglie. Pagano loro, noi "
            "ringraziamo.",
            "For wanted men there is the Guild Office, the bounty hunters. They do the paying, we do the "
            "thanking.")),
        Battuta((), T(
            "Se deve denunciare un'ombra, faccia la fila. Se vuole rendersi utile: ci sono le |wtaglie|n, e c'e' "
            "un |wgiornale|n che si spaventa da solo.",
            "If you want to report a shadow, get in line. If you want to be useful: there are |wbounties|n, and "
            "there is a |wnewspaper|n that scares itself.")),
    ),
    "building_post_office": (
        Battuta(("caselle", "casella", "boxes", "box"), T(
            "La 113 non la apre nessuno dal '09. Ogni lunedi' e' piena. Ogni martedi' e' vuota.",
            "No one has opened number 113 since '09. Every Monday it is full. Every Tuesday it is empty.")),
        Battuta((), T(
            "Timbro, francobollo, avanti un altro. Le |wcaselle|n sono sulla parete.",
            "Postmark, stamp, next please. The |wboxes|n are on the wall.")),
    ),
    # --- Luoghi di culto ---
    "building_asbury_methodist": (
        Battuta(("inni", "inno", "hymns", "hymn"), T(
            "C'e' un inno, il 616, che non ho mai messo in programma. La domenica lo trovo gia' aperto sul "
            "leggio.",
            "There is a hymn, number 616, that I have never put on the program. On Sundays I find it already "
            "open on the lectern.")),
        Battuta((), T(
            "Benvenuto chiunque entri, purche' entri dalla porta. Sto mettendo in ordine gli |winni|n.",
            "Welcome to all who enter, so long as they enter by the door. I am putting the |whymns|n in order.")),
    ),
    "building_convent_st_teresa": (
        Battuta(("preghiera", "preghiere", "silenzio", "prayer", "prayers", "silence"), T(
            "Preghiamo a turno, giorno e notte. Una volta, nel 1912, ci siamo fermate per un quarto d'ora. Non lo "
            "faremo piu'.",
            "We pray in shifts, day and night. Once, in 1912, we stopped for a quarter of an hour. We shall not "
            "do it again.")),
        Battuta((), T(
            "Parli piano, per carita'. La |wpreghiera|n non si puo' interrompere.",
            "Speak softly, for pity's sake. The |wprayer|n must not be interrupted.")),
    ),
    "building_first_baptist": (
        Battuta(("sermone", "sermon"), T(
            "Domenica parlo dell'abisso. Lo provo ad alta voce, e a volte la navata risponde \"amen\" una parola "
            "prima.",
            "On Sunday I speak of the abyss. I rehearse it aloud, and sometimes the nave answers \"amen\" one word "
            "too early.")),
        Battuta((), T(
            "Fratelli e sorelle! Ah, e' lei. Stavo provando il |wsermone|n.",
            "Brothers and sisters! Ah, it's you. I was rehearsing the |wsermon|n.")),
    ),
    "building_miskatonic_synagogue": (
        Battuta(("testo", "libro", "nome", "nomi", "text", "book", "name", "names"), T(
            "Un nome non e' un suono: e' una maniglia. Chi conosce quello giusto puo' aprire, o chiudere. Per "
            "questo certi nomi si scrivono, ma non si dicono.",
            "A name is not a sound: it is a handle. Whoever knows the right one can open, or close. That is why "
            "certain names are written, but not spoken.")),
        Battuta((), T(
            "Un momento, finisco la riga. Questo |wtesto|n parla dei |wnomi|n, e i nomi vogliono attenzione.",
            "One moment, let me finish the line. This |wtext|n is about |wnames|n, and names want attention.")),
    ),
    "building_st_genisius": (
        Battuta(("candele", "candela", "candles", "candle"), T(
            "Una per ogni parrocchiano che non e' tornato. Certe sere si spengono tutte insieme, e so che "
            "qualcuno e' tornato.",
            "One for every parishioner who never came back. Some evenings they all go out at once, and I know "
            "that someone has.")),
        Battuta((), T(
            "Accenda una |wcandela|n, se vuole. Non chieda per chi.",
            "Light a |wcandle|n, if you like. Do not ask for whom.")),
    ),
    "building_st_stanislaus": (
        Battuta(("fischio", "notte", "whistling", "whistle", "night"), T(
            "I miei parrocchiani lavorano di notte. Dicono: se qualcuno ti chiama per nome e la strada e' vuota, "
            "tu cammina.",
            "My parishioners work at night. They say: if someone calls you by name and the street is empty, keep "
            "walking.")),
        Battuta((), T(
            "Prego, prego, si sieda. Vuole minestra? Di |wnotte|n fa freddo, e non solo per il tempo.",
            "Please, please, sit down. Some soup? It is cold at |wnight|n, and not only because of the weather.")),
    ),
    "building_st_toads_mission": (
        Battuta(("zuppa", "minestra", "fame", "soup", "hungry", "food"), T(
            "Ce n'e' per tutti. Se restano quaranta scodelle sporche e io ne ho servite trentanove, lavo la "
            "quarantesima e non ci penso.",
            "There is enough for everyone. If I count forty dirty bowls and I only served thirty-nine, I wash the "
            "fortieth and think no more about it.")),
        Battuta((), T(
            "Qui non si fanno domande. C'e' |wzuppa|n.",
            "We ask no questions here. There is |wsoup|n.")),
    ),
    # --- Altri luoghi ---
    "building_historical_society": (
        Battuta(("fondatori", "famiglie", "famiglia", "founders", "families", "family"), T(
            "Le prime famiglie di Arkham hanno i ritratti in vetrina. Le seconde hanno pagato perche' non ci "
            "fossero.",
            "The first families of Arkham have their portraits in the display cases. The second ones paid not to.")),
        Battuta((), T(
            "I guanti, per favore. Posso mostrarle le vecchie |wfamiglie|n della citta', quelle esponibili.",
            "Gloves, please. I can show you the town's old |wfamilies|n, the ones fit for display.")),
    ),
    "building_home_elderly": (
        Battuta(("ospiti", "sonno", "sogni", "residents", "sleep", "dreams"), T(
            "Parlano nel sonno, tutti. Il guaio e' che si rispondono, da una stanza all'altra.",
            "They all talk in their sleep. The trouble is that they answer each other, from one room to the next.")),
        Battuta((), T(
            "Orario di visita, ma faccia piano: gli |wospiti|n dormono. Dormono molto, ultimamente.",
            "It is visiting time, but keep your voice down: the |wresidents|n are asleep. They sleep a great deal, "
            "lately.")),
    ),
    "building_institute_of_art": (
        Battuta(("quadri", "quadro", "pickman", "paintings", "painting"), T(
            "I quadri di Pickman non li esponiamo. Non per il soggetto: perche' il pubblico chiedeva dove si "
            "fosse messo in posa.",
            "We do not show Pickman's paintings. Not because of the subject: because people kept asking where it "
            "had posed.")),
        Battuta((), T(
            "Non tocchi le cornici. E se un |wquadro|n le sembra diverso da ieri, mi avvisi.",
            "Do not touch the frames. And if a |wpainting|n looks different from yesterday, let me know.")),
    ),
    "building_museum_history": (
        Battuta(("reperti", "teca", "egitto", "cairo", "exhibits", "exhibit", "egypt"), T(
            "La teca egizia arriva dal Cairo. La didascalia dice \"vuota\". Lo diceva anche quando l'abbiamo "
            "comprata, e pesava.",
            "The Egyptian case comes from Cairo. The label says \"empty\". It said so when we bought it, too, and "
            "it was heavy.")),
        Battuta((), T(
            "Benvenuti al Museo di Storia! Alla vostra destra i |wreperti|n, alla vostra sinistra i reperti che "
            "guardano a destra.",
            "Welcome to the History Museum! On your right, the |wexhibits|n; on your left, the exhibits that look "
            "to the right.")),
    ),
    "building_observatory": (
        Battuta(("stelle", "stella", "cielo", "stars", "star", "sky"), T(
            "Ne ho contata una di troppo, martedi'. Mercoledi' erano giuste. E' questo che non mi fa dormire: "
            "erano giuste.",
            "I counted one too many on Tuesday. On Wednesday they were right. That is what keeps me awake: they "
            "were right.")),
        Battuta((), T(
            "Non accenda la luce. Sto aspettando che il |wcielo|n si distragga.",
            "Do not turn on the light. I am waiting for the |wsky|n to look away.")),
    ),
    "building_arkham_observer": (
        Battuta(("notizie", "notizia", "voci", "news", "rumors", "story"), T(
            "Le notizie vere non le stampiamo. Quelle che stampiamo, lo diventano.",
            "We do not print the true stories. The ones we print become true.")),
        Battuta((), T("Se ha una |wnotizia|n, parli. Se no, chiuda la porta.",
                      "If you have a |wstory|n, talk. If not, close the door.")),
    ),
    "building_passenger_docks": (
        Battuta(("mare", "nave", "navi", "innsmouth", "sea", "ship", "ships"), T(
            "A Innsmouth non attracco. Pagano bene, in oro, e contano le dita di chi scarica.",
            "I do not put in at Innsmouth. They pay well, in gold, and they count the fingers of whoever "
            "unloads.")),
        Battuta((), T(
            "Attento a dove mette i piedi. Il |wmare|n, qui, sale anche quando non dovrebbe.",
            "Mind your step. The |wsea|n here rises even when it should not.")),
    ),
    "building_pugilists_club": (
        Battuta(("combattere", "mostri", "fight", "fighting", "monsters", "combat"), T(
            "Prima di menare qualcuno guardalo bene: |wVALUTA|n. Se la risposta non ti piace, le gambe servono "
            "anche a scappare.",
            "Before you hit anyone, take a good look: |wCONSIDER|n. If you do not like the answer, legs are for "
            "running, too.")),
        Battuta((), T(
            "Guardia alta. Vuoi imparare a |wcombattere|n o sei venuto a vedere il mio naso?",
            "Keep your guard up. Do you want to learn to |wfight|n, or did you come to look at my nose?")),
    ),
    "building_skeptical_minds": (
        Battuta(("fantasma", "fantasmi", "ghost", "ghosts"), T(
            "Gas di palude. Riflessi. Suggestione. Anche il mio predecessore lo diceva sempre, e continua a "
            "dirlo, il giovedi', dalla sua sedia vuota.",
            "Marsh gas. Reflections. Suggestion. My predecessor always said so too, and he still does, on "
            "Thursdays, from his empty chair.")),
        Battuta((), T(
            "Per ogni |wfantasma|n c'e' una spiegazione. Per alcune spiegazioni preferiremmo un fantasma.",
            "For every |wghost|n there is an explanation. For some explanations, we would rather have a ghost.")),
    ),
    "building_town_auction_hall": (
        Battuta(("lotto", "lotti", "asta", "lot", "lots", "auction"), T(
            "Il lotto 9 e' uno specchio. Lo vendo ogni mese, e ogni mese qualcuno lo riporta. Non dicono "
            "perche'. Chiedono solo di coprirlo.",
            "Lot 9 is a mirror. I sell it every month, and every month someone brings it back. They never say "
            "why. They only ask me to cover it.")),
        Battuta((), T(
            "Chi offre di piu'? Nessuno? Allora le parlo dei |wlotti|n rimasti.",
            "Do I hear more? No one? Then let me tell you about the unsold |wlots|n.")),
    ),
    "building_train_station": (
        Battuta(("treno", "treni", "orari", "train", "trains", "timetable"), T(
            "Il 23.58 non e' in orario, perche' non e' nell'orario. Pero' passa. Non salga, se le luci sono "
            "accese e i sedili pieni.",
            "The 11:58 is not on time, because it is not on the timetable. But it comes through. Do not get on "
            "if the lights are lit and the seats are full.")),
        Battuta((), T(
            "Quarantadue secondi di ritardo. I |wtreni|n di oggi non hanno vergogna.",
            "Forty-two seconds late. |wTrains|n today have no shame.")),
    ),
    "building_old_guild_hall": (
        Battuta(("gilda", "gilde", "tempi", "guild", "guilds", "past"), T(
            "C'erano i fornai, i bottai, gli stampatori. Gli stampatori no: quelli non si nominano. Dal 1793, "
            "mi pare.",
            "There were the bakers, the coopers, the printers. Not the printers: those are not to be mentioned. "
            "Since 1793, I think.")),
        Battuta((), T(
            "Spazzo la sala delle |wgilde|n da cinquant'anni. La polvere e' sempre la stessa: la conosco.",
            "I have been sweeping the |wguild|n hall for fifty years. It is always the same dust: I know it.")),
    ),
    "building_christmas_grotto": (
        Battuta(("natale", "regalo", "regali", "christmas", "gift", "gifts", "presents"), T(
            "Qui e' Natale tutto l'anno! Tutto l'anno. Tutto. L'anno.",
            "Here it is Christmas all year round! All year. All. Year.")),
        Battuta((), T(
            "Buon |wNatale|n! Hai fatto il bravo? Noi lo sappiamo gia'. E' solo per educazione.",
            "Merry |wChristmas|n! Have you been good? We already know. We only ask to be polite.")),
    ),
    "building_whpl_radio": (
        Battuta(("radio", "frequenza", "segnale", "notte", "frequency", "signal", "night"), T(
            "Chiudiamo a mezzanotte. Eppure mi scrivono per farmi i complimenti per il programma delle tre.",
            "We sign off at midnight. And yet people write to congratulate me on the three o'clock show.")),
        Battuta((), T(
            "Buonasera, Arkham! No, non siamo in onda. Credo. Di |wnotte|n la radio ha le sue abitudini.",
            "Good evening, Arkham! No, we are not on the air. I think. At |wnight|n the radio has its own habits.")),
    ),
    "building_community_theatre": (
        Battuta(("commedia", "spettacolo", "re", "giallo", "play", "show", "king", "yellow"), T(
            "Il copione ha due atti. Il primo l'ho imparato. Il secondo me l'hanno tolto di mano, e chi l'ha "
            "fatto piangeva.",
            "The script has two acts. I learned the first. They took the second out of my hands, and whoever did "
            "it was weeping.")),
        Battuta((), T(
            "Zitti, zitti... No, la platea e' vuota. Per ora. Le interessa lo |wspettacolo|n?",
            "Hush, hush... No, the house is empty. For now. Are you interested in the |wplay|n?")),
    ),
    # --- All'aperto ---
    "building_municipal_park": (
        Battuta(("siepi", "pettegolezzi", "voci", "hedges", "gossip", "rumors"), T(
            "Dicono che all'Osservatore arrivino lettere strane, che alla Miskatonic manchi un ragazzo, che il "
            "custode del cimitero non dorma. Io poto.",
            "They say the Observer gets strange letters, that a boy is missing from Miskatonic, that the "
            "cemetery caretaker does not sleep. I trim.")),
        Battuta((), T(
            "La gente parla, le siepi ascoltano. Vuole i |wpettegolezzi|n o vuole l'ombra?",
            "People talk, hedges listen. Do you want the |wgossip|n or do you want the shade?")),
    ),
    "building_assyrian_gardens": (
        Battuta(("piante", "pianta", "fiori", "plants", "plant", "flowers"), T(
            "Quella in fondo fiorisce una volta ogni diciannove anni. La annaffio di lontano.",
            "The one at the far end blooms once every nineteen years. I water it from a distance.")),
        Battuta((), T("Non calpesti. Le |wpiante|n se lo ricordano.",
                      "Keep off the beds. The |wplants|n remember.")),
    ),
    "building_olde_towne_cemetery": (
        Battuta(("lapidi", "tombe", "nomi", "ghoul", "headstones", "tombs", "names", "ghouls"), T(
            "I nomi li so tutti. Di notte faccio l'appello, e quando rispondono in troppi chiudo il cancello.",
            "I know all the names. At night I call the roll, and when too many answer I lock the gate.")),
        Battuta((), T(
            "Se cerca qualcuno, e' probabile che sia qui. Le |wlapidi|n sono in ordine di arrivo.",
            "If you are looking for someone, they are probably here. The |wheadstones|n are in order of "
            "arrival.")),
    ),
    "building_dombrowski_boarding": (
        Battuta(("stanza", "stanze", "camera", "dormire", "affitto", "room", "rooms", "sleep", "rent"), T(
            "Si paga prima, si dorme dopo. Niente visite, niente cani, niente cerchi di gesso sul pavimento.",
            "You pay first, you sleep after. No visitors, no dogs, no chalk circles on the floor.")),
        Battuta((), T(
            "Vuole una |wstanza|n? Pulite, tranquille, in anticipo.",
            "You want a |wroom|n? Clean, quiet, paid in advance.")),
    ),
}
