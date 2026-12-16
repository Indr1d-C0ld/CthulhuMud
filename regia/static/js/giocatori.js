/* Regia di CthulhuMUD - Giocatori: sessioni, account, personaggi con scheda e azioni. */
"use strict";

(function (R) {
  const el = R.el;
  let tab = null;
  const PERMESSI = ["Player", "Helper", "Builder", "Admin", "Developer"];

  /* ------------------------------------------------------------ connessi */
  async function connessi(c) {
    c.append(el("div", { class: "caricamento" }, "Carico le sessioni…"));
    let ss;
    try { ss = await R.api("api/sessioni"); } catch (e) { R.svuota(c, el("div", { class: "vuoto" }, e.message)); return; }
    ss.sort((a, b) => a.connesso_da - b.connesso_da);
    R.svuota(c, R.tabella([
      { titolo: "Personaggio", valore: (s) => el("strong", {}, s.personaggio || "—") },
      { titolo: "Account", valore: (s) => s.account },
      { titolo: "Lingua", valore: (s) => R.lingua(s.lingua) },
      { titolo: "Stanza", valore: (s) => s.stanza ? [R.pulisci(s.stanza), " ", el("span", { class: "tenue" }, `#${s.stanza_id}`)] : "—" },
      { titolo: "Area", valore: (s) => s.area || "—" },
      { titolo: "Client", valore: (s) => [s.protocollo || "?", s.client ? el("span", { class: "tenue" }, ` · ${s.client}`) : null] },
      { titolo: "Indirizzo", valore: (s) => el("span", { class: "mono" }, s.indirizzo || "—") },
      { titolo: "Connesso da", valore: (s) => R.fmt.durata(Date.now() / 1000 - s.connesso_da), classe: "num" },
      { titolo: "Inattivo", valore: (s) => R.fmt.durata(s.inattivo_s), classe: "num" },
      { titolo: "", classe: "azioni", valore: (s) => el("span", { class: "bottoni", style: "justify-content:flex-end" },
        s.personaggio_id ? el("button", { class: "piccolo", type: "button", onclick: () => R.messaggioA(s.personaggio_id, s.personaggio) }, "Messaggio") : null,
        s.personaggio_id ? el("button", { class: "piccolo", type: "button", onclick: () => R.vaiSullaMappa({ personaggio_id: s.personaggio_id, stanza_id: s.stanza_id }) }, "Mappa") : null,
        el("button", { class: "piccolo pericolo", type: "button", onclick: () => espelli({ sessid: s.sessid }, s.personaggio || s.account) }, "Espelli")) },
    ], ss, { vuoto: "Nessuno è connesso." }), el("p", { class: "tenue" }, `${ss.length} sessioni.`));
  }

  async function espelli(chi, nome) {
    const v = await R.conferma({ titolo: `Espellere ${nome}?`, testo: "La connessione viene chiusa (come BOOT).", ok: "Espelli", pericolo: true,
      campi: [{ nome: "motivo", etichetta: "Motivo (lo vede il giocatore)", valore: "" }] });
    if (v) { await R.azione({ tipo: "espelli", ...chi, motivo: v.motivo }).catch(() => {}); if (tab) tab.apri(tab.attiva); }
  }

  /* ------------------------------------------------------------ account */
  async function account(c) {
    c.append(el("div", { class: "caricamento" }, "Carico gli account…"));
    let aa;
    try { aa = await R.api("api/account"); } catch (e) { R.svuota(c, el("div", { class: "vuoto" }, e.message)); return; }
    const cerca = el("input", { type: "search", placeholder: "Cerca per nome o email…" });
    const filtro = el("select", {}, [["tutti", "Tutti"], ["connessi", "Connessi"], ["staff", "Staff"], ["bannati", "Bannati"], ["it", "Lingua italiana"], ["en", "Lingua inglese"], ["inattivi", "Assenti da 30 giorni"]]
      .map(([v, t]) => el("option", { value: v }, t)));
    const lista = el("div"), dettaglio = el("div");
    // Audit del 15 dicembre 2026 (APP-8): l'API manda i permessi in minuscolo («player»): il
    // confronto con «Player» metteva fra lo staff tutti gli account.
    const staff = (a) => a.superuser || (a.permessi || []).some((p) => p.toLowerCase() !== "player");
    function disegna() {
      const q = cerca.value.trim().toLowerCase(), f = filtro.value, ora = Date.now() / 1000;
      const righe = aa.filter((a) => (!q || a.nome.toLowerCase().includes(q) || (a.email || "").toLowerCase().includes(q)) &&
        (f === "tutti" || (f === "connessi" && a.connesso) || (f === "staff" && staff(a)) || (f === "bannati" && a.bannato) ||
         (f === a.lingua) || (f === "inattivi" && (!a.ultimo_accesso || ora - a.ultimo_accesso > 30 * 86400))))
        .sort((a, b) => (b.connesso - a.connesso) || (b.ultimo_accesso || 0) - (a.ultimo_accesso || 0));
      R.svuota(lista, R.tabella([
        { titolo: "Account", valore: (a) => [el("strong", {}, a.nome), a.superuser ? el("span", { class: "tenue" }, " ★") : null] },
        { titolo: "Email", valore: (a) => a.email || el("span", { class: "tenue" }, "—") },
        { titolo: "Lingua", valore: (a) => R.lingua(a.lingua) },
        { titolo: "Permessi", valore: (a) => (a.permessi || []).join(", ") || "Player" },
        { titolo: "Personaggi", valore: (a) => (a.personaggi || []).map((p) => p.nome).join(", ") || "—" },
        { titolo: "Creato", valore: (a) => R.fmt.data(a.creato), classe: "num" },
        { titolo: "Ultimo accesso", valore: (a) => a.connesso ? R.etichetta("connesso", "ok") : R.fmt.fa(a.ultimo_accesso), classe: "num" },
        { titolo: "Stato", valore: (a) => a.bannato ? R.etichetta("bannato", "no") : "" },
      ], righe, { clic: (a) => apriAccount(a.id, dettaglio), vuoto: "Nessun account corrisponde." }),
      el("p", { class: "tenue" }, `${righe.length} di ${aa.length} account. Clicca una riga per i dettagli.`));
    }
    cerca.addEventListener("input", disegna);
    filtro.addEventListener("change", disegna);
    R.svuota(c, el("div", { class: "riga-form", style: "margin-bottom:12px" }, el("label", { class: "campo cresce" }, "Cerca", cerca), el("label", { class: "campo" }, "Mostra", filtro)),
      dettaglio, lista);
    disegna();
  }

  async function apriAccount(id, dove) {
    let a;
    try { a = await R.api(`api/account/${id}`); } catch (e) { R.avviso(e.message, "errore"); return; }
    const ricarica = () => apriAccount(id, dove);
    const b = (testo, f, classe) => el("button", { class: "piccolo " + (classe || ""), type: "button", onclick: f }, testo);
    R.svuota(dove, R.scheda(`Account ${a.nome}`, [
      el("dl", { class: "dettagli-griglia" },
        el("dt", {}, "Numero"), el("dd", {}, `#${a.id}`),
        el("dt", {}, "Email"), el("dd", {}, a.email || "—"),
        el("dt", {}, "Creato"), el("dd", {}, R.fmt.dataOra(a.creato)),
        el("dt", {}, "Ultimo accesso"), el("dd", {}, a.connesso ? "connesso ora" : R.fmt.dataOra(a.ultimo_accesso)),
        el("dt", {}, "Lingua"), el("dd", {}, R.lingua(a.lingua)),
        el("dt", {}, "Permessi"), el("dd", {}, (a.permessi || []).join(", ") || "Player", a.superuser ? " (superuser)" : ""),
        el("dt", {}, "Stato"), el("dd", {}, a.bannato ? R.etichetta("bannato", "no") : R.etichetta("in regola", "ok")),
        el("dt", {}, "Personaggi"), el("dd", {}, (a.personaggi || []).map((p, i) => [i ? ", " : "", el("button", { class: "link", type: "button", onclick: () => R.schedaPersonaggio(p.id) }, p.nome)])),
        el("dt", {}, "Indirizzi recenti"), el("dd", { class: "mono" }, (a.indirizzi_recenti || []).join(", ") || "—"),
      ),
      el("div", { style: "height:12px" }),
      el("div", { class: "bottoni" },
        b("Permessi…", async () => {
          const v = await R.conferma({ titolo: `Permessi di ${a.nome}`, ok: "Imposta",
            // APP-8: si parte dal livello più alto che l'account ha, confrontato senza maiuscole
            campi: [{ nome: "livello", etichetta: "Livello", tipo: "select", opzioni: PERMESSI,
              valore: [...PERMESSI].reverse().find((p) => (a.permessi || []).some((x) => x.toLowerCase() === p.toLowerCase())) || "Player" }] });
          if (!v) return;
          // REG-12: Developer dà py e i pieni poteri nel gioco: si chiede una seconda conferma
          if (v.livello === "Developer" && !(await R.conferma({ titolo: "Permesso Developer", pericolo: true, ok: "Sì, Developer",
              testo: `Con Developer ${a.nome} potrà eseguire codice Python nel gioco (comando py) e avrà ogni potere. Confermi?` }))) return;
          await R.azione({ tipo: "permesso", account_id: a.id, livello: v.livello }).catch(() => {}); ricarica();
        }),
        b(a.lingua === "en" ? "Passa all'italiano" : "Passa all'inglese", async () => {
          const l = a.lingua === "en" ? "it" : "en";
          if (await R.conferma({ titolo: "Lingua dell'account", testo: `Impostare la lingua di ${a.nome} su ${l === "it" ? "italiano" : "inglese"}?`, ok: "Imposta" })) {
            await R.azione({ tipo: "lingua", account_id: a.id, lingua: l }).catch(() => {}); ricarica();
          }
        }),
        b("Nuova password…", async () => {
          const v = await R.conferma({ titolo: `Nuova password per ${a.nome}`, ok: "Cambia", pericolo: true,
            testo: "Comunicala al giocatore per un canale sicuro.",
            campi: [{ nome: "nuova", etichetta: "Nuova password (almeno 8 caratteri)", tipo: "password", richiesto: true }] });
          if (v) {
            if (v.nuova.length < 8) { R.avviso("Password troppo corta.", "errore"); return; }
            await R.azione({ tipo: "password", account_id: a.id, nuova: v.nuova }).catch(() => {});
          }
        }),
        a.connesso ? b("Espelli", () => espelli({ account_id: a.id }, a.nome), "pericolo") : null,
        a.bannato ? b("Togli il ban", async () => {
          if (await R.conferma({ titolo: `Togliere il ban a ${a.nome}?`, ok: "Togli" })) { await R.azione({ tipo: "sbanna", account_id: a.id }).catch(() => {}); ricarica(); }
        }) : b("Banna…", async () => {
          const v = await R.conferma({ titolo: `Bannare ${a.nome}?`, ok: "Banna", pericolo: true, testo: "L'account non potrà più entrare.",
            campi: [{ nome: "motivo", etichetta: "Motivo", richiesto: true }] });
          if (v) { await R.azione({ tipo: "banna", account_id: a.id, motivo: v.motivo }).catch(() => {}); ricarica(); }
        }, "pericolo"),
        b("Chiudi", () => R.svuota(dove)),
      ),
    ], "", null));
    dove.append(el("div", { style: "height:14px" }));
    dove.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  /* ------------------------------------------------------------ personaggi */
  async function personaggi(c) {
    c.append(el("div", { class: "caricamento" }, "Carico i personaggi…"));
    let pp;
    try { pp = await R.api("api/personaggi"); } catch (e) { R.svuota(c, el("div", { class: "vuoto" }, e.message)); return; }
    const cerca = el("input", { type: "search", placeholder: "Nome, account, razza, professione, stanza…" });
    const filtro = el("select", {}, [["tutti", "Tutti"], ["connessi", "Connessi"], ["combattimento", "In combattimento"], ["congelati", "Congelati"], ["sanita", "Sanità bassa"]]
      .map(([v, t]) => el("option", { value: v }, t)));
    const ordine = el("select", {}, [["livello", "Livello"], ["nome", "Nome"], ["xp", "Esperienza"], ["oro", "Ricchezza"]].map(([v, t]) => el("option", { value: v }, t)));
    const lista = el("div");
    function disegna() {
      const q = cerca.value.trim().toLowerCase(), f = filtro.value, o = ordine.value;
      const righe = pp.filter((p) => (!q || [p.nome, p.account, p.razza, p.professione, p.stanza].some((x) => String(x || "").toLowerCase().includes(q))) &&
        (f === "tutti" || (f === "connessi" && p.connesso) || (f === "combattimento" && p.in_combattimento) || (f === "congelati" && p.congelato) ||
         (f === "sanita" && p.sanita_max && p.sanita / p.sanita_max < 0.3)))
        .sort((a, b) => o === "nome" ? a.nome.localeCompare(b.nome) : o === "oro" ? (b.oro + b.banca) - (a.oro + a.banca) : (b[o] || 0) - (a[o] || 0));
      R.svuota(lista, R.tabella([
        { titolo: "Nome", valore: (p) => [el("strong", {}, p.nome), p.remort ? el("span", { class: "tenue", title: "remort" }, ` ✦${p.remort}`) : null] },
        { titolo: "Account", valore: (p) => p.account },
        { titolo: "Liv.", valore: (p) => p.livello, classe: "num" },
        { titolo: "Razza", valore: (p) => p.razza },
        { titolo: "Professione", valore: (p) => p.professione },
        { titolo: "Salute", valore: (p) => R.salute(p.hp, p.hp_max) },
        { titolo: "Sanità", valore: (p) => `${p.sanita}/${p.sanita_max}`, classe: "num" },
        { titolo: "Stanza", valore: (p) => R.pulisci(p.stanza || "—") },
        { titolo: "Stato", valore: (p) => [p.connesso ? R.etichetta("connesso", "ok") : null, p.in_combattimento ? [" ", R.etichetta("combatte", "attenzione")] : null,
          p.congelato ? [" ", R.etichetta("congelato", "no")] : null] },
      ], righe, { clic: (p) => R.schedaPersonaggio(p.id), vuoto: "Nessun personaggio corrisponde." }),
      el("p", { class: "tenue" }, `${righe.length} di ${pp.length} personaggi. Clicca una riga per la scheda.`));
    }
    for (const x of [cerca, filtro, ordine]) x.addEventListener(x === cerca ? "input" : "change", disegna);
    R.svuota(c, el("div", { class: "riga-form", style: "margin-bottom:12px" }, el("label", { class: "campo cresce" }, "Cerca", cerca),
      el("label", { class: "campo" }, "Mostra", filtro), el("label", { class: "campo" }, "Ordina per", ordine)), lista);
    disegna();
  }

  function elenco(v) {
    if (v === null || v === undefined || (Array.isArray(v) && !v.length) || (typeof v === "object" && !Array.isArray(v) && !Object.keys(v).length)) return el("span", { class: "tenue" }, "—");
    if (Array.isArray(v)) return v.map((x) => typeof x === "object" ? (x.nome || JSON.stringify(x)) : String(x)).join(", ");
    if (typeof v === "object") return el("dl", { class: "dettagli-griglia" }, Object.entries(v).map(([k, x]) => [el("dt", {}, k), el("dd", {}, typeof x === "object" && x ? (x.nome || JSON.stringify(x)) : String(x))]));
    return String(v);
  }

  /* La scheda completa di un personaggio, in una finestra. */
  R.schedaPersonaggio = async function (id) {
    let p;
    try { p = await R.api(`api/personaggio/${id}`); } catch (e) { R.avviso(e.message, "errore"); return; }
    const sezione = (titolo, contenuto) => el("div", { style: "margin-top:12px" }, el("h3", { style: "margin-bottom:6px" }, titolo), contenuto);
    let finestra = null;
    const chiudiE = (f) => async () => { await f(); if (finestra) finestra.close(); };
    const b = (testo, f, classe) => el("button", { class: "piccolo " + (classe || ""), type: "button", onclick: f }, testo);
    const contenuto = el("div", {},
      el("dl", { class: "dettagli-griglia" },
        el("dt", {}, "Account"), el("dd", {}, `${p.account} (#${p.account_id})`, " ", R.lingua(p.lingua)),
        el("dt", {}, "Livello"), el("dd", {}, `${p.livello}${p.remort ? ` · remort ${p.remort}` : ""} · ${R.fmt.num(p.xp)} XP`),
        el("dt", {}, "Razza e professione"), el("dd", {}, `${p.razza} · ${p.professione}`),
        el("dt", {}, "Salute"), el("dd", {}, R.salute(p.hp, p.hp_max)),
        el("dt", {}, "Mana · Movimento"), el("dd", {}, `${p.mana}/${p.mana_max} · ${p.mv}/${p.mv_max}`),
        el("dt", {}, "Sanità"), el("dd", {}, `${p.sanita}/${p.sanita_max}`),
        el("dt", {}, "Allineamento"), el("dd", {}, String(p.allineamento ?? "—")),
        el("dt", {}, "Oro"), el("dd", {}, `${R.fmt.num(p.oro)} in tasca · ${R.fmt.num(p.banca)} in banca`),
        el("dt", {}, "Stanza"), el("dd", {}, `${R.pulisci(p.stanza || "—")} (#${p.stanza_id})`),
        el("dt", {}, "Clan · Divinità"), el("dd", {}, `${p.clan || "—"} · ${p.divinita || "—"}`),
        el("dt", {}, "Creato"), el("dd", {}, R.fmt.dataOra(p.creato)),
        el("dt", {}, "Stato"), el("dd", {}, p.connesso ? R.etichetta("connesso", "ok") : R.etichetta("non connesso"),
          p.in_combattimento ? [" ", R.etichetta("in combattimento", "attenzione")] : null, p.congelato ? [" ", R.etichetta("congelato", "no")] : null),
      ),
      el("div", { class: "bottoni", style: "margin-top:14px" },
        b("Messaggio", () => R.messaggioA(p.id, p.nome)),
        b("Teletrasporta…", chiudiE(() => R.teletrasporta(p.id, p.nome))),
        b("Ristora", async () => { if (await R.conferma({ titolo: `Ristorare ${p.nome}?`, testo: "Salute, mana, movimento e sanità al massimo, fuori dal combattimento.", ok: "Ristora" })) await R.azione({ tipo: "ristora", personaggio_id: p.id }).catch(() => {}); }),
        p.congelato
          ? b("Scongela", chiudiE(async () => { if (await R.conferma({ titolo: `Scongelare ${p.nome}?`, ok: "Scongela" })) await R.azione({ tipo: "scongela", personaggio_id: p.id }).catch(() => {}); }))
          : b("Congela", chiudiE(async () => { if (await R.conferma({ titolo: `Congelare ${p.nome}?`, testo: "Il personaggio non potrà più agire finché non viene scongelato.", ok: "Congela", pericolo: true })) await R.azione({ tipo: "congela", personaggio_id: p.id }).catch(() => {}); }), "pericolo"),
        b("Vai sulla mappa", chiudiE(() => R.vaiSullaMappa({ personaggio_id: p.id, stanza_id: p.stanza_id }))),
      ),
      sezione("Attributi", elenco(p.attributi)),
      sezione("Abilità", p.abilita && p.abilita.length ? el("div", { class: "tasselli" }, p.abilita.map((a) => el("div", { class: "tassello" }, el("div", { class: "nome" }, a.nome), el("div", { class: "valore" }, String(a.valore))))) : elenco(null)),
      sezione("Incantesimi", elenco(p.incantesimi)),
      sezione("Equipaggiamento", elenco(p.equipaggiamento)),
      sezione("Inventario", elenco(p.inventario)),
      sezione("Effetti", elenco(p.effetti)),
      sezione("Seguaci", elenco(p.seguaci)),
    );
    finestra = R.mostra(`${p.nome}`, contenuto);
  };

  R.registra("giocatori", {
    apri() {
      tab = R.tab(R.$("#giocatori"), [
        { id: "connessi", titolo: "Connessi", apri: connessi },
        { id: "account", titolo: "Account", apri: account },
        { id: "personaggi", titolo: "Personaggi", apri: personaggi },
      ], tab ? tab.attiva : "connessi");
    },
  });
})(window.R);
