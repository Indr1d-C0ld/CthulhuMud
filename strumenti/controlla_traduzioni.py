#!/usr/bin/env python3
"""
Controllo delle traduzioni (vedi TRADUZIONE.md).

Uso:
    python3 strumenti/controlla_traduzioni.py                  # riepilogo di tutto game/
    python3 strumenti/controlla_traduzioni.py FILE [FILE...]   # dettaglio dei file dati
    python3 strumenti/controlla_traduzioni.py --severo FILE... # esce con 1 se resta qualcosa
    python3 strumenti/controlla_traduzioni.py --soglia 1 FILE  # segnala anche le parole singole

Cosa segnala, per ogni file:

  ERRORE      T() scritto male: con una f-string dentro, con un solo
              argomento senza "# non tradurre", con segnaposto {x}, %s o
              codici colore |x diversi fra italiano e inglese; un T()
              salvato in un attributo (obj.db.x = T(...)).
  DA TRADURRE una stringa o f-string con almeno due parole fuori da T()
              e fuori dalle docstring: probabilmente un testo per il
              giocatore. Se non lo e' (nome di un attributo, percorso,
              stringa di lock, messaggio solo per il log del server),
              si marca la riga con il commento "# non tradurre".
  AIUTO       un comando (classe con `key = ...` e docstring) senza
              l'attributo di classe `help_en`.
  DUBBIO      differenze sospette ma non sempre sbagliate (lunghezza
              molto diversa, inglese uguale all'italiano, due o piu' {}
              posizionali, un .key/.name di un oggetto del mondo passato a
              T(...).format(): meglio N(obj)).
  SINGOLE     (solo nel riepilogo, colonna a parte) le stringhe di una
              parola sola fuori da T(): di solito nomi tecnici, ma qualche
              "Nessuno" o "niente" visibile al giocatore si nasconde qui.
              Il dettaglio con --soglia 1.

Un file e' tradotto quando ERRORE, DA TRADURRE e AIUTO sono a zero.

Audit del 15 dicembre 2026 (LIN-9): lo strumento aveva punti ciechi. Ora
riconosce TN() come T(); segnala come ERRORE un T()/N()/T().format()
salvato anche dentro una collezione di un attributo (append, insert,
update, d[k] = ..., attributes.add(k, T(...))); i predefiniti di get() e
getattr() non sono piu' ignorati; e conta le parole singole. Restano fuori
i file non Python (template HTML, PDF del Codex, locale/).
"""

import ast
import os
import re
import string
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GIOCO = os.path.join(RADICE, "game")

PAROLA = re.compile(r"[A-Za-zÀ-ÿ']{2,}")
COLORE = re.compile(r"\|(?:[rgbcmywxRGBCMYWXnhHu*^_/]|[0-5]{3}|\[[rgbcmywxRGBCMYWX0-5]+|#[0-9a-fA-F]{6})")
PERCENTO = re.compile(r"%(?:\([a-z_]+\))?[-+ #0]*\d*(?:\.\d+)?[sdifrx%]")
MARCA = "non tradurre"

# chiamate il cui contenuto non arriva al giocatore
CHIAMATE_IGNORATE = {
    "log_info", "log_warn", "log_err", "log_trace", "log_dep", "log_sec", "log_file",
    "info", "warning", "warn", "error", "debug", "exception", "critical",
    "getLogger", "add", "has", "remove", "search_tag", "get_by_attribute",
    "get_by_tag", "filter", "exclude", "import_module", "setattr", "hasattr",
    "startswith", "endswith", "split", "rsplit", "strip", "replace", "join_path",
    "create_script", "create_object", "spawn", "path", "compile", "match", "sub",
    "search", "fullmatch", "findall", "finditer", "re", "locks", "check_lockstring",
}


SOGLIA = [2]  # parole minime perche' una stringa sia segnalata (--soglia N)

# get(chiave, predefinito) e getattr(obj, nome, predefinito): la chiave e il
# nome sono tecnici, il predefinito puo' arrivare al giocatore (LIN-9).
CHIAMATE_CON_PREDEFINITO = {"get": 1, "getattr": 2}

# metodi che mettono un valore dentro una collezione (LIN-9)
METODI_COLLEZIONE = {"append", "insert", "extend", "update", "add", "setdefault", "appendleft"}

# nomi di variabile che di solito sono giocatori o account: per loro .key
# e .name vanno bene anche in inglese (non hanno un nome inglese)
NOMI_GIOCATORI = re.compile(r"(caller|account|giocatore|personaggio|pg|char|player|chi|attore|mittente|"
                            r"destinatario|membro|uccisore|vittima|target|self\.caller|session)", re.I)


def parole(s):
    return len(PAROLA.findall(s))


def abbastanza(s):
    return parole(s) >= SOGLIA[0]


def segnaposti(s):
    nomi = []
    try:
        for _testo, campo, _spec, _conv in string.Formatter().parse(s):
            if campo is not None:
                nomi.append(campo)
    except ValueError:
        return None
    return sorted(nomi)


def letterale(nodo):
    """Il valore di una stringa letterale (anche concatenata con + o
    implicitamente), oppure None se non e' una stringa letterale."""
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str):
        return nodo.value
    if isinstance(nodo, ast.BinOp) and isinstance(nodo.op, ast.Add):
        a, b = letterale(nodo.left), letterale(nodo.right)
        if a is not None and b is not None:
            return a + b
    return None


def contiene_fstring(nodo):
    return any(isinstance(n, ast.JoinedStr) for n in ast.walk(nodo))


class Analisi(ast.NodeVisitor):
    def __init__(self, sorgente, nome):
        self.righe = sorgente.splitlines()
        self.nome = nome
        self.errori = []
        self.da_tradurre = []
        self.aiuti = []
        self.dubbi = []
        self.coperti = set()   # id dei nodi dentro T() o da ignorare
        self.docstring = set()
        self.T = 0
        self.singole = 0

    def marcata(self, nodo):
        fine = getattr(nodo, "end_lineno", nodo.lineno)
        for n in range(nodo.lineno - 1, min(fine, len(self.righe))):
            if MARCA in self.righe[n]:
                return True
        # la marca puo' stare anche sulla riga della chiamata che contiene il letterale
        return False

    def copri(self, nodo):
        for n in ast.walk(nodo):
            self.coperti.add(id(n))

    # -- docstring
    def _docstring(self, nodo):
        corpo = getattr(nodo, "body", None)
        if corpo and isinstance(corpo[0], ast.Expr) and isinstance(corpo[0].value, ast.Constant) \
                and isinstance(corpo[0].value.value, str):
            self.docstring.add(id(corpo[0].value))
            return corpo[0].value.value
        return None

    def visit_Module(self, nodo):
        self._docstring(nodo)
        self.generic_visit(nodo)

    def visit_FunctionDef(self, nodo):
        self._docstring(nodo)
        self.generic_visit(nodo)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, nodo):
        doc = self._docstring(nodo)
        attributi = {}
        for voce in nodo.body:
            if isinstance(voce, ast.Assign):
                for bersaglio in voce.targets:
                    if isinstance(bersaglio, ast.Name):
                        attributi[bersaglio.id] = voce
        if "key" in attributi and doc and "help_en" not in attributi:
            basi = " ".join(ast.unparse(b) for b in nodo.bases)
            if ("Command" in basi or "Cmd" in basi or "Mux" in basi) and "CmdSet" not in basi:
                if not self.marcata(nodo) and MARCA not in self.righe[nodo.lineno - 1]:
                    self.aiuti.append((nodo.lineno, nodo.name))
        if "help_en" in attributi:
            # l'aiuto inglese e' una "docstring": non va segnalato
            v = attributi["help_en"].value
            self.copri(v)
            # le stringhe d'aiuto del comando vanno lasciate stare
        for nomeattr in ("key", "aliases", "locks", "help_category", "arg_regex", "switch_options",
                         "account_caller", "help_en"):
            if nomeattr in attributi and nomeattr != "help_category":
                self.copri(attributi[nomeattr].value)
        self.generic_visit(nodo)

    # -- T()
    def visit_Call(self, nodo):
        nome = None
        if isinstance(nodo.func, ast.Name):
            nome = nodo.func.id
        elif isinstance(nodo.func, ast.Attribute):
            nome = nodo.func.attr
        if nome == "T":
            self.T += 1
            self._controlla_T(nodo)
            self.copri(nodo)
        elif nome == "TN":
            self.T += 1
            self._controlla_TN(nodo)
            self.copri(nodo)
        elif nome in CHIAMATE_CON_PREDEFINITO:
            # coperti la chiave e il nome; il predefinito si controlla
            indice = CHIAMATE_CON_PREDEFINITO[nome]
            self.copri(nodo.func)
            for i, arg in enumerate(nodo.args):
                if i != indice:
                    self.copri(arg)
        elif nome in CHIAMATE_IGNORATE:
            self.copri(nodo)
        elif nome == "print":
            # le stampe dei costruttori vanno al terminale di chi lancia
            # COSTRUISCIMONDO (lo staff), che le legge in italiano
            self.copri(nodo)
        if nome in METODI_COLLEZIONE and isinstance(nodo.func, ast.Attribute):
            dove = ast.unparse(nodo.func.value)
            if (".db." in dove or dove.startswith("db.") or dove.endswith(".db") or ".attributes" in dove) \
                    and any(self._e_bilingue(a) for a in nodo.args):
                self.errori.append((nodo.lineno, "T() salvato dentro un attributo: usare imposta_bilingue()"))
        if nome == "format" and isinstance(nodo.func, ast.Attribute) and self._e_bilingue(nodo.func.value):
            for kw in nodo.keywords:
                v = kw.value
                if isinstance(v, ast.Attribute) and v.attr in ("key", "name", "db_key"):
                    oggetto = ast.unparse(v.value)
                    if not NOMI_GIOCATORI.search(oggetto):
                        self.dubbi.append((nodo.lineno, f"{oggetto}.{v.attr} in T().format(): "
                                                        "per un oggetto del mondo usare N()"))
        self.generic_visit(nodo)

    @staticmethod
    def _e_bilingue(nodo):
        """T(...), TN(...), N(...) o T(...).format(...)/altri metodi di un T."""
        while isinstance(nodo, ast.Call):
            f = nodo.func
            if isinstance(f, ast.Name) and f.id in ("T", "TN", "N"):
                return True
            if isinstance(f, ast.Attribute):
                nodo = f.value
                continue
            return False
        return False

    def _controlla_TN(self, nodo):
        if contiene_fstring(nodo):
            self.errori.append((nodo.lineno, "f-string dentro TN(): usare TN(...).format(...)"))
            return
        if len(nodo.args) != 5:
            self.errori.append((nodo.lineno, "TN() vuole cinque argomenti: n, italiano (1), italiano (molti), "
                                             "inglese (1), inglese (molti)"))
            return
        it1, itn, en1, enn = (letterale(a) for a in nodo.args[1:])
        for it, en in ((it1, en1), (itn, enn)):
            if it is not None and en is not None and segnaposti(it) != segnaposti(en):
                self.errori.append((nodo.lineno, f"segnaposto diversi: {segnaposti(it)} / {segnaposti(en)}"))

    def _controlla_T(self, nodo):
        riga = nodo.lineno
        if contiene_fstring(nodo):
            self.errori.append((riga, "f-string dentro T(): usare T(...).format(...)"))
            return
        if len(nodo.args) == 1 and not nodo.keywords:
            if not self.marcata(nodo):
                self.errori.append((riga, "T() senza inglese (aggiungere l'inglese o '# non tradurre')"))
            return
        if len(nodo.args) != 2:
            self.errori.append((riga, "T() vuole due argomenti: italiano e inglese"))
            return
        it, en = letterale(nodo.args[0]), letterale(nodo.args[1])
        if it is None or en is None:
            # argomenti calcolati (variabili): si controllano a mano
            return
        if segnaposti(it) != segnaposti(en):
            self.errori.append((riga, f"segnaposto diversi: {segnaposti(it)} / {segnaposti(en)}"))
        elif (segnaposti(it) or []).count("") >= 2:
            self.dubbi.append((riga, "due o piu' {} posizionali: un riordino dell'inglese li scambierebbe, "
                                     "meglio {nome}"))
        if sorted(PERCENTO.findall(it)) != sorted(PERCENTO.findall(en)):
            self.errori.append((riga, "segnaposto % diversi fra italiano e inglese"))
        ci, ce = COLORE.findall(it), COLORE.findall(en)
        if sorted(ci) != sorted(ce):
            self.dubbi.append((riga, f"codici colore diversi: {''.join(sorted(ci))} / {''.join(sorted(ce))}"))
        if it.count("\n") != en.count("\n") and abs(it.count("\n") - en.count("\n")) > 1:
            self.dubbi.append((riga, "numero di righe molto diverso"))
        if it.strip() and it == en and parole(it) >= 2:
            self.dubbi.append((riga, "inglese identico all'italiano"))

    # -- salvataggi
    def visit_Assign(self, nodo):
        for bersaglio in nodo.targets:
            testo = ast.unparse(bersaglio)
            # obj.db.x = T(...), ma anche obj.db.x = T(...).format(...) e
            # obj.db.diz[k] = T(...) (LIN-9)
            if (".db." in testo or testo.startswith("db.")) and self._e_bilingue(nodo.value):
                self.errori.append((nodo.lineno, "T() salvato in un attributo: usare imposta_bilingue()"))
        self.generic_visit(nodo)

    # -- testi rimasti fuori
    def visit_Constant(self, nodo):
        if isinstance(nodo.value, str) and id(nodo) not in self.coperti and id(nodo) not in self.docstring:
            s = nodo.value
            if abbastanza(s) and not self._tecnica(s) and not self.marcata(nodo):
                self.da_tradurre.append((nodo.lineno, s.strip().replace("\n", " ")[:70]))
            elif parole(s) == 1 and not self._tecnica(s) and not self.marcata(nodo):
                self.singole += 1

    def visit_JoinedStr(self, nodo):
        if id(nodo) not in self.coperti:
            pezzi = "".join(v.value for v in nodo.values if isinstance(v, ast.Constant) and isinstance(v.value, str))
            if abbastanza(pezzi) and not self._tecnica(pezzi) and not self.marcata(nodo):
                self.da_tradurre.append((nodo.lineno, "f\"" + pezzi.strip().replace("\n", " ")[:68]))
        # le parti costanti di una f-string non vanno contate due volte
        self.copri(nodo)

    @staticmethod
    def _tecnica(s):
        t = s.strip()
        if not t:
            return True
        # percorsi, typeclass, nomi di attributo, lock, regex
        if re.fullmatch(r"[\w./:\-]+", t):
            return True
        if re.fullmatch(r"[\w]+\s*[:;(].*\)", t) and ":" in t and "(" in t and " " not in t.split(":")[0]:
            return True  # stringhe di lock "cmd:perm(Builder)"
        return False


def analizza(percorso):
    sorgente = open(percorso, encoding="utf-8").read()
    albero = ast.parse(sorgente, percorso)
    a = Analisi(sorgente, percorso)
    a.visit(albero)
    return a


def file_del_gioco():
    for d, _, fs in os.walk(GIOCO):
        # i test non mandano testi ai giocatori (game/tests/, audit del 15 dicembre 2026)
        if "__pycache__" in d or "migrations" in d or os.path.relpath(d, GIOCO).split(os.sep)[0] == "tests":
            continue
        for f in sorted(fs):
            if f.endswith(".py") and f != "secret_settings.py":  # segreti: mai letti né stampati
                yield os.path.join(d, f)


def main(argv):
    severo = "--severo" in argv
    argv = [a for a in argv if a != "--severo"]
    if "--soglia" in argv:
        i = argv.index("--soglia")
        SOGLIA[0] = int(argv[i + 1])
        del argv[i:i + 2]
    if argv:
        totale = 0
        for percorso in argv:
            a = analizza(percorso)
            rel = os.path.relpath(os.path.abspath(percorso), RADICE)
            print(f"== {rel}: T()={a.T} errori={len(a.errori)} da_tradurre={len(a.da_tradurre)} "
                  f"aiuto={len(a.aiuti)} dubbi={len(a.dubbi)}")
            for riga, testo in a.errori:
                print(f"  ERRORE      {riga}: {testo}")
            for riga, nome in a.aiuti:
                print(f"  AIUTO       {riga}: {nome} senza help_en")
            for riga, testo in a.da_tradurre:
                print(f"  DA TRADURRE {riga}: {testo}")
            for riga, testo in a.dubbi:
                print(f"  DUBBIO      {riga}: {testo}")
            totale += len(a.errori) + len(a.da_tradurre) + len(a.aiuti)
        return 1 if (severo and totale) else 0
    righe = []
    somma = [0, 0, 0, 0, 0]
    for percorso in file_del_gioco():
        a = analizza(percorso)
        # le parole singole stanno in una colonna a parte, PRIMA delle tre
        # che decidono se un file e' tradotto (le ultime tre restano
        # errori, da tradurre, aiuto)
        valori = [a.T, a.singole, len(a.errori), len(a.da_tradurre), len(a.aiuti)]
        somma = [x + y for x, y in zip(somma, valori)]
        righe.append((os.path.relpath(percorso, RADICE), *valori))
    print(f"{'file':55} {'T()':>6} {'singole':>8} {'errori':>7} {'da trad.':>9} {'aiuto':>6}")
    for r in sorted(righe, key=lambda r: -(r[3] + r[4] + r[5])):
        if r[3] + r[4] + r[5] or "-v" in sys.argv:
            print(f"{r[0]:55} {r[1]:>6} {r[2]:>8} {r[3]:>7} {r[4]:>9} {r[5]:>6}")
    print(f"{'TOTALE':55} {somma[0]:>6} {somma[1]:>8} {somma[2]:>7} {somma[3]:>9} {somma[4]:>6}")
    return 1 if (severo and (somma[2] + somma[3] + somma[4])) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
