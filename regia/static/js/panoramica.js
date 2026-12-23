/* Regia di CthulhuMUD - Panoramica: stato, controllo, connessi, risorse, eventi, script. */
"use strict";

(function (R) {
  const el = R.el;
  let dom = null;
  let attesaPredefinita = 60;
  const serie = { ts: [], connessi: [], cpu_server: [], rss_server: [] };

  const NOMI_AZIONE = { avvia: "Avvio", ferma: "Arresto", reload: "Reload", riavvia: "Riavvio" };

  function monta() {
    const c = R.$("#panoramica");
    dom = {
      strisce: el("div"),
      gioco: el("div"), bottoni: el("div", { class: "bottoni" }),
      connessi: el("div"), mondo: el("div", { class: "tasselli" }),
      risorse: el("div"), mini: el("div"),
      eventi: el("ul", { class: "lista-eventi" }),
      script: el("div"),
    };
    const it = el("textarea", { rows: 2, placeholder: "Testo in italiano (a chi gioca in italiano, e a tutti se manca l'inglese)" });
    const en = el("textarea", { rows: 2, placeholder: "English text (optional)" });
    const invia = el("button", { class: "primario", type: "button" }, "Annuncia a tutti");
    invia.addEventListener("click", async () => {
      if (!it.value.trim()) { R.avviso("Scrivi almeno il testo italiano.", "errore"); return; }
      if (!(await R.conferma({ titolo: "Annuncio a tutti", testo: `«${it.value.trim()}»${en.value.trim() ? `\n«${en.value.trim()}»` : ""}`, ok: "Annuncia" }))) return;
      await R.azione({ tipo: "annuncio", it: it.value.trim(), en: en.value.trim() || undefined }).then(() => { it.value = ""; en.value = ""; }).catch(() => {});
    });

    for (const [azione, testo, classe] of [["avvia", "Avvia", "primario"], ["reload", "Reload", ""], ["riavvia", "Riavvia", ""], ["ferma", "Ferma", "pericolo"]]) {
      const b = el("button", { type: "button", class: classe, dataset: { azione } }, testo);
      b.addEventListener("click", () => controlla(azione));
      dom.bottoni.append(b);
    }

    R.svuota(c, dom.strisce, el("div", { class: "griglia" },
      R.scheda("Il gioco", [dom.gioco, el("div", { style: "height:12px" }), dom.bottoni], "c4"),
      R.scheda("Connessi ora", dom.connessi, "c4", el("button", { class: "piccolo", type: "button", onclick: () => { location.hash = "#giocatori"; } }, "Tutti")),
      R.scheda("Il mondo", dom.mondo, "c4"),
      R.scheda("Risorse", dom.risorse, "c6"),
      R.scheda("Ultime due ore", dom.mini, "c6", el("button", { class: "piccolo", type: "button", onclick: () => { location.hash = "#telemetria"; } }, "Telemetria")),
      R.scheda("Ultimi eventi", dom.eventi, "c7", el("button", { class: "piccolo", type: "button", onclick: () => { location.hash = "#eventi"; } }, "Registro")),
      R.scheda("Annuncio a tutti", [el("label", { class: "campo" }, "Italiano", it), el("div", { style: "height:8px" }),
        el("label", { class: "campo" }, "Inglese", en), el("div", { style: "height:10px" }), invia], "c5"),
      R.scheda("Battito degli script globali", dom.script, "c12"),
    ));

    R.api("api/impostazioni").then((i) => { attesaPredefinita = i.attesa_spegnimento_s; }).catch(() => {});
    caricaEventi();
    caricaMini();
    setInterval(() => { if (R.sezioni.panoramica.aperta && R.stato) strisce(R.stato); }, 1000);
  }

  async function controlla(azione) {
    let corpo = { azione };
    if (azione === "avvia") {
      if (!(await R.conferma({ titolo: "Avviare il gioco?", testo: "Lancia «evennia start» nella cartella del gioco.", ok: "Avvia" }))) return;
    } else {
      const spiega = {
        ferma: "Spegne server e portal: tutti i giocatori vengono disconnessi.",
        reload: "Ricarica il codice del server: i giocatori restano connessi.",
        riavvia: "Ferma e riaccende server e portal (evennia reboot): tutti vengono disconnessi per qualche istante.",
      }[azione];
      const v = await R.conferma({
        titolo: `${NOMI_AZIONE[azione]} del gioco`, testo: spiega, ok: NOMI_AZIONE[azione], pericolo: azione !== "reload",
        campi: [
          { nome: "annuncio", etichetta: "Avvisa prima i giocatori (in italiano e in inglese)", tipo: "checkbox", valore: true },
          { nome: "attesa_s", etichetta: "Attesa prima di procedere (secondi)", tipo: "number", min: 0, max: 900, valore: attesaPredefinita },
          { nome: "testo_it", etichetta: "Aggiunta all'avviso, italiano (facoltativa)", segnaposto: "es. Torniamo fra dieci minuti." },
          { nome: "testo_en", etichetta: "Aggiunta all'avviso, inglese (facoltativa)", segnaposto: "e.g. Back in ten minutes." },
        ],
      });
      if (!v) return;
      corpo = { azione, annuncio: v.annuncio, attesa_s: Number(v.attesa_s || 0), testo_it: v.testo_it, testo_en: v.testo_en };
    }
    try {
      const r = await R.post("api/gioco", corpo);
      R.avviso(r.testo, "ok");
    } catch (e) { R.avviso(e.message, "errore"); }
  }

  function strisce(s) {
    const out = [];
    if (s.motore_spento) {
      out.push(el("div", { class: "striscia pericolo" }, el("strong", {}, "Interruttore motore spento."),
        " CthulhuMUD è stato spento di proposito dalla landing di Balthasar: il pannello non lo avvia. Riaccendi con «servizio accendi cthulhumud»."));
    }
    if (s.fermato_dal_pannello && !s.acceso && !s.motore_spento) {
      out.push(el("div", { class: "striscia" }, el("strong", {}, "Fermato dal pannello."),
        " Il watchdog di Balthasar non lo riaccende finché non lo avvii da qui (o finché qualcuno non lo riaccende in un altro modo)."));
    }
    const c = s.in_corso;
    if (c) {
      const resta = Math.max(0, c.scade - Date.now() / 1000);
      const annulla = el("button", { type: "button", class: "piccolo pericolo" }, "Annulla");
      annulla.addEventListener("click", async () => { try { R.avviso((await R.post("api/gioco/annulla")).testo, "ok"); } catch (e) { R.avviso(e.message, "errore"); } });
      out.push(el("div", { class: "striscia" }, el("span", { class: "lampada attesa" }),
        el("strong", {}, `${NOMI_AZIONE[c.azione]} in corso`),
        c.fase === "attesa" ? ` · si procede fra ${R.fmt.durata(resta)}` : " · esecuzione…",
        el("span", { class: "spazio" }), c.fase === "attesa" ? annulla : null));
    } else if (s.ultima_azione && !s.ultima_azione.ok && Date.now() / 1000 - s.ultima_azione.ts < 600) {
      out.push(el("div", { class: "striscia pericolo" }, el("strong", {}, `${NOMI_AZIONE[s.ultima_azione.azione]}: non riuscito. `),
        el("span", { class: "mono" }, (s.ultima_azione.testo || "").slice(-300))));
    }
    R.svuota(dom.strisce, out);
  }

  function misura(nome, valore, perc, testo) {
    const i = el("i", { class: perc >= 90 ? "critico" : perc >= 70 ? "alto" : "" });
    i.style.width = `${Math.max(0, Math.min(100, perc || 0))}%`;
    return el("div", { class: "misura" }, el("span", {}, nome), el("span", { class: "barra" }, i), el("span", { class: "val" }, testo !== undefined ? testo : valore));
  }

  function aggiorna(s) {
    if (!dom) return;
    strisce(s);
    const api = s.api || {};
    const stato = !s.acceso ? ["spento", "Spento"] : s.api_ok ? ["acceso", "Acceso"] : ["attesa", "Acceso, ma l'API tace"];
    R.svuota(dom.gioco,
      el("div", { style: "display:flex;align-items:center;gap:10px;margin-bottom:10px" }, el("span", { class: "lampada " + stato[0] }),
        el("span", { class: "cifra", style: "font-size:1.6rem" }, stato[1])),
      el("dl", { class: "dettagli-griglia" },
        el("dt", {}, "Da"), el("dd", {}, s.acceso && s.avviato ? `${R.fmt.durata(Date.now() / 1000 - s.avviato)} (${R.fmt.dataOra(s.avviato)})` : "—"),
        el("dt", {}, "Commit"), el("dd", { class: "mono" }, api.commit || "—"),
        el("dt", {}, "Evennia"), el("dd", {}, api.versione_evennia || "—"),
        el("dt", {}, "Ora di gioco"), el("dd", {}, api.ora_di_gioco ? `${api.ora_di_gioco}${api.luna ? ` · luna ${api.luna}` : ""}` : "—"),
        api.meteo ? el("dt", {}, "Tempo") : null, api.meteo ? el("dd", {}, api.meteo) : null,
        api.invasione ? el("dt", {}, "Invasione") : null, api.invasione ? el("dd", {}, api.invasione) : null,
        el("dt", {}, "Wizlock"), el("dd", {}, api.wizlock === undefined ? "—" : [
          R.etichetta(api.wizlock ? "attivo" : "spento", api.wizlock ? "attenzione" : ""), " ",
          el("button", { class: "piccolo", type: "button", onclick: () => wizlock(!api.wizlock) }, api.wizlock ? "Togli" : "Attiva")]),
        !s.api_ok && s.api_errore ? [el("dt", {}, "API"), el("dd", { class: "tenue" }, s.api_errore)] : null,
      ));
    const occupato = !!s.in_corso;
    for (const b of dom.bottoni.querySelectorAll("button")) {
      const a = b.dataset.azione;
      b.disabled = occupato || (a === "avvia" ? (s.acceso || s.motore_spento) : !s.acceso);
    }

    const cl = api.connessi_lingue || {};
    R.svuota(dom.connessi,
      el("div", { style: "display:flex;align-items:baseline;gap:14px;margin-bottom:10px" },
        el("span", { class: "cifra" }, s.api_ok ? R.fmt.num(api.sessioni) : "—", el("small", {}, "sessioni")),
        el("span", {}, R.lingua("it"), " ", R.fmt.num(cl.it || 0)), el("span", {}, R.lingua("en"), " ", R.fmt.num(cl.en || 0))),
      dom.listaConnessi || (dom.listaConnessi = el("div")));
    if (s.api_ok && R.sezioni.panoramica.aperta) caricaConnessi(api.sessioni);

    const t = [["Account", api.account], ["Personaggi", api.personaggi], ["Stanze", api.stanze], ["Uscite", api.uscite],
      ["NPC", api.npc], ["Mostri vivi", api.mostri_vivi], ["Oggetti", api.oggetti]];
    R.svuota(dom.mondo, t.map(([n, v]) => el("div", { class: "tassello" }, el("div", { class: "nome" }, n), el("div", { class: "valore" }, s.api_ok ? R.fmt.num(v) : "—"))));

    const h = s.host || {}, srv = s.server, por = s.portal;
    const memTot = h.mem_totale ? h.mem_totale / 1048576 : null;
    R.svuota(dom.risorse,
      misura("Server CPU", null, srv && srv.cpu, srv ? R.fmt.perc(srv.cpu) : "spento"),
      misura("Server RAM", null, srv && memTot ? (100 * srv.rss) / memTot : 0, srv ? R.fmt.mib(srv.rss) : "—"),
      misura("Portal CPU", null, por && por.cpu, por ? R.fmt.perc(por.cpu) : "spento"),
      misura("Portal RAM", null, por && memTot ? (100 * por.rss) / memTot : 0, por ? R.fmt.mib(por.rss) : "—"),
      misura("Macchina CPU", null, h.cpu, R.fmt.perc(h.cpu)),
      misura("Memoria", null, h.mem, h.mem_totale ? `${R.fmt.byte(h.mem_usata)} · ${R.fmt.perc(h.mem)}` : R.fmt.perc(h.mem)),
      misura("Disco", null, h.disco, R.fmt.perc(h.disco)),
      misura("Carico", null, h.carico && h.cpu_n ? (100 * h.carico[0]) / h.cpu_n : 0, h.carico ? `${R.fmt.num(h.carico[0], 2)} · ${R.fmt.num(h.carico[2], 2)}` : "—"),
    );

    const sc = api.script || [];
    R.svuota(dom.script, s.api_ok ? R.tabella([
      { titolo: "Script", valore: (x) => el("span", { class: "mono" }, x.chiave) },
      { titolo: "Stato", valore: (x) => x.attivo ? R.etichetta("attivo", "ok") : R.etichetta("fermo", "no") },
      { titolo: "Intervallo", valore: (x) => R.fmt.durata(x.intervallo), classe: "num" },
      { titolo: "Prossimo battito", valore: (x) => x.prossimo_s === null || x.prossimo_s === undefined ? "—" : `fra ${R.fmt.durata(x.prossimo_s)}`, classe: "num" },
      { titolo: "Ripetizioni", valore: (x) => x.ripetizioni ? R.fmt.num(x.ripetizioni) : "∞", classe: "num" },
      { titolo: "", valore: (x) => x.attivo ? null : el("button", { class: "piccolo", type: "button", onclick: () => riarma(x.chiave) }, "Riarma"), classe: "azioni" },
    ], sc, { vuoto: "Nessuno script globale." }) : el("div", { class: "vuoto" }, "Il gioco non risponde."));
  }

  async function wizlock(attivo) {
    if (!(await R.conferma({ titolo: attivo ? "Attivare il wizlock?" : "Togliere il wizlock?",
      testo: attivo ? "Solo lo staff potrà entrare nel gioco." : "Tutti potranno di nuovo entrare.", ok: attivo ? "Attiva" : "Togli" }))) return;
    await R.azione({ tipo: "wizlock", attivo }).catch(() => {});
  }

  async function riarma(chiave) {
    if (!(await R.conferma({ titolo: "Riarmare lo script?", testo: chiave, ok: "Riarma" }))) return;
    await R.azione({ tipo: "riarma_script", chiave }).catch(() => {});
  }
  R.riarmaScript = riarma;

  let ultimoCaricoConnessi = 0;
  async function caricaConnessi(n) {
    if (Date.now() - ultimoCaricoConnessi < 9000) return;
    ultimoCaricoConnessi = Date.now();
    let ss = [];
    if (n) { try { ss = await R.api("api/sessioni"); } catch (e) { return; } }
    ss.sort((a, b) => (a.personaggio || "").localeCompare(b.personaggio || ""));
    R.svuota(dom.listaConnessi, ss.length ? el("ul", { class: "lista-eventi" }, ss.slice(0, 10).map((x) =>
      el("li", { style: "grid-template-columns:auto 1fr auto" }, R.lingua(x.lingua),
        el("span", {}, el("strong", {}, x.personaggio || x.account), " ", el("span", { class: "tenue" }, R.pulisci(x.stanza || ""))),
        el("span", { class: "tenue" }, x.inattivo_s > 300 ? `inattivo ${R.fmt.durata(x.inattivo_s)}` : "")))) :
      el("div", { class: "tenue" }, "Nessuno è connesso. Arkham dorme."));
    if (ss.length > 10) dom.listaConnessi.append(el("div", { class: "tenue" }, `…e altri ${ss.length - 10}.`));
  }

  function riga(e, nuovo) {
    return el("li", { class: nuovo ? "nuovo" : "" }, el("span", { class: "quando" }, R.fmt.giornoOra(e.ts)),
      el("span", { class: `tipo-evento tipo-${e.tipo}` }, e.tipo.replace(/_/g, " ")), el("span", { class: "testo-evento" }, R.pulisci(e.testo)));
  }

  async function caricaEventi() {
    try {
      const ev = await R.api("api/eventi?limite=12");
      R.svuota(dom.eventi, ev.slice().reverse().map((e) => riga(e)));
      if (!ev.length) dom.eventi.append(el("li", { class: "tenue" }, "Nessun evento registrato."));
    } catch (e) {
      R.svuota(dom.eventi, el("li", { class: "tenue" }, e.message));
    }
  }

  async function caricaMini() {
    try {
      const t = await R.api("api/telemetria?periodo=2h");
      serie.ts = t.ts; serie.connessi = t.serie.connessi; serie.cpu_server = t.serie.cpu_server; serie.rss_server = t.serie.rss_server;
      disegnaMini();
    } catch (e) { /* niente */ }
  }

  function disegnaMini() {
    const ultimo = (a) => { for (let i = a.length - 1; i >= 0; i--) if (a[i] !== null && a[i] !== undefined) return a[i]; return null; };
    const voci = [["Connessi", serie.connessi, "var(--s1)", (v) => R.fmt.num(v)], ["CPU del server", serie.cpu_server, "var(--s2)", R.fmt.perc],
      ["RAM del server", serie.rss_server, "var(--s4)", R.fmt.mib]];
    R.svuota(dom.mini);
    for (const [nome, valori, colore, fmt] of voci) {
      const g = el("div");
      dom.mini.append(el("div", { style: "display:grid;grid-template-columns:8.5em 1fr 5.5em;gap:10px;align-items:center;margin:4px 0" },
        el("span", { class: "tenue" }, nome), g, el("strong", { style: "text-align:right" }, fmt(ultimo(valori)))));
      R.G.scintilla(g, valori, { colore });
    }
    if (!serie.ts.length) dom.mini.append(el("div", { class: "tenue" }, "I campioni arrivano ogni mezzo minuto."));
  }

  R.ascolta("stato", (s) => { if (dom) aggiorna(s); });
  R.ascolta("evento", (e) => {
    if (!dom) return;
    const v = dom.eventi.querySelector("li.tenue"); if (v) v.remove();
    dom.eventi.prepend(riga(e, true));
    while (dom.eventi.children.length > 12) dom.eventi.lastChild.remove();
  });
  R.ascolta("campione", (c) => {
    if (!dom) return;
    serie.ts.push(c.ts); serie.connessi.push(c.connessi); serie.cpu_server.push(c.cpu_server); serie.rss_server.push(c.rss_server);
    const limite = Date.now() / 1000 - 7200;
    while (serie.ts.length && serie.ts[0] < limite) { serie.ts.shift(); serie.connessi.shift(); serie.cpu_server.shift(); serie.rss_server.shift(); }
    if (R.sezioni.panoramica.aperta) disegnaMini();
  });
  R.ascolta("azione", (a) => {
    R.avviso(`${NOMI_AZIONE[a.azione] || a.azione}: ${a.ok ? "fatto" : a.testo === "annullato" ? "annullato" : "non riuscito"}`, a.ok ? "ok" : "errore");
  });

  R.registra("panoramica", {
    apri(prima) {
      if (prima) monta(); else { caricaEventi(); caricaMini(); }
      ultimoCaricoConnessi = 0;
      if (R.stato) aggiorna(R.stato);
      else R.api("api/stato").then((s) => { R.stato = s; R.smista("stato", s); }).catch(() => {});
    },
  });
})(window.R);
