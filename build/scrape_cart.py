"""Read each product's configure step from HosterDaddy's live WHMCS cart.

For every product id linked from the site, open cart.php?a=add&pid=… in a fresh session
(own-domain placeholder so WHMCS goes straight to Configure) and record what the real cart offers:
billing cycles with prices, configurable options, custom fields, server fields and add-ons.

Usage:  python3 -I build/scrape_cart.py [CUR ...]      (default: INR)
Writes data/cart/<CUR>.json   (raw HTML is never executed, only parsed)
"""
import html, json, re, sys, time, urllib.request, http.cookiejar
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'site'
OUT = ROOT / 'data' / 'cart'
CUR_ID = {'USD': 1, 'INR': 3, 'EUR': 4, 'GBP': 5, 'AUD': 6, 'CAD': 7}
BASE = 'https://www.hosterdaddy.com/backstage/'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'


def pids():
    found = {}
    for f in sorted(SITE.rglob('index.html')):
        for p in re.findall(r'cart\.php\?a=add&amp;pid=(\d+)', f.read_text()):
            found.setdefault(int(p), str(f.parent.relative_to(SITE)))
    return found


def txt(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def opts(sel_html):
    return [(html.unescape(v), txt(t)) for v, t in re.findall(r'<option[^>]*value="([^"]*)"[^>]*>(.*?)</option>', sel_html, re.S)]


def parse(h):
    d = {}
    m = re.search(r'<div class="product-info">\s*<p class="product-title">(.*?)</p>\s*<p>(.*?)</p>', h, re.S)
    d['name'] = txt(m.group(1)) if m else None
    d['specs'] = [x for x in (txt(b) for b in re.split(r'<br\s*/?>', m.group(2))) if x] if m else []
    sel = re.search(r'<select name="billingcycle".*?</select>', h, re.S)
    cyc = []
    if sel:
        for v, t in opts(sel.group(0)):
            cyc.append({'cycle': v, 'label': t})
    else:  # single cycle / one-time / free products show a fixed price
        m = re.search(r'<div class="product-pricing" id="productPricingSummary">(.*?)</div>', h, re.S)
        if m:
            cyc.append({'cycle': None, 'label': txt(m.group(1))})
    d['cycles'] = cyc
    co = []
    for m in re.finditer(r'<label for="inputConfigOption(\d+)">(.*?)</label>(.*?)(?=<label for="inputConfigOption|<div class="sub-heading|<div class="panel-|$)', h, re.S):
        oid, lab, body = m.group(1), txt(m.group(2)), m.group(3)
        s = re.search(r'<select name="configoption\[\d+\]".*?</select>', body, re.S)
        if s:
            co.append({'id': oid, 'label': lab, 'type': 'select', 'options': [{'v': v, 't': t} for v, t in opts(s.group(0))]})
        elif 'type="radio"' in body:
            co.append({'id': oid, 'label': lab, 'type': 'radio', 'options': [{'v': v, 't': txt(t)} for v, t in re.findall(r'value="([^"]*)"[^>]*>\s*(.*?)</label>', body, re.S)]})
        elif 'type="checkbox"' in body:
            co.append({'id': oid, 'label': lab, 'type': 'yesno', 'text': txt(body)[:120]})
        elif re.search(r'name="configoption\[\d+\]"[^>]*type="(?:number|text)"|type="(?:number|text)"[^>]*name="configoption', body):
            mm = re.search(r'min:\s*(\d+),\s*max:\s*(\d+)', body)
            co.append({'id': oid, 'label': lab, 'type': 'qty', 'min': int(mm.group(1)) if mm else 0, 'max': int(mm.group(2)) if mm else 1})
    d['configoptions'] = co
    d['server'] = sorted(set(re.findall(r'name="(hostname|rootpw|ns1prefix|ns2prefix)"', h)))
    d['customfields'] = [txt(l) for l in re.findall(r'<label for="customfield\d+">(.*?)</label>', h, re.S)]
    adds = []
    for m in re.finditer(r'<input type="checkbox" name="addons\[(\d+)\]".*?</label>(.*?)(?=<input type="checkbox" name="addons|Have questions|</form>)', h, re.S):
        block = m.group(0)
        name = re.search(r'</ins>\s*(.*?)\s*</label>', block, re.S) or re.search(r'>\s*([^<>]{3,80})\s*</label>', block, re.S)
        price = re.search(r'<div class="panel-price">(.*?)</div>', block, re.S)
        adds.append({'id': m.group(1), 'name': txt(name.group(1)) if name else '', 'price': txt(price.group(1)) if price else ''})
    d['addons'] = adds
    d['stock'] = 'out' if re.search(r'Out of Stock', h, re.I) and not cyc else 'in'
    return d


def fetch(pid, cur):
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    op.addheaders = [('User-Agent', UA), ('Accept-Language', 'en')]
    url = f'{BASE}cart.php?a=add&pid={pid}&domainoption=owndomain&sld=example&tld=.com&currency={CUR_ID[cur]}'
    r = op.open(url, timeout=30)
    return r.geturl(), r.read().decode('utf-8', 'ignore')


def main():
    curs = [c.upper() for c in sys.argv[1:]] or ['INR']
    OUT.mkdir(parents=True, exist_ok=True)
    P = pids()
    for cur in curs:
        res = {}
        for pid, page in P.items():
            try:
                url, h = fetch(pid, cur)
                d = parse(h) if 'confproduct' in url else {'stock': 'redirect', 'url': url}
            except Exception as e:  # keep going; record the failure
                d = {'error': str(e)}
            d['page'] = page
            res[pid] = d
            time.sleep(0.4)
        (OUT / f'{cur}.json').write_text(json.dumps(res, indent=1, ensure_ascii=False))
        print(cur, len(res), 'products')


if __name__ == '__main__':
    main()
