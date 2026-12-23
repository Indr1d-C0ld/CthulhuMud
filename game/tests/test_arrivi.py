"""Chi viene spostato vede la stanza d'arrivo una volta sola (23 dicembre
2026). Lo spostamento la mostra gia' (at_post_move): fuga, morte, tre
incantesimi, GOTO e YITHABDUCT facevano poi anche un LOOK.

Gli incantesimi del sogno hanno i loro test in test_magia.py."""

from unittest import mock

from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

from world import magic

DESCRIZIONE = "Una stanza d'arrivo con la carta da parati verde."


class TestArrivoMostratoUnaVolta(EvenniaTest):
    def setUp(self):
        super().setUp()
        self.arrivo = create.create_object("typeclasses.rooms.Room", key="Arrivo")
        self.arrivo.db.desc = DESCRIZIONE

    def _visto(self, chi, azione, *argomenti):
        """Quello che <chi> legge mentre <azione> lo sposta."""
        ricevuti = []

        def raccogli(text=None, *args, **kwargs):
            ricevuti.append(str(text[0] if isinstance(text, (tuple, list)) else text))

        with mock.patch.object(chi, "msg", raccogli):
            azione(*argomenti)
        return "\n".join(ricevuti)

    def _una_volta(self, tutto, frase, chi=None):
        self.assertEqual((chi or self.char1).location, self.arrivo)
        self.assertEqual(tutto.count(DESCRIZIONE), 1, tutto)
        self.assertEqual(tutto.count(frase), 1, tutto)
        self.assertLess(tutto.index(frase), tutto.index(DESCRIZIONE), tutto)

    def _comando(self, classe, chi, args=""):
        comando = classe()
        comando.caller, comando.args, comando.raw_string = chi, args, comando.key + args
        comando.cmdstring, comando.session, comando.account = comando.key, None, None
        comando.parse()
        comando.func()

    def _muori(self):
        from world.combat import gestisci_morte

        self.char1.db.hp = 0
        with mock.patch.object(self.char1.sessions, "count", return_value=1):
            gestisci_morte(self.char1, None)

    # ---- combattimento ----
    def test_fuga(self):
        from world.combat import tenta_fuga

        self.exit.destination = self.arrivo
        with mock.patch("world.combat.random.randint", return_value=100):
            self._una_volta(self._visto(self.char1, tenta_fuga, self.char1), "Fuggi verso")

    def test_morte(self):
        self.char1.db.respawn_room = self.arrivo
        self._una_volta(self._visto(self.char1, self._muori), "Ti risvegli, vivo")

    def test_morte_nella_stanza_di_rinascita(self):
        """Chi muore proprio li' ci si risveglia, e la rivede."""
        self.char1.db.respawn_room = self.char1.location = self.arrivo
        self._una_volta(self._visto(self.char1, self._muori), "Ti risvegli, vivo")

    def test_morte_senza_stanza_di_rinascita(self):
        """Nessuno spostamento: qui LOOK serve ancora."""
        self.char1.db.respawn_room = self.char1.db.recall_room = None
        self.char1.location = self.arrivo
        self._una_volta(self._visto(self.char1, self._muori), "Ti risvegli, vivo")

    # ---- magia ----
    def test_teletrasporto(self):
        with mock.patch.object(magic, "_stanza_a_caso", return_value=self.arrivo):
            tutto = self._visto(self.char1, magic._effetto_teleport, self.char2, self.char1, None)
        self._una_volta(tutto, "e poi sei altrove")

    def test_varco(self):
        self.char2.location = self.arrivo
        tutto = self._visto(self.char1, magic._effetto_gate, self.char1, self.char2, None)
        self._una_volta(tutto, "Ti materializzi accanto")

    def test_parola_di_richiamo(self):
        self.char1.db.ancora_psichica = self.arrivo
        tutto = self._visto(self.char1, magic._effetto_word_of_recall, self.char1, None, None)
        self._una_volta(tutto, "luogo che avevi ancorato")
        self.assertIsNone(self.char1.db.ancora_psichica)

    # ---- comandi ----
    def test_goto(self):
        from commands.cthulhu_staff import CmdGoto

        tutto = self._visto(self.char1, self._comando, CmdGoto, self.char1, f" #{self.arrivo.id}")
        self._una_volta(tutto, "Ti teletrasporti a")

    def test_yithabduct(self):
        """Chi legge e' il PNG posseduto, non il personaggio."""
        from commands.cthulhu_yithian import CmdYithAbduct

        self.arrivo.tags.add("yithian_library_respawn", category="start_room")
        veicolo = create.create_object("typeclasses.npcs.NPC", key="veicolo", location=self.room1)
        veicolo.db.yithian_originale = self.char1
        self._una_volta(self._visto(veicolo, self._comando, CmdYithAbduct, veicolo), "Biblioteca Yithiana", veicolo)
