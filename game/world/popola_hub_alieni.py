"""
Popolamento delle quattro aree di partenza non umane.

Struttura voluta, uguale per tutte e quattro: un NUCLEO SICURO attorno
alla stanza di nascita - abitanti, sacerdoti, bottegai - e una
PROFONDITA' PERICOLOSA raggiungibile solo oltre una stanza-soglia, la
cui descrizione avverte esplicitamente (il Pozzo Cieco, il Condotto
Inferiore, la Cava Esterna, il Corridoio Discendente).

Questo risolve la tensione fra due esigenze entrambe legittime: le
creature ostili devono comportarsi da ostili - e qui conservano
l'aggressivita' che il bestiario assegna loro - ma non devono trovarsi
dove un personaggio appena creato mette i piedi senza averlo scelto. La
separazione e' SPAZIALE, non una deroga al loro comportamento: chi
oltrepassa la soglia ha letto l'avvertimento e ha deciso.

Gli abitanti non ostili hanno ora delle frasi_ambiente. Prima ogni NPC
di scenografia del gioco era fermo e muto: il tick che recita le battute
atmosferiche serviva le sole creature del bestiario ed e' stato esteso
a loro (vedi world/mostri_movimento.py).

Fonti dei contenuti - come per il resto di queste aree il sito originale
non pubblica nulla, e ci si appoggia ai testi: l'oro di Innsmouth che i
Profondi trattano come sabbia e il consiglio dei vecchi ("La maschera di
Innsmouth"); i cilindri metallici, le ali da riparare dopo i passaggi
nell'etere e lo scambio di materiali terrestri ("Colui che sussurrava
nelle tenebre"); il metallo tok'l estratto su Yuggoth e le colture
fungine (Fungi from Yuggoth e Miti espansi); le lastre metalliche, gli
stili e le macchine della Grande Razza, piu' cio' che e' stato murato ai
livelli inferiori e che la citta' non ha mai sconfitto ("L'ombra venuta
dal tempo").

NOTA: la stanza di RECALL di ogni hub ha gia' il proprio terapeuta
(world/popola_terapeuti.py) e non viene toccata qui.
"""

from evennia.utils import create, search

from world.altri_mondi_lingua import allinea, it
from world.lingua import T, Testo

TAG_CATEGORY_STANZE = "hub_alieno_room"
TAG_NPC = "hub_alieno_npc"

# (chiave_stanza, nome, descrizione, [frasi ambientali])
NPC_AMBIENTAZIONE = [
    # ---------------- Y'ha-nthlei ----------------
    ("yhanthlei_terrazze", T("un Profondo dalle scaglie annerite",
                             "a Deep One with blackened scales"),
     T("Uno dei piu' anziani abitanti della citta': le scaglie hanno perso il "
       "verde e sono diventate quasi nere, segno - dicono qui - di chi ha "
       "smesso di contare gli anni perche' non finiranno.",
       "One of the oldest inhabitants of the city: the scales have lost "
       "their green and turned almost black, the mark - they say here - of "
       "one who has stopped counting the years because they will not end."),
     [T("Il Profondo dalle scaglie annerite resta immobile cosi' a lungo che un pesce gli si posa sul braccio.",
        "The Deep One with blackened scales stays still for so long that a "
        "fish settles on its arm."),
      T("Il Profondo dalle scaglie annerite dice qualcosa in una lingua fatta di gorgoglii, senza rivolgerla a nessuno.",
        "The Deep One with blackened scales says something in a language "
        "made of gurgles, addressing no one."),
      T("Il Profondo dalle scaglie annerite conta lentamente le colonne, come se una potesse mancare.",
        "The Deep One with blackened scales slowly counts the columns, as if "
        "one might be missing.")]),
    ("yhanthlei_tempio_dagon", T("un sacerdote di Padre Dagon", "a priest of Father Dagon"),
     T("Ha le braccia segnate da incisioni rituali e non si volta quando entri: "
       "continua a disporre offerte sull'altare, con la calma di chi sa che il "
       "suo dio non ha alcuna fretta.",
       "His arms are scored with ritual carvings and he does not turn when "
       "you enter: he goes on laying offerings on the altar, with the calm "
       "of one who knows his god is in no hurry at all."),
     [T("Il sacerdote depone un'altra offerta sull'altare e attende, come se aspettasse risposta.",
        "The priest lays another offering on the altar and waits, as if "
        "expecting an answer."),
      T("Il sacerdote intona un canto basso che l'acqua trasporta piu' lontano di quanto dovrebbe.",
        "The priest intones a low chant that the water carries farther than "
        "it should."),
      T("Qualcosa di enorme si sposta oltre il limite della luce, e il sacerdote sorride.",
        "Something enormous shifts beyond the edge of the light, and the "
        "priest smiles.")]),
    ("yhanthlei_tempio_hydra", T("una custode delle uova", "a keeper of the eggs"),
     T("Sorveglia le file di uova opalescenti spostandole di tanto in tanto di "
       "qualche centimetro, secondo un criterio che non spiega. Quando ti "
       "guarda, conta anche te.",
       "She watches over the rows of opalescent eggs, moving them now and "
       "then by an inch or so, by a rule she does not explain. When she "
       "looks at you, she counts you too."),
     [T("La custode sposta un uovo di pochi centimetri, ci ripensa, e lo rimette dov'era.",
        "The keeper moves an egg an inch, thinks better of it, and puts it "
        "back where it was."),
      T("Un uovo opalescente si contrae piano. La custode lo accarezza senza guardarlo.",
        "An opalescent egg contracts slowly. The keeper strokes it without "
        "looking at it."),
      T("La custode ti osserva a lungo, poi torna alle uova: qualunque cosa cercasse, non l'ha trovata.",
        "The keeper studies you for a long time, then returns to the eggs: "
        "whatever she was looking for, she has not found it.")]),
    ("yhanthlei_barriera", T("un Profondo di vedetta", "a Deep One lookout"),
     T("Immobile appena sotto il pelo dell'acqua, osserva le luci delle "
       "imbarcazioni che passano al largo. Non le teme: le annota.",
       "Motionless just beneath the surface, it watches the lights of the "
       "boats passing offshore. It does not fear them: it takes note of "
       "them."),
     [T("La vedetta segue con lo sguardo una luce lontana finche' non sparisce.",
        "The lookout follows a distant light with its gaze until it "
        "disappears."),
      T("La vedetta incide un segno sulla roccia: un'altra barca, un'altra notte.",
        "The lookout carves a mark on the rock: another boat, another night."),
      T("Dalla superficie arriva il rumore di un motore. La vedetta non si muove.",
        "From the surface comes the sound of an engine. The lookout does not "
        "move.")]),
    ("yhanthlei_consiglio", T("il piu' vecchio dei Vecchi", "the eldest of the Elders"),
     T("Una figura cosi' antica che le incrostazioni l'hanno saldata al proprio "
       "seggio. Le branchie si muovono appena. Ricorda Innsmouth quando aveva "
       "ancora un porto, e ricorda cosa c'era prima di Innsmouth.",
       "A figure so ancient that the encrustations have welded it to its "
       "seat. The gills barely move. It remembers Innsmouth when it still "
       "had a harbor, and it remembers what was there before Innsmouth."),
     [T("Il piu' vecchio dei Vecchi pronuncia un nome che nessuno usa da duecento anni.",
        "The eldest of the Elders utters a name no one has used for two "
        "hundred years."),
      T("Le branchie del piu' vecchio dei Vecchi si muovono appena: sta ancora decidendo qualcosa.",
        "The gills of the eldest of the Elders barely move: it is still "
        "deciding something."),
      T("Il piu' vecchio dei Vecchi dice: \"Il mare e' paziente. Noi siamo il mare.\"",
        "The eldest of the Elders says: \"The sea is patient. We are the sea.\"")]),

    # ---------------- Nave madre Mi-Go ----------------
    ("migo_mothership_volta_cilindri", T("un Mi-Go archivista", "a Mi-Go archivist"),
     T("Una forma fungina irta di appendici che scorre gli scaffali toccando un "
       "cilindro dopo l'altro. A ogni contatto una voce metallica comincia a "
       "parlare, e viene zittita quasi subito.",
       "A fungoid shape bristling with appendages that runs along the "
       "shelves touching one cylinder after another. At each touch a "
       "metallic voice begins to speak, and is silenced almost at once."),
     [T("L'archivista tocca un cilindro. Una voce metallica dice \"...vi prego, da quanto...\" prima di essere zittita.",
        "The archivist touches a cylinder. A metallic voice says \"...please, "
        "how long has it...\" before being silenced."),
      T("L'archivista sposta un cilindro dallo scaffale alto a quello basso, e annota il cambiamento.",
        "The archivist moves a cylinder from the top shelf to the bottom "
        "one, and notes the change."),
      T("Un cilindro in fondo alla volta emette un ticchettio ostinato. L'archivista lo ignora.",
        "A cylinder at the far end of the vault gives off a stubborn "
        "ticking. The archivist ignores it.")]),
    ("migo_mothership_sala_chirurgica", T("un assistente operatorio Mi-Go",
                                          "a Mi-Go surgical assistant"),
     T("Dispone gli strumenti in un ordine che cambia ogni volta e che non "
       "sbaglia mai. Le sue chele si muovono con una delicatezza che rende la "
       "scena molto peggiore.",
       "It lays out the instruments in an order that changes every time and "
       "is never wrong. Its claws move with a delicacy that makes the scene "
       "much worse."),
     [T("L'assistente dispone gli strumenti in un ordine nuovo, e sembra soddisfatto.",
        "The assistant lays out the instruments in a new order, and seems "
        "satisfied."),
      T("L'assistente pulisce il tavolo inclinato con una cura eccessiva.",
        "The assistant cleans the tilted table with excessive care."),
      T("L'assistente ti misura con lo sguardo, come si misura un vestito.",
        "The assistant measures you with its gaze, the way one measures a "
        "suit.")]),
    ("migo_mothership_blister", T("un navigatore Mi-Go", "a Mi-Go navigator"),
     T("Sta affacciato alla bolla trasparente, immobile, con le ali membranose "
       "ripiegate. Fissa un punto preciso del cielo: se segui il suo sguardo non "
       "trovi nulla, ma lui continua a guardarlo.",
       "It leans against the transparent bubble, motionless, its membranous "
       "wings folded. It stares at one precise point in the sky: if you "
       "follow its gaze you find nothing, but it keeps on looking."),
     [T("Il navigatore corregge impercettibilmente la rotta con un ronzio.",
        "The navigator corrects the course imperceptibly with a buzz."),
      T("Il navigatore indica una stella che da qui non dovrebbe essere visibile.",
        "The navigator points to a star that should not be visible from here."),
      T("Sotto di voi le luci di una citta' umana scorrono lente, e il navigatore non le degna.",
        "Below you the lights of a human city slide slowly past, and the "
        "navigator does not deign to look at them.")]),
    ("migo_mothership_camera_ali", T("un Mi-Go dalle ali lacerate", "a Mi-Go with torn wings"),
     T("Tiene ripiegata una membrana squarciata e con l'altra si sostiene. Il "
       "passaggio nell'etere costa, e non a tutti allo stesso modo. Sulla "
       "rastrelliera dietro di lui ci sono ali che non aspettano lui.",
       "It holds one torn membrane folded and props itself up with the "
       "other. The passage through the ether has a cost, and not the same "
       "for everyone. On the rack behind it are wings that are not waiting "
       "for it."),
     [T("Il Mi-Go dalle ali lacerate prova a distenderle. Non ci riesce, e ripiega.",
        "The Mi-Go with torn wings tries to spread them. It cannot, and "
        "folds them again."),
      T("L'odore di ozono e di organico bruciato si fa piu' intenso.",
        "The smell of ozone and burnt organic matter grows stronger."),
      T("Il Mi-Go dalle ali lacerate guarda la rastrelliera, poi guarda te.",
        "The Mi-Go with torn wings looks at the rack, then looks at you.")]),

    # ---------------- Yuggoth ----------------
    ("yuggoth_training_terrazze_nere", T("un sorvegliante Mi-Go", "a Mi-Go overseer"),
     T("Percorre le terrazze con volo basso e regolare, come una ronda. Si ferma "
       "quando ti vede, il tempo necessario a decidere che non sei ancora un "
       "problema.",
       "It patrols the terraces in low, regular flight, like a watch round. "
       "It stops when it sees you, just long enough to decide that you are "
       "not a problem yet."),
     [T("Il sorvegliante compie un altro giro di ronda, sempre alla stessa quota.",
        "The overseer makes another round, always at the same height."),
      T("Il sorvegliante si ferma a mezz'aria, ti osserva, e prosegue.",
        "The overseer stops in midair, watches you, and moves on."),
      T("Un ronzio di risposta arriva da una terrazza piu' in basso.",
        "An answering buzz comes from a terrace farther down.")]),
    ("yuggoth_training_giardini_fungini", T("un coltivatore Mi-Go", "a Mi-Go cultivator"),
     T("Lavora fra i funghi alti come alberi, potandoli con gesti brevi. Alcune "
       "delle forme che raccoglie si contraggono; lui non se ne cura, o forse e' "
       "proprio quello il criterio.",
       "It works among the mushrooms as tall as trees, pruning them with "
       "short strokes. Some of the shapes it gathers contract; it pays no "
       "attention, or perhaps that is exactly the point."),
     [T("Il coltivatore recide un fungo. Il moncone si richiude da solo in pochi istanti.",
        "The cultivator cuts off a mushroom. The stump closes up by itself "
        "in a few moments."),
      T("Una delle forme raccolte si contrae nel cesto. Il coltivatore non guarda.",
        "One of the gathered shapes contracts in the basket. The cultivator "
        "does not look."),
      T("Il coltivatore misura l'altezza di un fungo contro il proprio corpo, e annuisce.",
        "The cultivator measures the height of a mushroom against its own "
        "body, and nods.")]),
    ("yuggoth_training_torre", T("una voce dalla torre", "a voice from the tower"),
     T("Non c'e' nessuno da vedere: la voce arriva dalla pietra stessa, in una "
       "lingua fatta di ronzii, e si interrompe quando ti fermi ad ascoltare. "
       "Riprende appena riprendi a camminare.",
       "There is no one to be seen: the voice comes from the stone itself, "
       "in a language made of buzzing, and breaks off when you stop to "
       "listen. It resumes as soon as you start walking again."),
     [T("La voce nella pietra riprende, poi tace di colpo.",
        "The voice in the stone resumes, then abruptly falls silent."),
      T("Per un istante la voce pronuncia qualcosa che somiglia a una parola umana.",
        "For an instant the voice utters something that resembles a human "
        "word."),
      T("Il ronzio dentro la torre cambia ritmo, come se avesse cambiato argomento.",
        "The buzzing inside the tower changes rhythm, as if it had changed "
        "the subject.")]),

    # ---------------- Biblioteca Yithiana ----------------
    ("yithian_library_navata", T("un Yithiano in consultazione", "a Yithian at study"),
     T("Un enorme cono rugoso alto quattro metri, sormontato da quattro appendici "
       "flessibili. Due di esse reggono un volume, una scrive, la quarta e' "
       "puntata verso di te per tutto il tempo.",
       "An enormous wrinkled cone thirteen feet tall, topped by four "
       "flexible appendages. Two of them hold a volume, one writes, and the "
       "fourth is pointed at you the whole time."),
     [T("Lo Yithiano volta una lastra metallica con un suono di campana sorda.",
        "The Yithian turns a metal plate with the sound of a muffled bell."),
      T("La quarta appendice dello Yithiano resta puntata su di te anche mentre legge.",
        "The Yithian's fourth appendage stays pointed at you even while it "
        "reads."),
      T("Lo Yithiano confronta due volumi, poi ne ripone uno con evidente fastidio.",
        "The Yithian compares two volumes, then puts one away with evident "
        "annoyance.")]),
    ("yithian_library_archivi", T("uno scriba della Grande Razza", "a scribe of the Great Race"),
     T("Trascrive senza sosta su lastre metalliche. Se ti avvicini abbastanza "
       "noti che la mano corre molto piu' veloce di quanto qualunque cosa possa "
       "essere letta: non sta copiando, sta ricordando.",
       "It transcribes ceaselessly onto metal plates. If you get close "
       "enough you notice that the hand moves far faster than anything "
       "could be read: it is not copying, it is remembering."),
     [T("Lo scriba incide una data. La riconosci, e preferiresti non averla letta.",
        "The scribe engraves a date. You recognize it, and you would rather "
        "not have read it."),
      T("Lo scriba termina una lastra, la depone, e ne comincia un'altra senza pause.",
        "The scribe finishes a plate, sets it down, and starts another "
        "without pause."),
      T("Per un istante lo scriba si ferma, come se il ricordo si fosse interrotto.",
        "For an instant the scribe stops, as if the memory had been "
        "interrupted.")]),
    ("yithian_library_torre_basalto", T("un osservatore delle ere", "a watcher of the ages"),
     T("Sta affacciato oltre il parapetto curvo, rivolto al deserto. Non guarda "
       "il paesaggio: guarda, si direbbe, *quando* sara' il paesaggio a cambiare.",
       "It leans out over the curved parapet, facing the desert. It is not "
       "looking at the landscape: it is looking, one would say, at *when* "
       "the landscape will change."),
     [T("L'osservatore indica un punto del deserto dove non c'e' nulla. Non ancora.",
        "The watcher points to a spot in the desert where there is nothing. "
        "Not yet."),
      T("L'osservatore misura l'ombra della torre e la confronta con una lastra.",
        "The watcher measures the shadow of the tower and compares it with a "
        "plate."),
      T("L'osservatore dice, senza voltarsi: \"Anche tu sarai stato qui.\"",
        "The watcher says, without turning: \"You too will have been here.\"")]),
    ("yithian_library_macchine", T("un manutentore delle macchine", "a keeper of the machines"),
     T("Si accosta ogni tanto a un congegno alto come una casa e vi corregge "
       "qualcosa di impercettibile. Alla domanda su cosa misurino risponderebbe "
       "- se rispondesse - che misurano quanto manca.",
       "Now and then it approaches a device as tall as a house and corrects "
       "something imperceptible in it. Asked what they measure, it would "
       "answer - if it answered - that they measure how much time is left."),
     [T("Il manutentore corregge qualcosa di impercettibile. Il ronzio cala di un tono.",
        "The keeper corrects something imperceptible. The humming drops by a "
        "tone."),
      T("Una delle macchine accelera per qualche istante. Il manutentore si irrigidisce.",
        "One of the machines speeds up for a few moments. The keeper "
        "stiffens."),
      T("Il manutentore controlla tre congegni di fila, e solo il terzo lo soddisfa.",
        "The keeper checks three devices in a row, and only the third one "
        "satisfies it.")]),
]

# (chiave_stanza, nome, descrizione, inventario, [frasi])
MERCANTI = [
    ("yhanthlei_mercato", T("una Profonda dai monili d'oro",
                            "a Deep One woman in golden jewelry"),
     T("Tiene banco fra cumuli d'oro di Innsmouth trattato come sabbia, e "
       "soppesa cio' che le porti con l'aria di chi ha gia' visto tutto due volte.",
       "She keeps her stall among heaps of Innsmouth gold treated like "
       "sand, and weighs whatever you bring her with the air of one who has "
       "already seen everything twice."),
     [
        {"chiave": T("diadema", "tiara"), "nome": T("un diadema d'oro di Innsmouth",
                                        "an Innsmouth gold tiara"), "prezzo": 45,
         "descrizione": T("Oro che non annerisce, lavorato in motivi che l'occhio segue male.",
                          "Gold that does not tarnish, worked in patterns the eye has trouble "
                          "following.")},
        {"chiave": T("arpione", "harpoon"), "nome": T("un arpione da profondita'", "a deep-sea harpoon"), "prezzo": 30,
         "descrizione": T("Asta d'osso con punta ricavata da un dente che non e' di squalo.",
                          "A bone shaft tipped with a point made from a tooth that is not a "
                          "shark's.")},
        {"chiave": T("conchiglia", "shell"), "nome": T("una conchiglia che trattiene l'aria",
                                           "a shell that holds air"), "prezzo": 18,
         "descrizione": T("Portata alla bocca restituisce una boccata d'aria salmastra. Una sola.",
                          "Held to the mouth, it gives back a breath of briny air. Just one.")},
        {"chiave": T("alga", "seaweed"), "nome": T("un fascio di alghe nutrienti",
                                     "a bundle of nourishing seaweed"), "prezzo": 5,
         "descrizione": T("Alghe carnose, sapore di ferro. Sostengono a lungo.",
                          "Fleshy seaweed with an iron taste. It sustains you for a long time."), "cibo": 25},
        {"chiave": T("perla", "pearl"), "nome": T("una perla nera scaramantica", "a black lucky pearl"), "prezzo": 22,
         "descrizione": T("I Profondi la portano addosso quando scendono oltre il Pozzo Cieco.",
                          "The Deep Ones wear it when they go down past the Blind Shaft.")},
     ],
     [T("La Profonda soppesa un monile e lo rimette sul mucchio.",
        "The Deep One woman weighs a piece of jewelry and puts it back on "
        "the heap."),
      T("La Profonda dice: \"L'oro qui non compra nulla. Serve a ricordare chi eravamo.\"",
        "The Deep One woman says: \"Gold buys nothing here. It serves to "
        "remember who we were.\""),
      T("La Profonda separa le conchiglie intere da quelle incrinate, senza guardarle.",
        "The Deep One woman sorts the whole shells from the cracked ones, "
        "without looking at them.")]),

    ("migo_mothership_deposito", T("un Mi-Go registratore", "a Mi-Go registrar"),
     T("Tiene il conto di cio' che entra e di cio' che esce dalla nave. Scambia "
       "volentieri: la Terra produce materiali che su Yuggoth non crescono.",
       "It keeps count of what comes into the ship and what goes out. It "
       "trades willingly: Earth produces materials that do not grow on "
       "Yuggoth."),
     [
        {"chiave": T("cilindro", "cylinder"), "nome": T("un cilindro vuoto", "an empty cylinder"), "prezzo": 60,
         "descrizione": T("Metallo lucido, tre attacchi filettati. Vuoto, per ora.",
                          "Shiny metal, three threaded fittings. Empty, for now.")},
        {"chiave": T("lente", "lens"), "nome": T("una lente per vedere altrove",
                                      "a lens for seeing elsewhere"), "prezzo": 40,
         "descrizione": T("Guardandovi attraverso la stanza e' la stessa, ma con qualcosa in piu'.",
                          "Looking through it, the room is the same, but with something more.")},
        {"chiave": T("bisturi", "scalpel"), "nome": T("un bisturi Mi-Go", "a Mi-Go scalpel"), "prezzo": 28,
         "descrizione": T("Pensato per chele. In una mano umana e' scomodo, ma taglia lo stesso.",
                          "Made for claws. In a human hand it is awkward, but it cuts all the "
                          "same.")},
        {"chiave": T("resina", "resin"), "nome": T("una fiala di resina rigenerante",
                                       "a vial of regenerating resin"), "prezzo": 25,
         "descrizione": T("Riempie gli squarci delle membrane. Sulla pelle umana brucia, ma chiude.",
                          "It fills the tears in membranes. On human skin it burns, but it "
                          "closes.")},
        {"chiave": T("polvere", "dust"), "nome": T("una dose di polvere di tok'l", "a dose of tok'l dust"), "prezzo": 15,
         "descrizione": T("Polvere nera che assorbe la luce e restituisce un tepore ostinato.",
                          "Black dust that absorbs the light and gives back a stubborn warmth.")},
     ],
     [T("Il registratore annota un'entrata su una lastra sottile.",
        "The registrar notes an entry on a thin plate."),
      T("Il registratore ronza una cifra. Se non sai ronzare, quella e' la cifra.",
        "The registrar buzzes a figure. If you cannot buzz, that is the "
        "figure."),
      T("Il registratore soppesa un cilindro vuoto e lo rimette a posto con cura.",
        "The registrar weighs an empty cylinder and carefully puts it back.")]),

    ("yuggoth_training_mercato_fungino", T("un Mi-Go coltivatore anziano",
                                           "an elderly Mi-Go cultivator"),
     T("Sotto la volta di miceli intrecciati scambia colture e sostanze. Non "
       "contratta a voce: il prezzo viene ronzato, e chi non sa ronzare paga "
       "quello che gli viene detto.",
       "Under the vault of woven mycelium it trades cultures and "
       "substances. It does not haggle out loud: the price is buzzed, and "
       "whoever cannot buzz pays what they are told."),
     [
        {"chiave": T("fungo", "mushroom"), "nome": T("un fungo luminoso di Yuggoth",
                                      "a glowing Yuggoth mushroom"), "prezzo": 8,
         "descrizione": T("Emette una luce fredda e pulsante. Si volta piano verso chi lo tiene.",
                          "It gives off a cold, pulsing light. It turns slowly toward whoever "
                          "holds it."),
         "cibo": 20},
        {"chiave": T("spora", "spores"), "nome": T("una capsula di spore soporifere",
                                      "a capsule of sleep spores"), "prezzo": 14,
         "descrizione": T("Schiacciata rilascia una nube che rallenta anche cio' che non respira.",
                          "Crushed, it releases a cloud that slows down even things that do "
                          "not breathe.")},
        {"chiave": T("micelio", "mycelium"), "nome": T("una matassa di micelio filante",
                                        "a skein of stringy mycelium"), "prezzo": 10,
         "descrizione": T("Fibra resistente, usata dai Mi-Go per legature e suture.",
                          "A tough fiber, used by the Mi-Go for bindings and sutures.")},
        {"chiave": T("pece", "pitch"), "nome": T("un'ampolla di pece nera", "a flask of black pitch"), "prezzo": 12,
         "descrizione": T("Fredda al punto da sembrare ferma. Attaccata alla pelle non si stacca.",
                          "So cold it seems not to move. Once it sticks to the skin it will "
                          "not come off.")},
        {"chiave": T("maschera", "mask"), "nome": T("una maschera da estrazione", "a mining mask"), "prezzo": 35,
         "descrizione": T("Filtra la polvere nera delle miniere. Chi scende senza, risale peggio.",
                          "It filters the black dust of the mines. Those who go down without "
                          "one come back up worse.")},
     ],
     [T("Il coltivatore anziano ronza una cifra e attende.",
        "The elderly cultivator buzzes a figure and waits."),
      T("Il coltivatore anziano recide un fungo maturo e lo aggiunge al banco.",
        "The elderly cultivator cuts a ripe mushroom and adds it to the "
        "stall."),
      T("Una capsula di spore si apre da sola sul banco. Il coltivatore la copre con una ciotola.",
        "A capsule of spores opens by itself on the stall. The cultivator "
        "covers it with a bowl.")]),

    ("yithian_library_curatori", T("un curatore della Grande Razza",
                                   "a curator of the Great Race"),
     T("Fornisce a chi consulta gli strumenti necessari. Nulla viene regalato: "
       "ogni cosa e' annotata, e l'annotazione durera' piu' di te.",
       "It provides those who consult with the tools they need. Nothing is "
       "given away: everything is noted down, and the note will outlast you."),
     [
        {"chiave": T("lastra", "plate"), "nome": T("una lastra metallica vergine", "a blank metal plate"), "prezzo": 20,
         "descrizione": T("Metallo chiaro e sottile. Non si corrode, non si piega, non si perde.",
                          "Pale, thin metal. It does not corrode, does not bend, does not get "
                          "lost.")},
        {"chiave": T("stilo", "stylus"), "nome": T("uno stilo da incisione", "an engraving stylus"), "prezzo": 16,
         "descrizione": T("Punta durissima, impugnatura pensata per quattro appendici.",
                          "A very hard point, with a grip designed for four appendages.")},
        {"chiave": T("lente", "lens"), "nome": T("una lente dei curatori", "a curators' lens"), "prezzo": 30,
         "descrizione": T("Ingrandisce le incisioni piu' fini. A volte mostra righe che non avevi visto.",
                          "It magnifies the finest engravings. Sometimes it shows lines you "
                          "had not seen.")},
        {"chiave": T("indice", "index"), "nome": T("un indice delle ere", "an index of the ages"), "prezzo": 26,
         "descrizione": T("Elenca cosa e' archiviato e dove. Le ultime voci sono lasciate in bianco.",
                          "It lists what is archived and where. The last entries are left "
                          "blank.")},
        {"chiave": T("sigillo", "seal"), "nome": T("un sigillo di cera antica", "a seal of ancient wax"), "prezzo": 18,
         "descrizione": T("La Grande Razza lo usa per chiudere cio' che preferisce non riaprire.",
                          "The Great Race uses it to close what it would rather not reopen.")},
     ],
     [T("Il curatore annota la tua presenza su una lastra. L'annotazione restera'.",
        "The curator notes your presence on a plate. The note will remain."),
      T("Il curatore allinea gli stili per lunghezza, per la terza volta.",
        "The curator lines up the styluses by length, for the third time."),
      T("Il curatore dice: \"Prendi pure. E' gia' scritto che l'avrai preso.\"",
        "The curator says: \"Take it. It is already written that you will "
        "have taken it.\"")]),
]

# (chiave_stanza, chiave_bestiario, quanti, zona)
#
# SOLO stanze oltre la soglia. Qui gli ostili conservano l'aggressivita'
# che il bestiario assegna loro: si comportano da cio' che sono. A
# proteggere il nuovo giocatore e' la distanza, piu' l'avvertimento
# esplicito nella descrizione della stanza-soglia - non una deroga al
# comportamento delle creature.
#
#   Y'ha-nthlei  soglia: Il Pozzo Cieco          -> abisso, rovine
#   Nave madre   soglia: Il Condotto Inferiore   -> stiva
#   Yuggoth      soglia: La Cava Esterna         -> miniere, fondo
#   Biblioteca   soglia: Il Corridoio Discendente-> botola, livelli inferiori
MOSTRI = [
    ("yhanthlei_abisso", "shoggoth_minore", 1, "yhanthlei"),
    ("yhanthlei_rovine", "ibrido_profondo", 2, "yhanthlei"),
    ("migo_mothership_stiva", "byakhee", 1, "migo_mothership"),
    ("yuggoth_training_miniere", "ibrido_profondo", 1, "yuggoth_training"),
    ("yuggoth_training_fondo", "shoggoth_minore", 1, "yuggoth_training"),
    ("yithian_library_botola", "cane_di_tindalos", 1, "yithian_library"),
    ("yithian_library_livelli_inferiori", "gug", 1, "yithian_library"),
]


# Alias inglesi in piu' degli abitanti e dei mercanti, per chiave di stanza
ALIAS_EN = {
    "yhanthlei_terrazze": ("deep one",),  # non tradurre
    "yhanthlei_tempio_dagon": ("priest",),
    "yhanthlei_tempio_hydra": ("keeper",),
    "yhanthlei_barriera": ("lookout", "deep one"),  # non tradurre
    "yhanthlei_consiglio": ("eldest", "elder"),
    "yhanthlei_mercato": ("deep one", "merchant"),  # non tradurre
    "migo_mothership_volta_cilindri": ("archivist", "mi-go"),
    "migo_mothership_sala_chirurgica": ("assistant", "mi-go"),
    "migo_mothership_blister": ("navigator", "mi-go"),
    "migo_mothership_camera_ali": ("mi-go",),
    "migo_mothership_deposito": ("registrar", "mi-go"),
    "yuggoth_training_terrazze_nere": ("overseer", "mi-go"),
    "yuggoth_training_giardini_fungini": ("cultivator", "mi-go"),
    "yuggoth_training_mercato_fungino": ("cultivator", "mi-go"),
    "yuggoth_training_torre": ("voice",),
    "yithian_library_navata": ("yithian",),
    "yithian_library_archivi": ("scribe",),
    "yithian_library_torre_basalto": ("watcher",),
    "yithian_library_macchine": ("keeper",),
    "yithian_library_curatori": ("curator",),
}


def _inventario_db(inventario):
    """L'inventario come va salvato in db.negozio: ogni T() diventa il
    campo italiano piu' il gemello <campo>_en (world/economia.py,
    inventario_per_db). Se economia non ha ancora le due lingue, si
    produce lo stesso formato qui."""
    try:
        from world.economia import inventario_per_db
    except ImportError:
        inventario_per_db = None
    if inventario_per_db is not None:
        return inventario_per_db(inventario)
    fuori = []
    for voce in inventario or []:
        nuova = {}
        for campo, valore in voce.items():
            if isinstance(valore, Testo):
                nuova[campo] = valore.per("it")
                nuova[f"{campo}_en"] = valore.per("en")
            else:
                nuova[campo] = valore
        fuori.append(nuova)
    return fuori


def _stanza(chiave):
    trovate = search.search_tag(chiave, category=TAG_CATEGORY_STANZE)
    return trovate[0] if trovate else None


def _npc_esistente(stanza, chiave):
    """L'NPC gia' installato in questa stanza per questa voce, se c'e'."""
    for o in stanza.contents:
        if o.tags.get(chiave, category=TAG_NPC):
            return o
    return None


def popola_hub_alieni():
    """Popola le quattro aree. Idempotente: non duplica nulla."""
    from world.mostri import crea_mostro, imposta_frasi_ambiente
    from world.economia import crea_mercante

    npc_creati = mercanti_creati = mostri_creati = 0
    aggiornati_ref = [0]          # battute/descrizioni rinfrescate

    for chiave, nome, descrizione, frasi in NPC_AMBIENTAZIONE:
        stanza = _stanza(chiave)
        if not stanza:
            continue
        gia = _npc_esistente(stanza, chiave)
        if gia:
            # Non si ricrea, ma si AGGIORNA: cosi' arricchire questo file
            # (nuove battute, descrizione ritoccata) ha effetto anche sugli
            # abitanti gia' presenti nel mondo, invece di riguardare solo
            # le installazioni future.
            if gia.db.desc != it(descrizione):
                gia.db.desc = it(descrizione)
            if (list(gia.db.frasi_ambiente or []) != [it(f) for f in frasi]
                    or list(gia.db.frasi_ambiente_en or []) != [f.per("en") for f in frasi]):
                imposta_frasi_ambiente(gia, frasi)
                aggiornati_ref[0] += 1
            if gia.key == it(nome):
                allinea(gia, nome=nome, desc=descrizione, alias=ALIAS_EN.get(chiave, ()))
            continue
        npc = create.create_object("typeclasses.npcs.NPC", key=it(nome), location=stanza)
        npc.db.desc = it(descrizione)
        allinea(npc, nome=nome, desc=descrizione, alias=ALIAS_EN.get(chiave, ()))
        npc.db.livello = 1
        npc.db.hp = npc.db.hp_max = 20
        npc.db.ostile = False
        npc.db.attacca_a_vista = False
        npc.db.sentinella = True       # scenografia: non deve allontanarsi
        imposta_frasi_ambiente(npc, frasi)
        npc.tags.add(chiave, category=TAG_NPC)
        npc_creati += 1

    for chiave, nome, descrizione, inventario, frasi in MERCANTI:
        stanza = _stanza(chiave)
        if not stanza:
            continue
        gia = _npc_esistente(stanza, chiave)
        if gia:
            if (list(gia.db.frasi_ambiente or []) != [it(f) for f in frasi]
                    or list(gia.db.frasi_ambiente_en or []) != [f.per("en") for f in frasi]):
                imposta_frasi_ambiente(gia, frasi)
                aggiornati_ref[0] += 1
            inventario_db = _inventario_db(inventario)
            if gia.db.negozio != inventario_db:
                gia.db.negozio = inventario_db
            if gia.key == it(nome):
                allinea(gia, nome=nome, desc=descrizione, alias=ALIAS_EN.get(chiave, ()))
            continue
        mercante = crea_mercante(stanza, it(nome), descrizione, _inventario_db(inventario))
        allinea(mercante, nome=nome, desc=descrizione, alias=ALIAS_EN.get(chiave, ()))
        imposta_frasi_ambiente(mercante, frasi)
        mercante.db.sentinella = True
        mercante.tags.add(chiave, category=TAG_NPC)
        mercanti_creati += 1

    for chiave, chiave_bestiario, quanti, zona in MOSTRI:
        stanza = _stanza(chiave)
        if not stanza:
            continue
        presenti = sum(
            1 for o in stanza.contents
            if o.attributes.has("bestiario_chiave")
            and o.db.bestiario_chiave == chiave_bestiario
        )
        for _ in range(max(0, quanti - presenti)):
            m = crea_mostro(chiave_bestiario, stanza, zona=zona)
            # Sentinella per necessita', non per estetica: tutte e quattro
            # le aree condividono la stessa categoria di tag, quindi un
            # mostro lasciato libero di vagare potrebbe attraversare la
            # soglia AL CONTRARIO ed entrare nel nucleo sicuro, vanificando
            # l'intera separazione. Qui restano dove sono stati posti.
            m.db.sentinella = True
            mostri_creati += 1

    return {"npc_creati": npc_creati, "mercanti_creati": mercanti_creati,
            "mostri_creati": mostri_creati, "aggiornati": aggiornati_ref[0]}


def ripopola_hub_alieni():
    """Aggancio al ciclo di repop (world/repop.py).

    Non si usa la TABELLA_RESET generica perche' quella richiama
    crea_mostro() direttamente, e le istanze ricreate perderebbero i due
    accorgimenti che tengono in piedi il progetto di queste aree: la
    sentinella (senza cui un mostro risalirebbe nel nucleo sicuro) e la
    collocazione oltre la soglia. popola_hub_alieni() e' gia' idempotente
    e ricrea solo cio' che manca, quindi svolge esattamente il compito di
    un reset di zona, con le regole giuste.

    Ritorna il numero di creature ricomparse."""
    return popola_hub_alieni()["mostri_creati"]
