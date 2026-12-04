/* Story mode motion: reveals, counters, the method track, the timeline draw and the weather atmosphere.
   Content is fully visible without GSAP or with reduced motion; these only add movement. */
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

  CAD.mount('#story', (story) => {
    if (!CAD.hasGsap() || CAD.reduced()) return;
    const { gsap, ScrollTrigger } = window;
    gsap.registerPlugin(ScrollTrigger);
    ScrollTrigger.getAll().forEach((t) => t.kill());
    document.documentElement.classList.add('anim-ready');

    story.querySelectorAll('.chapter-head').forEach((head) => {
      gsap.from(head.querySelectorAll('.kicker, .chapter-title, .lede'), {
        y: 36, opacity: 0, duration: 0.9, stagger: 0.12, ease: 'power3.out',
        scrollTrigger: { trigger: head, start: 'top 82%', toggleActions: 'play none none reverse' },
      });
      const num = head.querySelector('.chapter-num');
      if (num) gsap.fromTo(num, { yPercent: 18 }, { yPercent: -18, ease: 'none', scrollTrigger: { trigger: head.parentElement, scrub: true } });
    });

    ScrollTrigger.batch(story.querySelectorAll('.chapter:not(.hero) .panel, .findings > li, .brief-steps > li'), {
      start: 'top 88%',
      onEnter: (els) => gsap.fromTo(els, { y: 28, opacity: 0 }, { y: 0, opacity: 1, duration: 0.7, stagger: 0.08, ease: 'power2.out', overwrite: true }),
    });

    story.querySelectorAll('.chapter:not(.hero) [data-count]').forEach((n) => {
      ScrollTrigger.create({ trigger: n, start: 'top 90%', once: true, onEnter: () => countUp(n) });
    });

    const ranking = story.querySelector('.ranking');
    if (ranking) gsap.from(ranking.querySelectorAll('.rank-bar'), {
      scaleX: 0, duration: 0.9, stagger: 0.05, ease: 'power3.out', scrollTrigger: { trigger: ranking, start: 'top 80%' },
    });

    const hero = story.querySelector('.hero');
    if (hero) gsap.fromTo(hero.querySelector('.hero-map'), { yPercent: 0, opacity: 1 }, { yPercent: 12, opacity: 0.35, ease: 'none',
      scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true } });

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

    lastHeight = 0;
    refresh();
  });

  // Lazy chapters change page height; keep trigger positions accurate.
  document.addEventListener('cad:dom', refresh);
  window.addEventListener('load', refresh);

  // ---------- Chapter 06 atmosphere ----------
  CAD.mount('#atmo', (canvas) => {
    const section = canvas.closest('section');
    const ctx = canvas.getContext('2d');
    let parts = [], raf = null, visible = false, locked = null;

    function size() {
      const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      canvas.width = section.clientWidth * dpr; canvas.height = section.clientHeight * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function seed(kind) {
      const w = section.clientWidth, h = section.clientHeight, n = kind === 'rain' ? 140 : 90;
      parts = Array.from({ length: n }, () => ({ x: Math.random() * w, y: Math.random() * h, v: kind === 'rain' ? 7 + Math.random() * 6 : 0.4 + Math.random() * 0.9,
        r: kind === 'rain' ? 10 + Math.random() * 14 : 0.8 + Math.random() * 1.8, d: Math.random() * Math.PI * 2 }));
    }
    function frame() {
      const kind = section.dataset.atmo, w = section.clientWidth, h = section.clientHeight;
      ctx.clearRect(0, 0, w, h);
      if (kind === 'rain') {
        ctx.strokeStyle = 'rgba(100,149,237,0.28)'; ctx.lineWidth = 1; ctx.beginPath();
        parts.forEach((p) => { ctx.moveTo(p.x, p.y); ctx.lineTo(p.x - 2, p.y + p.r); p.y += p.v; p.x -= 0.6; if (p.y > h) { p.y = -20; p.x = Math.random() * w; } });
        ctx.stroke();
      } else if (kind === 'snow') {
        ctx.fillStyle = 'rgba(242,240,233,0.45)';
        parts.forEach((p) => { p.d += 0.01; p.y += p.v; p.x += Math.sin(p.d) * 0.4; if (p.y > h) { p.y = -4; p.x = Math.random() * w; }
          ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2); ctx.fill(); });
      }
      raf = visible && (kind === 'rain' || kind === 'snow') ? requestAnimationFrame(frame) : null;
    }
    function set(kind) {
      section.dataset.atmo = kind || '';
      section.querySelectorAll('.atmo-card').forEach((c) => {
        c.classList.toggle('is-on', c.dataset.atmo === kind);
        c.setAttribute('aria-pressed', c.dataset.atmo === locked ? 'true' : 'false');
      });
      if (CAD.reduced()) return;
      if (kind === 'rain' || kind === 'snow') { size(); seed(kind); if (!raf && visible) raf = requestAnimationFrame(frame); }
    }
    new IntersectionObserver(([en]) => {
      visible = en.isIntersecting;
      if (visible && !raf && ['rain', 'snow'].includes(section.dataset.atmo)) raf = requestAnimationFrame(frame);
    }).observe(section);
    section.querySelectorAll('.atmo-card').forEach((card) => {
      card.addEventListener('mouseenter', () => set(card.dataset.atmo));
      card.addEventListener('focus', () => set(card.dataset.atmo));
      card.addEventListener('mouseleave', () => set(locked));
      card.addEventListener('blur', () => set(locked));
      card.addEventListener('click', () => { locked = locked === card.dataset.atmo ? null : card.dataset.atmo; set(locked); });
    });
    window.addEventListener('resize', () => { if (section.isConnected) size(); });
  });
})();
