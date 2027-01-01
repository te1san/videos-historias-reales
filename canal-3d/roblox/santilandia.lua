--[[ SANTILANDIA · Santi historia 3D
Mundo original: un parque de diversiones de noche. Al dar Play se mueven la rueda, el carrusel, la montaña rusa, la torre y los globos.
Roblox Studio: proyecto Baseplate > Command Bar > pegar todo > Enter. Si lo pegas otra vez, reemplaza el anterior. ]]
local V, C, Mat = Vector3.new, CFrame.new, Enum.Material
local function A(x, y, z) return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z)) end
local viejo = workspace:FindFirstChild("Santilandia")
if viejo then viejo:Destroy() end
local base = workspace:FindFirstChild("Baseplate")
if base then base:Destroy() end
local M = Instance.new("Model")
M.Name = "Santilandia"
local G = M
local function carpeta(n, padre)
	G = Instance.new("Folder")
	G.Name = n
	G.Parent = padre or M
	return G
end

-- paleta: una familia (morado a magenta), dorado y cian de acento
local MO1, MO2, MO3, MO4 = "#2c1760", "#48259a", "#6b3bd0", "#a884ff"
local MAG, MAG2, CREMA, ORO, ORO2 = "#e8288a", "#ff6fb8", "#fff1dc", "#ffbe2e", "#c98412"
local LUZ, CIAN, ROSA, ROSA2, NEGRO = "#ffdf8a", "#4fe6ff", "#ff7db2", "#ffb9d6", "#24103f"
local semilla = 11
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
local function oro(tam, cf) return P(tam, cf, ORO, Mat.Metal, { Reflectance = 0.12 }) end
local function foco(r, cf, color) return bola(r, cf, color or LUZ, Mat.Neon) end
local function luz(p, color, alcance, fuerza)
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness, l.Shadows = Color3.fromHex(color), alcance, fuerza, false
	l.Parent = p
end
local function lampara(cf, color, alcance, fuerza)
	luz(P(V(0.2, 0.2, 0.2), cf, color, nil, { Transparency = 1, CanCollide = false }), color, alcance, fuerza)
end
local function barra(a, b, r, color, mat) -- cilindro entre dos puntos
	local d = b - a
	local eje = d.Unit
	local lado = math.abs(eje.Y) > 0.99 and V(1, 0, 0) or eje:Cross(V(0, 1, 0)).Unit
	local p = P(V(d.Magnitude, r * 2, r * 2), CFrame.fromMatrix((a + b) / 2, eje, lado, eje:Cross(lado)), color, mat)
	p.Shape = Enum.PartType.Cylinder
	return p
end
-- aro hecho de tramos en el plano XY de cf
local function aro(cf, r, ancho, fondo, n, color, mat, a0, a1)
	a0, a1 = a0 or 0, a1 or 360
	local paso = (a1 - a0) / n
	local largo = 2 * (r + ancho / 2) * math.tan(math.rad(paso / 2)) + 0.05
	for i = 0, n - 1 do
		P(V(largo, ancho, fondo), cf * A(0, 0, a0 + paso * (i + 0.5)) * C(0, r, 0), type(color) == "table" and color[i % #color + 1] or color, mat)
	end
end
-- triángulo con dos cuñas: sirve para techos de carpa
local function tri(a, b, c, color, mat, grosor)
	local ab, ac, bc = (b - a).Magnitude, (c - a).Magnitude, (c - b).Magnitude
	if ab >= ac and ab >= bc then a, c = c, a elseif ac >= bc and ac >= ab then a, b = b, a end
	local z = (c - b).Unit -- el lado más largo queda en b-c y la altura sale de a
	local pie = b + z * (a - b):Dot(z)
	local alto = (a - pie).Magnitude
	if alto < 0.05 then return end
	local y = (a - pie).Unit
	local x = y:Cross(z)
	for i, q in ipairs({ b, c }) do
		local largo = (q - pie).Magnitude
		if largo > 0.05 then
			local p = Instance.new("WedgePart")
			p.Anchored, p.Size, p.Color, p.Material = true, V(grosor or 0.3, alto, largo), Color3.fromHex(color), mat or Mat.SmoothPlastic
			p.CFrame = i == 1 and CFrame.fromMatrix((a + q) / 2, x, y, z) or CFrame.fromMatrix((a + q) / 2, -x, y, -z)
			p.Parent = G
		end
	end
end
-- techo de carpa a rayas: perfil = { {radio, altura}, ... } de afuera hacia la punta
local function carpa(cf, perfil, n, c1, c2, mat)
	for i = 0, n - 1 do
		local color = i % 2 == 0 and c1 or c2
		local function pt(j, k)
			local q, t = perfil[j], math.rad((i + k) * 360 / n)
			return (cf * C(math.sin(t) * q[1], q[2], math.cos(t) * q[1])).Position
		end
		for j = 1, #perfil - 1 do
			if perfil[j + 1][1] < 0.05 then
				tri(pt(j, 0), pt(j, 1), pt(j + 1, 0), color, mat)
			else
				tri(pt(j, 0), pt(j, 1), pt(j + 1, 1), color, mat)
				tri(pt(j, 0), pt(j + 1, 1), pt(j + 1, 0), color, mat)
			end
		end
	end
end
local function fleco(cf, r, n, alto, c1, c2, focos) -- holanes del borde
	local w = 2 * r * math.tan(math.pi / n)
	for i = 0, n - 1 do
		local g = cf * A(0, (i + 0.5) * 360 / n, 0) * C(0, 0, r * math.cos(math.pi / n))
		local color = i % 2 == 0 and c1 or c2
		P(V(w, alto, 0.35), g * C(0, -alto / 2, 0), color)
		cil(w / 2, 0.3, g * C(0, -alto, 0) * A(90, 0, 0), color)
		oro(V(w + 0.1, 0.5, 0.7), g)
		if focos then foco(focos, g * C(0, 0, 0.5), i % 2 == 0 and LUZ or CIAN) end
	end
end
local function tambor(cf, r, h, n, c1, c2, mat) -- torre redonda a rayas
	for i = 0, n - 1 do
		P(V(2 * r * math.tan(math.pi / n) + 0.05, h, 0.8), cf * A(0, (i + 0.5) * 360 / n, 0) * C(0, h / 2, r - 0.4), i % 2 == 0 and c1 or c2, mat)
	end
end
local function estrella(cf, r, color, mat, fondo) -- cinco puntas, plana en XY
	local function pt(a, d) return (cf * A(0, 0, a) * C(0, d, 0)).Position end
	for i = 0, 4 do tri(pt(i * 72, r), pt(i * 72 + 36, r * 0.46), pt(i * 72 - 36, r * 0.46), color, mat or Mat.Neon, fondo or 0.5) end
	cil(r * 0.4, (fondo or 0.5) * 0.96, cf * A(90, 0, 0), color, mat or Mat.Neon)
end
-- letras de focos
local LETRA = { A = "01110100011000111111100011000110001", C = "01111100001000010000100001000001111", D = "11110100011000110001100011000111110", E = "11111100001000011110100001000011111", I = "11111001000010000100001000010011111",
	L = "10000100001000010000100001000011111", M = "10001110111010110101100011000110001", N = "10001110011010110011100011000110001", O = "01110100011000110001100011000101110", P = "11110100011000111110100001000010000",
	R = "11110100011000111110101001001010001", S = "01111100001000001110000010000111110", T = "11111001000010000100001000010000100", U = "10001100011000110001100011000101110", V = "10001100011000110001100010101000100" }
local function rotulo(cf, texto, px, colores) -- centrado en cf, mira hacia +Z
	local x0 = -(#texto * 6 - 1) * px / 2
	for i = 1, #texto do
		local m = LETRA[texto:sub(i, i)]
		for f = 0, 6 do
			local c = 0
			while c < 5 do -- une los focos vecinos en una sola pieza
				if m:sub(f * 5 + c + 1, f * 5 + c + 1) == "1" then
					local d = c
					while d < 4 and m:sub(f * 5 + d + 2, f * 5 + d + 2) == "1" do d += 1 end
					local largo = d - c + 1
					P(V(largo * px, px, px * 0.9), cf * C(x0 + ((i - 1) * 6 + c + largo / 2) * px, (3 - f) * px, 0), colores[(i - 1) % #colores + 1], Mat.Neon)
					c = d + 1
				else
					c += 1
				end
			end
		end
	end
end
-- cabeza de ajolote que mira a +Z; e = tamaño (1 mide unos 10 de ancho)
local function ajolote(cf, e, piel, clara, simple)
	local function q(x, y, z, a, b, c, color, mat) return P(V(a * e, b * e, c * e), cf * C(x * e, y * e, z * e), color, mat) end
	q(0, 0, 0, 10, 6.4, 6.6, piel) q(0, 0, 0, 8.6, 7.6, 6.2, piel)
	if not simple then q(0, 0, 0, 10.8, 4.8, 5.6, piel) q(0, -0.1, 0.35, 7.6, 5.4, 6.6, piel) end
	for _, s in ipairs({ -1, 1 }) do
		cil(0.95 * e, 0.3 * e, cf * C(s * 2.7 * e, 0.5 * e, 3.6 * e) * A(90, 0, 0), NEGRO)
		q(s * 2.7, 0.15, 3.6, 1.9, 1, 0.3, NEGRO)
		q(s * 2.7 - 0.3, 0.95, 3.75, 0.7, 0.8, 0.25, "#ffffff", Mat.Neon)
		if not simple then
			q(s * 2.7 + 0.35, -0.1, 3.75, 0.35, 0.4, 0.2, "#ffffff", Mat.Neon)
			cil(0.75 * e, 0.2 * e, cf * C(s * 4 * e, -1.2 * e, 3.62 * e) * A(90, 0, 0), "#ff4f94")
			P(V(0.9 * e, 0.32 * e, 0.25 * e), cf * C(s * 0.75 * e, -1.15 * e, 3.7 * e) * A(0, 0, s * 28), NEGRO)
		end
		for i, a in ipairs({ 46, 80, 114 }) do -- branquias
			local r = cf * C(s * 4.6 * e, (3 - i * 1.45) * e, -0.6 * e) * A(0, 0, -s * a)
			P(V(1.5 * e, 4.6 * e, 0.9 * e), r * C(0, 2.3 * e, 0), MAG)
			bola(0.85 * e, r * C(0, 4.9 * e, 0), MAG2)
			if not simple then
				P(V(0.5 * e, 4.8 * e, 1.1 * e), r * C(0, 2.6 * e, 0), clara, Mat.Neon)
				for k = 0, 2 do for _, h in ipairs({ -1, 1 }) do P(V(1.6 * e, 0.5 * e, 0.6 * e), r * C(h * 1.15 * e, (1.5 + k * 1.35) * e, 0) * A(0, 0, h * 34), MAG2) end end
			end
		end
	end
	if simple then q(0, -1.2, 3.5, 1.5, 0.35, 0.3, NEGRO) else q(0, -1.35, 3.7, 0.7, 0.3, 0.25, NEGRO) end
end

---------------------------------------------------------------- cielo pintado
carpeta("Cielo")
local CAP = { "#ff8a6a", "#ff6f86", "#f4569c", "#d945ae", "#b53abb", "#8f33be", "#6e2db4", "#5528a4", "#412390", "#331e7c", "#291a6a", "#21165a", "#1b124c", "#170f42" }
for b = 1, #CAP do
	local e0, e1 = -4 + (b - 1) * 6.8, -4 + b * 6.8
	local em = math.rad((e0 + e1) / 2)
	local n = math.max(6, math.floor(36 * math.cos(em)))
	for i = 0, n - 1 do
		P(V(2 * 620 * math.cos(math.rad(e0)) * math.tan(math.pi / n) + 3, 78, 2), C(0, 0, -40) * A(0, i * 360 / n, 0) * A(math.deg(-em), 0, 0) * C(0, 0, 620) , CAP[b], Mat.Neon, { CanCollide = false, CastShadow = false })
	end
end
for _ = 1, 260 do
	local e = azar(0.9, 2.6)
	P(V(e, e, e), C(0, 0, -40) * A(0, azar(0, 360), 0) * A(-azar(22, 80), 0, 0) * C(0, 0, 600) * A(45, 45, 0), azar(0, 1) < 0.25 and CIAN or "#fff4ff", Mat.Neon, { CanCollide = false, CastShadow = false })
end
local LUNA = C(-215, 232, -470) * A(0, 25, 0) * A(15, 0, 0)
cil(46, 2, LUNA * A(90, 0, 0), "#fff0c4", Mat.Neon, { CanCollide = false })
aro(LUNA, 49, 3, 1.5, 48, "#ffcf9a", Mat.Neon)
for _, q in ipairs({ { -14, 12, 9 }, { 17, -8, 7 }, { 4, 24, 5 }, { -20, -16, 5 }, { 24, 15, 4 } }) do cil(q[3], 2.4, LUNA * C(q[1], q[2], 0.4) * A(90, 0, 0), "#ffdf9c", Mat.Neon, { CanCollide = false }) end
for _, q in ipairs({ { -250, 96, -420, 1.5 }, { 230, 120, -430, 1.7 }, { 60, 74, -500, 1.4 }, { -90, 62, -520, 1.3 }, { 330, 70, -330, 1.3 }, { -350, 84, -260, 1.5 }, { 130, 200, -480, 0.9 } }) do -- nubes
	for k = -4, 4 do
		local r = (22 - math.abs(k) * 3.4 + azar(-3, 3)) * q[4]
		bola(r, C(q[1] + k * 17 * q[4], q[2] + r * 0.35, q[3] + azar(-8, 8)), k % 2 == 0 and "#c05ad0" or "#a94ccc", Mat.Neon, { CanCollide = false, CastShadow = false })
		bola(r * 0.82, C(q[1] + k * 17 * q[4] - 3, q[2] + r * 0.62, q[3] + 14), k % 2 == 0 and "#ff94c0" or "#f07cc4", Mat.Neon, { CanCollide = false, CastShadow = false })
	end
end
local function cohete(x, y, z, r, c1, c2) -- fuegos artificiales
	local cf = C(x, y, z)
	for i = 0, 27 do
		local u, t = 1 - 2 * (i + 0.5) / 28, i * 137.5
		local g = cf * A(0, t, 0) * A(math.deg(math.acos(u)), 0, 0)
		P(V(0.9, r * 0.5, 0.9), g * C(0, r * 0.62, 0), i % 2 == 0 and c1 or c2, Mat.Neon, { CanCollide = false })
		P(V(0.5, r * 0.22, 0.5), g * C(0, r * 0.22, 0), "#fff6dc", Mat.Neon, { CanCollide = false })
		bola(1.5, g * C(0, r, 0), i % 3 == 0 and "#ffffff" or c2, Mat.Neon, { CanCollide = false })
	end
	bola(2.4, cf, "#ffffff", Mat.Neon)
end
cohete(-96, 142, -215, 34, MAG2, LUZ)
cohete(112, 156, -235, 40, CIAN, "#b9a4ff")
cohete(30, 190, -280, 30, LUZ, "#ff9a4a")

---------------------------------------------------------------- piso
carpeta("Piso")
cil(262, 4, C(0, -3, -40), "#2c9a74", Mat.Grass)
P(V(60, 2, 60), C(0, -1.06, 140), MO1, Mat.Marble)
P(V(84, 2, 176), C(0, -1.05, 26), MO1, Mat.Marble)
cil(50, 2, C(0, -1.02, -12), MO1, Mat.Marble)
P(V(44, 2, 70), C(0, -1.05, -80), MO1, Mat.Marble)
for x = -6, 6 do
	for z = -8, 27 do
		local px, pz = x * 6.2, z * 6.2
		local libre = math.sqrt(px * px + (pz + 12) ^ 2) > 33
		if libre and (pz > -30 or math.abs(px) < 20) and (pz < 112 or math.abs(px) < 30) then
			local par = (x + z) % 2 == 0
			P(V(5.95, 0.8, 5.95), C(px, -0.4, pz), math.abs(x) <= 2 and (par and MO3 or "#8550e0") or (par and MO2 or "#3d1f86"), Mat.Marble, { Reflectance = 0.1 })
		end
	end
end
for _, s in ipairs({ -1, 1 }) do
	oro(V(0.6, 0.3, 148), C(s * 15.6, 0.1, 96))
	P(V(0.35, 0.34, 148), C(s * 16.3, 0.1, 96), CIAN, Mat.Neon)
end
for i = 0, 6 do -- estrellas del camino
	estrella(C(0, 0.1, 140 - i * 18) * A(-90, 0, 0), i % 2 == 0 and 4.6 or 3.4, i % 2 == 0 and ORO or MAG2, Mat.Neon, 0.3)
end
local plaza = C(0, 0, -12)
cil(33, 0.5, plaza, MO2, Mat.Marble, { Reflectance = 0.15 })
aro(plaza * C(0, 0.25, 0) * A(-90, 0, 0), 32, 1.2, 0.4, 60, ORO, Mat.Metal)
aro(plaza * C(0, 0.25, 0) * A(-90, 0, 0), 30, 0.6, 0.4, 60, CIAN, Mat.Neon)
for i = 0, 23 do P(V(1.5, 0.4, 6.2), plaza * A(0, i * 15, 0) * C(0, 0.2, 25.6), i % 2 == 0 and MAG or CREMA, Mat.Marble) end

for _, q in ipairs({ { V(-33, 0, -18), V(-70, 0, -40) }, { V(33, 0, -18), V(62, 0, -30) } }) do -- caminos a la torre y al circo
	local d = q[2] - q[1]
	local cf = CFrame.fromMatrix((q[1] + q[2]) / 2, d.Unit:Cross(V(0, 1, 0)), V(0, 1, 0), -d.Unit)
	P(V(14, 0.5, d.Magnitude), cf * C(0, -0.1, 0), MO2, Mat.Marble, { Reflectance = 0.1 })
	for _, s in ipairs({ -1, 1 }) do oro(V(0.5, 0.3, d.Magnitude), cf * C(s * 7, 0.15, 0)) P(V(0.35, 0.3, d.Magnitude), cf * C(s * 6.3, 0.16, 0), CIAN, Mat.Neon) end
	for i = -1, 1 do estrella(cf * C(0, 0.2, i * 12) * A(-90, 0, 0), 2.4, MAG2, Mat.Neon, 0.3) end
end

---------------------------------------------------------------- entrada
carpeta("Entrada")
for _, s in ipairs({ -1, 1 }) do
	local t = C(s * 27, 0, 88)
	cil(8.4, 2, t * C(0, 1, 0), MO3, Mat.Marble)
	aro(t * C(0, 2.1, 0) * A(-90, 0, 0), 8, 0.9, 0.6, 24, ORO, Mat.Metal)
	tambor(t * C(0, 2, 0), 6.8, 34, 16, MAG, CREMA)
	for _, y in ipairs({ 13, 25 }) do
		aro(t * C(0, y, 0) * A(-90, 0, 0), 7, 0.8, 1.4, 16, ORO, Mat.Metal)
		for i = 0, 15 do foco(0.42, t * A(0, i * 22.5, 0) * C(0, y, 7.7), i % 2 == 0 and LUZ or CIAN) end
	end
	estrella(t * C(0, 19, 7.3), 3.2, LUZ)
	for _, g in ipairs({ -38, 38 }) do -- ventanas
		local v = t * A(0, g, 0) * C(0, 30.4, 6.9)
		P(V(2.6, 4, 0.5), v, "#ffcf6a", Mat.Neon)
		cil(1.3, 0.5, v * C(0, 2, 0) * A(90, 0, 0), "#ffcf6a", Mat.Neon)
		oro(V(3.4, 0.6, 1), v * C(0, -2.2, 0.2))
	end
	carpa(t * C(0, 36, 0), { { 9.4, 0 }, { 4.4, 7 }, { 0, 19 } }, 16, MO3, ORO)
	fleco(t * C(0, 36.2, 0), 9.4, 16, 1.7, MAG, CREMA, 0.4)
	bola(1.3, t * C(0, 55, 0), ORO, Mat.Metal)
	cil(0.2, 8, t * C(0, 59, 0), ORO, Mat.Metal)
	tri((t * C(0, 62.8, 0)).Position, (t * C(0, 58.8, 0)).Position, (t * C(s * 6.4, 60.8, 0)).Position, CIAN, Mat.Neon)
	lampara(t * C(-s * 9, 14, 11), "#ffb0dc", 42, 2)
	for i = 0, 2 do -- arbustos y flores al pie
		bola(3.2 - i * 0.5, t * C(s * (9 + i * 4), 1.4, 4 - i), i % 2 == 0 and "#2a8f78" or "#237a68", Mat.Grass)
		for _ = 1, 5 do foco(0.35, t * C(s * (9 + i * 4) + azar(-2.2, 2.2), azar(2.6, 4), azar(4.5, 6.4)), azar(0, 1) < 0.5 and MAG2 or LUZ) end
	end
end
aro(C(0, 30, 88), 20.6, 1.6, 4, 24, ORO, Mat.Metal, -90, 90) -- arco sobre el letrero
aro(C(0, 30, 88), 18.9, 1.8, 3, 24, { MAG, CREMA }, nil, -90, 90)
for i = 0, 24 do foco(0.5, C(0, 30, 90.2) * A(0, 0, -90 + i * 7.5) * C(0, 20.6, 0), i % 2 == 0 and LUZ or CIAN) end
P(V(54, 11, 2.4), C(0, 33, 98), NEGRO)
P(V(52, 9.4, 0.4), C(0, 33, 99.3), "#5a1f9e")
for _, y in ipairs({ 27.3, 38.7 }) do
	oro(V(55.4, 0.9, 3.4), C(0, y, 98))
	for i = 0, 27 do foco(0.42, C(-26.4 + i * 1.955, y, 100), i % 2 == 0 and LUZ or MAG2) end
end
for _, s in ipairs({ -1, 1 }) do oro(V(0.9, 12, 3.4), C(s * 27.4, 33, 98)) end
rotulo(C(0, 33, 99.9), "SANTILANDIA", 0.78, { LUZ })
ajolote(C(0, 45.6, 98.6), 1.02, ROSA, ROSA2)
cil(3.1, 0.7, C(0, 49.6, 98.4), MO1) -- sombrero
cil(2.1, 3.6, C(0, 51.6, 98.4), MO1)
cil(2.2, 0.8, C(0, 50.5, 98.4), ORO, Mat.Metal)
for _, s in ipairs({ -1, 1 }) do for _, y in ipairs({ 29, 37 }) do barra(V(s * 22, y, 88), V(s * 22, y, 97), 0.7, ORO, Mat.Metal) end end
lampara(C(0, 44, 112), "#ffd0ea", 34, 2)

---------------------------------------------------------------- puestos
carpeta("Puestos")
local function oso(cf, e, color)
	bola(0.8 * e, cf * C(0, 0.75 * e, 0), color) bola(0.66 * e, cf * C(0, 1.9 * e, 0.1 * e), color)
	for _, s in ipairs({ -1, 1 }) do bola(0.26 * e, cf * C(s * 0.5 * e, 2.45 * e, 0), color) bola(0.12 * e, cf * C(s * 0.24 * e, 2.02 * e, 0.68 * e), NEGRO) end
	bola(0.3 * e, cf * C(0, 1.72 * e, 0.58 * e), CREMA)
end
local function pato(cf, e)
	P(V(1.1 * e, 0.8 * e, 1.5 * e), cf * C(0, 0.4 * e, 0), "#ffd23a") bola(0.5 * e, cf * C(0, 1.15 * e, 0.4 * e), "#ffd23a")
	P(V(0.5 * e, 0.2 * e, 0.5 * e), cf * C(0, 1.1 * e, 1 * e), "#ff8a1f")
	for _, s in ipairs({ -1, 1 }) do bola(0.1 * e, cf * C(s * 0.25 * e, 1.3 * e, 0.8 * e), NEGRO) end
end
local PIEL = { ROSA, "#9f86ff", "#5fdcff", "#ffd05a", "#7fe3a8", "#ff9a6a" }
local MUESTRA = {
	PREMIOS = function(c) for f = 0, 2 do for i = -3, 3 do
		local g = c * C(i * 2.3, 5.1 + f * 3.1, -3.6)
		if (i + f) % 2 == 0 then ajolote(g * C(0, 0.95, 0), 0.19, PIEL[(i + f * 2) % 6 + 1], ROSA2, true) else oso(g, 0.85, PIEL[(i * 2 + f) % 6 + 1]) end
	end end end,
	DULCES = function(c) for f = 0, 2 do for i = -3, 3 do
		local g = c * C(i * 2.3, 5.1 + f * 3.1, -3.6)
		if f == 1 then cil(0.14, 1.6, g * C(0, 0.7, 0), CREMA) for k = 0, 3 do bola(0.72 - k * 0.07, g * C(math.sin(k * 2.2) * 0.3, 1.5 + k * 0.32, 0), i % 2 == 0 and MAG2 or "#8fe4ff") end
		else cil(0.1, 1.3, g * C(0, 0.6, 0), CREMA) cil(0.95, 0.35, g * C(0, 1.7, 0) * A(90, 0, 0), PIEL[(i + f) % 6 + 1]) cil(0.55, 0.45, g * C(0, 1.7, 0) * A(90, 0, 0), CREMA) cil(0.25, 0.55, g * C(0, 1.7, 0) * A(90, 0, 0), MAG) end
	end end for i = -2, 2 do cil(0.8, 1.5, c * C(i * 2.9, 5.1, 2.6), "#d9f6ff", Mat.Glass, { Transparency = 0.35 }) for _ = 1, 6 do bola(0.27, c * C(i * 2.9 + azar(-0.4, 0.4), 4.7 + azar(0, 0.9), 2.6 + azar(-0.4, 0.4)), PIEL[math.floor(azar(1, 6.9))]) end cil(0.85, 0.3, c * C(i * 2.9, 6, 2.6), ORO, Mat.Metal) end end,
	PATOS = function(c) P(V(15, 0.5, 4), c * C(0, 4.9, 1.6), "#25b8f0", Mat.Neon) for i = -3, 3 do pato(c * C(i * 2.05, 5.1, 1.6 + (i % 2) * 0.8) * A(0, 40, 0), 0.95) end
		for f = 0, 1 do for i = -2, 2 do local g = c * C(i * 3, 8.6 + f * 3.1, -3.5) cil(1.25, 0.3, g * A(90, 0, 0), MAG) cil(0.85, 0.4, g * A(90, 0, 0), CREMA) cil(0.42, 0.5, g * A(90, 0, 0), MAG) end end end,
	AROS = function(c) for f = 0, 1 do for i = -3, 3 do local g = c * C(i * 2.1, 4.8, 2.2 - f * 2.2) cil(0.48, 1.7, g * C(0, 0.85, 0), i % 2 == 0 and CIAN or "#7fe3a8", Mat.Glass, { Transparency = 0.1 }) cil(0.2, 1, g * C(0, 2.1, 0), i % 2 == 0 and CIAN or "#7fe3a8", Mat.Glass, { Transparency = 0.1 })
			if (i + f) % 3 == 0 then aro(g * C(0, 1.8, 0) * A(-80, 0, 0), 0.72, 0.2, 0.2, 10, MAG2, Mat.Neon) end end end
		for f = 0, 1 do for i = -2, 2 do oso(c * C(i * 3, 8.1 + f * 3, -3.6), 1, PIEL[(i + f * 3) % 6 + 1]) end end end,
	NIEVES = function(c) for f = 0, 1 do for i = -2, 2 do
		local g = c * C(i * 3, 7.4 + f * 3.5, -3.4)
		for k = 0, 3 do cil(0.28 + k * 0.16, 0.42, g * C(0, k * 0.4, 0), k % 2 == 0 and "#e8a04a" or "#d98a30") end
		bola(0.95, g * C(0, 2, 0), PIEL[(i + f) % 6 + 1]) bola(0.72, g * C(0.1, 2.9, 0), PIEL[(i + f + 2) % 6 + 1]) bola(0.26, g * C(0.2, 3.65, 0), "#ff2f4a")
	end end for i = -3, 3 do cil(0.95, 0.9, c * C(i * 2.1, 4.9, 2.2), "#dfe8ff", Mat.Metal) bola(0.85, c * C(i * 2.1, 5.2, 2.2), PIEL[(i * 2) % 6 + 1]) end end,
	TORTAS = function(c) for f = 0, 2 do for i = -2, 2 do
		local g = c * (f == 0 and C(i * 3, 4.7, 2.2) or C(i * 3, 5 + f * 3.1, -3.5))
		P(V(2.2, 0.5, 1.5), g * C(0, 0.25, 0), "#e09a46") P(V(2.4, 0.22, 1.7), g * C(0, 0.6, 0), "#57c84a") P(V(2.3, 0.3, 1.6), g * C(0, 0.84, 0), "#b5482a") P(V(2.3, 0.2, 1.65), g * C(0, 1.08, 0), "#ffd23a") P(V(2.2, 0.6, 1.5), g * C(0, 1.48, 0), "#eaa850") P(V(1.7, 0.3, 1.1), g * C(0, 1.85, 0), "#f0b560")
	end end end,
}
local function puesto(cf, nombre, c1, c2)
	P(V(20, 1, 11), cf * C(0, 0.5, 0), MO3, Mat.Marble) oro(V(20.4, 0.3, 11.4), cf * C(0, 1.05, 0))
	P(V(18, 13, 0.8), cf * C(0, 7.5, -4.8), MO1)
	for i = -4, 4 do P(V(1.9, 12.6, 0.3), cf * C(i * 2, 7.4, -4.3), i % 2 == 0 and "#4a2aa8" or "#5b36c4") end
	for _, y in ipairs({ 7.9, 11 }) do P(V(17, 0.35, 2), cf * C(0, y, -3.5), ORO2, Mat.Wood) P(V(17, 0.2, 0.15), cf * C(0, y - 0.25, -2.5), LUZ, Mat.Neon) end
	for _, s in ipairs({ -1, 1 }) do
		P(V(0.8, 13, 9), cf * C(s * 9, 7.5, -0.4), "#3a1f8a")
		cil(0.55, 14, cf * C(s * 9, 7.5, 4.4), CREMA) for k = 0, 6 do cil(0.6, 0.8, cf * C(s * 9, 1.6 + k * 2, 4.4), c1) end
		bola(0.9, cf * C(s * 9, 15, 4.4), ORO, Mat.Metal)
	end
	P(V(18, 3.2, 1.2), cf * C(0, 2.6, 4.4), c1) -- mostrador
	for i = -4, 4 do P(V(1, 3, 0.3), cf * C(i * 2, 2.6, 5.1), i % 2 == 0 and CREMA or ORO) end
	oro(V(18.8, 0.5, 5.4), cf * C(0, 4.4, 2.4))
	for i = 0, 8 do foco(0.3, cf * C(-8 + i * 2, 4.35, 5.2), i % 2 == 0 and LUZ or CIAN) end
	for i = -5, 5 do -- toldo a rayas
		local color = i % 2 == 0 and c1 or CREMA
		P(V(1.84, 0.4, 8.2), cf * C(i * 1.82, 15.2, 3.4) * A(24, 0, 0), color)
		P(V(1.84, 1.3, 0.35), cf * C(i * 1.82, 12.9, 7.1), color)
		cil(0.92, 0.3, cf * C(i * 1.82, 12.25, 7.1) * A(90, 0, 0), color)
		foco(0.26, cf * C(i * 1.82, 13.7, 7.4), i % 2 == 0 and LUZ or c2)
	end
	local an = #nombre * 6 * 0.5 + 3 -- letrero
	P(V(an, 5.2, 1), cf * C(0, 19.4, 1.4), NEGRO) oro(V(an + 0.8, 0.5, 1.6), cf * C(0, 16.8, 1.4)) oro(V(an + 0.8, 0.5, 1.6), cf * C(0, 22.1, 1.4))
	for _, s in ipairs({ -1, 1 }) do oro(V(0.5, 5.6, 1.6), cf * C(s * an / 2, 19.4, 1.4)) estrella(cf * C(s * (an / 2 + 1), 22.2, 2.2), 1.5, c2) end
	rotulo(cf * C(0, 19.4, 2.2), nombre, 0.5, { LUZ })
	MUESTRA[nombre](cf * C(0, 0, 0))
	lampara(cf * C(0, 10.5, 2), "#ffd9a0", 20, 2.4)
end
local LISTA = { { "PREMIOS", MAG, CIAN }, { "DULCES", "#2aa9e8", MAG2 }, { "PATOS", "#7a45e6", CIAN }, { "TORTAS", "#ff8a1f", MAG2 }, { "AROS", MAG, CIAN }, { "NIEVES", "#19b7b0", MAG2 } }
for i, q in ipairs(LISTA) do
	local s = i <= 3 and -1 or 1
	puesto(C(s * 27, 0, 66 - ((i - 1) % 3) * 25) * A(0, -s * 90, 0), q[1], q[2], q[3])
end

---------------------------------------------------------------- faroles, guirnaldas, globos y jardines
carpeta("Adornos")
local function farol(x, z)
	local c = C(x, 0, z)
	cil(1.1, 1, c * C(0, 0.5, 0), ORO2, Mat.Metal) cil(0.36, 15, c * C(0, 8, 0), MO1, Mat.Metal)
	for _, y in ipairs({ 1.4, 7, 14.6 }) do cil(0.62, 0.5, c * C(0, y, 0), ORO, Mat.Metal) end
	for _, s in ipairs({ -1, 1 }) do
		oro(V(2.4, 0.3, 0.3), c * C(s * 1.3, 14.2, 0)) cil(0.5, 0.5, c * C(s * 2.4, 14.4, 0), ORO, Mat.Metal) foco(0.95, c * C(s * 2.4, 15.4, 0), "#ffe7b0") cil(0.4, 0.4, c * C(s * 2.4, 16.4, 0), ORO, Mat.Metal)
		P(V(1.7, 4.4, 0.2), c * C(s * 1.5, 11, 0), s < 0 and MAG or "#2aa9e8") P(V(1.2, 1.2, 0.15), c * C(s * 1.5, 8.8, 0) * A(0, 0, 45), s < 0 and MAG or "#2aa9e8") estrella(c * C(s * 1.5, 11.2, 0.15), 0.6, LUZ, nil, 0.2)
	end
	foco(1.15, c * C(0, 16.8, 0), "#ffe7b0") cil(0.5, 0.5, c * C(0, 15.6, 0), ORO, Mat.Metal) bola(0.4, c * C(0, 18.2, 0), ORO, Mat.Metal)
	lampara(c * C(0, 15, 2.6), "#ffcf8f", 26, 1.7)
	cil(2.3, 1, c * C(0, 0.5, 0), MO4, Mat.Marble) -- jardinera
	for i = 0, 7 do foco(0.42, c * A(0, i * 45, 0) * C(0, 1.5 + (i % 2) * 0.5, 1.6), i % 2 == 0 and MAG2 or LUZ) bola(0.75, c * A(0, i * 45 + 20, 0) * C(0, 1.1, 1.5), "#2a8f78", Mat.Grass) end
end
for _, z in ipairs({ 79, 54, 29 }) do farol(-17.6, z) farol(17.6, z) end
for i = 0, 5 do local t = math.rad(30 + i * 60) farol(math.sin(t) * 38, -12 + math.cos(t) * 38) end
local function guirnalda(a, b, cae, n, colores)
	local antes = a
	for i = 1, n do
		local t = i / n
		local p = a + (b - a) * t - V(0, cae * 4 * t * (1 - t), 0)
		barra(antes, p, 0.08, NEGRO)
		if i < n then foco(0.36, C(p - V(0, 0.4, 0)), colores[i % #colores + 1]) end
		antes = p
	end
end
local TIRA = { LUZ, CIAN, LUZ, MAG2 }
for i, z in ipairs({ 78, 66, 54, 41, 29, 16 }) do
	guirnalda(V(-20, 21, z), V(20, 21, z - (i % 2 == 0 and 10 or -2)), 5, 15, TIRA)
end
for i = 0, 5 do local t = math.rad(i * 60) guirnalda(V(math.sin(t) * 9, 27, -12 + math.cos(t) * 9), V(math.sin(t) * 40, 17, -12 + math.cos(t) * 40), 4, 12, TIRA) end
local function globos(x, y, z, n, e)
	local nudo = V(x, y, z)
	for i = 1, n do
		local t, r = i * 137.5, 0.95 * math.sqrt(i) * e
		local p = nudo + V(math.cos(math.rad(t)) * r, 7 * e + 2.2 * e * (1 - i / n) * 1.6, math.sin(math.rad(t)) * r)
		barra(nudo, p, 0.04, CREMA)
		bola(1.15 * e, C(p + V(0, 1, 0)), ({ MAG, ORO, CIAN, "#8f5cff", MAG2, "#ff8a3a" })[i % 6 + 1], nil, { Reflectance = 0.08 })
		P(V(0.35, 0.35, 0.35) * e, C(p), ORO)
	end
end
globos(-18.4, 3.5, 90, 13, 1.1) globos(18.4, 3.5, 90, 13, 1.1) globos(-23, 15, 53, 9, 1) globos(23, 15, 28, 9, 1)
local function arbol(x, z, e, tono)
	local c = C(x, 0, z)
	cil(1 * e, 9 * e, c * C(0, 4.5 * e, 0), "#5a2c52", Mat.Wood)
	for _, s in ipairs({ -1, 1 }) do cil(0.5 * e, 5 * e, c * C(s * 1.6 * e, 8.4 * e, 0) * A(0, 0, -s * 42), "#5a2c52", Mat.Wood) end
	local t = tono == 1 and { "#e0459c", "#ff78b8", "#ffa6d0" } or { "#6a38c8", "#8c5cec", "#b590ff" }
	for i, q in ipairs({ { 0, 13, 0, 5 }, { 4, 11.4, 1, 3.7 }, { -4, 11.6, 1, 3.8 }, { 0, 11.5, 4, 3.6 }, { 0.5, 11.5, -4, 3.8 }, { 2.4, 15.6, 1, 3.1 }, { -2.2, 15.9, 1.4, 2.9 }, { 0, 14, 3.4, 2.9 } }) do
		bola(q[4] * e, c * C(q[1] * e, q[2] * e, q[3] * e), t[i <= 1 and 1 or i <= 5 and 2 or 3], Mat.Grass)
	end
	for _ = 1, 9 do local a = azar(0, 360) foco(0.36, c * A(0, a, 0) * A(azar(-50, 20), 0, 0) * C(0, 12.6 * e, 6 * e) , azar(0, 1) < 0.5 and LUZ or "#ffe3f2") end
end
for i, q in ipairs({ { -46, 92, 1.3 }, { 46, 92, 1.3 }, { -50, 70, 1.2 }, { 50, 68, 1.2 }, { -49, 44, 1.3 }, { 49, 42, 1.3 }, { -50, 18, 1.2 }, { 50, 18, 1.15 }, { -34, -56, 1.1 }, { 34, -56, 1.1 }, { -56, -14, 1.2 }, { 54, -8, 1.1 }, { -66, 30, 1.5 }, { 68, 32, 1.5 }, { -44, -82, 1.3 }, { 46, -84, 1.3 } }) do arbol(q[1], q[2], q[3], i % 4 < 2 and 1 or 2) end
for i = 0, 46 do -- bosque que cierra el parque
	local t = math.rad(i * 360 / 47)
	local r = 205 + azar(-10, 16)
	local e = azar(13, 21)
	if math.cos(t) > 0.93 then e, r = e * 0.6, r + 34 end
	if math.abs(math.sin(t) * r) < 34 and math.cos(t) > 0 then continue end
	bola(e, C(math.sin(t) * r, e * 0.45, -40 + math.cos(t) * r), i % 3 == 0 and "#4b2a96" or i % 3 == 1 and "#3a2284" or "#28507a", Mat.Grass)
	bola(e * 0.62, C(math.sin(t) * (r - 12), e * 0.35, -40 + math.cos(t) * (r - 12)), i % 2 == 0 and "#6a3cba" or "#2f7a86", Mat.Grass)
end
local nf = 0
while nf < 46 do -- arbustos con flores sobre el pasto
	local x, z = azar(-125, 125), azar(-112, 112)
	local libre = math.abs(x) > 46 and (x + 84) ^ 2 + (z + 44) ^ 2 > 400 and (x - 88) ^ 2 + (z + 38) ^ 2 > 1300 and math.abs(z + 28) > 16
	if libre then
		nf += 1
		local e = azar(1.6, 3.2)
		bola(e, C(x, e * 0.4, z), nf % 2 == 0 and "#2f9a72" or "#3a7fb0", Mat.Grass) bola(e * 0.75, C(x + e, e * 0.3, z + 0.6), nf % 2 == 0 and "#43b584" or "#5a5fd0", Mat.Grass)
		for k = 1, 4 do foco(0.34, C(x + azar(-e, e) * 0.7, e * 1.25, z + azar(0, e) * 0.7), ({ MAG2, LUZ, "#ffffff", CIAN })[nf % 4 + 1]) end
	end
end
for _, q in ipairs({ { -62, 8, "#ffb0f0" }, { 64, 8, "#ffd0a0" }, { -66, 66, "#b0a0ff" }, { 66, 66, "#b0a0ff" }, { -62, -74, "#8ad0ff" }, { 60, -74, "#ffb0e0" }, { -110, 10, "#b0a0ff" }, { 112, 20, "#b0a0ff" } }) do lampara(C(q[1], 16, q[2]), q[3], 50, 2) end
for _, s in ipairs({ -1, 1 }) do -- bancas
	for _, z in ipairs({ 54, 29 }) do
		local b = C(s * 20.8, 0, z + 3.6) * A(0, -s * 90, 0)
		for k = -1, 1 do P(V(5, 0.25, 0.55), b * C(0, 1.6, k * 0.65), MAG2, Mat.Wood) P(V(5, 0.5, 0.2), b * C(0, 2.5 + k * 0.6, -1.1), MAG2, Mat.Wood) end
		for _, q in ipairs({ -1, 1 }) do oro(V(0.3, 1.6, 2), b * C(q * 2.2, 0.8, 0)) oro(V(0.3, 1.8, 0.3), b * C(q * 2.2, 2.4, -1.1)) end
	end
end

---------------------------------------------------------------- carrusel
carpeta("Carrusel")
local K = C(0, 0, -12)
for i, q in ipairs({ { 20, 0.8, MO3 }, { 18.6, 0.9, MAG }, { 17.4, 0.9, CREMA } }) do
	cil(q[1], q[2], K * C(0, i * 0.85 - 0.3, 0), q[3], Mat.Marble)
	aro(K * C(0, i * 0.85 + 0.1, 0) * A(-90, 0, 0), q[1], 0.5, 0.4, 48, ORO, Mat.Metal)
end
for i = 0, 35 do foco(0.34, K * A(0, i * 10, 0) * C(0, 1.1, 19.4), i % 2 == 0 and LUZ or CIAN) end
local giraK = carpeta("GiraCarrusel")
giraK:SetAttribute("Centro", K.Position)
local B = K * C(0, 2.7, 0)
tambor(B, 5, 15, 12, "#ffe9b8", MO3)
for i = 0, 11 do
	local g = B * A(0, i * 30 + 15, 0)
	oro(V(0.5, 15, 0.5), B * A(0, i * 30, 0) * C(0, 7.5, 5.3))
	cil(1.1, 0.3, g * C(0, 11, 5.2) * A(90, 0, 0), i % 2 == 0 and CIAN or MAG2, Mat.Neon)
	estrella(g * C(0, 8, 5.4), 0.9, i % 2 == 0 and ORO or CREMA, Mat.Metal, 0.3)
	foco(0.34, g * C(0, 4, 5.3)) foco(0.34, g * C(0, 13.4, 5.3))
end
for i = 0, 11 do -- postes trenzados
	local g = B * A(0, i * 30, 0) * C(0, 0, 16)
	cil(0.32, 15, g * C(0, 7.5, 0), ORO, Mat.Metal)
	for k = 0, 6 do cil(0.42, 0.5, g * C(0, 1 + k * 2.1, 0), k % 2 == 0 and MAG or CREMA) end
	local w = 2 * 16 * math.tan(math.rad(15))
	local h = B * A(0, i * 30 + 15, 0) * C(0, 15.4, 16 * math.cos(math.rad(15)) + 0.4)
	P(V(w, 3.4, 0.7), h, i % 2 == 0 and MAG or "#7a45e6") oro(V(w, 0.5, 1.1), h * C(0, 1.8, 0)) oro(V(w, 0.5, 1.1), h * C(0, -1.8, 0))
	cil(1.25, 0.9, h * A(90, 0, 0), ORO, Mat.Metal) cil(0.95, 1.1, h * A(90, 0, 0), "#eafaff", Mat.Neon)
	for _, s in ipairs({ -3, -2, 2, 3 }) do foco(0.34, h * C(s * 1.25, 0, 0.5)) end
end
carpa(B * C(0, 17, 0), { { 18.4, 0 }, { 9, 4.4 }, { 3.4, 8 } }, 24, MAG, CREMA)
fleco(B * C(0, 17.2, 0), 18.4, 24, 1.5, CREMA, ORO, 0.4)
tambor(B * C(0, 25, 0), 3.4, 2.6, 12, MO3, ORO)
carpa(B * C(0, 27.6, 0), { { 4.6, 0 }, { 0, 4.4 } }, 12, MAG, CREMA)
bola(0.9, B * C(0, 32.2, 0), ORO, Mat.Metal) estrella(B * C(0, 34.6, 0), 2, LUZ)
lampara(B * C(0, 11, 9), "#ffd9a0", 30, 2.4) lampara(B * C(0, 11, -9), "#ffd9a0", 30, 2)
for i = 0, 11 do -- ajolotes con montura
	local anim = carpeta("Ajolote" .. i, giraK)
	anim:SetAttribute("Fase", i * 1.05)
	local piel = PIEL[i % 6 + 1]
	local g = B * A(0, i * 30 + 15, 0) * C(0, 5.4 + math.sin(i * 1.05) * 1.2, 12.6) * A(0, 90, 0)
	cil(0.22, 15, g * C(0, 2.6, 0), ORO, Mat.Metal)
	P(V(2.6, 2.5, 5), g, piel) P(V(2.1, 2.9, 4.4), g, piel) P(V(1.7, 0.4, 3.6), g * C(0, -1.35, 0), CREMA)
	P(V(0.9, 2, 2.4), g * C(0, 0.5, -3) * A(28, 0, 0), piel) P(V(0.5, 2.8, 2.2), g * C(0, 1.3, -3.9) * A(28, 0, 0), MAG2)
	for _, s in ipairs({ -1, 1 }) do for _, z in ipairs({ -1.5, 1.6 }) do P(V(0.8, 2, 0.9), g * C(s * 0.9, -1.9, z) * A(z > 0 and -28 or 28, 0, 0), piel) end end
	P(V(2.9, 0.5, 2.2), g * C(0, 1.4, -0.2), MO2) P(V(3, 1.8, 1.6), g * C(0, 0.6, -0.2), MAG) oro(V(3.1, 0.25, 1.8), g * C(0, -0.3, -0.2)) P(V(1.6, 0.8, 0.4), g * C(0, 1.9, -1.2), MO2)
	ajolote(g * C(0, 1.9, 3.6), 0.38, piel, ROSA2, true)
end

---------------------------------------------------------------- rueda gigante
carpeta("Rueda")
local RC, RR, NC = V(0, 71, -92), 46, 16
local W = C(RC)
P(V(64, 2, 34), C(0, 1, -92), MO3, Mat.Marble) oro(V(65, 0.5, 35), C(0, 2.1, -92))
P(V(56, 2, 28), C(0, 3, -92), MO2, Mat.Marble) oro(V(57, 0.5, 29), C(0, 4.1, -92))
for i = 0, 3 do P(V(16, 1, 2), C(0, 3.6 - i, -73.4 + i * 2), CREMA, Mat.Marble) P(V(16.1, 0.2, 0.3), C(0, 4.1 - i, -72.4 + i * 2), CIAN, Mat.Neon) end
for _, s in ipairs({ -1, 1 }) do
	for _, z in ipairs({ -1, 1 }) do
		local a, b = V(s * 27, 4, -92 + z * 11), RC + V(s * 1.2, 0, z * 9.4)
		barra(a, b, 1.35, CREMA)
		barra(a + V(0, 0, z * 1.4), b + V(0, 0, z * 1.4), 0.3, MAG2, Mat.Neon)
		cil(2.6, 2, C(a), ORO, Mat.Metal)
		for k = 1, 5 do local t = k / 6 local p = a + (b - a) * t bola(1.75, C(p), ORO, Mat.Metal) end
	end
	barra(V(s * 16.9, 29, -82.4), V(s * 16.9, 29, -101.6), 0.7, ORO, Mat.Metal)
end
barra(V(-16.9, 29, -82.4), V(16.9, 29, -82.4), 0.8, ORO, Mat.Metal) barra(V(-16.9, 29, -101.6), V(16.9, 29, -101.6), 0.8, ORO, Mat.Metal)
barra(RC + V(0, 0, -11), RC + V(0, 0, 11), 2.4, ORO, Mat.Metal)
ajolote(W * C(0, 0, 13.6), 1.75, ROSA, ROSA2) -- la cara de Taco al centro
cil(11.6, 1.4, W * C(0, 0, 9.4) * A(90, 0, 0), MO2) aro(W * C(0, 0, 10), 11.4, 1.3, 1.6, 36, ORO, Mat.Metal)
for i = 0, 35 do foco(0.5, W * C(0, 0, 11) * A(0, 0, i * 10) * C(0, 11.4, 0), i % 2 == 0 and LUZ or CIAN) end
lampara(W * C(0, 0, 32), "#ffc4e4", 60, 2.6) lampara(C(-26, 12, -66), "#ff8ad0", 50, 2) lampara(C(26, 12, -66), "#8ab4ff", 50, 2)
local giraR = carpeta("GiraRueda")
giraR:SetAttribute("Centro", RC)
for _, z in ipairs({ -1, 1 }) do
	local f = W * C(0, 0, z * 5.4)
	aro(f, RR, 1.7, 1.5, 64, { MAG, MAG, CREMA, CREMA })
	aro(f * C(0, 0, z * 0.95), RR + 0.2, 0.5, 0.4, 64, { LUZ, CIAN }, Mat.Neon)
	aro(f, RR * 0.76, 1, 1, 48, ORO, Mat.Metal)
	aro(f * C(0, 0, z * 0.6), RR * 0.5, 0.7, 0.5, 40, MAG2, Mat.Neon)
	for i = 0, NC - 1 do
		local g = f * A(0, 0, i * 360 / NC)
		P(V(0.9, RR - 5, 0.9), g * C(0, RR / 2 + 2, 0), CREMA) P(V(0.3, RR - 14, 0.4), g * C(0, RR / 2 + 5, z * 0.6), i % 2 == 0 and CIAN or MAG2, Mat.Neon)
		for _, s in ipairs({ -1, 1 }) do P(V(0.5, 15.5, 0.6), g * A(0, 0, s * 5.6) * C(0, RR * 0.875, 0) * A(0, 0, s * 40), ORO, Mat.Metal) end
		for k = 1, 4 do foco(0.55, g * C(0, 12 + k * 7.4, z * 1)) end
		foco(0.9, g * A(0, 0, 180 / NC) * C(0, RR, z * 1.2), i % 2 == 0 and "#ffffff" or LUZ)
	end
end
for i = 0, NC - 1 do P(V(0.9, 0.9, 11), W * A(0, 0, i * 360 / NC) * C(0, RR, 0), ORO, Mat.Metal) end
local cabinas = carpeta("Cabinas")
for i = 0, NC - 1 do
	local c = carpeta("Cabina" .. i, cabinas)
	local q = C((W * A(0, 0, i * 360 / NC) * C(0, RR, 0)).Position)
	c:SetAttribute("Centro", q.Position)
	local color = ({ MAG, "#2aa9e8", ORO, "#8250f0" })[i % 4 + 1]
	q = q * C(0, -5.6, 0)
	cil(0.4, 3, q * C(0, 4.6, 0), ORO, Mat.Metal)
	cil(3.9, 0.7, q * C(0, 2.9, 0), color) cil(3.1, 0.7, q * C(0, 3.5, 0), CREMA) cil(1.9, 0.6, q * C(0, 4, 0), color)
	cil(3.3, 2.5, q * C(0, -1.3, 0), color) cil(3.5, 0.5, q * C(0, 0.1, 0), ORO, Mat.Metal) cil(2.6, 0.8, q * C(0, -2.8, 0), CREMA)
	for k = 0, 5 do cil(0.18, 2.8, q * A(0, k * 60, 0) * C(0, 1.4, 3), ORO, Mat.Metal) end
	for k = 0, 7 do foco(0.3, q * A(0, k * 45, 0) * C(0, 2.9, 4), k % 2 == 0 and LUZ or CIAN) end
	estrella(q * C(0, -1.3, 3.5), 1.05, CREMA, Mat.Neon, 0.3)
end

---------------------------------------------------------------- torre de caída
carpeta("Torre")
local T = C(-84, 0, -44)
cil(15, 2, T * C(0, 1, 0), MO3, Mat.Marble) aro(T * C(0, 2, 0) * A(-90, 0, 0), 14.8, 0.8, 0.6, 36, ORO, Mat.Metal)
for i = 0, 3 do
	local g = T * A(0, 45 + i * 90, 0) * C(0, 0, 4.6)
	P(V(1.3, 100, 1.3), g * C(0, 52, 0), CREMA) P(V(0.4, 98, 0.4), g * C(0, 52, 0.85), i % 2 == 0 and CIAN or MAG2, Mat.Neon)
	for k = 0, 11 do
		local h = T * A(0, i * 90, 0) * C(0, 6 + k * 8, 3.25)
		P(V(6.4, 0.7, 0.7), h * C(0, 4, 0), ORO, Mat.Metal)
		for _, s in ipairs({ -1, 1 }) do P(V(0.5, 10, 0.5), h * A(0, 0, s * 39), k % 2 == 0 and MAG or MO4) end
	end
end
for k = 0, 11 do aro(T * C(0, 8 + k * 8, 0) * A(-90, 0, 0), 5.9, 0.4, 0.5, 20, k % 2 == 0 and CIAN or MAG2, Mat.Neon) end
carpa(T * C(0, 102, 0), { { 9, 0 }, { 4, 6 }, { 0, 17 } }, 16, MAG, CREMA) fleco(T * C(0, 102.2, 0), 9, 16, 1.6, MAG, ORO, 0.5)
estrella(T * C(0, 122, 0), 5, LUZ) lampara(T * C(0, 20, 16), "#8ad8ff", 50, 2)
carpeta("SubeBaja")
for _, y in ipairs({ 0, 5 }) do aro(T * C(0, 66 + y, 0) * A(-90, 0, 0), 8.4, 2.4, 1.2, 24, y == 0 and MAG or ORO, y == 0 and nil or Mat.Metal) end
for i = 0, 11 do
	local g = T * A(0, i * 30, 0) * C(0, 66, 10)
	P(V(3.2, 0.9, 2.6), g * C(0, 0.4, 0.8), MO2) P(V(3.2, 5, 0.8), g * C(0, 3, -0.6), i % 2 == 0 and "#2aa9e8" or MAG) P(V(2, 0.7, 1.9), g * C(0, 3, 0.9), ORO, Mat.Metal) foco(0.45, g * C(0, 6, -0.4), i % 2 == 0 and LUZ or CIAN)
end

---------------------------------------------------------------- carpa de circo
carpeta("Circo")
local Q = C(88, 0, -38)
cil(31, 1.6, Q * C(0, 0.8, 0), MO3, Mat.Marble) aro(Q * C(0, 1.7, 0) * A(-90, 0, 0), 30.6, 0.9, 0.5, 48, ORO, Mat.Metal)
tambor(Q * C(0, 1.6, 0), 26, 17, 32, MAG, CREMA)
carpa(Q * C(0, 18.6, 0), { { 29, 0 }, { 18, 9 }, { 8, 21 }, { 2.6, 36 } }, 32, MAG, CREMA) fleco(Q * C(0, 18.8, 0), 29, 32, 2.4, ORO, MO3, 0.6)
for i = 0, 15 do for k, p in ipairs({ { 25.3, 21.9 }, { 21.6, 25 }, { 18, 28 }, { 14.6, 32 }, { 11.3, 36 }, { 8, 40 }, { 6.2, 45 }, { 4.3, 50 } }) do foco(0.5, Q * A(0, i * 22.5, 0) * C(0, p[2], p[1]), k % 2 == 0 and LUZ or CIAN) end end
cil(3, 1.4, Q * C(0, 54.6, 0), ORO, Mat.Metal) cil(0.4, 12, Q * C(0, 60, 0), ORO, Mat.Metal) tri((Q * C(0, 66, 0)).Position, (Q * C(0, 60, 0)).Position, (Q * C(9, 63, 0)).Position, CIAN, Mat.Neon)
local puerta = Q * A(0, -48, 0) * C(0, 1.6, 26.4) -- mira hacia la plaza
P(V(11, 11, 1), puerta * C(0, 5.5, 0), NEGRO) cil(5.5, 1, puerta * C(0, 11, 0) * A(90, 0, 0), NEGRO)
aro(puerta * C(0, 11, 0.6), 6, 1, 1.6, 16, ORO, Mat.Metal, -90, 90)
for _, s in ipairs({ -1, 1 }) do oro(V(1, 11, 1.6), puerta * C(s * 6, 5.5, 0.6)) P(V(3, 10, 0.8), puerta * C(s * 4.3, 6, 0.8) * A(0, 0, s * 9), MAG, Mat.Fabric) end
estrella(puerta * C(0, 19.6, 3.4), 3.4, LUZ) lampara(puerta * C(0, 7, 8), "#ffd090", 34, 2.4)

---------------------------------------------------------------- montaña rusa
carpeta("Montana")
local U = V(0, 1, 0)
local puntos = { { V(-122, 16, -134), V(0.25, 1, -0.1) }, { V(-94, 74, -130), U }, { V(-56, 22, -128), U }, { V(-18, 14, -127), U }, { V(24, 24, -127), U }, { V(56, 11, -126), U } }
for k = 0, 8 do local t = math.rad(k * 45) table.insert(puntos, { V(84 + 21 * math.sin(t), 10 + 21 * (1 - math.cos(t)), -126 - k * 1.1), V(-math.sin(t), math.cos(t), 0) }) end
for _, q in ipairs({ { V(118, 14, -139), V(-0.3, 1, -0.3) }, { V(138, 30, -160), V(-0.7, 1, 0) }, { V(112, 58, -182), V(-0.2, 1, 0.5) }, { V(66, 88, -186), U }, { V(20, 40, -184), U }, { V(-26, 66, -184), U }, { V(-76, 26, -184), U }, { V(-124, 40, -178), V(0.3, 1, 0.5) }, { V(-140, 24, -154), V(0.7, 1, 0) } }) do table.insert(puntos, q) end
local np = #puntos
local function curva(i, t, k) -- Catmull-Rom cerrada
	local function g(j) return puntos[(i + j - 1) % np + 1][k] end
	local a, b, c, d = g(-1), g(0), g(1), g(2)
	return (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * (t * t) + (b * 3 - a - c * 3 + d) * (t * t * t)) / 2
end
local fino, largo = {}, 0
for i = 1, np do for s = 0, 39 do
	local p = curva(i, s / 40, 1)
	if #fino > 0 then largo += (p - fino[#fino][1]).Magnitude end
	table.insert(fino, { p, curva(i, s / 40, 2), largo })
end end
largo += (fino[1][1] - fino[#fino][1]).Magnitude
local ND = math.floor(largo / 3.6)
local via, j = {}, 1
for n = 0, ND - 1 do -- durmientes a la misma distancia
	local s = n * largo / ND
	while j < #fino and fino[j + 1][3] < s do j += 1 end
	local a, b = fino[j], fino[j % #fino + 1]
	local fin = j == #fino and largo or b[3]
	local t = (s - a[3]) / math.max(1e-6, fin - a[3])
	table.insert(via, { a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t })
end
local marcos = {}
for n = 1, ND do
	local z = (via[(n - 2) % ND + 1][1] - via[n % ND + 1][1]).Unit -- el frente del tren es -Z
	local x = via[n][2]:Cross(z).Unit
	marcos[n] = CFrame.fromMatrix(via[n][1], x, z:Cross(x), z)
end
local montana = G
for n = 1, ND do
	local m, sig = marcos[n], marcos[n % ND + 1]
	for _, s in ipairs({ -1, 1 }) do
		barra((m * C(s * 2.1, 0, 0)).Position, (sig * C(s * 2.1, 0, 0)).Position, 0.38, ORO, Mat.Metal)
		if n % 2 == 0 then foco(0.42, m * C(s * 2.9, 0, 0), n % 4 == 0 and CIAN or MAG2) end
	end
	barra((m * C(0, -1.7, 0)).Position, (sig * C(0, -1.7, 0)).Position, 0.75, MAG)
	P(V(0.5, 1.7, 0.5), m * C(0, -0.9, 0), MAG)
	if n % 6 == 0 and m.UpVector.Y > 0.7 and m.Position.Y > 9 then
		local p = (m * C(0, -2.2, 0)).Position
		barra(V(p.X, -0.5, p.Z), p, 0.8, MO4)
		cil(1.7, 1.2, C(p.X, 0.3, p.Z), ORO2, Mat.Metal)
		if p.Y > 26 then for _, s in ipairs({ -1, 1 }) do barra(V(p.X, -0.5, p.Z + s * p.Y * 0.2), p - V(0, 2, 0), 0.5, MO4) end end
		for y = 14, p.Y - 6, 14 do cil(1.1, 0.7, C(p.X, y, p.Z), ORO, Mat.Metal) end
	end
end
local durm = carpeta("Durmientes", montana)
for n = 1, ND do P(V(4.8, 0.35, 1), marcos[n] * C(0, -0.2, 0), CREMA, nil, { Name = string.format("D%04d", n) }) end
durm:SetAttribute("Total", ND)
local tren = carpeta("Tren")
for i = 0, 5 do
	local carro = carpeta("Carro" .. i, tren)
	local n = 33 - i * 2
	carro:SetAttribute("Lugar", n)
	local g = marcos[n] * C(0, 0.3, 0)
	local color = i % 2 == 0 and "#2aa9e8" or ORO
	P(V(4.4, 1.1, 6.2), g * C(0, 0.9, 0), color) P(V(4, 2.4, 0.7), g * C(0, 2.4, 2.6), color) P(V(3.4, 0.6, 1.8), g * C(0, 1.7, 1.4), NEGRO)
	for _, s in ipairs({ -1, 1 }) do P(V(0.5, 1.5, 5.8), g * C(s * 2, 2, 0), color) P(V(0.3, 0.3, 5.9), g * C(s * 2.3, 2, 0), LUZ, Mat.Neon) for _, z in ipairs({ -2, 2 }) do cil(0.6, 0.5, g * C(s * 2.1, 0.3, z) * A(0, 0, 90), NEGRO) end end
	if i == 0 then ajolote(g * C(0, 2.6, -3.6) * A(0, 180, 0), 0.52, ROSA, ROSA2) end
end

---------------------------------------------------------------- globos aerostáticos
carpeta("Aerostaticos")
for i, q in ipairs({ { -70, 92, -20, 1.1, MAG, CREMA }, { 78, 104, -60, 1.25, "#2aa9e8", CREMA }, { 52, 78, 22, 0.8, ORO, MAG } }) do
	local g = carpeta("Globo" .. i, M.Aerostaticos)
	g:SetAttribute("Fase", i * 2)
	local c, e = C(q[1], q[2], q[3]), q[4]
	local perfil = {}
	for k = 0, 4 do local t = math.rad(-58 + k * 36.9) table.insert(perfil, { math.max(0, 10.4 * e * math.cos(t)) * (k == 4 and 0 or 1), 10.6 * e * math.sin(t) }) end
	carpa(c, perfil, 12, q[5], q[6])
	aro(c * A(-90, 0, 0), 10.2 * e, 1.6 * e, 0.6, 28, ORO, Mat.Metal) estrella(c * C(0, 0, 10.6 * e), 2.6 * e, LUZ)
	P(V(3.6, 2.8, 3.6) * e, c * C(0, -15 * e, 0), "#b8702e", Mat.Wood) oro(V(4, 0.5, 4) * e, c * C(0, -13.5 * e, 0)) foco(1 * e, c * C(0, -11.4 * e, 0), "#ffb04a")
	for _, x in ipairs({ -1, 1 }) do for _, z in ipairs({ -1, 1 }) do barra((c * C(x * 1.7 * e, -13.5 * e, z * 1.7 * e)).Position, (c * C(x * 3.6 * e, -9 * e, z * 3.6 * e)).Position, 0.12, ORO2) end end
end

---------------------------------------------------------------- movimiento (solo al dar Play)
local guion = Instance.new("Script")
guion.Name = "Movimiento"
pcall(function() guion.RunContext = Enum.RunContext.Client end)
guion.Source = [==[
-- Mueve los juegos del parque. Cambia estos números a tu gusto.
local VUELTA_RUEDA, VUELTA_CARRUSEL, VELOCIDAD_TREN = 40, 14, 1 -- segundos, segundos, 1 = normal
local M = script.Parent
local C, t = CFrame.new, 0
local grupos = {}
local function grupo(carpeta, regla)
	local g = { p = {}, b = {}, regla = regla, c = carpeta }
	local function suma(p) if p:IsA("BasePart") then table.insert(g.p, p) table.insert(g.b, p.CFrame) p.CanCollide = false end end
	for _, p in ipairs(carpeta:GetChildren()) do suma(p) end
	carpeta.ChildAdded:Connect(suma)
	table.insert(grupos, g)
end
local rueda, carrusel = M:WaitForChild("GiraRueda"), M:WaitForChild("GiraCarrusel")
local cr, ck = rueda:GetAttribute("Centro"), carrusel:GetAttribute("Centro")
local function giroR() return C(cr) * CFrame.Angles(0, 0, -t * 2 * math.pi / VUELTA_RUEDA) * C(-cr) end
local function giroK() return C(ck) * CFrame.Angles(0, t * 2 * math.pi / VUELTA_CARRUSEL, 0) * C(-ck) end
grupo(rueda, giroR)
grupo(carrusel, giroK)
for _, f in ipairs(carrusel:GetChildren()) do
	if f:IsA("Folder") then
		local fase = f:GetAttribute("Fase")
		grupo(f, function() return giroK() * C(0, (math.sin(t * 1.8 + fase) - math.sin(fase)) * 1.2, 0) end)
	end
end
for _, f in ipairs(M:WaitForChild("Cabinas"):GetChildren()) do -- las cabinas siempre quedan derechas
	local c = f:GetAttribute("Centro")
	grupo(f, function() return C(giroR() * c - c) end)
end
grupo(M:WaitForChild("SubeBaja"), function()
	local u = (t % 12) / 12
	local y = u < 0.55 and 88 * (u / 0.55) ^ 1.5 or u < 0.68 and 88 or u < 0.83 and 88 * (1 - ((u - 0.68) / 0.15) ^ 2) or 0
	return C(0, y - 60, 0)
end)
for _, f in ipairs(M:WaitForChild("Aerostaticos"):GetChildren()) do
	local fase = f:GetAttribute("Fase")
	grupo(f, function() return C(math.sin(t * 0.25 + fase) * 5, math.sin(t * 0.5 + fase) * 3, 0) end)
end
local durm = M:WaitForChild("Montana"):WaitForChild("Durmientes")
local total, via = durm:GetAttribute("Total"), {}
for n = 1, total do via[n] = durm:WaitForChild(string.format("D%04d", n)).CFrame end
local avance = 0
local function enVia(s) local i = math.floor(s) return via[(i - 1) % total + 1]:Lerp(via[i % total + 1], s - i) end
for _, f in ipairs(M:WaitForChild("Tren"):GetChildren()) do
	local lugar = f:GetAttribute("Lugar")
	local inicio = via[lugar]:Inverse()
	grupo(f, function() return enVia(lugar + avance) * inicio end)
end
game:GetService("RunService").Heartbeat:Connect(function(dt)
	t += dt
	local alto = enVia(33 + avance).Position.Y
	avance = (avance + dt * VELOCIDAD_TREN * (4 + 1.15 * math.sqrt(math.max(0, 92 - alto)))) % total
	local P, F = {}, {}
	for _, g in ipairs(grupos) do
		local m = g.regla()
		for i, p in ipairs(g.p) do P[#P + 1] = p F[#F + 1] = m * g.b[i] end
	end
	workspace:BulkMoveTo(P, F, Enum.BulkMoveMode.FireCFrameChanged)
end)
]==]
guion.Parent = M

---------------------------------------------------------------- luz de película
local L = game:GetService("Lighting")
for _, n in ipairs({ "S3D_Aire", "S3D_Brillo", "S3D_Color", "S3D_Lente" }) do
	local e = L:FindFirstChild(n)
	if e then e:Destroy() end
end
L.ClockTime, L.Brightness, L.ExposureCompensation = 0.5, 1.6, 0.35
L.Ambient, L.OutdoorAmbient = Color3.fromHex("#9a74c8"), Color3.fromHex("#8a62c0")
L.EnvironmentDiffuseScale, L.EnvironmentSpecularScale, L.GlobalShadows = 0.6, 1, true
local function efecto(clase, nombre, datos)
	local e = Instance.new(clase)
	e.Name = nombre
	for k, v in pairs(datos) do e[k] = v end
	e.Parent = L
end
efecto("Atmosphere", "S3D_Aire", { Density = 0.1, Offset = 0, Color = Color3.fromHex("#e58ad8"), Decay = Color3.fromHex("#6a3ab0"), Glare = 0, Haze = 0.4 })
efecto("BloomEffect", "S3D_Brillo", { Intensity = 0.6, Size = 28, Threshold = 1.2 })
efecto("ColorCorrectionEffect", "S3D_Color", { Brightness = 0.02, Contrast = 0.14, Saturation = 0.2, TintColor = Color3.fromHex("#fff4fb") })

local inicio = Instance.new("SpawnLocation") -- donde apareces, mirando a la entrada
inicio.Anchored, inicio.Size, inicio.CFrame, inicio.Transparency, inicio.CanCollide = true, V(8, 0.4, 8), C(0, 0.3, 106), 1, false
inicio.Parent = M
pcall(function() M.ModelStreamingMode = Enum.ModelStreamingMode.Persistent end)
M.Parent = workspace
print("Listo: Santilandia")
