"""Il tempo di grazia alla caduta della linea in combattimento (audit del
15 dicembre 2026, CMB-9; decisione dell'utente del 17 dicembre 2026):
world/grazia.py, Character.at_post_unpuppet/at_post_puppet/
ferma_combattimento, Account.at_disconnect, world/pk.py:e_scollegato.

La caduta della linea si simula con Account.unpuppet_object(sessione),
che e' cio' che Evennia fa a ogni disconnessione (ServerSession.at_disconnect)."""

import time
from unittest import mock

from evennia.scripts.taskhandler import TASK_HANDLER
from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

from world import grazia


class _Base(EvenniaTest):
    def setUp(self):
        super().setUp()
        self.char1.db.hp = self.char1.db.hp_max = 100
        self.char2.db.hp = self.char2.db.hp_max = 100
        self.ghoul = create.create_object("typeclasses.npcs.NPC", key="ghoul", location=self.room1, home=self.room1)
        self.ghoul.db.hp = self.ghoul.db.hp_max = 100
        self.ghoul.db.ostile = True
        self.account.characters.add(self.char1)
        self.account.puppet_object(self.session, self.char1)

    def _combatti(self):
        self.char1.avvia_combattimento(self.ghoul)
        self.ghoul.avvia_combattimento(self.char1)

    def _cade_la_linea(self):
        self.account.unpuppet_object(self.session)

    def _segno(self):
        return self.char1.attributes.get("grazia")["segno"]


class TestCadutaDellaLinea(_Base):
    def test_in_combattimento_resta_e_combatte(self):
        self._combatti()
        self._cade_la_linea()
        self.assertEqual(self.char1.location, self.room1)
        self.assertTrue(grazia.in_grazia(self.char1))
        self.assertIs(self.char1.db.combat_target, self.ghoul)
        self.assertTrue(self.char1.scripts.get("combat_round"))
        # nessuno lo vede collegato (WHO, regia: contano le sessioni)
        self.assertEqual(self.char1.sessions.count(), 0)
        dati = self.char1.attributes.get("grazia")
        self.assertAlmostEqual(dati["scadenza"] - time.time(), grazia.TEMPO_DI_GRAZIA_SECONDI, delta=2)
        self.assertIn(dati["compito"], TASK_HANDLER.tasks)

    def test_un_round_durante_la_grazia(self):
        from world.combat import risolvi_round

        self._combatti()
        self._cade_la_linea()
        with mock.patch("world.combat.random.uniform", return_value=0):
            risolvi_round(self.char1)
        self.assertLess(self.ghoul.db.hp, 100)
        self.assertIs(self.char1.db.combat_target, self.ghoul)

    def test_anche_se_solo_attaccato(self):
        """Chi e' attaccato e mancato non ha ancora un bersaglio, ma combatte."""
        self.ghoul.avvia_combattimento(self.char1)
        self._cade_la_linea()
        self.assertTrue(grazia.in_grazia(self.char1))

    def test_fuori_combattimento_esce_subito(self):
        self._cade_la_linea()
        self.assertIsNone(self.char1.location)
        self.assertEqual(self.char1.db.prelogout_location, self.room1)
        self.assertFalse(self.char1.attributes.has("grazia"))

    def test_tempo_zero_disattiva(self):
        self._combatti()
        with mock.patch.object(grazia, "TEMPO_DI_GRAZIA_SECONDI", 0):
            self._cade_la_linea()
        self.assertIsNone(self.char1.location)
        self.assertFalse(self.char1.attributes.has("grazia"))

    def test_rientro_riprende_il_controllo(self):
        self._combatti()
        self._cade_la_linea()
        compito = self.char1.attributes.get("grazia")["compito"]
        stanza = []
        with mock.patch.object(self.char2, "msg", side_effect=lambda *a, **k: stanza.append(str(a[0] if a else k.get("text")))):
            self.account.puppet_object(self.session, self.char1)
        self.assertIs(self.session.puppet, self.char1)
        self.assertEqual(self.char1.location, self.room1)
        self.assertIs(self.char1.db.combat_target, self.ghoul)
        self.assertFalse(self.char1.attributes.has("grazia"))
        self.assertNotIn(compito, TASK_HANDLER.tasks)
        self.assertEqual(len(self.char1.scripts.get("combat_round")), 1)
        self.assertFalse(any("entered the game" in r or "entra in gioco" in r for r in stanza), stanza)

    def test_scadenza_esce_dal_mondo(self):
        self._combatti()
        self._cade_la_linea()
        grazia.scadenza_grazia(self.char1, self._segno())
        self.assertIsNone(self.char1.location)
        self.assertEqual(self.char1.db.prelogout_location, self.room1)
        self.assertIsNone(self.char1.db.combat_target)
        self.assertIsNone(self.ghoul.db.combat_target)
        self.assertFalse(self.char1.scripts.get("combat_round"))
        self.assertFalse(self.char1.attributes.has("grazia"))

    def test_scadenza_vecchia_non_fa_nulla(self):
        """Ricollegato e caduto di nuovo: il compito della prima grazia non
        deve far uscire il personaggio durante la seconda."""
        self._combatti()
        self._cade_la_linea()
        vecchio = self._segno()
        self.account.puppet_object(self.session, self.char1)
        self._cade_la_linea()
        grazia.scadenza_grazia(self.char1, vecchio)
        self.assertEqual(self.char1.location, self.room1)
        self.assertTrue(grazia.in_grazia(self.char1))

    def test_fine_combattimento_esce_subito(self):
        self._combatti()
        self._cade_la_linea()
        segno = self._segno()
        with mock.patch("evennia.utils.delay") as rinvio:
            self.ghoul.ferma_combattimento()
            self.char1.ferma_combattimento()
        rinvio.assert_called()
        grazia._controlla_fine_combattimento(self.char1, segno)
        self.assertIsNone(self.char1.location)
        self.assertFalse(self.char1.attributes.has("grazia"))

    def test_resta_se_qualcuno_lo_attacca_ancora(self):
        self._combatti()
        self._cade_la_linea()
        segno = self._segno()
        self.char1.ferma_combattimento()
        grazia._controlla_fine_combattimento(self.char1, segno)
        self.assertEqual(self.char1.location, self.room1)
        self.assertTrue(grazia.in_grazia(self.char1))

    def test_morte_durante_la_grazia(self):
        """CMB-11: la morte da scollegato non lo rimette nel mondo."""
        from world.combat import gestisci_morte

        respawn = create.create_object("typeclasses.rooms.Room", key="Infermeria")
        self.char1.db.respawn_room = respawn
        self._combatti()
        self._cade_la_linea()
        segno = self._segno()
        gestisci_morte(self.char1, self.ghoul)
        self.assertIsNone(self.char1.location)
        self.assertEqual(self.char1.db.prelogout_location, respawn)
        grazia._controlla_fine_combattimento(self.char1, segno)
        self.assertFalse(self.char1.attributes.has("grazia"))
        # al rientro e' nella stanza di respawn, non nello scontro
        self.account.puppet_object(self.session, self.char1)
        self.assertEqual(self.char1.location, respawn)

    def test_pulizia_all_avvio(self):
        self._combatti()
        self._cade_la_linea()
        self.assertEqual(grazia.ripulisci_all_avvio(), 0)
        self.assertEqual(self.char1.location, self.room1)
        dati = self.char1.attributes.get("grazia")
        dati["scadenza"] = time.time() - 60
        self.char1.attributes.add("grazia", dati)
        self.assertEqual(grazia.ripulisci_all_avvio(), 1)
        self.assertIsNone(self.char1.location)
        self.assertFalse(self.char1.attributes.has("grazia"))

    def test_avviso_al_rientro(self):
        self._combatti()
        self._cade_la_linea()
        with mock.patch.object(self.account, "msg") as msg:
            grazia.avviso_al_rientro(self.account, self.session)
        testo = str(msg.call_args[0][0])
        self.assertIn(self.char1.key, testo)
        self.assertIn("|wic|n", testo)


class TestAttaccabile(_Base):
    def test_solo_da_chi_combatte_gia(self):
        from world.pk import e_scollegato, puo_aggredire, uccidi_o_murder

        self._combatti()
        self._cade_la_linea()
        self.assertFalse(e_scollegato(self.char1, self.ghoul))
        self.assertTrue(puo_aggredire(self.ghoul, self.char1)[0])
        # un terzo non comincia un combattimento con chi non c'e'
        self.assertTrue(e_scollegato(self.char1, self.char2))
        with mock.patch("world.pk.e_newbie", return_value=False):
            ok, messaggio = uccidi_o_murder(self.char2, self.char1, comando_murder=False)
        self.assertFalse(ok)
        self.assertIn("non e' in gioco", str(messaggio))
        self.assertFalse(puo_aggredire(self.char2, self.char1)[0])
        # senza attaccante, come prima (MAG-8, MAG-9)
        self.assertTrue(e_scollegato(self.char1))

    def test_collegato_resta_attaccabile(self):
        from world.pk import e_scollegato

        self.assertFalse(e_scollegato(self.char1, self.char2))


class TestYithiano(_Base):
    def test_corpo_vero_in_combattimento_resta(self):
        """MAG-7 + CMB-9: la mente nel PNG, il corpo vero combatte; cade la
        linea: il PNG resta libero, il corpo vero resta per la grazia."""
        veicolo = create.create_object("typeclasses.npcs.NPC", key="veicolo", location=self.room2, home=self.room2)
        veicolo.locks.add(f"puppet:id({self.account.id})")
        veicolo.db.yithian_originale = self.char1
        self.char1.db.mente_altrove = veicolo
        self.account.puppet_object(self.session, veicolo)
        self.assertEqual(self.char1.location, self.room1)
        self._combatti()
        self.session.at_disconnect("")
        self.assertEqual(self.char1.location, self.room1)
        self.assertTrue(grazia.in_grazia(self.char1))
        self.assertIsNone(self.char1.db.mente_altrove)
        self.assertIsNone(veicolo.db.yithian_originale)
        self.assertIs(self.account.db._last_puppet, self.char1)


class TestRegolazione(EvenniaTest):
    def test_regolazione_della_regia(self):
        from world.regia import regolazioni

        self.assertIn("TEMPO_DI_GRAZIA_SECONDI", regolazioni.PER_CHIAVE)
        voce = regolazioni.PER_CHIAVE["TEMPO_DI_GRAZIA_SECONDI"]
        self.assertEqual(regolazioni._modulo(voce), grazia)


class TestRevisioneTornata7(EvenniaTest):
    """Difetti trovati dalla revisione indipendente della tornata 7."""

    def test_attaccato_e_mancato_e_in_combattimento(self):
        """Chi e' attaccato e non ha ancora un bersaglio suo non puo'
        usare QUIT, OOC, IC o CHARDELETE: altrimenti resterebbe nel mondo
        a combattere da solo nel tempo di grazia."""
        from commands.cthulhu_account import in_combattimento

        png = create.create_object("typeclasses.npcs.NPC", key="Bestia", location=self.room1)
        self.assertFalse(in_combattimento(self.char1))
        png.db.combat_target = self.char1
        self.assertIsNone(self.char1.db.combat_target)
        self.assertTrue(in_combattimento(self.char1))

    def test_mostro_non_aggredisce_chi_non_c_e(self):
        """Un mostro aggressivo non comincia un combattimento con un
        giocatore senza sessione (anche nel tempo di grazia)."""
        from world.mostri import tenta_aggro

        png = create.create_object("typeclasses.npcs.NPC", key="Ghoul", location=self.room1)
        png.db.attacca_a_vista = True
        png.db.livello = 50
        self.char2.db.professions = {"universitario": 5}  # oltre LIVELLO_PRIMI_PASSI
        self.assertEqual(self.char2.sessions.count(), 0)
        self.assertFalse(tenta_aggro(png, self.char2))
        self.assertIsNone(png.db.combat_target)


class TestDecisioniDel22Dicembre(_Base):
    """Decisioni dell'utente del 22 dicembre 2026: nessun mostro nuovo
    contro chi e' in grazia, e nessuna grazia allo spegnimento."""

    def _mostro(self, nome):
        mostro = create.create_object("typeclasses.npcs.NPC", key=nome, location=self.room1)
        mostro.db.hp = mostro.db.hp_max = 100
        mostro.db.ostile = True
        mostro.db.bestiario_chiave = "ghoul"
        return mostro

    def test_nessun_mostro_accorre_contro_chi_e_in_grazia(self):
        self.ghoul.db.bestiario_chiave = "ghoul"
        altro = self._mostro("altro ghoul")
        self.ghoul.avvia_combattimento(self.char1)   # attaccato e mancato
        self._cade_la_linea()
        self.assertTrue(grazia.in_grazia(self.char1))
        self.char1.avvia_combattimento(self.ghoul)   # il contrattacco
        self.assertIs(self.char1.db.combat_target, self.ghoul)
        self.assertIsNone(altro.db.combat_target)

    def test_chi_e_collegato_li_richiama_ancora(self):
        self.ghoul.db.bestiario_chiave = "ghoul"
        altro = self._mostro("altro ghoul")
        self.char1.avvia_combattimento(self.ghoul)
        self.assertIs(altro.db.combat_target, self.char1)

    def test_la_follia_altrui_non_lo_attacca(self):
        from world.pk import e_scollegato

        self._combatti()
        self._cade_la_linea()
        self.assertTrue(e_scollegato(self.char1, self.char2))
        from world import sanita

        visti = []
        with mock.patch("world.sanita.random.choice", side_effect=lambda voci: visti.extend(voci) or voci[0]), \
                mock.patch.object(self.char2, "avvia_combattimento"):
            sanita.applica_azione_erratica(self.char2, "attacca_a_caso")
        self.assertIn(self.ghoul, visti)
        self.assertNotIn(self.char1, visti)

    def test_spegnimento_senza_grazia(self):
        self.addCleanup(setattr, grazia, "IN_SPEGNIMENTO", False)
        self._combatti()
        self.char2.at_server_shutdown()   # Evennia lo chiama su tutti gli oggetti
        self._cade_la_linea()
        self.assertIsNone(self.char1.location)
        self.assertEqual(self.char1.db.prelogout_location, self.room1)
        self.assertFalse(self.char1.attributes.has("grazia"))
        self.assertIsNone(self.char1.db.combat_target)
        self.assertIsNone(self.ghoul.db.combat_target)

    def test_il_reload_non_e_uno_spegnimento(self):
        self.char1.at_server_reload()
        self.assertFalse(grazia.IN_SPEGNIMENTO)
