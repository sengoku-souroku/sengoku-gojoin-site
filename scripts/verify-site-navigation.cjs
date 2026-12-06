'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync('navigation.js', 'utf8');
let count = 0;
function test(name, run) { run(); count++; process.stdout.write(`PASS ${name}\n`); }
function setup(options = {}) {
  const docEvents = {}, winEvents = {}, menuEvents = {}, styles = {}, observers = [];
  const elements = {};
  function element(id, inMenu = false) {
    return elements[id] = { id, inMenu, attrs: {}, hidden: false,
      focus() { document.activeElement = this; },
      hasAttribute(name) { return name in this.attrs; },
      setAttribute(name, value) { this.attrs[name] = value; },
      scrollIntoView(value) { this.scrolled = value; },
      closest() { return this.href ? this : null; } };
  }
  const root = { classList: { add() {} }, style: { setProperty(k, v) { styles[k] = v; } } };
  const header = { height: 76, getBoundingClientRect() { return { height: this.height }; } };
  const menu = { open: false, contains(node) { return !!node?.inMenu; }, addEventListener(k, fn) { menuEvents[k] = fn; } };
  const toggle = element('menu-toggle', true), brand = element('brand'), top = element('top'), target = element('features');
  const topLink = element('to-top'); topLink.href = 'https://local.test/#top';
  const document = { documentElement: root, activeElement: null,
    querySelector: selector => ({ '.site-header': header, '.mobile-menu': menu, '#menu-toggle': toggle, '.back-to-top': topLink, '.brand-link': brand })[selector],
    getElementById: id => elements[id] || null,
    addEventListener(k, fn) { docEvents[k] = fn; } };
  const location = new URL(options.url || 'https://local.test/index.html');
  const narrow = { matches: options.narrow ?? true }, reduced = { matches: options.reduced ?? false };
  const history = [];
  const window = { location, scrollY: 0, matchMedia: q => q.includes('reduced') ? reduced : narrow,
    history: { pushState(a, b, hash) { history.push(hash); location.hash = hash; } },
    addEventListener(k, fn) { winEvents[k] = fn; }, setTimeout(fn) { fn(); }, requestAnimationFrame(fn) { fn(); },
    ResizeObserver: class { constructor(fn) { observers.push(fn); } observe() {} } };
  vm.runInNewContext(source, { window, document, URL });
  const api = { document, window, menu, toggle, brand, target, top, topLink, styles, narrow, reduced, history, observers,
    open() { menu.open = true; menuEvents.toggle(); },
    key(key) { let prevented = false; docEvents.keydown({ key, preventDefault() { prevented = true; } }); return prevented; },
    link(href, inside = true) { const link = element('link', inside); link.href = href; return link; },
    click(node, extra = {}) { let prevented = false; docEvents.click({ target: node, button: 0, preventDefault() { prevented = true; }, ...extra }); return prevented; },
    scroll(y) { window.scrollY = y; winEvents.scroll(); },
    blur(relatedTarget = document.activeElement) { menuEvents.focusout({ relatedTarget }); }, resize() { winEvents.resize(); }, hash() { winEvents.hashchange(); }, show() { winEvents.pageshow(); } };
  return api;
}
test('actual header height supplies anchor offset', () => { const a=setup(); assert.equal(a.styles['--header-height'], '76px'); });
test('header size observation handles wrapped/enlarged text', () => { const a=setup(); a.observers[0](); assert.equal(a.styles['--header-height'], '76px'); });
test('initial TOP control is hidden', () => assert.equal(setup().topLink.hidden, true));
test('TOP appears at scroll threshold', () => { const a=setup(); a.scroll(639); assert.equal(a.topLink.hidden,true); a.scroll(640); assert.equal(a.topLink.hidden,false); });
test('open disclosure reports expanded state', () => { const a=setup(); a.open(); assert.equal(a.toggle.attrs['aria-expanded'],'true'); });
test('open menu hides utility control', () => { const a=setup(); a.scroll(900); a.open(); assert.equal(a.topLink.hidden,true); });
test('Escape closes menu and returns focus', () => { const a=setup(); a.open(); assert.equal(a.key('Escape'),true); assert.equal(a.menu.open,false); assert.equal(a.document.activeElement,a.toggle); });
test('Escape outside a closed menu is untouched', () => assert.equal(setup().key('Escape'),false));
test('outside click closes without stealing focus', () => { const a=setup(); a.open(); const other=a.link('https://other.test/',false); other.focus(); a.click(other); assert.equal(a.menu.open,false); assert.equal(a.document.activeElement,other); });
test('Tab leaving menu closes without focus trap', () => { const a=setup(); a.open(); a.brand.focus(); a.blur(); assert.equal(a.menu.open,false); assert.equal(a.document.activeElement,a.brand); });
test('focus within menu keeps it open', () => { const a=setup(); a.open(); a.toggle.focus(); a.blur(); assert.equal(a.menu.open,true); });
test('leaving the document preserves a usable return location', () => { const a=setup(); a.open(); a.blur(null); assert.equal(a.menu.open,true); });
test('same-page root/index anchors close and focus destination', () => { const a=setup(); a.open(); assert.equal(a.click(a.link('https://local.test/#features')),true); assert.equal(a.menu.open,false); assert.equal(a.document.activeElement,a.target); assert.equal(a.history[0],'#features'); });
test('smooth scrolling used when permitted', () => { const a=setup(); a.click(a.link('https://local.test/#features')); assert.equal(a.target.scrolled.behavior,'smooth'); });
test('reduced motion uses immediate navigation', () => { const a=setup({reduced:true}); a.click(a.link('https://local.test/#features')); assert.equal(a.target.scrolled.behavior,'auto'); });
test('TOP navigation moves focus before hiding control', () => { const a=setup(); a.scroll(900); a.topLink.focus(); a.click(a.topLink); a.scroll(0); assert.equal(a.document.activeElement,a.top); assert.equal(a.topLink.hidden,true); });
test('App Store opens normally and leaves return focus usable', () => { const a=setup(); a.open(); assert.equal(a.click(a.link('https://apps.apple.com/jp/app/id6801572125')),false); assert.equal(a.menu.open,false); assert.equal(a.document.activeElement,a.toggle); });
test('subpage navigation retains normal browser navigation', () => { const a=setup({url:'https://local.test/guide.html'}); a.open(); assert.equal(a.click(a.link('https://local.test/index.html#features')),false); assert.equal(a.menu.open,false); });
test('modified link clicks are not intercepted', () => { const a=setup(); assert.equal(a.click(a.link('https://local.test/#features'),{ctrlKey:true}),false); assert.equal(a.history.length,0); });
test('missing targets and malformed hashes do not throw', () => { const a=setup(); assert.equal(a.click(a.link('https://local.test/#missing')),false); assert.equal(a.click(a.link('https://local.test/#%ZZ')),false); });
test('initial hash focus is restored after header measurement', () => { const a=setup({url:'https://local.test/#features'}); assert.equal(a.document.activeElement,a.target); assert.equal(a.target.scrolled.behavior,'auto'); });
test('hash history navigation updates destination focus', () => { const a=setup(); a.window.location.hash='#features'; a.hash(); assert.equal(a.document.activeElement,a.target); });
test('resize to desktop clears menu and hidden summary focus', () => { const a=setup(); a.open(); a.toggle.focus(); a.narrow.matches=false; a.resize(); assert.equal(a.menu.open,false); assert.equal(a.document.activeElement,a.brand); });
test('page show corrects native reload scroll restoration to hash target', () => { const a=setup({url:'https://local.test/#features'}); a.brand.focus(); a.show(); assert.equal(a.document.activeElement,a.target); assert.equal(a.target.scrolled.behavior,'auto'); });
process.stdout.write(`${count}/${count} navigation checks PASS\n`);
