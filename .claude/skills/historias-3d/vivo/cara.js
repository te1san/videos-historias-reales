// Caras vivas: cada rasgo es un número, así una emoción se convierte en otra de forma continua y exagerada.
import { lim, mez } from './motor.js';
// ap: ojos abiertos · arco: ojos de risa · ce/ca: ceja ángulo y altura · ci/cd: extra de cada ceja · ir: tamaño del iris · mx,my: mirada
// w: ancho de boca · s: sonrisa(+)/tristeza(-) · a: boca abierta · d: dientes · r: rubor · su: sudor · l: lágrimas · br: brillo de ojos · t: temblor
const N = { ap: .95, arco: 0, ce: 0, ca: 0, ci: 0, cd: 0, ir: 1, mx: 0, my: 0, w: 62, s: .7, a: 0, d: 0, r: 1, su: 0, l: 0, br: 0, t: 0 };
const E = (o) => ({ ...N, ...o });
export const CARAS = {
    neutral: N, feliz: E({ ap: 1, ce: -6, ca: -8, w: 104, s: 1, a: .6 }), risa: E({ arco: 1, ce: -8, ca: -14, w: 120, s: 1.1, a: 1, r: 1.5 }), burla: E({ ap: .68, ce: 6, cd: 16, ca: -6, w: 84, s: 1, a: .12, mx: 10 }),
    susto: E({ ap: 1.25, ce: -12, ca: -36, ir: .66, w: 50, s: -.3, a: .75, su: 1 }), panico: E({ ap: 1.42, ce: -18, ca: -52, ir: .5, w: 104, s: -.9, a: 1.35, su: 1, t: 1 }), terror: E({ ap: 1.5, ce: -22, ca: -60, ir: .36, w: 70, s: -1, a: .3, d: 1, su: 1, t: 1 }),
    culpa: E({ ap: .82, ce: -22, ca: 2, mx: 22, my: 12, w: 50, s: -.7, r: 1.4, su: 1 }), enojo: E({ ap: .74, ce: 26, ca: 18, w: 82, s: -.5, a: .28, d: 1 }), grito: E({ ap: 1.02, ce: 24, ca: 8, ir: .84, w: 112, s: -.4, a: 1.45 }), decidido: E({ ap: .84, ce: 20, ca: 12, w: 66, s: -.2, a: .14, d: 1 }),
    triste: E({ ap: .84, ce: -24, ca: 0, my: 6, w: 52, s: -.9, br: 1 }), llora: E({ ap: .7, ce: -28, ca: -4, w: 86, s: -1, a: .6, l: 1, br: 1 }), ternura: E({ ap: 1, ce: -18, ca: -8, w: 58, s: .8, br: 1, r: 1.7 }), duda: E({ ap: .88, ce: -4, cd: 18, ca: -14, mx: 12, my: -6, w: 50, s: -.2 }),
    orgullo: E({ ap: .6, ce: 10, w: 70, s: .9 }), serio: E({ ap: .64, ce: 12, ca: 10, w: 48, s: -.15 }), esfuerzo: E({ ap: .34, ce: 24, ca: 22, w: 92, s: -.3, a: .34, d: 1, su: 1 }), dolor: E({ ap: .05, ce: 22, ca: 22, w: 92, s: -.5, a: .7, d: 1 }), dormido: E({ ap: 0, w: 46, s: .1 }), malvado: E({ ap: .6, ce: 26, ca: 14, w: 96, s: 1, a: .3, d: 1 }), tragasaliva: E({ ap: 1.12, ce: -18, ca: -26, ir: .6, w: 40, s: -.5, su: 1, mx: -6 }) };
export const mezclaCara = (a, b, k) => { const A = typeof a === 'string' ? CARAS[a] : a, B = typeof b === 'string' ? CARAS[b] : b, o = {}; if (!A || !B) throw Error('cara que no existe: ' + a + ' / ' + b); for (const q in N) o[q] = mez(A[q], B[q], k); return o; };
const L = '#1d120f';
export function pintaCara(g, p, e, habla = 0, parp = 0, t = 0) {
    const S = g.canvas.width / 1024; g.setTransform(S, 0, 0, S, 0, 0); g.clearRect(0, 0, 1024, 1024); g.lineCap = g.lineJoin = 'round';
    const se = p.sepOjos || 1, oW = p.ojoW || 1, jx = e.t * Math.sin(t * 71) * 5, jy = e.t * Math.sin(t * 57) * 4;
    const tr = (d, w, c = L, al = 1) => { g.globalAlpha = al; g.strokeStyle = c; g.lineWidth = w; g.stroke(new Path2D(d)); g.globalAlpha = 1; }, re = (d, c, al = 1) => { g.globalAlpha = al; g.fillStyle = c; g.fill(new Path2D(d)); g.globalAlpha = 1; };
    const el = (x, y, a, b, c, al = 1) => { g.globalAlpha = al; g.fillStyle = c; g.beginPath(); g.ellipse(x, y, Math.max(0, a), Math.max(0, b), 0, 0, 7); g.fill(); g.globalAlpha = 1; };
    for (const s of [-1, 1]) {
        el(512 + s * 285 * se, 655, 62, 34, '#ff6b6b', Math.min(.6, .26 * e.r * (p.rubor || 1))); const x = 512 + s * 178 * se, y = 510, w = 92 * oW, h = 118 * oW, ap = e.ap * (1 - parp) * (1 - e.arco);
        if (e.arco > .5) tr(`M${x - w} ${y + 22} Q${x} ${y - 20 - 54 * e.arco} ${x + w} ${y + 22}`, 22); else if (ap < .16) tr(`M${x - w} ${y + 4} Q${x} ${y + 52} ${x + w} ${y + 4}`, 20);
        else {
            const H = h * ap, top = y + h * .55 - H * 1.45, bot = y + h * (.62 + .18 * Math.min(1.2, ap)), mx = e.mx + jx, my = e.my + jy, rx = 62 * e.ir * oW, ry = 84 * e.ir * oW;
            const f = `M${x - w} ${y + 18} C${x - w + 4} ${top + 6} ${x - 26} ${top - 10} ${x + s * 8} ${top - 10} C${x + 40} ${top - 10} ${x + w - 4} ${top + 8} ${x + w} ${y + 18} C${x + w - 6} ${bot + 4} ${x - w + 6} ${bot + 4} ${x - w} ${y + 18}Z`; re(f, '#fff'); g.save(); g.clip(new Path2D(f));
            const gr = g.createLinearGradient(0, y + 10 + my - ry, 0, y + 10 + my + ry); gr.addColorStop(0, p.ojos2 || p.ojos); gr.addColorStop(1, p.ojos); el(x + mx, y + 10 + my, rx + 4, ry + 4, L); el(x + mx, y + 10 + my, rx - 4, ry - 4, gr); el(x + mx, y + 4 + my, rx * .5, ry * .55, '#120a0a'); el(x + mx, y + 46 * e.ir + my, rx * .62, ry * .24, '#fff', .28);
            const b = 1 + .35 * e.br; el(x + mx - 18 * e.ir, y - 20 * e.ir + my, 21 * b * Math.sqrt(e.ir), 27 * b * Math.sqrt(e.ir), '#fff'); el(x + mx + 20 * e.ir, y + 36 * e.ir + my, 9 * (1 + e.br), 9 * (1 + e.br), '#fff'); if (e.br > .3) el(x, bot - 6, w * .7, 13 * e.br, '#bfeaff', .8); g.globalAlpha = .28; g.fillStyle = '#5a4a6a'; g.fillRect(x - w - 9, top - 20, 2 * w + 18, 34); g.globalAlpha = 1; g.restore();
            tr(`M${x - w - 4} ${y + 20} C${x - w + 2} ${top + 2} ${x - 26} ${top - 12} ${x + s * 8} ${top - 12} C${x + 40} ${top - 12} ${x + w - 2} ${top + 4} ${x + w + 4} ${y + 20}`, 19); tr(`M${x - w * .5} ${bot + 1} Q${x} ${bot + 9} ${x + w * .5} ${bot + 1}`, 7, L, .7);
            if (p.pestanas) tr(`M${x + s * w} ${y + 10} l${s * 30} -20 M${x + s * (w - 8)} ${y - 16} l${s * 28} -26`, 13);
        }
        const q = (s < 0 ? e.ci : e.cd), G = p.cejaG || 26; g.save(); g.translate(x, 340 + e.ca + (p.cejaY || 0) - Math.max(0, q) * .6 + jy); g.rotate(s * -(e.ce - q) * Math.PI / 180); g.scale(s, 1); const ce = `M-78 ${G * .55} Q-10 ${-G * 1.3} 88 ${G * .1} Q-6 ${-G * .1} -72 ${G * 1.35}Z`; re(ce, p.cejas); tr(ce, 8, p.cejas); g.restore();
        if (e.l > .05) { const la = 330 * e.l; re(`M${x - 34} 560 q34 22 68 0 l10 ${la} q-44 40 -88 0Z`, '#7fd6ff', .85); const q = (t * 1.6 + (s + 1) * .2) % 1; el(x - 4, 590 + la * q, 9, 26, '#fff', .8); }
    }
    if (p.nariz !== 0) tr('M498 640 q14 12 28 0', 9, '#a8573f', .7);
    if (p.bigote) { const bx = 512 + jx, by = 668 + 10 * e.a * (1 - e.s * .2) - 14 * e.a; for (const s of [-1, 1]) { const d = `M${bx} ${by - 14} C${bx + s * 50} ${by - 34} ${bx + s * 104} ${by - 12} ${bx + s * 150} ${by + 6} C${bx + s * 186} ${by + 16} ${bx + s * 196} ${by - 26} ${bx + s * 172} ${by - 40} C${bx + s * 232} ${by - 30} ${bx + s * 214} ${by + 50} ${bx + s * 140} ${by + 38} C${bx + s * 90} ${by + 32} ${bx + s * 40} ${by + 28} ${bx} ${by + 10}Z`; re(d, p.bigote); tr(d, 5, p.bigote); } }
    if (e.su > .05) { const q = (t * .5) % 1; re(`M868 ${300 + 90 * q} q44 74 0 92 q-44 -18 0 -92Z`, '#8fdcff', e.su * (1 - q * .6)); }
    const X = 512 + jx, Y = 735, a = e.a + habla * (1.05 - .3 * Math.min(1, e.a)), w = mez(e.w, mez(74, e.w, .5), Math.min(1, habla * 1.5)) * (1 - .1 * habla), s = e.s, cy = Y - 24 * s;
    if (a < .07) tr(`M${X - w} ${cy} Q${X} ${cy + 62 * s} ${X + w} ${cy}`, 15, '#3a1512');
    else {
        const up = cy + 18 * s, lo = cy + 26 * Math.max(-.2, s) + 150 * a, f = `M${X - w} ${cy} Q${X} ${up} ${X + w} ${cy} C${X + w * .97} ${lo} ${X - w * .97} ${lo} ${X - w} ${cy}Z`; re(f, '#7a1420'); g.save(); g.clip(new Path2D(f)); const hh = 120 * a; el(X, cy + hh * .95 + 14, w * .62, hh * .38 + 6, '#f2606c'); g.fillStyle = '#fff';
        if (e.d > .5) { g.fillRect(X - w, cy - 60, 2 * w, 60 + 190 * a); tr(`M${X - w} ${cy + 52 * a + 8} Q${X} ${cy + 62 * a + 10 * s + 8} ${X + w} ${cy + 52 * a + 8}`, 7, '#3a1512'); if (habla > .25) { re(`M${X - w * .7} ${cy + 30 * a} h${w * 1.4} v${60 * habla} h${-w * 1.4}Z`, '#7a1420'); } } else { g.beginPath(); g.rect(X - w, cy - 40, 2 * w, 40 + 9 * Math.abs(s) + 26 * Math.min(1, a * 1.4)); g.fill(); }
        g.restore(); tr(f, 11, '#3a1512');
    }
}
