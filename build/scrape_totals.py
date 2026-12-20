"""Exact amount charged per billing cycle, from HosterDaddy's own WHMCS price feed.

The configure page shows rounded per-month prices (36 x 185.49 = 6677.64 but the cart charges 6677.78),
so the checkout mock-up takes the real cycle totals from /backstage/feeds/productsinfo.php instead.

Usage: python3 -I build/scrape_totals.py [CUR ...]   (needs data/cart/INR.json from scrape_cart.py)
Writes data/cart/totals_<CUR>.json  {pid: {cycle: "6677.78"}}
"""
import json, re, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CART = ROOT / 'data' / 'cart'
CUR_ID = {'USD': 1, 'INR': 3, 'EUR': 4, 'GBP': 5, 'AUD': 6, 'CAD': 7}
FEED = 'https://www.hosterdaddy.com/backstage/feeds/productsinfo.php?pid={pid}&get=price&billingcycle={cyc}&currency={cid}'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'


def main():
    inr = json.loads((CART / 'INR.json').read_text())
    for cur in [c.upper() for c in sys.argv[1:]] or list(CUR_ID):
        out_p = CART / f'totals_{cur}.json'
        out = json.loads(out_p.read_text()) if out_p.exists() else {}
        for pid, d in inr.items():
            for c in d.get('cycles') or []:
                cyc = c.get('cycle')
                if not cyc or cyc in out.get(pid, {}):
                    continue
                req = urllib.request.Request(FEED.format(pid=pid, cyc=cyc, cid=CUR_ID[cur]), headers={'User-Agent': UA})
                try:
                    t = urllib.request.urlopen(req, timeout=20).read().decode('utf-8', 'ignore')
                    m = re.search(r"document\.write\('[^0-9]*([0-9][0-9,]*\.[0-9]{2})", t)
                    if m:
                        out.setdefault(pid, {})[cyc] = m.group(1).replace(',', '')
                except Exception as e:
                    print('fail', pid, cyc, cur, e)
                time.sleep(0.1)
            out_p.write_text(json.dumps(out, indent=0))
        print(cur, 'products', len(out))


if __name__ == '__main__':
    main()
