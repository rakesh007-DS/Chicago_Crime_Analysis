/* Story mode motion: night falling over the opening, scene parallax, train interludes, reveals, counters,
   the method track, the timeline draw and the weather atmosphere. Every trigger scrubs or reverses, so
   scrolling back up restores the earlier state. Content is fully visible without GSAP or with reduced motion. */
(function () {
  const CAD = window.CAD;

  function countUp(node) {
    const end = parseFloat(node.dataset.count), dec = parseInt(node.dataset.decimals || '0', 10), suf = node.dataset.suffix || '';
    const out = (v) => { node.textContent = v.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec }) + suf; };
    const s = { v: 0 };
    window.gsap.to(s, { v: end, duration: 1.4, ease: 'power2.out', onUpdate: () => out(s.v), onComplete: () => out(end) });
  }

  let refreshTimer, lastHeight = 0;
  const refresh = () => {
    clearTimeout(refreshTimer);
    refreshTimer = setTimeout(() => {
      const h = document.documentElement.scrollHeight;
      if (h === lastHeight || !window.ScrollTrigger) return;
      lastHeight = h;
      window.ScrollTrigger.refresh();
    }, 250);
  };

  // Weather states follow the reader through chapter 06 unless a card is locked.
  const WEATHER = ['warm', 'cloud', 'rain', 'snow'];

  CAD.mount('#story', (story) => {
    if (!CAD.hasGsap() || CAD.reduced()) return;
    const { gsap, ScrollTrigger } = window;
    gsap.registerPlugin(ScrollTrigger);
    ScrollTrigger.getAll().forEach((t) => t.kill());
    document.documentElement.classList.add('anim-ready');
    const span = (trigger) => ({ trigger, start: 'top bottom', end: 'bottom top', scrub: true });

    // Opening: the sun sets and the city lights up as the reader scrolls away; layers move at different speeds.
    const op = story.querySelector('.opening');
    if (op) {
      const st = { trigger: op, start: 'top top', end: 'bottom top', scrub: true };
      gsap.fromTo(op.querySelector('.op-night'), { opacity: 0 }, { opacity: 0.86, ease: 'none', scrollTrigger: st });
      gsap.fromTo(op.querySelector('.op-skyline--night'), { opacity: 0 }, { opacity: 1, ease: 'none', scrollTrigger: { ...st } });
      gsap.fromTo(op.querySelector('.op-sky'), { yPercent: 0 }, { yPercent: 7, ease: 'none', scrollTrigger: { ...st } });
      gsap.fromTo(op.querySelector('.op-city'), { y: 0 }, { y: () => op.clientHeight * 0.1, ease: 'none', scrollTrigger: { ...st } });
      gsap.fromTo(op.querySelector('.op-roof'), { y: 0 }, { y: () => -op.clientHeight * 0.08, ease: 'none', scrollTrigger: { ...st } });
      gsap.fromTo(op.querySelector('.op-copy'), { y: 0, opacity: 1 }, { y: () => -op.clientHeight * 0.16, opacity: 0.15, ease: 'none', scrollTrigger: { ...st } });
    }

    story.querySelectorAll('.scene').forEach((sc) => {
      gsap.fromTo(sc.querySelector('.scene-bg'), { yPercent: -3 }, { yPercent: 7, ease: 'none', scrollTrigger: span(sc) });
      gsap.fromTo(sc.querySelector('.scene-cast'), { y: 30 }, { y: -24, ease: 'none', scrollTrigger: span(sc) });
      gsap.from(sc.querySelector('.scene-card'), {
        y: 60, opacity: 0, duration: 0.55, ease: 'steps(5)',
        scrollTrigger: { trigger: sc, start: 'top 72%', toggleActions: 'play none none reverse' },
      });
    });

    story.querySelectorAll('.transit').forEach((tr, i) => {
      const train = tr.querySelector('.tr-train');
      const left = () => -train.offsetWidth - 20, right = () => tr.clientWidth + 20;
      gsap.fromTo(train, { x: i % 2 ? right : left }, { x: i % 2 ? left : right, ease: 'none',
        scrollTrigger: { trigger: tr, start: 'top bottom', end: 'bottom top', scrub: 0.5, invalidateOnRefresh: true } });
      gsap.fromTo(tr.querySelector('.tr-city'), { x: 0 }, { x: i % 2 ? 60 : -60, ease: 'none', scrollTrigger: span(tr) });
    });

    gsap.from(story.querySelectorAll('.casefile .chapter-head > *'), {
      y: 30, opacity: 0, duration: 0.6, stagger: 0.1, ease: 'steps(5)',
      scrollTrigger: { trigger: story.querySelector('.casefile'), start: 'top 80%', toggleActions: 'play none none reverse' },
    });

    ScrollTrigger.batch(story.querySelectorAll('.chapter-body .panel, .findings > li, .case-index > li, .agent, .pin-note, .hcard'), {
      start: 'top 90%',
      onEnter: (els) => gsap.fromTo(els, { y: 28, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, stagger: 0.07, ease: 'steps(4)', overwrite: true }),
      onLeaveBack: (els) => gsap.to(els, { y: 28, opacity: 0, duration: 0.25, overwrite: true }),
    });

    story.querySelectorAll('.chapter-body [data-count]').forEach((n) => {
      ScrollTrigger.create({ trigger: n, start: 'top 90%', once: true, onEnter: () => countUp(n) });
    });

    const ranking = story.querySelector('.ranking');
    if (ranking) gsap.from(ranking.querySelectorAll('.rank-bar'), {
      scaleX: 0, duration: 0.8, stagger: 0.05, ease: 'steps(8)', scrollTrigger: { trigger: ranking, start: 'top 80%', toggleActions: 'play none none reverse' },
    });

    const mm = gsap.matchMedia();
    mm.add('(min-width: 900px)', () => {
      story.querySelectorAll('[data-htrack]').forEach((wrap) => {
        const track = wrap.querySelector('.htrack');
        const dist = () => Math.max(0, track.scrollWidth - wrap.clientWidth + 48);
        gsap.to(track, { x: () => -dist(), ease: 'none',
          scrollTrigger: { trigger: wrap, start: 'center center', end: () => '+=' + dist(), pin: true, scrub: 0.6, invalidateOnRefresh: true } });
      });
    });

    story.querySelectorAll('.draw-line').forEach((g) => {
      g.style.setProperty('--draw', 0);
      ScrollTrigger.create({ trigger: g, start: 'top 85%', end: 'center 45%', scrub: true,
        onUpdate: (st) => g.style.setProperty('--draw', st.progress.toFixed(3)) });
    });

    const weather = story.querySelector('.chapter--weather');
    if (weather) ScrollTrigger.create({
      trigger: weather, start: 'top 70%', end: 'bottom 30%',
      onUpdate: (st) => CAD.atmoScroll?.(WEATHER[Math.min(WEATHER.length - 1, Math.floor(st.progress * WEATHER.length))]),
      onLeave: () => CAD.atmoScroll?.(''), onLeaveBack: () => CAD.atmoScroll?.(''),
    });

    lastHeight = 0;
    refresh();
  });

  // Lazy chapters change page height; keep trigger positions accurate.
  document.addEventListener('cad:dom', refresh);
  window.addEventListener('load', refresh);

  // ---------- Chapter 06 atmosphere: pixel rain and snow on a low-resolution canvas ----------
  CAD.mount('#atmo', (canvas) => {
    const section = canvas.closest('section');
    const box = canvas.parentElement;
    const ctx = canvas.getContext('2d');
    const S = 3;
    let parts = [], raf = null, visible = false, locked = null;

    function size() { canvas.width = Math.ceil(box.clientWidth / S); canvas.height = Math.ceil(box.clientHeight / S); }
    function seed(kind) {
      const w = canvas.width, h = canvas.height, n = kind === 'rain' ? 170 : 120;
      parts = Array.from({ length: n }, () => ({ x: Math.random() * w, y: Math.random() * h, d: Math.random() * 6.28, s: Math.random() < 0.3 ? 2 : 1,
        v: kind === 'rain' ? 2.2 + Math.random() * 1.6 : 0.2 + Math.random() * 0.3 }));
    }
    function frame(once) {
      const kind = section.dataset.atmo, w = canvas.width, h = canvas.height;
      ctx.clearRect(0, 0, w, h);
      if (kind === 'rain') {
        ctx.fillStyle = '#CFE3EC';
        parts.forEach((p) => { ctx.fillRect(Math.round(p.x), Math.round(p.y), 1, 3 + p.s); p.y += p.v; p.x -= 0.35;
          if (p.y > h) { p.y = -5; p.x = Math.random() * w; } if (p.x < 0) p.x += w; });
      } else if (kind === 'snow') {
        ctx.fillStyle = '#FFFFFF';
        parts.forEach((p) => { p.d += 0.02; p.y += p.v; p.x += Math.sin(p.d) * 0.2; if (p.y > h) { p.y = -2; p.x = Math.random() * w; }
          ctx.fillRect(Math.round(p.x), Math.round(p.y), p.s, p.s); });
      }
      raf = !once && visible && (kind === 'rain' || kind === 'snow') ? requestAnimationFrame(() => frame()) : null;
    }
    function set(kind) {
      if ((section.dataset.atmo || '') === (kind || '')) return;
      section.dataset.atmo = kind || '';
      section.querySelectorAll('.atmo-card').forEach((c) => {
        c.classList.toggle('is-on', c.dataset.atmo === kind);
        c.setAttribute('aria-pressed', c.dataset.atmo === locked ? 'true' : 'false');
      });
      if (kind === 'rain' || kind === 'snow') {
        size(); seed(kind);
        if (CAD.reduced()) frame(true);
        else if (!raf && visible) raf = requestAnimationFrame(() => frame());
      }
    }
    CAD.atmoScroll = (kind) => { if (!locked && section.isConnected) set(kind); };
    new IntersectionObserver(([en]) => {
      visible = en.isIntersecting;
      if (visible && !raf && !CAD.reduced() && ['rain', 'snow'].includes(section.dataset.atmo)) raf = requestAnimationFrame(() => frame());
    }).observe(box);
    section.querySelectorAll('.atmo-card').forEach((card) => {
      card.setAttribute('aria-pressed', 'false');
      card.addEventListener('mouseenter', () => { if (!locked) set(card.dataset.atmo); });
      card.addEventListener('focus', () => { if (!locked) set(card.dataset.atmo); });
      card.addEventListener('click', () => {
        locked = locked === card.dataset.atmo ? null : card.dataset.atmo;
        section.dataset.atmo = '';
        set(locked || card.dataset.atmo);
        section.querySelectorAll('.atmo-card').forEach((c) => c.setAttribute('aria-pressed', c.dataset.atmo === locked ? 'true' : 'false'));
      });
    });
    window.addEventListener('resize', () => { if (section.isConnected) size(); });
  });
})();
