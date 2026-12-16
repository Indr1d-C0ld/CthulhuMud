-- ---------------------------------------------------------------------
-- CthulhuMUD Redux - mappatore automatico e barre di stato per Mudlet
-- CthulhuMUD Redux - automatic mapper and status bars for Mudlet
--
-- Si appoggia ai pacchetti GMCP che il server manda (vedi
-- game/world/gmcp.py):
--
--   Room.Info    {num, name, area, exits, specials, lingua}
--   Char.Vitals  {hp, maxhp, mana, maxmana, mv, maxmv, sanity, maxsanity}
--
-- Perche' un mappatore su misura invece del Generic Mapper di Mudlet:
-- nel mondo di CthulhuMUD circa un terzo delle uscite (174 su 492) ha un
-- nome proprio ("tribunale", "navata") invece di una direzione cardinale.
-- Il server le manda percio' in due campi separati - "exits" per quelle
-- cardinali, "specials" per le altre - e questo script le tratta di
-- conseguenza: le prime vanno sulla griglia, le seconde diventano
-- collegamenti speciali cliccabili. Un mapper generico dovrebbe
-- indovinare quale sia quale, e sbaglierebbe.
--
-- DUE LINGUE / TWO LANGUAGES
-- Il gioco si gioca in italiano o in inglese, e il server manda nomi di
-- stanze, aree e uscite con nome proprio nella lingua del giocatore. La
-- mappa regge tutte e due: le stanze si riconoscono dal numero (num),
-- che non cambia; un'area gia' disegnata con il nome nell'altra lingua
-- viene rinominata, non duplicata (cthulhu.mapper.aree_gemelle); le
-- uscite speciali rinominate sostituiscono le vecchie. I messaggi del
-- pacchetto escono nella lingua del giocatore: il server la manda nel
-- campo "lingua" di Room.Info (audit del 15 dicembre 2026, DOC-25); con
-- un server che non la manda, il pacchetto la ricava dai comandi
-- LANGUAGE/LINGUA e dagli alias usati (MAP o MAPPA). La ricorda fra una
-- sessione e l'altra; finche' non la sa, parla tutte e due le lingue.
--
-- Gli alias non distinguono maiuscole e minuscole (DOC-7): MAPPA, Map e
-- mappa sono lo stesso comando.
--
-- COMANDI DISPONIBILI IN GIOCO / IN-GAME COMMANDS
--   mappa        | map          apre/aggancia la finestra della mappa
--                               opens/docks the map window
--   mappadiag    | mapdiag      diagnostica: dice cosa arriva e cosa manca
--                               diagnostics: what arrives, what is missing
--   barre on|off | bars on|off  mostra o nasconde le barre di stato in basso
--                               shows or hides the status bars at the bottom
-- ---------------------------------------------------------------------

cthulhu = cthulhu or {}
cthulhu.mapper = cthulhu.mapper or {}
cthulhu.ultimoErrore = nil

-- ------------------------------------------------------------- lingua
--
-- cthulhu.lingua: "it", "en" o nil (non ancora nota: si parlano tutte e
-- due). Si salva nella cartella del profilo di Mudlet.
local FILE_LINGUA = "cthulhumud_lingua.lua"

local function percorsoLingua()
  if getMudletHomeDir then
    return getMudletHomeDir() .. "/" .. FILE_LINGUA
  end
  return nil
end

function cthulhu.caricaLingua()
  local percorso = percorsoLingua()
  if not percorso or not io.exists or not io.exists(percorso) then return end
  local dati = {}
  local ok = pcall(table.load, percorso, dati)
  if ok and (dati.lingua == "it" or dati.lingua == "en") then
    cthulhu.lingua = dati.lingua
  end
end

function cthulhu.impostaLingua(lingua)
  if lingua ~= "it" and lingua ~= "en" then return end
  if cthulhu.lingua == lingua then return end
  cthulhu.lingua = lingua
  local percorso = percorsoLingua()
  if percorso and table.save then
    pcall(table.save, percorso, {lingua = lingua})
  end
end

-- Il testo nella lingua del giocatore; se non e' ancora nota, tutte e
-- due (separate da " / ", o da un a capo per i testi lunghi).
function cthulhu.T(it, en, separatore)
  if cthulhu.lingua == "en" then return en end
  if cthulhu.lingua == "it" then return it end
  if it == en then return it end
  return it .. (separatore or " / ") .. en
end
local T = cthulhu.T

-- I comandi del gioco che cambiano la lingua (cmd LANGUAGE/LINGUA,
-- anche prima del login: LANGUAGE ENGLISH, LINGUA ITALIANO, ENGLISH...).
-- Le stesse parole che accetta il server (game/world/lingua.py, normalizza).
local PAROLE_LINGUA = {
  english = "en", inglese = "en", en = "en", eng = "en", ingl = "en",
  italiano = "it", italian = "it", it = "it", ita = "it",
}
function cthulhu.lingua_da_comando(comando)
  local c = string.lower(comando or ""):gsub("^%s+", ""):gsub("%s+$", "")
  local verbo, argomento = c:match("^(%S+)%s+(%S+)$")
  if verbo == "language" or verbo == "lingua" then
    return PAROLE_LINGUA[argomento]
  end
  if c == "english" or c == "inglese" then return "en" end
  if c == "italiano" or c == "italian" then return "it" end
  return nil
end

-- Direzioni che Mudlet sa disporre sulla griglia.
--
-- ATTENZIONE alla forma del nome: setExit() accetta le sigle BREVI
-- ("n", "ne", "up"...) e NON i nomi lunghi ("north", "northeast").
-- La prima versione di questo script passava i nomi lunghi, e siccome
-- setExit non solleva un errore ma restituisce false, la mappa restava
-- vuota senza che nulla lo segnalasse. Le sigle qui sotto sono le stesse
-- che il server manda in "exits" (in tutte e due le lingue), quindi non
-- serve alcuna conversione: la tabella tiene solo lo spostamento sulla
-- griglia.
cthulhu.mapper.direzioni = {
  n    = {dx =  0, dy =  1, dz =  0},
  s    = {dx =  0, dy = -1, dz =  0},
  e    = {dx =  1, dy =  0, dz =  0},
  w    = {dx = -1, dy =  0, dz =  0},
  ne   = {dx =  1, dy =  1, dz =  0},
  nw   = {dx = -1, dy =  1, dz =  0},
  se   = {dx =  1, dy = -1, dz =  0},
  sw   = {dx = -1, dy = -1, dz =  0},
  up   = {dx =  0, dy =  0, dz =  1},
  down = {dx =  0, dy =  0, dz = -1},
  -- Audit del 15 dicembre 2026 (DOC-6): con spostamento nullo una stanza
  -- raggiunta con DENTRO o FUORI finiva sopra quella di partenza (succede
  -- a ogni primo FUORI dopo un login o un recall in un interno). Ora
  -- DENTRO va in diagonale in basso a destra e FUORI all'opposto, e
  -- coordinateNuove scansa comunque i posti gia' occupati.
  ["in"] = {dx =  1, dy = -1, dz =  0},
  out  = {dx = -1, dy =  1, dz =  0},
}

-- Le aree con il loro nome nelle due lingue: lo stesso elenco di AREE in
-- game/world/gmcp.py. Se il giocatore cambia lingua, l'area gia'
-- disegnata cambia nome invece di sdoppiarsi. Un'area nuova del gioco
-- che manca qui funziona lo stesso, ma cambiando lingua ne nascerebbe
-- una seconda copia: va aggiunta.
cthulhu.mapper.aree_gemelle = {
  {"Arkham - Vie", "Arkham - Streets"},
  {"Arkham - Edifici", "Arkham - Buildings"},
  {"Arkham - Luoghi", "Arkham - Places"},
  {"Il Cairo", "Cairo"},
  {"Relitto dello U-29", "Wreck of the U-29"},
  {"Ulthar", "Ulthar"},
  {"Villaggio degli Zoog", "Zoog Village"},
  {"Dreamlands", "Dreamlands"},
  {"Aree non umane", "Non-human Realms"},
  {"Luoghi di partenza", "Starting Places"},
  {"Altrove", "Elsewhere"},
}

function cthulhu.mapper.gemella(nome)
  for _, coppia in ipairs(cthulhu.mapper.aree_gemelle) do
    if coppia[1] == nome and coppia[2] ~= nome then return coppia[2] end
    if coppia[2] == nome and coppia[1] ~= nome then return coppia[1] end
  end
  return nil
end

cthulhu.mapper.stanza_precedente = nil
cthulhu.mapper.ultima_direzione = nil
cthulhu.mapper.stanze_create = 0

-- Ricorda l'ultimo comando digitato: serve a capire in che direzione ci
-- si e' mossi, per posizionare una stanza nuova accanto a quella da cui
-- si arriva. Senza questo, ogni stanza nuova finirebbe nell'origine.
-- Direzioni italiane e inglesi, con le loro abbreviazioni.
function cthulhu.mapper.ricordaComando(comando)
  local c = string.lower(comando or "")
  local abbreviazioni = {
    -- italiano
    n = "n", nord = "n", s = "s", sud = "s",
    e = "e", est = "e", o = "w", ovest = "w",
    ne = "ne", nordest = "ne", no = "nw", nordovest = "nw",
    se = "se", sudest = "se", so = "sw", sudovest = "sw",
    su = "up", alto = "up", giu = "down", basso = "down",
    dentro = "in", fuori = "out",
    -- english
    north = "n", south = "s", east = "e", west = "w", w = "w",
    northeast = "ne", northwest = "nw", nw = "nw",
    southeast = "se", southwest = "sw", sw = "sw",
    up = "up", u = "up", down = "down", d = "down",
    ["in"] = "in", out = "out",
  }
  cthulhu.mapper.ultima_direzione = abbreviazioni[c]
  cthulhu.mapper.ultimo_comando = c
  local lingua = cthulhu.lingua_da_comando(comando)
  if lingua then cthulhu.impostaLingua(lingua) end
end

local function areaDi(nome)
  local aree = getAreaTable() or {}
  if aree[nome] then return aree[nome] end
  -- la stessa area, disegnata quando si giocava nell'altra lingua:
  -- la si rinomina invece di crearne una seconda
  local gemella = cthulhu.mapper.gemella(nome)
  if gemella and aree[gemella] and setAreaName then
    local id = aree[gemella]   -- prima di rinominarla: dopo non c'e' piu'
    setAreaName(id, nome)
    return id
  end
  local id = addAreaName(nome)
  return id
end

-- Vero se nell'area c'e' gia' una stanza in (x, y, z).
local function occupato(area, x, y, z)
  if not area or not getRoomsByPosition then return false end
  local ok, stanze = pcall(getRoomsByPosition, area, x, y, z)
  return ok and type(stanze) == "table" and next(stanze) ~= nil
end

local function coordinateNuove(area)
  -- Posiziona la stanza accanto a quella da cui arriviamo, nella
  -- direzione in cui ci siamo mossi. Se non lo sappiamo (teletrasporto,
  -- login, uscita con nome proprio) la mettiamo di fianco, cosi' resta
  -- visibile e trascinabile a mano invece di sovrapporsi all'origine.
  -- Se il posto e' gia' preso da un'altra stanza della stessa area, si
  -- scivola verso destra fino al primo libero (DOC-6).
  local prec = cthulhu.mapper.stanza_precedente
  local x, y, z = 0, 0, 0
  if prec and roomExists(prec) then
    x, y, z = getRoomCoordinates(prec)
    local d = cthulhu.mapper.direzioni[cthulhu.mapper.ultima_direzione or ""]
    if d then
      x, y, z = x + d.dx, y + d.dy, z + d.dz
    else
      x = x + 2
    end
  end
  for _ = 1, 50 do
    if not occupato(area, x, y, z) then break end
    x = x + 1
  end
  return x, y, z
end

-- Le uscite con nome proprio cambiano nome con la lingua ("navata" /
-- "nave"): la vecchia uscita speciale verso la stessa stanza, con il nome
-- dell'altra lingua, si toglie, cosi' la mappa non ne tiene due.
local function togliSpecialiRinominate(id, speciali)
  if not getSpecialExitsSwap or not removeSpecialExit then return end
  local verso = {}
  for nome, destinazione in pairs(speciali) do
    local dest = tonumber(destinazione)
    if dest then verso[dest] = nome end
  end
  for comando, destinazione in pairs(getSpecialExitsSwap(id) or {}) do
    local nuovo = verso[tonumber(destinazione)]
    if nuovo and nuovo ~= comando then
      removeSpecialExit(id, comando)
    end
  end
end

local function aggiornaMappa()
  local info = gmcp.Room and gmcp.Room.Info
  if not info or not info.num then return end
  local id = tonumber(info.num)

  -- la lingua della sessione, se il server la manda (DOC-25)
  if info.lingua then cthulhu.impostaLingua(info.lingua) end

  local area = info.area and areaDi(info.area) or nil
  if not roomExists(id) then
    addRoom(id)
    local x, y, z = coordinateNuove(area)
    setRoomCoordinates(id, x, y, z)
    cthulhu.mapper.stanze_create = cthulhu.mapper.stanze_create + 1
  end

  -- il nome segue la lingua in cui si gioca: la stanza resta la stessa
  setRoomName(id, info.name or (T("stanza ", "room ") .. id))
  if area then
    setRoomArea(id, area)
  end

  -- Uscite cardinali: vanno sulla griglia. Si collegano solo verso
  -- stanze gia' note; quelle ancora inesplorate verranno collegate
  -- quando ci si arrivera' davvero.
  for sigla, destinazione in pairs(info.exits or {}) do
    local dest = tonumber(destinazione)
    if cthulhu.mapper.direzioni[sigla] and dest and roomExists(dest) then
      setExit(id, dest, sigla)          -- sigla breve: vedi la nota sopra
    end
  end

  -- Uscite con nome proprio: collegamenti speciali, cliccabili sulla
  -- mappa e utilizzabili dallo speedwalk. Il nome e' il comando da
  -- mandare, nella lingua corrente (il gioco li accetta tutti e due).
  togliSpecialiRinominate(id, info.specials or {})
  for nome, destinazione in pairs(info.specials or {}) do
    local dest = tonumber(destinazione)
    if dest and roomExists(dest) then
      addSpecialExit(id, dest, nome)
    end
  end

  cthulhu.mapper.stanza_precedente = id
  cthulhu.mapper.ultima_direzione = nil
  centerview(id)
  updateMap()
end

-- Un errore qui dentro non deve passare inosservato: la prima versione
-- falliva in silenzio e sembrava che il pacchetto non fosse installato.
function cthulhu.mapper.aggiorna()
  local ok, err = pcall(aggiornaMappa)
  if not ok then
    cthulhu.ultimoErrore = tostring(err)
    cecho("\n<red>" .. T("[mappa] errore: ", "[map] error: ") .. tostring(err) .. "<reset>\n")
    cecho("<dark_orange>" .. T("Scrivi MAPPADIAG per un quadro completo.",
                               "Type MAPDIAG for a full picture.") .. "<reset>\n")
  end
end

-- ------------------------------------------------------- barre di stato
--
-- Volutamente SPENTE all'avvio: il pannello laterale di Mudlet mostra
-- gia' Vita, Mana e Movimento leggendoli dal nostro stesso Char.Vitals,
-- e delle barre in fondo alla finestra principale coprirebbero l'ultima
-- riga di testo. Restano disponibili con BARRE ON per chi vuole anche la
-- Sanita' mentale, che il pannello laterale non conosce; in quel caso si
-- riserva lo spazio col bordo inferiore, cosi' non coprono piu' nulla.
cthulhu.stato = cthulhu.stato or {}
cthulhu.stato.attive = false
local ALTEZZA_BARRE = 28   -- pixel riservati in fondo quando sono accese

function cthulhu.stato.crea()
  if cthulhu.stato.contenitore then return end
  cthulhu.stato.contenitore = Geyser.Container:new({
    name = "cthulhu_stato",
    x = 0, y = -ALTEZZA_BARRE, width = "100%", height = ALTEZZA_BARRE,
  })
  local function barra(nome, x, colore)
    local g = Geyser.Gauge:new({name = nome, x = x, y = "0%",
                                width = "24%", height = "100%"},
                               cthulhu.stato.contenitore)
    g.front:setStyleSheet("background-color: " .. colore .. ";")
    return g
  end
  cthulhu.stato.hp     = barra("cthulhu_hp",     "0%",  "rgb(140,20,20)")
  cthulhu.stato.mana   = barra("cthulhu_mana",   "25%", "rgb(40,60,150)")
  cthulhu.stato.mv     = barra("cthulhu_mv",     "50%", "rgb(40,120,50)")
  -- verde tossico: la stessa famiglia cromatica che il gioco usa per il
  -- Mythos e la magia (game/world/colori.py)
  cthulhu.stato.sanity = barra("cthulhu_sanity", "75%", "rgb(90,160,40)")
end

function cthulhu.stato.mostra(acceso)
  cthulhu.stato.attive = acceso and true or false
  if cthulhu.stato.attive then
    cthulhu.stato.crea()
    -- riserva lo spazio: senza questo le barre si sovrappongono
    -- all'ultima riga di testo dell'ambientazione
    setBorderBottom(ALTEZZA_BARRE)
    cthulhu.stato.contenitore:show()
    cthulhu.stato.aggiorna()
    cecho("\n<green_yellow>" .. T("Barre di stato accese (con Sanita' mentale).",
                                  "Status bars on (with Sanity).") .. "<reset>\n")
  else
    if cthulhu.stato.contenitore then cthulhu.stato.contenitore:hide() end
    setBorderBottom(0)
    cecho("\n<green_yellow>" .. T("Barre di stato spente: restano quelle del pannello laterale.",
                                  "Status bars off: the side panel ones remain.") .. "<reset>\n")
  end
end

function cthulhu.stato.aggiorna()
  if not cthulhu.stato.attive then return end
  local v = gmcp.Char and gmcp.Char.Vitals
  if not v then return end
  cthulhu.stato.crea()
  local function imposta(barra, valore, massimo, etichetta)
    valore, massimo = tonumber(valore) or 0, tonumber(massimo) or 0
    if massimo <= 0 then massimo = 1 end
    barra:setValue(math.min(valore, massimo), massimo,
                   string.format("<center>%s %d/%d</center>", etichetta, valore, massimo))
  end
  -- etichette brevi: in una barra stretta, se la lingua non e' nota,
  -- "Vita/HP" sta meglio di due frasi
  imposta(cthulhu.stato.hp,     v.hp,     v.maxhp,     T("Vita", "HP", "/"))
  imposta(cthulhu.stato.mana,   v.mana,   v.maxmana,   "Mana")
  imposta(cthulhu.stato.mv,     v.mv,     v.maxmv,     T("Movimento", "Moves", "/"))
  imposta(cthulhu.stato.sanity, v.sanity, v.maxsanity, T("Sanita'", "Sanity", "/"))
end

-- ------------------------------------------------------ finestra mappa
function cthulhu.apriMappa()
  -- createMapper con coordinate crea il mappatore dentro la finestra
  -- principale; senza, Mudlet usa il pannello agganciato se c'e'.
  if openMapWidget then
    openMapWidget()
    cecho("\n<green_yellow>" .. T("Finestra mappa aperta.", "Map window opened.") .. "<reset>\n")
  else
    createMapper(0, 0, 400, 400)
    cecho("\n<green_yellow>" .. T("Mappatore creato nella finestra principale.",
                                  "Mapper created in the main window.") .. "<reset>\n")
  end
  if cthulhu.mapper.stanza_precedente then
    centerview(cthulhu.mapper.stanza_precedente)
  end
  updateMap()
end

-- ------------------------------------------------------- diagnostica
function cthulhu.diagnostica()
  local function riga(etichetta, valore, buono)
    local colore = buono and "green_yellow" or "orange_red"
    if type(valore) == "boolean" then
      valore = valore and T("si'", "yes") or T("no", "no")
    end
    cecho(string.format("  <white>%-34s<%s>%s<reset>\n", etichetta, colore, tostring(valore)))
  end
  cecho("\n<green_yellow>--- " .. T("diagnostica CthulhuMUD Redux", "CthulhuMUD Redux diagnostics") .. " ---<reset>\n")

  local haGmcp = gmcp ~= nil
  riga(T("tabella gmcp presente", "gmcp table present"), haGmcp, haGmcp)

  local info = gmcp and gmcp.Room and gmcp.Room.Info
  riga(T("gmcp.Room.Info ricevuto", "gmcp.Room.Info received"), info ~= nil, info ~= nil)
  if info then
    riga(T("  stanza corrente", "  current room"), tostring(info.num) .. " - " .. tostring(info.name), true)
    riga("  area", tostring(info.area), true)
    local nc, ns = 0, 0
    for _ in pairs(info.exits or {}) do nc = nc + 1 end
    for _ in pairs(info.specials or {}) do ns = ns + 1 end
    riga(T("  uscite cardinali", "  compass exits"), nc, true)
    riga(T("  uscite con nome proprio", "  named exits"), ns, true)
    local esiste = roomExists(tonumber(info.num))
    riga(T("  esiste nella mappa", "  exists on the map"), esiste, esiste)
  end

  local v = gmcp and gmcp.Char and gmcp.Char.Vitals
  riga(T("gmcp.Char.Vitals ricevuto", "gmcp.Char.Vitals received"), v ~= nil, v ~= nil)

  local aree = getAreaTable() or {}
  local na = 0
  for _ in pairs(aree) do na = na + 1 end
  riga(T("aree nella mappa", "areas on the map"), na, na > 0)
  riga(T("stanze create da questa sessione", "rooms created this session"), cthulhu.mapper.stanze_create,
       cthulhu.mapper.stanze_create > 0)
  riga(T("barre di stato in basso", "status bars at the bottom"),
       cthulhu.stato.attive and T("accese", "on") or T("spente", "off"), true)
  riga(T("ultimo errore del mappatore", "last mapper error"), cthulhu.ultimoErrore or T("nessuno", "none"),
       cthulhu.ultimoErrore == nil)
  riga(T("lingua del pacchetto", "package language"),
       cthulhu.lingua == "en" and "English" or (cthulhu.lingua == "it" and "italiano" or "italiano + English"), true)

  if not info then
    cecho("\n<orange_red>" .. T("Non e' arrivato alcun Room.Info.", "No Room.Info has arrived.") .. "<reset> "
          .. T("Muoviti di una stanza:", "Move by one room:") .. "\n")
    cecho(T("il server lo manda a ogni spostamento e al collegamento.",
            "the server sends it at every move and when you connect.", "\n") .. "\n")
    cecho(T("Se non arriva comunque, il GMCP e' spento nel client.",
            "If it still doesn't arrive, GMCP is turned off in the client.", "\n") .. "\n")
  elseif na == 0 then
    cecho("\n<orange_red>" .. T("I dati arrivano ma la mappa e' vuota.", "Data arrives but the map is empty.")
          .. "<reset> " .. T("Prova <white>MAPPA<reset>.", "Try <white>MAP<reset>.") .. "\n")
  else
    cecho("\n<green_yellow>" .. T("Tutto a posto.", "All good.") .. "<reset> "
          .. T("Se non vedi nulla, apri la finestra con <white>MAPPA<reset>.",
               "If you see nothing, open the window with <white>MAP<reset>.") .. "\n")
  end
end

-- ------------------------------------------------------------- avvio
function cthulhu.avvia()
  cecho("\n<green_yellow>" .. T("CthulhuMUD Redux: pacchetto attivo.", "CthulhuMUD Redux: package active.")
        .. "<reset>\n")
  if cthulhu.lingua == "en" then
    cecho("<grey>  MAP<reset> opens the map  ")
    cecho("<grey>MAPDIAG<reset> diagnostics  ")
    cecho("<grey>BARS ON<reset> bars at the bottom (with Sanity)\n")
  elseif cthulhu.lingua == "it" then
    cecho("<grey>  MAPPA<reset> apre la mappa  ")
    cecho("<grey>MAPPADIAG<reset> diagnostica  ")
    cecho("<grey>BARRE ON<reset> barre in basso (con Sanita')\n")
  else
    cecho("<grey>  MAPPA<reset> / <grey>MAP<reset> apre la mappa / opens the map\n")
    cecho("<grey>  MAPPADIAG<reset> / <grey>MAPDIAG<reset> diagnostica / diagnostics\n")
    cecho("<grey>  BARRE ON<reset> / <grey>BARS ON<reset> barre in basso / status bars\n")
  end
end

-- Chiamata dagli alias: se la lingua non e' ancora nota, quella
-- dell'alias usato (MAP -> inglese, MAPPA -> italiano) e' un buon indizio.
function cthulhu.daAlias(lingua)
  if not cthulhu.lingua then cthulhu.impostaLingua(lingua) end
end

cthulhu.caricaLingua()


-- ------------------------------------------------- smistamento eventi
-- Mudlet chiama, per ogni evento registrato, la funzione globale che ha
-- LO STESSO NOME dello script del pacchetto. Il nome dev'essere percio'
-- un identificatore Lua valido, e deve combaciare con <name> nel file
-- .xml: se i due divergono, lo script viene caricato senza errori e non
-- fa semplicemente nulla - un guasto silenzioso.
function cthulhuEvento(nome, ...)
  if nome == "gmcp.Room.Info" then
    cthulhu.mapper.aggiorna()
  elseif nome == "gmcp.Char.Vitals" then
    cthulhu.stato.aggiorna()
  elseif nome == "sysDataSendRequest" then
    -- ogni comando digitato passa di qui: ci serve per sapere in che
    -- direzione ci si e' mossi quando arriva la stanza nuova, e in che
    -- lingua si gioca (LANGUAGE/LINGUA)
    cthulhu.mapper.ricordaComando(...)
  elseif nome == "sysConnectionEvent" then
    cthulhu.mapper.stanza_precedente = nil
    cthulhu.mapper.ultima_direzione = nil
    cthulhu.avvia()
  end
end
