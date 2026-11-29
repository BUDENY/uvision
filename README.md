# UVISION — landing page (GitHub Pages)

Static page for ads (Google Ads, Meta, TikTok) and other platforms: business identity, services, store, hours, contact, privacy policy and legal notice. No form, no cookies, no trackers.

- Edit facts and texts in `build.py`, then run `python3 build.py` (it regenerates the HTML pages, sitemap, robots.txt and manifest). Styles are in `assets/styles.css`.
- Social profiles: add confirmed URLs to `FACTS["social"]` in `build.py`; they appear in the header strip, store section, footer and the business data (`sameAs`).
- Facts come from the Google Business Profile (read 2026-11-15) and owner confirmations; do not add prices, delivery, stock or medical claims that are not confirmed.
- If you later add an ads pixel or analytics, update the privacy policy first and add a consent banner.
- URL: https://budeny.github.io/uvision/ (if the repository or domain changes, update canonical, og:url, JSON-LD, robots.txt, sitemap.xml and the /uvision/ paths in 404.html).
