"""Economia, professioni, missioni e clan (audit del 15 dicembre 2026,
area ECO): ECO-4, ECO-5, CMB-22, ECO-6, ECO-7, ECO-8, ECO-9, ECO-11,
ECO-12, ECO-14, ECO-15, ECO-16, ECO-17, ECO-18, ECO-19."""

import time
from datetime import timedelta
from unittest import mock

from django.utils import timezone
from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

from world.lingua import con_lingua, rendi


def _cattura(oggetto):
    """Sostituisce oggetto.msg: ritorna la lista dei testi ricevuti."""
    ricevuti = []
    oggetto.msg = lambda text=None, *a, **k: ricevuti.append(str(text[0] if isinstance(text, tuple) else text))
    return ricevuti


class TestMissioni(EvenniaTest):
    """ECO-4, ECO-5, CMB-22, ECO-16 (MISSION BUY)."""

    def setUp(self):
        super().setUp()
        from world.rooms_bounty_office import TAG_CATEGORY, TAG_UFFICIO

        self.room1.tags.add(TAG_UFFICIO, category=TAG_CATEGORY)
        # una stanza a due passi dall'ufficio: room1 -> room2 -> room3
        self.room3 = create.create_object("typeclasses.rooms.Room", key="Vicolo lontano")
        create.create_object("typeclasses.exits.Exit", key="avanti", location=self.room2, destination=self.room3)

    def _missione(self, tipo):
        from world import pk

        with mock.patch.object(pk, "TIPI_MISSIONE", (tipo,)), mock.patch.object(pk, "PROBABILITA_NESSUNA_MISSIONE", 0):
            return pk.genera_missione(self.char1)

    def test_request_solo_all_ufficio(self):
        from world.pk import genera_missione

        self.char2.location = self.room2
        ok, messaggio = genera_missione(self.char2)
        self.assertFalse(ok)
        self.assertIn("Ufficio Taglie", rendi(messaggio, "it"))
        self.assertIsNone(self.char2.db.missione)

    def test_obiettivi_lontani_e_abbandono_pulito(self):
        from world.pk import COOLDOWN_MISSIONE_SCADUTA_SECONDI, _risolvi_dbref, abort_missione, genera_missione

        ok, _ = self._missione("recupero")
        self.assertTrue(ok)
        oggetto = _risolvi_dbref(self.char1.db.missione["oggetto_dbref"])
        self.assertEqual(oggetto.location, self.room3)  # non nella stanza del giocatore
        self.char1.db.fame = 10
        ok, _ = abort_missione(self.char1)
        self.assertTrue(ok)
        self.assertFalse(oggetto.pk)  # cancellato
        self.assertGreater(self.char1.db.missione_prossima_disponibile, time.time() + COOLDOWN_MISSIONE_SCADUTA_SECONDI - 5)
        ok, _ = genera_missione(self.char1)
        self.assertFalse(ok)  # niente rilancio immediato

        self.char1.db.missione_prossima_disponibile = 0
        ok, _ = self._missione("caccia")
        fuggitivo = _risolvi_dbref(self.char1.db.missione["bersaglio_dbref"])
        self.assertEqual(fuggitivo.location, self.room3)
        abort_missione(self.char1)
        self.assertFalse(fuggitivo.pk)

    def test_scadenza_chiude_da_sola(self):
        from world.pk import _risolvi_dbref, info_missione, stato_missione

        self._missione("recupero")
        oggetto = _risolvi_dbref(self.char1.db.missione["oggetto_dbref"])
        missione = self.char1.db.missione
        missione["scadenza"] = time.time() - 1
        self.char1.db.missione = missione
        self.assertEqual(stato_missione(self.char1), "WAITING")
        self.assertIsNone(self.char1.db.missione)
        self.assertFalse(oggetto.pk)
        self.assertIn("Non sei in missione", rendi(info_missione(self.char1), "it"))

    def test_completamento_toglie_l_oggetto(self):
        from world.pk import _risolvi_dbref, completa_missione

        self._missione("recupero")
        oggetto = _risolvi_dbref(self.char1.db.missione["oggetto_dbref"])
        oggetto.move_to(self.char1, quiet=True)
        ok, _ = completa_missione(self.char1)
        self.assertTrue(ok)
        self.assertFalse(oggetto.pk)

    def test_mission_buy_gold(self):
        from world.pk import lista_mission_buy, mission_buy

        self.char1.db.fame = 8
        oro = self.char1.db.gold or 0
        ok, _ = mission_buy(self.char1, "gold")
        self.assertTrue(ok)
        self.assertEqual(self.char1.db.gold, oro + 50)
        chiavi = [rendi(c, "en") for c, _, _ in lista_mission_buy()]
        self.assertIn("gold", chiavi)


class TestDibattitoEProfessioni(EvenniaTest):
    """ECO-6, ECO-7, ECO-9, ECO-16 (TRAIN)."""

    def test_debate_avversari_validi(self):
        self.char1.db.skills = {"debating": 30, "climb": 0}
        self.char1.db.move = 1000
        self.char1.db.xp = 0
        for avversario in (self.char1, self.room1, self.obj1):
            ok, _ = self.char1.dibatti_skill(avversario, "climb")
            self.assertFalse(ok)
        ok, messaggio = self.char1.dibatti_skill(self.char2, "climb")  # Char2 non sa dibattere
        self.assertFalse(ok)
        self.assertIn("dibattito", rendi(messaggio, "it"))
        self.assertEqual(self.char1.db.skills["climb"], 0)
        self.assertEqual(self.char1.db.move, 1000)

        self.char2.db.skills = {"debating": 1}
        self.char2.location = self.room2
        ok, _ = self.char1.dibatti_skill(self.char2, "climb")  # non e' qui
        self.assertFalse(ok)
        self.char2.location = self.room1
        self.char1.dibatti_skill(self.char2, "climb")
        self.assertLess(self.char1.db.move, 1000)  # questa volta il dibattito c'e' stato

    def test_prof_change_senza_nome(self):
        from commands.cthulhu import _trova_professione_per_nome

        self.assertIsNone(_trova_professione_per_nome(""))
        self.assertIsNone(_trova_professione_per_nome("a"))
        self.char1.db.active_profession = "musician"
        self.char1.db.practices = 9
        ricevuti = _cattura(self.char1)
        self.char1.execute_cmd("prof change")
        self.assertEqual(self.char1.db.active_profession, "musician")
        self.assertEqual(self.char1.db.practices, 9)
        self.assertTrue(any("prof change <" in r for r in ricevuti), ricevuti)

    def test_sacerdote_di_thanatos(self):
        from world.professions_avanzate import valuta_condizioni

        _, mancanti = valuta_condizioni(self.char1, "priest_of_thanatos")
        self.assertTrue(any("WORSHIP" in rendi(m, "it") for m in mancanti))
        self.char1.db.divinita = "thanatos"
        _, mancanti = valuta_condizioni(self.char1, "priest_of_thanatos")
        self.assertFalse(any("WORSHIP" in rendi(m, "it") for m in mancanti), mancanti)

    def test_train_singolare(self):
        self.char1.db.trains = 0
        ok, messaggio = self.char1.train_attributo("str")
        self.assertFalse(ok)
        self.assertIn("Ti serve 1 train", rendi(messaggio, "it"))


class TestClan(EvenniaTest):
    """ECO-8."""

    def setUp(self):
        super().setUp()
        from world.societies import RANGO_LEADER, SOCIETA, unisciti

        self.sid = next(iter(SOCIETA))
        unisciti(self.char1, self.sid, rango=RANGO_LEADER)
        self.r1 = _cattura(self.char1)
        self.r2 = _cattura(self.char2)

    def test_nome_vuoto(self):
        from commands.cthulhu_clan import CmdClan

        self.assertIsNone(CmdClan()._trova(""))
        self.assertIsNone(CmdClan()._trova("   "))

    def test_invito_consenso_promozione_e_guida(self):
        from world.societies import RANGO_CONSIGLIO, RANGO_LEADER, RANGO_MEMBRO, rango_in

        self.char1.execute_cmd(f"clan invite Char2 {self.sid}")
        self.assertEqual(rango_in(self.char2, self.sid), 0)  # solo un invito
        self.char2.execute_cmd(f"clan join {self.sid}")
        self.assertEqual(rango_in(self.char2, self.sid), RANGO_MEMBRO)
        for _ in range(3):
            self.char1.execute_cmd(f"clan promote Char2 {self.sid}")
        self.assertEqual(rango_in(self.char2, self.sid), RANGO_CONSIGLIO)  # mai leader per promozione
        self.char2.execute_cmd(f"clan expel Char {self.sid}")
        self.assertEqual(rango_in(self.char1, self.sid), RANGO_LEADER)
        self.char1.execute_cmd(f"clan expel Char {self.sid}")  # se stesso
        self.assertEqual(rango_in(self.char1, self.sid), RANGO_LEADER)
        self.char1.execute_cmd(f"clan leave {self.sid}")  # il leader non lascia il clan senza guida
        self.assertEqual(rango_in(self.char1, self.sid), RANGO_LEADER)
        self.char1.execute_cmd(f"clan handover Char2 {self.sid}")
        self.assertEqual(rango_in(self.char2, self.sid), RANGO_LEADER)
        self.assertEqual(rango_in(self.char1, self.sid), RANGO_CONSIGLIO)

    def test_rifiuto_invito(self):
        from world.societies import rango_in

        self.char1.execute_cmd(f"clan invite Char2 {self.sid}")
        self.char2.execute_cmd(f"clan leave {self.sid}")
        self.assertEqual(self.char2.db.inviti_societa, {})
        self.char2.execute_cmd(f"clan join {self.sid}")
        self.assertEqual(rango_in(self.char2, self.sid), 0)


class TestQuest(EvenniaTest):
    """ECO-11."""

    def test_id_inglesi_e_elenco(self):
        from world.quest import ID_QUEST_EN, QUESTS_SEMPLICI, elenco_quest, id_quest

        from world.indagini import casi

        self.assertEqual(set(ID_QUEST_EN),
                         set(QUESTS_SEMPLICI) | {"risveglio", "caso_harlow"} | {c.id for c in casi()})
        self.assertEqual(len(set(ID_QUEST_EN.values())), len(ID_QUEST_EN))
        self.assertEqual(id_quest("graduation"), "laurea")
        self.assertEqual(id_quest("first case"), "primo_caso")
        self.assertEqual(id_quest("primo_caso"), "primo_caso")
        self.assertIsNone(id_quest("xyz"))
        self.assertEqual(len(elenco_quest(self.char1)), len(ID_QUEST_EN))

    def test_quest_list(self):
        ricevuti = _cattura(self.char1)
        with con_lingua("en"):
            self.char1.execute_cmd("quest list")
        testo = "\n".join(ricevuti)
        self.assertIn("graduation", testo)
        self.assertIn("knight_of_ulthar", testo)


class TestNumeriUnicode(EvenniaTest):
    """ECO-15: nessun traceback con le cifre Unicode."""

    def test_comandi(self):
        self.room1.tags.add("building_first_bank", category="arkham_building")
        ricevuti = _cattura(self.char1)
        for comando in ("deposit ²", "withdraw ²", "exchange ² oro dollari", "forge sword ²",
                        "refit Obj ²", "gunsmith handgun .38 ²", "bounty Char2 ²"):
            self.char1.execute_cmd(comando)
        testo = "\n".join(ricevuti)
        self.assertNotIn("Traceback", testo)
        self.assertNotIn("ValueError", testo)


class TestOro(EvenniaTest):
    """ECO-17 (dotazione iniziale e oro dei mostri) ed ECO-18 (interessi)."""

    def _ghoul(self):
        from world.mostri import crea_mostro

        return crea_mostro("ghoul", self.room1)

    def test_dotazione_iniziale(self):
        from typeclasses.characters import ORO_INIZIALE

        nuovo = create.create_object("typeclasses.characters.Character", key="Nuovo", location=self.room1)
        self.assertEqual(nuovo.db.gold, ORO_INIZIALE)
        self.assertEqual(ORO_INIZIALE, 50)

    def test_oro_dei_mostri(self):
        from world.mostri import ORO_MOSTRO_MAX_PER_LIVELLO, ORO_MOSTRO_MIN_PER_LIVELLO, lascia_oro_mostro

        ghoul = self._ghoul()
        livello = ghoul.db.livello
        cadavere = create.create_object("typeclasses.objects.Corpse", key="cadavere", location=self.room1)

        self.char1.db.gold = 0
        self.char1.db.autogold = True
        oro = lascia_oro_mostro(ghoul, self.char1, cadavere)
        self.assertTrue(ORO_MOSTRO_MIN_PER_LIVELLO * livello <= oro <= ORO_MOSTRO_MAX_PER_LIVELLO * livello)
        self.assertEqual(self.char1.db.gold, oro)

        self.char1.db.gold = 0
        self.char1.db.autogold = False
        oro = lascia_oro_mostro(ghoul, self.char1, cadavere)
        monete = [o for o in cadavere.contents if o.is_typeclass("typeclasses.objects.Monete")]
        self.assertEqual(len(monete), 1)
        self.assertEqual(self.char1.db.gold, 0)
        monete[0].move_to(self.char1, quiet=True, move_type="get")
        self.assertEqual(self.char1.db.gold, oro)

        # un PNG che non e' del bestiario non lascia oro
        png = create.create_object("typeclasses.npcs.NPC", key="passante", location=self.room1)
        self.assertEqual(lascia_oro_mostro(png, self.char1, cadavere), 0)

    def test_interessi(self):
        from world.banca import (GIORNI_INATTIVITA_SENZA_INTERESSI, INTERESSE_MASSIMO_GIORNALIERO,
                                 applica_interesse_a_tutti, calcola_interesse, e_attivo)

        self.assertEqual(calcola_interesse(1), 0)
        self.assertEqual(calcola_interesse(99), 0)
        self.assertEqual(calcola_interesse(150), 1)
        self.assertEqual(calcola_interesse(10 ** 12), INTERESSE_MASSIMO_GIORNALIERO)
        self.assertEqual(calcola_interesse(-500), 0)

        self.account.last_login = timezone.now()
        self.account.save()
        self.account2.last_login = timezone.now() - timedelta(days=GIORNI_INATTIVITA_SENZA_INTERESSI + 1)
        self.account2.save()
        self.assertTrue(e_attivo(self.char1))
        self.assertFalse(e_attivo(self.char2))
        self.char1.db.banca = self.char2.db.banca = 5000
        applica_interesse_a_tutti()
        self.assertEqual(self.char1.db.banca, 5000 + INTERESSE_MASSIMO_GIORNALIERO)
        self.assertEqual(self.char2.db.banca, 5000)

    def test_interessi_da_scollegato(self):
        """Revisione della tornata 3: all'uscita Evennia toglie il legame
        personaggio-account (db_account None). Chi e' entrato da poco deve
        maturare gli interessi anche da scollegato."""
        from world.banca import GIORNI_INATTIVITA_SENZA_INTERESSI, e_attivo

        self.account.last_login = timezone.now()
        self.account.save()
        self.account.characters.add(self.char1)
        self.char1.db_account = None
        self.char1.save()
        self.assertTrue(e_attivo(self.char1))                      # dall'account, per i vecchi personaggi
        self.char1.db.ultimo_accesso = timezone.now() - timedelta(days=GIORNI_INATTIVITA_SENZA_INTERESSI + 2)
        self.assertFalse(e_attivo(self.char1))                     # la data scritta all'ingresso vince
        self.char1.db.ultimo_accesso = timezone.now()
        self.assertTrue(e_attivo(self.char1))


class TestForgiatura(EvenniaTest):
    """ECO-19."""

    def _materiale(self, chiave, qualita):
        oggetto = create.create_object("typeclasses.objects.Object", key=chiave, location=self.char1)
        oggetto.db.materiale_forgiatura = qualita
        return oggetto

    def test_materiale_meno_pregiato_o_scelto(self):
        from world.forgiatura import scegli_materiale

        mithril = self._materiale("una scheggia di mithril", 50)
        cristallo = self._materiale("un cristallo grezzo", 10)
        self.assertEqual(scegli_materiale(self.char1), (cristallo, True))
        self.assertEqual(scegli_materiale(self.char1, "mithril")[0], mithril)
        self.assertIsNone(scegli_materiale(self.char1, "diamante")[0])

    def test_refit_ha_un_tetto(self):
        from world.forgiatura import MARGINE_LIVELLO_REFIT, refit

        self.room1.db.incudine = None
        incudine = create.create_object("typeclasses.objects.Object", key="incudine", location=self.room1)
        incudine.db.incudine = True
        pezzo = create.create_object("typeclasses.objects.Object", key="corazza", location=self.char1)
        pezzo.db.slot = "corpo"
        pezzo.db.livello = 1
        self.char1.db.move = 1000
        troppo = self.char1.livello_per_equip() + MARGINE_LIVELLO_REFIT + 1
        ok, _ = refit(self.char1, pezzo, troppo)
        self.assertFalse(ok)
        self.assertEqual(pezzo.db.livello, 1)
        self.assertEqual(self.char1.db.move, 1000)


class TestRiallineamento(EvenniaTest):
    """ECO-12 ed ECO-14: COSTRUISCIMONDO ripara il database vecchio."""

    def test_lock_invisibilita(self):
        from world.costruisci_mondo import completa_attributi_viventi

        png = create.create_object("typeclasses.npcs.NPC", key="Vecchio PNG", location=self.room1)
        png.locks.add("view:all();search:all()")
        self.assertNotIn("invisibilita_permessa", str(png.locks))
        completa_attributi_viventi()
        self.assertIn("invisibilita_permessa", str(png.locks))
        self.assertEqual(completa_attributi_viventi().get(png.id), None)  # idempotente

    def test_non_morto_e_wimpy(self):
        from world.costruisci_mondo import riallinea_mostri_al_bestiario
        from world.mostri import crea_mostro

        ghoul = crea_mostro("ghoul", self.room1)
        ghoul.db.non_morto = False  # come i ghoul del database in esercizio
        ibrido = crea_mostro("ibrido_profondo", self.room1)
        ibrido.db.wimpy_soglia = 0
        toccati = riallinea_mostri_al_bestiario()
        self.assertTrue(ghoul.db.non_morto)
        self.assertEqual(ibrido.db.wimpy_soglia, 25)
        self.assertIn("non_morto", toccati[ghoul.id])
        self.assertEqual(riallinea_mostri_al_bestiario(), {})  # idempotente


class TestListeInInglese(EvenniaTest):
    """Revisione della tornata 3: QUEST e MISSION LIST univano le righe con
    un join semplice, e chi gioca in inglese le riceveva in italiano."""

    def test_quest_in_inglese(self):
        from world.lingua import con_lingua, rendi

        ricevuti = []
        self.char1.msg = lambda text=None, *a, **k: ricevuti.append(text[0] if isinstance(text, tuple) else text)
        self.char1.db.quest_progress = {"laurea": 1}
        self.char1.execute_cmd("quest")
        testo = "\n".join(str(rendi(r, "en")) for r in ricevuti if r is not None)
        self.assertIn("stage 1", testo)
        self.assertNotIn("tappa", testo)
