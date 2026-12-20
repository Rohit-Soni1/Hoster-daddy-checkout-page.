"""Generate the static site into ../site. Run: python3 build/build.py"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import SITE  # noqa: E402
from layout import page  # noqa: E402
import pages_hosting as ph  # noqa: E402

ROUTES = {
    'index.html': ph.home,
    'web-hosting/index.html': ph.web_hosting,
    'reseller-hosting/index.html': ph.reseller,
}

for mod in ('pages_hosting2', 'pages_servers', 'pages_company', 'pages_checkout'):
    try:
        m = __import__(mod)
        ROUTES.update(m.ROUTES)
    except ModuleNotFoundError as e:
        if e.name != mod:
            raise

only = sys.argv[1:]
ok = 0
for path, fn in ROUTES.items():
    if only and not any(o in path for o in only):
        continue
    try:
        title, desc, body = fn()
    except Exception:
        print('FAIL', path)
        traceback.print_exc()
        continue
    out = os.path.join(SITE, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(page(title, desc, body))
    ok += 1
    print('ok  ', path)
print(f'{ok} page(s) built')
