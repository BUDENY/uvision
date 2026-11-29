#!/usr/bin/env python3
"""Build the UVISION landing site (index, legal pages, 404, sitemap, robots, manifest).

Edit the FACTS and texts below, then run:  python3 build.py
Only verified facts belong here (Google Business Profile + owner confirmations).
"""
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote

import interactive as ix

ROOT = Path(__file__).parent
SITE = "https://budeny.github.io/uvision/"
BASE_PATH = "/uvision/"
TODAY = date.today().isoformat()
NB = " "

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
    "hours": [
        ("Lundi", "Monday", [("10:00", "14:00"), ("16:30", "22:00")]),
        ("Mardi", "Tuesday", [("10:00", "14:00"), ("16:30", "22:00")]),
        ("Mercredi", "Wednesday", [("10:00", "14:00"), ("16:30", "22:00")]),
        ("Jeudi", "Thursday", [("10:00", "14:00"), ("16:30", "22:00")]),
        ("Vendredi", "Friday", [("10:00", "14:00"), ("16:30", "22:00")]),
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
}


def icon(name):
    return f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICONS[name].replace(chr(39), chr(34))}</svg>'


def badge(name):
    return f'<span class="badge">{icon(name)}</span>'


def fr(text):
    """French typography: non-breaking space before ? ! : ; »."""
    return re.sub(r" ([?!:;»])", NB + r"\1", text)


def wa(message):
    return f"https://wa.me/{FACTS['whatsapp']}?text={quote(message)}"


TEL = f"tel:{FACTS['phone_e164']}"
ADDRESS = f"{FACTS['street']}, {FACTS['city']} {FACTS['postcode']}"

# ---------------------------------------------------------------- page content
SERVICES = [
    ("glasses", "Lunettes de vue", "Lunettes de vue à Meknès : montures et verres adaptés à votre ordonnance, à votre usage et à votre budget."),
    ("sun", "Lunettes de soleil", "Des modèles à essayer au magasin, choisis selon votre usage : ville, conduite, vacances."),
    ("child", "Lunettes pour enfants", "Des montures à la taille de votre enfant, choisies et ajustées ensemble."),
    ("lens", "Lentilles de contact", "Sur ordonnance. Écrivez-nous pour connaître la disponibilité de votre référence."),
    ("eye", "Contrôle de la vue gratuit", "Au magasin, pour vérifier votre correction. Il ne remplace pas une consultation chez l’ophtalmologue."),
    ("tool", "Ajustement et réparation", "Une monture qui glisse ou qui serre ? Nous la réglons. Réparation selon l’état de la monture."),
]

FAQ = [
    ("Où trouver un opticien à Meknès ?", f"UVISION, centre optique, se trouve au {ADDRESS}. Le magasin est ouvert du lundi au samedi ; l’itinéraire Google Maps est dans la partie « Le magasin »."),
    ("Faut-il une ordonnance pour des lunettes de vue ?", "Pour des lunettes de vue ou des lentilles, apportez votre ordonnance au magasin. Pas d’ordonnance récente ? Le contrôle de la vue au magasin est gratuit ; pour un examen médical des yeux, consultez un ophtalmologue."),
    ("Le contrôle de la vue est-il payant ?", "Non, il est gratuit et sans obligation d’achat."),
    ("Faut-il prendre rendez-vous ?", "Vous pouvez passer pendant les horaires d’ouverture. Pour être sûr d’être reçu rapidement, écrivez-nous avant sur WhatsApp."),
    ("Comment connaître les modèles disponibles ?", "Les modèles en magasin changent régulièrement : écrivez-nous sur WhatsApp, regardez notre compte Instagram ou passez nous voir."),
]


def picture(stem, widths, sizes, alt, eager=False, w=0, h=0):
    webp = ", ".join(f"assets/img/{stem}-{x}.webp {x}w" for x in widths)
    jpg = ", ".join(f"assets/img/{stem}-{x}.jpg {x}w" for x in widths)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (
        f'<picture><source type="image/webp" srcset="{webp}" sizes="{sizes}">'
        f'<img src="assets/img/{stem}-{widths[-1]}.jpg" srcset="{jpg}" sizes="{sizes}" width="{w}" height="{h}" {load} decoding="async" alt="{alt}"></picture>'
    )


def social_links(cls="social"):
    items = "".join(
        f'<li><a href="{url}" rel="noopener me">{icon(ic)}<span>{label} <span class="note-inline">{handle}</span></span></a></li>'
        for label, url, handle, ic in FACTS["social"]
    )
    google = f'<li><a href="{FACTS["maps"]}" rel="noopener">{icon("star")}<span>Google <span class="note-inline">avis et itinéraire</span></span></a></li>'
    return f'<ul class="{cls}">{items}{google}</ul>'


def hours_rows():
    rows = []
    for fr_day, _en, ranges in FACTS["hours"]:
        value = " · ".join(f"{a}–{b}" for a, b in ranges) if ranges else "Fermé"
        rows.append(f'<tr><th scope="row">{fr_day}</th><td>{value}</td></tr>')
    return "".join(rows)


def structured_data():
    same_as = [url for _l, url, _h, _i in FACTS["social"]] + [FACTS["maps"]]
    spec = []
    for _fr, en, ranges in FACTS["hours"]:
        for opens, closes in ranges:
            spec.append({"@type": "OpeningHoursSpecification", "dayOfWeek": en, "opens": opens, "closes": closes})
    business = {
        "@type": "Optician",
        "@id": SITE + "#magasin",
        "name": FACTS["name"],
        "alternateName": FACTS["brand"],
        "description": "Opticien indépendant à Meknès : lunettes de vue, lunettes de soleil, montures enfants, lentilles de contact, contrôle de la vue gratuit, ajustement et réparation de montures.",
        "url": SITE,
        "logo": SITE + "assets/img/icon-512.png",
        "image": [SITE + "assets/img/magasin-facade-1080.jpg", SITE + "assets/img/magasin-interieur-1024.jpg"],
        "telephone": FACTS["phone_e164"],
        "address": {"@type": "PostalAddress", "streetAddress": FACTS["street"], "addressLocality": FACTS["city"], "addressRegion": FACTS["region"], "postalCode": FACTS["postcode"], "addressCountry": FACTS["country"]},
        "geo": {"@type": "GeoCoordinates", "latitude": FACTS["lat"], "longitude": FACTS["lng"]},
        "hasMap": FACTS["maps"],
        "areaServed": {"@type": "City", "name": "Meknès"},
        "openingHoursSpecification": spec,
        "sameAs": same_as,
        "knowsLanguage": ["fr", "ar"],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Services de l’opticien",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": name, "description": text}} for _i, name, text in SERVICES],
        },
    }
    website = {"@type": "WebSite", "@id": SITE + "#site", "url": SITE, "name": "UVISION, centre optique", "inLanguage": "fr-MA", "publisher": {"@id": SITE + "#magasin"}}
    webpage = {"@type": "WebPage", "@id": SITE + "#page", "url": SITE, "name": TITLE, "description": DESCRIPTION, "inLanguage": "fr-MA", "isPartOf": {"@id": SITE + "#site"}, "about": {"@id": SITE + "#magasin"}, "primaryImageOfPage": SITE + "assets/img/magasin-interieur-1024.jpg", "dateModified": TODAY}
    faq = {"@type": "FAQPage", "@id": SITE + "#questions", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    return json.dumps({"@context": "https://schema.org", "@graph": [business, website, webpage, faq]}, ensure_ascii=False)


TITLE = "Opticien à Meknès — UVISION, centre optique : lunettes de vue et contrôle gratuit"
DESCRIPTION = "UVISION, centre optique à Meknès : lunettes de vue et de soleil, montures enfants, lentilles et contrôle de la vue gratuit. Écrivez-nous sur WhatsApp."


def head(title, description, path, robots="index, follow, max-image-preview:large", extra=""):
    canonical = f'<link rel="canonical" href="{SITE}{path}">' if path is not None else ""
    return f"""<!doctype html>
<html lang="fr-MA" data-wa="{FACTS['whatsapp']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="robots" content="{robots}">
{canonical}
<meta name="theme-color" content="#CC0000">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_MA">
<meta property="og:site_name" content="UVISION, centre optique">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{SITE}{path or ''}">
<meta property="og:image" content="{SITE}assets/img/partage-1200x630.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="La façade du magasin UVISION à Meknès, avec son enseigne rouge">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{BASE_PATH}assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{BASE_PATH}assets/img/apple-touch-icon.png">
<link rel="manifest" href="{BASE_PATH}site.webmanifest">
<link rel="preload" href="{BASE_PATH}assets/fonts/manrope-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{BASE_PATH}assets/fonts/fraunces-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
{extra}<link rel="stylesheet" href="{BASE_PATH}assets/styles.css">
<script src="{BASE_PATH}assets/app.js" defer></script>
</head>
<body>
<a class="skip" href="#contenu">Aller au contenu</a>
"""


FOOTER = f"""<footer class="footer"><div class="wrap">
<div>
<h2>UVISION, centre optique</h2>
<p>{ADDRESS}<br><a href="{TEL}">{FACTS['phone_display']}</a></p>
<p>{fr("UVISION est un magasin d’optique. Le contrôle de la vue proposé au magasin ne remplace pas une consultation médicale chez l’ophtalmologue.")}</p>
</div>
<div><h2>Suivez-nous</h2>{social_links("footer-social")}</div>
<div><h2>Informations</h2><ul>
<li><a href="{BASE_PATH}">Accueil</a></li>
<li><a href="{BASE_PATH}mentions-legales.html">Mentions légales</a></li>
<li><a href="{BASE_PATH}politique-de-confidentialite.html">Politique de confidentialité</a></li>
</ul></div>
<p class="note copyright">© {date.today().year} UVISION, Meknès.</p>
</div></footer>
"""


def build_index():
    tiles = "".join(f"<li>{badge(i)}<h3>{t}</h3><p>{fr(p)}</p></li>" for i, t, p in SERVICES)
    faq = "".join(f"<details><summary>{fr(q)}</summary><p>{fr(a)}</p></details>" for q, a in FAQ)
    preload = (
        '<link rel="preload" as="image" type="image/webp" '
        'imagesrcset="assets/img/magasin-interieur-640.webp 640w, assets/img/magasin-interieur-1024.webp 1024w" '
        'imagesizes="(min-width: 60rem) 34rem, 100vw" fetchpriority="high">\n'
        f'<script type="application/ld+json">{structured_data()}</script>\n'
    )
    html = head(TITLE, DESCRIPTION, "", extra=preload) + f"""
<aside class="strip" aria-label="Infos pratiques"><div class="wrap">
<a href="#services">Contrôle de la vue gratuit au magasin</a>
<span class="strip__links"><a href="{TEL}">{FACTS['phone_display']}</a><a href="{FACTS['social'][0][1]}" rel="noopener">Instagram</a></span>
</div></aside>

<header class="header"><div class="wrap">
<a class="logo" href="{BASE_PATH}"><img src="assets/img/logo-uvision.png" width="720" height="270" alt="UVISION, centre optique — accueil"></a>
<nav class="nav" aria-label="Navigation principale">
<a href="#services">Services</a>
<a href="#formes">Montures</a>
<a href="#verres">Verres</a>
<a href="#magasin">Le magasin</a>
<a href="#questions">Questions</a>
</nav>
<a class="btn btn--wa btn--small" href="{wa('Bonjour UVISION, je souhaite un conseil.')}" rel="noopener">WhatsApp</a>
</div></header>

<main id="contenu">
<section class="hero" aria-labelledby="titre"><div class="wrap"><div class="hero__card">
<div>
<span class="pill">Opticien à Meknès</span>
<h1 id="titre">Des lunettes choisies avec vous, à Meknès</h1>
<p class="lead">{fr("UVISION est un centre optique indépendant à Meknès. Nous prenons le temps d’expliquer : vous choisissez vos lunettes de vue ou de soleil avec un conseil clair, selon votre usage, votre confort et votre budget.")}</p>
<div class="btns">
<a class="btn btn--wa" href="{wa('Bonjour UVISION, je souhaite un conseil pour choisir mes lunettes.')}" rel="noopener">{icon('chat')}Écrire sur WhatsApp</a>
<a class="btn btn--line" href="{TEL}">{icon('phone')}Appeler le {FACTS['phone_display'].replace(' ', NB)}</a>
</div>
<p class="note">{fr("Un message n’est pas un rendez-vous confirmé : nous vous répondons pendant les horaires d’ouverture.")}</p>
</div>
<div class="hero__photo">{picture("magasin-interieur", [640, 1024], "(min-width: 60rem) 34rem, 100vw", "L’intérieur du magasin UVISION à Meknès : murs de montures, comptoir et carrelage noir et blanc", eager=True, w=1024, h=575)}{ix.hero_glasses()}</div>
</div></div></section>

<section class="facts" aria-label="En bref"><div class="wrap"><ul>
<li>{badge('eye')}<span><strong>Contrôle de la vue gratuit</strong> au magasin</span></li>
<li>{badge('chat')}<span><strong>Un conseil clair,</strong> sans pression</span></li>
<li>{badge('tool')}<span><strong>Ajustement</strong> de votre monture sur place</span></li>
<li>{badge('calendar')}<span><strong>Ouvert du lundi au samedi</strong> à Meknès</span></li>
</ul></div></section>

<section id="services" aria-labelledby="services-titre"><div class="wrap">
<span class="pill">Services</span>
<h2 id="services-titre">Votre opticien à Meknès : lunettes, lentilles et contrôle de la vue</h2>
<p class="lead">{fr("Un opticien de quartier, avec du choix et des explications simples : lunettes de vue, lunettes de soleil, lunettes pour enfants et lentilles de contact.")}</p>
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

{ix.lenses_section()}
<section id="magasin" aria-labelledby="magasin-titre"><div class="wrap store">
<div class="gallery">
<a class="zoom" href="assets/img/magasin-facade-1080.jpg" data-zoom data-alt="La façade du magasin UVISION à Meknès, avec son enseigne rouge">{picture("magasin-facade", [640, 1080], "(min-width: 60rem) 34rem, 100vw", "La façade du magasin UVISION à Meknès, avec son enseigne rouge (agrandir)", w=1080, h=840)}</a>
<a class="zoom zoom--small" href="assets/img/magasin-interieur-1024.jpg" data-zoom data-alt="L’intérieur du magasin UVISION : murs de montures, comptoir et carrelage">{picture("magasin-interieur", [640, 1024], "(min-width: 60rem) 16rem, 50vw", "L’intérieur du magasin UVISION (agrandir)", w=1024, h=575)}</a>
</div>
<div>
<span class="pill">Le magasin</span>
<h2 id="magasin-titre">Opticien UVISION à Meknès : adresse et horaires</h2>
<address><ul class="contact-list">
<li>{icon('pin')}<span>{ADDRESS}</span></li>
<li>{icon('phone')}<a href="{TEL}">{FACTS['phone_display']}</a></li>
<li>{icon('chat')}<a href="{wa('Bonjour UVISION, je souhaite passer au magasin.')}" rel="noopener">WhatsApp : {FACTS['phone_display']}</a></li>
<li>{icon('instagram')}<a href="{FACTS['social'][0][1]}" rel="noopener">Instagram : {FACTS['social'][0][2]}</a></li>
</ul></address>
<table class="hours"><caption>Horaires d’ouverture</caption><tbody>{hours_rows()}</tbody></table>
<p class="note">{fr("Les horaires peuvent changer pendant le Ramadan et les jours fériés : écrivez-nous avant de vous déplacer.")}</p>
<div class="btns"><a class="btn" href="{FACTS['maps']}" rel="noopener">{icon('pin')}Voir l’itinéraire</a></div>
</div>
</div></section>

{ix.builder_section(FACTS['whatsapp'])}
<section aria-labelledby="avis-titre"><div class="wrap"><div class="reviews__card">
<div><span class="pill">Avis</span><h2 id="avis-titre">Ce que disent nos clients</h2>
<p class="lead">{fr("Les avis de nos clients sont publics sur notre fiche Google. Nos montures et nos conseils sont aussi sur Instagram.")}</p></div>
<div class="btns btns--stack">
<a class="btn" href="{FACTS['maps']}" rel="noopener">{icon('star')}Lire les avis sur Google</a>
<a class="btn btn--line" href="{FACTS['social'][0][1]}" rel="noopener">{icon('instagram')}Voir notre Instagram</a>
</div>
</div></div></section>

<section id="questions" class="faq" aria-labelledby="questions-titre"><div class="wrap">
<span class="pill">Questions</span>
<h2 id="questions-titre">Questions fréquentes sur votre opticien à Meknès</h2>
{faq}
</div></section>
</main>

{FOOTER}
<dialog class="zoom-dialog" data-zoom-dialog aria-label="Photo du magasin"><form method="dialog"><button class="btn btn--small zoom-dialog__close" type="submit">Fermer</button></form><div data-zoom-slot></div></dialog>
<nav class="phonebar" aria-label="Contact rapide">
<a class="btn btn--wa" href="{wa('Bonjour UVISION, je souhaite un conseil.')}" rel="noopener">WhatsApp</a>
<a class="btn btn--line" href="{TEL}">Appeler</a>
</nav>
</body>
</html>
"""
    (ROOT / "index.html").write_text(html)


def build_simple(slug, title, description, h1, crumb, body, robots="index, follow"):
    crumbs = ""
    ld = ""
    if crumb:
        crumbs = f'<nav class="crumbs" aria-label="Fil d’Ariane"><ol><li><a href="{BASE_PATH}">Accueil</a></li><li aria-current="page">{crumb}</li></ol></nav>'
        ld = '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": crumb, "item": SITE + slug},
            ],
        }, ensure_ascii=False) + "</script>\n"
    html = head(f"{title} — UVISION, centre optique à Meknès", description, slug if crumb else None, robots=robots, extra=ld) + f"""
<header class="header"><div class="wrap">
<a class="logo" href="{BASE_PATH}"><img src="{BASE_PATH}assets/img/logo-uvision.png" width="720" height="270" alt="UVISION, centre optique — accueil"></a>
<a class="btn btn--line btn--small" href="{BASE_PATH}">Retour à l’accueil</a>
</div></header>
<main id="contenu" class="wrap legal">
{crumbs}
<h1>{h1}</h1>
{fr(body)}
</main>
{FOOTER}
</body>
</html>
"""
    (ROOT / (slug or "404.html")).write_text(html)


PRIVACY = f"""<p class="note">Dernière mise à jour : {TODAY}</p>
<p>Cette page explique quelles données sont traitées lorsque vous consultez ce site d’information de UVISION, centre optique à Meknès.</p>
<h2>Qui sommes-nous ?</h2>
<p>{FACTS['name']} (UVISION), {ADDRESS}, Maroc. Téléphone et WhatsApp : <a href="{TEL}">{FACTS['phone_display']}</a>.</p>
<h2>Ce que ce site collecte</h2>
<ul>
<li>Ce site ne contient <strong>aucun formulaire</strong> et ne vous demande aucune information.</li>
<li>Il ne dépose <strong>aucun cookie</strong>.</li>
<li>Il n’utilise <strong>aucun outil de mesure d’audience</strong> ni aucun pixel ou balise publicitaire (Google, Meta, TikTok ou autre).</li>
<li>Il ne collecte aucune donnée de santé. Votre ordonnance, si vous en avez une, s’apporte au magasin.</li>
</ul>
<h2>Hébergement</h2>
<p>Le site est hébergé par GitHub Pages (GitHub, Inc.). Comme tout hébergeur, GitHub enregistre des informations techniques sur les visites, dont l’adresse IP, pour assurer la sécurité et le bon fonctionnement du service. Voir la <a href="https://docs.github.com/fr/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">déclaration de confidentialité de GitHub</a>.</p>
<h2>Liens vers d’autres services</h2>
<p>Les boutons « WhatsApp », « Appeler », « Instagram » et « Itinéraire » ouvrent des services externes (WhatsApp, votre application de téléphone, Instagram, Google Maps). Si vous nous écrivez sur WhatsApp ou Instagram, votre message est traité par ce service selon ses propres règles, et nous l’utilisons uniquement pour vous répondre.</p>
<h2>Publicité</h2>
<p>Nous pouvons faire connaître notre magasin par des annonces sur Google, Facebook, Instagram ou TikTok. Si vous arrivez ici en cliquant sur une annonce, la plateforme concernée traite les données liées à ce clic selon sa propre politique de confidentialité. Ce site n’ajoute aucun traceur de ces plateformes.</p>
<h2>Vos droits</h2>
<p>Conformément à la loi n° 09-08 relative à la protection des personnes physiques à l’égard du traitement des données à caractère personnel, vous pouvez demander l’accès à vos données, leur rectification ou vous opposer à leur traitement. Contactez-nous par téléphone, sur WhatsApp ou au magasin. Vous pouvez aussi vous adresser à la CNDP (Commission nationale de contrôle de la protection des données à caractère personnel).</p>
<h2>Modifications</h2>
<p>Si ce site évolue (par exemple avec un formulaire ou un outil de mesure), cette page sera mise à jour avant la mise en service.</p>"""

LEGAL = f"""<p class="note">Dernière mise à jour : {TODAY}</p>
<h2>Éditeur du site</h2>
<p>{FACTS['name']} (UVISION), opticien<br>{ADDRESS}, Maroc<br>Téléphone et WhatsApp : <a href="{TEL}">{FACTS['phone_display']}</a><br>Instagram : <a href="{FACTS['social'][0][1]}" rel="noopener">{FACTS['social'][0][2]}</a></p>
<h2>Hébergement</h2>
<p>GitHub Pages, service de GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.</p>
<h2>Activité</h2>
<p>UVISION est un magasin d’optique : vente de lunettes de vue, de lunettes de soleil et de lentilles de contact, conseil, ajustement et réparation de montures. Le contrôle de la vue proposé au magasin est réalisé par un opticien ; il ne remplace pas une consultation médicale chez l’ophtalmologue.</p>
<h2>Contenus</h2>
<p>Le logo UVISION et les photos du magasin appartiennent à UVISION. Les polices Fraunces et Manrope sont utilisées sous licence SIL Open Font License 1.1.</p>
<h2>Données personnelles</h2>
<p>Voir la <a href="{BASE_PATH}politique-de-confidentialite.html">politique de confidentialité</a>.</p>"""

NOT_FOUND = f"""<p>Cette page n’existe pas ou a été déplacée.</p>
<div class="btns"><a class="btn" href="{BASE_PATH}">Retour à l’accueil</a><a class="btn btn--wa" href="{wa('Bonjour UVISION, je souhaite un conseil.')}" rel="noopener">Écrire sur WhatsApp</a></div>"""


def build_meta_files():
    pages = [("", "1.0", ["magasin-interieur-1024.jpg", "magasin-facade-1080.jpg"]), ("mentions-legales.html", "0.3", []), ("politique-de-confidentialite.html", "0.3", [])]
    urls = []
    for path, prio, images in pages:
        imgs = "".join(f"<image:image><image:loc>{SITE}assets/img/{i}</image:loc></image:image>" for i in images)
        urls.append(f"  <url><loc>{SITE}{path}</loc><lastmod>{TODAY}</lastmod><priority>{prio}</priority>{imgs}</url>")
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(urls) + "\n</urlset>\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
    (ROOT / "site.webmanifest").write_text(json.dumps({
        "name": "UVISION, centre optique",
        "short_name": "UVISION",
        "lang": "fr-MA",
        "start_url": BASE_PATH,
        "scope": BASE_PATH,
        "display": "browser",
        "background_color": "#FFFFFF",
        "theme_color": "#CC0000",
        "icons": [{"src": BASE_PATH + "assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"}, {"src": BASE_PATH + "assets/img/apple-touch-icon.png", "sizes": "180x180", "type": "image/png"}],
    }, ensure_ascii=False, indent=2) + "\n")
    (ROOT / ".nojekyll").write_text("")


if __name__ == "__main__":
    build_index()
    build_simple("politique-de-confidentialite.html", "Politique de confidentialité", "Quelles données sont traitées sur le site de UVISION, centre optique à Meknès : aucun formulaire, aucun cookie, aucun traceur publicitaire.", "Politique de confidentialité", "Politique de confidentialité", PRIVACY)
    build_simple("mentions-legales.html", "Mentions légales", "Mentions légales du site de UVISION, centre optique à Meknès : éditeur, hébergement, activité, contenus.", "Mentions légales", "Mentions légales", LEGAL)
    build_simple("", "Page introuvable", "Page introuvable sur le site de UVISION, centre optique à Meknès.", "Page introuvable", None, NOT_FOUND, robots="noindex")
    build_meta_files()
    print("built:", ", ".join(sorted(p.name for p in ROOT.glob("*.html"))))
