--[[ EL TRIBUNAL DEL TIEMPO · Santi historia 3D
Mundo original: el palacio de Taco, el ajolote abogado que regresa el tiempo.
Roblox Studio: proyecto Baseplate > Command Bar > pegar todo > Enter. Si lo pegas otra vez, reemplaza el anterior. ]]
local V, C, Mat = Vector3.new, CFrame.new, Enum.Material
local function A(x, y, z) return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z)) end
local viejo = workspace:FindFirstChild("TribunalDelTiempo")
if viejo then viejo:Destroy() end
local base = workspace:FindFirstChild("Baseplate")
if base then base:Destroy() end
local M = Instance.new("Model")
M.Name = "TribunalDelTiempo"
local G = M
local function carpeta(n) G = Instance.new("Folder") G.Name = n G.Parent = M end

-- paleta: un solo color (azul índigo), dorado y un toque rosa de Taco
local AZ1, AZ2, AZ3, AZ4 = "#232d78", "#3548ab", "#4c64d2", "#8fa4f5"
local MAR, MAR2, ORO, ORO2 = "#eef0ff", "#c9d0f4", "#f2b632", "#c98412"
local ROSA, ROSA2, LUZ, CIAN = "#ff6fa8", "#ffa9cc", "#ffd889", "#7fe0ff"
local semilla = 7
local function azar(a, b) semilla = (semilla * 16807) % 2147483647 return a + (b - a) * semilla / 2147483647 end

local function P(tam, cf, color, mat, extra)
	local p = Instance.new("Part")
	p.Anchored, p.Size, p.CFrame, p.Color, p.Material = true, tam, cf, Color3.fromHex(color), mat or Mat.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in pairs(extra or {}) do p[k] = v end
	p.Parent = G
	return p
end
local function cil(r, h, cf, color, mat, extra) -- cilindro parado
	local p = P(V(h, r * 2, r * 2), cf * A(0, 0, 90), color, mat, extra)
	p.Shape = Enum.PartType.Cylinder
	return p
end
local function bola(r, cf, color, mat, extra)
	local p = P(V(r * 2, r * 2, r * 2), cf, color, mat, extra)
	p.Shape = Enum.PartType.Ball
	return p
end
local function cuna(tam, cf, color, mat)
	local p = Instance.new("WedgePart")
	p.Anchored, p.Size, p.CFrame, p.Color, p.Material = true, tam, cf, Color3.fromHex(color), mat or Mat.SmoothPlastic
	p.Parent = G
	return p
end
local function oro(tam, cf) return P(tam, cf, ORO, Mat.Metal, { Reflectance = 0.12 }) end
local function luz(p, color, alcance, fuerza)
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness, l.Shadows = Color3.fromHex(color), alcance, fuerza, false
	l.Parent = p
end
-- aro hecho de tramos en el plano XY de cf
local function aro(cf, r, ancho, fondo, n, color, mat, a0, a1)
	a0, a1 = a0 or 0, a1 or 360
	local paso = (a1 - a0) / n
	local largo = 2 * (r + ancho / 2) * math.tan(math.rad(paso / 2)) + 0.05
	for i = 0, n - 1 do
		P(V(largo, ancho, fondo), cf * A(0, 0, a0 + paso * (i + 0.5)) * C(0, r, 0), color, mat)
	end
end

---------------------------------------------------------------- piso
carpeta("Piso")
P(V(124, 2, 216), C(0, -1.4, 0), AZ1, Mat.Marble)
for x = -5, 5 do
	for z = -11, 10 do
		local par = (x + z) % 2 == 0
		P(V(9.1, 0.8, 9.1), C(x * 9.4, -0.4, z * 9.4 + 4), par and AZ3 or AZ2, Mat.Marble, { Reflectance = 0.1 })
	end
end
P(V(15, 0.3, 158), C(0, 0.1, 18), "#8a1f5c", Mat.Fabric)
for _, s in ipairs({ -1, 1 }) do
	oro(V(0.7, 0.4, 158), C(s * 7.3, 0.14, 18))
	P(V(0.35, 0.34, 158), C(s * 6.1, 0.12, 18), ROSA, Mat.Fabric)
end
for i = 0, 12 do -- rombos del tapete
	local z = 92 - i * 12
	if math.abs(z - 20) > 20 then
		P(V(4.2, 0.1, 4.2), C(0, 0.27, z) * A(0, 45, 0), ORO, Mat.Fabric)
		P(V(2.6, 0.1, 2.6), C(0, 0.33, z) * A(0, 45, 0), ROSA, Mat.Fabric)
	end
end
local piso = C(0, 0.4, 20) * A(-90, 0, 0) -- gran reloj del piso
cil(17, 0.5, C(0, 0.2, 20), AZ1, Mat.Marble, { Reflectance = 0.15 })
aro(piso, 16.4, 1.1, 0.4, 48, ORO, Mat.Metal)
aro(piso, 12.4, 0.4, 0.4, 40, ORO, Mat.Metal)
aro(piso, 5, 0.5, 0.4, 24, CIAN, Mat.Neon)
for i = 0, 11 do
	local g = piso * A(0, 0, i * 30)
	P(V(i % 3 == 0 and 1.3 or 0.6, 2.8, 0.4), g * C(0, 14.3, 0), i % 3 == 0 and CIAN or ORO, i % 3 == 0 and Mat.Neon or Mat.Metal)
	P(V(0.3, 6.6, 0.3), g * A(0, 0, 15) * C(0, 8.8, 0), AZ4, Mat.Marble)
end

---------------------------------------------------------------- muros y vitrales
carpeta("Muros")
local COL = { 84, 56, 28, 0, -28, -56 } -- dónde va cada par de columnas
local function ladrillos(cf, ancho, alto, hueco)
	P(V(ancho, alto, 2), cf * C(0, alto / 2, 1.2), AZ1, Mat.Slate)
	local fila = 0
	for y = 2, alto - 2, 4 do
		fila += 1
		local x = -ancho / 2 + (fila % 2 == 0 and 2 or 4.5)
		while x < ancho / 2 do
			if not (hueco and hueco(x, y)) then
				local t = azar(0, 1)
				P(V(8.5, 3.6, 0.9 + azar(0, 0.5)), cf * C(x, y, 0), t < 0.25 and AZ3 or t < 0.8 and AZ2 or "#2e3f99", Mat.Slate)
			end
			x += 9
		end
	end
end
local VENTANA = { 70, 42, 14, -14, -42, -70 }
local function vitral(cf) -- ventana de arco con rombos de colores
	local ancho, alto = 11, 22
	local tonos = { "#3d6bff", "#5fc8ff", ORO, "#8a5cff", "#bfe8ff", ROSA, "#3d6bff", "#5f7dff" }
	P(V(ancho + 1, alto, 0.4), cf * C(0, alto / 2, 0.6), "#10153d")
	local k = 0
	for fy = 0, 13 do
		for fx = 0, 5 do
			local x, y = -ancho / 2 + 0.95 + fx * 1.82, 1 + fy * 1.82
			local tope = alto - 3 + math.sqrt(math.max(0, (ancho / 2) ^ 2 - x * x))
			if y < tope then
				k += 1
				local dist = math.abs(fx - 2.5) + math.abs(fy - 7)
				P(V(1.22, 1.22, 0.35), cf * C(x, y, 0.2) * A(0, 0, 45), tonos[(math.floor(dist) + (fy % 3 == 0 and 1 or 0)) % #tonos + 1], Mat.Neon, { Transparency = 0.12 })
			end
		end
	end
	for fy = 0, 12 do -- vidrios azules entre los rombos
		for fx = 0, 4 do
			local x, y = -ancho / 2 + 1.86 + fx * 1.82, 1.91 + fy * 1.82
			if y < alto - 3.6 + math.sqrt(math.max(0, (ancho / 2) ^ 2 - x * x)) then
				P(V(1.1, 1.1, 0.3), cf * C(x, y, 0.25) * A(0, 0, 45), (fx + fy) % 3 == 0 and "#5a3fd0" or "#2448c8", Mat.Neon)
			end
		end
	end
	for _, s in ipairs({ -1, 1 }) do
		P(V(1.5, alto - 3, 2), cf * C(s * (ancho / 2 + 0.9), (alto - 3) / 2, 0), MAR, Mat.Marble)
		oro(V(2.4, 1, 2.6), cf * C(s * (ancho / 2 + 0.9), alto - 3, 0))
	end
	aro(cf * C(0, alto - 3, 0), ancho / 2 + 0.9, 1.5, 2, 14, MAR, Mat.Marble, -90, 90)
	aro(cf * C(0, alto - 3, -0.3), ancho / 2 + 1.9, 0.5, 2, 14, ORO, Mat.Metal, -90, 90)
	P(V(ancho + 5, 1.6, 3.4), cf * C(0, -0.6, -0.4), MAR, Mat.Marble)
	oro(V(ancho + 5.4, 0.5, 3.8), cf * C(0, 0.4, -0.4))
	local foco = P(V(1, 1, 1), cf * C(0, 11, -5), CIAN, nil, { Transparency = 1, CanCollide = false })
	luz(foco, "#8fb4ff", 30, 1.6)
end
for _, s in ipairs({ -1, 1 }) do
	local muro = C(s * 54, 0, 0) * A(0, s * 90, 0) -- el frente mira al centro
	ladrillos(muro, 200, 56, function(x, y)
		for _, z in ipairs(VENTANA) do
			if math.abs(x - z * s) < 10.3 and y > 12 and y < 39 then return true end
		end
	end)
	for _, z in ipairs(VENTANA) do vitral(muro * C(z * s, 13, -0.2)) end
	P(V(200, 5, 3), muro * C(0, 2.5, -1), MAR2, Mat.Marble)
	oro(V(200, 0.7, 3.6), muro * C(0, 5.3, -1))
	P(V(200, 3, 4), muro * C(0, 55, -1.4), MAR, Mat.Marble)
	oro(V(200, 0.8, 4.6), muro * C(0, 53.2, -1.4))
end
ladrillos(C(0, 0, -102) * A(0, 180, 0), 110, 84)
ladrillos(C(0, 0, 102), 110, 84, function(x, y) return math.abs(x) < 15 and y < 34 end)
P(V(26, 34, 0.8), C(0, 17, 101.5), "#5b2b16", Mat.Wood) -- portón
for _, s in ipairs({ -1, 1 }) do
	for y = 4, 30, 6.5 do oro(V(12, 0.8, 0.6), C(s * 6.4, y, 100.9)) end
	bola(1, C(s * 1.8, 15, 100.4), ORO, Mat.Metal)
	P(V(2.4, 34, 3), C(s * 14.2, 17, 101), MAR, Mat.Marble)
end
oro(V(31, 2, 3.4), C(0, 34.6, 101))

---------------------------------------------------------------- columnas, arcos y velas
carpeta("Columnas")
local function vela(cf, h)
	cil(0.42, h, cf * C(0, h / 2, 0), "#fff6e2")
	bola(0.3, cf * C(0, h + 0.35, 0), "#ffb13a", Mat.Neon)
	P(V(0.24, 0.9, 0.24), cf * C(0, h + 0.75, 0) * A(0, 45, 0), "#ffe9a0", Mat.Neon)
end
local function velas(cf, n, alcance)
	cil(1.9, 0.3, cf * C(0, 0.15, 0), ORO2, Mat.Metal)
	for i = 1, n do
		local a = i * 2.4
		vela(cf * C(math.cos(a) * 0.38 * math.sqrt(i) * 1.15, 0.3, math.sin(a) * 0.38 * math.sqrt(i) * 1.15), 3.8 - i * 0.38)
	end
	local f = P(V(0.2, 0.2, 0.2), cf * C(0, 4.6, 0), LUZ, nil, { Transparency = 1, CanCollide = false })
	luz(f, "#ffb25a", alcance or 15, 1.5)
end
local function columna(x, z)
	local c = C(x, 0, z)
	P(V(9, 1.6, 9), c * C(0, 0.8, 0), MAR2, Mat.Marble)
	oro(V(8.4, 0.5, 8.4), c * C(0, 1.85, 0))
	P(V(7.6, 4.6, 7.6), c * C(0, 4.3, 0), MAR, Mat.Marble)
	for i = 0, 3 do -- placa azul con rombo en cada cara
		local f = c * A(0, i * 90, 0)
		P(V(5, 3, 0.3), f * C(0, 4.3, -3.85), AZ2, Mat.Marble)
		oro(V(1.5, 1.5, 0.3), f * C(0, 4.3, -4) * A(0, 0, 45))
	end
	oro(V(8.3, 0.6, 8.3), c * C(0, 6.8, 0))
	cil(3.3, 1, c * C(0, 7.5, 0), MAR, Mat.Marble)
	cil(2.5, 25, c * C(0, 20, 0), MAR2, Mat.Marble)
	for i = 0, 11 do cil(0.52, 23, c * A(0, i * 30, 0) * C(0, 20, 2.45), MAR, Mat.Marble) end
	for _, y in ipairs({ 8.6, 20, 31.4 }) do cil(3.15, 0.7, c * C(0, y, 0), ORO, Mat.Metal, { Reflectance = 0.12 }) end
	cil(3.4, 1.2, c * C(0, 32.6, 0), MAR, Mat.Marble)
	for i = 0, 7 do -- hojas doradas del capitel
		local f = c * A(0, i * 45, 0)
		P(V(1.3, 3, 0.5), f * C(0, 34.2, -3.3) * A(20, 0, 0), ORO, Mat.Metal)
		bola(0.5, f * C(0, 35.5, -4), ORO, Mat.Metal)
	end
	P(V(7.6, 1.6, 7.6), c * C(0, 36.4, 0), MAR, Mat.Marble)
	oro(V(8.4, 0.7, 8.4), c * C(0, 37.5, 0))
	P(V(5.4, 15, 5.4), c * C(0, 45, 0), MAR2, Mat.Marble)
end
local function pendon(cf) -- estandarte con reloj y punta en V
	P(V(8.4, 0.5, 0.5), cf, ORO, Mat.Metal)
	for _, s in ipairs({ -1, 1 }) do bola(0.5, cf * C(s * 4.4, 0, 0), ORO, Mat.Metal) end
	P(V(7, 14, 0.25), cf * C(0, -7.2, 0), "#3a2a9c", Mat.Fabric)
	for _, s in ipairs({ -1, 1 }) do
		cuna(V(0.25, 3.5, 3.5), cf * C(s * 1.75, -15.95, 0) * A(0, s * 90, 0) * A(180, 0, 0), "#3a2a9c", Mat.Fabric)
		P(V(0.4, 14, 0.35), cf * C(s * 3.4, -7.2, 0), ORO, Mat.Fabric)
	end
	aro(cf * C(0, -6.6, -0.25), 2.1, 0.45, 0.3, 20, ORO, Mat.Metal)
	P(V(0.4, 1.7, 0.3), cf * C(0, -5.9, -0.3), LUZ, Mat.Neon)
	P(V(0.4, 1.3, 0.3), cf * C(-0.45, -6.9, -0.3) * A(0, 0, -60), LUZ, Mat.Neon)
	oro(V(1, 1, 0.3), cf * C(0, -11.4, -0.15) * A(0, 0, 45))
end
for _, s in ipairs({ -1, 1 }) do
	for i, z in ipairs(COL) do
		columna(s * 32, z)
		velas(C(s * 26, 0, z + 3), 7)
		velas(C(s * 27.4, 0, z - 3.4), 4, 9)
		if i < #COL then
			local m = C(s * 32, 38, z - 14) * A(0, 90, 0)
			aro(m, 11.6, 2.6, 5, 14, MAR, Mat.Marble, -90, 90)
			aro(m, 9.9, 0.8, 5.6, 14, ORO, Mat.Metal, -90, 90)
			P(V(2.6, 4, 6.4), m * C(0, 11.6, 0), ORO, Mat.Metal)
			pendon(C(s * 29.4, 47.5, z - 14) * A(0, s * 90, 0))
		end
	end
	P(V(6.4, 4, 200), C(s * 32, 54, 0), MAR, Mat.Marble)
	oro(V(7.2, 0.8, 200), C(s * 32, 51.8, 0))
	oro(V(7.2, 0.8, 200), C(s * 32, 56.2, 0))
	for z = -96, 96, 6 do P(V(0.6, 2, 2), C(s * 28.7, 54, z) * A(45, 0, 0), z % 12 == 0 and CIAN or ORO, z % 12 == 0 and Mat.Neon or Mat.Metal) end
	P(V(24, 1, 200), C(s * 44, 57, 0), AZ1, Mat.Slate)
end

---------------------------------------------------------------- techo con estrellas
carpeta("Techo")
local N = 14
for i = 0, N - 1 do
	local a = math.rad(180 / N * (i + 0.5))
	local x, y = math.cos(a) * 33, 56 + math.sin(a) * 26
	local tx, ty = -math.sin(a) * 33, math.cos(a) * 26
	local giro = math.deg(math.atan2(ty, tx))
	local largo = math.sqrt(tx * tx + ty * ty) * math.pi / N + 0.6
	P(V(largo, 1, 204), C(x, y, 0) * A(0, 0, giro), i % 2 == 0 and "#1a1f5e" or "#212a78", Mat.Slate)
	for _, z in ipairs(COL) do
		P(V(largo, 2.4, 3.4), C(x * 0.965, 56 + math.sin(a) * 25, z) * A(0, 0, giro), MAR, Mat.Marble)
		P(V(largo, 0.7, 4), C(x * 0.925, 56 + math.sin(a) * 24, z) * A(0, 0, giro), ORO, Mat.Metal)
	end
	for _ = 1, 11 do
		local r = azar(0.18, 0.5)
		P(V(r, r, r), C(x * 0.95, 56 + math.sin(a) * 24.8, azar(-96, 96)) * A(45, 45, 0), azar(0, 1) < 0.3 and LUZ or "#cfe0ff", Mat.Neon)
	end
end
for i = 1, 34 do -- faroles que flotan
	local x, y, z = azar(-22, 22), azar(36, 66), azar(-66, 90)
	local e = azar(0.7, 1.25)
	local c = C(x, y, z) * A(0, azar(0, 90), 0)
	P(V(2 * e, 2.5 * e, 2 * e), c, "#ffc56b", Mat.Neon, { Transparency = 0.05 })
	oro(V(2.4 * e, 0.3 * e, 2.4 * e), c * C(0, 1.35 * e, 0))
	oro(V(2.4 * e, 0.3 * e, 2.4 * e), c * C(0, -1.35 * e, 0))
	bola(0.3 * e, c * C(0, 1.8 * e, 0), ORO, Mat.Metal)
	for _, px in ipairs({ -1, 1 }) do for _, pz in ipairs({ -1, 1 }) do P(V(0.25 * e, 2.6 * e, 0.25 * e), c * C(px * 1.02 * e, 0, pz * 1.02 * e), ORO, Mat.Metal) end end
	if i % 5 == 0 then luz(P(V(0.2, 0.2, 0.2), c, LUZ, nil, { Transparency = 1, CanCollide = false }), "#ffbf6a", 26, 1.2) end
end

---------------------------------------------------------------- escalinata y trono de Taco
carpeta("Trono")
for i = 0, 6 do
	local y, z = 0.7 + i * 1.4, -60 - i * 2.6
	local ancho = 50 - i * 1.6
	P(V(ancho, 1.4, 46), C(0, y, z - 23), i % 2 == 0 and MAR or MAR2, Mat.Marble)
	oro(V(ancho + 0.3, 0.3, 0.5), C(0, y + 0.6, z))
	P(V(14, 0.14, 2.7), C(0, y + 0.76, z - 1.3), "#8a1f5c", Mat.Fabric)
	P(V(14, 1.4, 0.14), C(0, y, z + 0.1), "#a32a70", Mat.Fabric)
end
local T = C(0, 9.8, -89)
P(V(20, 1.2, 14), T * C(0, 0.6, 0), AZ2, Mat.Marble)
oro(V(20.6, 0.4, 14.6), T * C(0, 1.3, 0))
P(V(10, 3, 8), T * C(0, 3, 0), MAR, Mat.Marble)
P(V(8, 1.3, 7), T * C(0, 5, 0.6), ROSA, Mat.Fabric)
P(V(10, 15, 1.8), T * C(0, 10.5, -3.6), AZ2, Mat.Marble)
P(V(7.4, 11.5, 0.6), T * C(0, 10.3, -2.5), ROSA, Mat.Fabric)
for fx = -1, 1 do for fy = 0, 2 do bola(0.3, T * C(fx * 2.3, 7.3 + fy * 3, -2.1), ORO, Mat.Metal) end end
for _, s in ipairs({ -1, 1 }) do
	oro(V(1, 15.6, 2.3), T * C(s * 5.2, 10.4, -3.6))
	P(V(2, 3.6, 8), T * C(s * 5, 5.4, 0.2), MAR, Mat.Marble)
	oro(V(2.6, 0.9, 8.6), T * C(s * 5, 7.4, 0.2))
	bola(1.1, T * C(s * 5, 8.2, 3.8), ORO, Mat.Metal)
	for i, a in ipairs({ 28, 62, 96 }) do -- las branquias de Taco salen del respaldo
		local r = T * C(s * 5.2, 16.6 - i * 2.4, -3.6) * A(0, 0, -s * a)
		P(V(2.3, 6.4, 0.9), r * C(0, 3.6, 0), ROSA, Mat.SmoothPlastic)
		P(V(1.5, 2.6, 0.8), r * C(0, 7.8, 0), ROSA2, Mat.SmoothPlastic)
		P(V(0.5, 7.4, 1.1), r * C(0, 4, 0), ORO, Mat.Metal)
		for k = 0, 3 do for _, q in ipairs({ -1, 1 }) do P(V(1.7, 0.5, 0.6), r * C(q * 1.5, 1.8 + k * 1.6, 0) * A(0, 0, q * 32), ROSA2) end end
	end
	velas(T * C(s * 13, 0, 3), 7, 20)
end
for i = -2, 2 do -- corona del respaldo
	local h = 3.4 - math.abs(i) * 0.8
	P(V(1.3, h, 1.3), T * C(i * 2.1, 18 + h / 2, -3.6), ORO, Mat.Metal)
	bola(0.55, T * C(i * 2.1, 18.5 + h, -3.6), i == 0 and ROSA or CIAN, Mat.Neon)
end

---------------------------------------------------------------- gran reloj
carpeta("Reloj")
local R = C(0, 48, -98.6)
cil(18.5, 1.4, R * C(0, 0, -0.6) * A(90, 0, 0), AZ1, Mat.Marble)
cil(15.2, 0.6, R * C(0, 0, 0.4) * A(90, 0, 0), "#ffdf9a", Mat.Neon, { Transparency = 0.25 })
aro(R * C(0, 0, 0.6), 18, 2.6, 2.4, 60, ORO, Mat.Metal)
aro(R * C(0, 0, 1.2), 15.8, 0.6, 1.6, 60, ORO2, Mat.Metal)
aro(R * C(0, 0, 0.9), 9.4, 0.6, 0.6, 40, ORO2, Mat.Metal)
aro(R * C(0, 0, 0.6), 20.4, 0.8, 1.6, 60, MAR, Mat.Marble)
for i = 0, 59 do
	local g = R * A(0, 0, i * 6)
	P(V(i % 5 == 0 and 0.9 or 0.3, i % 5 == 0 and 3.6 or 1.2, 0.6), g * C(0, i % 5 == 0 and 12.8 or 14.5, 1), "#3a1c66", Mat.SmoothPlastic)
	if i % 5 == 0 then
		P(V(2, 2, 1.2), g * C(0, 18, 1.8) * A(0, 0, 45), i % 15 == 0 and ROSA or CIAN, Mat.Neon)
		P(V(0.35, 5.2, 0.5), g * A(0, 0, 15) * C(0, 6.4, 0.8), ORO2, Mat.Metal)
	end
end
local function manecilla(a, largo, ancho)
	local g = R * A(0, 0, a)
	P(V(ancho, largo, 0.5), g * C(0, largo / 2 - 1.6, 2), "#3a1c66", Mat.Metal)
	P(V(ancho * 2.2, ancho * 2.2, 0.6), g * C(0, largo - 1.6, 2) * A(0, 0, 45), "#3a1c66", Mat.Metal)
	aro(g * C(0, largo * 0.62, 2), ancho * 1.5, ancho * 0.5, 0.7, 14, "#3a1c66", Mat.Metal)
end
manecilla(-35, 13, 0.8)
manecilla(55, 9, 1.1)
cil(1.6, 1.4, R * C(0, 0, 2.2) * A(90, 0, 0), ORO, Mat.Metal)
bola(0.9, R * C(0, 0, 3), ROSA, Mat.Neon)
luz(P(V(1, 1, 1), R * C(0, 0, 9), LUZ, nil, { Transparency = 1, CanCollide = false }), "#ffd48a", 60, 3)
local function engrane(cf, r, n, color)
	aro(cf, r, r * 0.34, 1.2, 28, color, Mat.Metal)
	for i = 0, n - 1 do P(V(r * 0.26, r * 0.3, 1.2), cf * A(0, 0, i * 360 / n) * C(0, r * 1.27, 0), color, Mat.Metal) end
	for i = 0, 2 do P(V(r * 0.2, r * 1.8, 0.8), cf * A(0, 0, i * 60), color, Mat.Metal) end
	cil(r * 0.28, 1.6, cf * A(90, 0, 0), ORO, Mat.Metal)
end
for _, s in ipairs({ -1, 1 }) do
	engrane(R * C(s * 27.5, 7.5, 0), 6.6, 14, ORO2)
	engrane(R * C(s * 24.6, -9, 0.6), 4.6, 11, ORO)
	engrane(R * C(s * 34, -6, 0), 4.8, 12, "#a8b4f0")
	engrane(R * C(s * 20.5, 20.5, 0.4), 4.4, 11, ORO)
end
for i = 0, 15 do -- rayos de luz dorados detrás del reloj
	P(V(0.9, i % 2 == 0 and 11 or 7, 0.5), R * A(0, 0, i * 22.5 + 11) * C(0, i % 2 == 0 and 27 or 25, -0.9), ORO, Mat.Metal)
end

---------------------------------------------------------------- guardianes ajolote, braseros y cristales
carpeta("Guardianes")
local function guardian(s)
	local c = C(s * 21.5, 0, -50) * A(0, s * 14, 0) -- mira hacia la entrada
	P(V(13, 2, 13), c * C(0, 1, 0), MAR2, Mat.Marble)
	oro(V(12, 0.6, 12), c * C(0, 2.3, 0))
	P(V(10.4, 5, 10.4), c * C(0, 5, 0), AZ2, Mat.Marble)
	oro(V(11.4, 0.7, 11.4), c * C(0, 7.8, 0))
	P(V(3, 3, 0.4), c * C(0, 5, 5.3) * A(0, 0, 45), ORO, Mat.Metal)
	local y = 8.1
	for _, q in ipairs({ -1, 1 }) do P(V(2.3, 3.6, 2.6), c * C(q * 1.4, y + 1.8, 0), MAR2, Mat.Marble) end
	P(V(5.6, 6, 3.4), c * C(0, y + 6.4, 0), MAR, Mat.Marble)
	P(V(1, 4.4, 0.4), c * C(0, y + 6.6, 1.8), ORO, Mat.Metal) -- corbata
	P(V(1.6, 1.6, 0.4), c * C(0, y + 4.4, 1.85) * A(0, 0, 45), ORO, Mat.Metal)
	P(V(10, 6.8, 6.6), c * C(0, y + 12.8, 0.2), MAR, Mat.Marble)
	P(V(8.4, 7.6, 6), c * C(0, y + 12.8, 0.2), MAR, Mat.Marble)
	P(V(10.6, 5.4, 5.8), c * C(0, y + 12.8, 0.2), MAR, Mat.Marble)
	for _, q in ipairs({ -1, 1 }) do
		P(V(1.5, 1.9, 0.3), c * C(q * 2.5, y + 13.1, 3.6), CIAN, Mat.Neon)
		P(V(2.5, 0.5, 0.4), c * C(q * 2.5, y + 14.8, 3.65) * A(0, 0, q * 14), AZ2, Mat.Marble)
		for i, a in ipairs({ 40, 76, 112 }) do
			local r = c * C(q * 4.8, y + 15.8 - i * 1.5, -0.6) * A(0, 0, -q * a)
			P(V(1.6, 5, 0.8), r * C(0, 2.8, 0), ROSA, Mat.Glass, { Transparency = 0.1 })
			P(V(0.45, 6.2, 1), r * C(0, 3.2, 0), ROSA2, Mat.Neon)
			for k = 0, 2 do for _, h in ipairs({ -1, 1 }) do P(V(1.3, 0.4, 0.5), r * C(h * 1, 1.6 + k * 1.5, 0) * A(0, 0, h * 32), ROSA2) end end
		end
	end
	P(V(1.9, 0.35, 0.3), c * C(0, y + 11, 3.6), AZ2, Mat.Marble)
	-- brazo que sostiene un mazo de juez
	P(V(2, 5.4, 2.2), c * C(-s * 3.9, y + 6.8, 0) * A(0, 0, -s * 8), MAR2, Mat.Marble)
	P(V(4.4, 2.2, 2.4), c * C(s * 4.9, y + 5.6, 1.4), MAR2, Mat.Marble)
	cil(0.5, 11, c * C(s * 6.3, y + 4.6, 4), ORO2, Mat.Metal)
	cil(1.9, 5.4, c * C(s * 6.3, y + 10.4, 4) * A(90, 0, 0), ORO, Mat.Metal, { Reflectance = 0.15 })
	for _, q in ipairs({ -1, 1 }) do cil(2.2, 0.7, c * C(s * 6.3, y + 10.4, 4 + q * 2.4) * A(90, 0, 0), ORO2, Mat.Metal) end
	luz(P(V(0.2, 0.2, 0.2), c * C(0, y + 13, 8), ROSA, nil, { Transparency = 1, CanCollide = false }), "#ffc0dd", 24, 1.3)
end
guardian(-1)
guardian(1)
local function brasero(cf)
	cil(2.4, 0.8, cf * C(0, 0.4, 0), ORO2, Mat.Metal)
	cil(0.7, 5, cf * C(0, 3, 0), ORO, Mat.Metal)
	bola(1.1, cf * C(0, 3.2, 0), ORO, Mat.Metal)
	for i, r in ipairs({ 1.5, 2.4, 3.1 }) do cil(r, 0.7, cf * C(0, 5 + i * 0.65, 0), i == 3 and ORO or ORO2, Mat.Metal) end
	local llama
	for i, q in ipairs({ { 0, 0, 1.15, 7.5 }, { 1.5, 0.4, 0.66, 4.2 }, { -1.4, 0.6, 0.72, 4.8 }, { 0.4, -1.4, 0.62, 3.9 }, { -0.5, 1.4, 0.6, 3.4 } }) do
		for k = 0, 5 do
			local u = k / 5
			local e = q[3] * (0.9 + 0.9 * u) * (1 - u) * 1.35 + 0.16
			local p = P(V(e, e * 1.7, e), cf * C(q[1] * (1 + 0.25 * math.sin(k * 1.3 + i)), 7.2 + q[4] * u, q[2]) * A(0, 45 + k * 14, 0) * A(8 * math.sin(k + i), 0, 8 * math.cos(k * 1.4 + i)), u < 0.25 and "#b9f0ff" or u < 0.65 and "#3fb2ff" or "#2f6dff", Mat.Neon, { Transparency = 0.05 })
			llama = llama or p
		end
	end
	local f = Instance.new("Fire")
	f.Color, f.SecondaryColor, f.Size, f.Heat = Color3.fromHex("#6fc8ff"), Color3.fromHex("#7a5cff"), 7, 10
	f.Parent = llama
	luz(llama, "#6fb8ff", 26, 2.4)
end
for _, z in ipairs({ 42, -2, -36 }) do for _, s in ipairs({ -1, 1 }) do brasero(C(s * 17, 0, z)) end end
local function cristal(cf, e)
	for i = 1, 6 do
		local h = azar(3, 8) * e
		local g = cf * A(0, i * 60 + azar(0, 30), 0) * A(azar(8, 30), 0, 0)
		local color = i % 3 == 0 and ROSA or i % 2 == 0 and CIAN or "#8f8cff"
		P(V(1.2 * e, h, 1.2 * e), g * C(0, h / 2, 0) * A(0, 45, 0), color, Mat.Glass, { Transparency = 0.15 })
		P(V(0.5 * e, h * 0.92, 0.5 * e), g * C(0, h / 2, 0) * A(0, 45, 0), "#e4f4ff", Mat.Neon)
	end
end
for _, s in ipairs({ -1, 1 }) do
	for _, z in ipairs({ 72, 44, 15, -13, -42 }) do cristal(C(s * 47, 0, z), azar(0.9, 1.4)) end
end

---------------------------------------------------------------- luz de película
local L = game:GetService("Lighting")
for _, n in ipairs({ "S3D_Aire", "S3D_Brillo", "S3D_Color", "S3D_Lente" }) do
	local e = L:FindFirstChild(n)
	if e then e:Destroy() end
end
L.ClockTime, L.Brightness, L.ExposureCompensation = 0.5, 1.5, 0.35
L.Ambient, L.OutdoorAmbient = Color3.fromHex("#7480cc"), Color3.fromHex("#5a66b8")
L.EnvironmentDiffuseScale, L.EnvironmentSpecularScale, L.GlobalShadows = 0.6, 1, true
local function efecto(clase, nombre, datos)
	local e = Instance.new(clase)
	e.Name = nombre
	for k, v in pairs(datos) do e[k] = v end
	e.Parent = L
end
efecto("Atmosphere", "S3D_Aire", { Density = 0.22, Offset = 0, Color = Color3.fromHex("#8ea2ff"), Decay = Color3.fromHex("#4a3aa0"), Glare = 0, Haze = 1.2 })
efecto("BloomEffect", "S3D_Brillo", { Intensity = 0.7, Size = 30, Threshold = 1.1 })
efecto("ColorCorrectionEffect", "S3D_Color", { Brightness = 0.02, Contrast = 0.14, Saturation = 0.18, TintColor = Color3.fromHex("#f4f2ff") })
efecto("DepthOfFieldEffect", "S3D_Lente", { FarIntensity = 0.12, FocusDistance = 60, InFocusRadius = 70, NearIntensity = 0 })

local inicio = Instance.new("SpawnLocation") -- donde apareces
inicio.Anchored, inicio.Size, inicio.CFrame, inicio.Transparency, inicio.CanCollide = true, V(8, 0.4, 8), C(0, 0.3, 82), 1, false
inicio.Parent = M
M.Parent = workspace
print("Listo: El Tribunal del Tiempo")
