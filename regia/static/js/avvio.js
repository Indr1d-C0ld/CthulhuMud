/* Regia di CthulhuMUD - avvio: accesso, intestazione, mappa (parte C), navigazione. */
"use strict";

(function (R) {
  const el = R.el;

  /* ------------------------------------------------------------ mappa: la monta js/mappa.js, se c'è */
  R.registra("mappa", {
    apri(prima) {
      const contenitore = R.$("#mappa");
      if (prima) {
        if (window.Mappa && typeof window.Mappa.monta === "function") {
          try { window.Mappa.monta(contenitore, { base: R.base }); }
          catch (e) { console.error(e); R.svuota(contenitore, el("div", { class: "mappa-assente" }, `La mappa non si è aperta: ${e.message}`)); }
        } else {
          R.svuota(contenitore, el("div", { class: "mappa-assente" }, "La mappa non è ancora installata in questo pannello."));
        }
      }
      if (window.Mappa && typeof window.Mappa.visibile === "function") { try { window.Mappa.visibile(true); } catch (e) { console.warn(e); } }
    },
    chiudi() {
      if (window.Mappa && typeof window.Mappa.visibile === "function") { try { window.Mappa.visibile(false); } catch (e) { console.warn(e); } }
    },
  });

  /* ------------------------------------------------------------ intestazione */
  function intestazione(s) {
    const l = R.$("#lampada"), t = R.$("#testo-stato");
    let classe, testo;
    if (s.in_corso) { classe = "attesa"; testo = { avvia: "Avvio…", ferma: "Arresto…", reload: "Reload…", riavvia: "Riavvio…" }[s.in_corso.azione] || "…"; }
    else if (!s.acceso) { classe = "spento"; testo = s.motore_spento ? "Spento (motore)" : "Spento"; }
    else if (!s.api_ok) { classe = "attesa"; testo = "Acceso, API muta"; }
    else {
      classe = "acceso";
      const n = (s.api || {}).sessioni;
      testo = `Acceso${s.avviato ? ` da ${R.fmt.durata(Date.now() / 1000 - s.avviato)}` : ""} · ${n} ${n === 1 ? "connesso" : "connessi"}`;
    }
    l.className = "lampada " + classe;
    t.textContent = testo;
    R.$("#sottotitolo-panoramica").textContent = s.api && s.api.ora_di_gioco ? `Ad Arkham sono le ${s.api.ora_di_gioco}${s.api.luna ? `, luna ${s.api.luna}` : ""}.` : "";
  }
  R.ascolta("stato", intestazione);
  setInterval(() => { if (R.stato) intestazione(R.stato); }, 30000);
  R.ascolta("collegato", (ok) => { R.$("#chip-stato").title = ok ? "Collegato dal vivo" : "Collegamento dal vivo interrotto: riprovo…"; });

  /* ------------------------------------------------------------ accesso e avvio */
  async function entra(io) {
    R.$("#accesso").hidden = true;
    R.$("#pannello").hidden = false;
    R.$("#utente").textContent = io.utente;
    R.$("#piede-nav").textContent = `Regia ${io.versione || ""}`;
    R.apriFlusso();
    try { const s = await R.api("api/stato"); R.stato = s; R.smista("stato", s); } catch (e) { /* arriverà dal flusso */ }
    R.vai();
  }

  R.$("#modulo-accesso").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const f = ev.target, err = R.$("#errore-accesso");
    err.textContent = "";
    const b = f.querySelector("button");
    b.disabled = true;
    try {
      await R.api("api/accesso", { metodo: "POST", corpo: { utente: f.utente.value, password: f.password.value }, senzaAccesso: true });
      f.password.value = "";
      await entra(await R.api("api/io"));
    } catch (e) {
      err.textContent = e.message;
    } finally { b.disabled = false; }
  });

  R.$("#esci").addEventListener("click", async () => {
    try { await R.post("api/uscita"); } catch (e) { /* comunque fuori */ }
    R.mostraAccesso();
  });

  window.addEventListener("hashchange", () => { if (!R.$("#pannello").hidden) R.vai(); });

  R.api("api/io", { senzaAccesso: true }).then(entra).catch(() => R.mostraAccesso());
})(window.R);
