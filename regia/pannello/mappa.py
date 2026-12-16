"""La mappa del mondo per il pannello di regia di CthulhuMUD (parte C).

Due cose:

* ``calcola_layout(mondo)``: dai dati statici di ``/mondo`` (formato di
  ``regia/tests/dati/mondo.json``) calcola una disposizione a griglia per
  area, deterministica, senza sovrapposizioni e veloce.
* ``registra_rotte(app, chiama_api)``: le rotte aiohttp ``GET /api/mappa``
  (il layout, in cache finché ``/mondo`` non cambia) e ``GET /api/posizioni``
  (i dati vivi di ``/posizioni``, passati così come sono).

Solo libreria standard (aiohttp si importa dentro ``registra_rotte``).

Le aree della mappa
-------------------
Le aree della mappa nascono dai tag d'area delle stanze, con due ritocchi
perché la mappa abbia senso a colpo d'occhio:

* le aree che condividono il nome prima di " - " si fondono in una sola
  ("Arkham - Vie", "Arkham - Luoghi", "Arkham - Edifici" diventano
  "Arkham": le vie con i loro edifici);
* le stanze dell'area dei luoghi di partenza (``start_room``) e quelle senza
  area si sciolgono nell'area a cui sono collegate (la Fontana del Tempio
  di Ulthar va a Ulthar, la Sala Comune della Miskatonic va ad Arkham). Ogni
  stanza conserva il tag d'origine in ``area_tag`` e ``partenza: true`` se
  è un luogo di partenza. Le stanze isolate senza area (il Limbo) finiscono
  in un'area "Fuori dal mondo".

L'algoritmo
-----------
Per ogni area:

1. le stanze si dividono in *grappoli* (componenti connesse dalle uscite
   interne all'area);
2. in ogni grappolo lo *scheletro* (le stanze legate da uscite direzione e
   su/giù) si dispone con una visita in ampiezza dalla stanza con più
   direzioni: ogni direzione è un passo di griglia, su e giù cambiano piano
   (z). Se la cella è già presa si apre una colonna o una riga intera
   (spostando tutte le stanze oltre il taglio): le direzioni restano
   rispettate perché lo spostamento è monotono;
3. se il grappolo ha stanze raggiunte da uscite con nome (edifici, ambienti
   interni), lo scheletro si dilata (passo 2 o 3) e quelle stanze si
   dispongono come *satelliti* nelle celle libere più vicine alla stanza da
   cui si entra, preferendo le celle più vicine a lei che a ogni altra
   stanza dello scheletro e scartando le celle attraversate da un
   collegamento; quando non c'è posto si apre una colonna o una riga
   accanto alla stanza;
4. i grappoli di un'area si affiancano a scaffale, dal più grande.

Il risultato (vedi ``calcola_layout``) segue il contratto di
``regia/PROGETTO.md`` con qualche campo in più per il disegno.
"""

from __future__ import annotations

import asyncio
import json
import math
import time
import unicodedata
from collections import deque
from pathlib import Path

__all__ = ["calcola_layout", "controlla", "registra_rotte", "firma_mondo"]

# --------------------------------------------------------------------------
# Direzioni

_VETTORI = {
    "nord": (0, -1, 0), "sud": (0, 1, 0), "est": (1, 0, 0), "ovest": (-1, 0, 0),
    "nordest": (1, -1, 0), "nordovest": (-1, -1, 0),
    "sudest": (1, 1, 0), "sudovest": (-1, 1, 0),
    "su": (0, 0, 1), "giu": (0, 0, -1),
    "north": (0, -1, 0), "south": (0, 1, 0), "east": (1, 0, 0), "west": (-1, 0, 0),
    "northeast": (1, -1, 0), "northwest": (-1, -1, 0),
    "southeast": (1, 1, 0), "southwest": (-1, 1, 0),
    "up": (0, 0, 1), "down": (0, 0, -1),
}
# Ordine fisso in cui si seguono le uscite (determinismo e forma più regolare).
_ORDINE_DIR = {v: i for i, v in enumerate([
    (0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0),
    (1, -1, 0), (1, 1, 0), (-1, 1, 0), (-1, -1, 0),
    (0, 0, 1), (0, 0, -1),
])}
_FUORI = {"fuori", "esci", "out", "outside", "exit"}

_CONTINENTI = [
    ("veglia", "Il mondo della veglia", "The Waking World"),
    ("oltre", "Oltre l'umano", "Beyond the Human"),
    ("sogno", "Le Terre del Sogno", "The Dreamlands"),
]
_PAROLE_SOGNO = ("dream", "ulthar", "zoog", "celephais", "kadath", "sogno",
                 "dylath", "nir", "hatheg")
_PAROLE_OLTRE = ("alien", "alieno", "yuggoth", "yith", "mi-go", "migo",
                 "non umane", "non-human", "limbo", "senza_area")


def _norm(testo) -> str:
    """Minuscole, senza accenti né spazi ai lati."""
    if not testo:
        return ""
    t = unicodedata.normalize("NFKD", str(testo))
    t = "".join(c for c in t if not unicodedata.combining(c))
    return t.strip().lower()


def _vettore(uscita) -> tuple | None:
    """Il vettore (dx, dy, dz) di un'uscita direzione, o None se è un nome."""
    for chiave in ("nome", "nome_en"):
        v = _VETTORI.get(_norm(uscita.get(chiave)))
        if v:
            return v
    return None


def _e_fuori(uscita) -> bool:
    return _norm(uscita.get("nome")) in _FUORI or _norm(uscita.get("nome_en")) in _FUORI


# --------------------------------------------------------------------------
# Aree della mappa


def _prefisso(nome: str) -> str:
    return nome.split(" - ")[0].strip() if nome and " - " in nome else (nome or "")


def _id_fuso(ids: list[str]) -> str:
    if len(ids) == 1:
        return ids[0]
    comune = ids[0]
    for i in ids[1:]:
        n = 0
        while n < min(len(comune), len(i)) and comune[n] == i[n]:
            n += 1
        comune = comune[:n]
    comune = comune.rstrip("_- ")
    return comune or ids[0]


def _e_partenza(area: dict) -> bool:
    return "start" in _norm(area.get("id")) or "partenza" in _norm(area.get("nome"))


def _continente(tags: list[str], nomi: list[str]) -> str:
    testo = " ".join(_norm(t) for t in tags + nomi)
    if any(p in testo for p in _PAROLE_SOGNO):
        return "sogno"
    if any(p in testo for p in _PAROLE_OLTRE):
        return "oltre"
    return "veglia"


def _aree_mappa(mondo: dict, stanze: dict, vicini: dict):
    """Restituisce (aree, area_di): le aree della mappa e stanza -> area."""
    aree_tag = list(mondo.get("aree") or [])
    noti = {a["id"] for a in aree_tag}
    # Aree che compaiono solo nelle stanze: in coda, nell'ordine degli id.
    for t in sorted({s.get("area") for s in stanze.values()
                     if s.get("area") and s.get("area") not in noti}):
        aree_tag.append({"id": t, "nome": t, "nome_en": t})
        noti.add(t)

    gruppi: list[dict] = []
    per_chiave: dict[str, dict] = {}
    tag_a_gruppo: dict[str, dict] = {}
    partenze: dict[str, dict] = {}
    for a in aree_tag:
        if _e_partenza(a):
            partenze[a["id"]] = a
            continue
        chiave = _norm(_prefisso(a.get("nome") or a["id"]))
        g = per_chiave.get(chiave)
        if g is None:
            g = {"tag": [], "nomi": [], "nome": _prefisso(a.get("nome") or a["id"]),
                 "nome_en": _prefisso(a.get("nome_en") or a.get("nome") or a["id"])}
            per_chiave[chiave] = g
            gruppi.append(g)
        g["tag"].append(a["id"])
        g["nomi"].append(a.get("nome") or "")
        tag_a_gruppo[a["id"]] = g
    for g in gruppi:
        g["id"] = _id_fuso(g["tag"])
        if len(g["tag"]) == 1:
            orig = next(a for a in aree_tag if a["id"] == g["tag"][0])
            g["nome"] = orig.get("nome") or g["id"]
            g["nome_en"] = orig.get("nome_en") or g["nome"]

    area_di: dict[int, dict] = {}
    pendenti = []
    for rid in sorted(stanze):
        g = tag_a_gruppo.get(stanze[rid].get("area"))
        if g is not None:
            area_di[rid] = g
        else:
            pendenti.append(rid)

    # Le stanze di partenza e senza area si sciolgono nell'area più collegata,
    # a giri successivi (ogni giro vede solo le assegnazioni del giro prima).
    ordine_g = {id(g): i for i, g in enumerate(gruppi)}
    while pendenti:
        nuove = {}
        for rid in pendenti:
            conta: dict[int, int] = {}
            for v in vicini.get(rid, ()):
                g = area_di.get(v)
                if g is not None:
                    conta[id(g)] = conta.get(id(g), 0) + 1
            if conta:
                gid = min(conta, key=lambda k: (-conta[k], ordine_g[k]))
                nuove[rid] = next(g for g in gruppi if id(g) == gid)
        if not nuove:
            break
        area_di.update(nuove)
        pendenti = [r for r in pendenti if r not in nuove]

    # Quel che resta: isolato. Area di partenza propria o "Fuori dal mondo".
    for rid in pendenti:
        tag = stanze[rid].get("area")
        if tag in partenze:
            a = partenze[tag]
            chiave = "\x00" + tag
            g = per_chiave.get(chiave)
            if g is None:
                g = {"id": tag, "tag": [tag], "nomi": [a.get("nome") or tag],
                     "nome": a.get("nome") or tag,
                     "nome_en": a.get("nome_en") or a.get("nome") or tag}
                per_chiave[chiave] = g
                gruppi.append(g)
        else:
            g = per_chiave.get("\x00senza")
            if g is None:
                g = {"id": "senza_area", "tag": [], "nomi": [],
                     "nome": "Fuori dal mondo", "nome_en": "Outside the World"}
                per_chiave["\x00senza"] = g
                gruppi.append(g)
        area_di[rid] = g

    usati = {id(g) for g in area_di.values()}
    gruppi = [g for g in gruppi if id(g) in usati]
    for g in gruppi:
        g["continente"] = _continente(g["tag"] or [g["id"]], g["nomi"] + [g["nome"]])
    return gruppi, area_di


# --------------------------------------------------------------------------
# Tipi di stanza


def _tipi(stanze: dict, uscite_int: dict, entranti: dict) -> dict:
    """'via' (all'aperto), 'edificio' (vi si entra da fuori), 'stanza' (interni)."""
    # Componenti per uscite direzione piane, dentro l'area.
    comp: dict[int, int] = {}
    for rid in sorted(stanze):
        if rid in comp:
            continue
        comp[rid] = rid
        coda = [rid]
        while coda:
            r = coda.pop()
            for u, t, v in uscite_int.get(r, ()):
                if v and v[2] == 0 and t not in comp:
                    comp[t] = rid
                    coda.append(t)
            for u, t, v in entranti.get(r, ()):
                if v and v[2] == 0 and t not in comp:
                    comp[t] = rid
                    coda.append(t)
    dimensione: dict[int, int] = {}
    for r, c in comp.items():
        dimensione[c] = dimensione.get(c, 0) + 1
    ha_fuori = {r for r in stanze for u in stanze[r].get("uscite") or () if _e_fuori(u)}
    comp_interne = {comp[r] for r in ha_fuori}
    meta_fuori = {u.get("verso") for r in stanze for u in stanze[r].get("uscite") or ()
                  if _e_fuori(u)}
    tipi = {}
    for r in stanze:
        c = comp[r]
        if dimensione[c] > 1 and c in comp_interne:
            tipi[r] = "stanza"
        elif r in ha_fuori:
            tipi[r] = "edificio"
        elif dimensione[c] > 1 or r in meta_fuori:
            tipi[r] = "via"
        else:
            tipi[r] = "stanza"
    return tipi


def _rovescia(uscite_int: dict) -> dict:
    """Uscite entranti, rovesciate: stanza -> [(uscita, sorgente, vettore opposto)]."""
    tab: dict[int, list] = {}
    for s in sorted(uscite_int):
        for u, t, v in uscite_int[s]:
            vv = (-v[0], -v[1], -v[2]) if v else None
            tab.setdefault(t, []).append((u, s, vv))
    return tab


# --------------------------------------------------------------------------
# Griglia


class _Griglia:
    def __init__(self):
        self.pos: dict[int, tuple] = {}
        self.cella: dict[tuple, int] = {}
        self.ordine: list[int] = []

    def metti(self, rid, x, y, z):
        self.pos[rid] = (x, y, z)
        self.cella[(x, y, z)] = rid
        self.ordine.append(rid)

    def apri(self, asse: int, soglia: int, verso: int, quanto: int = 1):
        """Sposta di `quanto` (nel verso dato) tutte le stanze con coordinata
        >= soglia (verso +1) o <= soglia (verso -1) sull'asse dato."""
        nuove = {}
        for rid, p in self.pos.items():
            c = p[asse]
            if (verso > 0 and c >= soglia) or (verso < 0 and c <= soglia):
                p = list(p)
                p[asse] += verso * quanto
                p = tuple(p)
            nuove[rid] = p
        self.pos = nuove
        self.cella = {p: r for r, p in nuove.items()}

    def dilata(self, k: int):
        self.pos = {r: (p[0] * k, p[1] * k, p[2]) for r, p in self.pos.items()}
        self.cella = {p: r for r, p in self.pos.items()}


def _celle_attraversate(a, b, celle_candidate=None):
    """Celle (x, y) il cui riquadro è toccato dal segmento a-b (estremi esclusi)."""
    (x1, y1), (x2, y2) = a, b
    dx, dy = x2 - x1, y2 - y1
    lung = max(abs(dx), abs(dy))
    if lung <= 1 and abs(dx) + abs(dy) <= 1:
        return set()
    passi = int(max(abs(dx), abs(dy)) * 12) + 1
    fuori = set()
    for i in range(1, passi):
        t = i / passi
        px, py = x1 + dx * t, y1 + dy * t
        for cx in (math.floor(px), math.ceil(px)):
            for cy in (math.floor(py), math.ceil(py)):
                if (cx, cy) in ((x1, y1), (x2, y2)):
                    continue
                if abs(px - cx) < 0.46 and abs(py - cy) < 0.34:
                    fuori.add((cx, cy))
    return fuori


def _scheletro(g: _Griglia, membri: set, radice: int, archi: dict, origine=(0, 0, 0)):
    """Dispone le stanze legate da direzioni (e su/giù) a partire da `radice`."""
    g.metti(radice, *origine)
    coda = deque([radice])
    while coda:
        r = coda.popleft()
        for v, t in archi.get(r, ()):
            if t in g.pos or t not in membri:
                continue
            x, y, z = g.pos[r]
            d = (x + v[0], y + v[1], z + v[2])
            if d in g.cella:
                if v[2]:
                    g.apri(2, d[2], v[2])
                else:
                    if v[0]:
                        g.apri(0, d[0], v[0])
                    if v[1]:
                        g.apri(1, d[1], v[1])
                x, y, z = g.pos[r]
                d = (x + v[0], y + v[1], z + v[2])
            g.metti(t, *d)
            coda.append(t)


class _Insiemi:
    """Union-find deterministico (il rappresentante è l'id più piccolo)."""

    def __init__(self, elementi):
        self.p = {e: e for e in elementi}

    def trova(self, a):
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def unisci(self, a, b):
        a, b = self.trova(a), self.trova(b)
        if a != b:
            self.p[max(a, b)] = min(a, b)


def _scheletro_vincoli(membri: set, archi: dict, radice: int) -> "_Griglia | None":
    """Scheletro per vincoli, asse per asse: le uscite nord/sud legano la
    stessa colonna, est/ovest la stessa riga, su/giù colonna e riga; le
    altre impongono un ordine fra colonne (righe, piani). Gli ordini che
    chiuderebbero un ciclo si scartano (direzioni contraddette); le
    coordinate sono i cammini più lunghi, quindi le più compatte. Due stanze
    nella stessa cella: si spinge in avanti la colonna (o riga, o piano)
    più piccola delle due, con tutto ciò che le sta dopo: nessun vincolo si
    rompe."""
    ordinati = sorted(membri)
    assi = []
    for asse in range(3):
        uf = _Insiemi(ordinati)
        for r in ordinati:
            for v, t in archi[r]:
                if t in membri and v[asse] == 0:
                    uf.unisci(r, t)
        succ: dict[int, set] = {}
        pred: dict[int, set] = {}

        def raggiunge(da, a):
            pila, visti = [da], set()
            while pila:
                q = pila.pop()
                if q == a:
                    return True
                if q not in visti:
                    visti.add(q)
                    pila.extend(succ.get(q, ()))
            return False

        for r in ordinati:
            for v, t in archi[r]:
                if t not in membri or v[asse] == 0:
                    continue
                a, b = (r, t) if v[asse] > 0 else (t, r)
                ca, cb = uf.trova(a), uf.trova(b)
                if ca == cb or cb in succ.get(ca, ()) or raggiunge(cb, ca):
                    continue
                succ.setdefault(ca, set()).add(cb)
                pred.setdefault(cb, set()).add(ca)
        classi = sorted({uf.trova(r) for r in ordinati})
        dimensioni: dict[int, int] = {}
        for r in ordinati:
            c = uf.trova(r)
            dimensioni[c] = dimensioni.get(c, 0) + 1
        assi.append((uf, succ, pred, classi, dimensioni))

    base = [dict(), dict(), dict()]

    def valori(asse):
        uf, succ, pred, classi, _ = assi[asse]
        gradi = {c: len(pred.get(c, ())) for c in classi}
        pronti = deque(c for c in classi if gradi[c] == 0)
        val, topo = {}, []
        while pronti:
            c = pronti.popleft()
            topo.append(c)
            val[c] = max([base[asse].get(c, 0)] + [val[p] + 1 for p in pred.get(c, ())])
            for s in sorted(succ.get(c, ())):
                gradi[s] -= 1
                if gradi[s] == 0:
                    pronti.append(s)
        # Poi ognuno si avvicina ai successori (un vicolo cieco a ovest
        # resta accanto alla sua via invece di finire sul bordo).
        for c in reversed(topo):
            if succ.get(c):
                val[c] = max(val[c], min(val[s] for s in succ[c]) - 1)
        return val

    for _ in range(4 * len(ordinati) + 10):
        vals = [valori(a) for a in range(3)]
        pos = {r: tuple(vals[a][assi[a][0].trova(r)] for a in range(3)) for r in ordinati}
        celle: dict[tuple, int] = {}
        scontro = None
        for r in ordinati:
            if pos[r] in celle:
                scontro = (celle[pos[r]], r)
                break
            celle[pos[r]] = r
        if scontro is None:
            # Una stanza in mezzo a un collegamento diritto vale come scontro.
            for r in ordinati:
                pr = pos[r]
                for v, t in archi[r]:
                    if t not in membri or t < r or v[2]:
                        continue
                    pt = pos[t]
                    if pt[2] != pr[2] or any(_segno(pt[i] - pr[i]) != v[i] for i in range(2)):
                        continue
                    for cx, cy in sorted(_celle_attraversate(pr[:2], pt[:2])):
                        q = celle.get((cx, cy, pr[2]))
                        if q is not None:
                            scontro = (r, q)
                            break
                    if scontro:
                        break
                if scontro:
                    break
        if scontro is None:
            break
        a, b = scontro
        scelte = []
        for asse in range(3):
            uf, _, _, _, dim = assi[asse]
            ca, cb = uf.trova(a), uf.trova(b)
            if ca != cb:
                scelte.append((dim[cb], asse, cb))
        if not scelte:
            return None
        _, asse, c = min(scelte)
        base[asse][c] = vals[asse][c] + 1
    else:
        return None

    z0 = pos[radice][2]
    g = _Griglia()
    # Ordine di visita in ampiezza dalla radice (serve ai satelliti).
    visti, coda = {radice}, deque([radice])
    while coda:
        r = coda.popleft()
        x, y, z = pos[r]
        g.metti(r, x, y, z - z0)
        for v, t in archi[r]:
            if t in membri and t not in visti:
                visti.add(t)
                coda.append(t)
    return g


def _segno(n):
    return (n > 0) - (n < 0)


def _violazioni(g: _Griglia, archi: dict) -> float:
    """Direzioni contraddette; quelle su/giù pesano meno (sulla mappa sono
    un segno sulla stanza, non una linea)."""
    n = 0.0
    for r, a in g.pos.items():
        for v, t in archi.get(r, ()):
            b = g.pos.get(t)
            if b is not None and any(_segno(b[i] - a[i]) != v[i] for i in range(3)):
                n += 0.6 if v[2] else 1.0
    return n


def _legami_diritti(g: _Griglia, legami: list, archi: dict) -> list:
    """I collegamenti da tenere diritti: tutti tranne le direzioni
    contraddette, che la mappa disegna curve (lo stato non cambia con la
    compattazione, che è monotona)."""
    storti = set()
    for r, a in g.pos.items():
        for v, t in archi.get(r, ()):
            b = g.pos.get(t)
            if b is not None and any(_segno(b[i] - a[i]) != v[i] for i in range(3)):
                storti.add((min(r, t), max(r, t)))
    return [p for p in legami if p not in storti]


def _compatta(g: _Griglia, legami: list):
    """Toglie le colonne e le righe vuote (su tutti i piani) finché nessun
    collegamento finisce sopra una stanza. È uno spostamento monotono: le
    direzioni restano rispettate."""
    cambiato = True
    while cambiato:
        cambiato = False
        for asse in (0, 1):
            valori = {p[asse] for p in g.pos.values()}
            for c in range(max(valori) - 1, min(valori), -1):
                if c in valori:
                    continue
                nuova = {r: (p if p[asse] < c else
                             ((p[0] - 1, p[1], p[2]) if asse == 0 else (p[0], p[1] - 1, p[2])))
                         for r, p in g.pos.items()}
                occ: dict[int, set] = {}
                for p in nuova.values():
                    occ.setdefault(p[2], set()).add((p[0], p[1]))
                valida = True
                for a, b in legami:
                    pa, pb = g.pos[a], g.pos[b]
                    if pa[2] != pb[2] or not (min(pa[asse], pb[asse]) < c < max(pa[asse], pb[asse])):
                        continue
                    na, nb = nuova[a], nuova[b]
                    if _celle_attraversate(na[:2], nb[:2]) & occ[na[2]]:
                        valida = False
                        break
                if valida:
                    g.pos = nuova
                    g.cella = {p: r for r, p in nuova.items()}
                    valori = {p[asse] for p in g.pos.values()}
                    cambiato = True


def _layout_grappolo(membri: list, uscite_int: dict, entranti: dict) -> tuple[_Griglia, set]:
    insieme = set(membri)
    # Archi direzione (uscenti, poi entranti rovesciati), in ordine fisso.
    archi: dict[int, list] = {}
    nomi: dict[int, list] = {}
    for r in membri:
        dirette, nominate = [], []
        for u, t, v in uscite_int.get(r, ()):
            if t not in insieme:
                continue
            (dirette if v else nominate).append((v, t))
        for u, t, v in entranti.get(r, ()):
            if t not in insieme:
                continue
            (dirette if v else nominate).append((v, t))
        dirette.sort(key=lambda e: (_ORDINE_DIR.get(e[0], 99), e[1]))
        archi[r] = dirette
        visti, lst = set(), []
        for v, t in sorted(nominate, key=lambda e: e[1]):
            if t not in visti and t != r:
                visti.add(t)
                lst.append(t)
        nomi[r] = lst

    # Componenti dello scheletro (direzioni e su/giù).
    comp: dict[int, int] = {}
    componenti: dict[int, list] = {}
    for r in sorted(membri):
        if r in comp:
            continue
        comp[r] = r
        componenti[r] = [r]
        coda = [r]
        while coda:
            q = coda.pop()
            for v, t in archi[q]:
                if t not in comp:
                    comp[t] = r
                    componenti[r].append(t)
                    coda.append(t)

    def n_dir(r):
        return sum(1 for v, t in archi[r] if v[2] == 0)

    def grado(r):
        return len(archi[r]) + len(nomi[r])

    principale = max(componenti, key=lambda c: (len(componenti[c]),
                                                 max(grado(r) for r in componenti[c]), -c))
    # Lo scheletro si prova da ogni radice possibile: vince quello con meno
    # direzioni contraddette, poi il più compatto (i dati di un MUD non sono
    # sempre geometricamente coerenti).
    membri_p = set(componenti[principale])
    migliore = None
    radice_v = min(membri_p, key=lambda r: (-n_dir(r), -grado(r), r))
    candidati = [(_scheletro_vincoli(membri_p, archi, radice_v), radice_v)]
    for cand in sorted(membri_p):
        prova = _Griglia()
        _scheletro(prova, membri_p, cand, archi)
        candidati.append((prova, cand))
    for prova, cand in candidati:
        if prova is None:
            continue
        xs = [p[0] for p in prova.pos.values()]
        ys = [p[1] for p in prova.pos.values()]
        chiave = (_violazioni(prova, archi), (max(xs) - min(xs) + 1) * (max(ys) - min(ys) + 1),
                  -n_dir(cand), -grado(cand), cand)
        if migliore is None or chiave < migliore[0]:
            migliore = (chiave, prova)
    g = migliore[1]
    scheletro = set(g.pos)
    legami = sorted({(min(r, t), max(r, t)) for r in membri
                     for t in nomi[r] + [t for v, t in archi[r]]})

    satelliti = [r for r in membri if r not in g.pos]
    if satelliti:
        domanda = max(len(nomi[r]) for r in membri)
        g.dilata(3 if domanda > 3 else 2)
    else:
        _compatta(g, _legami_diritti(g, legami, archi))
        return g, scheletro

    # Collegamenti già tracciati (per non metterci sopra stanze).
    tracciati: list[tuple[int, int]] = []
    for r in g.pos:
        for v, t in archi[r]:
            if t in g.pos and r < t:
                tracciati.append((r, t))

    def bloccate_livello(z):
        celle = set()
        for a, b in tracciati:
            pa, pb = g.pos[a], g.pos[b]
            if pa[2] == z and pb[2] == z:
                celle |= _celle_attraversate(pa[:2], pb[:2])
        return celle

    cache_bloccate: dict[int, set] = {}

    def bloccate(z):
        if z not in cache_bloccate:
            cache_bloccate[z] = bloccate_livello(z)
        return cache_bloccate[z]

    aperture: dict[int, int] = {}

    def apri_accanto(p):
        k = aperture.get(p, 0)
        aperture[p] = k + 1
        x, y, z = g.pos[p]
        lato = k % 4
        if lato == 0:
            g.apri(0, x + 1, +1)
        elif lato == 1:
            g.apri(1, y + 1, +1)
        elif lato == 2:
            g.apri(0, x - 1, -1)
        else:
            g.apri(1, y - 1, -1)
        cache_bloccate.clear()

    def cerca(p, z, raggio, propria=True):
        px, py, _ = g.pos[p]
        occ = {(c[0], c[1]) for c in g.cella if c[2] == z}
        blk = bloccate(z)
        ancore = [g.pos[a] for a in scheletro if a != p and g.pos[a][2] == z
                  and abs(g.pos[a][0] - px) <= raggio + 3 and abs(g.pos[a][1] - py) <= raggio + 3]
        migliore, punti_m = None, None
        for dy in range(-raggio, raggio + 1):
            for dx in range(-raggio, raggio + 1):
                if dx == 0 and dy == 0:
                    continue
                c = (px + dx, py + dy)
                if c in occ or c in blk:
                    continue
                if _celle_attraversate((px, py), c) & occ:
                    continue
                d = math.hypot(dx, dy)
                pen = 0.0
                if propria:
                    for a in ancore:
                        if math.hypot(a[0] - c[0], a[1] - c[1]) < d - 1e-9:
                            pen = 1.6
                            break
                # Preferenza lieve per le celle sotto e ai lati (leggibilità).
                punti = (d + pen, abs(dy) > abs(dx), dy < 0, dx < 0, abs(dy), abs(dx))
                if punti_m is None or punti < punti_m:
                    migliore, punti_m = c, punti
        return migliore, (punti_m[0] if punti_m else None)

    def metti_blocco(figlio, p):
        """Un'altra componente con direzioni, raggiunta per nome: in blocco."""
        sotto = _Griglia()
        c = comp[figlio]
        _scheletro(sotto, set(componenti[c]), figlio, archi)
        px, py, pz = g.pos[p]
        occ = set(g.cella)
        celle = list(sotto.pos.items())
        for raggio in range(2, 40):
            candidati = []
            for dy in range(-raggio, raggio + 1):
                for dx in range(-raggio, raggio + 1):
                    if max(abs(dx), abs(dy)) != raggio:
                        continue
                    candidati.append((math.hypot(dx, dy), dy, dx))
            for _, dy, dx in sorted(candidati):
                ok = True
                for r, (x, y, z) in celle:
                    q = (x + px + dx, y + py + dy, z + pz)
                    if any((q[0] + a, q[1] + b, q[2]) in occ
                           for a in (-1, 0, 1) for b in (-1, 0, 1)):
                        ok = False
                        break
                    if (q[0], q[1]) in bloccate(q[2]):
                        ok = False
                        break
                if ok:
                    for r, (x, y, z) in celle:
                        g.metti(r, x + px + dx, y + py + dy, z + pz)
                        scheletro.add(r)
                    for r, _ in celle:
                        for v, t in archi[r]:
                            if t in g.pos and r < t:
                                tracciati.append((r, t))
                    cache_bloccate.clear()
                    return
        raise RuntimeError("blocco non collocabile")  # pragma: no cover

    coda = deque(g.ordine)
    while coda:
        p = coda.popleft()
        figli = [t for t in nomi[p] if t not in g.pos]
        figli += [t for v, t in archi[p] if t not in g.pos]
        for f in figli:
            if f in g.pos:
                continue
            if len(componenti[comp[f]]) > 1:
                metti_blocco(f, p)
                coda.extend(r for r in componenti[comp[f]])
                tracciati.append((p, f))
                cache_bloccate.clear()
                continue
            x, y, z = g.pos[p]
            v = next((v for v, t in archi[p] if t == f), None)
            if v and v[2] and (x, y, z + v[2]) not in g.cella:
                g.metti(f, x, y, z + v[2])
            else:
                zz = z + (v[2] if v else 0)
                tentativi = 0
                while True:
                    cella, punti = cerca(p, zz, 2 if tentativi < 10 else 4, tentativi < 14)
                    if cella is not None and (punti <= 2.3 or tentativi >= 14):
                        break
                    if tentativi >= 20 and cella is not None:
                        break
                    apri_accanto(p)
                    tentativi += 1
                g.metti(f, cella[0], cella[1], zz)
            tracciati.append((p, f))
            if g.pos[p][2] == g.pos[f][2]:
                cache_bloccate.setdefault(g.pos[f][2], set())
                cache_bloccate[g.pos[f][2]] |= _celle_attraversate(g.pos[p][:2], g.pos[f][:2])
            coda.append(f)
    _compatta(g, _legami_diritti(g, legami, archi))
    return g, scheletro


# --------------------------------------------------------------------------
# Layout


def calcola_layout(mondo: dict) -> dict:
    """Disposizione a griglia del mondo, per area.

    Risultato::

        {"generato": ts di /mondo, "stanze_totali": n,
         "continenti": [{"id", "nome", "nome_en", "aree": [id, ...]}],
         "panorama": [{"da": area, "a": area, "n": collegamenti}],
         "aree": [{"id", "nome", "nome_en", "continente", "tag": [...],
                   "livelli": [z, ...], "larghezza", "altezza",
                   "stanze": [{"id", "x", "y", "z", "nome", "nome_en",
                               "tipo": "via"/"edificio"/"stanza",
                               "area_tag", "partenza", "npc", "oggetti"}],
                   "collegamenti": [{"da", "a", "tipo": "direzione"/"nome"/
                                     "verticale", "chiuso", "nomi": [...],
                                     "doppio": bool, "contraddetto": bool,
                                     "uscita_da": {"nome", "nome_en", "chiusa"} o null,
                                     "uscita_a": idem, dal lato di "a"}],
                   "uscite_esterne": [{"da", "a", "area_a", "nome",
                                       "nome_en", "chiusa", "direzione"}],
                   "gruppi": [{"nome", "x0", "y0", "x1", "y1"}]}]}

    x e y sono celle intere (x verso est, y verso sud), z il piano (0 = il
    piano della stanza di partenza dell'area, su = +1).
    """
    stanze = {s["id"]: s for s in mondo.get("stanze") or []}
    vicini: dict[int, set] = {r: set() for r in stanze}
    for r, s in stanze.items():
        for u in s.get("uscite") or ():
            t = u.get("verso")
            if t in stanze and t != r:
                vicini[r].add(t)
                vicini[t].add(r)

    aree, area_di = _aree_mappa(mondo, stanze, vicini)

    uscite_int: dict[int, list] = {}
    for r in sorted(stanze):
        lst = []
        for u in stanze[r].get("uscite") or ():
            t = u.get("verso")
            if t in stanze and t != r and area_di[t] is area_di[r]:
                lst.append((u, t, _vettore(u)))
        uscite_int[r] = lst
    entranti = _rovescia(uscite_int)
    tipi = _tipi(stanze, uscite_int, entranti)
    partenza_tag = {a["id"] for a in mondo.get("aree") or [] if _e_partenza(a)}

    risultato_aree = []
    panorama: dict[tuple, set] = {}
    for area in aree:
        membri = sorted(r for r in stanze if area_di[r] is area)
        # Grappoli: componenti connesse dalle uscite interne.
        visti: set = set()
        grappoli = []
        for r in membri:
            if r in visti:
                continue
            visti.add(r)
            gr, coda = [r], [r]
            while coda:
                q = coda.pop()
                for t in sorted(vicini[q]):
                    if t not in visti and area_di[t] is area:
                        visti.add(t)
                        gr.append(t)
                        coda.append(t)
            grappoli.append(sorted(gr))

        disposti = []
        for gr in grappoli:
            g, scheletro = _layout_grappolo(gr, uscite_int, entranti)
            xs = [p[0] for p in g.pos.values()]
            ys = [p[1] for p in g.pos.values()]
            x0, y0 = min(xs), min(ys)
            pos = {r: (p[0] - x0, p[1] - y0, p[2]) for r, p in g.pos.items()}
            w, h = max(xs) - x0 + 1, max(ys) - y0 + 1
            radice = g.ordine[0]
            disposti.append({"pos": pos, "w": w, "h": h, "n": len(gr), "radice": radice})
        disposti.sort(key=lambda d: (-d["n"], d["radice"]))

        # Scaffali: grappoli da sinistra a destra, a capo oltre una certa larghezza.
        spazio = 2
        larghezza_max = max(max(d["w"] for d in disposti),
                            int(math.sqrt(sum(d["w"] * d["h"] for d in disposti)) * 2.0))
        cx = cy = altezza_riga = 0
        posizioni: dict[int, tuple] = {}
        gruppi = []
        for d in disposti:
            if cx > 0 and cx + d["w"] > larghezza_max:
                cx = 0
                cy += altezza_riga + spazio
                altezza_riga = 0
            for r, (x, y, z) in d["pos"].items():
                posizioni[r] = (x + cx, y + cy, z)
            gruppi.append({"nome": stanze[d["radice"]].get("nome"),
                           "nome_en": stanze[d["radice"]].get("nome_en"),
                           "radice": d["radice"],
                           "x0": cx, "y0": cy, "x1": cx + d["w"] - 1, "y1": cy + d["h"] - 1})
            cx += d["w"] + spazio
            altezza_riga = max(altezza_riga, d["h"])

        # Collegamenti interni (uno per coppia) e uscite esterne.
        coppie: dict[tuple, dict] = {}
        esterne = []
        for r in membri:
            for u in stanze[r].get("uscite") or ():
                t = u.get("verso")
                if t not in stanze or t == r:
                    continue
                v = _vettore(u)
                if area_di[t] is not area:
                    altra = area_di[t]
                    esterne.append({"da": r, "a": t, "area_a": altra["id"],
                                    "nome": u.get("nome"), "nome_en": u.get("nome_en"),
                                    "chiusa": bool(u.get("chiusa")),
                                    "direzione": list(v) if v else None})
                    chiave_p = tuple(sorted((area["id"], altra["id"])))
                    panorama.setdefault(chiave_p, set()).add(tuple(sorted((r, t))))
                    continue
                k = (min(r, t), max(r, t))
                c = coppie.get(k)
                tipo = "verticale" if v and v[2] else ("direzione" if v else "nome")
                if c is None:
                    c = {"da": r, "a": t, "tipo": tipo, "chiuso": bool(u.get("chiusa")),
                         "nomi": [], "_versi": set(), "_uscite": {}}
                    coppie[k] = c
                else:
                    rango = {"nome": 0, "direzione": 1, "verticale": 2}
                    if rango[tipo] > rango[c["tipo"]]:
                        c["tipo"] = tipo
                        c["da"], c["a"] = r, t
                    c["chiuso"] = c["chiuso"] or bool(u.get("chiusa"))
                if u.get("nome") and u.get("nome") not in c["nomi"]:
                    c["nomi"].append(u.get("nome"))
                c["_versi"].add(r)
                c["_uscite"].setdefault(r, u)
                if v:
                    c.setdefault("_dir", []).append((r, t, v))
        collegamenti = []
        for k in sorted(coppie):
            c = coppie[k]
            c["doppio"] = len(c.pop("_versi")) == 2
            # Il nome dell'uscita da ciascun lato (null se a senso unico).
            uscite = c.pop("_uscite")
            for lato, chiave in ((c["da"], "uscita_da"), (c["a"], "uscita_a")):
                u = uscite.get(lato)
                c[chiave] = {"nome": u.get("nome"), "nome_en": u.get("nome_en"),
                             "chiusa": bool(u.get("chiusa"))} if u else None
            # Direzione che la disposizione non ha potuto rispettare (dati
            # incoerenti): la mappa la disegna curva.
            c["contraddetto"] = False
            for r, t, v in c.pop("_dir", ()):
                pa, pb = posizioni[r], posizioni[t]
                if any(_segno(pb[i] - pa[i]) != v[i] for i in range(3)):
                    c["contraddetto"] = True
            collegamenti.append(c)

        livelli = sorted({p[2] for p in posizioni.values()})
        risultato_aree.append({
            "id": area["id"], "nome": area["nome"], "nome_en": area["nome_en"],
            "continente": area["continente"], "tag": list(area["tag"]),
            "livelli": livelli,
            "larghezza": max(p[0] for p in posizioni.values()) + 1,
            "altezza": max(p[1] for p in posizioni.values()) + 1,
            "stanze": [{
                "id": r, "x": posizioni[r][0], "y": posizioni[r][1], "z": posizioni[r][2],
                "nome": stanze[r].get("nome"), "nome_en": stanze[r].get("nome_en"),
                "tipo": tipi[r], "area_tag": stanze[r].get("area"),
                "partenza": stanze[r].get("area") in partenza_tag,
                "npc": stanze[r].get("npc", 0), "oggetti": stanze[r].get("oggetti", 0),
            } for r in membri],
            "collegamenti": collegamenti,
            "uscite_esterne": esterne,
            "gruppi": gruppi if len(gruppi) > 1 else [],
        })

    continenti = []
    for cid, nome, nome_en in _CONTINENTI:
        ids = [a["id"] for a in risultato_aree if a["continente"] == cid]
        if ids:
            continenti.append({"id": cid, "nome": nome, "nome_en": nome_en, "aree": ids})
    return {
        "generato": mondo.get("generato"),
        "stanze_totali": len(stanze),
        "continenti": continenti,
        "panorama": [{"da": a, "a": b, "n": len(n)} for (a, b), n in sorted(panorama.items())],
        "aree": risultato_aree,
    }


def controlla(layout: dict, mondo: dict) -> dict:
    """Verifica un layout: stanze disposte, sovrapposizioni, direzioni rispettate.

    Una direzione A->B nella stessa area è rispettata se il segno dello
    spostamento coincide con quello della direzione su ogni asse (est: x di
    B maggiore, stessa y e stesso piano; su: stessa x e y, piano più alto).
    """
    pos, area_di, conta = {}, {}, {}
    sovrapposizioni = []
    for a in layout["aree"]:
        celle = {}
        for s in a["stanze"]:
            conta[s["id"]] = conta.get(s["id"], 0) + 1
            pos[s["id"]] = (s["x"], s["y"], s["z"])
            area_di[s["id"]] = a["id"]
            k = (s["x"], s["y"], s["z"])
            if k in celle:
                sovrapposizioni.append((a["id"], celle[k], s["id"]))
            celle[k] = s["id"]
    ids = {s["id"] for s in mondo.get("stanze") or []}
    totali = rispettate = 0
    non_rispettate = []
    segno = lambda n: (n > 0) - (n < 0)  # noqa: E731
    for s in mondo.get("stanze") or []:
        for u in s.get("uscite") or ():
            v = _vettore(u)
            t = u.get("verso")
            if not v or t not in pos or area_di.get(t) != area_di.get(s["id"]):
                continue
            totali += 1
            a, b = pos[s["id"]], pos[t]
            d = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
            if all(segno(d[i]) == v[i] for i in range(3)):
                rispettate += 1
            else:
                non_rispettate.append((s["id"], u.get("nome"), t))
    return {
        "stanze": len(ids),
        "disposte": len(set(conta) & ids),
        "doppie": sorted(r for r, n in conta.items() if n > 1),
        "mancanti": sorted(ids - set(conta)),
        "sovrapposizioni": sovrapposizioni,
        "direzioni": totali,
        "rispettate": rispettate,
        "non_rispettate": non_rispettate,
    }


# --------------------------------------------------------------------------
# Rotte del pannello


def firma_mondo(mondo: dict) -> tuple:
    """Ciò che basta a capire se /mondo è cambiato."""
    stanze = mondo.get("stanze") or []
    return (mondo.get("generato"), len(stanze),
            sum(len(s.get("uscite") or ()) for s in stanze))


_FILE_CACHE = Path(__file__).resolve().parent.parent / "dati" / "mappa_mondo.json"


async def _leggi(chiama_api, percorso):
    """Chiama l'API di regia e restituisce il JSON, o solleva un'eccezione.

    Accetta le forme più comuni di risposta di `chiama_api`: il JSON già
    decodificato, una coppia (codice, json) o un dizionario con "errore".
    """
    r = await chiama_api("GET", percorso)
    if isinstance(r, tuple) and len(r) == 2 and isinstance(r[0], int):
        codice, r = r
        if codice >= 400:
            msg = r.get("errore") if isinstance(r, dict) else None
            raise RuntimeError(msg or f"API di regia: codice {codice}")
    if isinstance(r, (bytes, str)):
        r = json.loads(r)
    if isinstance(r, dict) and "errore" in r and len(r) <= 2:
        raise RuntimeError(str(r["errore"]))
    return r


def registra_rotte(app, chiama_api, *, file_cache: Path | str | None = _FILE_CACHE,
                   durata_cache: float = 60.0):
    """Registra ``GET /api/mappa`` e ``GET /api/posizioni`` sull'app aiohttp.

    ``chiama_api(metodo, percorso, corpo=None)`` è la funzione asincrona del
    pannello che parla con l'API di regia.

    Autenticazione: queste rotte **non** controllano la sessione da sole. Il
    pannello (parte B) applica un middleware globale che richiede la sessione
    su tutto ``/api/*`` tranne ``/api/sonda``, e lo stesso vale qui.

    ``/api/mappa``: il layout di ``calcola_layout``, in cache; ``/mondo`` si
    rilegge al più ogni ``durata_cache`` secondi e il layout si ricalcola solo
    se la firma (``generato``, numero di stanze e di uscite) cambia. L'ultimo
    ``/mondo`` buono si salva in ``file_cache`` (se la cartella esiste), così a
    gioco spento la mappa resta disponibile anche dopo un riavvio del
    pannello. Nella risposta ``"dal_vivo": false`` e un ``"avviso"`` dicono
    che i dati vengono dalla cache perché l'API non risponde.

    ``/api/posizioni``: ``/posizioni`` dell'API così com'è; 503 con
    ``{"errore": ...}`` se l'API non risponde.
    """
    from aiohttp import web

    file_cache = Path(file_cache) if file_cache else None
    stato = {"firma": None, "layout": None, "letto": -1e9, "errore": None}
    blocco = asyncio.Lock()

    def _da_file():
        if file_cache and file_cache.is_file():
            try:
                return json.loads(file_cache.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                return None
        return None

    def _su_file(mondo):
        if not file_cache or not file_cache.parent.is_dir():
            return
        try:
            tmp = file_cache.with_suffix(".tmp")
            tmp.write_text(json.dumps(mondo, ensure_ascii=False), encoding="utf-8")
            tmp.replace(file_cache)
        except OSError:
            pass

    async def _aggiorna():
        loop = asyncio.get_running_loop()
        ora = time.monotonic()
        if stato["layout"] is not None and ora - stato["letto"] < durata_cache:
            return
        try:
            mondo = await _leggi(chiama_api, "/mondo")
            if not isinstance(mondo, dict) or "stanze" not in mondo:
                raise RuntimeError("risposta di /mondo non valida")
        except Exception as e:  # API spenta o in errore
            stato["errore"] = str(e) or e.__class__.__name__
            stato["letto"] = ora - durata_cache + 10  # riprova fra 10 s
            if stato["layout"] is None:
                mondo = await loop.run_in_executor(None, _da_file)
                if mondo:
                    stato["layout"] = await loop.run_in_executor(None, calcola_layout, mondo)
                    stato["firma"] = firma_mondo(mondo)
            return
        stato["errore"] = None
        stato["letto"] = ora
        f = firma_mondo(mondo)
        if f != stato["firma"] or stato["layout"] is None:
            stato["layout"] = await loop.run_in_executor(None, calcola_layout, mondo)
            stato["firma"] = f
            await loop.run_in_executor(None, _su_file, mondo)

    async def mappa(request):
        async with blocco:
            await _aggiorna()
        if stato["layout"] is None:
            return web.json_response(
                {"errore": "mappa non disponibile: l'API di regia non risponde"
                           + (f" ({stato['errore']})" if stato["errore"] else "")},
                status=503)
        risposta = dict(stato["layout"])
        risposta["dal_vivo"] = stato["errore"] is None
        if stato["errore"]:
            risposta["avviso"] = "API di regia non raggiungibile: mappa dall'ultima copia salvata"
        return web.json_response(risposta, headers={"Cache-Control": "no-store"})

    async def posizioni(request):
        try:
            dati = await _leggi(chiama_api, "/posizioni")
        except Exception as e:
            return web.json_response({"errore": str(e) or "API di regia non raggiungibile"},
                                     status=503, headers={"Cache-Control": "no-store"})
        return web.json_response(dati, headers={"Cache-Control": "no-store"})

    app.router.add_get("/api/mappa", mappa)
    app.router.add_get("/api/posizioni", posizioni)
    return stato
