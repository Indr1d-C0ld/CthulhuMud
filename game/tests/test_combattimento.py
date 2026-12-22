"""Combattimento, sottorazze, posizione e mostri: le correzioni dell'audit
del 15 dicembre 2026 (voci CMB-8 ... CMB-35, vedi ANALISI_2026-12-15.md)."""

from unittest import mock

from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest


def _cattura(oggetto):
    """Sostituisce oggetto.msg e ritorna la lista dei testi ricevuti."""
    ricevuti = []

    def msg(text=None, *args, **kwargs):
        if isinstance(text, tuple):
            text = text[0]
        ricevuti.append(str(text))

    oggetto.msg = msg
    return ricevuti


def _collegato(personaggio):
    """Il personaggio come se avesse una sessione collegata."""
    return mock.patch.object(personaggio.sessions, "count", return_value=1)


class _Base(EvenniaTest):
    def _png(self, chiave, location=None, **attributi):
        png = create.create_object("typeclasses.npcs.NPC", key=chiave, location=location or self.room1)
        png.db.hp = png.db.hp_max = 100
        for k, v in attributi.items():
            png.attributes.add(k, v)
        return png

    def _stanza(self, chiave, **tag):
        stanza = create.create_object("typeclasses.rooms.Room", key=chiave)
        for categoria, nome in tag.items():
            stanza.tags.add(nome, category=categoria)
        return stanza


class TestCombattimento(_Base):
    def test_round_fuori_dal_gioco_si_ferma(self):
        """CMB-8: due personaggi scollegati in combattimento (location None)."""
        from world.combat import risolvi_round

        self.char1.db.hp = self.char2.db.hp = 50
        self.char1.avvia_combattimento(self.char2)
        self.char1.location = None
        self.char2.location = None
        risolvi_round(self.char1)
        self.assertIsNone(self.char1.db.combat_target)

    def test_bite_su_uscita_e_su_se_stessi(self):
        """CMB-8: BITE su un'uscita o su se stessi non diventa un combattimento."""
        from world.sottorazze import tenta_bite

        self.char1.db.sottorazza = "vampire"
        self.char1.db.zanne_visibili = True
        for bersaglio in (self.exit, self.char1):
            ok, _ = tenta_bite(self.char1, bersaglio)
            self.assertFalse(ok)
        self.assertIsNone(self.char1.db.combat_target)

    def test_dream_e_sleep_rifiutati_in_combattimento(self):
        """CMB-9, CMB-15."""
        from world.posizione import tenta_rest, tenta_sleep

        ghoul = self._png("ghoul")
        self.char1.avvia_combattimento(ghoul)
        ricevuti = _cattura(self.char1)
        self.char1.execute_cmd("dream")
        self.assertTrue(any("FLEE" in r for r in ricevuti), ricevuti)
        self.assertEqual(self.char1.location, self.room1)
        self.assertFalse(tenta_sleep(self.char1)[0])
        self.assertFalse(tenta_rest(self.char1)[0])

    def test_quit_rifiutato_in_combattimento(self):
        """CMB-9: QUIT non e' piu' una fuga gratuita."""
        from commands.cthulhu import CmdQuit

        ghoul = self._png("ghoul")
        self.char1.avvia_combattimento(ghoul)
        sessione = mock.Mock(puppet=self.char1)
        account = mock.Mock()
        account.sessions.all.return_value = [sessione]
        comando = CmdQuit()
        comando.account, comando.session, comando.switches = account, sessione, []
        comando.func()
        account.disconnect_session_from_account.assert_not_called()
        self.char1.ferma_combattimento()
        comando.func()
        account.disconnect_session_from_account.assert_called_once()

    def test_morte_da_scollegato(self):
        """CMB-11: chi muore da scollegato resta fuori dal gioco."""
        from world.combat import gestisci_morte

        infermeria = self._stanza("Infermeria")
        self.char2.db.respawn_room = infermeria
        self.char2.db.hp = 0
        gestisci_morte(self.char2, None)
        self.assertIsNone(self.char2.location)
        self.assertEqual(self.char2.db.prelogout_location, infermeria)

    def test_morte_azzera_posizione_buff_e_taglia(self):
        """CMB-15, CMB-30."""
        from world.combat import gestisci_morte
        from world.sottorazze import applica_buff_temporaneo

        infermeria = self._stanza("Infermeria")
        self.char1.db.respawn_room = infermeria
        self.char1.db.posizione = "dormendo"
        self.char1.db.taglia_oro = 300
        self.char1.db.criminale = True
        applica_buff_temporaneo(self.char1, "mod_temp_str", 5, 60)
        applica_buff_temporaneo(self.char1, "in_rabbia", 1, 60)
        self.char1.db.hp = 0
        with _collegato(self.char1):
            gestisci_morte(self.char1, None)
        self.assertEqual(self.char1.location, infermeria)
        self.assertIsNone(self.char1.db.posizione)
        self.assertEqual(self.char1.db.taglia_oro, 0)
        self.assertFalse(self.char1.db.criminale)
        self.assertFalse(self.char1.db.mod_temp_str)
        self.assertFalse(self.char1.db.in_rabbia)
        self.assertFalse(self.char1.scripts.get("buff_mod_temp_str"))

    def test_effetto_periodico_sospeso_fuori_dal_gioco(self):
        """CMB-11: il veleno non colpisce chi e' scollegato."""
        from world.effetti import applica_danno_periodico

        self.char2.db.hp = self.char2.db.hp_max = 10
        applica_danno_periodico(self.char2, "avvelenato", 50, 50, 10, 3)
        self.char2.location = None
        script = self.char2.scripts.get("periodico_avvelenato")[0]
        script.at_repeat()
        self.assertEqual(self.char2.db.hp, 10)
        self.assertEqual(script.db.tick_fatti, 0)

    def test_oggetti_del_png_nel_cadavere(self):
        """CMB-26."""
        from world.combat import gestisci_morte

        portatore = self._png("portatore")
        reliquia = create.create_object("typeclasses.objects.Object", key="reliquia", location=portatore)
        portatore.db.hp = 0
        gestisci_morte(portatore, None)
        cadaveri = [o for o in self.room1.contents if o.key.startswith("il cadavere di")]
        self.assertEqual(len(cadaveri), 1)
        self.assertEqual(reliquia.location, cadaveri[0])

    def test_look_me(self):
        """CMB-27."""
        ricevuti = _cattura(self.char1)
        self.char1.execute_cmd("look me")
        self.assertFalse(any("Non riesci a trovare" in r or "can't find" in r for r in ricevuti), ricevuti)


class TestPosizione(_Base):
    def test_comandi_nel_sonno(self):
        """CMB-15: chi dorme non parla, non attacca, non cammina."""
        from world.posizione import comando_permesso_nel_sonno

        self.char1.db.posizione = "dormendo"
        for testo in ("say parlo nel sonno", "kill Char2", "get Obj"):
            self.assertFalse(comando_permesso_nel_sonno(self.char1, testo), testo)
        for testo in ("wake", "stand", "look", "score", "help", "", "inesistente"):
            self.assertTrue(comando_permesso_nel_sonno(self.char1, testo), testo)
        self.assertFalse(self.char1.at_pre_move(self.room2, move_type="traverse"))
        self.assertTrue(self.char1.at_pre_move(self.room2, move_type="teleport"))

    def test_riposo_e_passo(self):
        """CMB-15: chi riposa si rialza per incamminarsi."""
        self.char1.db.posizione = "riposo"
        self.assertTrue(self.char1.at_pre_move(self.room2, move_type="traverse"))
        self.assertEqual(self.char1.db.posizione, "in_piedi")

    def test_fame_ferma_la_rigenerazione(self):
        """CMB-20: con fame o sete critiche gli HP non si rigenerano."""
        from world.posizione import applica_tick_rigenerazione

        self.char1.db.hp, self.char1.db.hp_max = 50, 100
        self.char1.db.appetito = 100
        applica_tick_rigenerazione(self.char1)
        self.assertEqual(self.char1.db.hp, 50)
        self.char1.db.appetito = 0
        applica_tick_rigenerazione(self.char1)
        self.assertGreater(self.char1.db.hp, 50)

    def test_follow_solo_a_piedi(self):
        """CMB-10: il seguace segue solo chi cammina, se e' collegato."""
        from world.gruppo import sposta_seguaci_giocatori

        lontana = self._stanza("Lontana")
        self.char1.db.seguaci_giocatori = [self.char2]
        self.char2.db.seguendo = self.char1
        # scollegato: non viene trascinato nemmeno a piedi
        self.char1.location = self.room2
        sposta_seguaci_giocatori(self.char1, self.room1)
        self.assertEqual(self.char2.location, self.room1)
        with _collegato(self.char2):
            # teletrasporto (nessuna uscita da room1 a Lontana): resta
            self.char1.location = lontana
            sposta_seguaci_giocatori(self.char1, self.room1)
            self.assertEqual(self.char2.location, self.room1)
            # un passo attraverso l'uscita: segue
            self.char1.location = self.room2
            sposta_seguaci_giocatori(self.char1, self.room1)
            self.assertEqual(self.char2.location, self.room2)


class TestSottorazze(_Base):
    def test_numeri_in_apice(self):
        """CMB-17: «²» non manda piu' in errore i comandi."""
        from commands.cthulhu_sottorazze import _quantita

        self.assertIsNone(_quantita("²"))
        self.assertEqual(_quantita(" 12 "), 12)
        self.char1.db.sottorazza = "lich"
        self.char1.db.pool_sottorazza = 50
        ricevuti = _cattura(self.char1)
        self.char1.execute_cmd("lich empower ²")
        self.assertTrue(any("empower" in r for r in ricevuti), ricevuti)
        self.assertEqual(self.char1.db.pool_sottorazza, 50)

    def test_induzione_con_consenso(self):
        """CMB-14: mai su se stessi, solo se migliora, e con il consenso."""
        from world.sottorazze import accetta_induzione, induce

        for p, gen in ((self.char1, 3), (self.char2, 6)):
            p.db.sottorazza, p.db.generazione = "lich", gen
        self.assertFalse(induce(self.char1, self.char1, "lich")[0])
        self.assertFalse(induce(self.char2, self.char1, "lich")[0])   # peggiorerebbe
        self.assertTrue(induce(self.char1, self.char2, "lich")[0])
        self.assertEqual(self.char2.db.generazione, 6)                  # solo un'offerta
        ok, _ = accetta_induzione(self.char2, "lich")
        self.assertTrue(ok)
        self.assertEqual(self.char2.db.generazione, 4)
        self.assertFalse(accetta_induzione(self.char2, "lich")[0])     # offerta consumata

    def test_growl_e_majesty_risparmiano_i_png_di_servizio(self):
        """CMB-12, CMB-33."""
        from commands.cthulhu_sottorazze import _spaventabile

        self.char1.db.professions = {"x": 20}
        istruttore = self._png("istruttore", livello=1, intoccabile=True, ostile=True)
        guardia = self._png("guardia", livello=1, sentinella=True, ostile=True)
        passante = self._png("passante", livello=1)
        ghoul = self._png("ghoul", livello=1, ostile=True)
        self.assertFalse(_spaventabile(istruttore, self.char1))
        self.assertFalse(_spaventabile(guardia, self.char1))
        self.assertFalse(_spaventabile(passante, self.char1))
        self.assertTrue(_spaventabile(ghoul, self.char1))

    def test_growl_costa_lumen(self):
        """CMB-12."""
        self.char1.db.sottorazza = "were"
        self.char1.db.in_forma_animale = True
        self.char1.db.pool_sottorazza = 2
        ricevuti = _cattura(self.char1)
        self.char1.execute_cmd("were growl")
        self.assertTrue(any("lumen" in r for r in ricevuti), ricevuti)
        self.assertEqual(self.char1.db.pool_sottorazza, 2)

    def test_mesmerize_e_majesty_costano_sangue(self):
        """CMB-33."""
        self.char1.db.sottorazza = "vampire"
        self.char1.db.pool_sottorazza = 3
        mercante = self._png("mercante", intoccabile=True)
        ghoul = self._png("ghoul")
        _cattura(self.char1)
        ricevuti_mercante = _cattura(mercante)
        self.char1.execute_cmd("vampire mesmerize mercante say Sono lo staff")
        self.char1.execute_cmd("vampire mesmerize ghoul say ciao")   # sangue insufficiente
        self.char1.execute_cmd("vampire majesty 1")
        self.assertEqual(self.char1.db.pool_sottorazza, 3)
        self.assertFalse(ricevuti_mercante)

    def test_mistform_un_solo_script(self):
        """CMB-25: i rinnovi non lasciano script in piu'."""
        self.char1.db.sottorazza = "vampire"
        self.char1.db.pool_sottorazza = 20
        _cattura(self.char1)
        for _ in range(3):
            self.char1.execute_cmd("vampire mistform 1")
        self.assertEqual(len(self.char1.scripts.get("buff_forma_nebbia")), 1)
        self.assertTrue(self.char1.db.forma_nebbia)

    def test_psychology_su_un_mostro(self):
        """CMB-21."""
        from world.sanita import esegui_psychology

        ghoul = self._png("ghoul")
        self.char1.db.skills = {"psychology": 50}
        self.char1.db.move = 1000
        ok, _ = esegui_psychology(self.char1, ghoul)
        self.assertFalse(ok)
        self.assertIsNone(ghoul.db.sanity)
        self.assertFalse(esegui_psychology(self.char1, self.exit)[0])


class TestNewbieEMostri(_Base):
    def test_newbie_dal_livello_zero(self):
        """CMB-29: protetti dal livello 0; un newbie non aggredisce giocatori."""
        from world.pk import e_newbie, puo_aggredire

        self.char2.db.professions = {"x": 0}
        self.assertTrue(e_newbie(self.char2))
        self.char1.db.professions = {"x": 20}
        with _collegato(self.char2):
            self.assertFalse(puo_aggredire(self.char1, self.char2)[0])
        # il newbie non aggredisce un giocatore esperto, ma i mostri si'
        with _collegato(self.char1):
            self.assertFalse(puo_aggredire(self.char2, self.char1)[0])
        self.assertTrue(puo_aggredire(self.char2, self._png("ghoul"))[0])

    def test_mostri_non_vedono_invisibili_e_staff(self):
        """CMB-24."""
        from world.mostri import tenta_aggro

        # livello basso: chi e' molto piu' alto vede l'invisibile (helps/invis.txt)
        cacciatore = self._png("cacciatore", attacca_a_vista=True, livello=1)
        # oltre la protezione dei primi passi (LIVELLO_PRIMI_PASSI)
        self.char2.db.professions = {"universitario": 5}
        self.char2.db.wizinvis = True
        self.assertFalse(tenta_aggro(cacciatore, self.char2))
        self.char2.db.wizinvis = False
        self.char2.db.invisibile = True
        self.assertFalse(tenta_aggro(cacciatore, self.char2))
        self.char2.db.invisibile = False
        with _collegato(self.char2):
            self.assertTrue(tenta_aggro(cacciatore, self.char2))

    def test_mostri_restano_nella_zona(self):
        """CMB-23: niente inseguimento fuori zona; chi e' fuori torna a casa."""
        from world.mostri import tenta_inseguimento
        from world.mostri_movimento import riporta_nella_zona

        tana = self._stanza("Tana", dreamlands_overworld="dlo_tana")
        fuori = self._stanza("Bottega")
        cane = self._png("cane", location=tana, zona="dreamlands", insegue_chi_fugge=True,
                         stanza_origine=tana)
        cane.db.combat_target = self.char1
        self.assertFalse(tenta_inseguimento(cane, self.char1, fuori))
        self.assertEqual(cane.location, tana)
        cane.db.combat_target = None
        cane.location = fuori
        self.assertTrue(riporta_nella_zona(cane))
        self.assertEqual(cane.location, tana)

    def test_zona_occupata_tutte_le_stanze(self):
        """CMB-32: conta ogni stanza della zona, non solo quelle dei reset."""
        from world import repop

        vicolo = self._stanza("Vicolo", arkham_street="un_vicolo_qualunque")
        with mock.patch.object(repop, "_stanze_dei_giocatori", return_value=[vicolo]):
            self.assertTrue(repop.zona_occupata("arkham"))
            self.assertFalse(repop.zona_occupata("cairo"))

    def test_porte_vere_e_su_due_lati(self):
        """CMB-31."""
        from world.porte import apri, chiudi, rendi_porta

        ritorno = create.create_object("typeclasses.exits.Exit", key="dentro", location=self.room2,
                                       destination=self.room1)
        self.assertFalse(chiudi(self.char1, self.exit)[0])     # non e' una porta
        self.assertFalse(self.exit.db.chiusa)
        rendi_porta(self.exit)
        self.assertTrue(chiudi(self.char1, self.exit)[0])
        self.assertTrue(ritorno.db.chiusa)
        self.assertTrue(apri(self.char1, ritorno)[0])
        self.assertFalse(self.exit.db.chiusa)

    def test_congelato_fuori_dal_personaggio(self):
        """CMB-28: FREEZE vale anche alla schermata d'account."""
        from server.conf.inputfuncs import _congelato, _e_quit

        self.char2.db.frozen = True
        self.account2.characters.add(self.char2)
        sessione = mock.Mock(logged_in=True, account=self.account2)
        with mock.patch("server.conf.inputfuncs._e_staff", return_value=False):
            self.assertTrue(_congelato(sessione, None))
        self.assertTrue(_e_quit("quit"))
        self.assertFalse(_e_quit("page admin = ciao"))
        # fuori dal personaggio puo' tornarci con IC, per vedere che cosa succede
        self.assertTrue(_e_quit("ic Char2", None))
        self.assertFalse(_e_quit("ic Char2", self.char2))
