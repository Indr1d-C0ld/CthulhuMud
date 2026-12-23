/* Regia di CthulhuMUD - Mondo: script globali, wizlock, COSTRUISCIMONDO, ricerca delle stanze. */
"use strict";

(function (R) {
  const el = R.el;
  let dom = null;

  function script(s) {
    const api = (s && s.api) || {};
    if (!s || !s.api_ok) { R.svuota(dom.script, el("div", { class: "vuoto" }, "Il gioco non risponde.")); return; }
    R.svuota(dom.script, R.tabella([
      { titolo: "Script", valore: (x) => el("span", { class: "mono" }, x.chiave) },
      { titolo: "Stato", valore: (x) => x.attivo ? R.etichetta("attivo", "ok") : R.etichetta("fermo", "no") },
      { titolo: "Intervallo", valore: (x) => R.fmt.durata(x.intervallo), classe: "num" },
      { titolo: "Prossimo", valore: (x) => x.prossimo_s === null || x.prossimo_s === undefined ? "—" : `fra ${R.fmt.durata(x.prossimo_s)}`, classe: "num" },
      { titolo: "", classe: "azioni", valore: (x) => el("button", { type: "button", class: "piccolo", onclick: () => R.riarmaScript(x.chiave) }, "Riarma") },
    ], api.script || [], { vuoto: "Nessuno script globale." }));
    R.svuota(dom.wizlock, el("p", { style: "margin-top:0" }, "Con il wizlock attivo entra solo lo staff. Ora: ",
      R.etichetta(api.wizlock ? "attivo" : "spento", api.wizlock ? "attenzione" : "ok")),
    el("button", { type: "button", class: api.wizlock ? "" : "pericolo", onclick: async () => {
      if (await R.conferma({ titolo: api.wizlock ? "Togliere il wizlock?" : "Attivare il wizlock?", ok: api.wizlock ? "Togli" : "Attiva" }))
        await R.azione({ tipo: "wizlock", attivo: !api.wizlock }).catch(() => {});
    } }, api.wizlock ? "Togli il wizlock" : "Attiva il wizlock"));
  }

  async function costruisci() {
    if (!(await R.conferma({ titolo: "COSTRUISCIMONDO", pericolo: true, ok: "Costruisci",
      testo: "Riallinea il mondo vivo con i file del mondo (stanze, uscite, NPC, testi inglesi). Mentre lavora il gioco resta fermo (di solito qualche decina di secondi): i giocatori non ricevono risposte finché non ha finito, e possono notare dei movimenti. Una seconda costruzione chiesta nel frattempo viene rifiutata." }))) return;
    dom.esito.hidden = false;
    R.svuota(dom.esito, el("span", { class: "tenue" }, "Costruzione in corso… (il gioco resta fermo finché non ha finito)"));
    dom.costruisci.disabled = true;
    try {
      const r = await R.post("api/azione", { tipo: "costruisci_mondo" });
      const riepilogo = r.riepilogo || r.uscita || r.testo || "Fatto.";
      R.svuota(dom.esito, typeof riepilogo === "string" ? R.pulisci(riepilogo) : JSON.stringify(riepilogo, null, 2));
      R.avviso("COSTRUISCIMONDO completato.", "ok");
      R.mondo(true).catch(() => {});
    } catch (e) {
      R.svuota(dom.esito, el("span", { style: "color:#f2a08c" }, e.message));
    } finally { dom.costruisci.disabled = false; }
  }

  async function stanze() {
    let mondo;
    try { mondo = await R.mondo(); } catch (e) { R.svuota(dom.risultati, el("div", { class: "vuoto" }, e.message)); return; }
    const aree = Object.fromEntries((mondo.aree || []).map((a) => [a.id, a]));
    if (!dom.area.options.length) {
      dom.area.append(el("option", { value: "" }, "Tutte le aree"), ...(mondo.aree || []).map((a) => el("option", { value: a.id }, a.nome)), el("option", { value: "-" }, "Senza area"));
    }
    const q = dom.cerca.value.trim().toLowerCase(), area = dom.area.value;
    const trovate = mondo.stanze.filter((s) => (!area || (area === "-" ? !s.area : s.area === area)) &&
      (!q || String(s.id) === q.replace("#", "") || [s.nome, s.nome_en, s.desc, s.desc_en].some((x) => R.pulisci(x || "").toLowerCase().includes(q))));
    R.svuota(dom.risultati, R.tabella([
      { titolo: "#", valore: (s) => s.id, classe: "num" },
      { titolo: "Stanza", valore: (s) => [el("strong", {}, R.pulisci(s.nome)), s.nome_en ? el("div", { class: "tenue" }, R.pulisci(s.nome_en)) : null] },
      { titolo: "Area", valore: (s) => s.area ? (aree[s.area] || {}).nome || s.area : el("span", { class: "tenue" }, "—") },
      { titolo: "Uscite", valore: (s) => (s.uscite || []).map((u) => u.nome).join(", ") || "—" },
      { titolo: "NPC", valore: (s) => s.npc || "", classe: "num" },
      { titolo: "Oggetti", valore: (s) => s.oggetti || "", classe: "num" },
    ], trovate.slice(0, 200), { clic: (s) => R.apriStanza(s.id), vuoto: "Nessuna stanza corrisponde." }),
    el("p", { class: "tenue" }, `${trovate.length} stanze${trovate.length > 200 ? " (le prime 200)" : ""} su ${mondo.stanze.length}.`));
  }

  /* Dettaglio di una stanza dall'API, con le azioni. */
  R.apriStanza = async function (id) {
    let s;
    try { s = await R.api(`api/stanza/${id}`); } catch (e) { R.avviso(e.message, "errore"); return; }
    let d = null;
    const contenuto = el("div", {},
      el("p", { class: "tenue", style: "margin:0" }, `#${s.id} · ${s.area || "senza area"}${s.nome_en ? ` · ${R.pulisci(s.nome_en)}` : ""}${s.buio ? " · buia" : ""}`),
      el("div", { class: "desc-stanza" }, R.pulisci(s.desc || "")),
      s.desc_en ? el("details", {}, el("summary", { class: "tenue" }, "Descrizione inglese"), el("div", { class: "desc-stanza" }, R.pulisci(s.desc_en))) : null,
      el("h3", { style: "margin:12px 0 6px" }, "Uscite"),
      (s.uscite || []).length ? el("div", { class: "bottoni" }, s.uscite.map((u) => el("button", { type: "button", class: "piccolo", title: u.nome_en || "",
        onclick: () => { d.close(); R.apriStanza(u.verso); } }, `${u.nome} → #${u.verso}${u.chiusa ? " (chiusa)" : ""}`))) : el("div", { class: "tenue" }, "Nessuna."),
      el("h3", { style: "margin:12px 0 6px" }, "Contenuto"),
      (s.contenuto || []).length ? el("ul", { class: "lista-eventi" }, s.contenuto.map((x) => el("li", { style: "grid-template-columns:7em 1fr auto" },
        el("span", { class: "tipo-evento" }, x.tipo), R.pulisci(x.nome),
        x.tipo === "giocatore" ? el("button", { type: "button", class: "piccolo", onclick: () => R.schedaPersonaggio(x.id) }, "Scheda") : el("span")))) : el("div", { class: "tenue" }, "Vuota."),
      el("div", { class: "bottoni", style: "margin-top:14px" },
        el("button", { type: "button", onclick: async () => { const p = await R.scegliPersonaggio("Chi teletrasportare qui?"); if (p) { d.close(); R.teletrasporta(p.id, p.nome, s.id); } } }, "Teletrasporta qui un giocatore…"),
        el("button", { type: "button", onclick: () => { d.close(); R.vaiSullaMappa({ stanza_id: s.id }); } }, "Vedi sulla mappa")),
    );
    d = R.mostra(R.pulisci(s.nome), contenuto);
  };

  function monta() {
    const c = R.$("#mondo");
    dom = {
      script: el("div"), wizlock: el("div"), esito: el("pre", { class: "uscita-comando", hidden: true }),
      costruisci: el("button", { type: "button", class: "pericolo" }, "Lancia COSTRUISCIMONDO"),
      cerca: el("input", { type: "search", placeholder: "Nome (anche inglese), descrizione o numero…" }),
      area: el("select"), risultati: el("div"),
    };
    dom.costruisci.addEventListener("click", costruisci);
    let t = null;
    dom.cerca.addEventListener("input", () => { clearTimeout(t); t = setTimeout(stanze, 150); });
    dom.area.addEventListener("change", stanze);
    R.svuota(c, el("div", { class: "griglia" },
      R.scheda("Script globali", dom.script, "c8"),
      R.scheda("Wizlock", dom.wizlock, "c4"),
      R.scheda("Costruzione del mondo", [el("p", { class: "tenue", style: "margin-top:0" },
        "COSTRUISCIMONDO riallinea il mondo vivo con i file (dopo un aggiornamento che tocca il mondo). Il riepilogo compare qui sotto."), dom.costruisci, dom.esito], "c12"),
      R.scheda("Stanze", [el("div", { class: "riga-form", style: "margin-bottom:12px" }, el("label", { class: "campo cresce" }, "Cerca", dom.cerca), el("label", { class: "campo" }, "Area", dom.area)), dom.risultati], "c12",
        el("button", { type: "button", class: "piccolo", onclick: () => { R.mondo(true).then(stanze).catch(() => {}); } }, "Rileggi")),
    ));
    stanze();
  }

  R.ascolta("stato", (s) => { if (dom && R.sezioni.mondo.aperta) script(s); });
  R.registra("mondo", {
    apri(prima) { if (prima) monta(); script(R.stato); },
  });

  /* ============================================================ Eventi */
  const eventi = { dati: [], dom: null, tab: null };
  // Audit del 15 dicembre 2026 (REG-13): il filtro per tipo chiede al gioco
  // solo quel tipo, invece di filtrare gli ultimi 3000 eventi (i tipi rari
  // più vecchi sparivano). L'elenco dei tipi è quello di game/world/regia/eventi.py.
  const TIPI_EVENTO = ["accesso", "accesso_fallito", "admin", "caso", "errore", "invasione", "livello", "morte", "nuovo_account",
    "nuovo_personaggio", "pk", "remort", "server", "uccisione", "uscita"];

  function rigaEvento(e) {
    return el("tr", {}, el("td", { class: "num", style: "white-space:nowrap" }, R.fmt.dataOra(e.ts)),
      el("td", {}, el("span", { class: `tipo-evento tipo-${e.tipo}` }, e.tipo.replace(/_/g, " "))),
      el("td", {}, R.pulisci(e.testo)),
      el("td", { class: "tenue mono", style: "font-size:.75rem" }, e.dati && Object.keys(e.dati).length ? JSON.stringify(e.dati) : ""));
  }

  function filtrati() {
    const d = eventi.dom, tipo = d.tipo.value, q = d.cerca.value.trim().toLowerCase();
    const da = d.da.value ? new Date(d.da.value + "T00:00").getTime() / 1000 : 0;
    const a = d.a.value ? new Date(d.a.value + "T23:59:59").getTime() / 1000 : Infinity;
    return eventi.dati.filter((e) => (!tipo || e.tipo === tipo) && e.ts >= da && e.ts <= a &&
      (!q || (e.testo || "").toLowerCase().includes(q) || JSON.stringify(e.dati || {}).toLowerCase().includes(q)));
  }

  function disegnaEventi() {
    const d = eventi.dom;
    const tipi = [...new Set(TIPI_EVENTO.concat(eventi.dati.map((e) => e.tipo)))].sort();
    const scelto = d.tipo.value;
    R.svuota(d.tipo, el("option", { value: "" }, "Tutti i tipi"), tipi.map((t) => el("option", { value: t, selected: t === scelto }, t.replace(/_/g, " "))));
    const f = filtrati().slice().reverse();
    R.svuota(d.lista, el("div", { class: "tabella-box" }, el("table", {},
      el("thead", {}, el("tr", {}, ["Quando", "Tipo", "Evento", "Dati"].map((t) => el("th", {}, t)))),
      d.corpo = el("tbody", {}, f.slice(0, 500).map(rigaEvento), f.length ? null : el("tr", {}, el("td", { colspan: 4, class: "vuoto" }, "Nessun evento."))))),
    el("p", { class: "tenue" }, `${f.length} eventi${f.length > 500 ? " (i più recenti 500)" : ""}, su ${eventi.dati.length} caricati.`));
  }

  async function registroGioco(c) {
    const d = eventi.dom = {
      tipo: el("select"), cerca: el("input", { type: "search", placeholder: "Testo o nome…" }),
      da: el("input", { type: "date" }), a: el("input", { type: "date" }), lista: el("div"),
    };
    for (const x of [d.da, d.a]) x.addEventListener("change", disegnaEventi);
    d.tipo.addEventListener("change", caricaEventi);
    let t = null;
    d.cerca.addEventListener("input", () => { clearTimeout(t); t = setTimeout(disegnaEventi, 150); });
    R.svuota(c, el("div", { class: "riga-form", style: "margin-bottom:12px" },
      el("label", { class: "campo" }, "Tipo", d.tipo), el("label", { class: "campo cresce" }, "Cerca", d.cerca),
      el("label", { class: "campo" }, "Dal", d.da), el("label", { class: "campo" }, "Al", d.a),
      el("button", { type: "button", onclick: caricaEventi }, "Ricarica")), d.lista);
    d.lista.append(el("div", { class: "caricamento" }, "Carico il registro…"));
    await caricaEventi();
  }

  async function caricaEventi() {
    const tipo = eventi.dom.tipo.value;
    try { eventi.dati = await R.api("api/eventi?limite=3000" + (tipo ? "&tipo=" + encodeURIComponent(tipo) : "")); } catch (e) { R.svuota(eventi.dom.lista, el("div", { class: "vuoto" }, e.message)); return; }
    disegnaEventi();
  }

  async function registroPannello(c) {
    const cerca = el("input", { type: "search", placeholder: "Azione, dettagli, esito, indirizzo…" });
    const lista = el("div");
    async function carica() {
      let rr;
      try { rr = await R.api(`api/registro?n=1000&cerca=${encodeURIComponent(cerca.value.trim())}`); } catch (e) { R.svuota(lista, el("div", { class: "vuoto" }, e.message)); return; }
      R.svuota(lista, R.tabella([
        { titolo: "Quando", valore: (r) => R.fmt.dataOra(r.ts), classe: "num" },
        { titolo: "Chi", valore: (r) => r.utente },
        { titolo: "Indirizzo", valore: (r) => el("span", { class: "mono" }, r.ip) },
        { titolo: "Azione", valore: (r) => el("strong", {}, r.azione) },
        { titolo: "Dettagli", valore: (r) => Object.keys(r.dettagli || {}).length ? el("span", { class: "mono tenue", style: "font-size:.75rem" }, JSON.stringify(r.dettagli)) : "" },
        { titolo: "Esito", valore: (r) => [r.ok ? R.etichetta("ok", "ok") : R.etichetta("no", "no"), " ", el("span", { class: "tenue" }, (r.esito || "").slice(0, 160))] },
      ], rr, { vuoto: "Il registro è vuoto." }));
    }
    let t = null;
    cerca.addEventListener("input", () => { clearTimeout(t); t = setTimeout(carica, 250); });
    R.svuota(c, el("p", { class: "tenue", style: "margin-top:0" }, "Ogni azione fatta da qui: accessi, comandi, avvii e arresti, regolazioni. Le password non vengono mai scritte."),
      el("div", { class: "riga-form", style: "margin-bottom:12px" }, el("label", { class: "campo cresce" }, "Cerca", cerca)), lista);
    carica();
  }

  R.ascolta("evento", (e) => {
    eventi.dati.push(e);
    if (!eventi.dom || !R.sezioni.eventi.aperta || !eventi.dom.corpo || !eventi.dom.corpo.isConnected) return;
    const f = filtrati();
    if (f[f.length - 1] === e) {
      const r = rigaEvento(e);
      r.classList.add("nuovo");
      const vuota = eventi.dom.corpo.querySelector(".vuoto");
      if (vuota) vuota.parentElement.remove();
      eventi.dom.corpo.prepend(r);
    }
  });

  R.registra("eventi", {
    apri() {
      eventi.tab = R.tab(R.$("#eventi"), [
        { id: "gioco", titolo: "Registro del gioco", apri: registroGioco },
        { id: "pannello", titolo: "Registro della regia", apri: registroPannello },
      ], eventi.tab ? eventi.tab.attiva : "gioco");
    },
  });
})(window.R);
