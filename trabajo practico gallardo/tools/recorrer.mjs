// Recorre todos los módulos del sistema C# autenticado y captura cada pantalla.
import fs from 'node:fs';
import path from 'node:path';

const PORT = process.argv[2] || '9226';
const OUT = process.argv[3] || 'shots';
const BASE = 'http://localhost:5050/stock';
fs.mkdirSync(OUT, { recursive: true });

const lista = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
const page = lista.find((t) => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
const send = (method, params = {}) =>
  new Promise((resolve, reject) => {
    const mid = ++id;
    pending.set(mid, { resolve, reject });
    ws.send(JSON.stringify({ id: mid, method, params }));
  });
await new Promise((r) => ws.addEventListener('open', r));
ws.addEventListener('message', (ev) => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) {
    const p = pending.get(m.id);
    pending.delete(m.id);
    m.error ? p.reject(new Error(JSON.stringify(m.error))) : p.resolve(m.result);
  }
});
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function evaluar(expr) {
  const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails));
  return r.result.value;
}
async function captura(nombre) {
  const r = await send('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(path.join(OUT, `${nombre}.png`), Buffer.from(r.data, 'base64'));
  console.log('capturado:', nombre);
}
async function ir(ruta, espera = 2600) {
  await send('Page.navigate', { url: `${BASE}/${ruta}` });
  await sleep(espera);
}

await send('Page.enable');
await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 2, mobile: false });

const pantallas = [
  ['', '01-panel'],
  ['productos', '02-productos'],
  ['stock', '03-movimientos'],
  ['ventas', '04-ventas'],
  ['reportes', '05-reportes'],
  ['categorias', '06-categorias'],
  ['proveedores', '07-proveedores'],
  ['usuarios', '08-usuarios'],
  ['administracion', '09-administracion'],
  ['cambiar-clave', '10-cambiar-clave'],
];

for (const [ruta, nombre] of pantallas) {
  await ir(ruta);
  const url = await evaluar('location.href');
  const titulo = await evaluar("(document.querySelector('h4,h3,h1,h5')||{}).textContent||''");
  await captura(nombre);
  console.log('   ->', url, '|', String(titulo).trim().slice(0, 60));
}

ws.close();
