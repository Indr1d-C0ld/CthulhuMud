/* Regia di CthulhuMUD - strumenti comuni: richieste, elementi, formati, finestre, flusso, sezioni. */
"use strict";

window.R = (function () {
  const R = {};

  /* Prefisso sotto cui gira il pannello (es. "/cthulhumud-admin"), senza barra finale. */
  R.base = location.pathname.replace(/\/[^/]*$/, "");

  /* ------------------------------------------------------------ richieste */
  class ErroreRichiesta extends Error {
    constructor(testo, stato, dati) { super(testo); this.stato = stato; this.dati = dati; }
  }
  R.ErroreRichiesta = ErroreRichiesta;

  R.api = async function (percorso, opzioni = {}) {
    const init = { method: opzioni.metodo || "GET", credentials: "same-origin", headers: { Accept: "application/json" } };
    if (opzioni.corpo !== undefined) {
      init.headers["Content-Type"] = "application/json";
      init.body = JSON.stringify(opzioni.corpo);
    }
    let r;
    try {
      r = await fetch(percorso.replace(/^\//, ""), init);
    } catch (e) {
      throw new ErroreRichiesta("Il pannello non risponde.", 0);
    }
    let dati = null;
    try { dati = await r.json(); } catch (e) { /* risposta vuota */ }
    if (r.status === 401 && !opzioni.senzaAccesso) {
      R.mostraAccesso();
      throw new ErroreRichiesta("Accesso richiesto.", 401, dati);
    }
    if (!r.ok) throw new ErroreRichiesta((dati && dati.errore) || `Errore ${r.status}`, r.status, dati);
    return dati;
  };
  R.post = (percorso, corpo) => R.api(percorso, { metodo: "POST", corpo: corpo || {} });

  /* Un'azione dell'API di regia, con avviso dell'esito. */
  R.azione = async function (corpo, opzioni = {}) {
    try {
      const r = await R.post("api/azione", corpo);
      if (!opzioni.zitto) R.avviso((r && r.testo) || "Fatto.", "ok");
      return r;
    } catch (e) {
      R.avviso(e.message, "errore");
      throw e;
    }
  };

  /* ------------------------------------------------------------ elementi */
  R.el = function (tag, attr, ...figli) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attr || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k === "class") e.className = v;
      else if (k === "testo") e.textContent = v;
      else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
      else if (k === "dataset") Object.assign(e.dataset, v);
      else if (k in e && typeof v !== "string") e[k] = v;
      else e.setAttribute(k, v === true ? "" : v);
    }
    R.aggiungi(e, figli);
    return e;
  };
  R.aggiungi = function (e, figli) {
    for (const f of figli.flat(Infinity)) {
      if (f === null || f === undefined || f === false) continue;
      e.append(f instanceof Node ? f : document.createTextNode(String(f)));
    }
    return e;
  };
  R.svg = function (tag, attr, ...figli) {
    const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [k, v] of Object.entries(attr || {})) if (v !== null && v !== undefined) e.setAttribute(k, v);
    for (const f of figli.flat()) if (f !== null && f !== undefined) e.append(f instanceof Node ? f : document.createTextNode(String(f)));
    return e;
  };
  R.svuota = function (e, ...figli) { e.replaceChildren(); return R.aggiungi(e, figli); };
  R.$ = (sel, base) => (base || document).querySelector(sel);

  R.scheda = (titolo, contenuto, classe, extra) =>
    R.el("div", { class: "scheda " + (classe || "") }, titolo ? R.el("h3", {}, titolo, R.el("span", { class: "spazio" }), extra || null) : null, contenuto);

  /* Tabella: colonne [{titolo, valore: riga => nodo|testo, classe}], righe; opzioni {clic, vuoto, scelta}. */
  R.tabella = function (colonne, righe, opzioni = {}) {
    const corpo = R.el("tbody");
    if (!righe.length) {
      corpo.append(R.el("tr", {}, R.el("td", { class: "vuoto", colspan: colonne.length }, opzioni.vuoto || "Nessun elemento.")));
    }
    for (const riga of righe) {
      const tr = R.el("tr", { class: opzioni.clic ? "cliccabile" : "" });
      if (opzioni.clic) tr.addEventListener("click", (ev) => { if (!ev.target.closest("button,a,input,select")) opzioni.clic(riga, tr); });
      for (const c of colonne) {
        const v = c.valore(riga);
        tr.append(R.el("td", { class: c.classe || "" }, v === null || v === undefined ? "—" : v));
      }
      corpo.append(tr);
    }
    return R.el("div", { class: "tabella-box" },
      R.el("table", {}, R.el("thead", {}, R.el("tr", {}, colonne.map((c) => R.el("th", { class: c.classe || "" }, c.titolo)))), corpo));
  };

  /* Schede interne (tab): voci [{id, titolo, apri(contenitore)}]. */
  R.tab = function (contenitore, voci, iniziale) {
    const barra = R.el("div", { class: "schede-tab", role: "tablist" });
    const corpo = R.el("div");
    let attiva = null;
    const bottoni = {};
    function apri(id) {
      const v = voci.find((x) => x.id === id) || voci[0];
      attiva = v.id;
      for (const [k, b] of Object.entries(bottoni)) { b.classList.toggle("attiva", k === v.id); b.setAttribute("aria-selected", k === v.id); }
      R.svuota(corpo);
      v.apri(corpo);
    }
    for (const v of voci) {
      bottoni[v.id] = R.el("button", { type: "button", role: "tab", onclick: () => apri(v.id) }, v.titolo);
      barra.append(bottoni[v.id]);
    }
    R.svuota(contenitore, barra, corpo);
    apri(iniziale || voci[0].id);
    return { apri, get attiva() { return attiva; } };
  };

  /* ------------------------------------------------------------ formati */
  const dueCifre = (n) => String(n).padStart(2, "0");
  R.fmt = {
    ora(ts) { if (!ts) return "—"; const d = new Date(ts * 1000); return `${dueCifre(d.getHours())}:${dueCifre(d.getMinutes())}`; },
    oraSec(ts) { if (!ts) return "—"; const d = new Date(ts * 1000); return `${dueCifre(d.getHours())}:${dueCifre(d.getMinutes())}:${dueCifre(d.getSeconds())}`; },
    data(ts) { if (!ts) return "—"; const d = new Date(ts * 1000); return `${dueCifre(d.getDate())}/${dueCifre(d.getMonth() + 1)}/${d.getFullYear()}`; },
    dataOra(ts) { return ts ? `${R.fmt.data(ts)} ${R.fmt.ora(ts)}` : "—"; },
    giornoOra(ts) {
      if (!ts) return "—";
      const d = new Date(ts * 1000), oggi = new Date();
      return d.toDateString() === oggi.toDateString() ? R.fmt.ora(ts) : `${dueCifre(d.getDate())}/${dueCifre(d.getMonth() + 1)} ${R.fmt.ora(ts)}`;
    },
    durata(s) {
      if (s === null || s === undefined || isNaN(s)) return "—";
      s = Math.max(0, Math.round(s));
      if (s < 60) return `${s} s`;
      if (s < 3600) return `${Math.floor(s / 60)} min`;
      if (s < 86400) return `${Math.floor(s / 3600)} h ${Math.floor((s % 3600) / 60)} min`;
      return `${Math.floor(s / 86400)} g ${Math.floor((s % 86400) / 3600)} h`;
    },
    fa(ts) { return ts ? R.fmt.durata(Date.now() / 1000 - ts) + " fa" : "mai"; },
    num(n, dec = 0) {
      if (n === null || n === undefined || isNaN(n)) return "—";
      return Number(n).toLocaleString("it-IT", { minimumFractionDigits: dec, maximumFractionDigits: dec });
    },
    mib(n) { return n === null || n === undefined ? "—" : n >= 1024 ? `${R.fmt.num(n / 1024, 2)} GiB` : `${R.fmt.num(n, 0)} MiB`; },
    byte(n) { return n === null || n === undefined ? "—" : R.fmt.mib(n / 1048576); },
    perc(n) { return n === null || n === undefined ? "—" : `${R.fmt.num(n, n < 10 ? 1 : 0)}%`; },
  };
  R.lingua = (l) => R.el("span", { class: "etichetta " + (l || ""), title: l === "en" ? "inglese" : l === "it" ? "italiano" : "" }, (l || "?").toUpperCase());
  R.etichetta = (testo, classe) => R.el("span", { class: "etichetta " + (classe || "") }, testo);
  R.salute = function (hp, max) {
    const p = max ? Math.max(0, Math.min(1, hp / max)) : 0;
    const i = R.el("i", { class: p < 0.3 ? "bassa" : p < 0.6 ? "media" : "" });
    i.style.width = `${p * 100}%`;
    return R.el("span", { title: `${hp}/${max}` }, R.el("span", { class: "salute" }, i), " ", R.el("span", { class: "tenue" }, `${hp}/${max}`));
  };
  /* Toglie i codici colore di Evennia (|w, |n, |[r ...) per mostrare i testi del gioco. */
  R.pulisci = (t) => String(t || "").replace(/\|\[?[a-zA-Z#0-9]{1}(?:[0-9]{2})?|\|\/|\|-|\|_/g, "").replace(/\|\|/g, "|");

  /* ------------------------------------------------------------ avvisi */
  R.avviso = function (testo, tipo = "") {
    const a = R.el("div", { class: "avviso " + tipo, role: tipo === "errore" ? "alert" : "status" }, testo);
    R.$("#avvisi").append(a);
    setTimeout(() => a.remove(), tipo === "errore" ? 8000 : 4500);
  };

  /* ------------------------------------------------------------ finestre */
  /* Apre una finestra modale; restituisce chiudi(valore), che chiude, toglie la finestra e chiama
     fine(valore) una volta sola (Esc vale null). Non si affida solo all'evento "close", che nelle
     schede in secondo piano può arrivare in ritardo. */
  function finestra(d, fine) {
    let fatto = false;
    const chiudi = (v) => {
      if (fatto) return;
      fatto = true;
      if (d.open) d.close();
      d.remove();
      fine(v);
    };
    d.addEventListener("close", () => chiudi(null));
    document.body.append(d);
    d.showModal();
    return chiudi;
  }

  /* R.conferma({titolo, testo, ok, pericolo, campi: [{nome, etichetta, tipo, valore, opzioni, min, max, richiesto}], largo})
     -> Promise con i valori dei campi (oggetto) o null se annullato. */
  R.conferma = function (o) {
    return new Promise((risolvi) => {
      const campi = {};
      const modulo = R.el("form", { method: "dialog" });
      modulo.append(R.el("h3", {}, o.titolo || "Conferma"));
      if (o.testo) modulo.append(R.el("p", { class: "testo" }, o.testo));
      if (o.contenuto) modulo.append(o.contenuto);
      for (const c of o.campi || []) {
        let input;
        if (c.tipo === "select") {
          input = R.el("select", { name: c.nome }, (c.opzioni || []).map((op) => {
            const [v, t] = Array.isArray(op) ? op : [op, op];
            return R.el("option", { value: v, selected: String(v) === String(c.valore) }, t);
          }));
        } else if (c.tipo === "textarea") {
          input = R.el("textarea", { name: c.nome, rows: c.righe || 3, placeholder: c.segnaposto || "" });
          input.value = c.valore || "";
        } else if (c.tipo === "checkbox") {
          input = R.el("input", { type: "checkbox", name: c.nome, checked: !!c.valore });
          campi[c.nome] = input;
          modulo.append(R.el("label", { class: "spunta" }, input, c.etichetta));
          continue;
        } else {
          input = R.el("input", { name: c.nome, type: c.tipo || "text", min: c.min, max: c.max, step: c.passo, placeholder: c.segnaposto || "", autocomplete: c.tipo === "password" ? "new-password" : "off" });
          if (c.valore !== undefined && c.valore !== null) input.value = c.valore;
        }
        if (c.richiesto) input.required = true;
        campi[c.nome] = input;
        modulo.append(R.el("label", { class: "campo" }, c.etichetta, input));
      }
      const annulla = R.el("button", { type: "button", value: "annulla" }, "Annulla");
      const ok = R.el("button", { type: "submit", value: "ok", class: o.pericolo ? "pericolo" : "primario" }, o.ok || "Conferma");
      modulo.append(R.el("div", { class: "bottoni" }, annulla, ok));
      const d = R.el("dialog", { class: o.largo ? "largo" : "" }, modulo);
      const chiudi = finestra(d, risolvi);
      annulla.addEventListener("click", () => chiudi(null));
      modulo.addEventListener("submit", (ev) => {
        ev.preventDefault();
        if (!modulo.reportValidity()) return;
        const esito = {};
        for (const [k, i] of Object.entries(campi)) esito[k] = i.type === "checkbox" ? i.checked : i.value;
        chiudi(esito);
      });
      const primo = modulo.querySelector("input:not([type=checkbox]),select,textarea");
      (primo || ok).focus();
    });
  };

  R.mostra = function (titolo, contenuto, largo = true) {
    const modulo = R.el("form", { method: "dialog" }, R.el("h3", {}, titolo), contenuto,
      R.el("div", { class: "bottoni" }, R.el("button", { type: "submit", class: "primario" }, "Chiudi")));
    const d = R.el("dialog", { class: largo ? "largo" : "" }, modulo);
    const chiudi = finestra(d, () => {});
    modulo.addEventListener("submit", (ev) => { ev.preventDefault(); chiudi(null); });
    return { close: () => chiudi(null), dialogo: d };
  };

  /* ------------------------------------------------------------ dati condivisi */
  let mondoPromessa = null;
  R.mondo = function (forza) {
    if (!mondoPromessa || forza) mondoPromessa = R.api("api/mondo").catch((e) => { mondoPromessa = null; throw e; });
    return mondoPromessa;
  };

  /* Sceglie una stanza cercandola per nome, area o numero; -> id o null. */
  R.scegliStanza = async function (titolo) {
    let mondo;
    try { mondo = await R.mondo(); } catch (e) { R.avviso(e.message, "errore"); return null; }
    const aree = Object.fromEntries((mondo.aree || []).map((a) => [a.id, a.nome]));
    return new Promise((risolvi) => {
      const cerca = R.el("input", { type: "search", placeholder: "Nome della stanza, area o numero…", autocomplete: "off" });
      const lista = R.el("div", { class: "scelte-stanze" });
      function filtra() {
        const q = cerca.value.trim().toLowerCase();
        const trovate = mondo.stanze.filter((s) => !q || String(s.id) === q.replace("#", "") ||
          (s.nome || "").toLowerCase().includes(q) || (s.nome_en || "").toLowerCase().includes(q) ||
          (aree[s.area] || s.area || "").toLowerCase().includes(q)).slice(0, 80);
        R.svuota(lista, trovate.map((s) => R.el("button", { type: "button", onclick: () => chiudi(s.id) },
          R.el("strong", {}, R.pulisci(s.nome)), " ", R.el("span", { class: "tenue" }, `#${s.id} · ${aree[s.area] || s.area || "senza area"}`))));
        if (!trovate.length) lista.append(R.el("div", { class: "vuoto" }, "Nessuna stanza."));
      }
      cerca.addEventListener("input", filtra);
      const modulo = R.el("form", { method: "dialog" }, R.el("h3", {}, titolo || "Scegli una stanza"), cerca, lista,
        R.el("div", { class: "bottoni" }, R.el("button", { type: "submit" }, "Annulla")));
      const d = R.el("dialog", { class: "largo" }, modulo);
      modulo.addEventListener("submit", (ev) => { ev.preventDefault(); chiudi(null); });
      const chiudi = finestra(d, risolvi);
      filtra();
      cerca.focus();
    });
  };

  /* Sceglie un personaggio (prima i connessi); -> {id, nome} o null. */
  R.scegliPersonaggio = async function (titolo) {
    let pg;
    try { pg = await R.api("api/personaggi"); } catch (e) { R.avviso(e.message, "errore"); return null; }
    pg.sort((a, b) => (b.connesso - a.connesso) || a.nome.localeCompare(b.nome));
    const v = await R.conferma({
      titolo: titolo || "Scegli un personaggio", ok: "Scegli",
      campi: [{ nome: "id", etichetta: "Personaggio", tipo: "select", opzioni: pg.map((p) => [p.id, `${p.nome}${p.connesso ? " (connesso)" : ""} · liv. ${p.livello}`]) }],
    });
    if (!v) return null;
    const p = pg.find((x) => String(x.id) === v.id);
    return p ? { id: p.id, nome: p.nome } : null;
  };

  /* Messaggio privato a un personaggio, in due lingue. */
  R.messaggioA = async function (id, nome) {
    const v = await R.conferma({
      titolo: `Messaggio a ${nome}`, ok: "Invia",
      campi: [{ nome: "it", etichetta: "Italiano", tipo: "textarea", richiesto: true },
              { nome: "en", etichetta: "Inglese (facoltativo)", tipo: "textarea" }],
    });
    if (v) await R.azione({ tipo: "messaggio", personaggio_id: id, it: v.it, en: v.en || undefined }).catch(() => {});
  };

  R.teletrasporta = async function (id, nome, stanzaId) {
    const dove = stanzaId || (await R.scegliStanza(`Dove mandare ${nome}?`));
    if (!dove) return;
    if (await R.conferma({ titolo: "Teletrasporto", testo: `Mandare ${nome} nella stanza #${dove}?`, ok: "Teletrasporta" }))
      await R.azione({ tipo: "teletrasporta", personaggio_id: id, stanza_id: Number(dove) }).catch(() => {});
  };

  /* Apre la mappa centrata su un personaggio o una stanza (se la mappa lo sa fare). */
  R.vaiSullaMappa = function (dettaglio) {
    R.mappaRichiesta = dettaglio;
    location.hash = "#mappa";
    setTimeout(() => {
      window.dispatchEvent(new CustomEvent("regia:mappa-vai", { detail: dettaglio }));
      if (window.Mappa && typeof window.Mappa.vai === "function") { try { window.Mappa.vai(dettaglio); } catch (e) { console.warn(e); } }
    }, 150);
  };

  /* ------------------------------------------------------------ flusso dal vivo (SSE) */
  const ascolto = {};
  R.ascolta = function (tipo, f) { (ascolto[tipo] = ascolto[tipo] || []).push(f); };
  function smista(tipo, dati) { for (const f of ascolto[tipo] || []) { try { f(dati); } catch (e) { console.error(e); } } }
  R.smista = smista;
  let sorgente = null;
  R.apriFlusso = function () {
    if (sorgente) sorgente.close();
    sorgente = new EventSource("api/flusso");
    for (const t of ["stato", "evento", "log", "campione", "azione", "registro"]) {
      sorgente.addEventListener(t, (ev) => { let d; try { d = JSON.parse(ev.data); } catch (e) { return; } smista(t, d); });
    }
    sorgente.onopen = () => smista("collegato", true);
    sorgente.onerror = () => {
      smista("collegato", false);
      if (sorgente.readyState === EventSource.CLOSED) {
        setTimeout(() => R.api("api/io").then(R.apriFlusso).catch(() => {}), 5000);
      }
    };
  };
  R.chiudiFlusso = function () { if (sorgente) sorgente.close(); sorgente = null; };

  R.ascolta("stato", (s) => { R.stato = s; });

  /* ------------------------------------------------------------ sezioni */
  R.sezioni = {};
  R.registra = function (nome, sezione) { R.sezioni[nome] = Object.assign({ aperta: false, montata: false }, sezione); };
  R.corrente = null;

  R.vai = function () {
    const nome = (location.hash || "#panoramica").slice(1).split("/")[0] || "panoramica";
    const sez = R.sezioni[nome] ? nome : "panoramica";
    for (const s of document.querySelectorAll(".pagina")) s.hidden = s.id !== `pagina-${sez}`;
    for (const a of document.querySelectorAll("#navigazione a")) a.classList.toggle("attiva", a.getAttribute("href") === `#${sez}`);
    if (R.corrente && R.corrente !== sez && R.sezioni[R.corrente].chiudi) R.sezioni[R.corrente].chiudi();
    for (const s of Object.values(R.sezioni)) s.aperta = false;
    if (R.corrente !== sez) window.scrollTo(0, 0);
    R.corrente = sez;
    const s = R.sezioni[sez];
    s.aperta = true;
    const primaVolta = !s.montata;
    s.montata = true;
    try { s.apri(primaVolta); } catch (e) { console.error(e); R.avviso(`Errore nella sezione ${sez}: ${e.message}`, "errore"); }
    document.title = `${R.$(`#pagina-${sez} h2`).textContent} · Regia di CthulhuMUD`;
  };

  /* ------------------------------------------------------------ accesso */
  R.mostraAccesso = function () {
    R.chiudiFlusso();
    R.$("#pannello").hidden = true;
    R.$("#accesso").hidden = false;
    const pw = R.$("#modulo-accesso [name=password]");
    pw.value = "";
    pw.focus();
  };

  /* Ripete f ogni ms millisecondi finché la sezione è aperta. */
  R.ripeti = function (sezione, f, ms) {
    let t = null;
    const giro = async () => {
      if (!R.sezioni[sezione].aperta || document.hidden) { t = setTimeout(giro, ms); return; }
      try { await f(); } catch (e) { /* già segnalato */ }
      t = setTimeout(giro, ms);
    };
    t = setTimeout(giro, ms);
    return () => clearTimeout(t);
  };

  return R;
})();
