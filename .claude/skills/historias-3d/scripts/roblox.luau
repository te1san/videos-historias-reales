-- Corre el código de un mundo con el modelo de datos de Roblox y guarda el archivo que se abre en Studio, más las piezas para la vista previa.
-- lune run roblox.luau mundo.lua salida.rbxl piezas.json
local r, fs, luau, net = require("@lune/roblox"), require("@lune/fs"), require("@lune/luau"), require("@lune/serde")
local a = require("@lune/process").args
local juego = r.Instance.new("DataModel")
local ws = juego:GetService("Workspace")
local env = setmetatable({ Instance = r.Instance, CFrame = r.CFrame, Vector3 = r.Vector3, Color3 = r.Color3, Enum = r.Enum, game = juego, workspace = ws }, { __index = getfenv and getfenv() or _G })
for k, v in pairs({ math = math, pairs = pairs, ipairs = ipairs, print = print, setmetatable = setmetatable, pcall = pcall, string = string, table = table, type = type }) do env[k] = v end
luau.load(fs.readFile(a[1]), { debugName = a[1], environment = env })()
local P = {}
for _, p in ipairs(ws:GetDescendants()) do
	if p:IsA("BasePart") and p.ClassName ~= "SpawnLocation" then
		local l, g = p:FindFirstChildOfClass("PointLight"), p
		while g.Parent and g.Parent.ClassName ~= "Model" do g = g.Parent end
		table.insert(P, { c = { p.CFrame:GetComponents() }, t = { p.Size.X, p.Size.Y, p.Size.Z }, k = { p.Color.R, p.Color.G, p.Color.B }, m = p.Material.Name, f = p.ClassName == "WedgePart" and "Cuna" or p.Shape.Name, a = p.Transparency, g = g.Name,
			l = l and { l.Color.R, l.Color.G, l.Color.B, l.Range, l.Brightness } or nil })
	end
end
fs.writeFile(a[2], r.serializePlace(juego))
fs.writeFile(a[3], net.encode("json", P))
print(#P .. " piezas")
