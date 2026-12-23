r"""
Evennia settings file.

The available options are found in the default settings file found
here:

https://www.evennia.com/docs/latest/Setup/Settings-Default.html

Remember:

Don't copy more from the default file than you actually intend to
change; this will make sure that you don't overload upstream updates
unnecessarily.

When changing a setting requiring a file system path (like
path/to/actual/file.py), use GAME_DIR and EVENNIA_DIR to reference
your game folder and the Evennia library folders respectively. Python
paths (path.to.module) should be given relative to the game's root
folder (typeclasses.foo) whereas paths within the Evennia library
needs to be given explicitly (evennia.foo).

If you want to share your game dir, including its settings, you can
put secret game- or server-specific settings in secret_settings.py.

"""

import os
import sys

# Use the defaults from Evennia unless explicitly overridden
from evennia.settings_default import *

######################################################################
# Evennia base server config
######################################################################

# This is the name of your game. Make it catchy!
SERVERNAME = "CthulhuMud ITA Redux"  # non tradurre: nome del gioco
# Il motto in inglese sta accanto a questo, in web/lingua_web.py (SLOGAN).
GAME_SLOGAN = "Il gioco di ruolo online basato sui Miti di Cthulhu"  # non tradurre

######################################################################
# Rete: la porta telnet di default di Evennia (4000) e' occupata da un
# altro servizio su questo host (Balthasar). Riprendiamo la porta 8889,
# la stessa usata dal CthulhuMUD originale, libera su questa macchina.
######################################################################
TELNET_PORTS = [8889]

######################################################################
# Ascolto in dual-stack (IPv4 + IPv6): SOLO per il telnet.
#
# I default di Evennia sono "0.0.0.0", cioe' solo IPv4, mentre il nome
# pubblico di questo server pubblica anche un record AAAA: un client con
# connettivita' IPv6 prova quella per prima e trova la porta chiusa.
# Tutti gli altri servizi della macchina (SSH, Samba, la BBS sulla 2222)
# sono gia' in dual-stack. Con net.ipv6.bindv6only = 0, impostazione di
# questo sistema, un singolo socket su "::" serve entrambi i protocolli.
#
# ATTENZIONE - il WEBSERVER deve restare su IPv4. Provato in dual-stack e
# subito rientrato: e' un limite di Evennia stesso, non della nostra
# configurazione. In evennia/server/webserver.py:76 c'e'
#     client_ip, port = self.transport.client
# che assume una tupla di DUE elementi, come su IPv4; su IPv6 quella
# tupla ne ha quattro (host, porta, flowinfo, scope-id) e ogni singola
# richiesta HTTP muore con
#     ValueError: too many values to unpack (expected 2)
# lasciando il sito irraggiungibile su ENTRAMBI i protocolli. Stessa
# prudenza per il websocket del client web, che passa per la medesima
# infrastruttura. Se un domani Evennia correggera' quella riga, si
# potranno portare a "::" anche queste due. Segnalato a monte il 17
# dicembre 2026: evennia/evennia#4029 (audit del 15 dicembre, AGG-8).
######################################################################
TELNET_INTERFACES = ["::"]

######################################################################
# Difese della porta telnet pubblica (audit del 15 dicembre 2026, voci
# AGG-1 e SIS-3): vedi server/conf/telnet.py. In breve: una
# subnegoziazione telnet oltre 4096 byte chiude la connessione (difetto di
# Twisted 24.11 che faceva esaurire la memoria al Portal), al massimo
# TELNET_CONNESSIONI_PER_INDIRIZZO connessioni dallo stesso indirizzo (mille
# connessioni mute esaurivano i descrittori di file), e chi non fa il login
# entro TELNET_SCADENZA_SENZA_ACCESSO secondi viene chiuso. 0 = nessun limite.
######################################################################
TELNET_PROTOCOL_CLASS = "server.conf.telnet.TelnetProtocol"
TELNET_CONNESSIONI_PER_INDIRIZZO = 8
TELNET_SCADENZA_SENZA_ACCESSO = 180

######################################################################
# Sito e websocket solo in locale (re-inizializzazione su Balthasar,
# dicembre 2026). Dal pubblico li raggiunge soltanto Apache, che li
# inoltra da 127.0.0.1 (vedi deploy/apache/). In ascolto su "0.0.0.0" le
# porte 4001/4002 restavano aperte a chiunque in rete, scavalcando il
# proxy e con esso l'interruttore "porta" della landing, che vive nel
# vhost di Apache. La nota della landing lo segnalava come cosa da
# sistemare nella sessione di CthulhuMUD.
######################################################################
WEBSERVER_INTERFACES = ["127.0.0.1"]
WEBSOCKET_CLIENT_INTERFACE = "127.0.0.1"

######################################################################
# Accesso al sito tramite Apache in HTTPS, su /cthulhumud/
#
# Motivo: la porta 4001 e' una porta anomala e molte reti (aziendali,
# mobili, hotspot pubblici) scartano in silenzio il traffico verso porte
# non standard - il sintomo e' una lunga attesa seguita da timeout,
# esattamente quello osservato. La 443 invece funziona gia' dall'esterno,
# perche' serve le altre piattaforme di questo server, ed e' in
# dual-stack, quindi risolve insieme anche il problema IPv6 descritto
# sopra. Vedi deploy/apache/ per la configurazione del proxy.
#
# FORCE_SCRIPT_NAME dice a Django di generare tutti gli URL con il
# prefisso /cthulhumud: e' Apache a rimuoverlo prima di inoltrare la
# richiesta a Evennia. CONSEGUENZA DA CONOSCERE: da questo momento
# l'accesso DIRETTO a http://<indirizzo>:4001/ mostra ancora la
# homepage, ma i collegamenti interni puntano a /cthulhumud/... e non
# funzionano su quella porta. L'accesso buono diventa quello via HTTPS.
######################################################################
FORCE_SCRIPT_NAME = "/cthulhumud"
STATIC_URL = "/cthulhumud/static/"
MEDIA_URL = "/cthulhumud/media/"

# Il login del sito (e di /admin/) con il limite ai tentativi, il controllo
# dei ban e il registro di sicurezza del telnet: in Evennia 6.1 il sito
# non li aveva (audit del 15 dicembre 2026, SIS-1). Vedi web/accesso.py.
AUTHENTICATION_BACKENDS = ["web.accesso.BackendCthulhu"]

# Django 4+ richiede che le origini HTTPS siano dichiarate, altrimenti
# ogni invio di modulo (login, registrazione) fallisce con errore CSRF.
CSRF_TRUSTED_ORIGINS = ["https://timrouter.dns.army"]

# Il nome che la homepage mostra accanto alla porta telnet ("Telnet:
# <nome>, porta 8889"). Il valore predefinito di Evennia e' "localhost",
# e il sito pubblico invitava a collegarsi a localhost (trovato il 13
# dicembre 2026, fotografando la homepage in esercizio per il diario).
SERVER_HOSTNAME = "timrouter.dns.army"

# Audit del 15 dicembre 2026 (CMB-19, ECO-15): con il valore predefinito di
# Evennia (True) un errore in un comando mostrava al giocatore il traceback
# intero, con percorsi e righe del codice. Ora il giocatore vede solo
# l'ultima riga e l'avviso; il traceback completo resta nel log.
IN_GAME_ERRORS = False

# Cookie e intestazioni del sito (audit del 15 dicembre 2026, SIS-4). Il
# dominio serve anche altre applicazioni: i cookie del gioco hanno un nome
# loro e valgono solo sotto /cthulhumud/, viaggiano solo in HTTPS, e le
# pagine non si possono incorniciare in altri siti. Prima: "sessionid" e
# "csrftoken" su tutto il dominio, senza Secure, e nessuna intestazione di
# sicurezza. Cambiare il nome del cookie chiude le sessioni web aperte. Sul
# server di prova (http) secret_settings.py rimette Secure a False.
SESSION_COOKIE_NAME = "cthulhumud_sessione"
CSRF_COOKIE_NAME = "cthulhumud_csrf"
SESSION_COOKIE_PATH = "/cthulhumud/"
CSRF_COOKIE_PATH = "/cthulhumud/"
LANGUAGE_COOKIE_PATH = "/cthulhumud/"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
LANGUAGE_COOKIE_SECURE = True
ALLOWED_HOSTS = ["timrouter.dns.army", "localhost", "127.0.0.1"]
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"

# Dietro un proxy, Django deve sapere che la connessione con il browser
# e' cifrata anche se quella verso Evennia non lo e', altrimenti genera
# URL "http://" dentro una pagina servita in HTTPS.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
USE_X_FORWARDED_HOST = True

# Il client web di gioco apre un websocket: va indirizzato al percorso
# proxato, non alla porta 4002 diretta (bloccata dagli stessi firewall).
WEBSOCKET_CLIENT_URL = "wss://timrouter.dns.army/cthulhumud/ws"

######################################################################
# Localizzazione italiana. Evennia disabilita l'i18n di default e la
# traduzione italiana che distribuisce e' solo una bozza parziale (~24%);
# l'abbiamo completata noi (vedi game/locale/README.md) e la rendiamo
# attiva qui, mettendo la NOSTRA copia per prima in LOCALE_PATHS cosi'
# da non dover modificare il pacchetto Evennia nel virtualenv.
######################################################################
USE_I18N = True
LANGUAGE_CODE = "it"
_GAME_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOCALE_PATHS = [os.path.join(_GAME_DIR, "locale")] + list(LOCALE_PATHS)

# Le due lingue del gioco (dicembre 2026): italiano e inglese, scelte da
# ogni giocatore. L'italiano resta la lingua predefinita. Vedi
# world/lingua.py e TRADUZIONE.md nella radice del repository.
LANGUAGES = [("it", "Italiano"), ("en", "English")]

# Il sito in due lingue (web/lingua_web.py). LinguaMiddleware sceglie la
# lingua di ogni pagina: ?lang=, poi il cookie del selettore
# Italiano/English, poi la preferenza dell'account di chi ha fatto
# l'accesso, infine l'italiano (Accept-Language del browser non conta).
# Va dopo AuthenticationMiddleware, che le serve per leggere l'account.
# Il cookie ha un nome del gioco: il dominio serve anche altre
# applicazioni.
LANGUAGE_COOKIE_NAME = "cthulhumud_lingua"
LANGUAGE_COOKIE_AGE = 365 * 24 * 3600
MIDDLEWARE = list(MIDDLEWARE)
# nosniff, Referrer-Policy (SecurityMiddleware) e X-Frame-Options (SIS-4)
MIDDLEWARE.insert(0, "django.middleware.security.SecurityMiddleware")
MIDDLEWARE.append("django.middleware.clickjacking.XFrameOptionsMiddleware")
MIDDLEWARE.insert(
    MIDDLEWARE.index("django.contrib.auth.middleware.AuthenticationMiddleware") + 1,
    "web.lingua_web.LinguaMiddleware",
)
# Nei template: {% T "italiano" "english" %}, {% if en %}, i filtri
# traduci_evennia, nome_l, desc_l, categoria_aiuto (senza {% load %}).
# (copia: le liste di evennia.settings_default non si toccano)
import copy as _copy

TEMPLATES = _copy.deepcopy(TEMPLATES)
TEMPLATES[0]["OPTIONS"]["context_processors"].append("web.lingua_web.contesto")
TEMPLATES[0]["OPTIONS"].setdefault("builtins", []).append("web.lingua_web")
# La sessione rende i testi bilingui nella lingua di chi gioca.
SERVER_SESSION_CLASS = "server.conf.serversession.ServerSession"

######################################################################
# Creazione personaggio: usiamo il contrib character_creator con un
# menu custom (world/chargen_menu.py) per la scelta di razza/professione.
######################################################################
AUTO_CREATE_CHARACTER_WITH_ACCOUNT = False
AUTO_PUPPET_ON_LOGIN = False
CHARGEN_MENU = "world.chargen_menu"

######################################################################
# Descrizioni italiane delle opzioni di stile (comando "style"). Solo
# la descrizione cambia: classe e valore di default restano quelli di
# Evennia (vedi evennia.settings_default.OPTIONS_ACCOUNT_DEFAULT).
######################################################################
######################################################################
# Orologio di gioco (Fase K, quindicesima tornata): confermato dalla
# fonte come meccanica reale, non solo colore - helps/time.txt ("The
# TIME command displays the current game time...") e helps/buy.txt/
# list.txt/sell.txt ("The HOURS command will show you when the shop
# is open"). Vedi world/tempo.py.
#
# TIME_FACTOR scala il tempo di gioco (nativo di Evennia, vedi
# evennia.utils.gametime) rispetto al tempo reale. helps/merc.txt
# conferma che questo gioco e' basato su Merc 2.2 ("This mud is based
# on Merc 2.2"); nessuna fonte specifica se CthulhuMUD abbia cambiato
# il ritmo di default del motore, quindi si riproduce qui il default
# classico di Merc (SECS_PER_MUD_HOUR = 75, un giorno di gioco intero
# ogni 30 minuti reali) invece del 2.0 generico di Evennia - la scelta
# piu' fedele disponibile in assenza di dati piu' specifici.
######################################################################
TIME_FACTOR = 48.0  # 3600 secondi di gioco / 75 secondi reali

# Le due lingue (world/lingua.py): l'inglese e' l'originale di Evennia
# (evennia/settings_default.py). Il ripiego senza world.lingua serve solo
# se un giorno queste impostazioni venissero lette fuori dal gioco.
try:
    from world.lingua import T
except Exception:  # pragma: no cover

    def T(it, en=None):
        return it


OPTIONS_ACCOUNT_DEFAULT = {
    "border_color": (T("Intestazioni, piè di pagina, bordi di tabella, ecc.",
                        "Headers, footers, table borders, etc."), "Color", "n"),
    "header_star_color": (T("* dentro le righe di intestazione.",
                             "* inside Header lines."), "Color", "n"),
    "header_text_color": (T("Testo dentro le righe di intestazione.",
                             "Text inside Header lines."), "Color", "w"),
    "header_fill": (T("Riempimento delle righe di intestazione.",
                       "Fill for Header lines."), "Text", "="),
    "separator_star_color": (T("* dentro le righe separatrici.",
                                "* inside Separator lines."), "Color", "n"),
    "separator_text_color": (T("Testo dentro le righe separatrici.",
                                "Text inside Separator lines."), "Color", "w"),
    "separator_fill": (T("Riempimento delle righe separatrici.",
                          "Fill for Separator Lines."), "Text", "-"),
    "footer_star_color": (T("* dentro le righe di piè di pagina.",
                             "* inside Footer lines."), "Color", "n"),
    "footer_text_color": (T("Testo dentro le righe di piè di pagina.",
                             "Text inside Footer Lines."), "Color", "n"),
    "footer_fill": (T("Riempimento delle righe di piè di pagina.",
                       "Fill for Footer Lines."), "Text", "="),
    "column_names_color": (T("Testo delle intestazioni di colonna nelle tabelle.",
                              "Table column header text."), "Color", "w"),
    "timezone": (T("Fuso orario per le date.", "Timezone for dates."), "Timezone", "UTC"),
}


######################################################################
# Notifica via email allo staff alla registrazione di un nuovo account
# (punto 2 della checklist pre-release). Riusa il relay SMTP Brevo gia'
# attivo per il forum phpBB "Loggia Nera" del progetto SubSpazio, sullo
# stesso server: nessun account Brevo nuovo da creare. Le credenziali
# vere (EMAIL_HOST_USER, EMAIL_HOST_PASSWORD, DEFAULT_FROM_EMAIL) NON
# vanno mai messe qui (questo file finira' nel repo pubblico, punto 5)
# ma solo in server/conf/secret_settings.py, gia' in .gitignore - vedi
# i placeholder e le istruzioni li' dentro.
######################################################################
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "smtp-relay.brevo.com"
EMAIL_PORT = 587
EMAIL_USE_TLS = True
# Senza un timeout, un relay che non risponde teneva appeso l'invio per
# minuti (analisi del 13 dicembre 2026; l'invio ora avviene comunque in un
# thread a parte, vedi world/notifiche.py).
EMAIL_TIMEOUT = 15
EMAIL_HOST_USER = ""
EMAIL_HOST_PASSWORD = ""
DEFAULT_FROM_EMAIL = ""

# Destinatario delle notifiche staff (nuove registrazioni, ecc.).
STAFF_NOTIFICATION_EMAIL = "cthulhumud@proton.me"  # non tradurre
# Interruttore generale: se EMAIL_HOST_PASSWORD resta vuoto (credenziali
# non ancora inserite in secret_settings.py) world/notifiche.py salta
# l'invio senza sollevare errori, per non bloccare la registrazione.
NOTIFY_STAFF_ON_NEW_ACCOUNT = True

# La regia (world/regia, vedi regia/PROGETTO.md): l'API di amministrazione
# dentro il processo Server, in ascolto solo su 127.0.0.1 a questa porta.
# Il token sta in server/regia.token (creato al primo avvio, fuori da git).
REGIA_PORTA = 4010


######################################################################
# Indice dei giochi Evennia (http://games.evennia.com/), dicembre 2026.
#
# ATTENZIONE: questo file e' anche nel repo pubblico. Se l'indice fosse
# acceso qui, ogni copia del gioco si iscriverebbe a nome nostro. Percio'
# e' spento, e si accende solo dove esiste il file (fuori da git)
# server/indice-evennia.attivo: per ora il solo server in esercizio.
#   accendere: touch server/indice-evennia.attivo; evennia reload
#   spegnere:  rm server/indice-evennia.attivo; evennia reload
#
# Quando e' acceso, all'avvio e poi ogni mezz'ora il gioco manda questi
# testi, il contatto (non pubblicato), il numero di account collegati e
# totali, le versioni di Evennia, Python e Django e il sistema operativo.
# I testi sono in inglese perche' l'indice e' in inglese.
######################################################################
GAME_INDEX_ENABLED = os.path.exists(os.path.join(_GAME_DIR, "server", "indice-evennia.attivo"))
GAME_INDEX_LISTING = {
    "game_name": SERVERNAME,
    "game_status": "beta",  # non tradurre
    "short_description": (  # al massimo 255 caratteri
        "Lovecraftian horror in 1920s Arkham, in English and Italian. Type PLAY and you are in: "  # non tradurre
        "a student is missing, and something is whistling under Miskatonic University. Free, open source, playable from your browser."
    ),
    "long_description": """Arkham, the 1920s. A student has been missing for three nights, and something is whistling under Miskatonic University.

CthulhuMud ITA Redux is a text role-playing game set in H. P. Lovecraft's Mythos. You explore Arkham, Cairo and the Dreamlands, join secret societies, study forbidden magic, and try to keep your sanity while you do it.

NEW TO MUDS? Start here. Create an account, type PLAY to get a ready-made investigator, then ASK ARMITAGE. The Harlow Case is a short guided investigation with two endings, and it teaches you the commands as you go. You can finish it on your own.

IF YOU KNOW MUDS: 6 races, 16 starting professions and 39 advanced ones, over 200 spells, no level cap, clans, crafting, restricted PvP with newbie protection. MSSP, GMCP, MSDP, MXP and MCCP are supported.

TWO LANGUAGES, ONE WORLD. Each player picks English or Italian, and everyone plays together.

It is a young game in open beta, with a compact world of 244 rooms and few players so far: you may well find the streets empty. Bug reports and opinions are very welcome.

This is an unofficial port of the classic CthulhuMUD, which is still running at cthulhumud.com. The rules come from its public documentation; the code was written from scratch in Python on Evennia, and it is free software (GPL-3.0). We are not affiliated with the original game.

Free to play, nothing to buy. Use the web client, or telnet to timrouter.dns.army port 8889 and type LANGUAGE ENGLISH.""",  # non tradurre
    "listing_contact": STAFF_NOTIFICATION_EMAIL,
    "telnet_hostname": "timrouter.dns.army",
    "telnet_port": str(TELNET_PORTS[-1]),
    "game_website": "https://timrouter.dns.army/cthulhumud/?lang=en",  # non tradurre
    "web_client_url": "https://timrouter.dns.army/cthulhumud/webclient/?lang=en",  # non tradurre
}


# Il database in modalita' WAL. Il gioco salva di continuo, anche senza
# giocatori (i mostri che vagano, il tick di rigenerazione), e con il journal
# predefinito di SQLite ogni commit scriveva le pagine due volte, nel journal e
# nel database: quasi 4 GB al giorno sull'SSD di Balthasar (misura del 22
# dicembre 2026). Con il WAL si accodano una volta sola a evennia.db3-wal.
# Evennia di suo usa synchronous=OFF, che dopo un'interruzione di corrente puo'
# lasciare un database rovinato. Con WAL e NORMAL si possono perdere gli ultimi
# secondi, ma il database resta integro, e il disco si forza solo ai checkpoint.
# Una copia a gioco acceso va fatta con `sqlite3 ... ".backup"`, mai con `cp`:
# il solo .db3 puo' essere indietro.
# Non per `evennia test`: aprirebbe comunque questo file, e il cambio di
# modalita' resta scritto nel .db3, che in sviluppo e' tracciato da git.
if sys.argv[1:2] != ["test"]:  # non tradurre
    DATABASES["default"]["OPTIONS"] = {
        **DATABASES["default"].get("OPTIONS", {}),
        "init_command": "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;",  # non tradurre
    }
    # il Server li esegue all'avvio, dopo init_command: qui OFF vincerebbe
    SQLITE3_PRAGMAS = tuple(
        "PRAGMA synchronous=NORMAL" if "synchronous" in p else p  # non tradurre
        for p in SQLITE3_PRAGMAS
    )


######################################################################
# Settings given in secret_settings.py override those in this file.
######################################################################
try:
    from server.conf.secret_settings import *
except ImportError:
    print("secret_settings.py file not found or failed to import.")
