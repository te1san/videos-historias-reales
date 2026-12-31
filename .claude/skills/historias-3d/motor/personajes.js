// Avatares de bloques: geometria redondeada, telas con textura y caras dibujadas en canvas.
import * as THREE from 'three';
import { hacerPelo } from './pelo.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const cacheTex = new Map();
export function textura(clave, w, h, dibujar, repetir) {
  if (cacheTex.has(clave)) return cacheTex.get(clave);
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  dibujar(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  if (repetir) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repetir); }
  cacheTex.set(clave, t); return t;
}
const azar = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
function ruido(tipo) {
  return textura('ruido-' + tipo, 128, 128, (g, w, h) => {
    const r = azar(7); g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
    if (tipo === 'tejido') for (let y = 0; y < h; y += 8) for (let x = 0; x < w; x += 8) {
      g.strokeStyle = '#d0d0d0'; g.lineWidth = 2.4; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 4, y + 7); g.lineTo(x + 8, y); g.stroke();
      g.strokeStyle = '#303030'; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y + 3); g.lineTo(x + 4, y + 10); g.lineTo(x + 8, y + 3); g.stroke(); }
    else if (tipo === 'mezclilla') for (let i = -h; i < w; i += 4) { g.strokeStyle = r() > .5 ? '#a8a8a8' : '#5c5c5c'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(i, 0); g.lineTo(i + h, h); g.stroke(); }
    else if (tipo === 'pelo') for (let i = 0; i < 260; i++) { const v = 70 + r() * 150 | 0; g.strokeStyle = `rgb(${v},${v},${v})`; g.lineWidth = .6 + r() * 1.6; const x = r() * w; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + 5, h * .3, x - 5, h * .6, x + 2, h); g.stroke(); }
    else for (let i = 0; i < 2600; i++) { const v = 95 + r() * 66 | 0; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(r() * w, r() * h, 1.5, 1.5); }
  }, tipo === 'pelo' ? [2, 1] : [3, 3]);
}
export function material(color, tipo = 'liso', extra = {}) {
  const base = { liso: { roughness: .55 }, piel: { roughness: .6, bump: 'piel', b: .25 }, tejido: { roughness: .95, bump: 'tejido', b: 2.2 }, mezclilla: { roughness: .9, bump: 'mezclilla', b: 1.2 }, pelo: { roughness: .42, bump: 'pelo', b: 2.4 }, metal: { roughness: .25, metalness: .75 } }[tipo];
  const m = new THREE.MeshStandardMaterial({ color, roughness: base.roughness, metalness: base.metalness || 0, ...extra });
  if (base.bump) { m.bumpMap = ruido(base.bump); m.bumpScale = base.b; }
  return m;
}
// contorno de tinta: copia invertida, un poco inflada
function matTinta(grosor) {
  const m = new THREE.MeshBasicMaterial({ color: 0x17121c, side: THREE.BackSide });
  m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\n transformed += normalize(normal) * ${grosor.toFixed(3)};`); };
  m.customProgramCacheKey = () => 'tinta' + grosor; return m;
}
const TINTA = matTinta(.02), TINTA_FINA = matTinta(.012), TINTA_PELO = matTinta(.011);
export function malla(geo, mat, { x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s, tinta = true } = {}) {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
  if (s) Array.isArray(s) ? m.scale.set(...s) : m.scale.setScalar(s);
  m.castShadow = m.receiveShadow = true;
  if (tinta) { const t = new THREE.Mesh(geo, tinta === 'pelo' ? TINTA_PELO : tinta === 'fina' ? TINTA_FINA : TINTA); m.add(t); }
  return m;
}
export const caja = (w, h, d, r = .12) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.01, h / 2.01, d / 2.01));
// caja de tela con dibujo solo al frente
function cajaFrente(w, h, d, r, mat, frente) {
  const g = malla(caja(w, h, d, r), mat);
  if (frente) { const p = new THREE.Mesh(new THREE.PlaneGeometry(w - r * .9, h - r * .5), new THREE.MeshStandardMaterial({ map: frente, transparent: true, roughness: .9, bumpMap: mat.bumpMap, bumpScale: 1.4, polygonOffset: true, polygonOffsetFactor: -2 })); p.position.z = d / 2 + .006; p.receiveShadow = true; g.add(p); }
  return g;
}

// ---------- caras ----------
const CARAS = {
  neutral: {}, feliz: { boca: 'sonrisa', ceja: -.05 }, risa: { ojo: 'arco', boca: 'abierta', ceja: -.12 },
  triste: { ceja: .28, boca: 'mueca', parpado: .25 }, llora: { ceja: .35, boca: 'onda', ojo: 'cerrado', lagrima: 1 },
  enojo: { ceja: -.38, boca: 'dientes', bajo: 1 }, susto: { pupila: .5, boca: 'o', ceja: .1, alto: 1, grande: 1.15 },
  pena: { boca: 'onda', rubor: 1, ceja: .22, lado: .5 }, duda: { ceja: .05, una: 1, boca: 'lado' },
  orgullo: { parpado: .42, boca: 'lado', ceja: -.1 }, dormido: { ojo: 'cerrado', boca: 'chica' },
  amor: { ojo: 'corazon', boca: 'sonrisa', rubor: 1 }, serio: { parpado: .32, boca: 'recta' }, malvado: { ceja: -.35, parpado: .2, boca: 'sonrisa', bajo: 1 },
};
export const EXPRESIONES = Object.keys(CARAS);
function dibujarCara(g, W, p, expr, habla, parpadeo) {
  const c = CARAS[expr] || {}, u = W / 256, f = p.cara || {}; g.clearRect(0, 0, W, W); g.save(); g.scale(u, u); g.lineCap = g.lineJoin = 'round';
  const tinta = '#1d1520', sep = f.separacion || 50, ey = 118, rx = (f.ojoAncho || 23) * (c.grande || 1), ry = (f.ojoAlto || 32) * (c.grande || 1);
  if (f.rubor || c.rubor) { g.fillStyle = `rgba(255,90,100,${c.rubor ? .5 : .24})`; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(128 + s * 76, 156, 19, 11, 0, 0, 7); g.fill(); } }
  if (f.pecas) { g.fillStyle = 'rgba(150,75,40,.6)'; for (const s of [-1, 1]) for (const [a, b] of [[60, 146], [70, 152], [80, 145]]) { g.beginPath(); g.arc(128 + s * a, b, 2.4, 0, 7); g.fill(); } }
  if (f.arrugas) { g.strokeStyle = 'rgba(120,70,60,.45)'; g.lineWidth = 2.5; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(128 + s * 40, 160); g.quadraticCurveTo(128 + s * 52, 176, 128 + s * 46, 192); g.stroke(); } }
  for (const s of [-1, 1]) {
    const x = 128 + s * sep; g.strokeStyle = tinta; g.fillStyle = tinta; g.lineWidth = 6;
    if (c.ojo === 'corazon') { g.fillStyle = '#ff3b64'; g.beginPath(); g.moveTo(x, ey + 24); g.bezierCurveTo(x - 42, ey - 4, x - 20, ey - 32, x, ey - 10); g.bezierCurveTo(x + 20, ey - 32, x + 42, ey - 4, x, ey + 24); g.fill(); g.lineWidth = 3; g.stroke(); }
    else if (c.ojo === 'arco') { g.beginPath(); g.arc(x, ey + 12, 20, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); }
    else if (c.ojo === 'cerrado' || parpadeo) { g.beginPath(); g.arc(x, ey - 6, 20, Math.PI * .12, Math.PI * .88); g.stroke(); }
    else {
      g.save(); g.beginPath(); g.ellipse(x, ey, rx, ry, 0, 0, 7); g.fillStyle = '#fff'; g.fill(); g.clip();
      const k = c.pupila || 1, px = x - s * 2 + (c.lado || 0) * 10, py = ey + 3; const gr = g.createLinearGradient(0, py - 20, 0, py + 20); gr.addColorStop(0, '#20151c'); gr.addColorStop(1, p.ojos || '#7a4a22');
      g.fillStyle = gr; g.beginPath(); g.ellipse(px, py, rx * .78 * k, ry * .8 * k, 0, 0, 7); g.fill();
      g.fillStyle = '#120c12'; g.beginPath(); g.ellipse(px, py, rx * .38 * k, ry * .42 * k, 0, 0, 7); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.arc(px - 5 * k, py - 9 * k, 5.5 * k, 0, 7); g.fill(); g.beginPath(); g.arc(px + 6 * k, py + 8 * k, 2.6 * k, 0, 7); g.fill();
      if (c.parpado) { g.fillStyle = p.piel; g.fillRect(x - 40, ey - ry - 2, 80, ry * 2 * c.parpado + 2); }
      g.restore(); const arriba = ey - ry + (c.parpado ? ry * 2 * c.parpado : 0);
      g.lineWidth = 6; g.beginPath(); if (c.parpado) { g.moveTo(x - rx, arriba); g.lineTo(x + rx, arriba); } else g.ellipse(x, ey, rx, ry, 0, Math.PI * 1.08, Math.PI * 1.92); g.stroke();
      if (f.pestanas) { g.lineWidth = 4.5; for (const k2 of [0, 1]) { g.beginPath(); g.moveTo(x + s * (rx - 3 - k2 * 5), arriba + 10 - k2 * 7); g.lineTo(x + s * (rx + 9 - k2 * 5), arriba + 1 - k2 * 9); g.stroke(); } }
    }
    if (c.lagrima) { g.fillStyle = '#6cc9ff'; g.beginPath(); g.moveTo(x + s * 6, ey + 14); g.quadraticCurveTo(x + s * 20, ey + 52, x + s * 6, ey + 58); g.quadraticCurveTo(x - s * 8, ey + 52, x + s * 6, ey + 14); g.fill(); }
    if (!f.sinCejas) { const a = (c.ceja || 0), yb = ey - ry - 14 - (c.alto || 0) * 9 + (c.bajo || 0) * 9 - ((c.una && s > 0) ? 13 : 0); g.strokeStyle = p.cejas || p.pelo?.color || '#333'; g.lineWidth = f.cejaGrosor || 9; g.beginPath(); g.moveTo(x - s * 19, yb - a * 34); g.quadraticCurveTo(x, yb - 6, x + s * 21, yb + a * 28); g.stroke(); }
  }
  if (!f.sinNariz) { g.fillStyle = 'rgba(120,50,30,.3)'; g.beginPath(); g.ellipse(128, 150, 6, 4, 0, 0, 7); g.fill(); }
  const by = f.bocaY || 184, an = f.bocaAncho || 1; g.strokeStyle = tinta; g.lineWidth = 6; g.beginPath();
  const abierta = (w, h, dientes = true) => { g.beginPath(); g.moveTo(128 - w, by - h * .35); g.quadraticCurveTo(128, by - h * .1, 128 + w, by - h * .35); g.bezierCurveTo(128 + w, by + h, 128 - w, by + h, 128 - w, by - h * .35); g.fillStyle = '#5b1424'; g.fill(); g.save(); g.clip(); g.fillStyle = '#ff7b86'; g.beginPath(); g.ellipse(128, by + h * .75, w * .7, h * .5, 0, 0, 7); g.fill(); if (dientes) { g.fillStyle = '#fff'; g.fillRect(128 - w, by - h * .5, w * 2, h * .38); } g.restore(); g.beginPath(); g.moveTo(128 - w, by - h * .35); g.quadraticCurveTo(128, by - h * .1, 128 + w, by - h * .35); g.bezierCurveTo(128 + w, by + h, 128 - w, by + h, 128 - w, by - h * .35); g.lineWidth = 5; g.stroke(); };
  if (habla > 0) abierta((17 + habla * 4) * an, 9 + habla * 11, habla > 1);
  else switch (c.boca) {
    case 'sonrisa': g.moveTo(128 - 26 * an, by - 5); g.quadraticCurveTo(128, by + 17, 128 + 26 * an, by - 5); g.stroke(); break;
    case 'abierta': abierta(30 * an, 34); break;
    case 'o': g.ellipse(128, by + 4, 13, 18, 0, 0, 7); g.fillStyle = '#5b1424'; g.fill(); g.stroke(); break;
    case 'mueca': g.moveTo(104, by + 8); g.quadraticCurveTo(128, by - 11, 152, by + 8); g.stroke(); break;
    case 'onda': g.moveTo(102, by); g.bezierCurveTo(112, by - 11, 118, by + 11, 128, by); g.bezierCurveTo(138, by - 11, 144, by + 11, 154, by); g.stroke(); break;
    case 'dientes': g.rect(102, by - 10, 52, 20); g.fillStyle = '#fff'; g.fill(); g.stroke(); g.lineWidth = 3; for (const x of [115, 128, 141]) { g.moveTo(x, by - 10); g.lineTo(x, by + 10); } g.moveTo(102, by); g.lineTo(154, by); g.stroke(); break;
    case 'lado': g.moveTo(112, by + 2); g.quadraticCurveTo(136, by + 9, 151, by - 8); g.stroke(); break;
    case 'chica': g.arc(128, by, 6, 0, 7); g.stroke(); break;
    case 'recta': g.moveTo(108, by); g.lineTo(148, by); g.stroke(); break;
    default: g.moveTo(128 - 16 * an, by - 1); g.quadraticCurveTo(128, by + 7, 128 + 16 * an, by - 1); g.stroke();
  }
  if (f.bigote) { g.fillStyle = f.bigote; g.beginPath(); g.moveTo(128, by - 20); g.bezierCurveTo(105, by - 34, 82, by - 12, 74, by - 22); g.bezierCurveTo(82, by + 8, 112, by + 4, 128, by - 7); g.bezierCurveTo(144, by + 4, 174, by + 8, 182, by - 22); g.bezierCurveTo(174, by - 12, 151, by - 34, 128, by - 20); g.fill(); }
  g.restore();
}
function hacerCara(p, tam, y, z) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(tam, tam), new THREE.MeshStandardMaterial({ transparent: true, roughness: .5, polygonOffset: true, polygonOffsetFactor: -4 }));
  m.position.set(0, y, z); m.receiveShadow = true;
  m.poner = (e, h, b) => { m.material.map = textura(`cara|${p.id}|${e}|${h}|${b}`, 512, 512, (g, w) => dibujarCara(g, w, p, e, h, b)); };
  m.poner('neutral', 0, false); return m;
}

// ---------- ropa ----------
function frenteRopa(p) {
  const r = p.ropa; return textura('ropa|' + p.id, 512, 512, (g, W) => {
    g.lineJoin = g.lineCap = 'round'; const osc = 'rgba(20,14,24,.75)';
    if (r.tipo === 'chamarra' || r.tipo === 'saco') {
      const saco = r.tipo === 'saco'; g.fillStyle = r.camisa || '#fff'; g.beginPath(); if (saco) { g.moveTo(150, 0); g.lineTo(256, 330); g.lineTo(362, 0); } else { g.moveTo(178, 0); g.lineTo(196, 512); g.lineTo(316, 512); g.lineTo(334, 0); } g.fill(); g.strokeStyle = osc; g.lineWidth = 6; g.stroke();
      if (saco) { g.fillStyle = r.corbata || '#c33'; g.beginPath(); g.moveTo(232, 8); g.lineTo(280, 8); g.lineTo(268, 46); g.lineTo(290, 215); g.lineTo(256, 268); g.lineTo(222, 215); g.lineTo(244, 46); g.closePath(); g.fill(); g.lineWidth = 5; g.stroke(); g.fillStyle = r.color; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(256 + s * 96, 0); g.lineTo(256 + s * 150, 90); g.lineTo(256 + s * 100, 120); g.lineTo(256, 335); g.lineTo(256 + s * 60, 100); g.closePath(); g.fill(); g.stroke(); } g.beginPath(); g.moveTo(256, 335); g.lineTo(256, 512); g.stroke(); g.fillStyle = r.botones || '#e8b84a'; for (const y of [370, 440]) { g.beginPath(); g.arc(282, y, 13, 0, 7); g.fill(); g.stroke(); } }
      else { g.fillStyle = '#f3e9cf'; for (let i = 0; i < 4; i++) for (const x of [160, 352]) { g.beginPath(); g.arc(x, 90 + i * 100, 9, 0, 7); g.fill(); } g.strokeStyle = r.detalle; g.lineWidth = 16; g.beginPath(); g.moveTo(0, 470); g.lineTo(196, 470); g.moveTo(316, 470); g.lineTo(512, 470); g.stroke(); }
    }
    if (r.tipo === 'overol') { g.fillStyle = r.overol; g.fillRect(96, 190, 320, 330); g.strokeStyle = osc; g.lineWidth = 7; g.strokeRect(96, 190, 320, 340); g.fillStyle = r.overol; for (const x of [104, 356]) { g.fillRect(x, 0, 52, 210); g.strokeRect(x, -8, 52, 218); g.fillStyle = '#f0c040'; g.beginPath(); g.arc(x + 26, 216, 17, 0, 7); g.fill(); g.stroke(); g.fillStyle = r.overol; } g.strokeStyle = 'rgba(255,220,150,.9)'; g.setLineDash([12, 9]); g.lineWidth = 4; g.strokeRect(170, 270, 172, 130); g.setLineDash([]); }
    if (r.tipo === 'pants') { g.strokeStyle = '#fff'; g.lineWidth = 9; g.beginPath(); g.moveTo(256, 0); g.lineTo(256, 512); g.stroke(); g.lineWidth = 22; g.strokeStyle = r.detalle; g.beginPath(); g.moveTo(0, 130); g.lineTo(256, 215); g.lineTo(512, 130); g.stroke(); }
    if (r.tipo === 'chaleco') { g.fillStyle = r.camisa || '#fff'; g.beginPath(); g.moveTo(160, 0); g.lineTo(256, 190); g.lineTo(352, 0); g.fill(); g.strokeStyle = osc; g.lineWidth = 6; g.stroke(); g.strokeStyle = r.detalle; g.lineWidth = 9; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(0, 240 + i * 70); g.lineTo(512, 240 + i * 70); g.stroke(); } }
    if (r.tipo === 'rayas') { g.fillStyle = r.detalle; for (let i = 0; i < 4; i++) g.fillRect(0, 60 + i * 120, 512, 52); }
    if (r.letra) { g.font = '700 150px Fredoka'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 22; g.strokeStyle = r.detalle2 || '#fff'; g.strokeText(r.letra, r.letraX || 422, 200); g.fillStyle = r.detalle; g.fillText(r.letra, r.letraX || 422, 200); }
  });
}

// ---------- humano ----------
function humano(p) {
  const raiz = new THREE.Group(), cuerpo = new THREE.Group(); raiz.add(cuerpo); const r = p.ropa;
  const piel = material(p.piel, 'piel'), tela = material(r.color, r.textura || 'tejido'), manga = material(r.mangas || r.color, r.textura || 'tejido');
  const pant = material(r.pantalon || '#334', r.pantalonTextura || 'mezclilla'), zap = material(r.zapatos || '#fff'), suela = material(r.suela || '#e9e4da');
  const cadera = new THREE.Group(); cadera.position.y = 2; cuerpo.add(cadera);
  const torso = cajaFrente(2, 2, 1.02, .07, tela, frenteRopa(p)); torso.position.y = 1; cadera.add(torso);
  if (r.tipo === 'chamarra' || r.tipo === 'pants') cadera.add(malla(caja(2.06, .24, 1.08, .1), material(r.detalle, 'tejido'), { y: .12, tinta: 'fina' }));
  if (r.tipo === 'overol') { cadera.add(malla(caja(2.05, .8, 1.07, .12), material(r.overol, 'mezclilla'), { y: .3 })); cadera.add(malla(caja(2.12, .22, 1.14, .08), material('#8a5226'), { y: .45, tinta: 'fina' })); cadera.add(malla(caja(.5, .6, .3, .08), material('#a4642f'), { x: -.72, y: .2, z: .58, tinta: 'fina' })); cadera.add(malla(new THREE.CylinderGeometry(.05, .05, .5, 8), material('#f0c040'), { x: -.82, y: .62, z: .6, tinta: 'fina' })); cadera.add(malla(new THREE.CylinderGeometry(.05, .05, .42, 8), material('#e4483c'), { x: -.62, y: .6, z: .6, tinta: 'fina' })); }
  if (r.tipo === 'chamarra') { const m = material(r.detalle, 'tejido'); cadera.add(malla(new THREE.TorusGeometry(.62, .13, 8, 26, 5.0), m, { y: 2.0, z: -.02, rx: 1.5, rz: 2.2, s: [1.1, .82, 1], tinta: 'fina' })); }
  if (r.tipo === 'saco' || r.tipo === 'chaleco') for (const s of [-1, 1]) cadera.add(malla(caja(.52, .1, .42, .04), material(r.camisa || '#fff', 'tejido'), { x: s * .32, y: 1.98, z: .4, rx: .75, rz: -s * .5, ry: s * .35, tinta: 'fina' }));
  if (r.capucha) cadera.add(malla(new THREE.TorusGeometry(.6, .2, 10, 22), tela, { y: 2.02, z: -.1, rx: 1.45, s: [1.1, .85, 1] }));
  const extremidad = (x, y, mat, mano, esBrazo) => { const g = new THREE.Group(); g.position.set(x, y, 0);
    if (esBrazo) { g.add(malla(caja(.97, 1.62, .98, .07), mat, { y: -.6 })); g.add(malla(caja(1.0, .2, 1.01, .05), material(r.puno || r.detalle || r.color, 'tejido'), { y: -1.34, tinta: 'fina' })); g.add(malla(caja(.93, .5, .94, .09), mano, { y: -1.66 })); }
    else { g.add(malla(caja(.985, 1.62, .98, .06), mat, { y: -.78 })); g.add(malla(caja(1.0, .38, 1.2, .12), zap, { y: -1.72, z: .13 })); g.add(malla(caja(1.03, .14, 1.32, .06), suela, { y: -1.93, z: .13, tinta: 'fina' })); }
    return g; };
  const bR = extremidad(-1.5, 1.72, manga, piel, 1), bL = extremidad(1.5, 1.72, manga, piel, 1); cadera.add(bR, bL);
  const pR = extremidad(-.51, 2, pant, null), pL = extremidad(.51, 2, pant, null); cuerpo.add(pR, pL);
  const cabeza = new THREE.Group(); cabeza.position.y = 2; cadera.add(cabeza);
  const cr = new THREE.Group(); cr.position.y = .8; cr.scale.setScalar(p.cabeza || 1.24); cabeza.add(cr);
  cr.add(malla(caja(1.36, 1.3, 1.28, .3), piel)); for (const s of [-1, 1]) cr.add(malla(new THREE.SphereGeometry(.17, 12, 10), piel, { x: s * .71, y: -.06, s: [.6, 1, .8], tinta: 'fina' }));
  const cara = hacerCara(p, 1.24, -.09, .648); cr.add(cara); const pelo = hacerPelo(p); cr.add(pelo);
  for (const a of p.accesorios || []) {
    if (a.tipo === 'audifonos') { const m = material(a.color); cadera.add(malla(new THREE.TorusGeometry(.72, .09, 10, 26, 4.2), m, { y: 2.06, z: .02, rx: 1.4, rz: 2.62, tinta: 'fina' })); for (const s of [-1, 1]) cadera.add(malla(new THREE.CylinderGeometry(.27, .27, .2, 20), m, { x: s * .55, y: 1.92, z: .6, rx: 1.35, rz: -s * .3, tinta: 'fina' })); }
    if (a.tipo === 'lentes') { const m = material(a.color), v = new THREE.MeshStandardMaterial({ color: a.vidrio || a.color, transparent: true, opacity: a.opacidad ?? .55, roughness: .1 }); for (const s of [-1, 1]) { cr.add(malla(new THREE.TorusGeometry(.27, .05, 8, 24), m, { x: s * .32, y: .04, z: .7, tinta: 'fina' })); const d = new THREE.Mesh(new THREE.CircleGeometry(.26, 24), v); d.position.set(s * .32, .04, .7); cr.add(d); cr.add(malla(caja(.05, .06, .7, .02), m, { x: s * .72, y: .06, z: .36, tinta: false })); } cr.add(malla(caja(.12, .06, .06, .02), m, { y: .06, z: .71, tinta: false })); }
    if (a.tipo === 'broche') cr.add(malla(caja(.34, .1, .08, .03), material(a.color), { x: .5, y: .5, z: .72, rz: -.5, tinta: 'fina' }));
    if (a.tipo === 'goggles') { const m = material(a.color); cr.add(malla(caja(1.62, .15, 1.6, .07), material('#2a2430'), { y: .55, tinta: 'fina' })); for (const s of [-1, 1]) { cr.add(malla(new THREE.CylinderGeometry(.25, .28, .2, 20), m, { x: s * .3, y: .6, z: .84, rx: 1.4, tinta: 'fina' })); cr.add(malla(new THREE.CylinderGeometry(.19, .19, .22, 20), material('#9af0ff', 'liso', { roughness: .1 }), { x: s * .3, y: .6, z: .86, rx: 1.4, tinta: false })); } }
    if (a.tipo === 'aretes') for (const s of [-1, 1]) cr.add(malla(new THREE.TorusGeometry(.13, .035, 8, 18), material(a.color, 'metal'), { x: s * .76, y: -.3, tinta: 'fina' }));
    if (a.tipo === 'cadena') cadera.add(malla(new THREE.TorusGeometry(.5, .05, 8, 28), material(a.color, 'metal'), { y: 1.82, z: .42, rx: .5, tinta: 'fina' }));
    if (a.tipo === 'silbato') { cadera.add(malla(caja(.3, .2, .16, .06), material('#e8b84a', 'metal'), { y: 1.1, z: .62, tinta: 'fina' })); }
    if (a.tipo === 'mochila') { cadera.add(malla(caja(1.4, 1.6, .7, .25), material(a.color, 'tejido'), { y: 1.05, z: -.85 })); }
    if (a.tipo === 'capa') cadera.add(malla(caja(2.3, 3, .12, .05), material(a.color, 'tejido'), { y: .4, z: -.72, rx: .12 }));
    if (a.tipo === 'corona') { const m = material('#ffcb3d', 'metal'); cr.add(malla(new THREE.CylinderGeometry(.62, .56, .26, 20, 1), m, { y: 1.0, tinta: 'fina' })); for (let i = 0; i < 7; i++) { const q = i / 7 * 6.283; cr.add(malla(new THREE.ConeGeometry(.15, .36, 6), m, { x: Math.cos(q) * .54, y: 1.27, z: Math.sin(q) * .54, tinta: 'fina' })); } }
  }
  raiz.userData = { p, tipo: 'humano', cuerpo, cadera, cabeza, cara, bR, bL, pR, pL, mano: bR, alto: 5.2, ojosY: 4.75 };
  raiz.scale.setScalar(p.escala || 1); return raiz;
}
// ---------- ajolote ----------
function ajolote(p) {
  const raiz = new THREE.Group(), cuerpo = new THREE.Group(); raiz.add(cuerpo); const piel = material(p.piel, 'piel'), bran = material(p.branquias, 'piel'), saco = material(p.ropa.color, 'tejido');
  const cadera = new THREE.Group(); cadera.position.y = .35; cuerpo.add(cadera);
  cadera.add(cajaFrente(1.05, 1.0, .8, .22, saco, frenteRopa(p))); cadera.children[0].position.y = .5; cadera.add(malla(caja(.95, .4, .76, .18), piel, { y: -.05 }));
  const cola = new THREE.Group(); cola.position.set(0, .05, -.35); cola.add(malla(caja(.34, .6, 1.1, .16), piel, { z: -.5 })); cola.add(malla(caja(.12, .85, 1.0, .05), bran, { z: -.62, y: .06, tinta: 'fina' })); cadera.add(cola);
  const miembro = (x, y, l, m) => { const g = new THREE.Group(); g.position.set(x, y, 0); g.add(malla(caja(.34, l, .36, .13), m, { y: -l / 2 + .08 })); g.add(malla(new THREE.SphereGeometry(.18, 12, 10), piel, { y: -l + .06, tinta: 'fina' })); return g; };
  const bR = miembro(-.64, .86, .62, saco), bL = miembro(.64, .86, .62, saco); cadera.add(bR, bL); const pR = miembro(-.28, -.05, .4, piel), pL = miembro(.28, -.05, .4, piel); cadera.add(pR, pL);
  const cabeza = new THREE.Group(); cabeza.position.y = 1.0; cadera.add(cabeza); const cr = new THREE.Group(); cr.position.y = .62; cabeza.add(cr);
  cr.add(malla(caja(2.05, 1.3, 1.35, .5), piel)); const gills = [];
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const g = new THREE.Group(); g.position.set(s * .92, .38 - i * .34, -.28); g.rotation.z = -s * (.75 + i * .5); const c = new THREE.ConeGeometry(.15, 1.0, 8); c.translate(0, .46, 0); g.add(malla(c, bran, { tinta: 'fina' })); for (let k = 0; k < 5; k++) for (const q of [-1, 1]) g.add(malla(new THREE.SphereGeometry(.1, 8, 6), bran, { x: q * (.17 - k * .014), y: .2 + k * .16, s: [1.35, .6, .6], rz: q * .6, tinta: 'fina' })); cr.add(g); gills.push(g); }
  const cara = hacerCara(p, 1.36, -.02, .684); cr.add(cara);
  const maletin = new THREE.Group(); maletin.add(malla(caja(.66, .48, .2, .07), material('#8a5226'), { y: -.8 })); maletin.add(malla(new THREE.TorusGeometry(.13, .035, 6, 14, Math.PI), material('#54300f'), { y: -.56, tinta: 'fina' })); maletin.add(malla(caja(.12, .1, .04, .02), material('#e8b84a', 'metal'), { y: -.72, z: .11, tinta: false })); bL.add(maletin);
  raiz.userData = { p, tipo: 'ajolote', cuerpo, cadera, cabeza, cara, bR, bL, pR, pL, mano: bR, cola, gills, alto: 2.4, ojosY: 1.95 };
  raiz.scale.setScalar(p.escala || 1); return raiz;
}
export function crearPersonaje(p) { return p.especie === 'ajolote' ? ajolote(p) : humano(p); }
// extras de fondo siempre distintos pero reproducibles
export function crearExtra(n) {
  const r = azar(97 + n * 131), de = a => a[Math.floor(r() * a.length)]; r(); r();
  return { id: 'extra' + n, piel: de(['#f3c9a5', '#d99e73', '#a86b43', '#7b4a2d', '#ffdcc0']), ojos: de(['#5a3a1c', '#2f6b4a', '#2c5f9e']), pelo: { estilo: de(['picos', 'bob', 'corto', 'largo', 'chino', 'copete']), color: de(['#2b2026', '#5b3520', '#8c5a2b', '#c98b3a', '#3a2a4a']), semilla: 5 + n }, cara: {}, ropa: { tipo: de(['rayas', 'chaleco', 'chamarra']), color: de(['#5a7fb5', '#c7634f', '#6c9a5b', '#8d6bb0', '#d6a23e']), detalle: de(['#f2ead8', '#31405e', '#f5c95c']), pantalon: de(['#33415c', '#4c4238', '#5a5f6b']) } };
}
