"""One-page checkout mock-up (/checkout/).

Everything shown comes from HosterDaddy's live WHMCS cart:
  data/cart/<CUR>.json   products, billing cycles, configurable options, server fields, add-ons (scrape_cart.py)
  data/cart/totals_<CUR>.json  exact amount charged per cycle (scrape_totals.py, WHMCS price feed)
  data/cart/gateways.json the ten payment methods offered at checkout, labels verbatim
The page hands the buyer's choices to the real cart (cart.php?a=add&pid=…&billingcycle=…&configoption[…]=…).
"""
import json
import re
from pathlib import Path

from core import esc, SITE, CHAT
from icons import ic

ROOT = Path(__file__).resolve().parent.parent
CART = ROOT / 'data' / 'cart'
CURS = ['INR', 'USD', 'EUR', 'GBP', 'AUD', 'CAD']
MONTHS = {'monthly': 1, 'quarterly': 3, 'semiannually': 6, 'annually': 12, 'biennially': 24, 'triennially': 36}

# Product families, in the order of the site's Products menu. Domain step only where the real cart sells hosting.
GROUPS = [
    ('web-hosting', 'Shared Hosting', True),
    ('reseller-hosting', 'Reseller Hosting', True),
    ('application-hosting', 'Application Hosting', True),
    ('linux-vps', 'Linux VPS', False),
    ('windows-vps', 'Windows VPS', False),
    ('cpanel-vps', 'cPanel VPS', False),
    ('dedicated-servers', 'Dedicated Servers', False),
    ('colocation', 'Colocation', False),
    ('vpn', 'VPN', False),
    ('teamspeak-servers', 'TeamSpeak 3 Servers', False),
    ('games/minecraft', 'Minecraft Servers', False),
    ('ssl', 'SSL Certificates', False),
]
PAGE_OF = {'.': 'web-hosting'}
# From the real cart's domain step footnote.
FREE_TLDS = ['.com', '.net', '.in', '.org', '.biz', '.pw', '.in.net', '.us', '.xyz', '.ga']
MONEY = re.compile(r'\s*(?:[$₹€£]|A\$|C\$)?\s*([0-9][0-9,]*\.[0-9]{2})\s*(?:USD|INR|EUR|GBP|AUD|CAD)\b\s*')


def _split_price(t):
    """'Yes ₹278.94 INR' -> ('Yes', '278.94')"""
    m = MONEY.search(t)
    if not m:
        return t.strip(), None
    return (t[:m.start()] + ' ' + t[m.end():]).strip(), m.group(1).replace(',', '')


def _free_domain_pids():
    P = json.loads((ROOT / 'data' / 'parsed.json').read_text())
    free = set()
    for page in ('web-hosting', 'reseller-hosting', 'application-hosting'):
        for c in P.get(page, {}).get('cards', []):
            m = re.search(r'pid=(\d+)', (c.get('btn') or ['', ''])[1])
            feats = ' | '.join(f['t'] if isinstance(f, dict) else str(f) for f in c.get('features', []))
            if m and re.search(r'(?<!No )Free Domain', feats):
                free.add(m.group(1))
    return free


def build_data():
    raw = {c: json.loads((CART / f'{c}.json').read_text()) for c in CURS if (CART / f'{c}.json').exists()}
    totals = {}
    for cur in CURS:
        f = CART / f'totals_{cur}.json'
        for pid, cy in (json.loads(f.read_text()) if f.exists() else {}).items():
            for cyc, v in cy.items():
                totals.setdefault(pid, {}).setdefault(cyc, {})[cur] = v
    gateways = json.loads((CART / 'gateways.json').read_text())
    free = _free_domain_pids()
    base = raw['INR']
    products, groups = {}, {g[0]: [] for g in GROUPS}
    for pid, d in base.items():
        page = PAGE_OF.get(d.get('page'), d.get('page'))
        if page not in groups or not d.get('cycles') or d.get('stock') != 'in':
            continue
        if pid in products:
            continue
        cycles = {}
        for c in d['cycles']:
            cyc = c.get('cycle')
            if cyc not in MONTHS:
                continue
            tot = {cur: totals.get(pid, {}).get(cyc, {}).get(cur) for cur in CURS}
            if not all(tot.values()):  # only cycles whose real charge we know in every currency
                continue
            cycles[cyc] = {'m': MONTHS[cyc], 'total': tot}
        if not cycles:
            continue
        opts = []
        for i, o in enumerate(d.get('configoptions', [])):
            item = {'id': o['id'], 'label': o['label'], 'type': o['type']}
            if o['type'] == 'qty':
                item.update(min=o.get('min', 0), max=o.get('max', 1))
            elif o.get('options'):
                choices = []
                for j, ch in enumerate(o['options']):
                    name, _ = _split_price(ch['t'])
                    price = {}
                    for cur in CURS:
                        try:
                            t = raw[cur][pid]['configoptions'][i]['options'][j]['t']
                            price[cur] = _split_price(t)[1]
                        except (KeyError, IndexError, TypeError):
                            price[cur] = None
                    choices.append({'v': ch['v'], 't': name, 'p': price if any(price.values()) else None})
                item['choices'] = choices
            else:
                continue
            opts.append(item)
        addons = []
        for k, a in enumerate(d.get('addons', [])):
            price = {}
            for cur in CURS:
                try:
                    price[cur] = raw[cur][pid]['addons'][k]['price']
                except (KeyError, IndexError):
                    price[cur] = None
            addons.append({'id': a['id'], 'name': a['name'], 'price': price})
        products[pid] = {
            'name': d['name'], 'page': page, 'specs': [s.rstrip(' :') for s in d.get('specs', [])][:9],
            'cycles': cycles, 'options': opts, 'server': d.get('server', []), 'addons': addons,
            'domain': next(g[2] for g in GROUPS if g[0] == page), 'free': pid in free,
        }
        groups[page].append(pid)
    data = {
        'products': products,
        'groups': [{'page': p, 'label': l, 'pids': groups[p]} for p, l, _ in GROUPS if groups[p]],
        'gateways': gateways, 'freeTlds': FREE_TLDS,
    }
    out = Path(SITE) / 'assets' / 'data' / 'checkout.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')))
    return data


def step(n, title, body, sid, extra=''):
    return (f'<section class="co-step" id="{sid}" aria-labelledby="{sid}-h"{extra}>'
            f'<header class="co-step__h"><span class="co-step__n" aria-hidden="true">{n}</span>'
            f'<h2 id="{sid}-h">{title}</h2></header><div class="co-step__b">{body}</div></section>')


def checkout():
    build_data()
    plan = ('<div class="co-prod" data-co-prod></div>'
            '<fieldset class="co-f"><legend>Billing cycle</legend><div class="co-cycles" data-co-cycles></div></fieldset>'
            '<div data-co-options></div><div data-co-server></div><div data-co-addons></div>')
    domain = ('<fieldset class="co-f"><legend class="sr">Domain</legend><div class="co-seg co-seg--3" role="radiogroup" data-co-domopt>'
              '<label><input type="radio" name="co-dom" value="register" checked><span>Register a new domain</span></label>'
              '<label><input type="radio" name="co-dom" value="transfer"><span>Transfer from another registrar</span></label>'
              '<label><input type="radio" name="co-dom" value="owndomain"><span>I already have a domain</span></label></div>'
              '<div class="co-dom"><label class="co-in co-in--grow"><span class="sr">Domain name</span>'
              '<input type="text" inputmode="url" autocomplete="off" spellcheck="false" placeholder="yourbusiness.com" data-co-domain></label></div>'
              '<p class="co-hint" data-co-domhint></p></fieldset>')
    details = (f'<p class="co-login">Already a customer? <a href="https://www.hosterdaddy.com/backstage/clientarea.php">Log in</a> and your order continues with your saved details.</p>'
               '<div class="co-grid">'
               '<label class="co-in co-in--full"><span>Email address</span><input type="email" autocomplete="off" placeholder="you@example.com"></label>'
               '<label class="co-in"><span>First name</span><input type="text" autocomplete="off"></label>'
               '<label class="co-in"><span>Last name</span><input type="text" autocomplete="off"></label>'
               '<label class="co-in"><span>Phone number</span><input type="tel" autocomplete="off" data-co-phone></label>'
               '<label class="co-in"><span>Country</span><select data-co-country></select></label>'
               '<label class="co-in" data-co-statewrap><span>State</span><select data-co-state></select></label>'
               '<label class="co-in co-in--pw"><span>Create a password</span><input type="password" autocomplete="new-password" data-co-pw>'
               '<button type="button" class="co-eye" aria-label="Show password" data-co-eye>' + ic('eye') + '</button></label>'
               '</div>'
               '<label class="co-check" data-co-gstwrap><input type="checkbox" data-co-gst><span>I need a GST invoice</span></label>'
               '<div class="co-grid co-more" data-co-more hidden>'
               '<label class="co-in" data-co-gstin><span>GSTIN / Tax ID</span><input type="text" autocomplete="off"></label>'
               '<label class="co-in"><span>Company name</span><input type="text" autocomplete="off"></label>'
               '<label class="co-in co-in--full"><span>Street address</span><input type="text" autocomplete="off"></label>'
               '<label class="co-in"><span>City</span><input type="text" autocomplete="off"></label>'
               '<label class="co-in"><span>Postcode</span><input type="text" autocomplete="off"></label>'
               '</div>'
               '<button type="button" class="co-link" data-co-addr>Add company or billing address (optional)</button>')
    pay = ('<div class="co-pay" data-co-pay></div>'
           '<label class="co-check"><input type="checkbox" data-co-news><span>Send me occasional news, information and special offers by email</span></label>'
           '<label class="co-check"><input type="checkbox" data-co-tos><span>I have read and agree to the <a href="/company/tos/">Terms of Service</a></span></label>')
    summary = (f'''<aside class="co-sum" aria-labelledby="co-sum-h">
<div class="co-sum__card">
<h2 id="co-sum-h" class="co-sum__t">Order summary</h2>
<div data-co-lines></div>
<div class="co-sum__tot"><span>Total due today</span><strong data-co-total></strong></div>
<p class="co-sum__renew" data-co-renew></p>
<p class="co-sum__save" data-co-save hidden></p>
<details class="co-promo"><summary>Have a promo code?</summary><p>Promo codes are applied in the cart on the next step.</p></details>
<a class="btn btn--full co-go" data-co-go href="#">Continue to secure checkout {ic('arrow')}</a>
<p class="co-sum__err" data-co-err role="alert"></p>
<ul class="co-trust"><li>{ic('lock')}Secure Checkout</li><li>{ic('bolt')}Instant Activation</li><li>{ic('shield')}Money-Back Guarantee</li></ul>
<p class="co-sum__ssl">256-bit SSL Encrypted Checkout</p>
</div>
<p class="co-help">Questions about this order? <a href="{esc(CHAT)}">Chat with our sales team</a></p>
</aside>''')
    body = f'''<section class="sec co-wrap"><div class="wrap">
<div class="co-head">
<a class="co-back" href="javascript:history.back()">{ic('arrow')}<span>Back</span></a>
<h1>Checkout</h1>
<p class="co-note"><b>Design preview.</b> This page is a mock-up of a one-page checkout. Nothing you type here is sent anywhere: the button continues in HosterDaddy's current cart with your plan, billing cycle and options already selected.</p>
</div>
<div class="co" data-co>
<form class="co-main" data-co-form novalidate onsubmit="return false">
{step(1, 'Your plan', plan, 'co-plan')}
{step(2, 'Domain', domain, 'co-domain', ' data-co-domstep')}
{step('', 'Your details', details, 'co-details')}
{step('', 'Payment', pay, 'co-payment')}
</form>
{summary}
</div>
<div class="co-bar" data-co-bar><div><small>Total due today</small><strong data-co-total></strong></div><a class="btn" data-co-go href="#">Continue {ic('arrow')}</a></div>
</div></section>
<script src="/assets/js/checkout.js?v=1" defer></script>'''
    return 'Checkout | HosterDaddy', 'Order your HosterDaddy plan on one page.', body


ROUTES = {'checkout/index.html': checkout}
