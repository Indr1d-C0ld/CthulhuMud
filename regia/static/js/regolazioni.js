/* Regia di CthulhuMUD - Regolazioni: le costanti del gioco, per gruppo, con modifica e ripristino. */
"use strict";

(function (R) {
  const el = R.el;

  const uguale = (a, b) => (typeof a === "number" || typeof b === "number") ? Number(a) === Number(b) : a === b;
  const mostra = (r, v) => r.tipo === "bool" ? (v ? "sì" : "no") : r.tipo === "percento" ? `${R.fmt.num(v, v % 1 ? 1 : 0)}%` : r.tipo === "float" ? R.fmt.num(v, 2) : R.fmt.num(v);

  function riga(r, ricarica) {
    let input;
    if (r.tipo === "bool") {
      input = el("input", { type: "checkbox", checked: !!r.valore });
    } else {
      input = el("input", { type: "number", min: r.min ?? undefined, max: r.max ?? undefined, step: r.tipo === "int" ? 1 : r.tipo === "percento" ? 0.5 : "any" });
      input.value = r.valore;
    }
    const salva = el("button", { type: "button", class: "piccolo primario", disabled: true }, "Salva");
    const ripristina = el("button", { type: "button", class: "piccolo", disabled: uguale(r.valore, r.predefinito) }, "Predefinito");
    const leggi = () => r.tipo === "bool" ? input.checked : r.tipo === "int" ? parseInt(input.value, 10) : parseFloat(input.value);
    input.addEventListener(r.tipo === "bool" ? "change" : "input", () => {
      const v = leggi();
      salva.disabled = (r.tipo !== "bool" && isNaN(v)) || uguale(v, r.valore);
    });
    salva.addEventListener("click", async () => {
      const v = leggi();
      if (r.tipo !== "bool" && ((r.min !== null && r.min !== undefined && v < r.min) || (r.max !== null && r.max !== undefined && v > r.max))) {
        R.avviso(`${r.nome}: fra ${r.min} e ${r.max}.`, "errore"); return;
      }
      if (!(await R.conferma({ titolo: r.nome, testo: `Da ${mostra(r, r.valore)} a ${mostra(r, v)}.\nIl cambio vale subito, per tutti.`, ok: "Cambia" }))) return;
      await R.azione({ tipo: "regolazione", chiave: r.chiave, valore: v }).then(ricarica).catch(() => {});
    });
    ripristina.addEventListener("click", async () => {
      if (!(await R.conferma({ titolo: r.nome, testo: `Tornare al predefinito, ${mostra(r, r.predefinito)}?`, ok: "Ripristina" }))) return;
      await R.azione({ tipo: "ripristina_regolazione", chiave: r.chiave }).then(ricarica).catch(() => {});
    });
    const limiti = r.tipo === "bool" ? "" : [r.min !== null && r.min !== undefined ? `min ${mostra(r, r.min)}` : "", r.max !== null && r.max !== undefined ? `max ${mostra(r, r.max)}` : ""].filter(Boolean).join(" · ");
    return el("tr", {},
      el("td", {}, el("strong", {}, r.nome), uguale(r.valore, r.predefinito) ? null : [" ", R.etichetta("modificata", "attenzione")],
        el("div", { class: "tenue", style: "font-size:.82rem" }, r.descrizione || ""), el("div", { class: "mono tenue", style: "font-size:.72rem" }, r.chiave)),
      el("td", {}, input),
      el("td", { class: "num" }, mostra(r, r.predefinito)),
      el("td", { class: "tenue", style: "white-space:nowrap" }, limiti),
      el("td", { class: "azioni" }, el("span", { class: "bottoni", style: "justify-content:flex-end" }, salva, ripristina)));
  }

  async function carica() {
    const c = R.$("#regolazioni");
    if (!c.children.length) c.append(el("div", { class: "caricamento" }, "Carico le regolazioni…"));
    let rr;
    try { rr = await R.api("api/regolazioni"); } catch (e) { R.svuota(c, el("div", { class: "vuoto" }, e.message)); return; }
    const cerca = el("input", { type: "search", placeholder: "Cerca una regolazione…" });
    const contenuto = el("div");
    function disegna() {
      const q = cerca.value.trim().toLowerCase();
      const gruppi = {};
      for (const r of rr) {
        if (q && ![r.nome, r.descrizione, r.chiave, r.gruppo].some((x) => String(x || "").toLowerCase().includes(q))) continue;
        (gruppi[r.gruppo || "Altro"] = gruppi[r.gruppo || "Altro"] || []).push(r);
      }
      R.svuota(contenuto, Object.keys(gruppi).length ? el("div", { class: "griglia" }, Object.entries(gruppi).map(([g, voci]) =>
        R.scheda(g, el("div", { class: "tabella-box" }, el("table", {},
          el("thead", {}, el("tr", {}, ["Regolazione", "Valore", "Predefinito", "Limiti", ""].map((t, i) => el("th", { class: i === 2 ? "num" : "" }, t)))),
          el("tbody", {}, voci.map((r) => riga(r, carica))))), "c12",
          el("span", { class: "nota" }, `${voci.filter((r) => !uguale(r.valore, r.predefinito)).length} modificate su ${voci.length}`))))
        : el("div", { class: "vuoto" }, "Nessuna regolazione corrisponde."));
    }
    cerca.addEventListener("input", disegna);
    const mod = rr.filter((r) => !uguale(r.valore, r.predefinito)).length;
    R.svuota(c, el("div", { class: "riga-form", style: "margin-bottom:14px" }, el("label", { class: "campo cresce" }, "Cerca", cerca),
      el("span", { class: "tenue" }, `${rr.length} regolazioni, ${mod} diverse dal predefinito.`)), contenuto);
    disegna();
  }

  R.registra("regolazioni", { apri() { carica(); } });
})(window.R);
