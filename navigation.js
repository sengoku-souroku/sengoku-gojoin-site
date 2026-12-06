'use strict';
// Shared progressive enhancement. No requests, storage, analytics or external dependencies.
(function () {
  const root = document.documentElement;
  const header = document.querySelector('.site-header');
  const menu = document.querySelector('.mobile-menu');
  const toggle = document.querySelector('#menu-toggle');
  const topLink = document.querySelector('.back-to-top');
  const brand = document.querySelector('.brand-link');
  if (!header || !menu || !toggle || !topLink) return;
  const narrow = window.matchMedia('(max-width: 1099px)');
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  root.classList.add('nav-ready');

  function measureHeader() {
    root.style.setProperty('--header-height', Math.ceil(header.getBoundingClientRect().height) + 'px');
  }
  function updateTop() {
    topLink.hidden = window.scrollY < 640 || menu.open;
  }
  function syncMenu() {
    toggle.setAttribute('aria-expanded', String(menu.open));
    measureHeader();
    updateTop();
  }
  function closeMenu(returnFocus) {
    const wasOpen = menu.open;
    menu.open = false;
    syncMenu();
    if (wasOpen && returnFocus) (narrow.matches ? toggle : brand).focus();
  }
  function targetFor(hash) {
    try { return document.getElementById(decodeURIComponent(hash.slice(1))); }
    catch (_) { return null; }
  }
  function focusTarget(target, smooth) {
    if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
    target.focus({ preventScroll: true });
    target.scrollIntoView({ block: 'start', behavior: smooth && !reduced.matches ? 'smooth' : 'auto' });
  }
  function samePage(url) {
    const path = value => value.replace(/index\.html$/, '');
    return url.origin === window.location.origin && path(url.pathname) === path(window.location.pathname);
  }

  menu.addEventListener('toggle', syncMenu);
  menu.addEventListener('focusout', event => {
    // A disclosure menu is not a modal: Tab may leave it naturally, then it closes.
    if (event.relatedTarget && !menu.contains(event.relatedTarget)) closeMenu(false);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.open) {
      event.preventDefault();
      closeMenu(true);
    }
  });
  document.addEventListener('click', event => {
    const link = event.target.closest('a');
    if (menu.open && !menu.contains(event.target)) closeMenu(false);
    if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const url = new URL(link.href, window.location.href);
    if (samePage(url) && url.hash) {
      const target = targetFor(url.hash);
      if (!target) return;
      event.preventDefault();
      closeMenu(false);
      if (window.location.hash !== url.hash) window.history.pushState(null, '', url.hash);
      focusTarget(target, true);
    } else if (menu.contains(link)) {
      closeMenu(true);
    }
  });
  window.addEventListener('scroll', updateTop, { passive: true });
  window.addEventListener('resize', () => {
    if (!narrow.matches) closeMenu(menu.contains(document.activeElement));
    measureHeader();
  });
  window.addEventListener('hashchange', () => {
    const target = targetFor(window.location.hash);
    if (target) { closeMenu(false); focusTarget(target, false); }
  });
  if ('ResizeObserver' in window) new window.ResizeObserver(measureHeader).observe(header);
  window.addEventListener('pageshow', () => {
    // Browsers may restore an old scroll position after the first animation frame on reload.
    measureHeader();
    const target = targetFor(window.location.hash);
    if (target) focusTarget(target, false);
  });
  syncMenu();
  window.requestAnimationFrame(() => {
    const target = targetFor(window.location.hash);
    if (target) focusTarget(target, false);
  });
}());
