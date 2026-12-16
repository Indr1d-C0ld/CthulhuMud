"""
Social (Fase G, undicesima e ultima tornata prima degli NPC ostili):
confermati dalla scansione esaustiva (info_socials.txt + le 21 pagine
socials/*.txt) come 203 comandi di puro testo di ambientazione, senza
alcuna meccanica (nessuno modifica stat, combattimento, o altro) - un
lavoro di VOLUME di contenuto, non di design.

Ogni social della fonte ha fino a 3 forme d'uso (senza bersaglio, su se
stessi, su un bersaglio) e fino a 4 prospettive per forma (S=sintassi,
A=attore, O=osservatori, T=bersaglio) - qui riprodotte come
"senza_bersaglio"/"su_se_stesso"/"su_bersaglio", ciascuna con le chiavi
"attore"/"osservatori"/["bersaglio"]. Alcuni social della fonte (es.
HUG, KISS, SLAP...) non hanno una forma libera: usarli senza bersaglio
mostra solo un prompt ("Whom do you wish to hug?").

Fase G (undicesima tornata) copriva 33 social. Fase J ha aggiunto il
resto in quattro tornate (2026-09-13), usando un parser dedicato sulle
21 pagine socials/*.txt per non perdere o storpiare nessuna voce su un
volume cosi' alto: +77 (lettere A-H), +75 (lettere I-Y), +19 (categoria
"sessuale" - KISS era gia' presente dalla prima tornata, corretto qui
sotto). **Con questo la trascrizione e' completa**: 204 social su 204
individuati nel corpus (un social in piu' dei 203 "ufficiali" elencati
in info_socials.txt - HIGHFIVE e SLOBBER esistono come pagine reali ma
non risultano nel conteggio dell'indice, inclusi comunque entrambi;
manca solo TWEAK, presente nell'indice ma assente dal corpus scaricato
- un vero buco della scansione, non un'omissione nostra: 204 e' quindi
il massimo raggiungibile con il materiale scaricato).

La categoria "sessuale" (20 social, di cui 19 aggiunti nella quarta
tornata + KISS) resta esplicitamente vietata ai newbie dalla fonte:
"their use is slightly restricted in that newbies cannot use them" -
applicato con il flag "vietato_newbie" per ogni voce (verificato in
commands/cthulhu_socials.py contro world.professions_newbie). Il
registro rimane comunque PG-13 come nella fonte: "Sexual socials do
not include any graphic or explicitly obscene content" - qui tradotti
mantenendo lo stesso registro allusivo, mai esplicito, dell'originale.
KISS era stato erroneamente costruito in Fase G come social libero/
amichevole: la fonte lo classifica sotto "Sexual Socials" - corretto
in Fase J aggiungendo "vietato_newbie".

Per i pronomi di genere nei messaggi in terza persona (es. "si guarda
allo specchio" vs "guarda se stessa"), si usa Character.db.genere
("m"/"f", default "m" - CmdGender in commands/cthulhu_socials.py).
"""

from world.lingua import N, T

SOCIALS = {
    "aargh": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("AAAARRRRGGGGHHHH!!!!!!", "AAAARRRRGGGGHHHH!!!!!!"),
            "osservatori": T("{attore} getta la testa all'indietro e ulula di pura frustrazione!", "{attore} throws back $his head and howls in sheer frustration!"),
        },
        "su_se_stesso": {
            "attore": T("Urli di frustrazione contro la tua stessa stupidita'!", "You scream in frustration at your own stupidity!"),
            "osservatori": T("{attore} urla di frustrazione contro {rif} stesso/a!", "{attore} screams in frustration at {rif}!"),
        },
        "su_bersaglio": {
            "attore": T("Urli di frustrazione e allunghi le mani verso la gola di {bersaglio}!", "You scream your frustration and grab for {bersaglio}'s throat!"),
            "osservatori": T("{attore} ulula di frustrazione e si avventa su {bersaglio}, cercando di strangolarlo/a!", "{attore} howls in frustration and leaps for {bersaglio}, trying to throttle $t_him!"),
            "bersaglio": T("{attore} ti afferra alla gola con entrambe le mani, ululando di frustrazione!", "{attore} grabs for your throat with both hands, howling in frustration!"),
        },
    },
    "accuse": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Accusi tutti quanti!", "You accuse everyone!"),
            "osservatori": T("{attore} sembra avere la coscienza sporca.", "{attore} seems to have a guilty conscience."),
        },
        "su_se_stesso": {
            "attore": T("Accusi te stesso/a.", "You accuse yourself."),
            "osservatori": T("{attore} sembra avere la coscienza sporca con {rif} stesso/a.", "{attore} seems to be feeling guilty about {rif}."),
        },
        "su_bersaglio": {
            "attore": T("Guardi {bersaglio} con aria accusatoria.", "You look accusingly at {bersaglio}."),
            "osservatori": T("{attore} guarda {bersaglio} con aria accusatoria.", "{attore} looks accusingly at {bersaglio}."),
            "bersaglio": T("{attore} ti guarda con aria accusatoria.", "{attore} looks accusingly at you."),
        },
    },
    "apologize": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Ti scusi profusamente con tutti.", "You apologize profusely to everyone."),
            "osservatori": T("{attore} si scusa profusamente con tutti.", "{attore} apologizes profusely to everyone."),
        },
        "su_se_stesso": {
            "attore": T("Ti scusi con te stesso/a. Non dovresti trattarti cosi' male.", "You apologize to yourself. You really shouldn't treat yourself so badly."),
            "osservatori": T("{attore} si scusa con {rif} stesso/a per qualcosa che a quanto pare ha fatto a se stesso/a.", "{attore} apologizes to {rif} for something $he apparently did to $himself."),
        },
        "su_bersaglio": {
            "attore": T("Ti scusi sinceramente con {bersaglio}.", "You apologize sincerely to {bersaglio}."),
            "osservatori": T("{attore} si scusa sinceramente con {bersaglio}.", "{attore} sincerely apologizes to {bersaglio}."),
            "bersaglio": T("{attore} si scusa sinceramente con te, implorando il tuo perdono.", "{attore} sincerely apologizes to you, begging for your forgiveness."),
        },
    },
    "applaud": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("CLAP! CLAP! CLAP! CLAP!", "CLAP! CLAP! CLAP! CLAP!"),
            "osservatori": T("{attore} applaude rumorosamente.", "{attore} applauds loudly."),
        },
        "su_se_stesso": {
            "attore": T("Sei ridotto/a ad applaudire te stesso/a.", "You're reduced to applauding yourself."),
            "osservatori": T("{attore} e' tristemente ridotto/a ad applaudire {rif} stesso/a.", "{attore} is sadly reduced to applauding {rif}."),
        },
        "su_bersaglio": {
            "attore": T("Fai un applauso a {bersaglio}.", "You give {bersaglio} a round of applause."),
            "osservatori": T("{attore} fa un fragoroso applauso a {bersaglio}.", "{attore} gives {bersaglio} a loud round of applause."),
            "bersaglio": T("{attore} ti fa un fragoroso applauso! Ottimo lavoro!", "{attore} gives you a loud round of applause! Great job!"),
        },
    },
    "beg": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Imploro gli Dei pieta'! Non trattenere il fiato...", "You beg the Gods for mercy! Don't hold your breath..."),
            "osservatori": T("{attore} implora sciocchamente pieta' dagli Dei!", "{attore} foolishly begs the Gods for mercy!"),
        },
        "su_se_stesso": {
            "attore": T("Implorare te stesso/a per pieta' non serve granche', vero?", "Begging yourself for mercy doesn't really help, does it?"),
            "osservatori": T("{attore} implora se stesso/a per pieta', senza molto senso.", "{attore} begs $himself for mercy, which makes little sense."),
        },
        "su_bersaglio": {
            "attore": T("Implori {bersaglio} per pieta'!", "You beg {bersaglio} for mercy!"),
            "osservatori": T("{attore} implora {bersaglio} per pieta'!", "{attore} begs {bersaglio} for mercy!"),
            "bersaglio": T("{attore} ti implora per pieta'!", "{attore} begs you for mercy!"),
        },
    },
    "blush": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Le tue guance bruciano mentre inizi ad arrossire.", "Your cheeks burn as you start to blush."),
            "osservatori": T("{attore} arrossisce.", "{attore} blushes."),
        },
        "su_se_stesso": {
            "attore": T("Arrossisci per la tua stessa follia.", "You blush at your own folly."),
            "osservatori": T("{attore} arrossisce per le proprie azioni.", "{attore} blushes at $his own actions."),
        },
        "su_bersaglio": {
            "attore": T("Inizi ad arrossire quando vedi {bersaglio}.", "You start to blush when you see {bersaglio}."),
            "osservatori": T("{attore} guarda {bersaglio} e inizia ad arrossire.", "{attore} looks at {bersaglio} and starts to blush."),
            "bersaglio": T("{attore} inizia ad arrossire quando ti guarda.", "{attore} starts to blush when $he looks at you."),
        },
    },
    "boast": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti vanti ad alta voce di tutte le tue straordinarie imprese.", "You boast loudly of all your amazing accomplishments."),
            "osservatori": T("{attore} si vanta ad alta voce delle proprie \"straordinarie\" imprese.", "{attore} boasts loudly about $his \"amazing\" accomplishments."),
        },
        "su_se_stesso": {
            "attore": T("Inizi a vantarti con te stesso/a delle tue imprese! Che pubblico ricettivo!", "You start boasting to yourself about your accomplishments! What a receptive audience!"),
            "osservatori": T("{attore} inizia a vantarsi con se stesso/a delle proprie imprese.", "{attore} starts boasting to $himself about $his accomplishments."),
        },
        "su_bersaglio": {
            "attore": T("Inizi a vantarti con {bersaglio} delle tue \"grandi\" gesta.", "You start boasting to {bersaglio} about your \"great\" deeds."),
            "osservatori": T("{attore} inizia a vantarsi con {bersaglio} delle proprie \"grandi\" gesta.", "{attore} starts boasting to {bersaglio} about $his \"great\" deeds."),
            "bersaglio": T("{attore} inizia a vantarsi con te delle proprie \"grandi\" gesta.", "{attore} starts boasting to you about $his \"great\" deeds."),
        },
    },
    "bow": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti inchini profondamente.", "You bow deeply."),
            "osservatori": T("{attore} si inchina profondamente.", "{attore} bows deeply."),
        },
        "su_se_stesso": {
            "attore": T("Provi a inchinarti a te stesso/a e per poco non cadi.", "You try to bow to yourself and nearly fall over."),
            "osservatori": T("{attore} prova a inchinarsi a {rif} stesso/a e per poco non cade.", "{attore} tries to bow to {rif} and nearly falls over."),
        },
        "su_bersaglio": {
            "attore": T("Ti inchini davanti a {bersaglio}.", "You bow before {bersaglio}."),
            "osservatori": T("{attore} si inchina davanti a {bersaglio}.", "{attore} bows before {bersaglio}."),
            "bersaglio": T("{attore} si inchina davanti a te.", "{attore} bows before you."),
        },
    },
    "cheer": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Esulti e balli mentre la gioia dentro di te esplode!", "You cheer and dance as the joy within you bursts forth!"),
            "osservatori": T("{attore} esulta rumorosamente mentre la sua gioia travolgente esplode!", "{attore} cheers loudly as $his overwhelming joy bursts forth!"),
        },
        "su_se_stesso": {
            "attore": T("Esulti rumorosamente per te stesso/a, visto che nessun altro lo fara'.", "You loudly cheer for yourself, since nobody else will."),
            "osservatori": T("{attore} esulta rumorosamente per se stesso/a, visto che nessun altro lo fara'.", "{attore} cheers loudly for $himself, since nobody else will."),
        },
        "su_bersaglio": {
            "attore": T("Esulti rumorosamente per {bersaglio}!", "You loudly cheer {bersaglio} on!"),
            "osservatori": T("{attore} inizia a esultare rumorosamente per {bersaglio}!", "{attore} starts loudly cheering for {bersaglio}!"),
            "bersaglio": T("{attore} inizia a esultare rumorosamente per te!", "{attore} starts loudly cheering for you!"),
        },
    },
    "comfort": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Provi invano a confortare te stesso/a.", "You vainly try to comfort yourself."),
            "osservatori": T("{attore} prova invano a confortare {rif} stesso/a.", "{attore} vainly tries to comfort {rif}."),
        },
        "su_bersaglio": {
            "attore": T("Conforti {bersaglio}.", "You comfort {bersaglio}."),
            "osservatori": T("{attore} conforta {bersaglio}.", "{attore} comforts {bersaglio}."),
            "bersaglio": T("{attore} ti conforta.", "{attore} comforts you."),
        },
    },
    "cry": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Scoppi in lacrime! WAAAAAAAA!", "You burst into tears! WAAAAAAAA!"),
            "osservatori": T("{attore} scoppia in lacrime!", "{attore} bursts into tears!"),
        },
        "su_se_stesso": {
            "attore": T("Del tutto inconsolabile, inizi a piangere tra te e te.", "Utterly inconsolable, you start crying to yourself."),
            "osservatori": T("{attore} inizia a piangere tra se' e se', a quanto pare inconsolabile.", "{attore} starts crying to $himself, apparently inconsolable."),
        },
        "su_bersaglio": {
            "attore": T("Corri da {bersaglio} e inizi a piangere sulla sua spalla!", "You run to {bersaglio} and start crying on $t_his shoulder!"),
            "osservatori": T("{attore} corre da {bersaglio} e inizia a piangere sulla sua spalla.", "{attore} runs to {bersaglio} and starts crying on $t_his shoulder."),
            "bersaglio": T("{attore} corre da te e inizia a piangere sulla tua spalla!", "{attore} runs up to you and starts crying on your shoulder!"),
        },
    },
    "dance": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Balli come un Boemo scatenato!", "You dance around like a wild Bohemian!"),
            "osservatori": T("{attore} balla come un Boemo scatenato!", "{attore} dances around like a wild Bohemian!"),
        },
        "su_se_stesso": {
            "attore": T("Balli un ballo solitario con te stesso/a.", "You dance a lonely dance with yourself."),
            "osservatori": T("{attore} balla un ballo triste e solitario con se stesso/a.", "{attore} dances a sad, lonely dance with $himself."),
        },
        "su_bersaglio": {
            "attore": T("Prendi la mano di {bersaglio} e la fai volteggiare sulla pista da ballo!", "You take {bersaglio}'s hand and twirl $t_him around the dance floor!"),
            "osservatori": T("{attore} prende la mano di {bersaglio} e la fa volteggiare sulla pista da ballo!", "{attore} takes {bersaglio}'s hand and twirls $t_him around the dance floor!"),
            "bersaglio": T("{attore} prende la tua mano e ti fa volteggiare sulla pista da ballo!", "{attore} takes your hand and twirls you around the dance floor!"),
        },
    },
    "glare": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Guardi tutti con aria sospettosa.", "You glare at everyone suspiciously."),
            "osservatori": T("{attore} guarda tutti con aria sospettosa.", "{attore} glares at everyone suspiciously."),
        },
        "su_se_stesso": {
            "attore": T("Guardi con rabbia le tue stesse azioni.", "You glare angrily at your own actions."),
            "osservatori": T("{attore} guarda con rabbia le proprie azioni.", "{attore} glares angrily at $his own actions."),
        },
        "su_bersaglio": {
            "attore": T("Guardi {bersaglio} con freddezza.", "You glare coldly at {bersaglio}."),
            "osservatori": T("{attore} guarda {bersaglio} con freddezza.", "{attore} glares coldly at {bersaglio}."),
            "bersaglio": T("{attore} ti guarda con freddezza.", "{attore} glares coldly at you."),
        },
    },
    "grin": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Sogghigni in modo malvagio.", "You grin evilly."),
            "osservatori": T("{attore} sogghigna in modo malvagio.", "{attore} grins evilly."),
        },
        "su_se_stesso": {
            "attore": T("Sogghigni per i tuoi stessi pensieri maliziosi.", "You grin at your own naughty thoughts."),
            "osservatori": T("{attore} sogghigna per i propri pensieri.", "{attore} grins at $his own thoughts."),
        },
        "su_bersaglio": {
            "attore": T("Sogghigni in modo malvagio verso {bersaglio}.", "You grin evilly at {bersaglio}."),
            "osservatori": T("{attore} sogghigna in modo malvagio verso {bersaglio}.", "{attore} grins evilly at {bersaglio}."),
            "bersaglio": T("{attore} ti sogghigna in modo malvagio.", "{attore} grins evilly at you."),
        },
    },
    "growl": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Ringhi minacciosamente.", "You growl dangerously."),
            "osservatori": T("{attore} ringhia minacciosamente.", "{attore} growls dangerously."),
        },
        "su_se_stesso": {
            "attore": T("Ringhi per la tua stessa stupidita'.", "You growl at your own stupidity."),
            "osservatori": T("{attore} ringhia per la propria stupidita'.", "{attore} growls at $his own stupidity."),
        },
        "su_bersaglio": {
            "attore": T("Ringhi minacciosamente verso {bersaglio}!", "You growl dangerously at {bersaglio}!"),
            "osservatori": T("{attore} ringhia minacciosamente verso {bersaglio}!", "{attore} growls dangerously at {bersaglio}!"),
            "bersaglio": T("{attore} ti ringhia contro minacciosamente!", "{attore} growls dangerously at you!"),
        },
    },
    "hug": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Hai solo te stesso/a da abbracciare. Che tristezza...", "You have only yourself to hug. How sad..."),
            "osservatori": T("{attore} abbraccia se stesso/a, non avendo nessun altro.", "{attore} hugs $himself, having no one else."),
        },
        "su_bersaglio": {
            "attore": T("Abbracci {bersaglio} forte!", "You hug {bersaglio} tightly!"),
            "osservatori": T("{attore} abbraccia {bersaglio} forte!", "{attore} hugs {bersaglio} tightly!"),
            "bersaglio": T("{attore} ti abbraccia forte!", "{attore} hugs you tightly!"),
        },
    },
    "kiss": {
        # Corretto in Fase J: la fonte (info_socials.txt) classifica KISS
        # sotto "Sexual Socials", non "Friendly" - qui erroneamente
        # trattato come amichevole/libero nella prima tornata (Fase G).
        # "categoria" resta descrittiva del tono (non e' esplicito ne'
        # osceno, coerente con "Sexual socials do not include any
        # graphic or explicitly obscene content"), ma vietato_newbie
        # applica ora la restrizione reale della fonte.
        "categoria": "amichevole",
        "vietato_newbie": True,
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Provi goffamente a baciare te stesso/a. Che tristezza...", "You awkwardly try to kiss yourself. How sad..."),
            "osservatori": T("{attore} prova goffamente a baciare se stesso/a.", "{attore} awkwardly tries to kiss $himself."),
        },
        "su_bersaglio": {
            "attore": T("Dai a {bersaglio} un bacio appassionato!", "You give {bersaglio} an ardent kiss!"),
            "osservatori": T("{attore} da' a {bersaglio} un bacio appassionato!", "{attore} gives {bersaglio} an ardent kiss!"),
            "bersaglio": T("{attore} ti da' un bacio appassionato!", "{attore} gives you an ardent kiss!"),
        },
    },
    "laugh": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Cadi a terra dalle risate.", "You fall down laughing."),
            "osservatori": T("{attore} cade a terra dalle risate.", "{attore} falls down laughing."),
        },
        "su_se_stesso": {
            "attore": T("Ridi rumorosamente di te stesso/a!", "You laugh loudly at yourself!"),
            "osservatori": T("{attore} ride rumorosamente di se stesso/a!", "{attore} laughs loudly at $himself!"),
        },
        "su_bersaglio": {
            "attore": T("Ridi rumorosamente delle azioni di {bersaglio}!", "You laugh loudly at {bersaglio}'s actions!"),
            "osservatori": T("{attore} ride rumorosamente delle azioni di {bersaglio}!", "{attore} laughs loudly at {bersaglio}'s actions!"),
            "bersaglio": T("{attore} ride rumorosamente delle tue azioni!", "{attore} laughs loudly at your actions!"),
        },
    },
    "nod": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Annuisci.", "You nod."),
            "osservatori": T("{attore} annuisce.", "{attore} nods."),
        },
        "su_se_stesso": {
            "attore": T("Annuisci alle istruzioni delle voci nella tua testa.", "You nod at the instructions from the voices in your head."),
            "osservatori": T("{attore} annuisce in silenzio alle voci nella propria testa.", "{attore} nods silently at the voices in $his head."),
        },
        "su_bersaglio": {
            "attore": T("Annuisci verso {bersaglio}.", "You nod at {bersaglio}."),
            "osservatori": T("{attore} annuisce verso {bersaglio}.", "{attore} nods at {bersaglio}."),
            "bersaglio": T("{attore} ti fa un cenno d'assenso.", "{attore} nods at you in agreement."),
        },
    },
    "pat": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti dai una pacca sulla testa per rassicurarti.", "You pat yourself on the head to reassure yourself."),
            "osservatori": T("{attore} si da' una pacca sulla testa per rassicurarsi.", "{attore} pats $himself on the head for reassurance."),
        },
        "su_bersaglio": {
            "attore": T("Dai una pacca sulla testa a {bersaglio}.", "You pat {bersaglio} on the head."),
            "osservatori": T("{attore} da' una pacca sulla testa a {bersaglio}.", "{attore} pats {bersaglio} on the head."),
            "bersaglio": T("{attore} ti da' una pacca sulla testa.", "{attore} pats you on the head."),
        },
    },
    "ponder": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti siedi e rifletti sulla situazione. Hmmmm....", "You sit down and ponder the situation. Hmmmm...."),
            "osservatori": T("{attore} si siede e riflette sulla situazione.", "{attore} sits down and ponders the situation."),
        },
        "su_se_stesso": {
            "attore": T("Ti siedi e rifletti sulla tua stessa domanda. Hmmmm....", "You sit down and ponder your own question. Hmmmm...."),
            "osservatori": T("{attore} si siede e riflette sulla propria domanda.", "{attore} sits down and ponders $his own question."),
        },
        "su_bersaglio": {
            "attore": T("Ti siedi e rifletti sulla domanda di {bersaglio}. Hmmmm....", "You sit down and ponder {bersaglio}'s question. Hmmmm...."),
            "osservatori": T("{attore} si siede e riflette sulla domanda di {bersaglio}.", "{attore} sits down and ponders {bersaglio}'s question."),
            "bersaglio": T("{attore} si siede e riflette sulla tua domanda.", "{attore} sits down and ponders your question."),
        },
    },
    "poke": {
        "categoria": "neutro",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti dai una gomitata nelle costole. OUCH!", "You poke yourself in the ribs. OUCH!"),
            "osservatori": T("{attore} si da' una gomitata nelle costole.", "{attore} pokes $himself in the ribs."),
        },
        "su_bersaglio": {
            "attore": T("Dai una gomitata nelle costole a {bersaglio}.", "You poke {bersaglio} in the ribs."),
            "osservatori": T("{attore} da' una gomitata nelle costole a {bersaglio}.", "{attore} pokes {bersaglio} in the ribs."),
            "bersaglio": T("{attore} ti da' una gomitata nelle costole.", "{attore} pokes you in the ribs."),
        },
    },
    "punch": {
        "categoria": "ostile",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti dai un pugno nello stomaco. Si', te lo meriti.", "You punch yourself in the gut. Yeah, you deserve it."),
            "osservatori": T("{attore} si da' un pugno nello stomaco.", "{attore} punches $himself in the gut."),
        },
        "su_bersaglio": {
            "attore": T("Dai a {bersaglio} un pugno scherzoso sul braccio!", "You give {bersaglio} a playful punch in the arm!"),
            "osservatori": T("{attore} da' a {bersaglio} un pugno scherzoso sul braccio!", "{attore} gives {bersaglio} a playful punch in the arm!"),
            "bersaglio": T("{attore} ti da' un pugno scherzoso sul braccio!", "{attore} gives you a playful punch in the arm!"),
        },
    },
    "salute": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Fai un saluto militare deciso.", "You snap a sharp salute."),
            "osservatori": T("{attore} fa un saluto militare deciso.", "{attore} snaps a sharp salute."),
        },
        "su_se_stesso": {
            "attore": T("Non puoi salutare te stesso/a.", "You can't salute yourself."),
            "osservatori": T("{attore} prova goffamente a salutare se stesso/a.", "{attore} awkwardly tries to salute $himself."),
        },
        "su_bersaglio": {
            "attore": T("Saluti {bersaglio}.", "You salute {bersaglio}."),
            "osservatori": T("{attore} saluta {bersaglio}.", "{attore} salutes {bersaglio}."),
            "bersaglio": T("{attore} ti saluta.", "{attore} salutes you."),
        },
    },
    "shrug": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Alzi le spalle.", "You shrug."),
            "osservatori": T("{attore} alza le spalle.", "{attore} shrugs."),
        },
        "su_se_stesso": {
            "attore": T("Alzi le spalle, impotente.", "You shrug helplessly."),
            "osservatori": T("{attore} alza le spalle, impotente.", "{attore} shrugs helplessly."),
        },
        "su_bersaglio": {
            "attore": T("Alzi le spalle verso {bersaglio}.", "You shrug at {bersaglio}."),
            "osservatori": T("{attore} alza le spalle verso {bersaglio}.", "{attore} shrugs at {bersaglio}."),
            "bersaglio": T("{attore} alza le spalle verso di te.", "{attore} shrugs at you."),
        },
    },
    "sigh": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Sospiri.", "You sigh."),
            "osservatori": T("{attore} sospira.", "{attore} sighs."),
        },
        "su_se_stesso": {
            "attore": T("Sospiri piano tra te e te.", "You sigh quietly to yourself."),
            "osservatori": T("{attore} sospira piano tra se' e se'.", "{attore} sighs quietly to $himself."),
        },
        "su_bersaglio": {
            "attore": T("Sospiri piano verso {bersaglio}.", "You sigh quietly at {bersaglio}."),
            "osservatori": T("{attore} sospira piano verso {bersaglio}.", "{attore} sighs quietly at {bersaglio}."),
            "bersaglio": T("{attore} sospira piano verso di te.", "{attore} sighs quietly at you."),
        },
    },
    "slap": {
        "categoria": "ostile",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti dai uno schiaffo da stordirti! OUCH!", "You slap yourself silly! OUCH!"),
            "osservatori": T("{attore} si da' uno schiaffo da stordirsi!", "{attore} slaps $himself silly!"),
        },
        "su_bersaglio": {
            "attore": T("Dai uno schiaffo in pieno viso a {bersaglio}!", "You slap {bersaglio} right across the face!"),
            "osservatori": T("{attore} da' uno schiaffo in pieno viso a {bersaglio}!", "{attore} slaps {bersaglio} right across the face!"),
            "bersaglio": T("{attore} ti da' uno schiaffo in pieno viso!", "{attore} slaps you right across the face!"),
        },
    },
    "smile": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Sorridi felice.", "You smile happily."),
            "osservatori": T("{attore} sorride felice.", "{attore} smiles happily."),
        },
        "su_se_stesso": {
            "attore": T("Sorridi misteriosamente tra te e te.", "You smile mysteriously to yourself."),
            "osservatori": T("{attore} sorride misteriosamente tra se' e se'.", "{attore} smiles mysteriously to $himself."),
        },
        "su_bersaglio": {
            "attore": T("Sorridi a {bersaglio}.", "You smile at {bersaglio}."),
            "osservatori": T("{attore} sorride a {bersaglio}.", "{attore} smiles at {bersaglio}."),
            "bersaglio": T("{attore} ti sorride.", "{attore} smiles at you."),
        },
    },
    "spit": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Sputi con totale disgusto!", "You spit in utter disgust!"),
            "osservatori": T("{attore} sputa con totale disgusto!", "{attore} spits in utter disgust!"),
        },
        "su_se_stesso": {
            "attore": T("Ti sputi sulle mani e ti prepari a lavorare!", "You spit on your hands and get ready to do some work!"),
            "osservatori": T("{attore} si sputa sulle mani e si prepara a lavorare!", "{attore} spits on $his hands and gets ready to do some work!"),
        },
        "su_bersaglio": {
            "attore": T("Sputi ai piedi di {bersaglio}!", "You spit at {bersaglio}'s feet!"),
            "osservatori": T("{attore} sputa ai piedi di {bersaglio}!", "{attore} spits at {bersaglio}'s feet!"),
            "bersaglio": T("{attore} sputa ai tuoi piedi!", "{attore} spits at your feet!"),
        },
    },
    "thank": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti ringrazi per essere cosi' incredibilmente talentuoso/a!", "You thank yourself for being so darn talented!"),
            "osservatori": T("{attore} ringrazia se stesso/a per essere cosi' talentuoso/a!", "{attore} thanks $himself for being so talented!"),
        },
        "su_bersaglio": {
            "attore": T("Ringrazi {bersaglio} di cuore.", "You thank {bersaglio} heartily."),
            "osservatori": T("{attore} ringrazia {bersaglio} di cuore.", "{attore} thanks {bersaglio} heartily."),
            "bersaglio": T("{attore} ti ringrazia di cuore.", "{attore} thanks you heartily."),
        },
    },
    "tickle": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Provi a fare il solletico a te stesso/a, ma non e' proprio lo stesso.", "You try tickling yourself, but it's just not the same."),
            "osservatori": T("{attore} prova a farsi il solletico da solo/a, senza molto successo.", "{attore} tries tickling $himself, without much success."),
        },
        "su_bersaglio": {
            "attore": T("Fai il solletico a {bersaglio}! TEE HEE!", "You tickle {bersaglio}! TEE HEE!"),
            "osservatori": T("{attore} fa il solletico a {bersaglio}! TEE HEE!", "{attore} tickles {bersaglio}! TEE HEE!"),
            "bersaglio": T("{attore} ti fa il solletico! TEE HEE!", "{attore} tickles you! TEE HEE!"),
        },
    },
    "wave": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Saluti con la mano.", "You wave."),
            "osservatori": T("{attore} saluta con la mano.", "{attore} waves."),
        },
        "su_se_stesso": {
            "attore": T("Ti agiti la mano davanti alla faccia per controllare la vista.", "You wave your hand in front of your face to check your vision."),
            "osservatori": T("{attore} si agita la mano davanti alla faccia per controllare la vista.", "{attore} waves $his hand in front of $his face to check $his vision."),
        },
        "su_bersaglio": {
            "attore": T("Saluti {bersaglio} con la mano.", "You wave to {bersaglio}."),
            "osservatori": T("{attore} saluta {bersaglio} con la mano.", "{attore} waves to {bersaglio}."),
            "bersaglio": T("{attore} ti saluta con la mano.", "{attore} waves to you."),
        },
    },
    "wink": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Fai l'occhiolino in modo allusivo.", "You wink suggestively."),
            "osservatori": T("{attore} fa l'occhiolino in modo allusivo.", "{attore} winks suggestively."),
        },
        "su_se_stesso": {
            "attore": T("Fai l'occhiolino in modo allusivo a...te stesso/a?!", "You wink suggestively at...yourself?!"),
            "osservatori": T("{attore} fa l'occhiolino in modo allusivo a se stesso/a?!", "{attore} winks suggestively at $himself?!"),
        },
        "su_bersaglio": {
            "attore": T("Fai l'occhiolino in modo allusivo a {bersaglio}.", "You wink suggestively at {bersaglio}."),
            "osservatori": T("{attore} fa l'occhiolino a {bersaglio}.", "{attore} winks at {bersaglio}."),
            "bersaglio": T("{attore} ti fa l'occhiolino in modo allusivo.", "{attore} winks suggestively at you."),
        },
    },

    # --- Seconda tornata (lettere A-H): 77 nuovi social, stesso metodo -----
    "adjust": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti guardi intorno, ti assicuri che nessuno stia guardando, e ti aggiusti gli \"attrezzi\".", "You look around, make sure nobody is watching, and adjust your \"tools\"."),
            "osservatori": T("{attore} si guarda intorno furtivamente, sorride, poi si china e si \"aggiusta\"...", "{attore} looks around slyly, smiles, then reaches down and \"adjusts\" $himself..."),
        },
    },
    "air": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Afferri la tua chitarra immaginaria e suoni con tutta la forza che hai!", "You grab your air guitar and play as hard as you can!"),
            "osservatori": T("{attore} afferra la sua chitarra immaginaria e suona con tutta la forza che ha!", "{attore} grabs $his air guitar and plays as hard as $he can!"),
        },
        "su_se_stesso": {
            "attore": T("Ti fai una serenata in solitaria con un assolo di chitarra immaginaria.", "You serenade yourself with a lonely air guitar solo."),
            "osservatori": T("{attore} inizia a suonare una chitarra immaginaria per se stesso/a.", "{attore} starts playing an air guitar to $himself."),
        },
        "su_bersaglio": {
            "attore": T("Scateni il mondo di {bersaglio} con la tua chitarra immaginaria!", "You rock {bersaglio}'s world with your air guitar!"),
            "osservatori": T("{attore} cerca di scatenare il mondo di {bersaglio} con la sua chitarra immaginaria!", "{attore} tries to rock {bersaglio}'s world with $his air guitar!"),
            "bersaglio": T("{attore} cerca di scatenare il tuo mondo con la sua chitarra immaginaria!", "{attore} tries to rock your world with $his air guitar!"),
        },
    },
    "aroo": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Inclini la testa con curiosita'.", "You tilt your head curiously."),
            "osservatori": T("{attore} inclina la testa con curiosita'.", "{attore} tilts $his head curiously."),
        },
        "su_bersaglio": {
            "attore": T("Inclini la testa con curiosita' verso {bersaglio}.", "You tilt your head curiously at {bersaglio}."),
            "osservatori": T("{attore} inclina la testa con curiosita' verso {bersaglio}.", "{attore} tilts $his head curiously at {bersaglio}."),
            "bersaglio": T("{attore} inclina la testa con curiosita' verso di te.", "{attore} tilts $his head curiously at you."),
        },
    },
    "babble": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Farfugli all'infinito, senza parlare di niente in particolare.", "You babble on endlessly about nothing in particular."),
            "osservatori": T("{attore} farfuglia e farfuglia e farfuglia senza sosta...", "{attore} babbles on and on and on without end..."),
        },
        "su_se_stesso": {
            "attore": T("Inizi a farfugliare tra te e te, felice di aver finalmente trovato qualcuno disposto ad ascoltarti!", "You start babbling to yourself, happy to finally find someone who will listen!"),
            "osservatori": T("{attore} inizia a farfugliare tra se' e se', a bassa voce.", "{attore} starts babbling quietly to $himself."),
        },
        "su_bersaglio": {
            "attore": T("Farfugli senza sosta a {bersaglio}.", "You babble on and on to {bersaglio}."),
            "osservatori": T("{attore} farfuglia senza sosta alla povera {bersaglio}.", "{attore} babbles endlessly to poor {bersaglio}."),
            "bersaglio": T("{attore} ti farfuglia addosso senza sosta, senza nemmeno fermarsi per respirare. Che orrore!", "{attore} babbles on and on at you, never even pausing to breathe. Oh, the horror!"),
        },
    },
    "bark": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Abbai forte come il cane che sei!", "You bark loudly like the dog you are!"),
            "osservatori": T("{attore} inizia improvvisamente ad abbaiare come un cane!", "{attore} suddenly starts barking like a dog!"),
        },
        "su_se_stesso": {
            "attore": T("Abbai forte contro te stesso/a e in qualche modo riesci a spaventarti!", "You bark loudly at yourself and somehow manage to scare yourself!"),
            "osservatori": T("{attore} abbaia contro se stesso/a, spaventandosi a morte!", "{attore} barks at $himself, scaring $himself to death!"),
        },
        "su_bersaglio": {
            "attore": T("Abbai forte contro {bersaglio}!", "You bark loudly at {bersaglio}!"),
            "osservatori": T("{attore} inizia improvvisamente ad abbaiare forte contro {bersaglio}!", "{attore} suddenly starts barking loudly at {bersaglio}!"),
            "bersaglio": T("{attore} inizia improvvisamente ad abbaiarti contro!", "{attore} suddenly starts barking at you!"),
        },
    },
    "bat": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Batti le ciglia con dolcezza.", "You bat your eyelashes sweetly."),
            "osservatori": T("{attore} batte le ciglia con dolcezza.", "{attore} bats $his eyelashes sweetly."),
        },
        "su_se_stesso": {
            "attore": T("Provi a batterti le ciglia da solo/a e quasi ti strappi un muscolo.", "You try to bat your eyelashes at yourself and almost pull a muscle."),
            "osservatori": T("{attore} prova a battersi le ciglia da solo/a e quasi si strappa un muscolo.", "{attore} tries to bat $his eyelashes at $himself and almost pulls a muscle."),
        },
        "su_bersaglio": {
            "attore": T("Guardi {bersaglio} e batti le ciglia con dolcezza.", "You look at {bersaglio} and bat your eyelashes sweetly."),
            "osservatori": T("{attore} guarda {bersaglio} e batte le ciglia con dolcezza.", "{attore} looks at {bersaglio} and bats $his eyelashes sweetly."),
            "bersaglio": T("{attore} ti guarda e batte le ciglia con dolcezza.", "{attore} looks at you and bats $his eyelashes sweetly."),
        },
    },
    "bcatch": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Allunghi le mani e afferri al volo una bottiglia di birra in arrivo!", "You reach out and catch a flying bottle of beer in mid-air!"),
            "osservatori": T("{attore} allunga le mani e afferra al volo una bottiglia di birra in arrivo!", "{attore} reaches out and catches a flying bottle of beer in mid-air!"),
        },
    },
    "bearhug": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Provi a stringere tutti insieme in un enorme abbraccio da orso!", "You attempt to squeeze everyone together in a massive bear-hug!"),
            "osservatori": T("{attore} prova a stringere tutti insieme in un enorme abbraccio da orso!", "{attore} tries to squeeze everyone together in a massive bear-hug!"),
        },
        "su_se_stesso": {
            "attore": T("Ti stringi forte in un solitario abbraccio da orso.", "You squeeze yourself tightly in a lonely bear-hug."),
            "osservatori": T("{attore} si stringe in un triste e solitario abbraccio da orso.", "{attore} squeezes $himself in a sad, lonely bear-hug."),
        },
        "su_bersaglio": {
            "attore": T("Stringi {bersaglio} forte in un enorme abbraccio da orso!", "You squeeze {bersaglio} tightly in a massive bear-hug!"),
            "osservatori": T("{attore} stringe {bersaglio} forte in un enorme abbraccio da orso!", "{attore} squeezes {bersaglio} tightly in a massive bear-hug!"),
            "bersaglio": T("{attore} ti stringe forte in un enorme abbraccio da orso!", "{attore} squeezes you tightly in a massive bear-hug!"),
        },
    },
    "beckon": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Fai cenno a tutti di seguirti.", "You beckon for everyone to follow you."),
            "osservatori": T("{attore} fa cenno a tutti di seguirlo/a.", "{attore} beckons for everyone to follow $him."),
        },
        "su_se_stesso": {
            "attore": T("Fai cenno alla tua stessa ombra di seguirti.", "You beckon your own shadow to follow you."),
            "osservatori": T("{attore} fa cenno alla propria ombra di seguirlo/a.", "{attore} beckons $his own shadow to follow $him."),
        },
        "su_bersaglio": {
            "attore": T("Pieghi un dito verso {bersaglio} e le/gli fai cenno di seguirti.", "You crook a finger at {bersaglio} and beckon $t_him to follow you."),
            "osservatori": T("{attore} piega un dito verso {bersaglio} e le/gli fa cenno di seguirlo/a.", "{attore} crooks a finger at {bersaglio} and beckons $t_him to follow $him."),
            "bersaglio": T("{attore} piega un dito verso di te e ti fa cenno di seguirlo/a.", "{attore} crooks a finger at you and beckons you to follow $him."),
        },
    },
    "beer": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Tiri fuori un six-pack di birra.", "You pull out a six-pack of beer."),
            "osservatori": T("{attore} tira fuori un six-pack di birra.", "{attore} pulls out a six-pack of beer."),
        },
        "su_se_stesso": {
            "attore": T("Stappi una birra e inizi a tracannarla.", "You twist open a bottle of beer and start chugging it down."),
            "osservatori": T("{attore} stappa una birra e inizia a tracannarla.", "{attore} twists open a bottle of beer and starts chugging it down."),
        },
        "su_bersaglio": {
            "attore": T("Lanci una bottiglia di birra verso {bersaglio}!", "You toss a bottle of beer in {bersaglio}'s direction!"),
            "osservatori": T("{attore} lancia una bottiglia di birra verso {bersaglio}!", "{attore} tosses a bottle of beer in {bersaglio}'s direction!"),
            "bersaglio": T("{attore} ti lancia una bottiglia di birra! Meglio che tu la prenda al volo!", "{attore} tosses a bottle of beer in your direction! Better catch it!"),
        },
    },
    "bird": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Fai il dito medio a tutto il mondo!", "You flip the bird to the whole world!"),
            "osservatori": T("{attore} fa il dito medio a tutto il mondo!", "{attore} flips the bird to the whole world!"),
        },
        "su_bersaglio": {
            "attore": T("Fai il dito medio a {bersaglio}.", "You flip the bird at {bersaglio}."),
            "osservatori": T("{attore} fa il dito medio a {bersaglio}.", "{attore} flips the bird at {bersaglio}."),
            "bersaglio": T("{attore} ti fa il dito medio! Che maleducato/a!", "{attore} flips the bird at you! How rude!"),
        },
    },
    "bitchslap": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Ti guardi intorno in cerca di qualcuno da sottomettere...", "You look around for someone you can make your bitch..."),
            "osservatori": T("{attore} si guarda intorno in cerca di qualcuno da schiaffeggiare.", "{attore} looks around for somebody to bitchslap."),
        },
        "su_se_stesso": {
            "attore": T("Per qualche ragione che solo tu comprendi, ti stordisci con un poderoso schiaffone!", "For some reason only you understand, you knock yourself silly with a mighty bitchslap!"),
            "osservatori": T("{attore} si schiaffeggia da solo/a e si stende a terra!", "{attore} bitchslaps $himself and knocks $himself flat!"),
        },
        "su_bersaglio": {
            "attore": T("Schiaffeggi {bersaglio} con tutta la tua forza, scaraventandola/o dall'altra parte della stanza!", "You bitchslap {bersaglio} with all your might, knocking $t_him across the room!"),
            "osservatori": T("{attore} si avventa e schiaffeggia {bersaglio}, scaraventandola/o dall'altra parte della stanza!", "{attore} lashes out and bitchslaps {bersaglio} clear across the room!"),
            "bersaglio": T("{attore} ti schiaffeggia senza preavviso, scaraventandoti dall'altra parte della stanza!", "{attore} bitchslaps you across the room without warning!"),
        },
    },
    "bkiss": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Mandi un bacio a tutto il mondo!", "You blow a kiss to the whole world!"),
            "osservatori": T("{attore} manda un bacio a tutto il mondo!", "{attore} blows a kiss to the whole world!"),
        },
        "su_se_stesso": {
            "attore": T("Mandi un bacio a... te stesso/a?!", "You blow a kiss to... yourself?!"),
            "osservatori": T("{attore} manda un bacio a se stesso/a?!", "{attore} blows a kiss to $himself?!"),
        },
        "su_bersaglio": {
            "attore": T("Mandi dolcemente un bacio a {bersaglio}.", "You gently blow a soft kiss to {bersaglio}."),
            "osservatori": T("{attore} manda dolcemente un bacio a {bersaglio}. Che tenerezza!", "{attore} gently blows a soft kiss to {bersaglio}. How sweet!"),
            "bersaglio": T("{attore} ti manda dolcemente un bacio.", "{attore} gently blows a soft kiss to you."),
        },
    },
    "bleed": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Sanguini dappertutto, facendo un disastro terribile.", "You bleed all over the place, making a terrible mess."),
            "osservatori": T("{attore} sanguina copiosamente, formando dense pozze di sangue.", "{attore} bleeds profusely, forming thick puddles of blood."),
        },
        "su_se_stesso": {
            "attore": T("Ti spalmi il sangue su tutti i vestiti. Non andra' mai piu' via...", "You smear your blood all over your clothes. That'll never wash out..."),
            "osservatori": T("{attore} si spalma il sangue su tutti i vestiti.", "{attore} smears $his blood all over $his clothes."),
        },
        "su_bersaglio": {
            "attore": T("Fai schizzare qualche goccia di sangue su {bersaglio}.", "You flick a few drops of blood on {bersaglio}."),
            "osservatori": T("{attore} fa schizzare un po' del proprio sangue su {bersaglio}. Disgustoso!", "{attore} flicks some of $his blood on {bersaglio}. Disgusting!"),
            "bersaglio": T("{attore} fa schizzare un po' del proprio sangue su di te! Disgustoso!", "{attore} flicks some of $his blood on you! Disgusting!"),
        },
    },
    "bling": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Mostri con orgoglio i tuoi gioielli d'oro a tutti!", "You proudly show off your gold jewelry to everyone!"),
            "osservatori": T("{attore} mostra i suoi gioielli d'oro.", "{attore} shows off $his gold jewelry."),
        },
        "su_se_stesso": {
            "attore": T("Ammiri con orgoglio i tuoi stessi gioielli d'oro.", "You proudly admire your own gold jewelry."),
            "osservatori": T("{attore} ammira con orgoglio i propri gioielli d'oro.", "{attore} proudly admires $his own gold jewelry."),
        },
        "su_bersaglio": {
            "attore": T("Sfoggi con orgoglio i tuoi gioielli d'oro davanti a {bersaglio}.", "You proudly flash your gold jewelry at {bersaglio}."),
            "osservatori": T("{attore} sfoggia con orgoglio i propri gioielli d'oro davanti a {bersaglio}.", "{attore} proudly flashes $his gold jewelry at {bersaglio}."),
            "bersaglio": T("{attore} sfoggia i propri gioielli d'oro perche' tu li veda.", "{attore} flashes $his gold jewelry for you to see."),
        },
    },
    "blink": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Sbatti le palpebre, sorpreso/a.", "You blink in surprise."),
            "osservatori": T("{attore} sbatte le palpebre, sorpreso/a.", "{attore} blinks in surprise."),
        },
        "su_se_stesso": {
            "attore": T("Sbatti le palpebre, confuso/a.", "You blink in confusion."),
            "osservatori": T("{attore} sbatte le palpebre, confuso/a.", "{attore} blinks in confusion."),
        },
        "su_bersaglio": {
            "attore": T("Sbatti le palpebre sorpreso/a verso {bersaglio}.", "You blink in surprise at {bersaglio}."),
            "osservatori": T("{attore} sbatte le palpebre sorpreso/a verso {bersaglio}.", "{attore} blinks in surprise at {bersaglio}."),
            "bersaglio": T("{attore} sbatte le palpebre verso di te, sorpreso/a.", "{attore} blinks at you in surprise."),
        },
    },
    "boggle": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Resti sbalordito/a dal concetto.", "You boggle at the concept."),
            "osservatori": T("{attore} resta sbalordito/a dal concetto.", "{attore} boggles at the concept."),
        },
        "su_se_stesso": {
            "attore": T("Resti sbalordito/a da te stesso/a, completamente confuso/a da tutto.", "You boggle at yourself, thoroughly confused by everything."),
            "osservatori": T("{attore} resta sbalordito/a da se stesso/a, completamente confuso/a.", "{attore} boggles at $himself, thoroughly confused."),
        },
        "su_bersaglio": {
            "attore": T("Resti sbalordito/a guardando {bersaglio}.", "You boggle at {bersaglio}."),
            "osservatori": T("{attore} resta sbalordito/a guardando {bersaglio}.", "{attore} boggles at {bersaglio}."),
            "bersaglio": T("{attore} resta sbalordito/a guardando te.", "{attore} boggles at you."),
        },
    },
    "bonk": {
        "categoria": "neutro",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti dai un colpetto in testa per essere stato/a cosi' sciocco/a.", "You bonk yourself on the head for being so foolish."),
            "osservatori": T("{attore} si da' un colpetto in testa per essere stato/a cosi' sciocco/a.", "{attore} bonks $himself on the head for being so foolish."),
        },
        "su_bersaglio": {
            "attore": T("Dai un colpetto in testa a {bersaglio} per essere stato/a un tale idiota.", "You bonk {bersaglio} on the head for being such a moron."),
            "osservatori": T("{attore} da' un colpetto in testa a {bersaglio} per essere stato/a un tale idiota.", "{attore} bonks {bersaglio} on the head for being such a moron."),
            "bersaglio": T("{attore} ti da' un colpetto in testa per essere stato/a cosi' sciocco/a.", "{attore} bonks you on the head for being so foolish."),
        },
    },
    "booty": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Indossi una benda sull'occhio e parti in cerca di un tesoro da saccheggiare! ARRR!", "You put on an eye-patch and set out to plunder some booty! ARRR!"),
            "osservatori": T("{attore} indossa una benda sull'occhio e parte in cerca di un tesoro da saccheggiare! ARRR!", "{attore} puts on an eye-patch and sets out to plunder some booty! ARRR!"),
        },
        "su_bersaglio": {
            "attore": T("Indossi una benda sull'occhio e parti a saccheggiare il tesoro di {bersaglio}! ARRR!", "You put on an eye-patch and set out to plunder {bersaglio}'s booty! ARRR!"),
            "osservatori": T("{attore} indossa una benda sull'occhio e parte a saccheggiare il tesoro di {bersaglio}! ARRR!", "{attore} puts on an eye-patch and sets out to plunder {bersaglio}'s booty! ARRR!"),
            "bersaglio": T("{attore} indossa una benda sull'occhio e parte a saccheggiare il TUO tesoro! ARRR!", "{attore} puts on an eye-patch and sets out to plunder YOUR booty! ARRR!"),
        },
    },
    "bounce": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Saltelli felice in giro.", "You bounce around happily."),
            "osservatori": T("{attore} saltella felice in giro.", "{attore} bounces around happily."),
        },
        "su_se_stesso": {
            "attore": T("Provi a saltellarti in grembo e cadi a terra dolorosamente.", "You try to bounce onto your own lap and fall to the ground painfully."),
            "osservatori": T("{attore} prova a saltellarsi in grembo e cade a terra dolorosamente.", "{attore} tries to bounce onto $his own lap and falls to the ground painfully."),
        },
        "su_bersaglio": {
            "attore": T("Saltelli in grembo a {bersaglio}.", "You bounce onto {bersaglio}'s lap."),
            "osservatori": T("{attore} saltella in grembo a {bersaglio}.", "{attore} bounces onto {bersaglio}'s lap."),
            "bersaglio": T("{attore} ti saltella in grembo! UFF!", "{attore} bounces onto your lap! OOOF!"),
        },
    },
    "brat": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Fai la linguaccia al mondo intero. NA NA!", "You stick your tongue out at the entire world. NYAH!"),
            "osservatori": T("{attore} fa la linguaccia al mondo intero.", "{attore} sticks $his tongue out at the entire world."),
        },
        "su_se_stesso": {
            "attore": T("Non ha senso farti la linguaccia da solo/a.", "There's no point in sticking your tongue out at yourself."),
            "osservatori": T("Non ha alcun senso che {attore} si faccia la linguaccia da solo/a.", "There's no point at all in {attore} sticking $his tongue out at $himself."),
        },
        "su_bersaglio": {
            "attore": T("Fai la linguaccia a {bersaglio}. NA NA!", "You stick your tongue out at {bersaglio}. NYAH!"),
            "osservatori": T("{attore} fa la linguaccia a {bersaglio}.", "{attore} sticks $his tongue out at {bersaglio}."),
            "bersaglio": T("{attore} ti fa la linguaccia. Che maleducato/a!", "{attore} sticks $his tongue out at you. What a brat!"),
        },
    },
    "brb": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Alzi il cartello \"torno subito\" perche' tutti lo vedano.", "You hold up the \"Be Right Back\" sign for all to see."),
            "osservatori": T("{attore} torna subito!", "{attore} will be right back!"),
        },
    },
    "brush": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti spazzoli i capelli con noncuranza.", "You brush your hair casually."),
            "osservatori": T("{attore} si spazzola i capelli con noncuranza.", "{attore} brushes $his hair casually."),
        },
        "su_bersaglio": {
            "attore": T("Inizi a spazzolare i capelli di {bersaglio}, cercando di sciogliere tutti i nodi.", "You start brushing {bersaglio}'s hair, trying to get all the tangles out."),
            "osservatori": T("{attore} cerca di sciogliere i nodi dai capelli di {bersaglio} con la spazzola.", "{attore} tries to brush the tangles out of {bersaglio}'s hair."),
            "bersaglio": T("{attore} ti spazzola i capelli, cercando di sciogliere tutti i nodi.", "{attore} brushes your hair, trying to get all the tangles out."),
        },
    },
    "burp": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Rutti rumorosamente.", "You burp loudly."),
            "osservatori": T("{attore} rutta rumorosamente.", "{attore} burps loudly."),
        },
        "su_se_stesso": {
            "attore": T("Rutti rumorosamente contro te stesso/a. Ah, molto meglio...", "You burp loudly at yourself. Ahh, much better..."),
            "osservatori": T("{attore} rutta rumorosamente contro se stesso/a. Si spera si senta meglio...", "{attore} burps loudly at $himself. Hope $he feels better..."),
        },
        "su_bersaglio": {
            "attore": T("Guardi {bersaglio} e rutti rumorosamente.", "You look at {bersaglio} and burp loudly."),
            "osservatori": T("{attore} guarda {bersaglio} e lascia andare un rutto rumoroso.", "{attore} looks at {bersaglio} and lets out a loud burp."),
            "bersaglio": T("{attore} ti guarda e rutta rumorosamente.", "{attore} looks at you and burps loudly."),
        },
    },
    "cackle": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ridacchi con gioia malvagia.", "You cackle with wicked glee."),
            "osservatori": T("{attore} getta la testa all'indietro e ridacchia con folle allegria!", "{attore} throws back $his head and cackles with insane glee!"),
        },
        "su_se_stesso": {
            "attore": T("Ridacchi di te stesso/a come un pazzo/a!", "You cackle at yourself madly!"),
            "osservatori": T("{attore} ridacchia di se stesso/a come un pazzo/a!", "{attore} cackles at $himself madly!"),
        },
        "su_bersaglio": {
            "attore": T("Ridacchi con gioia malvagia verso {bersaglio}.", "You cackle with wicked glee at {bersaglio}."),
            "osservatori": T("{attore} ridacchia con gioia malvagia verso {bersaglio}.", "{attore} cackles with wicked glee at {bersaglio}."),
            "bersaglio": T("{attore} ridacchia verso di te con folle allegria.", "{attore} cackles at you with insane glee."),
        },
    },
    "charge": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Con un grido di battaglia, ti lanci a combattere il mondo intero!", "With a loud battle cry, you charge off to fight the world!"),
            "osservatori": T("{attore} lancia un grido di battaglia e si getta a combattere il mondo intero!", "{attore} lets out a loud battle cry and charges off to fight the world!"),
        },
        "su_se_stesso": {
            "attore": T("Provi a caricare te stesso/a e sbatti la testa contro un muro! OUCH!", "You try to charge at yourself and hit your head on a wall! OUCH!"),
            "osservatori": T("{attore} prova a caricare se stesso/a e finisce a testa in avanti contro un muro! OUCH!", "{attore} tries to charge at $himself and runs head-first into a wall! OUCH!"),
        },
        "su_bersaglio": {
            "attore": T("Urli forte e carichi {bersaglio}!", "You scream loudly and charge {bersaglio}!"),
            "osservatori": T("{attore} urla forte e carica {bersaglio}!", "{attore} screams loudly and charges at {bersaglio}!"),
            "bersaglio": T("{attore} urla forte e si lancia dritto/a contro di te!", "{attore} screams loudly and charges right at you!"),
        },
    },
    "chuckle": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ridacchi piano.", "You chuckle quietly."),
            "osservatori": T("{attore} ridacchia piano.", "{attore} chuckles quietly."),
        },
        "su_se_stesso": {
            "attore": T("Ridacchi piano di te stesso/a.", "You chuckle quietly at yourself."),
            "osservatori": T("{attore} ridacchia piano di se stesso/a.", "{attore} chuckles quietly at $himself."),
        },
        "su_bersaglio": {
            "attore": T("Ridacchi piano delle azioni di {bersaglio}.", "You chuckle quietly at {bersaglio}'s actions."),
            "osservatori": T("{attore} ridacchia piano delle azioni di {bersaglio}.", "{attore} chuckles quietly at {bersaglio}'s actions."),
            "bersaglio": T("{attore} ridacchia piano delle tue azioni.", "{attore} chuckles quietly at your actions."),
        },
    },
    "clap": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Batti le mani rumorosamente!", "You clap your hands together loudly!"),
            "osservatori": T("{attore} batte le mani rumorosamente!", "{attore} claps $his hands together loudly!"),
        },
        "su_se_stesso": {
            "attore": T("Applaudi la tua stessa prestazione.", "You clap at your own performance."),
            "osservatori": T("{attore} applaude la propria prestazione.", "{attore} claps at $his own performance."),
        },
        "su_bersaglio": {
            "attore": T("Applaudi la prestazione di {bersaglio}.", "You clap at {bersaglio}'s performance."),
            "osservatori": T("{attore} applaude la prestazione di {bersaglio}.", "{attore} claps at {bersaglio}'s performance."),
            "bersaglio": T("{attore} applaude la tua prestazione.", "{attore} claps at your performance."),
        },
    },
    "claw": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Mostri gli artigli con rabbia!", "You bare your claws angrily!"),
            "osservatori": T("{attore} mostra gli artigli con rabbia!", "{attore} bares $his claws angrily!"),
        },
        "su_se_stesso": {
            "attore": T("Ti strappi via gli occhi con gli artigli! OH DIO, IL SANGUE!", "You claw your own eyes out! OH GOD, THE BLOOD!"),
            "osservatori": T("{attore} si strappa via gli occhi con gli artigli! OH DIO, IL SANGUE!", "{attore} claws $his own eyes out! OH GOD, THE BLOOD!"),
        },
        "su_bersaglio": {
            "attore": T("Affondi gli artigli negli occhi di {bersaglio}! OH DIO, IL SANGUE!", "You bury your claws in {bersaglio}'s eyes! OH GOD, THE BLOOD!"),
            "osservatori": T("{attore} affonda gli artigli negli occhi di {bersaglio}! OH DIO, IL SANGUE!", "{attore} buries $his claws in {bersaglio}'s eyes! OH GOD, THE BLOOD!"),
            "bersaglio": T("{attore} ti affonda gli artigli negli occhi! OH DIO, IL SANGUE!", "{attore} buries $his claws in your eyes! OH GOD, THE BLOOD!"),
        },
    },
    "collapse": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Crolli a terra per lo sfinimento!", "You collapse to the floor in exhaustion!"),
            "osservatori": T("{attore} crolla improvvisamente a terra per lo sfinimento!", "{attore} suddenly collapses to the floor in exhaustion!"),
        },
        "su_bersaglio": {
            "attore": T("Crolli tra le braccia di {bersaglio}.", "You collapse right into {bersaglio}'s arms."),
            "osservatori": T("{attore} crolla improvvisamente tra le braccia di {bersaglio}!", "{attore} suddenly collapses into {bersaglio}'s arms!"),
            "bersaglio": T("{attore} ti crolla improvvisamente tra le braccia per lo sfinimento!", "{attore} suddenly collapses into your arms from exhaustion!"),
        },
    },
    "cough": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Tossisci rumorosamente.", "You cough loudly."),
            "osservatori": T("{attore} tossisce rumorosamente.", "{attore} coughs loudly."),
        },
    },
    "cover": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti copri le orecchie per bloccare tutto il rumore.", "You cover your ears to block out all the noise."),
            "osservatori": T("{attore} si copre le orecchie per bloccare tutto il rumore.", "{attore} covers $his ears to block out all the noise."),
        },
        "su_se_stesso": {
            "attore": T("Ti copri le orecchie per bloccare tutto il rumore.", "You cover your ears to block out all the noise."),
            "osservatori": T("{attore} si copre le orecchie per bloccare tutto il rumore.", "{attore} covers $his ears to block out all the noise."),
        },
        "su_bersaglio": {
            "attore": T("Ti copri le orecchie per bloccare il rumore che fa {bersaglio}.", "You cover your ears to block out the noise {bersaglio} is making."),
            "osservatori": T("{attore} si copre le orecchie per bloccare il rumore che fa {bersaglio}.", "{attore} covers $his ears to block out the noise {bersaglio} is making."),
            "bersaglio": T("{attore} si copre le orecchie per bloccare il rumore che stai facendo.", "{attore} covers $his ears to block out the noise you're making."),
        },
    },
    "cower": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti rannicchi in un angolo e piagnucoli piano.", "You cower in a corner and whimper softly."),
            "osservatori": T("{attore} si rannicchia in un angolo e piagnucola piano.", "{attore} cowers in a corner and whimpers softly."),
        },
        "su_se_stesso": {
            "attore": T("Guardi la tua stessa ombra e ti rannicchi impaurito/a!", "You look at your own shadow and cower back in fear!"),
            "osservatori": T("{attore} vede la propria ombra e si rannicchia impaurito/a!", "{attore} sees $his own shadow and cowers back in fear!"),
        },
        "su_bersaglio": {
            "attore": T("Ti rannicchi lontano da {bersaglio}, piagnucolando piano.", "You cower away from {bersaglio}, whimpering softly."),
            "osservatori": T("{attore} si rannicchia lontano da {bersaglio}, piagnucolando piano.", "{attore} cowers away from {bersaglio}, whimpering softly."),
            "bersaglio": T("{attore} si rannicchia lontano da te, piagnucolando piano.", "{attore} cowers away from you, whimpering softly."),
        },
    },
    "cringe": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti ritrai in preda al terrore.", "You cringe in terror."),
            "osservatori": T("{attore} si ritrae in preda al terrore!", "{attore} cringes in terror!"),
        },
        "su_se_stesso": {
            "attore": T("Non ha senso provare a ritrarti da te stesso/a.", "There's no point in trying to cringe away from yourself."),
            "osservatori": T("Non ha alcun senso che {attore} provi a ritrarsi da se stesso/a.", "There's no point at all in {attore} trying to cringe away from $himself."),
        },
        "su_bersaglio": {
            "attore": T("Ti ritrai da {bersaglio} in preda al terrore piu' assoluto!", "You cringe away from {bersaglio} in mortal terror!"),
            "osservatori": T("{attore} si ritrae da {bersaglio} in preda al terrore piu' assoluto.", "{attore} cringes away from {bersaglio} in mortal terror."),
            "bersaglio": T("{attore} si ritrae da te in preda al terrore piu' assoluto.", "{attore} cringes away from you in mortal terror."),
        },
    },
    "criticize": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Inizi a criticare aspramente chiunque.", "You start criticizing everyone harshly."),
            "osservatori": T("{attore} inizia a criticare aspramente chiunque.", "{attore} starts to criticize everyone harshly."),
        },
        "su_se_stesso": {
            "attore": T("Ti critichi duramente, sapendo che te lo meriti.", "You harshly criticize yourself, knowing that you deserve it."),
            "osservatori": T("{attore} si critica duramente, e certo se lo merita!", "{attore} criticizes $himself harshly, and $he certainly deserves it!"),
        },
        "su_bersaglio": {
            "attore": T("Inizi a criticare aspramente {bersaglio}.", "You start to harshly criticize {bersaglio}."),
            "osservatori": T("{attore} inizia improvvisamente a criticare ogni cosa di {bersaglio}!", "{attore} suddenly starts to criticize everything about {bersaglio}!"),
            "bersaglio": T("{attore} inizia a criticarti aspramente! Che faccia tosta!", "{attore} starts to harshly criticize you! What nerve!"),
        },
    },
    "cuddle": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti rannicchi contro... te stesso/a?! Ma cosa sei, un contorsionista?!", "You cuddle up to... yourself?! What are you, a contortionist?!"),
            "osservatori": T("{attore} prova invano a rannicchiarsi contro... se stesso/a?!", "{attore} vainly tries to cuddle up to... $himself?!"),
        },
        "su_bersaglio": {
            "attore": T("Ti rannicchi contro {bersaglio} con un sorriso malizioso.", "You cuddle up to {bersaglio} with a coy smile."),
            "osservatori": T("{attore} si rannicchia contro {bersaglio} con un sorriso malizioso.", "{attore} cuddles up to {bersaglio} with a coy smile."),
            "bersaglio": T("{attore} si rannicchia contro di te con un sorriso malizioso.", "{attore} cuddles up to you with a coy smile."),
        },
    },
    "curse": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Alzi il pugno al cielo e maledici gli Dei! Meglio iniziare a correre...", "You raise your fist to the sky and curse the Gods! Better start running now..."),
            "osservatori": T("{attore} alza il pugno al cielo e maledice gli Dei! Meglio allontanarsi in fretta!", "{attore} raises $his fist to the sky and curses the Gods! Better move away quick!"),
        },
        "su_se_stesso": {
            "attore": T("Maledici la tua stessa stupidita'!", "You curse your own stupidity!"),
            "osservatori": T("{attore} maledice la propria stupidita'!", "{attore} curses $his own stupidity!"),
        },
        "su_bersaglio": {
            "attore": T("Impreca contro {bersaglio} e getta una maledizione su tutta la sua casata!", "You swear at {bersaglio} and lay a curse on $t_his entire house!"),
            "osservatori": T("{attore} impreca contro {bersaglio} e getta una maledizione su tutta la sua casata!", "{attore} swears at {bersaglio} and lays a curse on $t_his entire house!"),
            "bersaglio": T("{attore} impreca contro di te e getta una maledizione su tutta la tua casata!", "{attore} swears at you and lays a curse on your entire house!"),
        },
    },
    "curtsey": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Fai un inchino con grazia a tutti.", "You curtsey gracefully to everyone."),
            "osservatori": T("{attore} fa un inchino con grazia a tutti.", "{attore} curtsies gracefully to everyone."),
        },
        "su_se_stesso": {
            "attore": T("Provi a inchinarti a te stesso/a e per poco non cadi nel tentativo.", "You try to curtsey to yourself and nearly fall over in the attempt."),
            "osservatori": T("{attore} prova invano a inchinarsi a se stesso/a e per poco non finisce a terra.", "{attore} vainly tries to curtsey to $himself and nearly ends up on the floor."),
        },
        "su_bersaglio": {
            "attore": T("Fai un inchino educato a {bersaglio}.", "You curtsey politely to {bersaglio}."),
            "osservatori": T("{attore} fa un inchino educato a {bersaglio}.", "{attore} curtsies politely to {bersaglio}."),
            "bersaglio": T("{attore} ti fa un inchino educato.", "{attore} curtsies politely to you."),
        },
    },
    "daydream": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Il mondo reale svanisce mentre la tua mente vaga in un sogno ad occhi aperti.", "The real world fades away as your mind wanders into an idle daydream."),
            "osservatori": T("La mente di {attore} vaga via in un sogno ad occhi aperti.", "{attore}'s mind wanders off into an idle daydream."),
        },
        "su_bersaglio": {
            "attore": T("Ti concedi un sogno ad occhi aperti su {bersaglio}.", "You indulge in an idle daydream about {bersaglio}."),
            "osservatori": T("{attore} fissa {bersaglio} con sguardo vuoto, perso/a in un sogno ad occhi aperti.", "{attore} stares at {bersaglio} blankly, lost in an idle daydream."),
            "bersaglio": T("{attore} ti fissa con sguardo vuoto, apparentemente perso/a in un sogno ad occhi aperti su di te.", "{attore} stares at you blankly, apparently lost in a daydream about you."),
        },
    },
    "dogpile": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Non puoi fare un mucchio selvaggio su te stesso/a!", "You can't dogpile on yourself!"),
            "osservatori": T("{attore} non puo' fare un mucchio selvaggio su se stesso/a!", "{attore} can't dogpile on $himself!"),
        },
        "su_bersaglio": {
            "attore": T("Urli \"MUCCHIO SELVAGGIO!\" e ti LANCI su {bersaglio}!", "You scream \"DOGPILE!\" and JUMP on {bersaglio}!"),
            "osservatori": T("{attore} urla \"MUCCHIO SELVAGGIO!\" e si LANCIA su {bersaglio}!", "{attore} screams \"DOGPILE!\" and JUMPS on {bersaglio}!"),
            "bersaglio": T("{attore} urla \"MUCCHIO SELVAGGIO!\" e ti si LANCIA addosso! UFF!", "{attore} screams \"DOGPILE!\" and JUMPS on YOU! OOOF!"),
        },
    },
    "drool": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Inizi a sbavare, facendo un disastro terribile sui tuoi vestiti.", "You start to drool, making a terrible mess on your clothes."),
            "osservatori": T("{attore} inizia a sbavare, facendo un disastro terribile sui propri vestiti.", "{attore} starts to drool, making a terrible mess on $his clothes."),
        },
        "su_se_stesso": {
            "attore": T("Guardi in basso mentre sbavi tutto addosso a te stesso/a.", "You look down as you drool all over yourself."),
            "osservatori": T("{attore} guarda in basso con aria assente mentre sbava tutto addosso a se stesso/a.", "{attore} looks down blankly as $he drools all over $himself."),
        },
        "su_bersaglio": {
            "attore": T("Ti chini su {bersaglio} e inizi a sbavarle/gli addosso.", "You lean over {bersaglio} and start to drool on $t_him."),
            "osservatori": T("{attore} si china su {bersaglio} e inizia a sbavarle/gli addosso. Che schifo!", "{attore} leans over {bersaglio} and starts to drool on $t_him. Nasty!"),
            "bersaglio": T("{attore} si china su di te e inizia a sbavarti addosso! Che schifo...", "{attore} leans over you and starts to drool on you! Ewww..."),
        },
    },
    "duck": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti abbassi sulla difensiva!", "You duck defensively!"),
            "osservatori": T("{attore} si abbassa sulla difensiva.", "{attore} ducks defensively."),
        },
        "su_bersaglio": {
            "attore": T("Dai un'occhiata a {bersaglio} e ti abbassi sulla difensiva!", "You take one look at {bersaglio} and duck defensively!"),
            "osservatori": T("{attore} da' un'occhiata a {bersaglio} e si abbassa sulla difensiva!", "{attore} takes one look at {bersaglio} and ducks defensively!"),
            "bersaglio": T("{attore} ti guarda un istante e improvvisamente si abbassa sulla difensiva!", "{attore} takes one look at you and suddenly ducks defensively!"),
        },
    },
    "embrace": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Provi invano ad abbracciare tutti al mondo!", "You vainly attempt to embrace everyone in the world!"),
            "osservatori": T("{attore} prova invano ad abbracciare tutti al mondo!", "{attore} vainly tries to embrace everyone in the world!"),
        },
        "su_se_stesso": {
            "attore": T("Non hai nessuno da abbracciare all'infuori di te stesso/a. Che tristezza...", "You have nobody to embrace but yourself. How sad..."),
            "osservatori": T("{attore} abbraccia se stesso/a, non avendo nessun altro da abbracciare. Che tristezza...", "{attore} embraces $himself, having nobody else to embrace. How sad..."),
        },
        "su_bersaglio": {
            "attore": T("Avvolgi {bersaglio} tra le braccia in un caldo e affettuoso abbraccio.", "You wrap your arms around {bersaglio} in a warm and loving embrace."),
            "osservatori": T("{attore} avvolge {bersaglio} tra le braccia in un caldo e affettuoso abbraccio.", "{attore} wraps $his arms around {bersaglio} in a warm and loving embrace."),
            "bersaglio": T("{attore} ti avvolge tra le braccia in un caldo e affettuoso abbraccio.", "{attore} takes you into $his arms in a warm and loving embrace."),
        },
    },
    "eyebrow": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Sollevi un sopracciglio con aria sorniona.", "You raise an eyebrow archly."),
            "osservatori": T("{attore} solleva un sopracciglio con aria sorniona.", "{attore} raises an eyebrow archly."),
        },
        "su_bersaglio": {
            "attore": T("Sollevi un sopracciglio verso {bersaglio}.", "You raise an eyebrow at {bersaglio}."),
            "osservatori": T("{attore} solleva un sopracciglio verso {bersaglio}.", "{attore} raises an eyebrow at {bersaglio}."),
            "bersaglio": T("{attore} solleva un sopracciglio verso di te.", "{attore} raises an eyebrow at you."),
        },
    },
    "facepalm": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti nascondi il viso tra le mani e sospiri.", "You bury your face in your hands and sigh."),
            "osservatori": T("{attore} si nasconde il viso tra le mani e sospira.", "{attore} buries $his face in $his hands and sighs."),
        },
        "su_se_stesso": {
            "attore": T("Ti nascondi il viso tra le mani, completamente imbarazzato/a dalle tue stesse azioni.", "You bury your face in your hands, completely embarrassed by your own actions."),
            "osservatori": T("{attore} si nasconde il viso tra le mani, completamente imbarazzato/a dalle proprie azioni.", "{attore} buries $his face in $his hands, completely embarrassed by $his own actions."),
        },
        "su_bersaglio": {
            "attore": T("Guardi {bersaglio} per un istante, poi ti nascondi il viso tra le mani, sfinito/a.", "You look at {bersaglio} for a moment, then just bury your face in your hands wearily."),
            "osservatori": T("{attore} guarda {bersaglio} per un istante, poi si nasconde il viso tra le mani, sfinito/a.", "{attore} looks at {bersaglio} for a moment, then just buries $his face in $his hands wearily."),
            "bersaglio": T("{attore} ti guarda per un istante, poi si nasconde il viso tra le mani, sfinito/a.", "{attore} looks at you for a moment, then just buries $his face in $his hands wearily."),
        },
    },
    "faint": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Svieni!", "You faint!"),
            "osservatori": T("{attore} sviene!", "{attore} faints!"),
        },
        "su_bersaglio": {
            "attore": T("Dai un'occhiata a {bersaglio} e svieni all'istante!", "You take one look at {bersaglio} and faint instantly!"),
            "osservatori": T("{attore} da' un'occhiata a {bersaglio} e sviene all'istante!", "{attore} takes one look at {bersaglio} and faints instantly!"),
            "bersaglio": T("{attore} ti guarda un istante e sviene immediatamente!", "{attore} takes one look at you and immediately faints!"),
        },
    },
    "fart": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Lasci andare una scoreggia rumorosa e nauseabonda.", "You let out a loud and noxious fart."),
            "osservatori": T("{attore} molla una scoreggia oscena e rumorosa. Che schifo...", "{attore} rips off a foul, obnoxious fart. Ewww..."),
        },
        "su_se_stesso": {
            "attore": T("Scoreggi contro te stesso/a. Puah, che schifo...", "You fart at yourself. Whoa, that's nasty..."),
            "osservatori": T("{attore} improvvisamente scoreggia addosso a se stesso/a. Meglio lui/lei che te...", "{attore} suddenly farts on $himself. Better $him than you..."),
        },
        "su_bersaglio": {
            "attore": T("Punti il fondoschiena verso {bersaglio} e scoreggi nella sua direzione!", "You point your rear at {bersaglio} and fart in $t_his direction!"),
            "osservatori": T("{attore} punta il fondoschiena verso {bersaglio} e scoreggia nella sua direzione!", "{attore} points $his rear at {bersaglio} and farts in $t_his direction!"),
            "bersaglio": T("{attore} punta il fondoschiena verso di te e lascia andare una scoreggia nauseabonda!", "{attore} points $his rear at you and lets out a noxious fart!"),
        },
    },
    "flare": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Le tue narici si dilatano per la rabbia.", "Your nostrils flare with anger."),
            "osservatori": T("Le narici di {attore} si dilatano per la rabbia.", "{attore}'s nostrils flare with anger."),
        },
        "su_se_stesso": {
            "attore": T("Le tue narici si dilatano di rabbia per la tua stessa stupidita'.", "Your nostrils flare angrily at your own stupidity."),
            "osservatori": T("Le narici di {attore} si dilatano di rabbia per la propria stupidita'.", "{attore}'s nostrils flare angrily at $his own stupidity."),
        },
        "su_bersaglio": {
            "attore": T("Le tue narici si dilatano di rabbia mentre guardi {bersaglio}.", "Your nostrils flare with anger as you look at {bersaglio}."),
            "osservatori": T("Le narici di {attore} si dilatano di rabbia mentre guarda {bersaglio}.", "{attore}'s nostrils flare angrily as $he looks at {bersaglio}."),
            "bersaglio": T("Le narici di {attore} si dilatano di rabbia mentre ti guarda.", "{attore}'s nostrils flare angrily as $he looks at you."),
        },
    },
    "flash": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Spalanchi l'impermeabile e ti mostri al mondo intero!", "You throw open your raincoat and flash the world!"),
            "osservatori": T("{attore} spalanca l'impermeabile e si mostra a tutti!", "{attore} rips open $his raincoat and flashes everyone!"),
        },
        "su_se_stesso": {
            "attore": T("Vuoi mostrarti a... te stesso/a? Ma dici sul serio?", "You want to flash... yourself? Are you serious?"),
            "osservatori": T("{attore} prova disperatamente a mostrarsi a se stesso/a, ma non capisce come fare senza uno specchio.", "{attore} tries desperately to flash $himself but can't figure out a way to do it without a mirror."),
        },
        "su_bersaglio": {
            "attore": T("Ti giri verso {bersaglio}, spalanchi l'impermeabile, e le/gli mostri quello che hai!", "You turn to {bersaglio}, throw open your raincoat, and show $t_him what you've got!"),
            "osservatori": T("{attore} si gira verso {bersaglio}, spalanca l'impermeabile, e le/gli mostra quello che ha!", "{attore} turns to {bersaglio}, throws open $his raincoat, and shows $t_him what $he's got!"),
            "bersaglio": T("{attore} si gira verso di te, spalanca l'impermeabile, e ti mostra quello che ha! OH MIO DIO!", "{attore} turns to you, throws open $his raincoat, and shows you what $he's got! OH MY GOD!"),
        },
    },
    "flex": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Fletti i muscoli con orgoglio!", "You flex your muscles proudly!"),
            "osservatori": T("{attore} flette i muscoli, cercando di fare colpo.", "{attore} flexes $his muscles, trying to look impressive."),
        },
        "su_bersaglio": {
            "attore": T("Mostri i tuoi possenti muscoli a {bersaglio}!", "You display your mighty muscles to {bersaglio}!"),
            "osservatori": T("{attore} flette i muscoli per fare colpo su {bersaglio}.", "{attore} flexes $his muscles to impress {bersaglio}."),
            "bersaglio": T("{attore} flette i muscoli nel vano tentativo di fare colpo su di te.", "{attore} flexes $his muscles in a vain attempt to impress you."),
        },
    },
    "flinch": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Trasalisci dal dolore.", "You flinch in pain."),
            "osservatori": T("{attore} trasalisce dal dolore.", "{attore} flinches in pain."),
        },
        "su_se_stesso": {
            "attore": T("Trasalisci di fronte alle tue stesse azioni.", "You flinch away from your own actions."),
            "osservatori": T("{attore} trasalisce di fronte alle proprie azioni.", "{attore} flinches away from $his own actions."),
        },
        "su_bersaglio": {
            "attore": T("Trasalisci improvvisamente e ti allontani da {bersaglio}!", "You suddenly flinch away from {bersaglio}!"),
            "osservatori": T("{attore} trasalisce improvvisamente e si allontana da {bersaglio}!", "{attore} suddenly flinches away from {bersaglio}!"),
            "bersaglio": T("{attore} trasalisce improvvisamente e si allontana da te!", "{attore} suddenly flinches away from you!"),
        },
    },
    "flip": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Fai una capriola all'indietro per la gioia!", "You flip head over heels in joy!"),
            "osservatori": T("{attore} fa una capriola all'indietro per la gioia!", "{attore} flips head over heels in joy!"),
        },
        "su_se_stesso": {
            "attore": T("Fai capriole per tutta la stanza, giubilante!", "You flip around the room jubilantly!"),
            "osservatori": T("{attore} fa capriole per tutta la stanza, giubilante!", "{attore} flips around the room jubilantly!"),
        },
        "su_bersaglio": {
            "attore": T("Sollevi {bersaglio} sulla spalla e torni verso la tua caverna.", "You flip {bersaglio} over your shoulder and head back to your cave."),
            "osservatori": T("{attore} solleva {bersaglio} sulla spalla e torna verso la propria caverna.", "{attore} flips {bersaglio} over $his shoulder and heads back to $his cave."),
            "bersaglio": T("{attore} ti solleva sulla spalla! URRA'!", "{attore} flips you over $his shoulder! WHEE!"),
        },
    },
    "flirt": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Inizi a flirtare con chiunque sia nella stanza.", "You start flirting with everyone in the room."),
            "osservatori": T("{attore} inizia a flirtare con chiunque sia nella stanza.", "{attore} starts flirting with everyone in the room."),
        },
        "su_se_stesso": {
            "attore": T("Inizi a flirtare con... te stesso/a?! MA COME?!", "You start flirting with... yourself?! WHAT?!"),
            "osservatori": T("{attore} inizia a flirtare con... se stesso/a?! MA COME?!", "{attore} starts flirting with... $himself?! WHAT?!"),
        },
        "su_bersaglio": {
            "attore": T("Offri a {bersaglio} un sorriso civettuolo mentre le/gli flirti.", "You offer {bersaglio} a coquettish smile as you flirt with $t_him."),
            "osservatori": T("{attore} offre a {bersaglio} un sorriso civettuolo mentre flirta con lei/lui.", "{attore} offers {bersaglio} a coquettish smile while flirting with $t_him."),
            "bersaglio": T("{attore} ti offre un sorriso civettuolo mentre flirta con te.", "{attore} gives you a coquettish smile while flirting with you."),
        },
    },
    "flog": {
        "categoria": "neutro",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti frusti senza pieta'! OUCH!", "You flog yourself mercilessly! OUCH!"),
            "osservatori": T("{attore} si frusta senza pieta'!", "{attore} flogs $himself mercilessly!"),
        },
        "su_bersaglio": {
            "attore": T("Frusti {bersaglio} senza pieta'!", "You flog {bersaglio} mercilessly!"),
            "osservatori": T("{attore} frusta {bersaglio} senza pieta'!", "{attore} flogs {bersaglio} mercilessly!"),
            "bersaglio": T("{attore} ti frusta senza pieta'! OUCH!", "{attore} flogs you mercilessly! OUCH!"),
        },
    },
    "flop": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti accasci a terra per lo sfinimento.", "You flop to the ground in exhaustion."),
            "osservatori": T("{attore} si accascia a terra per lo sfinimento.", "{attore} flops to the ground in exhaustion."),
        },
    },
    "flutter": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Batti le ciglia con fare seducente.", "You flutter your eyelashes seductively."),
            "osservatori": T("{attore} batte le ciglia con fare seducente.", "{attore} flutters $his eyelashes seductively."),
        },
        "su_bersaglio": {
            "attore": T("Batti le ciglia con fare seducente verso {bersaglio}.", "You flutter your eyelashes seductively at {bersaglio}."),
            "osservatori": T("{attore} batte le ciglia con fare seducente verso {bersaglio}.", "{attore} flutters $his eyelashes seductively at {bersaglio}."),
            "bersaglio": T("{attore} batte le ciglia con fare seducente verso di te.", "{attore} flutters $his eyelashes seductively at you."),
        },
    },
    "frown": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Aggrotti la fronte, seccato/a.", "You frown in annoyance."),
            "osservatori": T("{attore} aggrotta la fronte, seccato/a.", "{attore} frowns in annoyance."),
        },
        "su_se_stesso": {
            "attore": T("Aggrotti la fronte per le tue stesse azioni.", "You frown at your own actions."),
            "osservatori": T("{attore} aggrotta la fronte per le proprie azioni.", "{attore} frowns at $his own actions."),
        },
        "su_bersaglio": {
            "attore": T("Aggrotti la fronte verso {bersaglio}.", "You frown at {bersaglio}."),
            "osservatori": T("{attore} aggrotta la fronte verso {bersaglio}.", "{attore} frowns at {bersaglio}."),
            "bersaglio": T("{attore} aggrotta la fronte verso di te.", "{attore} frowns at you."),
        },
    },
    "fsm": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Preghi il Mostro di Spaghetti Volante per una guida divina.", "You pray to the Flying Spaghetti Monster for divine guidance."),
            "osservatori": T("{attore} prega il Mostro di Spaghetti Volante per una guida divina.", "{attore} prays to the Flying Spaghetti Monster for divine guidance."),
        },
        "su_se_stesso": {
            "attore": T("Supplichi il Mostro di Spaghetti Volante di toccarti con la Sua Appendice di Tagliatella d'Amore!", "You beseech the Flying Spaghetti Monster to touch you with His Noodly Appendage of Love!"),
            "osservatori": T("{attore} supplica il Mostro di Spaghetti Volante di toccarlo/a con la Sua Appendice di Tagliatella d'Amore!", "{attore} beseeches the Flying Spaghetti Monster to touch $him with His Noodly Appendage of Love!"),
        },
        "su_bersaglio": {
            "attore": T("Supplichi il Mostro di Spaghetti Volante di toccare {bersaglio} con la Sua Appendice di Tagliatella d'Amore!", "You beseech the Flying Spaghetti Monster to touch {bersaglio} with His Noodly Appendage of Love!"),
            "osservatori": T("{attore} supplica il Mostro di Spaghetti Volante di toccare {bersaglio} con la Sua Appendice di Tagliatella d'Amore!", "{attore} beseeches the Flying Spaghetti Monster to touch {bersaglio} with His Noodly Appendage of Love!"),
            "bersaglio": T("{attore} supplica il Mostro di Spaghetti Volante di toccarti con la Sua Appendice di Tagliatella d'Amore!", "{attore} beseeches the Flying Spaghetti Monster to touch you with His Noodly Appendage of Love!"),
        },
    },
    "fume": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Digrigni i denti e fremi di rabbia!", "You grit your teeth and fume with rage!"),
            "osservatori": T("{attore} digrigna i denti e freme di rabbia.", "{attore} grits $his teeth and fumes with rage."),
        },
        "su_se_stesso": {
            "attore": T("Fremi di rabbia per la tua stessa stupidita'.", "You fume angrily at your own stupidity."),
            "osservatori": T("{attore} freme di rabbia per la propria stupidita'.", "{attore} fumes angrily at $his own stupidity."),
        },
        "su_bersaglio": {
            "attore": T("Digrigni i denti, fremendo di rabbia verso {bersaglio}!", "You grit your teeth, fuming with rage at {bersaglio}!"),
            "osservatori": T("{attore} digrigna i denti, fremendo di rabbia verso {bersaglio}!", "{attore} grits $his teeth, fuming with rage at {bersaglio}!"),
            "bersaglio": T("{attore} digrigna i denti, fremendo di rabbia verso di te!", "{attore} grits $his teeth, fuming with rage at you!"),
        },
    },
    "gasp": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Sussulti dallo stupore.", "You gasp in astonishment."),
            "osservatori": T("{attore} sussulta dallo stupore.", "{attore} gasps in astonishment."),
        },
        "su_se_stesso": {
            "attore": T("Ti guardi e sussulti!", "You look at yourself and gasp!"),
            "osservatori": T("{attore} si guarda e sussulta dallo stupore!", "{attore} looks at $himself and gasps in astonishment!"),
        },
        "su_bersaglio": {
            "attore": T("Sussulti realizzando cosa ha fatto {bersaglio}.", "You gasp as you realize what {bersaglio} did."),
            "osservatori": T("{attore} sussulta realizzando cosa ha fatto {bersaglio}.", "{attore} gasps as $he realizes what {bersaglio} did."),
            "bersaglio": T("{attore} sussulta realizzando cosa hai fatto.", "{attore} gasps as $he realizes what you did."),
        },
    },
    "giggle": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Ridacchi.", "You giggle."),
            "osservatori": T("{attore} ridacchia.", "{attore} giggles."),
        },
        "su_se_stesso": {
            "attore": T("Ridacchi di te stesso/a, il che ti fa ridacchiare ancora di piu'.", "You giggle at yourself, which makes you giggle even more."),
            "osservatori": T("{attore} ridacchia senza controllo di se stesso/a.", "{attore} giggles uncontrollably at $himself."),
        },
        "su_bersaglio": {
            "attore": T("Ridacchi verso {bersaglio}.", "You giggle at {bersaglio}."),
            "osservatori": T("{attore} ridacchia verso {bersaglio}.", "{attore} giggles at {bersaglio}."),
            "bersaglio": T("{attore} ridacchia verso di te.", "{attore} giggles at you."),
        },
    },
    "goose": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti pizzichi il sedere per qualche strana ragione.", "You goose yourself on the tush for some strange reason."),
            "osservatori": T("{attore} si pizzica il sedere per qualche ragione sconosciuta.", "{attore} gooses $himself on the tush for some unknown reason."),
        },
        "su_bersaglio": {
            "attore": T("Ti avvicini furtivamente alle spalle di {bersaglio} e le/gli pizzichi il sedere!", "You sneak up behind {bersaglio} and goose $t_him on the tush!"),
            "osservatori": T("{attore} si avvicina furtivamente alle spalle di {bersaglio} e le/gli pizzica il sedere!", "{attore} sneaks up behind {bersaglio} and gooses $t_him on the tush!"),
            "bersaglio": T("{attore} si avvicina furtivamente alle tue spalle e ti pizzica il sedere!", "{attore} sneaks up behind you and gooses you on the tush!"),
        },
    },
    "grats": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_bersaglio": {
            "attore": T("Ti congratuli calorosamente con {bersaglio}!", "You heartily congratulate {bersaglio}!"),
            "osservatori": T("{attore} si congratula calorosamente con {bersaglio}!", "{attore} heartily congratulates {bersaglio}!"),
            "bersaglio": T("{attore} si congratula calorosamente con te! EVVIVA!", "{attore} heartily congratulates you! YAY!"),
        },
    },
    "grimace": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Fai una smorfia di dolore al solo pensiero.", "You grimace painfully at the thought."),
            "osservatori": T("{attore} fa una smorfia di dolore al solo pensiero.", "{attore} grimaces painfully at the thought."),
        },
        "su_se_stesso": {
            "attore": T("Fai una smorfia per i tuoi stessi pensieri.", "You grimace at your own thoughts."),
            "osservatori": T("{attore} fa una smorfia per i propri pensieri.", "{attore} grimaces at $his own thoughts."),
        },
        "su_bersaglio": {
            "attore": T("Fai una smorfia verso {bersaglio}.", "You grimace at {bersaglio}."),
            "osservatori": T("{attore} fa una smorfia verso {bersaglio}.", "{attore} grimaces at {bersaglio}."),
            "bersaglio": T("{attore} fa una smorfia verso di te.", "{attore} grimaces at you."),
        },
    },
    "groan": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Gemi rumorosamente.", "You groan loudly."),
            "osservatori": T("{attore} geme rumorosamente.", "{attore} groans loudly."),
        },
        "su_se_stesso": {
            "attore": T("Gemi realizzando cosa hai fatto.", "You groan as you realize what you have done."),
            "osservatori": T("{attore} geme realizzando cosa ha fatto.", "{attore} groans as $he realizes what $he has done."),
        },
        "su_bersaglio": {
            "attore": T("Gemi rumorosamente verso {bersaglio}.", "You groan loudly at {bersaglio}."),
            "osservatori": T("{attore} geme rumorosamente verso {bersaglio}.", "{attore} groans loudly at {bersaglio}."),
            "bersaglio": T("{attore} geme rumorosamente verso di te.", "{attore} groans loudly at you."),
        },
    },
    "grovel": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti prostri nella polvere.", "You grovel in the dirt."),
            "osservatori": T("{attore} si prostra nella polvere.", "{attore} grovels in the dirt."),
        },
        "su_se_stesso": {
            "attore": T("E' impossibile prostrarsi davanti a se stessi. Mi dispiace.", "It's impossible to grovel to yourself. Sorry."),
            "osservatori": T("{attore} prova a prostrarsi davanti a se stesso/a, ma si rende conto che non ha alcun senso.", "{attore} tries to grovel before $himself, but realizes it makes no sense at all."),
        },
        "su_bersaglio": {
            "attore": T("Ti prostri nella polvere davanti a {bersaglio}.", "You grovel in the dirt before {bersaglio}."),
            "osservatori": T("{attore} si prostra nella polvere davanti a {bersaglio}.", "{attore} grovels in the dirt before {bersaglio}."),
            "bersaglio": T("{attore} si prostra nella polvere davanti a te.", "{attore} grovels in the dirt before you."),
        },
    },
    "grumble": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Borbotti piano tra te e te.", "You grumble quietly to yourself."),
            "osservatori": T("{attore} borbotta piano tra se' e se'.", "{attore} grumbles quietly to $himself."),
        },
        "su_se_stesso": {
            "attore": T("Borbotti piano tra te e te.", "You grumble quietly to yourself."),
            "osservatori": T("{attore} borbotta piano tra se' e se'.", "{attore} grumbles quietly to $himself."),
        },
        "su_bersaglio": {
            "attore": T("Borbotti piano a {bersaglio}.", "You grumble quietly to {bersaglio}."),
            "osservatori": T("{attore} borbotta piano a {bersaglio}.", "{attore} grumbles quietly to {bersaglio}."),
            "bersaglio": T("{attore} ti borbotta piano.", "{attore} grumbles quietly to you."),
        },
    },
    "hand": {
        "categoria": "neutro",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti baci la tua stessa mano.", "You kiss your own hand."),
            "osservatori": T("{attore} si bacia la propria mano.", "{attore} kisses $his own hand."),
        },
        "su_bersaglio": {
            "attore": T("Baci galantemente la mano di {bersaglio}.", "You gallantly kiss {bersaglio}'s hand."),
            "osservatori": T("{attore} bacia galantemente la mano di {bersaglio}.", "{attore} gallantly kisses {bersaglio}'s hand."),
            "bersaglio": T("{attore} ti bacia galantemente la mano.", "{attore} gallantly kisses your hand."),
        },
    },
    "handshake": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Hai gia' fatto la tua conoscenza.", "You've already met yourself."),
            "osservatori": T("{attore} si rende conto di essersi gia' presentato/a da solo/a.", "{attore} realizes $he has already introduced $himself to $himself."),
        },
        "su_bersaglio": {
            "attore": T("Stringi educatamente la mano di {bersaglio}.", "You politely shake {bersaglio}'s hand."),
            "osservatori": T("{attore} stringe educatamente la mano di {bersaglio}.", "{attore} politely shakes {bersaglio}'s hand."),
            "bersaglio": T("{attore} ti stringe educatamente la mano.", "{attore} politely shakes your hand."),
        },
    },
    "headbutt": {
        "categoria": "ostile",
        "richiede_bersaglio": True,
        "su_bersaglio": {
            "attore": T("Afferri {bersaglio} e le/gli SBATTI la testa proprio tra gli occhi! BAM!", "You grab {bersaglio} and SLAM your head right between $t_his eyes! BAM!"),
            "osservatori": T("{attore} afferra {bersaglio} e le/gli SBATTE la testa proprio tra gli occhi! OUCH!", "{attore} grabs {bersaglio} and SLAMS $his head right between $t_his eyes! OUCH!"),
            "bersaglio": T("{attore} ti afferra e ti SBATTE la testa proprio tra gli occhi! OUCH!", "{attore} grabs you and SLAMS $his head right between your eyes! OUCH!"),
        },
    },
    "hiccup": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Hai un singhiozzo improvviso.", "You hiccup sharply."),
            "osservatori": T("{attore} ha un singhiozzo.", "{attore} hiccups."),
        },
    },
    "highfive": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Salti in aria e dai freneticamente il cinque... al vuoto assoluto!", "You jump in the air and wildly high-five... absolutely nothing!"),
            "osservatori": T("{attore} salta in aria e da' il cinque al vuoto assoluto!", "{attore} jumps in the air and high-fives absolutely nothing!"),
        },
        "su_se_stesso": {
            "attore": T("Provi a darti il cinque da solo/a e quasi ti strappi un muscolo.", "You try to high-five yourself and almost pull a muscle."),
            "osservatori": T("{attore} prova invano a darsi il cinque da solo/a, quasi strappandosi un muscolo nel tentativo.", "{attore} tries vainly to high-five $himself and almost pulls a muscle in the attempt."),
        },
        "su_bersaglio": {
            "attore": T("Dai con entusiasmo un GRANDE cinque a {bersaglio}!", "You enthusiastically give {bersaglio} a BIG high-five!"),
            "osservatori": T("{attore} da' con entusiasmo un GRANDE cinque a {bersaglio}!", "{attore} enthusiastically gives {bersaglio} a BIG high-five!"),
            "bersaglio": T("{attore} ti da' con entusiasmo un GRANDE cinque!", "{attore} enthusiastically gives you a BIG high-five!"),
        },
    },
    "hop": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Saltelli in giro come un bambino piccolo.", "You hop around like a little kid."),
            "osservatori": T("{attore} saltella in giro come un bambino piccolo.", "{attore} hops around like a little kid."),
        },
    },
    "horn": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Corna ti spuntano dalla testa mentre ti cresce una lunga coda rossa appuntita!", "Horns sprout out of your head as you grow a long, pointy red tail!"),
            "osservatori": T("Corna spuntano dalla testa di {attore} mentre gli/le cresce una lunga coda rossa appuntita!", "Horns sprout out of {attore}'s head as $he grows a long, pointy red tail!"),
        },
        "su_se_stesso": {
            "attore": T("Corna ti spuntano dalla testa mentre ti cresce una lunga coda rossa appuntita!", "Horns sprout out of your head as you grow a long, pointy red tail!"),
            "osservatori": T("Corna spuntano dalla testa di {attore} mentre gli/le cresce una lunga coda rossa appuntita!", "Horns sprout out of {attore}'s head as $he grows a long, pointy red tail!"),
        },
        "su_bersaglio": {
            "attore": T("Sogghigni in modo diabolico verso {bersaglio} mentre ti spuntano corna aguzze e una coda rossa appuntita!", "You grin devilishly at {bersaglio} as you sprout sharp horns and a pointy red tail!"),
            "osservatori": T("{attore} sogghigna in modo diabolico verso {bersaglio} mentre gli/le spuntano corna aguzze e una coda rossa appuntita!", "{attore} grins devilishly at {bersaglio} as $he sprouts sharp horns and a pointy red tail!"),
            "bersaglio": T("{attore} ti sogghigna in modo diabolico mentre gli/le spuntano corna aguzze e una coda rossa appuntita!", "{attore} grins devilishly at you as $he sprouts sharp horns and a pointy red tail!"),
        },
    },
    "howl": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Getti la testa all'indietro e ululi alla luna!", "You throw back your head and howl at the moon!"),
            "osservatori": T("{attore} getta la testa all'indietro e ulula alla luna!", "{attore} throws back $his head and howls at the moon!"),
        },
        "su_bersaglio": {
            "attore": T("Ululi con desiderio verso {bersaglio}!", "You howl longingly at {bersaglio}!"),
            "osservatori": T("{attore} ulula con desiderio verso {bersaglio}!", "{attore} howls longingly at {bersaglio}!"),
            "bersaglio": T("{attore} ulula con desiderio verso di te!", "{attore} howls longingly at you!"),
        },
    },
    "hum": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Canticchi piano una melodia distratta.", "You quietly hum an idle tune."),
            "osservatori": T("{attore} canticchia piano una melodia distratta.", "{attore} quietly hums an idle tune."),
        },
    },
    "hush": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Agiti le mani con impazienza per far tacere tutti.", "You wave your hands impatiently to hush everybody."),
            "osservatori": T("{attore} agita le mani per far tacere tutti.", "{attore} waves $his hands to hush everybody."),
        },
        "su_se_stesso": {
            "attore": T("Ti zittisci da solo/a per smettere di parlare.", "You hush yourself to keep yourself from talking further."),
            "osservatori": T("{attore} si zittisce da solo/a per smettere di parlare.", "{attore} hushes $himself to keep from talking further."),
        },
        "su_bersaglio": {
            "attore": T("Fai educatamente cenno a {bersaglio} di fare silenzio.", "You politely gesture for {bersaglio} to hush."),
            "osservatori": T("{attore} fa educatamente cenno a {bersaglio} di fare silenzio.", "{attore} politely gestures for {bersaglio} to hush."),
            "bersaglio": T("{attore} ti fa educatamente cenno di fare silenzio. Shhhh!", "{attore} politely gestures for you to hush. Shhhh!"),
        },
    },

    # --- Terza tornata (lettere I-Y): ultimi 75 social, stesso metodo ------
    "innocent": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti guardi intorno e fischietti con aria innocente.", "You look around and whistle innocently."),
            "osservatori": T("{attore} si guarda intorno e fischietta con aria innocente.", "{attore} looks around and whistles innocently."),
        },
        "su_bersaglio": {
            "attore": T("Distogli lo sguardo da {bersaglio} in fretta e fischietti con aria innocente.", "You look away from {bersaglio} quickly and whistle innocently."),
            "osservatori": T("{attore} distoglie lo sguardo da {bersaglio} in fretta e fischietta con aria innocente.", "{attore} looks away from {bersaglio} quickly and whistles innocently."),
            "bersaglio": T("{attore} distoglie lo sguardo da te in fretta e fischietta con aria innocente.", "{attore} looks away from you quickly and whistles innocently."),
        },
    },
    "insane": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Senti la tua sanita' mentale scivolare via...", "You feel your sanity slipping away..."),
            "osservatori": T("Puoi vedere la sanita' mentale di {attore} scivolare via, poco a poco.", "You can see {attore}'s sanity slipping away, bit by bit."),
        },
    },
    "jig": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Balli una allegra giga!", "You dance a merry jig!"),
            "osservatori": T("{attore} balla una allegra giga!", "{attore} dances a merry jig!"),
        },
        "su_se_stesso": {
            "attore": T("Balli una allegra giga!", "You dance a merry jig!"),
            "osservatori": T("{attore} balla una allegra giga!", "{attore} dances a merry jig!"),
        },
        "su_bersaglio": {
            "attore": T("Afferri {bersaglio} e balli una allegra giga con lei/lui!", "You grab {bersaglio} and dance a merry jig with $t_him!"),
            "osservatori": T("{attore} afferra {bersaglio} e balla una allegra giga con lei/lui!", "{attore} grabs {bersaglio} and dances a merry jig with $t_him!"),
            "bersaglio": T("{attore} ti afferra e balla una allegra giga con te!", "{attore} grabs you and dances a merry jig with you!"),
        },
    },
    "knee": {
        "categoria": "ostile",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Cosa?! Sei impazzito/a?!", "What?! Are you insane?!"),
            "osservatori": T("{attore} si guarda intorno, confuso/a dalla stessa idea di colpirsi da solo/a.", "{attore} looks around, confused by the very idea of hitting $himself."),
        },
        "su_bersaglio": {
            "attore": T("Affondi brutalmente il ginocchio nell'inguine di {bersaglio}!", "You brutally drive your knee into {bersaglio}'s groin!"),
            "osservatori": T("{attore} flette il ginocchio, pronto/a a usarlo su qualcuno, poi lo affonda brutalmente nell'inguine di {bersaglio}! UFF!", "{attore} flexes $his knee, ready to use it on someone, then brutally drives it into {bersaglio}'s groin! OOF!"),
            "bersaglio": T("{attore} ti affonda il ginocchio nell'inguine! OH DIO, CHE DOLORE!", "{attore} drives $his knee into your groin! OH GOD, THE PAIN!"),
        },
    },
    "laces": {
        "categoria": "neutro",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti leghi insieme i tuoi stessi lacci, poi cadi immediatamente a faccia in giu'. Ottimo lavoro!", "You tie your own shoelaces together, then promptly fall flat on your face. Good job!"),
            "osservatori": T("{attore} si lega insieme i propri lacci, poi cade immediatamente a faccia in giu'.", "{attore} ties $his own shoelaces together, then promptly falls flat on $his face."),
        },
        "su_bersaglio": {
            "attore": T("Con la furtivita' di un ninja, ti avvicini alle spalle di {bersaglio} e le/gli leghi insieme i lacci!", "With the stealth of a ninja, you sneak up behind {bersaglio} and tie $t_his shoelaces together!"),
            "osservatori": T("Con la furtivita' di un ninja, {attore} si avvicina alle spalle di {bersaglio} e le/gli lega insieme i lacci!", "With the stealth of a ninja, {attore} sneaks up behind {bersaglio} and ties $t_his shoelaces together!"),
            "bersaglio": T("Provi a fare un passo e cadi a faccia in giu'! Qualcuno ti ha legato insieme i lacci delle scarpe!", "You try to take a step and fall flat on your face! Someone tied your shoelaces together!"),
        },
    },
    "lightbulb": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("*Ding!* Ispirazione!", "*Ding!* Inspiration!"),
            "osservatori": T("Una lampadina appare improvvisamente sopra la testa di {attore}!", "A light bulb suddenly appears over {attore}'s head!"),
        },
    },
    "lol": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ridi a crepapelle!", "You laugh out loud!"),
            "osservatori": T("{attore} ride a crepapelle!", "{attore} laughs out loud!"),
        },
        "su_se_stesso": {
            "attore": T("E' piuttosto scorretto ridere della propria arguzia.", "It's quite improper to laugh at your own wit."),
            "osservatori": T("{attore} ride vistosamente della propria stessa arguzia.", "{attore} laughs loudly at $his own wit."),
        },
        "su_bersaglio": {
            "attore": T("Ridi a crepapelle per il commento di {bersaglio}!", "You laugh out loud at {bersaglio}'s comment!"),
            "osservatori": T("{attore} ride a crepapelle per il commento di {bersaglio}!", "{attore} laughs out loud at {bersaglio}'s comment!"),
            "bersaglio": T("{attore} ride a crepapelle per il tuo commento!", "{attore} laughs out loud at your comment!"),
        },
    },
    "manicure": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Sbadigli con noncuranza e inizi a limarti le unghie per la noia.", "You yawn casually and start filing your nails out of boredom."),
            "osservatori": T("{attore} sbadiglia con noncuranza e inizia a limarsi le unghie per la noia.", "{attore} yawns casually and starts filing $his nails out of boredom."),
        },
        "su_se_stesso": {
            "attore": T("Ti prendi un momento per smaltarti le unghie di un bel rosso acceso. Molto carino!", "You take a quick moment to paint your fingernails a bright shade of red. Very nice!"),
            "osservatori": T("{attore} si prende un momento per smaltarsi le unghie di un bel rosso acceso.", "{attore} takes a quick moment to paint $his fingernails a bright shade of red."),
        },
        "su_bersaglio": {
            "attore": T("Afferri le mani di {bersaglio} e inizi a farle/gli una manicure di qualita'.", "You grab {bersaglio}'s hands and start giving $t_him a quality manicure."),
            "osservatori": T("{attore} afferra le mani di {bersaglio} e inizia a farle/gli una manicure di qualita'.", "{attore} grabs {bersaglio}'s hands and starts giving $t_him a quality manicure."),
            "bersaglio": T("{attore} ti afferra le mani e inizia a farti una manicure di qualita'. Molto carino!", "{attore} grabs your hands and starts giving you a quality manicure. Very nice!"),
        },
    },
    "massage": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Provi a massaggiarti le spalle da solo/a e quasi ti disloghi un braccio!", "You try to massage your own shoulders and almost dislocate your arm!"),
            "osservatori": T("{attore} prova a massaggiarsi le spalle da solo/a e quasi si disloca un braccio!", "{attore} tries to massage $his own shoulders and almost dislocates $his arm!"),
        },
        "su_bersaglio": {
            "attore": T("Massaggi delicatamente le spalle di {bersaglio}.", "You gently massage {bersaglio}'s shoulders."),
            "osservatori": T("{attore} massaggia delicatamente le spalle di {bersaglio}.", "{attore} gently massages {bersaglio}'s shoulders."),
            "bersaglio": T("{attore} ti massaggia delicatamente le spalle. Ahhh, molto rilassante...", "{attore} gently massages your shoulders. Ahhh, very relaxing..."),
        },
    },
    "meditate": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Assumi una posizione molto comoda e inizi a meditare.", "You assume a very comfortable position and begin to meditate."),
            "osservatori": T("{attore} si sistema in una posizione comoda e inizia a meditare, canticchiando piano.", "{attore} settles into a comfortable position and begins to meditate, chanting softly."),
        },
    },
    "moo": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Rumini e muggisci lamentosamente. MUUUUU!", "You chew your cud and moo plaintively. MOOOOOO!"),
            "osservatori": T("{attore} rumina e lascia andare un lamentoso \"MUUUUU!\"", "{attore} chews $his cud and lets out a plaintive \"MOOOOOO!\""),
        },
        "su_se_stesso": {
            "attore": T("Ti sistemi nel pacifico centro del tuo Zen bovino. MUUUUU!", "You settle into the peaceful center of your bovine Zen. MOOOOOO!"),
            "osservatori": T("{attore} inizia a muggire piano tra se' e se'.", "{attore} begins to moo softly to $himself."),
        },
        "su_bersaglio": {
            "attore": T("Concentri tutto il tuo Zen bovino su {bersaglio} e lasci andare un sonoro \"MUUUUU!\"", "You focus all your bovine Zen on {bersaglio} and let out a loud \"MOOOOOO!\""),
            "osservatori": T("{attore} guarda {bersaglio} e lascia andare un sonoro \"MUUUUU!\"", "{attore} looks at {bersaglio} and lets out a loud \"MOOOOOO!\""),
            "bersaglio": T("{attore} ti guarda e lascia andare un sonoro \"MUUUUUUUU!\"", "{attore} looks at you and lets out a loud \"MOOOOOOOOO!\""),
        },
    },
    "moon": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Ti abbassi i pantaloni e mostri il fondoschiena a tutti nella stanza!", "You drop your drawers and moon everyone in the room!"),
            "osservatori": T("{attore} si abbassa i pantaloni e regala a tutti un sorriso verticale!", "{attore} drops $his pants and gives everyone the vertical smile!"),
        },
        "su_se_stesso": {
            "attore": T("Provi a mostrare il fondoschiena a te stesso/a, ma non riesci a vederlo abbastanza bene.", "You try to moon yourself, but you can't see your behind that well."),
            "osservatori": T("{attore} rischia le convulsioni cercando di mostrarsi il fondoschiena da solo/a.", "{attore} nearly goes into convulsions trying to moon $himself."),
        },
        "su_bersaglio": {
            "attore": T("Ti pieghi in avanti e mostri il fondoschiena a {bersaglio}.", "You bend over and moon {bersaglio}."),
            "osservatori": T("{attore} si abbassa i pantaloni e mostra maleducatamente il fondoschiena a {bersaglio}!", "{attore} drops $his pants and rudely moons {bersaglio}!"),
            "bersaglio": T("{attore} si piega in avanti e ti regala un sorriso verticale!", "{attore} bends over and gives you the vertical smile!"),
        },
    },
    "mosh": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti agiti per la stanza come un forsennato/a!", "You mosh around the room insanely!"),
            "osservatori": T("{attore} inizia ad agitarsi per la stanza come un forsennato/a!", "{attore} begins to mosh around the room insanely!"),
        },
        "su_se_stesso": {
            "attore": T("I tuoi tentativi di agitarti da solo/a finiscono in un moderato danno fisico.", "Your attempts to mosh solo result in moderate bodily harm."),
            "osservatori": T("{attore} prova ad agitarsi da solo/a e rimbalza contro un muro!", "{attore} tries to mosh with $himself and bounces off a wall!"),
        },
        "su_bersaglio": {
            "attore": T("Trascini {bersaglio} nella mischia e ti SCAGLI contro di lei/lui!", "You pull {bersaglio} into the mosh pit and SLAM against $t_him!"),
            "osservatori": T("{attore} trascina {bersaglio} nella mischia e si SCAGLIA contro di lei/lui!", "{attore} yanks {bersaglio} into the mosh pit and SLAMS against $t_him!"),
            "bersaglio": T("{attore} ti trascina nella mischia e si SCAGLIA contro di te!", "{attore} yanks you into the mosh pit and SLAMS against you!"),
        },
    },
    "mourn": {
        "categoria": "neutro",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Piangi la tua stessa morte prematura.", "You mourn your own untimely demise."),
            "osservatori": T("{attore} piange la propria morte prematura.", "{attore} mourns $his own untimely demise."),
        },
        "su_bersaglio": {
            "attore": T("Piangi tristemente la morte di {bersaglio}.", "You sadly mourn the death of {bersaglio}."),
            "osservatori": T("{attore} piange tristemente la morte di {bersaglio}.", "{attore} sadly mourns the death of {bersaglio}."),
            "bersaglio": T("{attore} piange la tua morte prematura.", "{attore} mourns your untimely demise."),
        },
    },
    "mutter": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Borbotti sottovoce.", "You mutter under your breath."),
            "osservatori": T("{attore} borbotta sottovoce.", "{attore} mutters under $his breath."),
        },
        "su_se_stesso": {
            "attore": T("Borbotti piano tra te e te.", "You mutter quietly to yourself."),
            "osservatori": T("{attore} borbotta piano tra se' e se'.", "{attore} mutters quietly to $himself."),
        },
        "su_bersaglio": {
            "attore": T("Guardi {bersaglio} e borbotti piano.", "You look at {bersaglio} and mutter quietly."),
            "osservatori": T("{attore} guarda {bersaglio} e borbotta piano.", "{attore} looks at {bersaglio} and mutters quietly."),
            "bersaglio": T("{attore} ti guarda e borbotta piano.", "{attore} looks at you and mutters quietly."),
        },
    },
    "noogie": {
        "categoria": "neutro",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti strofini le nocche in testa da solo/a e crei elettricita' statica! Fico!", "You noogie your own head and create a static charge! Cool!"),
            "osservatori": T("{attore} si strofina le nocche in testa da solo/a e crea elettricita' statica!", "{attore} noogies $his own head and creates a static charge!"),
        },
        "su_bersaglio": {
            "attore": T("Afferri {bersaglio}, la/lo blocchi con una presa alla testa, poi le/gli strofini le nocche sul cranio!", "You grab {bersaglio}, get $t_him in a head-lock, then NOOGIE $t_him!"),
            "osservatori": T("{attore} afferra {bersaglio} in una presa alla testa e le/gli strofina le nocche sul cranio!", "{attore} grabs {bersaglio} in a head-lock and gives $t_him a NOOGIE!"),
            "bersaglio": T("{attore} ti blocca in una presa alla testa e ti strofina le nocche sul cranio!", "{attore} grabs you in a head-lock and gives you a NOOGIE!"),
        },
    },
    "nudge": {
        "categoria": "neutro",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Provi a darti una gomitata da solo/a e finisci con un livido.", "You try to nudge yourself and end up with a bruise."),
            "osservatori": T("{attore} prova a darsi una gomitata da solo/a e finisce con un livido.", "{attore} tries to nudge $himself and ends up with a bruise."),
        },
        "su_bersaglio": {
            "attore": T("Dai una gomitata a {bersaglio}.", "You nudge {bersaglio}."),
            "osservatori": T("{attore} da' una gomitata a {bersaglio}.", "{attore} nudges {bersaglio}."),
            "bersaglio": T("{attore} ti da' una gomitata.", "{attore} nudges you."),
        },
    },
    "passout": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("I tuoi occhi si rovesciano all'indietro e sveni!", "Your eyes roll up into your head and you pass out!"),
            "osservatori": T("Gli occhi di {attore} si rovesciano all'indietro e sviene!", "{attore}'s eyes roll up into $his head and $he passes out!"),
        },
    },
    "peck": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Per quanto ci provi, non riesci proprio a portare le labbra alla tua guancia. ACCIDENTI!", "No matter how hard you try, you just can't get your lips to touch your cheek. DAMN!"),
            "osservatori": T("{attore} ha un'aria DAVVERO strana mentre prova a baciarsi la propria guancia.", "{attore} looks REALLY strange trying to kiss $his own cheek."),
        },
        "su_bersaglio": {
            "attore": T("Dai a {bersaglio} un dolce bacetto sulla guancia.", "You give {bersaglio} a sweet peck on the cheek."),
            "osservatori": T("{attore} da' a {bersaglio} un dolce bacetto sulla guancia.", "{attore} gives {bersaglio} a sweet peck on the cheek."),
            "bersaglio": T("{attore} ti da' un dolce bacetto sulla guancia.", "{attore} gives you a sweet peck on the cheek."),
        },
    },
    "peer": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti guardi intorno con aria sospettosa.", "You peer around suspiciously."),
            "osservatori": T("{attore} si guarda intorno con aria sospettosa.", "{attore} peers around suspiciously."),
        },
        "su_se_stesso": {
            "attore": T("Diventi strabico/a mentre provi a scrutare te stesso/a.", "You get cross-eyed trying to peer at yourself."),
            "osservatori": T("{attore} diventa strabico/a mentre prova a scrutare se stesso/a.", "{attore} gets cross-eyed as $he tries to peer at $himself."),
        },
        "su_bersaglio": {
            "attore": T("Scruti {bersaglio} con attenzione.", "You peer intently at {bersaglio}."),
            "osservatori": T("{attore} scruta {bersaglio} con attenzione.", "{attore} peers intently at {bersaglio}."),
            "bersaglio": T("{attore} ti scruta con attenzione.", "{attore} peers at you intently."),
        },
    },
    "pie": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Raccogli una torta alla panna e inizi a cercare un bersaglio.", "You pick up a creamy pie and start looking for a target."),
            "osservatori": T("{attore} raccoglie una torta alla panna e inizia a cercare un bersaglio.", "{attore} picks up a creamy pie and starts looking for a target."),
        },
        "su_se_stesso": {
            "attore": T("Tanto per farlo, ti spiaccichi una torta dritta in FACCIA! Ooo, che panna!", "Just for the heck of it, you slam a pie right into your FACE! Ooo, creamy!"),
            "osservatori": T("{attore} si spiaccica una torta dritta in FACCIA!", "{attore} slams a pie right into $his FACE!"),
        },
        "su_bersaglio": {
            "attore": T("Lanci una torta a {bersaglio} e la colpisci dritta in FACCIA!", "You toss a pie at {bersaglio} and hit $t_him right in the FACE!"),
            "osservatori": T("{attore} lancia una torta a {bersaglio} e la colpisce dritta in FACCIA!", "{attore} tosses a pie at {bersaglio} and hits $t_him right in the FACE!"),
            "bersaglio": T("{attore} ti lancia una torta e ti colpisce dritta in FACCIA! Ooo, che panna!", "{attore} tosses a pie at you and hits you right in the FACE! Ooo, creamy!"),
        },
    },
    "pinch": {
        "categoria": "neutro",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti pizzichi per vedere se stai sognando.", "You pinch yourself to see if you're dreaming."),
            "osservatori": T("{attore} si pizzica per vedere se sta sognando.", "{attore} pinches $himself to see if $he's dreaming."),
        },
        "su_bersaglio": {
            "attore": T("Pizzichi {bersaglio} sul fondoschiena!", "You pinch {bersaglio} on the rear!"),
            "osservatori": T("{attore} pizzica {bersaglio} sul fondoschiena!", "{attore} pinches {bersaglio} on the rear!"),
            "bersaglio": T("{attore} ti pizzica sul fondoschiena!", "{attore} pinches you on the rear!"),
        },
    },
    "point": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Punti eccitato/a il dito verso... NIENTE!", "You point excitedly at... NOTHING!"),
            "osservatori": T("{attore} punta eccitato/a il dito verso... NIENTE!", "{attore} points excitedly at... NOTHING!"),
        },
        "su_se_stesso": {
            "attore": T("Punti il dito verso te stesso/a!", "You point at yourself!"),
            "osservatori": T("{attore} punta il dito verso se stesso/a!", "{attore} points at $himself!"),
        },
        "su_bersaglio": {
            "attore": T("Punti eccitato/a il dito verso {bersaglio}.", "You point excitedly at {bersaglio}."),
            "osservatori": T("{attore} punta eccitato/a il dito verso {bersaglio}!", "{attore} points excitedly at {bersaglio}!"),
            "bersaglio": T("{attore} punta eccitato/a il dito verso di TE!", "{attore} points excitedly at YOU!"),
        },
    },
    "pounce": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Sogghigni in modo maniacale e ti guardi intorno in cerca di qualcuno su cui balzare.", "You grin maniacally and look around for someone to pounce on."),
            "osservatori": T("{attore} sogghigna come un forsennato/a e si guarda intorno in cerca di qualcuno su cui balzare!", "{attore} grins like a maniac and looks around for someone to pounce on!"),
        },
        "su_se_stesso": {
            "attore": T("Corri in cerchio, provando invano a balzare su te stesso/a!", "You run around in circles, trying vainly to pounce on yourself!"),
            "osservatori": T("{attore} corre in cerchio come un forsennato/a, provando invano a balzare su se stesso/a!", "{attore} runs around in circles like a maniac, vainly trying to pounce on $himself!"),
        },
        "su_bersaglio": {
            "attore": T("Ti accovacci, sogghigni come un pazzo/a, poi BALZI su {bersaglio} come una tigre affamata!", "You crouch down, grin like a maniac, then POUNCE on {bersaglio} like a hungry tiger!"),
            "osservatori": T("{attore} si accovaccia, sogghigna come un pazzo/a, poi BALZA su {bersaglio} come una tigre affamata!", "{attore} crouches down, grins like a maniac, then POUNCES on {bersaglio} like a hungry tiger!"),
            "bersaglio": T("{attore} ti BALZA addosso con un grido maniacale!", "{attore} POUNCES on you with a maniacal scream!"),
        },
    },
    "pout": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Sporgi il labbro inferiore e fai il broncio, triste.", "You stick out your lower lip and pout sadly."),
            "osservatori": T("{attore} fa il broncio, triste.", "{attore} pouts sadly."),
        },
    },
    "propose": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Ti inginocchi su un ginocchio e cerchi qualcuno a cui fare una proposta.", "You drop to one knee and look for someone to propose to."),
            "osservatori": T("{attore} si inginocchia su un ginocchio e cerca qualcuno a cui fare una proposta.", "{attore} drops to one knee and looks for someone to propose to."),
        },
        "su_se_stesso": {
            "attore": T("Ti inginocchi su un ginocchio e fai una proposta a... te stesso/a?! E se dici di no?!", "You drop to one knee and propose to... yourself?! What if you say no?!"),
            "osservatori": T("{attore} si inginocchia su un ginocchio e fa una proposta a... se stesso/a?! Che tristezza...", "{attore} drops to one knee and proposes to... $himself?! How sad..."),
        },
        "su_bersaglio": {
            "attore": T("Ti inginocchi su un ginocchio e fai una proposta a {bersaglio}!", "You drop to one knee and propose to {bersaglio}!"),
            "osservatori": T("{attore} si inginocchia su un ginocchio e fa una proposta a {bersaglio}! Che romantico!", "{attore} drops to one knee and proposes to {bersaglio}! How romantic!"),
            "bersaglio": T("{attore} si inginocchia su un ginocchio e fa una proposta a TE!", "{attore} drops to one knee and proposes to YOU!"),
        },
    },
    "puke": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti afferri lo stomaco e vomiti dappertutto!", "You grab your stomach and puke all over the place!"),
            "osservatori": T("{attore} si afferra lo stomaco e vomita dappertutto!", "{attore} grabs $his stomach and pukes all over the place!"),
        },
    },
    "purr": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Fai le fusa soddisfatto/a.", "You purr contentedly."),
            "osservatori": T("{attore} fa le fusa soddisfatto/a.", "{attore} purrs contentedly."),
        },
        "su_se_stesso": {
            "attore": T("Fai le fusa piano tra te e te.", "You purr quietly to yourself."),
            "osservatori": T("{attore} fa le fusa piano tra se' e se'.", "{attore} purrs quietly to $himself."),
        },
        "su_bersaglio": {
            "attore": T("Ti strofini contro {bersaglio} e fai le fusa soddisfatto/a.", "You rub up against {bersaglio} and purr contentedly."),
            "osservatori": T("{attore} si strofina contro {bersaglio} e fa le fusa soddisfatto/a.", "{attore} rubs up against {bersaglio} and purrs contentedly."),
            "bersaglio": T("{attore} si strofina contro di te e fa le fusa soddisfatto/a.", "{attore} rubs up against you and purrs contentedly."),
        },
    },
    "pwn": {
        "categoria": "ostile",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("uz1 i tu0i p0t3r1 l33t x sputtanart1 da s0l0/a!!!11 omgrotflmao!!!11uno", "u uz3 ur l33t p0w3rz 2 PWN urs3lf!!!11 omgrotflmao!!!11one"),
            "osservatori": T("{attore} usa i suoi poteri leet per sputtanarsi da solo/a!!!11 che imbarazzo!!!11uno", "{attore} uses $his leet powers to PWN $himself!!!11 how embarrassing!!!11one"),
        },
        "su_bersaglio": {
            "attore": T("usi i tuoi poteri leet per sputtanare TOTALMENTE {bersaglio}!!!11 omgrotflmao!!!11uno", "you use your leet powers to TOTALLY PWN {bersaglio}!!!11 omgrotflmao!!!11one"),
            "osservatori": T("{attore} usa i suoi poteri leet per sputtanare totalmente {bersaglio}!!!11 omgrotflmao!!!11uno", "{attore} uses $his leet powers to totally PWN {bersaglio}!!!11 omgrotflmao!!!11one"),
            "bersaglio": T("{attore} usa i suoi poteri leet per sputtanarti TOTALMENTE!!!11 omgrotflmao!!!11uno", "{attore} uses $his leet powers to TOTALLY PWN you!!!11 omgrotflmao!!!11one"),
        },
    },
    "ramble": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Vai avanti a vanvera, parlando di niente in particolare.", "You ramble on and on about nothing in particular."),
            "osservatori": T("{attore} va avanti a vanvera, parlando di niente in particolare.", "{attore} rambles on and on about nothing in particular."),
        },
        "su_se_stesso": {
            "attore": T("Vaneggi piano tra te e te, sottovoce.", "You ramble to yourself quietly under your breath."),
            "osservatori": T("{attore} vaneggia piano tra se' e se', sottovoce.", "{attore} rambles to $himself quietly under $his breath."),
        },
        "su_bersaglio": {
            "attore": T("Metti {bersaglio} all'angolo e la/lo bombardi con i tuoi noiosi vaneggiamenti.", "You corner {bersaglio} and bombard $t_him with your boring ramblings."),
            "osservatori": T("{attore} mette all'angolo la povera {bersaglio} e la bombarda di vaneggiamenti senza senso.", "{attore} corners poor {bersaglio} and bombards $t_him with pointless ramblings."),
            "bersaglio": T("{attore} ti mette all'angolo e inizia a vaneggiare senza sosta...", "{attore} corners you and starts rambling on and on and on..."),
        },
    },
    "raspberry": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Tiri fuori la lingua e fai una pernacchia al mondo intero! Ecco fatto!", "You stick your tongue out and RASPBERRY the entire world! That'll show 'em!"),
            "osservatori": T("{attore} tira fuori la lingua e fa una pernacchia al mondo intero!", "{attore} sticks $his tongue out and RASPBERRIES the entire world!"),
        },
        "su_se_stesso": {
            "attore": T("Perche' disturbarsi? Finiresti solo con la saliva che ti cola giu' per il mento.", "Why bother? You'd just end up with saliva running down your chin."),
            "osservatori": T("{attore} valuta di farsi una pernacchia da solo/a, poi ci ripensa.", "{attore} considers blowing a raspberry at $himself, then thinks better of it."),
        },
        "su_bersaglio": {
            "attore": T("Tiri fuori la lingua verso {bersaglio} e le/gli fai una pernacchia!", "You stick your tongue out at {bersaglio} and RASPBERRY $t_him!"),
            "osservatori": T("{attore} tira fuori la lingua verso {bersaglio} e le/gli fa una pernacchia! Che schifo...", "{attore} sticks $his tongue out at {bersaglio} and RASPBERRIES $t_him! Ewww..."),
            "bersaglio": T("Vieni schizzato/a di saliva mentre {attore} ti fa una pernacchia! Che schifo...", "You're splattered with saliva as {attore} RASPBERRIES you! Ewww..."),
        },
    },
    "rofl": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Crolli a terra e ti rotoli, ridendo istericamente!", "You fall to the floor and roll around, laughing hysterically!"),
            "osservatori": T("{attore} crolla a terra e si rotola, ridendo istericamente!", "{attore} falls to the floor and rolls around, laughing hysterically!"),
        },
        "su_bersaglio": {
            "attore": T("Ti rotoli a terra, ridendo delle buffonate di {bersaglio}!", "You roll on the floor, laughing at {bersaglio}'s antics!"),
            "osservatori": T("{attore} si rotola a terra, ridendo delle buffonate di {bersaglio}!", "{attore} rolls on the floor, laughing at {bersaglio}'s antics!"),
            "bersaglio": T("{attore} si rotola a terra, ridendo delle tue buffonate!", "{attore} rolls on the floor, laughing at your antics!"),
        },
    },
    "roll": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Alzi gli occhi al cielo, esasperato/a.", "You roll your eyes in exasperation."),
            "osservatori": T("{attore} alza gli occhi al cielo, esasperato/a.", "{attore} rolls $his eyes in exasperation."),
        },
        "su_se_stesso": {
            "attore": T("Perche' disturbarsi? Non riusciresti comunque a vederlo.", "Why bother? You wouldn't be able to see it anyway."),
            "osservatori": T("{attore} valuta di alzare gli occhi al cielo verso se stesso/a, poi ci rinuncia.", "{attore} considers rolling $his eyes at $himself, then gives up."),
        },
        "su_bersaglio": {
            "attore": T("Alzi gli occhi al cielo, esasperato/a, verso {bersaglio}.", "You roll your eyes in exasperation at {bersaglio}."),
            "osservatori": T("{attore} alza gli occhi al cielo, esasperato/a, verso {bersaglio}.", "{attore} rolls $his eyes in exasperation at {bersaglio}."),
            "bersaglio": T("{attore} alza gli occhi al cielo verso di te, esasperato/a.", "{attore} rolls $his eyes at you in exasperation."),
        },
    },
    "rose": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Inspiri il dolce profumo della tua rosa.", "You inhale the sweet scent of your rose."),
            "osservatori": T("{attore} inspira il dolce profumo della propria rosa.", "{attore} inhales the sweet scent of $his rose."),
        },
        "su_bersaglio": {
            "attore": T("Regali una splendida rosa a {bersaglio}!", "You give a beautiful rose to {bersaglio}!"),
            "osservatori": T("{attore} regala una splendida rosa a {bersaglio}!", "{attore} gives a beautiful rose to {bersaglio}!"),
            "bersaglio": T("{attore} ti regala una splendida rosa!", "{attore} gives you a beautiful rose!"),
        },
    },
    "ruffle": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti scompigli i capelli per ottenere quella pettinatura perfetta. Molto chic!", "You ruffle your hair to get that perfect hairstyle. Very chic!"),
            "osservatori": T("{attore} si scompiglia i capelli per ottenere quella pettinatura perfetta. Molto chic!", "{attore} ruffles $his hair to get that perfect hairstyle. Very chic!"),
        },
        "su_bersaglio": {
            "attore": T("Scompigli i capelli di {bersaglio} in modo giocoso.", "You ruffle {bersaglio}'s hair playfully."),
            "osservatori": T("{attore} scompiglia i capelli di {bersaglio} in modo giocoso.", "{attore} ruffles {bersaglio}'s hair playfully."),
            "bersaglio": T("{attore} ti scompiglia i capelli in modo giocoso.", "{attore} ruffles your hair playfully."),
        },
    },
    "run": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Scappi via in preda al terrore piu' assoluto!", "You run away in utter terror!"),
            "osservatori": T("{attore} scappa via in preda al terrore piu' assoluto!", "{attore} runs away in utter terror!"),
        },
        "su_se_stesso": {
            "attore": T("Provi a scappare da te stesso/a, ma non puoi sfuggirti!", "You try to run away from yourself, but you can't escape!"),
            "osservatori": T("{attore} prova a scappare da se stesso/a, ma non riesce a sfuggirsi!", "{attore} tries to run away from $himself, but $he can't get away from $himself!"),
        },
        "su_bersaglio": {
            "attore": T("Scappi via da {bersaglio} il piu' velocemente possibile!", "You run away from {bersaglio} as fast as you can!"),
            "osservatori": T("{attore} scappa via da {bersaglio} il piu' velocemente possibile!", "{attore} runs away from {bersaglio} as fast as $he can!"),
            "bersaglio": T("{attore} scappa via da te il piu' velocemente possibile!", "{attore} runs away from you as fast as $he can!"),
        },
    },
    "scream": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Urli terrorizzato/a!", "You scream in terror!"),
            "osservatori": T("{attore} urla terrorizzato/a!", "{attore} screams in terror!"),
        },
    },
    "serenade": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Fai una serenata al mondo intero con la tua canzone!", "You serenade the entire world with your song!"),
            "osservatori": T("{attore} fa una serenata al mondo intero con la propria canzone!", "{attore} serenades the entire world with $his song!"),
        },
        "su_se_stesso": {
            "attore": T("Fai una serenata alle voci nella tua testa con la musica!", "You serenade the voices in your head with music!"),
            "osservatori": T("{attore} fa una serenata alle voci nella propria testa con la musica!", "{attore} serenades the voices in $his head with music!"),
        },
        "su_bersaglio": {
            "attore": T("Fai una serenata a {bersaglio} con una ballata romantica!", "You serenade {bersaglio} with a loving ballad!"),
            "osservatori": T("{attore} fa una serenata a {bersaglio} con una ballata romantica!", "{attore} serenades {bersaglio} with a loving ballad!"),
            "bersaglio": T("{attore} ti fa una serenata con una ballata romantica!", "{attore} serenades you with a loving ballad!"),
        },
    },
    "shake": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Scuoti la testa.", "You shake your head."),
            "osservatori": T("{attore} scuote la testa.", "{attore} shakes $his head."),
        },
        "su_se_stesso": {
            "attore": T("Scuoti la testa per far tacere le voci.", "You shake your head to silence the voices."),
            "osservatori": T("{attore} scuote la testa per far tacere le voci.", "{attore} shakes $his head to silence the voices."),
        },
        "su_bersaglio": {
            "attore": T("Scuoti la testa verso {bersaglio}.", "You shake your head at {bersaglio}."),
            "osservatori": T("{attore} scuote la testa verso {bersaglio}.", "{attore} shakes $his head at {bersaglio}."),
            "bersaglio": T("{attore} scuote la testa verso di te.", "{attore} shakes $his head at you."),
        },
    },
    "shiver": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Rabbrividisci a disagio.", "You shiver uncomfortably."),
            "osservatori": T("{attore} rabbrividisce a disagio.", "{attore} shivers uncomfortably."),
        },
        "su_se_stesso": {
            "attore": T("Rabbrividisci per i pensieri nella tua testa.", "You shiver at the thoughts in your head."),
            "osservatori": T("{attore} rabbrividisce per i propri pensieri.", "{attore} shivers at $his own thoughts."),
        },
        "su_bersaglio": {
            "attore": T("Dai un'occhiata a {bersaglio} e rabbrividisci a disagio.", "You glance at {bersaglio} and shiver uncomfortably."),
            "osservatori": T("{attore} da' un'occhiata a {bersaglio} e rabbrividisce a disagio.", "{attore} glances at {bersaglio} and shivers uncomfortably."),
            "bersaglio": T("{attore} ti guarda e rabbrividisce a disagio.", "{attore} glances at you and shivers uncomfortably."),
        },
    },
    "skip": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Saltelli in giro allegramente!", "You skip around merrily!"),
            "osservatori": T("{attore} saltella in giro allegramente!", "{attore} skips around merrily!"),
        },
        "su_se_stesso": {
            "attore": T("Saltelli in giro allegramente al ritmo della musica nella tua testa!", "You skip around merrily to the music in your head!"),
            "osservatori": T("{attore} saltella in giro allegramente al ritmo della musica nella propria testa!", "{attore} skips around merrily to the music in $his head!"),
        },
        "su_bersaglio": {
            "attore": T("Afferri la mano di {bersaglio} e saltelli in giro allegramente con lei/lui!", "You grab {bersaglio}'s hand and skip around merrily with $t_him!"),
            "osservatori": T("{attore} afferra la mano di {bersaglio} e saltella in giro allegramente con lei/lui!", "{attore} grabs {bersaglio}'s hand and skips around merrily with $t_him!"),
            "bersaglio": T("{attore} ti afferra la mano e saltella in giro allegramente con te!", "{attore} grabs your hand and skips around merrily with you!"),
        },
    },
    "slobber": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Sbavi tutto addosso a te stesso/a.", "You slobber all over yourself."),
            "osservatori": T("{attore} sbava tutto addosso a se stesso/a.", "{attore} slobbers all over $himself."),
        },
    },
    "smirk": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Sogghigni con aria complice.", "You smirk knowingly."),
            "osservatori": T("{attore} sogghigna con aria complice.", "{attore} smirks knowingly."),
        },
        "su_se_stesso": {
            "attore": T("Sogghigni per i tuoi stessi pensieri maliziosi.", "You smirk at your own naughty thoughts."),
            "osservatori": T("{attore} sogghigna per i propri pensieri maliziosi.", "{attore} smirks at $his own naughty thoughts."),
        },
        "su_bersaglio": {
            "attore": T("Sogghigni con aria complice verso {bersaglio}.", "You smirk knowingly at {bersaglio}."),
            "osservatori": T("{attore} sogghigna con aria complice verso {bersaglio}.", "{attore} smirks knowingly at {bersaglio}."),
            "bersaglio": T("{attore} ti sogghigna con aria complice.", "{attore} smirks knowingly at you."),
        },
    },
    "snap": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Schiocchi le dita! AH-HA!", "You snap your fingers! AH-HA!"),
            "osservatori": T("{attore} schiocca le dita! AH-HA!", "{attore} snaps $his fingers! AH-HA!"),
        },
        "su_se_stesso": {
            "attore": T("Scatti sull'attenti! ATTENTI!", "You snap to attention! TEN-HUT!"),
            "osservatori": T("{attore} scatta sull'attenti!", "{attore} snaps to attention!"),
        },
        "su_bersaglio": {
            "attore": T("Schiocchi le dita per attirare l'attenzione di {bersaglio}.", "You snap your fingers to get {bersaglio}'s attention."),
            "osservatori": T("{attore} schiocca le dita per attirare l'attenzione di {bersaglio}.", "{attore} snaps $his fingers to get {bersaglio}'s attention."),
            "bersaglio": T("{attore} schiocca le dita verso di te! Attenzione!", "{attore} snaps $his fingers at you! Pay attention!"),
        },
    },
    "snarl": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Ringhi con rabbia.", "You snarl angrily."),
            "osservatori": T("{attore} ringhia con rabbia.", "{attore} snarls angrily."),
        },
        "su_se_stesso": {
            "attore": T("Ringhi per la tua stessa stupidita'.", "You snarl at your own stupidity."),
            "osservatori": T("{attore} ringhia per la propria stupidita'.", "{attore} snarls at $his own stupidity."),
        },
        "su_bersaglio": {
            "attore": T("Ringhi con rabbia verso {bersaglio}.", "You snarl angrily at {bersaglio}."),
            "osservatori": T("{attore} ringhia con rabbia verso {bersaglio}.", "{attore} snarls angrily at {bersaglio}."),
            "bersaglio": T("{attore} ti ringhia contro con rabbia.", "{attore} snarls angrily at you."),
        },
    },
    "sneeze": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Starnutisci rumorosamente! ETCIU'!", "You sneeze loudly! AH-CHOO!"),
            "osservatori": T("{attore} starnutisce rumorosamente!", "{attore} sneezes loudly!"),
        },
    },
    "snicker": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ridacchi piano.", "You snicker softly."),
            "osservatori": T("{attore} ridacchia piano.", "{attore} snickers softly."),
        },
        "su_se_stesso": {
            "attore": T("Ridacchi per i tuoi stessi pensieri malvagi.", "You snicker at your own evil thoughts."),
            "osservatori": T("{attore} ridacchia per i propri pensieri malvagi.", "{attore} snickers at $his own evil thoughts."),
        },
        "su_bersaglio": {
            "attore": T("Ridacchi piano verso {bersaglio}.", "You snicker softly at {bersaglio}."),
            "osservatori": T("{attore} ridacchia piano verso {bersaglio}.", "{attore} snickers softly at {bersaglio}."),
            "bersaglio": T("{attore} ridacchia piano verso di te.", "{attore} snickers softly at you."),
        },
    },
    "sniff": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Tiri su col naso, triste.", "You sniff sadly."),
            "osservatori": T("{attore} tira su col naso, triste.", "{attore} sniffs sadly."),
        },
        "su_se_stesso": {
            "attore": T("Tiri su col naso, triste per la tua stessa incompetenza.", "You sniff sadly at your own incompetence."),
            "osservatori": T("{attore} tira su col naso, triste per la propria incompetenza.", "{attore} sniffs sadly at $his own incompetence."),
        },
        "su_bersaglio": {
            "attore": T("Tiri su col naso, rattristato/a dal modo in cui {bersaglio} ti tratta.", "You sniff sadly at the way {bersaglio} is treating you."),
            "osservatori": T("{attore} tira su col naso, rattristato/a dal modo in cui {bersaglio} lo/la tratta.", "{attore} sniffs sadly at the way {bersaglio} is treating $him."),
            "bersaglio": T("{attore} tira su col naso, rattristato/a dal modo in cui lo/la stai trattando.", "{attore} sniffs sadly at the way you're treating $him."),
        },
    },
    "snore": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Russi rumorosamente.", "You snore loudly."),
            "osservatori": T("{attore} russa rumorosamente.", "{attore} snores loudly."),
        },
    },
    "snort": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Sbuffi con aria derisoria.", "You snort derisively."),
            "osservatori": T("{attore} sbuffa con aria derisoria.", "{attore} snorts derisively."),
        },
        "su_se_stesso": {
            "attore": T("Sbuffi per la tua stessa stupidita'.", "You snort at your own stupidity."),
            "osservatori": T("{attore} sbuffa per la propria stupidita'.", "{attore} snorts at $his own stupidity."),
        },
        "su_bersaglio": {
            "attore": T("Sbuffi con aria derisoria verso {bersaglio}.", "You snort derisively at {bersaglio}."),
            "osservatori": T("{attore} sbuffa con aria derisoria verso {bersaglio}.", "{attore} snorts derisively at {bersaglio}."),
            "bersaglio": T("{attore} ti sbuffa contro con aria derisoria.", "{attore} snorts derisively at you."),
        },
    },
    "snowball": {
        "categoria": "neutro",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Evochi una palla di neve dal nulla e inizi a mangiarla. Mmmm, neve...", "You conjure a snowball from thin air and start eating it. Mmmm, snow..."),
            "osservatori": T("{attore} evoca una palla di neve dal nulla e inizia a mangiarla.", "{attore} conjures a snowball from thin air and starts to eat it."),
        },
        "su_bersaglio": {
            "attore": T("Evochi una palla di neve dal nulla e la lanci in faccia a {bersaglio}!", "You conjure a snowball from thin air and throw it in {bersaglio}'s face!"),
            "osservatori": T("{attore} evoca una palla di neve dal nulla e la lancia dritta in faccia a {bersaglio}!", "{attore} conjures a snowball from thin air and throws it right in {bersaglio}'s face!"),
            "bersaglio": T("{attore} evoca una palla di neve dal nulla e te la lancia dritta in faccia!", "{attore} conjures a snowball from thin air and throws it right in your face!"),
        },
    },
    "snuggle": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti raggomitoli al tuo posto e ti prepari a dormire.", "You snuggle into place and get ready to sleep."),
            "osservatori": T("{attore} si raggomitola al proprio posto e si prepara a dormire.", "{attore} snuggles into place and gets ready to sleep."),
        },
        "su_bersaglio": {
            "attore": T("Ti raggomitoli accanto a {bersaglio}.", "You snuggle up to {bersaglio}."),
            "osservatori": T("{attore} si raggomitola accanto a {bersaglio}.", "{attore} snuggles up to {bersaglio}."),
            "bersaglio": T("{attore} si raggomitola accanto a te.", "{attore} snuggles up to you."),
        },
    },
    "sob": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Singhiozzi miseramente.", "You sob miserably."),
            "osservatori": T("{attore} singhiozza miseramente.", "{attore} sobs miserably."),
        },
        "su_se_stesso": {
            "attore": T("Singhiozzi piano tra te e te.", "You sob quietly to yourself."),
            "osservatori": T("{attore} singhiozza piano tra se' e se'.", "{attore} sobs quietly to $himself."),
        },
        "su_bersaglio": {
            "attore": T("Singhiozzi miseramente sulla spalla di {bersaglio}.", "You sob miserably on {bersaglio}'s shoulder."),
            "osservatori": T("{attore} singhiozza miseramente sulla spalla di {bersaglio}.", "{attore} sobs miserably on {bersaglio}'s shoulder."),
            "bersaglio": T("{attore} singhiozza miseramente sulla tua spalla.", "{attore} sobs miserably on your shoulder."),
        },
    },
    "squeal": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Strilli di gioia!", "You squeal with delight!"),
            "osservatori": T("{attore} lascia andare improvvisamente uno strillo di gioia!", "{attore} lets out a sudden squeal of delight!"),
        },
        "su_bersaglio": {
            "attore": T("Guardi {bersaglio} e strilli di gioia!", "You look at {bersaglio} and squeal with delight!"),
            "osservatori": T("{attore} guarda {bersaglio} e strilla di gioia!", "{attore} looks at {bersaglio} and squeals with delight!"),
            "bersaglio": T("{attore} ti guarda e strilla di gioia!", "{attore} looks at you and squeals with delight!"),
        },
    },
    "squeeze": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Stringi affettuosamente il tuo amico immaginario. Che tristezza...", "You squeeze your imaginary friend affectionately. How sad..."),
            "osservatori": T("{attore} stringe affettuosamente il proprio amico immaginario. Che tristezza...", "{attore} squeezes $his imaginary friend affectionately. How sad..."),
        },
        "su_bersaglio": {
            "attore": T("Stringi {bersaglio} affettuosamente.", "You squeeze {bersaglio} affectionately."),
            "osservatori": T("{attore} stringe {bersaglio} affettuosamente.", "{attore} squeezes {bersaglio} affectionately."),
            "bersaglio": T("{attore} ti stringe affettuosamente.", "{attore} squeezes you affectionately."),
        },
    },
    "stagger": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Barcolli instabile per la stanza.", "You stagger unsteadily around the room."),
            "osservatori": T("{attore} barcolla instabile per la stanza.", "{attore} staggers unsteadily around the room."),
        },
        "su_bersaglio": {
            "attore": T("Provi disperatamente a barcollare verso {bersaglio}!", "You desperately try to stagger toward {bersaglio}!"),
            "osservatori": T("{attore} prova disperatamente a barcollare verso {bersaglio}!", "{attore} desperately tries to stagger toward {bersaglio}!"),
            "bersaglio": T("{attore} prova disperatamente a barcollare verso di te!", "{attore} desperately tries to stagger toward you!"),
        },
    },
    "stare": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Fissi il cielo con sguardo assente.", "You stare blankly up at the sky."),
            "osservatori": T("{attore} fissa il cielo con sguardo assente.", "{attore} stares blankly up at the sky."),
        },
        "su_se_stesso": {
            "attore": T("Ti fissi sognante. Stai bene!", "You stare at yourself dreamily. Looking good!"),
            "osservatori": T("{attore} si fissa sognante.", "{attore} stares at $himself dreamily."),
        },
        "su_bersaglio": {
            "attore": T("Fissi {bersaglio} sognante, completamente perso/a nei suoi occhi.", "You stare at {bersaglio} dreamily, completely lost in $t_his eyes."),
            "osservatori": T("{attore} fissa {bersaglio} sognante.", "{attore} stares at {bersaglio} dreamily."),
            "bersaglio": T("{attore} ti fissa sognante, completamente perso/a nei tuoi occhi.", "{attore} stares at you dreamily, completely lost in your eyes."),
        },
    },
    "stretch": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Inarchi la schiena e allunghi braccia e gambe con voluttuoso piacere. Ahhhh!", "You arch your back and stretch out your arms and legs luxuriously. Ahhhh!"),
            "osservatori": T("{attore} inarca la schiena e allunga braccia e gambe con voluttuoso piacere.", "{attore} arches $his back and stretches $his arms and legs luxuriously."),
        },
    },
    "strut": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Sfoggi tutto te stesso/a con orgoglio! Oh yeah! Fatti valere!", "You strut your stuff proudly! Oh, yeah! Work it!"),
            "osservatori": T("{attore} sfoggia se stesso/a con orgoglio.", "{attore} struts $his stuff proudly."),
        },
        "su_se_stesso": {
            "attore": T("Sfoggi te stesso/a davanti a uno specchio. Stai bene!", "You strut your stuff in front of a mirror. Looking good!"),
            "osservatori": T("{attore} sfoggia se stesso/a davanti a uno specchio. Che tristezza...", "{attore} struts $his stuff in front of a mirror. How sad..."),
        },
        "su_bersaglio": {
            "attore": T("Sfoggi te stesso/a proprio davanti a {bersaglio}. Impressionante!", "You strut your stuff right in front of {bersaglio}. Impressive!"),
            "osservatori": T("{attore} sfoggia se stesso/a proprio davanti a {bersaglio}.", "{attore} struts $his stuff right in front of {bersaglio}."),
            "bersaglio": T("{attore} sfoggia se stesso/a proprio davanti a te.", "{attore} struts $his stuff right in front of you."),
        },
    },
    "sulk": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Fai il broncio nell'angolo.", "You sulk in the corner."),
            "osservatori": T("{attore} fa il broncio nell'angolo.", "{attore} sulks in the corner."),
        },
    },
    "swoon": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti senti mancare in un'estasi assoluta.", "You swoon in absolute ecstasy."),
            "osservatori": T("{attore} si sente mancare in un'estasi assoluta.", "{attore} swoons in absolute ecstasy."),
        },
        "su_bersaglio": {
            "attore": T("Guardi {bersaglio} e ti senti mancare dall'estasi.", "You look at {bersaglio} and swoon in ecstasy."),
            "osservatori": T("{attore} guarda {bersaglio} e si sente mancare dall'estasi.", "{attore} looks at {bersaglio} and swoons in ecstasy."),
            "bersaglio": T("{attore} ti guarda e si sente mancare dall'estasi.", "{attore} looks at you and swoons in ecstasy."),
        },
    },
    "tackle": {
        "categoria": "amichevole",
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Non puoi placcare te stesso/a!", "You can't tackle yourself!"),
            "osservatori": T("{attore} si rende conto che non puo' placcare se stesso/a.", "{attore} realizes that $he can't tackle $himself."),
        },
        "su_bersaglio": {
            "attore": T("Placchi {bersaglio} in modo giocoso!", "You tackle {bersaglio} playfully!"),
            "osservatori": T("{attore} placca {bersaglio} in modo giocoso!", "{attore} playfully tackles {bersaglio}!"),
            "bersaglio": T("{attore} ti placca a terra in modo giocoso!", "{attore} brings you down in a playful tackle!"),
        },
    },
    "tag": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Ti guardi intorno in cerca di qualcuno con cui giocare ad acchiapparello.", "You look around for someone to play a game of Tag with."),
            "osservatori": T("{attore} si guarda intorno in cerca di qualcuno con cui giocare ad acchiapparello.", "{attore} looks around for someone to play a game of Tag with."),
        },
        "su_se_stesso": {
            "attore": T("Ovviamente confuso/a dalle regole del gioco, tocchi semplicemente te stesso/a.", "Obviously confused by the rules of the game, you simply tag yourself."),
            "osservatori": T("Ovviamente confuso/a dalle regole del gioco, {attore} tocca semplicemente se stesso/a.", "Obviously confused by the rules of the game, {attore} simply tags $himself."),
        },
        "su_bersaglio": {
            "attore": T("Ti tuffi fuori dall'ombra e TOCCHI {bersaglio}! {bersaglio} e' IT!", "You dive from the shadows and TAG {bersaglio}! {bersaglio} is IT!"),
            "osservatori": T("{attore} si tuffa fuori dall'ombra e TOCCA {bersaglio}. {bersaglio} E' IT!", "{attore} dives from the shadows and TAGS {bersaglio}. {bersaglio} IS IT!"),
            "bersaglio": T("{attore} si tuffa fuori dall'ombra e ti TOCCA! Sei TU l'IT!", "{attore} dives from the shadows and TAGS you! YOU are IT!"),
        },
    },
    "tap": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Batti il piede con impazienza.", "You tap your foot impatiently."),
            "osservatori": T("{attore} batte il piede con impazienza.", "{attore} taps $his foot impatiently."),
        },
        "su_se_stesso": {
            "attore": T("Ti batti la fronte per far tacere le voci nella tua testa.", "You tap your forehead to silence the voices in your head."),
            "osservatori": T("{attore} si batte la fronte per far tacere le voci nella propria testa.", "{attore} taps $his forehead to silence the voices in $his head."),
        },
        "su_bersaglio": {
            "attore": T("Dai un colpetto sulla spalla a {bersaglio}.", "You tap {bersaglio} on the shoulder."),
            "osservatori": T("{attore} da' un colpetto sulla spalla a {bersaglio}.", "{attore} taps {bersaglio} on the shoulder."),
            "bersaglio": T("{attore} ti da' un colpetto sulla spalla.", "{attore} taps you on the shoulder."),
        },
    },
    "threaten": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Alzi il pugno e minacci IL MONDO INTERO!", "You raise your fist and threaten THE WHOLE WORLD!"),
            "osservatori": T("{attore} alza il pugno e minaccia IL MONDO INTERO!", "{attore} raises $his fist and threatens THE WHOLE WORLD!"),
        },
        "su_se_stesso": {
            "attore": T("Minacci le voci nella tua testa per farle tacere!", "You threaten the voices in your head to shut them up!"),
            "osservatori": T("{attore} minaccia con rabbia le voci nella propria testa!", "{attore} angrily threatens the voices in $his head!"),
        },
        "su_bersaglio": {
            "attore": T("Alzi il pugno e minacci {bersaglio}!", "You raise your fist and threaten {bersaglio}!"),
            "osservatori": T("{attore} alza il pugno e minaccia {bersaglio}!", "{attore} raises $his fist and threatens {bersaglio}!"),
            "bersaglio": T("{attore} alza il pugno e minaccia TE!", "{attore} raises $his fist and threatens YOU!"),
        },
    },
    "tip": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Ti tocchi galantemente il cappello.", "You tip your hat gallantly."),
            "osservatori": T("{attore} si tocca galantemente il cappello.", "{attore} gallantly tips $his hat."),
        },
        "su_bersaglio": {
            "attore": T("Ti tocchi il cappello verso {bersaglio}.", "You tip your hat to {bersaglio}."),
            "osservatori": T("{attore} si tocca galantemente il cappello verso {bersaglio}.", "{attore} gallantly tips $his hat to {bersaglio}."),
            "bersaglio": T("{attore} si tocca galantemente il cappello verso di te.", "{attore} gallantly tips $his hat to you."),
        },
    },
    "twiddle": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Gira i pollici pazientemente.", "You twiddle your thumbs patiently."),
            "osservatori": T("{attore} gira i pollici pazientemente.", "{attore} twiddles $his thumbs patiently."),
        },
    },
    "type": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Alzi le mani al cielo, disgustato/a dalle tue pessime doti di battitura! AARGH!", "You throw your hands in the air, disgusted by your lousy typing skills! AARGH!"),
            "osservatori": T("{attore} alza le mani al cielo, disgustato/a dalle proprie pessime doti di battitura! AARGH!", "{attore} throws $his hands in the air, disgusted by $his lousy typing skills! AARGH!"),
        },
    },
    "whine": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti lamenti in modo patetico come una bambina viziata. UAAAAAAA!", "You whine pathetically like a spoiled little girl. WAAAAAAA!"),
            "osservatori": T("{attore} si lamenta in modo patetico come una bambina viziata. UAAAAAAA!", "{attore} whines pathetically like a spoiled little girl. WAAAAAAA!"),
        },
        "su_se_stesso": {
            "attore": T("Ti lamenti in modo patetico con te stesso/a. Finalmente! Qualcuno che ti ascolta!", "You whine pathetically to yourself. Finally! Someone who will listen to you!"),
            "osservatori": T("{attore} si lamenta in modo patetico con se stesso/a. Meglio che lamentarsi con te!", "{attore} whines pathetically to $himself. Better than whining to YOU!"),
        },
        "su_bersaglio": {
            "attore": T("Ti lamenti in modo patetico con {bersaglio}, sperando che possa sistemare le cose.", "You whine pathetically to {bersaglio}, hoping $t_he can make things better."),
            "osservatori": T("{attore} si lamenta in modo patetico con {bersaglio}.", "{attore} whines pathetically to {bersaglio}."),
            "bersaglio": T("{attore} si lamenta in modo patetico con te, apparentemente convinto/a che tu ci tenga davvero.", "{attore} whines pathetically to you, apparently convinced that you actually care."),
        },
    },
    "whistle": {
        "categoria": "amichevole",
        "senza_bersaglio": {
            "attore": T("Fischi con approvazione.", "You whistle appreciatively."),
            "osservatori": T("{attore} fischia con approvazione.", "{attore} whistles appreciatively."),
        },
        "su_se_stesso": {
            "attore": T("Fischietti una piccola melodia tra te e te.", "You whistle a little tune to yourself."),
            "osservatori": T("{attore} fischietta una piccola melodia tra se' e se'.", "{attore} whistles a little tune to $himself."),
        },
        "su_bersaglio": {
            "attore": T("Fischi alla vista di {bersaglio}!", "You whistle at the sight of {bersaglio}!"),
            "osservatori": T("{attore} fischia alla vista di {bersaglio}!", "{attore} whistles at the sight of {bersaglio}!"),
            "bersaglio": T("{attore} fischia alla vista di te!", "{attore} whistles at the sight of you!"),
        },
    },
    "wince": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Trasalisci d'agonia.", "You wince in agony."),
            "osservatori": T("{attore} trasalisce d'agonia.", "{attore} winces in agony."),
        },
    },
    "wonder": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti guardi intorno e ti chiedi cosa diavolo stia succedendo.", "You look around and wonder what the hell is going on."),
            "osservatori": T("{attore} si guarda intorno e si chiede cosa diavolo stia succedendo.", "{attore} looks around and wonders what the hell is going on."),
        },
        "su_se_stesso": {
            "attore": T("Inizi a chiederti cosa diavolo tu stia facendo qui.", "You start wondering what the hell you're doing here."),
            "osservatori": T("{attore} inizia a chiedersi quale sia il proprio posto nell'universo.", "{attore} starts wondering about $his place in the universe."),
        },
        "su_bersaglio": {
            "attore": T("Guardi {bersaglio} e ti chiedi cosa diavolo stia dicendo.", "You look at {bersaglio} and wonder what the hell $t_he is talking about."),
            "osservatori": T("{attore} guarda {bersaglio} con aria interrogativa.", "{attore} looks at {bersaglio} quizzically."),
            "bersaglio": T("{attore} ti guarda con aria interrogativa, chiedendosi cosa diavolo tu stia dicendo.", "{attore} looks at you quizzically, wondering what the hell you're talking about."),
        },
    },
    "worry": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Ti preoccupi per quello che sta per succedere.", "You worry about what's going to happen."),
            "osservatori": T("Un'espressione preoccupata attraversa improvvisamente il volto di {attore}. Cosa potrebbe esserci che non va?", "A troubled look suddenly crosses {attore}'s face. What could be wrong?"),
        },
        "su_se_stesso": {
            "attore": T("Ti preoccupi per quello che sta per succedere.", "You worry about what's going to happen."),
            "osservatori": T("Un'espressione preoccupata attraversa improvvisamente il volto di {attore}. Cosa potrebbe esserci che non va?", "A troubled look suddenly crosses {attore}'s face. What could be wrong?"),
        },
        "su_bersaglio": {
            "attore": T("Guardi {bersaglio} con aria preoccupata.", "You look at {bersaglio} worriedly."),
            "osservatori": T("{attore} guarda {bersaglio} con sguardo preoccupato.", "{attore} looks at {bersaglio} with a troubled gaze."),
            "bersaglio": T("{attore} ti guarda con aria preoccupata.", "{attore} looks at you worriedly."),
        },
    },
    "yae": {
        "categoria": "ostile",
        "senza_bersaglio": {
            "attore": T("Sospiri, gravato/a dall'ennesimo idiota di turno.", "You sigh, burdened with Yet Another Eeediot."),
            "osservatori": T("{attore} sospira, gravato/a dall'ennesimo idiota di turno.", "{attore} sighs, burdened with Yet Another Eeediot."),
        },
        "su_se_stesso": {
            "attore": T("Gemi, improvvisamente consapevole di essere tu stesso/a l'ennesimo idiota di turno.", "You groan, suddenly aware that YOU are Yet Another Eeediot."),
            "osservatori": T("{attore} geme, rendendosi conto di essere l'ennesimo idiota di turno.", "{attore} groans as $he realizes that $he is Yet Another Eeediot."),
        },
        "su_bersaglio": {
            "attore": T("Sospiri, frustrato/a dal fatto che {bersaglio} sia l'ennesimo idiota di turno.", "You sigh, frustrated that {bersaglio} is Yet Another Eeediot."),
            "osservatori": T("{attore} sospira, frustrato/a dal fatto che {bersaglio} sia l'ennesimo idiota di turno.", "{attore} sighs, frustrated that {bersaglio} is Yet Another Eeediot."),
            "bersaglio": T("{attore} sospira, frustrato/a dal fatto che tu sia l'ennesimo idiota di turno.", "{attore} sighs, frustrated that you are Yet Another Eeediot."),
        },
    },
    "yawn": {
        "categoria": "neutro",
        "senza_bersaglio": {
            "attore": T("Sbadigli.", "You yawn."),
            "osservatori": T("{attore} sbadiglia.", "{attore} yawns."),
        },
    },

    # --- Quarta tornata: categoria "sessuale" (19 voci, KISS gia' fatto in
    # Fase G/corretto in Fase J). Confermato dalla fonte che restano PG-13:
    # "Sexual socials do not include any graphic or explicitly obscene
    # content" - qui tradotti mantenendo lo stesso registro allusivo ma
    # non esplicito dell'originale. Tutti con "vietato_newbie": True.
    "caress": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti accarezzi teneramente... da solo/a?!", "You tenderly caress... yourself?!"),
            "osservatori": T("Le mani di {attore} si muovono nervose in cerca di qualcuno da accarezzare, poi si accarezza teneramente... da solo/a?!", "{attore}'s hands reach out nervously for someone to caress, then $he tenderly caresses... $himself?!"),
        },
        "su_bersaglio": {
            "attore": T("Accarezzi teneramente {bersaglio}.", "You tenderly caress {bersaglio}."),
            "osservatori": T("{attore} accarezza teneramente {bersaglio}.", "{attore} tenderly caresses {bersaglio}."),
            "bersaglio": T("{attore} accarezza teneramente il tuo corpo.", "{attore} tenderly caresses your body."),
        },
    },
    "fondle": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti palpeggi affettuosamente... da solo/a?! Nessuno vuole vederlo!", "You fondly fondle... yourself?! Nobody wants to see that!"),
            "osservatori": T("{attore} si palpeggia... da solo/a?! Che schifo...", "{attore} fondles... $himself?! Ewwww..."),
        },
        "su_bersaglio": {
            "attore": T("Allunghi le mani e palpeggi affettuosamente {bersaglio}!", "You reach out and fondly fondle {bersaglio}!"),
            "osservatori": T("{attore} allunga le mani e palpeggia affettuosamente {bersaglio}!", "{attore} reaches out and fondly fondles {bersaglio}!"),
            "bersaglio": T("{attore} allunga le mani e ti palpeggia affettuosamente! CIAO!", "{attore} reaches out and fondly fondles you! HELLO!"),
        },
    },
    "french": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Baci appassionatamente il dorso della tua stessa mano. Che tristezza...", "You passionately kiss the back of your own hand. How sad..."),
            "osservatori": T("{attore} bacia appassionatamente il dorso della propria mano. Che tristezza...", "{attore} passionately kisses the back of $his own hand. How sad..."),
        },
        "su_bersaglio": {
            "attore": T("Dai a {bersaglio} un bacio lungo, profondo e appassionato che sembra durare un'eternita'!", "You give {bersaglio} a long, deep, passionate kiss that seems to last forever!"),
            "osservatori": T("{attore} da' a {bersaglio} un bacio lungo e appassionato!", "{attore} gives {bersaglio} a long and passionate kiss!"),
            "bersaglio": T("{attore} ti da' un bacio lungo, profondo e appassionato che sembra durare un'eternita'!", "{attore} gives you a long, deep, passionate kiss that seems to last forever!"),
        },
    },
    "grope": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Non hai nessuno da palpare all'infuori di te stesso/a. Che tristezza...", "You have nobody to grope but yourself. How sad..."),
            "osservatori": T("{attore} non ha nessuno da palpare all'infuori di se stesso/a. Che tristezza...", "{attore} has nobody to grope but $himself. How sad..."),
        },
        "su_bersaglio": {
            "attore": T("Palpi il corpo di {bersaglio} con desiderio!", "You grope {bersaglio}'s body lustily!"),
            "osservatori": T("{attore} palpa il corpo di {bersaglio} con desiderio!", "{attore} gropes {bersaglio}'s body lustily!"),
            "bersaglio": T("{attore} palpa il tuo corpo con desiderio!", "{attore} gropes your body lustily!"),
        },
    },
    "lick": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "senza_bersaglio": {
            "attore": T("Ti lecchi le labbra e sorridi affamato/a.", "You lick your lips and smile hungrily."),
            "osservatori": T("{attore} si lecca le labbra e sorride affamato/a.", "{attore} licks $his lips and smiles hungrily."),
        },
        "su_se_stesso": {
            "attore": T("Ti lecchi... da solo/a?!", "You lick... yourself?!"),
            "osservatori": T("{attore} si lecca... da solo/a?!", "{attore} licks... $himself?!"),
        },
        "su_bersaglio": {
            "attore": T("Lecchi {bersaglio} in modo provocante.", "You lick {bersaglio} teasingly."),
            "osservatori": T("{attore} lecca {bersaglio} in modo provocante.", "{attore} licks {bersaglio} teasingly."),
            "bersaglio": T("{attore} ti lecca in modo provocante.", "{attore} licks you teasingly."),
        },
    },
    "love": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "senza_bersaglio": {
            "attore": T("Dichiari il tuo amore per il mondo intero!", "You profess your love for the whole world!"),
            "osservatori": T("{attore} dichiara il proprio amore per il mondo intero!", "{attore} professes $his love for the whole world!"),
        },
        "su_se_stesso": {
            "attore": T("Dichiari il tuo amore eterno per... te stesso/a?!", "You profess your undying love for... yourself?!"),
            "osservatori": T("{attore} dichiara il proprio amore eterno per... se stesso/a?!", "{attore} professes $his undying love for... $himself?!"),
        },
        "su_bersaglio": {
            "attore": T("Proclami il tuo amore eterno per {bersaglio}!", "You proclaim your undying love for {bersaglio}!"),
            "osservatori": T("{attore} proclama il proprio amore eterno per {bersaglio}!", "{attore} proclaims $his undying love for {bersaglio}!"),
            "bersaglio": T("{attore} proclama il proprio amore eterno per TE!", "{attore} proclaims $his undying love for YOU!"),
        },
    },
    "lust": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "senza_bersaglio": {
            "attore": T("Sei di umore molto lussurioso oggi.", "You're in a very lusty mood today."),
            "osservatori": T("{attore} sembra essere di umore molto lussurioso oggi.", "{attore} appears to be in a very lusty mood today."),
        },
        "su_se_stesso": {
            "attore": T("Desideri il tuo stesso corpo?! Che tristezza...", "You lust after your own body?! How sad..."),
            "osservatori": T("{attore} desidera il proprio corpo. Che pena...", "{attore} lusts after $his own body. How pathetic..."),
        },
        "su_bersaglio": {
            "attore": T("Desideri con passione lo squisito corpo di {bersaglio}!", "You lust passionately after {bersaglio}'s delectable body!"),
            "osservatori": T("{attore} desidera il corpo di {bersaglio}.", "{attore} lusts after {bersaglio}'s body."),
            "bersaglio": T("{attore} desidera con passione il tuo squisito corpo! WOW!", "{attore} lusts passionately after your delectable body! WOW!"),
        },
    },
    "moan": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "senza_bersaglio": {
            "attore": T("Gemi piano.", "You moan softly."),
            "osservatori": T("{attore} geme piano.", "{attore} moans softly."),
        },
        "su_se_stesso": {
            "attore": T("Gemi tristemente per la scelta dei tuoi vestiti. Che pessimo completo!", "You moan sadly at your choice of clothes. What a terrible outfit!"),
            "osservatori": T("{attore} geme tristemente per la scelta dei propri vestiti. E con buona ragione...", "{attore} moans sadly at $his choice of clothes. And with good reason, too..."),
        },
        "su_bersaglio": {
            "attore": T("Gemi piano nell'orecchio di {bersaglio}.", "You moan softly in {bersaglio}'s ear."),
            "osservatori": T("{attore} geme piano nell'orecchio di {bersaglio}.", "{attore} moans softly in {bersaglio}'s ear."),
            "bersaglio": T("{attore} geme piano nel tuo orecchio.", "{attore} moans softly in your ear."),
        },
    },
    "nibble": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Provi invano a mordicchiarti il tuo stesso orecchio e senti un forte *CRAC!* nel collo. Uh-oh...", "You try vainly to nibble on your own ear and hear a loud *CRACK!* in your neck. Uh-oh..."),
            "osservatori": T("{attore} prova invano a mordicchiarsi il proprio orecchio e quasi si incrina il collo.", "{attore} tries vainly to nibble on $his own ear and almost cracks $his neck."),
        },
        "su_bersaglio": {
            "attore": T("Mordicchi delicatamente l'orecchio di {bersaglio}.", "You nibble gently on {bersaglio}'s ear."),
            "osservatori": T("{attore} mordicchia delicatamente l'orecchio di {bersaglio}.", "{attore} nibbles gently on {bersaglio}'s ear."),
            "bersaglio": T("{attore} ti mordicchia delicatamente l'orecchio.", "{attore} nibbles gently on your ear."),
        },
    },
    "nuzzle": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Non puoi strofinare il naso sul tuo stesso collo, per quanto tu ci provi.", "You can't nuzzle your own neck, no matter how hard you try."),
            "osservatori": T("{attore} prova invano a strofinare il naso sul proprio collo.", "{attore} tries vainly to nuzzle $his own neck."),
        },
        "su_bersaglio": {
            "attore": T("Strofini dolcemente il naso sul collo di {bersaglio}.", "You softly nuzzle {bersaglio}'s neck."),
            "osservatori": T("{attore} strofina dolcemente il naso sul collo di {bersaglio}.", "{attore} softly nuzzles {bersaglio}'s neck."),
            "bersaglio": T("{attore} strofina dolcemente il naso sul tuo collo.", "{attore} softly nuzzles your neck."),
        },
    },
    "pant": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "senza_bersaglio": {
            "attore": T("Ansimi per lo sfinimento.", "You pant from exhaustion."),
            "osservatori": T("{attore} ansima pesantemente per lo sfinimento.", "{attore} pants heavily from exhaustion."),
        },
        "su_bersaglio": {
            "attore": T("Dai un'occhiata a {bersaglio} e inizi ad ansimare con desiderio.", "You take one look at {bersaglio} and start to pant lustily."),
            "osservatori": T("{attore} da' un'occhiata a {bersaglio} e inizia ad ansimare con desiderio.", "{attore} takes one look at {bersaglio} and starts to pant lustily."),
            "bersaglio": T("{attore} ti guarda e inizia ad ansimare con desiderio.", "{attore} takes one look at you and starts to pant lustily."),
        },
    },
    "rub": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "senza_bersaglio": {
            "attore": T("Ti sfreghi le mani in avida attesa.", "You rub your hands together in greedy anticipation."),
            "osservatori": T("{attore} si sfrega le mani in avida attesa.", "{attore} rubs $his hands together in greedy anticipation."),
        },
        "su_se_stesso": {
            "attore": T("Ti sfiori lentamente il corpo con le mani.", "You run your hands slowly along your body."),
            "osservatori": T("{attore} si sfiora lentamente il corpo con le mani.", "{attore} runs $his hands slowly along $his body."),
        },
        "su_bersaglio": {
            "attore": T("Regali a {bersaglio} un lungo e sensuale massaggio su tutto il corpo.", "You give {bersaglio} a long, sensual rubdown all over $t_his body."),
            "osservatori": T("{attore} regala a {bersaglio} un lungo e sensuale massaggio.", "{attore} gives {bersaglio} a long, sensual rubdown."),
            "bersaglio": T("{attore} ti regala un lungo e sensuale massaggio, facendo scorrere le mani su tutto il tuo corpo.", "{attore} gives you a long, sensual rubdown, running $his hands all over your body."),
        },
    },
    "spank": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti dai una sculacciata per essere stato/a birichino/a!", "You spank yourself for being naughty!"),
            "osservatori": T("{attore} si da' una sculacciata per essere stato/a birichino/a!", "{attore} spanks $himself for being naughty!"),
        },
        "su_bersaglio": {
            "attore": T("Sculacci {bersaglio} in modo giocoso!", "You spank {bersaglio} playfully!"),
            "osservatori": T("{attore} sculaccia {bersaglio} in modo giocoso!", "{attore} spanks {bersaglio} playfully!"),
            "bersaglio": T("{attore} ti sculaccia in modo giocoso! OUCH!", "{attore} spanks you playfully! OUCH!"),
        },
    },
    "strip": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "senza_bersaglio": {
            "attore": T("Inizi un lento e sensuale spogliarello per tutti...", "You begin a slow, sensual strip-tease act for everyone..."),
            "osservatori": T("{attore} inizia un lento e sensuale spogliarello per tutti...", "{attore} begins a slow, sensual strip-tease act for everyone..."),
        },
        "su_se_stesso": {
            "attore": T("Inizi un lento e sensuale spogliarello per tutti...", "You begin a slow, sensual strip-tease act for everyone..."),
            "osservatori": T("{attore} inizia un lento e sensuale spogliarello per tutti...", "{attore} begins a slow, sensual strip-tease act for everyone..."),
        },
        "su_bersaglio": {
            "attore": T("Fai scorrere le mani sul corpo di {bersaglio}, spogliandola/o lentamente...", "You run your hands over {bersaglio}'s body, slowly stripping off $t_his clothes..."),
            "osservatori": T("{attore} inizia a spogliare lentamente {bersaglio}...", "{attore} begins to slowly strip off {bersaglio}'s clothes..."),
            "bersaglio": T("{attore} fa scorrere le mani sul tuo corpo, spogliandoti lentamente...", "{attore} runs $his hands over your body, slowly stripping off your clothes..."),
        },
    },
    "stroke": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Farai piangere gli angeli!", "You'll make the angels cry!"),
            "osservatori": T("{attore} fa qualcosa che farebbe piangere gli angeli.", "{attore} does something that would make the angels cry."),
        },
        "su_bersaglio": {
            "attore": T("Accarezzi dolcemente l'interno coscia di {bersaglio}.", "You softly stroke {bersaglio}'s inner thigh."),
            "osservatori": T("{attore} accarezza dolcemente l'interno coscia di {bersaglio}.", "{attore} softly strokes {bersaglio}'s inner thigh."),
            "bersaglio": T("{attore} ti accarezza dolcemente l'interno coscia.", "{attore} softly strokes your inner thigh."),
        },
    },
    "tease": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Ti sfiori il corpo con una grande piuma rosa.", "You tease your own body with a large pink feather."),
            "osservatori": T("{attore} si sfiora il corpo con una grande piuma rosa.", "{attore} teases $his own body with a large pink feather."),
        },
        "su_bersaglio": {
            "attore": T("Sogghigni con malizia e sfiori {bersaglio} con una grande piuma rosa.", "You grin wickedly and tease {bersaglio} with a large pink feather."),
            "osservatori": T("{attore} sogghigna con malizia e sfiora {bersaglio} con una grande piuma rosa.", "{attore} grins wickedly and teases {bersaglio} with a large pink feather."),
            "bersaglio": T("{attore} sogghigna con malizia e ti sfiora il corpo con una grande piuma rosa.", "{attore} grins wickedly and teases your body with a large pink feather."),
        },
    },
    "tongue": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "richiede_bersaglio": True,
        "su_se_stesso": {
            "attore": T("Avvolgi la lingua intorno... a te stesso/a?!", "You wrap your tongue around... yourself?!"),
            "osservatori": T("{attore} avvolge la lingua intorno... a se stesso/a?!", "{attore} wraps $his tongue around... $himself?!"),
        },
        "su_bersaglio": {
            "attore": T("Avvolgi la lingua intorno a {bersaglio} e la fai scivolare su tutto il suo corpo...", "You wrap your tongue around {bersaglio} and slide it all over $t_his body..."),
            "osservatori": T("{attore} fa scivolare la lingua sul corpo di {bersaglio}...", "{attore} slides $his tongue over {bersaglio}'s body..."),
            "bersaglio": T("{attore} avvolge la lingua intorno a te e la fa scivolare su tutto il tuo corpo...", "{attore} wraps $his tongue around you and slides it all over your body..."),
        },
    },
    "undress": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "senza_bersaglio": {
            "attore": T("Inizi a toglierti i vestiti. Brrrr, che freddo!", "You start removing your clothes. Brrrr, it's chilly!"),
            "osservatori": T("{attore} sogghigna maliziosamente e inizia a togliersi i vestiti.", "{attore} grins mischievously and starts removing $his clothes."),
        },
        "su_se_stesso": {
            "attore": T("E' piu' divertente spogliare qualcun altro.", "It's more fun to undress someone else."),
            "osservatori": T("{attore} valuta di spogliarsi da solo/a, poi ci ripensa: e' piu' divertente farlo a qualcun altro.", "{attore} considers undressing $himself, then thinks better of it: it's more fun to do it to someone else."),
        },
        "su_bersaglio": {
            "attore": T("Guardi {bersaglio} e la/lo spogli lentamente con gli occhi... mmmmm...", "You gaze at {bersaglio} and slowly undress $t_him with your eyes... mmmmm..."),
            "osservatori": T("{attore} guarda {bersaglio} e la/lo spoglia lentamente con gli occhi.", "{attore} gazes at {bersaglio} and slowly undresses $t_him with $his eyes."),
            "bersaglio": T("Ti senti leggermente esposto/a mentre {attore} ti fissa con desiderio, spogliandoti lentamente con gli occhi...", "You feel slightly exposed as {attore} stares at you longingly, slowly undressing you with $his eyes..."),
        },
    },
    "wiggle": {
        "categoria": "sessuale",
        "vietato_newbie": True,
        "senza_bersaglio": {
            "attore": T("Dimeni il fondoschiena in modo giocoso.", "You wiggle your bottom playfully."),
            "osservatori": T("{attore} dimena il fondoschiena in modo giocoso.", "{attore} wiggles $his bottom playfully."),
        },
        "su_bersaglio": {
            "attore": T("Dimeni il fondoschiena in modo giocoso verso {bersaglio}!", "You playfully wiggle your bottom at {bersaglio}!"),
            "osservatori": T("{attore} dimena il fondoschiena in modo giocoso verso {bersaglio}!", "{attore} playfully wiggles $his bottom at {bersaglio}!"),
            "bersaglio": T("{attore} dimena il fondoschiena in modo giocoso verso di te!", "{attore} playfully wiggles $his bottom at you!"),
        },
    },
}


def _genere(personaggio):
    try:
        return getattr(personaggio.db, "genere", "m") or "m"
    except Exception:
        return "m"


def pronomi(personaggio):
    """Il riflessivo per il segnaposto {rif}, bilingue.

    Tutti i testi italiani lo usano nella forma "{rif} stesso/a": qui
    l'italiano e' quindi solo "se" (prima, con "se stesso", usciva
    "se stesso stesso/a"). In inglese e' "himself"/"herself"."""
    return T("se", "herself" if _genere(personaggio) == "f" else "himself")


# Pronomi di genere dell'inglese: l'italiano li evita con le barre
# ("stesso/a", "strangolarlo/a"), l'inglese no. I testi inglesi di SOCIALS
# usano questi segni, sostituiti qui secondo il genere (db.genere) di chi
# agisce ($he, $him, $his, $himself) e del bersaglio ($t_...). L'ordine
# conta: le forme lunghe prima di quelle che ne sono l'inizio.
_SEGNI_GENERE = ("himself", "him", "his", "he")
_PRONOMI_EN = {
    "m": {"himself": "himself", "him": "him", "his": "his", "he": "he"},
    "f": {"himself": "herself", "him": "her", "his": "her", "he": "she"},
}


def _con_pronomi(testo, attore, bersaglio=None):
    """Sostituisce i segni di genere nella versione inglese di un testo
    (in quella italiana non ci sono: la sostituzione non fa nulla)."""
    for prefisso, chi in (("$t_", bersaglio), ("$", attore)):
        tabella = _PRONOMI_EN.get(_genere(chi) if chi is not None else "m", _PRONOMI_EN["m"])
        for segno in _SEGNI_GENERE:
            testo = testo.replace(prefisso + segno, tabella[segno])
    return testo


def esegui_social(attore, social_id, bersaglio=None):
    """Esegue un social: manda i messaggi giusti ad attore/osservatori/
    bersaglio. Ritorna (ok: bool, messaggio_errore: str|None).

    I testi sono T() bilingui e restano tali fino all'invio: ogni
    destinatario (chi agisce, il bersaglio, ciascun osservatore in
    msg_contents) li legge nella propria lingua."""
    dati = SOCIALS.get(social_id)
    if not dati:
        return False, T("Social sconosciuto.", "Unknown social.")

    rif = pronomi(attore)
    stanza = attore.location

    nome_comando = social_id.upper()

    def rendi(testo, **valori):
        return _con_pronomi(testo.format(attore=N(attore), rif=rif, **valori), attore, bersaglio)

    if bersaglio is None:
        if dati.get("richiede_bersaglio"):
            return False, T("Chi vuoi bersagliare con {comando}?",
                            "Who do you want to {comando}?").format(comando=nome_comando)
        sezione = dati.get("senza_bersaglio")
        if not sezione:
            return False, T("{comando} richiede un bersaglio.",
                            "{comando} needs a target.").format(comando=nome_comando)
        attore.msg(rendi(sezione["attore"]))
        if stanza:
            stanza.msg_contents(rendi(sezione["osservatori"]), exclude=attore)
        return True, None

    if bersaglio == attore:
        sezione = dati.get("su_se_stesso")
        if not sezione:
            return False, T("Non puoi usare {comando} su te stesso/a.",
                            "You can't {comando} yourself.").format(comando=nome_comando)
        attore.msg(rendi(sezione["attore"]))
        if stanza:
            stanza.msg_contents(rendi(sezione["osservatori"]), exclude=attore)
        return True, None

    sezione = dati.get("su_bersaglio")
    if not sezione:
        return False, T("Non puoi usare {comando} su qualcun altro.",
                        "You can't {comando} someone else.").format(comando=nome_comando)
    attore.msg(rendi(sezione["attore"], bersaglio=N(bersaglio)))
    bersaglio.msg(rendi(sezione["bersaglio"], bersaglio=N(bersaglio)))
    if stanza:
        stanza.msg_contents(
            rendi(sezione["osservatori"], bersaglio=N(bersaglio)),
            exclude=[attore, bersaglio],
        )
    return True, None
