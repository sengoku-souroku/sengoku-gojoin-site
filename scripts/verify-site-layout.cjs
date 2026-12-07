'use strict';
// Rendered layout regression check for the five site pages. Local preview only; no deployment.
// Drives installed headless Chrome through the DevTools protocol (Node 22+ global WebSocket/fetch).
// Measures viewport, full-bleed band and content widths, symmetric gutters, horizontal overflow,
// menu open/close stability and the fixed TOP control at 320-1440px.
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const arg = (name, fallback) => {
  const i = process.argv.indexOf('--' + name);
  return i > -1 ? process.argv[i + 1] : fallback;
};
const PORT = Number(arg('port', '4174'));
// --base checks a deployed copy read-only (e.g. the public Pages URL); default is the loopback preview.
const BASE = arg('base', `http://127.0.0.1:${PORT}`).replace(/\/$/, '');
const OUT = path.resolve(ROOT, arg('out', 'docs/v1.3-site/layout-verification.json'));
const SHOTS = arg('shots', '');
const LABEL = arg('label', 'current');
const CHROME = arg('chrome', [
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
].find(p => fs.existsSync(p)));
const PAGES = ['index.html', 'guide.html', 'support.html', 'changelog.html', 'privacy.html'];
const VIEWPORTS = [
  { width: 320, height: 568 }, { width: 375, height: 812 }, { width: 393, height: 852 },
  { width: 430, height: 932 }, { width: 820, height: 1180 }, { width: 1440, height: 900 },
];
const TOL = 1; // CSS px; sub-pixel rounding only.

class Cdp {
  constructor(url) {
    this.id = 0; this.pending = new Map(); this.listeners = new Set();
    this.ws = new WebSocket(url);
    this.ready = new Promise((resolve, reject) => { this.ws.onopen = resolve; this.ws.onerror = reject; });
    this.ws.onmessage = event => {
      const msg = JSON.parse(event.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message)); else resolve(msg.result);
      } else this.listeners.forEach(fn => fn(msg));
    };
  }
  send(method, params = {}) {
    const id = ++this.id;
    this.ws.send(JSON.stringify({ id, method, params }));
    return new Promise((resolve, reject) => this.pending.set(id, { resolve, reject }));
  }
  once(method, timeout = 20000) {
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => { this.listeners.delete(fn); reject(new Error('Timeout: ' + method)); }, timeout);
      const fn = msg => { if (msg.method === method) { clearTimeout(timer); this.listeners.delete(fn); resolve(msg.params); } };
      this.listeners.add(fn);
    });
  }
  async eval(expression) {
    const { result, exceptionDetails } = await this.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (exceptionDetails) throw new Error(exceptionDetails.exception?.description || exceptionDetails.text);
    return result.value;
  }
}

async function launch() {
  if (!CHROME) throw new Error('Chrome/Edge not found; pass --chrome <path>');
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'site-layout-'));
  const child = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', '--no-first-run', '--no-default-browser-check',
    '--disable-extensions', '--hide-scrollbars', '--force-color-profile=srgb', '--user-data-dir=' + profile, 'about:blank'],
  { stdio: 'ignore' });
  const portFile = path.join(profile, 'DevToolsActivePort');
  let port = '';
  for (let i = 0; i < 200 && !port; i++) {
    // Chrome may still hold the file open while writing it.
    try { port = fs.readFileSync(portFile, 'utf8').split('\n')[0].trim(); } catch (_) {}
    if (!port) await new Promise(r => setTimeout(r, 50));
  }
  if (!port) throw new Error('Chrome DevTools port not available');
  const target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json();
  const cdp = new Cdp(target.webSocketDebuggerUrl);
  await cdp.ready;
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  return { cdp, close: () => { try { cdp.ws.close(); } catch (_) {} child.kill(); try { fs.rmSync(profile, { recursive: true, force: true }); } catch (_) {} } };
}

async function open(cdp, page, vp) {
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: vp.width, height: vp.height, deviceScaleFactor: 1, mobile: vp.width <= 1024 });
  const loaded = cdp.once('Page.loadEventFired');
  await cdp.send('Page.navigate', { url: `${BASE}/${page}` });
  await loaded;
  await cdp.eval(`(async () => {
    document.querySelectorAll('img[loading="lazy"]').forEach(img => { img.loading = 'eager'; });
    await Promise.all([...document.images].map(img => img.complete ? 0 : new Promise(r => { img.onload = img.onerror = r; })));
    await document.fonts.ready;
    window.scrollTo(0, 0);
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  })()`);
}

// Runs in the page. Returns geometry only; assertions happen in Node.
const MEASURE = `(() => {
  const de = document.documentElement, vw = de.clientWidth;
  const box = el => { const b = el.getBoundingClientRect(); return { l: +b.left.toFixed(2), r: +b.right.toFixed(2), w: +b.width.toFixed(2), t: +b.top.toFixed(2), b: +b.bottom.toFixed(2) }; };
  const shown = el => { const cs = getComputedStyle(el); const b = el.getBoundingClientRect(); return cs.display !== 'none' && cs.visibility !== 'hidden' && b.width > 0 && b.height > 0; };
  const name = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\\s+/).join('.') : '');
  const bands = [];
  const add = (el, role) => { if (el && shown(el)) bands.push({ el: name(el), role, ...box(el) }); };
  add(document.querySelector('.preview-notice:not([hidden])'), 'band');
  add(document.querySelector('.site-header'), 'band');
  add(document.querySelector('.page-surface'), 'band');
  add(document.querySelector('.site-footer'), 'band');
  const main = document.querySelector('main');
  if (main && !main.classList.contains('shell')) [...main.children].forEach(el => add(el, el.classList.contains('shell') ? 'content' : 'band'));
  const shells = [...document.querySelectorAll('.shell')].filter(shown).map(el => { const b = box(el); return { el: name(el), ...b, left: b.l, right: +(vw - b.r).toFixed(2), inSurface: !!el.closest('.page-surface') }; });
  const skip = el => el.closest('.sr-only,.skip-link,[hidden]');
  const clipped = el => { for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (o !== 'visible') return true; } return false; };
  const overflow = [...document.body.querySelectorAll('*')].filter(el => !skip(el) && shown(el) && getComputedStyle(el).position !== 'fixed' && !clipped(el))
    .map(el => ({ el: name(el), ...box(el) })).filter(b => b.r > vw + ${TOL} || b.l < -${TOL}).slice(0, 12);
  const top = document.querySelector('.back-to-top');
  const menu = document.querySelector('.mobile-menu');
  const panel = document.querySelector('.mobile-menu .header-nav');
  return {
    vw, innerWidth, scrollWidth: de.scrollWidth, bodyScrollWidth: document.body.scrollWidth, scrollY: Math.round(scrollY),
    scrollMax: Math.max(0, de.scrollHeight - innerHeight), pageHeight: de.scrollHeight, innerHeight,
    overflowX: { html: getComputedStyle(de).overflowX, body: getComputedStyle(document.body).overflowX },
    bands, shells, overflow, previewNoticeVisible: !!document.querySelector('.preview-notice:not([hidden])'),
    top: top && { hidden: top.hidden, position: getComputedStyle(top).position, ...box(top) },
    menu: menu && { display: getComputedStyle(menu).display, open: menu.open, expanded: document.querySelector('#menu-toggle')?.getAttribute('aria-expanded'), panel: panel && shown(panel) ? box(panel) : null },
  };
})()`;

// Interactive elements and footer text under the TOP control (viewport coordinates).
const UNDER_TOP = `(() => {
  const top = document.querySelector('.back-to-top');
  if (!top || top.hidden) return null;
  const t = top.getBoundingClientRect();
  const hit = b => b.right > t.left && b.left < t.right && b.bottom > t.top && b.top < t.bottom;
  const inside = b => b.left >= t.left && b.right <= t.right && b.top >= t.top && b.bottom <= t.bottom;
  const label = el => (el.getAttribute('aria-label') || el.textContent || el.tagName).trim().replace(/\\s+/g, ' ').slice(0, 40);
  const items = [...document.querySelectorAll('a,button,summary,input,select,textarea')].filter(el => el !== top && !el.closest('.top-anchor,.sr-only,.skip-link,[hidden]') && !el.closest('.mobile-menu:not([open]) .header-nav'));
  const out = { partial: [], full: [], important: [], footerText: [] };
  for (const el of items) for (const b of el.getClientRects()) {
    if (!b.width || !hit(b)) continue;
    (inside(b) ? out.full : out.partial).push(label(el));
    if (el.matches('.button,.app-store-badge,.app-store-link,.header-store,#menu-toggle,.header-nav a,.footer-nav a')) out.important.push(label(el));
  }
  for (const el of document.querySelectorAll('.site-footer p,.site-footer li')) for (const b of el.getClientRects()) if (b.width && hit(b)) out.footerText.push(label(el));
  return out;
})()`;

async function scrollTo(cdp, y) {
  return cdp.eval(`(async () => { window.scrollTo(0, ${y}); window.dispatchEvent(new Event('scroll'));
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); return Math.round(scrollY); })()`);
}

async function shot(cdp, file, full) {
  const params = { format: 'png' };
  if (full) {
    const h = await cdp.eval('document.documentElement.scrollHeight');
    const w = await cdp.eval('document.documentElement.clientWidth');
    Object.assign(params, { captureBeyondViewport: true, clip: { x: 0, y: 0, width: w, height: h, scale: 1 } });
  }
  const { data } = await cdp.send('Page.captureScreenshot', params);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, Buffer.from(data, 'base64'));
}

const checks = [];
const check = (name, ok, detail = '') => checks.push({ name, pass: Boolean(ok), detail });
const near = (a, b) => Math.abs(a - b) <= TOL;

function layoutChecks(tag, m) {
  check(`${tag}: no horizontal overflow (scrollWidth ${m.scrollWidth} / viewport ${m.vw})`, m.scrollWidth <= m.vw && m.bodyScrollWidth <= m.vw);
  check(`${tag}: overflow is not masked on html/body`, !['hidden', 'clip'].includes(m.overflowX.html) && !['hidden', 'clip'].includes(m.overflowX.body), JSON.stringify(m.overflowX));
  const badBands = m.bands.filter(b => b.role === 'band' && !(near(b.l, 0) && near(b.r, m.vw)));
  check(`${tag}: section backgrounds span the full viewport`, !badBands.length, JSON.stringify(badBands.map(b => [b.el, b.l, b.r])));
  const asym = m.shells.filter(s => Math.abs(s.left - s.right) > TOL || s.left < 12);
  check(`${tag}: content gutters symmetric (>=12px)`, !asym.length, JSON.stringify(asym.map(s => [s.el, s.left, s.right])));
  check(`${tag}: no element extends past the viewport`, !m.overflow.length, JSON.stringify(m.overflow.map(o => [o.el, o.l, o.r])));
}

const summary = (m, mid) => {
  const surface = m.bands.find(b => b.el.includes('page-surface'));
  const sections = m.bands.filter(b => b.el.startsWith('section'));
  const inner = m.shells.filter(s => s.inSurface);
  const shell = inner.find(s => s.t >= 0) || inner[0];
  return { viewport: m.vw, pageHeight: m.pageHeight, scrollWidth: m.scrollWidth, surfaceWidth: surface && surface.w,
    narrowestBand: Math.min(...m.bands.filter(b => b.role === 'band').map(b => b.w)), sectionWidths: [...new Set(sections.map(s => s.w))],
    gutter: shell && [shell.left, shell.right], contentWidth: shell && shell.w, midScrollY: mid };
};

(async () => {
  const { cdp, close } = await launch();
  const cssSha256 = require('crypto').createHash('sha256').update(fs.readFileSync(path.join(ROOT, 'style.css'))).digest('hex');
  const report = { label: LABEL, base: BASE, generated: new Date().toISOString(), cssSha256, viewports: VIEWPORTS.map(v => v.width), scope: 'Local headless Chrome rendering (DPR 1, scrollbars hidden); not Safari/VoiceOver acceptance', pages: {} };
  try {
    for (const page of PAGES) {
      for (const vp of VIEWPORTS) {
        const tag = `${page} @${vp.width}`;
        await open(cdp, page, vp);
        const atTop = await cdp.eval(MEASURE);
        layoutChecks(tag + ' top', atTop);
        const mid = await scrollTo(cdp, Math.round(atTop.scrollMax * 0.45));
        const atMid = await cdp.eval(MEASURE);
        layoutChecks(tag + ' mid-scroll', atMid);
        check(`${tag}: header and page surface share one width`, near(atMid.bands.find(b => b.el.includes('site-header')).w, atMid.bands.find(b => b.el.includes('page-surface')).w));
        const row = { top: summary(atTop, 0), mid: summary(atMid, mid) };
        const topShown = atMid.top && !atMid.top.hidden;
        if (mid >= 640) {
          check(`${tag}: TOP control shown, fixed, inside viewport`, topShown && atMid.top.position === 'fixed' && atMid.top.l >= 0 && atMid.top.r <= atMid.vw && atMid.top.b <= atMid.innerHeight);
          row.top_control = { right: +(atMid.vw - atMid.top.r).toFixed(2), bottom: +(atMid.innerHeight - atMid.top.b).toFixed(2), width: atMid.top.w };
          const hiddenTop = await cdp.eval(`(() => { const t = document.querySelector('.back-to-top'); t.hidden = true; return document.querySelector('.page-surface').getBoundingClientRect().width; })()`);
          await cdp.eval(`document.querySelector('.back-to-top').hidden = false`);
          check(`${tag}: TOP control does not change layout width`, near(hiddenTop, row.mid.surfaceWidth), `${hiddenTop} vs ${row.mid.surfaceWidth}`);
          // Sample the whole scroll range for covered controls; the page end must be clear.
          const samples = { positions: 0, partial: new Set(), full: new Set(), important: new Set() };
          for (let y = 640; y <= atMid.scrollMax + 199; y += 160) {
            await scrollTo(cdp, Math.min(y, atMid.scrollMax));
            const u = await cdp.eval(UNDER_TOP);
            if (!u) continue;
            samples.positions++;
            u.partial.forEach(x => samples.partial.add(x)); u.full.forEach(x => samples.full.add(x)); u.important.forEach(x => samples.important.add(x));
          }
          await scrollTo(cdp, atMid.scrollMax);
          const end = await cdp.eval(UNDER_TOP);
          check(`${tag}: page end - TOP control covers no link, control or footer text`, end && !end.partial.length && !end.full.length && !end.footerText.length, JSON.stringify(end));
          check(`${tag}: no control is ever fully hidden under TOP`, !samples.full.size, [...samples.full].join(' | '));
          row.top_overlap = { sampledPositions: samples.positions, partiallyUnderAtSomePoint: [...samples.partial], importantPartially: [...samples.important] };
          await scrollTo(cdp, mid);
        } else {
          check(`${tag}: short page keeps TOP hidden`, !topShown, `mid scroll ${mid}`);
        }
        if (vp.width < 1100) {
          await cdp.eval(`(async () => { document.querySelector('#menu-toggle').click(); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); })()`);
          const open_ = await cdp.eval(MEASURE);
          layoutChecks(tag + ' menu open', open_);
          const p = open_.menu.panel;
          check(`${tag}: menu opens in place, panel inside viewport, TOP hidden`, open_.menu.open && open_.menu.expanded === 'true' && p && p.l >= -TOL && p.r <= open_.vw + TOL && (!open_.top || open_.top.hidden) && open_.scrollY === atMid.scrollY, JSON.stringify(p));
          const sameWidth = summary(open_, mid);
          check(`${tag}: content width unchanged by menu open`, sameWidth.surfaceWidth === row.mid.surfaceWidth && JSON.stringify(sameWidth.gutter) === JSON.stringify(row.mid.gutter) && open_.scrollWidth === atMid.scrollWidth);
          row.menu = { panel: p && [p.l, p.r, p.w], headerWidth: open_.bands.find(b => b.el.includes('site-header')).w };
          await cdp.eval(`(async () => { document.querySelector('#menu-toggle').click(); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); })()`);
          const closed = await cdp.eval(MEASURE);
          check(`${tag}: menu closes, width restored`, !closed.menu.open && closed.menu.expanded === 'false' && summary(closed, mid).surfaceWidth === row.mid.surfaceWidth);
        }
        report.pages[tag] = row;
        if (SHOTS && page === 'index.html') {
          if (vp.width === 393) {
            const y = await cdp.eval(`Math.round(document.querySelector('#new').getBoundingClientRect().top + scrollY - document.querySelector('.site-header').offsetHeight - 120)`);
            await scrollTo(cdp, y);
            await shot(cdp, path.join(SHOTS, 'phone-mid-scroll.png'), false);
            await cdp.eval(`(async () => { document.querySelector('#menu-toggle').click(); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); })()`);
            await shot(cdp, path.join(SHOTS, 'phone-mid-menu.png'), false);
            await cdp.eval(`document.querySelector('#menu-toggle').click()`);
            await scrollTo(cdp, 0);
            await shot(cdp, path.join(SHOTS, 'phone-full.png'), true);
          }
          if (vp.width === 320) {
            const y = await cdp.eval(`Math.round(document.querySelector('#new').getBoundingClientRect().top + scrollY - document.querySelector('.site-header').offsetHeight - 80)`);
            await scrollTo(cdp, y);
            await shot(cdp, path.join(SHOTS, 'narrow-mid-scroll.png'), false);
            await scrollTo(cdp, atTop.scrollMax);
            await shot(cdp, path.join(SHOTS, 'narrow-page-end.png'), false);
          }
          if (vp.width === 820) { await scrollTo(cdp, 0); await shot(cdp, path.join(SHOTS, 'tablet-full.png'), true); }
          if (vp.width === 1440) { await scrollTo(cdp, 0); await shot(cdp, path.join(SHOTS, 'desktop-full.png'), true); }
        }
      }
    }
  } finally { close(); }
  report.passed = checks.filter(c => c.pass).length;
  report.total = checks.length;
  report.checks = checks;
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, JSON.stringify(report, null, 2) + '\n');
  console.log(`${report.passed}/${report.total} layout checks PASS (${LABEL})`);
  checks.filter(c => !c.pass).slice(0, 40).forEach(c => console.log('FAIL', c.name, c.detail));
  process.exit(report.passed === report.total ? 0 : 1);
})().catch(error => { console.error(error); process.exit(2); });
