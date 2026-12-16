"""Le due lingue (audit del 15 dicembre 2026, voci LIN e DOC-4, DOC-17,
DOC-18, DOC-19): un test per ogni correzione che si presta."""

from unittest import mock

from django.test import SimpleTestCase
from django.utils import translation
from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

from world import lingua
from world.lingua import T, TN, Testo, con_lingua, lingua_attiva


class TestMotore(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        lingua.installa()

    def test_lin7_slicing_lunghezza_in_ordine(self):
        nome = T("Conoscenza delle Terre del Sogno", "Dreamlands")  # nato in italiano
        with con_lingua("en"):
            self.assertEqual(str(nome[:5]), "Dream")
            self.assertEqual(len(nome), len("Dreamlands"))
            self.assertIn("Dream", nome)
            self.assertEqual(nome.split(), ["Dreamlands"])
            self.assertTrue(nome.startswith("Dream"))
            ordinati = sorted([T("zeta", "alpha"), T("alfa", "zulu")])
            self.assertEqual([str(x) for x in ordinati], ["alpha", "zulu"])
            from evennia.utils import utils

            self.assertTrue(str(utils.crop(T("x" * 50, "Knowledge of history " * 3), 30)).startswith("Knowledge"))
        # lo slicing resta bilingue
        pezzo = nome[:5]
        self.assertIsInstance(pezzo, Testo)
        self.assertEqual((pezzo.per("it"), pezzo.per("en")), ("Conos", "Dream"))
        # uguaglianza e hash restano quelli della nascita
        self.assertEqual(nome, "Conoscenza delle Terre del Sogno")
        self.assertEqual(hash(nome), hash("Conoscenza delle Terre del Sogno"))

    def test_lin2_costanti_di_classe_e_predefiniti(self):
        from evennia.objects.objects import DefaultCharacter, DefaultExit, DefaultObject, DefaultRoom
        from evennia.server.sessionhandler import ServerSessionHandler
        from evennia.server.throttle import Throttle

        for classe in (DefaultObject, DefaultCharacter, DefaultRoom, DefaultExit):
            self.assertIsInstance(classe.default_description, Testo, classe)
        self.assertEqual(DefaultCharacter.default_description.per("en"), "This is a character.")
        self.assertNotEqual(DefaultCharacter.default_description.per("it"), "This is a character.")
        self.assertIsInstance(Throttle.error_msg, Testo)
        motivo = ServerSessionHandler.disconnect_duplicate_sessions.__defaults__[0]
        self.assertIsInstance(motivo, Testo)
        self.assertIn("Disconnessione", motivo.per("it"))
        self.assertTrue(getattr(ServerSessionHandler.disconnect, "_bilingue", False))

    def test_lin3_testo_nelle_collezioni_gia_salvate(self):
        import evennia.utils.dbserialize as dbserialize
        from evennia.utils.dbserialize import _SaverDict, _SaverList

        lista = _SaverList()
        lista._data = ["ciao", T("mondo", "world")]
        self.assertEqual(dbserialize.to_pickle(lista), ["ciao", "mondo"])
        diz = _SaverDict()
        diz._data = {"k": T("mondo", "world"), "l": [T("dentro", "inside")]}
        self.assertEqual(dbserialize.to_pickle(diz), {"k": "mondo", "l": ["dentro"]})
        self.assertEqual(dbserialize.to_pickle({T("chiave", "key"): 1}), {"chiave": 1})
        self.assertIs(type(dbserialize.to_pickle(lista)[1]), str)

    def test_lin11_plurali(self):
        self.assertEqual(TN(1, "{n} punto", "{n} punti", "{n} point", "{n} points").format(n=1).per("en"), "1 point")
        self.assertEqual(TN(3, "{n} punto", "{n} punti", "{n} point", "{n} points").format(n=3).per("it"), "3 punti")

    def test_dc19_categorie_dell_aiuto(self):
        from commands.cthulhu_help import categoria_per

        self.assertEqual(categoria_per("General", "it"), "generale")
        self.assertEqual(categoria_per("Generale", "it"), "generale")
        self.assertEqual(categoria_per("Generale", "en"), "general")
        self.assertEqual(categoria_per("system", "it"), "sistema")
        self.assertEqual(categoria_per("CthulhuMud", "it"), "cthulhumud")

    def test_doc17_categorie_del_sito(self):
        from web.lingua_web import categoria_aiuto, categoria_canonica

        self.assertEqual(categoria_canonica("General"), "generale")
        self.assertEqual(categoria_canonica("comms"), "comunicazioni")
        self.assertEqual(categoria_canonica("CthulhuMud"), "cthulhumud")
        with translation.override("it"):
            self.assertEqual(str(categoria_aiuto("admin")), "Amministrazione")
            self.assertEqual(str(categoria_aiuto("building")), "Costruzione")
        with translation.override("en"):
            self.assertEqual(str(categoria_aiuto("amministrazione")), "Admin")


class TestLinguaAttiva(EvenniaTest):
    """LIN-1: la lingua di chi scrive non resta attiva dopo l'ingresso."""

    def test_data_in_ripristina(self):
        from evennia.server.serversession import ServerSession as Base

        from server.conf.serversession import ServerSession

        self.account.db.lingua = "en"
        visto = []
        sessione = ServerSession()
        sessione.sessid, sessione.logged_in, sessione.account = 99, True, self.account
        with mock.patch.object(Base, "data_in", lambda self_, **kw: visto.append(lingua_attiva())):
            ServerSession.data_in(sessione, oob=((), {}))
        self.assertEqual(visto, ["en"])
        self.assertEqual(lingua_attiva(), "it")

    def test_accesso_ripristina(self):
        from evennia.contrib.rpg.character_creator.character_creator import ContribChargenAccount

        self.account.db.lingua = "en"
        visto = []
        with mock.patch.object(ContribChargenAccount, "at_post_login",
                               lambda self_, session=None, **kw: visto.append(lingua_attiva())):
            self.account.at_post_login(session=None)
        self.assertEqual(visto, ["en"])
        self.assertEqual(lingua_attiva(), "it")

    def test_lin8_scelta_all_ingresso_diventa_preferenza(self):
        sessione = mock.MagicMock()
        sessione.ndb.lingua = "en"
        self.account.attributes.remove("lingua")
        self.account._allinea_lingua(sessione)
        self.assertEqual(self.account.db.lingua, "en")


class TestMondo(EvenniaTest):
    def setUp(self):
        super().setUp()
        lingua.installa()

    def test_lin2_descrizione_predefinita_nella_lingua_di_chi_guarda(self):
        self.char1.attributes.remove("desc")
        self.char2.db.lingua_giocatore = "en"
        with mock.patch("world.lingua.lingua_di", return_value="en"), \
                mock.patch("typeclasses.objects.lingua_di", return_value="en"):
            desc = self.char1.get_display_desc(self.char2)
        self.assertEqual(Testo.per(desc, "en"), "This is a character.")

    def test_lin6_possesso_di_un_png(self):
        from world.lingua import imposta_inglese

        png = create.create_object("typeclasses.npcs.NPC", key="un manichino da allenamento", location=self.room1)
        imposta_inglese(png, nome="a training dummy")
        with mock.patch.object(png, "msg") as msg, mock.patch.object(png, "at_look", return_value=""):
            png.at_post_puppet()
        primo = msg.call_args_list[0].args[0]
        self.assertIn("a training dummy", primo.per("en"))
        self.assertIn("un manichino da allenamento", primo.per("it"))

    def test_lin11_oggetti_uguali_e_uscite(self):
        from world.lingua import porta, verso

        sasso = create.create_object("typeclasses.objects.Object", key="il sasso", location=self.room1)
        self.assertEqual(sasso.get_numbered_name(2, self.char1, return_string=True), "il sasso (x2)")
        uscita = create.create_object("typeclasses.exits.Exit", key="atrio", location=self.room1,
                                      destination=self.room2)
        uscita.db.nome_en = "entrance hall"
        nord = create.create_object("typeclasses.exits.Exit", key="nord", location=self.room1,
                                    destination=self.room2)
        nord.db.nome_en = "north"
        self.assertEqual(verso(uscita).per("en"), "toward entrance hall")
        self.assertEqual(verso(nord).per("en"), "north")
        self.assertEqual(porta(uscita, True).per("en"), "The door to entrance hall")
        self.assertEqual(porta(nord).per("en"), "the north door")
        self.assertEqual(porta(nord, True).per("it"), "Nord")


class TestComandiEAiuto(EvenniaTest):
    def _cmdset(self, nome):
        from commands import default_cmdsets

        cs = getattr(default_cmdsets, nome)()
        cs.at_cmdset_creation()
        return cs

    def test_lin5_doc18_ogni_comando_ha_l_aiuto_nelle_due_lingue(self):
        """Nei cmdset del personaggio e dell'account non resta nessun
        comando con l'aiuto in una lingua sola (HELP, NICK e i comandi di
        sistema di Evennia erano solo in inglese)."""
        senza = []
        for nome in ("CharacterCmdSet", "AccountCmdSet"):
            for cmd in self._cmdset(nome).commands:
                if not getattr(cmd, "help_en", None) or not (cmd.__doc__ or "").strip():
                    senza.append((nome, cmd.key, type(cmd).__module__))
        self.assertEqual(senza, [])

    def test_lin5_l_aiuto_dell_account_e_il_nostro(self):
        from commands.cthulhu_help import CmdHelp
        from commands.cthulhu_nick import CmdNick

        tipi = {cmd.key: type(cmd) for cmd in self._cmdset("AccountCmdSet").commands}
        self.assertIs(tipi["help"], CmdHelp)
        self.assertIs(tipi["nick"], CmdNick)

    def test_doc4_comandi_dell_account_in_italiano(self):
        alias = {cmd.key: set(cmd.aliases) for cmd in self._cmdset("AccountCmdSet").commands}
        for chiave, italiano in (("who", "chi"), ("quit", "esci"), ("page", "scrivi"), ("ic", "gioca"),
                                 ("ooc", "fuoripersonaggio"), ("charcreate", "creapersonaggio"),
                                 ("help", "aiuto"), ("look", "guarda")):
            self.assertIn(italiano, alias[chiave], chiave)

    def test_lin4_niente_collisioni_ne_alias_ooc(self):
        from world.canali import CANALI
        from world.comandi_italiano import verifica_collisioni

        gossip = [alias for nome, alias, _d, _l in CANALI if nome == "gossip"][0]
        self.assertNotIn("ooc", gossip)
        self.assertEqual(verifica_collisioni(), [])

    def test_lin4_alias_ooc_ripulito_e_segnalato(self):
        from world.canali import togli_alias_dismessi
        from world.comandi_italiano import verifica_collisioni

        canale = create.create_channel("gossip", aliases=["ooc", "."], locks="send:all();listen:all()")
        canale.connect(self.account)
        canale.add_user_channel_alias(self.account, "ooc")
        self.assertTrue(any("'ooc'" in p for p in verifica_collisioni()))
        self.assertEqual(togli_alias_dismessi(), 1)
        self.assertNotIn("ooc", canale.aliases.all())
        self.assertIsNone(self.account.nicks.get("ooc", category="channel"))
        self.assertEqual(verifica_collisioni(), [])


class TestRevisioneTornata4(EvenniaTest):
    """Difetti trovati dalla revisione indipendente della tornata 4."""

    def test_professione_con_il_nome_originale(self):
        from commands.cthulhu import _trova_professione_per_nome

        trovata = _trova_professione_per_nome("mi-go scientist")
        self.assertIsNotNone(trovata)
        self.assertEqual(_trova_professione_per_nome("migo scientist"), trovata)
        self.assertEqual(_trova_professione_per_nome("Scienziato Mi-Go"), trovata)

    def test_nome_numerato_alla_stanza(self):
        from commands.cthulhu import _nome_numerato
        from world.lingua import rendi

        testo = str(rendi(_nome_numerato(self.obj1, 2), "en"))
        self.assertTrue(testo.endswith("(x2)"), testo)
        self.assertFalse(testo.startswith("2 "), testo)
        self.assertIs(_nome_numerato(self.obj1, 1), self.obj1)
