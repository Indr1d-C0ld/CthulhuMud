"""Le decisioni dell'utente del 17 dicembre 2026 sulle scelte rimaste
dall'audit del 15 dicembre (ANALISI_2026-12-15.md, § 16): ECO-10 (insegnanti
nuovi), ECO-17 (oro ai personaggi esistenti), CMB-31 (porte negli edifici),
CMB-15 (sonno magico come SLEEP), MAG-12 (Morso di Lupo da accettare) e
MAG-10 (ancore e Varco nelle stanze fuori portata)."""

import datetime
import time
from unittest import mock

from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

from world.lingua import con_lingua


def _testi(mock_msg):
    testi = []
    for chiamata in mock_msg.call_args_list:
        testo = chiamata.args[0] if chiamata.args else chiamata.kwargs.get("text")
        if isinstance(testo, tuple):
            testo = testo[0]
        testi.append(str(testo))
    return testi


def _stanza(chiave, tag=None, categoria=None):
    stanza = create.create_object("typeclasses.rooms.Room", key=chiave)
    stanza.db.desc = chiave
    if tag:
        stanza.tags.add(tag, category=categoria)
    return stanza


def _uscita(chiave, da, a):
    return create.create_object("typeclasses.exits.Exit", key=chiave, location=da, destination=a)


class TestInsegnanti(EvenniaTest):
    """ECO-10: l'armaiolo, il sacerdote e il Maestro Atal; il tetto di LEARN
    per insegnante e per skill; tutte le professioni avanzate ottenibili."""

    def _mondo(self):
        """Le stanze che la fase cerca, e il Dr. Armitage."""
        from world.npcs_newbie import crea_npc_newbie
        _stanza("Sala comune", "arkham_miskatonic_recall", "start_room")
        crea_npc_newbie()
        armeria = _stanza("Armeria", "building_browning_gunsmith", "arkham_building")
        self.browning = create.create_object("typeclasses.npcs.NPC", key="Charles Browning", location=armeria)
        self.browning.db.negozio = [{"chiave": "coltello", "prezzo": 12}]
        piazza = _stanza("Piazza", "ulthar_temple_recall", "start_room")
        self.sacerdote = create.create_object("typeclasses.npcs.NPC", key="un sacerdote del tempio",
                                              location=piazza)
        self.sacerdote.db.terapeuta = True
        self.tempio = _stanza("Il Grande Tempio di Ulthar", "ulthar_temple_interior", "ulthar_room")

    def test_prima_otto_professioni_chiuse(self):
        from world.insegnanti import professioni_irraggiungibili
        self._mondo()
        self.assertEqual(set(professioni_irraggiungibili()), {
            "arms_master", "evil_avatar", "good_avatar", "master_of_the_deep",
            "occult_master", "officer", "paladin", "ranger"})

    def test_fase_e_professioni_ottenibili(self):
        from world.insegnanti import insegna_skill_avanzate, massimi_raggiungibili, professioni_irraggiungibili
        self._mondo()
        esito = insegna_skill_avanzate()
        self.assertTrue(all(esito.values()), esito)
        self.assertEqual(professioni_irraggiungibili(), {})
        massimi = massimi_raggiungibili()
        for sid in ("sword", "axe", "dagger", "spear", "handgun"):
            self.assertEqual(massimi[sid], 85, sid)
        self.assertEqual(massimi["occult"], 95)
        self.assertEqual(massimi["theology"], 90)
        # il tetto alzato vale solo per l'occultismo e solo con Atal
        self.assertEqual(massimi["spell_casting"], 90)
        atal = [o for o in self.tempio.contents if o.tags.has("atal", category="insegnante_avanzato")]
        self.assertEqual(len(atal), 1)
        self.assertTrue(atal[0].intoccabile)
        self.assertEqual(atal[0].db.nome_en, "Master Atal")
        self.assertTrue(atal[0].db.desc_en)
        # idempotente: nessun Atal in piu', nessuna skill doppia
        insegna_skill_avanzate()
        self.assertEqual(len([o for o in self.tempio.contents if o.is_typeclass("typeclasses.npcs.NPC")]), 1)
        self.assertEqual(len(self.browning.db.skills_insegnabili), len(set(self.browning.db.skills_insegnabili)))
        self.assertIn("theology", self.sacerdote.db.skills_insegnabili)

    def test_learn_fino_al_tetto_dell_insegnante(self):
        maestro = create.create_object("typeclasses.npcs.NPC", key="Maestro", location=self.room1)
        maestro.db.skills_insegnabili = ["occult", "spell_casting"]
        maestro.db.tetti_insegnamento = {"occult": 95}
        altro = create.create_object("typeclasses.npcs.NPC", key="Altro", location=self.room1)
        altro.db.skills_insegnabili = ["occult"]
        self.char1.db.practices = 100
        self.char1.db.skills = {"occult": 90, "spell_casting": 90}
        ok, _ = self.char1.impara_da_insegnante(altro, "occult")
        self.assertFalse(ok)
        ok, _ = self.char1.impara_da_insegnante(maestro, "spell_casting")
        self.assertFalse(ok)                       # 90 per le altre skill, anche con lui
        for _ in range(20):
            self.char1.impara_da_insegnante(maestro, "occult")
        self.assertEqual(self.char1.db.skills["occult"], 95)
        ok, _ = self.char1.impara_da_insegnante(maestro, "occult")
        self.assertFalse(ok)

    def test_armaiolo_fino_a_85(self):
        armaiolo = create.create_object("typeclasses.npcs.NPC", key="Armaiolo", location=self.room1)
        armaiolo.db.skills_insegnabili = ["sword"]
        armaiolo.db.tetti_insegnamento = {"sword": 85}
        self.char1.db.practices = 100
        self.char1.db.skills = {}
        for _ in range(60):
            self.char1.impara_da_insegnante(armaiolo, "sword")
        self.assertEqual(self.char1.db.skills["sword"], 85)

    def test_learn_mostra_il_tetto(self):
        maestro = create.create_object("typeclasses.npcs.NPC", key="Maestro", location=self.room1)
        maestro.db.skills_insegnabili = ["occult", "spell_casting"]
        maestro.db.tetti_insegnamento = {"occult": 95}
        with mock.patch.object(self.char1, "msg") as msg:
            self.char1.execute_cmd("learn Maestro")
        testo = " ".join(_testi(msg))
        self.assertIn("95%", testo)
        self.assertIn("90%", testo)


class TestOroIniziale(EvenniaTest):
    """ECO-17: 50 oro una volta sola ai personaggi nati prima."""

    def test_fase(self):
        from typeclasses.characters import ORO_INIZIALE
        from world.costruisci_mondo import ORO_INIZIALE_ALLA_NASCITA_DAL, dai_oro_iniziale_mancante
        vecchio = self.char2
        vecchio.attributes.remove("oro_iniziale_dato")
        vecchio.db.gold = 7
        vecchio.db_date_created = ORO_INIZIALE_ALLA_NASCITA_DAL - datetime.timedelta(days=3)
        vecchio.save()
        nuovo = self.char1
        nuovo.attributes.remove("oro_iniziale_dato")
        nuovo.db.gold = 12                    # nato dopo: i 50 li ha gia' avuti (e spesi)
        esito = dai_oro_iniziale_mancante()
        self.assertIn(vecchio.id, esito["dati"])
        self.assertIn(nuovo.id, esito["segnati"])
        self.assertEqual(vecchio.db.gold, 7 + ORO_INIZIALE)
        self.assertEqual(nuovo.db.gold, 12)
        self.assertTrue(vecchio.db.oro_iniziale_dato and nuovo.db.oro_iniziale_dato)
        # idempotente
        self.assertEqual(dai_oro_iniziale_mancante(), {"dati": [], "segnati": []})
        self.assertEqual(vecchio.db.gold, 7 + ORO_INIZIALE)

    def test_la_creazione_segna(self):
        nato = create.create_object("typeclasses.characters.Character", key="Neonato", location=self.room1)
        self.assertTrue(nato.db.oro_iniziale_dato)
        self.assertEqual(nato.db.gold, 50)

    def test_png_esclusi(self):
        from world.costruisci_mondo import dai_oro_iniziale_mancante
        png = create.create_object("typeclasses.npcs.NPC", key="Bottegaio", location=self.room1)
        dai_oro_iniziale_mancante()
        self.assertFalse(png.attributes.has("oro_iniziale_dato"))


class TestPorte(EvenniaTest):
    """CMB-31: porte senza chiavi negli edifici della fonte, aperte alla
    nascita, che si riaprono da sole."""

    def _edificio(self, chiave, nome_dalla_via):
        edificio = _stanza(chiave, f"building_{chiave}", "arkham_building")
        _uscita(nome_dalla_via, self.room1, edificio)
        _uscita("fuori", edificio, self.room1)
        return edificio

    def test_fase(self):
        from world.porte import PORTE_DEGLI_EDIFICI, e_porta, metti_porte_degli_edifici
        macelleria = self._edificio("barlows_butcher", "macelleria")
        esito = metti_porte_degli_edifici()
        self.assertEqual(esito["barlows_butcher"], "nuova")
        self.assertEqual({k for k, v in esito.items() if v == "manca"}, set(PORTE_DEGLI_EDIFICI) - {"barlows_butcher"})
        fuori = macelleria.exits[0]
        dentro = next(u for u in self.room1.exits if u.destination == macelleria)
        for lato in (fuori, dentro):
            self.assertTrue(lato.db.porta)
            self.assertFalse(lato.db.chiusa)
            self.assertIn("porta_aperta", lato.locks.get("traverse"))
        self.assertTrue(e_porta(dentro))
        # idempotente, e non riapre una porta chiusa
        dentro.db.chiusa = fuori.db.chiusa = True
        self.assertEqual(metti_porte_degli_edifici()["barlows_butcher"], "c'era")
        self.assertTrue(fuori.db.chiusa)
        # le uscite che non sono porte restano libere
        self.assertFalse(e_porta(self.exit))

    def test_chiusa_blocca_e_si_riapre(self):
        from world import porte
        self._edificio("barlows_butcher", "macelleria")
        porte.metti_porte_degli_edifici()
        dentro = next(u for u in self.room1.exits if u.key == "macelleria")
        with mock.patch("world.magic._programma") as programma:
            ok, _ = porte.chiudi(self.char1, dentro)
        self.assertTrue(ok)
        (secondi, funzione, uscita, segno), _ = programma.call_args
        self.assertEqual(secondi, porte.SECONDI_PORTA_CHIUSA)
        # char2 e' un giocatore (char1 e' dello staff, che le porte non fermano)
        self.assertFalse(dentro.access(self.char2, "traverse"))
        with mock.patch.object(self.char2, "msg") as msg:
            dentro.at_failed_traverse(self.char2)
        self.assertIn("OPEN macelleria", _testi(msg)[0])
        # una chiusura piu' recente non si riapre per la callback vecchia
        funzione(uscita, segno - 1)
        self.assertTrue(dentro.db.chiusa)
        funzione(uscita, segno)
        self.assertFalse(dentro.db.chiusa)
        self.assertFalse(porte.lato_opposto(dentro).db.chiusa)
        self.assertTrue(dentro.access(self.char2, "traverse"))

    def test_messaggi_in_italiano(self):
        from world import porte
        edificio = self._edificio("barlows_butcher", "macelleria")
        porte.metti_porte_degli_edifici()
        with con_lingua("it"):
            self.assertEqual(str(porte.porta(edificio.exits[0], True)), "La porta d'uscita")
        dentro = next(u for u in self.room1.exits if u.key == "macelleria")
        with mock.patch("world.magic._programma"):
            ok, messaggio = porte.chiudi(self.char1, dentro)
            ok, messaggio = porte.chiudi(self.char1, dentro)
        self.assertEqual(messaggio.per("it"), "La porta verso macelleria e' gia' chiusa.")


class TestSonnoMagico(EvenniaTest):
    """CMB-15: chi dorme per un incantesimo ha i limiti di SLEEP e non si
    sveglia da solo; WAKE di un altro lo sveglia; scade da solo."""

    def setUp(self):
        super().setUp()
        from world.effetti import applica_stato
        applica_stato(self.char1, "addormentato", 30, None)

    def test_comandi_limitati(self):
        from server.conf.inputfuncs import _bloccato_dal_sonno
        from world.posizione import MESSAGGIO_SONNO_MAGICO
        self.assertEqual(_bloccato_dal_sonno(self.char1, "say ciao"), MESSAGGIO_SONNO_MAGICO)
        self.assertEqual(_bloccato_dal_sonno(self.char1, "get pane"), MESSAGGIO_SONNO_MAGICO)
        self.assertIsNone(_bloccato_dal_sonno(self.char1, "look"))
        self.assertIsNone(_bloccato_dal_sonno(self.char1, "score"))
        uscita = self.exit.key
        self.assertEqual(_bloccato_dal_sonno(self.char1, uscita), MESSAGGIO_SONNO_MAGICO)
        self.assertIsNone(_bloccato_dal_sonno(self.char2, "say ciao"))

    def test_non_si_sveglia_da_solo(self):
        from world.posizione import tenta_rest, tenta_sleep, tenta_stand, tenta_wake
        for tentativo in (tenta_stand, tenta_rest, tenta_sleep):
            ok, _ = tentativo(self.char1)
            self.assertFalse(ok)
        tenta_wake(self.char1, "")
        tenta_wake(self.char1, "me")
        self.assertTrue(self.char1.db.stati.get("addormentato"))
        with mock.patch.object(self.char1, "msg"):
            self.char1.execute_cmd("wake")
        self.assertTrue(self.char1.db.stati.get("addormentato"))

    def test_wake_di_un_altro(self):
        from world.posizione import tenta_wake
        with mock.patch("world.posizione.random.random", return_value=0.99):
            tenta_wake(self.char2, self.char1.key)
        self.assertFalse((self.char1.db.stati or {}).get("addormentato"))
        self.assertEqual(list(self.char1.scripts.get("stato_addormentato")), [])

    def test_scade_da_solo(self):
        from server.conf.inputfuncs import _bloccato_dal_sonno
        script = self.char1.scripts.get("stato_addormentato")[0]
        with mock.patch("evennia.utils.delay"):
            script.at_repeat()
        self.assertFalse(self.char1.db.stati.get("addormentato"))
        self.assertIsNone(_bloccato_dal_sonno(self.char1, "say ciao"))


class TestMorsoDiLupoOfferto(EvenniaTest):
    """MAG-12: il Morso di Lupo e' un'offerta che si accetta con WERE ACCEPT."""

    def _mago(self):
        self.char1.db.skills = {"spell_casting": 100, "way_of_nature": 100}
        self.char1.db.mana = self.char1.db.mana_max = 1000

    def test_offerta_e_accettazione(self):
        from world import magic
        magic._effetto_wolfbite(self.char1, self.char2, None)
        self.assertIsNone(self.char2.db.sottorazza)
        self.assertTrue(self.char2.ndb.offerta_induzione.get("morso_di_lupo"))
        with mock.patch.object(self.char2, "msg") as msg:
            self.char2.execute_cmd("were accept")
        self.assertEqual(self.char2.db.sottorazza, "were")
        self.assertEqual(self.char2.db.generazione, 4)
        self.assertTrue(any("Licantropo" in t or "Werewolf" in t for t in _testi(msg)))
        self.assertIsNone(self.char2.ndb.offerta_induzione)

    def test_senza_offerta_o_scaduta(self):
        from world import magic
        from world.sottorazze import accetta_induzione
        ok, messaggio = accetta_induzione(self.char2, "were")
        self.assertFalse(ok)
        self.assertIn("morso del lupo", messaggio.per("it"))
        magic._effetto_wolfbite(self.char1, self.char2, None)
        self.char2.ndb.offerta_induzione["scade"] = time.time() - 1
        self.assertFalse(accetta_induzione(self.char2, "were")[0])
        self.assertIsNone(self.char2.db.sottorazza)

    def test_lanciatore_andato_via(self):
        from world import magic
        from world.sottorazze import accetta_induzione
        magic._effetto_wolfbite(self.char1, self.char2, None)
        self.char1.location = self.room2
        self.assertFalse(accetta_induzione(self.char2, "were")[0])
        self.assertIsNone(self.char2.db.sottorazza)

    def test_non_serve_il_gruppo_e_niente_pk(self):
        from world import magic
        self._mago()
        ok, _ = magic.lancia_incantesimo(self.char1, "wolfbite", self.char2)
        self.assertTrue(ok)
        self.assertLess(self.char1.db.mana, 1000)

    def test_rifiuti_prima_del_mana(self):
        from world import magic
        self._mago()
        self.char2.db.sottorazza = "lich"
        ok, _ = magic.lancia_incantesimo(self.char1, "wolfbite", self.char2)
        self.assertFalse(ok)
        ok, _ = magic.lancia_incantesimo(self.char1, "wolfbite", self.char1)
        self.assertFalse(ok)
        self.assertEqual(self.char1.db.mana, 1000)


class TestStanzeFuoriPortata(EvenniaTest):
    """MAG-10: nessuna ancora nelle stanze fuori portata, nessun Varco o
    Evocazione che ci porti da fuori; le ancore vecchie si dissolvono."""

    def setUp(self):
        super().setUp()
        self.sogno = _stanza("Sentiero di sogno", "dlo_prova", "dreamlands_overworld")
        self.sogno2 = _stanza("Altro sentiero", "dlo_prova2", "dreamlands_overworld")

    def test_ancore_rifiutate(self):
        from world import magic
        self.char1.location = self.sogno
        magic._effetto_psychic_anchor(self.char1, None, None)
        magic._effetto_material_anchor(self.char1, None, None)
        self.assertIsNone(self.char1.db.ancora_psichica)
        self.assertIsNone(self.char1.db.ancora_materiale)
        self.char1.db.skills = {"spell_casting": 100, "psychic_anchor": 100}
        self.char1.db.mana = 1000
        for sid in ("psychic_anchor", "material_anchor"):
            ok, _ = magic.lancia_incantesimo(self.char1, sid, None)
            self.assertFalse(ok, sid)
        self.assertEqual(self.char1.db.mana, 1000)

    def test_ancora_vecchia_si_dissolve_al_richiamo(self):
        from world import magic
        self.char1.db.ancora_materiale = self.sogno
        self.char1.db.ancora_psichica = self.room2
        magic._effetto_word_of_recall(self.char1, None, None)
        self.assertFalse(self.char1.attributes.has("ancora_materiale"))
        self.assertEqual(self.char1.location, self.room2)   # vale l'altra

    def test_varco_da_fuori_no_da_dentro_si(self):
        from world import magic
        self.char2.location = self.sogno
        magic._effetto_gate(self.char1, self.char2, None)
        self.assertEqual(self.char1.location, self.room1)
        self.char1.location = self.sogno2
        magic._effetto_gate(self.char1, self.char2, None)
        self.assertEqual(self.char1.location, self.sogno)

    def test_evocazione_nel_sogno_da_fuori(self):
        from world import magic
        self.char1.location = self.sogno
        with mock.patch("world.yithian.possibilita_successo_mindtransfer", return_value=100):
            magic._effetto_summon(self.char1, self.char2, None)
        self.assertEqual(self.char2.location, self.room1)

    def test_portale_da_una_stanza_fuori_portata(self):
        from world import magic
        self.char1.location = self.sogno
        self.char1.db.ancora_psichica = self.room2
        magic._effetto_portal(self.char1, None, None)
        self.assertFalse([u for u in self.sogno.exits if "varco" in u.key])

    # ---- decisione dell'utente del 22 dicembre 2026: gli Yithiani

    def _biblioteca(self):
        return _stanza("Biblioteca", "yithian_library_prova", "start_room")

    def test_yithiano_ancora_la_sua_biblioteca(self):
        from world import magic
        biblioteca = self._biblioteca()
        for razza, attesa in (("human", None), ("yithian", biblioteca)):
            self.char1.db.race = razza
            self.char1.location = biblioteca
            magic._effetto_psychic_anchor(self.char1, None, None)
            magic._effetto_material_anchor(self.char1, None, None)
            self.assertEqual(self.char1.db.ancora_psichica, attesa, razza)
            self.assertEqual(self.char1.db.ancora_materiale, attesa, razza)
        self.char1.location = self.room1
        magic._effetto_word_of_recall(self.char1, None, None)
        self.assertEqual(self.char1.location, biblioteca)
        # il sogno resta vietato anche a loro
        self.char1.location = self.sogno
        self.char1.db.ancora_materiale = None
        magic._effetto_material_anchor(self.char1, None, None)
        self.assertIsNone(self.char1.db.ancora_materiale)

    def test_nessun_portale_verso_la_biblioteca(self):
        """Un varco farebbe entrare chiunque: si rifiuta, senza sciogliere
        l'ancora e senza spendere mana."""
        from world import magic
        biblioteca = self._biblioteca()
        self.char1.db.race = "yithian"
        self.char1.db.ancora_psichica = biblioteca
        self.char1.db.fame = 50
        magic._effetto_portal(self.char1, None, None)
        magic._effetto_divine_portal(self.char1, None, None)
        self.assertFalse([u for u in list(self.room1.exits) + list(biblioteca.exits) if "varco" in u.key])
        self.assertEqual(self.char1.db.ancora_psichica, biblioteca)
        self.assertEqual(self.char1.db.fame, 50)
        self.char1.db.skills = {"spell_casting": 100, "portal": 100}
        self.char1.db.mana = 1000
        ok, _ = magic.lancia_incantesimo(self.char1, "portal", None)
        self.assertFalse(ok)
        self.assertEqual(self.char1.db.mana, 1000)

    def test_chi_non_e_piu_yithiano_perde_l_ancora(self):
        from world import magic
        self.char1.db.race = "human"
        self.char1.db.ancora_materiale = self._biblioteca()
        magic._effetto_word_of_recall(self.char1, None, None)
        self.assertEqual(self.char1.location, self.room1)
        self.assertFalse(self.char1.attributes.has("ancora_materiale"))


class TestPorteInElenco(EvenniaTest):
    """Decisioni dell'utente del 22 dicembre 2026: LOOK segna le porte
    chiuse, e la regia regola dopo quanto si riaprono."""

    def test_look_segna_la_porta_chiusa(self):
        uscita = _uscita("fuori", self.room1, self.room2)
        for lingua, attesa in (("it", "fuori (chiusa)"), ("en", "out (closed)")):
            with mock.patch("typeclasses.objects.lingua_di", return_value=lingua), \
                    mock.patch("world.lingua.lingua_di", return_value=lingua):
                uscita.db.chiusa = False
                self.assertNotIn(attesa, self.room1.return_appearance(self.char1))
                uscita.db.chiusa = True
                self.assertIn(attesa, self.room1.return_appearance(self.char1))
                self.assertNotIn("(", uscita.get_display_name(self.char2))

    def test_regolazione_della_regia(self):
        from world import porte
        from world.regia import regolazioni
        voce = regolazioni.PER_CHIAVE["SECONDI_PORTA_CHIUSA"]
        self.assertEqual(regolazioni._modulo(voce), porte)
        self.assertEqual(porte.SECONDI_PORTA_CHIUSA, 300)
