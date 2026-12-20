/* One-page checkout mock-up. Data: /assets/data/checkout.json (read from HosterDaddy's live WHMCS cart).
   Nothing typed here is sent anywhere: "Continue" opens the real cart with plan, cycle and options pre-selected. */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = $('[data-co]'); if (!root) return;
  const CART = 'https://www.hosterdaddy.com/backstage/cart.php';
  const SYM = { USD: '$', INR: '₹', EUR: '€', GBP: '£', AUD: 'A$', CAD: 'C$' };
  const CID = { USD: 1, INR: 3, EUR: 4, GBP: 5, AUD: 6, CAD: 7 };
  const CYC_NAME = { monthly: 'Monthly', quarterly: 'Quarterly', semiannually: 'Semi-annually', annually: 'Annually', biennially: 'Biennially', triennially: 'Triennially' };
  const ORDER = ['monthly', 'quarterly', 'semiannually', 'annually', 'biennially', 'triennially'];
  const params = new URLSearchParams(location.search);
  const st = { pid: null, cycle: params.get('cycle') || params.get('billingcycle'), opts: {}, addons: new Set(), dom: 'register', pay: null };
  let D = null;
  const cur = () => document.documentElement.dataset.cur || 'INR';
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const money = (v, c = cur()) => {
    const n = Number(v); if (!isFinite(n)) return '';
    return SYM[c] + n.toLocaleString(c === 'INR' ? 'en-IN' : 'en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  };
  const P = () => D.products[st.pid];

  /* ---------- 1. plan ---------- */
  function renderProduct() {
    const p = P();
    const grp = D.groups.find(g => g.page === p.page);
    const others = grp.pids.map(id => `<option value="${id}"${id === st.pid ? ' selected' : ''}>${esc(D.products[id].name)}</option>`).join('');
    $('[data-co-prod]').innerHTML = `
      <div class="co-prod__top"><div><p class="co-prod__g">${esc(grp.label)}</p><h3>${esc(p.name)}</h3></div>
      <label class="co-prod__chg"><span class="sr">Change plan</span><select data-co-plan>${others}</select></label></div>
      ${p.specs.length ? `<ul class="co-specs">${p.specs.map(s => `<li>${esc(s)}</li>`).join('')}</ul>` : ''}`;
    $('[data-co-plan]').addEventListener('change', e => { st.pid = e.target.value; st.opts = {}; st.addons.clear(); history.replaceState(null, '', `?pid=${st.pid}&cycle=${st.cycle}`); renderAll(); });
  }

  function renderCycles() {
    const p = P(), c = cur();
    const cyc = ORDER.filter(k => p.cycles[k]);
    if (!p.cycles[st.cycle]) st.cycle = p.cycles.annually ? 'annually' : cyc[0];
    const base = p.cycles.monthly ? p.cycles.monthly.total[c] / 1 : null;
    $('[data-co-cycles]').innerHTML = cyc.map(k => {
      const r = p.cycles[k], tot = Number(r.total[c]), pm = tot / r.m;
      const save = base && r.m > 1 ? Math.round((1 - pm / base) * 100) : 0;
      return `<label class="co-cyc"><input type="radio" name="co-cyc" value="${k}"${k === st.cycle ? ' checked' : ''}>
        <span class="co-cyc__in">${save > 0 ? `<em class="co-cyc__save">Save ${save}%</em>` : ''}
        <b>${r.m === 1 ? '1 month' : r.m + ' months'}</b>
        <span class="co-cyc__pm">${money(pm)}<small>/mo</small></span>
        <span class="co-cyc__tot">${money(tot)} ${r.m === 1 ? 'billed monthly' : 'billed every ' + r.m + ' months'}</span></span></label>`;
    }).join('');
    $$('[name=co-cyc]').forEach(i => i.addEventListener('change', () => { st.cycle = i.value; history.replaceState(null, '', `?pid=${st.pid}&cycle=${st.cycle}`); renderSummary(); }));
  }

  function optPrice(ch) { const v = ch.p && ch.p[cur()]; return v ? Number(v) : 0; }
  function renderOptions() {
    const p = P();
    $('[data-co-options]').innerHTML = p.options.map(o => {
      if (o.type === 'qty') {
        const v = st.opts[o.id] ?? o.min;
        return `<fieldset class="co-f"><legend>${esc(o.label)}</legend><div class="co-qty" data-qty="${o.id}" data-min="${o.min}" data-max="${o.max}">
          <button type="button" aria-label="Fewer">−</button><output>${v}</output><button type="button" aria-label="More">+</button></div>
          <p class="co-hint">Up to ${o.max}. Priced in the cart.</p></fieldset>`;
      }
      const sel = st.opts[o.id] ?? o.choices[0].v;
      st.opts[o.id] = sel;
      if (o.choices.length === 1) {
        return `<div class="co-fixed"><span>${esc(o.label)}</span><b>${esc(o.choices[0].t)}</b></div>`;
      }
      if (o.choices.length <= 6) {
        return `<fieldset class="co-f"><legend>${esc(o.label)}</legend><div class="co-tiles">${o.choices.map(ch => {
          const pr = optPrice(ch);
          return `<label class="co-tile"><input type="radio" name="opt${o.id}" value="${ch.v}"${ch.v === sel ? ' checked' : ''} data-opt="${o.id}">
            <span>${esc(ch.t)}${pr ? `<small>+${money(pr)}</small>` : ''}</span></label>`;
        }).join('')}</div></fieldset>`;
      }
      return `<label class="co-in co-in--opt"><span>${esc(o.label)}</span><select data-opt="${o.id}">${o.choices.map(ch => {
        const pr = optPrice(ch);
        return `<option value="${ch.v}"${ch.v === sel ? ' selected' : ''}>${esc(ch.t)}${pr ? ' (+' + money(pr) + ')' : ''}</option>`;
      }).join('')}</select></label>`;
    }).join('');
    $$('[data-opt]').forEach(el => el.addEventListener('change', () => { st.opts[el.dataset.opt] = el.value; renderSummary(); }));
    $$('[data-qty]').forEach(box => {
      const id = box.dataset.qty, min = +box.dataset.min, max = +box.dataset.max, out = $('output', box);
      const set = v => { v = Math.max(min, Math.min(max, v)); st.opts[id] = v; out.textContent = v; renderSummary(); };
      const [dn, up] = $$('button', box);
      dn.addEventListener('click', () => set((st.opts[id] ?? min) - 1));
      up.addEventListener('click', () => set((st.opts[id] ?? min) + 1));
    });
  }

  function renderServer() {
    const s = P().server;
    $('[data-co-server]').innerHTML = s.includes('hostname') ? `<fieldset class="co-f"><legend>Server setup</legend><div class="co-grid">
      <label class="co-in"><span>Hostname</span><input type="text" autocomplete="off" placeholder="servername.example.com"></label>
      <label class="co-in"><span>Root password</span><input type="password" autocomplete="new-password"></label></div>
      ${s.includes('ns1prefix') ? '<details class="co-sub"><summary>Nameserver prefixes (optional)</summary><div class="co-grid"><label class="co-in"><span>NS1 prefix</span><input type="text" placeholder="ns1" autocomplete="off"></label><label class="co-in"><span>NS2 prefix</span><input type="text" placeholder="ns2" autocomplete="off"></label></div></details>' : ''}
      </fieldset>` : '';
  }

  function renderAddons() {
    const a = P().addons;
    $('[data-co-addons]').innerHTML = a.length ? `<details class="co-sub"><summary>Optional add-ons (${a.length})</summary><div class="co-addons">${a.map(x =>
      `<label class="co-check"><input type="checkbox" value="${x.id}"${st.addons.has(x.id) ? ' checked' : ''} data-addon><span>${esc(x.name)}<small>${esc((x.price[cur()] || '').replace(/\s+(USD|INR|EUR|GBP|AUD|CAD)\b/, ''))}</small></span></label>`).join('')}</div></details>` : '';
    $$('[data-addon]').forEach(i => i.addEventListener('change', () => { i.checked ? st.addons.add(i.value) : st.addons.delete(i.value); renderSummary(); }));
  }

  /* ---------- 2. domain ---------- */
  function domParts() {
    const v = ($('[data-co-domain]').value || '').trim().toLowerCase().replace(/^https?:\/\//, '').replace(/^www\./, '').replace(/\/.*$/, '');
    const m = v.match(/^([a-z0-9-]+)(\.[a-z0-9.-]+)$/);
    return m ? { sld: m[1], tld: m[2], full: v } : (v ? { bad: true, full: v } : null);
  }
  function renderDomainHint() {
    const p = P(), d = domParts(), hint = $('[data-co-domhint]');
    if (st.dom === 'register') {
      hint.innerHTML = p.free
        ? `${'<b>Free domain registration</b> with this plan on: '}${D.freeTlds.join(', ')}.`
        : 'Domain registration is priced in the next step.';
    } else if (st.dom === 'transfer') hint.textContent = 'Transfers are priced in the next step. Keep your EPP / authorisation code ready.';
    else hint.textContent = 'You will point your domain to our nameservers after the order.';
    if (d && d.bad) hint.innerHTML = 'Enter a full domain, for example <b>yourbusiness.com</b>.';
  }

  /* ---------- 3. details ---------- */
  const REGIONS = 'AF AX AL DZ AS AD AO AI AQ AG AR AM AW AU AT AZ BS BH BD BB BY BE BZ BJ BM BT BO BQ BA BW BV BR IO BN BG BF BI CV KH CM CA KY CF TD CL CN CX CC CO KM CG CD CK CR CI HR CU CW CY CZ DK DJ DM DO EC EG SV GQ ER EE SZ ET FK FO FJ FI FR GF PF TF GA GM GE DE GH GI GR GL GD GP GU GT GG GN GW GY HT HM VA HN HK HU IS IN ID IR IQ IE IM IL IT JM JP JE JO KZ KE KI KP KR KW KG LA LV LB LS LR LY LI LT LU MO MG MW MY MV ML MT MH MQ MR MU YT MX FM MD MC MN ME MS MA MZ MM NA NR NP NL NC NZ NI NE NG NU NF MK MP NO OM PK PW PS PA PG PY PE PH PN PL PT PR QA RE RO RU RW BL SH KN LC MF PM VC WS SM ST SA SN RS SC SL SG SX SK SI SB SO ZA GS SS ES LK SD SR SJ SE CH SY TW TJ TZ TH TL TG TK TO TT TN TR TM TC TV UG UA AE GB US UM UY UZ VU VE VN VG VI WF EH YE ZM ZW'.split(' ');
  const IN_STATES = ['Andaman and Nicobar Islands', 'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chandigarh', 'Chhattisgarh', 'Dadra and Nagar Haveli and Daman and Diu', 'Delhi', 'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jammu and Kashmir', 'Jharkhand', 'Karnataka', 'Kerala', 'Ladakh', 'Lakshadweep', 'Madhya Pradesh', 'Maharashtra', 'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Puducherry', 'Punjab', 'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana', 'Tripura', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal'];
  const CUR_REGION = { INR: 'IN', USD: 'US', EUR: 'DE', GBP: 'GB', AUD: 'AU', CAD: 'CA' };
  function setupDetails() {
    const names = new Intl.DisplayNames(['en'], { type: 'region' });
    const list = REGIONS.map(c => [c, names.of(c)]).sort((a, b) => a[1].localeCompare(b[1]));
    const sel = $('[data-co-country]');
    sel.innerHTML = list.map(([c, n]) => `<option value="${c}">${esc(n)}</option>`).join('');
    sel.value = CUR_REGION[cur()] || 'IN';
    const syncState = () => {
      const isIN = sel.value === 'IN';
      $('[data-co-statewrap]').hidden = !isIN;
      $('[data-co-state]').innerHTML = '<option value="">Select state</option>' + IN_STATES.map(s => `<option>${esc(s)}</option>`).join('');
      $('[data-co-phone]').placeholder = isIN ? '+91 98765 43210' : 'Phone number';
    };
    sel.addEventListener('change', syncState); syncState();
    const pw = $('[data-co-pw]'), eye = $('[data-co-eye]');
    eye.addEventListener('click', () => { const show = pw.type === 'password'; pw.type = show ? 'text' : 'password'; eye.setAttribute('aria-label', show ? 'Hide password' : 'Show password'); eye.classList.toggle('on', show); });
    const more = $('[data-co-more]'), addr = $('[data-co-addr]'), gst = $('[data-co-gst]');
    const sync = () => {
      const isINR = cur() === 'INR';
      $('[data-co-gstwrap]').hidden = !isINR;
      $('[data-co-gstin]').hidden = !(isINR && gst.checked);
      more.hidden = !((isINR && gst.checked) || addr.getAttribute('aria-expanded') === 'true');
      addr.hidden = isINR && gst.checked;
    };
    gst.addEventListener('change', sync);
    addr.setAttribute('aria-expanded', 'false');
    addr.addEventListener('click', () => { addr.setAttribute('aria-expanded', String(addr.getAttribute('aria-expanded') !== 'true')); sync(); });
    setupDetails.sync = sync; sync();
  }

  /* ---------- 4. payment: all ten gateways, ordered by currency ---------- */
  const GROUPS = {
    INR: [['UPI, cards & net banking', ['cashfree', 'razorpay', 'paytm']], ['PayPal', ['paypal_ppcpv']], ['Crypto', ['coinpayments', 'coingate', 'cryptomusgateway']], ['Manual transfer & others', ['manualtransfer', 'manualtransfercrypto', 'payoneermanual']]],
    other: [['Cards & PayPal', ['paypal_ppcpv', 'razorpay', 'cashfree']], ['Crypto', ['coinpayments', 'coingate', 'cryptomusgateway']], ['Manual transfer & others', ['manualtransfercrypto', 'manualtransfer', 'payoneermanual', 'paytm']]],
  };
  const PAY_IC = { 'UPI, cards & net banking': 'bolt', 'PayPal': 'globe', 'Cards & PayPal': 'globe', 'Crypto': 'cube', 'Manual transfer & others': 'refresh' };
  function gwLabel(t) { /* 'Cashfree (UPI, NetBanking…)[Worldwide]' -> name + details, wording unchanged */
    const m = String(t).match(/^([^(\[]+?)\s*([(\[].*)$/);
    return m ? `<b>${esc(m[1])}</b> <small>${esc(m[2])}</small>` : `<b>${esc(t)}</b>`;
  }
  function renderPay() {
    const groups = GROUPS[cur() === 'INR' ? 'INR' : 'other'];
    const byId = Object.fromEntries(D.gateways.map(g => [g.id, g.label]));
    if (!st.pay || !groups.some(g => g[1].includes(st.pay))) st.pay = groups[0][1][0];
    $('[data-co-pay]').innerHTML = groups.map(([t, ids], gi) => {
      const open = ids.includes(st.pay);
      return `<div class="co-pg${open ? ' open' : ''}"><button type="button" class="co-pg__h" aria-expanded="${open}" data-pg="${gi}">
        <span class="co-pg__r" aria-hidden="true"></span><b>${esc(t)}</b><small>${ids.length > 1 ? ids.length + ' options' : ''}</small></button>
        <div class="co-pg__b"${open ? '' : ' hidden'}>${ids.filter(id => byId[id]).map(id =>
          `<label class="co-gw"><input type="radio" name="co-pay" value="${id}"${id === st.pay ? ' checked' : ''}><span>${gwLabel(byId[id])}</span></label>`).join('')}</div></div>`;
    }).join('');
    $$('[data-pg]').forEach(b => b.addEventListener('click', () => { st.pay = groups[+b.dataset.pg][1][0]; renderPay(); }));
    $$('[name=co-pay]').forEach(i => i.addEventListener('change', () => { st.pay = i.value; }));
  }

  /* ---------- summary + hand-off to the real cart ---------- */
  function cartUrl() {
    const p = P(), q = new URLSearchParams({ a: 'add', pid: st.pid, billingcycle: st.cycle, currency: CID[cur()] });
    for (const [id, v] of Object.entries(st.opts)) q.append(`configoption[${id}]`, v);
    const d = p.domain ? domParts() : null;
    if (p.domain && d && !d.bad) {
      q.set('domainoption', st.dom); q.set('sld', d.sld); q.set('tld', d.tld);
      if (st.dom === 'owndomain' && !p.server.length && !st.addons.size) q.set('skipconfig', '1');
    } else if (!p.domain && !p.server.length && !st.addons.size) q.set('skipconfig', '1');
    return CART + '?' + q.toString();
  }
  function renderSummary() {
    const p = P(), c = cur(), r = p.cycles[st.cycle];
    const lines = [[`${esc(p.name)}<small>${CYC_NAME[st.cycle]} · ${r.m === 1 ? '1 month' : r.m + ' months'}</small>`, money(r.total[c])]];
    let extras = false;
    for (const o of p.options) {
      if (o.type === 'qty') { const v = st.opts[o.id] ?? o.min; if (v > 0) { lines.push([`${esc(o.label)}<small>${v}</small>`, 'in cart']); extras = true; } continue; }
      const ch = o.choices.find(x => x.v === st.opts[o.id]) || o.choices[0];
      const pr = optPrice(ch);
      if (!pr && /^(no|none)$/i.test(ch.t.trim())) continue; /* unchosen extras stay out of the summary */
      if (pr) extras = true;
      lines.push([`${esc(o.label)}<small>${esc(ch.t)}</small>`, pr ? '+' + money(pr) + '<sup>*</sup>' : money(0)]);
    }
    for (const id of st.addons) { const a = p.addons.find(x => x.id === id); if (a) { lines.push([esc(a.name), 'in cart']); extras = true; } }
    if (p.domain) {
      const d = domParts();
      const free = st.dom === 'register' && p.free && d && !d.bad && D.freeTlds.includes(d.tld);
      const label = st.dom === 'owndomain' ? 'Your domain' : st.dom === 'transfer' ? 'Domain transfer' : 'Domain registration';
      lines.push([`${label}<small>${d && !d.bad ? esc(d.full) : 'not chosen yet'}</small>`, st.dom === 'owndomain' ? '—' : free ? 'Free' : 'in cart']);
    }
    $('[data-co-lines]').innerHTML = '<dl class="co-lines">' + lines.map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join('') + '</dl>'
      + (extras ? '<p class="co-sum__fine"><sup>*</sup>Option and add-on prices for the selected billing cycle are confirmed in the cart.</p>' : '');
    $$('[data-co-total]').forEach(e => e.textContent = money(r.total[c]) + (extras ? ' +' : ''));
    $('[data-co-renew]').textContent = `${c === 'INR' ? 'Includes GST. ' : ''}Renews at ${money(r.total[c])} ${r.m === 1 ? 'every month' : 'every ' + r.m + ' months'}.`;
    const mon = p.cycles.monthly;
    const saved = mon && r.m > 1 ? mon.total[c] * r.m - r.total[c] : 0;
    const sv = $('[data-co-save]'); sv.hidden = !(saved > 0.5); sv.textContent = saved > 0.5 ? `You save ${money(saved)} compared with paying monthly.` : '';
    $$('[data-co-go]').forEach(a => a.href = cartUrl());
  }

  function renderAll() {
    const p = P(); root.classList.remove('co--pick');
    renderProduct(); renderCycles(); renderOptions(); renderServer(); renderAddons();
    const ds = $('[data-co-domstep]'); ds.hidden = !p.domain;
    $$('.co-step:not([hidden]) .co-step__n').forEach((n, i) => n.textContent = i + 1);
    renderDomainHint(); renderPay(); renderSummary();
    document.title = `Checkout · ${p.name} | HosterDaddy`;
  }

  function picker() {
    $('[data-co-prod]').innerHTML = `<p class="co-hint">Choose a plan to start.</p><div class="co-pick">${D.groups.map(g =>
      `<label class="co-in"><span>${esc(g.label)}</span><select data-pick><option value="">Select…</option>${g.pids.map(id => `<option value="${id}">${esc(D.products[id].name)}</option>`).join('')}</select></label>`).join('')}</div>`;
    $$('[data-pick]').forEach(s => s.addEventListener('change', () => { if (s.value) { st.pid = s.value; history.replaceState(null, '', `?pid=${st.pid}`); renderAll(); } }));
  }

  /* validation on continue: only what the real cart needs from this page */
  function guard(e) {
    const p = P(), err = $('[data-co-err]');
    const msgs = [];
    if (p.domain) { const d = domParts(); if (!d || d.bad) msgs.push(['Enter your domain name (for example yourbusiness.com).', '[data-co-domain]']); }
    if (!$('[data-co-tos]').checked) msgs.push(['Please agree to the Terms of Service.', '[data-co-tos]']);
    if (msgs.length) {
      e.preventDefault(); err.textContent = msgs.map(m => m[0]).join(' ');
      const el = $(msgs[0][1]); el.scrollIntoView({ behavior: 'smooth', block: 'center' }); el.focus({ preventScroll: true });
      return;
    }
    err.textContent = '';
  }

  fetch('/assets/data/checkout.json').then(r => r.json()).then(data => {
    D = data;
    const pid = params.get('pid');
    setupDetails();
    $$('[name=co-dom]').forEach(i => i.addEventListener('change', () => { st.dom = i.value; renderDomainHint(); renderSummary(); }));
    $('[data-co-domain]').addEventListener('input', () => { renderDomainHint(); renderSummary(); });
    $$('[data-co-go]').forEach(a => a.addEventListener('click', e => { if (st.pid) guard(e); else e.preventDefault(); }));
    $('[data-co-tos]').addEventListener('change', () => { if ($('[data-co-tos]').checked) $('[data-co-err]').textContent = ''; });
    document.addEventListener('hd:cur', () => { if (st.pid) { renderCycles(); renderOptions(); renderAddons(); renderPay(); renderSummary(); } setupDetails.sync(); $('[data-co-country]').value = CUR_REGION[cur()] || 'IN'; $('[data-co-country]').dispatchEvent(new Event('change')); });
    if (pid && D.products[pid]) { st.pid = pid; renderAll(); } else { root.classList.add('co--pick'); picker(); }
  });

  /* mobile: total bar hides while the summary card is on screen */
  const bar = $('[data-co-bar]'), card = $('.co-sum__card');
  if ('IntersectionObserver' in window && bar && card) new IntersectionObserver(([en]) => bar.classList.toggle('off', en.isIntersecting)).observe(card);
})();
