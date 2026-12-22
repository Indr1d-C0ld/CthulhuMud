"""Il motore delle indagini, «Il necrologio di domani» e le voci di Arkham
(22 dicembre 2026): coerenza dei testi, il caso giocato nelle due lingue con
i comandi veri, i tre finali, le porte e i punti in cui ci si puo' perdere."""

import re

from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

from commands.cthulhu import CmdLook
from commands.cthulhu_imprese import CmdQuest
from commands.cthulhu_indagine import CmdAsk, CmdChoose, CmdCombine, CmdNotebook
from world import indagini
from world.indagini import motore, necrologio as n
from world.indagini.voci import VOCI, _abitanti, luogo_del_png
from world.lingua import con_lingua, imposta_inglese, rendi

EVIDENZIATE = re.compile(r"\|w([^|]+)\|n")


def _edifici():
    """Gli edifici di Arkham che servono al caso, ciascuno col suo abitante."""
    from world.popola_npc_ambientazione import NPC_DA_CREARE

    inglesi = {tag: nome.per("en") for tag, _c, nome, _d in NPC_DA_CREARE}
    stanze, png = {}, {}
    for tag in (n.GIORNALE, n.POSTA, n.OSPEDALE, n.CIMITERO, n.STORIA, n.PENSIONE):
        stanze[tag] = create.create_object("typeclasses.rooms.Room", key=tag)
        stanze[tag].tags.add(tag, category=motore.CATEGORIA_EDIFICI)
        png[tag] = create.create_object("typeclasses.npcs.NPC", key=_abitanti()[tag], location=stanze[tag])
        imposta_inglese(png[tag], nome=inglesi.get(tag, "Mrs. Dombrowski, the landlady"))
    return stanze, png


class TestTestiDelleIndagini(EvenniaTest):
    """Quello che un testo promette deve esistere, in tutte e due le lingue."""

    def _promesse(self, testo, lingua):
        """Le parole in evidenza che non sono comandi (scritti in maiuscolo)."""
        return [p.lower() for p in EVIDENZIATE.findall(testo.per(lingua))
                if not p.isupper() and "<" not in p and len(p) > 1]

    def _parole_del_luogo(self, luogo):
        parole = set()
        for elenco in (n.BATTUTE.get(luogo, ()), VOCI.get(luogo, ())):
            for battuta in elenco:
                parole.update(battuta.parole)
        for dettaglio in n.DETTAGLI.get(luogo, ()):
            parole.update(dettaglio.parole + dettaglio.parole_en)
        for uscita in n.USCITE:
            if uscita.da == luogo:
                parole.update((uscita.chiave, uscita.nome_en) + uscita.alias_en)
        return parole

    def test_parole_in_evidenza_nei_dialoghi(self):
        for fonte in (n.BATTUTE, VOCI):
            for luogo, battute in fonte.items():
                valide = self._parole_del_luogo(luogo)
                for battuta in battute:
                    for lingua in ("it", "en"):
                        for parola in self._promesse(battuta.testo, lingua):
                            self.assertIn(parola, valide, (luogo, lingua, battuta.testo.per(lingua)))

    def test_parole_in_evidenza_nelle_stanze(self):
        for tag, stanza in n.STANZE.items():
            valide = self._parole_del_luogo(tag)
            for lingua in ("it", "en"):
                promesse = self._promesse(stanza.descrizione, lingua)
                self.assertTrue(promesse)
                for parola in promesse:
                    self.assertIn(parola, valide, (tag, lingua))

    def test_ogni_abitante_ha_una_voce(self):
        self.assertEqual(set(VOCI), set(_abitanti()))
        for luogo, battute in VOCI.items():
            self.assertFalse(battute[-1].parole, luogo)
            self.assertIsNone(battute[-1].se, luogo)

    def test_indizi_e_deduzioni_raggiungibili(self):
        fonti = {b.indizio for elenco in n.BATTUTE.values() for b in elenco}
        fonti |= {d.indizio for elenco in n.DETTAGLI.values() for d in elenco}
        self.assertEqual(fonti - {None}, set(n.INDIZI))
        for deduzione in n.DEDUZIONI.values():
            for coppia in deduzione.coppie:
                self.assertLessEqual(set(coppia), set(n.INDIZI))
        segni = {b.segno for elenco in n.BATTUTE.values() for b in elenco} - {None}
        self.assertEqual(segni, {u.segno for u in n.USCITE} - {None})

    def test_nomi_degli_indizi_senza_ambiguita(self):
        """Una parola nomina un indizio solo; "stampatore" e "crewe" compresi."""
        for lingua in ("parole", "parole_en"):
            viste = {}
            for chiave, indizio in n.INDIZI.items():
                for parola in getattr(indizio, lingua):
                    self.assertEqual(viste.setdefault(parola, chiave), chiave, parola)

    def test_il_nome_si_ricava_dai_refusi(self):
        for lingua in ("it", "en"):
            lettere = "".join(re.findall(r"\|w([A-Z])\|n", n.DETTAGLI[n.GIORNALE][0].testo.per(lingua)))
            lettere += re.search(r"\|w([A-Z])\|n", n._bozza(self.char1).per(lingua)).group(1)
            self.assertEqual(lettere.lower(), n.NOME_DELLO_STAMPATORE)


class TestNecrologio(EvenniaTest):
    def setUp(self):
        super().setUp()
        self.stanze, self.png = _edifici()
        self.creati = indagini.crea_indagini()
        self.pg = self.char1
        self.account.is_superuser = False
        self.account.save()
        self.account.permissions.clear()
        self.pg.permissions.clear()
        self.pg.db.sanity = self.pg.db.sanity_max = 100
        self.pg.db.alignment = 0
        self.pg.skill_rating = lambda skill: 0
        self.ricevuti = []
        self.lingua = "it"

        def msg(text=None, *args, **kwargs):
            if isinstance(text, tuple):
                text = text[0]
            self.ricevuti.append(str(rendi(text, self.lingua)))

        self.pg.msg = msg
        self.pg.location = self.stanze[n.GIORNALE]

    # ---- giocare con i comandi veri ----
    def _fai(self, classe, args=""):
        self.ricevuti.clear()
        comando = classe()
        comando.caller, comando.args, comando.session = self.pg, f" {args}", None
        comando.msg = self.pg.msg
        with con_lingua(self.lingua):
            comando.func()
        return "\n".join(self.ricevuti)

    def _va(self, chiave):
        uscita = next(e for e in self.pg.location.exits if e.key == chiave)
        self.ricevuti.clear()
        uscita.at_traverse(self.pg, uscita.destination)
        return "\n".join(self.ricevuti)

    def _in(self, tag):
        self.pg.location = motore.stanza_con_tag(tag)

    def _stato(self):
        return n.CASO.stato(self.pg)

    PASSI = {
        "it": {"bacheca": "bacheca", "giornalista": "giornalista", "tipografia": "giornalista tipografia",
               "bozza": "bozza", "caratteri": "caratteri", "registro": "registro", "dita": "infermiera dita",
               "ora": "infermiera ora", "buste": "impiegato buste", "reed": "Dombrowski Reed",
               "cartasuga": "cartasuga", "bara": "custode bara", "fossa": "custode fossa", "lapide": "lapide",
               "crewe": "archivista Crewe"},
        "en": {"bacheca": "board", "giornalista": "reporter", "tipografia": "reporter press", "bozza": "proof",
               "caratteri": "type", "registro": "logbook", "dita": "nurse fingers", "ora": "nurse time",
               "buste": "clerk envelopes", "reed": "Dombrowski Reed", "cartasuga": "blotter",
               "bara": "caretaker coffin", "fossa": "caretaker pit", "lapide": "headstone",
               "crewe": "archivist Crewe"},
    }

    def _raccogli(self):
        p = self.PASSI[self.lingua]
        self._fai(CmdAsk, p["giornalista"])
        self._fai(CmdLook, p["bacheca"])
        self._fai(CmdAsk, p["tipografia"])
        self._va("tipografia")
        for dettaglio in ("bozza", "caratteri", "registro"):
            self._fai(CmdLook, p[dettaglio])
        self._in(n.OSPEDALE)
        self._fai(CmdAsk, p["dita"])
        self._fai(CmdAsk, p["ora"])
        self._in(n.POSTA)
        self._fai(CmdAsk, p["buste"])
        self._in(n.PENSIONE)
        self._fai(CmdAsk, p["reed"])
        self._va("scale")
        self._fai(CmdLook, p["cartasuga"])
        self._in(n.CIMITERO)
        self._fai(CmdAsk, p["bara"])
        self._fai(CmdAsk, p["fossa"])
        self._va("siepe")
        self._fai(CmdLook, p["lapide"])
        self._in(n.STORIA)
        self._fai(CmdAsk, p["crewe"])

    def _deduci(self):
        for coppia in {"it": ("dita e cartasuga", "bara con caratteri", "orario registro", "refusi bozza"),
                       "en": ("fingers and blotter", "coffin with type", "time logbook", "misprints proof")}[self.lingua]:
            self._fai(CmdCombine, coppia)

    def _finisci(self, scelta, finale):
        self._raccogli()
        self.assertEqual(set(self._stato().indizi), set(n.INDIZI))
        self._deduci()
        self.assertEqual(set(self._stato().deduzioni), set(n.DEDUZIONI))
        self.assertEqual(self.pg.db.sanity, 100)
        self._in(n.TIPOGRAFIA)
        self._fai(CmdChoose, scelta)
        self.assertEqual((self._stato().fase, self._stato().finale), (motore.RITORNO, finale))
        self.assertLess(self.pg.db.sanity, 100)
        self._in(n.GIORNALE)
        oro = self.pg.db.gold or 0
        self._fai(CmdAsk, self.PASSI[self.lingua]["giornalista"])
        self.assertEqual(self._stato().fase, motore.CONCLUSO)
        self.assertEqual(self.pg.db.gold, oro + n.CASO.oro)
        self.assertIn("deed_20002", self.pg.db.imprese)
        # il premio si riceve una volta sola, e la citta' se ne ricorda
        dopo = self._fai(CmdAsk, self.PASSI[self.lingua]["giornalista"])
        self.assertEqual(self.pg.db.gold, oro + n.CASO.oro)
        self.assertTrue(dopo)
        self.assertIn(str(n.FINALI[finale].per(self.lingua)),
                      self._fai(CmdNotebook, "necrologio" if self.lingua == "it" else "obituary"))

    def test_finale_nome_in_italiano(self):
        self._finisci("Crewe", "nome")
        self.assertEqual(self.pg.db.alignment, n.ALLINEAMENTO_FINALE["nome"])

    def test_finale_nome_in_inglese(self):
        self.lingua = "en"
        self._finisci("Obadiah Crewe", "nome")

    def test_finale_fusione(self):
        self._finisci("fusione", "fusione")
        self._in(n.CIMITERO)
        self.assertIn("lisce", self._fai(CmdAsk, "custode"))

    def test_finale_scambio_in_inglese(self):
        self.lingua = "en"
        self._finisci("swap", "scambio")
        self.assertEqual(self.pg.db.alignment, n.ALLINEAMENTO_FINALE["scambio"])

    # ---- il mondo ----
    def test_costruzione_idempotente(self):
        self.assertEqual(self.creati, len(n.STANZE) + len(n.USCITE))
        self.assertEqual(indagini.crea_indagini(), 0)

    def test_porte_chiuse_a_chi_non_indaga(self):
        for luogo, uscita in ((n.GIORNALE, "tipografia"), (n.CIMITERO, "siepe"), (n.PENSIONE, "scale")):
            self._in(luogo)
            self.assertTrue(self._va(uscita))
            self.assertEqual(self.pg.location, motore.stanza_con_tag(luogo))
        # chi ha il permesso passa, e torna indietro sempre
        self._in(n.GIORNALE)
        self._fai(CmdAsk, "giornalista")
        self._fai(CmdAsk, "giornalista tipografia")
        self._va("tipografia")
        self.assertEqual(self.pg.location, motore.stanza_con_tag(n.TIPOGRAFIA))
        self._va("redazione")
        self.assertEqual(self.pg.location, self.stanze[n.GIORNALE])

    # ---- chi si perde ----
    def test_indizi_solo_a_caso_aperto(self):
        testo = self._fai(CmdLook, "bacheca")
        self.assertIn("CHIEDI GIORNALISTA", testo)
        self.assertEqual(self._stato().indizi, [])
        self.assertIsNone(self.pg.db.indagini)

    def test_ordine_libero(self):
        """Si puo' cominciare dall'ospedale, appena aperto il caso."""
        self._fai(CmdAsk, "giornalista")
        self._in(n.OSPEDALE)
        self._fai(CmdAsk, "infermiera ora")
        self.assertIn("orario", self._stato().indizi)

    def test_nesso_sbagliato_costa_una_volta_sola(self):
        self._raccogli()
        self._fai(CmdCombine, "dita lapide")
        self.assertEqual(self.pg.db.sanity, 99)
        self.assertIn("gia' pensato", self._fai(CmdCombine, "lapide dita"))
        self.assertEqual(self.pg.db.sanity, 99)
        self.pg.db.sanity = motore.SANITA_MINIMA_PER_PAGARE
        self._fai(CmdCombine, "dita necrologi")
        self.assertEqual(self.pg.db.sanity, motore.SANITA_MINIMA_PER_PAGARE)

    def test_combine_chiede_due_indizi_conosciuti(self):
        self.assertIn("Non hai indagini", self._fai(CmdCombine, "dita ora"))
        self._fai(CmdAsk, "giornalista")
        for args in ("", "necrologi", "necrologi necrologio", "necrologi dita"):
            self.assertIn("combine <indizio>", self._fai(CmdCombine, args))

    def test_la_scelta_si_apre_quando_si_e_capito(self):
        self.assertIn("niente da decidere", self._fai(CmdChoose))
        self._raccogli()
        self._in(n.TIPOGRAFIA)
        self.assertIn("niente da decidere", self._fai(CmdChoose, "crewe"))
        self._fai(CmdCombine, "orario registro")
        testo = self._fai(CmdChoose)
        self.assertIn("SCAMBIO", testo)
        self.assertNotIn("FUSIONE", testo)
        self._fai(CmdChoose, "fusione")     # non si sa ancora perche' funzionerebbe
        self._fai(CmdChoose, "marsh")
        self.assertTrue(self._stato().aperto)
        self._in(n.GIORNALE)
        self.assertIn("niente da decidere", self._fai(CmdChoose, "crewe"))

    def test_gli_aiuti_portano_fino_in_fondo(self):
        """Ogni aiuto parla di qualcosa che manca ancora: dopo averlo fatto,
        cambia. L'ultimo dice di scegliere."""
        self.assertIn("Non hai indagini", self._fai(CmdNotebook, "hint"))
        self._fai(CmdAsk, "giornalista")
        self.assertIn("BACHECA", self._fai(CmdNotebook, "aiuto"))
        self._raccogli()
        visti = [self._fai(CmdNotebook, "aiuto")]
        for coppia in ("orario registro", "bara caratteri", "refusi bozza"):
            self._fai(CmdCombine, coppia)
            visti.append(self._fai(CmdNotebook, "aiuto"))
        self.assertEqual(len(set(visti)), 4)
        self.assertIn("SCEGLI", visti[-1])

    def test_scorciatoie_delle_abilita(self):
        self._fai(CmdAsk, "giornalista")
        self._in(n.STORIA)
        self.assertNotIn("Comincia per C", self._fai(CmdAsk, "archivista stampatore"))
        self.pg.skill_rating = lambda skill: 50
        self.assertIn("Comincia per C", self._fai(CmdAsk, "archivista stampatore"))
        self._in(n.TIPOGRAFIA)
        self.assertIn("(Occultismo)", self._fai(CmdLook, "caratteri"))

    def test_ogni_giocatore_il_suo_caso(self):
        self._raccogli()
        self.assertEqual(n.CASO.stato(self.char2).fase, motore.NON_INIZIATO)
        self.assertIn(self.pg.key, n._bozza(self.pg).per("it"))

    # ---- voci e QUEST ----
    def test_voci(self):
        self._in(n.POSTA)
        self.assertIn("caselle", self._fai(CmdAsk, "impiegato"))
        self.assertIn("113", self._fai(CmdAsk, "impiegato caselle"))
        self.assertIn("Di questo non so niente", self._fai(CmdAsk, "impiegato shoggoth"))

    def test_un_seguace_non_parla_per_il_padrone_di_casa(self):
        gatto = create.create_object("typeclasses.npcs.NPC", key="un gatto", location=self.stanze[n.POSTA])
        self.assertIsNone(luogo_del_png(gatto))
        self._in(n.POSTA)
        self.assertIn("non ha niente da dirti", self._fai(CmdAsk, "gatto"))

    def test_quest(self):
        from world.quest import elenco_quest, id_quest

        self.assertEqual(id_quest("tomorrows obituary"), "necrologio_di_domani")
        self.assertIn("CHIEDI GIORNALISTA", self._fai(CmdQuest, "start necrologio di domani"))
        self._fai(CmdAsk, "giornalista")
        self.assertIn("Quattro necrologi esatti", self._fai(CmdQuest))
        stato = next(s for q, _t, s in elenco_quest(self.pg) if q == "necrologio_di_domani")
        self.assertIn("1 indizi su 12", stato.per("it"))

    def test_taccuino_con_harlow(self):
        """I due casi convivono nello stesso taccuino."""
        self.pg.db.caso_harlow = {"tappa": 1, "indizi": [], "finale": None}
        self._fai(CmdAsk, "giornalista")
        tutto = self._fai(CmdNotebook)
        self.assertIn("Il caso Harlow", tutto)
        self.assertIn("Il necrologio di domani", tutto)
        self.assertNotIn("Il necrologio", self._fai(CmdNotebook, "harlow"))
