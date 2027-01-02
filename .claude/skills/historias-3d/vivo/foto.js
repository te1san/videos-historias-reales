// Motor de "imagen viva": convierte una ilustración en un escenario 3D con personajes sueltos que se mueven, parpadean y hablan.
// Las capas salen de vivo/foto/capas.py. Medidas en pixeles de la imagen original.
import { T, lim, mez, sua, sen, cosn, PI, TAU, azar, ruido } from './motor.js';
export const TAN = .42; // media altura de lo que ve la cámara de base
const carga = new T.ImageBitmapLoader(); carga.setOptions({ imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
const trae = u => new Promise((a, b) => carga.load(u, a, undefined, () => b(new Error('no se pudo cargar ' + u))));
export async function textura(u) { const t = new T.Texture(await trae(u)); t.flipY = false; t.colorSpace = T.SRGBColorSpace; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = 4; t.needsUpdate = true; return t; }
async function hondura(u) { const b = await trae(u), c = new OffscreenCanvas(b.width, b.height), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(b, 0, 0); const d = g.getImageData(0, 0, b.width, b.height).data, o = new Float32Array(b.width * b.height); for (let i = 0; i < o.length; i++) o[i] = (d[i * 4] * 256 + d[i * 4 + 1]) / 65535; return { w: b.width, h: b.height, o }; }
const VERT = 'varying vec2 v;varying vec2 q;attribute vec2 px;void main(){v=uv;q=px;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
const FRAG = `uniform sampler2D map;uniform float op,luz,agua,caus,t,borra,bsem,corre,clipx,clipy,gris;uniform vec3 tinte,halo;uniform vec4 onda[4];uniform vec2 tam,esq;uniform vec4 marco;varying vec2 v;varying vec2 q;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float cau(vec2 p){float a=0.;for(int i=0;i<3;i++){p=mat2(.8,-.6,.6,.8)*p*1.25+t*.35;a+=pow(1.-abs(2.*n(p)-1.),7.);}return a/3.;}
void main(){vec2 u=v;if(q.x>clipx||q.y<clipy)discard;
if(agua>0.)u+=vec2(sin(q.y*.021+t*2.1)+sin(q.y*.047-t*2.9)*.5,cos(q.x*.024+t*1.8)*.7)*agua/tam;
float br=0.;for(int i=0;i<4;i++){if(onda[i].w>0.){vec2 d=q-onda[i].xy;d.y*=1.25;float l=length(d),z=(l-onda[i].z)/26.,e=exp(-z*z)*onda[i].w;u+=normalize(d+.001)*sin(z*3.)*e*11./tam;br+=e*(.5+.5*cos(z*3.1));}}
vec4 c=texture2D(map,u);float a=c.a*op;if(a<.004)discard;vec3 k=c.rgb;
k+=vec3(.16,.75,.85)*br*.9;
if(caus>0.)k+=vec3(.55,1.,.95)*cau(q*.011)*caus*(.35+k);
float l=dot(k,vec3(.3,.59,.11));
if(corre>0.){float f=smoothstep(.72,.95,l)*step(k.b,k.r*1.02);k*=1.+f*corre*(.9*step(.5,fract((q.x*.004-q.y*.006)+t*1.7))-.55);}
k=mix(k,vec3(l),gris);k*=luz*tinte;
if(borra>0.){vec2 w=(q-marco.xy)/(marco.zw-marco.xy);float e=min(min(w.x,1.-w.x),min(w.y,1.-w.y))*2.;float z=e*.75+.5*(n(q*.018+bsem)*.65+n(q*.06+bsem)*.35)-borra*1.42+.05;float s=smoothstep(-.02,.05,z);vec3 pa=vec3(.93,.9,.84)*(.94+.06*n(q*.4));pa+=vec3(.9,.45,.12)*smoothstep(-.11,-.01,z)*(1.-smoothstep(-.01,.06,z))*.9;k=mix(pa,k,s);}
k=max(k,0.);vec3 hh=clip_(k);gl_FragColor=vec4(hh+halo*a,a);}`.replace('void main(){vec2 u', `vec3 clip_(vec3 x){vec3 y=min(x,vec3(.985));vec3 r=.72-log2(1.-(y-.72)/.28)/2.6;return mix(x,mix(r,r+max(x-.985,0.),step(.985,x)),step(.72,x));}void main(){vec2 u`);
const nuevoU = () => ({ map: { value: null }, op: { value: 1 }, luz: { value: 1 }, agua: { value: 0 }, caus: { value: 0 }, t: { value: 0 }, borra: { value: 0 }, bsem: { value: 0 }, corre: { value: 0 }, clipx: { value: 1e6 }, clipy: { value: -1e6 }, gris: { value: 0 }, tinte: { value: new T.Vector3(1, 1, 1) }, halo: { value: new T.Vector3 }, onda: { value: [0, 1, 2, 3].map(() => new T.Vector4) }, tam: { value: new T.Vector2(1, 1) }, esq: { value: new T.Vector2 }, marco: { value: new T.Vector4(0, 0, 941, 1672) } });
export const materia = (map, tam) => { const u = nuevoU(); u.map.value = map; tam && u.tam.value.set(...tam); return new T.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: u, transparent: true, side: T.DoubleSide }); };

/** zona de influencia de una articulación, de 0 a 1 */
export const eje = (de, a, banda = 80, lado = 0) => { const dx = a[0] - de[0], dy = a[1] - de[1], l = Math.hypot(dx, dy), ux = dx / l, uy = dy / l; return (x, y) => { const p = (x - de[0]) * ux + (y - de[1]) * uy, q = Math.abs((x - de[0]) * uy - (y - de[1]) * ux); return sua(p / banda + .5) * (lado ? 1 - sua((q - lado) / (lado * .5)) : 1); }; };
export const radio = (c, r0, r1) => (x, y) => 1 - sua((Math.hypot(x - c[0], y - c[1]) - r0) / (r1 - r0));

class Malla {
    constructor(lam, caja, mat, { paso = 12, orden = 0, sesgo = 1, hond, extra = 0 }) {
        Object.assign(this, { lam, caja, sesgo }); const [x0, y0, x1, y1] = caja, ex = extra * (x1 - x0), ey = extra * (y1 - y0), a = x0 - ex, b = y0 - ey, W = x1 - x0 + 2 * ex, H = y1 - y0 + 2 * ey, nx = Math.max(2, Math.ceil(W / paso)), ny = Math.max(2, Math.ceil(H / paso)), N = (nx + 1) * (ny + 1);
        this.N = N; this.X = new Float32Array(N); this.Y = new Float32Array(N); this.D = new Float32Array(N); const uv = new Float32Array(N * 2), px = new Float32Array(N * 2), id = [];
        for (let j = 0, i = 0; j <= ny; j++) for (let k = 0; k <= nx; k++, i++) { const x = a + W * k / nx, y = b + H * j / ny; this.X[i] = x; this.Y[i] = y; this.D[i] = hond(x, y); uv[i * 2] = (x - x0) / (x1 - x0); uv[i * 2 + 1] = (y - y0) / (y1 - y0); px[i * 2] = x; px[i * 2 + 1] = y; if (j < ny && k < nx) { const p = i, q = i + 1, r = i + nx + 1, s = r + 1; id.push(p, r, q, q, r, s); } }
        const g = new T.BufferGeometry(); this.P = new Float32Array(N * 3); g.setAttribute('position', new T.BufferAttribute(this.P, 3)); g.setAttribute('uv', new T.BufferAttribute(uv, 2)); g.setAttribute('px', new T.BufferAttribute(px, 2)); g.setIndex(id); this.o = new T.Mesh(g, mat); this.o.frustumCulled = false; this.o.renderOrder = orden; this.mat = mat; mat.depthWrite = orden === 0; mat.depthTest = false; this.pes = new Map();
    }
    /** pines: [{w, c:[x,y], rot, ex, ey, mx, my}] en orden de padre a hijo; prof: cuánto se acerca (1 = igual) */
    acomoda(pines, prof, chato) {
        const { N, X, Y, D, P, lam } = this, { w, h } = lam; const L = pines.map(p => { let q = null; if (p.w) { q = this.pes.get(p.id); if (!q) { q = new Float32Array(N); for (let i = 0; i < N; i++) q[i] = p.w(X[i], Y[i]); this.pes.set(p.id, q); } } const r = (p.rot || 0) * PI / 180; return { q, c: cosn(r), s: sen(r), ex: p.ex ?? 1, ey: p.ey ?? 1, cx: p.c?.[0] || 0, cy: p.c?.[1] || 0, mx: p.mx || 0, my: p.my || 0, f: p.f }; });
        for (let i = 0; i < N; i++) {
            let x = X[i], y = Y[i]; for (const p of L) { const k = p.q ? p.q[i] : 1; if (!k) continue; if (p.f) { const d = p.f(X[i], Y[i]); x += d[0] * k; y += d[1] * k; continue; } const a = (x - p.cx) * p.ex, b = (y - p.cy) * p.ey; x += k * (p.cx + a * p.c - b * p.s + p.mx - x); y += k * (p.cy + a * p.s + b * p.c + p.my - y); }
            const z = lam.Z(chato === undefined ? D[i] : mez(D[i], chato, .8)) / prof * this.sesgo, f = TAN * z / (h / 2); P[i * 3] = (x - w / 2) * f; P[i * 3 + 1] = -(y - h / 2) * f; P[i * 3 + 2] = -z;
        } this.o.geometry.attributes.position.needsUpdate = true;
    }
}
export class Lamina {
    /** ruta: carpeta de capas; cerca/lejos: distancia del punto más próximo y del más lejano */
    static async abre(ruta, nombre, { cerca = 2.2, lejos = 8, paso = 12 } = {}) {
        const L = new Lamina, j = await (await fetch(`${ruta}/${nombre}.json`)).json(); Object.assign(L, { w: j.w, h: j.h, cerca, lejos, g: new T.Group, c: {}, nombre });
        const lee = (q, [x0, y0]) => (x, y) => { const a = lim(Math.round(x - x0), 0, q.w - 1), b = lim(Math.round(y - y0), 0, q.h - 1); return q.o[b * q.w + a]; };
        const alza = async (n, caja, ord, ex) => { const [t, z] = await Promise.all([textura(`${ruta}/${nombre}-${n}.webp`), hondura(`${ruta}/${nombre}-${n}-z.png`)]), ho = lee(z, caja); if (ex) t.wrapS = t.wrapT = T.MirroredRepeatWrapping; const m = new Malla(L, caja, materia(t, [caja[2] - caja[0], caja[3] - caja[1]]), { paso, orden: ord, hond: ho, extra: ex }); L.g.add(m.o); return { m, ho, u: m.mat.uniforms, caja, ord }; };
        L.c.fondo = await alza('fondo', [0, 0, j.w, j.h], 0, .2); L.hond = L.c.fondo.ho;
        await Promise.all(j.capas.map(async (q, i) => {
            const c = L.c[q.n] = await alza(q.n, q.caja, 1 + i * 2, 0); if (!q.cara) return; const [x0, y0, x1, y1] = q.cara.caja, E = 3, cv = document.createElement('canvas'); cv.width = (x1 - x0) * E; cv.height = (y1 - y0) * E; const tx = new T.CanvasTexture(cv); tx.flipY = false; tx.colorSpace = T.SRGBColorSpace; tx.generateMipmaps = false; tx.minFilter = T.LinearFilter;
            const R = {}; await Promise.all(Object.entries(q.cara).filter(([k]) => k !== 'caja').map(async ([k, b]) => { R[k] = { b, i: await createImageBitmap(await (await fetch(`${ruta}/${nombre}-${q.n}-${k}.webp`)).blob()) }; })); const piel = await createImageBitmap(await (await fetch(`${ruta}/${nombre}-${q.n}-piel.webp`)).blob());
            const m = new Malla(L, q.cara.caja, materia(tx, [x1 - x0, y1 - y0]), { paso: 9, orden: 2 + i * 2, hond: c.ho, sesgo: .999 }); L.g.add(m.o); c.cara = { m, cv, g: cv.getContext('2d'), tx, R, piel, caja: q.cara.caja, E };
        })); L.reposo(); return L;
    }
    Z(d) { return 1 / (1 / this.lejos + (1 / this.cerca - 1 / this.lejos) * d); }
    /** punto 3D de un pixel */
    P(x, y, d = this.hond(x, y)) { const z = this.Z(d), f = TAN * z / (this.h / 2); return new T.Vector3((x - this.w / 2) * f, -(y - this.h / 2) * f, -z); }
    reposo() { for (const k in this.c) { const c = this.c[k], u = c.u; c.m.acomoda([], 1); c.m.o.visible = true; u.op.value = u.luz.value = 1; u.agua.value = u.caus.value = u.borra.value = u.corre.value = u.gris.value = 0; u.clipx.value = 1e6; u.clipy.value = -1e6; u.tinte.value.set(1, 1, 1); u.halo.value.set(0, 0, 0); u.onda.value.forEach(o => o.set(0, 0, 0, 0)); if (c.cara) { c.cara.m.acomoda([], 1); c.cara.m.o.visible = true; } } }
    /** mueve una capa: pon('lia', [pines], {prof, op, luz, tinte, borra, agua, caus, corre, clipx, ver}) */
    pon(n, pines = [], e = {}) {
        const c = this.c[n]; if (!c) throw Error(this.nombre + ' no tiene la capa ' + n); pines.forEach((p, i) => p.id ??= n + i); c.m.acomoda(pines, e.prof ?? 1, e.chato); c.m.o.visible = e.ver ?? true; const u = c.u; for (const k of ['op', 'luz', 'borra', 'agua', 'caus', 'corre', 'clipx', 'clipy', 'gris']) if (e[k] !== undefined) u[k].value = e[k]; if (e.tinte) u.tinte.value.set(...e.tinte); if (e.halo) u.halo.value.set(...e.halo); if (e.marco) u.marco.value.set(...e.marco); (e.onda || []).forEach((o, i) => u.onda.value[i].set(...o));
        if (c.cara) { c.cara.m.acomoda(pines, e.prof ?? 1, e.chato); c.cara.m.o.visible = c.m.o.visible; const v = c.cara.m.mat.uniforms; v.op.value = u.op.value; v.luz.value = u.luz.value; v.tinte.value.copy(u.tinte.value); v.halo.value.copy(u.halo.value); v.gris.value = u.gris.value; }
    }
    hora(t) { for (const k in this.c) { this.c[k].u.t.value = t; } }
    /** dibuja los rasgos. f(g, r): r.pinta(rasgo, {x,y,ex,ey,rot,al,espejo}) usa el trazo original; coordenadas en pixeles de la imagen */
    rostro(n, f) {
        const q = this.c[n].cara, { g, cv, E, caja, R } = q; g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, cv.width, cv.height); g.setTransform(E, 0, 0, E, -caja[0] * E, -caja[1] * E); g.lineCap = g.lineJoin = 'round';
        f(g, { R, pinta: (k, { x = 0, y = 0, ex = 1, ey = 1, rot = 0, al = 1, c, en } = {}) => { const r = R[k], b = r.b, cx = c ? c[0] : (b[0] + b[2]) / 2, cy = c ? c[1] : (b[1] + b[3]) / 2; g.save(); g.globalAlpha = al; g.translate((en ? en[0] : cx) + x, (en ? en[1] : cy) + y); g.rotate(rot * PI / 180); g.scale(ex, ey); g.drawImage(r.i, b[0] - cx, b[1] - cy, b[2] - b[0], b[3] - b[1]); g.restore(); } });
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'destination-in'; g.drawImage(q.piel, 0, 0, cv.width, cv.height); g.globalCompositeOperation = 'source-over'; q.tx.needsUpdate = true;
    }
    libera() { this.g.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.uniforms.map.value.image?.close?.(); o.material.uniforms.map.value.dispose(); o.material.dispose(); } }); }
}
// ---------- rasgos dibujados ----------
const TINTA = '#150b08';
/** boca en el estilo de las ilustraciones. ab: apertura 0..1, s: sonrisa -1..1, an: medio ancho, rot en grados */
export function boca(g, x, y, an, { ab = 0, s = 1, rot = 0, tr = 7, lengua = 1 } = {}) {
    g.save(); g.translate(x, y); g.rotate(rot * PI / 180); g.lineWidth = tr; g.strokeStyle = TINTA; const w = an * (1 - .22 * ab * (1 - Math.abs(s) * .5)), cu = s * an * .42, al = an * (.16 + 1.15 * ab);
    if (ab < .07) { g.beginPath(); g.moveTo(-w, -cu * .5); g.quadraticCurveTo(0, cu * 1.5, w, -cu * .5); g.stroke(); g.restore(); return; }
    const arr = -al * .42 - cu * .35, aba = al * .75 + cu * .5, L = new Path2D; L.moveTo(-w, -cu * .45); L.bezierCurveTo(-w * .6, arr, w * .6, arr, w, -cu * .45); L.bezierCurveTo(w * .95, aba * 1.1, -w * .95, aba * 1.1, -w, -cu * .45); L.closePath();
    g.lineJoin = 'round'; g.fillStyle = '#4a1210'; g.fill(L); g.save(); g.clip(L); g.fillStyle = '#ef5a62'; g.beginPath(); g.ellipse(0, aba * .98, w * .72, al * .48 * lengua, 0, 0, TAU); g.fill(); g.restore(); g.stroke(L); g.restore();
}
export const arco = (g, x, y, an, al, rot = 0, tr = 8, c = TINTA) => { g.save(); g.translate(x, y); g.rotate(rot * PI / 180); g.lineWidth = tr; g.strokeStyle = c; g.beginPath(); g.moveTo(-an, al * .5); g.quadraticCurveTo(0, -al * 1.5, an, al * .5); g.stroke(); g.restore(); };
/** ojo que brilla (Eco). ab: 0 cerrado en arco, 1 abierto */
export function ojoLuz(g, x, y, rx, ry, rot, ab, { c = '#fffaf0', fuerza = 1, dormido = 1 } = {}) {
    if (fuerza <= 0) return; g.save(); g.translate(x, y); g.rotate(rot * PI / 180); g.globalAlpha = fuerza; g.shadowColor = '#ff9a6a'; g.shadowBlur = 42; g.fillStyle = g.strokeStyle = c;
    if (ab < .12) { g.lineWidth = rx * .34; g.beginPath(); g.moveTo(-rx * 1.1, -ry * .1 * dormido); g.quadraticCurveTo(0, ry * .62 * dormido, rx * 1.1, -ry * .1 * dormido); for (let i = 0; i < 2; i++) g.stroke(); } else { g.beginPath(); g.ellipse(0, 0, rx, ry * ab, 0, 0, TAU); for (let i = 0; i < 2; i++) g.fill(); } g.restore();
}
/** parpadeo natural: 1 abierto, 0 cerrado */
export const parpadeo = (t, s = 0, cada = 2.3) => { const q = t + azar(s) * cada, n = Math.floor(q / cada), a = q - n * cada - azar(n + s * 9) * cada * .5; return a > 0 && a < .2 ? Math.abs(a - .1) / .1 : 1; };
// ---------- cosas sueltas ----------
export function polaroid(tx, [x0, y0, x1, y1] = [0, 0, 1, 1], alto = 1.25) { // foto instantánea de una unidad de ancho
    const g = new T.Group, pa = new T.Mesh(new T.BoxGeometry(1, alto, .012), new T.MeshBasicMaterial({ color: '#e9e4da' })), ge = new T.PlaneGeometry(.88, alto * .8), uv = ge.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, mez(x0, x1, uv.getX(i)), mez(y0, y1, 1 - uv.getY(i))); const f = new T.Mesh(ge, new T.MeshBasicMaterial({ map: tx })); f.position.set(0, alto * .055, .0075); g.add(pa, f); g.userData = { pa, f }; return g;
}
export function burbujas(n = 60) {
    const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); g.strokeStyle = 'rgba(210,255,255,.95)'; g.lineWidth = 4; g.beginPath(); g.arc(32, 32, 26, 0, TAU); g.stroke(); g.fillStyle = 'rgba(160,240,255,.16)'; g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(22, 20, 6, 4, -.7, 0, TAU); g.fill(); const o = new T.InstancedMesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), transparent: true, depthTest: false }), n); o.frustumCulled = false; o.renderOrder = 60; const M = new T.Matrix4;
    o.flota = (t, { caja = [3, 5, 2], pos = [0, 0, -3], vel = .8, tam = .06, sem = 0, al = .8 }) => { for (let i = 0; i < n; i++) { const r = k => azar(i * 5.1 + k + sem * 17), y = ((r(1) + vel * (.6 + .8 * r(5)) * t / caja[1]) % 1 - .5) * caja[1], s = tam * (.35 + 1.1 * r(4)); M.makeScale(s, s, s).setPosition(pos[0] + (r(2) - .5) * caja[0] + .06 * sen(t * 3 + i), pos[1] + y, pos[2] + (r(3) - .5) * caja[2]); o.setMatrixAt(i, M); } o.material.opacity = al; o.instanceMatrix.needsUpdate = true; o.visible = true; }; return o;
}
export function monedaOro() {
    const m = new T.MeshStandardMaterial({ color: '#ffc23a', metalness: 1, roughness: .24, envMapIntensity: 1.5 }), g = new T.Group, a = new T.Mesh(new T.CylinderGeometry(1, 1, .2, 64).rotateX(PI / 2), m); g.add(a); const s = new T.Shape; for (let i = 0; i < 10; i++) { const r = i % 2 ? .27 : .6, q = PI / 2 + i * PI / 5; s[i ? 'lineTo' : 'moveTo'](cosn(q) * r, sen(q) * r); } const e = new T.ExtrudeGeometry(s, { depth: .04, bevelThickness: .05, bevelSize: .05, bevelSegments: 3 });
    for (const z of [1, -1]) { const r = new T.Mesh(new T.TorusGeometry(.86, .07, 12, 64), m), b = new T.Mesh(e, m); r.position.z = .1 * z; b.position.z = .08 * z; if (z < 0) b.rotation.y = PI; g.add(r, b); } return g;
}
/** telón de tela con pliegues: k = ancho que ocupa (1 = extendido) */
export function telon(tx) { const ge = new T.PlaneGeometry(1, 1, 60, 8), o = new T.Mesh(ge, new T.MeshBasicMaterial({ map: tx, side: T.DoubleSide, depthTest: false, transparent: true })), P0 = ge.attributes.position.array.slice(); o.renderOrder = 50; o.pliega = (t, onda = .02) => { const p = ge.attributes.position; for (let i = 0; i < p.count; i++) { const x = P0[i * 3], y = P0[i * 3 + 1]; p.setX(i, x + onda * sen(y * 5 + t * 9) * (.5 - y)); p.setZ(i, .03 * sen(x * 40)); } p.needsUpdate = true; }; return o; }
/** polvo suave: bolitas de humo sin orillas */
export function humo(n = 60) {
    const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); for (let i = 0; i < 9; i++) { const a = i * TAU / 9, r = i ? 26 : 0, x = 64 + r * cosn(a), y = 64 + r * sen(a), q = g.createRadialGradient(x, y, 0, x, y, 38); q.addColorStop(0, 'rgba(255,255,255,.34)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); }
    const o = new T.InstancedMesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), transparent: true, depthTest: false }), n), M = new T.Matrix4, R = new T.Matrix4; o.frustumCulled = false; o.renderOrder = 54;
    o.estalla = (t, { pos, abre = 1.2, sube = .25, tam = .35, vida = 1.3, color = '#d8b898', al = .8 }) => { o.visible = t >= 0 && t < vida; if (!o.visible) return; o.material.color.set(color); o.material.opacity = al * (1 - t / vida) ** 1.4; for (let i = 0; i < n; i++) { const r = k => azar(i * 4.7 + k), k = 1 - Math.exp(-4 * t), a = (r(1) * 2 - 1) * abre * (.4 + .6 * r(2)) * k, s = tam * (.4 + r(3)) * (.4 + 1.3 * k); M.makeScale(s, s, s).premultiply(R.makeRotationZ(r(4) * 6 + t * (r(5) - .5) * 2)).setPosition(pos[0] + a, pos[1] + sube * r(6) * k * 1.4 + .02, pos[2] + .2 * r(7)); o.setMatrixAt(i, M); } o.instanceMatrix.needsUpdate = true; }; return o;
}
