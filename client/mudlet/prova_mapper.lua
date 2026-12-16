-- Banco di prova per cthulhumud_mapper.lua.
--
-- Uso:  texlua prova_mapper.lua cthulhumud_mapper.lua stanze_prova.lua
--
-- (texlua arriva con TeX Live ed e' un interprete Lua a tutti gli
-- effetti: comodo perche' spesso e' gia' installato.)
--
-- Rifa' in Lua puro le funzioni di Mudlet che il mappatore usa, tenendo
-- il conto di come vengono chiamate, e ci fa passare dentro pacchetti
-- Room.Info VERI catturati dal server. Non sostituisce una prova dentro
-- Mudlet - le funzioni qui sono finte - ma verifica la logica: che le
-- stanze vengano create, che le uscite cardinali finiscano in setExit e
-- quelle con nome proprio in addSpecialExit, e che le sigle passate a
-- setExit siano quelle che Mudlet accetta davvero.
--
-- Audit del 15 dicembre 2026: controlla anche che nessuna stanza nuova
-- finisca sulle coordinate di un'altra della stessa area (DOC-6: con
-- FUORI dopo un login in un interno succedeva), e che il pacchetto
-- prenda la lingua dal campo "lingua" di Room.Info (DOC-25).
--
-- Senza texlua va bene anche un interprete Lua 5.4 qualsiasi.

local registro = {
  stanze = {}, nomi = {}, coordinate = {}, aree = {}, area_di = {},
  uscite = {}, speciali = {}, errori = {},
}

-- Le sigle che setExit() di Mudlet accetta. Qualunque altra cosa viene
-- segnalata come errore: e' esattamente il difetto che questa prova
-- esiste per impedire (prima ci finivano "north", "northeast", ...).
local SIGLE_VALIDE = {
  n=true, ne=true, e=true, se=true, s=true, sw=true, w=true, nw=true,
  up=true, down=true, ["in"]=true, out=true,
}

function roomExists(id) return registro.stanze[id] == true end
function addRoom(id) registro.stanze[id] = true; return true end
function setRoomName(id, nome) registro.nomi[id] = nome end
function setRoomCoordinates(id, x, y, z) registro.coordinate[id] = {x, y, z} end
function getRoomCoordinates(id)
  local c = registro.coordinate[id]
  if not c then return 0, 0, 0 end
  return c[1], c[2], c[3]
end
-- Come in Mudlet: una copia, non la tabella viva.
function getAreaTable()
  local copia = {}
  for nome, id in pairs(registro.aree) do copia[nome] = id end
  return copia
end
function addAreaName(nome)
  local n = 1
  for _ in pairs(registro.aree) do n = n + 1 end
  registro.aree[nome] = n
  return n
end
function setRoomArea(id, area) registro.nomi[id .. "_area"] = area; registro.area_di[id] = area end
-- Come in Mudlet: le stanze di un'area in una posizione (tabella da 0).
function getRoomsByPosition(area, x, y, z)
  local t, i = {}, 0
  for id, c in pairs(registro.coordinate) do
    if registro.area_di[id] == area and c[1] == x and c[2] == y and c[3] == z then
      t[i] = id; i = i + 1
    end
  end
  return t
end
function setExit(da, a, direzione)
  if not SIGLE_VALIDE[direzione] then
    table.insert(registro.errori,
      string.format("setExit ha ricevuto la direzione '%s', che Mudlet NON accetta", tostring(direzione)))
    return false
  end
  registro.uscite[#registro.uscite + 1] = {da, a, direzione}
  return true
end
-- Come in Mudlet: un'uscita speciale con lo stesso comando, dalla
-- stessa stanza, sostituisce la precedente.
function removeSpecialExit(id, comando)
  for i = #registro.speciali, 1, -1 do
    local u = registro.speciali[i]
    if u[1] == id and u[3] == comando then table.remove(registro.speciali, i) end
  end
end
function addSpecialExit(da, a, comando)
  removeSpecialExit(da, comando)
  registro.speciali[#registro.speciali + 1] = {da, a, comando}
  return true
end
function getSpecialExitsSwap(id)
  local t = {}
  for _, u in ipairs(registro.speciali) do
    if u[1] == id then t[u[3]] = u[2] end
  end
  return t
end
function setAreaName(id, nome)
  for n, i in pairs(registro.aree) do
    if i == id then registro.aree[n] = nil end
  end
  registro.aree[nome] = id
  return true
end
function centerview(id) registro.ultima_centrata = id end
function updateMap() end
function cecho(t) registro.ultimo_cecho = t end
function setBorderBottom(n) registro.bordo = n end
function openMapWidget() registro.mappa_aperta = true end
function createMapper() registro.mappa_aperta = true end
Geyser = {
  Container = {new = function(_, o) o.show = function() end; o.hide = function() end; return o end},
  Gauge = {new = function(_, o)
      o.front = {setStyleSheet = function() end}
      o.setValue = function() end
      return o
    end},
}

gmcp = {}

dofile(arg[1])   -- carica il mappatore vero

-- ---------------------------------------------------------------- prova
local stanze_json = arg[2]

-- I dati arrivano gia' come tabella Lua, generata da Python dal JSON
-- catturato: un parser JSON scritto a mano in Lua aveva tagliato i
-- blocchi alla prima graffa chiusa, perdendo le uscite speciali - e il
-- banco di prova accusava il mappatore di un difetto che era suo.
local stanze = dofile(stanze_json)
print(string.format("pacchetti Room.Info di prova: %d", #stanze))

-- Simula il percorso: comando digitato, poi arrivo della stanza.
local percorso = {"nord", "sud", "commissariato", "fuori"}
for i, s in ipairs(stanze) do
  cthulhuEvento("sysDataSendRequest", percorso[i] or "")
  gmcp.Room = {Info = s}
  cthulhuEvento("gmcp.Room.Info")
end

-- Seconda passata: lo stesso percorso giocando in INGLESE. Il server
-- manda allora i nomi inglesi di stanze, aree e uscite con nome proprio;
-- le stanze (num) sono le stesse. Non devono nascere aree o uscite
-- speciali doppie, e il pacchetto deve passare all'inglese.
local function conta(t) local n = 0 for _ in pairs(t) do n = n + 1 end return n end
local aree_prima, speciali_prima = conta(registro.aree), #registro.speciali
cthulhuEvento("sysDataSendRequest", "language english")
local percorso_en = {"north", "south", "police", "out"}
for i, s in ipairs(stanze) do
  local en = {num = s.num, name = s.name .. " (en)", exits = s.exits, specials = {},
              area = cthulhu.mapper.gemella(s.area) or s.area}
  for nome, dest in pairs(s.specials or {}) do en.specials[nome .. "_en"] = dest end
  cthulhuEvento("sysDataSendRequest", percorso_en[i] or "")
  gmcp.Room = {Info = en}
  cthulhuEvento("gmcp.Room.Info")
end
if conta(registro.aree) ~= aree_prima then
  table.insert(registro.errori, string.format(
    "in inglese le aree sono diventate %d (erano %d): l'area non e' stata rinominata",
    conta(registro.aree), aree_prima))
end
if #registro.speciali ~= speciali_prima then
  table.insert(registro.errori, string.format(
    "in inglese le uscite speciali sono diventate %d (erano %d): doppioni",
    #registro.speciali, speciali_prima))
end
if cthulhu.lingua ~= "en" then
  table.insert(registro.errori, "dopo LANGUAGE ENGLISH il pacchetto non parla inglese")
end
print(string.format("seconda passata in inglese: aree %d, uscite speciali %d, lingua %s",
                    conta(registro.aree), #registro.speciali, tostring(cthulhu.lingua)))

-- Terza passata (DOC-6): un login dentro un interno, poi FUORI verso una
-- stanza nuova, poi un'uscita con nome proprio. Nessuna stanza nuova deve
-- finire sopra un'altra della stessa area.
cthulhuEvento("sysConnectionEvent")
local interno = {num = 9277, name = "Commissariato", area = "Arkham - Edifici",
                 exits = {out = 9147}, specials = {}}
local via = {num = 9147, name = "Viale", area = "Arkham - Edifici",
             exits = {}, specials = {commissariato = 9277, biciclette = 9340}}
local negozio = {num = 9340, name = "Biciclette", area = "Arkham - Edifici",
                 exits = {out = 9147}, specials = {}}
for _, passo in ipairs({{"", interno}, {"fuori", via}, {"biciclette", negozio}}) do
  cthulhuEvento("sysDataSendRequest", passo[1])
  gmcp.Room = {Info = passo[2]}
  cthulhuEvento("gmcp.Room.Info")
end
local occupate = {}
for id, c in pairs(registro.coordinate) do
  local chiave = tostring(registro.area_di[id]) .. ":" .. table.concat(c, ",")
  if occupate[chiave] then
    table.insert(registro.errori, string.format(
      "le stanze %d e %d sono sovrapposte (area %s, coordinate %s)",
      occupate[chiave], id, tostring(registro.area_di[id]), table.concat(c, ",")))
  end
  occupate[chiave] = id
end
print(string.format("terza passata (FUORI da un interno): %d %s, %d %s, %d %s",
  9277, table.concat(registro.coordinate[9277], ","), 9147, table.concat(registro.coordinate[9147], ","),
  9340, table.concat(registro.coordinate[9340], ",")))

-- Quarta passata (DOC-25): il server manda la lingua in Room.Info.
gmcp.Room = {Info = {num = 9147, name = "Viale", area = "Arkham - Edifici", exits = {},
                     specials = {}, lingua = "it"}}
cthulhuEvento("gmcp.Room.Info")
if cthulhu.lingua ~= "it" then
  table.insert(registro.errori, "Room.Info con lingua=it non ha riportato il pacchetto all'italiano")
end
if cthulhu.lingua_da_comando("language ingl") ~= "en" then
  table.insert(registro.errori, "LANGUAGE INGL (accettato dal server) non riconosciuto")
end
print(string.format("quarta passata (lingua da Room.Info): %s", tostring(cthulhu.lingua)))

gmcp.Char = {Vitals = {hp=2, maxhp=53, mana=21, maxmana=21,
                       mv=133, maxmv=133, sanity=90, maxsanity=105}}
cthulhuEvento("gmcp.Char.Vitals")

-- --------------------------------------------------------------- esito
local n_stanze = 0
for _ in pairs(registro.stanze) do n_stanze = n_stanze + 1 end
local n_aree = 0
for _ in pairs(registro.aree) do n_aree = n_aree + 1 end

print("")
print(string.format("stanze create          : %d", n_stanze))
print(string.format("aree create            : %d", n_aree))
print(string.format("uscite cardinali poste : %d", #registro.uscite))
print(string.format("uscite speciali poste  : %d", #registro.speciali))
print(string.format("ultima stanza centrata : %s", tostring(registro.ultima_centrata)))
print(string.format("barre accese all'avvio : %s", tostring(cthulhu.stato.attive)))

print("")
print("uscite cardinali registrate:")
for _, u in ipairs(registro.uscite) do
  print(string.format("   %d -[%s]-> %d", u[1], u[3], u[2]))
end
print("uscite speciali registrate:")
for _, u in ipairs(registro.speciali) do
  print(string.format("   %d -[%s]-> %d", u[1], u[3], u[2]))
end

print("")
if #registro.errori > 0 then
  print("ERRORI:")
  for _, e in ipairs(registro.errori) do print("   " .. e) end
  os.exit(1)
else
  print("nessun errore: tutte le direzioni passate a setExit sono valide")
end
