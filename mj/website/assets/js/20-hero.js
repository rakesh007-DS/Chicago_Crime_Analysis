/* Chapter 01: the pixel opening (intro timeline, window flicker, night falling on scroll)
   and the case-file overview map (projected outline, 400 m cells, magnifier readout). */
(function () {
  const CAD = window.CAD;
  const LOOP = [-87.6251, 41.8786];
  const INK = '#182022';

  // ---------- opening ----------
  function finishIntro() {
    document.body.classList.remove('intro-pending', 'intro-playing');
    try { sessionStorage.setItem('cad-intro', '1'); } catch (e) { /* private mode */ }
    if (/[?&]intro=1/.test(location.search)) history.replaceState(history.state, '', location.pathname + location.hash);
    CAD.skipIntro = null;
    if (window.ScrollTrigger) window.ScrollTrigger.refresh();
  }

  function splitWordmark(h1) {
    if (h1.dataset.split) return;
    h1.dataset.split = '1';
    h1.querySelectorAll('.wm-a, .wm-b').forEach((part) => {
      const text = part.textContent;
      part.textContent = '';
      part.setAttribute('aria-hidden', 'true');
      [...text].forEach((c) => {
        const s = document.createElement('span');
        s.className = 'ch';
        s.textContent = c === ' ' ? '\u00a0' : c;
        part.appendChild(s);
      });
    });
  }

  // Lit windows come from build_art.py (skyline-windows.json, native skyline pixels); a few flicker.
  function windows(canvas) {
    const ctx = canvas.getContext('2d');
    let lit = [], on = [];
    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      lit.forEach(([x, y], i) => {
        if (!on[i]) return;
        ctx.fillStyle = i % 7 === 0 ? '#FCEFC4' : '#F9C74F';
        ctx.fillRect(x, y, 1, 1);
      });
    };
    fetch('/assets/images/environment/skyline-windows.json').then((r) => r.json()).then((d) => {
      canvas.width = d.w; canvas.height = d.h;
      lit = d.lit; on = lit.map((_, i) => (i * 7919) % 10 < 6);
      draw();
      if (CAD.reduced()) return;
      const tick = () => {
        if (!canvas.isConnected) return;
        if (!document.hidden && canvas.getBoundingClientRect().bottom > 0) {
          for (let k = 0; k < 6; k++) { const i = Math.floor(Math.random() * lit.length); on[i] = !on[i]; }
          draw();
        }
        setTimeout(tick, 380);
      };
      tick();
    }).catch(() => {});
  }

  function playIntro(op) {
    const gsap = window.gsap;
    const q = (s) => op.querySelector(s);
    const qa = (s) => op.querySelectorAll(s);
    const count = q('.hero-count');
    const total = parseInt(count.dataset.count, 10);
    const state = { n: 0 };
    document.body.classList.remove('intro-pending');
    document.body.classList.add('intro-playing');
    gsap.set([q('.op-sky'), q('.op-clouds')], { opacity: 0 });
    gsap.set(q('.op-city'), { yPercent: 18, opacity: 0 });
    gsap.set(q('.op-rail'), { yPercent: 100 });
    gsap.set(qa('.op-squad .sprite'), { y: 40, opacity: 0 });
    gsap.set(q('.op-ledge'), { yPercent: 100 });
    gsap.set(qa('.wordmark .ch'), { y: -60, opacity: 0 });
    gsap.set([q('.op-case'), q('.op-ribbon'), q('.tagline'), q('.op-count'), q('.hero-actions'), q('.scroll-cue')], { opacity: 0, y: 16 });
    count.textContent = '0';

    const px = 'steps(6)';
    const tl = gsap.timeline({ onComplete: finishIntro, defaults: { ease: 'power3.out' } });
    tl.to(q('.op-sky'), { opacity: 1, duration: 0.9, ease: 'none' }, 0)
      .to(q('.op-clouds'), { opacity: 1, duration: 1 }, 0.4)
      .to(q('.op-city'), { yPercent: 0, opacity: 1, duration: 1.1, ease: px }, 0.5)
      .to(q('.op-rail'), { yPercent: 0, duration: 0.7, ease: px }, 0.9)
      .to(q('.op-ledge'), { yPercent: 0, duration: 0.5, ease: px }, 1.2)
      .to(qa('.op-squad .sprite'), { y: 0, opacity: 1, duration: 0.45, stagger: 0.14, ease: 'steps(4)' }, 1.4)
      .to(q('.op-case'), { opacity: 1, y: 0, duration: 0.4 }, 1.3)
      .to(qa('.wordmark .ch'), { y: 0, opacity: 1, duration: 0.42, stagger: 0.035, ease: 'steps(5)' }, 1.5)
      .to(q('.op-ribbon'), { opacity: 1, y: 0, duration: 0.4, ease: 'steps(3)' }, 2.2)
      .to(q('.tagline'), { opacity: 1, y: 0, duration: 0.5 }, 2.4)
      .to(q('.op-count'), { opacity: 1, y: 0, duration: 0.4 }, 2.6)
      .to(state, { n: total, duration: 1.2, ease: 'power2.out', onUpdate: () => { count.textContent = Math.round(state.n).toLocaleString('en-US'); } }, 2.6)
      .to([q('.hero-actions'), q('.scroll-cue')], { opacity: 1, y: 0, duration: 0.45 }, 3.2);

    const skip = () => { if (tl.progress() < 1) tl.progress(1); };
    CAD.skipIntro = skip;
    document.getElementById('intro-skip')?.addEventListener('click', skip, { once: true });
    ['wheel', 'touchstart', 'pointerdown'].forEach((ev) => window.addEventListener(ev, skip, { once: true, passive: true }));
    window.addEventListener('keydown', (e) => { if (!e.metaKey && !e.ctrlKey) skip(); }, { once: true });
  }

  CAD.mount('#ch01.opening', (op) => {
    windows(op.querySelector('#op-windows'));
    if (document.body.classList.contains('intro-pending') && CAD.hasGsap()) {
      splitWordmark(op.querySelector('.wordmark'));
      // wait one frame so fonts and layout settle before the timeline measures anything
      requestAnimationFrame(() => playIntro(op));
    } else finishIntro();
  });

  // ---------- case-file overview map ----------
  let geoData = null;
  function load() {
    if (!geoData) {
      geoData = Promise.all([
        fetch('/assets/geo/chicago-boundary.geojson').then((r) => r.json()),
        fetch('/api/cells').then((r) => r.json()),
      ]);
    }
    return geoData;
  }

  // Equirectangular projection scaled by cos(latitude), fitted inside the box.
  function projection(rings, w, h, pad) {
    const lat0 = 41.84, k = Math.cos((lat0 * Math.PI) / 180);
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    rings.forEach((r) => r.forEach(([lon, lat]) => {
      minX = Math.min(minX, lon * k); maxX = Math.max(maxX, lon * k); minY = Math.min(minY, lat); maxY = Math.max(maxY, lat);
    }));
    const s = Math.min((w - 2 * pad) / (maxX - minX), (h - 2 * pad) / (maxY - minY));
    const ox = (w - (maxX - minX) * s) / 2, oy = (h - (maxY - minY) * s) / 2;
    const fwd = (lon, lat) => [ox + (lon * k - minX) * s, oy + (maxY - lat) * s];
    const inv = (x, y) => [((x - ox) / s + minX) / k, maxY - (y - oy) / s];
    return { fwd, inv, kmPx: s / 111.32 };
  }

  const NS = 'http://www.w3.org/2000/svg';
  const el = (tag, attrs, parent) => {
    const n = document.createElementNS(NS, tag);
    Object.entries(attrs).forEach(([a, v]) => n.setAttribute(a, v));
    if (parent) parent.appendChild(n);
    return n;
  };
  const RAMP = ['#F7D58A', '#F9BE32', '#F17B65', '#D93632', '#7A1C1A'];

  function draw(box, boundary, cells) {
    box.querySelectorAll('svg, .lens, .hero-readout, .cell-mark').forEach((n) => n.remove());
    const canvas = box.querySelector('canvas');
    const w = box.clientWidth, h = box.clientHeight;
    if (!w || !h) return null;
    const rings = boundary.features.flatMap((f) => f.geometry.coordinates.map((p) => p[0]));
    const P = projection(rings, w, h, 40);
    const svg = el('svg', { viewBox: `0 0 ${w} ${h}`, 'aria-hidden': 'true' });
    box.insertBefore(svg, canvas);

    const [cx, cy] = P.fwd(...LOOP);
    const rangeG = el('g', { fill: 'none', stroke: 'rgba(22,140,136,0.55)', 'stroke-width': 1.5, 'stroke-dasharray': '4 6' }, svg);
    [5, 10, 15, 20, 25].forEach((km) => {
      el('circle', { cx, cy, r: km * P.kmPx }, rangeG);
      const tx = cx + km * P.kmPx * 0.707 + 4, ty = cy - km * P.kmPx * 0.707;
      if (tx + 40 > w || ty < 12) return;
      const t = el('text', { x: tx, y: ty, fill: '#0E5E5B', 'font-size': 12, 'font-weight': 700, 'font-family': 'Barlow Condensed', stroke: 'none' }, rangeG);
      t.textContent = km + ' KM';
    });
    const path = rings.map((r) => 'M' + r.map(([lo, la]) => P.fwd(lo, la).map((v) => v.toFixed(1)).join(',')).join('L') + 'Z').join(' ');
    el('path', { d: path, fill: 'rgba(24,32,34,0.9)', transform: 'translate(6,6)' }, svg);
    const outline = el('path', { d: path, fill: '#FCF2DA', stroke: INK, 'stroke-width': 3, 'stroke-linejoin': 'miter' }, svg);
    box.insertBefore(canvas, null);
    const top = el('svg', { viewBox: `0 0 ${w} ${h}`, 'aria-hidden': 'true' });
    box.appendChild(top);
    const loop = el('g', {}, top);
    el('rect', { x: cx - 5, y: cy - 5, width: 10, height: 10, fill: '#F9BE32', stroke: INK, 'stroke-width': 2 }, loop);
    const label = w - cx > 150 ? 'THE LOOP' : '';
    if (label) {
      el('rect', { x: cx + 12, y: cy - 24, width: 74, height: 22, fill: INK }, loop);
      const lt = el('text', { x: cx + 49, y: cy - 8, fill: '#FCF2DA', 'font-size': 13, 'font-weight': 700, 'text-anchor': 'middle', 'font-family': 'Barlow Condensed', 'letter-spacing': '1' }, loop);
      lt.textContent = label;
    }

    // Cells as pixel squares coloured by records (log scale).
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = w * dpr; canvas.height = h * dpr;
    const ctx = canvas.getContext('2d');
    ctx.scale(dpr, dpr);
    const cellPx = Math.max(2, 0.4 * P.kmPx);
    const maxLog = Math.log10(cells.cells[cells.cells.length - 1][2]);
    const pts = cells.cells.map(([lat, lon, n]) => { const [x, y] = P.fwd(lon, lat); return [x, y, n, Math.log10(n) / maxLog]; });
    const lookup = new Map(pts.map((p) => [Math.round(p[0] / cellPx) + ':' + Math.round(p[1] / cellPx), p]));
    function paint(progress) {
      ctx.clearRect(0, 0, w, h);
      const upto = Math.floor(pts.length * progress);
      for (let i = 0; i < upto; i++) {
        const [x, y, , t] = pts[i];
        ctx.fillStyle = RAMP[Math.min(RAMP.length - 1, Math.floor(t * t * RAMP.length))];
        ctx.globalAlpha = 0.35 + 0.65 * t;
        const s = Math.ceil(cellPx);
        ctx.fillRect(Math.round(x - s / 2), Math.round(y - s / 2), s, s);
      }
      ctx.globalAlpha = 1;
    }

    const lens = document.createElement('div');
    lens.className = 'lens';
    box.appendChild(lens);
    const readout = document.createElement('div');
    readout.className = 'hero-readout';
    readout.innerHTML = `${cells.cells.length.toLocaleString('en-US')} CELLS · 400 M<br>${cells.records.toLocaleString('en-US')} RECORDS`;
    box.appendChild(readout);
    const base = readout.innerHTML;
    box.onmousemove = (e) => {
      const r = box.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
      box.style.setProperty('--mx', x + 'px'); box.style.setProperty('--my', y + 'px');
      const [lon, lat] = P.inv(x, y);
      const hit = lookup.get(Math.round(x / cellPx) + ':' + Math.round(y / cellPx));
      readout.innerHTML = `${lat.toFixed(4)}° N · ${Math.abs(lon).toFixed(4)}° W<br>` +
        (hit ? `${hit[2].toLocaleString('en-US')} RECORDS IN THIS 400 M CELL` : 'NO RECORDED CELL HERE');
    };
    box.onmouseleave = () => { readout.innerHTML = base; };
    return { outline, paint };
  }

  CAD.mount('#case .hero-map', (box) => {
    load().then(([boundary, cells]) => {
      let scene = draw(box, boundary, cells);
      if (!scene) return;
      const animate = CAD.hasGsap();
      if (!animate) { scene.paint(1); }
      else {
        scene.paint(0);
        const io = new IntersectionObserver((en) => {
          if (!en.some((e) => e.isIntersecting)) return;
          io.disconnect();
          const s = { p: 0 };
          window.gsap.to(s, { p: 1, duration: 1.8, ease: 'power1.inOut', onUpdate: () => scene.paint(s.p) });
        }, { threshold: 0.25 });
        io.observe(box);
      }
      let t;
      window.addEventListener('resize', () => {
        clearTimeout(t);
        t = setTimeout(() => { if (box.isConnected) { scene = draw(box, boundary, cells); scene?.paint(1); } }, 200);
      });
    }).catch((e) => console.warn('[after-dark] overview data unavailable', e));
  });
})();
