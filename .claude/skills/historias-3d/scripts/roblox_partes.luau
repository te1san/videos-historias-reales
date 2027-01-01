-- Saca un mundo de Roblox con sus partes movibles separadas, para el motor de movimiento (carpeta vivo/).
-- lune run roblox_partes.luau mundo.rbxl partes.json
local r, fs, net = require("@lune/roblox"), require("@lune/fs"), require("@lune/serde")
local a = require("@lune/process").args
local M = r.deserializePlace(fs.readFile(a[1])):GetService("Workspace"):FindFirstChildOfClass("Model")
local P, A = {}, {}
local function ruta(p) local t = {} while p.Parent and p ~= M do table.insert(t, 1, p.Name) p = p.Parent end return t end
for _, p in ipairs(M:GetDescendants()) do
	if p:IsA("Folder") then
		local d = {}
		for k, v in pairs(p:GetAttributes()) do d[k] = typeof(v) == "Vector3" and { v.X, v.Y, v.Z } or type(v) == "userdata" and { v.X, v.Y, v.Z } or v end
		if next(d) then A[table.concat(ruta(p), "/")] = d end
	elseif p:IsA("BasePart") and p.ClassName ~= "SpawnLocation" then
		local l, t = p:FindFirstChildOfClass("PointLight"), ruta(p)
		table.insert(P, { c = { p.CFrame:GetComponents() }, t = { p.Size.X, p.Size.Y, p.Size.Z }, k = { p.Color.R, p.Color.G, p.Color.B }, m = p.Material.Name, f = p.ClassName == "WedgePart" and "Cuna" or p.Shape.Name, a = p.Transparency, n = p.Name,
			g = #t > 2 and t[1] .. "/" .. t[2] or t[1], l = l and { l.Color.R, l.Color.G, l.Color.B, l.Range, l.Brightness } or nil })
	end
end
fs.writeFile(a[2], net.encode("json", { piezas = P, datos = A }))
print(#P .. " piezas")
