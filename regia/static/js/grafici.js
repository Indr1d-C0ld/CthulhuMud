/* Regia di CthulhuMUD - grafici in SVG, senza librerie: linee nel tempo, barre, scintille. */
"use strict";

(function (R) {
  const G = {};
  const COLORI = ["var(--s1)", "var(--s2)", "var(--s3)", "var(--s4)", "var(--s5)", "var(--s6)"];
  G.colore = (i) => COLORI[i % COLORI.length];

  /* Ridisegno quando cambia la larghezza del contenitore. */
  const osservatore = "ResizeObserver" in window ? new ResizeObserver((voci) => {
    for (const v of voci) {
      const el = v.target;
      const w = Math.round(v.contentRect.width);
      if (el._disegna && w && w !== el._larghezza) { el._larghezza = w; el._disegna(); }
    }
  }) : null;
  function monta(el, disegna) {
    el._disegna = disegna;
    el._larghezza = el.clientWidth;
    disegna();
    if (osservatore && !el._osservato) { osservatore.observe(el); el._osservato = true; }
  }

  /* Massimo "rotondo" per l'asse, diviso in 4 tacche pulite (intere se `intero`). */
  function tondo(max, intero) {
    if (!(max > 0)) return intero ? 4 : 1;
    const grezzo = max / 4;
    const e = Math.pow(10, Math.floor(Math.log10(grezzo)));
    for (const m of intero ? [1, 2, 5, 10] : [1, 2, 2.5, 5, 10]) {
      const passo = intero ? Math.max(1, m * e) : m * e;
      if (passo >= grezzo) return passo * 4;
    }
    return 40 * e;
  }
  const breve = (v) => Math.abs(v) >= 1e6 ? R.fmt.num(v / 1e6, 1) + " M" : Math.abs(v) >= 1e4 ? R.fmt.num(v / 1e3, 0) + " k" : R.fmt.num(v, v % 1 && Math.abs(v) < 10 ? 1 : 0);

  function suggerimento(el) {
    let s = el.querySelector(".suggerimento");
    if (!s) { s = R.el("div", { class: "suggerimento", hidden: true }); el.append(s); }
    return s;
  }

  /* Linee nel tempo.
     o = {ts: [...], serie: [{nome, valori, colore}], formato: v => testo, altezza, da, a, passo, max, area} */
  G.linee = function (el, o) {
    monta(el, () => disegnaLinee(el, o));
  };

  function disegnaLinee(el, o) {
    const W = Math.max(260, el.clientWidth || 600), H = o.altezza || 190;
    const m = { s: 46, d: 12, a: 10, b: 24 };
    const ts = o.ts || [];
    const serie = (o.serie || []).map((s, i) => Object.assign({ colore: G.colore(i) }, s));
    const fmt = o.formato || breve;
    R.svuota(el);
    if (serie.length > 1) {
      el.append(R.el("div", { class: "legenda" }, serie.map((s) => {
        const i = R.el("i"); i.style.background = s.colore;
        return R.el("span", {}, i, s.nome);
      })));
    }
    const ci = Math.max(...serie.flatMap((s) => s.valori.filter((v) => v !== null && v !== undefined)), 0);
    if (!ts.length) {
      el.append(R.el("div", { class: "vuoto" }, o.vuoto || "Ancora nessun campione in questo periodo."));
      return;
    }
    const x0 = o.da || ts[0], x1 = o.a || ts[ts.length - 1] || x0 + 1;
    const ymax = o.max || tondo(ci * 1.05, o.intero);
    const X = (t) => m.s + ((t - x0) / Math.max(1, x1 - x0)) * (W - m.s - m.d);
    const Y = (v) => H - m.b - (v / ymax) * (H - m.a - m.b);
    const svg = R.svg("svg", { viewBox: `0 0 ${W} ${H}`, height: H, role: "img", "aria-label": o.titolo || "grafico" });

    for (let k = 0; k <= 4; k++) {                          // griglia orizzontale
      const v = (ymax * k) / 4, y = Y(v);
      svg.append(R.svg("line", { x1: m.s, x2: W - m.d, y1: y, y2: y, class: "griglia-asse" }));
      svg.append(R.svg("text", { x: m.s - 6, y: y + 4, "text-anchor": "end", class: "asse-testo" }, fmt(v)));
    }
    const span = x1 - x0;                                   // etichette del tempo
    const nTick = Math.max(2, Math.min(6, Math.floor((W - m.s) / 110)));
    for (let k = 0; k <= nTick; k++) {
      const t = x0 + (span * k) / nTick;
      const testo = span > 2 * 86400 ? R.fmt.data(t).slice(0, 5) : R.fmt.ora(t);
      svg.append(R.svg("text", { x: X(t), y: H - 6, "text-anchor": k === 0 ? "start" : k === nTick ? "end" : "middle", class: "asse-testo" }, testo));
    }

    const salto = (o.passo || 30) * 3.5;                     // un buco nei dati spezza la linea
    serie.forEach((s, si) => {
      let d = "", dentro = false, area = "", primoX = null, ultimoX = null;
      ts.forEach((t, i) => {
        const v = s.valori[i];
        if (v === null || v === undefined || (i > 0 && t - ts[i - 1] > salto)) {
          if (dentro && o.area && serie.length === 1) area += `L${ultimoX},${Y(0)}L${primoX},${Y(0)}Z`;
          dentro = false;
          if (v === null || v === undefined) return;
        }
        const px = X(t).toFixed(1), py = Y(v).toFixed(1);
        if (!dentro) { d += `M${px},${py}`; if (o.area && serie.length === 1) area += `M${px},${Y(0)}L${px},${py}`; primoX = px; dentro = true; }
        else { d += `L${px},${py}`; if (o.area && serie.length === 1) area += `L${px},${py}`; }
        ultimoX = px;
      });
      if (dentro && o.area && serie.length === 1) area += `L${ultimoX},${Y(0)}L${primoX},${Y(0)}Z`;
      if (area) svg.append(R.svg("path", { d: area, fill: s.colore, "fill-opacity": 0.12, stroke: "none" }));
      svg.append(R.svg("path", { d, fill: "none", stroke: s.colore, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }));
      // un punto solitario (fra due buchi) altrimenti non si vedrebbe
      ts.forEach((t, i) => {
        const v = s.valori[i];
        if (v === null || v === undefined) return;
        const prima = i > 0 && s.valori[i - 1] !== null && s.valori[i - 1] !== undefined && t - ts[i - 1] <= salto;
        const dopo = i < ts.length - 1 && s.valori[i + 1] !== null && s.valori[i + 1] !== undefined && ts[i + 1] - t <= salto;
        if (!prima && !dopo) svg.append(R.svg("circle", { cx: X(t), cy: Y(v), r: 2.5, fill: s.colore }));
      });
      void si;
    });

    // mirino e suggerimento
    const mirino = R.svg("line", { y1: m.a, y2: H - m.b, class: "mirino", visibility: "hidden" });
    const punti = serie.map((s) => R.svg("circle", { r: 4, fill: s.colore, stroke: "var(--inchiostro-2)", "stroke-width": 2, visibility: "hidden" }));
    svg.append(mirino, ...punti);
    const zona = R.svg("rect", { x: m.s, y: 0, width: W - m.s - m.d, height: H - m.b, fill: "transparent" });
    svg.append(zona);
    el.append(svg);
    const sug = suggerimento(el);
    function muovi(ev) {
      const r = svg.getBoundingClientRect();
      const px = ((ev.clientX - r.left) / r.width) * W;
      const t = x0 + ((px - m.s) / (W - m.s - m.d)) * (x1 - x0);
      let i = 0, best = Infinity;
      for (let k = 0; k < ts.length; k++) { const dd = Math.abs(ts[k] - t); if (dd < best) { best = dd; i = k; } }
      const x = X(ts[i]);
      mirino.setAttribute("x1", x); mirino.setAttribute("x2", x); mirino.setAttribute("visibility", "visible");
      const righe = [R.el("div", { class: "t" }, span > 86400 ? R.fmt.dataOra(ts[i]) : R.fmt.oraSec(ts[i]))];
      serie.forEach((s, k) => {
        const v = s.valori[i];
        if (v === null || v === undefined) { punti[k].setAttribute("visibility", "hidden"); return; }
        punti[k].setAttribute("cx", x); punti[k].setAttribute("cy", Y(v)); punti[k].setAttribute("visibility", "visible");
        const q = R.el("i"); q.style.background = s.colore;
        righe.push(R.el("div", {}, q, `${s.nome}: `, R.el("strong", {}, fmt(v))));
      });
      if (o.extra) { const e = o.extra(i); if (e) righe.push(R.el("div", { class: "tenue" }, e)); }
      R.svuota(sug, righe);
      sug.hidden = false;
      const box = el.getBoundingClientRect();
      const sx = (x / W) * r.width + (r.left - box.left);
      const larg = sug.offsetWidth;
      sug.style.left = `${Math.min(box.width - larg - 4, Math.max(4, sx + 12 + larg > box.width ? sx - larg - 12 : sx + 12))}px`;
      sug.style.top = `${(r.top - box.top) + 8}px`;
    }
    function esci() { mirino.setAttribute("visibility", "hidden"); punti.forEach((p) => p.setAttribute("visibility", "hidden")); sug.hidden = true; }
    zona.addEventListener("pointermove", muovi);
    zona.addEventListener("pointerdown", muovi);
    zona.addEventListener("pointerleave", esci);
  }

  /* Barre orizzontali: dati [{etichetta, valore, colore?}], o = {formato, colore, max, totale} */
  G.barre = function (el, dati, o = {}) {
    monta(el, () => disegnaBarre(el, dati, o));
  };

  function disegnaBarre(el, dati, o) {
    R.svuota(el);
    if (!dati.length) { el.append(R.el("div", { class: "vuoto" }, "Nessun dato.")); return; }
    const W = Math.max(240, el.clientWidth || 400);
    const riga = 26, spessore = 14;
    const fmt = o.formato || ((v) => R.fmt.num(v));
    const lungEt = Math.max(...dati.map((d) => String(d.etichetta).length));
    const sx = Math.min(Math.round(W * 0.42), Math.max(60, lungEt * 7 + 10));
    const dx = 56;
    const H = dati.length * riga + 4;
    const max = o.max || Math.max(...dati.map((d) => d.valore), 0) || 1;
    const totale = o.totale || dati.reduce((a, d) => a + (d.valore || 0), 0);
    const svg = R.svg("svg", { viewBox: `0 0 ${W} ${H}`, height: H, role: "img", "aria-label": o.titolo || "grafico a barre" });
    const sug = suggerimento(el);
    dati.forEach((d, i) => {
      const y = i * riga + 2;
      const larg = Math.max(d.valore > 0 ? 3 : 0, ((W - sx - dx) * (d.valore || 0)) / max);
      let et = String(d.etichetta);
      const maxCar = Math.floor((sx - 10) / 6.6);
      if (et.length > maxCar) et = et.slice(0, maxCar - 1) + "…";
      const g = R.svg("g", {});
      g.append(R.svg("text", { x: sx - 8, y: y + riga / 2 + 4, "text-anchor": "end", class: "barra-etichetta" }, et));
      // estremità arrotondata (4px) solo dal lato del valore
      const r = Math.min(4, larg / 2), x = sx, yb = y + (riga - spessore) / 2;
      if (larg > 0) {
        g.append(R.svg("path", {
          d: `M${x},${yb}H${x + larg - r}Q${x + larg},${yb} ${x + larg},${yb + r}V${yb + spessore - r}Q${x + larg},${yb + spessore} ${x + larg - r},${yb + spessore}H${x}Z`,
          fill: d.colore || o.colore || "var(--s1)",
        }));
      }
      g.append(R.svg("text", { x: x + larg + 6, y: y + riga / 2 + 4, class: "valore-testo" }, fmt(d.valore)));
      const zona = R.svg("rect", { x: 0, y, width: W, height: riga, fill: "transparent" });
      zona.addEventListener("pointermove", (ev) => {
        const box = el.getBoundingClientRect();
        R.svuota(sug, R.el("div", { class: "t" }, d.etichetta), R.el("strong", {}, fmt(d.valore)),
          totale ? R.el("span", { class: "tenue" }, ` · ${R.fmt.perc((100 * d.valore) / totale)}`) : null);
        sug.hidden = false;
        sug.style.left = `${Math.min(box.width - sug.offsetWidth - 4, ev.clientX - box.left + 12)}px`;
        sug.style.top = `${ev.clientY - box.top + 12}px`;
      });
      zona.addEventListener("pointerleave", () => { sug.hidden = true; });
      g.append(zona);
      svg.append(g);
    });
    el.append(svg);
  }

  /* Scintilla: una mini-linea senza assi. */
  G.scintilla = function (el, valori, o = {}) {
    monta(el, () => {
      R.svuota(el);
      const W = Math.max(80, el.clientWidth || 200), H = o.altezza || 38;
      const v = valori.filter((x) => x !== null && x !== undefined);
      const svg = R.svg("svg", { viewBox: `0 0 ${W} ${H}`, height: H, class: "scintilla", preserveAspectRatio: "none", "aria-hidden": "true" });
      if (v.length > 1) {
        const max = o.max || Math.max(...v) || 1;
        const min = o.min !== undefined ? o.min : 0;
        const pts = [];
        valori.forEach((x, i) => {
          if (x === null || x === undefined) return;
          pts.push([(i / (valori.length - 1)) * (W - 4) + 2, H - 3 - ((x - min) / Math.max(1e-9, max - min)) * (H - 6)]);
        });
        const d = pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join("");
        svg.append(R.svg("path", { d: `${d}L${pts[pts.length - 1][0]},${H}L${pts[0][0]},${H}Z`, fill: o.colore || "var(--s1)", "fill-opacity": 0.14 }));
        svg.append(R.svg("path", { d, fill: "none", stroke: o.colore || "var(--s1)", "stroke-width": 2, "stroke-linejoin": "round", "vector-effect": "non-scaling-stroke" }));
      }
      el.append(svg);
    });
  };

  R.G = G;
})(window.R);
