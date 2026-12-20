"""Shared chrome: <head>, utility bar, navigation with mega menu, footer."""
import time
from core import esc, ORIG, CLIENT, KB, CHAT, SALES_TEL, SALES_TEL2, EMAIL
from icons import ic

V = str(int(time.time()))

# Product catalogue for the mega menu. Items mirror HosterDaddy's live header (commented-out entries
# such as Cloud Hosting / Managed AWS stay out). Each description is a verbatim line from that product's own page.
PRODUCTS = [
    ('Hosting', 'cloud', 'ON SALE', [
        ('/web-hosting/', 'Shared Hosting', '50% OFF', 'cloud', 'Buy now and renew at the same cost!'),
        ('/reseller-hosting/', 'Reseller Hosting', '30% OFF', 'people', 'Whitelabled Unlimited Reseller Hosting'),
        ('/application-hosting/', 'Application Hosting', '50% OFF', 'code', 'LiteSpeed Web Server + LiteMage Cache for Wordpress & Magento'),
    ]),
    ('Servers & VPS', 'server', 'PRICE DROP', [
        ('/linux-vps/', 'Linux VPS (KVM)', '', 'server', 'Best Cloud VPS Hosting Provider'),
        ('/windows-vps/', 'Windows VPS/RDP (KVM)', '', 'server', 'Buy Windows VPS/Windows RDP'),
        ('/cpanel-vps/', 'cPanel VPS (KVM)', '', 'gear', 'Best cPanel VPS Hosting Provider'),
        ('/vps/', 'Linux VPS vs Windows VPS', '', 'gauge', 'Get Perfect VPS for your Needs.'),
        ('/dedicated-servers/', 'Dedicated Server', 'NEW!', 'cpu', 'Dedicated Bare Metal Servers'),
        ('/colocation/', 'Colocation', 'NEW!', 'box', 'An All Round Server Monitoring And Colocation Solution'),
        ('/docker/', 'Docker', 'Coming Soon!', 'cube', 'Fully Managed Docker Cloud Droplets'),
    ]),
    ('Domains', 'globe', '', [
        ('/domain-names/', 'Domain Names', '', 'globe', 'Register, Renew & Transfer!'),
        (ORIG + '/backstage/cart.php?a=add&domain=transfer&currency=3', 'Transfer Your Domain', '', 'refresh', "Already have the perfect domain name? That's great!"),
        (ORIG + '/backstage/index.php?m=whoislookup', 'Domain Whois Lookup', '', 'search', ''),
    ]),
    ('VPN & Security', 'shield', '', [
        ('/ssl/', 'SSL Certificates', '', 'lock', 'Secure your site with an SSL Certificate'),
        ('/vpn/', 'VPN', '', 'key', 'Anonymous VPN'),
        ('/company/ddos-protection/', 'DDOS Protection', '', 'shield', 'We provide up to 480gbps/s DDOS Protection!'),
    ]),
    ('Voice & Games', 'mic', '', [
        ('/teamspeak-servers/', 'Teamspeak Servers', '', 'mic', '100% DDOS Protected'),
        ('/games/minecraft/', 'Minecraft Servers', '', 'cube', '100% DDOS Protection'),
    ]),
]

COMPANY = [
    ('/company/about-us/', 'About Us', 'sparkle'), ('/company/datacenter-network/', 'Data Centers and Network', 'globe'),
    ('/company/reviews/', 'Reviews', 'star'), ('/company/clients/', 'Clients', 'people'),
    ('/company/affiliates/', 'Affiliate Program', 'trophy'), ('/company/careers/', 'Careers', 'user'),
    ('/company/events/', 'Events', 'sparkle'), ('/company/contact/', 'Contact Us', 'chat'),
]

SUPPORT = [
    (CHAT, 'Live Chat Support', 'chat'), (ORIG + '/backstage/submitticket.php?step=2&deptid=3', 'Submit a Ticket', 'mail'),
    (KB, 'Knowledgebase', 'code'), ('https://www.youtube.com/hosterdaddy/', 'Video Tutorials', 'eye'),
    ('/control-panels/', 'Control Panels', 'gear'), ('https://status.hosterdaddy.com', 'Check Service Status', 'gauge'),
    ('https://speedtest.hosterdaddy.com', 'Test Your Speed', 'bolt'), ('https://lg.hosterdaddy.com', 'Looking Glass', 'search'),
    ('/ip/', 'IP Address Lookup', 'pin'), ('https://discord.hosterdaddy.com', 'Discord Community', 'discord'),
]

# Kept for the sitemap page.
MENU = [(cat, badge, [(cat, items)]) for cat, _, badge, items in PRODUCTS] + [
    ('Company', '', [('Company', [(u, t, '', i, '') for u, t, i in COMPANY])]),
    ('Support', '', [('Support', [(u, t, '', i, '') for u, t, i in SUPPORT])]),
]


def head(title, desc=''):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#F5F6F8" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0B1117" media="(prefers-color-scheme: dark)">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="/assets/img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400..700;1,9..40,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/site.css?v={V}">
<link rel="stylesheet" href="/assets/css/v2.css?v={V}">
<script>try{{var d=document.documentElement,c=localStorage.getItem('hd-cur'),t=localStorage.getItem('hd-theme');d.dataset.cur=c||'INR';d.dataset.theme=t||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')}}catch(e){{}}</script>
</head>
'''


def promo_bar():
    # One thin line above the nav (Hostinger pattern): HosterDaddy's own offer copy on the left, sales contact on the right.
    return (f'<div class="promo"><div class="wrap promo__in"><a class="promo__offer" href="/offers/">{ic("tag", "ic ic--s")}<span><b>Upto 50% Off on all</b>'
            f'<span class="hide-s"> · Free Domain with Pro &amp; Pro+ plans</span></span><span class="promo__go">{ic("arrow", "ic ic--s")}</span></a>'
            f'<span class="promo__c"><a href="tel:{SALES_TEL}">{ic("phone", "ic ic--s")}<span>Sales <b>+91 94296 91094</b></span></a>'
            f'<a class="hide-s" href="mailto:{EMAIL}">{ic("mail", "ic ic--s")}<span>{EMAIL}</span></a></span></div></div>')


def utility_bar():
    opts = ''.join(f'<option value="{c}">{s} {c}</option>' for c, s in
                   [('USD', '$'), ('INR', '₹'), ('EUR', '€'), ('GBP', '£'), ('AUD', '$'), ('CAD', '$')])
    return f'''<div class="ubar"><div class="wrap ubar__in">
<div class="ubar__l"><a href="tel:{SALES_TEL}">{ic('phone')}<span>Sales <b>+91 94296 91094</b></span></a><a class="hide-s" href="mailto:{EMAIL}">{ic('mail')}<span>{EMAIL}</span></a></div>
<div class="ubar__r"><label class="cur"><span class="vh">Currency</span><select data-cur-select aria-label="Currency">{opts}</select>{ic('down','ic ic--s')}</label>
<a href="/control-panels/" title="Control Panels">{ic('gear')}<span class="hide-s">Control Panels</span></a>
<a href="https://discord.hosterdaddy.com" target="_blank" rel="noopener" title="Join us on Discord">{ic('discord')}<span class="hide-s">Discord</span></a>
<button class="thm" type="button" data-theme-toggle aria-label="Switch to dark appearance">{ic('moon', 'ic thm__m')}{ic('sun', 'ic thm__s')}</button></div>
</div></div>'''


def _mm_link(h, t, b, icn, d):
    ext = ' target="_blank" rel="noopener"' if h.startswith('http') and 'hosterdaddy.com/backstage' not in h else ''
    tag = f' <em class="tag{" tag--sale" if "OFF" in b else ""}">{esc(b)}</em>' if b else ''
    return (f'<a class="mm__link" href="{h}"{ext}><span class="mm__ic">{ic(icn)}</span><span class="mm__t"><b>{esc(t)}{tag}</b>'
            + (f'<small>{esc(d)}</small>' if d else '') + '</span></a>')


def nav(active=''):
    rail = ''.join(f'<button class="mm__cat" type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-cat="{i}">{ic(icn)}<span>{esc(cat)}</span>'
                   + (f'<em class="tag tag--sale">{esc(b)}</em>' if b else '') + '</button>' for i, (cat, icn, b, _) in enumerate(PRODUCTS))
    panes = ''.join(f'<div class="mm__pane" data-pane-cat="{i}"{"" if i == 0 else " hidden"}><p class="mm__g">{esc(cat)}</p><div class="mm__grid">'
                    + ''.join(_mm_link(*it) for it in items) + '</div></div>' for i, (cat, _, _, items) in enumerate(PRODUCTS))
    promo = (f'<a class="mm__promo" href="/web-hosting/#plans"><span class="tag tag--sale">ON SALE</span><b>Upto 50% Off on all</b>'
             f'<small>Buy now and renew at the discounted price!</small><span class="btn btn--s">View Plans</span></a>')
    products = f'<div class="mm mm--wide"><div class="mm__in mm__in--rail"><div class="mm__rail" role="tablist" aria-label="Product categories">{rail}</div><div class="mm__panes">{panes}</div>{promo}</div></div>'
    simple = lambda items: '<div class="mm"><div class="mm__in mm__in--list"><div class="mm__grid">' + ''.join(_mm_link(u, t, '', i, '') for u, t, i in items) + '</div></div></div>'
    drop = lambda label, body, badge='': (f'<li class="nav__item"><button class="nav__btn" aria-expanded="false">{label}'
                                          + (f'<em class="tag tag--sale">{badge}</em>' if badge else '') + f'{ic("down", "ic ic--s")}</button>{body}</li>')
    link = lambda label, url, badge='': (f'<li class="nav__item"><a class="nav__btn" href="{url}">{label}'
                                         + (f'<em class="tag tag--sale">{badge}</em>' if badge else '') + '</a></li>')
    opts = ''.join(f'<option value="{c}">{sy} {c}</option>' for c, sy in [('INR', '₹'), ('USD', '$'), ('EUR', '€'), ('GBP', '£'), ('AUD', 'A$'), ('CAD', 'C$')])
    mcur = (f'<li class="nav__mcur"><label class="cur"><span>Currency</span><select data-cur-select aria-label="Currency">{opts}</select>'
            f'{ic("down", "ic ic--s")}</label></li>')
    items = drop('Products', products) + link('Domains', '/domain-names/') + link('Offers', '/offers/', 'ON SALE') + drop('Company', simple(COMPANY)) + drop('Support', simple(SUPPORT)) + mcur
    return f'''<header class="nav" data-nav>
<div class="wrap nav__in">
<a class="nav__logo" href="/" aria-label="HosterDaddy home"><img class="lg-l" src="/assets/img/images/hosterdaddy-logo-2020.svg" alt="HosterDaddy" width="150" height="35"><img class="lg-d" src="/assets/img/images/hosterdaddy-logo-white.svg" alt="" width="150" height="35"></a>
<nav aria-label="Primary"><ul class="nav__list">{items}</ul></nav>
<div class="nav__cta"><label class="cur"><span class="vh">Currency</span><select data-cur-select aria-label="Currency">{opts}</select>{ic('down','ic ic--s')}</label>
<button class="thm" type="button" data-theme-toggle aria-label="Switch to dark appearance">{ic('moon', 'ic thm__m')}{ic('sun', 'ic thm__s')}</button>
<a class="btn btn--s nav__login" href="{CLIENT}">{ic('user')}<span>Login</span></a>
<button class="nav__burger" aria-label="Menu" aria-expanded="false" data-burger>{ic('menu')}</button></div>
</div>
</header>'''


FOOT = [
    ('Services', [('/web-hosting/', 'Shared Hosting AntiDDOS'), ('/reseller-hosting/', 'Reseller Hosting AntiDDOS'),
                  ('/application-hosting/', 'Application Hosting'), ('/teamspeak-servers/', 'Teamspeak 3 Servers'),
                  ('/games/minecraft/', 'Minecraft Servers'), ('/vpn/', 'VPNs')]),
    ('Virtual Servers', [('/linux-vps/', 'Linux VPS (KVM)'), ('/windows-vps/', 'Windows VPS (KVM)'),
                         ('/dedicated-servers/', 'Dedicated Servers')]),
    ('Development', [('https://www.orderseas.com', 'Get Web Design!')]),
    ('Company', [(CLIENT, 'Client Area'), ('/control-panels/', 'Control Panels'), ('/company/about-us.php', 'About Us'),
                 ('/company/contact.php', 'Contact Us'), ('/company/privacy-policy.php', 'Privacy Policy'),
                 ('/company/refund-policy.php', 'Refund Policy'), ('/company/tos.php', 'Terms of Service'),
                 ('/company/careers.php', 'Careers'), ('/company/events.php', 'Events'), ('/offers/', 'Promotional Offers'),
                 ('/company/datacenter-network.php', 'Data Centers and Network'), (KB, 'Knowledgebase'),
                 ('/company/affiliates.php', 'Affiliate Program')]),
    ('Support', [('/company/contact.php', 'Get In Touch'), (ORIG + '/backstage/submitticket.php?step=2&deptid=3', 'Submit a Ticket'),
                 ('https://www.youtube.com/hosterdaddy/', 'Video Tutorials'), (CHAT, 'Live Chat Support'),
                 ('/ip/', 'IP Address Lookup'), (ORIG + '/backstage/index.php?m=whoislookup', 'Domain Whois Lookup'),
                 ('https://speedtest.hosterdaddy.com', 'Test Your Speed'), ('https://status.hosterdaddy.com', 'Check Service Status'),
                 ('https://lg.hosterdaddy.com', 'Looking Glass'), (ORIG + '/backstage/submitticket.php?step=2&deptid=4', 'Report An Abuse')]),
    ('Domains / SSL', [('/domain-names/', 'Buy a Domain'), (ORIG + '/backstage/cart.php?gid=renewals', 'Renew Your Domain'),
                       (ORIG + '/backstage/cart.php?a=add&domain=transfer', 'Transfer Your Domain'), ('/ssl/', 'SSL Certificates')]),
]


def footer():
    cols = ''.join(
        f'<div class="ft__col"><p class="ft__h">{esc(h)}</p><ul>' + ''.join(f'<li><a href="{u}">{esc(t)}</a></li>' for u, t in links) + '</ul></div>'
        for h, links in FOOT)
    return f'''<section class="disc"><div class="wrap disc__in">
<details><summary>Product disclaimer</summary>
<p>HosterDaddy often offers discount and special offers to customers on web hosting plans. These are limited period offers and its valid for first term only. The discounted price will not be applicable on renewals. After completing the initial term the web hosting plans will automatically renew at regular rate.</p>
<p>If Discount coupon is for recurring then discount will be applicable on the renewals as well for the lifetime.</p><p><b>No Hidden Charges.</b></p></details>
</div></section>
<footer class="ft">
<div class="wrap">
<div class="ft__top">
<div class="ft__brand"><img src="/assets/img/images/hosterdaddy-logo-white.svg" alt="HosterDaddy" width="170" height="40">
<p class="ft__need">Need help? We're always here for you.</p>
<div class="ft__contact"><a class="btn btn--light btn--s" href="{CHAT}">{ic('chat')}Online Chat</a><a class="ft__tel" href="tel:{SALES_TEL2}">Sales : +91 97160 77 160</a><a class="ft__tel" href="mailto:{EMAIL}">{EMAIL}</a></div>
<form class="ft__sub" onsubmit="event.preventDefault();this.querySelector('button').textContent='Subscribed';"><label class="vh" for="subm">Email</label><input id="subm" type="email" required placeholder="Subscribe for new offers"><button class="btn btn--s" type="submit">Subscribe</button></form>
</div>
<div class="ft__cols">{cols}</div>
</div>
<div class="ft__trust">
<div><p class="ft__h">Certified Partnership</p><div class="ft__logos"><span class="ft__tile ft__tile--dark"><img src="/assets/img/images/footer/cloudflare.png" alt="Cloudflare Certified Partner" height="60"></span><span class="ft__tile"><img src="/assets/img/images/footer/cpanelpartner.svg" alt="cPanel Certified Partner" height="60"></span></div></div>
<div><p class="ft__h">Verified by</p><div class="ft__logos"><a href="https://secure.trust-provider.com/ttb_searcher/trustlogo?v_querytype=W&v_shortname=SECEV&v_search=https://www.hosterdaddy.com/&x=6&y=5" target="_blank" rel="noopener" class="ft__tile"><img src="/assets/img/images/footer/sectigo-secure.png" alt="Sectigo Seal" height="60"></a><a href="https://saq.panaceainfosec.com/index.php?certid=CERT47688A6B4F" target="_blank" rel="noopener" class="ft__tile"><img src="/assets/img/images/footer/pci-dss-compliant.png" alt="PCI DSS Seal" height="60"></a></div></div>
<div class="ft__pay"><p class="ft__h">Payment Methods</p><div class="ft__payimg"><img src="/assets/img/images/footer/payment-methods.png" alt="Payment Methods: Visa, Mastercard, UPI, Perfect Money, PayPal and cryptocurrencies" width="2302" height="338" loading="lazy"></div></div>
</div>
<div class="ft__bot">
<p>HosterDaddy Pvt. Ltd. © 2014-2026 · HosterDaddy is a Registered Trademark. · CIN: U72900DL2016PTC300045 · All Rights Reserved.<br>HosterDaddy Private Limited, A-340/1 Badarpur, New Delhi, India</p>
<div class="ft__social"><a href="/site-map/">Sitemap</a><a href="/company/privacy-policy.php">Privacy Policy</a><a href="/company/refund-policy.php">Refund Policy</a><a href="/company/tos.php">Terms of Service</a>
<a href="https://www.facebook.com/hosterdaddy/" aria-label="Facebook">Facebook</a><a href="https://twitter.com/hosterdaddy/" aria-label="Twitter">Twitter</a><a href="https://www.linkedin.com/company/hosterdaddy/">LinkedIn</a><a href="https://www.instagram.com/hosterdaddyindia/">Instagram</a><a href="https://www.youtube.com/hosterdaddy/">YouTube</a></div>
</div>
</div>
</footer>
<a class="wa" href="https://api.whatsapp.com/send?phone=919716077160&text=Hi,%20I'm%20Interested%20in%20your%20hosting%20services!" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp">{ic('whatsapp')}<span><b>Need Help?</b> Chat with us on WhatsApp</span></a>'''


_CO = None


def _to_checkout(html):
    """Plan buttons go to the one-page checkout mock-up for every product it covers (others keep the real cart)."""
    import re
    global _CO
    if _CO is None:
        from pages_checkout import build_data
        _CO = set(build_data()['products'])

    def sub(m):
        pid, rest = m.group(1), m.group(2)
        if pid not in _CO:
            return m.group(0)
        cyc = re.search(r'billingcycle=(\w+)', rest)
        return '/checkout/?pid=' + pid + ('&amp;billingcycle=' + cyc.group(1) if cyc else '')
    return re.sub(r'https://www\.hosterdaddy\.com/backstage/cart\.php\?a=add&amp;pid=(\d+)([^"\']*)', sub, html)


def page(title, desc, body, active=''):
    import re
    from components import enhance
    body = enhance(body)
    html = (head(title, desc) + '<body>\n<a class="skip" href="#main">Skip to content</a>\n' + promo_bar() + nav(active)
            + '\n<main id="main">\n' + body + '\n</main>\n' + footer() + '\n<script src="/assets/js/site.js?v=' + V + '" defer></script>\n</body>\n</html>\n')
    html = re.sub(r'href="(/(?:company|offers)/[\w-]+)\.php"', r'href="\1/"', html)
    html = _to_checkout(html)
    # vercel.json opens the checkout at '/', so links to the home page name the file
    html = html.replace('href="/"', 'href="/index.html"')
    return html.replace('currency=1&', 'currency=3&').replace('currency=1"', 'currency=3"').replace('currency=1\'', 'currency=3\'')
