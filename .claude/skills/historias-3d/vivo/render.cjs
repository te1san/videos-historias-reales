// Dibuja un episodio:  node render.cjs carpeta_episodio salida [--toma 0,3] [--foto] [--paso n] [--escala .5] [--de 0] [--a 99]
const path = require('path'), fs = require('fs'), http = require('http'), { spawn } = require('child_process'), { chromium } = require('playwright');
const A = process.argv.slice(2), val = (k, d) => { const i = A.indexOf('--' + k); return i < 0 ? d : A[i + 1]; }, hay = k => A.includes('--' + k), EP = path.resolve(A[0]), OUT = path.resolve(A[1]), C = path.join(process.env.HOME, '.cache/historias3d/vivo'), MIME = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.glb': 'model/gltf-binary', '.ttf': 'font/ttf', '.png': 'image/png' };
const DIR = [['/vivo/', __dirname], ['/ep/', EP], ['/personajes/', C + '/personajes'], ['/mundos/', C + '/mundos'], ['/fuentes/', C + '/../fuentes'], ['/node_modules/', C + '/node_modules'], ['/audio/', OUT + '/audio']];
const sv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), d = DIR.find(x => u.startsWith(x[0])); if (!d) { r.writeHead(404); return r.end(); } fs.readFile(path.join(d[1], u.slice(d[0].length)), (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': MIME[path.extname(u)] || 'text/plain' }); r.end(b); }); });
(async () => {
    await new Promise(k => sv.listen(0, k)); const puerto = sv.address().port, E = +val('escala', 1), FPS = 24, foto = hay('foto'); fs.mkdirSync(OUT + '/tomas', { recursive: true });
    const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage(); let mal = 0; p.on('console', m => { const s = m.text(); if (!/GPU stall|Driver Message/.test(s)) console.log('  ·', s.slice(0, 700)); }); p.on('pageerror', e => { mal = 1; console.log('ERROR', e.stack.slice(0, 900)); });
    const ult = {}; await p.exposeFunction('_manda', (s) => { ult.b = Buffer.from(s, 'base64'); });
    await p.goto(`http://localhost:${puerto}/vivo/pagina.html?e=${E}&m=${val('muestras', 4)}`); await p.waitForFunction('window.listo||window.fallo', null, { timeout: 240000 }); if (await p.evaluate('window.fallo')) { console.log('ERROR al cargar', await p.evaluate('window.fallo')); process.exit(1); }
    const T = await p.evaluate('tomas()'); fs.writeFileSync(OUT + '/tomas.json', JSON.stringify(T)); if (hay('lista')) { await b.close(); process.exit(0); } const cuales = val('toma') ? val('toma').split(',').flatMap(x => { const [a, c] = x.split('-').map(Number); return c === undefined ? [a] : Array.from({ length: c - a + 1 }, (_, i) => a + i); }) : T.map((_, i) => i);
    for (const i of cuales) {
        const t0 = Date.now(), n = Math.round(T[i].dur * FPS), nom = `${OUT}/tomas/${String(i).padStart(2, '0')}`;
        if (foto) { const L = val('en') ? val('en').split(',').map(Number) : [.5]; for (const u of L) { await p.evaluate(([i, t]) => cuadro(i, t), [i, Math.min(n - 1, Math.round(u * n)) / FPS]); fs.writeFileSync(`${nom}-${Math.round(u * 100).toString().padStart(2, '0')}.jpg`, ult.b); } console.log(`foto ${i} ${((Date.now() - t0) / 1000 / L.length).toFixed(1)} s`); continue; }
        const paso = +val('paso', 1), ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS / paso), '-i', '-', '-c:v', 'libx264', '-crf', hay('borrador') ? '24' : '15', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', String(FPS), nom + '.p.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] });
        for (let f = 0; f < n; f += paso) { await p.evaluate(([i, t]) => cuadro(i, t), [i, f / FPS]); if (!ff.stdin.write(ult.b)) await new Promise(k => ff.stdin.once('drain', k)); if (mal) process.exit(1); }
        ff.stdin.end(); await new Promise(k => ff.on('close', k)); fs.renameSync(nom + '.p.mp4', nom + '.mp4'); console.log(`toma ${i} "${T[i].id}" ${T[i].dur.toFixed(2)} s, ${n} cuadros en ${((Date.now() - t0) / 1000).toFixed(0)} s`);
    }
    await b.close(); sv.close(); process.exit(mal);
})();
