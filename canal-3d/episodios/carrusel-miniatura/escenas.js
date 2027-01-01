// "El carrusel que se arrancó del piso": 1 minuto y pico, horizontal. Cada toma es una función del tiempo.
import { T, ambiente, V, K, PI, TAU, col, lim, mez, sua, sal, ent, rebote, elast, tramo, azar, ruido, sen, cosn, piezas, Obra } from '/vivo/motor.js';
import { Actor, MOV, P, mezcla, suma, sec, parpadea } from '/vivo/actor.js';
import { mezclaCara } from '/vivo/cara.js';
import { santilandia, inframundo, galaxia, cuarto, Carrusel } from '/vivo/mundos.js';
import { Gente, Chispas, onda } from '/vivo/efectos.js';

export default async m => {
    const [D, H] = await Promise.all(['/mundos/santilandia.json', '/audio/habla.json'].map(u => fetch(u).then(r => r.json()))), s = new T.Scene(), W = { p: santilandia(m, D), i: inframundo(m), g: galaxia(m), c: cuarto(m) }; for (const k in W) s.add(W[k].g);
    const car = new Carrusel(D, { quita: [0, 11] }); s.add(car.g); car.s.add(W.c.llave); W.c.llave.position.y = 12.1; const isla = W.i.isla(), rocas = Array.from({ length: 14 }, () => W.i.roca()); isla.visible = false; s.add(isla, ...rocas);
    const LUZ = {
        p: { env: ambiente(m, '#8a70ff', '#e090c0', '#3a2478', [[5, 5, 5, 2, '#fff', 5]]), he: ['#e6dcff', '#8a6aa0', .7], ke: ['#fff3e0', 1.75, [5, 12, 9]], co: ['#ff9ae4', .5], exp: .86 },
        i: { env: ambiente(m, '#6a4a90', '#c86a50', '#ff5a1a', [[5, 5, 5, 2, '#ffd0a0', 5]]), he: ['#cdbcff', '#ff7a3a', .75], ke: ['#fff6ec', 1.7, [6, 12, 8]], co: ['#ffb04a', .9], exp: .8 },
        g: { env: ambiente(m, '#4a3aff', '#ff5ad0', '#1a1068', [[5, 5, 5, 2, '#fff', 5]]), he: ['#a8b8ff', '#c04ab0', .62], ke: ['#fff0ff', 1.45, [-6, 12, 9]], co: ['#5ae0ff', .8], exp: .84 },
        c: { env: ambiente(m, '#6a50e0', '#ffb890', '#b86a40', [[5, 5, 5, 2, '#fff', 5]]), he: ['#c8a8ff', '#a86a4a', .5], ke: ['#ffe2bc', 1.35, [-9, 13, 6]], co: ['#ffc070', .6], exp: .84 } };
    const he = new T.HemisphereLight(), ke = new T.DirectionalLight(); ke.castShadow = true; ke.shadow.mapSize.set(2048, 2048); ke.shadow.bias = -.0006; ke.shadow.normalBias = .03; s.add(he, ke, ke.target);
    const A = {}; for (const q of ['santi', 'vale', 'taco', 'bruno', 'mama']) A[q] = await Actor.carga(q); const { santi, vale, taco, bruno, mama } = A; for (const q in A) s.add(A[q].g);
    const gente = new Gente(34), ch = new Chispas(620), on = onda(), on2 = onda('#ff8ae0'); s.add(gente.g, ch.g, on, on2);
    // ---------- utilería ----------
    const caja = f => { const o = new Obra(); f(o); return piezas(o.L); }, palBase = caja(o => { o.cil([0, .6, 0], 2.6, 1.2, '#3a1a7a'); o.cil([0, 1.3, 0], 2.2, .5, '#ffc02a', 'Metal'); o.caja([0, 3, 0], [1.9, 3.4, 1.5], '#e0338a'); o.caja([0, 4.8, 0], [2.2, .5, 1.8], '#ffc02a', 'Metal'); o.caja([0, 3.1, .8], [1.2, 1.2, .2], '#ffe08a', 'Neon'); }), palo = caja(o => { o.cil([0, 1.6, 0], .5, 3.4, '#ffd23a', 'Metal'); o.bola([0, 3.7, 0], 1.5, '#ff2a3a'); }); const pal = new T.Group(); pal.add(palBase, palo); palo.position.y = 4.9 * K; car.s.add(pal); pal.position.set(...car.lugar(0, 2.5));
    const maletin = caja(o => { o.caja([0, 0, 0], [3, 2.1, .9], '#7a3a1a'); o.caja([0, 0, 0], [3.1, .3, 1], '#ffc02a', 'Metal'); for (const x of [-1, 1]) o.caja([x * 1.35, 0, 0], [.35, 2.2, 1], '#5a2810'); o.caja([0, 1.3, 0], [1.1, .25, .3], '#ffc02a', 'Metal'); for (const x of [-.45, .45]) o.caja([x, 1.15, 0], [.2, .4, .3], '#ffc02a', 'Metal'); }); s.add(maletin);
    const letrero = caja(o => { for (const x of [-3.4, 3.4]) { o.cil([x, 4, 0], .6, 8, '#7a4ad0'); o.bola([x, 8.3, 0], 1, '#ffd23a', 'Metal'); } o.caja([0, 5.8, 0], [7.8, 4.6, .5], '#ffc02a', 'Metal'); o.caja([0, 5.8, .1], [7.2, 4, .5], '#2a0e4a'); for (let i = 0; i < 9; i++) for (const y of [3.7, 7.9]) o.bola([-3.5 + i * .875, y, .3], .36, '#fff0b0', 'Neon'); }); { const c = document.createElement('canvas'); c.width = 1024; c.height = 576; const g = c.getContext('2d'); g.textAlign = 'center'; g.fillStyle = '#ff3a5a'; g.font = '128px titulo'; g.fillText('¡PELIGRO!', 512, 150); g.fillStyle = '#ffe9a8'; g.font = '116px titulo'; g.fillText('3 VUELTAS', 512, 320); g.fillText('Y TE QUEDAS', 512, 470); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; const q = new T.Mesh(new T.PlaneGeometry(7 * K, 3.9 * K), new T.MeshBasicMaterial({ map: t, transparent: true })); q.position.set(0, 5.8 * K, .37 * K); letrero.add(q); } s.add(letrero);
    const mano = (() => { const o = new Obra(); o.caja([0, 0, 0], [26, 9, 22], '#c79bff'); for (const x of [-9.5, -3.2, 3.2, 9.5]) { o.caja([x, 0, 17], [5.4, 7.4, 15], '#c79bff'); o.caja([x, 1, 25.4], [4.4, 6.4, 1.2], '#ff5aa0'); } o.caja([-16, -1, 4], [8, 7, 12], '#c79bff', 'SmoothPlastic', [0, -40, 0]); o.caja([0, 0, -17], [30, 13, 14], '#ffc83a', 'Metal'); o.caja([0, 0, -38], [27, 11, 30], '#e0338a'); return piezas(o.L); })(); s.add(mano);
    const todo = [letrero, maletin, mano, isla, ...rocas, on, on2, gente.g];

    // ---------- director ----------
    const cam = new T.PerspectiveCamera(40, 16 / 9, .08, 900), R = { t: 0, mundo: 'p', foco: V(0, 1, 0) }; let U, sub = [];
    const cerca = (o, d) => { if (o.parent !== d) d.add(o); };
    /** pos y mira en metros; en:'car' = montada en el carrusel */
    const camara = (pos, mira, fov = 40, { roll = 0, tiembla = 0, en = 's' } = {}) => { const t = R.t, a = V(...pos), b = V(...mira); if (en === 'car') { car.s.updateWorldMatrix(true, false); a.applyMatrix4(car.s.matrixWorld); b.applyMatrix4(car.s.matrixWorld); } const q = tiembla; a.x += ruido(t * 9, 1) * .06 * q; a.y += ruido(t * 10, 2) * .07 * q; b.x += ruido(t * 8, 3) * .09 * q; b.y += ruido(t * 9, 4) * .09 * q; cam.position.copy(a); cam.fov = fov; cam.up.set(sen(roll * PI / 180), cosn(roll * PI / 180), 0); cam.lookAt(b); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); R.foco.copy(b); };
    const habla = q => { for (const [i, t0] of R.toma.voces || []) { const h = H[i], t = R.t - t0; if (h.voz === q && t >= 0 && t < h.dur) return mez(h.boca[Math.floor(t * 24)] || 0, h.boca[Math.floor(t * 24) + 1] || 0, (t * 24) % 1); } return 0; };
    /** cara que cambia: emo(t, 'susto', [.5,'culpa'], ...) */
    const emo = (t, a, ...L) => { let c = mezclaCara(a, a, 0); for (const [t0, e, d = .13] of L) if (t > t0) c = mezclaCara(c, e, rebote((t - t0) / d)); return c; };
    const act = (a, pos, giro, pose, cara, { en = 's', esc = 1, oro = 0, parp = true } = {}) => { cerca(a.g, en === 'car' ? car.s : s); a.g.visible = true; a.sombra.visible = true; a.sombra.position.y = .03 - 0; a.en(pos, giro, esc).pose(pose).oro(oro); a.cara(cara, { habla: habla(a.quien), parp: parp ? parpadea(R.t + a.quien.length, 1) : 0, t: R.t }); const c = LUZ[R.mundo].co; a.contorno(c[0], c[1]); };
    const L = car.lugar.bind(car), flash = (k, c = '#fff') => { const q = new T.Color(c); U.flash.value.set(q.r, q.g, q.b, lim(k)); }, golpe = (t, t0, d = .35) => t < t0 ? 0 : (1 - lim((t - t0) / d)) ** 2;
    const agarra = (t, q = 0) => P({ bD: [34 + 4 * sen(t * 9), 74, 0], cD: 30, bI: [60 + 16 * sen(t * 5 + q), -34, 0], cI: 34, tor: [-4, 9 + 3 * sen(t * 3.1), 0], cab: [6, 5 * sen(t * 4.3), 0], cad: [-5, 7 + 2 * sen(t * 2.3), 0], pD: [6, 4, 0], pI: [-8, -6, 0], rD: 12, rI: 16 });
    const fijo = (o, t, h) => ({ ...o, pD: [0, 3, 0], pI: [0, -3, 0], rD: 0, rI: 0 }); // piernas ya hechas de oro
    const polvo = (t, pos, n = 16, x = {}) => ch.rafaga(t, { pos, n, tipo: 'hum', vel: 2.4, sube: .8, grav: -.2, vida: .9, tam: .3, color: ['#e8c8ff', '#c8a8f0', '#fff'], ...x });
    const ESTELA = ['#ffd23a', '#ff7ac8', '#7ae0ff', '#fff'];
    // el parque durante la persecución: el carrusel avanza a 5.4 m/s y arranca los faroles a su paso
    const zc = t => -2 + 5.4 * t, chc = f => z => { const t = (z - 6.2 + 2) / 5.4; return t + f; };
    const parque = (T0, { pers = true, fase = 0, lado = 0 } = {}) => { const z = zc(T0); W.p.anima(T0 + 8, { choque: z0 => chc(0)(z0) + 8 }); car.g.position.set(.25 * sen(T0 * 3), .12 * Math.abs(sen(T0 * 7)), z); car.g.rotation.set(.045 * sen(T0 * 5), 0, .05 * sen(T0 * 4.1)); car.anima(T0, T0 * 2.3 + fase); gente.g.visible = true; if (pers) gente.pon(T0, i => { const la = i % 2 ? 1 : -1, z0 = 3 + i * .95, d = z0 - z; if (d > -6.4 && d < 6.8) { const q = (6.8 - d) / 5.4; return { x: la * (5.2 + 3.6 * q), z: z0 + 2.2 * q, y: Math.max(0, 4.4 * q - 6 * q * q), giro: 180, modo: 'vuela', rx: q * 5, rz: la * q * 3 }; } return d > 0 ? { x: la * (2.2 + lado + 2.6 * azar(i)), z: z0 + Math.max(0, 15 - d) * .45, giro: la * 14, modo: 'huye' } : { x: la * (5.3 + azar(i)), z: z0, giro: -la * 90 + (z0 < z ? 20 * la : 0), modo: 'huye' }; }); for (const q of [0, .14, .28, .42, .56]) polvo((T0 % .7 + q) % .7, [4.6 * sen(q * 30), .2, z + 6.4], 7, { vida: .7, sem: q * 10 }); ch.rafaga(T0 % .5, { pos: [0, .4, z + 6.2], n: 26, vel: 6, sube: 3, vida: .5, tam: .07, color: ['#ffe08a', '#ff9a3a'], sem: Math.floor(T0 / .5) }); };
    const montado = (t, v = 2.3) => car.anima(t, t * v);
    const llamas = t => ch.flota(t, { caja: [26, 11, 26], pos: [car.g.position.x, 4, car.g.position.z], n: 150, vel: [.4, 2.2, .3], tam: .07, color: ['#ffb03a', '#ff6a1a', '#ffe08a'], brillo: 2.4 }), estrellas = t => ch.flota(t, { caja: [28, 14, 28], pos: [0, 4, 0], n: 130, vel: [0, .3, 7], tam: .05, color: ESTELA, brillo: 2.6, largo: 1 });
    const islaEn = (x, y, z) => { isla.visible = true; isla.position.set(x, y, z); };

    const TO = [], toma = (id, mundo, dur, voces, f) => TO.push({ id, mundo, dur, voces, f }), d = i => H[i].dur;
    const roto = () => { palo.visible = false; };
    toma('miniatura', 'g', 1, [], (t) => {
        roto(); W.g.anima(3); car.g.position.set(.6, 1.6, -13.5); car.g.rotation.set(.3, 0, -.24); car.anima(1, .25); ch.flota(1.3, { caja: [20, 12, 14], pos: [0, 2, -4], n: 130, vel: [.4, 2, .3], tam: .07, color: ESTELA, brillo: 2.4 });
        act(vale, [-1.02, 0, 1.5], 16, { ...P({ bD: [28, 112, 0], bI: [88, 30, 0], cD: 12, cI: 10, tor: [-6, 0, 0], cab: [2, 8, 9], cad: [0, 0, 7] }) }, mezclaCara('terror', 'grito', .55), { oro: .6, parp: false }); act(santi, [1.35, 0, 1.0], -30, P({ bD: [86, 4, 0], bI: [60, -100, 0], cD: 6, cI: 30, tor: [-8, 6, 0], cab: [4, -6, -8], cad: [0, 0, -9] }), mezclaCara('panico', 'grito', .5), { parp: false }); act(taco, [.42, 1.75, -1.2], 4, MOV.celebrar(.35), 'panico', { parp: false });
        vale.contorno('#ffe08a', 1.5); santi.contorno('#7ae0ff', 1.5); taco.contorno('#ff9ad8', 1.4);
        ch.rafaga(.32, { pos: [-1.1, 1.2, .9], n: 60, vel: 3.4, sube: 2, grav: 2, vida: 1, tam: .07, color: ['#ffd23a', '#fff0a0', '#ff9a3a'] }); ch.rafaga(.3, { pos: [-1.2, 1.1, .6], n: 30, vel: 4.2, sube: 2, grav: 2, vida: 1, tam: .13, tipo: 'cubo', color: ['#ffc83a', '#ffe08a'] });
        camara([.15, 1.25, 4.55], [.15, 1.33, 0], 40, { roll: -3 }); U.zoom.value = 0; U.sat.value = 1.22; U.vin.value = .25; U.exp.value = .95; });

    let M_ = null; const mundo = k => { if (M_ !== k) { for (const q in W) W[q].g.visible = q === k; M_ = k; } const l = LUZ[k]; s.environment = l.env; he.color.set(l.he[0]); he.groundColor.set(l.he[1]); he.intensity = l.he[2]; ke.color.set(l.ke[0]); ke.intensity = l.ke[1]; R.mundo = k; U.exp.value = l.exp; W.c.llave.visible = k === 'c'; if (k === 'i' || k === 'g') W[k].anima(R.t + 1); };
    const dibuja = (i, t) => {
        const q = R.toma = TO[i]; R.t = t; U = m.u; U.zoom.value = U.ab.value = 0; U.foco.value.set(.5, .5); U.flash.value.set(1, 1, 1, 0); U.vin.value = .3; U.sat.value = 1.14; U.brillo.value = .34; U.tinte.value.set(1, 1, 1); M_ = null; mundo(q.mundo);
        for (const a in A) { A[a].g.visible = false; A[a].oro(0); } for (const o of todo) o.visible = false; car.g.visible = true; car.g.position.set(0, 0, 0); car.g.rotation.set(0, 0, 0); car.a.forEach((a, k) => { a.visible = k !== 0 && k !== 11; a.scale.setScalar(1); }); palo.visible = true; palo.position.set(0, 4.9 * K, 0); palo.rotation.set(0, 0, 0); cerca(maletin, s); ch.limpia();
        q.f(t, t / q.dur); ch.lista(); const l = LUZ[R.mundo].ke[2], f = R.foco, gr = R.mundo === 'c' && q.id !== 'hola-mama' ? 1.7 : 1, n = 13 * gr; ke.position.set(f.x + l[0], Math.max(0, f.y) + l[1] * gr, f.z + l[2]); ke.target.position.copy(f); ke.target.updateMatrixWorld(); Object.assign(ke.shadow.camera, { left: -n, right: n, top: n, bottom: -n, near: .5, far: 60 }); ke.shadow.camera.updateProjectionMatrix();
        for (const a in A) if (A[a].g.visible) A[a].lista(t); m.dibuja(s, cam);
    };
    // ---------- letras ----------
    const VU = { 'lava-salta': 1, 'sin-piso': 2, 'abrazo': 3 };
    const letras = (g) => { // ¡NO SUELTES! con borde triple, como el resto de las miniaturas del canal
        const tx = '¡ES ORO VIVO!', P1 = [['¡JUGUETE!', 300, 0]]; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.lineJoin = 'round'; g.save(); g.translate(985, 1000); g.rotate(-.035);
        for (const [x, z, y] of P1) { g.font = z + 'px titulo'; g.shadowColor = '#000a'; g.shadowBlur = 40; g.lineWidth = 62; g.strokeStyle = '#2a0650'; g.strokeText(x, 0, y + 12); g.shadowBlur = 0; g.lineWidth = 40; g.strokeStyle = '#8a1ae0'; g.strokeText(x, 0, y); g.lineWidth = 16; g.strokeStyle = '#fff'; g.strokeText(x, 0, y); const q = g.createLinearGradient(0, y - z * .8, 0, y); q.addColorStop(0, '#fff6a8'); q.addColorStop(.5, '#ffc81a'); q.addColorStop(.52, '#ffab10'); q.addColorStop(1, '#ff6a10'); g.fillStyle = q; g.fillText(x, 0, y); } g.restore();
    };
    return { tomas: TO, dibuja, letras };
};
