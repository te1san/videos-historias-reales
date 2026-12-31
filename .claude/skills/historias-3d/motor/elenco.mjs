// node elenco.mjs salida.png  -> hoja con todos los personajes
import { servir, navegador } from './servidor.mjs';
const { s, url } = await servir(), b = await navegador(), p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
p.on('console', m => console.log(m.text().slice(0,900))); p.on('pageerror', e => console.error(e));
await p.goto(url + '/elenco.html?v=' + (process.argv[3] || 1)); await p.waitForFunction('window.listo', null, { timeout: 120000 }); await p.screenshot({ path: process.argv[2] || 'elenco.png' }); await b.close(); s.close();
