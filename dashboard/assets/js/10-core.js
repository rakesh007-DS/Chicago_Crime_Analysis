/* CHICAGO / AFTER DARK — shared client behaviour: mounting, navigation, lazy loading, palette, shortcuts. */
(function () {
  const CAD = (window.CAD = window.CAD || {});
  const mq = window.matchMedia('(prefers-reduced-motion: reduce)');
  CAD.reduced = () => mq.matches || document.body.classList.contains('reduced-motion');
  CAD.hasGsap = () => !!(window.gsap && window.ScrollTrigger) && !CAD.reduced();

  // Components render asynchronously; mount hooks run once per matching element.
  const hooks = [];
  CAD.mount = (selector, fn) => { hooks.push([selector, fn]); scan(); };
  function scan() {
    hooks.forEach(([sel, fn]) => document.querySelectorAll(sel).forEach((el) => {
      const key = 'm' + hooks.findIndex((h) => h[1] === fn);
      if (el.dataset[key]) return;
      el.dataset[key] = '1';
      try { fn(el); } catch (e) { console.warn('[after-dark] mount failed', sel, e); }
    }));
  }
  let pending = false;
  new MutationObserver(() => {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => { pending = false; scan(); document.dispatchEvent(new Event('cad:dom')); });
  }).observe(document.documentElement, { childList: true, subtree: true });

  CAD.setProps = (id, props, tries = 0) => {
    const dc = window.dash_clientside;
    if (dc && dc.set_props) return dc.set_props(id, props);
    if (tries < 40) setTimeout(() => CAD.setProps(id, props, tries + 1), 100);
  };

  CAD.navigate = (url) => {
    const target = new URL(url, location.origin);
    const sameStory = target.pathname === '/' && location.pathname === '/';
    if (sameStory && target.hash) return CAD.scrollTo(target.hash.slice(1));
    if (target.hash) sessionStorage.setItem('cad-scroll', target.hash.slice(1));
    CAD._toTop = !target.hash;
    history.pushState({}, '', target.pathname + target.search);
    window.dispatchEvent(new CustomEvent('_dashprivate_pushstate'));
  };
  // A mode switch replaces the page; start the new one at the top once it exists.
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href]');
    if (a && !a.dataset.nav && a.origin === location.origin && a.pathname !== location.pathname && !a.hash) CAD._toTop = true;
  }, true);
  CAD.mount('.explorer, #story', () => {
    if (CAD._toTop) { CAD._toTop = false; window.scrollTo({ top: 0, behavior: 'instant' }); }
  });

  CAD.scrollTo = (id) => {
    const el = document.getElementById(id);
    if (!el) return false;
    el.scrollIntoView({ behavior: CAD.reduced() ? 'auto' : 'smooth', block: 'start' });
    clearTimeout(CAD._settle);
    CAD._settle = setTimeout(() => settle(id, 5), 1100);
    return true;
  };

  // After a mode switch, finish any pending chapter jump once the story exists.
  // Lazy chapters above the target can still grow, so re-check a few times until it stays at the top.
  function settle(id, tries = 0) {
    const el = document.getElementById(id);
    if (!el) return;
    const margin = parseFloat(getComputedStyle(el).scrollMarginTop) || 0;
    if (Math.abs(el.getBoundingClientRect().top - margin) > 4) el.scrollIntoView({ behavior: 'auto', block: 'start' });
    if (tries < 8) setTimeout(() => settle(id, tries + 1), 300);
  }
  document.addEventListener('cad:dom', () => {
    const id = sessionStorage.getItem('cad-scroll');
    if (id && document.getElementById(id)) { sessionStorage.removeItem('cad-scroll'); setTimeout(() => settle(id), 150); }
  });

  // In-page chapter links keep the URL clean and respect reduced motion.
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[data-nav]');
    if (!a) return;
    e.preventDefault();
    if (location.pathname !== '/') return CAD.navigate('/#' + a.dataset.nav);
    CAD.scrollTo(a.dataset.nav);
  });

  // Lazy chapters: tell Dash to render figures shortly before they scroll into view.
  CAD.mount('[data-lazy]', (el) => {
    const key = el.dataset.lazy;
    const io = new IntersectionObserver((entries) => {
      if (entries.some((en) => en.isIntersecting)) { CAD.setProps('lazy-' + key, { data: true }); io.disconnect(); }
    }, { rootMargin: '140% 0px 140% 0px' });
    io.observe(el);
  });

  // Expandable panels.
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-expand]');
    if (!btn) return;
    const panel = btn.closest('.panel');
    const on = !panel.classList.contains('is-expanded');
    document.querySelectorAll('.panel.is-expanded').forEach((p) => p.classList.remove('is-expanded'));
    panel.classList.toggle('is-expanded', on);
    btn.setAttribute('aria-label', on ? 'Collapse panel' : 'Expand panel');
    btn.textContent = on ? '✕' : '⤢';
    setTimeout(() => window.dispatchEvent(new Event('resize')), 60);
  });

  CAD.present = () => {
    const on = !document.body.classList.contains('presenting');
    document.body.classList.toggle('presenting', on);
    const el = document.documentElement;
    if (on && el.requestFullscreen && !document.fullscreenElement) el.requestFullscreen().catch(() => {});
    if (!on && document.fullscreenElement) document.exitFullscreen().catch(() => {});
    setTimeout(() => window.dispatchEvent(new Event('resize')), 250);
  };
  document.addEventListener('fullscreenchange', () => {
    if (!document.fullscreenElement) document.body.classList.remove('presenting');
    setTimeout(() => window.dispatchEvent(new Event('resize')), 150);
  });
  document.addEventListener('click', (e) => { if (e.target.closest('#ex-present')) CAD.present(); });

  // ---------- command palette ----------
  let active = 0;
  const pal = () => document.getElementById('palette');
  const items = () => [...document.querySelectorAll('#palette-list li')].filter((li) => !li.hidden);
  function highlight(i) {
    const list = items();
    if (!list.length) return;
    active = (i + list.length) % list.length;
    list.forEach((li, k) => li.firstChild.classList.toggle('is-active', k === active));
    list[active].scrollIntoView({ block: 'nearest' });
  }
  CAD.openPalette = () => {
    const p = pal();
    if (!p) return;
    p.hidden = false;
    const q = document.getElementById('palette-q');
    q.value = '';
    filter('');
    setTimeout(() => q.focus(), 10);
  };
  CAD.closePalette = () => { const p = pal(); if (p) p.hidden = true; };
  function filter(text) {
    const t = text.trim().toLowerCase();
    document.querySelectorAll('#palette-list li').forEach((li) => { li.hidden = t && !li.textContent.toLowerCase().includes(t); });
    highlight(0);
  }
  function go(target) {
    CAD.closePalette();
    if (target === 'action:intro') { sessionStorage.removeItem('cad-intro'); return location.assign('/?intro=1'); }
    if (target === 'action:present') return CAD.present();
    CAD.navigate(target);
  }
  document.addEventListener('input', (e) => { if (e.target.id === 'palette-q') filter(e.target.value); });
  document.addEventListener('click', (e) => {
    if (e.target.closest('#palette-open')) return CAD.openPalette();
    const item = e.target.closest('.palette-item');
    if (item) return go(item.dataset.go);
    if (e.target.id === 'palette') CAD.closePalette();
  });

  // ---------- keyboard ----------
  const panels = ['records', 'clusters', 'rules', 'forecast', 'weather', 'status'];
  document.addEventListener('keydown', (e) => {
    const p = pal();
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); return p && p.hidden ? CAD.openPalette() : CAD.closePalette(); }
    if (p && !p.hidden) {
      if (e.key === 'Escape') return CAD.closePalette();
      if (e.key === 'ArrowDown') { e.preventDefault(); return highlight(active + 1); }
      if (e.key === 'ArrowUp') { e.preventDefault(); return highlight(active - 1); }
      if (e.key === 'Enter') { e.preventDefault(); const it = items()[active]; return it && go(it.firstChild.dataset.go); }
      return;
    }
    if (e.key === 'Escape') {
      const ex = document.querySelector('.panel.is-expanded [data-expand]');
      if (ex) return ex.click();
      if (CAD.skipIntro) CAD.skipIntro();
      return;
    }
    const tag = (e.target.tagName || '').toLowerCase();
    if (['input', 'textarea', 'select'].includes(tag) || e.target.isContentEditable || e.metaKey || e.ctrlKey || e.altKey) return;
    const story = document.body.dataset.mode !== 'explorer';
    if (e.key === '/' || e.key === '?') { e.preventDefault(); return CAD.openPalette(); }
    if (e.key === 'e' || e.key === 'E') return CAD.navigate('/explorer');
    if (e.key === 's' || e.key === 'S') return CAD.navigate('/');
    if (e.key === 'f' || e.key === 'F') return CAD.present();
    const n = parseInt(e.key, 10);
    if (n >= 1 && n <= 7) {
      if (story) CAD.scrollTo('ch0' + n);
      else if (n <= panels.length) CAD.setProps('ex-panel', { value: panels[n - 1] });
    }
  });

  // ---------- story chrome: reading progress and current chapter ----------
  function progress() {
    const h = document.documentElement;
    const max = h.scrollHeight - h.clientHeight;
    document.querySelector('.topbar')?.style.setProperty('--p', max > 0 ? (h.scrollTop / max).toFixed(4) : 0);
    let current = null;
    document.querySelectorAll('[data-chapter]').forEach((s) => { if (s.getBoundingClientRect().top < innerHeight * 0.45) current = s.dataset.chapter; });
    document.querySelectorAll('.chapter-rail a').forEach((a) => a.classList.toggle('is-current', a.dataset.nav === 'ch' + current));
  }
  addEventListener('scroll', () => requestAnimationFrame(progress), { passive: true });
  document.addEventListener('cad:dom', progress);
})();
