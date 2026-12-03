# voir.ma — voir by UVISION (static site)

Static, multi-page site for UVISION, centre optique à Meknès: SEO landing pages, ads landing page,
business identity, store, hours, WhatsApp, privacy policy and legal notice. No form, no cookies, no trackers.

## Edit and build
- Facts and texts: `build.py` (pages, FAQ, hours, social links). Interactive parts: `interactive.py`,
  `assets/app.js`. Styles: `assets/styles.css`.
- Build: `python3 build.py` (canonical address https://voir.ma/). To preview the build at another
  address: `SITE_URL=https://example.github.io/uvision/ python3 build.py` (no CNAME is written for *.github.io).
- Only verified facts (Google Business Profile, owner confirmations). No prices, stock, delivery or
  medical claims that are not confirmed. Adding analytics or an ads pixel requires a privacy-policy
  update and a consent banner first.

## Addresses (kept identical in the future WordPress site)
/  ·  /lunettes-de-vue/  ·  /lunettes-de-soleil/  ·  /lunettes-enfant/  ·  /lentilles-de-contact/  ·
/examen-de-vue/  ·  /notre-boutique/  ·  /faq/  ·  /mentions-legales/  ·  /politique-de-confidentialite/
Old addresses `/mentions-legales.html` and `/politique-de-confidentialite.html` forward to the new ones.

## Domain
voir.ma (registrar Nindo Host) → GitHub Pages. DNS records: see the project docs (docs/url-map.md).

## Search engines
After each Pages build, `.github/workflows/indexnow.yml` waits until voir.ma serves the new sitemap, then
sends the pages whose `lastmod.json` entry changed to IndexNow (Bing, Yandex…; key file
`65891b2678b1de5cb8c4b6204f6e4400.txt`, keep it). Manual: Actions → IndexNow → Run workflow (or
`python3 .github/indexnow.py --all`).
