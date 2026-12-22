/*
 * CthulhuMud ITA Redux - mappa, barre e pulsanti nel client web.
 *
 * Il client consigliato resta Arkham (PC e Android): il pannello lo dice
 * per primo e ne porta i collegamenti. Qui c'e' l'essenziale per chi gioca
 * dal browser: le quattro barre, la mappa che si disegna camminando, le
 * uscite e i comandi piu' usati da toccare. I percorsi guidati, il
 * taccuino, i preferiti e l'atlante offline sono solo in Arkham.
 *
 * COME ARRIVANO I DATI
 * Appena si collega, il plugin manda al server "client_grafico"
 * (server/conf/inputfuncs.py). Da quel momento il gioco gli spedisce gli
 * stessi due pacchetti che manda a Mudlet (world/gmcp.py):
 *   room_info    num, name, area, exits, specials, lingua
 *   char_vitals  hp, mana, mv, sanity e i rispettivi massimi
 *
 * LA MAPPA
 * Le regole con cui si dispongono le stanze (il voto dei vicini, le 36 vie
 * di Arkham al loro posto) sono quelle di src/atlas.lua di Arkham, dello
 * stesso autore e con la stessa licenza GPL-3.0: le due mappe si
 * somigliano. Le stanze visitate restano nella memoria del browser.
 *
 * Definite da webclient.html prima di questo file: cthulhuLingua e
 * cthulhuArkham (gli indirizzi, da web/lingua_web.py).
 */
let cthulhu_pannello = (function () {
    "use strict";

    var SVG = "http://www.w3.org/2000/svg";
    var MEMORIA_MAPPA = "cthulhumudMappa1";
    var MEMORIA_PANNELLO = "cthulhumudPannello";
    var STANZE_MASSIME = 2000;
    var SOGLIA_BASSA = 0.25;   // come Arkham: da qui la barra avvisa

    var arkham = window.cthulhuArkham || {};
    var lingua = window.cthulhuLingua === "en" ? "en" : "it";

    // ------------------------------------------------------------ testi

    var TESTI = {
        pannello: ["Mappa, stato e comandi", "Map, status and commands"],
        arkham: ["Arkham, il nostro client per PC e Android", "Arkham, our client for PC and Android"],
        arkhamPerche: ["Ti riporta da solo nei luoghi visitati, tiene note e preferiti, apre la mappa anche offline.",
                       "It walks you back to places you know, keeps notes and favourites, opens the map offline too."],
        scarica: ["Scarica", "Download"],
        manuali: ["Manuale", "Manual"],
        hp: ["Vita", "Health"],
        mana: ["Mana", "Mana"],
        mv: ["Movimento", "Movement"],
        sanity: ["Sanità", "Sanity"],
        basso: ["bassa", "low"],
        mappa: ["Mappa", "Map"],
        chiudiMappa: ["Chiudi mappa", "Close map"],
        mappaVuota: ["La mappa comincia dalla prima stanza in cui entri.", "The map starts from the first room you enter."],
        centra: ["Centra", "Centre"],
        avvicina: ["Avvicina", "Zoom in"],
        allontana: ["Allontana", "Zoom out"],
        cancella: ["Cancella", "Clear"],
        confermaCancella: ["Cancello la mappa disegnata finora in questo browser?",
                           "Clear the map drawn so far in this browser?"],
        luoghi: ["{n} luoghi esplorati", "{n} places explored"],
        luogo: ["1 luogo esplorato", "1 place explored"],
        uscite: ["Uscite", "Exits"],
        nessunaUscita: ["Nessuna uscita visibile", "No visible exits"],
        comandi: ["Comandi", "Commands"],
        inesplorata: ["inesplorata", "unexplored"],
        nascondi: ["Nascondi il pannello", "Hide the panel"],
        mostra: ["Mostra il pannello", "Show the panel"]
    };

    var t = function (chiave) { return TESTI[chiave][lingua === "en" ? 1 : 0]; };

    // [italiano, inglese]: l'etichetta e' il comando, con l'iniziale maiuscola
    var AZIONI_IN_GIOCO = [["guarda", "look"], ["scheda", "score"], ["inventario", "inventory"],
                           ["incarichi", "quest"], ["comandi", "commands"], ["aiuto", "help"]];
    var AZIONI_ACCOUNT = [["gioca", "play"], ["aiuto", "help"]];

    // sigla: [dx, dy, dz, italiano, inglese]; l'ordine e' quello dei pulsanti
    var DIREZIONI = {
        n: [0, 1, 0, "nord", "north"], ne: [1, 1, 0, "nordest", "northeast"],
        e: [1, 0, 0, "est", "east"], se: [1, -1, 0, "sudest", "southeast"],
        s: [0, -1, 0, "sud", "south"], sw: [-1, -1, 0, "sudovest", "southwest"],
        w: [-1, 0, 0, "ovest", "west"], nw: [-1, 1, 0, "nordovest", "northwest"],
        up: [0, 0, 1, "su", "up"], down: [0, 0, -1, "giu", "down"],
        "in": [1, -1, 0, "dentro", "in"], out: [-1, 1, 0, "fuori", "out"]
    };

    // I nomi delle aree (world/gmcp.py, AREE e ALTROVE; un test controlla
    // che coincidano): la mappa resta una sola anche cambiando lingua.
    var AREE = [
        ["Arkham - Vie", "Arkham - Streets"], ["Arkham - Edifici", "Arkham - Buildings"],
        ["Arkham - Luoghi", "Arkham - Places"], ["Il Cairo", "Cairo"],
        ["Relitto dello U-29", "Wreck of the U-29"], ["Ulthar", "Ulthar"],
        ["Villaggio degli Zoog", "Zoog Village"], ["Dreamlands", "Dreamlands"],
        ["Aree non umane", "Non-human Realms"], ["Luoghi di partenza", "Starting Places"],
        ["Altrove", "Elsewhere"]
    ];

    // Il posto delle 36 vie sulla pianta (da src/atlas.lua di Arkham).
    var VIE = {};
    [
        [3, 0, "Via Garrison Nord", "North Garrison Street"], [3, -8, "Via Garrison Sud", "South Garrison Street"],
        [6, 1, "Viale Peabody Nord", "North Peabody Avenue"], [6, -5, "Viale Peabody Sud", "South Peabody Avenue"],
        [0, 0, "Via West Nord", "North West Street"], [0, -4, "Via West Sud", "South West Street"],
        [1, 0, "Via Derby Ovest", "West Derby Street"], [4, 0, "Via Derby Est", "East Derby Street"],
        [1, -1, "Via Curwen Ovest", "West Curwen Street"], [1, -2, "Via Hyde Ovest", "West Hyde Street"],
        [1, -3, "Via Armitage Ovest", "West Armitage Street"], [7, 3, "Via Federal Nord", "North Federal Street"],
        [7, 2, "Via Fishe Nord", "North Fishe Street"], [3, 1, "Via Jenkin Nord", "North Jenkin Street"],
        [6, 2, "Via Whatley", "Whatley Street"], [8, 3, "Vicolo Goode", "Goode Lane"],
        [0, -1, "Vicolo Apple", "Apple Lane"], [1, -4, "Via Water", "Water Street"],
        [0, -5, "Via River Ovest", "West River Street"], [0, -6, "Via Main Ovest", "West Main Street"],
        [0, -7, "Via Church Ovest", "West Church Street"], [1, -7, "Via Church Est", "East Church Street"],
        [0, -8, "Via College Ovest", "West College Street"], [1, -8, "Via College Est", "East College Street"],
        [0, -9, "Via Pickman Ovest", "West Pickman Street"], [1, -9, "Via Pickman Est", "East Pickman Street"],
        [0, -10, "Viale Miskatonic Ovest", "West Miskatonic Avenue"],
        [0, -11, "Via Washington Ovest", "West Washington Street"],
        [1, -11, "Via Washington Est", "East Washington Street"], [-1, -5, "Strada Bad Water", "Bad Water Road"],
        [-1, -6, "Via Boundary", "Boundary Street"], [2, -7, "Via Lich", "Lich Street"],
        [3, -9, "Via Powder Mill", "Powder Mill Street"], [2, -9, "Via Parsonage", "Parsonage Street"],
        [2, -11, "Via French Hill", "French Hill Street"], [-1, -7, "Via Crane Ovest", "West Crane Street"]
    ].forEach(function (v) { VIE[v[2]] = VIE[v[3]] = [v[0], v[1]]; });

    // ------------------------------------------------------------ stato

    var stanze = {};       // num -> {num, nomi:{it,en}, area, exits, specials, x, y, z}
    var qui = null;        // la stanza attuale
    var fase = "fuori";    // fuori (nessun accesso), account, gioco
    var passo = 44;        // pixel fra due stanze: lo zoom
    var spostamento = [0, 0];
    var el = {};           // gli elementi del pannello

    var numero = function (v) {
        var n = Number(v);
        return (Number.isInteger(n) && n > 0) ? n : null;
    };

    var areaItaliana = function (nome) {
        for (var i = 0; i < AREE.length; i++) {
            if (AREE[i][1] === nome) { return AREE[i][0]; }
        }
        return nome;
    };

    var areaVisibile = function (nome) {
        for (var i = 0; i < AREE.length; i++) {
            if (AREE[i][0] === nome) { return AREE[i][lingua === "en" ? 1 : 0]; }
        }
        return nome;
    };

    var nomeDi = function (stanza) {
        return stanza.nomi[lingua] || stanza.nomi.it || stanza.nomi.en || "";
    };

    var leggiMemoria = function () {
        try {
            var salvate = JSON.parse(localStorage.getItem(MEMORIA_MAPPA) || "{}");
            Object.keys(salvate).forEach(function (id) {
                var s = salvate[id];
                if (numero(id) && s && s.nomi && s.exits && s.specials &&
                    [s.x, s.y, s.z].every(Number.isFinite)) { stanze[id] = s; }
            });
        } catch (e) { stanze = {}; }
    };

    var scriviMemoria = function () {
        // memoria piena o vietata: la mappa vale solo per questa visita
        try { localStorage.setItem(MEMORIA_MAPPA, JSON.stringify(stanze)); } catch (e) { /* niente */ }
    };

    // ------------------------------------------------ dove va una stanza

    var posto = function (r) {
        var occupati = {}, candidati = {}, migliore = null;
        var chiave = function (x, y, z) { return x + ":" + y + ":" + z; };
        var vota = function (altra, dir, segno) {
            if (!altra || altra.area !== r.area) { return; }
            var d = DIREZIONI[dir] || [1, 0, 0];
            var x = altra.x + d[0] * segno, y = altra.y + d[1] * segno, z = altra.z + d[2] * segno;
            var k = chiave(x, y, z);
            candidati[k] = candidati[k] || { x: x, y: y, z: z, voti: 0, k: k };
            candidati[k].voti += dir ? 4 : 1;
        };
        Object.keys(stanze).forEach(function (id) {
            var altra = stanze[id];
            if (altra.num === r.num || altra.area !== r.area) { return; }
            occupati[chiave(altra.x, altra.y, altra.z)] = true;
            Object.keys(altra.exits).forEach(function (dir) {
                if (altra.exits[dir] === r.num) { vota(altra, dir, 1); }
            });
            Object.keys(altra.specials).forEach(function (nome) {
                if (altra.specials[nome] === r.num) { vota(altra, null, 1); }
            });
        });
        Object.keys(r.exits).forEach(function (dir) { vota(stanze[r.exits[dir]], dir, -1); });
        Object.keys(r.specials).forEach(function (nome) { vota(stanze[r.specials[nome]], null, -1); });
        Object.keys(candidati).forEach(function (k) {
            var c = candidati[k];
            if (!migliore || c.voti > migliore.voti || (c.voti === migliore.voti && c.k < migliore.k)) { migliore = c; }
        });
        var x = migliore ? migliore.x : 0, y = migliore ? migliore.y : 0, z = migliore ? migliore.z : 0;
        var via = r.area === "Arkham - Vie" && (VIE[r.nomi.it] || VIE[r.nomi.en]);
        if (via) { x = via[0]; y = via[1]; z = 0; }
        if (!occupati[chiave(x, y, z)]) { return [x, y, z]; }
        for (var raggio = 1; ; raggio++) {
            for (var i = -raggio; i < raggio; i++) {
                var giro = [[raggio, i], [-i, raggio], [-raggio, -i], [i, -raggio]];
                for (var j = 0; j < 4; j++) {
                    if (!occupati[chiave(x + giro[j][0], y + giro[j][1], z)]) {
                        return [x + giro[j][0], y + giro[j][1], z];
                    }
                }
            }
        }
    };

    var visita = function (dati) {
        var num = numero(dati && dati.num);
        if (!num || typeof dati.name !== "string") { return false; }
        lingua = dati.lingua === "en" ? "en" : "it";
        var r = { num: num, nomi: {}, area: areaItaliana(String(dati.area || "")), exits: {}, specials: {} };
        Object.keys(dati.exits || {}).forEach(function (dir) {
            if (DIREZIONI[dir] && numero(dati.exits[dir])) { r.exits[dir] = numero(dati.exits[dir]); }
        });
        Object.keys(dati.specials || {}).forEach(function (nome) {
            // un nome su piu' righe diventerebbe piu' comandi
            if (!/[\r\n;|]/.test(nome) && numero(dati.specials[nome])) { r.specials[nome] = numero(dati.specials[nome]); }
        });
        var prima = stanze[num];
        if (prima) { r.nomi = prima.nomi; }
        r.nomi[lingua] = dati.name;
        var xyz = (prima && prima.area === r.area) ? [prima.x, prima.y, prima.z] : posto(r);
        r.x = xyz[0]; r.y = xyz[1]; r.z = xyz[2];
        if (!prima && Object.keys(stanze).length >= STANZE_MASSIME) { stanze = {}; }
        stanze[num] = r;
        qui = r;
        spostamento = [0, 0];
        scriviMemoria();
        return true;
    };

    // ------------------------------------------------------- costruzione

    var crea = function (tag, classe, padre, testo) {
        var e = document.createElement(tag);
        if (classe) { e.className = classe; }
        if (testo !== undefined) { e.textContent = testo; }
        if (padre) { padre.appendChild(e); }
        return e;
    };

    var svg = function (tag, attributi, padre) {
        var e = document.createElementNS(SVG, tag);
        Object.keys(attributi).forEach(function (a) { e.setAttribute(a, attributi[a]); });
        padre.appendChild(e);
        return e;
    };

    var pulsante = function (padre, testo, azione, classe) {
        var b = crea("button", "cp-pulsante" + (classe ? " " + classe : ""), padre, testo);
        b.type = "button";
        b.addEventListener("click", azione);
        return b;
    };

    var manda = function (comando) {
        plugin_handler.onSend(comando);
    };

    var collegamento = function (padre, testo, indirizzo, classe) {
        var a = crea("a", classe, padre, testo);
        a.href = indirizzo;
        a.target = "_blank";   // non si lascia la partita
        a.rel = "noopener";
        return a;
    };

    var manualeAdatto = function () {
        var ua = navigator.userAgent;
        if (/Android/i.test(ua)) { return arkham.guida_android; }
        if (/Windows/i.test(ua)) { return arkham.guida_windows; }
        if (/Mac OS/i.test(ua)) { return arkham.guida_mudlet; }
        if (/Linux/i.test(ua)) { return arkham.guida_linux; }
        return arkham.guida;
    };

    var costruisci = function () {
        el.pannello = crea("aside", "", null);
        el.pannello.id = "cthulhu-pannello";
        el.arkham = crea("section", "cp-arkham", el.pannello);
        el.stato = crea("section", "cp-stato", el.pannello);
        el.titolo = crea("div", "cp-titolo", el.stato);
        el.area = crea("div", "cp-area", el.stato);
        el.barre = crea("div", "cp-barre", el.stato);
        ["hp", "mana", "mv", "sanity"].forEach(function (nome) {
            var riga = crea("div", "cp-barra cp-" + nome, el.barre);
            el[nome] = {
                riga: riga,
                nome: crea("span", "cp-nome", riga),
                valore: crea("span", "cp-valore", riga, "–"),
                piena: crea("i", "", crea("span", "cp-binario", riga))
            };
        });
        el.mappa = crea("section", "cp-mappa", el.pannello);
        el.disegno = document.createElementNS(SVG, "svg");
        el.disegno.setAttribute("role", "img");
        el.mappa.appendChild(el.disegno);
        el.vuota = crea("p", "cp-vuota", el.mappa);
        el.sotto = crea("div", "cp-sotto-mappa", el.mappa);
        el.uscite = crea("nav", "cp-uscite", el.pannello);
        el.azioni = crea("nav", "cp-azioni", el.pannello);
        document.body.appendChild(el.pannello);
        el.linguetta = crea("button", "cp-linguetta", document.body);
        el.linguetta.type = "button";
        el.linguetta.addEventListener("click", function () { mostraPannello(true); });

        // Con il mouse il fuoco resta nella riga dei comandi; con la
        // tastiera Invio e Spazio premono il pulsante invece di finire
        // nel gioco (default_in.js di Evennia li prenderebbe per se').
        el.pannello.addEventListener("mousedown", function (e) {
            if (e.target.closest("button")) { e.preventDefault(); }
        });
        el.pannello.addEventListener("keydown", function (e) {
            if (e.key === "Enter" || e.key === " ") { e.stopPropagation(); }
        });
        trascina();
    };

    var mostraPannello = function (si) {
        document.body.classList.toggle("cp-nascosto", !si);
        try { localStorage.setItem(MEMORIA_PANNELLO, si ? "si" : "no"); } catch (e) { /* niente */ }
    };

    // ----------------------------------------------------------- disegno

    var disegnaArkham = function () {
        el.arkham.textContent = "";
        if (!arkham.repo) { return; }
        crea("strong", "", el.arkham, t("arkham"));
        crea("p", "", el.arkham, t("arkhamPerche"));
        var link = crea("div", "cp-link", el.arkham);
        collegamento(link, t("scarica"), arkham.scarica, "cp-scarica");
        collegamento(link, t("manuali"), manualeAdatto());
        collegamento(link, "GitHub", arkham.repo);
        var chiudi = pulsante(el.arkham, "×", function () { mostraPannello(false); }, "cp-chiudi");
        chiudi.title = t("nascondi");
        chiudi.setAttribute("aria-label", t("nascondi"));
        el.linguetta.textContent = t("mappa");
        el.linguetta.title = t("mostra");
        el.pannello.setAttribute("aria-label", t("pannello"));
    };

    var disegnaNomiBarre = function () {
        ["hp", "mana", "mv", "sanity"].forEach(function (nome) { el[nome].nome.textContent = t(nome); });
    };

    var disegnaBarre = function (v) {
        ["hp", "mana", "mv", "sanity"].forEach(function (nome) {
            var valore = Math.round(Number(v[nome]) || 0), massimo = Math.round(Number(v["max" + nome]) || 0);
            var quota = massimo > 0 ? Math.max(0, Math.min(1, valore / massimo)) : 0;
            var bassa = massimo > 0 && quota <= SOGLIA_BASSA && (nome === "hp" || nome === "sanity");
            el[nome].valore.textContent = valore + "/" + massimo;
            el[nome].piena.style.width = (quota * 100) + "%";
            el[nome].riga.classList.toggle("cp-bassa", bassa);
            el[nome].riga.title = t(nome) + " " + valore + "/" + massimo + (bassa ? " (" + t("basso") + ")" : "");
        });
    };

    // le uscite di una stanza: [{comando, verso, dir}]
    var uscite = function (r) {
        var elenco = [];
        Object.keys(DIREZIONI).forEach(function (dir) {
            if (r.exits[dir]) {
                elenco.push({ comando: DIREZIONI[dir][lingua === "en" ? 4 : 3], verso: r.exits[dir], dir: dir });
            }
        });
        Object.keys(r.specials).sort().forEach(function (nome) {
            elenco.push({ comando: nome, verso: r.specials[nome], dir: null });
        });
        return elenco;
    };

    var disegnaUscite = function () {
        el.uscite.textContent = "";
        el.uscite.setAttribute("aria-label", t("uscite"));
        if (fase !== "gioco" || !qui) { return; }
        var elenco = uscite(qui);
        if (!elenco.length) { crea("span", "cp-nota", el.uscite, t("nessunaUscita")); }
        elenco.forEach(function (u) {
            var nota = stanze[u.verso];
            var b = pulsante(el.uscite, (nota ? "◆ " : "◇ ") + u.comando, function () { manda(u.comando); });
            b.title = u.comando + ": " + (nota ? nomeDi(nota) : t("inesplorata"));
        });
    };

    var disegnaAzioni = function () {
        el.azioni.textContent = "";
        el.azioni.setAttribute("aria-label", t("comandi"));
        if (fase === "fuori") { return; }
        var bottoneMappa = pulsante(el.azioni, "", function () {
            document.body.classList.toggle("cp-mappa-aperta");
            etichettaMappa(bottoneMappa);
            disegnaMappa();
        }, "cp-apri-mappa");
        etichettaMappa(bottoneMappa);
        (fase === "gioco" ? AZIONI_IN_GIOCO : AZIONI_ACCOUNT).forEach(function (a) {
            var comando = a[lingua === "en" ? 1 : 0];
            pulsante(el.azioni, comando.charAt(0).toUpperCase() + comando.slice(1), function () { manda(comando); });
        });
    };

    var etichettaMappa = function (b) {
        var aperta = document.body.classList.contains("cp-mappa-aperta");
        b.textContent = aperta ? t("chiudiMappa") : t("mappa");
        b.setAttribute("aria-expanded", String(aperta));
    };

    var disegnaComandiMappa = function () {
        el.sotto.textContent = "";
        if (!qui) { return; }
        var quante = Object.keys(stanze).length;
        crea("span", "cp-nota", el.sotto, quante === 1 ? t("luogo") : t("luoghi").replace("{n}", quante));
        var zoom = function (fattore) {
            return function () { passo = Math.max(16, Math.min(90, passo * fattore)); disegnaMappa(); };
        };
        pulsante(el.sotto, "+", zoom(1.3)).setAttribute("aria-label", t("avvicina"));
        pulsante(el.sotto, "−", zoom(1 / 1.3)).setAttribute("aria-label", t("allontana"));
        pulsante(el.sotto, t("centra"), function () { spostamento = [0, 0]; disegnaMappa(); });
        pulsante(el.sotto, t("cancella"), function () {
            if (!window.confirm(t("confermaCancella"))) { return; }
            stanze = {};
            if (qui) { qui.x = qui.y = qui.z = 0; stanze[qui.num] = qui; }
            scriviMemoria();
            disegnaTutto();
        });
    };

    var disegnaMappa = function () {
        var d = el.disegno;
        while (d.firstChild) { d.removeChild(d.firstChild); }
        el.vuota.textContent = qui ? "" : t("mappaVuota");
        if (!qui) { return; }
        var largo = d.clientWidth || 300, alto = d.clientHeight || 260;
        d.setAttribute("viewBox", [0, 0, largo, alto].join(" "));
        d.setAttribute("aria-label", t("mappa") + ": " + nomeDi(qui) + ", " + areaVisibile(qui.area));
        var px = function (r) { return largo / 2 + spostamento[0] + (r.x - qui.x) * passo; };
        var py = function (r) { return alto / 2 + spostamento[1] - (r.y - qui.y) * passo; };
        var vicine = Object.keys(stanze).map(function (id) { return stanze[id]; }).filter(function (r) {
            return r.area === qui.area && r.z === qui.z &&
                Math.abs(px(r) - largo / 2) < largo && Math.abs(py(r) - alto / 2) < alto;
        });
        var linee = svg("g", { "class": "cp-linee" }, d), punti = svg("g", {}, d);
        var fatte = {};
        vicine.forEach(function (r) {
            uscite(r).forEach(function (u) {
                var altra = stanze[u.verso];
                if (altra && altra.area === r.area && altra.z === r.z) {
                    var chiave = Math.min(r.num, altra.num) + "-" + Math.max(r.num, altra.num);
                    if (fatte[chiave]) { return; }
                    fatte[chiave] = true;
                    svg("line", { x1: px(r), y1: py(r), x2: px(altra), y2: py(altra),
                                  "class": u.dir ? "" : "cp-speciale" }, linee);
                } else if (!altra && u.dir) {
                    var v = DIREZIONI[u.dir];
                    if (v[2]) { return; }
                    svg("line", { x1: px(r), y1: py(r), x2: px(r) + v[0] * passo * 0.45, y2: py(r) - v[1] * passo * 0.45,
                                  "class": "cp-ignota" }, linee);
                }
            });
        });
        var raggio = Math.max(4, passo * 0.2);
        vicine.forEach(function (r) {
            var via = r.num !== qui.num && uscite(qui).filter(function (u) { return u.verso === r.num; })[0];
            var g = svg("g", { "class": "cp-stanza" + (r.num === qui.num ? " cp-qui" : "") + (via ? " cp-vicina" : "") }, punti);
            svg("title", {}, g).textContent = nomeDi(r) + (via ? " (" + via.comando + ")" : "");
            if (r.num === qui.num) { svg("circle", { cx: px(r), cy: py(r), r: raggio * 1.7, "class": "cp-anello" }, g); }
            svg("circle", { cx: px(r), cy: py(r), r: raggio }, g);
            if (r.exits.up || r.exits.down) {
                svg("text", { x: px(r) + raggio * 1.2, y: py(r) - raggio * 1.1 }, g).textContent =
                    (r.exits.up ? "▲" : "") + (r.exits.down ? "▼" : "");
            }
            g.addEventListener("click", function () {
                if (trascinata) { return; }
                if (via && fase === "gioco") { manda(via.comando); } else { el.nomeToccato.textContent = nomeDi(r); }
            });
        });
        el.nomeToccato = el.nomeToccato || crea("div", "cp-toccata", el.mappa);
        el.nomeToccato.textContent = "";
    };

    var trascinata = false;
    var trascina = function () {
        var da = null;
        el.disegno.addEventListener("pointerdown", function (e) {
            da = [e.clientX - spostamento[0], e.clientY - spostamento[1], e.clientX, e.clientY];
            trascinata = false;
        });
        window.addEventListener("pointermove", function (e) {
            if (!da) { return; }
            // sotto i 6 pixel e' un tocco, non un trascinamento
            if (!trascinata && Math.hypot(e.clientX - da[2], e.clientY - da[3]) < 6) { return; }
            trascinata = true;
            spostamento = [e.clientX - da[0], e.clientY - da[1]];
            disegnaMappa();
        });
        ["pointerup", "pointercancel"].forEach(function (evento) {
            window.addEventListener(evento, function () { da = null; });
        });
    };

    var disegnaTitolo = function () {
        el.titolo.textContent = qui ? nomeDi(qui) : "";
        el.area.textContent = qui ? areaVisibile(qui.area) : "";
    };

    var disegnaTutto = function () {
        document.body.setAttribute("data-cp-fase", fase);
        el.pannello.setAttribute("lang", lingua);
        disegnaArkham();
        disegnaNomiBarre();
        disegnaTitolo();
        disegnaComandiMappa();
        disegnaUscite();
        disegnaAzioni();
        disegnaMappa();
    };

    // ----------------------------------------------------------- aggancio

    var presentati = function () {
        Evennia.msg("client_grafico", [], {});
    };

    var init = function () {
        leggiMemoria();
        costruisci();
        var scelta = null;
        try { scelta = localStorage.getItem(MEMORIA_PANNELLO); } catch (e) { /* niente */ }
        document.body.classList.add("cp-attivo");
        document.body.classList.toggle("cp-nascosto", scelta === "no");
    };

    var postInit = function () {
        Evennia.emitter.on("connection_open", presentati);
        Evennia.emitter.on("room_info", function (args, kwargs) {
            if (visita(kwargs)) { fase = "gioco"; disegnaTutto(); }
        });
        Evennia.emitter.on("char_vitals", function (args, kwargs) { disegnaBarre(kwargs || {}); });
        disegnaTutto();
        // GoldenLayout e lo scorrimento del testo seguono il "resize"
        // della finestra: glielo si ripete quando cambia solo il riquadro
        if (window.ResizeObserver) {
            var attesa = null;
            new ResizeObserver(function () {
                clearTimeout(attesa);
                attesa = setTimeout(function () { $(window).trigger("resize"); disegnaMappa(); }, 60);
            }).observe(document.getElementById("clientwrapper"));
        }
    };

    // Con la connessione AJAX di riserva "connection_open" non arriva: ci
    // si presenta anche qui (il server ignora la seconda volta).
    var onLoggedIn = function () {
        presentati();
        if (fase === "fuori") { fase = "account"; disegnaTutto(); }
    };

    var onConnectionClose = function () {
        fase = "fuori";
        document.body.classList.remove("cp-mappa-aperta");
        disegnaTutto();
    };

    return {
        init: init,
        postInit: postInit,
        onLoggedIn: onLoggedIn,
        onConnectionClose: onConnectionClose
    };
})();
window.plugin_handler.add("cthulhu_pannello", cthulhu_pannello);
