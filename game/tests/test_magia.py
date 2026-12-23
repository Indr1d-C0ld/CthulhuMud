"""La magia (audit del 15 dicembre 2026, MAG-21): coerenza del catalogo e
un lancio di ogni incantesimo su un bersaglio adatto, senza aspettare i
tempi di lancio. Versione ridotta delle prove dell'audit (catalogo.py e
massa.py), che hanno trovato MAG-1, MAG-6, MAG-12 e MAG-16.

In fondo, un test per ciascuna delle correzioni MAG-1 e MAG-10 - MAG-20."""

import os
import re
import traceback
from unittest import mock

from django.test import SimpleTestCase
from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

from world import magic, meteo
from world.dreamlands import CROCEVIA_CATEGORY, CROCEVIA_TAG
from world.lingua import Testo
from world.spells import SPELLS, trova_incantesimo

# Testi per gli incantesimi che chiedono un'indicazione
TESTI = {
    "change_size": "maggiore", "clairvoyance": "nord", "control_weather": "peggiore",
    "greater_creation": "scudo", "lesser_creation": "barca", "locate_object": "sasso",
    "power_word": "abracadabra", "telekinesis": "sasso nord", "ventriloquate": "Bersaglio ciao a tutti",
    "destroy_portal": "nord", "personalize_portal": "nord",
}


class TestCatalogo(SimpleTestCase):
    def test_ogni_incantesimo_ha_il_suo_effetto(self):
        self.assertEqual(sorted(set(SPELLS) - set(magic._EFFETTI)), [])
        self.assertEqual(sorted(set(magic._EFFETTI) - set(SPELLS)), [])

    def test_campi(self):
        from world.skills import SKILLS

        problemi = []
        for sid, voce in SPELLS.items():
            nome = voce.get("nome")
            if not isinstance(nome, Testo) or not nome.per("it") or not nome.per("en"):
                problemi.append((sid, "nome non bilingue"))
            # Riserva di Mana consuma tutto il mana: il costo nominale e' 0
            minimo = 0 if sid == "mana_storage" else 1
            if not isinstance(voce.get("costo_mana"), int) or voce["costo_mana"] < minimo:
                problemi.append((sid, "costo_mana", voce.get("costo_mana")))
            if voce.get("skill_richiesta") not in SKILLS:
                problemi.append((sid, "skill inesistente", voce.get("skill_richiesta")))
            descrizione = voce.get("descrizione")
            if not isinstance(descrizione, Testo) or not descrizione.per("it") or not descrizione.per("en"):
                problemi.append((sid, "descrizione non bilingue"))
        self.assertEqual(problemi, [])

    def test_si_trovano_per_id_e_nome_inglese(self):
        sbagliati = []
        for sid, voce in SPELLS.items():
            for nome in (sid, sid.replace("_", " "), voce["nome"].per("en")):
                if trova_incantesimo(nome) != sid:
                    sbagliati.append((sid, nome, trova_incantesimo(nome)))
        self.assertEqual(sbagliati, [])

    def test_si_trovano_per_nome_italiano(self):
        sbagliati = [(sid, voce["nome"].per("it"), trova_incantesimo(voce["nome"].per("it")))
                     for sid, voce in SPELLS.items() if trova_incantesimo(voce["nome"].per("it")) != sid]
        self.assertEqual(sbagliati, [])

    def test_cast_con_nome_italiano_e_apostrofo(self):
        """MAG-13, corretta: CAST chiudeva l'apice al primo apostrofo, e dieci
        nomi italiani («Lama dell'Anima», «Falo' Magico»...) non si
        lanciavano. Ora ogni nome, italiano e inglese, si lancia fra apici
        semplici, fra virgolette e senza niente."""
        from commands.cthulhu import _estrai_incantesimo_e_bersaglio

        sbagliati = []
        for sid, voce in SPELLS.items():
            for nome in (voce["nome"].per("it"), voce["nome"].per("en")):
                for forma in (f"'{nome}' Bersaglio", f'"{nome}" Bersaglio', f"{nome} Bersaglio"):
                    estratto, resto = _estrai_incantesimo_e_bersaglio(forma)
                    if trova_incantesimo(estratto) != sid or resto != "Bersaglio":
                        sbagliati.append((sid, forma, estratto, resto))
        self.assertEqual(sbagliati, [])

    def test_cast_prende_il_nome_piu_lungo(self):
        """MAG-13, seconda parte: «cast fulmine a catena X» lanciava Fulmine.
        E un apice chiuso dal giocatore resta il confine del nome."""
        from commands.cthulhu import _estrai_incantesimo_e_bersaglio

        nome_catena = SPELLS["chain_lightning"]["nome"].per("it")
        estratto, resto = _estrai_incantesimo_e_bersaglio(f"{nome_catena} Bersaglio")
        self.assertEqual(trova_incantesimo(estratto), "chain_lightning")
        self.assertEqual(resto, "Bersaglio")
        estratto, resto = _estrai_incantesimo_e_bersaglio("'Lama dell'Anima' Bersaglio con due parole")
        self.assertEqual(trova_incantesimo(estratto), "soul_blade")
        self.assertEqual(resto, "Bersaglio con due parole")
        estratto, resto = _estrai_incantesimo_e_bersaglio("fireball")
        self.assertEqual((trova_incantesimo(estratto), resto), ("fireball", ""))
        # nessun nome corrisponde: la lettura di prima, per «Incantesimo sconosciuto»
        self.assertEqual(_estrai_incantesimo_e_bersaglio("'nessuno' qui"), ("nessuno", "qui"))


class TestLancioDiMassa(EvenniaTest):
    """Ogni effetto, eseguito una volta su un bersaglio adatto, non va in
    errore. Gli effetti sono chiamati direttamente (_esegui_effetto): i
    requisiti di lancio hanno il loro test."""

    def _png(self, chiave="Bersaglio"):
        png = create.create_object("typeclasses.npcs.NPC", key=chiave, location=self.room1, home=self.room1)
        png.db.hp_max = png.db.hp = 10000
        png.db.livello = 5
        png.db.ostile = False
        png.db.attacca_a_vista = False
        return png

    def _bersaglio(self, sid, voce):
        if voce.get("solo_oggetti"):
            return create.create_object("typeclasses.objects.Object", key="sasso", location=self.room1)
        if voce.get("ostile"):
            return self._png()
        if voce.get("bersaglio_richiesto"):
            return self.char2
        return None

    def test_ogni_effetto(self):
        uscita = create.create_object("typeclasses.exits.Exit", key="nord", location=self.room1,
                                      destination=self.room2)
        self.room1.db.desc = "Una stanza di prova."
        self.room2.db.desc = "Un'altra stanza di prova."
        guasti = []
        for sid in sorted(SPELLS):
            voce = SPELLS[sid]
            self.char1.location = self.room1
            self.char2.location = self.room1
            self.char1.db.mana = self.char1.db.mana_max = 10000
            self.char1.db.incantesimo_in_corso = None
            self.char1.db.combat_target = None
            bersaglio = self._bersaglio(sid, voce)
            try:
                magic._esegui_effetto(sid, self.char1, bersaglio, TESTI.get(sid))
            except Exception:
                guasti.append(f"{sid}: {traceback.format_exc(limit=-2)}")
            finally:
                for obj in list(self.room1.contents) + list(self.room2.contents) + list(self.char1.contents):
                    if obj.pk and obj not in (self.char1, self.char2, self.obj1, self.obj2, uscita, self.exit) \
                            and not obj.destination:
                        try:
                            obj.delete()
                        except Exception:
                            pass
        self.assertEqual(guasti, [], "\n".join(guasti))


class TestOstiliSuOggetti(EvenniaTest):
    def test_ostile_su_un_oggetto(self):
        """MAG-1, corretta: il tiro salvezza di un oggetto andava in errore
        (l'oggetto non ha skill_rating). Ora vale 0 di Autodisciplina."""
        sasso = create.create_object("typeclasses.objects.Object", key="sasso", location=self.room1)
        self.assertIn(magic.tiro_salvezza(sasso, self.char1, "magic_missile"), (True, False))

    def test_ostile_su_un_oggetto_rifiutato_prima_del_mana(self):
        """MAG-1: lancia_incantesimo rifiuta un ostile su cio' che non e' vivo,
        senza scalare il mana."""
        sasso = create.create_object("typeclasses.objects.Object", key="sasso", location=self.room1)
        self.char1.db.skills = {"spell_casting": 100, SPELLS["magic_missile"]["skill_richiesta"]: 100}
        self.char1.db.mana = 100
        ok, messaggio = magic.lancia_incantesimo(self.char1, "magic_missile", sasso)
        self.assertFalse(ok)
        self.assertIn("non e' un essere vivente", str(messaggio))
        self.assertEqual(self.char1.db.mana, 100)
        self.assertFalse(self.char1.attributes.has("incantesimo_in_corso"))


class TestStanzaACaso(EvenniaTest):
    """MAG-21: Visione e Teletrasporto scelgono in SQL, e mai una stanza privata."""

    def test_private_escluse(self):
        self.room1.db.desc = "pubblica"
        self.room2.db.desc = "privata"
        self.room2.tags.add("privata", category="restrizioni_stanza")
        for _ in range(20):
            self.assertEqual(magic._stanza_a_caso(escludi_private=True), self.room1)
        scelte = {magic._stanza_a_caso() for _ in range(40)}
        self.assertEqual(scelte, {self.room1, self.room2})

    def test_nessuna_stanza(self):
        self.room1.attributes.remove("desc")
        self.room2.attributes.remove("desc")
        self.assertIsNone(magic._stanza_a_caso())


# ---------------------------------------------------------------------------
# Correzioni dell'audit del 15 dicembre 2026 (MAG-10 - MAG-20)
# ---------------------------------------------------------------------------

def _testi(mock_msg):
    """Tutti i testi passati a un msg() finto, come stringhe."""
    testi = []
    for chiamata in mock_msg.call_args_list:
        testo = chiamata.args[0] if chiamata.args else chiamata.kwargs.get("text")
        if isinstance(testo, tuple):
            testo = testo[0]
        testi.append(str(testo))
    return testi


class _BaseMagia(EvenniaTest):
    def _png(self, chiave="Bersaglio", location=None):
        png = create.create_object("typeclasses.npcs.NPC", key=chiave, location=location or self.room1,
                                   home=self.room1)
        png.db.hp_max = png.db.hp = 1000
        png.db.livello = 1
        png.db.ostile = False
        png.db.attacca_a_vista = False
        return png

    def _mago(self, *skills):
        self.char1.db.skills = {"spell_casting": 100, **{s: 100 for s in skills}}
        self.char1.db.mana = self.char1.db.mana_max = 1000
        self.char1.db.hp = self.char1.db.hp_max = 1000


class TestStanzeRiservate(_BaseMagia):
    """MAG-10: ancore e richiamo rispettano le stanze private; COSTRUISCIMONDO
    marca il Limbo privato e le Dreamlands fuori portata."""

    def test_ancora_materiale_rifiutata_in_privata(self):
        self.room1.tags.add("privata", category="restrizioni_stanza")
        magic._effetto_material_anchor(self.char1, None, None)
        self.assertIsNone(self.char1.db.ancora_materiale)

    def test_richiamo_verso_ancora_diventata_privata(self):
        self.char1.db.ancora_materiale = self.room2
        self.room2.tags.add("privata", category="restrizioni_stanza")
        magic._effetto_word_of_recall(self.char1, None, None)
        self.assertEqual(self.char1.location, self.room1)
        self.assertFalse(self.char1.attributes.has("ancora_materiale"))

    def test_marca_stanze_riservate(self):
        tecnica = create.create_object("typeclasses.rooms.Room", key="Limbo")
        sogno = create.create_object("typeclasses.rooms.Room", key="Sentiero di sogno")
        sogno.tags.add("dlo_prova", category="dreamlands_overworld")
        biblioteca = create.create_object("typeclasses.rooms.Room", key="Sala yithiana")
        biblioteca.tags.add("yithian_library_prova", category="hub_alieno_room")
        esito = magic.marca_stanze_riservate()
        self.assertIn("Limbo", esito["privata"])
        self.assertTrue(magic._stanza_privata(tecnica))
        self.assertFalse(magic._stanza_privata(self.room1))  # ha uscite: e' mondo di gioco
        self.assertCountEqual(esito["fuori_portata"], ["Sentiero di sogno", "Sala yithiana"])
        # idempotente
        self.assertEqual(magic.marca_stanze_riservate(), {"privata": [], "fuori_portata": []})
        for stanza in (self.room1, self.room2, tecnica, sogno, biblioteca):
            stanza.db.desc = "una stanza"
        scelte = {magic._stanza_a_caso(escludi_private=True) for _ in range(40)}
        self.assertEqual(scelte, {self.room1, self.room2})


class TestAmmaliare(_BaseMagia):
    """MAG-11: un tetto agli ammaliati; la Statuetta toglie davvero il PNG."""

    def test_tetto(self):
        self._mago("charm_person")
        pngs = [self._png(f"png{i}") for i in range(magic.MASSIMO_AMMALIATI + 1)]
        for png in pngs[:-1]:
            magic._effetto_charm_person(self.char1, png, None)
        self.assertEqual(len(magic._ammaliati_di(self.char1)), magic.MASSIMO_AMMALIATI)
        magic._effetto_charm_person(self.char1, pngs[-1], None)
        self.assertIsNone(pngs[-1].db.padrone)
        ok, messaggio = magic.lancia_incantesimo(self.char1, "charm_person", pngs[-1])
        self.assertFalse(ok)
        self.assertEqual(self.char1.db.mana, 1000)

    def test_ammaliare_messaggi(self):
        """MAG-17: «ora ti segue» solo al lanciatore."""
        png = self._png()
        with mock.patch.object(self.char1, "msg") as al_mago, mock.patch.object(magic, "_annuncia") as alla_stanza:
            magic._effetto_charm_person(self.char1, png, None)
        self.assertTrue(any("ti segue" in t for t in _testi(al_mago)))
        testo_stanza = str(alla_stanza.call_args.args[1])
        self.assertIn("ora segue {attore}", testo_stanza)
        self.assertEqual(alla_stanza.call_args.kwargs["exclude"], [self.char1])

    def test_statuetta(self):
        png = self._png()
        magic._effetto_charm_person(self.char1, png, None)
        magic._effetto_create_figurine(self.char1, png, None)
        self.assertIsNone(png.location)
        statuette = [o for o in self.char1.contents if o.db.seguace_racchiuso == png]
        self.assertEqual(len(statuette), 1)


class TestMorsoDiLupo(_BaseMagia):
    """MAG-12: niente morso su se stessi o sui PNG; CAST di un ostile senza
    bersaglio fuori dal combattimento non prende piu' il lanciatore.
    Decisione dell'utente del 17 dicembre 2026: il morso e' un'offerta da
    accettare (WERE ACCEPT), non piu' legata al gruppo: le prove
    dell'offerta sono in tests/test_scelte.py."""

    def test_cast_ostile_senza_bersaglio(self):
        from commands.cthulhu import _esegui_cast
        sid = next(s for s, v in sorted(SPELLS.items()) if v.get("ostile") and v.get("bersaglio_richiesto"))
        self._mago(SPELLS[sid]["skill_richiesta"])
        with mock.patch.object(self.char1, "msg") as msg:
            _esegui_cast(self.char1, f"'{SPELLS[sid]['nome'].per('it')}'")
        self.assertTrue(any("Indica un bersaglio" in t for t in _testi(msg)), sid)
        self.assertFalse(self.char1.db.incantesimo_in_corso)
        self.assertEqual(self.char1.db.mana, 1000)

    def test_morso_senza_bersaglio(self):
        from commands.cthulhu import _esegui_cast
        self._mago("way_of_nature")
        with mock.patch.object(self.char1, "msg") as msg:
            _esegui_cast(self.char1, "'Morso di Lupo'")
        self.assertTrue(any("te stesso" in t for t in _testi(msg)))
        self.assertFalse(self.char1.db.incantesimo_in_corso)
        self.assertEqual(self.char1.db.mana, 1000)
        self.assertIsNone(self.char1.db.sottorazza)

    def test_rifiuti(self):
        self.assertIsNotNone(magic._rifiuto_morso_di_lupo(self.char1, self.char1))
        self.assertIsNotNone(magic._rifiuto_morso_di_lupo(self.char1, self._png()))
        self.assertIsNone(magic._rifiuto_morso_di_lupo(self.char1, self.char2))
        self.char2.db.sottorazza = "vampire"
        self.assertIsNotNone(magic._rifiuto_morso_di_lupo(self.char1, self.char2))

    def test_effetto_su_un_png(self):
        png = self._png()
        magic._effetto_wolfbite(self.char1, png, None)
        self.assertIsNone(png.db.sottorazza)


class TestStatiCheImpedisconoIlLancio(_BaseMagia):
    """MAG-14: addormentati, paralizzati e corpi astrali non lanciano."""

    def test_stati(self):
        from commands.cthulhu import _esegui_cast
        self._mago("bless")
        for stato in ("addormentato", "paralizzato", "astrale"):
            self.char1.db.stati = {stato: True}
            _esegui_cast(self.char1, "bless")
            self.assertFalse(self.char1.db.incantesimo_in_corso, stato)
            self.assertEqual(self.char1.db.mana, 1000, stato)


class TestFineDelLancio(_BaseMagia):
    """MAG-15 e MAG-20: chi esce durante la canalizzazione non manda in
    errore la fine del lancio; gli errori si registrano subito; l'attributo
    del lancio in corso non resta nel database."""

    def test_scollegato_durante_il_lancio(self):
        assente = create.create_object("typeclasses.characters.Character", key="Assente", location=self.room1)
        assente.db.incantesimo_in_corso = {"spell_id": "bless", "bersaglio": assente, "testo": None,
                                           "rituale": False}
        bonus = assente.db.bonus_colpire or 0
        magic._completa_lancio(assente)
        self.assertEqual(assente.db.bonus_colpire or 0, bonus)
        self.assertFalse(assente.attributes.has("incantesimo_in_corso"))
        assente.db.incantesimo_in_corso = {"spell_id": "aura", "bersaglio": None, "testo": None,
                                           "rituale": False}
        assente.location = None
        magic._completa_lancio(assente)  # prima: AttributeError su location None
        self.assertFalse(assente.attributes.has("incantesimo_in_corso"))

    def test_errore_registrato_subito(self):
        with mock.patch.object(magic, "_risolvi_lancio", side_effect=RuntimeError("prova")), \
                mock.patch("evennia.utils.logger.log_trace") as traccia, \
                mock.patch.object(self.char1, "msg") as msg:
            magic._completa_lancio(self.char1)
        traccia.assert_called_once()
        self.assertTrue(msg.called)
        with mock.patch("evennia.utils.logger.log_trace") as traccia:
            magic._richiama("world.magic", "funzione_che_non_esiste")
        traccia.assert_called_once()

    def test_interruzione_toglie_l_attributo(self):
        self.char1.db.incantesimo_in_corso = {"spell_id": "bless"}
        with mock.patch.object(magic.random, "uniform", return_value=100):
            self.assertTrue(magic.interrompi_lancio(self.char1))
        self.assertFalse(self.char1.attributes.has("incantesimo_in_corso"))


class TestAreaRispettaIProtetti(_BaseMagia):
    """MAG-16: Silenzio e Pioggia Acida risparmiano gli intoccabili."""

    def test_silenzio(self):
        mercante = self._png("mercante")
        mercante.db.intoccabile = True
        png = self._png("comune")
        magic._effetto_silence(self.char1, None, None)
        self.assertFalse((mercante.db.stati or {}).get("muto"))
        self.assertTrue((png.db.stati or {}).get("muto"))

    def test_pioggia_acida(self):
        mercante = self._png("mercante")
        mercante.db.intoccabile = True
        elmo = create.create_object("typeclasses.objects.Object", key="elmo", location=mercante)
        elmo.db.condizione = 100
        mercante.db.equip = {"testa": elmo}
        self.room1.tags.add("arkham_via_prova", category="arkham_street")
        meteo.imposta("arkham", "temporale")
        magic._effetto_acid_rain(self.char1, None, None)
        self.assertEqual(elmo.db.condizione, 100)


class TestDannoAnnunciato(_BaseMagia):
    """MAG-17: il danno annunciato e' quello che arriva davvero."""

    def test_resistenza_magica(self):
        png = self._png()
        png.db.riduzione_danno_magico_temp = 0.5
        self.assertEqual(magic._danno_magico_effettivo(png, 10), 5)
        with mock.patch.object(magic, "_annuncia") as annuncio:
            magic._infliggi_danno_magico(self.char1, png, 20, "brucia")
        danno_annunciato = annuncio.call_args.kwargs["danno"]
        self.assertEqual(png.db.hp, 1000 - danno_annunciato)


class TestAffetti(SimpleTestCase):
    """MAG-18: AFFECTS conosce il nome, nelle due lingue, di ogni stato e di
    ogni campo che il gioco applica."""

    def _chiavi(self, funzioni):
        radice = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        chiavi = set()
        modello = re.compile(r"(?:%s)\(\s*[^,()]+,\s*\"([a-z_]+)\"" % "|".join(funzioni))
        for cartella in ("world", "commands", "typeclasses"):
            for base, _, files in os.walk(os.path.join(radice, cartella)):
                for nome in files:
                    if nome.endswith(".py"):
                        with open(os.path.join(base, nome), encoding="utf-8") as f:
                            chiavi |= set(modello.findall(f.read()))
        return chiavi

    def test_stati(self):
        from commands.cthulhu_affects import _NOMI_STATI, _STATI_STANZA
        stati = self._chiavi(("applica_stato", "applica_danno_periodico"))
        self.assertTrue(stati)
        mancanti = sorted(stati - set(_NOMI_STATI) - set(_STATI_STANZA))
        self.assertEqual(mancanti, [])

    def test_campi(self):
        from commands.cthulhu_affects import _NOMI_CAMPI
        from world.effetti import CAMPI_BUFF_NUMERICI
        campi = self._chiavi(("applica_buff_temporaneo",)) | set(CAMPI_BUFF_NUMERICI)
        self.assertEqual(sorted(campi - set(_NOMI_CAMPI)), [])

    def test_bilingui(self):
        from commands.cthulhu_affects import _NOMI_STATI, _NOMI_CAMPI
        for nome in list(_NOMI_STATI.values()) + list(_NOMI_CAMPI.values()):
            self.assertTrue(nome.per("it") and nome.per("en"))


class TestIncantesimiCheOraFannoQualcosa(_BaseMagia):
    """MAG-19: Permanenza, Consistenza, Crea Pozione e Simbolo Clericale."""

    def test_permanenza(self):
        from world.equipment import degrada
        spada = create.create_object("typeclasses.objects.Object", key="spada", location=self.char1)
        spada.db.slot = "arma"
        spada.db.condizione = 50
        spada.db.indistruttibile = True
        degrada(spada, 10)
        self.assertEqual(spada.db.condizione, 50)
        with mock.patch.object(magic.random, "randint", return_value=1):
            self.assertFalse(magic._rischio_distrugge_oggetto(self.char1, spada, "taumathurgy"))
        self.assertTrue(spada.pk)

    def test_consistenza_su_un_cadavere(self):
        cadavere = create.create_object("typeclasses.objects.Corpse", key="un cadavere", location=self.room1)
        prima = [s.id for s in cadavere.scripts.get("decadimento")]
        self.assertTrue(prima)
        with mock.patch.object(magic.random, "randint", return_value=100):
            magic._effetto_consistence(self.char1, cadavere, None)
        dopo = [s.id for s in cadavere.scripts.get("decadimento")]
        self.assertEqual(len(dopo), 1)
        self.assertNotEqual(prima, dopo)

    def test_consistenza_su_un_sasso_non_rischia(self):
        sasso = create.create_object("typeclasses.objects.Object", key="sasso", location=self.char1)
        with mock.patch.object(magic.random, "randint", return_value=1):
            magic._effetto_consistence(self.char1, sasso, None)
        self.assertTrue(sasso.pk)

    def test_pozione(self):
        self._mago("bless")
        magic._effetto_create_potion(self.char1, None, None)
        pozione = next(o for o in self.char1.contents if o.attributes.has("pozione_spell"))
        self.assertTrue(magic._adatto_a_pozione(pozione.db.pozione_spell))
        self.assertTrue(pozione.db.bevanda)
        prima = self.char1.db.bonus_colpire or 0
        magic.effetto_pozione(self.char1, "bless")
        self.assertGreater(self.char1.db.bonus_colpire or 0, prima)

    def test_pozione_ostile_non_scelta(self):
        self.assertFalse(magic._adatto_a_pozione("fireball"))
        self.assertFalse(magic._adatto_a_pozione("teleport"))
        self.assertTrue(magic._adatto_a_pozione("bless"))

    def test_simbolo_clericale(self):
        self.assertTrue(SPELLS["clerical_symbol"].get("solo_oggetti"))
        anello = create.create_object("typeclasses.objects.Object", key="anello", location=self.char1)
        magic._effetto_clerical_symbol(self.char1, anello, None)
        self.assertTrue(magic._ha_simbolo_clericale(self.char1))
        magic._effetto_clerical_symbol(self.char1, self.char2, None)
        self.assertFalse(self.char2.db.simbolo_clericale)


class TestIncantesimiDelSogno(_BaseMagia):
    """Chi viene portato in un sogno, o ne viene strappato, legge prima che
    cosa succede e poi vede la stanza d'arrivo una volta sola: la mostra gia'
    lo spostamento (at_post_move). Difetto trovato il 23 dicembre 2026,
    corretto in DREAM e WAKE lo stesso giorno."""

    def setUp(self):
        super().setUp()
        self.crocevia = self._stanza("Crocevia di prova", "Nebbia del crocevia.")
        self.crocevia.tags.add(CROCEVIA_TAG, category=CROCEVIA_CATEGORY)

    def _stanza(self, chiave, descrizione):
        stanza = create.create_object("typeclasses.rooms.Room", key=chiave)
        stanza.db.desc = descrizione
        return stanza

    def _lancia(self, effetto, arrivo, frase):
        ricevuti = []

        def raccogli(text=None, **kwargs):
            ricevuti.append(str(text[0] if isinstance(text, (tuple, list)) else text))

        with mock.patch.object(self.char1, "msg", raccogli):
            effetto(self.char2, self.char1, None)
        self.assertEqual(self.char1.location, arrivo)
        tutto = "\n".join(ricevuti)
        self.assertEqual(tutto.count(arrivo.db.desc), 1, tutto)
        self.assertEqual(tutto.count(frase), 1, tutto)
        self.assertLess(tutto.index(frase), tutto.index(arrivo.db.desc), tutto)

    def test_true_dreaming(self):
        self._lancia(magic._effetto_true_dreaming, self.crocevia, "sei altrove")

    def test_rude_awakening(self):
        casa = self._stanza("Casa di prova", "Un letto di casa.")
        self.char1.db.recall_room = casa
        self.char1.move_to(self.crocevia, quiet=True, move_type="teleport")
        self._lancia(magic._effetto_rude_awakening, casa, "strappato/a bruscamente")

    def test_recurring_dream(self):
        prima = self._stanza("Sogno di ieri", "Le scale di ieri.")
        self.char1.db.ultimo_sogno = prima
        self._lancia(magic._effetto_recurring_dream, prima, "da dove l'avevi lasciato")

    def test_enchanted_sleep(self):
        self._lancia(magic._effetto_enchanted_sleep, self.crocevia, "sogno sicuro e tranquillo")

    def test_accursed_sleep(self):
        self._lancia(magic._effetto_accursed_sleep, self.crocevia, "incubo terribile")
