/* Regia di CthulhuMUD - Moderazione: canali, ban, annunci, messaggi privati. */
"use strict";

(function (R) {
  const el = R.el;
  let tab = null;
  let account = null;

  async function elencoAccount() {
    if (!account) account = await R.api("api/account");
    return account;
  }
  async function scegliAccount(titolo, testo) {
    let aa;
    try { aa = await elencoAccount(); } catch (e) { R.avviso(e.message, "errore"); return null; }
    const v = await R.conferma({ titolo, testo, ok: "Conferma",
      campi: [{ nome: "id", etichetta: "Account", tipo: "select", opzioni: aa.slice().sort((a, b) => a.nome.localeCompare(b.nome)).map((a) => [a.id, a.nome + (a.connesso ? " (connesso)" : "")]) }] });
    return v ? Number(v.id) : null;
  }

  /* ------------------------------------------------------------ canali */
  async function canali(c) {
    c.append(el("div", { class: "caricamento" }, "Carico i canali…"));
    let cc;
    try { cc = await R.api("api/canali"); } catch (e) { R.svuota(c, el("div", { class: "vuoto" }, e.message)); return; }
    const griglia = el("div", { class: "griglia" });
    for (const ch of cc) {
      const storia = el("div", { class: "uscita-comando", style: "max-height:220px;margin-top:0" }, el("span", { class: "tenue" }, "…"));
      const testo = el("input", { type: "text", placeholder: `Messaggio su ${ch.nome} come «Regia»` });
      const invia = el("button", { type: "button", class: "primario" }, "Invia");
      invia.addEventListener("click", async () => {
        if (!testo.value.trim()) return;
        await R.azione({ tipo: "canale_annuncio", canale: ch.nome, testo: testo.value.trim() }).then(() => { testo.value = ""; caricaStoria(); }).catch(() => {});
      });
      testo.addEventListener("keydown", (ev) => { if (ev.key === "Enter") invia.click(); });
      async function caricaStoria() {
        try {
          const st = await R.api(`api/canale/${encodeURIComponent(ch.nome)}/storia?righe=60`);
          R.svuota(storia, st.length ? st.map((r) => el("div", {}, el("span", { class: "tenue" }, R.fmt.giornoOra(r.ts) + " "), R.pulisci(r.testo))) : el("span", { class: "tenue" }, "Silenzio."));
          storia.scrollTop = storia.scrollHeight;
        } catch (e) { R.svuota(storia, el("span", { class: "tenue" }, e.message)); }
      }
      const silenzia = el("button", { type: "button", class: "piccolo pericolo" }, "Silenzia…");
      silenzia.addEventListener("click", async () => {
        const id = await scegliAccount(`Silenziare su ${ch.nome}`, "L'account non potrà più scrivere su questo canale.");
        if (id) { await R.azione({ tipo: "canale_silenzia", canale: ch.nome, account_id: id }).catch(() => {}); tab.apri("canali"); }
      });
      const silenziati = (ch.silenziati || []).map((s) => {
        const nome = typeof s === "object" ? s.nome : s;
        const id = typeof s === "object" ? s.id : null;
        return el("span", {}, R.etichetta(nome, "no"), " ", el("button", { type: "button", class: "link", onclick: async () => {
          let aid = id;
          if (!aid) { try { aid = ((await elencoAccount()).find((a) => a.nome === nome) || {}).id; } catch (e) { /* niente */ } }
          if (!aid) { R.avviso(`Non trovo l'account ${nome}.`, "errore"); return; }
          if (await R.conferma({ titolo: `Riabilitare ${nome} su ${ch.nome}?`, ok: "Riabilita" })) {
            await R.azione({ tipo: "canale_riabilita", canale: ch.nome, account_id: aid }).catch(() => {}); tab.apri("canali");
          }
        } }, "riabilita"), " ");
      });
      griglia.append(R.scheda(ch.nome, [
        el("p", { class: "tenue", style: "margin:0 0 8px" }, ch.descrizione || "", (ch.alias || []).length ? ` · alias ${ch.alias.join(", ")}` : "", ` · ${R.fmt.num(ch.iscritti)} iscritti`),
        silenziati.length ? el("p", { style: "margin:0 0 8px" }, "Silenziati: ", silenziati) : null,
        (ch.banditi || []).length ? el("p", { style: "margin:0 0 8px" }, "Banditi: ", ch.banditi.map((b) => R.etichetta(typeof b === "object" ? b.nome : b, "no"))) : null,
        storia, el("div", { class: "riga-form", style: "margin-top:10px" }, el("label", { class: "campo cresce" }, "Annuncio sul canale", testo), invia),
      ], "c6", el("span", { class: "bottoni" }, silenzia, el("button", { type: "button", class: "piccolo", onclick: caricaStoria }, "Aggiorna"))));
      caricaStoria();
    }
    R.svuota(c, cc.length ? griglia : el("div", { class: "vuoto" }, "Nessun canale."));
  }

  /* ------------------------------------------------------------ ban */
  async function ban(c) {
    c.append(el("div", { class: "caricamento" }, "Carico i ban…"));
    let b;
    try { b = await R.api("api/ban"); } catch (e) { R.svuota(c, el("div", { class: "vuoto" }, e.message)); return; }
    const nome = (x) => typeof x === "object" ? (x.nome || x.indirizzo || JSON.stringify(x)) : String(x);
    const motivo = (x) => typeof x === "object" && x.motivo ? x.motivo : "";
    const tAcc = R.tabella([
      { titolo: "Account", valore: (x) => el("strong", {}, nome(x)) },
      { titolo: "Motivo", valore: (x) => motivo(x) || el("span", { class: "tenue" }, "—") },
      { titolo: "", classe: "azioni", valore: (x) => el("button", { type: "button", class: "piccolo", onclick: async () => {
        let id = typeof x === "object" ? x.id : null;
        if (!id) { try { id = ((await elencoAccount()).find((a) => a.nome === nome(x)) || {}).id; } catch (e) { /* niente */ } }
        if (!id) { R.avviso(`Non trovo l'account ${nome(x)}.`, "errore"); return; }
        if (await R.conferma({ titolo: `Togliere il ban a ${nome(x)}?`, ok: "Togli" })) { await R.azione({ tipo: "sbanna", account_id: id }).catch(() => {}); account = null; tab.apri("ban"); }
      } }, "Togli") },
    ], b.account || [], { vuoto: "Nessun account bannato." });
    const tInd = R.tabella([
      { titolo: "Indirizzo", valore: (x) => el("span", { class: "mono" }, nome(x)) },
      { titolo: "Motivo", valore: (x) => motivo(x) || el("span", { class: "tenue" }, "—") },
      { titolo: "", classe: "azioni", valore: (x) => el("button", { type: "button", class: "piccolo", onclick: async () => {
        if (await R.conferma({ titolo: `Togliere il ban a ${nome(x)}?`, ok: "Togli" })) { await R.azione({ tipo: "sbanna", indirizzo: nome(x) }).catch(() => {}); tab.apri("ban"); }
      } }, "Togli") },
    ], b.indirizzi || [], { vuoto: "Nessun indirizzo bannato." });

    const bAcc = el("button", { type: "button", class: "pericolo" }, "Banna un account…");
    bAcc.addEventListener("click", async () => {
      let aa;
      try { aa = await elencoAccount(); } catch (e) { R.avviso(e.message, "errore"); return; }
      const v = await R.conferma({ titolo: "Bannare un account", ok: "Banna", pericolo: true, campi: [
        { nome: "id", etichetta: "Account", tipo: "select", opzioni: aa.filter((a) => !a.bannato).sort((a, b) => a.nome.localeCompare(b.nome)).map((a) => [a.id, a.nome]) },
        { nome: "motivo", etichetta: "Motivo", richiesto: true }] });
      if (v) { await R.azione({ tipo: "banna", account_id: Number(v.id), motivo: v.motivo }).catch(() => {}); account = null; tab.apri("ban"); }
    });
    const bInd = el("button", { type: "button", class: "pericolo" }, "Banna un indirizzo…");
    bInd.addEventListener("click", async () => {
      const v = await R.conferma({ titolo: "Bannare un indirizzo", ok: "Banna", pericolo: true, testo: "Come nel comando BAN: un IPv4 anche con caratteri jolly (203.0.113.*), una rete (203.0.113.0/24) o un IPv6 (2001:db8::7, 2001:db8::/48). Le sessioni connesse da quell'indirizzo vengono chiuse.",
        campi: [{ nome: "indirizzo", etichetta: "Indirizzo IP", richiesto: true, segnaposto: "203.0.113.7" }, { nome: "motivo", etichetta: "Motivo", richiesto: true }] });
      if (v) { await R.azione({ tipo: "banna", indirizzo: v.indirizzo.trim(), motivo: v.motivo }).catch(() => {}); tab.apri("ban"); }
    });
    R.svuota(c, el("div", { class: "griglia" },
      R.scheda("Account bannati", tAcc, "c6", bAcc),
      R.scheda("Indirizzi bannati", tInd, "c6", bInd)));
  }

  /* ------------------------------------------------------------ messaggi e annunci */
  async function messaggi(c) {
    const it = el("textarea", { rows: 3, placeholder: "Testo in italiano" });
    const en = el("textarea", { rows: 3, placeholder: "English text (optional)" });
    const annuncio = el("button", { type: "button", class: "primario" }, "Annuncia a tutti");
    annuncio.addEventListener("click", async () => {
      if (!it.value.trim()) { R.avviso("Scrivi almeno il testo italiano.", "errore"); return; }
      if (await R.conferma({ titolo: "Annuncio a tutti", testo: it.value.trim(), ok: "Annuncia" }))
        await R.azione({ tipo: "annuncio", it: it.value.trim(), en: en.value.trim() || undefined }).then(() => { it.value = ""; en.value = ""; }).catch(() => {});
    });
    const privato = el("button", { type: "button" }, "Messaggio privato…");
    privato.addEventListener("click", async () => {
      const p = await R.scegliPersonaggio("A chi scrivere?");
      if (p) R.messaggioA(p.id, p.nome);
    });
    const tele = el("button", { type: "button" }, "Teletrasporta un personaggio…");
    tele.addEventListener("click", async () => {
      const p = await R.scegliPersonaggio("Chi spostare?");
      if (p) R.teletrasporta(p.id, p.nome);
    });
    R.svuota(c, el("div", { class: "griglia" },
      R.scheda("Annuncio a tutti i connessi", [
        el("p", { class: "tenue", style: "margin-top:0" }, "Ognuno lo legge nella sua lingua; senza testo inglese, arriva a tutti quello italiano."),
        el("label", { class: "campo" }, "Italiano", it), el("div", { style: "height:8px" }), el("label", { class: "campo" }, "Inglese", en),
        el("div", { style: "height:10px" }), annuncio], "c7"),
      R.scheda("A un personaggio", [
        el("p", { class: "tenue", style: "margin-top:0" }, "Un messaggio dall'amministrazione, o un trasferimento d'urgenza."),
        el("div", { class: "bottoni" }, privato, tele)], "c5"),
    ));
  }

  R.registra("moderazione", {
    apri() {
      account = null;
      tab = R.tab(R.$("#moderazione"), [
        { id: "canali", titolo: "Canali", apri: canali },
        { id: "ban", titolo: "Ban", apri: ban },
        { id: "messaggi", titolo: "Annunci e messaggi", apri: messaggi },
      ], tab ? tab.attiva : "canali");
    },
  });
})(window.R);
