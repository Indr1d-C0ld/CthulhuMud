"""Il mondo vivo (23 dicembre 2026): il meteo, la luce della luna, gli
avvisi e L'Osservatore di Arkham. Vedi world/meteo.py, world/avvisi.py e
world/giornale.py."""

import datetime
import re
import time
from unittest import mock

from django.test import Client, SimpleTestCase
from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

from world import avvisi, giornale, giornale_testi, magic, meteo
from world.lingua import Testo, con_lingua
from world.tempo import FUSO


class _Base(EvenniaTest):
    def setUp(self):
        super().setUp()
        self.room1.tags.add("arkham_via_prova", category="arkham_street")
        self.room1.db.desc = "Una via di prova."

    def _visto(self, chi, azione, *argomenti):
        """Quello che <chi> legge mentre <azione> succede."""
        ricevuti = []

        def raccogli(text=None, *args, **kwargs):
            ricevuti.append(str(text[0] if isinstance(text, (tuple, list)) else text))

        with mock.patch.object(chi, "msg", raccogli):
            azione(*argomenti)
        return "\n".join(ricevuti)

    def _comando(self, classe, chi, args=""):
        comando = classe()
        comando.caller, comando.args, comando.raw_string = chi, args, comando.key + args
        comando.cmdstring, comando.session, comando.account = comando.key, None, None
        comando.parse()
        return self._visto(chi, comando.func)

    def _ora(self, ora):
        return mock.patch("world.tempo.ora_di_gioco", return_value=ora)

    def _luna(self, posto):
        from world.sottorazze import FASI_LUNARI

        return mock.patch("world.sottorazze.fase_lunare", return_value=FASI_LUNARI[posto])


class TestTestiDelMeteo(SimpleTestCase):
    def test_ogni_tempo_ha_i_suoi_testi(self):
        for area, stagioni in meteo.CLIMI.items():
            possibili = {t for pesi in stagioni.values() for t in pesi}
            self.assertEqual(possibili, set(meteo.SCENE[area]), area)
            self.assertEqual(possibili, set(meteo.CAMBI[area]), area)
            self.assertLessEqual(possibili, set(meteo.NOMI))
            for testo in [t for coppia in meteo.SCENE[area].values() for t in coppia] + list(
                    meteo.CAMBI[area].values()):
                self.assertIsInstance(testo, Testo)
                self.assertNotEqual(testo.per("it"), testo.per("en"))

    def test_incantesimo_sempre_possibile(self):
        """Il tempo voluto dalla magia deve avere i testi dell'area."""
        for area in meteo.CLIMI:
            self.assertIn("sereno", meteo.CAMBI[area])
            self.assertIn("sabbia" if area == meteo.CAIRO else "temporale", meteo.CAMBI[area])

    def test_stagioni(self):
        self.assertEqual(meteo.stagione(datetime.date(2026, 12, 25)), meteo.INVERNO)
        self.assertEqual(meteo.stagione(datetime.date(2026, 7, 1)), meteo.ESTATE)
        self.assertIn("neve", meteo.clima(meteo.ARKHAM, datetime.date(2026, 12, 25)))
        self.assertNotIn("neve", meteo.clima(meteo.ARKHAM, datetime.date(2026, 7, 1)))


class TestDove(_Base):
    def _stanza(self, tag, categoria):
        stanza = create.create_object("typeclasses.rooms.Room", key=tag)
        stanza.tags.add(tag, category=categoria)
        return stanza

    def test_aperto_e_chiuso(self):
        casi = (
            ("arkham_via_x", "arkham_street", "arkham", "arkham"),
            ("building_municipal_park", "arkham_building", "arkham", "arkham"),
            ("building_arkham_observer", "arkham_building", None, "arkham"),
            ("arkham_miskatonic_recall", "start_room", None, "arkham"),
            ("cairo_sphinx", "cairo_room", "cairo", "cairo"),
            ("cairo_shop_bakery", "cairo_room", None, "cairo"),
            ("cairo_high_seas", "cairo_room", None, None),
            ("dlo_crocevia", "dreamlands_overworld", "dreamlands", "dreamlands"),
            ("zv_gem_cavern", "zoogvillage_room", None, "dreamlands"),
            ("sub_3", "submarine_room", None, None),
            ("yhanthlei_recall", "start_room", None, None),
            ("migo_mothership_recall", "start_room", None, None),
        )
        for tag, categoria, aperta, area in casi:
            stanza = self._stanza(tag, categoria)
            self.assertEqual(meteo.area_aperta(stanza), aperta, tag)
            self.assertEqual(meteo.area_di(stanza), area, tag)

    def test_le_stanze_aperte_esistono(self):
        """Un tag scritto male lascerebbe una stanza senza cielo in
        silenzio: si confrontano con i moduli che le costruiscono."""
        from world.indagini import casi
        from world.rooms_arkham_edifici import BUILDINGS
        from world.rooms_cairo import BAZAAR_SHOPS, ROOMS as CAIRO
        from world.rooms_newbie import HUBS
        from world.rooms_submarine import WATERS_TAG
        from world.rooms_ulthar import STREETS as ULTHAR
        from world.rooms_zoogvillage import ROOMS as ZOOG

        veri = {(f"building_{c}", "arkham_building") for c in BUILDINGS}
        veri |= {(f"cairo_{c}", "cairo_room") for c in CAIRO}
        veri |= {(f"cairo_shop_{c}", "cairo_room") for c in BAZAAR_SHOPS}
        veri |= {(f"street_{c}", "ulthar_room") for c in ULTHAR}
        veri |= {(f"zv_{c}", "zoogvillage_room") for c in ZOOG}
        veri |= {(f"{h}_{r}", "start_room") for h in HUBS for r in ("recall", "respawn", "morgue")}
        veri |= {(tag, "start_room") for caso in casi() for tag in caso.stanze}
        veri.add((WATERS_TAG, "submarine_room"))
        self.assertEqual(set(meteo.STANZE_APERTE) - veri, set())


class TestMeteo(_Base):
    def test_riga_nella_stanza_nelle_due_lingue(self):
        meteo.imposta("arkham", "neve")
        with self._ora(12):
            visto = self.room1.return_appearance(self.char1)
            self.assertIn("Una via di prova.", visto)
            self.assertIn("Nevica.", visto)
            self.account.attributes.add("lingua", "en")
            self.assertIn("It is snowing.", self.room1.return_appearance(self.char1))

    def test_al_chiuso_niente_riga(self):
        meteo.imposta("arkham", "neve")
        self.room2.db.desc = "Una cantina."
        self.assertNotIn("nevica", self.room2.return_appearance(self.char1).lower())

    def test_luna_solo_di_notte_e_col_cielo_aperto(self):
        meteo.imposta("arkham", "sereno")
        with self._luna(4):
            with self._ora(23):
                self.assertIn("La luna e' piena", meteo.scena(self.room1).per("it"))
            with self._ora(12):
                self.assertNotIn("luna", meteo.scena(self.room1).per("it"))
            meteo.imposta("arkham", "temporale")
            with self._ora(23):
                self.assertNotIn("La luna", meteo.scena(self.room1).per("it"))

    def test_il_tick_cambia_solo_a_tempo_scaduto(self):
        meteo.tick_meteo()   # primo giro: ogni area riceve il suo tempo
        prima = {a: meteo.tempo(a) for a in meteo.CLIMI}
        meteo.tick_meteo()
        self.assertEqual({a: meteo.tempo(a) for a in meteo.CLIMI}, prima)
        with mock.patch("world.meteo.time.time", return_value=meteo.time.time() + meteo.DURATA_MASSIMA + 1):
            meteo.tick_meteo()
        for area in meteo.CLIMI:
            self.assertNotEqual(meteo.tempo(area), prima[area])
            self.assertIn(meteo.tempo(area), meteo.clima(area))

    def test_avviso_solo_a_chi_e_all_aperto_e_lo_vuole(self):
        meteo.imposta("arkham", "sereno")
        with mock.patch("typeclasses.scripts.personaggi_in_gioco", return_value=[self.char1]):
            self.assertIn("Comincia a nevicare", self._visto(self.char1, meteo.imposta, "arkham", "neve"))
            self.assertEqual(self._visto(self.char1, meteo.imposta, "arkham", "neve"), "")   # non e' cambiato
            self.assertEqual(self._visto(self.char1, meteo.imposta, "cairo", "sabbia"), "")
            avvisi.imposta(self.char1, ["meteo"], False)
            self.assertEqual(self._visto(self.char1, meteo.imposta, "arkham", "sereno"), "")
            avvisi.imposta(self.char1, ["meteo"], True)
            self.char1.location = self.room2
            self.assertEqual(self._visto(self.char1, meteo.imposta, "arkham", "neve"), "")

    def test_comandi(self):
        from commands.cthulhu_tempo import CmdNotify, CmdWeather

        meteo.imposta("arkham", "nebbia")
        with self._ora(12):
            self.assertIn("nebbia", self._comando(CmdWeather, self.char1))
        self.char1.location = self.room2
        self.assertIn("non c'e' un cielo", self._comando(CmdWeather, self.char1))
        self.room2.tags.add("building_prova", category="arkham_building")
        self.assertIn("Da qui non vedi il cielo", self._comando(CmdWeather, self.char1))
        self.assertIn("meteo|n (spento)", self._comando(CmdNotify, self.char1, " weather"))
        self.assertIn("meteo|n (acceso)", self._comando(CmdNotify, self.char1, " meteo"))
        self.assertEqual(self._comando(CmdNotify, self.char1, " none").count("spento"), len(avvisi.AVVISI))
        self.assertEqual(self._comando(CmdNotify, self.char1, " all").count("acceso"), len(avvisi.AVVISI))
        self.assertIn("Non c'e' un avviso", self._comando(CmdNotify, self.char1, " pippo"))


class TestIncantesimiDelCielo(_Base):
    def _lancia(self, effetto, testo=None):
        return self._visto(self.char1, effetto, self.char1, None, testo)

    def test_controllo_del_tempo_vale_per_l_area(self):
        meteo.imposta("arkham", "sereno")
        altrove = create.create_object("typeclasses.rooms.Room", key="Altra via")
        altrove.tags.add("arkham_via_altra", category="arkham_street")
        self._lancia(magic._effetto_control_weather, "peggiore")
        self.assertEqual(meteo.tempo("arkham"), "temporale")
        self.assertTrue(meteo.evocato("arkham"))
        with self._ora(12):
            self.assertIn("temporale", meteo.scena(altrove).per("it"))
        self._lancia(magic._effetto_control_weather, "better")
        self.assertEqual(meteo.tempo("arkham"), "sereno")

    def test_controllo_del_tempo_al_chiuso_e_senza_cielo(self):
        self.char1.location = self.room2
        self.assertIn("non c'e' un cielo", self._lancia(magic._effetto_control_weather, "peggiore"))
        self.room2.tags.add("building_prova", category="arkham_building")
        self.assertIn("la' fuori il tempo e' cambiato", self._lancia(magic._effetto_control_weather, "peggiore"))
        self.assertTrue(meteo.maltempo("arkham"))

    def test_fulmine_e_pioggia_acida(self):
        for effetto in (magic._effetto_call_lightning, magic._effetto_acid_rain):
            with mock.patch.object(magic, "_danno_area") as danno:
                meteo.imposta("arkham", "sereno")
                self.assertIn("serve il maltempo", self._lancia(effetto))
                danno.assert_not_called()
                meteo.imposta("arkham", "pioggia")
                self.char1.location = self.room2
                self.assertIn("all'aperto", self._lancia(effetto))
                danno.assert_not_called()
                self.char1.location = self.room1
                self._lancia(effetto)
                danno.assert_called_once()

    def test_lumen_solo_sotto_la_luna(self):
        from world.sottorazze import tenta_ricarica_lumen

        self.char1.db.sottorazza, self.char1.db.in_forma_animale = "were", True

        def guadagna(ora=23, fase=4, tempo="sereno", stanza=self.room1):
            meteo.imposta("arkham", tempo)
            self.char1.location = stanza
            with self._ora(ora), self._luna(fase), mock.patch("world.sottorazze.guadagna_pool") as pool:
                tenta_ricarica_lumen(self.char1)
            return pool.called

        self.assertTrue(guadagna())
        self.assertTrue(guadagna(fase=1, tempo="nebbia"))      # "any amount will do"
        self.assertFalse(guadagna(ora=12))
        self.assertFalse(guadagna(fase=0))
        self.assertFalse(guadagna(tempo="temporale"))
        self.assertFalse(guadagna(stanza=self.room2))


def _evento(tipo, ts, **dati):
    return {"ts": ts, "tipo": tipo, "testo": "", "dati": dati}


class TestGiornale(_Base):
    GIORNO = datetime.date(2026, 12, 24)

    def setUp(self):
        super().setUp()
        self.script = create.create_script("typeclasses.scripts.GiornaleScript")
        self.stampa = datetime.datetime.combine(self.GIORNO, datetime.time(6), FUSO).timestamp()

    def _con(self, *eventi):
        """Il registro della regia con questi eventi soltanto."""
        def leggi(dopo=0, limite=100, tipo=None):
            return [e for e in eventi if e["tipo"] == tipo and e["ts"] > dopo]

        return mock.patch("world.regia.eventi.leggi", leggi)

    def _tutto(self, numero, lingua="it", sito=False):
        return "\n".join(a["titolo"][lingua] + "\n" + giornale.testo_di(a, lingua, sito) for a in numero["articoli"])

    def test_un_giorno_vuoto_ha_lo_stesso_il_suo_giornale(self):
        with self._con():
            numero = giornale.componi(self.GIORNO)
        sezioni = [a["sezione"] for a in numero["articoli"]]
        self.assertNotIn("fatti", sezioni)
        self.assertEqual(sezioni.count("cronaca"), giornale.CRONACHE)
        self.assertEqual(sezioni.count("annunci"), giornale.ANNUNCI)
        self.assertEqual(sezioni.count("cielo"), 1)
        self.assertEqual(numero["numero"], 14207)

    def test_i_fatti_veri_e_i_nomi(self):
        ieri = self.stampa - 3600
        with self._con(
            _evento("morte", ieri, personaggio="Zadok", stanza_id=self.room1.id),
            _evento("morte", self.stampa - 90000, personaggio="Troppovecchio"),
            _evento("morte", self.stampa + 60, personaggio="Troppopresto"),
            _evento("uccisione", ieri, personaggio="Wilbur", specie="ghoul"),
            _evento("uccisione", ieri, personaggio="Wilbur", specie="ghoul"),
            _evento("uccisione", ieri, personaggio="Zadok", specie=None),
            _evento("livello", ieri, personaggio="Lavinia"),
            _evento("nuovo_personaggio", ieri, personaggio="Asenath"),
        ):
            numero = giornale.componi(self.GIORNO)
        for lingua in ("it", "en"):
            gioco, sito = self._tutto(numero, lingua), self._tutto(numero, lingua, sito=True)
            for nome in ("Zadok", "Wilbur", "Lavinia", "Asenath"):
                self.assertIn(nome, gioco)
                self.assertNotIn(nome, sito)
            self.assertNotIn("Troppo", gioco)
        self.assertIn("2 creature in meno", self._tutto(numero))
        self.assertIn("un ghoul (2)", self._tutto(numero, sito=True))

    def test_chi_uccide_un_giocatore_non_si_nomina(self):
        with self._con(_evento("morte", self.stampa - 60, personaggio="Zadok", uccisore="Assassino",
                               uccisore_giocatore=True)):
            numero = giornale.componi(self.GIORNO)
        self.assertIn("Mano umana?", self._tutto(numero))
        self.assertNotIn("Assassino", str(numero))

    def test_casi_chiusi_senza_finali(self):
        from world.caso_harlow import CONCLUSO
        from world.indagini import casi

        caso = casi()[0]
        with self._con(
            _evento("caso", self.stampa - 60, personaggio="Zadok", tappa=CONCLUSO, finale="segreto_a"),
            _evento("caso", self.stampa - 50, personaggio="Zadok", caso=caso.id, tappa=2, finale="segreto_b"),
            _evento("caso", self.stampa - 40, personaggio="Apertosolo", caso=caso.id, tappa=1, finale=None),
        ):
            numero = giornale.componi(self.GIORNO)
        testo = self._tutto(numero)
        self.assertIn("Si chiudono 2 casi", testo)
        self.assertIn(caso.titolo.per("it"), testo)
        self.assertNotIn("segreto", str(numero))
        self.assertNotIn("Apertosolo", testo)

    def test_stampa_una_volta_al_giorno_dopo_le_sei(self):
        def alle(ora, giorno=24):
            return giornale.stampa_se_serve(datetime.datetime(2026, 12, giorno, ora, 5))

        with self._con():
            self.assertIsNone(alle(5))
            self.assertIsNotNone(alle(6))
            self.assertIsNone(alle(7))
            self.assertIsNone(alle(5, 25))
            self.assertIsNotNone(alle(9, 25))
        self.assertEqual([n["data"] for n in giornale.numeri()], ["2026-12-25", "2026-12-24"])

    def test_si_tengono_gli_ultimi_trenta(self):
        with self._con():
            for i in range(giornale.NUMERI_CONSERVATI + 3):
                giornale.stampa_se_serve(datetime.datetime(2027, 1, 1, 8) + datetime.timedelta(days=i))
        numeri = giornale.numeri()
        self.assertEqual(len(numeri), giornale.NUMERI_CONSERVATI)
        self.assertEqual(numeri[-1]["data"], "2027-01-04")

    def test_luna_piena_agli_orari_annunciati(self):
        from world.sottorazze import fase_lunare

        da = datetime.datetime(2026, 12, 24, 6, tzinfo=FUSO)
        lune = giornale.lune_piene(da)
        self.assertGreaterEqual(len(lune), 3)
        for quando in lune:
            utc = quando.astimezone(datetime.timezone.utc).replace(tzinfo=None)
            self.assertEqual(fase_lunare(utc).per("it"), "piena")
            self.assertNotEqual(fase_lunare(utc - datetime.timedelta(minutes=5)).per("it"), "piena")

    def test_orari_italiani(self):
        """Il processo di Evennia gira in UTC: il 23 dicembre 2026 il primo
        numero e' uscito con gli orari della luna indietro di un'ora."""
        from world.sottorazze import fase_lunare

        for giorno, scarto in ((datetime.date(2026, 12, 24), 1), (datetime.date(2027, 7, 1), 2)):
            with self._con():
                cielo = next(a for a in giornale.componi(giorno)["articoli"] if a["sezione"] == "cielo")
            self.assertIn("ora italiana", cielo["testo"]["it"])
            self.assertIn("Italian time", cielo["testo"]["en"])
            ore = re.findall(r"\d\d:\d\d", cielo["testo"]["it"])
            self.assertGreaterEqual(len(ore), 3)
            # dal numero di oggi si arriva alle sei di domani: le ore prima
            # delle sei sono del giorno dopo
            for ora in ore:
                h, m = map(int, ora.split(":"))
                locale = datetime.datetime.combine(giorno, datetime.time(h, m))
                if h < giornale.ORA_DI_STAMPA:
                    locale += datetime.timedelta(days=1)
                utc = locale - datetime.timedelta(hours=scarto)
                self.assertEqual(fase_lunare(utc).per("it"), "piena", ora)
                self.assertNotEqual(fase_lunare(utc - datetime.timedelta(minutes=5)).per("it"), "piena", ora)

    def test_stampa_e_time_con_l_ora_italiana(self):
        from commands.cthulhu_tempo import CmdTime

        # le 5:30 UTC del 24 dicembre sono le 6:30 in Italia
        istante = datetime.datetime(2026, 12, 24, 5, 30, tzinfo=datetime.timezone.utc).astimezone(FUSO)
        with self._con(), mock.patch("world.giornale.adesso_locale", return_value=istante):
            self.assertEqual(giornale.stampa_se_serve()["data"], "2026-12-24")
        with mock.patch("commands.cthulhu_tempo.adesso_locale", return_value=istante):
            self.assertIn("06:30 del 24/12/2026 (ora italiana)", self._comando(CmdTime, self.char1))
        from world.tempo import adesso_locale

        self.assertEqual(adesso_locale().tzinfo, FUSO)
        self.assertLess(abs(adesso_locale().timestamp() - time.time()), 5)

    def test_comando_news(self):
        from commands.cthulhu_giornale import CmdNews

        self.assertIn("in ritardo", self._comando(CmdNews, self.char1))
        with self._con():
            giornale.stampa_se_serve(datetime.datetime(2026, 12, 23, 8))
            giornale.stampa_se_serve(datetime.datetime(2026, 12, 24, 8))
        testo = self._comando(CmdNews, self.char1)
        self.assertIn("L'OSSERVATORE DI ARKHAM", testo)
        self.assertIn("n. 14.207 - giovedi' 24 dicembre", testo)
        self.assertEqual(self.char1.db.giornale_letto, "2026-12-24")
        self.assertIn("mercoledi' 23 dicembre", self._comando(CmdNews, self.char1, " list"))
        self.assertIn("n. 14.206", self._comando(CmdNews, self.char1, " 2"))
        self.assertIn("Non c'e' un numero cosi'", self._comando(CmdNews, self.char1, " 3"))
        self.account.attributes.add("lingua", "en")
        testo = self._comando(CmdNews, self.char1)
        self.assertIn("No. 14,207 - Thursday, December 24", testo)
        self.assertIn("THE ARKHAM OBSERVER", testo)

    def test_avviso_all_ingresso(self):
        with self._con():
            giornale.stampa_se_serve(datetime.datetime(2026, 12, 24, 8))
        self.char1.db.active_profession = "adventurer"
        self.assertIn("Osservatore", self._visto(self.char1, giornale.avvisa_all_ingresso, self.char1))
        self.char1.db.giornale_letto = "2026-12-24"
        self.assertEqual(self._visto(self.char1, giornale.avvisa_all_ingresso, self.char1), "")
        self.char1.db.giornale_letto = None
        avvisi.imposta(self.char1, ["giornale"], False)
        self.assertEqual(self._visto(self.char1, giornale.avvisa_all_ingresso, self.char1), "")

    def test_le_prove_non_toccano_il_registro_vero(self):
        from world.regia import eventi

        self.assertEqual(eventi.percorso_db(), ":memory:")
        eventi.registra("morte", "prova", personaggio="Zadok")
        self.assertEqual(eventi.leggi(tipo="morte")[-1]["dati"]["personaggio"], "Zadok")

    def test_registro_illeggibile(self):
        with mock.patch("world.regia.eventi.leggi", side_effect=RuntimeError), mock.patch(
                "evennia.utils.logger.log_trace"):
            self.assertTrue(giornale.componi(self.GIORNO)["articoli"])


class TestTestiDelGiornale(SimpleTestCase):
    MAZZI = (("CRONACHE", giornale.CRONACHE), ("LETTERE", giornale.LETTERE), ("CONSIGLI", giornale.CONSIGLI),
             ("ANNUNCI", giornale.ANNUNCI))

    def _testi(self):
        for nome, _quanti in self.MAZZI:
            for voce in getattr(giornale_testi, nome):
                yield from (voce if isinstance(voce, tuple) and not isinstance(voce, Testo) else (voce,))

    def test_bilingui_e_senza_anno(self):
        for testo in self._testi():
            self.assertIsInstance(testo, Testo)
            self.assertNotEqual(testo.per("it"), testo.per("en"))
            for lingua in ("it", "en"):
                self.assertIsNone(re.search(r"\b(1[89]|20)\d\d\b", testo.per(lingua)), testo.per(lingua))
                self.assertEqual(testo.per(lingua).count("|w"), testo.per(lingua).count("|n"))

    def test_il_mazzo_si_esaurisce_prima_di_ripetersi(self):
        for nome, quanti in self.MAZZI:
            mazzo = getattr(giornale_testi, nome)
            giri = len(mazzo) // quanti
            inizio = -(-giornale.GIORNO_ZERO.toordinal() // giri) * giri
            visti = []
            for i in range(giri):
                visti += giornale._dal_mazzo(mazzo, quanti, datetime.date.fromordinal(inizio + i))
            self.assertEqual(len({str(v) for v in visti}), giri * quanti, nome)
            self.assertEqual(giri * quanti, len(mazzo), f"{nome}: qualche voce non uscirebbe mai")

    def test_i_consigli_citano_comandi_veri(self):
        from commands.default_cmdsets import CharacterCmdSet

        nomi = set()
        cmdset = CharacterCmdSet()
        cmdset.at_cmdset_creation()
        for comando in cmdset.commands:
            nomi |= {comando.key.lower(), *(a.lower() for a in comando.aliases)}
        for _titolo, testo in giornale_testi.CONSIGLI:
            for lingua in ("it", "en"):
                citati = re.findall(r"\|w([A-Z]+)", testo.per(lingua))
                self.assertTrue(citati, testo.per(lingua))
                self.assertEqual([c for c in citati if c.lower() not in nomi], [], testo.per(lingua))


class TestGiornaleSulSito(_Base):
    def setUp(self):
        super().setUp()
        create.create_script("typeclasses.scripts.GiornaleScript")

    def _stampa(self):
        ieri = datetime.datetime(2026, 12, 24, 5, tzinfo=FUSO).timestamp()
        eventi = [_evento("morte", ieri, personaggio="Zadok"), _evento("livello", ieri, personaggio="Lavinia")]
        with mock.patch("world.regia.eventi.leggi",
                        lambda dopo=0, limite=100, tipo=None: [e for e in eventi if e["tipo"] == tipo]):
            giornale.stampa_se_serve(datetime.datetime(2026, 12, 24, 8))

    def _pagina(self, indirizzo, stato=200):
        risposta = Client().get(indirizzo)
        self.assertEqual(risposta.status_code, stato, indirizzo)
        return risposta.content.decode()

    def test_prima_del_primo_numero(self):
        self.assertIn("in tipografia", self._pagina("/osservatore/"))
        self.assertNotIn("Leggi il giornale di oggi", self._pagina("/"))

    def test_pagina_nelle_due_lingue_senza_nomi(self):
        self._stampa()
        pagina = self._pagina("/osservatore/")
        self.assertIn("Osservatore di Arkham", pagina.replace("&#x27;", "'").title().replace("Di", "di"))
        self.assertIn("giovedì 24 dicembre", pagina)
        self.assertIn("Una morte violenta in un giorno", pagina)
        inglese = self._pagina("/osservatore/2026-12-24/?lang=en")
        self.assertIn("One violent death in a day", inglese)
        for testo in (pagina, inglese, self._pagina("/")):
            self.assertNotIn("Zadok", testo)
            self.assertNotIn("Lavinia", testo)
            self.assertNotIn("|w", testo)

    def test_home_e_numeri_inesistenti(self):
        self._stampa()
        self.assertIn("Leggi il giornale di oggi", self._pagina("/"))
        self._pagina("/osservatore/2020-01-01/", 404)
        self._pagina("/osservatore/pippo/", 404)

    def test_accenti(self):
        from web.website.views.osservatore import accenti, per_il_sito

        self.assertEqual(accenti("E' piu' tardi, perche' un po' di citta' c'e' gia': va' la', ne' di qua"),
                         "È più tardi, perché un po' di città c'è già: va' là, né di qua")
        self.assertEqual(per_il_sito("Scrivi |wNEWS|n <b>", "en"), "Scrivi <strong>NEWS</strong> &lt;b&gt;")


class TestNelMondo(_Base):
    def test_script_globali(self):
        from evennia.scripts.models import ScriptDB
        from world.costruisci_mondo import SCRIPT_GLOBALI
        from server.conf import at_server_startstop

        self.assertIn(("world.meteo", "avvia_meteo"), [s[:2] for s in SCRIPT_GLOBALI])
        self.assertIn(("world.giornale", "avvia_giornale"), [s[:2] for s in SCRIPT_GLOBALI])
        for _ in range(2):   # idempotenti
            meteo.avvia_meteo()
            giornale.avvia_giornale()
        self.assertEqual(ScriptDB.objects.filter(db_key__in=("meteo", "giornale")).count(), 2)
        self.assertEqual(set(meteo._leggi()), set(meteo.CLIMI))
        sorgente = open(at_server_startstop.__file__, encoding="utf-8").read()
        for nome in ("MeteoScript", "GiornaleScript"):
            self.assertIn(f"typeclasses.scripts.{nome}", sorgente)

    def test_descrizione_nella_lingua_di_chi_guarda(self):
        meteo.imposta("arkham", "pioggia")
        with con_lingua("en"), self._ora(12):
            self.assertIn("Piove", self.room1.return_appearance(self.char1))
