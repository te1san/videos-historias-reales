// node marca.mjs banner|perfil salida.png
import fs from 'fs'; import { servir, navegador } from './servidor.mjs';
const [v = 'banner', out = v + '.png'] = process.argv.slice(2), { s, url } = await servir(), b = await navegador(), p = await b.newPage();
p.on('pageerror', e => console.error(e)); await p.goto(`${url}/marca.html?v=${v}`); await p.waitForFunction('window.listo', null, { timeout: 120000 });
const d = await p.evaluate(() => document.getElementById('f').toDataURL('image/png')); fs.writeFileSync(out, Buffer.from(d.split(',')[1], 'base64')); await b.close(); s.close();
