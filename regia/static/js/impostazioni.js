/* Regia di CthulhuMUD - Impostazioni del pannello: password, campionamento, attesa. */
"use strict";

(function (R) {
  const el = R.el;

  async function carica() {
    const c = R.$("#impostazioni");
    let i;
    try { i = await R.api("api/impostazioni"); } catch (e) { R.svuota(c, el("div", { class: "vuoto" }, e.message)); return; }

    const attuale = el("input", { type: "password", autocomplete: "current-password", required: true });
    const nuova = el("input", { type: "password", autocomplete: "new-password", required: true, minlength: "10" });
    const ripeti = el("input", { type: "password", autocomplete: "new-password", required: true });
    const modPw = el("form", {}, el("div", { class: "riga-form" },
      el("label", { class: "campo cresce" }, "Password attuale", attuale),
      el("label", { class: "campo cresce" }, "Nuova (almeno 10 caratteri)", nuova),
      el("label", { class: "campo cresce" }, "Ripeti la nuova", ripeti),
      el("button", { type: "submit", class: "primario" }, "Cambia")));
    modPw.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      if (nuova.value !== ripeti.value) { R.avviso("Le due password nuove sono diverse.", "errore"); return; }
      try {
        const r = await R.post("api/impostazioni/password", { attuale: attuale.value, nuova: nuova.value });
        R.avviso(r.testo, "ok");
        modPw.reset();
      } catch (e) { R.avviso(e.message, "errore"); }
    });

    const lim = i.limiti || {};
    const camp = el("input", { type: "number", min: (lim.campionamento_s || [10])[0], max: (lim.campionamento_s || [0, 600])[1], value: i.campionamento_s });
    const att = el("input", { type: "number", min: (lim.attesa_spegnimento_s || [0])[0], max: (lim.attesa_spegnimento_s || [0, 900])[1], value: i.attesa_spegnimento_s });
    const modImp = el("form", {}, el("div", { class: "riga-form" },
      el("label", { class: "campo" }, "Campionamento della telemetria (secondi)", camp),
      el("label", { class: "campo" }, "Attesa predefinita prima di fermare o ricaricare (secondi)", att),
      el("button", { type: "submit", class: "primario" }, "Salva")));
    modImp.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      try {
        const r = await R.post("api/impostazioni", { campionamento_s: Number(camp.value), attesa_spegnimento_s: Number(att.value) });
        R.avviso(r.testo, "ok");
      } catch (e) { R.avviso(e.message, "errore"); }
    });

    R.svuota(c, el("div", { class: "griglia" },
      R.scheda("Password del pannello", [el("p", { class: "tenue", style: "margin-top:0" }, `Utente: ${i.utente}. Cambiando la password si chiudono le altre sessioni aperte.`), modPw], "c12"),
      R.scheda("Comportamento", [modImp, el("p", { class: "tenue" }, "Prima di fermare, ricaricare o riavviare il gioco il pannello avvisa i giocatori (in italiano e in inglese) e aspetta questo tempo; si può cambiare volta per volta.")], "c7"),
      R.scheda("Collegamenti", el("dl", { class: "dettagli-griglia" },
        el("dt", {}, "Versione"), el("dd", {}, i.versione),
        el("dt", {}, "API di regia"), el("dd", { class: "mono" }, i.api),
        el("dt", {}, "Cartella del gioco"), el("dd", { class: "mono" }, i.gioco_dir),
        el("dt", {}, "Interruttore motore"), el("dd", { class: "mono" }, i.interruttore_motore || "—"),
        el("dt", {}, "Sessioni del pannello"), el("dd", {}, String(i.sessioni_attive)),
      ), "c5"),
    ));
  }

  R.registra("impostazioni", { apri() { carica(); } });
})(window.R);
