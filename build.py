#!/usr/bin/env python3
"""Build voir.ma — the UVISION site (static, multi-page).

Edit FACTS and the page texts below, then run:  python3 build.py
Only verified facts belong here (Google Business Profile + owner confirmations).

URLs deliberately match the WordPress site (wp-content/themes/uvision), so moving
to WordPress later keeps every address: /lunettes-de-vue/, /faq/, /mentions-legales/…
All internal links and assets are relative, so the site works at any address.
"""
import json
import os
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote

import interactive as ix

ROOT = Path(__file__).parent
SITE = os.environ.get("SITE_URL", "https://voir.ma/")  # canonical address
ABS = os.environ.get("ABS_PATH", "/")  # absolute path prefix, used by 404.html only
TODAY = date.today().isoformat()
# GA4 measurement ID (G-XXXXXXX). Empty = no tracking script, and the privacy page says so.
GA_ID = ""
NB = " "
BRAND = "voir.ma"
BRAND_LONG = "voir.ma by UVISION"

FACTS = {
    "name": "Centre Optique Uvision",
    "brand": "UVISION",
    "street": "58 Magasin, 1 Lot Ennaim II",
    "city": "Meknès",
    "postcode": "50050",
    "region": "Fès-Meknès",
    "country": "MA",
    "lat": 33.8804816,
    "lng": -5.577022,
    "phone_e164": "+212600380668",
    "phone_display": "06 00 38 06 68",
    "whatsapp": "212600380668",
    "maps": "https://www.google.com/maps/place/Centre+Optique+Uvision/@33.8804816,-5.577022,17z/data=!4m6!3m5!1s0xda05b01f4fa4cc5:0xd4fa573be210f1c9!8m2!3d33.8804816!4d-5.577022!16s%2Fg%2F11y5f7rg8_",
    # Social profiles confirmed by the owner. Add Facebook, TikTok… here once confirmed.
    "social": [
        ("Instagram", "https://www.instagram.com/centre.optique.uvision/", "@centre.optique.uvision", "instagram"),
    ],
    # Owner-supplied profiles: schema sameAs only (no icon in the footer yet).
    "same_as": [
        "https://www.facebook.com/profile.php?id=61560535783985",
        "https://www.tiktok.com/@uvisionlunette",
        "https://www.threads.com/@centre.optique.uvision",
        "https://www.pinterest.com/CentreOptiqueUvision/",
    ],
    "hours": [
        ("Lundi", "Monday", [("10:00", "13:30"), ("15:30", "20:30")]),
        ("Mardi", "Tuesday", [("10:00", "13:30"), ("15:30", "20:30")]),
        ("Mercredi", "Wednesday", [("10:00", "13:30"), ("15:30", "20:30")]),
        ("Jeudi", "Thursday", [("10:00", "13:30"), ("15:30", "20:30")]),
        ("Vendredi", "Friday", [("10:00", "13:30"), ("15:30", "20:30")]),
        ("Samedi", "Saturday", [("10:00", "14:00")]),
        ("Dimanche", "Sunday", []),
    ],
}

ICONS = {
    "eye": "<path d='M2.5 12s3.5-6 9.5-6 9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6z'/><circle cx='12' cy='12' r='3'/>",
    "glasses": "<circle cx='6.5' cy='14' r='3.75'/><circle cx='17.5' cy='14' r='3.75'/><path d='M10.25 14h3.5M2.75 13.5 4 8M21.25 13.5 20 8'/>",
    "sun": "<circle cx='12' cy='12' r='4'/><path d='M12 2.5v2M12 19.5v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2.5 12h2M19.5 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4'/>",
    "child": "<circle cx='12' cy='12' r='9'/><path d='M8.5 14.5c1 1.3 2.2 2 3.5 2s2.5-.7 3.5-2M9 9.75h.01M15 9.75h.01'/>",
    "lens": "<path d='M2.5 12s3.5-6 9.5-6 9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6z'/><circle cx='12' cy='12' r='3'/>",
    "tool": "<path d='M14.7 6.3a4 4 0 0 0-5.3 5.3L3.5 17.5l3 3 5.9-5.9a4 4 0 0 0 5.3-5.3l-2.4 2.4-2.3-.7-.7-2.3z'/>",
    "chat": "<path d='M4 5h16v10H9.5L5 19v-4H4z'/><path d='M8 9.5h8M8 12h5'/>",
    "pin": "<path d='M12 21s-7-6.1-7-11a7 7 0 0 1 14 0c0 4.9-7 11-7 11z'/><circle cx='12' cy='10' r='2.5'/>",
    "phone": "<path d='M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z'/>",
    "calendar": "<rect x='3.5' y='5' width='17' height='15.5' rx='1.5'/><path d='M3.5 10h17M8 3v4M16 3v4'/>",
    "star": "<path d='m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z'/>",
    "instagram": "<rect x='3.5' y='3.5' width='17' height='17' rx='4.5'/><circle cx='12' cy='12' r='3.75'/><path d='M17 7h.01'/>",
    "check": "<path d='m5 12.5 4.5 4.5L19 7.5'/>",
    "arrow": "<path d='M5 12h14M13 6l6 6-6 6'/>",
}


def icon(name):
    return f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICONS[name].replace(chr(39), chr(34))}</svg>'


def badge(name):
    return f'<span class="badge">{icon(name)}</span>'


def fr(text):
    """French typography: non-breaking space before ? ! : ; »."""
    return re.sub(r" ([?!:;»])", NB + r"\1", text)


def track_tag(r):
    return f'<script src="{r}assets/track.js" data-ga="{GA_ID}" defer></script>' if GA_ID else ""


def wa(message):
    return f"https://wa.me/{FACTS['whatsapp']}?text={quote(message)}"


TEL = f"tel:{FACTS['phone_e164']}"
ADDRESS = f"{FACTS['street']}, {FACTS['city']} {FACTS['postcode']}"
INSTAGRAM = FACTS["social"][0]

# ---------------------------------------------------------------- site map
# slug => (menu label, page title, meta description)
PAGES = {
    "": ("Accueil", "Opticien à Meknès — voir.ma by UVISION : lunettes de vue et contrôle de la vue gratuit",
         "voir.ma by UVISION, centre optique à Meknès : lunettes de vue et de soleil, montures enfants, lentilles et contrôle de la vue gratuit. Écrivez-nous sur WhatsApp."),
    "lunettes-de-vue/": ("Lunettes de vue", "Lunettes de vue à Meknès — voir.ma by UVISION",
                         "Lunettes de vue à Meknès : venez avec votre ordonnance, UVISION vous aide à choisir monture et verres selon votre usage et votre budget."),
    "lunettes-de-soleil/": ("Lunettes de soleil", "Lunettes de soleil à Meknès — voir.ma by UVISION",
                            "Lunettes de soleil à essayer au magasin UVISION à Meknès, avec un conseil selon votre usage : quotidien, conduite, vacances."),
    "lunettes-enfant/": ("Enfants", "Lunettes pour enfants à Meknès — voir.ma by UVISION",
                         "Lunettes pour enfants à Meknès : des montures à la taille de votre enfant, essayées et ajustées au magasin UVISION."),
    "lentilles-de-contact/": ("Lentilles", "Lentilles de contact à Meknès — voir.ma by UVISION",
                              "Lentilles de contact chez UVISION à Meknès : apportez votre ordonnance et demandez la disponibilité de votre référence."),
    "examen-de-vue/": ("Contrôle de la vue", "Examen de vue à Meknès : contrôle gratuit — voir.ma by UVISION",
                       "Contrôle de la vue gratuit au magasin UVISION à Meknès : pour qui, comment ça se passe, et ce qu’il ne remplace pas."),
    "notre-boutique/": ("Le magasin", "Opticien à Meknès : la boutique UVISION, adresse et horaires",
                        "La boutique UVISION à Meknès : adresse, horaires, itinéraire, photos du magasin, WhatsApp et téléphone."),
    "faq/": ("Questions", "Questions fréquentes — voir.ma by UVISION, opticien à Meknès",
             "Réponses aux questions fréquentes sur UVISION à Meknès : ordonnance, contrôle de la vue gratuit, rendez-vous, modèles disponibles."),
    "mentions-legales/": ("Mentions légales", "Mentions légales — voir.ma by UVISION",
                          "Mentions légales de voir.ma, site de UVISION, centre optique à Meknès : éditeur, hébergement, activité, contenus."),
    "politique-de-confidentialite/": ("Politique de confidentialité", "Politique de confidentialité — voir.ma by UVISION",
                                      ("Quelles données sont traitées sur voir.ma : aucun formulaire, mesure d’audience Google Analytics seulement avec votre accord." if GA_ID else "Quelles données sont traitées sur voir.ma : aucun formulaire, aucun cookie, aucun traceur publicitaire.")),
}
NAV = ["lunettes-de-vue/", "lunettes-de-soleil/", "lunettes-enfant/", "examen-de-vue/", "notre-boutique/", "faq/"]
# Old addresses (first version of this site) that must keep working.
MOVED = {"mentions-legales.html": "mentions-legales/", "politique-de-confidentialite.html": "politique-de-confidentialite/"}

SERVICES = [
    ("glasses", "Lunettes de vue", "lunettes-de-vue/", "Verres unifocaux ou progressifs, traitement anti-lumière bleue pour les écrans, montures de marque dont Cartier."),
    ("sun", "Lunettes de soleil", "lunettes-de-soleil/", "Des modèles à essayer au magasin, choisis selon votre usage : ville, conduite, vacances."),
    ("child", "Lunettes pour enfants", "lunettes-enfant/", "Des montures à la taille de votre enfant, choisies et ajustées ensemble."),
    ("lens", "Lentilles de contact", "lentilles-de-contact/", "Vente et adaptation sur ordonnance. Écrivez-nous pour savoir si votre référence est disponible."),
    ("eye", "Contrôle de la vue gratuit", "examen-de-vue/", "Par notre optométriste, au magasin, pour vérifier votre correction. Il ne remplace pas une consultation chez l’ophtalmologue."),
    ("tool", "Ajustement et réparation", "notre-boutique/", "Une monture qui glisse ou qui serre ? Nous la réglons. Réparation selon l’état de la monture."),
]

FAQ = [
    ("Où trouver un opticien à Meknès ?", f"UVISION, centre optique, se trouve au {ADDRESS}. Le magasin est ouvert du lundi au samedi ; l’adresse, les horaires et l’itinéraire sont sur la page « Le magasin »."),
    ("Faut-il une ordonnance pour des lunettes de vue ?", "Pour des lunettes de vue ou des lentilles, apportez votre ordonnance au magasin. Pas d’ordonnance récente ? Le contrôle de la vue au magasin est gratuit ; pour un examen médical des yeux, consultez un ophtalmologue."),
    ("Le contrôle de la vue est-il payant ?", "Non, il est gratuit et sans obligation d’achat. Il est réalisé par notre optométriste et ne remplace pas une consultation chez l’ophtalmologue."),
    ("Mes lunettes sont-elles remboursées par l’AMO ou ma mutuelle ?", "Oui, selon votre couverture. Nous préparons au magasin les documents de votre dossier de remboursement (devis, facture, feuille de soins), quel que soit votre organisme : par exemple CNSS (AMO, AMO Tadamoun), CNOPS et ses mutuelles (MGPAP, OMFAM, Mutuelle de la Police, Mutuelle des Douanes), CMIM, ou une assurance santé complémentaire (Wafa Assurance, AXA, RMA, Sanlam, AtlantaSanad, Allianz…). Le montant remboursé dépend de votre organisme : apportez votre ordonnance et votre carte."),
    ("Faut-il prendre rendez-vous ?", "Vous pouvez passer pendant les horaires d’ouverture. Pour être sûr d’être reçu rapidement, écrivez-nous avant sur WhatsApp."),
    ("Comment connaître les modèles disponibles ?", "Les modèles en magasin changent régulièrement : écrivez-nous sur WhatsApp, regardez notre compte Instagram ou passez nous voir."),
    ("Proposez-vous des lunettes pour enfants ?", "Oui. Venez avec votre enfant et son ordonnance : la monture doit être essayée pour vérifier la taille, l’appui sur le nez et la tenue."),
    ("Que faire si ma monture glisse ou me serre ?", "Passez au magasin : nous la réglons. Pour une réparation, nous devons d’abord voir la monture ; selon son état, nous vous disons ce qui est possible."),
    ("Peut-on payer en ligne ?", "Non. Ce site sert à vous informer et à nous contacter ; le choix et la commande se font au magasin ou par WhatsApp, après confirmation du prix et du délai."),
]


# ---------------------------------------------------------------- helpers
def depth(slug):
    return slug.count("/")


def rel(slug):
    """Relative prefix from a page to the site root."""
    return "../" * depth(slug)


def link(slug, here):
    """Relative link from page `here` to page `slug`."""
    target = rel(here) + slug
    return target or "./"


def picture(stem, widths, sizes, alt, here, eager=False, w=0, h=0):
    r = rel(here)
    webp = ", ".join(f"{r}assets/img/{stem}-{x}.webp {x}w" for x in widths)
    jpg = ", ".join(f"{r}assets/img/{stem}-{x}.jpg {x}w" for x in widths)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (
        f'<picture><source type="image/webp" srcset="{webp}" sizes="{sizes}">'
        f'<img src="{r}assets/img/{stem}-{widths[-1]}.jpg" srcset="{jpg}" sizes="{sizes}" width="{w}" height="{h}" {load} decoding="async" alt="{alt}"></picture>'
    )


def voir_svg(cls="brand__voir"):
    """voir.ma line logo, inlined so it can draw itself in. Source: assets/img/voir-logo.svg."""
    src = (ROOT / "assets/img/voir-logo.svg").read_text()
    inner = src[src.index(">") + 1 : src.rindex("</svg>")].replace("\n", "")
    return f'<svg class="{cls}" viewBox="0 0 472 120" width="472" height="120" aria-hidden="true" focusable="false">{inner}</svg>'


def brand(here, prefix=None, intro=False):
    r = rel(here) if prefix is None else prefix
    home = link("", here) if prefix is None else prefix
    cls = "brand brand--intro" if intro else "brand"
    return (
        f'<a class="{cls}" href="{home}" aria-label="voir.ma by UVISION, centre optique — accueil">{voir_svg()}'
        f'<span class="brand__by" aria-hidden="true">by <img src="{r}assets/img/uvision-mark.svg" width="6741" height="1620" alt=""></span></a>'
    )


def eye_chart(lines=("V", "O I", "R . M", "A B Y", "U V I S", "I O N")):
    rows = "".join(f"<span>{line}</span>" for line in lines)
    return f'<div class="chart" aria-hidden="true">{rows}</div>'


def hours_rows():
    rows = []
    for fr_day, _en, ranges in FACTS["hours"]:
        value = " · ".join(f"{a}–{b}" for a, b in ranges) if ranges else "Fermé"
        rows.append(f'<tr><th scope="row">{fr_day}</th><td>{value}</td></tr>')
    return "".join(rows)


def social_links(cls="footer-social"):
    items = "".join(
        f'<li><a href="{url}" rel="noopener me">{icon(ic)}<span>{label} <span class="note-inline">{handle}</span></span></a></li>'
        for label, url, handle, ic in FACTS["social"]
    )
    google = f'<li><a href="{FACTS["maps"]}" rel="noopener">{icon("star")}<span>Google <span class="note-inline">avis et itinéraire</span></span></a></li>'
    return f'<ul class="{cls}">{items}{google}</ul>'


def checklist(items):
    return '<ul class="checklist">' + "".join(f"<li>{icon('check')}<span>{fr(i)}</span></li>" for i in items) + "</ul>"


def cta_band(title, text, message, here):
    return f"""
<section class="cta" aria-label="Nous contacter"><div class="wrap"><div class="cta__card">
<h2>{fr(title)}</h2>
<p>{fr(text)}</p>
<div class="btns">
<a class="btn btn--wa" href="{wa(message)}" rel="noopener">{icon('chat')}Écrire sur WhatsApp</a>
<a class="btn btn--light" href="{TEL}">{icon('phone')}Appeler le {FACTS['phone_display'].replace(' ', NB)}</a>
</div>
<p class="note">{fr("Un message n’est pas un rendez-vous confirmé : nous vous répondons pendant les horaires d’ouverture.")}</p>
</div></div></section>"""


def related(here, slugs):
    cards = "".join(
        f'<li><a href="{link(s, here)}"><span>{PAGES[s][0]}</span>{icon("arrow")}</a></li>' for s in slugs
    )
    return f'<nav class="related wrap" aria-label="Voir aussi"><h2>Voir aussi</h2><ul>{cards}</ul></nav>'


# ---------------------------------------------------------------- structured data
def business():
    spec = []
    for _fr, en, ranges in FACTS["hours"]:
        for opens, closes in ranges:
            spec.append({"@type": "OpeningHoursSpecification", "dayOfWeek": en, "opens": opens, "closes": closes})
    return {
        "@type": "Optician",
        "@id": SITE + "#magasin",
        "name": FACTS["name"],
        "alternateName": [BRAND, BRAND_LONG, FACTS["brand"]],
        "description": "Opticien indépendant à Meknès : lunettes de vue, lunettes de soleil, montures enfants, lentilles de contact, contrôle de la vue gratuit, ajustement et réparation de montures.",
        "url": SITE,
        "logo": SITE + "assets/img/uvision-logo-1200.png",
        "image": [SITE + "assets/img/magasin-facade-1080.jpg", SITE + "assets/img/magasin-interieur-1024.jpg"],
        "telephone": FACTS["phone_e164"],
        "address": {"@type": "PostalAddress", "streetAddress": FACTS["street"], "addressLocality": FACTS["city"], "addressRegion": FACTS["region"], "postalCode": FACTS["postcode"], "addressCountry": FACTS["country"]},
        "geo": {"@type": "GeoCoordinates", "latitude": FACTS["lat"], "longitude": FACTS["lng"]},
        "hasMap": FACTS["maps"],
        "areaServed": {"@type": "City", "name": "Meknès"},
        "openingHoursSpecification": spec,
        "sameAs": [url for _l, url, _h, _i in FACTS["social"]] + FACTS["same_as"] + [FACTS["maps"]],
        "knowsLanguage": ["fr", "ar"],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Services de l’opticien",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "description": t, "url": SITE + s}} for _i, n, s, t in SERVICES],
        },
    }


def graph(slug, extra=None):
    title, desc = PAGES[slug][1], PAGES[slug][2]
    nodes = [
        {"@type": "WebSite", "@id": SITE + "#site", "url": SITE, "name": BRAND_LONG, "alternateName": BRAND, "inLanguage": "fr-MA", "publisher": {"@id": SITE + "#magasin"}},
        {"@type": "WebPage", "@id": SITE + slug + "#page", "url": SITE + slug, "name": title, "description": desc, "inLanguage": "fr-MA",
         "isPartOf": {"@id": SITE + "#site"}, "about": {"@id": SITE + "#magasin"}, "dateModified": TODAY},
    ]
    if slug == "":
        nodes.insert(0, business())
        nodes[-1]["primaryImageOfPage"] = SITE + "assets/img/magasin-interieur-1024.jpg"
    else:
        nodes.append({"@type": "BreadcrumbList", "@id": SITE + slug + "#ariane", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": PAGES[slug][0], "item": SITE + slug},
        ]})
        nodes[1]["breadcrumb"] = {"@id": SITE + slug + "#ariane"}
    nodes += extra or []
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": nodes}, ensure_ascii=False) + "</script>"


def faq_graph(slug, items):
    return {"@type": "FAQPage", "@id": SITE + slug + "#questions", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def service_graph(slug, name, text):
    return {"@type": "Service", "@id": SITE + slug + "#service", "name": name, "description": text, "url": SITE + slug,
            "provider": {"@id": SITE + "#magasin"}, "areaServed": {"@type": "City", "name": "Meknès"}}


# ---------------------------------------------------------------- page shell
def head(slug, robots="index, follow, max-image-preview:large", extra="", title=None, desc=None, canonical=True):
    r = rel(slug)
    title = title or PAGES[slug][1]
    desc = desc or PAGES[slug][2]
    can = f'<link rel="canonical" href="{SITE}{slug}">' if canonical else ""
    return f"""<!doctype html>
<html lang="fr-MA" data-wa="{FACTS['whatsapp']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
{can}
<meta name="theme-color" content="#CC0000">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_MA">
<meta property="og:site_name" content="{BRAND_LONG}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}{slug}">
<meta property="og:image" content="{SITE}assets/img/partage-1200x630.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="La façade du magasin UVISION à Meknès, avec son enseigne rouge">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{r}assets/img/voir-icon.svg" type="image/svg+xml">
<link rel="icon" href="{r}assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{r}assets/img/apple-touch-icon.png">
<link rel="manifest" href="{r}site.webmanifest">
<link rel="preload" href="{r}assets/fonts/manrope-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{r}assets/fonts/fraunces-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
{extra}<link rel="stylesheet" href="{r}assets/styles.css">
<script src="{r}assets/app.js" defer></script>
{track_tag(r)}
</head>
<body>
<a class="skip" href="#contenu">Aller au contenu</a>
"""


def chrome_top(slug):
    nav = "".join(
        f'<a href="{link(s, slug)}"{" aria-current=" + chr(34) + "page" + chr(34) if s == slug else ""}>{PAGES[s][0]}</a>' for s in NAV
    )
    return f"""<aside class="strip" aria-label="Infos pratiques"><div class="wrap">
<a href="{link('examen-de-vue/', slug)}">Contrôle de la vue gratuit au magasin</a>
<span class="strip__links"><a href="{TEL}">{FACTS['phone_display']}</a><a href="{INSTAGRAM[1]}" rel="noopener">Instagram</a></span>
</div></aside>
<header class="header"><div class="wrap">
<span class="header__side" aria-hidden="true"></span>
{brand(slug, intro=(slug == ''))}
<a class="btn btn--wa btn--small" href="{wa('Bonjour UVISION, je souhaite un conseil.')}" rel="noopener">WhatsApp</a>
</div>
<nav class="nav-mobile" aria-label="Navigation principale"><div class="wrap">{nav}</div></nav>
</header>
"""


def chrome_bottom(slug, phonebar=True):
    pages = "".join(f'<li><a href="{link(s, slug)}">{PAGES[s][0]}</a></li>' for s in NAV)
    bar = f"""<nav class="phonebar" aria-label="Contact rapide">
<a class="btn btn--wa" href="{wa('Bonjour UVISION, je souhaite un conseil.')}" rel="noopener">WhatsApp</a>
<a class="btn btn--line" href="{TEL}">Appeler</a>
</nav>""" if phonebar else ""
    return f"""<footer class="footer"><div class="wrap">
<div>
<p class="footer__brand"><img src="{rel(slug)}assets/img/voir-logo-white.svg" width="472" height="120" alt="voir.ma"><span>by <img src="{rel(slug)}assets/img/uvision-mark-white.svg" width="6741" height="1620" alt="UVISION"></span></p>
<p>{FACTS['name']}<br>{ADDRESS}<br><a href="{TEL}">{FACTS['phone_display']}</a></p>
<p>{fr("UVISION est un magasin d’optique. Le contrôle de la vue proposé au magasin ne remplace pas une consultation médicale chez l’ophtalmologue.")}</p>
</div>
<div><h2>Rubriques</h2><ul>{pages}</ul></div>
<div><h2>Suivez-nous</h2>{social_links()}</div>
<div><h2>Informations</h2><ul>
<li><a href="{link('mentions-legales/', slug)}">Mentions légales</a></li>
<li><a href="{link('politique-de-confidentialite/', slug)}">Politique de confidentialité</a></li>
</ul></div>
<p class="note copyright">© {date.today().year} voir.ma by UVISION, Meknès.</p>
</div></footer>
<dialog class="zoom-dialog" data-zoom-dialog aria-label="Photo du magasin"><form method="dialog"><button class="btn btn--small zoom-dialog__close" type="submit">Fermer</button></form><div data-zoom-slot></div></dialog>
{bar}
</body>
</html>
"""


def crumbs(slug):
    return f'<nav class="crumbs" aria-label="Fil d’Ariane"><ol><li><a href="{link("", slug)}">Accueil</a></li><li aria-current="page">{PAGES[slug][0]}</li></ol></nav>'


def page_hero(slug, pill, h1, lead, message, art):
    return f"""
<section class="hero hero--page" aria-labelledby="titre"><div class="wrap"><div class="hero__card">
<div>
{crumbs(slug)}
<span class="pill">{pill}</span>
<h1 id="titre">{fr(h1)}</h1>
<p class="lead">{fr(lead)}</p>
<div class="btns">
<a class="btn btn--wa" href="{wa(message)}" rel="noopener">{icon('chat')}Écrire sur WhatsApp</a>
<a class="btn btn--line" href="{TEL}">{icon('phone')}Appeler</a>
</div>
</div>
<div class="hero__art">{art}</div>
</div></div></section>"""


def write(slug, html):
    target = ROOT / (slug + "index.html" if slug.endswith("/") or slug == "" else slug)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html)


# ---------------------------------------------------------------- home
def build_home():
    s = ""
    tiles = "".join(
        f'<li><a class="tile" href="{link(href, s)}">{badge(i)}<h3>{t}</h3><p>{fr(p)}</p><span class="tile__more">En savoir plus {icon("arrow")}</span></a></li>'
        for i, t, href, p in SERVICES
    )
    faq_teaser = "".join(f"<details><summary>{fr(q)}</summary><p>{fr(a)}</p></details>" for q, a in FAQ[:3])
    preload = (
        '<link rel="preload" as="image" type="image/webp" '
        'imagesrcset="assets/img/magasin-interieur-640.webp 640w, assets/img/magasin-interieur-1024.webp 1024w" '
        'imagesizes="(min-width: 60rem) 34rem, 100vw" fetchpriority="high">\n' + graph(s) + "\n"
    )
    html = head(s, extra=preload) + chrome_top(s) + f"""
<main id="contenu">
<section class="hero" aria-labelledby="titre"><div class="wrap"><div class="hero__card">
<div>
<span class="pill">Bien voir, c’est mieux vivre</span>
<h1 id="titre">Votre opticien à Meknès, des lunettes choisies avec vous</h1>
<p class="lead">{fr("UVISION est un centre optique indépendant à Lot Ennaim II, Meknès. Notre optométriste contrôle votre vue gratuitement, puis nous choisissons avec vous vos lunettes de vue ou de soleil, selon votre usage, votre confort et votre budget.")}</p>
<div class="btns">
<a class="btn btn--wa" href="{wa('Bonjour UVISION, je souhaite un conseil pour choisir mes lunettes.')}" rel="noopener">{icon('chat')}Écrire sur WhatsApp</a>
<a class="btn btn--line" href="{TEL}">{icon('phone')}Appeler le {FACTS['phone_display'].replace(' ', NB)}</a>
</div>
<p class="note">{fr("Un message n’est pas un rendez-vous confirmé : nous vous répondons pendant les horaires d’ouverture.")}</p>
<p class="note" lang="ar" dir="rtl">كتب لينا فالواتساب ولا دوز للمحل، فحص النظر بالمجان.</p>
</div>
<div class="hero__photo"><a class="zoom" href="assets/img/magasin-interieur-1024.jpg" data-zoom data-alt="L’intérieur du magasin UVISION à Meknès : murs de montures, comptoir et carrelage">{picture("magasin-interieur", [640, 1024], "(min-width: 60rem) 34rem, 100vw", "L’intérieur du magasin UVISION à Meknès : murs de montures, comptoir et carrelage noir et blanc", s, eager=True, w=1024, h=575)}</a>{ix.hero_glasses()}</div>
</div></div></section>

<section class="facts" aria-label="En bref"><div class="wrap"><ul>
<li>{badge('eye')}<span><strong>Contrôle de la vue gratuit</strong> au magasin</span></li>
<li>{badge('chat')}<span><strong>Dossier AMO et mutuelle</strong> préparé au magasin</span></li>
<li>{badge('tool')}<span><strong>Ajustement</strong> de votre monture sur place</span></li>
<li>{badge('calendar')}<span><strong>Ouvert du lundi au samedi</strong> à Meknès</span></li>
</ul></div></section>

<section id="services" aria-labelledby="services-titre"><div class="wrap">
<span class="pill">Services</span>
<h2 id="services-titre">Lunettes, lentilles et contrôle de la vue à Meknès</h2>
<p class="lead">{fr("Un opticien de quartier, avec du choix et des explications simples.")}</p>
<ul class="tiles">{tiles}</ul>
</div></section>

{ix.finder_section(wa)}

<section id="comment" aria-labelledby="comment-titre"><div class="wrap"><div class="steps__card">
<h2 id="comment-titre">Vos lunettes en trois étapes</h2>
<ol>
<li><h3>Écrivez-nous ou passez</h3><p>{fr("Dites-nous ce que vous cherchez : vue, soleil, enfant, lentilles.")}</p></li>
<li><h3>Essayez et choisissez</h3><p>Nous vérifions avec vous le confort et la tenue de la monture, et vous expliquons les options de verres.</p></li>
<li><h3>Un prix clair avant de commander</h3><p>Verres, prix et délai vous sont confirmés avant toute commande.</p></li>
</ol>
</div></div></section>

<section id="magasin" aria-labelledby="magasin-titre"><div class="wrap store">
<div class="gallery">
<a class="zoom" href="assets/img/magasin-facade-1080.jpg" data-zoom data-alt="La façade du magasin UVISION à Meknès, avec son enseigne rouge">{picture("magasin-facade", [640, 1080], "(min-width: 60rem) 34rem, 100vw", "La façade du magasin UVISION à Meknès, avec son enseigne rouge (agrandir)", s, w=1080, h=840)}</a>
</div>
<div>
<span class="pill">Le magasin</span>
<h2 id="magasin-titre">Opticien UVISION à Meknès : adresse et horaires</h2>
<address><ul class="contact-list">
<li>{icon('pin')}<span>{ADDRESS}</span></li>
<li>{icon('phone')}<a href="{TEL}">{FACTS['phone_display']}</a></li>
<li>{icon('instagram')}<a href="{INSTAGRAM[1]}" rel="noopener">Instagram : {INSTAGRAM[2]}</a></li>
</ul></address>
<p class="note">{fr("Ouvert du lundi au vendredi de 10:00 à 13:30 et de 15:30 à 20:30, le samedi de 10:00 à 14:00. Fermé le dimanche.")}</p>
<div class="btns"><a class="btn" href="{FACTS['maps']}" rel="noopener">{icon('pin')}Voir l’itinéraire</a><a class="btn btn--line" href="{link('notre-boutique/', s)}">Tous les horaires</a></div>
</div>
</div></section>

{ix.builder_section(FACTS['whatsapp'])}

<section aria-labelledby="avis-titre"><div class="wrap"><div class="reviews__card">
<div><span class="pill">Avis</span><h2 id="avis-titre">Ce que disent nos clients</h2>
<p class="lead">{fr("Nos clients nous notent 5,0 sur 5 sur Google. Lisez leurs avis, puis regardez nos montures sur Instagram.")}</p></div>
<div class="btns btns--stack">
<a class="btn" href="{FACTS['maps']}" rel="noopener">{icon('star')}Lire les avis sur Google</a>
<a class="btn btn--line" href="{INSTAGRAM[1]}" rel="noopener">{icon('instagram')}Voir notre Instagram</a>
</div>
</div></div></section>

<section id="questions" class="faq" aria-labelledby="questions-titre"><div class="wrap">
<span class="pill">Questions</span>
<h2 id="questions-titre">Questions fréquentes</h2>
{faq_teaser}
<p><a class="more" href="{link('faq/', s)}">Toutes les questions {icon('arrow')}</a></p>
</div></section>
</main>
""" + chrome_bottom(s)
    write(s, html)


# ---------------------------------------------------------------- service pages
def build_service(slug, pill, h1, lead, message, art, body_sections, cta, related_slugs, service_name):
    sections = "".join(body_sections)
    html = head(slug, extra=graph(slug, [service_graph(slug, service_name, PAGES[slug][2])]) + "\n") + chrome_top(slug) + f"""
<main id="contenu">
{page_hero(slug, pill, h1, lead, message, art)}
{sections}
{cta_band(*cta, slug)}
{related(slug, related_slugs)}
</main>
""" + chrome_bottom(slug)
    write(slug, html)


def section(title, inner, cls=""):
    return f'<section class="block {cls}"><div class="wrap"><h2>{fr(title)}</h2>{inner}</div></section>'


def steps(items):
    lis = "".join(f"<li><h3>{fr(t)}</h3><p>{fr(p)}</p></li>" for t, p in items)
    return f'<div class="steps__card"><ol>{lis}</ol></div>'


def art_frames(shapes, colour="rouge"):
    frames = "".join(ix.frame_svg(s, "frame draw") for s in shapes)
    return f'<div class="art" data-colour="{colour}">{eye_chart()}<div class="art__frames">{frames}</div></div>'


def build_services():
    build_service(
        "lunettes-de-vue/", "Lunettes de vue", "Lunettes de vue à Meknès",
        "Vous avez une ordonnance et vous cherchez des lunettes de vue ? Chez UVISION, nous regardons avec vous ce dont vous avez besoin, puis nous vous aidons à choisir la monture et les verres.",
        "Bonjour UVISION, j’ai une ordonnance et je cherche des lunettes de vue.",
        art_frames(["rectangulaire", "ronde"], "noir"),
        [
            section("Comment ça se passe", steps([
                ("Venez avec votre ordonnance", "Si vous avez d’anciennes lunettes, apportez-les aussi."),
                ("Parlez-nous de vos journées", "Écran, conduite, lecture, travail manuel : l’usage oriente le choix des verres."),
                ("Essayez plusieurs montures", "Nous vérifions avec vous le confort, la taille et la tenue sur le visage."),
                ("Recevez une explication claire", "Options de verres, prix et délai vous sont donnés avant toute commande."),
            ]), "block--steps"),
            ix.lenses_section(),
            section("Bon à savoir", checklist([
                "Les modèles disponibles changent : écrivez-nous pour savoir ce qui est en magasin en ce moment.",
                "Les prix dépendent de la monture et des verres. Nous vous donnons un prix précis au magasin, selon votre ordonnance.",
                "Le contrôle de la vue au magasin est gratuit. Il ne remplace pas une consultation chez l’ophtalmologue.",
            ])),
        ],
        ("Une question sur vos lunettes de vue ?", "Envoyez-nous un message : dites-nous ce que vous cherchez, nous vous répondons simplement.", "Bonjour UVISION, j’ai une question sur les lunettes de vue."),
        ["examen-de-vue/", "lunettes-enfant/", "notre-boutique/"], "Lunettes de vue",
    )
    build_service(
        "lunettes-de-soleil/", "Lunettes de soleil", "Lunettes de soleil à Meknès",
        "Vous cherchez des lunettes de soleil à Meknès ? Dites-nous quand vous les portez : nous vous montrons des modèles adaptés et vous les essayez au magasin.",
        "Bonjour UVISION, je cherche des lunettes de soleil.",
        art_frames(["aviateur", "papillon"], "dore"),
        [
            section("Choisir selon votre usage", checklist([
                "Au quotidien : une monture légère et confortable, que vous gardez longtemps sur le nez.",
                "Pour conduire : parlez-nous de vos trajets, nous regardons ensemble la teinte qui vous convient.",
                "Pour les vacances et le plein air : une monture qui tient bien et couvre correctement les yeux.",
            ])),
            section("Ce que nous vérifions avec vous", checklist([
                "La protection indiquée par le fabricant pour chaque modèle : nous vous la montrons.",
                "La taille et la tenue de la monture sur votre visage.",
                "Le style : une paire que vous aurez plaisir à porter.",
            ]), "block--mist"),
        ],
        ("Vous cherchez un modèle précis ?", "Écrivez-nous ce que vous aimez : forme, couleur, budget. Nous vous disons ce que nous pouvons vous proposer.", "Bonjour UVISION, je cherche des lunettes de soleil."),
        ["lunettes-de-vue/", "notre-boutique/", "faq/"], "Lunettes de soleil",
    )
    build_service(
        "lunettes-enfant/", "Enfants", "Lunettes pour enfants à Meknès",
        "Votre enfant a besoin de lunettes ? Venez ensemble au magasin, à Meknès. Nous choisissons une monture à sa taille, dans laquelle il se sent bien.",
        "Bonjour UVISION, je cherche des lunettes pour mon enfant.",
        art_frames(["ronde", "ovale"], "rouge"),
        [
            section("Préparer votre visite", steps([
                ("Apportez l’ordonnance", "L’ordonnance de votre enfant sert à préparer les verres."),
                ("Venez avec lui", "La monture doit être essayée : taille, appui sur le nez, tenue derrière les oreilles."),
                ("Laissez-le donner son avis", "Un enfant porte plus volontiers des lunettes qu’il a choisies."),
            ]), "block--steps"),
            section("Après l’achat", f"<p class=\"lead\">{fr('Les lunettes d’un enfant bougent et se dérèglent. Repassez au magasin : nous regardons la monture et nous l’ajustons quand c’est possible.')}</p><p class=\"note\">{fr('Pour un examen médical des yeux de votre enfant, consultez un ophtalmologue.')}</p>", "block--mist"),
        ],
        ("Une question pour votre enfant ?", "Dites-nous son âge et ce que vous cherchez. Nous vous répondons simplement.", "Bonjour UVISION, je cherche des lunettes pour mon enfant."),
        ["lunettes-de-vue/", "examen-de-vue/", "notre-boutique/"], "Lunettes pour enfants",
    )
    build_service(
        "lentilles-de-contact/", "Lentilles", "Lentilles de contact à Meknès",
        "UVISION propose des lentilles de contact à Meknès. Dites-nous ce que vous portez déjà ou ce que vous cherchez : nous vous indiquons ce qui est disponible.",
        "Bonjour UVISION, je cherche des lentilles de contact.",
        f'<div class="art">{eye_chart(("L", "E N", "T I L", "L E S", "voir"))}<div class="art__lens">{ix.lens_demo()}</div></div>',
        [
            section("Pour bien commencer", steps([
                ("Apportez votre ordonnance", "Les lentilles se choisissent sur prescription."),
                ("Dites-nous votre rythme", "Tous les jours ou de temps en temps : le type de lentille n’est pas le même."),
                ("Demandez la disponibilité", "Les références en magasin changent : écrivez-nous avant de vous déplacer."),
            ]), "block--steps"),
            section("Bon à savoir", checklist([
                "Pour l’adaptation et le suivi des lentilles, consultez un ophtalmologue.",
                "Envoyez-nous la marque et le modèle de vos lentilles actuelles : nous vous disons si nous pouvons vous les proposer.",
            ])),
        ],
        ("Vous cherchez une référence de lentilles ?", "Envoyez-nous la marque et le modèle : nous vous répondons pendant les horaires d’ouverture.", "Bonjour UVISION, je cherche des lentilles de contact."),
        ["lunettes-de-vue/", "examen-de-vue/", "faq/"], "Lentilles de contact",
    )
    build_service(
        "examen-de-vue/", "Contrôle de la vue gratuit", "Examen de vue à Meknès : contrôle gratuit au magasin",
        "UVISION propose un contrôle de la vue gratuit au magasin, à Meknès. Il sert à vérifier votre correction avant de choisir vos lunettes, sans obligation d’achat.",
        "Bonjour UVISION, je souhaite faire contrôler ma vue.",
        f'<div class="art art--chart">{eye_chart(("E", "F P", "T O Z", "L P E D", "voir.ma"))}</div>',
        [
            section("Pour qui ?", checklist([
                "Vous voyez moins bien de loin ou de près qu’avant.",
                "Vos lunettes ont plusieurs années.",
                "Vous conduisez souvent ou vous travaillez sur écran.",
                "Vous voulez faire vérifier la vue de votre enfant.",
            ])),
            section("Comment ça se passe", steps([
                ("Écrivez-nous ou appelez", "Pour connaître le meilleur moment pour passer."),
                ("Venez au magasin", "Avec vos lunettes actuelles et votre dernière ordonnance, si vous en avez."),
                ("Nous vous expliquons le résultat", "Avec des mots simples, sans obligation d’achat."),
            ]) + f'<p class="note">{fr("Ce contrôle est réalisé par notre optométriste. Ce n’est pas un examen médical : il ne remplace pas une consultation chez l’ophtalmologue.")}</p>', "block--steps"),
        ],
        ("Faire contrôler votre vue", "Écrivez-nous pour savoir quand passer. Une demande n’est pas un rendez-vous confirmé tant que nous n’avons pas répondu.", "Bonjour UVISION, je souhaite faire contrôler ma vue."),
        ["lunettes-de-vue/", "lunettes-enfant/", "notre-boutique/"], "Contrôle de la vue gratuit",
    )


def build_store():
    slug = "notre-boutique/"
    html = head(slug, extra=graph(slug) + "\n") + chrome_top(slug) + f"""
<main id="contenu">
<section class="hero hero--page" aria-labelledby="titre"><div class="wrap"><div class="hero__card">
<div>
{crumbs(slug)}
<span class="pill">Le magasin</span>
<h1 id="titre">{fr("Votre opticien à Meknès : la boutique UVISION")}</h1>
<p class="lead">{fr("Le magasin UVISION vous accueille à Meknès. Vous pouvez y essayer les montures, faire contrôler votre vue gratuitement et faire régler vos lunettes.")}</p>
<address><ul class="contact-list">
<li>{icon('pin')}<span>{ADDRESS}</span></li>
<li>{icon('phone')}<a href="{TEL}">{FACTS['phone_display']}</a></li>
<li>{icon('chat')}<a href="{wa('Bonjour UVISION, je souhaite passer au magasin.')}" rel="noopener">WhatsApp : {FACTS['phone_display']}</a></li>
<li>{icon('instagram')}<a href="{INSTAGRAM[1]}" rel="noopener">Instagram : {INSTAGRAM[2]}</a></li>
</ul></address>
<div class="btns"><a class="btn" href="{FACTS['maps']}" rel="noopener">{icon('pin')}Voir l’itinéraire</a></div>
</div>
<div class="gallery">
<a class="zoom" href="../assets/img/magasin-facade-1080.jpg" data-zoom data-alt="La façade du magasin UVISION à Meknès, avec son enseigne rouge">{picture("magasin-facade", [640, 1080], "(min-width: 60rem) 24rem, 66vw", "La façade du magasin UVISION à Meknès, avec son enseigne rouge (agrandir)", slug, eager=True, w=1080, h=840)}</a>
<a class="zoom zoom--small" href="../assets/img/magasin-interieur-1024.jpg" data-zoom data-alt="L’intérieur du magasin UVISION : murs de montures, comptoir et carrelage">{picture("magasin-interieur", [640, 1024], "(min-width: 60rem) 12rem, 33vw", "L’intérieur du magasin UVISION (agrandir)", slug, w=1024, h=575)}</a>
</div>
</div></div></section>

<section class="block" aria-labelledby="horaires-titre"><div class="wrap store-hours">
<div>
<h2 id="horaires-titre">Horaires d’ouverture</h2>
<table class="hours"><caption class="visually-hidden">Horaires du magasin UVISION</caption><tbody>{hours_rows()}</tbody></table>
<p class="note">{fr("Les horaires peuvent changer pendant le Ramadan et les jours fériés : écrivez-nous avant de vous déplacer.")}</p>
</div>
<div>
<h2>Au magasin</h2>
{checklist(["Contrôle de la vue, gratuit", "Essayage des montures de vue et de soleil", "Ajustement de votre monture", "Réparation, selon l’état de la monture", "Lentilles de contact, sur ordonnance"])}
</div>
</div></section>

{ix.builder_section(FACTS['whatsapp'])}
{related(slug, ["lunettes-de-vue/", "examen-de-vue/", "faq/"])}
</main>
""" + chrome_bottom(slug)
    write(slug, html)


def build_faq():
    slug = "faq/"
    items = "".join(f"<details><summary>{fr(q)}</summary><p>{fr(a)}</p></details>" for q, a in FAQ)
    html = head(slug, extra=graph(slug, [faq_graph(slug, FAQ)]) + "\n") + chrome_top(slug) + f"""
<main id="contenu">
<section class="hero hero--page" aria-labelledby="titre"><div class="wrap"><div class="hero__card">
<div>
{crumbs(slug)}
<span class="pill">Questions</span>
<h1 id="titre">Questions fréquentes</h1>
<p class="lead">{fr("Les réponses aux questions que l’on nous pose le plus souvent. Votre question n’y est pas ? Écrivez-nous sur WhatsApp.")}</p>
</div>
<div class="hero__art">{art_frames(["carree"], "cristal")}</div>
</div></div></section>
<section class="faq" aria-label="Questions et réponses"><div class="wrap">{items}</div></section>
{cta_band("Votre question n’est pas ici ?", "Posez-la directement : nous vous répondons pendant les horaires d’ouverture.", "Bonjour UVISION, j’ai une question.", slug)}
</main>
""" + chrome_bottom(slug)
    write(slug, html)


# ---------------------------------------------------------------- legal + 404 + redirects
PRIVACY_TRACKING = ("""<li><strong>Mesure d’audience, seulement si vous l’acceptez :</strong> si vous cliquez sur « Accepter » dans le bandeau, le site charge Google Analytics 4 (Google Ireland Ltd / Google LLC). Il mesure les pages vues et les clics sur WhatsApp, Appeler, Itinéraire et nos réseaux sociaux, pour savoir quelles pages et quelles annonces amènent des clients. Google dépose des cookies (_ga) conservés jusqu’à 14 mois au maximum. Le texte de vos messages, votre numéro et vos données de santé ne sont jamais envoyés. L’adresse IP est anonymisée.</li>
<li>Si vous cliquez sur « Refuser », aucun script Google n’est chargé et aucun cookie n’est déposé. Votre choix est gardé dans votre navigateur ; vous pouvez le changer à tout moment avec le lien « Gérer les cookies » en bas de page.</li>
<li>Ces mesures peuvent être reliées à notre compte Google Ads pour savoir combien de contacts viennent de nos annonces.</li>""" if GA_ID else """<li>Il ne dépose <strong>aucun cookie</strong>.</li>
<li>Il n’utilise <strong>aucun outil de mesure d’audience</strong> ni aucun pixel ou balise publicitaire (Google, Meta, TikTok ou autre).</li>""")

PRIVACY = f"""<p class="note">Dernière mise à jour : {TODAY}</p>
<p>Cette page explique quelles données sont traitées lorsque vous consultez voir.ma, le site de UVISION, centre optique à Meknès.</p>
<h2>Qui sommes-nous ?</h2>
<p>{FACTS['name']} (UVISION), {ADDRESS}, Maroc. Téléphone et WhatsApp : <a href="{TEL}">{FACTS['phone_display']}</a>.</p>
<h2>Ce que ce site collecte</h2>
<ul>
<li>Ce site ne contient <strong>aucun formulaire</strong> et ne vous demande aucune information. Les outils « Quelle monture pour mon visage ? » et « Préparez votre message » fonctionnent uniquement dans votre navigateur : rien n’est envoyé ni enregistré.</li>
{PRIVACY_TRACKING}
<li>Il ne collecte aucune donnée de santé. Votre ordonnance, si vous en avez une, s’apporte au magasin.</li>
</ul>
<h2>Hébergement</h2>
<p>Le site est hébergé par GitHub Pages (GitHub, Inc.). Comme tout hébergeur, GitHub enregistre des informations techniques sur les visites, dont l’adresse IP, pour assurer la sécurité et le bon fonctionnement du service. Voir la <a href="https://docs.github.com/fr/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">déclaration de confidentialité de GitHub</a>.</p>
<h2>Liens vers d’autres services</h2>
<p>Les boutons « WhatsApp », « Appeler », « Instagram » et « Itinéraire » ouvrent des services externes (WhatsApp, votre application de téléphone, Instagram, Google Maps). Si vous nous écrivez sur WhatsApp ou Instagram, votre message est traité par ce service selon ses propres règles, et nous l’utilisons uniquement pour vous répondre.</p>
<h2>Publicité</h2>
<p>Nous pouvons faire connaître notre magasin par des annonces sur Google, Facebook, Instagram ou TikTok. Si vous arrivez ici en cliquant sur une annonce, la plateforme concernée traite les données liées à ce clic selon sa propre politique de confidentialité. {"" if GA_ID else "Ce site n’ajoute aucun traceur de ces plateformes."}</p>
<h2>Vos droits</h2>
<p>Conformément à la loi n° 09-08 relative à la protection des personnes physiques à l’égard du traitement des données à caractère personnel, vous pouvez demander l’accès à vos données, leur rectification ou vous opposer à leur traitement. Contactez-nous par téléphone, sur WhatsApp ou au magasin. Vous pouvez aussi vous adresser à la CNDP (Commission nationale de contrôle de la protection des données à caractère personnel).</p>
<h2>Modifications</h2>
<p>Si ce site évolue (par exemple avec un formulaire ou un outil de mesure), cette page sera mise à jour avant la mise en service.</p>"""

LEGAL = f"""<p class="note">Dernière mise à jour : {TODAY}</p>
<h2>Éditeur du site</h2>
<p>voir.ma est le site de {FACTS['name']} (UVISION), opticien<br>{ADDRESS}, Maroc<br>Téléphone et WhatsApp : <a href="{TEL}">{FACTS['phone_display']}</a><br>Instagram : <a href="{INSTAGRAM[1]}" rel="noopener">{INSTAGRAM[2]}</a></p>
<h2>Hébergement</h2>
<p>GitHub Pages, service de GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.</p>
<h2>Activité</h2>
<p>UVISION est un magasin d’optique : vente de lunettes de vue, de lunettes de soleil et de lentilles de contact, conseil, ajustement et réparation de montures. Le contrôle de la vue proposé au magasin est réalisé par notre optométriste ; il ne remplace pas une consultation médicale chez l’ophtalmologue.</p>
<h2>Contenus</h2>
<p>Le logo UVISION et les photos du magasin appartiennent à UVISION. Les illustrations de montures sont propres au site. Les polices Fraunces et Manrope sont utilisées sous licence SIL Open Font License 1.1.</p>
<h2>Données personnelles</h2>
<p>Voir la <a href="../politique-de-confidentialite/">politique de confidentialité</a>.</p>"""


def build_prose(slug, h1, body):
    html = head(slug, robots="index, follow", extra=graph(slug) + "\n") + chrome_top(slug) + f"""
<main id="contenu" class="wrap legal">
{crumbs(slug)}
<h1>{h1}</h1>
{fr(body)}
</main>
""" + chrome_bottom(slug, phonebar=False)
    write(slug, html)


def build_404():
    # Served for unknown addresses at any depth: absolute paths.
    html = head("", robots="noindex", canonical=False, title="Page introuvable — voir.ma by UVISION", desc="Page introuvable sur voir.ma.")
    html = html.replace('href="assets/', f'href="{ABS}assets/').replace('src="assets/', f'src="{ABS}assets/').replace('href="site.webmanifest"', f'href="{ABS}site.webmanifest"')
    nav = "".join(f'<li><a href="{ABS}{s}">{PAGES[s][0]}</a></li>' for s in NAV)
    html += f"""<header class="header"><div class="wrap">
<span class="header__side" aria-hidden="true"></span>
{brand("", prefix=ABS)}
<a class="btn btn--line btn--small" href="{ABS}">Retour à l’accueil</a>
</div></header>
<main id="contenu" class="wrap legal">
{eye_chart(("4", "0 4", "P A S", "V U E"))}
<h1>Page introuvable</h1>
<p>{fr("Cette page n’existe pas ou a été déplacée. Voici les rubriques du site :")}</p>
<ul class="list-links">{nav}</ul>
<div class="btns"><a class="btn" href="{ABS}">Retour à l’accueil</a><a class="btn btn--wa" href="{wa('Bonjour UVISION, je souhaite un conseil.')}" rel="noopener">Écrire sur WhatsApp</a></div>
</main>
</body>
</html>
"""
    (ROOT / "404.html").write_text(html)


def build_redirects():
    for old, new in MOVED.items():
        html = f"""<!doctype html>
<html lang="fr-MA"><head><meta charset="utf-8"><title>Page déplacée — voir.ma</title>
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{SITE}{new}">
<meta http-equiv="refresh" content="0; url={new}">
</head><body><p>Cette page a déménagé : <a href="{new}">{PAGES[new][0]}</a>.</p></body></html>
"""
        (ROOT / old).write_text(html)


def build_meta_files():
    images = {"": ["magasin-interieur-1024.jpg", "magasin-facade-1080.jpg"], "notre-boutique/": ["magasin-facade-1080.jpg", "magasin-interieur-1024.jpg"]}
    prio = {"": "1.0", "mentions-legales/": "0.2", "politique-de-confidentialite/": "0.2"}
    urls = []
    for slug in PAGES:
        imgs = "".join(f"<image:image><image:loc>{SITE}assets/img/{i}</image:loc></image:image>" for i in images.get(slug, []))
        urls.append(f"  <url><loc>{SITE}{slug}</loc><lastmod>{TODAY}</lastmod><priority>{prio.get(slug, '0.8')}</priority>{imgs}</url>")
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(urls) + "\n</urlset>\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
    (ROOT / "site.webmanifest").write_text(json.dumps({
        "name": BRAND_LONG, "short_name": "voir.ma", "lang": "fr-MA", "start_url": "./", "scope": "./",
        "display": "browser", "background_color": "#FFFFFF", "theme_color": "#CC0000",
        "icons": [{"src": "assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"}, {"src": "assets/img/apple-touch-icon.png", "sizes": "180x180", "type": "image/png"}],
    }, ensure_ascii=False, indent=2) + "\n")
    (ROOT / ".nojekyll").write_text("")
    # Custom domain: only for the final address (writing it switches GitHub Pages to that domain).
    host = SITE.split("/")[2]
    cname = ROOT / "CNAME"
    if host.endswith("github.io"):
        if cname.exists():
            cname.unlink()
    else:
        cname.write_text(host + "\n")


if __name__ == "__main__":
    build_home()
    build_services()
    build_store()
    build_faq()
    build_prose("mentions-legales/", "Mentions légales", LEGAL)
    build_prose("politique-de-confidentialite/", "Politique de confidentialité", PRIVACY)
    build_404()
    build_redirects()
    build_meta_files()
    print("built:", len(PAGES), "pages,", len(MOVED), "redirects, site:", SITE)
