"""Residui di account e regia dell'audit del 15 dicembre 2026 (sesta
tornata): ACC-5, ACC-8, ACC-11, ACC-12, ACC-16, ACC-17, ACC-18 e REG-7,
REG-11, REG-13."""

from unittest import mock

from evennia.utils import create
from evennia.utils.ansi import strip_ansi
from evennia.utils.test_resources import EvenniaTest

from world.lingua import rendi


def _cattura(obj):
    """Sostituisce obj.msg: i testi ricevuti, in italiano e senza colori."""
    ricevuti = []

    def msg(text=None, *a, **k):
        if isinstance(text, tuple):
            text = text[0]
        if text is not None:
            ricevuti.append(strip_ansi(str(rendi(text, "it"))))

    obj.msg = msg
    return ricevuti


class TestIngressoInGioco(EvenniaTest):
    """ACC-8 (personaggio a meta' creazione) e ACC-18 (fughe dal combattimento)."""

    def setUp(self):
        super().setUp()
        self.ricevuti = _cattura(self.account)

    def test_ic_rifiuta_personaggio_a_meta_creazione(self):
        meta = create.create_object("typeclasses.characters.Character", key="NqR5tVKi1g", location=None)
        meta.db.chargen_step = "menunode_razza"
        self.account.characters.add(meta)
        meta.locks.add(f"puppet:id({self.account.id})")
        self.account.execute_cmd("ic NqR5tVKi1g", session=self.session)
        self.assertFalse(meta.sessions.get())
        self.assertTrue(any("non e' ancora finito" in r and "charcreate" in r for r in self.ricevuti), self.ricevuti)
        # lo splash lo segnala come da finire
        splash = strip_ansi(str(rendi(self.account.at_look(target=self.account.characters, session=self.session), "it")))
        self.assertIn("NqR5tVKi1g (creazione da finire: charcreate)", splash)

    def test_ooc_rifiutato_in_combattimento(self):
        self.account.puppet_object(self.session, self.char1)
        self.char1.db.combat_target = self.char2
        self.account.execute_cmd("ooc", session=self.session)
        self.assertEqual(self.session.puppet, self.char1)
        self.assertTrue(any("nel mezzo di un combattimento" in r for r in self.ricevuti), self.ricevuti)
        self.char1.db.combat_target = None
        self.account.execute_cmd("ooc", session=self.session)
        self.assertIsNone(self.session.puppet)

    def test_cambio_personaggio_rifiutato_in_combattimento(self):
        altro = create.create_object("typeclasses.characters.Character", key="Secondo", location=self.room1)
        self.account.characters.add(altro)
        altro.locks.add(f"puppet:id({self.account.id})")
        self.account.puppet_object(self.session, self.char1)
        self.char1.db.combat_target = self.char2
        self.account.execute_cmd("ic Secondo", session=self.session)
        self.assertEqual(self.session.puppet, self.char1)
        self.assertTrue(any("nel mezzo di un combattimento" in r for r in self.ricevuti), self.ricevuti)

    def test_chardelete_rifiutato_in_combattimento(self):
        vittima = create.create_object("typeclasses.characters.Character", key="Fuggiasco", location=self.room1)
        self.account.characters.add(vittima)
        vittima.db.combat_target = self.char2
        self.account.execute_cmd("chardelete Fuggiasco", session=self.session)
        self.assertTrue(vittima.pk)
        self.assertTrue(any("nel mezzo di un combattimento" in r for r in self.ricevuti), self.ricevuti)
        self.assertIsNone(self.account.ndb._char_to_delete)


class TestLimbo(EvenniaTest):
    def test_descrizione_di_gioco(self):
        from evennia.objects.models import ObjectDB

        from server.conf.at_initial_setup import descrivi_limbo

        limbo = ObjectDB.objects.filter(id=2).first() or self.room1
        if limbo.id != 2:
            self.skipTest("niente Limbo #2 nel database di prova")
        limbo.db.desc = "Benvenuto nel tuo nuovo gioco basato su Evennia!"
        self.assertTrue(descrivi_limbo())
        self.assertIn("staff", limbo.db.desc)
        self.assertIn("staff", limbo.db.desc_en)
        limbo.db.desc = "Scritta dallo staff"
        self.assertFalse(descrivi_limbo())
        self.assertEqual(limbo.db.desc, "Scritta dallo staff")


class TestComandiDiStaff(EvenniaTest):
    """ACC-11 (bersagli che non sono creature), ACC-12 (GOTO), ACC-17 (barre
    verticali negli «Uso:»), REG-13 (eventi delle azioni di staff)."""

    def setUp(self):
        super().setUp()
        self.ricevuti = _cattura(self.char1)

    def test_slay_freeze_force_su_stanze_e_uscite(self):
        for comando in ("slay here", "freeze here", "force here = look", "slay out", "freeze out"):
            self.ricevuti.clear()
            self.char1.execute_cmd(comando)
            self.assertTrue(any("non e' un personaggio ne' un PNG" in r for r in self.ricevuti), (comando, self.ricevuti))
        self.assertFalse(self.room1.db.frozen)
        self.assertFalse(self.exit.db.frozen)

    def test_freeze_su_se_stessi(self):
        self.char1.execute_cmd("freeze " + self.char1.key)
        self.assertFalse(self.char1.db.frozen)
        self.assertTrue(any("te stesso" in r for r in self.ricevuti), self.ricevuti)

    def test_remort_solo_giocatori(self):
        self.char1.execute_cmd("remort here")
        self.assertTrue(any("non e' un personaggio giocante" in r for r in self.ricevuti), self.ricevuti)

    def test_freeze_scrive_un_evento_admin(self):
        with mock.patch("world.regia.eventi.registra") as registra:
            self.char1.execute_cmd("freeze " + self.char2.key)
        self.assertTrue(self.char2.db.frozen)
        tipi = [c.args[0] for c in registra.call_args_list]
        self.assertIn("admin", tipi)
        chiamata = registra.call_args_list[tipi.index("admin")]
        self.assertIn("freeze " + self.char2.key, chiamata.args[1])
        self.assertEqual(chiamata.kwargs["origine"], "gioco")

    def test_goto_in_wizinvis_non_si_vede(self):
        visti = _cattura(self.char2)
        self.char2.location = self.room2
        self.char1.db.wizinvis = True
        self.char1.execute_cmd("goto " + self.room2.key)
        self.assertEqual(self.char1.location, self.room2)
        self.assertFalse([v for v in visti if "fumo" in v], visti)
        # senza WIZINVIS si vede, e un BAMFIN con le graffe resta com'e'
        self.char1.db.wizinvis = False
        self.char1.location = self.room1
        self.char1.db.bamfin = "{nome} arriva {boom} da {"
        self.char1.execute_cmd("goto " + self.room2.key)
        self.assertIn("{nome} arriva {boom} da {", visti)

    def test_goto_verso_un_oggetto_porta_nella_stanza(self):
        self.obj1.location = self.char2
        self.char2.location = self.room2
        self.char1.execute_cmd("goto " + self.obj1.key)
        self.assertEqual(self.char1.location, self.room2)

    def test_uso_con_barre_verticali(self):
        self.char1.execute_cmd("subrace")
        self.assertTrue(any("<lich|vampire|were>" in r for r in self.ricevuti), self.ricevuti)


class TestAiutiEAlias(EvenniaTest):
    """ACC-5 (alias ooc di gossip, corretto con LIN-4) e ACC-16 (note di
    sviluppo negli aiuti, corrette con LIN-12): restano a posto."""

    def test_gossip_senza_alias_ooc(self):
        from world.canali import CANALI

        for voce in CANALI:
            if voce[0] == "gossip":
                self.assertNotIn("ooc", voce[1])

    def test_aiuti_senza_note_di_sviluppo(self):
        from commands.cthulhu_canali import CmdChat, CmdGossip, CmdIgnore, CmdReply

        for classe in (CmdGossip, CmdChat, CmdReply, CmdIgnore):
            testo = classe.__doc__ + getattr(classe, "help_en", "")
            for spia in ("Fase ", "tornata", "world/", "commands/", ".py"):
                self.assertNotIn(spia, testo, (classe.__name__, spia))


class TestRegia(EvenniaTest):
    """REG-7 (letture del mondo in poche query), REG-11 (tipi)."""

    def test_intero_stretto(self):
        from world.regia.dati import _intero

        self.assertEqual(_intero(5), 5)
        self.assertEqual(_intero(" 12 "), 12)
        for cattivo in (True, False, 1.9, "1.9", "١", "Infinity", float("inf"), ["1"], {"a": 1}, None, "1e3"):
            self.assertEqual(_intero(cattivo, -1), -1, repr(cattivo))

    def test_azioni_rifiutano_i_tipi_sbagliati(self):
        from world.regia import azioni, servizio

        with self.assertRaises(azioni.Errore) as e:
            azioni.congela({"personaggio_id": True})
        self.assertEqual(e.exception.codice, 404)
        self.assertFalse(self.char1.db.frozen)
        with self.assertRaises(azioni.Errore):
            azioni.wizlock({"attivo": "false"})
        for corpo in ({"tipo": "comando", "testo": ["py", "1"]}, {"tipo": "annuncio", "it": {"a": 1}}):
            with self.assertRaises(azioni.Errore):
                azioni.AZIONI[corpo["tipo"]](corpo)
        with self.assertRaises(servizio._Errore):
            servizio._azione({"tipo": ["x"]})

    def test_una_costruzione_alla_volta(self):
        from world.regia import azioni

        azioni.COSTRUZIONE_IN_CORSO[0] = True
        try:
            with self.assertRaises(azioni.Errore) as e:
                azioni.costruisci_mondo({})
            self.assertEqual(e.exception.codice, 409)
        finally:
            azioni.COSTRUZIONE_IN_CORSO[0] = False

    def test_la_guardia_resta_alzata_dopo_la_costruzione(self):
        """Revisione della tornata 6: alla fine della costruzione la guardia
        resta alzata per ATTESA_FINE_COSTRUZIONE secondi, cosi' una seconda
        richiesta rimasta in coda durante il blocco viene rifiutata."""
        from unittest import mock

        from world.regia import azioni

        chiamate = []
        with mock.patch("twisted.internet.reactor.callLater",
                        side_effect=lambda s, f, *a, **k: chiamate.append((s, f))), \
                mock.patch("world.costruisci_mondo.costruisci_mondo",
                           return_value={"fasi": [], "errori": [], "oggetti_prima": 1, "oggetti_dopo": 1, "creati": 0}):
            azioni.costruisci_mondo({})
            self.assertTrue(azioni.COSTRUZIONE_IN_CORSO[0])            # ancora alzata
            with self.assertRaises(azioni.Errore) as e:
                azioni.costruisci_mondo({})                             # la richiesta in coda
            self.assertEqual(e.exception.codice, 409)
        self.assertEqual(chiamate[0][0], azioni.ATTESA_FINE_COSTRUZIONE)
        chiamate[0][1]()                                                # passato il tempo
        self.assertFalse(azioni.COSTRUZIONE_IN_CORSO[0])

    def test_mondo_e_posizioni(self):
        from world.regia import dati

        self.room1.db.nome_en, self.room1.db.desc = "Room one", "una stanza"
        self.exit.db.nome_en = "way out"
        self.exit.aliases.add("fuori")
        self.exit.aliases.add("esci")
        png = create.create_object("typeclasses.npcs.NPC", key="Bottegaio", location=self.room1)
        png.db.negozio = [{"chiave": "pane"}]
        mostro = create.create_object("typeclasses.npcs.NPC", key="Ghoul", location=self.room2)
        mostro.db.bestiario_chiave, mostro.db.hp, mostro.db.hp_max = "ghoul", 7, 20
        dati._cache_mondo["firma"] = None
        stanze = {s["id"]: s for s in dati.mondo()["stanze"]}
        s1 = stanze[self.room1.id]
        self.assertEqual((s1["nome_en"], s1["desc"], s1["npc"]), ("Room one", "una stanza", 1))
        uscita = [u for u in s1["uscite"] if u["id"] == self.exit.id][0]
        self.assertEqual(uscita["alias"], list(self.exit.aliases.all()))
        self.assertEqual((uscita["nome_en"], uscita["verso"], uscita["chiusa"]), ("way out", self.room2.id, False))
        pos = dati.posizioni()
        self.assertIn({"id": png.id, "nome": "Bottegaio", "stanza_id": self.room1.id, "ruolo": "negozio"}, pos["npc"])
        m = [x for x in pos["mostri"] if x["id"] == mostro.id][0]
        self.assertEqual((m["specie"], m["hp"], m["hp_max"], m["stanza_id"]), ("ghoul", 7, 20, self.room2.id))
