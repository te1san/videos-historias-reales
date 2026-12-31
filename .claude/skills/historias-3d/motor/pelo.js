// Pelo tipo anime: mechones curvos que nacen en la coronilla, siguen la cabeza y caen.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { material, malla, caja, textura } from './personajes.js';
const azar = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
const C = new THREE.Color();
// barrido de seccion lenticular a lo largo de una curva
function mechon(pts, ancho, grueso, c1, c2, c3, centro, afila = 1) {
  const curva = new THREE.CatmullRomCurve3(pts), N = 16, M = 8, pos = [], uv = [], col = [], idx = [];
  const T = new THREE.Vector3(), U = new THREE.Vector3(), S = new THREE.Vector3(), P = new THREE.Vector3();
  for (let i = 0; i <= N; i++) {
    const t = i / N; curva.getPoint(t, P); curva.getTangent(t, T); U.copy(P).sub(centro); U.y *= .35; U.normalize(); S.crossVectors(T, U).normalize(); U.crossVectors(S, T).normalize();
    const perfil = Math.pow(Math.sin(Math.PI * (.16 + .84 * Math.min(1, .12 + t * .88))), .75) * (t > .55 ? Math.pow(1 - (t - .55) / .45, .62 * afila) : 1) + .012;
    for (let j = 0; j <= M; j++) {
      const a = j / M * Math.PI * 2, x = Math.cos(a) * ancho * perfil, y = Math.sin(a) * grueso * perfil + (1 - Math.cos(a) ** 2) * grueso * .25 * perfil;
      pos.push(P.x + S.x * x + U.x * y, P.y + S.y * x + U.y * y, P.z + S.z * x + U.z * y); uv.push(j / M * 2, t);
      const brillo = Math.exp(-(((t - .36) / .1) ** 2)) * .55 + Math.exp(-(((t - .5) / .045) ** 2)) * .3; C.copy(c1).lerp(c2, Math.min(1, t * 1.35)).lerp(c3, brillo * Math.max(0, Math.sin(a) * .5 + .5)); const surco = .72 + .28 * Math.abs(Math.sin(a)); col.push(C.r * surco, C.g * surco, C.b * surco);
    }
  }
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
// superficie de la cabeza (caja redondeada) en la direccion az/polar
const R = new THREE.Vector3(.7, .7, .68);
function craneo(az, ph, k = 1) { const x = Math.sin(ph) * Math.sin(az), y = Math.cos(ph), z = Math.sin(ph) * Math.cos(az), e = 3.4; const r = 1 / Math.pow(Math.abs(x) ** e + Math.abs(y) ** e + Math.abs(z) ** e, 1 / e); return new THREE.Vector3(x * r * R.x * k, y * r * R.y * k, z * r * R.z * k); }
const difAng = (a, b) => Math.atan2(Math.sin(a - b), Math.cos(a - b));

// cada estilo dice, para un azimut (0 = frente), hasta donde baja, cuanto abre y cuanto volumen tiene
const ESTILOS = {
  picos: { n: 26, capas: [[1.05, .1], [.86, .2], [.6, .3]], ancho: .2, raya: .35, fin: f => f > .62 ? .28 : f > -.1 ? -.1 : -.55, abre: .16, sube: .1, punta: .8, raro: .16 },
  bob: { n: 28, capas: [[1, .09], [.97, .15], [.8, .19]], ancho: .185, raya: -.22, fin: f => f > .66 ? .22 : -.86, abre: -.06, sube: 0, punta: .55, raro: .05, bolsa: .16 },
  copete: { n: 26, capas: [[1, .05], [.8, .1]], ancho: .2, raya: 0, fin: f => f > .5 ? .5 : f > -.2 ? .1 : -.5, abre: 0, sube: 0, punta: .7, raro: .06, copete: 1 },
  chongo: { n: 28, capas: [[1, .05], [.86, .09]], ancho: .19, raya: .3, fin: f => f > .55 ? .4 : f > -.2 ? -.05 : -.45, abre: -.1, sube: 0, punta: .9, raro: .04, chongo: 1 },
  largo: { n: 28, capas: [[1, .09], [.97, .14], [.75, .19]], ancho: .2, raya: .15, fin: f => f > .7 ? .2 : -2.0, abre: .06, sube: 0, punta: .8, raro: .16 },
  corto: { n: 24, capas: [[1, .07], [.8, .13]], ancho: .2, raya: -.3, fin: f => f > .6 ? .34 : f > -.1 ? 0 : -.45, abre: .06, sube: .05, punta: .8, raro: .1 },
};
export function hacerPelo(p) {
  const g = new THREE.Group(), h = p.pelo; if (!h || h.estilo === 'calvo') return g;
  const base = new THREE.Color(h.color), c1 = base.clone().multiplyScalar(.7), c2 = new THREE.Color(h.color2 || h.color), c3 = c2.clone().lerp(new THREE.Color('#fff'), .22);
  const r = azar(h.semilla || 11), geos = [], centro = new THREE.Vector3(0, .1, -.05);
  const mat = material('#ffffff', 'pelo', { vertexColors: true, side: THREE.DoubleSide }); mat.roughness = .6; mat.bumpScale = 1.2;
  if (h.estilo === 'chino') {
    const e = new THREE.IcosahedronGeometry(.25, 2), m = material(h.color, 'pelo'); for (let i = 0; i < 60; i++) { const a = i * 2.4, ph = Math.sqrt(i / 60) * 1.75, q = craneo(a, ph, 1.1); if (q.z > .3 && q.y < .35) continue; const b = e.clone(); b.scale(1, .85, 1); b.translate(q.x, q.y + .04, q.z); geos.push(b); }
    g.add(malla(mergeGeometries(geos), m, { tinta: 'fina' })); return g; }
  const E = ESTILOS[h.estilo] || ESTILOS.corto;
  // casquete para que nunca se vea piel entre mechones
  const casco = material(c1.getStyle(), 'pelo'); g.add(malla(caja(1.42, .6, 1.22, .28), casco, { y: .49, z: -.12, tinta: false })); g.add(malla(caja(1.42, 1.0, .74, .26), casco, { y: .18, z: -.4, tinta: false }));
  E.capas.forEach(([largo, alto], capa) => { const n = E.n - capa * 5;
    for (let i = 0; i < n; i++) {
      const az = (i + (capa % 2) * .5) / n * Math.PI * 2 + (r() - .5) * .12, f = Math.cos(az), jl = 1 + (r() - .5) * E.raro * 2; let yFin = E.fin(f); if (capa) yFin = .7 - (.7 - yFin) * largo;
      yFin = .7 - (.7 - yFin) * jl; const k = 1.02 + alto, pts = [];
      const nace = new THREE.Vector3(E.raya * .55, .7 * k, E.copete ? -.25 : -.08); nace.add(new THREE.Vector3(Math.sin(az) * .07, 0, Math.cos(az) * .07)); pts.push(nace);
      const sup = [.42, .72, .98].map(q => craneo(az, q, k)); pts.push(sup[0].lerp(nace, .3).add(new THREE.Vector3(0, .05 + alto * .3 + E.sube * .3 * capa, 0)), sup[1].add(new THREE.Vector3(0, .02, 0))); let u = sup[2]; if (yFin < u.y) pts.push(u);
      const s = craneo(az, 1.45, k), baja = Math.max(0, u.y - yFin), rumbo = difAng(az, 0) + (E.raya > 0 ? -1 : 1) * (f > .5 ? .5 : 0); const ab = E.abre * (.6 + r() * .8);
      if (baja > .9) { pts.push(new THREE.Vector3(s.x * (1.03 + (E.bolsa || 0)), u.y - baja * .4, s.z * (1.03 + (E.bolsa || 0)))); pts.push(new THREE.Vector3(s.x * (1.02 + (E.bolsa || 0) * .9 + ab * .4), u.y - baja * .75, s.z * (1.02 + (E.bolsa || 0) * .9 + ab * .4))); }
      const dx = f > .5 ? (E.raya > 0 ? -.13 : .13) * (1 + r()) : 0; pts.push(new THREE.Vector3(s.x * (1 + ab) + dx, yFin + (E.sube ? E.sube * capa * .32 : 0), s.z * (1 + ab)));
      const mz = r(), a1 = c1.clone().lerp(base, mz * .5), a2 = c2.clone().lerp(base, r() * .8); geos.push(mechon(pts, E.ancho * (.85 + r() * .4), .075, a1, a2, c3, centro, E.punta));
    } });
  if (h.estilo === 'picos') for (let i = 0; i < 24; i++) { const a = i * 2.4, q = Math.sqrt((i + .5) / 24) * .6, b = new THREE.Vector3(Math.sin(a) * q, .72 - q * .12, Math.cos(a) * q * .95 - .05), o = new THREE.Vector3(Math.sin(a) * q * .62 + .07, .3 + r() * .14 - q * .16, Math.cos(a) * q * .55 + .06), P = (t, dy) => b.clone().addScaledVector(o, t).add(new THREE.Vector3(0, dy, 0)); geos.push(mechon([b.clone().add(new THREE.Vector3(0, -.14, 0)), P(.4, 0), P(.8, .02), P(1.25, -.03)], .19 + r() * .04, .1, c1.clone().lerp(base, .6), c2, c3, centro, .85)); }
  if (E.copete) for (let i = 0; i < 9; i++) { const x = (i - 4) * .145, w = 1 - Math.abs(i - 4) * .06, lift = .34 * w + r() * .05; geos.push(mechon([new THREE.Vector3(x * .8, .62, .56), new THREE.Vector3(x * 1.05 + .03, .9, .84 * w), new THREE.Vector3(x * 1.15 + .1, .88 + lift, .7 * w), new THREE.Vector3(x * 1.05 + .16, .86 + lift, .25), new THREE.Vector3(x * .8 + .16, .8, -.3)], .17, .11, base, c2, c3, centro, .8)); }
  if (E.chongo) { for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, q = .4, o = new THREE.Vector3(0, 1.08, -.22), P = (t, rad) => new THREE.Vector3(o.x + Math.cos(a + t * .9) * rad, o.y - .34 + t * .72, o.z + Math.sin(a + t * .9) * rad); geos.push(mechon([P(0, .22), P(.3, q), P(.65, q), P(1, .06)], .13, .07, a % 1 > .5 ? c2 : base, c2, c3, o, .5)); } g.add(malla(new THREE.SphereGeometry(.36, 16, 12), casco, { y: 1.08, z: -.22, tinta: false })); g.add(malla(new THREE.TorusGeometry(.27, .1, 8, 20), material(h.liga || '#ff5a8a'), { y: .8, z: -.2, rx: 1.45, tinta: 'fina' })); }
  g.add(malla(mergeGeometries(geos), mat, { tinta: 'pelo' })); return g;
}
