// Opens every document in Microsoft Edge and reports text past the sheet, broken pictures, repeated page numbers and errors.
// First: npm run build, then npx vite preview --port 4194. If documents were added, set DOCS to their number.
// node tools/check-documents.mjs measure                    -> also writes tools/measure.json, with the pages of text in each
// node tools/check-documents.mjs shot out.png 5:1 27:2      -> pictures of single sheets (document:sheet)
import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [mode, ...args] = process.argv.slice(2);
const port = 9300 + Math.floor(Math.random() * 500);
const edge = spawn('C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe', ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${mkdtempSync(join(tmpdir(), 'shoot-'))}`, '--no-first-run', '--window-size=1100,1300', 'about:blank'], { stdio: 'ignore' });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let target;
for (let i = 0; i < 60 && !target; i += 1) {
  await wait(250);
  target = await fetch(`http://127.0.0.1:${port}/json`).then((r) => r.json()).then((l) => l.find((t) => t.type === 'page')).catch(() => null);
}
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let id = 0;
const pend = new Map();
const errors = [];
ws.onmessage = (e) => {
  const m = JSON.parse(e.data);
  if (m.id) { pend.get(m.id)(m); pend.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
  if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map((a) => a.value).join(' '));
};
const send = (method, params = {}) => new Promise((r) => { id += 1; pend.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const run = async (expression) => { const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails)); return r.result.result.value; };
await send('Runtime.enable');
await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 1100, height: 1300, deviceScaleFactor: 1, mobile: false });
const base = 'http://localhost:4194/';
await send('Page.navigate', { url: base });
await wait(1500);
await run(`sessionStorage.setItem('dms-notice-read','1')`);
await send('Page.reload');
await wait(1500);
const open = (n) => run(`(async () => {
  location.hash = '#/doc/DMS-${String(n).padStart(4, '0')}';
  for (let i = 0; i < 80; i++) { await new Promise((r) => setTimeout(r, 30)); if (document.querySelector('main h1')?.textContent && document.title.includes('${String(n).padStart(4, '0')}') && document.querySelector('.sheet')) break; }
  await new Promise((r) => setTimeout(r, 60));
  document.querySelectorAll('.sheets img').forEach((i) => (i.loading = 'eager'));
  await Promise.all([...document.querySelectorAll('.sheets img')].map((i) => i.decode().catch(() => 0)));
  for (let i = 0; i < 200 && document.querySelector('.sheet-wait'); i++) await new Promise((r) => setTimeout(r, 30));
  const s = document.querySelector('.sheets');
  return { slug: s.dataset.slug, pages: Number(s.dataset.pages) || 0, sheets: s.children.length,
    over: [...s.querySelectorAll('.sheet-text')].filter((t) => t.scrollHeight > t.clientHeight + 6 || t.scrollWidth > t.clientWidth + 112).map((t) => [t.scrollHeight, t.scrollWidth].join('x')),
    broken: [...s.querySelectorAll('img')].filter((i) => !i.naturalWidth).map((i) => i.getAttribute('src')), stamps: [...s.querySelectorAll('.page-stamp')].map((p) => p.textContent.slice(4)) };
})()`);
if (mode === 'measure') {
  const all = [];
  for (let n = 1; n <= Number(process.env.DOCS ?? 114); n += 1) all.push(await open(n));
  writeFileSync(join(import.meta.dirname, 'measure.json'), JSON.stringify(all));
  console.log('documents', all.length, 'sheets', all.reduce((n, d) => n + d.sheets, 0));
  console.log('overflow', JSON.stringify(all.filter((d) => d.over.length).map((d) => [d.slug, d.over])));
  console.log('broken', JSON.stringify(all.filter((d) => d.broken.length).map((d) => [d.slug, d.broken])));
  const stamps = all.flatMap((d) => (d.pages ? d.stamps : []));
  console.log('duplicate stamps', stamps.length - new Set(stamps).size);
} else {
  const shots = [];
  for (const a of args.slice(1)) {
    const [d, p] = a.split(':').map(Number);
    await open(d);
    const box = await run(`(() => { const r = document.querySelectorAll('.sheet')[${p - 1}].getBoundingClientRect(); return { x: r.x + scrollX, y: r.y + scrollY, width: r.width, height: r.height, scale: 1 }; })()`);
    const r = await send('Page.captureScreenshot', { format: 'png', clip: box, captureBeyondViewport: true });
    shots.push(r.result.data);
  }
  shots.forEach((s, i) => writeFileSync(args[0].replace('.png', `-${i}.png`), Buffer.from(s, 'base64')));
}
console.log('errors', errors.length, errors.slice(0, 4).join('\n'));
await send('Browser.close').catch(() => 0);
edge.kill();
process.exit(0);

