"""Le allucinazioni di chi ha perso la ragione (mondo vivo, seconda
tornata, 23 dicembre 2026). Vedi world/allucinazioni.py."""

import random
import re
import time
from unittest import mock

from evennia.utils import create

from commands.cthulhu import CmdKill, CmdLook
from tests.test_mondo_vivo import _Base
from world import allucinazioni as al, sanita
from world.lingua import Testo, con_lingua


class _Folle(_Base):
    def setUp(self):
        super().setUp()
        self.char1.db.active_profession = "academic"
        self.char1.db.sanity = 20
        self.char1.db.allucinazioni_spiegate = True


class TestTesti(_Base):
    def test_due_lingue_e_niente_che_inganni_il_gioco(self):
        testi = [*al.SUONI, *al.VOCI, *al.SGUARDI, *(t for g in al.SUONI_DEI_LUOGHI.values() for t in g)]
        for p in al.PRESENZE.values():
            testi += [p["nome"], p["arriva"], p["guarda"], p["svanisce"]]
        self.assertEqual(len({t.per("it") for t in testi}), len(testi))
        vietate = re.compile(r"\b(nord|sud|north|south|uscit[ae]|exits?|hp|oro|gold|indizi?o?|clues?)\b", re.I)
        for t in testi:
            self.assertIsInstance(t, Testo)
            self.assertNotEqual(t.per("it"), t.per("en"))
            for lingua in ("it", "en"):
                self.assertIsNone(vietate.search(t.per(lingua)), t.per(lingua))
                t.per(lingua).format(nome="X", chi="Y")

    def test_la_voce_d_aiuto_promessa_esiste(self):
        """La spiegazione rimanda a AIUTO SANITA / HELP SANITY."""
        from world.help_entries import HELP_ENTRY_DICTS

        voce = next(v for v in HELP_ENTRY_DICTS if v["key"] == "sanity")
        self.assertIn("sanita", voce["aliases"])
        self.assertIn("|wTERAPIA|n", voce["text"])
        self.assertIn("|wTHERAPY|n", voce["text_en"])
        self.assertIn("AIUTO SANITA", al.SPIEGAZIONE.per("it"))
        self.assertIn("HELP SANITY", al.SPIEGAZIONE.per("en"))

    def test_ogni_area_aperta_ha_i_suoi_suoni(self):
        from world import meteo

        self.assertEqual(set(al.SUONI_DEI_LUOGHI), set(meteo.NOMI_AREE) | {"chiuso"})


class TestQuando(_Folle):
    def test_gravita_dalle_soglie_regolabili(self):
        for valore, atteso in ((100, 0), (31, 0), (30, 1), (11, 1), (10, 2), (0, 2), (None, 0)):
            self.char1.db.sanity = valore
            self.assertEqual(al.gravita(self.char1), atteso, valore)
        self.char1.db.sanity = 40
        with mock.patch.object(sanita, "SOGLIA_ERRATICO", 50):
            self.assertEqual(al.gravita(self.char1), 1)
        self.char1.db.stati = {"allucinato": True}
        self.assertEqual(al.gravita(self.char1), 2)

    def test_non_disturba(self):
        c = self.char1
        self.assertTrue(al.puo_allucinare(c))
        c.db.combat_target = self.char2
        self.assertFalse(al.puo_allucinare(c))
        c.db.combat_target = None
        c.db.posizione = "dormendo"
        self.assertFalse(al.puo_allucinare(c))
        c.db.posizione = "in_piedi"
        c.ndb._evmenu = object()
        self.assertFalse(al.puo_allucinare(c))
        c.ndb._evmenu = None
        self.room1.db.indagine = "caso_fossa"
        self.assertFalse(al.puo_allucinare(c))
        self.room1.db.indagine = None
        c.db.hp = 0
        self.assertFalse(al.puo_allucinare(c))

    def test_tace_dove_un_caso_aperto_ha_qualcosa(self):
        from world.indagini import casi

        caso = casi()[0]
        self.room1.tags.add(next(iter(caso.battute)), category="arkham_building")
        self.assertTrue(al.puo_allucinare(self.char1))
        with mock.patch("world.indagini.casi_in_corso", return_value=[caso]):
            self.assertFalse(al.puo_allucinare(self.char1))

    def test_il_giro(self):
        with mock.patch("typeclasses.scripts.personaggi_in_gioco", return_value=[self.char1, self.char2]), \
                mock.patch.object(al, "provoca") as provoca:
            self.char2.db.active_profession, self.char2.db.sanity = "academic", 90
            for tiro, attese in ((20, 1), (21, 0)):
                provoca.reset_mock()
                with mock.patch("random.randint", return_value=tiro):
                    al.tick_allucinazioni()
                self.assertEqual(provoca.call_count, attese, tiro)
            provoca.reset_mock()
            with mock.patch.object(al, "PROBABILITA_ALLUCINAZIONE", 0):
                for _ in range(50):
                    al.tick_allucinazioni()
            provoca.assert_not_called()


class TestCheCosa(_Folle):
    def test_la_vede_solo_lui_e_non_toglie_niente(self):
        c = self.char1
        prima = (c.db.hp, c.db.gold, c.db.sanity, c.db.xp, c.location, list(c.contents))
        testo_altri = []
        with mock.patch.object(self.char2, "msg", lambda *a, **k: testo_altri.append(a)), \
                mock.patch("world.illuminazione.si_vede", return_value=True):
            for _ in range(60):
                self.assertTrue(self._visto(c, al.provoca, c, 2).strip())
        self.assertEqual(testo_altri, [])
        self.assertEqual(prima, (c.db.hp, c.db.gold, c.db.sanity, c.db.xp, c.location, list(c.contents)))

    def test_nessun_dato_gmcp(self):
        with mock.patch("world.gmcp.invia_vitali") as barre, mock.patch.object(self.char1, "msg") as msg:
            for tipo in al._TIPI:
                al.provoca(self.char1, 2, tipo)
        barre.assert_not_called()
        for chiamata in msg.call_args_list:
            self.assertEqual((len(chiamata.args), chiamata.kwargs), (1, {}))

    def test_non_si_ripete(self):
        testi = [self._visto(self.char1, al.provoca, self.char1, 1, "voce") for _ in range(len(al.VOCI))]
        self.assertEqual(len(set(testi)), len(al.VOCI))

    def test_sguardi_solo_su_png_qualunque(self):
        self.assertIsNone(al._sguardo(self.char1))   # c'e' char2, un giocatore
        npc = create.create_object("typeclasses.npcs.NPC", key="un passante", location=self.room1)
        npc.db.indagine = "x"
        self.assertIsNone(al._sguardo(self.char1))
        npc.db.indagine = None
        self.assertIn("un passante", al._sguardo(self.char1).per("it"))
        npc.delete()
        self.assertEqual(al.provoca(self.char1, 1, "sguardo"), "suono")

    def test_al_buio_si_sente_soltanto(self):
        with mock.patch("world.illuminazione.si_vede", return_value=False):
            tipi = {al.provoca(self.char1, 2) for _ in range(40)}
        self.assertEqual(tipi, {"suono", "voce"})

    def test_la_prima_volta_spiega(self):
        c = self.char1
        c.db.allucinazioni_spiegate = None
        visto = self._visto(c, al.provoca, c, 1, "voce")
        self.assertIn("TERAPIA", visto)
        self.assertIn("20", visto)
        self.assertNotIn("TERAPIA", self._visto(c, al.provoca, c, 1, "voce"))
        c.db.allucinazioni_spiegate = None
        c.db.sanity = 80   # l'incantesimo su un sano di mente
        self.assertNotIn("TERAPIA", self._visto(c, al.provoca, c, 2, "voce"))
        self.assertIsNone(c.db.allucinazioni_spiegate)


class TestPresenze(_Folle):
    def _presenza(self, chiave="cane"):
        self.char1.ndb.allucinazione = {
            "chiave": chiave, "stanza": self.room1.id, "fino_a": time.time() + 60}

    def test_fra_i_presenti_solo_per_chi_la_vede(self):
        prima = self.room1.get_display_characters(self.char1)
        self._presenza()
        self.assertIn("un cane nero seduto", self.room1.return_appearance(self.char1))
        self.assertNotIn("cane nero", self.room1.return_appearance(self.char2))
        with con_lingua("en"), mock.patch("world.lingua.lingua_di", return_value="en"):
            self.assertIn("a black dog, sitting", self.room1.get_display_characters(self.char1))
        self.char1.ndb.allucinazione = None
        self.assertEqual(self.room1.get_display_characters(self.char1), prima)
        self.char1.location = self.room2
        self._presenza()
        self.assertNotIn("cane", self.room2.return_appearance(self.char1))

    def test_da_soli_in_una_stanza(self):
        self.char2.location = self.room2
        self._presenza()
        self.assertIn("un cane nero seduto", self.room1.return_appearance(self.char1))

    def test_guardarla_la_dissolve(self):
        for parola in ("cane", "dog", "un cane nero"):
            self._presenza()
            self.assertIn("inclina la testa", self._comando(CmdLook, self.char1, " " + parola), parola)
            self.assertIsNone(self.char1.ndb.allucinazione)
        self.assertNotIn("inclina", self._comando(CmdLook, self.char1, " cane"))

    def test_attaccarla(self):
        self._presenza()
        self.assertIn("Non c'e' mai stato nessuno", self._comando(CmdKill, self.char1, " cane"))
        self.assertIsNone(self.char1.db.combat_target)
        self.assertIsNone(self.char1.ndb.allucinazione)

    def test_le_cose_vere_vengono_prima(self):
        cane = create.create_object("typeclasses.npcs.NPC", key="cane", location=self.room1)
        self._presenza()
        self.assertEqual(self.char1.search("cane"), cane)
        self.assertIsNotNone(self.char1.ndb.allucinazione)
        self.assertEqual(self.char1.search("cane", quiet=True), [cane])

    def test_un_nome_qualunque_non_la_tocca(self):
        self._presenza()
        self.assertIn("nulla", self._visto(self.char1, self.char1.search, "nulla di simile"))
        self.assertIsNotNone(self.char1.ndb.allucinazione)

    def test_scade_da_sola_e_non_segue(self):
        self._presenza()
        with mock.patch("typeclasses.scripts.personaggi_in_gioco", return_value=[self.char1]), \
                mock.patch("random.randint", return_value=100):
            self.assertEqual(self._visto(self.char1, al.tick_allucinazioni), "")
            self.char1.ndb.allucinazione["fino_a"] = 0
            self.assertIn("non c'e' piu'", self._visto(self.char1, al.tick_allucinazioni))
            self.assertIsNone(self.char1.ndb.allucinazione)
            self._presenza()
            self.char1.location = self.room2
            self.assertEqual(self._visto(self.char1, al.tick_allucinazioni), "")
            self.assertIsNone(self.char1.ndb.allucinazione)


class TestIncantesimo(_Folle):
    def test_allucina(self):
        from world import magic

        self.char1.db.sanity = 90
        with mock.patch.object(al, "provoca") as provoca:
            magic._effetto_hallucinate(self.char2, self.char1, "")
            provoca.assert_called_once_with(self.char1, grado=2)
            npc = create.create_object("typeclasses.npcs.NPC", key="un passante", location=self.room1)
            magic._effetto_hallucinate(self.char2, npc, "")
            self.assertEqual(provoca.call_count, 1)

    def test_script(self):
        s = al.avvia_allucinazioni()
        self.assertEqual(al.avvia_allucinazioni(), s)
        self.assertEqual((s.key, s.interval, s.persistent), ("allucinazioni", 60, True))
        random.seed()
