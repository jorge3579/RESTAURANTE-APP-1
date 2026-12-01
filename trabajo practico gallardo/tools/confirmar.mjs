// Confirma la venta, captura comprobante y reportes generados.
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

// Confirmar la venta (el carrito ya tiene 2 ítems desde el paso anterior)
const rc = await evaluar(`(() => {
  const b = [...document.querySelectorAll('button')].find(x => x.textContent.trim().toLowerCase().includes('confirmar venta'));
  if (b) { b.click(); return 'confirmada'; }
  return 'sin-boton-confirmar';
})()`);
console.log('confirmar:', rc);
await sleep(4000);
await captura('13-venta-confirmada');

const aviso = await evaluar(`(() => {
  const t = document.body.innerText;
  const m = t.match(/(V-[0-9-]+)|(comprobante[^\\n]*)|(error[^\\n]*)/gi);
  return m ? m.slice(0,5).join(' | ') : 'sin aviso';
})()`);
console.log('aviso:', aviso);

// Panel actualizado con la venta
await send('Page.navigate', { url: `${BASE}/` });
await sleep(3200);
await captura('14-panel-con-venta');

// Reportes
await send('Page.navigate', { url: `${BASE}/reportes` });
await sleep(3000);
await captura('15-reportes-generados');

// Movimientos
await send('Page.navigate', { url: `${BASE}/stock` });
await sleep(3000);
await captura('16-movimientos-con-venta');

console.log('url final:', await evaluar('location.href'));
ws.close();
