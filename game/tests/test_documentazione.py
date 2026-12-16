"""Documentazione, prontuario, GMCP, MSSP, Mudlet e sito: le voci DOC (e
LIN-13) dell'audit del 15 dicembre 2026, corrette nella quarta tornata."""

import re
from pathlib import Path

from django.test import Client
from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

from world.lingua import con_lingua

RADICE = Path(__file__).resolve().parents[2]


def _ricevi(oggetto):
    """Sostituisce msg() e ritorna l'elenco dei testi ricevuti (in str)."""
    ricevuti = []

    def msg(text=None, *a, **k):
        ricevuti.append(str(text[0] if isinstance(text, tuple) else text))

    oggetto.msg = msg
    return ricevuti


class TestProntuario(EvenniaTest):
    """DOC-2, DOC-3, LIN-13."""

    def setUp(self):
        super().setUp()
        self.char1.db_account = self.account
        self.char1.save()

    def test_comprende_i_comandi_dell_account(self):
        from commands.cthulhu_prontuario import _comandi_visibili

        visibili = _comandi_visibili(self.char1)
        for chiave in ("language", "who", "quit", "page", "ooc", "commands", "lodge"):
            self.assertIn(chiave, visibili, chiave)

    def test_ogni_comando_contato_e_elencato(self):
        from commands.cthulhu_prontuario import CATEGORIE, _comandi_visibili, categoria_di

        chiavi = {c for c, _ in CATEGORIE}
        visibili = _comandi_visibili(self.char1)
        self.assertTrue(all(categoria_di(c) in chiavi for c in visibili.values()))
        ricevuti = _ricevi(self.char1)
        self.char1.execute_cmd("commands all")
        testo = "\n".join(ricevuti)
        n = int(re.search(r"\((\d+)\)", testo).group(1))
        righe = [r for r in testo.splitlines() if r.startswith("  ")]
        self.assertEqual(n, len(righe))
        self.assertEqual(n, len(visibili))
        # le categorie italiane e quelle di Evennia finiscono insieme
        self.assertEqual(categoria_di(visibili["language"]), "general")
        self.assertEqual(categoria_di(visibili["commands"]), "general")

    def test_chiavi_inglesi(self):
        from commands.cthulhu_inn import CmdAlloggia
        from commands.cthulhu_prontuario import CmdComandi, _nome_italiano

        self.assertEqual(CmdAlloggia.key, "lodge")
        self.assertIn("alloggia", CmdAlloggia.aliases)
        self.assertEqual(CmdComandi.key, "commands")
        self.assertIn("comandi", CmdComandi.aliases)
        self.assertEqual(_nome_italiano(CmdAlloggia()), "alloggia")
        self.assertEqual(_nome_italiano(CmdComandi()), "comandi")

    def test_righe_nelle_due_lingue(self):
        from commands.cthulhu_inn import CmdAlloggia
        from commands.cthulhu_prontuario import CmdComandi

        riga_it = CmdComandi()._riga(CmdAlloggia(), "it")
        riga_en = CmdComandi()._riga(CmdAlloggia(), "en")
        self.assertIn("alloggia", riga_it)
        self.assertIn("(lodge)", riga_it)
        self.assertIn("lodge", riga_en)
        self.assertNotIn("alloggia", riga_en)

    def test_prontuario_nel_sonno(self):
        from world.posizione import COMANDI_PERMESSI_NEL_SONNO, comando_permesso_nel_sonno

        self.assertIn("commands", COMANDI_PERMESSI_NEL_SONNO)
        self.assertTrue(comando_permesso_nel_sonno(self.char1, "comandi"))
        self.assertTrue(comando_permesso_nel_sonno(self.char1, "commands"))
        self.assertFalse(comando_permesso_nel_sonno(self.char1, "lodge"))


class TestGmcpEMssp(EvenniaTest):
    """DOC-23, DOC-24, DOC-25."""

    def test_le_vie_vanno_nelle_vie(self):
        from world.gmcp import _area_di

        # l'ordine dei tag e' quello del mondo vero: prima il luogo, poi la via
        self.room1.tags.add("arkham_qualcosa", category="arkham_location")
        self.room1.tags.add("arkham_via", category="arkham_street")
        self.assertEqual(_area_di(self.room1, "it"), "Arkham - Vie")
        self.assertEqual(_area_di(self.room1, "en"), "Arkham - Streets")
        self.room2.tags.add("arkham_qualcosa", category="arkham_location")
        self.assertEqual(_area_di(self.room2, "it"), "Arkham - Luoghi")

    def test_room_info_porta_la_lingua(self):
        from world.gmcp import dati_stanza

        self.assertEqual(dati_stanza(self.char1, "en")["lingua"], "en")
        self.assertEqual(dati_stanza(self.char1, "it")["lingua"], "it")

    def test_mssp_allineato_al_codice(self):
        from server.conf.mssp import MSSPTable
        from world.gmcp import AREE
        from world.skills import SKILLS
        from world.spells import SPELLS

        self.assertEqual(int(MSSPTable["AREAS"]), len(AREE))
        distinti = {str(k).lower() for k in SKILLS} | {str(k).lower() for k in SPELLS}
        self.assertEqual(int(MSSPTable["SKILLS"]), len(distinti))
        self.assertGreater(int(MSSPTable["HELPFILES"]), 0)


class TestDreamlands(EvenniaTest):
    """DOC-10: l'Ufficio Taglie di Dylath-Leen e' nelle Dreamlands."""

    def test_ufficio_taglie(self):
        from world.dreamlands import in_dreamlands

        self.room1.tags.add("dylath_bounty_office", category="start_room")
        self.assertTrue(in_dreamlands(self.room1))
        self.room2.tags.add("yithian_library_recall", category="start_room")
        self.assertFalse(in_dreamlands(self.room2))


class TestSito(EvenniaTest):
    """DOC-20, DOC-21."""

    def test_canale_riservato_404(self):
        from world.canali import crea_canali

        crea_canali()
        client = Client()
        self.assertEqual(client.get("/channels/immtalk/").status_code, 404)
        self.assertEqual(client.get("/channels/non-esiste/").status_code, 404)
        risposta = client.get("/channels/gossip/?lang=en")
        self.assertEqual(risposta.status_code, 200)
        html = risposta.content.decode()
        self.assertIn("Channel (gossip)", html)
        self.assertNotIn("Channel &#x27;gossip&#x27;", html)

    def test_aiuto_di_una_voce_inesistente(self):
        """Revisione della tornata 4: da utente collegato una voce d'aiuto
        inesistente (anche i vecchi indirizzi di alloggia e comandi) dava 500."""
        client = Client()
        client.force_login(self.account)
        for indirizzo in ("/help/foo/bar/", "/help/cthulhumud/alloggia/", "/help/generale/comandi/"):
            self.assertEqual(client.get(indirizzo).status_code, 404, indirizzo)
        self.assertEqual(Client().get("/help/foo/bar/").status_code, 404)

    def test_canali_di_evennia_bilingui(self):
        from evennia.comms.models import ChannelDB
        from world.canali import allinea_inglese

        canale = ChannelDB.objects.filter(db_key__iexact="public").first() or create.create_channel(
            "Public", desc="Public discussion")
        canale.db.desc = "Public discussion"
        allinea_inglese()
        self.assertEqual(canale.db.desc, "Discussione pubblica")
        self.assertEqual(canale.db.desc_en, "Public discussion")

    def test_client_web_nella_lingua_del_sito(self):
        client = Client()
        risposta = client.get("/webclient/?lang=en")
        if risposta.status_code != 200:  # client web spento nelle impostazioni di prova
            return
        html = risposta.content.decode()
        self.assertIn('lang="en"', html)
        self.assertNotIn("dual_input.js", html)


class TestPacchettoMudlet(EvenniaTest):
    """DOC-6, DOC-7, DOC-25: il pacchetto e il suo script restano allineati."""

    def test_xml_allineato_allo_script(self):
        cartella = RADICE / "client" / "mudlet"
        xml = (cartella / "CthulhuMudRedux.xml").read_text(encoding="utf-8")
        lua = (cartella / "cthulhumud_mapper.lua").read_text(encoding="utf-8")
        script = re.search(r"<script>(.*?)</script>", xml, re.S).group(1)
        script = script.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
        self.assertEqual(script, lua, "rigenera lo script dentro CthulhuMudRedux.xml")
        for regex in re.findall(r"<regex>(.*?)</regex>", xml):
            self.assertTrue(regex.startswith("(?i)"), regex)
        self.assertIn('["in"] = {dx =  1', lua)
        self.assertIn("info.lingua", lua)
        self.assertIn('ingl = "en"', lua)


class TestTestiDellaDocumentazione(EvenniaTest):
    """DOC-1, DOC-5, DOC-14: affermazioni che non devono tornare."""

    def test_niente_percorsi_assoluti_ne_discipline(self):
        for cartella in ("codex/capitoli", "codex/en/capitoli"):
            for capitolo in (RADICE / cartella).glob("*.md"):
                self.assertNotIn("/data/claude/", capitolo.read_text(encoding="utf-8"), capitolo)
        for readme in ("README.md", "README.en.md"):
            testo = (RADICE / readme).read_text(encoding="utf-8")
            self.assertNotIn("16 discipline", testo)
            self.assertNotIn("16 disciplines", testo)
            self.assertNotIn("54%", testo)

    def test_prontuario_in_inglese(self):
        self.char1.db_account = self.account
        self.char1.save()
        self.account.attributes.add("lingua", "en")
        ricevuti = _ricevi(self.char1)
        with con_lingua("en"):
            self.char1.execute_cmd("commands")
            self.char1.execute_cmd("commands all")
        testo = "\n".join(ricevuti)
        self.assertIn("lodge", testo)
        self.assertNotIn("alloggia", testo)
