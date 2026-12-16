"""Dipendenze del gioco (audit del 15 dicembre 2026, tornata 6: AGG-1, AGG-2, AGG-5).

Il lock (game/requirements.txt) installa Twisted 26.10 scavalcando il vincolo
twisted<25 di Evennia 6.1.0 (game/requirements-override.txt). La difesa telnet
del gioco (server/conf/telnet.py) resta in profondita' e deve funzionare con
tutte e due le versioni di Twisted.

Se test_twisted_come_nel_lock fallisce, il venv non e' stato installato dal
lock: uv pip sync --require-hashes requirements.txt (vedi README)."""

import re
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.test import SimpleTestCase

GAME = Path(__file__).resolve().parents[1]

IAC, SB, SE = b"\xff", b"\xfa", b"\xf0"
GMCP = bytes([201])


def versione(testo):
    return tuple(int(p) for p in re.findall(r"\d+", testo)[:3])


def pin_del_lock(pacchetto):
    lock = (GAME / "requirements.txt").read_text(encoding="utf-8")
    trovato = re.search(rf"^{re.escape(pacchetto)}==(\S+)", lock, re.M)
    return trovato.group(1) if trovato else None


class TestLock(SimpleTestCase):
    def test_lock_con_twisted_corretto(self):
        """AGG-1: il lock fissa una Twisted con il tetto sulla subnegoziazione
        (26.10 o successiva) e l'override che lo permette e' versionato."""
        pin = pin_del_lock("twisted")
        self.assertIsNotNone(pin)
        self.assertGreaterEqual(versione(pin), (26, 10, 0))
        override = (GAME / "requirements-override.txt").read_text(encoding="utf-8")
        self.assertIn(f"twisted=={pin}", override)
        self.assertEqual(pin_del_lock("evennia"), "6.1.0")

    def test_lock_del_pannello(self):
        """AGG-3: il pannello ha il suo lock con gli hash, aiohttp della serie 3.14."""
        lock = (GAME.parent / "regia" / "requirements.txt").read_text(encoding="utf-8")
        aiohttp = re.search(r"^aiohttp==(\S+)", lock, re.M)
        self.assertIsNotNone(aiohttp)
        self.assertGreaterEqual(versione(aiohttp.group(1)), (3, 14, 5))
        pacchetti = re.findall(r"^[a-z][\w.-]*==", lock, re.M)
        self.assertEqual(len(re.findall(r"^[a-z][\w.-]*==\S+ \\\n\s+--hash", lock, re.M)), len(pacchetti))

    def test_twisted_come_nel_lock(self):
        """Il venv che fa girare i test ha la Twisted del lock."""
        import twisted

        self.assertEqual(
            twisted.__version__, pin_del_lock("twisted"),
            "venv non allineato al lock: uv pip sync --require-hashes requirements.txt",
        )


class TestDifesaTelnet(SimpleTestCase):
    """La classe telnet del gioco e' quella in uso e chiude una subnegoziazione
    oltre 4096 byte, con Twisted 24.11 (la lista cresce) e con Twisted 26.10
    (Twisted si ferma a 4096 e chiude da solo): in tutti e due i casi la
    connessione viene abbattuta e il registro di sicurezza scrive l'indirizzo."""

    def _protocollo(self):
        from twisted.internet.testing import StringTransport

        from server.conf.telnet import TelnetProtocol

        protocollo = TelnetProtocol()
        protocollo.transport = StringTransport()
        protocollo._indirizzo = "198.51.100.7"
        protocollo._rifiutata = False
        protocollo._timer_accesso = None
        return protocollo

    def test_classe_agganciata(self):
        from evennia.server.portal.telnet import TelnetProtocol as Evennia
        from evennia.utils.utils import class_from_module

        from server.conf.telnet import TelnetProtocol

        self.assertIs(class_from_module(settings.TELNET_PROTOCOL_CLASS), TelnetProtocol)
        self.assertTrue(issubclass(TelnetProtocol, Evennia))

    def test_subnegoziazione_oltre_il_tetto(self):
        from server.conf.telnet import MAX_SUBNEGOZIAZIONE

        protocollo = self._protocollo()
        with mock.patch("server.conf.telnet.logger.log_sec") as log_sec:
            protocollo.dataReceived(IAC + SB + GMCP + b"A" * 3000)
            self.assertFalse(protocollo.transport.disconnecting)
            protocollo.dataReceived(b"A" * 3000)
        self.assertTrue(protocollo.transport.disconnecting)
        self.assertLessEqual(len(getattr(protocollo, "commands", ())), MAX_SUBNEGOZIAZIONE + 1)
        log_sec.assert_called_once()
        self.assertIn("198.51.100.7", log_sec.call_args[0][0])

    def test_subnegoziazione_lunga_ma_lecita(self):
        """4000 byte terminati da IAC SE (molto piu' di un GMCP vero) passano."""
        protocollo = self._protocollo()
        ricevute = []
        protocollo.negotiate = ricevute.append
        with mock.patch("server.conf.telnet.logger.log_sec") as log_sec:
            protocollo.dataReceived(IAC + SB + GMCP + b"B" * 3999)
            protocollo.dataReceived(IAC + SE)
        self.assertFalse(protocollo.transport.disconnecting)
        self.assertEqual(len(ricevute), 1)
        self.assertEqual(len(ricevute[0]), 4000)
        log_sec.assert_not_called()


class TestLibrerieDelSito(SimpleTestCase):
    """AGG-7: sito e client web non caricano nulla da fuori; le librerie in
    web/static/vendor/ corrispondono all'hash scritto nei template."""

    TEMPLATE = ("web/templates/website/base.html", "web/templates/webclient/base.html")

    def test_nessuna_risorsa_esterna(self):
        for nome in self.TEMPLATE:
            testo = (GAME / nome).read_text(encoding="utf-8")
            esterni = re.findall(r"""(?:src|href)=["']?(?:https?:)?//[^"' >]+""", testo)
            # i collegamenti <a href> a evennia.com e simili non caricano nulla
            caricati = [e for e in esterni if not re.search(r"<a [^>]*" + re.escape(e), testo)]
            self.assertEqual(caricati, [], nome)

    def test_hash_delle_librerie_locali(self):
        import base64
        import hashlib

        trovati = 0
        for nome in self.TEMPLATE:
            testo = (GAME / nome).read_text(encoding="utf-8")
            for percorso, integrita in re.findall(
                r"""\{% static "(vendor/[^"]+)" %\}"[^>]*?integrity="(sha384-[^"]+)\"""", testo
            ):
                dati = (GAME / "web" / "static" / percorso).read_bytes()
                calcolato = "sha384-" + base64.b64encode(hashlib.sha384(dati).digest()).decode()
                self.assertEqual(calcolato, integrita, percorso)
                trovati += 1
        # sito: bootstrap css e js, jquery slim (3); client web: bootstrap css
        # e js, jquery, golden-layout js e 2 css, favico (7)
        self.assertEqual(trovati, 10)


class TestChiamateDeprecate(SimpleTestCase):
    """AGG-12: niente forme deprecate di Python nel codice del gioco."""

    def test_nessuna_data_utc_deprecata(self):
        trovati = []
        for file in GAME.rglob("*.py"):
            if "tests" in file.parts:
                continue
            testo = file.read_text(encoding="utf-8")
            if re.search(r"\.utcnow\(|\.utcfromtimestamp\(", testo):
                trovati.append(str(file.relative_to(GAME)))
        self.assertEqual(trovati, [])

    def test_fase_lunare_e_nick_senza_avvisi(self):
        import warnings

        from world.sottorazze import fase_lunare

        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            self.assertTrue(fase_lunare().per("it"))
            sorgente = (GAME / "commands" / "cthulhu_nick.py").read_text(encoding="utf-8")
            self.assertNotRegex(sorgente, r're\.split\([^)]*,\s*1\)')
