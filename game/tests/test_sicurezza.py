"""Le difese del bordo pubblico e del testo dei giocatori (audit del 15
dicembre 2026: SIS-2, ACC-3, ACC-4, ACC-6, ACC-7, ACC-9, ACC-13, ACC-14)."""

import time

from django.test import SimpleTestCase
from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

from server.conf.inputfuncs import ripulisci_testo
from world import ban


class TestTestoDeiGiocatori(SimpleTestCase):
    """ACC-4: link MXP, a capo e sequenze di controllo."""

    def test_link_mxp_anche_annidati(self):
        for testo in ("|lcquit|ltclicca|le",
                      "|l|lca|ltc|lechardelete Caio|ltclicca|le",
                      "|l|l|lca|ltc|le|ltc|lequit|ltx|le"):
            pulito = ripulisci_testo(testo)
            self.assertNotIn("|l", pulito.replace("||", ""), testo)

    def test_a_capo_e_controllo(self):
        self.assertEqual(ripulisci_testo("a|/b|-c"), "abc")
        self.assertEqual(ripulisci_testo("a\tb\x00c\x1b\nd"), "a bc d")
        self.assertEqual(ripulisci_testo("\x1b[2J\x1b]0;titolo\x07x"), "[2J]0;titolox")

    def test_colori_e_lettere_restano(self):
        self.assertEqual(ripulisci_testo("|rrosso|n e |555colori|n"), "|rrosso|n e |555colori|n")
        self.assertEqual(ripulisci_testo("perché ☠ Zoë"), "perché ☠ Zoë")


class TestBan(SimpleTestCase):
    """SIS-2, ACC-7: ban per nome, per indirizzo, IPv4 mappati, reti."""

    def test_indirizzi(self):
        self.assertEqual(ban.normalizza_indirizzo("::ffff:10.0.0.5"), "10.0.0.5")
        self.assertEqual(ban.normalizza_indirizzo(("10.0.0.5", 4000)), "10.0.0.5")
        self.assertTrue(ban.indirizzo_corrisponde("::ffff:10.0.0.5", "10.0.0.5"))
        self.assertTrue(ban.indirizzo_corrisponde("10.0.0.5", "10.0.0.*"))
        self.assertTrue(ban.indirizzo_corrisponde("10.0.3.9", "10.0.0.0/16"))
        self.assertTrue(ban.indirizzo_corrisponde("2001:db8::7", "2001:db8::/32"))
        self.assertFalse(ban.indirizzo_corrisponde("10.1.0.5", "10.0.0.0/16"))
        self.assertIsNone(ban.interpreta_indirizzo("caio"))
        self.assertIsNone(ban.interpreta_indirizzo("300.1.1.1"))
        self.assertTrue(ban.e_loopback("127.0.0.1"))
        self.assertTrue(ban.e_loopback("*.*.*.*"))

    def test_voci(self):
        voci = [ban.nuova_voce(nome="Caio", motivo="spam"), ban.nuova_voce(indirizzo="10.9.0.0/16")]
        self.assertTrue(ban.e_bandito(nome="caio", voci=voci))
        self.assertTrue(ban.e_bandito(nome="CAIO ", voci=voci))
        self.assertTrue(ban.e_bandito(indirizzo="::ffff:10.9.8.7", voci=voci))
        self.assertFalse(ban.e_bandito(nome="tizio", indirizzo="10.8.0.1", voci=voci))

    def test_argomento(self):
        self.assertEqual(ban.interpreta_argomento("caio : spam"), ("caio", "spam"))
        self.assertEqual(ban.interpreta_argomento("caio:spam continuo"), ("caio", "spam continuo"))
        self.assertEqual(ban.interpreta_argomento("2001:db8::7 : motivo"), ("2001:db8::7", "motivo"))


class _SessioneFinta:
    def __init__(self, indirizzo, autenticata=False):
        self.address = indirizzo
        self.logged_in = autenticata


class TestChatPrimaDelLogin(EvenniaTest):
    """ACC-6: i limiti valgono per indirizzo, non per connessione."""

    def setUp(self):
        super().setUp()
        import world.chat_pre_login as cpl

        self.cpl = cpl
        cpl._INVII_PER_INDIRIZZO.clear()
        cpl._INVII_TUTTI[:] = []

    def test_riconnettersi_non_azzera(self):
        primo = self.cpl._controlla_limiti(_SessioneFinta("10.0.0.1"), "ciao")
        secondo = self.cpl._controlla_limiti(_SessioneFinta("10.0.0.1"), "ciao di nuovo")
        self.assertIsNone(primo)
        self.assertIsNotNone(secondo)
        self.assertIsNone(self.cpl._controlla_limiti(_SessioneFinta("10.0.0.2"), "altro indirizzo"))

    def test_limite_al_minuto_e_tetto(self):
        ora = time.time()
        self.cpl._INVII_PER_INDIRIZZO["10.0.0.3"] = [ora - 50 + i for i in range(self.cpl.MESSAGGI_PER_MINUTO)]
        self.assertIsNotNone(self.cpl._controlla_limiti(_SessioneFinta("10.0.0.3"), "uno di troppo"))
        self.cpl._INVII_PER_INDIRIZZO.clear()
        passati = sum(self.cpl._controlla_limiti(_SessioneFinta(f"10.1.0.{i}"), "x") is None for i in range(30))
        self.assertEqual(passati, self.cpl.MESSAGGI_PER_MINUTO_TUTTI)

    def test_troppo_lungo(self):
        self.assertIsNotNone(self.cpl._controlla_limiti(_SessioneFinta("10.0.0.4"), "x" * 301))


class TestNomi(EvenniaTest):
    """ACC-13: lettere latine, da 3 a 20, niente nomi riservati."""

    def test_nomi(self):
        from world.chargen_menu import _errore_validita_nome

        rifiutati = ("Αdmin", "Admin", "Ádmin", "Adm1n", "Staff", "Z" * 21, "Ab", "Jean-Luc", "Ca io", "")
        accettati = ("Nathaniel", "Zoë", "Lucía", "Ottilie")
        for nome in rifiutati:
            self.assertIsNotNone(_errore_validita_nome(self.char1, nome), nome)
        for nome in accettati:
            self.assertIsNone(_errore_validita_nome(self.char1, nome), nome)

    def test_nomi_generati_validi(self):
        """Tutti i nomi che il generatore casuale puo' proporre passano."""
        from world.chargen_menu import _errore_validita_nome
        from world.nomi_generazione import _NOMI_PER_POOL

        nomi = {n for maschili, femminili in _NOMI_PER_POOL.values() for n in (*maschili, *femminili)}
        self.assertGreater(len(nomi), 100)
        for nome in sorted(nomi):
            self.assertIsNone(_errore_validita_nome(self.char1, nome), nome)


class TestCanali(EvenniaTest):
    """ACC-9 e ACC-14."""

    def setUp(self):
        super().setUp()
        self.canale = create.create_channel("canaleprova", typeclass="typeclasses.channels.Channel")

    def test_crearli_e_dello_staff(self):
        from commands.cthulhu_channels import CmdChannel

        self.assertIn("manage:perm(Builder)", CmdChannel.locks)
        self.assertNotIn("manage:all()", CmdChannel.locks)

    def test_limite_di_frequenza(self):
        giocatore = self.char2          # account2 e' un Player; account e' Developer
        giocatore.ndb.canali_invii = None
        self.assertFalse(self.canale._troppo_in_fretta([giocatore]))
        self.assertTrue(self.canale._troppo_in_fretta([giocatore]))   # meno di un secondo dopo
        giocatore.ndb.canali_invii = [time.time() - 20 + i for i in range(self.canale.MASSIMO_IN_FINESTRA)]
        self.assertTrue(self.canale._troppo_in_fretta([giocatore]))
        giocatore.ndb.canali_invii = [time.time() - 40]
        self.assertFalse(self.canale._troppo_in_fretta([giocatore]))

    def test_lo_staff_non_e_frenato(self):
        self.account2.permissions.add("Builder")
        self.char2.ndb.canali_invii = None
        for _ in range(5):
            self.assertFalse(self.canale._troppo_in_fretta([self.char2]))


class TestPose(EvenniaTest):
    """ACC-3: il testo di un giocatore non fa da formato ai messaggi di stanza."""

    def test_graffe_non_formattano(self):
        ricevuti = []
        self.char2.msg = lambda text=None, *a, **k: ricevuti.append(str(text[0] if isinstance(text, tuple) else text))
        inizio = time.time()
        self.char1.execute_cmd("pose {you:>99999999} e {0.__class__}")
        self.assertLess(time.time() - inizio, 2)
        testo = " ".join(ricevuti)
        self.assertIn("{you:>99999999}", testo.replace("{{", "{").replace("}}", "}"))
