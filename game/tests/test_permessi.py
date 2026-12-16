"""La matrice dei permessi dei comandi (audit del 15 dicembre 2026, ACC-19).

Per ogni comando dei cmdset del personaggio e dell'account si guarda quali
ruoli possono usarlo, e si confronta con la tabella versionata
tests/permessi_attesi.json. Un lock cambiato, o un comando nuovo senza
lock, fa fallire il test: se il cambiamento e' voluto si rigenera la
tabella con

    CTHULHU_AGGIORNA_PERMESSI=1 evennia test --settings settings.py tests.test_permessi

e si guarda il diff prima del commit. Seguono i test mirati sui difetti
gravi dell'audit (ACC-1, ACC-2), che non stanno nei lock ma dentro i
comandi."""

import json
import os
from pathlib import Path

from evennia.utils import create
from evennia.utils.test_resources import EvenniaTest

RUOLI = ("Player", "Helper", "Builder", "Admin", "Developer")
TABELLA = Path(__file__).with_name("permessi_attesi.json")

# Comandi che un giocatore non deve mai poter usare, qualunque cosa dica
# la tabella: la tabella si rigenera, questo elenco no.
MAI_AI_GIOCATORI = {
    "@py", "perm", "ban", "unban", "@spawn", "force", "userpassword", "costruiscimondo", "batchcode",
    "batchcommands", "@shutdown", "@reload", "@reset", "wizlock", "slay", "advance", "@lock", "@set",
    "@tunnel", "@dig", "@destroy", "@typeclass", "@service", "@tasks", "@server", "@wipe", "@create",
    "@teleport", "freeze", "boot", "emit", "wall", "restore", "permapk", "incarnate", "switch", "goto",
    "@open", "@link", "@name", "@desc", "@examine", "@scripts", "sethelp", "remort", "subrace",
}
# (lock e reload senza chiocciola sono comandi di gioco: porte e armi da fuoco)


class TestMatriceDeiPermessi(EvenniaTest):
    def _soggetti(self):
        stanza = self.room1
        soggetti = {}
        for ruolo in RUOLI:
            account = create.create_account(f"prova{ruolo.lower()}", None, "Pr0va-lunga-e-sicura",
                                            typeclass="typeclasses.accounts.Account", permissions=[ruolo])
            account.permissions.clear()
            account.permissions.add(ruolo)
            personaggio = create.create_object("typeclasses.characters.Character", key=f"Pg{ruolo}",
                                               location=stanza, home=stanza)
            personaggio.db_account = account
            personaggio.save()
            soggetti[ruolo] = (account, personaggio)
        return soggetti

    def _matrice(self):
        from commands.default_cmdsets import AccountCmdSet, CharacterCmdSet

        soggetti = self._soggetti()
        matrice = {}
        for nome_cmdset, classe, indice in (("personaggio", CharacterCmdSet, 1), ("account", AccountCmdSet, 0)):
            cmdset = classe()
            cmdset.at_cmdset_creation()
            for cmd in sorted(cmdset.commands, key=lambda c: c.key):
                chiave = f"{nome_cmdset}:{cmd.key}"
                matrice[chiave] = [r for r in RUOLI if cmd.access(soggetti[r][indice], "cmd")]
        return matrice

    def test_matrice(self):
        matrice = self._matrice()
        if os.environ.get("CTHULHU_AGGIORNA_PERMESSI"):
            TABELLA.write_text(json.dumps(matrice, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
        attesa = json.loads(TABELLA.read_text())
        nuovi = sorted(set(matrice) - set(attesa))
        spariti = sorted(set(attesa) - set(matrice))
        cambiati = {k: (attesa[k], matrice[k]) for k in set(matrice) & set(attesa) if attesa[k] != matrice[k]}
        self.assertEqual((nuovi, spariti, cambiati), ([], [], {}),
                         "la matrice dei permessi e' cambiata: se e' voluto, rigenerala (vedi il docstring)")

    def test_gerarchia_monotona(self):
        """Chi sta piu' in alto puo' tutto quello che puo' chi sta sotto."""
        for chiave, ruoli in self._matrice().items():
            if ruoli:
                primo = RUOLI.index(ruoli[0])
                self.assertEqual(ruoli, list(RUOLI[primo:]), chiave)

    def test_comandi_di_staff_mai_ai_giocatori(self):
        concessi = {k.split(":", 1)[1] for k, r in self._matrice().items() if "Player" in r}
        self.assertEqual(concessi & MAI_AI_GIOCATORI, set())


class TestGerarchiaDelloStaff(EvenniaTest):
    """ACC-1, ACC-2: FORCE e USERPASSWORD solo verso il basso."""

    def _account(self, nome, ruolo):
        account = create.create_account(nome, None, "Pr0va-lunga-e-sicura", typeclass="typeclasses.accounts.Account")
        account.permissions.clear()
        account.permissions.add(ruolo)
        return account

    def test_supera(self):
        from commands.cthulhu_admin import grado, supera

        builder, admin, dev = (self._account(n, r) for n, r in
                               (("pbuilder", "Builder"), ("padmin", "Admin"), ("pdev", "Developer")))
        self.assertLess(grado(builder), grado(admin))
        self.assertTrue(supera(admin, builder))
        self.assertFalse(supera(builder, admin))
        self.assertFalse(supera(admin, admin))
        self.assertFalse(supera(admin, dev))
        superutente = self._account("psuper", "Player")
        superutente.is_superuser = True
        self.assertTrue(supera(superutente, dev))
        self.assertFalse(supera(dev, superutente))

    def test_spawn_con_chiavi_riservate(self):
        from commands.cthulhu_building_advanced import CmdSpawn

        builder = self._account("sbuilder", "Builder")
        pg = create.create_object("typeclasses.characters.Character", key="Costruttrice", location=self.room1)
        pg.db_account = builder
        pg.save()
        ricevuti = []
        pg.msg = lambda text=None, *a, **k: ricevuti.append(str(text[0] if isinstance(text, tuple) else text))
        cmd = CmdSpawn()
        cmd.caller = pg
        cmd.session = None
        for prototipo in ({"key": "golem", "permissions": ["Developer"]},
                          {"key": "golem", "exec": "1"},
                          {"key": "golem", "locks": "puppet:all()"}):
            self.assertTrue(cmd._chiavi_riservate(prototipo), prototipo)
        self.assertFalse(cmd._chiavi_riservate({"key": "sasso", "desc": "un sasso"}))
