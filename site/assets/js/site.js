/* HosterDaddy redesign — interactions. No dependencies. */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const SYM = { USD: '$', INR: '₹', EUR: '€', GBP: '£', AUD: 'A$', CAD: 'C$' };
  const CID = { USD: 1, INR: 3, EUR: 4, GBP: 5, AUD: 6, CAD: 7 };
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- currency: every price carries all six original values ---------- */
  let cur = document.documentElement.dataset.cur || 'INR';
  function paint(el, vals) {
    const v = vals[cur] ?? vals.USD;
    const cs = el.querySelector('.cs'), pv = el.querySelector('.pv');
    if (cs) cs.textContent = SYM[cur] || '$';
    if (pv) pv.textContent = v;
  }
  function applyCurrency() {
    $$('.pr[data-v]').forEach(el => paint(el, JSON.parse(el.dataset.v)));
    $$('.pr:not([data-v]) .cs').forEach(cs => cs.textContent = '$');
    $$('a[href*="cart.php"]').forEach(a => {
      a.href = a.href.replace(/currency=\d+/, 'currency=' + CID[cur]);
    });
    $$('[data-cur-select]').forEach(s => s.value = cur);
    $$('form[data-domain]').forEach(f => f.action = f.action.replace(/currency=\d+/, 'currency=' + CID[cur]));
  }
  $$('[data-cur-select]').forEach(s => s.addEventListener('change', () => {
    cur = s.value; document.documentElement.dataset.cur = cur;
    try { localStorage.setItem('hd-cur', cur); } catch (e) {}
    applyCurrency(); refreshCycles();
    document.dispatchEvent(new CustomEvent('hd:cur', { detail: cur }));
  }));

  /* ---------- billing cycle segmented control ---------- */
  let cycle = null;
  function setCycle(c) {
    cycle = c;
    $$('[data-cycle-seg] button').forEach(b => b.setAttribute('aria-checked', String(b.dataset.cycle === c)));
    $$('.pc__price[data-cycles]').forEach(box => {
      const data = JSON.parse(box.dataset.cycles);
      const r = data[c]; if (!r) return;
      const card = box.closest('.pc');
      const save = card.querySelector('.pc__save'); if (save) { save.textContent = r.save || ''; save.hidden = !r.save; }
      const st = box.querySelector('.pc__strike');
      if (r.strike) {
        st.innerHTML = '<span class="pr strike"><span class="cs"></span><span class="pv"></span></span>';
        paint(st.firstChild, typeof r.strike === 'string' ? { USD: r.strike } : r.strike);
      } else st.innerHTML = '&nbsp;';
      const fin = box.querySelector('.pc__final .pr');
      const fv = typeof r.final === 'string' ? { USD: r.final } : r.final;
      fin.dataset.v = JSON.stringify(fv); paint(fin, fv);
      const dur = card.querySelector('.pc__dur');
      const lbl = { monthly: 'Monthly', quarterly: '3 Months at', semiannually: '6 Months at', annually: '1 Year at', biennially: '2 Years at', triennially: '3 Years at' };
      if (dur) dur.textContent = lbl[c] || '';
      const a = card.querySelector('a[data-cart]');
      if (a && a.href.includes('billingcycle=')) a.href = a.href.replace(/billingcycle=\w+/, 'billingcycle=' + c);
    });
  }
  function refreshCycles() { if (cycle) setCycle(cycle); }
  $$('[data-cycle-seg]').forEach(seg => {
    seg.addEventListener('click', e => { const b = e.target.closest('button'); if (b) setCycle(b.dataset.cycle); });
    seg.addEventListener('keydown', e => {
      if (!['ArrowLeft', 'ArrowRight'].includes(e.key)) return;
      const bs = $$('button', seg); const i = bs.findIndex(b => b.getAttribute('aria-checked') === 'true');
      const n = bs[(i + (e.key === 'ArrowRight' ? 1 : -1) + bs.length) % bs.length]; n.focus(); setCycle(n.dataset.cycle);
    });
    const on = seg.querySelector('[aria-checked="true"]'); if (on) cycle = on.dataset.cycle;
  });

  /* ---------- tabs ---------- */
  $$('[data-tabs]').forEach(w => {
    const tabs = $$(':scope > .seg [data-tab]', w);
    const panes = $$('[data-pane]', w).filter(p => p.closest('[data-tabs]') === w);
    tabs.forEach(t => t.addEventListener('click', () => {
      tabs.forEach(x => x.setAttribute('aria-selected', String(x === t)));
      panes.forEach(p => p.hidden = p.dataset.pane !== t.dataset.tab);
    }));
  });

  /* ---------- fold / view more ---------- */
  $$('[data-more]').forEach(b => b.addEventListener('click', () => {
    const f = b.closest('[data-fold]'); f.classList.toggle('open');
    const s = b.querySelector('span'); const o = s.textContent; s.textContent = s.dataset.l; s.dataset.l = o;
  }));

  /* ---------- nav ---------- */
  const nav = $('[data-nav]');
  $$('.nav__item').forEach(it => {
    const b = it.querySelector('button.nav__btn');
    if (!b) return; // plain links (Domains, Offers) need no menu behaviour
    const open = v => { it.classList.toggle('open', v); b.setAttribute('aria-expanded', String(v)); };
    let hoverAt = 0;
    b.addEventListener('click', () => {
      // a click right after hover-open should keep the menu open, not toggle it shut
      const v = Date.now() - hoverAt < 500 ? true : !it.classList.contains('open');
      $$('.nav__item').forEach(o => o !== it && o.classList.remove('open')); open(v);
    });
    if (matchMedia('(hover:hover) and (min-width:961px)').matches) {
      let t; it.addEventListener('mouseenter', () => { clearTimeout(t); if (!it.classList.contains('open')) hoverAt = Date.now(); $$('.nav__item').forEach(o => o !== it && o.classList.remove('open')); open(true); });
      it.addEventListener('mouseleave', () => { t = setTimeout(() => open(false), 160); });
    }
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') $$('.nav__item.open').forEach(i => i.classList.remove('open')); });
  document.addEventListener('click', e => { if (!e.target.closest('.nav__item')) $$('.nav__item.open').forEach(i => i.classList.remove('open')); });
  const burger = $('[data-burger]');
  if (burger) burger.addEventListener('click', () => {
    const v = nav.classList.toggle('menu-open');
    burger.setAttribute('aria-expanded', String(v));
    document.body.classList.toggle('no-scroll', v);
  });

  /* ---------- reviews rail ---------- */
  $$('[data-rv]').forEach(b => b.addEventListener('click', () => {
    const r = b.closest('section').querySelector('[data-rvs]');
    r.scrollBy({ left: Number(b.dataset.rv) * (r.firstElementChild.offsetWidth + 18), behavior: reduce ? 'auto' : 'smooth' });
  }));

  /* ---------- reveal on scroll ---------- */
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  $$('.sec .sh, .pc, .ft-i, .zz__row, .rt, .sup, .split, .mb, .lsb, .ad, .adc, .card').forEach(el => { el.setAttribute('data-reveal', ''); io.observe(el); });

  /* ---------- count up ---------- */
  $$('[data-count]').forEach(el => {
    const to = Number(el.dataset.count); if (reduce) return;
    const o = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return; o.disconnect(); const t0 = performance.now();
      const step = t => { const p = Math.min(1, (t - t0) / 1400); el.textContent = Math.round(to * (1 - Math.pow(1 - p, 3))).toLocaleString('en-IN'); if (p < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step);
    }); o.observe(el);
  });

  /* ---------- signature: the network lights up as you scroll ---------- */
  const net = $('[data-net]');
  if (net) {
    const pins = $$('.pin', net), items = $$('.dc li', net);
    const n = pins.length;
    const light = k => { pins.forEach((p, i) => p.classList.toggle('on', i < k)); items.forEach((li, i) => li.classList.toggle('on', i < k)); };
    const wide = () => matchMedia('(min-width:961px)').matches && !reduce;
    const onScroll = () => {
      if (!wide()) { light(n); return; }
      const r = net.getBoundingClientRect(); const span = net.offsetHeight - innerHeight;
      const p = Math.min(1, Math.max(0, -r.top / (span * 0.8)));
      light(Math.max(1, Math.round(p * n)));
    };
    addEventListener('scroll', onScroll, { passive: true }); addEventListener('resize', onScroll); onScroll();
  }
  /* hero map pins pulse in sequence */
  $$('.hh .pin').forEach((p, i) => setTimeout(() => p.classList.add('on'), reduce ? 0 : 400 + i * 220));

  /* ---------- layered depth: spring-smoothed pointer + scroll parallax ----------
     Each plane chases its target with a critically damped spring (no overshoot),
     so motion always starts from the current on-screen value and stays interruptible. */
  if (!reduce) {
    const planes = $$('.vis [data-depth], .hh [data-depth]').map(el => ({
      el, d: Number(el.dataset.depth), st: el.closest('.vis, .hh'), x: 0, y: 0, vx: 0, vy: 0
    }));
    let mx = 0, my = 0, running = false, last = 0;
    const K = 170, C = 2 * Math.sqrt(K); // stiffness, critical damping
    const frame = t => {
      const dt = Math.min(0.032, (t - (last || t)) / 1000 || 0.016); last = t;
      let moving = false;
      for (const p of planes) {
        const r = p.st.getBoundingClientRect();
        if (r.bottom < -200 || r.top > innerHeight + 200) continue;
        const sy = Math.max(-1, Math.min(1, (r.top + r.height / 2 - innerHeight / 2) / innerHeight));
        const tx = mx * p.d * 16, ty = my * p.d * 12 + sy * p.d * -48;
        p.vx += ((tx - p.x) * K - p.vx * C) * dt; p.vy += ((ty - p.y) * K - p.vy * C) * dt;
        p.x += p.vx * dt; p.y += p.vy * dt;
        if (Math.abs(tx - p.x) > 0.05 || Math.abs(ty - p.y) > 0.05 || Math.abs(p.vx) + Math.abs(p.vy) > 0.05) moving = true;
        p.el.style.transform = `translate3d(${p.x.toFixed(2)}px,${p.y.toFixed(2)}px,0)`;
      }
      if (moving) requestAnimationFrame(frame); else { running = false; last = 0; }
    };
    const kick = () => { if (!running) { running = true; requestAnimationFrame(frame); } };
    if (matchMedia('(hover:hover)').matches) addEventListener('pointermove', e => { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; kick(); }, { passive: true });
    addEventListener('scroll', kick, { passive: true }); kick();
  }

  /* ---------- scroll-edge effect on the floating nav ---------- */
  const onNav = () => nav && nav.classList.toggle('scrolled', scrollY > 8);
  addEventListener('scroll', onNav, { passive: true }); onNav();

  /* ---------- in-page anchors: smooth only when motion is welcome ---------- */
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]'); if (!a || a.getAttribute('href').length < 2) return;
    const t = document.querySelector(a.getAttribute('href')); if (!t) return;
    e.preventDefault(); t.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
  });

  /* ---------- domain search ---------- */
  $$('form[data-domain]').forEach(f => f.addEventListener('submit', () => {
    const q = f.querySelector('input[name="query"]'); if (q) q.value = q.value.trim();
  }));

  /* ---------- appearance (light / dark) ---------- */
  const root = document.documentElement;
  const tbtn = $$('[data-theme-toggle]');
  function setTheme(t, save) {
    root.dataset.theme = t;
    tbtn.forEach(b => { b.setAttribute('aria-label', t === 'dark' ? 'Switch to light appearance' : 'Switch to dark appearance'); b.setAttribute('aria-pressed', String(t === 'dark')); });
    if (save) try { localStorage.setItem('hd-theme', t); } catch (e) {}
  }
  setTheme(root.dataset.theme || 'light', false);
  tbtn.forEach(b => b.addEventListener('click', () => {
    root.classList.add('theming');
    setTheme(root.dataset.theme === 'dark' ? 'light' : 'dark', true);
    setTimeout(() => root.classList.remove('theming'), 260);
  }));
  const mq = matchMedia('(prefers-color-scheme: dark)');
  if (mq.addEventListener) mq.addEventListener('change', e => {
    let saved = null; try { saved = localStorage.getItem('hd-theme'); } catch (x) {}
    if (!saved) setTheme(e.matches ? 'dark' : 'light', false);
  });

  /* ---------- mega menu category rail (Hostinger-style) ---------- */
  $$('.mm__in--rail').forEach(mm => {
    const cats = $$('.mm__cat', mm), panes = $$('.mm__pane', mm);
    const show = i => {
      cats.forEach((c, k) => c.setAttribute('aria-selected', String(k === i)));
      panes.forEach((p, k) => { p.hidden = k !== i; });
    };
    cats.forEach((c, i) => {
      c.addEventListener('click', () => show(i));
      c.addEventListener('focus', () => show(i));
      c.addEventListener('mouseenter', () => { if (matchMedia('(hover: hover)').matches) show(i); });
      c.addEventListener('keydown', e => {
        const d = { ArrowDown: 1, ArrowUp: -1 }[e.key]; if (!d) return;
        e.preventDefault(); cats[(i + d + cats.length) % cats.length].focus();
      });
    });
  });

  /* ---------- sticky section bar with scroll-spy ---------- */
  $$('[data-subnav]').forEach(bar => {
    const links = $$('a[href^="#"]', bar);
    const targets = links.map(a => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
    const spy = new IntersectionObserver(es => {
      es.forEach(e => {
        if (!e.isIntersecting) return;
        links.forEach(a => {
          const on = a.getAttribute('href') === '#' + e.target.id;
          a.toggleAttribute('aria-current', on);
          const sc = a.parentElement;
          if (on && sc.scrollWidth > sc.clientWidth) sc.scrollTo({ left: a.offsetLeft - sc.clientWidth / 2 + a.offsetWidth / 2, behavior: reduce ? 'auto' : 'smooth' });
        });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    targets.forEach(t => spy.observe(t));
  });

  /* ---------- mobile sticky plan bar: appears after the hero, hides over pricing ---------- */
  const mbar = $('[data-mbar]');
  if (mbar) {
    const heroEl = $('main > section');
    const plansEl = document.getElementById('plans');
    let pastHero = false, onPlans = false;
    const upd = () => mbar.classList.toggle('on', pastHero && !onPlans);
    if (heroEl) new IntersectionObserver(([e]) => { pastHero = !e.isIntersecting && e.boundingClientRect.top < 0; upd(); }).observe(heroEl);
    if (plansEl) new IntersectionObserver(([e]) => { onPlans = e.isIntersecting; upd(); }).observe(plansEl);
  }

  applyCurrency();
})();
