"""L'invasione del sabato sera (mondo vivo, seconda tornata, 23 dicembre
2026). Vedi world/invasione.py e world/invasione_testi.py."""

import datetime
import time
from unittest import mock

from django.test import SimpleTestCase
from evennia.utils import create

from commands.cthulhu_invasione import CmdInvade, CmdInvasion
from tests.test_mondo_vivo import _Base
from world import giornale, invasione as inv
from world.invasione_testi import ORDINE, TEMI
from world.lingua import Testo
from world.tempo import FUSO

SABATO = datetime.date(2026, 12, 26)


def _alle(ora, minuti=0, giorno=SABATO):
    return datetime.datetime.combine(giorno, datetime.time(ora, minuti), FUSO)


class TestTesti(SimpleTestCase):
    def test_completi_e_bilingui(self):
        self.assertEqual(sorted(ORDINE), sorted(TEMI))
        for chiave, tema in TEMI.items():
            testi = [tema["nome"], tema["preavviso"], tema["arrivo"], tema["vittoria"], tema["fine"], *tema["voci"],
                     *tema["ondate"], *tema["annuncio"], *tema["respinta"], *tema["passata"]]
            self.assertEqual(len(tema["ondate"]), inv.ONDATE - 1, chiave)
            for c in (*tema["creature"], tema["capo"]):
                testi += [c["nome"], c["desc"]]
                # la prima parola sta nel nome, le altre possono essere sinonimi
                for lingua, alias in (("it", c["alias"]), ("en", c["alias_en"])):
                    self.assertIn(alias[0], c["nome"].per(lingua).lower(), chiave)
            for t in testi:
                self.assertIsInstance(t, Testo)
                self.assertNotEqual(t.per("it"), t.per("en"))
            for lingua in ("it", "en"):
                self.assertIn("uando}", tema["annuncio"][1].per(lingua))
                self.assertIn("{nomi}", tema["respinta"][1].per(lingua))
                self.assertNotIn("{", tema["respinta"][2].per(lingua))   # il sito e' senza nomi
                self.assertNotIn("{", tema["passata"][1].per(lingua))

    def test_le_basi_e_i_luoghi_esistono(self):
        from world.meteo import CATEGORIE_AREA, CATEGORIE_APERTE, STANZE_APERTE
        from world.mostri import BESTIARIO
        from world.rooms_arkham_edifici import BUILDINGS
        from world.rooms_cairo import ROOMS as CAIRO
        from world.rooms_dreamlands_overworld import ROOMS as DLO

        veri = {(f"building_{c}", "arkham_building") for c in BUILDINGS} | {(f"cairo_{c}", "cairo_room") for c in CAIRO}
        veri |= {(f"dlo_{c}", "dreamlands_overworld") for c in DLO}
        for tema in TEMI.values():
            for c in (*tema["creature"], tema["capo"]):
                self.assertIn(c["base"], BESTIARIO)
            dove = tema["capo"]["dove"]
            self.assertIn(dove, veri)
            self.assertEqual(CATEGORIE_AREA[dove[1]], tema["zona"])
            self.assertTrue(dove in STANZE_APERTE or dove[1] in CATEGORIE_APERTE)   # il capo sta all'aperto

    def test_l_area_cambia_ogni_settimana(self):
        temi = [inv.tema_del(SABATO + datetime.timedelta(days=7 * i)) for i in range(12)]
        self.assertEqual(temi, list(ORDINE) * 2)
        zone = [TEMI[t]["zona"] for t in temi]
        self.assertEqual(zone[0], "arkham")
        self.assertTrue(all(a != b for a, b in zip(zone, zone[1:])))

    def test_quando(self):
        self.assertEqual(inv.prossima(_alle(20, 59))[0], _alle(21))
        self.assertEqual(inv.prossima(_alle(21))[0], _alle(21, giorno=SABATO + datetime.timedelta(days=7)))
        self.assertEqual(inv.prossima(_alle(6, giorno=datetime.date(2026, 12, 23)))[0], _alle(21))
        # un sabato d'estate: sempre le 21 italiane
        estate = inv.prossima(_alle(6, giorno=datetime.date(2027, 7, 1)))[0]
        self.assertEqual((estate.hour, estate.utcoffset()), (21, datetime.timedelta(hours=2)))
        with mock.patch.object(inv, "INVASIONI_ATTIVE", False):
            self.assertIsNone(inv.prossima())
        for ora, giorno, it, en in (
                (6, SABATO, "stasera alle 21", "tonight at 9 p.m."),
                (6, SABATO - datetime.timedelta(days=1), "domani sera alle 21", "tomorrow evening at 9 p.m."),
                (6, SABATO - datetime.timedelta(days=3), "sabato 26 dicembre alle 21",
                 "on Saturday, December 26 at 9 p.m.")):
            testo = inv.quando(_alle(21), _alle(ora, giorno=giorno))
            self.assertEqual((testo.per("it"), testo.per("en")), (it, en))

    def test_la_forza_cresce_e_resta_affrontabile(self):
        prima = 0
        for livello in (0, 1, 3, 6, 10, 20, 35, 60):
            f, capo = inv.forza(livello, 5), inv.forza(livello, 5, capo=True)
            self.assertGreaterEqual(f["hp_max"], prima)
            self.assertGreater(capo["hp_max"], f["hp_max"])
            self.assertLess(f["hp_max"], 8 * livello + 15)   # meno di un mostro di pari livello
            prima = f["hp_max"]
        self.assertGreater(inv.forza(10, 12)["hp_max"], inv.forza(10, 5)["hp_max"])
        self.assertEqual([inv.quante(o, 1) for o in (1, 2, 3)], [3, 3, 2])
        self.assertEqual([inv.quante(1, n) for n in (1, 2, 3, 20)], [3, 5, 7, inv.CREATURE_MASSIME])


class _Invasa(_Base):
    """Una piccola Arkham: quattro vie, i moli e un negozio al chiuso."""

    def setUp(self):
        super().setUp()
        inv._zona[0] = "?"
        self.addCleanup(inv._zona.__setitem__, 0, "?")
        self.vie = [self.room1]
        for i in range(3):
            via = create.create_object("typeclasses.rooms.Room", key=f"Via {i}")
            via.tags.add(f"arkham_via_{i}", category="arkham_street")
            create.create_object("typeclasses.exits.Exit", key="nord", location=self.vie[-1], destination=via)
            create.create_object("typeclasses.exits.Exit", key="sud", location=via, destination=self.vie[-1])
            self.vie.append(via)
        self.moli = create.create_object("typeclasses.rooms.Room", key="Moli Passeggeri")
        self.moli.tags.add("building_passenger_docks", category="arkham_building")
        self.negozio = create.create_object("typeclasses.rooms.Room", key="Un negozio")
        self.negozio.tags.add("building_x", category="arkham_building")
        self.script = inv.avvia_invasioni()
        for c in (self.char1, self.char2):
            c.db.active_profession, c.db.professions, c.db.hp, c.db.hp_max = "academic", {"academic": 6}, 60, 60
        self.char1.location = self.char2.location = self.negozio
        self.in_gioco = [self.char1]
        pezza = mock.patch("typeclasses.scripts.personaggi_in_gioco", side_effect=lambda: list(self.in_gioco))
        pezza.start()
        self.addCleanup(pezza.stop)
        # nei test l'ultima creatura non aspetta quattro secondi
        self.rinviati = []
        ritardo = mock.patch("evennia.utils.delay", side_effect=lambda s, f, *a, **k: self.rinviati.append((f, a)))
        ritardo.start()
        self.addCleanup(ritardo.stop)

    def _vivi(self):
        return inv._invasori(inv.stato())

    def _uccidi(self, npc, chi=None):
        from world.combat import gestisci_morte

        chi = chi or self.char1
        npc.db.hp = 0
        gestisci_morte(npc, chi)
        rinviati, self.rinviati = self.rinviati, []
        for f, a in rinviati:
            f(*a)

    def _uccidi_tutti(self, chi=None):
        for npc in self._vivi():
            self._uccidi(npc, chi)


class TestSvolgimento(_Invasa):
    def test_comincia_da_sola_il_sabato(self):
        visto = self._visto(self.char1, inv.tick_invasione, _alle(20, 44))
        self.assertEqual(visto, "")
        visto = self._visto(self.char1, inv.tick_invasione, _alle(20, 46))
        self.assertIn("ha smesso di scorrere", visto)
        self.assertEqual(self._visto(self.char1, inv.tick_invasione, _alle(20, 47)), "")
        self.assertIsNone(inv.stato())
        self.assertIn("suonano a martello", self._visto(self.char1, inv.tick_invasione, _alle(21, 0)))
        self.assertEqual(inv.stato()["tema"], "marea")
        inv.finisci()
        inv.tick_invasione(_alle(21, 30))   # una sola a settimana
        self.assertIsNone(inv.stato())

    def test_non_comincia_negli_altri_casi(self):
        inv.tick_invasione(_alle(21, 0, SABATO - datetime.timedelta(days=1)))
        inv.tick_invasione(_alle(21, 46))
        with mock.patch.object(inv, "INVASIONI_ATTIVE", False):
            inv.tick_invasione(_alle(21, 1))
        self.assertIsNone(inv.stato())
        inv.tick_invasione(_alle(21, 44))   # il server era spento alle 21
        self.assertIsNotNone(inv.stato())

    def test_tre_ondate_e_il_premio(self):
        c = self.char1
        c.db.gold, c.db.fame, c.db.sanity, c.db.xp = 10, 0, 95, 0
        inv.comincia("marea")
        self.assertEqual(len(self._vivi()), 3)
        self.assertEqual(len({n.location for n in self._vivi()}), 3)
        self.assertTrue(all(n.location in (*self.vie, self.moli) for n in self._vivi()))
        self._uccidi_tutti()
        self.assertEqual((inv.stato()["ondata"], len(self._vivi())), (2, 3))
        self._uccidi_tutti()
        capi = [n for n in self._vivi() if n.db.capo_invasione]
        self.assertEqual((inv.stato()["ondata"], len(self._vivi()), len(capi)), (3, 3, 1))
        self.assertEqual(capi[0].location, self.moli)
        self.assertEqual([n for n in self._vivi() if n.location == self.moli], capi)
        self.assertGreater(capi[0].db.hp_max, min(n.db.hp_max for n in self._vivi()))
        eventi = []
        with mock.patch("world.regia.eventi.registra", side_effect=lambda *a, **d: eventi.append((a, d))):
            visto = self._visto(c, self._uccidi_tutti)
        self.assertIsNone(inv.stato())
        self.assertIn("riprende la sua corrente", visto)
        self.assertIn("Hai respinto l'invasione", visto)
        # l'esperienza fa salire di livello, e con il livello sale il massimo
        self.assertEqual((c.db.gold, c.db.fame, c.db.sanity), (10 + 80, 5, c.db.sanity_max))
        self.assertEqual(c.db.invasioni_respinte, 1)
        esito = [d for a, d in eventi if a[0] == "invasione"][-1]
        self.assertEqual((esito["esito"], esito["personaggi"], esito["uccisi"]), ("respinta", [c.key], 9))
        self.assertEqual(inv.ripulisci(), 0)

    def test_premio_solo_a_chi_ha_combattuto_ed_e_in_gioco(self):
        self.in_gioco = [self.char1, self.char2]
        inv.comincia("marea")
        while inv.stato():
            self._uccidi_tutti()
        self.assertEqual((self.char1.db.invasioni_respinte, self.char2.db.invasioni_respinte), (1, None))

    def test_il_gruppo_presente_ha_la_sua_parte(self):
        self.in_gioco = [self.char1, self.char2]
        inv.comincia("marea")
        npc = self._vivi()[0]
        with mock.patch("world.gruppo.membri_gruppo", return_value=[self.char1, self.char2]):
            self.char1.location = self.char2.location = npc.location
            inv.invasore_sconfitto(npc, self.char1)
        self.assertEqual(inv.stato()["partecipanti"], {self.char1.id: 1, self.char2.id: 1})

    def test_il_tempo_scade_senza_danni(self):
        c = self.char1
        prima = (c.db.hp, c.db.gold, c.db.sanity, c.db.xp)
        inv.comincia("marea")
        dati = inv.stato()
        dati["fine"] = time.time() - 1
        inv._salva(dati)
        self.assertIn("si ritira da sola", self._visto(c, inv.tick_invasione))
        self.assertIsNone(inv.stato())
        self.assertEqual(prima, (c.db.hp, c.db.gold, c.db.sanity, c.db.xp))
        self.assertEqual(inv.ripulisci(), 0)

    def test_uno_scontro_in_corso_si_finisce(self):
        inv.comincia("marea")
        npc = self._vivi()[0]
        npc.db.combat_target = self.char1
        dati = inv.stato()
        dati["fine"] = time.time() - 1
        inv._salva(dati)
        inv.tick_invasione()
        self.assertIsNotNone(inv.stato())
        dati["fine"] = time.time() - 6 * 60
        inv._salva(dati)
        inv.tick_invasione()
        self.assertIsNone(inv.stato())

    def test_uno_ammaliato_non_ferma_l_ondata(self):
        inv.comincia("marea")
        npc = self._vivi()[0]
        npc.db.padrone, self.char1.db.seguaci = self.char1, [npc]
        self._uccidi_tutti_tranne(npc)
        self.assertEqual(inv.stato()["ondata"], 2)
        inv.finisci()
        self.assertEqual(list(self.char1.db.seguaci), [])

    def _uccidi_tutti_tranne(self, risparmiato):
        for npc in [n for n in self._vivi() if n != risparmiato]:
            self._uccidi(npc)

    def test_sopravvive_a_un_riavvio(self):
        inv.comincia("marea")
        inv._zona[0] = "?"
        self.assertEqual(inv.zona_invasa(), "arkham")
        self.assertEqual(len(self._vivi()), 3)
        self._uccidi_tutti()
        self.assertEqual(inv.stato()["ondata"], 2)

    def test_una_alla_volta_e_senza_area(self):
        self.assertIsNotNone(inv.comincia("marea"))
        self.assertIsNone(inv.comincia("banchetto"))
        inv.finisci()
        self.assertIsNone(inv.comincia("processione"))   # qui Il Cairo non c'e'


class TestMisura(_Invasa):
    def test_su_chi_c_e(self):
        self.assertEqual(inv.misura("arkham")[:2], (6, 1))
        self.in_gioco = [self.char1, self.char2]
        self.char2.db.professions = {"academic": 16}
        self.assertEqual(inv.misura("arkham")[:2], (11, 2))
        self.assertEqual(inv.misura("cairo")[:2], (11, 1))   # li' non c'e' nessuno: per uno solo
        self.in_gioco = []
        self.assertEqual(inv.misura("arkham"), (inv.LIVELLO_PREDEFINITO, 1, inv.DANNO_PREDEFINITO))

    def test_si_riadatta_finche_e_intatta(self):
        self.in_gioco = []
        inv.comincia("marea")
        prima = self._vivi()[0].db.hp_max
        self.in_gioco = [self.char1, self.char2]
        for c in self.in_gioco:
            c.db.professions = {"academic": 30}
        self.assertTrue(inv.adatta())
        self.assertEqual(len(self._vivi()), 5)
        self.assertTrue(all(n.db.hp_max > prima and n.db.hp == n.db.hp_max for n in self._vivi()))
        self.assertFalse(inv.adatta())
        self.in_gioco = [self.char1]
        self.assertTrue(inv.adatta())
        self.assertEqual(len(self._vivi()), 3)
        self._vivi()[0].db.hp -= 1
        self.char1.db.professions = {"academic": 1}
        self.assertFalse(inv.adatta())

    def test_all_arrivo_nella_stanza(self):
        self.in_gioco = []
        inv.comincia("marea")
        npc = self._vivi()[0]
        self.char1.db.professions = {"academic": 30}
        self.in_gioco = [self.char1]
        with mock.patch("world.pk.e_scollegato", return_value=False):
            self.char1.move_to(npc.location, quiet=True)
        self.assertEqual(npc.db.livello, 29)


class TestCreature(_Invasa):
    def test_due_lingue_e_poco_orrore(self):
        inv.comincia("marea")
        for npc in self._vivi():
            self.assertIsNone(npc.db.bestiario_chiave)
            self.assertFalse(npc.attributes.has("bestiario_chiave"))
            self.assertLessEqual(npc.db.orrore, 3)
            self.assertTrue(npc.mente_custodita)
            from world.lingua import nome_per

            self.assertNotEqual(nome_per(npc, "en"), npc.key)

    def test_attaccano_ma_non_i_novizi(self):
        inv.comincia("marea")
        npc = self._vivi()[0]
        from world.mostri import tenta_aggro

        self.char1.location = npc.location
        with mock.patch("world.pk.e_scollegato", return_value=False):
            self.char1.db.professions = {"academic": 1}
            self.assertFalse(tenta_aggro(npc, self.char1))
            self.char1.db.professions = {"academic": 6}
            self.assertTrue(tenta_aggro(npc, self.char1))
        self.assertEqual(npc.db.combat_target, self.char1)

    def test_i_mostri_del_posto_si_tengono_alla_larga(self):
        from world.mostri import crea_mostro, tenta_aggro

        ghoul = crea_mostro("ghoul", self.vie[1], zona="arkham")
        self.char1.location = self.vie[1]
        with mock.patch("world.pk.e_scollegato", return_value=False):
            inv.comincia("marea")
            self.assertFalse(tenta_aggro(ghoul, self.char1))
            inv.finisci()
            self.assertTrue(tenta_aggro(ghoul, self.char1))

    def test_non_entrano_nei_luoghi_sicuri(self):
        mercante = create.create_object("typeclasses.npcs.NPC", key="un mercante", location=self.vie[2])
        mercante.db.negozio = {"x": 1}
        self.vie[3].tags.add("arkham_x_respawn", category="start_room")
        self.assertEqual(set(inv.stanze_della_zona("arkham")), {self.vie[0], self.vie[1], self.moli})
        inv.comincia("marea")
        with mock.patch.object(inv, "PROBABILITA_PASSO", 1.0):
            for _ in range(30):
                inv.tick_invasione()
        self.assertTrue(all(n.location in (self.vie[0], self.vie[1], self.moli) for n in self._vivi()))

    def test_ripopolamento_e_mostri_di_sempre_li_ignorano(self):
        from world import mostri, mostri_movimento, repop

        inv.comincia("marea")
        self.assertEqual(repop._presenti_per_chiave_in_zona("arkham"), {})
        self.assertEqual(mostri_movimento._mostri_vivi(), [])
        nomi = [n.key for n in self._vivi()]
        mostri.allinea_inglese()
        self.assertEqual(nomi, [n.key for n in self._vivi()])


class TestGiornale(_Invasa):
    def _titoli(self, giorno):
        return [a["titolo"]["it"] for a in giornale.componi(giorno)["articoli"]]

    def test_annuncio_il_venerdi_e_il_sabato(self):
        titolo = TEMI["marea"]["annuncio"][0].per("it")
        for giorni, atteso in ((-2, False), (-1, True), (0, True), (1, False)):
            self.assertEqual(titolo in self._titoli(SABATO + datetime.timedelta(days=giorni)), atteso, giorni)
        with mock.patch.object(inv, "INVASIONI_ATTIVE", False):
            self.assertNotIn(titolo, self._titoli(SABATO))
        annuncio = giornale.componi(SABATO)["articoli"][0]
        self.assertIn("stasera alle 21", annuncio["testo"]["it"])
        self.assertIn("tonight at 9 p.m.", annuncio["testo"]["en"])

    def test_ogni_annuncio_si_riempie(self):
        for i in range(len(ORDINE)):
            for articolo in giornale._annuncio(_alle(6, giorno=SABATO + datetime.timedelta(days=7 * i))):
                for lingua in ("it", "en"):
                    self.assertNotIn("{", articolo["testo"][lingua])

    def test_l_esito_senza_nomi_sul_sito(self):
        for esito, nomi, atteso in (("respinta", ["Wanda"], "respinta"), ("respinta", [], "respinta"),
                                    ("passata", None, "passata")):
            dati = {"tema": "marea", "esito": esito, "personaggi": nomi}
            articoli = giornale._invasioni({"invasione": [{"tema": "marea", "fase": "inizio"}, dati]})
            self.assertEqual([a["titolo"]["it"] for a in articoli], [TEMI["marea"][atteso][0].per("it")])
            self.assertEqual("Wanda" in articoli[0]["testo"]["en"], bool(nomi))
            self.assertNotIn("Wanda", giornale.testo_di(articoli[0], "it", sito=True))
        self.assertEqual(giornale._invasioni({"invasione": [{"tema": "marea", "esito": "fermata"}]}), [])


class TestComandi(_Invasa):
    def test_invasione(self):
        visto = self._comando(CmdInvasion, self.char1)
        self.assertIn("Nessuna invasione in corso", visto)
        self.assertIn("ora italiana", visto)
        inv.comincia("marea")
        visto = self._comando(CmdInvasion, self.char1)
        self.assertIn("Ondata 1 di 3", visto)
        self.assertEqual(visto.count("  U") , 3)
        self.assertNotIn("a piedi", visto)   # e' gia' ad Arkham
        self.char1.location = None
        self.assertIn("a piedi", inv.riassunto(self.char1).per("it"))

    def test_fra_un_ondata_e_l_altra(self):
        inv.comincia("marea")
        with mock.patch.object(inv, "_liberi", return_value=[]):
            for ondata, it, en in ((1, "poi ne arriva un'altra", "then another one comes"),
                                   (3, "L'ultima ondata", "The last wave")):
                dati = inv.stato()
                dati["ondata"] = ondata
                inv._salva(dati)
                self.assertIn(it, inv.riassunto(self.char1).per("it"))
                self.assertIn(en, inv.riassunto(self.char1).per("en"))
                self.assertNotIn("rimaste: 0", inv.riassunto(self.char1).per("it"))

    def test_invade(self):
        self.assertIn("banchetto", self._comando(CmdInvade, self.char1))
        self.assertIn("Non c'e' un tema", self._comando(CmdInvade, self.char1, " zucche"))
        self.assertIn("manca lo script o l'area", self._comando(CmdInvade, self.char1, " piena"))
        with mock.patch("commands.cthulhu_invasione.staff_evento") as evento:
            self.assertIn("Il banchetto dei ghoul", self._comando(CmdInvade, self.char1, " banchetto"))
            self.assertIn("gia' in corso", self._comando(CmdInvade, self.char1, " marea"))
            self.assertIn("fermata", self._comando(CmdInvade, self.char1, " stop"))
            self.assertEqual(evento.call_count, 2)
        self.assertIsNone(inv.stato())
        self.assertIn("perm(Admin)", CmdInvade.locks)

    def test_avvisi_spenti(self):
        self.char1.db.avvisi_spenti = ["invasioni"]
        self.assertEqual(self._visto(self.char1, inv.comincia, "marea"), "")
        self.assertEqual(self._visto(self.char1, inv.avviso_al_rientro, self.char1), "")
        self.char1.db.avvisi_spenti = []
        self.assertIn("Invasione in corso", self._visto(self.char1, inv.avviso_al_rientro, self.char1))

    def test_una_riga_per_la_regia(self):
        self.assertIn("marea nera", inv.in_breve() if inv.prossima()[1] == "marea" else "marea nera")
        inv.comincia("marea")
        self.assertIn("ondata 1 di 3, 3 creature", inv.in_breve())
        with mock.patch.object(inv, "INVASIONI_ATTIVE", False):
            inv.finisci()
            self.assertEqual(inv.in_breve(), "spente")
