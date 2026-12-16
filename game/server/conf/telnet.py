"""
Il protocollo telnet di CthulhuMUD: quello di Evennia, con tre difese in
piu' per la porta pubblica 8889. Attivato in settings.py con
TELNET_PROTOCOL_CLASS. Gira nel processo Portal.

PERCHE' ESISTE (audit del 15 dicembre 2026, voci AGG-1 e SIS-3)
---------------------------------------------------------------
1. Subnegoziazione senza tetto (CVE-2026-115778, GHSA-cwm5-jh59-mwxr).
   In Twisted 24.11 (quello imposto da Evennia 6.1: twisted<25), dopo
   `IAC SB` ogni byte ricevuto finisce in una lista finche' non arriva
   `IAC SE`. Una sola connessione, senza account, faceva crescere il
   Portal di centinaia di MB fino all'esaurimento della memoria.
   Twisted 26.10 chiude la connessione oltre 4096 byte: qui si fa lo
   stesso. Una subnegoziazione vera (GMCP di Mudlet, NAWS, TTYPE) sta
   in poche centinaia di byte.
   Dal 16 dicembre 2026 il lock installa Twisted 26.10 scavalcando il
   vincolo di Evennia (game/requirements-override.txt). La difesa resta,
   in profondita': protegge un'installazione fatta senza il lock (pip
   install evennia==6.1.0 riporta la 24.11) e scrive nel registro di
   sicurezza l'indirizzo, che il messaggio di Twisted non riporta.
2. Connessioni per indirizzo. Mille connessioni mute da un solo
   indirizzo esaurivano i 1024 descrittori di file del Portal: telnet e
   sito irraggiungibili per tutti. Oltre TELNET_CONNESSIONI_PER_INDIRIZZO
   la connessione viene chiusa subito.
3. Connessioni senza accesso. Una connessione che non fa il login entro
   TELNET_SCADENZA_SENZA_ACCESSO secondi viene chiusa (le sessioni
   autenticate non scadono: IDLE_TIMEOUT resta quello di Evennia).

Gli indirizzi si contano nella forma IPv4 anche quando il socket
dual-stack li presenta come `::ffff:a.b.c.d` (world/ban.py).
"""

from collections import Counter

from django.conf import settings
from evennia.server.portal.telnet import TelnetProtocol as _TelnetEvennia
from evennia.utils import logger
from twisted.internet import reactor

from world.ban import normalizza_indirizzo

# Il tetto di Twisted 26.10 (twisted.conch.telnet, _MAX_SUBNEGOTIATION).
MAX_SUBNEGOZIAZIONE = 4096

# Prima della scelta della lingua: tutte e due, come la schermata d'ingresso.
TROPPE_CONNESSIONI = (
    "Troppe connessioni da questo indirizzo: chiudine qualcuna e riprova.\r\n"  # non tradurre: gia' in due lingue
    "Too many connections from this address: close some and try again.\r\n"
).encode("utf-8")
SCADUTA = (
    "Nessun accesso entro il tempo concesso: connessione chiusa. / "  # non tradurre: gia' in due lingue
    "No login within the allowed time: connection closed."
)


class TelnetProtocol(_TelnetEvennia):
    # Connessioni aperte per indirizzo, in tutto il Portal.
    connessioni = Counter()

    def connectionMade(self):
        client = self.transport.client
        self._indirizzo = normalizza_indirizzo(client[0] if client else "")
        self._rifiutata = False
        self._timer_accesso = None
        TelnetProtocol.connessioni[self._indirizzo] += 1
        limite = getattr(settings, "TELNET_CONNESSIONI_PER_INDIRIZZO", 0)
        aperte = TelnetProtocol.connessioni[self._indirizzo]
        if limite and aperte > limite:
            self._rifiutata = True
            if aperte == limite + 1:
                # una riga sola per raffica, non una per connessione
                logger.log_sec(f"Telnet: troppe connessioni da {self._indirizzo} (limite {limite}).")  # non tradurre
            self.transport.write(TROPPE_CONNESSIONI)
            self.transport.loseConnection()
            return
        super().connectionMade()
        scadenza = getattr(settings, "TELNET_SCADENZA_SENZA_ACCESSO", 0)
        if scadenza:
            self._timer_accesso = reactor.callLater(scadenza, self._scadenza_accesso)

    def _scadenza_accesso(self):
        self._timer_accesso = None
        if not getattr(self, "logged_in", False):
            self.disconnect(SCADUTA)

    def dataReceived(self, data):
        if self._rifiutata:
            return
        super().dataReceived(data)
        # Audit del 15 dicembre 2026 (AGG-1, tornata 6): con Twisted 26.10 la
        # lista si ferma a 4096 e Twisted stesso chiude (transport.disconnecting);
        # con Twisted 24.11 la lista supera il tetto. In tutti e due i casi
        # chiudiamo noi e scriviamo il registro di sicurezza con l'indirizzo.
        n = len(getattr(self, "commands", ()))
        if getattr(self, "state", "").startswith("subnegotiation") and (
            n > MAX_SUBNEGOZIAZIONE
            or (n >= MAX_SUBNEGOZIAZIONE and getattr(self.transport, "disconnecting", False))
        ):
            self.commands = []
            self.state = "data"
            logger.log_sec(  # non tradurre
                f"Telnet: subnegoziazione oltre {MAX_SUBNEGOZIAZIONE} byte da {self._indirizzo}, connessione chiusa."
            )
            self.transport.abortConnection()

    def connectionLost(self, reason):
        indirizzo = getattr(self, "_indirizzo", None)
        if indirizzo is not None:
            TelnetProtocol.connessioni[indirizzo] -= 1
            if TelnetProtocol.connessioni[indirizzo] <= 0:
                del TelnetProtocol.connessioni[indirizzo]
            self._indirizzo = None
        timer = getattr(self, "_timer_accesso", None)
        if timer is not None and timer.active():
            timer.cancel()
        self._timer_accesso = None
        if getattr(self, "_rifiutata", False):
            return
        super().connectionLost(reason)
