// Genera una venta real (agrega producto al carrito) y captura el flujo completo.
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

await send('Page.enable');
await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 2, mobile: false });

// Ir a ventas
await send('Page.navigate', { url: `${BASE}/ventas` });
await sleep(3200);

// Clic en el primer botón "Agregar"
const r1 = await evaluar(`(() => {
  const btns = [...document.querySelectorAll('button')].filter(b => b.textContent.trim().toLowerCase().includes('agregar'));
  if (btns.length) { btns[0].click(); return 'click-agregar:' + btns.length; }
  return 'sin-boton';
})()`);
console.log('paso 1:', r1);
await sleep(2000);
await captura('11-venta-carrito');

// Agregar un segundo producto
const r2 = await evaluar(`(() => {
  const btns = [...document.querySelectorAll('button')].filter(b => b.textContent.trim().toLowerCase().includes('agregar'));
  if (btns.length) { btns[2].click(); return 'click2'; }
  return 'sin-boton2';
})()`);
console.log('paso 2:', r2);
await sleep(2000);
await captura('12-venta-dos-items');

const total = await evaluar(`(() => {
  const t = document.body.innerText.match(/Total:\\s*\\$\\s*[\\d.,]+/g);
  return t ? t.join(' | ') : 'sin total';
})()`);
console.log('total:', total);
ws.close();
