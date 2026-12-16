/*
 * CthulhuMud ITA Redux - il client web nella lingua del sito.
 *
 * Caricato da web/templates/webclient/webclient.html DOPO i plugin di
 * Evennia, che vi definisce anche:
 *   cthulhuLingua       "it" o "en", la lingua del sito (web/lingua_web.py)
 *   cthulhuAutenticato  true se il visitatore ha fatto l'accesso al sito
 *
 * Due compiti.
 *
 * 1. INGLESE. Chi apre il client dal sito in inglese senza aver fatto
 *    l'accesso vede la schermata d'ingresso del gioco, che chi non ha
 *    ancora scelto riceve in tutte e due le lingue. Il plugin la
 *    riconosce (contiene "LINGUA ITALIANO" e "LANGUAGE ENGLISH"), la
 *    trattiene e manda da solo LANGUAGE ENGLISH: il gioco risponde con la
 *    schermata in inglese, e la sessione e' inglese da subito. Se la
 *    risposta non arriva entro pochi secondi, la schermata trattenuta
 *    viene mostrata com'era. Al login la scelta diventa la preferenza
 *    dell'account (typeclasses/accounts.py, _allinea_lingua).
 *    Chi ha gia' fatto l'accesso al sito entra in gioco da solo e gioca
 *    nella lingua del suo account: qui non si manda niente (vedi
 *    web/webclient/views.py per l'account che non ha mai scelto).
 *
 * 2. ITALIANO. I testi dell'interfaccia del client (opzioni, pulsanti,
 *    suggerimenti, avvisi di connessione) Evennia li scrive in inglese,
 *    dentro i suoi plugin. Invece di copiare e modificare quei file, li si
 *    traduce quando compaiono nella pagina (MutationObserver), con la
 *    tabella qui sotto. Nei riquadri dei messaggi di gioco si traducono
 *    solo gli avvisi del client stesso, mai il testo che arriva dal gioco.
 *    Un testo nuovo di una versione futura di Evennia resta in inglese
 *    finche' non lo si aggiunge alla tabella.
 */
let cthulhu_lingua = (function () {
    "use strict";

    var lingua = (typeof cthulhuLingua !== "undefined" && cthulhuLingua === "en") ? "en" : "it";
    var autenticato = (typeof cthulhuAutenticato !== "undefined") && cthulhuAutenticato;

    // ------------------------------------------------------ 1. inglese

    var ATTESA_RISPOSTA = 4000;  // millisecondi
    var daInviare = false;       // aspettiamo la schermata d'ingresso?
    var trattenuta = null;       // [args, kwargs] della schermata bilingue
    var timer = null;

    var testoDi = function (args) {
        return (args && args.length) ? String(args[0]) : "";
    };

    var eSchermataBilingue = function (args) {
        var t = testoDi(args);
        return t.indexOf("LINGUA ITALIANO") >= 0 && t.indexOf("LANGUAGE ENGLISH") >= 0;
    };

    var mostraTrattenuta = function () {
        if (timer) { clearTimeout(timer); timer = null; }
        if (trattenuta) {
            var t = trattenuta;
            trattenuta = null;
            plugin_handler.onText(t[0], t[1]);
        }
    };

    // Sostituisce l'ascoltatore "text" che webclient_gui.js registra
    // (plugin_handler.onText): l'emettitore di Evennia ne tiene uno solo.
    var suTesto = function (args, kwargs) {
        if (daInviare && eSchermataBilingue(args)) {
            daInviare = false;
            trattenuta = [args, kwargs];
            Evennia.msg("text", ["language english"], {});
            timer = setTimeout(mostraTrattenuta, ATTESA_RISPOSTA);
            return;
        }
        if (trattenuta) {
            // e' arrivata la risposta: la schermata bilingue non serve piu'
            if (timer) { clearTimeout(timer); timer = null; }
            trattenuta = null;
        }
        plugin_handler.onText(args, kwargs);
    };

    var preparaConnessione = function () {
        daInviare = (lingua === "en") && !autenticato;
    };

    // ------------------------------------------------------ 2. italiano

    // Testi dell'interfaccia di Evennia 6.1 (plugin del client web):
    // inglese -> italiano. Il confronto e' sul testo intero, senza spazi
    // ai bordi.
    var INTERFACCIA = {
        // options2.js, clienthelp.js
        "Options": "Opzioni",
        "Webclient Settings:": "impostazioni del client web:",
        "Don't echo prompts to the main text area": "Non ripetere il prompt nel riquadro principale",
        "Popup notification": "Notifica a comparsa",
        "Play a sound": "Riproduci un suono",
        // goldenlayout.js e goldenlayout_default_config.js
        "Main": "Principale",
        "input": "comandi",
        "Untitled": "Senza titolo",
        "Main - drag to desired position.": "Principale: trascinalo dove preferisci.",
        "Input - The last input in the layout is always the default.":
            "Comandi: l'ultimo riquadro dei comandi del layout è quello predefinito.",
        "Click and drag tabs to make new panes": "Trascina le schede per creare nuovi riquadri",
        "Newlines": "A capo",
        "Append": "Accoda",
        "Replace": "Sostituisci",
        "Close Options and Save": "Chiudi le opzioni e salva",
        "GoldenLayout Options:": "Opzioni dei riquadri (GoldenLayout):",
        "Activate a new layout:": "Attiva un altro layout:",
        "Save current layout as (best if used when logged in):":
            "Salva il layout attuale come (meglio dopo l'accesso):",
        // iframe.js
        "Open Game Website": "Apri il sito del gioco",
        "Restricted Browser-in-Browser:": "Browser nel browser (limitato):",
        // message_routing.js
        "Message Routing:": "Smistamento dei messaggi:",
        "New Regex/Tag Pair": "Nuova coppia regex/tag",
        // font.js
        "Font Selection:": "Carattere:",
        // pulsante di invio (webclient.html)
        "Send": "Invia"
    };

    // Gli avvisi del client che compaiono fra i messaggi di gioco.
    var AVVISI = {
        "The connection was closed or lost.": "La connessione si è chiusa o è caduta.",
        "Attempting to reconnect...": "Nuovo tentativo di connessione...",
        "Error or Unhandled event:": "Errore o evento non gestito:"
    };

    var CONFERME = {
        "Not currently connected. Reconnect?": "Non sei connesso. Ti ricolleghi?"
    };

    var ATTRIBUTI = ["title", "value", "placeholder", "aria-label"];

    var traduci = function (testo, tabella) {
        var chiave = testo.trim();
        if (chiave && Object.prototype.hasOwnProperty.call(tabella, chiave)) {
            return testo.replace(chiave, tabella[chiave]);
        }
        return null;
    };

    var neiMessaggi = function (elemento) {
        return !!(elemento && elemento.closest &&
                  elemento.closest("#messagewindow, [types], .content, .msg"));
    };

    var traduciAlbero = function (radice) {
        if (!radice) { return; }
        if (radice.nodeType === Node.TEXT_NODE) {
            var tabella = neiMessaggi(radice.parentElement) ? AVVISI : INTERFACCIA;
            var nuovo = traduci(radice.nodeValue, tabella);
            if (nuovo !== null) { radice.nodeValue = nuovo; }
            return;
        }
        if (radice.nodeType !== Node.ELEMENT_NODE) { return; }
        var messaggi = neiMessaggi(radice);
        if (!messaggi) {
            ATTRIBUTI.forEach(function (attributo) {
                if (radice.hasAttribute(attributo)) {
                    var tradotto = traduci(radice.getAttribute(attributo), INTERFACCIA);
                    if (tradotto !== null) { radice.setAttribute(attributo, tradotto); }
                }
            });
        }
        var figli = radice.childNodes;
        for (var i = 0; i < figli.length; i++) {
            traduciAlbero(figli[i]);
        }
    };

    var osservaPagina = function () {
        traduciAlbero(document.body);
        var osservatore = new MutationObserver(function (cambi) {
            cambi.forEach(function (cambio) {
                if (cambio.type === "attributes") {
                    traduciAlbero(cambio.target);
                    return;
                }
                if (cambio.type === "characterData") {
                    traduciAlbero(cambio.target);
                    return;
                }
                for (var i = 0; i < cambio.addedNodes.length; i++) {
                    traduciAlbero(cambio.addedNodes[i]);
                }
            });
        });
        // le modifiche fatte qui non riaccendono l'osservatore all'infinito:
        // un testo gia' tradotto non e' piu' nella tabella
        osservatore.observe(document.body, {
            childList: true, subtree: true, characterData: true,
            attributes: true, attributeFilter: ATTRIBUTI
        });
    };

    var traduciConferme = function () {
        var originale = window.confirm;
        window.confirm = function (messaggio) {
            var tradotto = traduci(String(messaggio), CONFERME);
            return originale.call(window, tradotto !== null ? tradotto : messaggio);
        };
    };

    // ------------------------------------------------------- aggancio

    var init = function () {
        document.documentElement.setAttribute("lang", lingua);
        preparaConnessione();
    };

    var postInit = function () {
        // a questo punto webclient_gui.js ha gia' registrato i suoi
        // ascoltatori, e nessun messaggio e' ancora arrivato
        if (lingua === "en" && window.Evennia && Evennia.emitter) {
            Evennia.emitter.on("text", suTesto);
        }
        if (lingua === "it") {
            traduciConferme();
            if (window.MutationObserver) { osservaPagina(); }
        }
        console.log("CthulhuMud: client web in lingua " + lingua);
    };

    // ogni nuova connessione (riconnessione compresa) mostra di nuovo la
    // schermata d'ingresso
    var onConnectionClose = function () {
        mostraTrattenuta();
        preparaConnessione();
    };

    return {
        init: init,
        postInit: postInit,
        onConnectionClose: onConnectionClose
    };
})();
window.plugin_handler.add("cthulhu_lingua", cthulhu_lingua);
