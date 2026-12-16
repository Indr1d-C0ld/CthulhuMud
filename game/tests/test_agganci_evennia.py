"""Gli agganci del gioco dentro Evennia (audit del 15 dicembre 2026, AGG-9).

Il gioco sostituisce a caldo funzioni e metodi di Evennia (world/lingua.py,
server/conf/inputfuncs.py) e usa nomi interni. Un aggiornamento di Evennia
puo' spostarli senza che niente si rompa in modo visibile: questi test sono
da lanciare prima di ogni aggiornamento di Evennia, Django o Twisted."""

from unittest import mock

from django.conf import settings
from django.test import SimpleTestCase
from evennia.utils.test_resources import EvenniaTest

from world import lingua
from world.lingua import T, Testo


class TestAgganci(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        lingua.installa()

    def test_agganci_sopra_i_minimi(self):
        self.assertEqual(lingua.controlla_agganci(), [], lingua.AGGANCI)

    def test_sostituzioni_in_posto(self):
        from evennia.commands.command import Command
        from evennia.server.sessionhandler import ServerSessionHandler
        import evennia.utils.dbserialize as dbserialize
        import evennia.typeclasses.attributes as attributes

        self.assertTrue(getattr(Command.get_help, "_bilingue", False))
        self.assertTrue(getattr(ServerSessionHandler.data_out, "_bilingue", False))
        self.assertTrue(getattr(dbserialize.to_pickle, "_bilingue", False))
        self.assertIs(attributes.to_pickle, dbserialize.to_pickle)

    def test_costante_di_evmenu_bilingue(self):
        import evennia.utils.evmenu as evmenu

        costanti = [v for v in vars(evmenu).values() if isinstance(v, Testo)]
        self.assertTrue(costanti, "nessuna costante di EvMenu resa bilingue")
        for c in costanti:
            self.assertTrue(c.per("it") and c.per("en"))

    def test_testo_salvato_non_si_smonta(self):
        import evennia.utils.dbserialize as dbserialize

        salvato = dbserialize.to_pickle({"chiave": T("ciao", "hello"), "lista": [T("uno", "one")]})
        self.assertEqual(salvato, {"chiave": "ciao", "lista": ["uno"]})
        self.assertIs(type(salvato["chiave"]), str)

    def test_funzioni_d_ingresso_nostre(self):
        """Le funzioni d'ingresso del gioco (server/conf/inputfuncs.py)
        sostituiscono quelle di Evennia con lo stesso nome."""
        from evennia.server import sessionhandler
        from evennia.utils.utils import callables_from_module

        self.assertIn("server.conf.inputfuncs", settings.INPUT_FUNC_MODULES)
        funzioni = {}
        for modulo in settings.INPUT_FUNC_MODULES:
            funzioni.update(callables_from_module(modulo))
        self.assertEqual(funzioni["text"].__module__, "server.conf.inputfuncs")
        self.assertEqual(funzioni["msdp_report"].__module__, "server.conf.inputfuncs")
        self.assertTrue(hasattr(sessionhandler, "ServerSessionHandler"))

    def test_nomi_interni_usati(self):
        """Nomi privati di Evennia su cui il gioco si appoggia."""
        from evennia.commands import cmdhandler
        from evennia.objects import objects

        self.assertTrue(hasattr(objects, "_MSG_CONTENTS_PARSER"))
        self.assertTrue(callable(getattr(cmdhandler, "generate_cmdset_providers", None)))
        self.assertTrue(callable(getattr(cmdhandler, "get_and_merge_cmdsets", None)))
        import inspect

        sorgente = inspect.getsource(cmdhandler.generate_cmdset_providers)
        self.assertIn("return", sorgente)

    def test_impostazioni_del_gioco(self):
        self.assertEqual(settings.TELNET_PROTOCOL_CLASS, "server.conf.telnet.TelnetProtocol")
        self.assertIn("web.accesso.BackendCthulhu", settings.AUTHENTICATION_BACKENDS)
        self.assertEqual(settings.SESSION_COOKIE_NAME, "cthulhumud_sessione")


ERRORI = ("traceback", "untrapped error", "errore non gestito", "unhandled error")


def raccogli(oggetto):
    """Sostituisce oggetto.msg e restituisce la lista dei testi ricevuti."""
    ricevuti = []

    def msg(text=None, *args, **kwargs):
        testo = text[0] if isinstance(text, tuple) else text
        if testo is not None:
            ricevuti.append(str(testo))

    oggetto.msg = msg
    return ricevuti


class TestComandiNelleDueLingue(EvenniaTest):
    """look, help, score e inventory girano in tutte e due le lingue senza
    errori: un errore in un comando non solleva eccezioni, diventa un
    messaggio al giocatore, quindi si guarda quello che riceve."""

    def test_comandi_base(self):
        lingua.installa()
        for codice in ("it", "en"):
            self.account.db.lingua = codice
            for comando in ("look", "help", "score", "inventory"):
                ricevuti = raccogli(self.char1)
                # i testi lunghi (help) passano da EvMore, che senza una
                # sessione non manda nulla: si raccoglie il testo li'
                pagine = lambda caller, testo, *a, **k: ricevuti.append(str(testo))
                with lingua.con_lingua(codice), mock.patch("evennia.utils.evmore.EvMore.__init__",
                                                           side_effect=pagine, autospec=False):
                    self.char1.execute_cmd(comando)
                testo = "\n".join(ricevuti)
                self.assertTrue(testo.strip(), f"{comando} in {codice}: nessuna risposta")
                for errore in ERRORI:
                    self.assertNotIn(errore, testo.lower(), f"{comando} in {codice}: {testo[:300]}")
                if comando == "help":
                    atteso, estraneo = ("Comandi", "Commands") if codice == "it" else ("Commands", "Comandi")
                    self.assertIn(atteso, testo)
                    self.assertNotIn(estraneo, testo)
