/* Regia di CthulhuMUD - Statistiche (dall'API) e Telemetria (dall'archivio del pannello). */
"use strict";

(function (R) {
  const el = R.el;

  /* ------------------------------------------------------------ statistiche */
  /* {chiave: n} oppure [[chiave, n]] o [{nome|fascia, n|valore}] -> [{etichetta, valore}] */
  const coppie = (o, ordina = true) => {
    const voci = Array.isArray(o)
      ? o.map((x) => Array.isArray(x) ? x : [x.fascia ?? x.nome ?? x.etichetta ?? "?", x.n ?? x.valore ?? x.totale ?? 0])
      : Object.entries(o || {});
    const a = voci.map(([k, v]) => ({ etichetta: k, valore: Number(v) || 0 }));
    return ordina ? a.sort((x, y) => y.valore - x.valore) : a;
  };

  function tasselli(voci) {
    return el("div", { class: "tasselli" }, voci.map(([n, v, sotto]) =>
      el("div", { class: "tassello" }, el("div", { class: "nome" }, n), el("div", { class: "valore" }, v), sotto ? el("div", { class: "sotto" }, sotto) : null)));
  }

  /* Le voci delle classifiche: {nome, valore} o, in mancanza, il primo campo numerico. */
  const valoreDi = (r) => {
    if (typeof r !== "object" || r === null) return null;
    for (const k of ["valore", "oro", "livello", "xp", "uccisioni", "morti", "totale"]) if (typeof r[k] === "number") return r[k];
    const n = Object.values(r).find((v) => typeof v === "number");
    return n === undefined ? null : n;
  };
  const nomeDi = (r) => typeof r === "object" && r ? (r.nome || r.personaggio || r.account || "?") : String(r);

  function classifica(righe) {
    if (!righe || !righe.length) return el("div", { class: "tenue" }, "Ancora nessuno.");
    return el("ol", { class: "lista-eventi", style: "list-style:none" }, righe.slice(0, 10).map((r, i) =>
      el("li", { style: "grid-template-columns:2em 1fr auto" }, el("span", { class: "tenue" }, `${i + 1}.`), el("strong", {}, nomeDi(r)),
        el("span", { style: "font-variant-numeric:tabular-nums" }, R.fmt.num(valoreDi(r))))));
  }

  async function statistiche() {
    const c = R.$("#statistiche");
    R.svuota(c, el("div", { class: "caricamento" }, "Conto gli abitanti di Arkham…"));
    let s;
    try { s = await R.api("api/statistiche"); } catch (e) { R.svuota(c, el("div", { class: "vuoto" }, e.message)); return; }
    const a = s.account || {}, p = s.personaggi || {}, ec = s.economia || {}, ev = s.eventi || {}, cl = s.classifiche || {}, mo = s.mostri || {};
    const g = () => el("div", { class: "grafico" });
    const gRazza = g(), gProf = g(), gLiv = g(), gLingua = g(), gSpecie = g(), gAree = g();
    const ordineLivelli = (x) => parseInt(String(x.etichetta), 10) || 0;
    R.svuota(c, el("div", { class: "griglia" },
      R.scheda("Account", tasselli([["Totale", R.fmt.num(a.totale)], ["Nuovi in 7 giorni", R.fmt.num(a.nuovi_7g)],
        ["Nuovi in 30 giorni", R.fmt.num(a.nuovi_30g)], ["Attivi in 7 giorni", R.fmt.num(a.attivi_7g)]]), "c6"),
      R.scheda("La settimana", tasselli([["Accessi", R.fmt.num(ev.accessi_7g)], ["Morti", R.fmt.num(ev.morti_7g)], ["Livelli", R.fmt.num(ev.livelli_7g)],
        ["Mostri uccisi", R.fmt.num(ev.uccisioni_mostri_7g)], ["PK", R.fmt.num(ev.pk_7g)]]), "c6"),
      R.scheda("Personaggi per razza", gRazza, "c6", el("span", { class: "nota" }, `${R.fmt.num(p.totale)} personaggi · ${R.fmt.num(p.remort)} remort`)),
      R.scheda("Per professione", gProf, "c6"),
      R.scheda("Per livello", gLiv, "c4"),
      R.scheda("Account per lingua", gLingua, "c4"),
      R.scheda("Economia", tasselli([["Oro in tasca", R.fmt.num(ec.oro_in_tasca)], ["Oro in banca", R.fmt.num(ec.oro_in_banca)],
        ["Totale", R.fmt.num((ec.oro_in_tasca || 0) + (ec.oro_in_banca || 0))]]), "c4"),
      R.scheda("Classifica per livello", classifica(cl.livello), "c3"),
      R.scheda("Per esperienza", classifica(cl.xp), "c3"),
      R.scheda("Uccisioni", classifica(cl.uccisioni), "c3"),
      R.scheda("I più ricchi", classifica(ec.piu_ricchi), "c3"),
      R.scheda("Mostri vivi per specie", gSpecie, "c6", el("span", { class: "nota" }, `${R.fmt.num(mo.vivi)} in tutto`)),
      R.scheda("Morti", classifica(cl.morti), "c6"),
      R.scheda("Stanze per area", gAree, "c12"),
    ));
    R.G.barre(gRazza, coppie(p.per_razza), { colore: "var(--s1)", titolo: "personaggi per razza" });
    R.G.barre(gProf, coppie(p.per_professione), { colore: "var(--s2)", titolo: "personaggi per professione" });
    R.G.barre(gLiv, coppie(p.per_livello, false).sort((x, y) => ordineLivelli(x) - ordineLivelli(y)), { colore: "var(--s4)", titolo: "personaggi per livello" });
    R.G.barre(gLingua, coppie(a.per_lingua).map((x) => Object.assign(x, { etichetta: x.etichetta === "it" ? "Italiano" : x.etichetta === "en" ? "Inglese" : x.etichetta })),
      { colore: "var(--s6)", titolo: "account per lingua" });
    R.G.barre(gSpecie, coppie(mo.per_specie), { colore: "var(--s3)", titolo: "mostri per specie" });
    R.G.barre(gAree, coppie((s.mondo || {}).stanze_per_area), { colore: "var(--s5)", titolo: "stanze per area" });
  }

  R.$("#aggiorna-statistiche").addEventListener("click", statistiche);
  R.registra("statistiche", { apri() { statistiche(); } });

  /* ------------------------------------------------------------ telemetria */
  let periodo = "2h";
  let dati = null;
  const GRAFICI = [
    { titolo: "Giocatori connessi", serie: [["connessi", "Totale"], ["conn_it", "Italiano"], ["conn_en", "Inglese"]], fmt: (v) => R.fmt.num(v, v % 1 ? 1 : 0), classe: "c12", picco: true, intero: true },
    { titolo: "CPU dei processi", serie: [["cpu_server", "Server"], ["cpu_portal", "Portal"]], fmt: R.fmt.perc, classe: "c6" },
    { titolo: "Memoria dei processi", serie: [["rss_server", "Server"], ["rss_portal", "Portal"]], fmt: R.fmt.mib, classe: "c6" },
    { titolo: "CPU della macchina", serie: [["cpu_host", "CPU"]], fmt: R.fmt.perc, classe: "c4", max: 100 },
    { titolo: "Memoria della macchina", serie: [["mem_host", "Memoria"]], fmt: R.fmt.perc, classe: "c4", max: 100 },
    { titolo: "Carico (1 minuto)", serie: [["carico", "Carico"]], fmt: (v) => R.fmt.num(v, 2), classe: "c4" },
    { titolo: "Mostri vivi", serie: [["mostri", "Mostri"]], fmt: (v) => R.fmt.num(v), classe: "c4", intero: true },
    { titolo: "Oggetti", serie: [["oggetti", "Oggetti"]], fmt: (v) => R.fmt.num(v), classe: "c4", intero: true },
    { titolo: "Gioco acceso", serie: [["acceso", "Acceso"]], fmt: (v) => R.fmt.perc(v * 100), classe: "c4", max: 1 },
  ];

  async function telemetria() {
    const c = R.$("#telemetria");
    if (!dati) R.svuota(c, el("div", { class: "caricamento" }, "Leggo l'archivio…"));
    try { dati = await R.api(`api/telemetria?periodo=${periodo}`); } catch (e) { R.svuota(c, el("div", { class: "vuoto" }, e.message)); return; }
    disegna();
  }

  function disegna() {
    const c = R.$("#telemetria");
    const passo = dati.passo || dati.campionamento_s || 30;
    R.$("#nota-telemetria").textContent = dati.passo
      ? `Medie ogni ${R.fmt.durata(dati.passo)} · campioni ogni ${dati.campionamento_s} s`
      : `Un campione ogni ${dati.campionamento_s} s, a piena risoluzione`;
    const griglia = el("div", { class: "griglia" });
    const grafici = [];
    for (const gdef of GRAFICI) {
      const g = el("div", { class: "grafico" });
      const ultimo = (() => { const v = dati.serie[gdef.serie[0][0]] || []; for (let i = v.length - 1; i >= 0; i--) if (v[i] !== null) return v[i]; return null; })();
      griglia.append(R.scheda(gdef.titolo, g, gdef.classe, el("span", { class: "nota" }, ultimo === null ? "" : `ora ${gdef.fmt(ultimo)}`)));
      grafici.push([g, gdef]);
    }
    R.svuota(c, griglia);
    for (const [g, gdef] of grafici) {
      R.G.linee(g, {
        ts: dati.ts, da: dati.da, a: dati.a, passo, max: gdef.max, intero: gdef.intero, area: gdef.serie.length === 1, titolo: gdef.titolo,
        altezza: gdef.classe === "c12" ? 220 : 170, formato: gdef.fmt,
        serie: gdef.serie.map(([k, nome]) => ({ nome, valori: dati.serie[k] || [] })),
        extra: gdef.picco && dati.passo ? (i) => dati.connessi_max[i] !== null ? `picco ${R.fmt.num(dati.connessi_max[i])}` : "" : null,
      });
    }
  }

  for (const b of document.querySelectorAll("#periodi button")) {
    b.addEventListener("click", () => {
      periodo = b.dataset.periodo;
      for (const x of document.querySelectorAll("#periodi button")) x.classList.toggle("attiva", x === b);
      telemetria();
    });
  }

  let ultimoRidisegno = 0;
  R.ascolta("campione", (v) => {
    if (!dati || periodo !== "2h") return;
    dati.ts.push(v.ts);
    for (const k of Object.keys(dati.serie)) dati.serie[k].push(v[k] === undefined ? null : v[k]);
    dati.connessi_max.push(v.connessi);
    dati.a = v.ts; dati.da = v.ts - 7200;
    while (dati.ts.length && dati.ts[0] < dati.da) { dati.ts.shift(); dati.connessi_max.shift(); for (const k of Object.keys(dati.serie)) dati.serie[k].shift(); }
    if (R.sezioni.telemetria.aperta && Date.now() - ultimoRidisegno > 5000) { ultimoRidisegno = Date.now(); disegna(); }
  });

  R.registra("telemetria", { apri() { telemetria(); } });
})(window.R);
