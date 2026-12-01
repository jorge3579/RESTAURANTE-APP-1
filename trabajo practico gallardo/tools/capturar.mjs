// Captura de pantallas reales del módulo C# StockSmartRestaurantQR vía Chrome DevTools Protocol.
// Uso: node capturar.mjs <puertoCDP> <carpetaSalida>
import fs from 'node:fs';
import path from 'node:path';

const USUARIO = process.env.DFD_USUARIO || 'admin';
const CLAVE = process.env.DFD_CLAVE || '';
const PORT = process.argv[2] || '9226';
const OUT = process.argv[3] || 'shots';
const BASE = 'http://localhost:5050/stock';
fs.mkdirSync(OUT, { recursive: true });

const lista = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
const page = lista.find((t) => t.type === 'page');
if (!page) throw new Error('No hay pestaña disponible');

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
  const r = await send('Runtime.evaluate', {
    expression: expr,
    returnByValue: true,
    awaitPromise: true,
  });
  if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails));
  return r.result.value;
}

async function ir(url, espera = 2200) {
  await send('Page.navigate', { url });
  await sleep(espera);
}

async function captura(nombre) {
  const r = await send('Page.captureScreenshot', {
    format: 'png',
    captureBeyondViewport: false,
  });
  const archivo = path.join(OUT, `${nombre}.png`);
  fs.writeFileSync(archivo, Buffer.from(r.data, 'base64'));
  console.log('capturado:', nombre);
}

await send('Page.enable');
await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', {
  width: 1440,
  height: 900,
  deviceScaleFactor: 2,
  mobile: false,
});

// 1. Login
await ir(`${BASE}/login`);
await captura('01-login');

// 2. Iniciar sesión: el formulario postea a /auth/login
await evaluar(`(() => {
  const u = document.querySelector('input[name="Username"], input[id*="suario"], input[type="text"]');
  const p = document.querySelector('input[type="password"]');
  if (u) { u.value = USUARIO; u.dispatchEvent(new Event('input', { bubbles: true })); u.dispatchEvent(new Event('change', { bubbles: true })); }
  if (p) { p.value = CLAVE; p.dispatchEvent(new Event('input', { bubbles: true })); p.dispatchEvent(new Event('change', { bubbles: true })); }
  return { user: !!u, pass: !!p };
})()`);

// Envía el formulario real (Blazor usa antiforgery + handler)
await evaluar(`(() => {
  const form = document.querySelector('form');
  const btn = document.querySelector('button[type="submit"], button');
  if (btn) { btn.click(); return 'click'; }
  if (form) { form.requestSubmit(); return 'submit'; }
  return 'nada';
})()`);
await sleep(4500);
await captura('02-panel');

console.log('URL actual:', await evaluar('location.href'));
ws.close();
