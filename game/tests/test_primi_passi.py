"""L'ingresso nel gioco e l'indagine guidata «Il caso Harlow» (22 dicembre
2026): iscrizione che entra subito, «gioca subito», aiuto breve, i due finali
del caso, la protezione dei primi passi e le anteprime del sito."""

import random
from contextlib import contextmanager
from unittest import mock

from django.test import RequestFactory
from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

from world import caso_harlow as caso
from world.lingua import con_lingua, rendi


def _registra(entita):
    """Raccoglie i messaggi mandati a un'entita', in italiano."""
    ricevuti = []

    def msg(text=None, *args, **kwargs):
        if isinstance(text, tuple):
            text = text[0]
        ricevuti.append(str(rendi(text, "it")))

    entita.msg = msg
    return ricevuti


def _campus():
    """Il minimo della Miskatonic: ingresso, sala comune e Armitage."""
    from world.rooms_newbie import ANCORE_MONDO

    ingresso = create.create_object("typeclasses.rooms.Room", key=ANCORE_MONDO["arkham_miskatonic"]["ancora"])
    sala = create.create_object("typeclasses.rooms.Room", key="Sala Comune")
    sala.tags.add("arkham_miskatonic", category=caso.CATEGORIA)
    armitage = create.create_object("typeclasses.npcs.NPC", key="Dr. Henry Armitage", location=sala)
    armitage.tags.add("armitage", category=caso.TAG_PNG)
    creati = caso.crea_caso_harlow()
    return ingresso, sala, armitage, creati


@contextmanager
def _collegato(personaggio):
    with mock.patch.object(personaggio.sessions, "count", return_value=1):
        yield


class TestCasoHarlow(EvenniaTest):
    def setUp(self):
        super().setUp()
        self.ingresso, self.sala, self.armitage, self.creati = _campus()
        self.pym = caso._con_tag("pym", caso.TAG_PNG)
        self.pg = self.char1
        self.account.is_superuser = False
        self.account.save()
        self.account.permissions.clear()
        self.pg.permissions.clear()
        self.msg = _registra(self.pg)
        from world.gioca_subito import professioni
        from world.personaggi_preimpostati import applica_preset

        applica_preset(self.pg, professioni()[0], genere="f")
        self.pg.db.hp = self.pg.db.hp_max = 20
        self.pg.db.sanity = self.pg.db.sanity_max = 100
        ritardo = mock.patch("world.caso_harlow.delay")
        self.delay = ritardo.start()
        self.addCleanup(ritardo.stop)
        self.pg.location = self.sala

    def _va(self, nome):
        uscita = next(e for e in self.pg.location.exits if e.key == nome)
        uscita.at_traverse(self.pg, uscita.destination)

    def _guarda(self, *parole):
        for parola in parole:
            caso.dettaglio_guardato(self.pg, parola)

    def _fino_alle_gallerie(self, torcia=True):
        caso.parla_con(self.pg, self.armitage, [])
        self.pg.location = caso._con_tag("caso_dormitorio")
        self._guarda("pagina", "cassetto", "muro")
        self.assertEqual(caso.tappa(self.pg), caso.CUSTODE)
        self.pg.location = self.ingresso
        caso.parla_con(self.pg, self.pym, [])
        caso.parla_con(self.pg, self.pym, ["cantine"])
        self.assertEqual(caso.tappa(self.pg), caso.CANTINE)
        self._va("cantine")
        self._va("gallerie")
        self.assertEqual(caso._luogo(self.pg), "caso_gallerie")

    def _creature(self):
        return [o for o in caso._con_tag("caso_camera").contents if o.db.caso_di]

    def test_costruzione_idempotente(self):
        self.assertEqual(self.creati, len(caso.STANZE) + len(caso.USCITE) + 1)
        self.assertEqual(caso.crea_caso_harlow(), 0)

    def test_cantine_chiuse(self):
        self.pg.location = self.ingresso
        self._va("cantine")
        self.assertEqual(self.pg.location, self.ingresso)
        self.assertIn("chiusa a chiave", self.msg[-1])

    def test_indizi_prima_del_caso(self):
        """Chi trova la stanza da solo viene mandato da Armitage."""
        self.pg.location = caso._con_tag("caso_dormitorio")
        self._guarda("pagina")
        self.assertEqual(caso.stato(self.pg)["indizi"], [])
        self.assertIn("CHIEDI ARMITAGE", self.msg[-1])

    def test_archi_al_buio(self):
        self._fino_alle_gallerie()
        for oggetto in list(self.pg.contents):
            oggetto.delete()
        self._va("spirale")
        self.assertEqual(caso._luogo(self.pg), "caso_gallerie")
        self.assertIn("Serve una luce", self.msg[-1])
        self.assertFalse(caso.puo_vedere_dettagli(self.pg))

    def test_arco_sbagliato(self):
        self._fino_alle_gallerie()
        self._va("stella")
        self.assertEqual(caso._luogo(self.pg), "caso_cantine")
        self.assertEqual(self.pg.db.sanity, 100 - caso.SANITA_ARCO)

    def test_finale_con_il_nome(self):
        self._fino_alle_gallerie()
        self._guarda("graffi")
        self.assertTrue(caso.conosce_il_nome(self.pg))
        self._va("spirale")
        self.assertEqual(len(self._creature()), 1)
        caso.parola_detta(self.pg, "aiuto")
        self.assertEqual(caso.tappa(self.pg), caso.CAMERA)
        caso.parola_detta(self.pg, "Gho... Rath!")
        self.assertEqual(self._creature(), [])
        self._concludi("nome")

    def test_finale_con_la_forza(self):
        self._fino_alle_gallerie()
        self._va("spirale")
        creatura = self._creature()[0]
        creatura.at_death(self.pg)
        self.assertEqual(self._creature(), [])
        self._concludi("forza")

    def _concludi(self, finale):
        self.assertEqual(caso.tappa(self.pg), caso.RITORNO)
        self.pg.location = self.sala
        oro = self.pg.db.gold or 0
        caso.parla_con(self.pg, self.armitage, [])
        self.assertEqual(caso.stato(self.pg)["finale"], finale)
        self.assertEqual(caso.tappa(self.pg), caso.CONCLUSO)
        self.assertEqual(self.pg.db.gold, oro + caso.ORO_PREMIO)
        self.assertEqual(self.pg.livello_personaggio(), 1)
        # il premio si riceve una volta sola
        caso.parla_con(self.pg, self.armitage, [])
        self.assertEqual(self.pg.db.gold, oro + caso.ORO_PREMIO)
        for lingua in ("it", "en"):
            with con_lingua(lingua):
                self.assertTrue(str(rendi(caso.taccuino(self.pg), lingua)))

    def test_uscendo_la_cosa_svanisce(self):
        self._fino_alle_gallerie()
        self._va("spirale")
        self._va("gallerie")
        self.assertEqual(self._creature(), [])
        self._va("spirale")
        self.assertEqual(len(self._creature()), 1)

    def test_ogni_giocatore_ha_la_sua_cosa(self):
        self._fino_alle_gallerie()
        self._va("spirale")
        self.char2.db.caso_harlow = {"tappa": caso.CANTINE, "indizi": [], "finale": None}
        self.char2.location = caso._con_tag("caso_camera")
        caso.arriva_nella_camera(self.char2)
        self.assertEqual({c.db.caso_di for c in self._creature()}, {self.pg, self.char2})

    def test_quest_nell_elenco(self):
        from world.quest import elenco_quest, id_quest

        self.assertEqual(id_quest("harlow_case"), "caso_harlow")
        self.assertEqual(elenco_quest(self.pg)[0][0], "caso_harlow")

    def test_lo_scontro_e_alla_portata_di_chi_comincia(self):
        """Personaggio di livello 0 contro la cosa: si deve poter perdere, ma
        di rado. Dadi con seme fisso, quindi il risultato e' ripetibile."""
        from world.combat import risolvi_round
        from world.personaggi_preimpostati import applica_preset
        from world.gioca_subito import professioni

        random.seed(1928)
        vinte = prove = 0
        for prof in professioni():
            applica_preset(self.pg, prof, genere="f")
            for _ in range(12):
                prove += 1
                self.pg.location = caso._con_tag("caso_camera")
                self.pg.db.hp = self.pg.db.hp_max
                self.pg.db.caso_harlow = {"tappa": caso.CAMERA, "indizi": [], "finale": None}
                caso.arriva_nella_camera(self.pg)
                creatura = self._creature()[0]
                with mock.patch("world.combat.gestisci_morte"):
                    self.pg.db.combat_target, creatura.db.combat_target = creatura, self.pg
                    for _round in range(80):
                        risolvi_round(self.pg)
                        if creatura.db.hp <= 0:
                            vinte += 1
                            break
                        risolvi_round(creatura)
                        if self.pg.db.hp <= 0:
                            break
                self.pg.db.combat_target = None
                creatura.delete()
        print(f"\ncaso Harlow: vinti {vinte} scontri su {prove}")
        self.assertGreaterEqual(vinte / prove, 0.8)


class TestPrimiPassi(EvenniaTest):
    def test_protezione(self):
        """Sotto LIVELLO_PRIMI_PASSI i mostri non attaccano per primi."""
        from world import mostri

        png = create.create_object("typeclasses.npcs.NPC", key="Sciacallo", location=self.room1)
        png.db.attacca_a_vista, png.db.livello = True, 6
        with _collegato(self.char2):
            with mock.patch("world.esperienza.livello_effettivo", return_value=mostri.LIVELLO_PRIMI_PASSI - 1):
                self.assertFalse(mostri.tenta_aggro(png, self.char2))
                with mock.patch("world.mostri.LIVELLO_PRIMI_PASSI", 0):
                    self.assertTrue(mostri.tenta_aggro(png, self.char2))

    def test_gioca_subito(self):
        from world.gioca_subito import crea, professioni

        _campus()
        self.assertEqual(len(professioni()), 5)
        with self.settings(MAX_NR_CHARACTERS=5):
            personaggio, errore = crea(self.account, self.session, "herbert")
        self.assertIsNone(errore)
        self.assertEqual(personaggio.key, "Herbert")
        self.assertFalse(personaggio.attributes.get("chargen_step", default=None))
        self.assertIn(personaggio.db.active_profession, professioni())
        self.assertTrue(personaggio.db.hp_max)

    def test_gioca_subito_nome_rifiutato(self):
        from evennia.objects.models import ObjectDB
        from world.gioca_subito import crea

        prima = ObjectDB.objects.count()
        personaggio, errore = crea(self.account, self.session, "x9!")
        self.assertIsNone(personaggio)
        self.assertTrue(errore)
        self.assertEqual(ObjectDB.objects.count(), prima)

    def test_aiuto_breve(self):
        from commands.cthulhu_help import alle_prime_armi

        self.assertFalse(alle_prime_armi(self.char1))  # superuser
        self.assertTrue(alle_prime_armi(self.char2))
        self.char2.livello_personaggio = lambda: 5
        self.assertFalse(alle_prime_armi(self.char2))

    def test_create_entra_subito(self):
        from commands.cthulhu_unloggedin import CmdUnconnectedCreate

        comando = CmdUnconnectedCreate()
        sessione = mock.MagicMock(address="127.0.0.1")
        sessione.ndb.lingua = "en"
        comando.caller = comando.session = sessione
        comando.args = "carter Prova-9x7q-Zeta"
        nuovo = mock.MagicMock()
        with mock.patch("commands.cthulhu_unloggedin.class_from_module") as classe, \
                mock.patch("world.lingua.imposta_lingua_account") as lingua, \
                mock.patch("world.notifiche.notifica_nuovo_account"):
            classe.return_value.normalize_username.side_effect = lambda n: n
            classe.return_value.create.return_value = (nuovo, [])
            passo = comando.func()
            next(passo)
            with self.assertRaises(StopIteration):
                passo.send("y")
        lingua.assert_called_once_with(nuovo, "en")
        sessione.sessionhandler.login.assert_called_once_with(sessione, nuovo)


class TestAnteprimeDelSito(EvenniaTest):
    def test_descrizione_e_immagine(self):
        import os

        from django.conf import settings
        from web.lingua_web import DESCRIZIONE, contesto

        for lingua in ("it", "en"):
            self.assertLessEqual(len(DESCRIZIONE.per(lingua)), 160)
        dati = contesto(RequestFactory().get("/", HTTP_HOST="localhost"))
        self.assertEqual(dati["origine_sito"], "http://localhost")
        self.assertTrue(dati["descrizione_sito"])
        self.assertTrue(os.path.exists(os.path.join(
            settings.GAME_DIR, "web", "static", "website", "images", "anteprima.jpg")))
