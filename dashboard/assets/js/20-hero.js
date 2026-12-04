/* Chapter 01: projected city outline, illuminated 400 m cells, cursor readout and the opening sequence. */
(function () {
  const CAD = window.CAD;
  const LOOP = [-87.6251, 41.8786];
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

  function draw(box, boundary, cells) {
    box.querySelectorAll('svg, .flashlight, .hero-readout, .cell-mark').forEach((n) => n.remove());
    const canvas = box.querySelector('canvas');
    const w = box.clientWidth, h = box.clientHeight;
    if (!w || !h) return null;
    const rings = boundary.features.flatMap((f) => f.geometry.coordinates.map((p) => p[0]));
    const P = projection(rings, w, h, 36);
    const svg = el('svg', { viewBox: `0 0 ${w} ${h}`, 'aria-hidden': 'true' });
    box.insertBefore(svg, canvas);

    const grat = el('g', { class: 'hero-grat', stroke: 'rgba(242,240,233,0.07)', 'stroke-width': 1 }, svg);
    for (let lat = 41.65; lat <= 42.0001; lat += 0.05) {
      const [x0, y] = P.fwd(-87.95, lat), [x1] = P.fwd(-87.5, lat);
      el('line', { x1: x0, x2: x1, y1: y, y2: y }, grat);
      const t = el('text', { x: x0 - 6, y: y + 3, 'text-anchor': 'end', fill: 'rgba(138,143,152,.8)', 'font-size': 9, 'font-family': 'IBM Plex Mono', stroke: 'none' }, grat);
      t.textContent = lat.toFixed(2) + '°';
    }
    for (let lon = -87.9; lon <= -87.5; lon += 0.1) {
      const [x, y0] = P.fwd(lon, 42.03), [, y1] = P.fwd(lon, 41.64);
      el('line', { x1: x, x2: x, y1: y0, y2: y1 }, grat);
    }
    const [cx, cy] = P.fwd(...LOOP);
    const rangeG = el('g', { class: 'hero-rings', fill: 'none', stroke: 'rgba(100,149,237,0.22)', 'stroke-dasharray': '2 5' }, svg);
    [5, 10, 15, 20, 25].forEach((km) => {
      el('circle', { cx, cy, r: km * P.kmPx }, rangeG);
      const tx = cx + km * P.kmPx * 0.707 + 4, ty = cy - km * P.kmPx * 0.707;
      if (tx + 36 > w || ty < 10) return;
      const t = el('text', { x: tx, y: ty, fill: 'rgba(100,149,237,.55)', 'font-size': 9, 'font-family': 'IBM Plex Mono', stroke: 'none' }, rangeG);
      t.textContent = km + ' KM';
    });
    const path = rings.map((r) => 'M' + r.map(([lo, la]) => P.fwd(lo, la).map((v) => v.toFixed(1)).join(',')).join('L') + 'Z').join(' ');
    const outline = el('path', { d: path, class: 'hero-outline', fill: 'rgba(16,20,26,0.75)', stroke: '#FFB547', 'stroke-width': 1.2, 'stroke-opacity': 0.75, 'vector-effect': 'non-scaling-stroke' }, svg);
    const loop = el('g', { class: 'hero-loop' }, svg);
    el('path', { d: `M${cx - 9},${cy}H${cx + 9}M${cx},${cy - 9}V${cy + 9}`, stroke: '#F2F0E9', 'stroke-width': 1 }, loop);
    const lt = el('text', { x: cx + 12, y: cy - 10, fill: '#F2F0E9', 'font-size': 10, 'font-family': 'IBM Plex Mono', 'letter-spacing': '1' }, loop);
    lt.textContent = w - cx > 260 ? 'THE LOOP · 41.8786° N 87.6251° W' : 'THE LOOP';

    // Cells as light: brighter and larger with more records, drawn on a HiDPI canvas.
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = w * dpr; canvas.height = h * dpr;
    const ctx = canvas.getContext('2d');
    ctx.scale(dpr, dpr);
    const cellPx = Math.max(1.6, 0.4 * P.kmPx);
    const maxLog = Math.log10(cells.cells[cells.cells.length - 1][2]);
    const pts = cells.cells.map(([lat, lon, n]) => { const [x, y] = P.fwd(lon, lat); return [x, y, n, Math.log10(n) / maxLog]; });
    const lookup = new Map(pts.map((p) => [Math.round(p[0] / cellPx) + ':' + Math.round(p[1] / cellPx), p]));
    function paint(progress) {
      ctx.clearRect(0, 0, w, h);
      ctx.globalCompositeOperation = 'lighter';
      const upto = Math.floor(pts.length * progress);
      for (let i = 0; i < upto; i++) {
        const [x, y, , t] = pts[i];
        const a = 0.06 + 0.7 * t * t;
        ctx.fillStyle = t > 0.93 ? `rgba(255,236,200,${a})` : `rgba(255,181,71,${a})`;
        const s = cellPx * (0.7 + 0.5 * t);
        ctx.fillRect(x - s / 2, y - s / 2, s, s);
      }
      ctx.globalCompositeOperation = 'source-over';
    }

    const light = document.createElement('div');
    light.className = 'flashlight';
    box.appendChild(light);
    const readout = document.createElement('div');
    readout.className = 'hero-readout';
    readout.innerHTML = `${cells.cells.length.toLocaleString('en-US')} CELLS · 400 M<br>${cells.records.toLocaleString('en-US')} RECORDS`;
    box.appendChild(readout);
    const mark = document.createElement('div');
    mark.className = 'cell-mark';
    Object.assign(mark.style, { position: 'absolute', width: cellPx * 3 + 'px', height: cellPx * 3 + 'px', border: '1px solid #FFB547', pointerEvents: 'none', display: 'none', transform: 'translate(-50%,-50%)' });
    box.appendChild(mark);
    const base = readout.innerHTML;
    box.onmousemove = (e) => {
      const r = box.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
      box.style.setProperty('--mx', x + 'px'); box.style.setProperty('--my', y + 'px');
      const [lon, lat] = P.inv(x, y);
      const hit = lookup.get(Math.round(x / cellPx) + ':' + Math.round(y / cellPx));
      readout.innerHTML = `${lat.toFixed(4)}° N · ${Math.abs(lon).toFixed(4)}° W<br>` +
        (hit ? `${hit[2].toLocaleString('en-US')} RECORDS IN THIS 400 M CELL` : 'NO RECORDED CELL HERE');
      mark.style.display = hit ? 'block' : 'none';
      if (hit) { mark.style.left = hit[0] + 'px'; mark.style.top = hit[1] + 'px'; }
    };
    box.onmouseleave = () => { readout.innerHTML = base; mark.style.display = 'none'; };
    return { svg, outline, grat, rangeG, loop, paint };
  }

  function splitWordmark(h1) {
    if (h1.dataset.split) return;
    h1.dataset.split = '1';
    h1.setAttribute('aria-label', 'CHICAGO / AFTER DARK');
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

  function finishIntro() {
    document.body.classList.remove('intro-pending', 'intro-playing');
    try { sessionStorage.setItem('cad-intro', '1'); } catch (e) { /* private mode */ }
    if (/[?&]intro=1/.test(location.search)) history.replaceState(history.state, '', location.pathname + location.hash);
    CAD.skipIntro = null;
    if (window.ScrollTrigger) window.ScrollTrigger.refresh();
  }

  function playIntro(hero, scene) {
    const gsap = window.gsap;
    const copy = hero.querySelector('.hero-copy');
    const count = hero.querySelector('.hero-count');
    const total = parseInt(count.dataset.count, 10);
    document.body.classList.remove('intro-pending');
    document.body.classList.add('intro-playing');
    const len = scene.outline.getTotalLength();
    const state = { p: 0, n: 0 };
    gsap.set(scene.outline, { strokeDasharray: len, strokeDashoffset: len, fillOpacity: 0 });
    gsap.set([scene.grat, scene.rangeG, scene.loop, hero.querySelector('.hero-coords'), hero.querySelector('.hero-readout')], { opacity: 0 });
    gsap.set(copy.querySelectorAll('.ch'), { yPercent: 110, opacity: 0 });
    gsap.set([copy.querySelector('.intro-kicker'), copy.querySelector('.tagline'), ...copy.querySelectorAll('.hl'),
              copy.querySelector('.hero-actions'), hero.querySelector('.scroll-cue')], { opacity: 0, y: 14 });
    scene.paint(0);
    count.textContent = '0';

    const tl = gsap.timeline({ onComplete: finishIntro, defaults: { ease: 'power3.out' } });
    tl.to(scene.outline, { strokeDashoffset: 0, duration: 1.5, ease: 'power2.inOut' }, 0.3)
      .to(scene.outline, { fillOpacity: 1, duration: 0.8 }, 1.4)
      .to([scene.grat, scene.rangeG, hero.querySelector('.hero-coords')], { opacity: 1, duration: 0.9 }, 0.8)
      .to(copy.querySelector('.intro-kicker'), { opacity: 1, y: 0, duration: 0.5 }, 1.1)
      .to(copy.querySelectorAll('.ch'), { yPercent: 0, opacity: 1, duration: 0.7, stagger: 0.028 }, 1.3)
      .to(copy.querySelector('.tagline'), { opacity: 1, y: 0, duration: 0.6 }, 1.9)
      .to(state, { p: 1, duration: 1.6, ease: 'power1.in', onUpdate: () => scene.paint(state.p) }, 1.9)
      .to(scene.loop, { opacity: 1, duration: 0.5 }, 2.6)
      .to(copy.querySelectorAll('.hl'), { opacity: 1, y: 0, duration: 0.5, stagger: 0.18 }, 2.3)
      .to(state, { n: total, duration: 1.3, ease: 'power2.out', onUpdate: () => { count.textContent = Math.round(state.n).toLocaleString('en-US'); } }, 2.5)
      .to([copy.querySelector('.hero-actions'), hero.querySelector('.scroll-cue'), hero.querySelector('.hero-readout')], { opacity: 1, y: 0, duration: 0.5 }, 3.6);

    const skip = () => { if (tl.progress() < 1) tl.progress(1); };
    CAD.skipIntro = skip;
    document.getElementById('intro-skip')?.addEventListener('click', skip, { once: true });
    ['wheel', 'touchstart', 'pointerdown'].forEach((ev) => window.addEventListener(ev, skip, { once: true, passive: true }));
    window.addEventListener('keydown', (e) => { if (!e.metaKey && !e.ctrlKey) skip(); }, { once: true });
  }

  CAD.mount('#ch01 .hero-map', (box) => {
    const hero = box.closest('.hero');
    const h1 = hero.querySelector('.wordmark');
    load().then(([boundary, cells]) => {
      if (document.body.classList.contains('intro-pending')) splitWordmark(h1);
      const scene = draw(box, boundary, cells);
      if (!scene) return finishIntro();
      if (document.body.classList.contains('intro-pending') && CAD.hasGsap()) {
        playIntro(hero, scene);
      } else {
        finishIntro();
        if (CAD.hasGsap()) {
          const s = { p: 0 };
          window.gsap.to(s, { p: 1, duration: 1.1, ease: 'power2.out', onUpdate: () => scene.paint(s.p) });
        } else scene.paint(1);
      }
      let t;
      window.addEventListener('resize', () => {
        clearTimeout(t);
        t = setTimeout(() => { if (box.isConnected && !document.body.classList.contains('intro-playing')) draw(box, boundary, cells)?.paint(1); }, 200);
      });
    }).catch((e) => { console.warn('[after-dark] hero data unavailable', e); finishIntro(); });
  });
})();
