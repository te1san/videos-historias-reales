-- Simula el Play: corre el guion "Movimiento" de un mundo y guarda las piezas ya movidas para la vista previa.
-- lune run roblox_mueve.luau mundo.rbxl movido.rbxl movido.json [segundos]
local r, fs, luau, net = require("@lune/roblox"), require("@lune/fs"), require("@lune/luau"), require("@lune/serde")
local a = require("@lune/process").args
local juego = r.deserializePlace(fs.readFile(a[1]))
local ws = juego:GetService("Workspace")
local M = ws:FindFirstChildOfClass("Model")
local src = M:FindFirstChild("Movimiento").Source
-- lune no trae señales ni WaitForChild: se envuelven
src = src:gsub(":WaitForChild%(", ":FindFirstChild("):gsub("carpeta%.ChildAdded:Connect%(suma%)", "")
local paso, mov
local servicio = { Heartbeat = { Connect = function(_, f) paso = f end } }
luau.load(src, { environment = { script = { Parent = M }, game = { GetService = function() return servicio end }, workspace = { BulkMoveTo = function(_, P, F) mov = { P, F } end }, Enum = { BulkMoveMode = {} }, CFrame = r.CFrame, Vector3 = r.Vector3, math = math, ipairs = ipairs, pairs = pairs, table = table, string = string } })()
local seg, t0, ant, salto = tonumber(a[4] or "20"), os.clock(), {}, 0
for k = 1, 60 * seg do
	paso(1 / 60)
	if k % 6 == 0 then for i, cf in ipairs(mov[2]) do
		if cf.X ~= cf.X then error("posición inválida en " .. mov[1][i]:GetFullName()) end
		if ant[i] then salto = math.max(salto, (cf.Position - ant[i]).Magnitude) end
		ant[i] = cf.Position
	end end
end
for i, p in ipairs(mov[1]) do p.CFrame = mov[2][i] end
print(#mov[1] .. " piezas en movimiento; mayor avance en 0.1 s: " .. salto .. " studs; " .. (os.clock() - t0) / (60 * seg) * 1000 .. " ms por cuadro")
local P = {}
for _, p in ipairs(M:GetDescendants()) do if p:IsA("BasePart") and p.ClassName ~= "SpawnLocation" then
	local l, g = p:FindFirstChildOfClass("PointLight"), p
	while g.Parent and g.Parent.ClassName ~= "Model" do g = g.Parent end
	table.insert(P, { c = { p.CFrame:GetComponents() }, t = { p.Size.X, p.Size.Y, p.Size.Z }, k = { p.Color.R, p.Color.G, p.Color.B }, m = p.Material.Name, f = p.ClassName == "WedgePart" and "Cuna" or p.Shape.Name, a = p.Transparency, g = g.Name, l = l and { l.Color.R, l.Color.G, l.Color.B, l.Range, l.Brightness } or nil })
end end
fs.writeFile(a[2], r.serializePlace(juego))
fs.writeFile(a[3], net.encode("json", P))
