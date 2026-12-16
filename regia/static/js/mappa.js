/*
 * Mappa del mondo di CthulhuMUD per il pannello di regia (parte C).
 *
 * Uso: Mappa.monta(elemento, {base: "<prefisso>"}).
 *   GET  <base>/api/mappa        layout del mondo (pannello/mappa.py)
 *   GET  <base>/api/posizioni    giocatori, mostri e PNG dal vivo (ogni 5 s)
 *   GET  <base>/api/stanza/<id>  dettaglio di una stanza
 *   POST <base>/api/azione       teletrasporta, messaggio
 *
 * Nessuna libreria esterna. Disegno SVG: carta d'archivio della Miskatonic
 * (inchiostro seppia, ottone) su fondo scuro.
 */
(() => {
  'use strict';

  const NS = 'http://www.w3.org/2000/svg';
  const CW = 148;            // larghezza di una cella
  const CH = 80;             // altezza di una cella
  const MARGINE = 150;       // spazio attorno alla griglia (cornice, frecce)
  const DIM = { via: [112, 34], edificio: [120, 48], stanza: [116, 44] };
  const INTERVALLO = 5000;
  const ZOOM_MIN = 0.08;
  const ZOOM_MAX = 3.2;
  const VETTORI = {
    nord: [0, -1], sud: [0, 1], est: [1, 0], ovest: [-1, 0],
    nordest: [1, -1], nordovest: [-1, -1], sudest: [1, 1], sudovest: [-1, 1],
  };
  const OTTO = [[1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1]];
  const TIPI = { via: 'Via o luogo all’aperto', edificio: 'Edificio', stanza: 'Ambiente interno' };
  const CHIAVE_PREF = 'cthulhumud-regia-mappa';

  // ---------------------------------------------------------------- utilità

  function h(tag, attr, ...figli) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attr || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k === 'class') e.className = v;
      else if (k === 'testo') e.textContent = v;
      else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? '' : v);
    }
    for (const f of figli.flat()) {
      if (f === null || f === undefined || f === false) continue;
      e.append(f instanceof Node ? f : document.createTextNode(String(f)));
    }
    return e;
  }

  function s(tag, attr, ...figli) {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attr || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k === 'testo') e.textContent = v;
      else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v);
    }
    for (const f of figli.flat()) {
      if (f === null || f === undefined || f === false) continue;
      e.append(f instanceof Node ? f : document.createTextNode(String(f)));
    }
    return e;
  }

  const norm = (t) => String(t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();
  const limita = (v, a, b) => Math.max(a, Math.min(b, v));
  const pausa = (ms) => new Promise((r) => setTimeout(r, ms));
  const luoghi = (n) => `${n} ${n === 1 ? 'luogo' : 'luoghi'}`;

  function avvolgi(testo, max, righe = 2) {
    const parole = String(testo || '').split(/\s+/).filter(Boolean);
    const out = [];
    let riga = '';
    for (let i = 0; i < parole.length; i++) {
      let p = parole[i];
      while (p.length > max) {            // parola troppo lunga: a pezzi
        if (riga) { out.push(riga); riga = ''; }
        out.push(p.slice(0, max - 1) + '-');
        p = p.slice(max - 1);
      }
      if (!riga) riga = p;
      else if ((riga + ' ' + p).length <= max) riga += ' ' + p;
      else { out.push(riga); riga = p; }
    }
    if (riga) out.push(riga);
    if (out.length > righe) {
      const ultima = out.slice(righe - 1).join(' ');
      out.length = righe - 1;
      out.push(ultima.length > max ? ultima.slice(0, max - 1).trimEnd() + '…' : ultima);
    }
    return out;
  }

  function colonna(n) {              // 0 -> A, 25 -> Z, 26 -> AA
    let t = '';
    n += 1;
    while (n > 0) { const r = (n - 1) % 26; t = String.fromCharCode(65 + r) + t; n = Math.floor((n - 1) / 26); }
    return t;
  }

  function ora(ts) {
    const d = ts ? new Date(ts) : new Date();
    return d.toLocaleTimeString('it-IT', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  }

  function colSalute(f) {
    if (f > 0.6) return 'var(--mp-salute-ok)';
    if (f > 0.3) return 'var(--mp-salute-media)';
    return 'var(--mp-salute-bassa)';
  }

  function leggiPref() {
    try { return JSON.parse(localStorage.getItem(CHIAVE_PREF) || '{}') || {}; } catch (e) { return {}; }
  }
  function scriviPref(p) {
    try { localStorage.setItem(CHIAVE_PREF, JSON.stringify(p)); } catch (e) { /* niente */ }
  }

  // ------------------------------------------------------------------ mappa

  class MappaRegia {
    constructor(radice, opzioni) {
      this.radice = radice;
      this.opzioni = opzioni;
      this.base = String(opzioni.base || '').replace(/\/+$/, '');
      this.layout = null;
      this.aree = new Map();       // id -> area
      this.stanze = new Map();     // id -> {s, area}
      this.vivi = null;            // ultima risposta di /posizioni
      this.statoVivo = 'attesa';   // attesa | ok | spento | sessione
      this.ultimoVivo = 0;
      this.vista = null;           // 'insieme' o id di area
      this.livelli = new Map();    // area -> piano mostrato
      this.trasformazioni = new Map();
      this.t = { k: 1, x: 0, y: 0 };
      this.bbox = null;
      this.selezionata = null;
      this.segnalini = new Map();
      this.pref = Object.assign({ mostri: true, png: false, legenda: false }, leggiPref());
      this.vivo = true;
      this.costruisci();
      this.carica();
    }

    // ------------------------------------------------------------ struttura

    costruisci() {
      const r = this.radice;
      r.classList.add('mappa-radice');
      r.replaceChildren();

      this.elSchede = h('div', { class: 'mp-schede', role: 'tablist', 'aria-label': 'Aree della mappa' });
      this.elCerca = h('input', {
        type: 'search', class: 'mp-cerca-campo', placeholder: 'Cerca una stanza o un giocatore…',
        'aria-label': 'Cerca una stanza o un giocatore', autocomplete: 'off', spellcheck: 'false',
      });
      this.elRisultati = h('ul', { class: 'mp-risultati', role: 'listbox', hidden: true });
      this.elLivelli = h('div', { class: 'mp-livelli', role: 'group', 'aria-label': 'Piano', hidden: true });
      this.btnMostri = h('button', { type: 'button', class: 'mp-interruttore mp-i-mostri', 'aria-pressed': 'false',
        title: 'Mostra i mostri vivi nelle stanze', onclick: () => this.commuta('mostri') },
      h('span', { class: 'mp-i-segno', 'aria-hidden': 'true' }), 'Mostri');
      this.btnPng = h('button', { type: 'button', class: 'mp-interruttore mp-i-png', 'aria-pressed': 'false',
        title: 'Mostra i PNG nelle stanze', onclick: () => this.commuta('png') },
      h('span', { class: 'mp-i-segno', 'aria-hidden': 'true' }), 'PNG');

      const barra = h('div', { class: 'mp-barra' },
        this.elSchede,
        h('div', { class: 'mp-strumenti' },
          h('div', { class: 'mp-cerca' }, this.elCerca, this.elRisultati),
          this.elLivelli, this.btnMostri, this.btnPng));

      this.svg = s('svg', { class: 'mp-svg', role: 'img', 'aria-label': 'Mappa del mondo' });
      this.svg.append(this.definizioni());
      this.gVista = s('g', { class: 'mp-vista' });
      this.svg.append(this.gVista);

      this.elAvviso = h('div', { class: 'mp-avviso mp-avviso-attesa', role: 'status' },
        h('span', { class: 'mp-avviso-punto' }), h('span', { class: 'mp-avviso-testo', testo: 'collegamento…' }));
      const zoom = h('div', { class: 'mp-zoom' },
        h('button', { type: 'button', title: 'Avvicina', 'aria-label': 'Avvicina', onclick: () => this.zoomPasso(1.35) }, '+'),
        h('button', { type: 'button', title: 'Allontana', 'aria-label': 'Allontana', onclick: () => this.zoomPasso(1 / 1.35) }, '−'),
        h('button', { type: 'button', class: 'mp-adatta', title: 'Adatta alla finestra', 'aria-label': 'Adatta alla finestra', onclick: () => this.adatta(true) }, '⤢'));
      this.elRosa = this.rosaDeiVenti();
      this.elLegenda = this.legenda();
      this.elMessaggio = h('div', { class: 'mp-messaggio', hidden: true });
      this.elCartiglio = h('div', { class: 'mp-cartiglio', 'aria-hidden': 'true' }, h('strong'), h('span'));
      this.elTela = h('div', { class: 'mp-tela' }, this.svg, this.elCartiglio, this.elAvviso, zoom, this.elRosa, this.elLegenda, this.elMessaggio);

      this.elConnessi = h('ul', { class: 'mp-connessi-lista' });
      this.elConnessiTitolo = h('h3', { class: 'mp-lato-titolo' }, 'Connessi ', h('span', { class: 'mp-conta-connessi', testo: '–' }));
      this.secConnessi = h('section', { class: 'mp-connessi' }, this.elConnessiTitolo, this.elConnessi);
      this.secDettaglio = h('section', { class: 'mp-dettaglio', hidden: true });
      this.btnLato = h('button', { type: 'button', class: 'mp-lato-maniglia', 'aria-label': 'Apri o chiudi il pannello laterale',
        onclick: () => this.radice.classList.toggle('mp-lato-chiuso') }, h('span', { 'aria-hidden': 'true' }));
      this.elLato = h('aside', { class: 'mp-lato' }, this.btnLato, this.secConnessi, this.secDettaglio);

      r.append(barra, h('div', { class: 'mp-corpo' }, this.elTela, this.elLato));

      this.aggiornaInterruttori();
      this.attivaCerca();
      this.attivaGesti();
      // Finché l'utente non sposta la vista, la mappa si riadatta quando
      // cambia la dimensione della finestra.
      this.osservatore = new ResizeObserver(() => {
        const b = this.svg.getBoundingClientRect();
        if (!(b.width > 0 && b.height > 0)) return;
        if (this.attesaAdatta || !this.mossa) { this.attesaAdatta = false; this.adatta(false); }
        if (this.attesaCentro) this.centraSu(...this.attesaCentro);
      });
      this.osservatore.observe(this.svg);
      this.suVisibilita = () => { if (!document.hidden) this.leggiPosizioni(); };
      document.addEventListener('visibilitychange', this.suVisibilita);
      this.suTasto = (ev) => {
        if (ev.key === 'Escape') { this.chiudiRisultati(); if (!this.secDettaglio.hidden) this.chiudiDettaglio(); }
      };
      r.addEventListener('keydown', this.suTasto);
    }

    definizioni() {
      const defs = s('defs');
      const ret = s('pattern', { id: 'mp-reticolo', width: CW / 2, height: CH / 2, patternUnits: 'userSpaceOnUse', x: MARGINE, y: MARGINE });
      ret.append(s('path', { d: `M ${CW / 2} 0 L 0 0 0 ${CH / 2}`, class: 'mp-reticolo-fine' }));
      defs.append(ret);
      const ret2 = s('pattern', { id: 'mp-reticolo-grosso', width: CW, height: CH, patternUnits: 'userSpaceOnUse', x: MARGINE, y: MARGINE });
      ret2.append(s('path', { d: `M ${CW} 0 L 0 0 0 ${CH}`, class: 'mp-reticolo-grosso' }));
      defs.append(ret2);
      const freccia = s('marker', { id: 'mp-punta', viewBox: '0 0 10 10', refX: 8, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' });
      freccia.append(s('path', { d: 'M 0 0 L 10 5 L 0 10 z', class: 'mp-punta' }));
      defs.append(freccia);
      const grana = s('filter', { id: 'mp-grana', x: 0, y: 0, width: '100%', height: '100%' });
      grana.append(s('feTurbulence', { type: 'fractalNoise', baseFrequency: 0.9, numOctaves: 2, seed: 7, result: 'r' }));
      grana.append(s('feColorMatrix', { type: 'matrix', values: '0 0 0 0 0.55  0 0 0 0 0.42  0 0 0 0 0.25  0 0 0 0.09 0' }));
      defs.append(grana);
      return defs;
    }

    rosaDeiVenti() {
      const g = s('svg', { class: 'mp-rosa', viewBox: '-50 -50 100 100', 'aria-hidden': 'true' });
      g.append(s('circle', { r: 34, class: 'mp-rosa-cerchio' }));
      g.append(s('circle', { r: 27, class: 'mp-rosa-cerchio2' }));
      for (let i = 0; i < 8; i++) {
        const a = i * Math.PI / 4;
        const lungo = i % 2 === 0;
        const l = lungo ? 40 : 24;
        const w = lungo ? 7 : 5;
        const x = Math.sin(a) * l; const y = -Math.cos(a) * l;
        const px = Math.cos(a) * w; const py = Math.sin(a) * w;
        g.append(s('path', { d: `M 0 0 L ${px} ${py} L ${x} ${y} Z`, class: 'mp-rosa-chiara' }));
        g.append(s('path', { d: `M 0 0 L ${-px} ${-py} L ${x} ${y} Z`, class: 'mp-rosa-scura' }));
      }
      g.append(s('text', { x: 0, y: -42, class: 'mp-rosa-n', testo: 'N' }));
      return g;
    }

    legenda() {
      const voce = (segno, testo) => h('li', {}, segno, h('span', { testo }));
      const camp = (cls) => h('span', { class: `mp-leg-segno ${cls}`, 'aria-hidden': 'true' });
      const det = h('details', { class: 'mp-legenda', open: this.pref.legenda ? true : null },
        h('summary', { testo: 'Legenda' }),
        h('ul', {},
          voce(camp('mp-leg-via'), 'Via, luogo all’aperto'),
          voce(camp('mp-leg-edificio'), 'Edificio'),
          voce(camp('mp-leg-stanza'), 'Ambiente interno'),
          voce(camp('mp-leg-partenza'), 'Luogo di partenza'),
          voce(camp('mp-leg-strada'), 'Direzione (nord, est…)'),
          voce(camp('mp-leg-ingresso'), 'Ingresso con nome'),
          voce(camp('mp-leg-storto'), 'Direzione fuori squadra'),
          voce(camp('mp-leg-chiuso'), 'Passaggio chiuso'),
          voce(camp('mp-leg-esterna'), 'Uscita verso un’altra area'),
          voce(camp('mp-leg-piani'), 'Scale: piano sopra o sotto'),
          voce(camp('mp-leg-it'), 'Giocatore in italiano'),
          voce(camp('mp-leg-en'), 'Giocatore in inglese'),
          voce(camp('mp-leg-lotta'), 'In combattimento'),
          voce(camp('mp-leg-mostri'), 'Mostri vivi'),
          voce(camp('mp-leg-png'), 'PNG')));
      det.addEventListener('toggle', () => { this.pref.legenda = det.open; scriviPref(this.pref); });
      return det;
    }

    // ------------------------------------------------------------------ dati

    async api(percorso, opzioni = {}) {
      try {
        const r = await fetch(this.base + percorso, Object.assign({ credentials: 'same-origin', cache: 'no-store' }, opzioni));
        let dati = null;
        try { dati = await r.json(); } catch (e) { dati = null; }
        return { ok: r.ok, codice: r.status, dati };
      } catch (e) {
        return { ok: false, codice: 0, dati: null, errore: e };
      }
    }

    async carica() {
      const r = await this.api('/api/mappa');
      if (!this.vivo) return;
      if (!r.ok || !r.dati || !Array.isArray(r.dati.aree)) {
        const motivo = r.codice === 401 || r.codice === 403 ? 'Sessione scaduta: accedi di nuovo al pannello.'
          : (r.dati && r.dati.errore) || 'Il pannello non risponde.';
        this.mostraErrore(`Mappa non disponibile. ${motivo}`);
        this.timerLayout = setTimeout(() => this.carica(), 15000);
        return;
      }
      this.nascondiErrore();
      this.usaLayout(r.dati);
      this.leggiPosizioni();
      this.timerLayout = setTimeout(() => this.ricaricaLayout(), 120000);
    }

    async ricaricaLayout() {
      if (!this.vivo) return;
      const r = await this.api('/api/mappa');
      if (r.ok && r.dati && Array.isArray(r.dati.aree)) {
        const vecchio = this.layout;
        if (!vecchio || vecchio.generato !== r.dati.generato || vecchio.stanze_totali !== r.dati.stanze_totali) {
          this.usaLayout(r.dati, true);
        } else {
          this.layout.dal_vivo = r.dati.dal_vivo;
          this.aggiornaAvviso();
        }
      }
      this.timerLayout = setTimeout(() => this.ricaricaLayout(), 120000);
    }

    usaLayout(layout, ricarica = false) {
      this.layout = layout;
      this.aree.clear();
      this.stanze.clear();
      for (const a of layout.aree) {
        a.perId = new Map();
        for (const st of a.stanze) {
          a.perId.set(st.id, st);
          this.stanze.set(st.id, { s: st, area: a });
        }
        a.suGiu = new Map();       // stanza -> {su: [ids], giu: [ids]}
        for (const c of a.collegamenti) {
          const da = a.perId.get(c.da); const ad = a.perId.get(c.a);
          if (!da || !ad || da.z === ad.z) continue;
          const [basso, alto] = da.z < ad.z ? [da, ad] : [ad, da];
          if (!a.suGiu.has(basso.id)) a.suGiu.set(basso.id, { su: [], giu: [] });
          if (!a.suGiu.has(alto.id)) a.suGiu.set(alto.id, { su: [], giu: [] });
          a.suGiu.get(basso.id).su.push(alto.id);
          a.suGiu.get(alto.id).giu.push(basso.id);
        }
        this.aree.set(a.id, a);
      }
      this.disegnaSchede();
      const iniziale = !this.layoutVisto && this.opzioni.vista;
      const pref = iniziale || this.pref.vista;
      const vista = ricarica && this.vista && (this.vista === 'insieme' || this.aree.has(this.vista)) ? this.vista
        : (pref && (pref === 'insieme' || this.aree.has(pref)) ? pref : 'insieme');
      this.trasformazioni.clear();
      this.apri(vista);
      this.aggiornaAvviso();
      if (!this.layoutVisto && this.opzioni.stanza && this.stanze.has(Number(this.opzioni.stanza))) {
        this.vaiAStanza(Number(this.opzioni.stanza), true);
      }
      this.layoutVisto = true;
    }

    async leggiPosizioni() {
      clearTimeout(this.timerVivi);
      if (!this.vivo) return;
      const visibile = !document.hidden && this.radice.isConnected && this.radice.getClientRects().length > 0;
      if (visibile || this.statoVivo === 'attesa') {
        const r = await this.api('/api/posizioni');
        if (!this.vivo) return;
        if (r.ok && r.dati && Array.isArray(r.dati.giocatori)) {
          this.vivi = r.dati;
          this.statoVivo = 'ok';
          this.ultimoVivo = Date.now();
        } else {
          this.statoVivo = r.codice === 401 || r.codice === 403 ? 'sessione' : 'spento';
          if (this.statoVivo === 'sessione' || Date.now() - this.ultimoVivo > 3 * INTERVALLO) this.vivi = null;
        }
        this.aggiornaVivi();
      }
      this.timerVivi = setTimeout(() => this.leggiPosizioni(), INTERVALLO);
    }

    giocatori() {
      return (this.vivi && this.vivi.giocatori) || [];
    }

    // ------------------------------------------------------------- schede

    disegnaSchede() {
      const schede = [['insieme', 'Insieme', null]];
      const ultime = [];
      for (const c of this.layout.continenti || []) {
        for (const id of c.aree) {
          const a = this.aree.get(id);
          if (a) (a.stanze.length < 2 ? ultime : schede).push([id, a.nome, c.id]);
        }
      }
      schede.push(...ultime);
      this.elSchede.replaceChildren(...schede.map(([id, nome, cont]) => h('button', {
        type: 'button', role: 'tab', class: `mp-scheda${cont ? ' mp-cont-' + cont : ' mp-scheda-insieme'}`,
        'data-vista': id, 'aria-selected': 'false', onclick: () => this.apri(id),
      }, h('span', { class: 'mp-scheda-nome', testo: nome }), h('span', { class: 'mp-scheda-conta', 'data-conta': id }))));
    }

    apri(vista, livello) {
      if (this.vista && this.vista !== vista) this.ricordaTrasformazione();
      this.vista = vista;
      this.pref.vista = vista;
      scriviPref(this.pref);
      for (const b of this.elSchede.querySelectorAll('.mp-scheda')) {
        const sel = b.dataset.vista === vista;
        b.setAttribute('aria-selected', sel ? 'true' : 'false');
        b.classList.toggle('mp-scheda-attiva', sel);
        if (sel) b.scrollIntoView({ block: 'nearest', inline: 'nearest' });
      }
      if (vista === 'insieme') {
        this.disegnaInsieme();
      } else {
        const a = this.aree.get(vista);
        if (livello === undefined) livello = this.livelli.has(vista) ? this.livelli.get(vista) : (a.livelli.includes(0) ? 0 : a.livelli[0]);
        this.livelli.set(vista, livello);
        this.disegnaArea(a, livello);
      }
      this.disegnaLivelli();
      const chiave = this.chiaveVista();
      const t = this.trasformazioni.get(chiave);
      if (t) { this.t = Object.assign({}, t); this.mossa = true; this.applica(); } else this.adatta(false);
      this.aggiornaVivi();
    }

    chiaveVista() {
      return this.vista === 'insieme' ? 'insieme' : `${this.vista}@${this.livelli.get(this.vista)}`;
    }

    ricordaTrasformazione() {
      if (this.vista) this.trasformazioni.set(this.chiaveVista(), Object.assign({}, this.t));
    }

    cambiaLivello(z) {
      if (this.vista === 'insieme') return;
      this.ricordaTrasformazione();
      const tPrima = Object.assign({}, this.t);
      this.livelli.set(this.vista, z);
      this.disegnaArea(this.aree.get(this.vista), z);
      this.disegnaLivelli();
      // Stessa inquadratura fra un piano e l'altro: le scale restano allineate.
      const t = this.trasformazioni.get(this.chiaveVista());
      this.t = t ? Object.assign({}, t) : tPrima;
      this.applica();
      this.aggiornaVivi();
    }

    disegnaLivelli() {
      const a = this.vista !== 'insieme' ? this.aree.get(this.vista) : null;
      if (!a || a.livelli.length < 2) { this.elLivelli.hidden = true; this.elLivelli.replaceChildren(); return; }
      this.elLivelli.hidden = false;
      const z = this.livelli.get(a.id);
      const etichetta = (l) => (l === 0 ? 'Piano 0' : l > 0 ? `+${l}` : `−${-l}`);
      this.elLivelli.replaceChildren(h('span', { class: 'mp-livelli-titolo', testo: 'Piano' }),
        ...[...a.livelli].reverse().map((l) => h('button', {
          type: 'button', class: `mp-livello${l === z ? ' mp-livello-attivo' : ''}`, 'aria-pressed': l === z ? 'true' : 'false',
          title: l === 0 ? 'Piano principale' : (l > 0 ? `${l} piano sopra` : `${-l} piano sotto`),
          onclick: () => this.cambiaLivello(l),
        }, etichetta(l))));
    }

    // --------------------------------------------------------- disegno area

    centro(st) {
      return [MARGINE + st.x * CW + CW / 2, MARGINE + st.y * CH + CH / 2];
    }

    disegnaArea(a, z) {
      this.gVista.replaceChildren();
      this.segnalini.clear();
      this.svg.classList.remove('mp-svg-insieme');
      const larg = a.larghezza * CW;
      const alt = a.altezza * CH;
      const visibili = a.stanze.filter((st) => st.z === z);
      const occupate = new Set(visibili.map((st) => `${st.x},${st.y}`));


      // Grappoli (aree con più parti scollegate).
      if (a.gruppi && a.gruppi.length) {
        const gg = s('g', { class: 'mp-grappoli' });
        for (const g of a.gruppi) {
          const x = MARGINE + g.x0 * CW + 6; const y = MARGINE + g.y0 * CH + 4;
          gg.append(s('rect', { x, y, width: (g.x1 - g.x0 + 1) * CW - 12, height: (g.y1 - g.y0 + 1) * CH - 8, rx: 14, class: 'mp-grappolo' }));
          gg.append(s('text', { x: x + 12, y: y - 8, class: 'mp-grappolo-nome', testo: g.nome }));
        }
        this.gVista.append(gg);
      }

      // Collegamenti.
      const gStrade = s('g', { class: 'mp-collegamenti' });
      const gIngressi = s('g', { class: 'mp-ingressi' });
      for (const c of a.collegamenti) {
        const da = a.perId.get(c.da); const ad = a.perId.get(c.a);
        if (!da || !ad || da.z !== z || ad.z !== z) continue;
        const [x1, y1] = this.centro(da); const [x2, y2] = this.centro(ad);
        let d = `M ${x1} ${y1} L ${x2} ${y2}`;
        if (c.contraddetto) {
          const mx = (x1 + x2) / 2; const my = (y1 + y2) / 2;
          const lx = x2 - x1; const ly = y2 - y1; const l = Math.hypot(lx, ly) || 1;
          const curva = Math.min(140, l * 0.35);
          d = `M ${x1} ${y1} Q ${mx - ly / l * curva} ${my + lx / l * curva} ${x2} ${y2}`;
        }
        const strada = c.tipo === 'direzione' && da.tipo === 'via' && ad.tipo === 'via';
        const cls = ['mp-coll', `mp-coll-${c.tipo}`];
        if (strada) cls.push('mp-coll-strada');
        if (c.contraddetto) cls.push('mp-coll-storto');
        if (c.chiuso) cls.push('mp-coll-chiuso');
        const g = s('g', { class: cls.join(' ') });
        if (strada) g.append(s('path', { d, class: 'mp-strada-bordo' }));
        g.append(s('path', { d, class: 'mp-linea' }));
        if (c.chiuso) {
          const mx = (x1 + x2) / 2; const my = (y1 + y2) / 2;
          const ang = Math.atan2(y2 - y1, x2 - x1) * 180 / Math.PI;
          g.append(s('rect', { x: -3, y: -10, width: 6, height: 20, class: 'mp-porta', transform: `translate(${mx} ${my}) rotate(${ang})` }));
        }
        const nomi = c.nomi && c.nomi.length ? c.nomi.join(' / ') : '';
        g.append(s('title', { testo: `${da.nome} ↔ ${ad.nome}${nomi ? ' (' + nomi + ')' : ''}${c.chiuso ? ' — chiuso' : ''}${c.contraddetto ? ' — direzione fuori squadra' : ''}` }));
        (c.tipo === 'nome' ? gIngressi : gStrade).append(g);
      }
      this.gVista.append(gIngressi, gStrade);

      // Uscite verso altre aree.
      const gEsterne = s('g', { class: 'mp-esterne' });
      const usate = new Map();
      const etichettate = new Set();
      const est = { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity };
      const cx0 = MARGINE + larg / 2; const cy0 = MARGINE + alt / 2;
      for (const u of a.uscite_esterne) {
        const da = a.perId.get(u.da);
        if (!da || da.z !== z) continue;
        const altra = this.aree.get(u.area_a);
        const meta = this.stanze.get(u.a);
        const [cx, cy] = this.centro(da);
        let dir = null;
        const v = u.direzione && VETTORI[Object.keys(VETTORI).find((k) => VETTORI[k][0] === u.direzione[0] && VETTORI[k][1] === u.direzione[1])];
        if (u.direzione && (u.direzione[0] || u.direzione[1]) && v) dir = v;
        const prese = usate.get(da.id) || [];
        const presa = (x, y) => occupate.has(`${x},${y}`) || etichettate.has(`${x},${y}`);
        // La targa va nella prima cella libera lungo la direzione (al più a
        // quattro passi, in un grappolo fitto) e occupa la cella accanto.
        const zona = (o, d) => {
          const x = da.x + o[0] * d; const y = da.y + o[1] * d;
          return o[0] !== 0 ? [[x, y], [x + o[0], y]] : [[x - 1, y], [x, y], [x + 1, y]];
        };
        const approdo = (o) => {
          for (let d = 1; d <= 4; d++) if (!presa(da.x + o[0] * d, da.y + o[1] * d)) return d;
          return 5;
        };
        let passi = dir ? approdo(dir) : 5;
        if (!dir || prese.some((p) => p[0] === dir[0] && p[1] === dir[1]) || passi > 1) {
          // La direzione con più spazio libero per la targa, verso l'esterno
          // dell'area e lontana dalle altre uscite della stessa stanza.
          let migliore = null; let punti = -Infinity;
          for (const o of OTTO) {
            if (prese.some((p) => p[0] === o[0] && p[1] === o[1])) continue;
            const d = approdo(o);
            let p = 10 - 2.5 * (d - 1);
            p -= 3 * zona(o, d).filter(([x, y]) => presa(x, y)).length;
            p += (o[0] * (cx - cx0) / CW + o[1] * (cy - cy0) / CH) / Math.hypot(o[0], o[1]) / 3;
            for (const q of prese) if ((o[0] * q[0] + o[1] * q[1]) / Math.hypot(...o) / Math.hypot(...q) > 0.5) p -= 6;
            if (o[1] === 0) p += 1.2;
            if (dir && o[0] === dir[0] && o[1] === dir[1]) p += 2;
            if (p > punti) { punti = p; migliore = o; passi = d; }
          }
          dir = migliore || [1, 0];
        }
        passi = Math.min(passi, 4);
        prese.push(dir);
        usate.set(da.id, prese);
        for (const [x, y] of zona(dir, passi)) etichettate.add(`${x},${y}`);
        const [w, hh] = DIM[da.tipo] || DIM.stanza;
        const n = Math.hypot(dir[0], dir[1]);
        const ux = dir[0] / n; const uy = dir[1] / n;
        const tbord = Math.min(ux ? (w / 2) / Math.abs(ux) : Infinity, uy ? (hh / 2) / Math.abs(uy) : Infinity);
        const sx = cx + ux * (tbord + 4); const sy = cy + uy * (tbord + 4);
        const passo = Math.hypot(dir[0] * CW, dir[1] * CH) / n;
        const ex = sx + ux * (34 + (passi - 1) * passo); const ey = sy + uy * (30 + (passi - 1) * passo);
        const g = s('g', { class: `mp-esterna mp-cont-${altra ? altra.continente : 'veglia'}${u.chiusa ? ' mp-esterna-chiusa' : ''}`, tabindex: 0, role: 'button',
          'aria-label': `Uscita ${u.nome} verso ${altra ? altra.nome : u.area_a}` });
        g.append(s('path', { d: `M ${sx} ${sy} L ${ex} ${ey}`, class: 'mp-esterna-linea', 'marker-end': 'url(#mp-punta)' }));
        const testo1 = `→ ${altra ? altra.nome : u.area_a}`;
        const testo2 = `${u.nome || ''}${meta ? ' · ' + meta.s.nome : ''}`;
        const t2 = testo2.length > 34 ? testo2.slice(0, 33) + '…' : testo2;
        const lw = Math.max(testo1.length * 7.4, t2.length * 5.9) + 20;
        let lx = ex + ux * 6; let ly = ey + uy * 6;
        if (Math.abs(ux) < 0.3) lx -= lw / 2; else if (ux < 0) lx -= lw;
        if (Math.abs(uy) < 0.3) ly -= 18; else if (uy < 0) ly -= 36;
        const targa = s('g', { class: 'mp-esterna-etichetta', 'data-ax': ex, 'data-ay': ey,
          'data-bx': lx - ex, 'data-by': ly - ey, 'data-w': lw, 'data-h': 36, 'data-pr': 1000 });
        est.x0 = Math.min(est.x0, lx); est.y0 = Math.min(est.y0, ly);
        est.x1 = Math.max(est.x1, lx + lw); est.y1 = Math.max(est.y1, ly + 36);
        targa.append(s('rect', { x: lx, y: ly, width: lw, height: 36, rx: 8, class: 'mp-esterna-targa' }));
        targa.append(s('text', { x: lx + 10, y: ly + 15, class: 'mp-esterna-testo', testo: testo1 }));
        targa.append(s('text', { x: lx + 10, y: ly + 29, class: 'mp-esterna-nota', testo: t2 }));
        g.append(targa);
        g.append(s('title', { testo: `Uscita «${u.nome}»${u.nome_en ? ' (' + u.nome_en + ')' : ''} verso ${altra ? altra.nome : u.area_a}: ${meta ? meta.s.nome : '#' + u.a}${u.chiusa ? ' — chiusa' : ''}. Clic per andarci.` }));
        const vai = (ev) => { ev.stopPropagation(); this.vaiAStanza(u.a, true); };
        g.addEventListener('click', vai);
        g.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); vai(ev); } });
        gEsterne.append(g);
      }

      // Foglio, reticolo, cornice e coordinate.
      const foglio = s('g', { class: 'mp-foglio' });
      // La cornice abbraccia la griglia e le targhe delle uscite.
      const fx = Math.min(MARGINE - 70, est.x0 - 24); const fy = Math.min(MARGINE - 70, est.y0 - 24);
      const fw = Math.max(MARGINE + larg + 70, est.x1 + 24) - fx; const fh = Math.max(MARGINE + alt + 70, est.y1 + 24) - fy;
      foglio.append(
        s('rect', { x: fx - 30, y: fy - 120, width: fw + 60, height: fh + 196, class: 'mp-foglio-fondo', rx: 6 }),
        s('rect', { x: fx - 30, y: fy - 120, width: fw + 60, height: fh + 196, class: 'mp-foglio-grana', filter: 'url(#mp-grana)', rx: 6 }),
        s('rect', { x: fx, y: fy, width: fw, height: fh, fill: 'url(#mp-reticolo)' }),
        s('rect', { x: fx, y: fy, width: fw, height: fh, fill: 'url(#mp-reticolo-grosso)' }),
        s('rect', { x: fx, y: fy, width: fw, height: fh, class: 'mp-cornice' }),
        s('rect', { x: fx - 9, y: fy - 9, width: fw + 18, height: fh + 18, class: 'mp-cornice-esterna' }));
      for (let i = 0; i < a.larghezza; i++) {
        const x = MARGINE + i * CW + CW / 2;
        foglio.append(s('text', { x, y: fy - 18, class: 'mp-coord', testo: colonna(i) }));
        foglio.append(s('text', { x, y: fy + fh + 30, class: 'mp-coord', testo: colonna(i) }));
        foglio.append(s('line', { x1: x, x2: x, y1: fy, y2: fy + 8, class: 'mp-tacca' }));
        foglio.append(s('line', { x1: x, x2: x, y1: fy + fh, y2: fy + fh - 8, class: 'mp-tacca' }));
      }
      for (let j = 0; j < a.altezza; j++) {
        const y = MARGINE + j * CH + CH / 2;
        foglio.append(s('text', { x: fx - 22, y: y + 5, class: 'mp-coord', testo: String(j + 1) }));
        foglio.append(s('text', { x: fx + fw + 22, y: y + 5, class: 'mp-coord', testo: String(j + 1) }));
        foglio.append(s('line', { x1: fx, x2: fx + 8, y1: y, y2: y, class: 'mp-tacca' }));
        foglio.append(s('line', { x1: fx + fw, x2: fx + fw - 8, y1: y, y2: y, class: 'mp-tacca' }));
      }
      // Cartiglio.
      const cont = (this.layout.continenti || []).find((c) => c.aree.includes(a.id));
      const piani = a.livelli.length > 1 ? ` · ${a.livelli.length} piani (mostrato: ${z === 0 ? 'principale' : (z > 0 ? '+' + z : '−' + (-z))})` : '';
      foglio.append(
        s('text', { x: fx, y: fy - 66, class: 'mp-titolo', testo: a.nome }),
        s('text', { x: fx, y: fy - 42, class: 'mp-sottotitolo',
          testo: `${a.nome_en && a.nome_en !== a.nome ? a.nome_en + ' · ' : ''}${cont ? cont.nome + ' · ' : ''}${luoghi(a.stanze.length)}${piani}` }),
        s('text', { x: fx + fw, y: fy + fh + 58, class: 'mp-ex-libris', testo: 'Miskatonic University · Archivio cartografico' }));
      this.gVista.prepend(foglio);

      // Stanze.
      const gStanze = s('g', { class: 'mp-stanze' });
      this.gEtichette = s('g', { class: 'mp-etichette' });
      for (const st of visibili) gStanze.append(this.disegnaStanza(a, st));
      this.gVista.append(gStanze, this.gEtichette, gEsterne);
      this.gSegnalini = s('g', { class: 'mp-segnalini' });
      this.gVista.append(this.gSegnalini);
      this.controscalati = [...this.gVista.querySelectorAll('[data-ax]')].map((el) => {
        const d = el.dataset;
        const w = Number(d.w); const hh = Number(d.h);
        return { el, ax: Number(d.ax), ay: Number(d.ay), w, h: hh, pr: Number(d.pr || 0),
          bx: d.bx !== undefined ? Number(d.bx) : -w / 2, by: d.by !== undefined ? Number(d.by) : -hh / 2 };
      }).sort((p, q) => q.pr - p.pr);
      this.scalaEtichette = null;
      this.elCartiglio.querySelector('strong').textContent = a.nome;
      this.elCartiglio.querySelector('span').textContent = `${cont ? cont.nome + ' · ' : ''}${luoghi(a.stanze.length)}${a.livelli.length > 1 ? ' · piano ' + (z === 0 ? '0' : (z > 0 ? '+' + z : '−' + (-z))) : ''}`;
      this.bbox = { x0: fx - 40, y0: fy - 100, x1: fx + fw + 40, y1: fy + fh + 66 };
      if (this.selezionata) this.evidenziaSelezione();
    }

    disegnaStanza(a, st) {
      const [cx, cy] = this.centro(st);
      const [w, hh] = DIM[st.tipo] || DIM.stanza;
      const cls = ['mp-stanza', `mp-t-${st.tipo}`];
      if (st.partenza) cls.push('mp-partenza');
      const g = s('g', { class: cls.join(' '), transform: `translate(${cx} ${cy})`, 'data-id': st.id, tabindex: 0, role: 'button',
        'aria-label': `${st.nome}${st.nome_en ? ' (' + st.nome_en + ')' : ''}` });
      g.append(s('rect', { x: -w / 2 + 2.5, y: -hh / 2 + 3.5, width: w, height: hh, rx: st.tipo === 'via' ? 20 : 4, class: 'mp-ombra' }));
      g.append(s('rect', { x: -w / 2, y: -hh / 2, width: w, height: hh, rx: st.tipo === 'via' ? 20 : 4, class: 'mp-r' }));
      if (st.tipo === 'edificio') {
        g.append(s('path', { d: `M ${-w / 2 + 4} ${-hh / 2 + 5} H ${w / 2 - 4}`, class: 'mp-tetto' }));
      }
      if (st.tipo === 'via') {
        // Il nome delle vie sta in uno strato a parte, sopra a tutto, e
        // cresce quando ci si allontana (come sulle carte stradali).
        const righe = avvolgi(st.nome, 17, 2);
        const grado = a.collegamenti.filter((c) => c.da === st.id || c.a === st.id).length;
        const et = s('g', { class: 'mp-etichetta-via', 'data-ax': cx, 'data-ay': cy, 'data-pr': grado * 10 + (st.partenza ? 5 : 0),
          'data-w': Math.max(...righe.map((r) => r.length)) * 6.4 + 8, 'data-h': righe.length * 12.5 + 4 });
        const t = s('text', { class: 'mp-n-via' });
        righe.forEach((r, i) => t.append(s('tspan', { x: cx, y: cy + (i - (righe.length - 1) / 2) * 12.5 + 4, testo: r })));
        et.append(t);
        this.gEtichette.append(et);
      } else {
        const righe = avvolgi(st.nome, 20, 3);
        const t = s('text', { class: 'mp-n' });
        const passo = 12;
        righe.forEach((r, i) => t.append(s('tspan', { x: 0, y: (i - (righe.length - 1) / 2) * passo + 4 + (st.tipo === 'edificio' ? 1.5 : 0), testo: r })));
        g.append(t);
      }
      if (st.partenza) g.append(s('path', { d: 'M 0 -6 L 1.8 -1.8 L 6 0 L 1.8 1.8 L 0 6 L -1.8 1.8 L -6 0 L -1.8 -1.8 Z', class: 'mp-stella', transform: `translate(${-w / 2 + 2} ${-hh / 2 + 2})` }));
      const sg = a.suGiu.get(st.id);
      if (sg) {
        let off = 0;
        for (const [verso, ids, segno] of [['su', sg.su, 'M -5 3 L 0 -4 L 5 3 Z'], ['giu', sg.giu, 'M -5 -3 L 0 4 L 5 -3 Z']]) {
          if (!ids.length) continue;
          const dest = a.perId.get(ids[0]);
          const b = s('g', { class: `mp-scala mp-scala-${verso}`, transform: `translate(${w / 2 - 12 - off} ${-hh / 2})`, role: 'button', tabindex: 0,
            'aria-label': verso === 'su' ? 'Vai al piano di sopra' : 'Vai al piano di sotto' });
          b.append(s('circle', { r: 9 }), s('path', { d: segno }));
          b.append(s('title', { testo: `${verso === 'su' ? 'Sopra' : 'Sotto'}: ${ids.map((i) => (a.perId.get(i) || {}).nome).join(', ')} — clic per cambiare piano` }));
          b.addEventListener('click', (ev) => { ev.stopPropagation(); this.cambiaLivello(dest.z); this.selezionaStanza(dest.id); });
          g.append(b);
          off += 21;
        }
      }
      g.append(s('g', { class: 'mp-conte', transform: `translate(${w / 2} ${hh / 2})` }));
      g.append(s('title', { testo: `${st.nome}${st.nome_en ? ' — ' + st.nome_en : ''} (#${st.id})` }));
      g.addEventListener('click', (ev) => { if (!this.trascinato) { ev.stopPropagation(); this.selezionaStanza(st.id); } });
      g.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); this.selezionaStanza(st.id); } });
      return g;
    }

    // ------------------------------------------------------ vista d'insieme

    disegnaInsieme() {
      this.gVista.replaceChildren();
      this.segnalini.clear();
      this.gSegnalini = null;
      this.controscalati = [];
      this.svg.classList.add('mp-svg-insieme');
      const W = 280; const H = 214; const PASSO_Y = H + 56; const PASSO_X = W + 230;
      const continenti = this.layout.continenti || [];
      const carte = new Map();
      const gCont = s('g', { class: 'mp-continenti' });
      const gLegami = s('g', { class: 'mp-legami' });
      const gCarte = s('g', { class: 'mp-carte' });
      let maxY = 0;
      continenti.forEach((c, ci) => {
        const x = ci * PASSO_X;
        const n = c.aree.length;
        const altezza = n * PASSO_Y - 56;
        // Centrate in verticale rispetto alla colonna più alta.
        carte.set(c.id, { x, n, altezza });
        maxY = Math.max(maxY, altezza);
      });
      continenti.forEach((c, ci) => {
        const col = carte.get(c.id);
        const y0 = (maxY - col.altezza) / 2;
        gCont.append(s('rect', { x: col.x - 34, y: y0 - 86, width: W + 68, height: col.altezza + 120, rx: 26, class: `mp-continente mp-cont-${c.id}` }));
        gCont.append(s('text', { x: col.x + W / 2, y: y0 - 50, class: 'mp-continente-nome', testo: c.nome }));
        gCont.append(s('text', { x: col.x + W / 2, y: y0 - 30, class: 'mp-continente-en', testo: c.nome_en }));
        c.aree.forEach((id, i) => {
          const a = this.aree.get(id);
          if (!a) return;
          const pos = { x: col.x, y: y0 + i * PASSO_Y, w: W, h: H, ci };
          carte.set(id, pos);
          gCarte.append(this.cartaArea(a, pos));
        });
      });
      for (const p of this.layout.panorama || []) {
        const A = carte.get(p.da); const B = carte.get(p.a);
        if (!A || !B) continue;
        let d; let mx; let my;
        if (A.ci === B.ci) {
          const [alto, basso] = A.y < B.y ? [A, B] : [B, A];
          const sinistra = A.ci === 0 && continenti.length > 1;
          const x = sinistra ? alto.x : alto.x + alto.w; const y1 = alto.y + alto.h / 2; const y2 = basso.y + basso.h / 2;
          const sp = (sinistra ? -1 : 1) * (60 + (basso.y - alto.y) / PASSO_Y * 24);
          d = `M ${x} ${y1} C ${x + sp} ${y1}, ${x + sp} ${y2}, ${x} ${y2}`;
          mx = x + sp * 0.75; my = (y1 + y2) / 2;
        } else {
          const [sx, dx] = A.x < B.x ? [A, B] : [B, A];
          const x1 = sx.x + sx.w; const y1 = sx.y + sx.h / 2; const x2 = dx.x; const y2 = dx.y + dx.h / 2;
          d = `M ${x1} ${y1} C ${x1 + 110} ${y1}, ${x2 - 110} ${y2}, ${x2} ${y2}`;
          mx = (x1 + x2) / 2; my = (y1 + y2) / 2;
        }
        const g = s('g', { class: `mp-legame${A.ci !== B.ci ? ' mp-legame-varco' : ''}` });
        g.append(s('path', { d, class: 'mp-legame-ombra' }), s('path', { d, class: 'mp-legame-linea' }));
        g.append(s('circle', { cx: mx, cy: my, r: 12, class: 'mp-legame-nodo' }));
        g.append(s('text', { x: mx, y: my + 4, class: 'mp-legame-n', testo: String(p.n) }));
        const da = this.aree.get(p.da); const ad = this.aree.get(p.a);
        g.append(s('title', { testo: `${da.nome} ↔ ${ad.nome}: ${p.n} passaggi` }));
        gLegami.append(g);
      }
      this.gVista.append(gCont, gLegami, gCarte);
      this.carte = carte;
      const larghezza = continenti.length * PASSO_X - (PASSO_X - W);
      this.gVista.prepend(
        s('text', { x: larghezza / 2, y: -150, class: 'mp-insieme-titolo', testo: 'Le terre conosciute' }),
        s('text', { x: larghezza / 2, y: -122, class: 'mp-insieme-sotto', testo: 'Clic su un’area per aprirne la mappa · i numeri sono i passaggi fra le aree' }));
      this.bbox = { x0: -80, y0: -190, x1: larghezza + 80, y1: maxY + 60 };
    }

    cartaArea(a, pos) {
      const g = s('g', { class: `mp-carta mp-cont-${a.continente}`, transform: `translate(${pos.x} ${pos.y})`, tabindex: 0, role: 'button',
        'aria-label': `Apri la mappa: ${a.nome}` });
      g.append(s('rect', { x: 4, y: 6, width: pos.w, height: pos.h, rx: 10, class: 'mp-ombra' }));
      g.append(s('rect', { width: pos.w, height: pos.h, rx: 10, class: 'mp-carta-fondo' }));
      g.append(s('rect', { x: 7, y: 7, width: pos.w - 14, height: pos.h - 14, rx: 6, class: 'mp-carta-filetto' }));
      g.append(s('text', { x: 16, y: 32, class: 'mp-carta-nome', testo: a.nome }));
      g.append(s('text', { x: 16, y: 50, class: 'mp-carta-en', testo: a.nome_en && a.nome_en !== a.nome ? a.nome_en : ' ' }));
      // Miniatura.
      const mx = 16; const my = 62; const mw = pos.w - 32; const mh = pos.h - 62 - 34;
      const sc = Math.min(mw / (a.larghezza * CW), mh / (a.altezza * CH), 0.16);
      const ox = mx + (mw - a.larghezza * CW * sc) / 2; const oy = my + (mh - a.altezza * CH * sc) / 2;
      const z0 = a.livelli.includes(0) ? 0 : a.livelli[0];
      const mini = s('g', { class: 'mp-mini' });
      for (const c of a.collegamenti) {
        const da = a.perId.get(c.da); const ad = a.perId.get(c.a);
        if (!da || !ad || da.z !== z0 || ad.z !== z0) continue;
        mini.append(s('line', {
          x1: ox + (da.x + 0.5) * CW * sc, y1: oy + (da.y + 0.5) * CH * sc,
          x2: ox + (ad.x + 0.5) * CW * sc, y2: oy + (ad.y + 0.5) * CH * sc, class: `mp-mini-${c.tipo}`,
        }));
      }
      const rw = Math.max(2.5, CW * sc * 0.78); const rh = Math.max(2, CH * sc * 0.42);
      for (const st of a.stanze) {
        if (st.z !== z0) continue;
        mini.append(s('rect', { x: ox + (st.x + 0.5) * CW * sc - rw / 2, y: oy + (st.y + 0.5) * CH * sc - rh / 2, width: rw, height: rh, rx: Math.min(2, rh / 2), class: `mp-mini-${st.tipo}` }));
      }
      g.append(mini);
      a.mini = { ox, oy, sc, z0 };
      const piani = a.livelli.length > 1 ? ` · ${a.livelli.length} piani` : '';
      g.append(s('text', { x: 16, y: pos.h - 16, class: 'mp-carta-info', testo: `${luoghi(a.stanze.length)}${piani}` }));
      const gg = s('g', { class: 'mp-carta-gioc', transform: `translate(${pos.w - 16} ${pos.h - 20})` });
      gg.append(s('circle', { r: 5, cx: -8, cy: -4 }), s('text', { x: -18, y: 0, 'data-conta-area': a.id, testo: '' }));
      g.append(gg);
      g.append(s('g', { class: 'mp-mini-gioc', 'data-mini': a.id }));
      const vai = () => { if (!this.trascinato) this.apri(a.id); };
      g.addEventListener('click', vai);
      g.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); vai(); } });
      return g;
    }

    // ------------------------------------------------------- pan e zoom

    applica() {
      const { k, x, y } = this.t;
      this.gVista.setAttribute('transform', `translate(${x} ${y}) scale(${k})`);
      this.svg.classList.toggle('mp-lontano', k < 0.5);
      this.svg.classList.toggle('mp-lontanissimo', k < 0.3);
      this.svg.classList.toggle('mp-vicino', k > 1.25);
      const sc = limita(0.95 / k, 1, 2.8);
      if (sc !== this.scalaSegnalini) {
        this.scalaSegnalini = sc;
        for (const m of this.segnalini.values()) m.interno.setAttribute('transform', `scale(${sc})`);
      }
      // Etichette delle vie e delle uscite: da lontano restano leggibili
      // (crescono in proporzione) e si nascondono quelle che si
      // sovrapporrebbero, a partire dalle meno importanti.
      const se = Math.round(limita(0.8 / k, 1, 4) * 20) / 20;
      if (se !== this.scalaEtichette && this.controscalati) {
        this.scalaEtichette = se;
        const posati = [];
        const pad = 3 / k;
        for (const e of this.controscalati) {
          e.el.setAttribute('transform', se === 1 ? '' : `translate(${e.ax} ${e.ay}) scale(${se}) translate(${-e.ax} ${-e.ay})`);
          if (se === 1) { e.el.classList.remove('mp-nascosta'); continue; }
          const b = [e.ax + e.bx * se, e.ay + e.by * se, e.w * se, e.h * se];
          const urta = posati.some((q) => b[0] < q[0] + q[2] + pad && q[0] < b[0] + b[2] + pad && b[1] < q[1] + q[3] + pad && q[1] < b[1] + b[3] + pad);
          e.el.classList.toggle('mp-nascosta', urta);
          if (!urta) posati.push(b);
        }
      }
    }

    dimensioni() {
      const b = this.svg.getBoundingClientRect();
      return [b.width, b.height, b];
    }

    adatta(animata) {
      const [vw, vh] = this.dimensioni();
      if (!vw || !vh || !this.bbox) { this.attesaAdatta = true; return; }
      const bw = this.bbox.x1 - this.bbox.x0; const bh = this.bbox.y1 - this.bbox.y0;
      let k = Math.min(vw / bw, vh / bh) * 0.96;
      k = limita(k, ZOOM_MIN, this.vista === 'insieme' ? 1.4 : 1.1);
      const x = (vw - bw * k) / 2 - this.bbox.x0 * k;
      const y = (vh - bh * k) / 2 - this.bbox.y0 * k;
      this.mossa = false;
      this.attesaAdatta = false;
      if (animata) this.animaA({ k, x, y }); else { this.t = { k, x, y }; this.applica(); }
    }

    zoomA(k, px, py) {
      k = limita(k, ZOOM_MIN, ZOOM_MAX);
      const f = k / this.t.k;
      this.t = { k, x: px - (px - this.t.x) * f, y: py - (py - this.t.y) * f };
      this.applica();
    }

    zoomPasso(f) {
      this.mossa = true;
      const [vw, vh] = this.dimensioni();
      const k = limita(this.t.k * f, ZOOM_MIN, ZOOM_MAX);
      const g = k / this.t.k;
      this.animaA({ k, x: vw / 2 - (vw / 2 - this.t.x) * g, y: vh / 2 - (vh / 2 - this.t.y) * g }, 220);
    }

    animaA(meta, ms = 450) {
      cancelAnimationFrame(this.animazione);
      const da = Object.assign({}, this.t);
      const t0 = performance.now();
      const passo = (ora) => {
        const p = limita((ora - t0) / ms, 0, 1);
        const e = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
        // Zoom in scala logaritmica: più naturale.
        const k = Math.exp(Math.log(da.k) + (Math.log(meta.k) - Math.log(da.k)) * e);
        this.t = { k, x: da.x + (meta.x - da.x) * e, y: da.y + (meta.y - da.y) * e };
        this.applica();
        if (p < 1) this.animazione = requestAnimationFrame(passo);
      };
      this.animazione = requestAnimationFrame(passo);
      // Senza fotogrammi (scheda in secondo piano) si arriva comunque alla meta.
      clearTimeout(this.fineAnimazione);
      const id = this.animazione;
      this.fineAnimazione = setTimeout(() => {
        if (this.animazione === id) { cancelAnimationFrame(id); this.t = Object.assign({}, meta); this.applica(); }
      }, ms + 250);
    }

    centraSu(px, py, kMin = 0.85) {
      const [vw, vh] = this.dimensioni();
      if (!vw || !vh) { this.attesaCentro = [px, py, kMin]; return; }
      this.attesaCentro = null;
      const k = Math.max(this.t.k, kMin);
      this.mossa = true;
      this.animaA({ k, x: vw / 2 - px * k, y: vh / 2 - py * k });
    }

    attivaGesti() {
      const sv = this.svg;
      const punti = new Map();
      let inizio = null;
      sv.addEventListener('wheel', (ev) => {
        ev.preventDefault();
        cancelAnimationFrame(this.animazione);
        this.mossa = true;
        const b = sv.getBoundingClientRect();
        const d = ev.deltaMode === 1 ? ev.deltaY * 33 : ev.deltaY;
        this.zoomA(this.t.k * Math.exp(-d * 0.0016), ev.clientX - b.left, ev.clientY - b.top);
      }, { passive: false });
      sv.addEventListener('pointerdown', (ev) => {
        if (ev.button !== 0 && ev.pointerType === 'mouse') return;
        cancelAnimationFrame(this.animazione);
        punti.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
        this.trascinato = false;
        inizio = { t: Object.assign({}, this.t), punti: new Map([...punti].map(([k, v]) => [k, Object.assign({}, v)])) };
        if (punti.size === 1) inizio.x = ev.clientX, inizio.y = ev.clientY;
      });
      sv.addEventListener('pointermove', (ev) => {
        if (!punti.has(ev.pointerId)) return;
        punti.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
        const b = sv.getBoundingClientRect();
        if (punti.size === 1 && inizio && inizio.punti.size === 1) {
          const dx = ev.clientX - inizio.x; const dy = ev.clientY - inizio.y;
          if (!this.trascinato && Math.hypot(dx, dy) > 4) {
            this.trascinato = true;
            this.mossa = true;
            try { sv.setPointerCapture(ev.pointerId); } catch (e) { /* niente */ }
            sv.classList.add('mp-trascina');
          }
          if (this.trascinato) { this.t = { k: inizio.t.k, x: inizio.t.x + dx, y: inizio.t.y + dy }; this.applica(); }
        } else if (punti.size === 2) {
          const [p1, p2] = [...punti.values()];
          const ids = [...punti.keys()];
          const q1 = inizio.punti.get(ids[0]); const q2 = inizio.punti.get(ids[1]);
          if (!q1 || !q2) { inizio = { t: Object.assign({}, this.t), punti: new Map([...punti].map(([k, v]) => [k, Object.assign({}, v)])) }; return; }
          this.trascinato = true;
          this.mossa = true;
          const d0 = Math.hypot(q1.x - q2.x, q1.y - q2.y) || 1;
          const d1 = Math.hypot(p1.x - p2.x, p1.y - p2.y);
          const m0 = { x: (q1.x + q2.x) / 2 - b.left, y: (q1.y + q2.y) / 2 - b.top };
          const m1 = { x: (p1.x + p2.x) / 2 - b.left, y: (p1.y + p2.y) / 2 - b.top };
          const k = limita(inizio.t.k * d1 / d0, ZOOM_MIN, ZOOM_MAX);
          const f = k / inizio.t.k;
          this.t = { k, x: m1.x - (m0.x - inizio.t.x) * f, y: m1.y - (m0.y - inizio.t.y) * f };
          this.applica();
        }
      });
      const fine = (ev) => {
        if (!punti.has(ev.pointerId)) return;
        punti.delete(ev.pointerId);
        sv.classList.remove('mp-trascina');
        if (punti.size) {
          inizio = { t: Object.assign({}, this.t), punti: new Map([...punti].map(([k, v]) => [k, Object.assign({}, v)])) };
          const p = [...punti.values()][0];
          inizio.x = p.x; inizio.y = p.y;
        }
        // Il clic che segue un trascinamento non seleziona niente.
        if (this.trascinato) setTimeout(() => { this.trascinato = false; }, 0);
      };
      sv.addEventListener('pointerup', fine);
      sv.addEventListener('pointercancel', fine);
      sv.addEventListener('click', () => { if (!this.trascinato) this.chiudiRisultati(); });
      sv.addEventListener('dblclick', (ev) => {
        const b = sv.getBoundingClientRect();
        this.zoomA(this.t.k * 1.6, ev.clientX - b.left, ev.clientY - b.top);
      });
    }

    // ------------------------------------------------------------ dal vivo

    aggiornaVivi() {
      this.aggiornaAvviso();
      this.aggiornaSchedeConte();
      this.aggiornaConnessi();
      if (!this.secDettaglio.hidden && this.selezionata !== null && this.elScelta && document.activeElement !== this.elScelta) {
        const x = this.stanze.get(this.selezionata);
        if (x) this.riempiScelta(x.s);
      }
      if (this.vista === 'insieme') this.aggiornaInsiemeVivo();
      else this.aggiornaAreaViva();
    }

    aggiornaAvviso() {
      const el = this.elAvviso;
      const testo = el.querySelector('.mp-avviso-testo');
      el.className = 'mp-avviso';
      if (this.statoVivo === 'ok') {
        const n = this.giocatori().length;
        el.classList.add('mp-avviso-ok');
        testo.textContent = `dal vivo · ${n} ${n === 1 ? 'connesso' : 'connessi'} · ${ora(this.ultimoVivo)}`;
        el.title = 'Posizioni aggiornate ogni 5 secondi';
      } else if (this.statoVivo === 'sessione') {
        el.classList.add('mp-avviso-spento');
        testo.textContent = 'sessione scaduta: dati vivi sospesi';
        el.title = 'Accedi di nuovo al pannello';
      } else if (this.statoVivo === 'spento') {
        el.classList.add('mp-avviso-spento');
        testo.textContent = this.ultimoVivo ? `dati vivi non disponibili · ultimi alle ${ora(this.ultimoVivo)}` : 'gioco non raggiungibile: mappa statica';
        el.title = 'L’API di regia non risponde: la mappa resta consultabile';
      } else {
        el.classList.add('mp-avviso-attesa');
        testo.textContent = 'collegamento…';
      }
      if (this.layout && this.layout.dal_vivo === false) {
        el.classList.add('mp-avviso-copia');
        el.title = (this.layout.avviso || 'Mappa dall’ultima copia salvata') + '. ' + el.title;
      }
    }

    contaPerArea() {
      const conta = new Map();
      for (const g of this.giocatori()) {
        const x = this.stanze.get(g.stanza_id);
        if (x) conta.set(x.area.id, (conta.get(x.area.id) || 0) + 1);
      }
      return conta;
    }

    aggiornaSchedeConte() {
      const conta = this.contaPerArea();
      let tot = 0;
      for (const el of this.elSchede.querySelectorAll('[data-conta]')) {
        const id = el.dataset.conta;
        const n = id === 'insieme' ? this.giocatori().length : (conta.get(id) || 0);
        tot += n;
        el.textContent = n ? String(n) : '';
        el.title = n ? `${n} ${n === 1 ? 'giocatore' : 'giocatori'}` : '';
      }
      return tot;
    }

    aggiornaConnessi() {
      const lista = [...this.giocatori()].sort((a, b) => String(a.nome).localeCompare(String(b.nome), 'it'));
      this.elConnessiTitolo.querySelector('.mp-conta-connessi').textContent = this.statoVivo === 'ok' ? String(lista.length) : '–';
      if (!lista.length) {
        this.elConnessi.replaceChildren(h('li', { class: 'mp-vuoto', testo: this.statoVivo === 'ok' ? 'Nessun giocatore connesso.' : 'Dati vivi non disponibili.' }));
        return;
      }
      this.elConnessi.replaceChildren(...lista.map((g) => {
        const x = this.stanze.get(g.stanza_id);
        const f = g.hp_max ? limita(g.hp / g.hp_max, 0, 1) : 1;
        const lingua = g.lingua === 'en' ? 'en' : 'it';
        return h('li', {},
          h('button', { type: 'button', class: `mp-connesso mp-l-${lingua}${g.in_combattimento ? ' mp-in-lotta' : ''}`, onclick: () => this.vaiAGiocatore(g.personaggio_id),
            title: `Vai a ${g.nome}` },
          h('span', { class: 'mp-connesso-gettone', testo: (g.nome || '?').slice(0, 1).toUpperCase() }),
          h('span', { class: 'mp-connesso-corpo' },
            h('span', { class: 'mp-connesso-riga' },
              h('strong', { testo: g.nome }),
              h('span', { class: 'mp-connesso-lingua', testo: lingua.toUpperCase() }),
              g.livello !== undefined && g.livello !== null ? h('span', { class: 'mp-connesso-liv', testo: `liv. ${g.livello}` }) : null,
              g.in_combattimento ? h('span', { class: 'mp-connesso-lotta', title: 'In combattimento', testo: '⚔' }) : null),
            h('span', { class: 'mp-connesso-dove', testo: x ? `${x.area.nome} · ${x.s.nome}` : (g.stanza_id ? `stanza #${g.stanza_id}` : 'fuori dal mondo') }),
            h('span', { class: 'mp-barra-salute', title: `Salute ${g.hp ?? '?'}/${g.hp_max ?? '?'}` },
              h('span', { style: `width:${Math.round(f * 100)}%;background:${colSalute(f)}` })))));
      }));
    }

    aggiornaInsiemeVivo() {
      const conta = this.contaPerArea();
      for (const el of this.gVista.querySelectorAll('[data-conta-area]')) {
        const n = conta.get(el.dataset.contaArea) || 0;
        el.textContent = n ? `${n} ${n === 1 ? 'connesso' : 'connessi'}` : 'nessuno';
        el.parentNode.classList.toggle('mp-carta-gioc-attivo', n > 0);
      }
      for (const g of this.gVista.querySelectorAll('[data-mini]')) {
        const a = this.aree.get(g.dataset.mini);
        g.replaceChildren();
        if (!a || !a.mini) continue;
        for (const p of this.giocatori()) {
          const x = this.stanze.get(p.stanza_id);
          if (!x || x.area !== a) continue;
          const st = x.s;
          const lingua = p.lingua === 'en' ? 'en' : 'it';
          g.append(s('circle', { cx: a.mini.ox + (st.x + 0.5) * CW * a.mini.sc, cy: a.mini.oy + (st.y + 0.5) * CH * a.mini.sc, r: 4.5,
            class: `mp-mini-punto mp-l-${lingua}${st.z !== a.mini.z0 ? ' mp-mini-altro-piano' : ''}` }));
        }
      }
    }

    aggiornaAreaViva() {
      const a = this.aree.get(this.vista);
      if (!a || !this.gSegnalini) return;
      const z = this.livelli.get(a.id);
      // Conte di mostri e PNG.
      const mostri = new Map(); const png = new Map();
      if (this.vivi) {
        for (const m of this.vivi.mostri || []) mostri.set(m.stanza_id, (mostri.get(m.stanza_id) || []).concat(m));
        for (const n of this.vivi.npc || []) png.set(n.stanza_id, (png.get(n.stanza_id) || []).concat(n));
      }
      for (const g of this.gVista.querySelectorAll('.mp-stanza')) {
        const id = Number(g.dataset.id);
        const st = a.perId.get(id);
        const conte = g.querySelector('.mp-conte');
        conte.replaceChildren();
        let x = -6;
        const mm = mostri.get(id) || [];
        const pp = png.get(id);
        const nPng = pp ? pp.length : (this.vivi ? 0 : (st && st.npc) || 0);
        if (this.pref.mostri && mm.length) {
          const aggr = mm.some((m) => m.aggressivo);
          const b = s('g', { class: `mp-conta mp-conta-mostri${aggr ? ' mp-aggressivi' : ''}`, transform: `translate(${x} 0)` });
          b.append(s('path', { d: 'M 0 -9 L 9 0 L 0 9 L -9 0 Z' }), s('text', { y: 3.5, testo: String(mm.length) }));
          b.append(s('title', { testo: mm.map((m) => `${m.nome} (liv. ${m.livello ?? '?'}, ${m.hp ?? '?'}/${m.hp_max ?? '?'})${m.aggressivo ? ' — aggressivo' : ''}`).join('\n') }));
          conte.append(b);
          x -= 22;
        }
        if (this.pref.png && nPng) {
          const b = s('g', { class: `mp-conta mp-conta-png${pp ? '' : ' mp-conta-statica'}`, transform: `translate(${x} 0)` });
          b.append(s('circle', { r: 8.5 }), s('text', { y: 3.5, testo: String(nPng) }));
          b.append(s('title', { testo: pp ? pp.map((n) => `${n.nome}${n.ruolo ? ' — ' + n.ruolo : ''}`).join('\n') : `${nPng} PNG (dati statici)` }));
          conte.append(b);
        }
      }
      // Segnalini dei giocatori.
      const perStanza = new Map();
      for (const p of this.giocatori()) {
        const x = this.stanze.get(p.stanza_id);
        if (!x || x.area !== a || x.s.z !== z) continue;
        if (!perStanza.has(p.stanza_id)) perStanza.set(p.stanza_id, []);
        perStanza.get(p.stanza_id).push(p);
      }
      const visti = new Set();
      for (const [sid, lista] of perStanza) {
        lista.sort((p, q) => String(p.nome).localeCompare(String(q.nome), 'it'));
        const st = a.perId.get(sid);
        const [cx, cy] = this.centro(st);
        const [, hh] = DIM[st.tipo] || DIM.stanza;
        const n = lista.length;
        lista.forEach((p, i) => {
          visti.add(p.personaggio_id);
          const px = cx + (i - (n - 1) / 2) * 30;
          const py = cy - hh / 2 - 6;
          this.segnalino(p, px, py, n === 1 ? 'destra' : (n === 2 ? (i === 0 ? 'sinistra' : 'destra') : null));
        });
      }
      for (const [id, m] of this.segnalini) {
        if (!visti.has(id)) {
          m.g.classList.add('mp-uscente');
          this.segnalini.delete(id);
          setTimeout(() => m.g.remove(), 400);
        }
      }
    }

    segnalino(p, px, py, etichetta) {
      let m = this.segnalini.get(p.personaggio_id);
      const nuovo = !m;
      if (nuovo) {
        const g = s('g', { class: 'mp-pg', role: 'button', tabindex: 0 });
        const interno = s('g', { transform: `scale(${this.scalaSegnalini || 1})` });
        g.append(interno);
        g.addEventListener('click', (ev) => { ev.stopPropagation(); if (!this.trascinato) this.vaiAGiocatore(p.personaggio_id); });
        m = { g, interno };
        this.segnalini.set(p.personaggio_id, m);
        this.gSegnalini.append(g);
        g.style.transform = `translate(${px}px, ${py}px)`;
      }
      const lingua = p.lingua === 'en' ? 'en' : 'it';
      const f = p.hp_max ? limita(p.hp / p.hp_max, 0, 1) : 1;
      const firma = [lingua, Math.round(f * 40), p.in_combattimento, etichetta, p.nome, (p.inattivo_s || 0) > 600].join('|');
      if (m.firma !== firma) {
        m.firma = firma;
        m.g.setAttribute('class', `mp-pg mp-l-${lingua}${p.in_combattimento ? ' mp-in-lotta' : ''}${(p.inattivo_s || 0) > 600 ? ' mp-inattivo' : ''}`);
        const int = m.interno;
        int.replaceChildren();
        if (p.in_combattimento) int.append(s('circle', { r: 19, class: 'mp-alone' }));
        const circ = 2 * Math.PI * 13;
        int.append(s('circle', { r: 13, class: 'mp-pg-anello-fondo' }));
        int.append(s('circle', { r: 13, class: 'mp-pg-anello', style: `stroke:${colSalute(f)}`, 'stroke-dasharray': `${circ * f} ${circ}`, transform: 'rotate(-90)' }));
        int.append(s('circle', { r: 9.5, class: 'mp-pg-gettone' }));
        int.append(s('text', { y: 4, class: 'mp-pg-iniziale', testo: (p.nome || '?').slice(0, 1).toUpperCase() }));
        if (etichetta) {
          const nome = String(p.nome || '');
          const w = nome.length * 7 + 14;
          const x = etichetta === 'destra' ? 17 : -17 - w;
          int.append(s('rect', { x, y: -10, width: w, height: 20, rx: 10, class: 'mp-pg-targa' }));
          int.append(s('text', { x: x + w / 2, y: 4, class: 'mp-pg-nome', testo: nome }));
        }
        int.append(s('title', { testo: `${p.nome} (${lingua.toUpperCase()}${p.livello !== undefined ? ', liv. ' + p.livello : ''}) — salute ${p.hp ?? '?'}/${p.hp_max ?? '?'}${p.in_combattimento ? ' — in combattimento' : ''}${p.account ? ' — account ' + p.account : ''}` }));
      }
      if (!nuovo) m.g.style.transform = `translate(${px}px, ${py}px)`;
    }

    // ------------------------------------------------------------- ricerca

    attivaCerca() {
      const campo = this.elCerca;
      let indice = -1;
      const scegli = (i) => {
        const voci = [...this.elRisultati.querySelectorAll('li[data-tipo]')];
        if (!voci.length) return;
        indice = (i + voci.length) % voci.length;
        voci.forEach((v, j) => v.classList.toggle('mp-risultato-attivo', j === indice));
        voci[indice].scrollIntoView({ block: 'nearest' });
      };
      campo.addEventListener('input', () => { indice = -1; this.cerca(campo.value); });
      campo.addEventListener('focus', () => { if (campo.value) this.cerca(campo.value); });
      campo.addEventListener('keydown', (ev) => {
        if (ev.key === 'ArrowDown') { ev.preventDefault(); scegli(indice + 1); }
        else if (ev.key === 'ArrowUp') { ev.preventDefault(); scegli(indice - 1); }
        else if (ev.key === 'Enter') {
          ev.preventDefault();
          const voci = [...this.elRisultati.querySelectorAll('li[data-tipo]')];
          const v = voci[indice >= 0 ? indice : 0];
          if (v) v.click();
        } else if (ev.key === 'Escape') { campo.value = ''; this.chiudiRisultati(); }
      });
      document.addEventListener('pointerdown', this.fuoriCerca = (ev) => {
        if (!this.elRisultati.hidden && !ev.target.closest('.mp-cerca')) this.chiudiRisultati();
      });
    }

    cerca(testo) {
      const q = norm(testo);
      if (!q || !this.layout) { this.chiudiRisultati(); return; }
      const out = [];
      const numero = /^#?\d+$/.test(q) ? Number(q.replace('#', '')) : null;
      for (const p of this.giocatori()) {
        if (norm(p.nome).includes(q) || norm(p.account).includes(q)) out.push({ tipo: 'giocatore', p, punti: norm(p.nome).startsWith(q) ? 0 : 1 });
      }
      for (const [id, x] of this.stanze) {
        const n = norm(x.s.nome); const ne = norm(x.s.nome_en);
        let punti = null;
        if (numero !== null && id === numero) punti = 0;
        else if (n.startsWith(q) || ne.startsWith(q)) punti = 2;
        else if (n.split(/[\s'-]+/).some((w) => w.startsWith(q)) || ne.split(/[\s'-]+/).some((w) => w.startsWith(q))) punti = 3;
        else if (n.includes(q) || ne.includes(q)) punti = 4;
        if (punti !== null) out.push({ tipo: 'stanza', x, punti });
      }
      out.sort((a, b) => a.punti - b.punti || (a.tipo === 'giocatore' ? String(a.p.nome) : a.x.s.nome).localeCompare(b.tipo === 'giocatore' ? String(b.p.nome) : b.x.s.nome, 'it'));
      const voci = out.slice(0, 14).map((r) => {
        if (r.tipo === 'giocatore') {
          const x = this.stanze.get(r.p.stanza_id);
          return h('li', { 'data-tipo': 'giocatore', role: 'option', onclick: () => { this.chiudiRisultati(); this.vaiAGiocatore(r.p.personaggio_id); } },
            h('span', { class: `mp-ris-segno mp-ris-gioc mp-l-${r.p.lingua === 'en' ? 'en' : 'it'}`, 'aria-hidden': 'true' }),
            h('span', { class: 'mp-ris-testo' }, h('strong', { testo: r.p.nome }), h('small', { testo: x ? `${x.s.nome} · ${x.area.nome}` : 'giocatore' })));
        }
        return h('li', { 'data-tipo': 'stanza', role: 'option', onclick: () => { this.chiudiRisultati(); this.vaiAStanza(r.x.s.id, true); } },
          h('span', { class: `mp-ris-segno mp-ris-${r.x.s.tipo}`, 'aria-hidden': 'true' }),
          h('span', { class: 'mp-ris-testo' }, h('strong', { testo: r.x.s.nome }),
            h('small', { testo: `${r.x.s.nome_en && r.x.s.nome_en !== r.x.s.nome ? r.x.s.nome_en + ' · ' : ''}${r.x.area.nome} · #${r.x.s.id}` })));
      });
      if (!voci.length) voci.push(h('li', { class: 'mp-ris-vuoto', testo: 'Nessuna stanza o giocatore trovato.' }));
      else if (out.length > voci.length) voci.push(h('li', { class: 'mp-ris-vuoto', testo: `…e altri ${out.length - voci.length}: affina la ricerca.` }));
      this.elRisultati.replaceChildren(...voci);
      this.elRisultati.hidden = false;
    }

    chiudiRisultati() {
      this.elRisultati.hidden = true;
    }

    // ------------------------------------------------------- navigazione

    vaiAStanza(id, seleziona = true) {
      const x = this.stanze.get(id);
      if (!x) return;
      if (this.vista !== x.area.id || this.livelli.get(x.area.id) !== x.s.z) {
        if (this.vista !== x.area.id) {
          this.ricordaTrasformazione();
          this.livelli.set(x.area.id, x.s.z);
          this.apri(x.area.id, x.s.z);
        } else this.cambiaLivello(x.s.z);
      }
      const [px, py] = this.centro(x.s);
      this.centraSu(px, py);
      this.faro(px, py);
      if (seleziona) this.selezionaStanza(id);
    }

    vaiAGiocatore(pid) {
      const p = this.giocatori().find((g) => g.personaggio_id === pid);
      if (!p) return;
      if (!this.stanze.has(p.stanza_id)) { this.messaggio(`${p.nome} non è in una stanza della mappa.`); return; }
      this.vaiAStanza(p.stanza_id, true);
    }

    faro(px, py) {
      if (!this.gSegnalini) return;
      const f = s('circle', { cx: px, cy: py, r: 30, class: 'mp-faro' });
      this.gVista.insertBefore(f, this.gSegnalini);
      setTimeout(() => f.remove(), 2600);
    }

    messaggio(testo, tipo = 'info') {
      const el = this.elMessaggio;
      el.textContent = testo;
      el.className = `mp-messaggio mp-messaggio-${tipo}`;
      el.hidden = false;
      clearTimeout(this.timerMessaggio);
      this.timerMessaggio = setTimeout(() => { el.hidden = true; }, 4200);
    }

    commuta(quale) {
      this.pref[quale] = !this.pref[quale];
      scriviPref(this.pref);
      this.aggiornaInterruttori();
      this.aggiornaVivi();
    }

    aggiornaInterruttori() {
      this.btnMostri.setAttribute('aria-pressed', this.pref.mostri ? 'true' : 'false');
      this.btnPng.setAttribute('aria-pressed', this.pref.png ? 'true' : 'false');
    }

    // ----------------------------------------------------------- dettaglio

    evidenziaSelezione() {
      for (const g of this.gVista.querySelectorAll('.mp-stanza.mp-sel')) g.classList.remove('mp-sel');
      if (this.selezionata === null) return;
      const g = this.gVista.querySelector(`.mp-stanza[data-id="${this.selezionata}"]`);
      if (g) g.classList.add('mp-sel');
    }

    chiudiDettaglio() {
      this.selezionata = null;
      this.evidenziaSelezione();
      this.secDettaglio.hidden = true;
      this.secConnessi.hidden = false;
    }

    async selezionaStanza(id) {
      const x = this.stanze.get(id);
      if (!x) return;
      this.selezionata = id;
      this.evidenziaSelezione();
      this.radice.classList.remove('mp-lato-chiuso');
      this.secConnessi.hidden = true;
      this.secDettaglio.hidden = false;
      const turno = (this.turnoDettaglio = (this.turnoDettaglio || 0) + 1);
      this.disegnaDettaglio(x, null, true);
      const r = await this.api(`/api/stanza/${encodeURIComponent(id)}`);
      if (turno !== this.turnoDettaglio || !this.vivo) return;
      this.disegnaDettaglio(x, r.ok && r.dati && !r.dati.errore ? r.dati : null, false, r);
    }

    usciteStatiche(x) {
      const out = [];
      const a = x.area;
      for (const c of a.collegamenti) {
        if (c.da !== x.s.id && c.a !== x.s.id) continue;
        const qui = c.da === x.s.id;
        const u = qui ? c.uscita_da : c.uscita_a;
        if (c.uscita_da === undefined) {          // layout senza nomi per lato
          out.push({ nome: (c.nomi || []).join(' / ') || c.tipo, verso: qui ? c.a : c.da, chiusa: c.chiuso });
        } else if (u) {
          out.push({ nome: u.nome, nome_en: u.nome_en, verso: qui ? c.a : c.da, chiusa: u.chiusa });
        }
      }
      for (const u of a.uscite_esterne) if (u.da === x.s.id) out.push({ nome: u.nome, nome_en: u.nome_en, verso: u.a, chiusa: u.chiusa });
      return out;
    }

    disegnaDettaglio(x, dati, carica, risposta) {
      const st = x.s;
      const sec = this.secDettaglio;
      const presenti = this.giocatori().filter((g) => g.stanza_id === st.id);
      const testa = h('header', { class: 'mp-det-testa' },
        h('button', { type: 'button', class: 'mp-det-chiudi', onclick: () => this.chiudiDettaglio(), title: 'Torna ai connessi' }, '← Connessi'),
        h('h3', { class: 'mp-det-nome', testo: (dati && dati.nome) || st.nome }),
        (dati ? dati.nome_en : st.nome_en) ? h('p', { class: 'mp-det-en', testo: dati ? dati.nome_en : st.nome_en }) : null,
        h('p', { class: 'mp-det-schede' },
          h('span', { class: `mp-chip mp-chip-${st.tipo}`, testo: TIPI[st.tipo] || st.tipo }),
          h('button', { type: 'button', class: 'mp-chip mp-chip-area', title: 'Centra la stanza sulla mappa', onclick: () => this.vaiAStanza(st.id, false), testo: `${x.area.nome}${st.z ? ' · piano ' + (st.z > 0 ? '+' : '−') + Math.abs(st.z) : ''}` }),
          h('span', { class: 'mp-chip', testo: `#${st.id}` }),
          st.partenza ? h('span', { class: 'mp-chip mp-chip-partenza', testo: 'partenza' }) : null,
          dati && dati.buio ? h('span', { class: 'mp-chip mp-chip-buio', testo: 'buio' }) : null));
      const corpo = [];
      if (carica) corpo.push(h('p', { class: 'mp-det-attesa', testo: 'Lettura dal gioco…' }));
      else if (!dati) {
        corpo.push(h('p', { class: 'mp-det-avviso', testo: risposta && (risposta.codice === 401 || risposta.codice === 403)
          ? 'Sessione scaduta: dettagli non disponibili.' : 'Il gioco non risponde: qui sotto i soli dati della mappa.' }));
      }
      if (dati && dati.desc) {
        corpo.push(h('div', { class: 'mp-det-desc' }, ...String(dati.desc).split(/\n{2,}/).map((p) => h('p', { testo: p }))));
        if (dati.desc_en) corpo.push(h('details', { class: 'mp-det-en-desc' }, h('summary', { testo: 'In inglese' }), ...String(dati.desc_en).split(/\n{2,}/).map((p) => h('p', { testo: p }))));
      }
      const uscite = dati && Array.isArray(dati.uscite) ? dati.uscite : this.usciteStatiche(x);
      if (uscite.length) {
        corpo.push(h('h4', { testo: 'Uscite' }), h('ul', { class: 'mp-det-uscite' }, ...uscite.map((u) => {
          const dest = this.stanze.get(u.verso);
          return h('li', { class: u.chiusa ? 'mp-chiusa' : null },
            h('span', { class: 'mp-uscita-voce' },
              h('span', { class: 'mp-uscita-nome', testo: u.nome || '?' }),
              u.nome_en && u.nome_en !== u.nome ? h('span', { class: 'mp-uscita-en', testo: u.nome_en }) : null),
            h('span', { class: 'mp-uscita-meta' },
              h('span', { class: 'mp-uscita-freccia', 'aria-hidden': 'true', testo: '→ ' }),
              dest ? h('button', { type: 'button', class: 'mp-collegamento', onclick: () => this.vaiAStanza(dest.s.id, true),
                testo: dest.s.nome + (dest.area !== x.area ? ` (${dest.area.nome})` : '') })
                : h('span', { testo: `#${u.verso}` }),
              u.chiusa ? h('span', { class: 'mp-uscita-chiusa', testo: 'chiusa' }) : null));
        })));
      }
      // Presenti.
      const contenuto = dati && Array.isArray(dati.contenuto) ? dati.contenuto : null;
      const gioc = contenuto ? contenuto.filter((c) => c.tipo === 'giocatore') : presenti.map((p) => ({ id: p.personaggio_id, nome: p.nome, tipo: 'giocatore' }));
      const idGioc = new Set(gioc.map((g) => g.id));
      for (const p of presenti) if (!idGioc.has(p.personaggio_id)) gioc.push({ id: p.personaggio_id, nome: p.nome, tipo: 'giocatore' });
      const altri = contenuto ? contenuto.filter((c) => c.tipo !== 'giocatore') : [];
      corpo.push(h('h4', { testo: 'Presenti' }));
      if (!gioc.length && !altri.length) corpo.push(h('p', { class: 'mp-vuoto', testo: contenuto ? 'Nessuno.' : 'Nessun giocatore (contenuto non disponibile).' }));
      if (gioc.length) {
        corpo.push(h('ul', { class: 'mp-det-presenti' }, ...gioc.map((g) => {
          const vivo = this.giocatori().find((p) => p.personaggio_id === g.id);
          const lingua = vivo && vivo.lingua === 'en' ? 'en' : 'it';
          const riga = h('li', { class: 'mp-presente-giocatore' },
            h('span', { class: `mp-ris-segno mp-ris-gioc mp-l-${lingua}`, 'aria-hidden': 'true' }),
            h('span', { class: 'mp-presente-nome', testo: g.nome }),
            vivo ? h('span', { class: 'mp-presente-info', testo: `${lingua.toUpperCase()}${vivo.livello !== undefined ? ' · liv. ' + vivo.livello : ''} · ${vivo.hp ?? '?'}/${vivo.hp_max ?? '?'}` }) : null,
            h('button', { type: 'button', class: 'mp-pulsante mp-piccolo', onclick: () => this.moduloMessaggio(riga, g), testo: 'Messaggio' }));
          return riga;
        })));
      }
      if (altri.length) {
        const gruppi = { npc: 'PNG', mostro: 'Mostri', oggetto: 'Oggetti' };
        for (const [tipo, nome] of Object.entries(gruppi)) {
          const lista = altri.filter((c) => c.tipo === tipo);
          if (!lista.length) continue;
          corpo.push(h('p', { class: `mp-det-gruppo mp-det-${tipo}` }, h('strong', { testo: `${nome}: ` }), lista.map((c) => c.nome).join(', ')));
        }
      }
      // Azioni.
      const azioni = h('div', { class: 'mp-det-azioni' });
      azioni.append(h('h4', { testo: 'Azioni' }));
      const scelta = h('select', { class: 'mp-scelta', 'aria-label': 'Giocatore da teletrasportare' });
      this.elScelta = scelta;
      this.riempiScelta(st);
      const esito = h('p', { class: 'mp-esito', role: 'status' });
      const btn = h('button', { type: 'button', class: 'mp-pulsante mp-primario', testo: 'Teletrasporta qui' });
      btn.addEventListener('click', async () => {
        const pid = scelta.value;
        if (!pid) { esito.textContent = 'Scegli prima un giocatore.'; esito.className = 'mp-esito mp-esito-errore'; return; }
        const p = this.giocatori().find((q) => String(q.personaggio_id) === pid);
        btn.disabled = true;
        esito.textContent = 'Invio…'; esito.className = 'mp-esito';
        const r = await this.azione({ tipo: 'teletrasporta', personaggio_id: p ? p.personaggio_id : Number(pid), stanza_id: st.id });
        btn.disabled = false;
        this.mostraEsito(esito, r, `${p ? p.nome : 'Il giocatore'} è stato teletrasportato in ${st.nome}.`);
        if (r.ok) {
          this.messaggio(esito.textContent, 'ok');
          await pausa(250);
          await this.leggiPosizioni();
          if (this.selezionata === st.id) this.selezionaStanza(st.id);
        }
      });
      azioni.append(h('div', { class: 'mp-teletrasporto' },
        h('label', { class: 'mp-etichetta', testo: 'Teletrasporta qui un giocatore' }), scelta, btn), esito);
      if (this.statoVivo !== 'ok') azioni.append(h('p', { class: 'mp-nota', testo: 'Senza dati vivi l’elenco dei connessi è vuoto.' }));

      sec.replaceChildren(testa, h('div', { class: 'mp-det-corpo' }, ...corpo, azioni));
    }

    riempiScelta(st) {
      const scelta = this.elScelta;
      if (!scelta) return;
      const prima = scelta.value;
      const connessi = [...this.giocatori()].sort((a, b) => String(a.nome).localeCompare(String(b.nome), 'it'));
      scelta.replaceChildren(
        h('option', { value: '', testo: connessi.length ? 'Scegli un giocatore connesso…' : 'Nessun giocatore connesso' }),
        ...connessi.map((p) => {
          const dove = this.stanze.get(p.stanza_id);
          return h('option', { value: p.personaggio_id, disabled: p.stanza_id === st.id ? true : null,
            testo: `${p.nome}${dove ? ' — ' + dove.s.nome : ''}${p.stanza_id === st.id ? ' (già qui)' : ''}` });
        }));
      if (prima && connessi.some((p) => String(p.personaggio_id) === prima)) scelta.value = prima;
    }

    moduloMessaggio(riga, g) {
      const vecchio = riga.querySelector('.mp-modulo');
      if (vecchio) { vecchio.remove(); return; }
      const it = h('textarea', { rows: 3, placeholder: 'Testo in italiano', 'aria-label': 'Messaggio in italiano', required: true });
      const en = h('textarea', { rows: 2, placeholder: 'Testo in inglese (facoltativo)', 'aria-label': 'Messaggio in inglese' });
      const esito = h('p', { class: 'mp-esito', role: 'status' });
      const invia = h('button', { type: 'submit', class: 'mp-pulsante mp-primario', testo: 'Invia' });
      const modulo = h('form', { class: 'mp-modulo' },
        h('p', { class: 'mp-etichetta', testo: `Messaggio privato a ${g.nome} dall’amministrazione` }), it, en,
        h('div', { class: 'mp-modulo-pulsanti' }, invia,
          h('button', { type: 'button', class: 'mp-pulsante', onclick: () => modulo.remove(), testo: 'Annulla' })), esito);
      modulo.addEventListener('submit', async (ev) => {
        ev.preventDefault();
        const testo = it.value.trim();
        if (!testo) { esito.textContent = 'Scrivi almeno il testo in italiano.'; esito.className = 'mp-esito mp-esito-errore'; return; }
        const corpo = { tipo: 'messaggio', personaggio_id: g.id, it: testo };
        if (en.value.trim()) corpo.en = en.value.trim();
        invia.disabled = true;
        esito.textContent = 'Invio…'; esito.className = 'mp-esito';
        const r = await this.azione(corpo);
        invia.disabled = false;
        this.mostraEsito(esito, r, `Messaggio inviato a ${g.nome}.`);
        if (r.ok) { it.value = ''; en.value = ''; }
      });
      riga.append(modulo);
      it.focus();
    }

    async azione(corpo) {
      const r = await this.api('/api/azione', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo),
      });
      r.ok = r.ok && !(r.dati && (r.dati.ok === false || r.dati.errore));
      return r;
    }

    mostraEsito(el, r, predefinito) {
      if (r.ok) {
        el.textContent = (r.dati && r.dati.testo) || predefinito;
        el.className = 'mp-esito mp-esito-ok';
      } else {
        const motivo = (r.dati && (r.dati.errore || r.dati.testo)) ||
          (r.codice === 401 || r.codice === 403 ? 'sessione scaduta' : r.codice ? `errore ${r.codice}` : 'il pannello non risponde');
        el.textContent = `Non riuscito: ${motivo}.`;
        el.className = 'mp-esito mp-esito-errore';
      }
    }

    // --------------------------------------------------------------- errori

    mostraErrore(testo) {
      if (!this.elErrore) {
        this.elErrore = h('div', { class: 'mp-errore', role: 'alert' },
          h('p', { class: 'mp-errore-testo' }),
          h('button', { type: 'button', class: 'mp-pulsante', onclick: () => { clearTimeout(this.timerLayout); this.carica(); }, testo: 'Riprova' }));
        this.elTela.append(this.elErrore);
      }
      this.elErrore.querySelector('.mp-errore-testo').textContent = testo;
      this.elErrore.hidden = false;
    }

    nascondiErrore() {
      if (this.elErrore) this.elErrore.hidden = true;
    }

    smonta() {
      this.vivo = false;
      clearTimeout(this.timerVivi);
      clearTimeout(this.timerLayout);
      cancelAnimationFrame(this.animazione);
      this.osservatore.disconnect();
      document.removeEventListener('visibilitychange', this.suVisibilita);
      document.removeEventListener('pointerdown', this.fuoriCerca);
      this.radice.replaceChildren();
      this.radice.classList.remove('mappa-radice');
      delete this.radice._mappaRegia;
    }
  }

  window.Mappa = {
    /**
     * Monta la mappa nell'elemento. opzioni.base è il prefisso del pannello
     * (es. "/cthulhumud-admin"); facoltativi opzioni.vista ("insieme" o id
     * di un'area) e opzioni.stanza (id da mostrare all'apertura).
     * Restituisce l'istanza, con apri(id),
     * vaiAStanza(id), vaiAGiocatore(id), adatta(), smonta().
     */
    monta(elemento, opzioni = {}) {
      if (!elemento) throw new Error('Mappa.monta: elemento mancante');
      if (elemento._mappaRegia) return elemento._mappaRegia;
      const m = new MappaRegia(elemento, opzioni);
      elemento._mappaRegia = m;
      return m;
    },
  };
})();
