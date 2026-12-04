/* Chapter 03 / Explorer clusters: layer modes, cluster selection, synchronised cameras and the split divider. */
(function () {
  const CAD = window.CAD;
  const LAYERS = {
    density: ['density'], grid: ['density', 'grid'], kmeans: ['kmeans'],
    optics: ['optics', 'optics-noise'], noise: ['optics', 'optics-noise'], compare: ['kmeans'],
  };
  const BUTTON = { density: 'density', grid: 'density', kmeans: 'kmeans', optics: 'optics', noise: 'optics', compare: 'compare' };
  const fmt = (n) => Number(n).toLocaleString('en-US');

  const plot = (frame, which) => frame.querySelector(`.geo-map-${which} .js-plotly-plot`);
  const ready = (gd) => !!(gd && window.Plotly && gd.data && gd.data.length && gd._fullLayout && gd._fullLayout.map);

  // Mercator at 41.84° N: the city's 0.38° by 0.42° extent spans ~0.725·2^z by ~0.59·2^z pixels.
  function fitCity(box, fill = 0.84) {
    const r = box.getBoundingClientRect();
    const z = Math.min(Math.log2((fill * r.height) / 0.725), Math.log2((fill * r.width) / 0.59));
    return isFinite(z) && z > 7 ? { 'map.zoom': Math.min(z, 11), 'map.center': { lat: 41.836, lon: -87.684 } } : null;
  }

  function method(mode) { return ['optics', 'noise'].includes(mode) ? 'optics' : ['kmeans', 'compare'].includes(mode) ? 'kmeans' : null; }

  function apply(frame) {
    const gd = plot(frame, 'a');
    if (!ready(gd)) return;
    const mode = frame.dataset.mode;
    const on = LAYERS[mode] || LAYERS.density;
    const sel = frame._sel;
    const vis = [], op = [];
    gd.data.forEach((t) => {
      vis.push(on.includes(t.meta));
      let o = t.meta === 'density' ? (mode === 'grid' ? 0.3 : 0.9) : t.meta === 'optics-noise' ? (mode === 'noise' ? 0.95 : 0.5)
        : t.meta === 'optics' && mode === 'noise' ? 0.2 : 0.88;
      if (sel && (t.meta === 'kmeans' || t.meta === 'optics' || t.meta === 'optics-noise')) {
        const id = Number(t.legendgroup);
        const match = (sel.method === 'kmeans' && t.meta === 'kmeans' && id === sel.cluster) ||
                      (sel.method === 'optics' && t.meta !== 'kmeans' && id === sel.cluster);
        o = match ? 1 : 0.1;
      }
      op.push(o);
    });
    window.Plotly.restyle(gd, { visible: vis, 'marker.opacity': op });
    const noise = gd.data.findIndex((t) => t.meta === 'optics-noise');
    if (noise >= 0) window.Plotly.restyle(gd, { 'marker.color': mode === 'noise' ? '#E5484D' : '#3A3F47' }, [noise]);
    const gb = plot(frame, 'b');
    if (ready(gb)) {
      window.Plotly.restyle(gb, { 'marker.opacity': gb.data.map((t) => {
        if (!sel || sel.method !== 'optics') return t.meta === 'optics-noise' ? 0.5 : 0.9;
        return Number(t.legendgroup) === sel.cluster ? 1 : 0.1;
      }) });
    }
    legend(frame, gd);
    inspect(frame);
  }

  function setMode(frame, mode) {
    if (!LAYERS[mode] || frame.dataset.mode === mode) return;
    if (frame._sel && frame._sel.method !== method(mode)) frame._sel = null;
    frame.dataset.mode = mode;
    frame.querySelectorAll('[data-geo-mode]').forEach((b) => {
      const on = b.dataset.geoMode === BUTTON[mode];
      b.classList.toggle('is-active', on);
      b.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    const hud = frame.querySelector('.hud-b');
    if (hud) hud.textContent = mode === 'grid' ? 'UTM 16N · 2 KM REFERENCE GRID' : 'CELL 400 M · EPSG:32616';
    apply(frame);
  }
  CAD.geoMode = setMode;

  function legend(frame, gd) {
    const box = frame.querySelector('.geo-legend');
    const mode = frame.dataset.mode;
    const m = method(mode);
    if (!m) {
      const d = gd.layout.meta.density;
      box.innerHTML = `<h5>Records per 400 m cell · log scale</h5><div class="lg-scale"></div>
        <div class="lg-ends"><span>${fmt(d.min)}</span><span>${fmt(d.max)}</span></div>`;
      return;
    }
    const meta = gd.layout.meta[m];
    const rows = [...meta].sort((a, b) => b.records - a.records);
    const label = (r) => r.cluster === -1 ? 'Noise' : m === 'kmeans' ? `Cluster ${r.cluster} · ${r.side}` : `Cluster ${r.cluster}`;
    box.innerHTML = `<h5>${m === 'kmeans' ? 'K-Means · all records' : 'OPTICS · 15,000 sample'}</h5>` + rows.map((r) =>
      `<button class="lg-row${frame._sel && frame._sel.cluster === r.cluster ? ' is-active' : ''}" data-cluster="${r.cluster}">
        <span class="lg-dot" style="background:${mode === 'noise' && r.cluster === -1 ? '#E5484D' : r.color}"></span>
        <span>${label(r)}</span><span>${fmt(r.records)}</span></button>`).join('');
  }

  function inspect(frame) {
    const box = frame.querySelector('.geo-inspect');
    const sel = frame._sel;
    const gd = plot(frame, 'a');
    if (!sel || !ready(gd)) { box.innerHTML = ''; return; }
    const r = gd.layout.meta[sel.method].find((c) => c.cluster === sel.cluster);
    if (!r) { box.innerHTML = ''; return; }
    const scope = sel.method === 'kmeans' ? 'of all 229,785 records' : 'of the 15,000-record sample';
    box.innerHTML = `<h5>${r.cluster === -1 ? 'OPTICS noise' : (sel.method === 'kmeans' ? 'K-Means' : 'OPTICS') + ' cluster ' + r.cluster}</h5>
      <dl><dt>Records</dt><dd>${fmt(r.records)}</dd><dt>Share</dt><dd>${r.share_pct.toFixed(1)}% ${scope}</dd>
      <dt>Arrest recorded</dt><dd>${r.arrest_pct.toFixed(1)}%</dd><dt>Most common type</dt><dd>${r.top_crime}</dd>
      <dt>Mean radius</dt><dd>${r.mean_radius_m == null ? '—' : (r.mean_radius_m / 1000).toFixed(2) + ' km'}</dd></dl>`;
  }

  function select(frame, m, cluster) {
    const cur = frame._sel;
    frame._sel = cur && cur.method === m && cur.cluster === cluster ? null : { method: m, cluster };
    apply(frame);
  }

  function camera(frame, gd) {
    const hud = frame.querySelector('.hud-cam');
    const c = gd._fullLayout.map.center, z = gd._fullLayout.map.zoom;
    if (hud) hud.textContent = `${c.lat.toFixed(4)}° N · ${Math.abs(c.lon).toFixed(4)}° W · Z ${z.toFixed(1)}`;
  }

  function wire(frame) {
    const a = plot(frame, 'a'), b = plot(frame, 'b');
    if (!ready(a) || a._cadWired === a.data) return;
    a._cadWired = a.data;
    frame.classList.add('is-ready');
    let syncing = false;
    const sync = (from, to) => (ev) => {
      if (syncing || !ready(to)) return;
      const upd = {};
      ['map.center', 'map.zoom', 'map.bearing', 'map.pitch'].forEach((k) => { if (ev[k] !== undefined) upd[k] = ev[k]; });
      if (!Object.keys(upd).length) return;
      syncing = true;
      window.Plotly.relayout(to, upd).finally(() => { syncing = false; });
      camera(frame, from);
    };
    if (!a._cadEvents) {
      a._cadEvents = true;
      a.on('plotly_relayout', (ev) => { camera(frame, a); if (b) sync(a, b)(ev); });
      a.on('plotly_click', (ev) => {
        const p = ev.points && ev.points[0];
        const m = method(frame.dataset.mode);
        if (!p || !m || p.data.legendgroup === undefined) return;
        select(frame, m, Number(p.data.legendgroup));
      });
    }
    if (b && ready(b) && !b._cadEvents) {
      b._cadEvents = true;
      b.on('plotly_relayout', (ev) => sync(b, a)(ev));
      b.on('plotly_click', (ev) => { const p = ev.points && ev.points[0]; if (p && p.data.legendgroup !== undefined) select(frame, 'optics', Number(p.data.legendgroup)); });
    }
    if (!frame._fitted) {
      frame._fitted = true;
      const upd = fitCity(frame.querySelector('.geo-maps'));
      if (upd) {
        syncing = true;
        Promise.all([window.Plotly.relayout(a, upd), ready(b) ? window.Plotly.relayout(b, upd) : null]).finally(() => { syncing = false; camera(frame, a); });
      }
    }
    camera(frame, a);
    apply(frame);
  }

  CAD.mount('.geo-frame', (frame) => {
    frame._sel = null;
    frame.addEventListener('click', (e) => {
      const btn = e.target.closest('[data-geo-mode]');
      if (btn) return setMode(frame, btn.dataset.geoMode);
      const row = e.target.closest('.lg-row');
      if (row) select(frame, method(frame.dataset.mode), Number(row.dataset.cluster));
    });
    const maps = frame.querySelector('.geo-maps');
    const handle = frame.querySelector('.split-handle');
    const setSplit = (pct) => {
      pct = Math.max(5, Math.min(95, pct));
      maps.style.setProperty('--split', pct + '%');
      handle.setAttribute('aria-valuenow', Math.round(pct));
    };
    handle.addEventListener('pointerdown', (e) => {
      handle.setPointerCapture(e.pointerId);
      const move = (ev) => { const r = maps.getBoundingClientRect(); setSplit(((ev.clientX - r.left) / r.width) * 100); };
      const up = () => { handle.removeEventListener('pointermove', move); handle.removeEventListener('pointerup', up); };
      handle.addEventListener('pointermove', move);
      handle.addEventListener('pointerup', up);
      e.preventDefault();
    });
    handle.addEventListener('keydown', (e) => {
      const now = parseFloat(handle.getAttribute('aria-valuenow'));
      if (e.key === 'ArrowLeft') { setSplit(now - 4); e.preventDefault(); }
      if (e.key === 'ArrowRight') { setSplit(now + 4); e.preventDefault(); }
    });
    const timer = setInterval(() => { if (!frame.isConnected) return clearInterval(timer); wire(frame); }, 400);
  });

  // Story stages drive the map; scrolling back up restores earlier stages.
  CAD.mount('.geo-stage', (stage) => {
    const frame = stage.querySelector('.geo-frame');
    const steps = [...stage.querySelectorAll('.geo-step')];
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        steps.forEach((s) => s.classList.toggle('is-active', s === en.target));
        setMode(frame, en.target.dataset.step);
      });
    }, { rootMargin: '-45% 0px -45% 0px' });
    steps.forEach((s) => io.observe(s));
  });

  // Explorer ward map: outline the ward under the cursor.
  CAD.mount('#ex-map', (wrap) => {
    const timer = setInterval(() => {
      if (!wrap.isConnected) return clearInterval(timer);
      const gd = wrap.querySelector('.js-plotly-plot');
      if (!ready(gd) || gd._cadHover) return;
      gd._cadHover = true;
      const upd = fitCity(gd, 0.9);
      if (upd) window.Plotly.relayout(gd, upd);
      gd.on('plotly_hover', (ev) => {
        const p = ev.points[0];
        if (!p || p.data.type !== 'choroplethmap') return;
        const n = p.data.locations.length;
        window.Plotly.restyle(gd, { 'marker.line.width': [Array.from({ length: n }, (_, i) => (i === p.pointNumber ? 2.4 : 0.6))],
          'marker.line.color': [Array.from({ length: n }, (_, i) => (i === p.pointNumber ? '#FFB547' : 'rgba(242,240,233,0.22)'))] }, [0]);
      });
      gd.on('plotly_unhover', () => {
        if (gd.data[0] && gd.data[0].type === 'choroplethmap') window.Plotly.restyle(gd, { 'marker.line.width': 0.6, 'marker.line.color': 'rgba(242,240,233,0.22)' }, [0]);
      });
    }, 500);
  });
})();
