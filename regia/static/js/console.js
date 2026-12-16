/* Regia di CthulhuMUD - Console: log dal vivo di server e portal, comandi di gioco con storia. */
"use strict";

(function (R) {
  const el = R.el;
  const MAX_RIGHE = 4000;
  let dom = null;
  let righe = [];                       // [{file, testo}]
  let pausa = false;
  let storia = [];
  let posStoria = -1;

  try { storia = JSON.parse(localStorage.getItem("regia-storia-comandi") || "[]"); } catch (e) { storia = []; }
  const salvaStoria = () => { try { localStorage.setItem("regia-storia-comandi", JSON.stringify(storia.slice(-100))); } catch (e) { /* niente */ } };

  function classe(r) {
    const t = r.testo;
    if (/Traceback|\[EE\]|ERROR|Error:|Exception/.test(t)) return "errore";
    if (/\[WW\]|WARNING|Warning/.test(t)) return "avviso";
    return r.file === "portal" ? "portal" : "";
  }

  function visibile(r) {
    const f = dom.fonte.value;
    if (f !== "entrambi" && r.file !== f) return false;
    const q = dom.filtro.value.trim().toLowerCase();
    return !q || r.testo.toLowerCase().includes(q);
  }

  function nodo(r) {
    return el("span", { class: "r " + classe(r) }, dom.fonte.value === "entrambi" ? el("span", { class: "fonte" }, r.file === "portal" ? "P" : "S") : null, r.testo);
  }

  function ridisegna() {
    const frammento = document.createDocumentFragment();
    const vis = righe.filter(visibile);
    for (const r of vis.slice(-1500)) frammento.append(nodo(r));
    dom.log.replaceChildren(frammento);
    dom.conta.textContent = `${vis.length} righe${vis.length > 1500 ? " (le ultime 1500 a schermo)" : ""}`;
    dom.log.scrollTop = dom.log.scrollHeight;
  }

  async function carica() {
    righe = [];
    for (const f of ["server", "portal"]) {
      try {
        const r = await R.api(`api/log?file=${f}&righe=2000`);
        righe.push(...r.righe.map((t) => ({ file: f, testo: t })));
        if (!r.esiste) righe.push({ file: f, testo: `(il file ${r.percorso} non c'è ancora)` });
      } catch (e) { righe.push({ file: f, testo: `(${e.message})` }); }
    }
    // le righe di Evennia iniziano con data e ora: si possono mescolare in ordine.
    // Audit del 15 dicembre 2026 (APP-7): quelle del portal cominciano con «|Portal| » e, ordinate
    // sui primi 19 caratteri, finivano tutte dopo quelle del server. La chiave è la data trovata
    // nei primi 30 caratteri; una riga senza data (un traceback) prende quella della riga prima.
    let ultima = "", file = "";
    for (const r of righe) {
      if (r.file !== file) { file = r.file; ultima = ""; }
      const d = r.testo.slice(0, 30).match(/\d{4}-\d\d-\d\d \d\d:\d\d:\d\d/);
      if (d) ultima = d[0];
      r.chiave = ultima;
    }
    righe.sort((a, b) => a.chiave < b.chiave ? -1 : a.chiave > b.chiave ? 1 : 0);
    ridisegna();
  }

  async function esegui(testo) {
    testo = testo.trim();
    if (!testo) return;
    if (storia[storia.length - 1] !== testo) storia.push(testo);
    salvaStoria();
    posStoria = -1;
    dom.comando.value = "";
    dom.uscita.hidden = false;
    dom.uscita.append(el("div", { style: "color:var(--ottone-chiaro)" }, `> ${testo}`));
    try {
      const r = await R.post("api/azione", { tipo: "comando", testo });
      dom.uscita.append(el("div", {}, R.pulisci(r.uscita || r.testo || "(nessuna uscita)")));
    } catch (e) {
      dom.uscita.append(el("div", { style: "color:#f2a08c" }, e.message));
    }
    dom.uscita.scrollTop = dom.uscita.scrollHeight;
  }

  function monta() {
    const c = R.$("#console");
    dom = {
      fonte: el("select", {}, [["entrambi", "Server e portal"], ["server", "Solo server"], ["portal", "Solo portal"]].map(([v, t]) => el("option", { value: v }, t))),
      filtro: el("input", { type: "search", placeholder: "Filtra (es. Traceback, un nome…)" }),
      pausa: el("button", { type: "button" }, "Pausa"),
      conta: el("span", { class: "tenue" }),
      log: el("pre", { class: "console", tabindex: "0", "aria-label": "log dal vivo" }),
      comando: el("input", { type: "text", placeholder: "Un comando di gioco, come lo scriverebbe l'account #1 (es. who, examine #45, @find ghoul)", autocomplete: "off", spellcheck: "false" }),
      uscita: el("div", { class: "uscita-comando", hidden: true }),
    };
    dom.fonte.addEventListener("change", ridisegna);
    let t = null;
    dom.filtro.addEventListener("input", () => { clearTimeout(t); t = setTimeout(ridisegna, 200); });
    dom.pausa.addEventListener("click", () => {
      pausa = !pausa;
      dom.pausa.textContent = pausa ? "Riprendi" : "Pausa";
      dom.pausa.classList.toggle("primario", pausa);
      if (!pausa) ridisegna();
    });
    const invia = el("button", { class: "primario", type: "submit" }, "Esegui");
    const modulo = el("form", { class: "riga-form" }, el("label", { class: "campo cresce" }, "Comando", dom.comando), invia);
    modulo.addEventListener("submit", (ev) => { ev.preventDefault(); esegui(dom.comando.value); });
    dom.comando.addEventListener("keydown", (ev) => {
      if (ev.key === "ArrowUp" && storia.length) {
        posStoria = posStoria < 0 ? storia.length - 1 : Math.max(0, posStoria - 1);
        dom.comando.value = storia[posStoria]; ev.preventDefault();
      } else if (ev.key === "ArrowDown" && posStoria >= 0) {
        posStoria += 1;
        dom.comando.value = posStoria < storia.length ? storia[posStoria] : "";
        if (posStoria >= storia.length) posStoria = -1;
        ev.preventDefault();
      }
    });
    const pulisci = el("button", { type: "button", class: "piccolo", onclick: () => { R.svuota(dom.uscita); dom.uscita.hidden = true; } }, "Pulisci");
    const storiaB = el("button", { type: "button", class: "piccolo", onclick: () => {
      if (!storia.length) { R.avviso("Nessun comando nella storia."); return; }
      const lista = el("div", { class: "scelte-stanze" });
      const d = R.mostra("Storia dei comandi", lista, false);
      for (const s of storia.slice().reverse()) {
        lista.append(el("button", { type: "button", class: "mono", onclick: () => { dom.comando.value = s; d.close(); dom.comando.focus(); } }, s));
      }
    } }, "Storia");

    R.svuota(c, el("div", { class: "griglia" },
      R.scheda("Log dal vivo", [
        el("div", { class: "riga-form", style: "margin-bottom:10px" }, el("label", { class: "campo" }, "Fonte", dom.fonte),
          el("label", { class: "campo cresce" }, "Filtro", dom.filtro), dom.pausa,
          el("button", { type: "button", onclick: carica }, "Ricarica")),
        dom.log, el("div", { style: "margin-top:6px" }, dom.conta),
      ], "c12"),
      R.scheda("Comandi di gioco", [
        el("p", { class: "tenue", style: "margin-top:0" }, "Eseguiti come l'account superuser #1. Rifiutati: py, batchcode, shutdown, reset, reload, force, service, spawn con exec e i comandi che aprono editor o menu: per spegnere o ricaricare il gioco ci sono i pulsanti. ↑ e ↓ scorrono la storia."),
        modulo, dom.uscita,
      ], "c12", el("span", { class: "bottoni" }, storiaB, pulisci)),
    ));
    carica();
  }

  R.ascolta("log", (d) => {
    if (!dom) return;
    const nuove = d.righe.map((t) => ({ file: d.file, testo: t }));
    righe.push(...nuove);
    if (righe.length > MAX_RIGHE) righe.splice(0, righe.length - MAX_RIGHE);
    if (pausa || !R.sezioni.console.aperta) return;
    const giu = dom.log.scrollHeight - dom.log.scrollTop - dom.log.clientHeight < 40;
    for (const r of nuove) if (visibile(r)) dom.log.append(nodo(r));
    while (dom.log.childNodes.length > 1500) dom.log.firstChild.remove();
    if (giu) dom.log.scrollTop = dom.log.scrollHeight;
  });

  R.registra("console", {
    apri(prima) {
      if (prima) monta(); else ridisegna();
      setTimeout(() => dom.comando.focus(), 50);
    },
  });
})(window.R);
