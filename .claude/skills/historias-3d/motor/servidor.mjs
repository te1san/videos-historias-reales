import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { fileURLToPath } from 'url';
export const MOTOR = path.dirname(fileURLToPath(import.meta.url)), SKILL = path.dirname(MOTOR);
export const DEPS = process.env.HISTORIAS3D_CACHE || path.join(process.env.HOME || '/root', '.cache/historias3d');
const T = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.woff2': 'font/woff2' };
export function servir() {
  return new Promise(ok => { const s = http.createServer((q, r) => {
    const u = decodeURIComponent(new URL(q.url, 'http://x').pathname);
    const base = u.startsWith('/node_modules/') ? DEPS : u.startsWith('/assets/') ? SKILL : MOTOR, f = path.join(base, path.normalize(u));
    if (!f.startsWith(base) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
  }).listen(0, '127.0.0.1', () => ok({ s, url: `http://127.0.0.1:${s.address().port}` })); });
}
export async function navegador() {
  const { chromium } = createRequire(import.meta.url)('playwright');
  return chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
}
