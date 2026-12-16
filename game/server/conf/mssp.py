"""

MSSP (Mud Server Status Protocol) meta information

Modify this file to specify what MUD listing sites will report about your game.
All fields are static. The number of currently active players and your game's
current uptime will be added automatically by Evennia.

You don't have to fill in everything (and most fields are not shown/used by all
crawlers anyway); leave the default if so needed. You need to reload the server
before the updated information is made available to crawlers (reloading does
not affect uptime).

After changing the values in this file, you must register your game with the
MUD website list you want to track you. The listing crawler will then regularly
connect to your server to get the latest info. No further configuration is
needed on the Evennia side.

"""

from django.conf import settings

# CthulhuMud ITA Redux su Balthasar. La porta viene da settings.TELNET_PORTS, cosi'
# non si separa piu' da quella vera; il nome pubblico invece e' scritto qui e va
# aggiornato insieme agli altri punti elencati nel README (sezione del deployment).
# I numeri del mondo sono quelli del 13 dicembre 2026 (mondo in esercizio).
# Audit del 15 dicembre 2026 (DOC-23): AREAS, HELPFILES, OBJECTS e SKILLS
# ricontati il 16 dicembre sul mondo ricostruito da zero; il test
# tests/test_documentazione.py controlla AREAS e SKILLS contro il codice.
MSSPTable = {
    # The NAME field is automatically set from settings.SERVERNAME. To override,
    # uncomment the line below.
    # "NAME": "My Custom Name",
    # Generic
    "CRAWL DELAY": "-1",  # limit how often crawler may update the listing. -1 for no limit; non tradurre
    "HOSTNAME": "timrouter.dns.army",  # telnet hostname
    # telnet port - most important port should be *last* in list!
    "PORT": [str(porta) for porta in settings.TELNET_PORTS],
    "CODEBASE": "Evennia",
    "CONTACT": "",  # email for contacting the mud
    "CREATED": "2026",  # year MUD was created
    "ICON": "",  # url to icon 32x32 or larger; <32kb.
    "IP": "",  # current or new IP address (dinamico: vale HOSTNAME)
    # name of language used, e.g. English. Dal dicembre 2026 il gioco si
    # gioca in italiano o in inglese, a scelta di ogni giocatore (LANGUAGE).
    "LANGUAGE": "Italian, English",  # non tradurre
    "LOCATION": "Italy",  # full English name of server country
    "MINIMUM AGE": "0",  # set to 0 if not applicable; non tradurre
    "WEBSITE": "https://timrouter.dns.army/cthulhumud/",  # http:// address to your game website
    # Categorisation
    "FAMILY": "Evennia",
    "GENRE": "Horror",  # Adult, Fantasy, Historical, Horror, Modern, None, or Science Fiction
    # Gameplay: Adventure, Educational, Hack and Slash, None,
    # Player versus Player, Player versus Environment,
    # Roleplaying, Simulation, Social or Strategy
    "GAMEPLAY": ["Adventure", "Roleplaying", "Player versus Environment"],  # non tradurre
    "STATUS": "Open Beta",  # Allowed: Alpha, Closed Beta, Open Beta, Live; non tradurre
    "GAMESYSTEM": "Custom",  # D&D, d20 System, World of Darkness, etc. Use Custom if homebrew
    # Subgenre: LASG, Medieval Fantasy, World War II, Frankenstein,
    # Cyberpunk, Dragonlance, etc. Or None if not applicable.
    "SUBGENRE": "Cthulhu Mythos",  # non tradurre
    # World
    # le aree del GMCP (AREE in world/gmcp.py): Arkham - Vie, Edifici e
    # Luoghi, Il Cairo, U-29, Ulthar, Villaggio degli Zoog, Dreamlands, Aree
    # non umane, Luoghi di partenza
    "AREAS": "10",
    # voci d'aiuto: i comandi con aiuto (social compresi) piu' le voci a
    # file, come le elenca il sito a un account di staff; un giocatore ne
    # vede 352
    "HELPFILES": "425",
    "MOBILES": "217",  # PNG nel mondo, mostri compresi
    # 0 di proposito: gli oggetti nascono da negozi, mostri e missioni, e
    # il loro numero cambia con il gioco (6 nel mondo appena ricostruito,
    # 960 nel database del 13 dicembre)
    "OBJECTS": "0",
    "ROOMS": "240",  # use 0 if room-less
    "CLASSES": "16",  # professioni di partenza (piu' 39 avanzate)
    "LEVELS": "0",  # use 0 if level-less (qui: nessun tetto fisso, remort dal 201)
    "RACES": "6",  # use 0 if race-less
    # 289 skill e 235 incantesimi, ma 110 incantesimi hanno una skill con lo
    # stesso nome: le voci distinte sono 414
    "SKILLS": "414",
    # Protocols set to 1 or 0; should usually not be changed)
    "ANSI": "1",
    "GMCP": "1",
    "MSDP": "1",
    "MXP": "1",
    "SSL": "0",  # niente telnet su TLS: solo la 8889 in chiaro
    "UTF-8": "1",
    "MCCP": "1",
    "XTERM 256 COLORS": "1",  # non tradurre
    "XTERM TRUE COLORS": "0",  # non tradurre
    "ATCP": "0",
    "MCP": "0",
    "MSP": "0",
    "VT100": "0",
    "PUEBLO": "0",
    "ZMP": "0",
    # Commercial set to 1 or 0)
    "PAY TO PLAY": "0",  # non tradurre
    "PAY FOR PERKS": "0",  # non tradurre
    # Hiring  set to 1 or 0)
    "HIRING BUILDERS": "0",  # non tradurre
    "HIRING CODERS": "0",  # non tradurre
    # Extended variables
    # World
    "DBSIZE": "0",
    "EXITS": "492",
    "EXTRA DESCRIPTIONS": "0",  # non tradurre
    "MUDPROGS": "0",
    "MUDTRIGS": "0",
    "RESETS": "0",
    # Game  (set to 1 or 0, or one of the given alternatives)
    "ADULT MATERIAL": "0",  # non tradurre
    "MULTICLASSING": "1",  # cambio di professione con PROF
    "NEWBIE FRIENDLY": "1",  # protezione dei principianti, aree e PNG per i nuovi; non tradurre
    "PLAYER CITIES": "0",  # non tradurre
    "PLAYER CLANS": "1",  # fondazione di clan; non tradurre
    "PLAYER CRAFTING": "1",  # forgiatura di armi e armature; non tradurre
    "PLAYER GUILDS": "1",  # societa' segrete con ranghi; non tradurre
    "EQUIPMENT SYSTEM": "Level",  # "None", "Level", "Skill", "Both"; non tradurre
    "MULTIPLAYING": "None",  # "None", "Restricted", "Full"
    "PLAYERKILLING": "Restricted",  # KILL/MURDER, taglie, protezione dei principianti, PERMAPK
    "QUEST SYSTEM": "Integrated",  # "None", "Immortal Run", "Automated", "Integrated"; non tradurre
    "ROLEPLAYING": "Accepted",  # "None", "Accepted", "Encouraged", "Enforced"
    "TRAINING SYSTEM": "Both",  # PRACTICE, LEARN, TRAIN e DEBATE, piu' i livelli; non tradurre
    # World originality: "All Stock", "Mostly Stock", "Mostly Original", "All Original"
    "WORLD ORIGINALITY": "All Original",  # non tradurre
}
