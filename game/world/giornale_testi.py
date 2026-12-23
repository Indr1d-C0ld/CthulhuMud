"""
I pezzi inventati dell'Osservatore di Arkham (vedi world/giornale.py).

Ogni voce e' un T; CRONACHE, LETTERE e CONSIGLI sono coppie (titolo,
testo). world/giornale.py li pesca da un mazzo che si rimescola solo
quando e' finito, quindi si possono aggiungere voci senza toccare altro.

Regole per scriverne altri:
- niente anno: il gioco non dice mai in che anno si e';
- niente indizi, colpevoli o finali delle indagini (world/indagini/);
- i consigli citano comandi veri: se un comando cambia, si aggiornano.
"""

from world.lingua import T

CRONACHE = [
    (T("Ponte di Garrison Street, chiuso per rumori", "Garrison Street Bridge Closed for Noises"),
     T("Gli operai del comune hanno sospeso i lavori al terzo pilone. Dicono che qualcuno, da sotto, risponde ai "
       "colpi di martello. Tiene bene il tempo.",
       "Town workmen have stopped work on the third pier. They say that someone below is answering the hammer "
       "blows. It keeps good time.")),
    (T("Un libro torna in biblioteca dopo ottant'anni", "Book Returned to Library After Eighty Years"),
     T("Era sul banco della Orne Library stamattina, bagnato di acqua di mare. La multa e' stata condonata. Il "
       "libro e' stato chiuso con la catena.",
       "It was on the desk of the Orne Library this morning, wet with sea water. The fine has been waived. The book "
       "has been chained shut.")),
    (T("L'orologio della Miskatonic batte tredici colpi", "Miskatonic Clock Strikes Thirteen"),
     T("L'orologiaio giura che il meccanismo e' in ordine. Chi era sveglio giura che il tredicesimo colpo veniva da "
       "un'altra campana, piu' vecchia, che Arkham non possiede.",
       "The clockmaker swears that the works are in order. Those who were awake swear that the thirteenth stroke came "
       "from another bell, an older one, which Arkham does not own.")),
    (T("Pesca abbondante, equipaggio perplesso", "Fine Catch, Puzzled Crew"),
     T("Il peschereccio Esther e' rientrato ai moli con le reti piene. I pesci erano gia' puliti, e disposti per "
       "grandezza.",
       "The trawler Esther came back to the docks with full nets. The fish had already been cleaned, and laid out by "
       "size.")),
    (T("Cento gatti in Pickman Street", "A Hundred Cats on Pickman Street"),
     T("Si sono seduti tutti nella stessa direzione dal tramonto all'alba, senza un miagolio. Al mattino mancava "
       "una casa. I vicini non ricordano quale.",
       "They all sat facing the same way from dusk to dawn, without a sound. In the morning a house was missing. The "
       "neighbors cannot remember which one.")),
    (T("Il sismografo non ha torto", "The Seismograph Is Not Mistaken"),
     T("L'universita' ha registrato un terremoto lungo quarantun minuti, regolare come un respiro. Nessuno ha "
       "sentito nulla, tranne i cani.",
       "The university recorded an earthquake forty-one minutes long, as regular as breathing. No one felt anything, "
       "apart from the dogs.")),
    (T("Nuova ala al museo, senza cantiere", "New Wing at the Museum, No Building Work"),
     T("Il direttore del Museo di Storia conferma che ieri il corridoio egizio finiva con un muro. Oggi finisce con "
       "una porta. Per ora resta chiusa, da entrambe le parti.",
       "The director of the Museum of History confirms that yesterday the Egyptian corridor ended in a wall. Today it "
       "ends in a door. For now it stays locked, on both sides.")),
    (T("Treno in orario, passeggeri no", "Train on Time, Passengers Not"),
     T("Il notturno da Boston e' arrivato puntuale alla stazione di Arkham, con le luci accese e nessuno a bordo. "
       "Sui sedili, i biglietti gia' forati.",
       "The night train from Boston reached Arkham station right on time, with its lamps lit and no one aboard. On "
       "the seats lay the tickets, already punched.")),
    (T("Rinviato il concerto di beneficenza", "Charity Concert Postponed"),
     T("Il violinista ha rifiutato di suonare il secondo tempo: dice che lo spartito, durante l'intervallo, e' "
       "andato avanti da solo.",
       "The violinist refused to play the second half: he says that the score went on writing itself during the "
       "interval.")),
    (T("Osservatorio: una stella di troppo", "Observatory: One Star Too Many"),
     T("Gli astronomi hanno ricontato tre volte la cintura di Orione. Poi hanno coperto il telescopio con un telo e "
       "sono andati a casa a piedi, insieme.",
       "The astronomers counted Orion's belt three times over. Then they covered the telescope with a sheet and "
       "walked home, together.")),
    (T("Lampionaio cerca sostituto", "Lamplighter Seeks Replacement"),
     T("Ha servito la citta' per trent'anni. Lascia perche' in Lich Street, dice, i lampioni si accendono prima che "
       "arrivi lui, e si inchinano.",
       "He has served the town for thirty years. He is leaving because on Lich Street, he says, the lamps light up "
       "before he gets there, and bow.")),
    (T("Trovata una scala in riva al Miskatonic", "Staircase Found on the Bank of the Miskatonic"),
     T("La magra del fiume ha scoperto undici gradini di pietra nera che scendono nell'acqua. Il geometra comunale "
       "ne ha contati undici all'andata e quattordici al ritorno.",
       "Low water has uncovered eleven steps of black stone leading down into the river. The town surveyor counted "
       "eleven on the way down and fourteen on the way up.")),
    (T("Il pane di ieri", "Yesterday's Bread"),
     T("Un fornaio di French Hill ha venduto pagnotte ancora calde che, a suo dire, non aveva mai infornato. Erano "
       "ottime. Ha chiesto a chi le ha comprate di non sognare, almeno per stanotte.",
       "A French Hill baker sold loaves, still warm, that he says he never baked. They were excellent. He has asked "
       "his customers not to dream, at least for tonight.")),
    (T("Asta record in Bad Water Road", "Record Auction on Bad Water Road"),
     T("Uno specchio senza cornice e' stato aggiudicato a un signore che nessuno in sala ha visto entrare. Nello "
       "specchio, dicono, c'era gia'.",
       "A mirror without a frame went to a gentleman whom no one in the room saw come in. In the mirror, they say, he "
       "was there already.")),
    (T("Marea fuori orario", "Tide off Schedule"),
     T("Ai moli il mare si e' ritirato alle tre di notte per diciassette minuti. Chi c'era ha visto una strada "
       "lastricata, lampioni compresi. Erano accesi.",
       "At the docks the sea drew back at three in the morning for seventeen minutes. Those present saw a paved road, "
       "streetlamps and all. They were lit.")),
    (T("Premiata la rosa piu' bella", "Prize Rose of the Year"),
     T("Ai Giardini Assiri ha vinto una varieta' mai vista, di un colore che i giurati non sono riusciti a mettere a "
       "verbale. Due di loro la vedono ancora.",
       "At the Assyrian Gardens the prize went to a variety never seen before, of a color the judges were unable to "
       "put in the minutes. Two of them can still see it.")),
    (T("Le Menti Scettiche si sciolgono, anzi no", "Skeptical Minds Disband, or Rather Do Not"),
     T("La Societa' delle Menti Scettiche ha votato lo scioglimento per mancanza di fenomeni. Il conteggio ha dato "
       "un voto in piu' dei presenti, contrario.",
       "The Society of Skeptical Minds voted to disband for lack of phenomena. The count showed one vote more than "
       "the people present, against.")),
    (T("Pugile vince contro nessuno", "Boxer Beats No One"),
     T("Al Club dei Pugili l'incontro e' durato sei riprese benche' lo sfidante non si fosse presentato. Il campione "
       "ha un occhio nero e non vuole la rivincita.",
       "At the Pugilists' Club the bout went six rounds although the challenger never showed up. The champion has a "
       "black eye and does not want a rematch.")),
    (T("La scuola chiude la lavagna", "School Closes the Blackboard"),
     T("In una classe elementare la stessa frase ricompare ogni mattina, scritta in bella calligrafia. La maestra ha "
       "corretto gli errori. Il giorno dopo c'era scritto grazie.",
       "In a grade school classroom the same sentence comes back every morning, in fine handwriting. The teacher "
       "corrected the mistakes. The next day it said thank you.")),
    (T("Aumentano le candele", "Candles Go Up"),
     T("I negozianti segnalano scorte esaurite in tre quartieri. Interrogati, i clienti rispondono che la luce "
       "elettrica, da qualche notte, arriva solo fino a un certo punto della stanza.",
       "Shopkeepers report empty shelves in three districts. When asked, customers reply that for some nights now the "
       "electric light has only reached so far into the room.")),
    (T("Il Teatro Comunale cerca il quarto attore", "Community Theatre Seeks Fourth Actor"),
     T("Il copione ne prevede tre. In scena, da sabato, ce ne sono quattro, e il quarto sa le battute degli altri.",
       "The script calls for three. Since Saturday there have been four on stage, and the fourth knows everyone "
       "else's lines.")),
    (T("Dal Cairo: scavi sospesi", "From Cairo: Digging Suspended"),
     T("Il nostro corrispondente riferisce che gli operai, a Giza, hanno trovato una porta nuova in un muro antico. "
       "Il legno e' di un tipo che cresce solo da queste parti.",
       "Our correspondent reports that workmen at Giza have found a new door in an ancient wall. The wood is of a "
       "kind that only grows around here.")),
    (T("Dal Cairo: il cammello indovino", "From Cairo: The Fortune-Telling Camel"),
     T("Al Bazaar un cammello si inginocchia davanti a chi partira' presto. Ieri si e' inginocchiato davanti a "
       "un'intera strada.",
       "At the Bazaar a camel kneels before those who will soon depart. Yesterday it knelt before an entire street.")),
    (T("Dalle Dreamlands, per posta", "From the Dreamlands, by Mail"),
     T("Un lettore ci spedisce la cartolina di un porto che non e' su nessuna carta. Il timbro e' di domani. "
       "Saluta tutti, e chiede chi ha vinto le corse.",
       "A reader has sent us a postcard of a harbor that is on no map. The postmark is tomorrow's. He sends his love, "
       "and asks who won the races.")),
    (T("Ulthar approva una nuova legge", "Ulthar Passes New Law"),
     T("Resta vietato uccidere un gatto. Da oggi e' vietato anche contraddirlo.",
       "It is still forbidden to kill a cat. As of today it is also forbidden to contradict one.")),
    (T("Neve in agosto, nel barattolo", "August Snow, in a Jar"),
     T("Una signora di Derby Street conserva in cantina un vaso di neve che non si scioglie. Ha invitato i vicini a "
       "guardarlo da vicino. Dentro, dicono, c'e' Arkham, molto piccola, con le finestre accese.",
       "A lady on Derby Street keeps a jar of snow in her cellar that will not melt. She invited the neighbors to take "
       "a closer look. Inside, they say, is Arkham, very small, with its windows lit.")),
    (T("Il postino ha ragione", "The Mailman Is Right"),
     T("Consegna ogni giorno una lettera al numero 13 di Jenkin Street, che non esiste. Ogni giorno, tornando, trova "
       "la risposta nella borsa.",
       "Every day he delivers a letter to number 13, Jenkin Street, which does not exist. Every day, on the way back, "
       "he finds the reply in his bag.")),
    (T("Smarrita un'ora", "One Hour Lost"),
     T("Fra le due e le tre di martedi' notte tutti gli orologi di French Hill si sono fermati, e poi si sono messi "
       "d'accordo. Chi avesse trovato l'ora mancante e' pregato di non usarla.",
       "Between two and three on Tuesday night every clock on French Hill stopped, and then came to an agreement. "
       "Anyone who finds the missing hour is asked not to use it.")),
]

LETTERE = [
    (T("Sul rumore dei vicini", "On the Neighbors' Noise"),
     T("Egregio direttore, abito all'ultimo piano. Vorrei che chi cammina sopra di me, la notte, si togliesse almeno "
       "gli zoccoli. (Lettera firmata)",
       "Dear Editor, I live on the top floor. I wish that whoever walks above me at night would at least take off "
       "their hooves. (Name withheld)")),
    (T("Sulla pagina degli oroscopi", "On the Horoscope Page"),
     T("Da quando l'avete tolta si e' avverato tutto. Vi prego di rimetterla, con date diverse.",
       "Ever since you dropped it, everything has come true. Please bring it back, with different dates.")),
    (T("In difesa dei corvi", "In Defense of Crows"),
     T("Chi scrive che i corvi portano sfortuna non li ha mai ascoltati. Ne ho uno che mi avverte sempre. Oggi non "
       "parla, e fissa la porta.",
       "Whoever writes that crows bring bad luck has never listened to them. I have one who always warns me. Today it "
       "is silent, and staring at the door.")),
    (T("Precisazione", "A Correction"),
     T("Avete scritto che la mia casa e' disabitata. Ci viviamo in nove da centoquarant'anni, e gradiremmo delle "
       "scuse, e qualche visita.",
       "You wrote that my house is uninhabited. Nine of us have lived here for a hundred and forty years, and we "
       "would appreciate an apology, and some visitors.")),
    (T("Sull'istruzione", "On Education"),
     T("Mio figlio e' tornato dalla Miskatonic con una laurea, un tic e un alfabeto di trentuno lettere. La retta "
       "comprende tutto, o ci sara' un supplemento?",
       "My son has come back from Miskatonic with a degree, a twitch and an alphabet of thirty-one letters. Does the "
       "tuition cover everything, or will there be a surcharge?")),
    (T("Ringraziamento", "With Thanks"),
     T("Ringrazio chi, sabato, mi ha accompagnato fino a casa nella nebbia tenendomi la mano. Vorrei sapere chi era, "
       "e perche' aveva la mano cosi' lunga.",
       "I wish to thank whoever walked me home through the fog on Saturday, holding my hand. I would like to know who "
       "it was, and why the hand was so long.")),
    (T("Sul prezzo del pesce", "On the Price of Fish"),
     T("Costa ogni giorno di meno, e il pescivendolo sorride ogni giorno di piu'. Qualcuno controlli.",
       "It gets cheaper every day, and every day the fishmonger smiles a little more. Somebody ought to look into "
       "it.")),
    (T("Un sogno ricorrente", "A Recurring Dream"),
     T("Sogno da settimane una citta' sotto il mare. Ieri ho scoperto che la sogna anche il mio dentista, la stessa, "
       "tre strade piu' in la'. Ci siamo dati appuntamento.",
       "For weeks I have dreamed of a city under the sea. Yesterday I learned that my dentist dreams of it too, the "
       "same one, three streets over. We have arranged to meet.")),
    (T("Protesta", "A Complaint"),
     T("Il monumento ai fondatori ha cambiato di nuovo posizione. Non e' decoroso, e blocca il passo carraio.",
       "The founders' monument has changed its pose again. It is undignified, and it is blocking my driveway.")),
    (T("Sulla radio", "On the Wireless"),
     T("Trovo che la musica dopo mezzanotte sia molto bella. Mio marito dice che dopo mezzanotte non trasmettono. "
       "Balliamo lo stesso.",
       "I find the music after midnight quite lovely. My husband says that there is no broadcast after midnight. We "
       "dance all the same.")),
    (T("Una domanda al parroco", "A Question for the Minister"),
     T("Se una preghiera riceve risposta, e la risposta e' una domanda, bisogna continuare?",
       "If a prayer is answered, and the answer is a question, is one supposed to go on?")),
    (T("Dal faro", "From the Lighthouse"),
     T("Avviso i naviganti che da lunedi' la luce non la accendo io. Continua a funzionare benissimo.",
       "Mariners should know that since Monday I have not been the one lighting the lamp. It continues to work "
       "perfectly.")),
    (T("Sul nuovo inquilino", "On the New Lodger"),
     T("Paga puntuale, non fa rumore, non mangia. Da quando c'e' lui, pero', la casa ha una finestra in meno.",
       "He pays on time, makes no noise and never eats. Since he moved in, however, the house has had one window "
       "fewer.")),
    (T("Un invito alla calma", "A Call for Calm"),
     T("Leggo troppe lettere allarmate su questa pagina. Vivo ad Arkham da sempre e non e' mai successo niente. Non "
       "a me. Non piu'.",
       "I read too many alarmed letters on this page. I have lived in Arkham all my life and nothing has ever "
       "happened. Not to me. Not any more.")),
]

# Comandi e luoghi veri: vedi tests/test_mondo_vivo.py
CONSIGLI = [
    (T("Uno studente manca da tre notti", "A Student Has Been Missing for Three Nights"),
     T("Il dottor Armitage cerca aiuto, nella Sala Comune della Miskatonic. |wCHIEDI ARMITAGE|n: e' il modo migliore "
       "di imparare come funziona questa citta'.",
       "Dr. Armitage is looking for help, in the Miskatonic Common Room. |wASK ARMITAGE|n: there is no better way to "
       "learn how this town works.")),
    (T("La nostra redazione cerca una mano", "Our Own Newsroom Needs a Hand"),
     T("Riceviamo lettere che preferiremmo non ricevere. Chi ha buon occhio passi dall'Osservatore, in Via College "
       "Est: |wCHIEDI GIORNALISTA|n.",
       "We receive letters that we would rather not receive. If you have a sharp eye, call at the Observer, on East "
       "College Street: |wASK REPORTER|n.")),
    (T("Radio WHPL cerca ascoltatori attenti", "WHPL Radio Seeks Careful Listeners"),
     T("Lo speaker ha una cosa da far sentire, e non a tutti. In Viale Peabody Nord: |wCHIEDI SPEAKER|n.",
       "The announcer has something to play, though not for everyone. On North Peabody Avenue: |wASK ANNOUNCER|n.")),
    (T("Alla Casa di Riposo si dorme troppo", "Too Much Sleep at the Home for the Elderly"),
     T("Un'infermiera ne parlerebbe volentieri con qualcuno di fuori. In Via Derby Est: |wCHIEDI INFERMIERA|n.",
       "A nurse would gladly talk about it with someone from outside. On East Derby Street: |wASK NURSE|n.")),
    (T("La mente e' un muscolo delicato", "The Mind Is a Delicate Muscle"),
     T("Quello che vedi si paga in sanita' mentale. Tienila d'occhio con |wSCHEDA|n e, quando cala, cerca un "
       "terapeuta: |wTERAPIA|n mostra le sedute e i prezzi.",
       "What you see is paid for in sanity. Keep an eye on it with |wSCORE|n and, when it runs low, find a "
       "therapist: |wTHERAPY|n shows the sessions and their prices.")),
    (T("Negozi chiusi, porte aperte", "Shops Shut, Doors Open"),
     T("Molte botteghe di Arkham chiudono la sera. |wORARI|n dice quando apre quella in cui sei, |wORA|n che ora e'. "
       "Una giornata qui dura mezz'ora delle tue.",
       "Many Arkham shops close in the evening. |wHOURS|n tells you when the one you are in opens, |wTIME|n what time "
       "it is. A day here lasts half an hour of yours.")),
    (T("Fuggire non e' una vergogna", "There Is No Shame in Running"),
     T("|wFUGGI|n costa un po' di esperienza, morire costa di piu'. Prima di attaccare, |wVALUTA|n l'avversario; e "
       "con |wCODARDIA|n decidi a che punto le gambe partono da sole.",
       "|wFLEE|n costs a little experience, dying costs more. Before you attack, |wCONSIDER|n your opponent; and with "
       "|wWIMPY|n you decide when your legs start running on their own.")),
    (T("Occhi al cielo", "Eyes on the Sky"),
     T("|wMETEO|n dice che tempo fa e com'e' la luna. C'e' chi il temporale lo aspetta per lanciare i propri "
       "incantesimi, e chi la luna la aspetta per altri motivi.",
       "|wWEATHER|n tells you what the sky is doing, and the moon. Some wait for a storm to cast their spells, and "
       "some wait for the moon for other reasons.")),
    (T("Chi dorme piglia sogni", "Early to Bed"),
     T("|wSOGNA|n puo' portarti nelle Dreamlands, |wSVEGLIATI|n riportarti indietro. Senza la skill Sognare e' piu' "
       "facile finire in un incubo.",
       "|wDREAM|n can take you to the Dreamlands, |wWAKE|n can bring you back. Without the Dreaming skill a nightmare "
       "is more likely.")),
    (T("Un taccuino vale piu' di una pistola", "A Notebook Is Worth More Than a Gun"),
     T("Durante un'indagine |wTACCUINO|n raccoglie i tuoi indizi e |wCOLLEGA|n ne unisce due che stanno bene insieme. "
       "Se non sai che cosa fare, |wINCARICHI|n ricorda a che punto sei.",
       "During an investigation |wNOTEBOOK|n gathers your clues and |wCOMBINE|n joins two that belong together. If you "
       "do not know what to do next, |wQUEST|n reminds you where you were.")),
]

ANNUNCI = [
    T("Vendesi pianoforte. Suona da solo, ma solo di domenica. Trasporto a carico di chi lo compra, di giorno.",
      "Piano for sale. Plays by itself, but only on Sundays. Buyer collects, by daylight."),
    T("Cercasi governante per casa tranquilla. Le stanze sono sei, o sette.",
      "Housekeeper wanted for quiet home. There are six rooms, or seven."),
    T("Perduto cane nero, molto grande. Se vi trova lui, state fermi.",
      "Lost: black dog, very large. If he finds you first, stand still."),
    T("Affittasi soffitta con angoli insoliti. Ideale per studenti di matematica.",
      "Attic to let, unusual angles. Would suit a student of mathematics."),
    T("Si compra argento, in qualunque forma, a qualunque ora, con una certa urgenza.",
      "Silver bought, in any shape, at any hour, with some urgency."),
    T("Lezioni di latino. Non si legge ad alta voce.", "Latin lessons. No reading aloud."),
    T("Mortis & Carver, pompe funebri. Discrezione, puntualita', seconde possibilita'.",
      "Mortis & Carver, undertakers. Discretion, punctuality, second chances."),
    T("Scambio incubo ricorrente con altro di pari durata.", "Will trade recurring nightmare for another of equal "
                                                             "length."),
    T("Cercasi testimoni della processione di giovedi' notte. Astenersi chi vi ha preso parte.",
      "Witnesses sought for Thursday night's procession. Participants need not apply."),
    T("Regalasi grammofono con un disco solo. Il disco non si toglie.",
      "Free to good home: gramophone with one record. The record does not come off."),
    T("Barca a remi, quasi nuova, un solo proprietario. Riaffiorata martedi'.",
      "Rowing boat, nearly new, one owner. Resurfaced on Tuesday."),
    T("Signora rispettabile offre camera con vista. La vista cambia.",
      "Respectable lady offers room with a view. The view changes."),
    T("Si riparano orologi, anche quelli che vanno all'indietro.",
      "Clocks repaired, including those that run backward."),
    T("A chi ha lasciato una scala appoggiata alla mia finestra del terzo piano: e' ancora li'. Venite a riprendervi "
      "anche il resto.",
      "To whoever left a ladder against my third-floor window: it is still there. Kindly collect the rest as well."),
    T("Cappelli su misura, per ogni numero di teste.", "Hats made to measure, for any number of heads."),
    T("Pearson e Figli: e' Natale tutto l'anno, che lo vogliate o no.",
      "Pearson and Sons: it is Christmas all year round, whether you like it or not."),
    T("Smarrito un nome, breve, di famiglia. Chi lo pronuncia e' pregato di restituirlo.",
      "Lost: a name, short, in the family for years. If you find yourself saying it, please return it."),
    T("Cercasi compagni per partita a scacchi a distanza. L'avversario non rivela da dove scrive.",
      "Partners wanted for correspondence chess. The opponent does not say where he is writing from."),
    T("Terreno edificabile, vista fiume. Le pietre in cerchio restano dove sono.",
      "Building plot, river view. The stones in a circle stay where they are."),
    T("Vendesi abito da sposa, mai usato, sempre caldo.", "Wedding dress for sale, never worn, always warm."),
    T("Traduttore cercasi. Lingua sconosciuta, paga in anticipo.",
      "Translator wanted. Language unknown, payment in advance."),
    T("Collezionista cerca chiavi di porte che non ci sono piu'.",
      "Collector seeks keys to doors that are no longer there."),
    T("Il signore che lunedi' ha comprato tutto il sale e' pregato di dirci perche'.",
      "Would the gentleman who bought up all the salt on Monday please tell us why."),
    T("Pozzo profondo, acqua ottima. Vendesi per eccesso di eco.",
      "Deep well, excellent water. For sale owing to too much echo."),
    T("Al Grand Hotel la stanza 13 torna disponibile. L'ospite precedente e' ancora nel registro.",
      "Room 13 at the Grand Hotel is available again. The previous guest is still in the register."),
    T("Cercasi guardiano notturno per il cimitero. Non e' un lavoro solitario.",
      "Night watchman wanted for the cemetery. It is not lonely work."),
    T("Occhiali trovati nel parco. Chi li prova vede il parco com'era. Ritirarli presto.",
      "Spectacles found in the park. Try them on and you see the park as it used to be. Please collect them soon."),
    T("Si cercano due voci per il coro della domenica. Le altre le abbiamo, ma non sappiamo da dove vengano.",
      "Two voices wanted for the Sunday choir. We have the others, but do not know where they come from."),
    T("Ombrelli, ceri, corda robusta: da Halloran, dietro la stazione. Non chiediamo a che cosa servono.",
      "Umbrellas, candles, stout rope: at Halloran's, behind the station. We do not ask what they are for."),
    T("Ringrazio per grazia ricevuta. Ora, per favore, basta.",
      "My thanks for a prayer answered. Now please stop."),
]
