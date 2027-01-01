// Motor de movimiento: dibuja como un videojuego, con brillo, contorno de luz, reflejos en el piso y acabado de película.
import * as T from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
export { T };
export const K = .335; // un stud en metros
export const sen = Math.sin, cosn = Math.cos, PI = Math.PI, TAU = PI * 2;
export const lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mez = (a, b, k) => a + (b - a) * k;
export const sua = x => (x = lim(x), x * x * (3 - 2 * x)), sal = x => 1 - (1 - lim(x)) ** 3, ent = x => lim(x) ** 3;
export const rebote = x => { x = lim(x); const c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; }; // se pasa y regresa
export const elast = x => x <= 0 ? 0 : x >= 1 ? 1 : 2 ** (-9 * x) * sen((x * 9 - .75) * TAU / 3) + 1;
export const tramo = (t, a, b) => lim((t - a) / (b - a));
export const azar = n => { const x = sen(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const ruido = (t, s = 0) => { const i = Math.floor(t), f = t - i, u = f * f * (3 - 2 * f); return mez(azar(i + s * 57), azar(i + 1 + s * 57), u) * 2 - 1; };
export const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
export const col = (c, f = 1) => new T.Color(c).multiplyScalar(f);

// ---------- acabado ----------
const pant = `varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const pase = (frag, un) => new T.ShaderMaterial({ vertexShader: pant, fragmentShader: 'varying vec2 u;' + frag, uniforms: un, depthTest: false, depthWrite: false });
export class Motor {
    constructor(lienzo, w, h, { muestras = 4 } = {}) {
        Object.assign(this, { w, h }); const r = this.r = new T.WebGLRenderer({ canvas: lienzo, antialias: false, preserveDrawingBuffer: true }); r.setSize(w, h, false); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.info.autoReset = true;
        const rt = (a, b, s = 0) => new T.WebGLRenderTarget(a, b, { type: T.HalfFloatType, samples: s }); this.A = rt(w, h, muestras); const q = w >> 2, e = h >> 2; this.b = [rt(q, e), rt(q, e), rt(q >> 1, e >> 1), rt(q >> 1, e >> 1), rt(q >> 2, e >> 2), rt(q >> 2, e >> 2)];
        this.q = new T.Mesh(new T.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.sc = new T.Scene(); this.sc.add(this.q); this.ca = new T.Camera();
        this.mU = pase(`uniform sampler2D t;uniform vec2 p;uniform float um;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(i%2==0?-1.:1.,i<2?-1.:1.)*p;c+=min(texture2D(t,u+o).rgb,vec3(9.));}c*=.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(um,um+.5,l),1.);}`, { t: { value: null }, p: { value: new T.Vector2 }, um: { value: 1.05 } });
        this.mB = pase(`uniform sampler2D t;uniform vec2 d;void main(){vec3 c=texture2D(t,u).rgb*.227;c+=(texture2D(t,u+d*1.384).rgb+texture2D(t,u-d*1.384).rgb)*.316;c+=(texture2D(t,u+d*3.23).rgb+texture2D(t,u-d*3.23).rgb)*.0703;gl_FragColor=vec4(c,1.);}`, { t: { value: null }, d: { value: new T.Vector2 } });
        this.u = { t: { value: null }, b1: { value: null }, b2: { value: null }, b3: { value: null }, zoom: { value: 0 }, foco: { value: new T.Vector2(.5, .5) }, flash: { value: new T.Vector4(1, 1, 1, 0) }, vin: { value: .32 }, sat: { value: 1.12 }, exp: { value: 1 }, ab: { value: 0 }, tinte: { value: new T.Vector3(1, 1, 1) }, brillo: { value: .34 }, grano: { value: 0 }, nit: { value: .75 }, px: { value: new T.Vector2(1 / w, 1 / h) } };
        this.mF = pase(`uniform sampler2D t,b1,b2,b3;uniform float zoom,vin,sat,exp,ab,brillo,grano,nit;uniform vec2 px;uniform vec2 foco;uniform vec4 flash;uniform vec3 tinte;
vec3 curva(vec3 x){x=max(x,0.);vec3 h=.72+.28*(1.-exp2(-(x-.72)*2.6));return mix(x,h,step(.72,x));}
void main(){vec2 d=u-foco;vec3 c;if(zoom>.001){c=vec3(0.);float j=fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.2)))*43758.5);for(int i=0;i<10;i++)c+=min(texture2D(t,foco+d*(1.-zoom*(float(i)+j)/10.)).rgb,vec3(4.));c/=10.;}else{c=texture2D(t,u).rgb;vec3 v=vec3(0.);vec2 p=px;v+=min(texture2D(t,u+vec2(p.x,0.)).rgb,vec3(1.6));v+=min(texture2D(t,u-vec2(p.x,0.)).rgb,vec3(1.6));v+=min(texture2D(t,u+vec2(0.,p.y)).rgb,vec3(1.6));v+=min(texture2D(t,u-vec2(0.,p.y)).rgb,vec3(1.6));vec3 f=(min(c,vec3(1.6))-v*.25)*nit;c=max(c+clamp(f,-.16,.16),0.);}
if(ab>.0001){c.r=mix(c.r,texture2D(t,u+d*ab).r,.9);c.b=mix(c.b,texture2D(t,u-d*ab).b,.9);}
c+=(texture2D(b1,u).rgb*.5+texture2D(b2,u).rgb*.6+texture2D(b3,u).rgb*.7)*brillo;c*=exp*tinte;c=curva(c);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,sat);c=max(c,0.);c=mix(c,c*c*(3.-2.*c),.16);
c*=1.-vin*smoothstep(.35,1.05,length((u-.5)*vec2(1.25,1.15))*1.25);c=mix(c,flash.rgb,flash.a);gl_FragColor=vec4(mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c)),1.);}`, this.u);
    }
    paso(m, d) { this.q.material = m; this.r.setRenderTarget(d); this.r.render(this.sc, this.ca); }
    dibuja(esc, cam) {
        const { r, b, mU, mB, u } = this; r.setRenderTarget(this.A); r.clear(); r.render(esc, cam); const sm = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
        let f = this.A; for (let i = 0; i < 3; i++) { const x = b[i * 2], y = b[i * 2 + 1]; mU.uniforms.t.value = f.texture; mU.uniforms.p.value.set(.5 / x.width, .5 / x.height); mU.uniforms.um.value = i ? -1 : 1.05; this.paso(mU, x); for (let k = 0; k < 1 + i; k++) { mB.uniforms.t.value = x.texture; mB.uniforms.d.value.set(1 / x.width, 0); this.paso(mB, y); mB.uniforms.t.value = y.texture; mB.uniforms.d.value.set(0, 1 / x.height); this.paso(mB, x); } f = x; }
        u.t.value = this.A.texture; u.b1.value = b[0].texture; u.b2.value = b[2].texture; u.b3.value = b[4].texture; this.paso(this.mF, null); r.shadowMap.autoUpdate = sm;
    }
}
export function ambiente(m, arriba, medio, abajo, focos = []) { // luz que reflejan los metales y el oro
    const s = new T.Scene(), g = new T.SphereGeometry(10, 32, 16), c = new Float32Array(g.attributes.position.count * 3), a = col(arriba), d = col(medio), e = col(abajo), q = new T.Color;
    for (let i = 0; i < g.attributes.position.count; i++) { const y = g.attributes.position.getY(i) / 10; q.copy(d).lerp(y > 0 ? a : e, Math.abs(y) ** .6); q.toArray(c, i * 3); } g.setAttribute('color', new T.BufferAttribute(c, 3)); s.add(new T.Mesh(g, new T.MeshBasicMaterial({ vertexColors: true, side: T.BackSide })));
    for (const [x, y, z, w, cc, f] of focos) { const o = new T.Mesh(new T.SphereGeometry(w, 12, 8), new T.MeshBasicMaterial({ color: col(cc, f) })); o.position.set(x, y, z); s.add(o); }
    const p = new T.PMREMGenerator(m.r), t = p.fromScene(s, .03).texture; p.dispose(); return t;
}

// ---------- mundos por piezas ----------
const cuna = (() => { const g = new T.BufferGeometry(), p = [[-.5, -.5, -.5], [.5, -.5, -.5], [.5, -.5, .5], [-.5, -.5, .5], [-.5, .5, .5], [.5, .5, .5]], f = [[0, 1, 2], [0, 2, 3], [3, 2, 5], [3, 5, 4], [0, 4, 5], [0, 5, 1], [0, 3, 4], [1, 5, 2]]; g.setAttribute('position', new T.Float32BufferAttribute(f.flat().flatMap(i => p[i]), 3)); g.computeVertexNormals(); return g; })();
const cili = n => new T.CylinderGeometry(.5, .5, 1, n).rotateZ(PI / 2);
const FORMA = { Block: new T.BoxGeometry(1, 1, 1), Cuna: cuna, Cylinder: cili(28), Ball: new T.SphereGeometry(.5, 20, 12) };
const CLASE = { Neon: 'neon', Metal: 'metal', Glass: 'vidrio', Grass: 'pasto' };
const MAT = { liso: () => new T.MeshStandardMaterial({ roughness: .42, envMapIntensity: .45 }), metal: () => new T.MeshStandardMaterial({ roughness: .28, metalness: .75 }), pasto: () => new T.MeshStandardMaterial({ roughness: .95, envMapIntensity: .2 }), vidrio: () => new T.MeshStandardMaterial({ roughness: .1, transparent: true, opacity: .45 }), neon: () => new T.MeshBasicMaterial({ color: new T.Color(1.55, 1.55, 1.55) }), cielo: () => new T.MeshBasicMaterial({ color: new T.Color(.8, .8, .8), fog: false }) };
/** Acabado de bloque de juguete: orilla redondeada que atrapa la luz y botones en las caras de arriba. Se dibuja por pixel, sin sumar polígonos. */
function bisel(m, botones) {
    m.onBeforeCompile = s => {
        s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 bP;varying vec3 bS;varying vec3 bN;varying vec3 bX;varying vec3 bY;varying vec3 bZ;').replace('#include <begin_vertex>', `#include <begin_vertex>
#ifdef USE_INSTANCING
mat3 bq=mat3(instanceMatrix);vec3 bl=vec3(length(bq[0]),length(bq[1]),length(bq[2]));bP=position*bl/${K};bS=bl*.5/${K};bN=normal;bX=normalize(normalMatrix*(bq[0]/bl.x));bY=normalize(normalMatrix*(bq[1]/bl.y));bZ=normalize(normalMatrix*(bq[2]/bl.z));
#endif`);
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 bP;varying vec3 bS;varying vec3 bN;varying vec3 bX;varying vec3 bY;varying vec3 bZ;float bk=0.,bt=0.;')
            .replace('#include <color_fragment>', `#include <color_fragment>
vec3 be=bS-abs(bP),bf=1.-step(.5,abs(bN));float pxs=length(fwidth(bP)),bw=min(.17,.24*min(bS.x,min(bS.y,bS.z))*2.);vec3 bq=(1.-smoothstep(vec3(0.),vec3(bw),be))*bf*(1.-smoothstep(bw*.45,bw*1.7,pxs));bk=max(bq.x,max(bq.y,bq.z));diffuseColor.rgb*=1.+.16*bk;
vec2 bc=vec2(0.);float ar=0.;${botones ? 'if(bN.y>.5&&min(bS.x,bS.z)>.95){bc=fract(bP.xz+bS.xz)-.5;float r=length(bc),f=1.-smoothstep(.09,.3,pxs);ar=(smoothstep(.37,.33,r)-smoothstep(.28,.24,r))*f;bt=smoothstep(.34,.3,r)*f;diffuseColor.rgb*=1.+.07*bt-.13*f*(smoothstep(.45,.37,r)-smoothstep(.37,.33,r));}' : ''}`)
            .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{vec3 g=sign(bP)*bq;vec3 a=(g.x*bX+g.y*bY+g.z*bZ)*.85;if(ar>0.)a+=(bc.x*bX+bc.y*bZ)*2.3*ar;normal=normalize(normal+a);}`);
    }; m.customProgramCacheKey = () => 'bisel' + botones; return m;
}
/** lista de piezas {c:[x,y,z,R00..R22], t:[x,y,z], k:[r,g,b], m, f, a} en studs -> un grupo que se puede mover entero */
export function piezas(lista, { cielo = false, sombra = true, centro = [0, 0, 0] } = {}) {
    const g = new T.Group(), S = new Map(), M = new T.Matrix4, E = new T.Matrix4, C = new T.Color;
    for (const p of lista) { if (p.a >= 1) continue; const k = p.f + (cielo ? 'cielo' : p.a > .05 ? 'vidrio' : CLASE[p.m] || 'liso'); S.has(k) || S.set(k, []); S.get(k).push(p); }
    for (const [k, L] of S) {
        const f = Object.keys(FORMA).find(x => k.startsWith(x)), cl = k.slice(f.length), ma = MAT[cl](), o = new T.InstancedMesh(FORMA[f], f === 'Block' && ['liso', 'metal', 'pasto'].includes(cl) ? bisel(ma, cl !== 'metal' ? 1 : 0) : ma, L.length); o.castShadow = sombra && cl !== 'neon' && cl !== 'cielo' && cl !== 'vidrio'; o.receiveShadow = o.castShadow; o.frustumCulled = false; o.userData = { lista: L, clase: cl };
        L.forEach((p, i) => { const c = p.c; M.set(c[3], c[4], c[5], (c[0] - centro[0]) * K, c[6], c[7], c[8], (c[1] - centro[1]) * K, c[9], c[10], c[11], (c[2] - centro[2]) * K, 0, 0, 0, 1); E.makeScale(p.t[0] * K, p.t[1] * K, p.t[2] * K); o.setMatrixAt(i, M.multiply(E)); o.setColorAt(i, C.setRGB(...p.k, T.SRGBColorSpace)); });
        o.computeBoundingSphere(); o.frustumCulled = true; g.add(o);
    }
    return g;
}
/** Para construir mundos a mano con las mismas piezas: o = new Obra(); o.caja([x,y,z],[ancho,alto,fondo],'#color','Neon',[rx,ry,rz]) en studs */
export class Obra {
    constructor() { this.L = []; this.m = new T.Matrix4; }
    en(m, f) { const a = this.m.clone(); this.m.multiply(m instanceof T.Matrix4 ? m : mat(...m)); f(this); this.m = a; return this; }
    pon(f, pos, t, c, m = 'SmoothPlastic', rot = [0, 0, 0], a = 0) { const q = this.m.clone().multiply(mat(pos, rot)), e = q.elements, k = new T.Color(c).getRGB({}, T.SRGBColorSpace); this.L.push({ f, m, a, t: [...t], k: [k.r, k.g, k.b], c: [e[12], e[13], e[14], e[0], e[4], e[8], e[1], e[5], e[9], e[2], e[6], e[10]] }); return this; }
    caja(p, t, c, m, r, a) { return this.pon('Block', p, t, c, m, r, a); }
    cuna(p, t, c, m, r, a) { return this.pon('Cuna', p, t, c, m, r, a); }
    bola(p, d, c, m, a) { return this.pon('Ball', p, typeof d === 'number' ? [d, d, d] : d, c, m, [0, 0, 0], a); }
    cil(p, d, h, c, m, r = [0, 0, 0], a) { const q = mat(p, r).multiply(mat([0, 0, 0], [0, 0, 90])); const g = this.m.clone(); this.m.multiply(q); this.pon('Cylinder', [0, 0, 0], [h, d, d], c, m, [0, 0, 0], a); this.m = g; return this; } // vertical
}
export function mat(p = [0, 0, 0], r = [0, 0, 0], e = 1) { return new T.Matrix4().compose(V(...p), new T.Quaternion().setFromEuler(new T.Euler(...r.map(x => x * PI / 180), 'YXZ')), V(e, e, e)); }
/** Piso que refleja, encima del piso del mundo */
export function espejo(w, h, y, { color = '#b79aff', fuerza = .5, res = 640 } = {}) {
    const o = new Reflector(new T.PlaneGeometry(w, h), { textureWidth: res, textureHeight: Math.round(res * 9 / 16), clipBias: .003, multisample: 0, shader: { name: 'espejo', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, fz: { value: fuerza }, tono: { value: col(color) } },
        vertexShader: `uniform mat4 textureMatrix;varying vec4 v;varying vec3 w;void main(){v=textureMatrix*vec4(position,1.);w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
        fragmentShader: `uniform sampler2D tDiffuse;uniform vec3 tono;uniform float fz;varying vec4 v;varying vec3 w;void main(){vec2 q=v.xy/v.w;vec3 c=vec3(0.);for(int i=-2;i<=2;i++)c+=min(texture2D(tDiffuse,q+vec2(0.,float(i)*.004)).rgb,vec3(2.));c/=5.;vec3 d=normalize(cameraPosition-w);float f=.28+.72*pow(1.-abs(d.y),2.5);gl_FragColor=vec4(c*tono*fz*f,1.);}` } });
    o.material.transparent = true; o.material.blending = T.AdditiveBlending; o.material.depthWrite = false; o.rotation.x = -PI / 2; o.position.y = y; o.renderOrder = 5; return o;
}
