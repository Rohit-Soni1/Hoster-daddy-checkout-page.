# HosterDaddy — website redesign (preview)

A redesign of [hosterdaddy.com](https://www.hosterdaddy.com) with a new UI and **the same content**: every plan,
price (in all six currencies, ₹ INR by default), feature, award, rating, partner and data-center location comes from the live site.

- Light and dark mode (follows the device, with a switch in the nav)
- Layout patterns studied from hostinger.com (see [HOSTINGER-PATTERNS.md](HOSTINGER-PATTERNS.md))
- HosterDaddy's own colour palette, DM Sans type
- One-page checkout mock-up at `/checkout/`: plan buttons open it, and it hands the buyer's plan, billing cycle and options to the real HosterDaddy cart
- Login links go to the real HosterDaddy client area

> This is a design preview for the brand owner. Pages carry `noindex` so search engines do not list it beside the live site.

## Deploy on Vercel

Import this repository in Vercel. `vercel.json` already sets everything:

- Framework preset: **Other**
- Build command: *(none)*
- Output directory: **`site`**

The main link opens the checkout (`redirects` in `vercel.json`); the home page is at `/index.html`.

Then add a subdomain under **Project → Settings → Domains**.

## Run locally

```bash
python3 -m http.server 4610 --directory site
```

Open http://localhost:4610

## Rebuild the pages

The HTML in `site/` is generated from the extracted data in `data/` by the Python scripts in `build/` (standard library only):

```bash
python3 build/build.py
```

| Folder | What it holds |
|---|---|
| `site/` | The finished website (HTML, CSS, JS, images) — this is what Vercel serves |
| `build/` | Page generators: layout, components, one module per page group |
| `data/` | Text, prices and tables extracted from hosterdaddy.com; `data/cart/` holds each product's real cart options and exact cycle totals (refresh with `build/scrape_cart.py` and `build/scrape_totals.py`) |
