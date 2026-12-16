"""Coerenza del mondo (ECO-20), regole PK (§ 3.2 dell'audit del 15 dicembre
2026), economia (ECO-1) e regia (REG-1, REG-2, REG-5, REG-12)."""

import math
import subprocess
import sys
from pathlib import Path

from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

from world.lingua import con_lingua, rendi


class TestVerificaDelMondo(EvenniaTest):
    def _pulisci(self):
        """Il mondo minimo di EvenniaTest, reso coerente."""
        for stanza in (self.room1, self.room2):
            stanza.db.desc = "una stanza"
            stanza.db.nome_en = stanza.key
            stanza.db.desc_en = "a room"
        self.exit.db.nome_en = "out"
        ritorno = create.create_object("typeclasses.exits.Exit", key="indietro", location=self.room2,
                                       destination=self.room1)
        ritorno.db.nome_en = "back"

    def test_mondo_coerente(self):
        from world.verifica_mondo import verifica

        self._pulisci()
        self.assertEqual(verifica(), [])

    def test_trova_i_problemi(self):
        from world.verifica_mondo import riepilogo, verifica

        self._pulisci()
        self.room2.db.desc_en = None
        cantina = create.create_object("typeclasses.rooms.Room", key="Cantina")
        cantina.db.desc, cantina.db.nome_en, cantina.db.desc_en = "buia", "Cellar", "dark"
        create.create_object("typeclasses.exits.Exit", key="vicolo", location=self.room1, destination=cantina)
        png = create.create_object("typeclasses.npcs.NPC", key="Ombra", location=None)
        png.db.hp = 0
        venditore = create.create_object("typeclasses.npcs.NPC", key="Bottegaio", location=self.room1)
        venditore.db.negozio = [{"chiave": "pane", "nome": "pane", "descrizione": "pane", "nome_en": "bread",
                                 "descrizione_en": "bread", "prezzo": 0},
                                {"chiave": "pane", "nome": "pane", "prezzo": 2}]
        problemi = verifica()
        testi = [str(rendi(t, "it")) for _, t in problemi]
        categorie = {c for c, _ in problemi}
        self.assertEqual(categorie, {"stanza", "uscita", "png", "negozio"})
        for atteso in ("senza descrizione inglese", "senza uscita di ritorno", "senza stanza", "punti ferita 0",
                       "prezzo 0", "manca nome_en", "chiave doppia"):
            self.assertTrue(any(atteso in t for t in testi), (atteso, testi))
        with con_lingua("en"):
            righe = [str(r) for r in riepilogo(problemi)]
        self.assertIn("problems found", righe[0])

    def test_comando(self):
        ricevuti = []
        self.char1.msg = lambda text=None, *a, **k: ricevuti.append(str(text[0] if isinstance(text, tuple) else text))
        self.char1.execute_cmd("costruiscimondo/verifica")
        self.assertTrue(any("problem" in r for r in ricevuti), ricevuti)


class TestRegolePK(EvenniaTest):
    """§ 3.2: le azioni ostili volontarie passano da world.pk.aggredisci."""

    def _png(self, chiave, **attributi):
        png = create.create_object("typeclasses.npcs.NPC", key=chiave, location=self.room1)
        png.db.hp = png.db.hp_max = 100
        for k, v in attributi.items():
            png.attributes.add(k, v)
        return png

    def test_intoccabili_e_protetti(self):
        from world.pk import puo_aggredire

        mercante = self._png("Mercante", intoccabile=True)
        ok, _ = puo_aggredire(self.char1, mercante)
        self.assertFalse(ok)
        bersaglio = self._png("Ratto")
        ok, _ = puo_aggredire(self.char1, bersaglio)
        self.assertTrue(ok)

    def test_responsabile_di_un_seguace(self):
        from world.pk import responsabile

        cane = self._png("Cane", padrone=self.char1)
        self.assertEqual(responsabile(cane), self.char1)
        self.assertEqual(responsabile(self.char1), self.char1)

    def test_scollegato_non_e_un_bersaglio(self):
        from world.pk import e_scollegato, puo_aggredire

        self.assertTrue(e_scollegato(self.char2))
        ok, _ = puo_aggredire(self.char1, self.char2)
        self.assertFalse(ok)


class TestEconomia(EvenniaTest):
    def test_cambio_senza_denaro_dal_nulla(self):
        """ECO-1: EXCHANGE 0 regalava una moneta; nessun cambio rende piu'
        di quanto si da' al tasso dato, e nessun tasso arrotonda verso l'alto."""
        from world.valute import aggiungi, cambia_valuta, saldo

        self.char1.db.gold = 0  # ECO-17: un personaggio nasce con 50 oro
        ok, _ = cambia_valuta(self.char1, "dollari", "oro", 0, 0.5)
        self.assertFalse(ok)
        self.assertEqual(saldo(self.char1, "oro"), 0)
        ok, _ = cambia_valuta(self.char1, "dollari", "oro", -5, 0.5)
        self.assertFalse(ok)
        aggiungi(self.char1, "dollari", 3)
        ok, _ = cambia_valuta(self.char1, "dollari", "oro", 1, 0.5)   # mezza moneta: rifiutato
        self.assertFalse(ok)
        self.assertEqual(saldo(self.char1, "dollari"), 3)
        ok, _ = cambia_valuta(self.char1, "dollari", "oro", 3, 0.5)
        self.assertTrue(ok)
        self.assertEqual((saldo(self.char1, "dollari"), saldo(self.char1, "oro")), (0, 1))
        ok, _ = cambia_valuta(self.char1, "oro", "oro", 1, 1)
        self.assertFalse(ok)


class TestRegia(EvenniaTest):
    def test_comandi_rifiutati(self):
        from world.regia.azioni import Errore, comando

        for testo in ("py 1+1", "@py 1", "force admin = py 1", "service list", "shutdown", "reload",
                      "userpassword admin = segreta1234", "spawn {'key':'x','exec':'1'}"):
            with self.assertRaises(Errore, msg=testo):
                comando({"testo": testo})

    def test_password_oscurata(self):
        from world.regia.azioni import oscura_comando

        self.assertEqual(oscura_comando("userpassword admin = segreta"), "userpassword ***")
        self.assertNotIn("segreta", oscura_comando("@password vecchia = segreta"))
        self.assertEqual(oscura_comando("look"), "look")

    def test_regolazioni_solo_numeri_finiti(self):
        from world.regia import regolazioni
        from world.regia.azioni import Errore

        chiave = next(v["chiave"] for v in regolazioni.VOCI if v.get("tipo", "numero") in ("numero", "float", "int"))
        for valore in ("nan", "inf", "-inf", "1e999", math.nan):
            with self.assertRaises((Errore, ValueError, OverflowError), msg=repr(valore)):
                regolazioni.imposta(chiave, valore)

    def test_ogni_regolazione_ha_la_sua_costante(self):
        """Ogni regolazione della regia punta a una costante che esiste, e
        il suo valore nel codice passa i controlli di tipo e di limite
        (le costanti delle decisioni del 16 dicembre 2026 comprese)."""
        from world.regia import regolazioni

        for voce in regolazioni.VOCI:
            modulo = regolazioni._modulo(voce)
            self.assertTrue(hasattr(modulo, voce["chiave"]), voce["chiave"])
            valore = getattr(modulo, voce["chiave"])
            self.assertEqual(regolazioni.converti(voce, valore), valore, voce["chiave"])
        for chiave in ("ORO_INIZIALE", "INTERESSE_MASSIMO_GIORNALIERO", "GIORNI_INATTIVITA_SENZA_INTERESSI",
                       "ORO_MOSTRO_MIN_PER_LIVELLO", "ORO_MOSTRO_MAX_PER_LIVELLO",
                       "FAME_SETE_FERMANO_RIGENERAZIONE_HP", "LIVELLO_NEWBIE_MIN"):
            self.assertIn(chiave, regolazioni.PER_CHIAVE)

    def test_superutente_protetto(self):
        from world.regia.azioni import Errore, permesso

        self.account.is_superuser = True
        self.account.save()
        with self.assertRaises(Errore):
            permesso({"account_id": self.account.id, "livello": "Player"})
        esito = permesso({"account_id": self.account2.id, "livello": "Builder"})
        self.assertTrue(esito["ok"])


class TestTraduzioni(EvenniaTest):
    """Lo strumento di controllo delle due lingue: zero errori, zero testi
    da tradurre (strumenti/controlla_traduzioni.py)."""

    def test_nessun_testo_solo_italiano(self):
        radice = Path(__file__).resolve().parents[2]
        uscita = subprocess.run([sys.executable, str(radice / "strumenti" / "controlla_traduzioni.py")],
                                capture_output=True, text=True, cwd=radice, timeout=300)
        totale = [r for r in uscita.stdout.splitlines() if r.startswith("TOTALE")]
        self.assertTrue(totale, uscita.stdout[-500:] + uscita.stderr[-500:])
        campi = totale[-1].split()
        # le ultime tre colonne: errori, da tradurre, aiuto (prima c'e' ora
        # anche quella delle parole singole, audit del 15 dicembre 2026, LIN-9)
        self.assertEqual(campi[-3:], ["0", "0", "0"], totale[-1])
