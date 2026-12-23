"""Il motore delle indagini, i suoi casi e le voci di Arkham (22 e 23 dicembre
2026): coerenza dei testi, i casi giocati nelle due lingue con i comandi veri,
i finali, le porte e i punti in cui ci si puo' perdere."""

import re
from itertools import combinations
from unittest.mock import patch

from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

from commands.cthulhu import CmdLook
from commands.cthulhu_imprese import CmdQuest
from commands.cthulhu_indagine import CmdAsk, CmdChoose, CmdCombine, CmdNotebook, _parole
from world import indagini
from world.indagini import frequenza as f, motore, necrologio as n
from world.indagini.voci import VOCI, _abitanti, luogo_del_png
from world.lingua import con_lingua, imposta_inglese, rendi

EVIDENZIATE = re.compile(r"\|w([^|]+)\|n")
CASI = (n, f)


def _edifici(luoghi):
    """Gli edifici di Arkham che servono al caso, ciascuno col suo abitante."""
    from world.popola_npc_ambientazione import NPC_DA_CREARE

    inglesi = {tag: nome.per("en") for tag, _c, nome, _d in NPC_DA_CREARE}
    stanze, png = {}, {}
    for tag in luoghi:
        stanze[tag] = create.create_object("typeclasses.rooms.Room", key=tag)
        stanze[tag].tags.add(tag, category=motore.CATEGORIA_EDIFICI)
        png[tag] = create.create_object("typeclasses.npcs.NPC", key=_abitanti()[tag], location=stanze[tag])
        imposta_inglese(png[tag], nome=inglesi.get(tag, "Mrs. Dombrowski, the landlady"))
    return stanze, png


class TestTestiDelleIndagini(EvenniaTest):
    """Quello che un testo promette deve esistere, in tutte e due le lingue."""

    def _versioni(self, testo):
        """Un testo, in tutte le forme che puo' prendere da un giocatore all'altro."""
        if not callable(testo):
            return [testo]
        versioni = []
        for chiave in f.SOSPETTATI:
            self.char1.db.indagini = {f.ID: {"fase": motore.APERTO, "dati": {"colpevole": chiave, "preso": chiave}}}
            versioni.append(testo(self.char1))
        return versioni

    def _promesse(self, testo, lingua):
        """Le parole in evidenza che non sono comandi (scritti in maiuscolo)."""
        return [p.lower() for versione in self._versioni(testo) for p in EVIDENZIATE.findall(versione.per(lingua))
                if not p.isupper() and "<" not in p and len(p) > 1]

    def _parole_del_luogo(self, luogo):
        parole = set()
        for elenco in [caso.BATTUTE.get(luogo, ()) for caso in CASI] + [VOCI.get(luogo, ())]:
            for battuta in elenco:
                parole.update(battuta.parole)
        for caso in CASI:
            for dettaglio in caso.DETTAGLI.get(luogo, ()):
                parole.update(dettaglio.parole + dettaglio.parole_en)
            for uscita in caso.USCITE:
                if uscita.da == luogo:
                    parole.update((uscita.chiave, uscita.nome_en) + uscita.alias_en)
        return parole

    def test_parole_in_evidenza_nei_dialoghi(self):
        for fonte in (n.BATTUTE, f.BATTUTE, VOCI):
            for luogo, battute in fonte.items():
                valide = self._parole_del_luogo(luogo)
                for battuta in battute:
                    for lingua in ("it", "en"):
                        for parola in self._promesse(battuta.testo, lingua):
                            self.assertIn(parola, valide, (luogo, lingua, parola))

    def test_nessun_argomento_si_confonde_col_nome(self):
        """ASK toglie dall'argomento le parole del nome di chi risponde: una
        parola in evidenza che ne fa parte non arriverebbe mai."""
        from world.popola_npc_ambientazione import NPC_DA_CREARE

        nomi = {tag: set(_parole(nome.per("it")) + _parole(nome.per("en"))) for tag, _c, nome, _d in NPC_DA_CREARE}
        for fonte in (n.BATTUTE, f.BATTUTE, VOCI):
            for luogo, battute in fonte.items():
                for battuta in battute:
                    for lingua in ("it", "en"):
                        for parola in self._promesse(battuta.testo, lingua):
                            self.assertNotIn(parola, nomi.get(luogo, ()), (luogo, lingua))

    def test_parole_in_evidenza_nelle_stanze(self):
        for caso in CASI:
            for tag, stanza in caso.STANZE.items():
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

    def test_chi_parla_nei_casi_abita_li(self):
        for caso in CASI:
            self.assertLessEqual(set(caso.BATTUTE), set(_abitanti()))

    def test_indizi_e_deduzioni_raggiungibili(self):
        for caso in CASI:
            fonti = {b.indizio for elenco in caso.BATTUTE.values() for b in elenco}
            fonti |= {d.indizio for elenco in caso.DETTAGLI.values() for d in elenco}
            self.assertEqual(fonti - {None}, set(caso.INDIZI))
            for deduzione in caso.DEDUZIONI.values():
                coppie = deduzione.coppie
                if callable(coppie):
                    coppie = coppie(caso.CASO.stato(self.char1))
                for coppia in coppie:
                    self.assertLessEqual(set(coppia), set(caso.INDIZI))
            segni = {b.segno for elenco in caso.BATTUTE.values() for b in elenco} - {None}
            self.assertEqual(segni, {u.segno for u in caso.USCITE} - {None})

    def test_nomi_degli_indizi_senza_ambiguita(self):
        """Una parola nomina un indizio solo, anche con piu' casi aperti."""
        for lingua in ("parole", "parole_en"):
            viste = {}
            for caso in CASI:
                for chiave, indizio in caso.INDIZI.items():
                    for parola in getattr(indizio, lingua):
                        self.assertEqual(viste.setdefault(parola, (caso.CASO.id, chiave)), (caso.CASO.id, chiave), parola)

    def test_il_nome_si_ricava_dai_refusi(self):
        for lingua in ("it", "en"):
            lettere = "".join(re.findall(r"\|w([A-Z])\|n", n.DETTAGLI[n.GIORNALE][0].testo.per(lingua)))
            lettere += re.search(r"\|w([A-Z])\|n", n._bozza(self.char1).per(lingua)).group(1)
            self.assertEqual(lettere.lower(), n.NOME_DELLO_STAMPATORE)


class Partita(EvenniaTest):
    """Un giocatore senza permessi speciali, che gioca con i comandi veri."""

    LUOGHI = ()
    INIZIO = None
    CASO = None

    def setUp(self):
        super().setUp()
        self.stanze, self.png = _edifici(self.LUOGHI)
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
        self.pg.location = self.stanze[self.INIZIO]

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
        return self.CASO.stato(self.pg)


class TestNecrologio(Partita):
    LUOGHI = (n.GIORNALE, n.POSTA, n.OSPEDALE, n.CIMITERO, n.STORIA, n.PENSIONE)
    INIZIO = n.GIORNALE
    CASO = n.CASO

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


class TestFrequenza(Partita):
    LUOGHI = (f.RADIO, f.CHIESA, f.OSPEDALE, f.POLIZIA) + tuple(v.luogo for v in f.SOSPETTATI.values())
    INIZIO = f.RADIO
    CASO = f.CASO

    PASSI = {
        "it": {"speaker": "speaker", "cabina": ("disco", "registro", "posacenere", "trasmettitore"), "tetto": "telaio",
               "wojcik": "Wojcik Wanda", "infermiera": "infermiera Wanda", "confessione": "confessione",
               "imita": "disco e quaderno", "movente": "cristallo con visite"},
        "en": {"speaker": "announcer", "cabina": ("record", "register", "ashtray", "transmitter"), "tetto": "loop",
               "wojcik": "Wojcik Wanda", "infermiera": "nurse Wanda", "confessione": "confession",
               "imita": "record and diary", "movente": "crystal with visits"},
    }

    def _nome(self, chiave):
        return chiave if self.lingua == "it" else f.SOSPETTATI[chiave].en

    def _apri(self, colpevole):
        with patch.object(f.random, "choice", return_value=colpevole):
            return self._fai(CmdAsk, self.PASSI[self.lingua]["speaker"])

    def _raccogli(self, colpevole):
        p = self.PASSI[self.lingua]
        self._apri(colpevole)
        self._va("cabina")
        for dettaglio in p["cabina"]:
            self._fai(CmdLook, dettaglio)
        self._va("scala")
        self._fai(CmdLook, p["tetto"])
        self._in(f.CHIESA)
        self._fai(CmdAsk, p["wojcik"])
        self._in(f.OSPEDALE)
        self._fai(CmdAsk, p["infermiera"])
        for chiave, voce in f.SOSPETTATI.items():
            self._in(voce.luogo)
            self._fai(CmdAsk, f"{self._nome(chiave)} Wanda")
        self.assertEqual(set(self._stato().indizi), set(f.INDIZI) - {"confessione"})

    def _ragiona(self):
        """Chi e' stato, leggendo soltanto il taccuino."""
        righe = {}
        for riga in self._fai(CmdNotebook).splitlines():
            trovato = re.match(r"\s*\|w([\w-]+)\|n - (.*)", riga)
            if trovato:
                righe[trovato.group(1)] = trovato.group(2)
        it = self.lingua == "it"
        pipa, nord = ("pipa", "nord del fiume") if it else ("pipe", "north of the river")
        # chi l'orologio non ce l'ha
        senza = re.compile("non porta orologio|niente orologio" if it else "no watch")
        prove = [righe[p] for p in (("cenere", "antenna", "striscia") if it else ("ash", "aerial", "strip"))]
        indicati = []
        for chiave in f.SOSPETTATI:
            scheda = righe[self._nome(chiave)]
            torna = [(pipa in prove[0]) == (pipa in scheda), (nord in prove[1]) == (nord in scheda),
                     bool(re.search(r"2[.:]53", prove[2])) != bool(senza.search(scheda))]
            self.assertIn(sum(torna), (1, 3), (chiave, torna))
            if all(torna):
                indicati.append(chiave)
        self.assertEqual(len(indicati), 1)
        return indicati[0]

    def _deduci(self, colpevole):
        p = self.PASSI[self.lingua]
        nome = self._nome(colpevole)
        prove = ("cenere", "antenna", "striscia") if self.lingua == "it" else ("ash", "aerial", "strip")
        for coppia in [p["imita"], p["movente"]] + [f"{prova} {nome}" for prova in prove]:
            self._fai(CmdCombine, coppia)
        self.assertEqual(set(self._stato().deduzioni), set(f.DEDUZIONI))
        self.assertEqual(self.pg.db.sanity, 100)

    def _confessa(self, chiave):
        self._in(f.SOSPETTATI[chiave].luogo)
        return self._fai(CmdAsk, f"{self._nome(chiave)} {self.PASSI[self.lingua]['confessione']}")

    def _chiudi(self, scelta, finale):
        self._in(f.CABINA)
        testo = self._fai(CmdChoose, scelta)
        self.assertEqual((self._stato().fase, self._stato().finale), (motore.RITORNO, finale))
        self.assertEqual(self.pg.db.alignment, f.ALLINEAMENTO_FINALE[finale])
        self.assertLess(self.pg.db.sanity, 100)
        self._va("studio")
        oro = self.pg.db.gold or 0
        for _volta in range(2):     # il premio si riceve una volta sola
            self.assertTrue(self._fai(CmdAsk, self.PASSI[self.lingua]["speaker"]))
            self.assertEqual(self._stato().fase, motore.CONCLUSO)
            self.assertEqual(self.pg.db.gold, oro + f.CASO.oro)
        self.assertIn("deed_20003", self.pg.db.imprese)
        return testo

    # ---- il colpevole ----
    def test_due_prove_bastano_e_un_innocente_ne_ha_due_contrarie(self):
        tratti = {k: (v.pipa, v.nord, v.orologio) for k, v in f.SOSPETTATI.items()}
        for a, b in combinations(range(3), 2):
            self.assertEqual(len({(t[a], t[b]) for t in tratti.values()}), len(tratti))
        for uno, due in combinations(tratti.values(), 2):
            self.assertEqual(sum(x != y for x, y in zip(uno, due)), 2)

    def test_il_colpevole_si_estrae_una_volta_per_giocatore(self):
        visti = set()
        for _volta in range(60):
            stato = motore.Stato(self.char2, f.ID)
            f._prepara(stato)
            visti.add(stato.dati["colpevole"])
        self.assertEqual(visti, set(f.SOSPETTATI))
        self._apri("marinaio")
        self._apri("attore")
        self.assertEqual(self._stato().dati["colpevole"], "marinaio")
        self.assertEqual(f.CASO.stato(self.char2).dati, {})

    # ---- il caso, un colpevole alla volta ----
    def _risolvi_con_il_congedo(self, colpevole, parola):
        self._raccogli(colpevole)
        self.assertEqual(self._ragiona(), colpevole)
        self._deduci(colpevole)
        self._confessa(colpevole)
        self.assertEqual(set(self._stato().indizi), set(f.INDIZI))
        self._chiudi(parola, "congedo")
        self._in(f.SOSPETTATI[colpevole].luogo)
        self.assertIn("sergente" if self.lingua == "it" else "sergeant", self._fai(CmdAsk, self._nome(colpevole)))

    def test_capostazione_in_italiano(self):
        self._risolvi_con_il_congedo("capostazione", "buonanotte")

    def test_attore_in_inglese(self):
        self.lingua = "en"
        self._risolvi_con_il_congedo("attore", "goodnight")

    def test_astronomo_in_inglese(self):
        self.lingua = "en"
        self._risolvi_con_il_congedo("astronomo", "good night")

    def test_marinaio_in_italiano(self):
        self._risolvi_con_il_congedo("marinaio", "buona notte")

    # ---- gli altri finali ----
    def test_finale_nome_svuota_il_colpevole(self):
        self._raccogli("astronomo")
        self._deduci("astronomo")
        self.assertIn("l'astronomo", self._chiudi("astronomo", "nome"))
        self._in(f.SOSPETTATI["astronomo"].luogo)
        for args in ("astronomo", "astronomo cielo", "astronomo Wanda"):
            self.assertIn("Qui WHPL", self._fai(CmdAsk, args))
        self.assertIn("l'astronomo", self._fai(CmdNotebook, "frequenza"))
        # gli altri tornano ai fatti loro
        self._in(f.SOSPETTATI["marinaio"].luogo)
        self.assertIn("mare", self._fai(CmdAsk, "marinaio"))

    def test_finale_innocente(self):
        self.lingua = "en"
        self._raccogli("attore")
        self._deduci("attore")
        self.assertIn("the sailor", self._chiudi("sailor", "innocente"))
        self._in(f.SOSPETTATI["marinaio"].luogo)
        self.assertIn("This is WHPL", self._fai(CmdAsk, "sailor sea"))
        self._in(f.SOSPETTATI["attore"].luogo)
        self.assertIn("waited for my name", self._fai(CmdAsk, "actor"))

    def test_finale_silenzio(self):
        self._raccogli("marinaio")
        self._deduci("marinaio")
        self._chiudi("silenzio", "silenzio")

    # ---- la confessione ----
    def test_accusa_sbagliata_perde_il_cristallo(self):
        self._raccogli("capostazione")
        self.assertIn("Confessare che cosa", self._confessa("capostazione"))
        self._deduci("capostazione")
        self.assertIn("non lo rivedrai", self._confessa("attore"))
        # nemmeno il colpevole, adesso, lo ammette
        self.assertIn("in fondo al Miskatonic", self._confessa("capostazione"))
        self.assertNotIn("confessione", self._stato().indizi)
        self._in(f.CABINA)
        self.assertNotIn("cristallo", self._fai(CmdChoose))
        self.assertIn("senza il cristallo", self._fai(CmdChoose, "buonanotte"))
        self.assertTrue(self._stato().aperto)
        self._chiudi("capostazione", "nome")

    def test_a_caso_chiuso_chi_la_conosceva_se_ne_ricorda(self):
        """Nessuno dice di non sapere niente di Wanda, e lo speaker parla del
        nome scelto dal giocatore solo se l'ha sentito."""
        for finale in f.FINALI:
            for fase in (motore.RITORNO, motore.CONCLUSO):
                preso = {"nome": "attore", "innocente": "marinaio"}.get(finale)
                stato = {"fase": fase, "finale": finale, "dati": {"colpevole": "attore", "preso": preso}}
                for luogo in f.BATTUTE:
                    self.pg.db.indagini = {f.ID: dict(stato)}
                    self._in(luogo)
                    testo = self._fai(CmdAsk, f"{self.png[luogo].key.replace('uno ', '')} Wanda")
                    self.assertNotIn("Di questo non so niente", testo, (finale, luogo))
            self._in(f.RADIO)
            self.assertEqual("diverso dal suo" in self._fai(CmdAsk, "speaker"), preso is not None, finale)

    def test_dopo_la_confessione_gli_altri_non_rispondono(self):
        self._raccogli("marinaio")
        self._deduci("marinaio")
        self._confessa("marinaio")
        self.assertIn("gia' trovato", self._confessa("attore"))
        self.assertIn("Gliel'ho gia' dato", self._confessa("marinaio"))
        self.assertTrue(self._stato().segnato("confessato"))
        self.assertFalse(self._stato().segnato("bruciato"))

    # ---- chi si perde ----
    def test_prova_accostata_a_un_innocente(self):
        self._raccogli("capostazione")
        testo = self._fai(CmdCombine, "cenere attore")
        self.assertIn("Non torna", testo)
        self.assertIn("l'attore", testo)
        self.assertEqual(self.pg.db.sanity, 99)
        # combacia anche con chi non e' stato, e lo dice
        self.assertIn("non e' il solo", self._fai(CmdCombine, "cenere marinaio"))
        self.assertIn("Lo sai gia'", self._fai(CmdCombine, "capostazione cenere"))
        self.assertEqual(self.pg.db.sanity, 99)

    def test_la_scelta_si_apre_con_due_prove(self):
        self._raccogli("attore")
        self._in(f.CABINA)
        for coppia in ("disco quaderno", "visite cristallo", "cenere attore"):
            self.assertIn("niente da decidere", self._fai(CmdChoose, "attore"))
            self._fai(CmdCombine, coppia)
        self.assertIn("niente da decidere", self._fai(CmdChoose, "attore"))
        self._fai(CmdCombine, "striscia attore")
        self.assertIn("SILENZIO", self._fai(CmdChoose))
        for args in ("marsh", "attore marinaio"):       # niente a caso, e un nome solo
            self.assertIn("Non e' questo", self._fai(CmdChoose, args))
        self.assertTrue(self._stato().aperto)

    def test_gli_aiuti_portano_fino_in_fondo(self):
        self._apri("astronomo")
        visti = []

        def aiuto(atteso):
            visti.append(self._fai(CmdNotebook, "aiuto"))
            self.assertIn(atteso, visti[-1])

        aiuto("viale Peabody Nord")
        self._va("cabina")
        for dettaglio in self.PASSI["it"]["cabina"]:
            self._fai(CmdLook, dettaglio)
        aiuto("GUARDA TELAIO")
        self._va("scala")
        self._fai(CmdLook, "telaio")
        aiuto("CHIEDI WOJCIK WANDA")
        self._in(f.CHIESA)
        self._fai(CmdAsk, "wojcik wanda")
        aiuto("CHIEDI INFERMIERA WANDA")
        self._in(f.OSPEDALE)
        self._fai(CmdAsk, "infermiera wanda")
        for chiave, voce in f.SOSPETTATI.items():
            aiuto(str(voce.dove.per("it")))
            self._in(voce.luogo)
            self._fai(CmdAsk, f"{chiave} wanda")
        aiuto("Il disco e il quaderno")
        self._fai(CmdCombine, "disco quaderno")
        aiuto("manca un pezzo")
        self._fai(CmdCombine, "visite cristallo")
        aiuto("Ne bastano due")
        self._fai(CmdCombine, "cenere astronomo")
        self._fai(CmdCombine, "antenna astronomo")
        aiuto("CONFESSIONE")
        self._confessa("astronomo")
        aiuto("Hai il cristallo")
        self._in(f.CABINA)
        self._fai(CmdChoose, "buonanotte")
        aiuto("CHIEDI SPEAKER")
        self.assertEqual(len(set(visti)), len(visti))

    def test_porta_chiusa_a_chi_non_indaga(self):
        self.assertIn("chiedi", self._va("cabina"))
        self.assertEqual(self.pg.location, self.stanze[f.RADIO])
        self._apri("attore")
        self._va("cabina")
        self.assertEqual(self.pg.location, motore.stanza_con_tag(f.CABINA))
        self._va("scala")
        self.assertEqual(self.pg.location, motore.stanza_con_tag(f.TETTO))
        self._va("cabina")
        self._va("studio")
        self.assertEqual(self.pg.location, self.stanze[f.RADIO])

    def test_costruzione_idempotente(self):
        self.assertEqual(self.creati, len(f.STANZE) + len(f.USCITE))
        self.assertEqual(indagini.crea_indagini(), 0)

    def test_quest(self):
        from world.quest import elenco_quest, id_quest

        self.assertEqual(id_quest("dead frequency"), "frequenza_morta")
        self.assertIn("CHIEDI SPEAKER", self._fai(CmdQuest, "start frequenza morta"))
        self._apri("attore")
        stato = next(s for q, _t, s in elenco_quest(self.pg) if q == "frequenza_morta")
        self.assertIn("1 indizi su 13", stato.per("it"))

    def test_chi_c_entra_con_due_casi_risponde_per_tutti(self):
        self.pg.db.indagini = {n.CASO.id: {"fase": motore.APERTO}}     # aperto prima che ci fosse "dati"
        self._apri("attore")
        self._in(f.OSPEDALE)
        testo = self._fai(CmdAsk, "infermiera")
        self.assertIn("morti", testo)
        self.assertIn("Wanda", testo)
        self._fai(CmdAsk, "infermiera ora")
        self._fai(CmdAsk, "infermiera Wanda")
        self.assertEqual(n.CASO.stato(self.pg).indizi, ["orario"])
        self.assertEqual(self._stato().indizi, ["trasmissione", "striscia"])
