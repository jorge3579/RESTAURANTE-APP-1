// Flujo completo de venta: agregar productos, confirmar y capturar comprobante.
import fs from 'node:fs';
import path from 'node:path';

const PORT = process.argv[2] || '9227';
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

await send('Page.enable');
await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 2, mobile: false });

// A. Venta con carrito
await send('Page.navigate', { url: `${BASE}/ventas` });
await sleep(3200);
await evaluar(`(() => {
  const b = [...document.querySelectorAll('button')].filter(x => x.textContent.trim().toLowerCase().includes('agregar'));
  if (b[0]) b[0].click();
  return b.length;
})()`);
await sleep(1600);
await evaluar(`(() => {
  const b = [...document.querySelectorAll('button')].filter(x => x.textContent.trim().toLowerCase().includes('agregar'));
  if (b[2]) b[2].click();
  return 'ok';
})()`);
await sleep(1800);
await captura('11-venta-carrito');

// B. Confirmar
const confirmado = await evaluar(`(() => {
  const b = [...document.querySelectorAll('button')].find(x => x.textContent.trim().toLowerCase().includes('confirmar venta'));
  if (!b) return 'sin-boton';
  if (b.disabled) return 'deshabilitado';
  b.click();
  return 'click';
})()`);
console.log('confirmar:', confirmado);
await sleep(5000);
await captura('12-venta-confirmada');

const texto = await evaluar(`document.body.innerText.replace(/\\s+/g,' ').slice(0,400)`);
console.log('texto tras confirmar:', texto);

ws.close();
