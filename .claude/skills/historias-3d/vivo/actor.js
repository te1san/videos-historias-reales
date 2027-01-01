// Personajes: esqueleto, poses, mezcla de movimientos, cara viva, contorno de luz y efecto de volverse oro.
import { T, V, K, PI, TAU, lim, mez, sua, sal, ent, rebote, elast, tramo, ruido, sen, cosn, col } from './motor.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mezclaCara, pintaCara } from './cara.js';
const G = PI / 180;
/** Pose: grados. x+ = hacia el frente. bD/bI brazos [x,y,z], cD/cI codos, pD/pI piernas, rD/rI rodillas (+ dobla atrás), cab cabeza, tor torso, cad todo el cuerpo desde la cadera, y/x/z metros, est estirar(+)/aplastar(-) */
const CERO = { bD: [4, 5, 0], bI: [4, -5, 0], cD: 14, cI: 14, pD: [0, 2, 0], pI: [0, -2, 0], rD: 0, rI: 0, cab: [0, 0, 0], tor: [0, 0, 0], cad: [0, 0, 0], y: 0, x: 0, z: 0, est: 0 };
export const P = o => { for (const k in o) if (!(k in CERO)) throw Error('pose: ' + k); return { ...CERO, ...o }; };
export const mezcla = (a, b, k) => { const o = {}; for (const q in CERO) o[q] = Array.isArray(CERO[q]) ? a[q].map((v, i) => mez(v, b[q][i], k)) : mez(a[q], b[q], k); return o; };
export const suma = (a, d) => { const o = { ...a }; for (const q in d) o[q] = Array.isArray(a[q]) ? a[q].map((v, i) => v + d[q][i]) : a[q] + d[q]; return o; };
/** Encadena movimientos: sec(t, [0, f1], [1.2, f2, .25, rebote], ...) cada f recibe su propio tiempo */
export function sec(t, ...L) { let i = 0; while (i + 1 < L.length && t >= L[i + 1][0]) i++; const [t0, f, d = .22, e = sua] = L[i], p = typeof f === 'function' ? f(t - t0) : f; if (!i || t - t0 >= d) return p; const [ta, fa] = L[i - 1]; return mezcla(typeof fa === 'function' ? fa(t - ta) : fa, p, e((t - t0) / d)); }
export const claves = (t, ...L) => sec(t, ...L.map(([a, p, d, e]) => [a, p, d, e]));
const s1 = (t, f, q = 0) => sen(TAU * (f * t + q));

export const MOV = {
    quieto: (t, q = 0) => P({ bD: [5 + 2 * s1(t, .4, q), 6, 0], bI: [5 - 2 * s1(t, .4, q), -6, 0], cab: [2 * s1(t, .4, q), 2 * s1(t, .23, q), 4 * s1(t, .17, q)], tor: [0, 1 * s1(t, .21, q), 0], est: .008 * s1(t, .4, q) }),
    hablar: (t, q = 0) => P({ bD: [38 + 16 * s1(t, 1.1, q), 14, 10], cD: 66 + 26 * s1(t, .8, q + .2), bI: [26 + 14 * s1(t, .9, q + .5), -14, -8], cI: 56 + 22 * s1(t, 1.1, q + .4), cab: [6 * s1(t, 1.9, q), 5 * s1(t, .7, q), 9 * s1(t, .9, q)], tor: [-3, 3 * s1(t, .9, q), 6 * s1(t, .55, q)], y: .01 * Math.abs(s1(t, 1.9, q)) }),
    correr: (t, f = 2.5, fu = 1) => { const a = TAU * f * t, s = sen(a), c = cosn(a), R = x => 14 + 84 * lim(x + .1) * fu; return P({ pD: [52 * s * fu + 8, 2, 0], pI: [-52 * s * fu + 8, -2, 0], rD: R(c), rI: R(-c), bD: [-62 * s * fu, 10, -8], bI: [62 * s * fu, -10, 8], cD: 92 - 14 * s, cI: 92 + 14 * s, tor: [-10, 2 * s, 13 * s], cad: [-9, 3 * s, -8 * s], cab: [13 + 3 * cosn(2 * a), -3 * s, -9 * s], y: .11 * Math.abs(sen(a + .9)) - .03, est: .035 * cosn(2 * a + .6) }); },
    caminar: (t, f = 1.1) => { const a = TAU * f * t, s = sen(a), c = cosn(a); return P({ pD: [30 * s, 2, 0], pI: [-30 * s, -2, 0], rD: 6 + 40 * lim(c), rI: 6 + 40 * lim(-c), bD: [-30 * s, 6, 0], bI: [30 * s, -6, 0], cD: 26, cI: 26, tor: [-3, 1.5 * s, 7 * s], cab: [2, 0, -5 * s], y: .035 * Math.abs(c) - .02 }); },
    huir: (t, f = 2.9) => { const b = MOV.correr(t, f, .9); return { ...b, bD: [164 + 20 * s1(t, 3.7), -10 - 12 * s1(t, 4.3), 0], bI: [164 - 20 * s1(t, 3.9), 10 - 12 * s1(t, 4.1), 0], cD: 20 + 20 * s1(t, 5), cI: 20 - 20 * s1(t, 5), cab: [14, 9 * s1(t, 3.1), 0] }; },
    salto: (t, d = .9, alto = 1.1) => { const u = lim(t / d), h = 4 * u * (1 - u), pre = 1 - lim(u / .1); return P({ y: alto * h, pD: [58 * h + 20, 4, 0], rD: 70 * h * (1 - u * .6), pI: [-42 * h, -4, 0], rI: 56 * h, bD: [150 * sua(u * 4) - 90 * u * u, -18, 0], bI: [150 * sua(u * 4) - 90 * u * u, 18, 0], cD: 24, cI: 24, tor: [-14 + 20 * u, 0, 0], cab: [12, 0, 0], est: .1 * h - .12 * pre - .14 * ent((u - .86) / .14) }); },
    aferrado: (t, v = 1) => P({ bD: [96, 0, 30], bI: [96, 0, -30], cD: 46, cI: 46, cad: [10 * v, 6 * s1(t, 1.7) * v, 8 * s1(t, .9) * v], pD: [-18 * v + 14 * s1(t, 2.1), 4, 0], pI: [-18 * v - 14 * s1(t, 2.1), -4, 0], rD: 26 + 20 * s1(t, 2.3), rI: 26 - 20 * s1(t, 2.3), cab: [8 + 4 * s1(t, 2.7), 5 * s1(t, 1.9), 0] }),
    volando: (t) => P({ cad: [-72 + 6 * s1(t, 1.6), 7 * s1(t, 1.1), 6 * s1(t, .8)], bD: [168, -6, 0], bI: [30 + 30 * s1(t, 2), -30, 0], cD: 6, cI: 40, pD: [-14 + 16 * s1(t, 2.6), 5, 0], pI: [-14 - 16 * s1(t, 2.6), -5, 0], rD: 26 + 18 * s1(t, 2.6, .2), rI: 26 - 18 * s1(t, 2.6, .2), cab: [44, 0, 0], tor: [6, 0, 0] }),
    temblar: (t) => P({ bD: [112, 20, 0], bI: [112, -20, 0], cD: 104, cI: 104, tor: [8, .9 * s1(t, 11), 0], cab: [-6, 2 * s1(t, 12), 0], pD: [6, -3, 0], pI: [6, 3, 0], rD: 16 + 3 * s1(t, 11), rI: 16 - 3 * s1(t, 11), x: .008 * s1(t, 12), est: -.03 }),
    señalar: (t) => P({ bD: [92 + 2 * s1(t, 3), 0, -4], cD: 2, bI: [-16, -18, 0], cI: 52, tor: [-9, 0, 16], cab: [4, 0, -14], pD: [18, 2, 0], pI: [-16, -3, 0] }),
    llamar: (t) => P({ bD: [150 + 18 * s1(t, 2.6), -16, 0], cD: 14, bI: [96, -8, 10], cI: 12, tor: [-16, 0, 6], cab: [12, 4 * s1(t, 2.6), 0], cad: [-6, 0, 0], pD: [-8, 2, 0], pI: [12, -2, 0], rI: 14 }),
    alcanzar: (t) => P({ bD: [104 + 5 * s1(t, 3.1), 0, 2], cD: 2, bI: [120, -60, 0], cI: 30, tor: [-26, 0, 16], cab: [22, 0, -8], cad: [-16, 0, 0], pD: [26, 2, 0], pI: [-20, -2, 0], rD: 30, rI: 12 }),
    abrazar: (t) => P({ bD: [84, 0, 46], bI: [84, 0, -46], cD: 62, cI: 62, tor: [-8, 2 * s1(t, .8), 0], cab: [-10, 16, 0], cad: [-4, 1.5 * s1(t, .8), 0] }),
    empujar: (t) => { const a = sua(t / .16), b = rebote((t - .2) / .2); return mezcla(mezcla(MOV.quieto(t), P({ bD: [50, 14, 0], bI: [50, -14, 0], cD: 128, cI: 128, tor: [12, 0, 0], cad: [8, 0, 0], pD: [-6, 2, 0], pI: [14, -2, 0], est: -.05 }), a), P({ bD: [92, 0, 6], bI: [92, 0, -6], cD: 2, cI: 2, tor: [-20, 0, 0], cad: [-16, 0, 0], cab: [14, 0, 0], pD: [44, 2, 0], rD: 34, pI: [-34, -2, 0], rI: 8, z: .28, est: .05 }), t < .2 ? 0 : b); },
    lanzar: (t) => { const a = sua(t / .3), b = rebote((t - .32) / .2); return mezcla(mezcla(MOV.quieto(t), P({ bD: [188, -18, 0], cD: 96, bI: [88, -10, 0], cI: 10, tor: [16, 0, -38], cad: [8, 0, -20], cab: [2, 0, 40], pD: [-22, 2, 0], rD: 30, pI: [34, -2, 0], rI: 20, est: -.03 }), a), P({ bD: [64, 0, 26], cD: 2, bI: [-30, -26, 0], cI: 50, tor: [-26, 0, 42], cad: [-12, 0, 16], cab: [22, 0, -30], pD: [26, 2, 0], rD: 30, pI: [-26, -2, 0], rI: 6, z: .2 }), t < .32 ? 0 : b); },
    jalar: (t) => { const q = s1(t, 2.4); return P({ bD: [80, 0, 22], bI: [80, 0, -22], cD: 26 + 14 * q, cI: 26 + 14 * q, tor: [18 + 8 * q, 0, 0], cad: [16 + 5 * q, 0, 0], cab: [-10, 4 * s1(t, 4.8), 0], pD: [46, 4, 0], rD: 44 - 10 * q, pI: [34, -4, 0], rI: 50 - 10 * q, y: -.16, z: -.1 * q }); },
    sostener: (t) => P({ bD: [70, 0, 6], cD: 72, bI: [20, -14, 0], cI: 40, cab: [-14, 3 * s1(t, .6), -8], tor: [2, 0, 4] }),
    caer: (t) => { const q = sal(t / .5); return P({ cad: [88 * q, 0, 0], y: -.62 * q, bD: [150 * q, 34, 0], bI: [150 * q, -34, 0], pD: [26 * q * (1 - .6 * lim(t - .4)), 10, 0], pI: [40 * q * (1 - .7 * lim(t - .4)), -10, 0], rD: 30 * q, rI: 10 * q, cab: [-16 * q, 0, 0] }); },
    rodar: (t, v = 1.5) => P({ cad: [-360 * v * t, 20 * s1(t, .7), 0], bD: [70, 10, 20], bI: [70, -10, -20], cD: 90, cI: 90, pD: [96, 4, 0], pI: [84, -4, 0], rD: 100, rI: 100, cab: [-26, 0, 0] }),
    celebrar: (t) => { const h = Math.abs(s1(t, 1.3)); return P({ y: .3 * h, bD: [168 + 10 * s1(t, 2.6), -24, 0], bI: [168 - 10 * s1(t, 2.6), 24, 0], cD: 10, cI: 10, pD: [20 * h, 3, 0], rD: 44 * h, pI: [-10 * h, -3, 0], rI: 40 * h, cab: [12, 6 * s1(t, 1.3), 0], est: .06 * h - .05 * (1 - h) }); },
    hincado: (t) => P({ y: -.3, pD: [84, 3, 0], rD: 84, pI: [-4, -3, 0], rI: 92, bD: [40, 8, 10], cD: 60, bI: [20, -10, 0], cI: 40, tor: [-10, 0, 0], cab: [6, 2 * s1(t, .5), 0] }),
    sentado: (t) => P({ y: -.5, pD: [86, 9, 0], pI: [86, -9, 0], rD: 28, rI: 20, bD: [-34, 22, 0], bI: [-34, -22, 0], cD: 6, cI: 6, tor: [8, 0, 0], cab: [-4, 3 * s1(t, .6), 0] }),
    poder: (t) => P({ bD: [60 + 40 * sua(t / .3), 70, 0], bI: [60 + 40 * sua(t / .3), -70, 0], cD: 16, cI: 16, tor: [10 + 2 * s1(t, 8), 0, 0], cad: [6, 0, 0], cab: [20, 1.5 * s1(t, 13), 0], pD: [10, 14, 0], pI: [10, -14, 0], rD: 14, rI: 14, y: .12 * sua(t / .6), est: .03 }),
    saludito: (t) => P({ bD: [128, 24, 0], cD: 52 + 30 * s1(t, 2.2), bI: [6, -4, 0], cab: [-4, -7, 0], tor: [3, 0, 0], est: -.02 }),
    encogido: (t) => P({ bD: [20, 26, 0], bI: [20, -26, 0], cD: 104, cI: 104, cab: [-4, 10, 0], tor: [4, 0, 0], est: -.02 }),
};

const un = () => ({ uInv: { value: new T.Matrix4 }, uOro: { value: 0 }, uCont: { value: col('#9fb8ff') }, uFc: { value: .8 }, uT: { value: 0 }, uAlto: { value: 2 } });
function vestir(m, u, extra = '') {
    m.onBeforeCompile = s => {
        Object.assign(s.uniforms, u, m.userData.un || {});
        s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 uInv;varying vec3 vRz;varying vec3 vLo;varying vec2 vUvp;').replace('#include <project_vertex>', '#include <project_vertex>\nvRz=(uInv*modelMatrix*vec4(transformed,1.)).xyz;vLo=position;' + (m.userData.pelo ? 'vUvp=uv;' : ''));
        s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform float uOro,uFc,uT,uAlto;uniform vec3 uCont;varying vec3 vRz;varying vec3 vLo;varying vec2 vUvp;${m.userData.cara ? 'uniform sampler2D uCara;uniform float uCy;' : ''}${m.userData.pelo ? 'uniform vec3 uP1,uP2;' : ''}`)
            .replace('#include <map_fragment>', (m.userData.cara ? 'if(vLo.z>0.){vec4 k=texture2D(uCara,vec2(vLo.x/1.5+.5,vLo.y/1.5+uCy));diffuseColor.rgb=mix(diffuseColor.rgb,k.rgb/max(k.a,.001),k.a);}' : '') + (m.userData.pelo ? 'float pv=1.-vUvp.y;diffuseColor.rgb=mix(uP1,uP2,smoothstep(.1,.95,pv))*(.8+.2*sin(vUvp.x*46.)+.16*sin(vUvp.x*121.+sin(pv*5.)*1.4)+.1*smoothstep(.5,.62,pv)*smoothstep(.78,.66,pv));' : '')
                + (m.userData.tela ? 'vec3 te=vRz*78.;float tx=sin(te.x+te.z)*sin(te.y);diffuseColor.rgb*=1.+.075*tx*(1.-smoothstep(.5,2.2,length(fwidth(te))));' : '') + 'diffuseColor.rgb*=mix(.74,1.,smoothstep(-.05,.55,vRz.y));'
                + 'float oz=uOro*(uAlto+.2)-.1+.05*sin(vRz.x*17.+vRz.z*9.)+.03*sin(vRz.x*41.);float og=step(vRz.y,oz)*step(.001,uOro);float ob=smoothstep(.1,.0,abs(vRz.y-oz))*step(.001,uOro)*step(uOro,.995);float ol=dot(diffuseColor.rgb,vec3(.33));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.,.72,.18)*(.34+1.0*ol),og);')
            .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.26,og);').replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor=mix(metalnessFactor,.72,og);')
            .replace('#include <opaque_fragment>', 'vec3 vd=normalize(vViewPosition);float rb=pow(1.-clamp(dot(normal,vd),0.,1.),2.6);outgoingLight+=uCont*rb*uFc*(.55+.45*normal.y)*(1.-.3*og);outgoingLight+=vec3(1.25,.72,.14)*ob;outgoingLight+=vec3(.24,.13,.015)*og;\n#include <opaque_fragment>');
    }; m.customProgramCacheKey = () => 'v' + (m.userData.cara ? 'c' : '') + (m.userData.pelo ? 'p' : '') + (m.userData.tela ? 't' : ''); return m;
}
export class Actor {
    static async carga(quien, base = '/personajes/') { Actor.d ??= await (await fetch(base + 'personajes.json')).json(); const g = await new GLTFLoader().loadAsync(base + quien + '.glb'); return new Actor(quien, g.scene, Actor.d[quien]); }
    constructor(quien, esc, d) {
        Object.assign(this, { quien, d }); this.g = new T.Group(); this.g.add(esc); this.n = {}; this.u = un(); const C = document.createElement('canvas'); C.width = C.height = 1024; this.ctx = C.getContext('2d'); this.tex = new T.CanvasTexture(C); this.tex.colorSpace = T.SRGBColorSpace; this.tex.anisotropy = 8; const M = new Map();
        esc.traverse(o => {
            if (!o.isMesh) { this.n[o.name] = o; return; } o.castShadow = o.receiveShadow = true; o.frustumCulled = false; const a = o.material; if (!M.has(a)) {
                const m = new T.MeshStandardMaterial({ color: a.color, roughness: a.roughness, metalness: a.metalness, emissive: a.emissive, emissiveIntensity: a.emissiveIntensity, envMapIntensity: .6 }); m.side = a.side;
                if (a.name.startsWith('cabeza')) { m.userData.cara = 1; m.userData.un = { uCara: { value: this.tex }, uCy: { value: d.caraY ?? .56 } }; }
                if (a.name.startsWith('tela') && !a.name.endsWith('cuero')) m.userData.tela = 1;
                if (a.name.startsWith('pelo')) { const [, c1, c2] = a.name.split('#'); m.userData.pelo = 1; m.userData.un = { uP1: { value: col('#' + c1.slice(0, 6), .55) }, uP2: { value: col('#' + c2.slice(0, 6)) } }; m.side = T.DoubleSide; if (!o.geometry.attributes.uv) o.geometry.setAttribute('uv', new T.BufferAttribute(new Float32Array(o.geometry.attributes.position.count * 2).fill(.7), 2)); }
                M.set(a, vestir(m, this.u));
            } o.material = M.get(a);
        });
        const ti = this.tinta = new T.MeshBasicMaterial({ color: '#160a1c', side: T.BackSide }); this.uT = { value: .0135 }; ti.onBeforeCompile = s => { s.uniforms.uG = this.uT; s.vertexShader = 'uniform float uG;\n' + s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed=position;').replace('#include <project_vertex>', 'vec4 mvPosition=modelViewMatrix*vec4(transformed,1.);vec3 nt=normalize(normalMatrix*normal);mvPosition.xyz+=nt*uG*clamp(-mvPosition.z*.22,.55,2.6);gl_Position=projectionMatrix*mvPosition;'); }; ti.customProgramCacheKey = () => 'tinta';
        const ms = []; esc.traverse(o => o.isMesh && ms.push(o)); for (const o of ms) { const h = new T.Mesh(o.geometry, ti); h.frustumCulled = false; h.castShadow = h.receiveShadow = false; h.userData.tinta = 1; o.add(h); }
        this.base = {}; for (const k of ['cuerpo', 'cadera', 'torso', 'cuello', 'brazoD', 'brazoI', 'codoD', 'codoI', 'piernaD', 'piernaI', 'rodillaD', 'rodillaI', 'manoD', 'manoI']) { if (!this.n[k]) throw Error(quien + ' sin ' + k); this.base[k] = this.n[k].position.clone(); this.n[k].rotation.order = 'YZX'; }
        this.raiz = esc.children[0]; this.esc = this.raiz.scale.x; this.pata = this.base.cadera.y / 2; const b = new T.Box3().setFromObject(this.g); this.alto = b.max.y; this.u.uAlto.value = this.alto; this.pose(MOV.quieto(0)); this.cara('neutral');
        const s = new T.Mesh(new T.CircleGeometry(.62 * this.esc / .335, 20).rotateX(-PI / 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, uniforms: { f: { value: .5 } }, vertexShader: 'varying vec2 v;void main(){v=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform float f;varying vec2 v;void main(){gl_FragColor=vec4(0.02,0.,.06,f*smoothstep(.5,.1,length(v)));}' })); s.position.y = .03; this.sombra = s; this.g.add(s);
    }
    r(k, v) { this.n[k].rotation.set(-v[0] * G, v[2] * G, -v[1] * G); }
    pose(p) {
        this.r('torso', p.tor); this.r('cuello', p.cab); this.r('cadera', p.cad); this.r('brazoD', p.bD); this.r('brazoI', p.bI); this.r('piernaD', p.pD); this.r('piernaI', p.pI); this.r('codoD', [p.cD, 0, 0]); this.r('codoI', [p.cI, 0, 0]); this.r('rodillaD', [-p.rD, 0, 0]); this.r('rodillaI', [-p.rI, 0, 0]);
        const c = this.n.cuerpo; c.position.set(p.x / this.esc, (p.y < 0 ? p.y * this.pata : p.y) / this.esc, p.z / this.esc); const e = 1 + p.est; c.scale.set(1 / Math.sqrt(e), e, 1 / Math.sqrt(e)); return this;
    }
    /** pos [x,y,z] en metros, giro en grados (0 = mira a la cámara, +Z) */
    en(pos, giro = 0, esc = 1) { this.g.position.set(...pos); this.g.rotation.set(0, giro * G, 0); this.g.scale.setScalar(esc); return this; }
    cara(e, { habla = 0, parp = 0, t = 0 } = {}) { pintaCara(this.ctx, this.d, mezclaCara(e, e, 0), habla, parp, t); this.tex.needsUpdate = true; return this; }
    oro(k) { this.u.uOro.value = k; return this; }
    contorno(c, f = .8) { this.u.uCont.value.set(c); this.u.uFc.value = f; return this; }
    lista(t) { this.g.updateMatrixWorld(true); this.u.uInv.value.copy(this.g.matrixWorld).invert(); this.u.uT.value = t; }
    punto(k) { this.g.updateWorldMatrix(true, true); return this.n[k].getWorldPosition(V()); }
}
/** Parpadeo natural según el tiempo */
export const parpadea = (t, q = 0) => { const a = (t + q * 1.7) % (2.3 + q * .4); return a < .14 && t > .3 ? 1 - Math.abs(a - .07) / .07 : 0; };
