#!/usr/bin/env python3
"""Build voir.ma — the UVISION site (static, multi-page, French + Arabic).

Edit FACTS and the page texts below, then run:  python3 build.py
Only verified facts belong here (Google Business Profile + owner confirmations).

French pages live at the root (/lunettes-de-vue/…), Arabic pages under /ar/ with the same slugs
(/ar/lunettes-de-vue/…). Each page links to its twin (language switch + hreflang).
URLs deliberately match the WordPress site (wp-content/themes/uvision), so moving
to WordPress later keeps every address. All internal links and assets are relative.
"""
import html as html_lib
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
DMY = lambda iso: f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}"  # visible dates; stamp_lastmod rewrites TODAY in both forms
# ---- Google measurement: paste the IDs here (or pass them as env vars), then run build.py. ----
# GA4 measurement ID (G-XXXXXXX). Empty = no tracking script at all, and the privacy page says so.
GA_ID = os.environ.get("GA_ID", "")
# Optional Google Ads tag (AW-XXXXXXXXX). Only needed for Ads conversion tags sent straight from the site;
# if you import GA4 key events into Google Ads instead (recommended), leave it empty.
AW_ID = os.environ.get("AW_ID", "AW-464211451")  # UVISION Google Ads account (public in page source anyway)
# Optional Ads conversion labels per event, e.g. {"whatsapp_click": "AbCdEf123"}. Use EITHER these OR the GA4 import, never both.
AW_LABELS = json.loads(os.environ.get("AW_LABELS", '{"whatsapp_click": "LwZBCJeTxcQdEPubrd0B"}'))  # Google Ads action "Whatsapp Lead"
NB = " "  # non-breaking: keeps ? : ; » on the same line as the word before (French typography)
BRAND = "voir.ma"
BRAND_LONG = "voir.ma by UVISION"
CUR = "fr"  # language of the page being built (set by each builder)

FACTS = {
    "name": "Centre Optique Uvision",
    "brand": "UVISION",
    "street": "58 Magasin, 1 Lot Ennaim II",
    "street_ar": "المحل 58، رقم 1 تجزئة النعيم 2",
    "city": "Meknès",
    "city_ar": "مكناس",
    "postcode": "50050",
    "region": "Fès-Meknès",
    "country": "MA",
    "lat": 33.8804816,
    "lng": -5.577022,
    "founded": "2024",
    "rating": "5,0",  # Google rating shown on the site; update if it changes
    "verified": "2026-12-02",  # date the facts below were last checked with the owner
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
    # French day, Arabic day, schema day, opening ranges
    "hours": [
        ("Lundi", "الاثنين", "Monday", [("10:00", "13:30"), ("15:30", "20:30")]),
        ("Mardi", "الثلاثاء", "Tuesday", [("10:00", "13:30"), ("15:30", "20:30")]),
        ("Mercredi", "الأربعاء", "Wednesday", [("10:00", "13:30"), ("15:30", "20:30")]),
        ("Jeudi", "الخميس", "Thursday", [("10:00", "13:30"), ("15:30", "20:30")]),
        ("Vendredi", "الجمعة", "Friday", [("10:00", "13:30"), ("15:30", "20:30")]),
        ("Samedi", "السبت", "Saturday", [("10:00", "14:00")]),
        ("Dimanche", "الأحد", "Sunday", []),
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
    return f'<svg class="i i--{name}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICONS[name].replace(chr(39), chr(34))}</svg>'


def badge(name):
    return f'<span class="badge">{icon(name)}</span>'


def fr(text):
    """French typography: non-breaking space before ? ! : ; ». No-op on Arabic pages."""
    return text if CUR == "ar" else re.sub(r" ([?!:;»])", NB + r"\1", text)


def ltr(text):
    """Numbers (phone, hours) inside Arabic text keep their left-to-right order."""
    return f'<span dir="ltr">{text}</span>'


def track_tag(r):
    if not (GA_ID or AW_ID):
        return ""
    labels = json.dumps(AW_LABELS).replace('"', "&quot;")
    return f'<script src="{r}assets/track.js" data-ga="{GA_ID}" data-aw="{AW_ID}" data-aw-labels="{labels}" defer></script>'


def wa(message):
    return f"https://wa.me/{FACTS['whatsapp']}?text={quote(message)}"


TEL = f"tel:{FACTS['phone_e164']}"
ADDRESS = f"{FACTS['street']}, {FACTS['city']} {FACTS['postcode']}"
ADDRESS_AR = f"{FACTS['street_ar']}، {FACTS['city_ar']} {FACTS['postcode']}"
INSTAGRAM = FACTS["social"][0]

# ---------------------------------------------------------------- interface words
UI = {
    "fr": {
        "html": "fr-MA", "og": "fr_MA", "dir": "ltr",
        "skip": "Aller au contenu", "info": "Infos pratiques", "strip": "Contrôle de la vue gratuit au magasin",
        "wa": "Écrire sur WhatsApp", "call": "Appeler", "call_n": "Appeler le {}", "contact": "Nous contacter",
        "note": "Nous répondons aux messages pendant les horaires d’ouverture. Vous pouvez aussi passer sans rendez-vous.",
        "see_also": "Voir aussi", "home": "Accueil", "crumbs": "Fil d’Ariane", "nav": "Navigation principale", "quick": "Contact rapide",
        "disclaimer": "UVISION est un magasin d’optique. Le contrôle de la vue proposé au magasin ne remplace pas une consultation médicale chez l’ophtalmologue.",
        "sections": "Rubriques", "follow": "Suivez-nous", "infos": "Informations",
        "legal": "Mentions légales", "privacy": "Politique de confidentialité",
        "copyright": "© {} voir.ma by UVISION, Meknès.", "zoom": "Photo du magasin", "close": "Fermer", "closed": "Fermé",
        "brand": "voir.ma by UVISION, centre optique — accueil", "google": "avis et itinéraire",
        "hello": "Bonjour UVISION, je souhaite un conseil.", "more": "En savoir plus", "directions": "Voir l’itinéraire",
        "og_alt": "La façade du magasin UVISION à Meknès, avec son enseigne rouge", "switch": ("ar", "ar-MA", "العربية", "النسخة العربية"),
        "rating": "{} sur 5 sur Google", "bar": ("WhatsApp", "Appeler", "Itinéraire"),
        "status": {"open": "Ouvert maintenant · jusqu’à {t}", "soon": "Ferme bientôt · à {t}", "closed": "Fermé · ouvre {d} à {t}",
                   "today": "aujourd’hui", "tomorrow": "demain",
                   "days": ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]},
    },
    "ar": {
        "html": "ar-MA", "og": "ar_MA", "dir": "rtl",
        "skip": "الانتقال إلى المحتوى", "info": "معلومات عملية", "strip": "فحص النظر بالمجان في المحل",
        "wa": "راسلونا على واتساب", "call": "اتصلوا بنا", "call_n": "اتصلوا على {}", "contact": "تواصلوا معنا",
        "note": "نجيب على الرسائل خلال أوقات العمل، ويمكنكم أيضاً المرور إلى المحل بدون موعد.",
        "see_also": "اطّلعوا أيضاً على", "home": "الرئيسية", "crumbs": "مسار التصفح", "nav": "القائمة الرئيسية", "quick": "تواصل سريع",
        "disclaimer": "UVISION محل نظارات وبصريات. فحص النظر في المحل لا يعوّض الاستشارة الطبية عند طبيب العيون.",
        "sections": "الأقسام", "follow": "تابعونا", "infos": "معلومات",
        "legal": "الإشعارات القانونية (بالفرنسية)", "privacy": "سياسة الخصوصية (بالفرنسية)",
        "copyright": "© {} voir.ma by UVISION، مكناس.", "zoom": "صورة المحل", "close": "إغلاق", "closed": "مغلق",
        "brand": "voir.ma by UVISION، مركز البصريات، الصفحة الرئيسية", "google": "التقييمات والطريق",
        "hello": "السلام عليكم UVISION، بغيت نصيحة.", "more": "اعرفوا المزيد", "directions": "الطريق إلى المحل",
        "og_alt": "واجهة محل UVISION في مكناس بلافتته الحمراء", "switch": ("fr", "fr-MA", "Français", "Version française"),
        "rating": "{} من 5 على Google", "bar": ("واتساب", "اتصال", "الطريق"),
        "status": {"open": "مفتوح الآن · حتى {t}", "soon": "يغلق قريباً · على {t}", "closed": "مغلق · نفتح {d} على {t}",
                   "today": "اليوم", "tomorrow": "غداً",
                   "days": ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]},
    },
}


def lang_of(slug):
    return "ar" if slug.startswith("ar/") else "fr"


def base(slug):
    return slug[3:] if slug.startswith("ar/") else slug


def twin(slug):
    """Same page in the other language, or None."""
    other = base(slug) if lang_of(slug) == "ar" else "ar/" + slug
    return other if other in PAGES else None


# ---------------------------------------------------------------- site map
# slug => (menu label, page title, meta description)
BLOG = "blog/"
GUIDE = BLOG + "choisir-lunettes-forme-visage/"
SOLEIL = BLOG + "lunettes-de-soleil-conduite/"
SIGNES = BLOG + "signes-controle-de-la-vue/"
FATIGUE = BLOG + "fatigue-oculaire-ecrans/"
BLEUE = BLOG + "lunettes-anti-lumiere-bleue/"
ENFANT = BLOG + "examen-de-vue-enfant/"
PROGRESSIFS = BLOG + "verres-progressifs-40-ans/"
POSTS = [PROGRESSIFS, ENFANT, BLEUE, FATIGUE, SIGNES, SOLEIL, GUIDE]  # newest first; each post is a page in PAGES
PAGES = {
    "": ("Accueil", "Opticien à Meknès, contrôle de la vue gratuit | UVISION",
         "Centre optique UVISION à Lot Ennaim II, Meknès : contrôle de la vue gratuit, lunettes de vue et de soleil, lentilles. Prix avant commande, dossier AMO préparé."),
    "lunettes-de-vue/": ("Lunettes de vue", "Lunettes de vue à Meknès | voir.ma by UVISION",
                         "Lunettes de vue à Meknès : venez avec votre ordonnance, UVISION vous aide à choisir monture et verres selon votre usage et votre budget. Dossier mutuelle préparé."),
    "lunettes-de-soleil/": ("Lunettes de soleil", "Lunettes de soleil à Meknès | voir.ma by UVISION",
                            "Lunettes de soleil à essayer au magasin UVISION à Meknès, avec un conseil selon votre usage : quotidien, conduite, vacances."),
    "lunettes-enfant/": ("Enfants", "Lunettes pour enfants à Meknès | voir.ma by UVISION",
                         "Lunettes pour enfants à Meknès : des montures à la taille de votre enfant, essayées et ajustées au magasin UVISION."),
    "lentilles-de-contact/": ("Lentilles", "Lentilles de contact à Meknès | voir.ma by UVISION",
                              "Lentilles de contact chez UVISION à Meknès : vente et adaptation sur ordonnance. Demandez la disponibilité de votre référence sur WhatsApp."),
    "offre-lunettes/": ("Offre lunettes", "Lunettes de vue complètes dès 440 DH à Meknès | UVISION",
        "Monture et verres simples compris dès 440 DH, contrôle de la vue gratuit sans obligation d’achat, pochette, chiffon et liquide offerts. Lot Ennaim II, Meknès."),
    "ar/offre-lunettes/": ("عرض النظارات", "نظارات طبية كاملة ابتداءً من 440 درهم في مكناس | UVISION",
        "الإطار والزجاج العادي ابتداءً من 440 درهم، فحص النظر بالمجان بدون إلزام بالشراء، ومعها هدايا. تجزئة النعيم 2، مكناس."),
    "examen-de-vue/": ("Contrôle de la vue", "Examen de vue à Meknès : contrôle gratuit | voir.ma by UVISION",
                       "Contrôle de la vue gratuit au magasin UVISION à Meknès, par notre optométriste : pour qui, comment ça se passe, et ce qu’il ne remplace pas."),
    "notre-boutique/": ("Le magasin", "UVISION Meknès : adresse, horaires, itinéraire (Lot Ennaim II)",
                        "Magasin UVISION au 58 Magasin, 1 Lot Ennaim II, Meknès : horaires d’ouverture, itinéraire Google Maps, photos, WhatsApp et téléphone 06 00 38 06 68."),
    "faq/": ("Questions", "Opticien Meknès : prix, mutuelle, ordonnance | Questions UVISION",
             "Réponses aux questions fréquentes sur UVISION à Meknès : ordonnance, contrôle de la vue gratuit, remboursement AMO et mutuelle, rendez-vous."),
    "remboursement-amo-mutuelle/": ("Remboursement AMO et mutuelle", "Remboursement lunettes Meknès : AMO, CNOPS, mutuelle | UVISION",
                                    "Remboursement de vos lunettes par la CNSS (AMO), la CNOPS, la CMIM ou votre mutuelle : ce qu’il faut apporter et les documents que UVISION prépare à Meknès."),
    "mentions-legales/": ("Mentions légales", "Mentions légales | voir.ma by UVISION",
                          "Mentions légales de voir.ma, site de UVISION, centre optique à Meknès : éditeur, hébergement, activité, contenus."),
    "politique-de-confidentialite/": ("Politique de confidentialité", "Politique de confidentialité | voir.ma by UVISION",
                                      ("Quelles données sont traitées sur voir.ma : aucun formulaire, clics comptés par Google sans cookie, cookie publicitaire seulement avec votre accord." if GA_ID or AW_ID else "Quelles données sont traitées sur voir.ma : aucun formulaire, aucun cookie, aucun traceur publicitaire.")),
    BLOG: ("Blog", "Blog lunettes : les conseils de votre opticien à Meknès | UVISION",
           "Les conseils de l’opticien UVISION à Meknès pour bien choisir vos lunettes : forme du visage, montures, verres, essayage."),
    SOLEIL: ("Lunettes de soleil pour conduire", "Lunettes de soleil pour conduire : comment bien choisir | UVISION",
             "Catégorie de filtre, teinte, polarisant, photochromique, monture : ce qu’il faut vérifier pour conduire avec des lunettes de soleil, et le soir."),
    GUIDE: ("Lunettes et forme du visage", "Lunettes selon la forme du visage : comment choisir | UVISION",
            "Visage rond, carré, ovale, en cœur ou long : les montures à essayer, comment trouver votre forme en une minute, et quoi vérifier à l’essayage."),
    SIGNES: ("Signes pour contrôler sa vue", "5 signes qu’il faut faire contrôler votre vue | UVISION Meknès",
             "Plisser les yeux, éloigner le téléphone, maux de tête en fin de journée : les signes qui demandent un contrôle de la vue, et ceux qui demandent l’ophtalmologue."),
    FATIGUE: ("Fatigue oculaire et écrans", "Fatigue oculaire devant les écrans : 7 solutions | UVISION Meknès",
              "Yeux qui piquent, vue qui se brouille en fin de journée : 7 réglages simples contre la fatigue oculaire devant l’écran, et quand consulter."),
    BLEUE: ("Lunettes anti-lumière bleue", "Lunettes anti-lumière bleue : arnaque ou efficaces ? | UVISION",
            "Ce que filtrent les verres anti-lumière bleue, ce que dit la revue Cochrane de 2023, et comment choisir des lunettes pour les écrans sans fausse promesse."),
    ENFANT: ("Examen de vue enfant", "Examen de vue enfant : quand le faire ? | UVISION Meknès",
             "Quand faire examiner les yeux de votre enfant, qui s’en charge, les signes à surveiller à la maison et à l’école, et comment choisir ses lunettes ensuite."),
    PROGRESSIFS: ("Verres progressifs à 40 ans", "Verres progressifs ou bifocaux à 40 ans : que choisir ? | UVISION",
                  "Lire devient difficile vers 40 ans ? Verres unifocaux, bifocaux ou progressifs : ce que fait chaque verre, l’adaptation aux progressifs, et comment choisir."),
    # Arabic pages
    "ar/blog/": ("المدونة", "مدونة النظارات: نصائح أوبتيك UVISION في مكناس | voir.ma",
                 "نصائح أوبتيك UVISION في مكناس لاختيار نظاراتكم جيداً: شكل الوجه، الإطارات، الزجاج، والتجربة في المحل."),
    "ar/" + SOLEIL: ("النظارات الشمسية للقيادة", "نظارات شمسية للقيادة: كيف تختارونها | UVISION",
                     "فئة العدسة، اللون، العدسات المستقطبة والفوتوكروميك، الإطار: ما يجب التحقق منه قبل القيادة بنظارات شمسية، نهاراً وعند الغروب."),
    "ar/" + SIGNES: ("علامات فحص النظر", "5 علامات تقول لكم إن وقت فحص النظر قد حان | UVISION",
                     "تضييق العينين، إبعاد الهاتف، ثقل الرأس آخر النهار: العلامات التي تستدعي فحص النظر، وتلك التي تستدعي طبيب العيون دون انتظار."),
    "ar/" + FATIGUE: ("تعب العين والشاشات", "تعب العين أمام الشاشات: 7 حلول | UVISION مكناس",
                      "عيون تحرق ونظر يضطرب آخر النهار: 7 تعديلات بسيطة ضد تعب العين أمام الشاشة، ومتى تستشيرون طبيب العيون."),
    "ar/" + BLEUE: ("نظارات الضوء الأزرق", "نظارات الضوء الأزرق: خدعة أم فعّالة؟ | UVISION",
                    "ما الذي يرشّحه زجاج الضوء الأزرق، وماذا تقول مراجعة Cochrane لسنة 2023، وكيف تختارون نظارات للشاشات دون وعود كاذبة."),
    "ar/" + ENFANT: ("فحص نظر الطفل", "فحص نظر الطفل: متى يكون؟ | UVISION مكناس",
                     "متى تفحصون عيني طفلكم، ومن يقوم بالفحص، والعلامات التي تراقبونها في البيت والمدرسة، وكيف تختارون نظارته بعد ذلك."),
    "ar/" + PROGRESSIFS: ("الزجاج التدريجي في سن الأربعين", "زجاج تدريجي أو ثنائي البؤرة في سن الأربعين؟ | UVISION",
                          "القراءة تصعب حوالي سن الأربعين؟ الزجاج أحادي البؤرة وثنائي البؤرة والتدريجي: ما يفعله كل نوع، التعوّد على التدريجي، وكيف تختارون."),
    "ar/" + GUIDE: ("النظارات وشكل الوجه", "نظارات طبية حسب شكل الوجه: كيف تختارون الإطار | UVISION",
                    "وجه مستدير أو مربع أو بيضاوي أو على شكل قلب أو طويل: الإطارات التي تجربونها، كيف تعرفون شكل وجهكم في دقيقة، وما تتحققون منه عند التجربة."),
    "ar/": ("الرئيسية", "أوبتيك في مكناس: نظارات وفحص النظر بالمجان | UVISION",
            "أوبتيك UVISION في تجزئة النعيم 2 بمكناس: فحص النظر بالمجان، نظارات طبية وشمسية، عدسات لاصقة. الثمن قبل الطلب، وملف AMO والتعاضدية نحضّره لكم."),
    "ar/lunettes-de-vue/": ("النظارات الطبية", "نظارات طبية في مكناس | voir.ma by UVISION",
                            "نظارات طبية في مكناس: أحضروا وصفتكم الطبية، ونساعدكم في UVISION على اختيار الإطار والزجاج حسب استعمالكم وميزانيتكم. ملف التعويض نحضّره لكم."),
    "ar/lunettes-de-soleil/": ("النظارات الشمسية", "نظارات شمسية في مكناس | voir.ma by UVISION",
                               "نظارات شمسية تجربونها في محل UVISION بمكناس، مع نصيحة حسب استعمالكم: كل يوم، القيادة، العطلة."),
    "ar/lunettes-enfant/": ("الأطفال", "نظارات الأطفال في مكناس | voir.ma by UVISION",
                            "نظارات للأطفال في مكناس: إطارات على مقاس طفلكم، نجربها ونضبطها في محل UVISION."),
    "ar/lentilles-de-contact/": ("العدسات اللاصقة", "عدسات لاصقة في مكناس | voir.ma by UVISION",
                                 "عدسات لاصقة عند UVISION في مكناس: بيع وتكييف بالوصفة الطبية. اسألونا على واتساب عن توفر مرجع عدساتكم."),
    "ar/examen-de-vue/": ("فحص النظر", "فحص النظر بالمجان في مكناس | voir.ma by UVISION",
                          "فحص النظر بالمجان في محل UVISION بمكناس عند أخصائي البصريات: لمن هو، كيف يتم، وما الذي لا يعوّضه."),
    "ar/notre-boutique/": ("المحل", "أوبتيك UVISION في تجزئة النعيم 2، مكناس: العنوان والأوقات",
                           "أوبتيك UVISION في المحل 58، تجزئة النعيم 2، مكناس: أوقات العمل، الطريق على Google Maps، صور المحل، واتساب والهاتف."),
    "ar/remboursement-amo-mutuelle/": ("التعويض من AMO والتعاضدية", "تعويض النظارات في مكناس: AMO، CNOPS، التعاضدية | UVISION",
                                       "تعويض نظاراتكم من CNSS (AMO) أو CNOPS أو CMIM أو التعاضدية: ما يجب إحضاره والوثائق التي يحضّرها لكم أوبتيك UVISION في مكناس."),
    "ar/faq/": ("أسئلة", "أوبتيك مكناس: الثمن، التعاضدية، الوصفة | أسئلة UVISION",
                "أجوبة عن الأسئلة الشائعة حول UVISION في مكناس: الوصفة الطبية، فحص النظر بالمجان، التعويض من AMO والتعاضدية، الموعد."),
}
NAV_FR = ["lunettes-de-vue/", "lunettes-de-soleil/", "lunettes-enfant/", "lentilles-de-contact/", "examen-de-vue/", "notre-boutique/", "faq/"]
NAV = {"fr": NAV_FR + [BLOG], "ar": ["ar/" + s for s in NAV_FR + [BLOG]]}
HOME = {"fr": "", "ar": "ar/"}
# Old addresses (first version of this site) that must keep working.
MOVED = {"mentions-legales.html": "mentions-legales/", "politique-de-confidentialite.html": "politique-de-confidentialite/"}

SERVICES = {
    "fr": [
        ("glasses", "Lunettes de vue", "lunettes-de-vue/", "Verres unifocaux ou progressifs, traitement anti-lumière bleue pour les écrans, montures de marque dont Cartier."),
        ("sun", "Lunettes de soleil", "lunettes-de-soleil/", "Des modèles à essayer au magasin, choisis selon votre usage : ville, conduite, vacances."),
        ("child", "Lunettes pour enfants", "lunettes-enfant/", "Des montures à la taille de votre enfant, choisies et ajustées ensemble."),
        ("lens", "Lentilles de contact", "lentilles-de-contact/", "Vente et adaptation sur ordonnance. Écrivez-nous pour savoir si votre référence est disponible."),
        ("eye", "Contrôle de la vue gratuit", "examen-de-vue/", "Par notre optométriste, au magasin, pour vérifier votre correction. Il ne remplace pas une consultation chez l’ophtalmologue."),
        ("tool", "Ajustement et réparation", "notre-boutique/", "Une monture qui glisse ou qui serre ? Nous la réglons sur place. Réparation selon l’état de la monture."),
    ],
    "ar": [
        ("glasses", "النظارات الطبية", "ar/lunettes-de-vue/", "زجاج أحادي البؤرة أو تقدّمي، فلتر الضوء الأزرق للشاشات، وإطارات من علامات معروفة منها Cartier."),
        ("sun", "النظارات الشمسية", "ar/lunettes-de-soleil/", "موديلات تجربونها في المحل، نختارها معكم حسب استعمالكم: المدينة، القيادة، العطلة."),
        ("child", "نظارات الأطفال", "ar/lunettes-enfant/", "إطارات على مقاس طفلكم، نختارها ونضبطها معاً."),
        ("lens", "العدسات اللاصقة", "ar/lentilles-de-contact/", "بيع وتكييف بالوصفة الطبية. راسلونا لتعرفوا إن كان مرجع عدساتكم متوفراً."),
        ("eye", "فحص النظر بالمجان", "ar/examen-de-vue/", "عند أخصائي البصريات في المحل، للتحقق من تصحيح نظركم. لا يعوّض الاستشارة عند طبيب العيون."),
        ("tool", "الضبط والإصلاح", "ar/notre-boutique/", "إطار ينزلق أو يضغط عليكم؟ نضبطه في عين المكان. والإصلاح حسب حالة الإطار."),
    ],
}

# FAQ, ordered by what customers worry about first (price, reimbursement, the free test).
# "{remb}" becomes a link to the reimbursement page; it is stripped from the FAQ schema.
FAQ = {
    "fr": [
        ("Combien coûtent des lunettes de vue chez UVISION ?", "Le prix dépend de la monture et des verres choisis selon votre ordonnance. Vous le connaissez au magasin, avant toute commande, et vous décidez ensuite. Pour une première idée, écrivez-nous sur WhatsApp ce que vous cherchez."),
        ("Mes lunettes sont-elles remboursées par l’AMO ou ma mutuelle ?", "Oui, selon votre couverture. Nous préparons au magasin le devis, la facture et la feuille de soins de votre dossier, quel que soit votre organisme : CNSS (AMO, AMO Tadamoun), CNOPS et ses mutuelles (MGPAP, OMFAM, Mutuelle de la Police, Mutuelle des Douanes), CMIM, ou une assurance santé (Wafa Assurance, AXA, RMA, Sanlam, AtlantaSanad, Allianz…). Le montant remboursé dépend de votre organisme. Apportez votre ordonnance et votre carte. {remb}"),
        ("Le contrôle de la vue est-il vraiment gratuit ?", "Oui. Notre optométriste contrôle votre vue gratuitement, et vous n’êtes pas obligé d’acheter ensuite. Ce contrôle n’est pas un examen médical : il ne remplace pas une consultation chez l’ophtalmologue."),
        ("Faut-il une ordonnance pour acheter des lunettes de vue ?", "Pour des lunettes de vue ou des lentilles, apportez votre ordonnance. Elle est aussi demandée pour un remboursement. Votre ordonnance est ancienne ? Faites d’abord contrôler votre vue gratuitement au magasin ; pour un examen médical des yeux, consultez un ophtalmologue."),
        ("Combien de temps pour avoir mes lunettes ?", "Le délai dépend des verres, car certains sont fabriqués selon votre ordonnance. Nous vous le confirmons avant la commande, en même temps que le prix."),
        ("Faut-il prendre rendez-vous ?", "Non. Passez pendant les horaires d’ouverture. Pour éviter d’attendre, écrivez-nous avant sur WhatsApp."),
        ("Où se trouve le magasin UVISION à Meknès ?", f"Au {ADDRESS}, à Lot Ennaim II. Le magasin est ouvert du lundi au vendredi de 10:00 à 13:30 et de 15:30 à 20:30, le samedi de 10:00 à 14:00, et fermé le dimanche. L’itinéraire Google Maps est sur la page « Le magasin »."),
        ("Proposez-vous des lunettes pour enfants ?", "Oui. Venez avec votre enfant et son ordonnance : il essaie les montures, et nous vérifions la taille, l’appui sur le nez et la tenue derrière les oreilles."),
        ("Quelles marques de montures avez-vous ?", "Des montures de marque, dont Cartier, pour hommes, femmes et enfants. Les modèles changent souvent : demandez-nous sur WhatsApp ce qui est en magasin, ou regardez notre Instagram."),
        ("Ma monture glisse ou me serre : que faire ?", "Passez au magasin, nous la réglons sur place. Pour une réparation, nous regardons d’abord la monture, puis nous vous disons ce qui est possible."),
        ("Peut-on commander en ligne ?", "Non. Le site sert à vous informer et à nous contacter. Le choix et la commande se font au magasin ou sur WhatsApp, une fois le prix et le délai confirmés."),
        ("Proposez-vous des verres unifocaux et progressifs à Meknès ?", "Oui. Nous proposons des verres unifocaux (une seule correction) et des verres progressifs (loin, intermédiaire et près dans un même verre). Le choix dépend de votre ordonnance et de ce que vous faites au quotidien. Nous vous expliquons les options et leur prix avant la commande."),
        ("Comment choisir des verres progressifs ?", "Apportez votre ordonnance et dites-nous ce que vous faites : lecture, travail, écran, conduite. Nous vous montrons les options proposées et nous vérifions la monture à l’essayage, car la tenue sur le nez compte pour le confort. Le prix et le délai vous sont confirmés avant toute commande."),
        ("Puis-je garder ma monture et ne changer que les verres ?", "Oui, nous refaisons les verres pour que vous gardiez votre monture. Apportez-la avec votre ordonnance : nous regardons si elle convient, puis nous vous confirmons le prix et le délai avant la commande."),
        ("Faites-vous des lunettes de soleil à ma vue (verres solaires correcteurs) ?", "Oui, nous réalisons des lunettes de soleil avec votre correction. Apportez votre ordonnance et dites-nous quand vous les portez. À l’essayage, nous vérifions avec vous que la monture convient, et nous vous confirmons le prix et le délai avant la commande."),
        ("Comment choisir des lunettes de soleil à Meknès ?", "Dites-nous quand vous les portez : au quotidien, pour conduire, en vacances. Vous les essayez au magasin et nous regardons avec vous la taille, la tenue et le style. Les modèles changent : écrivez-nous sur WhatsApp ce que vous cherchez."),
        ("Comment vérifier la protection UV de lunettes de soleil ?", "Demandez les caractéristiques de protection du modèle précis qui vous intéresse : nous vous montrons ce que le fabricant indique pour chaque paire. La protection n’est pas la même pour toutes les références."),
        ("Quelles lunettes de soleil pour conduire ?", "Parlez-nous de vos trajets : nous regardons ensemble la teinte et la monture. Demandez la protection indiquée par le fabricant avant de choisir. Une même paire ne convient pas à toutes les conditions de conduite."),
        ("Vendez-vous des lentilles de contact à Meknès ?", "Oui, nous vendons et adaptons des lentilles de contact sur ordonnance. Écrivez-nous la marque et le modèle que vous portez : nous vous disons si la référence est disponible, avant que vous vous déplaciez."),
        ("Faut-il une ordonnance pour des lentilles de contact ?", "Oui, les lentilles se choisissent sur ordonnance. Apportez-la, et dites-nous si vous portez déjà des lentilles. Le suivi médical de vos yeux reste chez l’ophtalmologue."),
        ("Les verres anti-lumière bleue suppriment-ils la fatigue visuelle ?", "Nous ne le promettons pas. Une revue Cochrane (2023) conclut que ces verres pourraient ne pas réduire la fatigue visuelle liée à l’ordinateur à court terme, par rapport à des verres sans filtre. Nous proposons l’option et nous vous l’expliquons, sans la présenter comme une solution garantie."),
        ("Avez-vous des lunettes pour travailler sur écran ?", "Nous proposons un traitement anti-lumière bleue parmi les options de verres. Il n’est pas indispensable à tout le monde : dites-nous combien d’heures vous passez devant l’écran, nous vous expliquons les options et leur prix avant de décider."),
        ("Comment choisir une monture selon la forme du visage ?", "La forme du visage donne des pistes, mais l’essayage décide : confort, tenue et style. Notre guide du blog présente les montures à essayer selon votre visage (rond, carré, ovale, en cœur, long). Venez en essayer plusieurs au magasin."),
        ("Que faut-il apporter pour une première visite ?", "Votre ordonnance si vous en avez une, votre carte d’assuré pour un dossier AMO ou mutuelle, et vos lunettes actuelles pour nous montrer ce qui vous gêne. Dites-nous aussi ce que vous faites : travail, lecture, écran, conduite."),
        ("Réparez-vous une monture cassée ?", "Cela dépend de l’état de la monture. Apportez vos lunettes : nous les regardons d’abord, puis nous vous disons ce qui est possible et à quelles conditions, avant d’intervenir."),
        ("Comment vous contacter avant de venir ?", "Appelez le 06 00 38 06 68 ou écrivez-nous sur WhatsApp, au même numéro. Dites-nous ce que vous cherchez (lunettes de vue, lunettes de soleil, enfants, lentilles) et, pour une référence précise, demandez si elle est disponible avant de vous déplacer."),
    ],
    "ar": [
        ("بكم ثمن النظارات الطبية عند UVISION؟", "الثمن يتعلق بالإطار والزجاج الذي تختارونه حسب وصفتكم الطبية. تعرفونه في المحل قبل أي طلب، ثم تقررون. ولفكرة أولية، اكتبوا لنا على واتساب ما تبحثون عنه."),
        ("هل تعوّض AMO أو التعاضدية نظاراتي؟", "نعم، حسب تغطيتكم. نحضّر لكم في المحل عرض الثمن والفاتورة وورقة العلاج لملفكم، أياً كانت الجهة: CNSS (AMO وAMO تضامن)، وCNOPS وتعاضدياتها (MGPAP، OMFAM، تعاضدية الشرطة، تعاضدية الجمارك)، وCMIM، أو تأمين صحي (Wafa Assurance، AXA، RMA، Sanlam، AtlantaSanad، Allianz…). مبلغ التعويض تحدده الجهة التي تغطيكم. أحضروا وصفتكم الطبية وبطاقتكم. {remb}"),
        ("هل فحص النظر بالمجان فعلاً؟", "نعم. يفحص أخصائي البصريات عندنا نظركم بالمجان، ولستم ملزمين بالشراء بعده. هذا الفحص ليس فحصاً طبياً، ولا يعوّض الاستشارة عند طبيب العيون."),
        ("هل أحتاج إلى وصفة طبية لشراء نظارات طبية؟", "للنظارات الطبية أو العدسات اللاصقة، أحضروا وصفتكم الطبية، وهي مطلوبة أيضاً للتعويض. وصفتكم قديمة؟ افحصوا نظركم أولاً بالمجان في المحل، أما الفحص الطبي للعينين فعند طبيب العيون."),
        ("كم من الوقت لأحصل على نظاراتي؟", "المدة تتعلق بالزجاج، لأن بعضه يُصنع حسب وصفتكم. نؤكدها لكم قبل الطلب، مع الثمن."),
        ("هل يجب أخذ موعد؟", "لا. مرّوا خلال أوقات العمل، ولتفادي الانتظار راسلونا قبلها على واتساب."),
        ("أين يوجد محل UVISION في مكناس؟", f"في {ADDRESS_AR}. المحل مفتوح من الاثنين إلى الجمعة من 10:00 إلى 13:30 ومن 15:30 إلى 20:30، ويوم السبت من 10:00 إلى 14:00، ومغلق يوم الأحد. تجدون الطريق على Google Maps في صفحة «المحل»."),
        ("هل لديكم نظارات للأطفال؟", "نعم. تعالوا مع طفلكم ووصفته الطبية: يجرّب الإطارات، ونتحقق من المقاس والارتكاز على الأنف والثبات خلف الأذنين."),
        ("ما هي علامات الإطارات المتوفرة؟", "إطارات من علامات معروفة، منها Cartier، للرجال والنساء والأطفال. الموديلات تتجدد باستمرار: اسألونا على واتساب عمّا هو موجود في المحل، أو شاهدوا حسابنا على إنستغرام."),
        ("إطاري ينزلق أو يضغط عليّ، ماذا أفعل؟", "مرّوا بالمحل ونضبطه لكم في عين المكان. أما الإصلاح، فننظر أولاً في الإطار، ثم نقول لكم ما الممكن."),
        ("هل يمكن الطلب عبر الإنترنت؟", "لا. هذا الموقع للتعريف بالمحل والتواصل معنا. الاختيار والطلب يتمّان في المحل أو عبر واتساب، بعد تأكيد الثمن والمدة."),
        ("هل تقترحون زجاجاً أحادي البؤرة وزجاجاً متدرجاً بمكناس؟", "نعم. نقترح زجاجاً أحادي البؤرة (تصحيح واحد) وزجاجاً متدرجاً (للبعيد والمتوسط والقريب في زجاج واحد). يتعلق الاختيار بوصفتكم وبما تفعلونه يومياً. نشرح لكم الخيارات وأثمنتها قبل الطلب."),
        ("كيف أختار نظارات بزجاج متدرج؟", "أحضروا وصفتكم الطبية وقولوا لنا ما تفعلونه: قراءة، عمل، شاشة، سياقة. نعرض عليكم الخيارات المتاحة ونتحقق من الإطار عند التجربة، لأن ثباته على الأنف يؤثر في الراحة. نؤكد لكم الثمن والمدة قبل أي طلب."),
        ("هل يمكنني الاحتفاظ بإطاري وتغيير الزجاج فقط؟", "نعم، نعيد صنع الزجاج لتحتفظوا بإطاركم. أحضروه مع وصفتكم الطبية: ننظر هل يناسب، ثم نؤكد لكم الثمن والمدة قبل الطلب."),
        ("هل تصنعون نظارات شمسية بتصحيح النظر (زجاج شمسي طبي)؟", "نعم، نصنع نظارات شمسية بتصحيحكم. أحضروا وصفتكم الطبية وقولوا لنا متى تستعملونها. نتحقق معكم عند التجربة من أن الإطار يناسب، ونؤكد الثمن والمدة قبل الطلب."),
        ("كيف أختار نظارات شمسية بمكناس؟", "قولوا لنا متى ترتدونها: يومياً، للسياقة أو في العطلة. تجرّبونها في المحل وننظر معكم في المقاس والثبات والأناقة. الموديلات تتجدد: اكتبوا لنا على واتساب ما تبحثون عنه."),
        ("كيف أتحقق من الحماية من الأشعة فوق البنفسجية في النظارات الشمسية؟", "اطلبوا خصائص الحماية للموديل الذي يهمكم بالتحديد: نعرض عليكم ما يذكره المصنّع لكل نظارة. الحماية ليست نفسها في كل المراجع."),
        ("أي نظارات شمسية تناسب السياقة؟", "حدثونا عن تنقلاتكم: ننظر معاً في لون الزجاج والإطار. اطلبوا الحماية التي يذكرها المصنّع قبل الاختيار. نظارة واحدة لا تناسب كل ظروف السياقة."),
        ("هل تبيعون العدسات اللاصقة بمكناس؟", "نعم، نبيع ونلائم العدسات اللاصقة بوصفة طبية. اكتبوا لنا العلامة والموديل الذي تستعملونه: نقول لكم هل المرجع متوفر قبل أن تتنقلوا."),
        ("هل أحتاج إلى وصفة طبية للعدسات اللاصقة؟", "نعم، تُختار العدسات اللاصقة بوصفة طبية. أحضروها، وقولوا لنا إن كنتم تستعملون العدسات من قبل. المتابعة الطبية لعيونكم تبقى عند طبيب العيون."),
        ("هل يزيل زجاج ترشيح الضوء الأزرق إجهاد العين؟", "لا نعد بذلك. خلصت مراجعة Cochrane (2023) إلى أن هذا الزجاج قد لا يقلل إجهاد العين المرتبط بالحاسوب على المدى القصير مقارنة بزجاج دون مرشح. نقترح هذا الخيار ونشرحه دون تقديمه كحل مضمون."),
        ("هل لديكم نظارات للعمل أمام الشاشة؟", "نقترح معالجة مضادة للضوء الأزرق ضمن خيارات الزجاج. ليست ضرورية للجميع: قولوا لنا كم ساعة تقضونها أمام الشاشة، ونشرح لكم الخيارات وأثمنتها قبل أن تقرروا."),
        ("كيف أختار إطاراً حسب شكل وجهي؟", "شكل الوجه يعطي أفكاراً، لكن التجربة هي الحاسمة: الراحة والثبات والأناقة. يعرض دليلنا في المدونة الإطارات التي تُجرَّب حسب الوجه (مستدير، مربع، بيضاوي، قلب، طويل). زورونا لتجربة عدة إطارات."),
        ("ماذا أحضر معي في أول زيارة؟", "وصفتكم الطبية إن وُجدت، وبطاقة التغطية لملف AMO أو التعاضدية، ونظاراتكم الحالية لتُرونا ما يزعجكم. وقولوا لنا ما تفعلونه: عمل، قراءة، شاشة، سياقة."),
        ("هل تصلحون إطاراً مكسوراً؟", "يتعلق الأمر بحالة الإطار. أحضروا نظاراتكم: ننظر فيها أولاً، ثم نقول لكم ما الممكن وبأي شروط، قبل أي تدخل."),
        ("كيف أتواصل معكم قبل الحضور؟", 'اتصلوا بالرقم <span dir="ltr">06 00 38 06 68</span> أو راسلونا على واتساب بالرقم نفسه. قولوا لنا ما تبحثون عنه (نظارات طبية، شمسية، للأطفال، عدسات)، ولمرجع محدد اسألوا عن توفره قبل التنقل.'),
    ],
}
REMB_LINK = {"fr": "Tout le détail : « Remboursement AMO et mutuelle ».", "ar": "كل التفاصيل في صفحة «التعويض من AMO والتعاضدية»."}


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
    home = link(HOME[lang_of(here)], here) if prefix is None else prefix
    cls = "brand brand--intro" if intro else "brand"
    return (
        f'<a class="{cls}" dir="ltr" href="{home}" aria-label="{UI[lang_of(here)]["brand"]}">{voir_svg()}'
        f'<span class="brand__by" aria-hidden="true">by <img src="{r}assets/img/uvision-mark.svg" width="6741" height="1620" alt=""></span></a>'
    )


def lang_switch(slug, cls="lang"):
    other = twin(slug)
    if other is None:
        return ""
    code, hl, label, title = UI[lang_of(slug)]["switch"]
    return f'<a class="{cls}" href="{link(other, slug)}" hreflang="{hl}" lang="{code}" title="{title}" data-lang-switch>{label}</a>'


def eye_chart(lines=("V", "O I", "R . M", "A B Y", "U V I S", "I O N")):
    rows = "".join(f"<span>{line}</span>" for line in lines)
    return f'<div class="chart" aria-hidden="true" dir="ltr">{rows}</div>'


def hours_rows(lang):
    rows = []
    for fr_day, ar_day, _en, ranges in FACTS["hours"]:
        value = ltr(" · ".join(f"{a}–{b}" for a, b in ranges)) if ranges else UI[lang]["closed"]
        rows.append(f'<tr><th scope="row">{fr_day if lang == "fr" else ar_day}</th><td>{value}</td></tr>')
    return "".join(rows)


def social_links(lang, cls="footer-social"):
    items = "".join(
        f'<li><a href="{url}" rel="noopener me">{icon(ic)}<span>{label} <span class="note-inline" dir="ltr">{handle}</span></span></a></li>'
        for label, url, handle, ic in FACTS["social"]
    )
    google = f'<li><a href="{FACTS["maps"]}" rel="noopener">{icon("star")}<span>Google <span class="note-inline">{UI[lang]["google"]}</span></span></a></li>'
    return f'<ul class="{cls}">{items}{google}</ul>'


def phone():
    return ltr(FACTS["phone_display"].replace(" ", NB))


def trust_row(lang):
    """Open-now status (filled in by app.js from the hours in <html data-hours>) + Google rating."""
    u = UI[lang]
    return (f'<p class="trust"><span class="status" data-open-status hidden></span>'
            f'<a class="rating" href="{FACTS["maps"]}" rel="noopener">{icon("star")}{u["rating"].format(ltr(FACTS["rating"]))}</a></p>')


def checklist(items):
    return '<ul class="checklist">' + "".join(f"<li>{icon('check')}<span>{fr(i)}</span></li>" for i in items) + "</ul>"


def cta_band(title, text, message, here):
    u = UI[lang_of(here)]
    return f"""
<section class="cta" aria-label="{u['contact']}"><div class="wrap"><div class="cta__card">
<h2>{fr(title)}</h2>
<p>{fr(text)}</p>
<div class="btns">
<a class="btn btn--wa" href="{wa(message)}" rel="noopener">{icon('chat')}{u['wa']}</a>
<a class="btn btn--light" href="{TEL}">{icon('phone')}{u['call_n'].format(phone())}</a>
</div>
<p class="note">{fr(u['note'])}</p>
</div></div></section>"""


def related(here, slugs):
    u = UI[lang_of(here)]
    cards = "".join(
        f'<li><a href="{link(s, here)}"><span>{PAGES[s][0]}</span>{icon("arrow")}</a></li>' for s in slugs
    )
    return f'<nav class="related wrap" aria-label="{u["see_also"]}"><h2>{u["see_also"]}</h2><ul>{cards}</ul></nav>'


# ---------------------------------------------------------------- structured data
def business():
    spec = []
    for _fr, _ar, en, ranges in FACTS["hours"]:
        for opens, closes in ranges:
            spec.append({"@type": "OpeningHoursSpecification", "dayOfWeek": en, "opens": opens, "closes": closes})
    return {
        "@type": "Optician",
        "@id": SITE + "#magasin",
        "name": FACTS["name"],
        "alternateName": [BRAND, BRAND_LONG, FACTS["brand"], "مركز البصريات UVISION"],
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
        "foundingDate": FACTS["founded"],
        "currenciesAccepted": "MAD",
        "contactPoint": [{"@type": "ContactPoint", "contactType": "customer service", "telephone": FACTS["phone_e164"],
                          "url": f"https://wa.me/{FACTS['whatsapp']}", "availableLanguage": ["fr", "ar"], "areaServed": "MA"}],
        "knowsAbout": ["lunettes de vue", "verres progressifs", "lunettes de soleil", "lunettes pour enfants", "lentilles de contact",
                       "contrôle de la vue", "remboursement AMO et mutuelle"],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Services de l’opticien",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "description": t, "url": SITE + s}} for _i, n, s, t in SERVICES["fr"]],
        },
    }


def graph(slug, extra=None):
    lang = lang_of(slug)
    title, desc = PAGES[slug][1], PAGES[slug][2]
    nodes = [
        {"@type": "WebSite", "@id": SITE + "#site", "url": SITE, "name": BRAND_LONG, "alternateName": BRAND, "inLanguage": ["fr-MA", "ar-MA"], "publisher": {"@id": SITE + "#magasin"}},
        {"@type": "WebPage", "@id": SITE + slug + "#page", "url": SITE + slug, "name": title, "description": desc, "inLanguage": UI[lang]["html"],
         "isPartOf": {"@id": SITE + "#site"}, "about": {"@id": SITE + "#magasin"}, "dateModified": TODAY},
    ]
    page = nodes[1]
    if base(slug) in ("", "notre-boutique/"):
        nodes.insert(0, business())
    if base(slug) == "":
        page["primaryImageOfPage"] = SITE + "assets/img/magasin-interieur-1024.jpg"
    elif slug != "ar/":
        home = HOME[lang]
        trail = [(UI[lang]["home"], home)] + ([(PAGES[parent(slug)][0], parent(slug))] if parent(slug) else []) + [(PAGES[slug][0], slug)]
        nodes.append({"@type": "BreadcrumbList", "@id": SITE + slug + "#ariane", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": SITE + u} for i, (n, u) in enumerate(trail, 1)]})
        page["breadcrumb"] = {"@id": SITE + slug + "#ariane"}
    nodes += extra or []
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": nodes}, ensure_ascii=False) + "</script>"


AUTHOR_TITLE = {"fr": "opticienne optométriste et contactologue", "ar": "أخصائية بصريات وقياس النظر والعدسات اللاصقة"}
AUTHOR_NAME = {"fr": "Hajar", "ar": "هاجر"}


def author(lang):
    return {"@type": "Person", "@id": SITE + "#hajar", "name": AUTHOR_NAME[lang], "alternateName": "Hajar",
            "jobTitle": AUTHOR_TITLE[lang], "worksFor": {"@id": SITE + "#magasin"}}


def faq_graph(slug, items):
    return {"@type": "FAQPage", "@id": SITE + slug + "#questions", "inLanguage": UI[lang_of(slug)]["html"], "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a.replace(" {remb}", ""))}} for q, a in items]}


def faq_html(items, here):
    """FAQ as <details>; {remb} becomes a link to the reimbursement page of the same language."""
    lang = lang_of(here)
    target = "remboursement-amo-mutuelle/" if lang == "fr" else "ar/remboursement-amo-mutuelle/"
    rl = f'<a href="{link(target, here)}">{REMB_LINK[lang]}</a>' if target != here else ""
    return "".join(f"<details><summary>{fr(q)}</summary><p>{fr(a).replace('{remb}', rl)}</p></details>" for q, a in items)


def service_graph(slug, name, text):
    return {"@type": "Service", "@id": SITE + slug + "#service", "name": name, "description": text, "url": SITE + slug,
            "provider": {"@id": SITE + "#magasin"}, "areaServed": {"@type": "City", "name": "Meknès"}}


# ---------------------------------------------------------------- page shell
def alternates(slug):
    other = twin(slug)
    if other is None:
        return ""
    fr_slug, ar_slug = (slug, other) if lang_of(slug) == "fr" else (other, slug)
    return (f'<link rel="alternate" hreflang="fr-MA" href="{SITE}{fr_slug}">\n'
            f'<link rel="alternate" hreflang="ar-MA" href="{SITE}{ar_slug}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{SITE}{fr_slug}">\n')


def head(slug, robots="index, follow, max-image-preview:large", extra="", title=None, desc=None, canonical=True):
    global CUR
    lang = lang_of(slug)
    CUR = lang
    u = UI[lang]
    r = rel(slug)
    title = title or PAGES[slug][1]
    desc = desc or PAGES[slug][2]
    can = f'<link rel="canonical" href="{SITE}{slug}">\n' + alternates(slug) if canonical else ""
    home = f' data-home="{lang}"' if canonical and slug in HOME.values() else ""
    other_og = "ar_MA" if lang == "fr" else "fr_MA"
    hours = json.dumps([[list(x) for x in ranges] for *_d, ranges in FACTS["hours"]]).replace('"', "&quot;")
    status = json.dumps(u["status"], ensure_ascii=False).replace('"', "&quot;")
    font = "readex-pro-arabic-wght" if lang == "ar" else "readex-pro-latin-wght"
    return f"""<!doctype html>
<html lang="{u['html']}" dir="{u['dir']}" data-wa="{FACTS['whatsapp']}" data-hours="{hours}" data-status="{status}"{home}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
{can}<meta name="theme-color" content="#CC0000">
<meta property="og:type" content="website">
<meta property="og:locale" content="{u['og']}">
<meta property="og:locale:alternate" content="{other_og}">
<meta property="og:site_name" content="{BRAND_LONG}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}{slug}">
<meta property="og:image" content="{share_img(slug)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{u['og_alt']}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{r}assets/img/voir-icon.svg" type="image/svg+xml">
<link rel="icon" href="{r}assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{r}assets/img/apple-touch-icon.png">
<link rel="manifest" href="{r}site.webmanifest">
<link rel="preload" href="{r}assets/fonts/{font}.woff2" as="font" type="font/woff2" crossorigin>
{extra}<link rel="stylesheet" href="{r}assets/styles.css">
<script src="{r}assets/app.js" defer></script>
{track_tag(r)}
</head>
<body>
<a class="skip" href="#contenu">{u['skip']}</a>
"""


def chrome_top(slug):
    lang = lang_of(slug)
    u = UI[lang]
    nav = "".join(
        f'<a href="{link(s, slug)}"{" aria-current=" + chr(34) + "page" + chr(34) if s == slug else ""}>{PAGES[s][0]}</a>' for s in NAV[lang]
    )
    exam = "examen-de-vue/" if lang == "fr" else "ar/examen-de-vue/"
    return f"""<aside class="strip" aria-label="{u['info']}"><div class="wrap">
<a href="{link(exam, slug)}">{u['strip']}</a>
<span class="strip__links"><a href="{TEL}">{phone()}</a><a href="{INSTAGRAM[1]}" rel="noopener">Instagram</a></span>
</div></aside>
<header class="header"><div class="wrap">
<span class="header__side">{lang_switch(slug)}</span>
{brand(slug, intro=(slug in HOME.values()))}
<a class="btn btn--wa btn--small" href="{wa(u['hello'])}" rel="noopener">WhatsApp</a>
</div>
<nav class="nav-mobile" aria-label="{u['nav']}"><div class="wrap">{nav}</div></nav>
</header>
"""


def chrome_bottom(slug, phonebar=True):
    lang = lang_of(slug)
    u = UI[lang]
    pages = "".join(f'<li><a href="{link(s, slug)}">{PAGES[s][0]}</a></li>' for s in NAV[lang])
    switch = lang_switch(slug, cls="")
    b_wa, b_call, b_map = u["bar"]
    bar = f"""<nav class="phonebar" aria-label="{u['quick']}">
<p class="phonebar__status" data-open-status hidden></p>
<a class="btn btn--wa" href="{wa(u['hello'])}" rel="noopener">{icon('chat')}{b_wa}</a>
<a class="btn btn--line" href="{TEL}">{icon('phone')}{b_call}</a>
<a class="btn btn--line" href="{FACTS['maps']}" rel="noopener">{icon('pin')}{b_map}</a>
</nav>""" if phonebar else ""
    addr = ADDRESS if lang == "fr" else ADDRESS_AR
    return f"""<footer class="footer"><div class="wrap">
<div>
<p class="footer__brand" dir="ltr"><img src="{rel(slug)}assets/img/voir-logo-white.svg" width="472" height="120" alt="voir.ma"><span>by <img src="{rel(slug)}assets/img/uvision-mark-white.svg" width="6741" height="1620" alt="UVISION"></span></p>
<p>{FACTS['name']}<br>{addr}<br><a href="{TEL}">{phone()}</a></p>
<p>{fr(u['disclaimer'])}</p>
</div>
<div><h2>{u['sections']}</h2><ul>{pages}</ul></div>
<div><h2>{u['follow']}</h2>{social_links(lang)}</div>
<div><h2>{u['infos']}</h2><ul>
{f'<li>{switch}</li>' if switch else ''}
<li><a href="{link('mentions-legales/', slug)}">{u['legal']}</a></li>
<li><a href="{link('politique-de-confidentialite/', slug)}">{u['privacy']}</a></li>
</ul></div>
<p class="note copyright">{u['copyright'].format(date.today().year)}</p>
</div></footer>
<dialog class="zoom-dialog" data-zoom-dialog aria-label="{u['zoom']}"><form method="dialog"><button class="btn btn--small zoom-dialog__close" type="submit">{u['close']}</button></form><div data-zoom-slot></div></dialog>
{bar}
</body>
</html>
"""


def parent(slug):
    up = slug.rstrip("/").rpartition("/")[0] + "/"
    return up if up in PAGES and up not in HOME.values() else None


def crumbs(slug):
    u = UI[lang_of(slug)]
    up = parent(slug)
    mid = f'<li><a href="{link(up, slug)}">{PAGES[up][0]}</a></li>' if up else ""
    return f'<nav class="crumbs" aria-label="{u["crumbs"]}"><ol><li><a href="{link(HOME[lang_of(slug)], slug)}">{u["home"]}</a></li>{mid}<li aria-current="page">{PAGES[slug][0]}</li></ol></nav>'


def page_hero(slug, pill, h1, lead, message, art):
    u = UI[lang_of(slug)]
    return f"""
<section class="hero hero--page" aria-labelledby="titre"><div class="wrap"><div class="hero__card">
<div>
{crumbs(slug)}
<span class="pill">{pill}</span>
<h1 id="titre">{fr(h1)}</h1>
<p class="lead">{fr(lead)}</p>
<div class="btns btns--hero">
<a class="btn btn--wa" href="{wa(message)}" rel="noopener">{icon('chat')}{u['wa']}</a>
<a class="btn btn--line" href="{TEL}">{icon('phone')}{u['call']}</a>
</div>
</div>
<div class="hero__art">{art}</div>
</div></div></section>"""


def write(slug, html):
    target = ROOT / (slug + "index.html" if slug.endswith("/") or slug == "" else slug)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html)


# ---------------------------------------------------------------- home
HOME_TEXT = {
    "fr": {
        "pill": "Centre optique indépendant",
        "h1": "Votre opticien à Meknès, des lunettes choisies avec vous",
        "lead": "À Lot Ennaim II, notre optométriste contrôle votre vue gratuitement, puis nous choisissons avec vous vos lunettes. Prix confirmé avant la commande, dossier AMO et mutuelle préparé au magasin.",
        "msg": "Bonjour UVISION, je souhaite un conseil pour choisir mes lunettes.",
        "extra": '<p class="note" lang="ar" dir="rtl">كتب لينا فالواتساب ولا دوز للمحل، فحص النظر بالمجان.</p>',
        "alt_in": "L’intérieur du magasin UVISION à Meknès : murs de montures, comptoir et carrelage noir et blanc",
        "alt_out": "La façade du magasin UVISION à Meknès, avec son enseigne rouge",
        "zoom": " (agrandir)",
        "facts_label": "En bref",
        "facts": [("eye", "Contrôle de la vue gratuit", "au magasin"), ("chat", "Dossier AMO et mutuelle", "préparé au magasin"),
                  ("tool", "Ajustement", "de votre monture sur place"), ("calendar", "Ouvert du lundi au samedi", "à Meknès")],
        "s_pill": "Services", "s_h2": "Lunettes, lentilles et contrôle de la vue à Meknès",
        "s_lead": "Vous essayez les montures, nous vous expliquons les verres, et vous décidez une fois le prix connu.",
        "steps_h2": "Vos lunettes en trois étapes",
        "steps": [("Écrivez-nous ou passez", "Dites-nous ce que vous cherchez : vue, soleil, enfant, lentilles."),
                  ("Essayez et choisissez", "Nous vérifions avec vous le confort et la tenue de la monture, et vous expliquons les options de verres."),
                  ("Un prix clair avant de commander", "Verres, prix et délai vous sont confirmés avant toute commande. Nous préparons aussi les papiers pour votre AMO ou votre mutuelle.")],
        "m_pill": "Le magasin", "m_h2": "Adresse et horaires du magasin",
        "m_hours": "Ouvert du lundi au vendredi de 10:00 à 13:30 et de 15:30 à 20:30, le samedi de 10:00 à 14:00. Fermé le dimanche.",
        "m_all": "Tous les horaires",
        "r_pill": "Avis", "r_h2": "Ce que disent nos clients",
        "r_lead": "Nos clients nous notent 5,0 sur 5 sur Google. Lisez leurs avis, puis regardez nos montures sur Instagram.",
        "r_google": "Lire les avis sur Google", "r_insta": "Voir notre Instagram",
        "q_pill": "Questions", "q_h2": "Questions fréquentes", "q_all": "Toutes les questions",
    },
    "ar": {
        "pill": "مركز بصريات مستقل",
        "h1": "محل نظارات في مكناس يختار معكم نظاراتكم",
        "lead": "في تجزئة النعيم 2، يفحص أخصائي البصريات عندنا نظركم بالمجان، ثم نختار معكم نظاراتكم. الثمن مؤكَّد قبل الطلب، وملف AMO والتعاضدية نحضّره لكم في المحل.",
        "msg": "السلام عليكم UVISION، بغيت نصيحة باش نختار النضاضر ديالي.",
        "extra": '<p class="note">كتب لينا فالواتساب ولا دوز للمحل، فحص النظر بالمجان.</p>',
        "alt_in": "داخل محل UVISION في مكناس: جدران الإطارات، والكونطوار، وأرضية بمربعات سوداء وبيضاء",
        "alt_out": "واجهة محل UVISION في مكناس بلافتته الحمراء",
        "zoom": " (تكبير)",
        "facts_label": "باختصار",
        "facts": [("eye", "فحص النظر بالمجان", "في المحل"), ("chat", "ملف AMO والتعاضدية", "نحضّره لكم في المحل"),
                  ("tool", "ضبط الإطار", "في عين المكان"), ("calendar", "مفتوح من الاثنين إلى السبت", "في مكناس")],
        "s_pill": "خدماتنا", "s_h2": "نظارات، عدسات لاصقة وفحص النظر في مكناس",
        "s_lead": "تجربون الإطارات، ونشرح لكم أنواع الزجاج، وتقررون بعد أن تعرفوا الثمن.",
        "steps_h2": "نظاراتكم في ثلاث خطوات",
        "steps": [("راسلونا أو مرّوا عندنا", "قولوا لنا ماذا تبحثون عنه: نظارات طبية، شمسية، للأطفال، أو عدسات لاصقة."),
                  ("جرّبوا واختاروا", "نتحقق معكم من راحة الإطار وثباته، ونشرح لكم خيارات الزجاج."),
                  ("ثمن واضح قبل الطلب", "نؤكد لكم الزجاج والثمن والمدة قبل أي طلب، ونحضّر أيضاً أوراق التعويض لـAMO أو للتعاضدية.")],
        "m_pill": "المحل", "m_h2": "عنوان المحل وأوقات العمل",
        "m_hours": "مفتوح من الاثنين إلى الجمعة من 10:00 إلى 13:30 ومن 15:30 إلى 20:30، ويوم السبت من 10:00 إلى 14:00. مغلق يوم الأحد.",
        "m_all": "كل أوقات العمل",
        "r_pill": "التقييمات", "r_h2": "ماذا يقول زبناؤنا",
        "r_lead": "يقيّمنا زبناؤنا بـ5 من 5 على Google. اقرأوا تقييماتهم، ثم شاهدوا إطاراتنا على إنستغرام.",
        "r_google": "اقرأوا التقييمات على Google", "r_insta": "شاهدوا حسابنا على إنستغرام",
        "q_pill": "أسئلة", "q_h2": "أسئلة شائعة", "q_all": "كل الأسئلة",
    },
}


def build_home(lang):
    s = HOME[lang]
    head(s)  # sets CUR before any text is formatted
    t, u, r = HOME_TEXT[lang], UI[lang], rel(s)
    tiles = "".join(
        f'<li><a class="tile" href="{link(href, s)}">{badge(i)}<h3>{name}</h3><p>{fr(p)}</p><span class="tile__more">{u["more"]} {icon("arrow")}</span></a></li>'
        for i, name, href, p in SERVICES[lang]
    )
    faq_teaser = faq_html(FAQ[lang][:4], s)
    remb = "remboursement-amo-mutuelle/" if lang == "fr" else "ar/remboursement-amo-mutuelle/"
    facts = "".join(
        (f'<li>{badge(i)}<a href="{link(remb, s)}"><strong>{a}</strong> {b}</a></li>' if i == "chat" else f"<li>{badge(i)}<span><strong>{a}</strong> {b}</span></li>")
        for i, a, b in t["facts"])
    addr = ADDRESS if lang == "fr" else ADDRESS_AR
    preload = (
        f'<link rel="preload" as="image" type="image/webp" '
        f'imagesrcset="{r}assets/img/magasin-interieur-640.webp 640w, {r}assets/img/magasin-interieur-1024.webp 1024w" '
        'imagesizes="(min-width: 60rem) 34rem, 100vw" fetchpriority="high">\n' + graph(s, [faq_graph(s, FAQ[lang][:4])]) + "\n"
    )
    store = "notre-boutique/" if lang == "fr" else "ar/notre-boutique/"
    faq = "faq/" if lang == "fr" else "ar/faq/"
    html = head(s, extra=preload) + chrome_top(s) + f"""
<main id="contenu">
<section class="hero" aria-labelledby="titre"><div class="wrap"><div class="hero__card">
<div>
<span class="pill">{t['pill']}</span>
<h1 id="titre">{fr(t['h1'])}</h1>
<p class="lead">{fr(t['lead'])}</p>
{trust_row(lang)}
<div class="btns btns--hero">
<a class="btn btn--wa" href="{wa(t['msg'])}" rel="noopener">{icon('chat')}{u['wa']}</a>
<a class="btn btn--line" href="{TEL}">{icon('phone')}{u['call_n'].format(phone())}</a>
</div>
<p class="note">{fr(u['note'])}</p>
{t['extra']}
</div>
<div class="hero__photo"><a class="zoom" href="{r}assets/img/magasin-interieur-1024.jpg" data-zoom data-alt="{t['alt_in']}">{picture("magasin-interieur", [640, 1024], "(min-width: 60rem) 34rem, 100vw", t['alt_in'], s, eager=True, w=1024, h=575)}</a>{ix.hero_glasses()}</div>
</div></div></section>

<section class="facts" aria-label="{t['facts_label']}"><div class="wrap"><ul>
{facts}
</ul></div></section>

<section id="services" aria-labelledby="services-titre"><div class="wrap">
<span class="pill">{t['s_pill']}</span>
<h2 id="services-titre">{t['s_h2']}</h2>
<p class="lead">{fr(t['s_lead'])}</p>
<ul class="tiles">{tiles}</ul>
</div></section>

{ix.finder_section(wa, lang)}<p class="wrap guide-link"><a href="{link(HOME[lang] + GUIDE, HOME[lang])}">{"Le guide complet : comment trouver la forme de votre visage et quoi vérifier à l’essayage" if lang == "fr" else "الدليل الكامل: كيف تعرفون شكل وجهكم وما تتحققون منه عند التجربة"}</a></p>

<section id="comment" aria-labelledby="comment-titre"><div class="wrap"><div class="steps__card">
<h2 id="comment-titre">{t['steps_h2']}</h2>
<ol>
{"".join(f"<li><h3>{fr(a)}</h3><p>{fr(b)}</p></li>" for a, b in t['steps'])}
</ol>
</div></div></section>

<section id="magasin" aria-labelledby="magasin-titre"><div class="wrap store">
<div class="gallery">
<a class="zoom" href="{r}assets/img/magasin-facade-1080.jpg" data-zoom data-alt="{t['alt_out']}">{picture("magasin-facade", [640, 1080], "(min-width: 60rem) 34rem, 100vw", t['alt_out'] + t['zoom'], s, w=1080, h=840)}</a>
</div>
<div>
<span class="pill">{t['m_pill']}</span>
<h2 id="magasin-titre">{fr(t['m_h2'])}</h2>
<address><ul class="contact-list">
<li>{icon('pin')}<span>{addr}</span></li>
<li>{icon('phone')}<a href="{TEL}">{phone()}</a></li>
<li>{icon('instagram')}<a href="{INSTAGRAM[1]}" rel="noopener">Instagram : <span dir="ltr">{INSTAGRAM[2]}</span></a></li>
</ul></address>
<p class="note">{fr(t['m_hours'])}</p>
<div class="btns"><a class="btn" href="{FACTS['maps']}" rel="noopener">{icon('pin')}{u['directions']}</a><a class="btn btn--line" href="{link(store, s)}">{t['m_all']}</a></div>
</div>
</div></section>

{ix.builder_section(FACTS['whatsapp'], lang)}

<section aria-labelledby="avis-titre"><div class="wrap"><div class="reviews__card">
<div><span class="pill">{t['r_pill']}</span><h2 id="avis-titre">{t['r_h2']}</h2>
<p class="lead">{fr(t['r_lead'])}</p></div>
<div class="btns btns--stack">
<a class="btn" href="{FACTS['maps']}" rel="noopener">{icon('star')}{t['r_google']}</a>
<a class="btn btn--line" href="{INSTAGRAM[1]}" rel="noopener">{icon('instagram')}{t['r_insta']}</a>
</div>
</div></div></section>

<section id="questions" class="faq" aria-labelledby="questions-titre"><div class="wrap">
<span class="pill">{t['q_pill']}</span>
<h2 id="questions-titre">{t['q_h2']}</h2>
{faq_teaser}
<p><a class="more" href="{link(faq, s)}">{t['q_all']} {icon('arrow')}</a></p>
</div></section>
</main>
""" + chrome_bottom(s)
    write(s, html)


# ---------------------------------------------------------------- service pages
# Questions reused from FAQ (same order in fr and ar) on each service page; visible only, FAQPage schema stays on /faq/.
SERVICE_FAQ = {"lunettes-de-vue/": [0, 1, 11, 13, 4], "lunettes-de-soleil/": [14, 15, 16, 17],
               "lunettes-enfant/": [7, 3, 1, 5], "lentilles-de-contact/": [18, 19, 1], "examen-de-vue/": [2, 5, 23, 3]}


def build_service(slug, pill, h1, lead, message, art, body_sections, cta, related_slugs, service_name, faq=None):
    sections = "".join(body_sections)
    extra = [service_graph(slug, service_name, PAGES[slug][2])]
    picked = [FAQ[lang_of(slug)][i] for i in SERVICE_FAQ.get(base(slug), [])]
    if picked and not faq:
        title = "Questions fréquentes" if lang_of(slug) == "fr" else "أسئلة شائعة"
        sections += f'<section class="faq" aria-labelledby="questions-titre"><div class="wrap"><h2 id="questions-titre">{title}</h2>{faq_html(picked, slug)}</div></section>'
    if faq:
        title = "Questions fréquentes" if lang_of(slug) == "fr" else "أسئلة شائعة"
        sections += f'<section class="faq" aria-labelledby="questions-titre"><div class="wrap"><h2 id="questions-titre">{title}</h2>{faq_html(faq, slug)}</div></section>'
        extra.append(faq_graph(slug, faq))
    html = head(slug, extra=graph(slug, extra) + "\n") + chrome_top(slug) + f"""
<main id="contenu">
{page_hero(slug, pill, h1, lead, message, art)}
{sections}
{cta_band(*cta, slug)}
{related(slug, related_slugs)}
</main>
""" + chrome_bottom(slug)
    write(slug, html)


def section(title, inner, cls="", anchor=""):
    aid = f' id="{anchor}"' if anchor else ""
    return f'<section class="block {cls}"{aid}><div class="wrap"><h2>{fr(title)}</h2>{inner}</div></section>'


def steps(items):
    lis = "".join(f"<li><h3>{fr(t)}</h3><p>{fr(p)}</p></li>" for t, p in items)
    return f'<div class="steps__card"><ol>{lis}</ol></div>'


def art_frames(shapes, colour="rouge"):
    frames = "".join(ix.frame_svg(s, "frame draw") for s in shapes)
    return f'<div class="art" data-colour="{colour}">{eye_chart()}<div class="art__frames">{frames}</div></div>'


def set_lang(lang):
    global CUR
    CUR = lang


def build_services_fr():
    set_lang("fr")
    build_service(
        "lunettes-de-vue/", "Lunettes de vue", "Lunettes de vue à Meknès",
        "Venez avec votre ordonnance. Nous regardons vos usages (écran, conduite, lecture), vous essayez les montures, puis nous vous expliquons les verres possibles et leur prix avant toute commande.",
        "Bonjour UVISION, j’ai une ordonnance et je cherche des lunettes de vue.",
        art_frames(["rectangulaire", "ronde"], "noir"),
        [
            section("Comment ça se passe", steps([
                ("Venez avec votre ordonnance", "Si vous avez d’anciennes lunettes, apportez-les aussi."),
                ("Parlez-nous de vos journées", "Écran, conduite, lecture, travail manuel : l’usage oriente le choix des verres."),
                ("Essayez plusieurs montures", "Nous vérifions avec vous le confort, la taille et la tenue sur le visage."),
                ("Recevez une explication claire", "Options de verres, prix et délai vous sont donnés avant toute commande."),
            ]), "block--steps"),
            ix.lenses_section("fr"),
            section("Bon à savoir", checklist([
                "Les modèles disponibles changent : écrivez-nous pour savoir ce qui est en magasin en ce moment.",
                "Les prix dépendent de la monture et des verres. Nous vous donnons un prix précis au magasin, selon votre ordonnance, avec le devis et la facture pour votre remboursement.",
                "Le contrôle de la vue au magasin est gratuit. Il ne remplace pas une consultation chez l’ophtalmologue.",
            ])),
        ],
        ("Une question sur vos lunettes de vue ?", "Envoyez-nous un message : dites-nous ce que vous cherchez, nous vous répondons simplement.", "Bonjour UVISION, j’ai une question sur les lunettes de vue."),
        [GUIDE, PROGRESSIFS, "examen-de-vue/", "lunettes-enfant/"], "Lunettes de vue",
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
        ["lunettes-de-vue/", SOLEIL, GUIDE, "notre-boutique/"], "Lunettes de soleil",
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
        [ENFANT, "lunettes-de-vue/", "examen-de-vue/", "notre-boutique/"], "Lunettes pour enfants",
    )
    build_service(
        "lentilles-de-contact/", "Lentilles", "Lentilles de contact à Meknès",
        "UVISION vend et adapte des lentilles de contact à Meknès, sur ordonnance. Dites-nous ce que vous portez déjà : nous vous disons si votre référence est disponible.",
        "Bonjour UVISION, je cherche des lentilles de contact.",
        f'<div class="art">{eye_chart(("L", "E N", "T I L", "L E S", "voir"))}<div class="art__lens">{ix.lens_demo("fr")}</div></div>',
        [
            section("Pour bien commencer", steps([
                ("Apportez votre ordonnance", "Les lentilles se choisissent sur prescription."),
                ("Dites-nous votre rythme", "Tous les jours ou de temps en temps : le type de lentille n’est pas le même."),
                ("Demandez la disponibilité", "Les références en magasin changent : écrivez-nous avant de vous déplacer."),
            ]), "block--steps"),
            section("Bon à savoir", checklist([
                "Nous vous montrons comment poser, retirer et entretenir vos lentilles. Le suivi médical de vos yeux reste chez l’ophtalmologue.",
                "Envoyez-nous la marque et le modèle de vos lentilles actuelles : nous vous disons si nous pouvons vous les proposer.",
            ])),
        ],
        ("Vous cherchez une référence de lentilles ?", "Envoyez-nous la marque et le modèle : nous vous répondons pendant les horaires d’ouverture.", "Bonjour UVISION, je cherche des lentilles de contact."),
        ["lunettes-de-vue/", "examen-de-vue/", "faq/"], "Lentilles de contact",
    )
    build_service(
        "examen-de-vue/", "Contrôle de la vue gratuit", "Examen de vue à Meknès : contrôle gratuit au magasin",
        "Notre optométriste contrôle votre vue gratuitement, au magasin UVISION à Meknès. Vous vérifiez votre correction avant de choisir vos lunettes, sans obligation d’achat.",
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
        ("Faire contrôler votre vue", "Écrivez-nous pour savoir quand passer, ou venez sans rendez-vous pendant les horaires d’ouverture.", "Bonjour UVISION, je souhaite faire contrôler ma vue."),
        ["lunettes-de-vue/", "lunettes-enfant/", "notre-boutique/"], "Contrôle de la vue gratuit",
    )


def build_services_ar():
    set_lang("ar")
    build_service(
        "ar/lunettes-de-vue/", "النظارات الطبية", "نظارات طبية في مكناس",
        "أحضروا وصفتكم الطبية. ننظر معكم في استعمالكم (الشاشة، القيادة، القراءة)، تجربون الإطارات، ثم نشرح لكم أنواع الزجاج الممكنة وثمنها قبل أي طلب.",
        "السلام عليكم UVISION، عندي وصفة ديال الطبيب وبغيت نضاضر ديال الشوف.",
        art_frames(["rectangulaire", "ronde"], "noir"),
        [
            section("كيف تتم العملية", steps([
                ("أحضروا وصفتكم الطبية", "وإذا كانت لديكم نظارات قديمة، أحضروها أيضاً."),
                ("حدّثونا عن يومكم", "الشاشة، القيادة، القراءة، العمل اليدوي: الاستعمال هو الذي يوجّه اختيار الزجاج."),
                ("جرّبوا عدة إطارات", "نتحقق معكم من الراحة والمقاس والثبات على الوجه."),
                ("شرح واضح", "خيارات الزجاج والثمن والمدة نعطيها لكم قبل أي طلب."),
            ]), "block--steps"),
            ix.lenses_section("ar"),
            section("معلومات مفيدة", checklist([
                "الموديلات المتوفرة تتجدد: راسلونا لتعرفوا ما هو موجود في المحل الآن.",
                "الثمن يتعلق بالإطار والزجاج. نعطيكم ثمناً دقيقاً في المحل حسب وصفتكم، مع عرض الثمن والفاتورة لملف التعويض.",
                "فحص النظر في المحل بالمجان، ولا يعوّض الاستشارة عند طبيب العيون.",
            ])),
        ],
        ("لديكم سؤال عن النظارات الطبية؟", "أرسلوا لنا رسالة وقولوا لنا ماذا تبحثون عنه، ونجيبكم بكل بساطة.", "السلام عليكم UVISION، عندي سؤال على نضاضر الشوف."),
        ["ar/" + GUIDE, "ar/" + PROGRESSIFS, "ar/examen-de-vue/", "ar/lunettes-enfant/"], "Lunettes de vue",
    )
    build_service(
        "ar/lunettes-de-soleil/", "النظارات الشمسية", "نظارات شمسية في مكناس",
        "تبحثون عن نظارات شمسية في مكناس؟ قولوا لنا متى تلبسونها، فنريكم موديلات مناسبة وتجربونها في المحل.",
        "السلام عليكم UVISION، كنقلب على نضاضر ديال الشمس.",
        art_frames(["aviateur", "papillon"], "dore"),
        [
            section("اختاروا حسب استعمالكم", checklist([
                "كل يوم: إطار خفيف ومريح تلبسونه طويلاً بدون إزعاج.",
                "للقيادة: حدّثونا عن تنقلاتكم، ونختار معاً لون الزجاج المناسب لكم.",
                "للعطلة والهواء الطلق: إطار ثابت يغطي العينين جيداً.",
            ])),
            section("ما نتحقق منه معكم", checklist([
                "الحماية التي يذكرها المصنّع لكل موديل: نريكم إياها.",
                "مقاس الإطار وثباته على وجهكم.",
                "الشكل: نظارة تحبون لبسها.",
            ]), "block--mist"),
        ],
        ("تبحثون عن موديل معيّن؟", "اكتبوا لنا ما يعجبكم: الشكل، اللون، الميزانية. ونقول لكم ما يمكننا اقتراحه.", "السلام عليكم UVISION، كنقلب على نضاضر ديال الشمس."),
        ["ar/lunettes-de-vue/", "ar/" + SOLEIL, "ar/" + GUIDE, "ar/notre-boutique/"], "Lunettes de soleil",
    )
    build_service(
        "ar/lunettes-enfant/", "الأطفال", "نظارات للأطفال في مكناس",
        "طفلكم يحتاج إلى نظارات؟ تعالوا معاً إلى المحل في مكناس. نختار له إطاراً على مقاسه، يرتاح فيه.",
        "السلام عليكم UVISION، بغيت نضاضر للطفل ديالي.",
        art_frames(["ronde", "ovale"], "rouge"),
        [
            section("حضّروا زيارتكم", steps([
                ("أحضروا الوصفة الطبية", "وصفة طفلكم تُستعمل لتحضير الزجاج."),
                ("تعالوا معه", "يجب تجربة الإطار: المقاس، والارتكاز على الأنف، والثبات خلف الأذنين."),
                ("اتركوه يعطي رأيه", "الطفل يلبس عن طيب خاطر نظارات اختارها بنفسه."),
            ]), "block--steps"),
            section("بعد الشراء", '<p class="lead">نظارات الأطفال تتحرك وتختلّ. مرّوا بالمحل، فنفحص الإطار ونضبطه كلما أمكن.</p><p class="note">للفحص الطبي لعيني طفلكم، استشيروا طبيب العيون.</p>', "block--mist"),
        ],
        ("سؤال يخص طفلكم؟", "قولوا لنا عمره وما تبحثون عنه، ونجيبكم بكل بساطة.", "السلام عليكم UVISION، بغيت نضاضر للطفل ديالي."),
        ["ar/" + ENFANT, "ar/lunettes-de-vue/", "ar/examen-de-vue/", "ar/notre-boutique/"], "Lunettes pour enfants",
    )
    build_service(
        "ar/lentilles-de-contact/", "العدسات اللاصقة", "عدسات لاصقة في مكناس",
        "تبيع UVISION العدسات اللاصقة في مكناس وتكيّفها حسب الوصفة الطبية. قولوا لنا ما تلبسونه حالياً، ونخبركم إن كان مرجعكم متوفراً.",
        "السلام عليكم UVISION، كنقلب على لونتيات (عدسات لاصقة).",
        f'<div class="art">{eye_chart(("L", "E N", "T I L", "L E S", "voir"))}<div class="art__lens">{ix.lens_demo("ar")}</div></div>',
        [
            section("للبداية الصحيحة", steps([
                ("أحضروا وصفتكم الطبية", "العدسات اللاصقة تُختار حسب الوصفة."),
                ("حدّثونا عن إيقاعكم", "كل يوم أو من حين لآخر: نوع العدسة ليس هو نفسه."),
                ("اسألوا عن التوفر", "المراجع في المحل تتغير، فراسلونا قبل أن تتنقلوا."),
            ]), "block--steps"),
            section("معلومات مفيدة", checklist([
                "نريكم كيف تضعون العدسات وتنزعونها وتعتنون بها. أما المتابعة الطبية لعينيكم فتبقى عند طبيب العيون.",
                "أرسلوا لنا علامة وموديل عدساتكم الحالية، ونقول لكم إن كنا نوفرها.",
            ])),
        ],
        ("تبحثون عن مرجع عدسات لاصقة؟", "أرسلوا لنا العلامة والموديل، ونجيبكم خلال أوقات العمل.", "السلام عليكم UVISION، كنقلب على لونتيات (عدسات لاصقة)."),
        ["ar/lunettes-de-vue/", "ar/examen-de-vue/", "ar/faq/"], "Lentilles de contact",
    )
    build_service(
        "ar/examen-de-vue/", "فحص النظر بالمجان", "فحص النظر بالمجان في مكناس",
        "يفحص أخصائي البصريات عندنا نظركم بالمجان في محل UVISION بمكناس. تتحققون من تصحيح نظركم قبل اختيار نظاراتكم، وبدون أي التزام بالشراء.",
        "السلام عليكم UVISION، بغيت ندير فحص النظر.",
        f'<div class="art art--chart">{eye_chart(("E", "F P", "T O Z", "L P E D", "voir.ma"))}</div>',
        [
            section("لمن هذا الفحص؟", checklist([
                "ترون أقل من قبل، من بعيد أو من قريب.",
                "عمر نظاراتكم عدة سنوات.",
                "تقودون كثيراً أو تعملون أمام الشاشة.",
                "تريدون فحص نظر طفلكم.",
            ])),
            section("كيف يتم الفحص", steps([
                ("راسلونا أو اتصلوا بنا", "لتعرفوا أفضل وقت للمرور."),
                ("تعالوا إلى المحل", "مع نظاراتكم الحالية وآخر وصفة طبية إن وُجدت."),
                ("نشرح لكم النتيجة", "بكلمات بسيطة، وبدون أي التزام بالشراء."),
            ]) + '<p class="note">يقوم بهذا الفحص أخصائي البصريات عندنا. هو ليس فحصاً طبياً، ولا يعوّض الاستشارة عند طبيب العيون.</p>', "block--steps"),
        ],
        ("افحصوا نظركم", "راسلونا لتعرفوا متى تمرّون، أو تعالوا بدون موعد خلال أوقات العمل.", "السلام عليكم UVISION، بغيت ندير فحص النظر."),
        ["ar/lunettes-de-vue/", "ar/lunettes-enfant/", "ar/notre-boutique/"], "Contrôle de la vue gratuit",
    )


REMB = {
    "fr": dict(
        pill="Remboursement", h1="Remboursement de vos lunettes à Meknès : AMO, CNOPS, mutuelle",
        lead="Vous avez une couverture santé ? Nous préparons au magasin les documents de votre dossier de remboursement, quel que soit votre organisme. Le montant remboursé dépend de votre organisme et de votre contrat.",
        msg="Bonjour UVISION, j’ai une question sur le remboursement de mes lunettes (AMO / mutuelle).",
        bring_h="Ce qu’il faut apporter",
        bring=["Votre ordonnance, pour des lunettes de vue ou des lentilles.", "Votre carte d’assuré ou d’adhérent : CNSS, CNOPS, mutuelle ou assurance.", "Le formulaire de votre organisme, s’il vous en a remis un."],
        prep_h="Ce que nous préparons pour vous",
        prep=[("Le devis", "Le prix de la monture et des verres, confirmé avant la commande."), ("La facture", "Détaillée, une fois vos lunettes prêtes."), ("La feuille de soins", "Remplie pour la partie opticien, à joindre à votre dossier.")],
        org_h="Organismes concernés",
        org=["CNSS : AMO, AMO Tadamoun", "CNOPS et ses mutuelles : MGPAP, OMFAM, Mutuelle de la Police, Mutuelle des Douanes", "CMIM", "Assurances santé : Wafa Assurance, AXA, RMA, Sanlam, AtlantaSanad, Allianz…", "Votre organisme n’est pas dans la liste ? Nous préparons aussi votre dossier : demandez-nous."],
        know_h="Bon à savoir",
        know=["Le montant remboursé et le délai de remboursement dépendent de votre organisme et de votre contrat : lui seul peut vous les donner.", "Le dépôt du dossier se fait ensuite auprès de votre organisme, selon ses règles.", "Le contrôle de la vue au magasin est gratuit, mais il ne remplace pas l’ordonnance demandée pour un remboursement."],
        faq=[("Préparez-vous le dossier pour toutes les mutuelles ?", "Oui. Nous préparons le devis, la facture et la feuille de soins quel que soit votre organisme : CNSS, CNOPS, CMIM, mutuelle ou assurance santé."),
             ("Combien vais-je être remboursé ?", "Cela dépend de votre organisme et de votre contrat, et lui seul peut vous donner ce montant. Nous vous remettons le devis avant la commande : vous pouvez le lui présenter pour savoir ce qui sera pris en charge."),
             ("Faut-il une ordonnance pour être remboursé ?", "Oui, les organismes demandent l’ordonnance pour rembourser des lunettes de vue ou des lentilles. Le contrôle de la vue gratuit au magasin ne la remplace pas.")],
        cta=("Une question sur votre remboursement ?", "Dites-nous votre organisme sur WhatsApp : nous vous disons quoi apporter.", "Bonjour UVISION, j’ai une question sur le remboursement de mes lunettes (AMO / mutuelle)."),
        related=["lunettes-de-vue/", "examen-de-vue/", "faq/"]),
    "ar": dict(
        pill="التعويض", h1="تعويض نظاراتكم في مكناس: AMO‏، CNOPS‏، التعاضدية",
        lead="لديكم تغطية صحية؟ نحضّر لكم في المحل وثائق ملف التعويض، أياً كانت الجهة التي تغطيكم. مبلغ التعويض يتعلق بهذه الجهة وبعقدكم.",
        msg="السلام عليكم UVISION، عندي سؤال على التعويض ديال النضاضر (AMO / التعاضدية).",
        bring_h="ما يجب إحضاره",
        bring=["وصفتكم الطبية، للنظارات الطبية أو العدسات اللاصقة.", "بطاقة التأمين أو الانخراط: CNSS، CNOPS، التعاضدية أو التأمين.", "استمارة الجهة التي تغطيكم، إذا سلّمتكم واحدة."],
        prep_h="ما نحضّره لكم",
        prep=[("عرض الثمن (الديفي)", "ثمن الإطار والزجاج، مؤكَّد قبل الطلب."), ("الفاتورة", "مفصّلة، عندما تكون نظاراتكم جاهزة."), ("ورقة العلاج", "نملأ الجزء الخاص بأخصائي النظارات، لتضيفوها إلى ملفكم.")],
        org_h="الجهات المعنية",
        org=["CNSS: AMO وAMO تضامن", "CNOPS وتعاضدياتها: MGPAP، OMFAM، تعاضدية الشرطة، تعاضدية الجمارك", "CMIM", "التأمينات الصحية: Wafa Assurance، AXA، RMA، Sanlam، AtlantaSanad، Allianz…", "جهتكم غير موجودة في اللائحة؟ نحضّر ملفكم أيضاً، فقط اسألونا."],
        know_h="معلومات مفيدة",
        know=["مبلغ التعويض ومدته يتعلقان بالجهة التي تغطيكم وبعقدكم، وهي وحدها من يمكنها إخباركم بهما.", "إيداع الملف يتم بعد ذلك لدى الجهة التي تغطيكم، حسب قواعدها.", "فحص النظر في المحل بالمجان، لكنه لا يعوّض الوصفة الطبية المطلوبة للتعويض."],
        faq=[("هل تحضّرون الملف لكل التعاضديات؟", "نعم. نحضّر عرض الثمن والفاتورة وورقة العلاج أياً كانت الجهة: CNSS، CNOPS، CMIM، التعاضدية أو التأمين الصحي."),
             ("كم سأُعوَّض؟", "يتعلق ذلك بالجهة التي تغطيكم وبعقدكم، وهي وحدها من يمكنها إخباركم بالمبلغ. نسلّمكم عرض الثمن قبل الطلب، فيمكنكم تقديمه لها لمعرفة ما ستتحمّله."),
             ("هل يجب أن تكون عندي وصفة طبية للتعويض؟", "نعم، الجهات تطلب الوصفة الطبية لتعويض النظارات الطبية أو العدسات اللاصقة. فحص النظر بالمجان في المحل لا يعوّضها.")],
        cta=("سؤال عن التعويض؟", "قولوا لنا على واتساب ما هي الجهة التي تغطيكم، ونخبركم بما يجب إحضاره.", "السلام عليكم UVISION، عندي سؤال على التعويض ديال النضاضر (AMO / التعاضدية)."),
        related=["ar/lunettes-de-vue/", "ar/examen-de-vue/", "ar/faq/"]),
}


def build_remboursement():
    for lang in ("fr", "ar"):
        set_lang(lang)
        t = REMB[lang]
        slug = "remboursement-amo-mutuelle/" if lang == "fr" else "ar/remboursement-amo-mutuelle/"
        build_service(
            slug, t["pill"], t["h1"], t["lead"], t["msg"],
            f'<div class="art art--chart">{eye_chart(("A", "M O", "C N S S", "C N O P S", "voir.ma"))}</div>',
            [section(t["bring_h"], checklist(t["bring"])),
             section(t["prep_h"], steps(t["prep"]), "block--steps"),
             section(t["org_h"], checklist(t["org"]), "block--mist"),
             section(t["know_h"], checklist(t["know"]))],
            t["cta"], t["related"], "Préparation du dossier de remboursement AMO et mutuelle", faq=t["faq"],
        )


STORE_TEXT = {
    "fr": {
        "pill": "Le magasin", "h1": "La boutique UVISION à Lot Ennaim II, Meknès",
        "lead": "Le magasin UVISION vous accueille à Meknès. Vous pouvez y essayer les montures, faire contrôler votre vue gratuitement, faire régler vos lunettes et préparer votre dossier de remboursement.",
        "msg": "Bonjour UVISION, je souhaite passer au magasin.",
        "alt_out": "La façade du magasin UVISION à Meknès, avec son enseigne rouge", "alt_in": "L’intérieur du magasin UVISION : murs de montures, comptoir et carrelage",
        "zoom": " (agrandir)", "h_h2": "Horaires d’ouverture", "h_cap": "Horaires du magasin UVISION",
        "h_note": "Les horaires peuvent changer pendant le Ramadan et les jours fériés : écrivez-nous avant de vous déplacer.",
        "at": "Au magasin",
        "m_h2": "Plan d’accès", "m_btn": "Afficher la carte Google", "m_title": "Carte Google Maps du magasin UVISION à Meknès",
        "m_note": "La carte est chargée depuis Google seulement si vous cliquez : Google peut alors déposer ses cookies.",
        "list": ["Contrôle de la vue, gratuit", "Essayage des montures de vue et de soleil", "Ajustement de votre monture",
                 "Réparation, selon l’état de la monture", "Lentilles de contact, sur ordonnance", "Dossier AMO et mutuelle : devis, facture, feuille de soins"],
    },
    "ar": {
        "pill": "المحل", "h1": "محل UVISION في تجزئة النعيم 2، مكناس",
        "lead": "يستقبلكم محل UVISION في مكناس. يمكنكم فيه تجربة الإطارات، وفحص نظركم بالمجان، وضبط نظاراتكم، وتحضير ملف التعويض.",
        "msg": "السلام عليكم UVISION، بغيت ندوز للمحل.",
        "alt_out": "واجهة محل UVISION في مكناس بلافتته الحمراء", "alt_in": "داخل محل UVISION: جدران الإطارات والكونطوار",
        "zoom": " (تكبير)", "h_h2": "أوقات العمل", "h_cap": "أوقات عمل محل UVISION",
        "h_note": "قد تتغير الأوقات في رمضان وأيام العطل، فراسلونا قبل أن تتنقلوا.",
        "at": "في المحل",
        "m_h2": "الخريطة", "m_btn": "عرض خريطة Google", "m_title": "خريطة Google لمحل UVISION في مكناس",
        "m_note": "لا تُحمَّل الخريطة من Google إلا إذا ضغطتم، وقد يضع Google حينها ملفات تعريف الارتباط (cookies).",
        "list": ["فحص النظر، بالمجان", "تجربة الإطارات الطبية والشمسية", "ضبط إطاركم",
                 "الإصلاح، حسب حالة الإطار", "العدسات اللاصقة، بالوصفة الطبية", "ملف AMO والتعاضدية: عرض الثمن، الفاتورة، ورقة العلاج"],
    },
}


def build_store(lang):
    slug = "notre-boutique/" if lang == "fr" else "ar/notre-boutique/"
    set_lang(lang)
    t, u, r = STORE_TEXT[lang], UI[lang], rel(slug)
    addr = ADDRESS if lang == "fr" else f'{ADDRESS_AR}<br><span class="note-inline" dir="ltr">{ADDRESS}</span>'
    rel_slugs = ["lunettes-de-vue/", "examen-de-vue/", "faq/"]
    html = head(slug, extra=graph(slug) + "\n") + chrome_top(slug) + f"""
<main id="contenu">
<section class="hero hero--page" aria-labelledby="titre"><div class="wrap"><div class="hero__card">
<div>
{crumbs(slug)}
<span class="pill">{t['pill']}</span>
<h1 id="titre">{fr(t['h1'])}</h1>
<p class="lead">{fr(t['lead'])}</p>
{trust_row(lang)}
<address><ul class="contact-list">
<li>{icon('pin')}<span>{addr}</span></li>
<li>{icon('phone')}<a href="{TEL}">{phone()}</a></li>
<li>{icon('chat')}<a href="{wa(t['msg'])}" rel="noopener">WhatsApp : {phone()}</a></li>
<li>{icon('instagram')}<a href="{INSTAGRAM[1]}" rel="noopener">Instagram : <span dir="ltr">{INSTAGRAM[2]}</span></a></li>
</ul></address>
<div class="btns"><a class="btn" href="{FACTS['maps']}" rel="noopener">{icon('pin')}{u['directions']}</a></div>
</div>
<div class="gallery">
<a class="zoom" href="{r}assets/img/magasin-facade-1080.jpg" data-zoom data-alt="{t['alt_out']}">{picture("magasin-facade", [640, 1080], "(min-width: 60rem) 24rem, 66vw", t['alt_out'] + t['zoom'], slug, eager=True, w=1080, h=840)}</a>
<a class="zoom zoom--small" href="{r}assets/img/magasin-interieur-1024.jpg" data-zoom data-alt="{t['alt_in']}">{picture("magasin-interieur", [640, 1024], "(min-width: 60rem) 12rem, 33vw", t['alt_in'] + t['zoom'], slug, w=1024, h=575)}</a>
</div>
</div></div></section>

<section class="block" aria-labelledby="horaires-titre"><div class="wrap store-hours">
<div>
<h2 id="horaires-titre">{t['h_h2']}</h2>
<table class="hours"><caption class="visually-hidden">{t['h_cap']}</caption><tbody>{hours_rows(lang)}</tbody></table>
<p class="note">{fr(t['h_note'])}</p>
</div>
<div>
<h2>{t['at']}</h2>
{checklist(t['list'])}
</div>
</div></section>

<section class="block" aria-labelledby="carte-titre"><div class="wrap">
<h2 id="carte-titre">{t['m_h2']}</h2>
<div class="map" data-map="https://maps.google.com/maps?q={FACTS['lat']},{FACTS['lng']}&amp;z=17&amp;hl={lang}&amp;output=embed" data-title="{t['m_title']}">
<a class="btn btn--line" href="{FACTS['maps']}" rel="noopener" data-map-load>{icon('pin')}{t['m_btn']}</a>
<p class="note">{fr(t['m_note'])}</p>
</div>
</div></section>

{fact_sheet(lang)}

{ix.builder_section(FACTS['whatsapp'], lang)}
{related(slug, rel_slugs if lang == 'fr' else ['ar/' + s for s in rel_slugs])}
</main>
""" + chrome_bottom(slug)
    write(slug, html)


# ---------------------------------------------------------------- articles: summary, outline, line illustrations
SVG_LINE = 'viewBox="{}" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'


def paras(*xs):
    return "".join(f"<p>{fr(x)}</p>" for x in xs)


def faq_block(title, items, here):
    return f'<section class="faq" id="questions" aria-labelledby="questions-titre"><div class="wrap"><h2 id="questions-titre">{title}</h2>{faq_html(items, here)}</div></section>'


# Article photos from Pexels (free licence, credit shown). Files: assets/img/article-<key>-{640,1024}.{jpg,webp}, -partage.jpg (1200x630).
PHOTOS = {
    "blog/lunettes-de-soleil-conduite/": ("soleil", 2304794, "Alex Qian",
        "Un conducteur porte des lunettes de soleil, vu dans le rétroviseur intérieur pendant un trajet",
        "سائق يرتدي نظارات شمسية، يظهر في المرآة الداخلية للسيارة أثناء الطريق"),
    "blog/choisir-lunettes-forme-visage/": ("visage", 1627639, "Francesco Paggiaro",
        "Des montures de lunettes métalliques rangées dans un présentoir",
        "إطارات نظارات معدنية مصفوفة في عارضة"),
    "blog/signes-controle-de-la-vue/": ("signes", 5996748, "Pavel Danilyuk",
        "Une paire de lunettes posée sur un tableau d’anneaux utilisé pour tester la vue",
        "نظارات موضوعة على لوحة حلقات تُستعمل لقياس النظر"),
    "blog/fatigue-oculaire-ecrans/": ("fatigue", 6345335, "Kaboompics",
        "Un jeune homme se frotte les yeux sous ses lunettes, devant son ordinateur portable",
        "شاب يفرك عينيه تحت نظاراته أمام حاسوبه المحمول"),
    "blog/lunettes-anti-lumiere-bleue/": ("bleue", 35208, "Pixabay",
        "Un bureau avec un écran d’ordinateur, un clavier, une tasse et des lunettes posées sur un carnet",
        "مكتب عليه شاشة حاسوب ولوحة مفاتيح وكوب ونظارات فوق دفتر"),
    "blog/examen-de-vue-enfant/": ("enfant", 8083726, "RDNE Stock project",
        "Une petite fille qui porte des lunettes, en plein air",
        "طفلة ترتدي نظارات في الهواء الطلق"),
    "blog/verres-progressifs-40-ans/": ("progressifs", 267642, "Pixabay",
        "Des lunettes de lecture posées sur un livre ouvert",
        "نظارات قراءة موضوعة على كتاب مفتوح"),
}


def share_img(slug):
    ph = PHOTOS.get(base(slug))
    return SITE + (f"assets/img/article-{ph[0]}-partage.jpg" if ph else "assets/img/partage-1200x630.jpg")


def article_photo(slug):
    ph = PHOTOS.get(base(slug))
    if not ph:
        return ""
    key, pid, who, alt_fr, alt_ar = ph
    lang = lang_of(slug)
    alt = alt_fr if lang == "fr" else alt_ar
    credit = "Photo" if lang == "fr" else "صورة"
    shape = {"soleil": "aviateur", "visage": "ronde", "signes": "rectangulaire", "fatigue": "carree",
             "bleue": "rectangulaire", "enfant": "ronde", "progressifs": "papillon"}.get(key, "ovale")
    glasses = f'<div class="article-photo__glasses" aria-hidden="true">{ix.frame_svg(shape, "frame frame--float draw c-rouge")}</div>'
    return (f'<figure class="article-photo"><div class="article-photo__frame">{picture("article-" + key, [640, 1024], "(min-width: 48rem) 38rem, 100vw", alt, slug, w=1024, h=682)}{glasses}</div>'
            f'<figcaption>{credit}{NB if lang == "fr" else ""}: <a href="https://www.pexels.com/photo/{pid}/" rel="noopener">{who}</a> / Pexels</figcaption></figure>')


def article_intro(lang, summary, parts, published, story="", slug=""):
    """'In short' + a clickable outline of the article; parts are (anchor, title, html)."""
    short, outline = {"fr": ("En bref", "Dans cet article"), "ar": ("باختصار", "في هذا المقال")}[lang]
    items = "".join(f"<li>{fr(x)}</li>" for x in summary)
    toc = "".join(f'<li><a href="#{anchor}">{fr(title)}</a></li>' for anchor, title, _h in parts)
    pub, upd, by = {"fr": ("Publié le", "mis à jour le", "Par"), "ar": ("نُشر في", "آخر تحديث", "بقلم")}[lang]
    dates = (f'<p class="post-dates">{pub} <time datetime="{published}">{DMY(published)}</time> · '
             f'{upd} <time datetime="{TODAY}">{DMY(TODAY)}</time> · {by} {AUTHOR_NAME[lang]}{"،" if lang == "ar" else ","} {AUTHOR_TITLE[lang]}</p>')
    story = f'<p class="article-intro__story">{fr(story)}</p>' if story else ""
    return (f'<section class="article-intro" aria-label="{short}"><div class="wrap">{dates}{story}{article_photo(slug)}<div class="article-intro__card">'
            f'<div><h2>{short}</h2><ul class="article-intro__sum">{items}</ul></div>'
            f'<nav class="toc" aria-label="{outline}"><h2>{outline}</h2><ol>{toc}</ol></nav></div></div></section>')


def illu(svg, caption):
    return f'<figure class="illu">{svg}<figcaption>{fr(caption)}</figcaption></figure>'


def illu_faces(caption):
    """Five face outlines (oval, round, square, heart, long), red dashes = the width to compare."""
    return illu(f"""<svg {SVG_LINE.format("0 0 520 150")}>
<ellipse cx="60" cy="75" rx="32" ry="44"/><circle cx="160" cy="75" r="38"/><rect x="226" y="35" width="68" height="80" rx="16"/>
<path d="M326 45Q358 28 390 45Q396 78 370 104Q358 118 358 118Q358 118 346 104Q320 78 326 45Z"/><ellipse cx="458" cy="75" rx="27" ry="52"/>
<path d="M47 66h7M66 66h7M145 66h8M167 66h8M244 66h8M268 66h8M342 60h8M366 60h8M446 64h6M464 64h6"/>
<path class="acc" stroke-dasharray="4 6" d="M20 82H100M114 82H206M216 82H304M316 46H400M422 82H494M458 14V136"/>
</svg>""", caption)


def illu_categories(caption):
    """Lens categories 0 to 4, darker and darker; 4 carries the crossed-out car."""
    lenses = "".join(
        f'<rect x="{20 + i * 100}" y="24" width="70" height="52" rx="18" fill="currentColor" fill-opacity="{o}"/>'
        f'<text x="{55 + i * 100}" y="108" fill="currentColor" stroke="none" font-size="20" font-weight="700" text-anchor="middle">{i}</text>'
        for i, o in enumerate((0, 0.1, 0.3, 0.55, 0.85))
    )
    return illu(f"""<svg {SVG_LINE.format("0 0 520 160")}>{lenses}
<path d="M436 146v-9l7-9h24l7 9v9z"/><circle cx="445" cy="147" r="3"/><circle cx="465" cy="147" r="3"/>
<path class="acc" stroke-width="3" d="M430 124L480 154"/>
</svg>""", caption)


def illu_road(caption):
    """Low sun straight in the windscreen: road to the horizon, mirror, steering wheel."""
    return illu(f"""<svg {SVG_LINE.format("0 0 480 230")}>
<path d="M24 28Q240 6 456 28L468 176Q240 192 12 176Z"/><path d="M240 17V27"/><rect x="214" y="27" width="52" height="15" rx="6"/>
<path d="M40 120H440M40 120Q90 100 140 120M330 120Q385 102 440 120"/><path d="M168 178L234 120M312 178L246 120"/>
<path stroke-dasharray="7 9" d="M240 174V126"/>
<circle class="acc" cx="330" cy="110" r="15"/><path class="acc" d="M330 84V75M352 92l7-7M308 92l-7-7M357 110h10M303 110h-10"/>
<path d="M150 230A90 90 0 0 1 330 230M205 230A35 35 0 0 1 275 230"/>
</svg>""", caption)


GUIDE_INTRO = {
    "fr": dict(summary=[
        "Trouvez la forme de votre visage avec une photo de face : comparez le front, les pommettes et la mâchoire, puis la longueur et la largeur.",
        "Chaque forme a ses montures à essayer en premier : des angles pour un visage rond, des courbes pour un visage carré.",
        "À l’essayage, la largeur, la place des yeux et l’appui sur le nez comptent plus que la forme.",
        "Votre ordonnance oriente aussi le choix : forte myopie, verres progressifs, lunettes d’enfant.",
    ], illu="Les cinq formes de visage du guide, de gauche à droite : ovale, rond, carré, cœur, long. Les traits rouges marquent la largeur à comparer."),
    "ar": dict(summary=[
        "اعرفوا شكل وجهكم بصورة من الأمام: قارنوا الجبهة وعظام الخدين والفك، ثم الطول بالعرض.",
        "لكل شكل إطارات تجربونها أولاً: الزوايا للوجه المستدير، والخطوط المستديرة للوجه المربع.",
        "عند التجربة، العرض وموضع العينين والارتكاز على الأنف أهم من الشكل.",
        "وصفتكم الطبية توجّه الاختيار أيضاً: قصر النظر القوي، الزجاج التقدّمي، ونظارات الأطفال.",
    ], illu="أشكال الوجه الخمسة في هذا الدليل، من اليسار إلى اليمين: بيضاوي، مستدير، مربع، على شكل قلب، طويل. الخطوط الحمراء تبيّن العرض الذي تقارنونه."),
}


# ---------------------------------------------------------------- guide: frames by face shape (French + Arabic)
GUIDE_TEXT = {
    "fr": dict(
        # key from ix.FACES (same advice as the frame finder), card heading, how to recognise it, why these frames
        faces=[
            ("ovale", "Visage ovale", "Front et mâchoire de largeur proche, pommettes un peu plus larges, visage un peu plus long que large.",
             "Presque tout vous va. Le vrai critère est la taille : une monture aussi large que votre visage, qui ne dépasse pas des tempes."),
            ("rond", "Visage rond", "Joues pleines, peu d’angles : le visage est presque aussi large que long.",
             "Les angles dessinent le visage et l’allongent. Une petite monture ronde reprendrait la courbe des joues."),
            ("carre", "Visage carré", "Mâchoire marquée et front large : les trois largeurs sont proches.",
             "Les courbes adoucissent la mâchoire. Préférez une monture fine à une monture épaisse et carrée."),
            ("coeur", "Visage cœur", "Front large, pommettes hautes, menton fin.",
             "Une monture légère, un peu plus large en bas, équilibre le haut du visage. Évitez les montures chargées sur le dessus."),
            ("long", "Visage long", "Visage nettement plus long que large, souvent avec un front haut.",
             "Une monture assez haute, avec un pont bien visible, raccourcit le visage. Une monture très étroite l’allongerait encore."),
        ],
        faq=[
            ("Comment savoir si mon visage est rond ou ovale ?",
             "Comparez la longueur et la largeur. Un visage rond est presque aussi large que long, avec des joues pleines. Un visage ovale est un peu plus long que large, et la mâchoire est un peu plus étroite que les pommettes. Si vous hésitez entre les deux, essayez les montures des deux listes."),
            ("Peut-on choisir ses lunettes à distance ?",
             "Pour faire une première sélection, oui : dites-nous sur WhatsApp la forme de votre visage et la couleur qui vous plaît. La taille, l’appui sur le nez et la tenue se vérifient à l’essayage, au magasin."),
            ("Faut-il suivre ces conseils à la lettre ?",
             "Ce sont des repères pour savoir par où commencer. Si une autre forme vous plaît et tient bien, prenez-la : c’est vous qui la porterez tous les jours."),
        ],
        try_=f"À essayer{NB}: ", sep=", ", published="2026-12-03",
        msg="Bonjour UVISION, je cherche une monture adaptée à mon visage.",
        pill="Guide",
        lead="Vous avez votre ordonnance en main, ou vos lunettes actuelles ne vous plaisent plus. En cinq minutes, vous saurez quelles montures essayer en premier au magasin.",
        steps_h2="Trouvez la forme de votre visage en une minute",
        steps=[
            ("Dégagez votre visage", "Attachez vos cheveux, dégagez le front et retirez vos lunettes."),
            ("Prenez une photo de face", "Téléphone à hauteur des yeux, bras tendu, sans sourire. Un miroir marche aussi."),
            ("Comparez trois largeurs", "Le front, les pommettes, la mâchoire : laquelle est la plus large, laquelle est la plus étroite ?"),
            ("Comparez longueur et largeur", "Mesurez du haut du front au menton, puis d’une pommette à l’autre."),
        ],
        faces_h2="Les montures à essayer pour chaque visage",
        faces_lead="Repérez votre forme, puis notez deux ou trois montures à essayer en premier. Ce sont des repères de style : votre goût passe avant.",
        check_h2="À l’essayage, vérifiez ces cinq points",
        check=[
            "La largeur : la monture s’arrête à la hauteur des tempes. Plus large, elle est trop grande ; si elle appuie sur les tempes, elle serre.",
            "Les yeux : ils se placent à peu près au centre des verres.",
            "Le nez : la monture ne glisse pas quand vous baissez la tête et ne laisse pas de marque rouge. Les plaquettes se règlent : nous les ajustons au magasin.",
            "Les sourcils : le haut de la monture suit à peu près leur ligne.",
            "Le foulard : si vous le portez, venez avec celui de tous les jours. Les branches passent dessus ou dessous, et la tenue change.",
        ],
        rx_h2="Votre ordonnance compte aussi",
        rx=lambda a: [
            "Avec une forte myopie, le verre est plus épais sur les bords. Une monture plus petite le cache mieux qu’une grande monture fine. Montrez-nous votre ordonnance à l’essayage : nous vous disons quelles montures conviennent.",
            f"En verres progressifs, la monture doit être assez haute pour loger la vision de loin, l’intermédiaire et le près. Les types de verres sont expliqués sur la page {a('lunettes-de-vue/', 'Lunettes de vue')}.",
            f"Votre ordonnance date de plusieurs années, ou vous voyez moins bien qu’avant ? Commencez par un {a('examen-de-vue/', 'contrôle de la vue gratuit')} au magasin.",
            f"Pour un enfant, la taille compte avant la forme : voyez nos conseils pour les {a('lunettes-enfant/', 'lunettes enfant')}. Les mêmes repères valent pour les {a('lunettes-de-soleil/', 'lunettes de soleil')}.",
            f"Vous êtes couvert par l’AMO, la CNOPS ou une mutuelle ? Nous préparons {a('remboursement-amo-mutuelle/', 'votre dossier de remboursement')}.",
        ],
        faq_h2="Questions fréquentes",
        cta=("Essayez ces formes au magasin", "Dites-nous sur WhatsApp la forme de votre visage et la couleur qui vous plaît : nous vous disons quels modèles essayer. Le magasin est à Lot Ennaim II, Meknès."),
    ),
    "ar": dict(
        faces=[
            ("ovale", "الوجه البيضاوي", "الجبهة والفك بعرض متقارب، وعظام الخدين أعرض قليلاً، والوجه أطول قليلاً من عرضه.",
             "أغلب الأشكال تناسبكم. المعيار الحقيقي هو المقاس: إطار بعرض وجهكم، لا يتجاوز الصدغين."),
            ("rond", "الوجه المستدير", "خدود ممتلئة وزوايا قليلة: عرض الوجه قريب من طوله.",
             "الزوايا تحدّد ملامح الوجه وتجعله يبدو أطول. أما الإطار الصغير المستدير فيعيد نفس استدارة الخدين."),
            ("carre", "الوجه المربع", "فك بارز وجبهة عريضة: العروض الثلاثة متقاربة.",
             "الخطوط المستديرة تلطّف الفك. اختاروا إطاراً رفيعاً بدل إطار سميك ومربع."),
            ("coeur", "الوجه على شكل قلب", "جبهة عريضة، عظام خدين مرتفعة، وذقن رفيع.",
             "إطار خفيف، أعرض قليلاً من الأسفل، يوازن الجزء العلوي من الوجه. تجنّبوا الإطارات الثقيلة من الأعلى."),
            ("long", "الوجه الطويل", "الوجه أطول بوضوح من عرضه، وغالباً مع جبهة عالية.",
             "إطار عالٍ نسبياً، مع جسر واضح فوق الأنف، يجعل الوجه يبدو أقصر. أما الإطار الضيق جداً فيزيده طولاً."),
        ],
        faq=[
            ("كيف أعرف إن كان وجهي مستديراً أم بيضاوياً؟",
             "قارنوا الطول بالعرض. الوجه المستدير عرضه قريب من طوله، والخدود ممتلئة. والوجه البيضاوي أطول قليلاً من عرضه، والفك أضيق قليلاً من عظام الخدين. إذا ترددتم بينهما، جرّبوا إطارات القائمتين."),
            ("هل يمكن اختيار النظارات عن بُعد؟",
             "للاختيار الأول، نعم: أخبرونا على واتساب بشكل وجهكم واللون الذي يعجبكم. أما المقاس والارتكاز على الأنف والثبات فنتحقق منها عند التجربة في المحل."),
            ("هل يجب اتباع هذه النصائح حرفياً؟",
             "هي إشارات لتعرفوا من أين تبدؤون. إذا أعجبكم شكل آخر وثبت جيداً على وجهكم، فاختاروه: أنتم من سيلبسه كل يوم."),
        ],
        try_="جرّبوا: ", sep="، ", published="2026-12-04",
        msg="السلام عليكم UVISION، بغيت إطار يناسب شكل وجهي.",
        pill="دليل",
        lead="وصفتكم الطبية في يدكم، أو نظاراتكم الحالية لم تعد تعجبكم. في خمس دقائق، ستعرفون أي الإطارات تجربونها أولاً في المحل.",
        steps_h2="اعرفوا شكل وجهكم في دقيقة واحدة",
        steps=[
            ("اكشفوا ملامح وجهكم", "أبعدوا الشعر عن الجبهة وانزعوا نظاراتكم."),
            ("التقطوا صورة من الأمام", "الهاتف في مستوى العينين، الذراع ممدودة، وبدون ابتسامة. المرآة تفي بالغرض أيضاً."),
            ("قارنوا ثلاثة عروض", "الجبهة، عظام الخدين، الفك: أيها الأعرض وأيها الأضيق؟"),
            ("قارنوا الطول بالعرض", "قيسوا من أعلى الجبهة إلى الذقن، ثم من عظمة خد إلى الأخرى."),
        ],
        faces_h2="الإطارات التي تجربونها حسب كل وجه",
        faces_lead="حدّدوا شكل وجهكم، ثم اختاروا إطارين أو ثلاثة تجربونها أولاً. هذه مجرد إشارات، وذوقكم يأتي قبلها.",
        check_h2="عند التجربة، تحققوا من هذه النقاط الخمس",
        check=[
            "العرض: ينتهي الإطار عند مستوى الصدغين. إذا تجاوزهما فهو كبير، وإذا ضغط عليهما فهو ضيق.",
            "العينان: تكونان تقريباً في وسط الزجاج.",
            "الأنف: لا ينزلق الإطار عندما تخفضون رأسكم، ولا يترك أثراً أحمر. الوسادات تُضبط، ونضبطها لكم في المحل.",
            "الحاجبان: الجزء العلوي من الإطار يتبع خطهما تقريباً.",
            "الحجاب: من ترتديه تأتي بالحجاب الذي تلبسه كل يوم، لأن ذراعي الإطار تمرّان فوقه أو تحته، والثبات يتغير.",
        ],
        rx_h2="وصفتكم الطبية مهمة أيضاً",
        rx=lambda a: [
            "مع قصر نظر قوي، يكون الزجاج أسمك عند الحواف. الإطار الأصغر يخفي ذلك أفضل من إطار كبير ورفيع. أرونا وصفتكم عند التجربة ونقول لكم أي الإطارات تناسبها.",
            f"في الزجاج التقدّمي، يجب أن يكون الإطار عالياً بما يكفي لرؤية البعيد والمتوسط والقريب. أنواع الزجاج مشروحة في صفحة {a('ar/lunettes-de-vue/', 'النظارات الطبية')}.",
            f"وصفتكم قديمة، أو لم تعودوا ترون كما في السابق؟ ابدؤوا بـ{a('ar/examen-de-vue/', 'فحص النظر بالمجان')} في المحل.",
            f"بالنسبة للطفل، المقاس يأتي قبل الشكل: اطّلعوا على نصائحنا في {a('ar/lunettes-enfant/', 'نظارات الأطفال')}. ونفس الإشارات تصلح أيضاً لـ{a('ar/lunettes-de-soleil/', 'النظارات الشمسية')}.",
            f"لديكم AMO أو CNOPS أو تعاضدية؟ نحضّر لكم {a('ar/remboursement-amo-mutuelle/', 'ملف التعويض')}.",
        ],
        faq_h2="أسئلة شائعة",
        cta=("جرّبوا هذه الأشكال في المحل", "أخبرونا على واتساب بشكل وجهكم واللون الذي يعجبكم، ونقول لكم أي الموديلات تجربونها. المحل في تجزئة النعيم 2، مكناس."),
    ),
}

BLOG_TEXT = {
    "fr": dict(more="Lire l’article", name="Blog ", pill="Blog", h1="Les conseils de votre opticien",
               lead="Des guides courts pour choisir vos lunettes avant de passer au magasin, écrits par l’équipe UVISION à Meknès.",
               msg="Bonjour UVISION, j’ai une question sur mes lunettes."),
    "ar": dict(more="اقرأوا المقال", name="مدونة ", pill="المدونة", h1="نصائح أوبتيك UVISION",
               lead="أدلة قصيرة لاختيار نظاراتكم قبل المرور إلى المحل، كتبها فريق UVISION في مكناس.",
               msg="السلام عليكم UVISION، عندي سؤال على النضاضر ديالي."),
}
POST_H1 = {SIGNES: "5 signes qu’il est temps de faire contrôler votre vue", FATIGUE: "Fatigue oculaire devant les écrans : 7 solutions à appliquer dès aujourd’hui",
           BLEUE: "Lunettes anti-lumière bleue : arnaque ou vraiment efficaces ?", SOLEIL: "Quelles lunettes de soleil choisir pour conduire ?", "ar/" + SOLEIL: "أي نظارات شمسية تختارون للقيادة؟", GUIDE: "Quelles lunettes choisir selon la forme de votre visage ?", "ar/" + GUIDE: "أي نظارات تختارون حسب شكل وجهكم؟",
           "ar/" + SIGNES: "5 علامات تقول لكم إن وقت فحص النظر قد حان", "ar/" + FATIGUE: "تعب العين أمام الشاشات: 7 حلول تطبّقونها من اليوم",
           "ar/" + BLEUE: "نظارات الضوء الأزرق: خدعة أم فعّالة حقاً؟",
           ENFANT: "Examen de vue enfant : quand le faire, et quels signes surveiller ?", "ar/" + ENFANT: "فحص نظر الطفل: متى يكون، وما العلامات التي تراقبونها؟",
           PROGRESSIFS: "Verres progressifs, bifocaux ou unifocaux : que choisir à 40 ans ?", "ar/" + PROGRESSIFS: "زجاج تدريجي أو ثنائي البؤرة أو أحادي البؤرة: ماذا تختارون في سن الأربعين؟"}


def posts(lang):
    return POSTS if lang == "fr" else ["ar/" + p for p in POSTS if "ar/" + p in PAGES]  # Arabic only where a translation exists


def build_blog(lang):
    slug = HOME[lang] + BLOG
    set_lang(lang)
    t = BLOG_TEXT[lang]
    cards = "".join(
        f'<li><a class="tile" href="{link(p, slug)}"><h2>{fr(POST_H1[p])}</h2><p>{fr(PAGES[p][2])}</p><span class="tile__more">{t["more"]} {icon("arrow")}</span></a></li>' for p in posts(lang)
    )
    blog = {"@type": "Blog", "@id": SITE + slug + "#blog", "name": t["name"] + BRAND_LONG, "inLanguage": UI[lang]["html"],
            "publisher": {"@id": SITE + "#magasin"}, "blogPost": [{"@id": SITE + p + "#article"} for p in posts(lang)]}
    html = head(slug, extra=graph(slug, [blog]) + "\n") + chrome_top(slug) + f"""
<main id="contenu">
{page_hero(slug, t["pill"], t["h1"], t["lead"], t["msg"], art_frames(["ronde", "aviateur"], "rouge"))}
<section class="block"><div class="wrap"><ul class="tiles tiles--posts">{cards}</ul></div></section>
{related(slug, [HOME[lang] + s for s in ["lunettes-de-vue/", "examen-de-vue/", "notre-boutique/"]])}
</main>
""" + chrome_bottom(slug)
    write(slug, html)


# Outside sources, each read on 2026-12-26 and tied to the claim it backs. The face-shape guide is style advice: none needed.
SRC = {
    "aao_strain": ("American Academy of Ophthalmology", "https://www.aao.org/eye-health/diseases/what-is-eye-strain", "en"),
    "aao_screen": ("American Academy of Ophthalmology", "https://www.aao.org/eye-health/tips-prevention/computer-usage", "en"),
    "aao_blue": ("American Academy of Ophthalmology", "https://www.aao.org/eye-health/tips-prevention/should-you-be-worried-about-blue-light", "en"),
    "inrs": ("INRS", "https://www.inrs.fr/risques/travail-ecran/prevention-risques.html", "fr"),
    "cochrane": ("Cochrane, 2023", "https://www.cochrane.org/fr/evidence/CD013244_blue-light-filtering-spectacle-lenses-visual-performance-macular-back-part-eye-protection-and", "fr"),
    "ameli_enfant": ("Assurance Maladie (ameli.fr)", "https://www.ameli.fr/assure/sante/themes/astigmatisme/sante-yeux-enfant", "fr"),
    "ameli_retine": ("Assurance Maladie (ameli.fr)", "https://www.ameli.fr/assure/sante/urgence/pathologies/decollement-retine", "fr"),
    "has_leuco": ("Haute Autorité de santé", "https://www.has-sante.fr/upload/docs/application/pdf/Amblyopie_recos.pdf", "fr"),
    "has_lunettes": ("Haute Autorité de santé", "https://www.has-sante.fr/upload/docs/application/pdf/2011-04/renouveler_ses_lunettes_de_vue_-_mode_demploi_-_document_pour_les_usagers_-_pour_impression_recto_verso.pdf", "fr"),
    "nei": ("National Eye Institute", "https://www.nei.nih.gov/eye-health-information/eye-conditions-and-diseases/presbyopia", "en"),
    "inc": ("Institut national de la consommation", "https://www.inc-conso.fr/content/les-lunettes-de-soleil", "fr"),
    "route": ("Sécurité routière", "https://www.securite-routiere.gouv.fr/sites/default/files/2026-04/depliant_vue.pdf", "fr"),
}
SOURCES = {
    FATIGUE: [("aao_strain", "La règle des 20-20-20", "قاعدة 20-20-20"),
              ("aao_screen", "On cligne moins des yeux devant un écran", "نرمش أقل أمام الشاشة"),
              ("inrs", "Distance de 50 à 70 cm et hauteur de l’écran", "مسافة 50 إلى 70 سم وعلوّ الشاشة")],
    BLEUE: [("cochrane", "Verres filtrants, fatigue visuelle et sommeil : ce que montrent les essais", "النظارات المرشِّحة وإجهاد العين والنوم: ما تُظهره التجارب"),
            ("aao_blue", "Le soleil émet bien plus de lumière bleue que les écrans", "الشمس تبعث ضوءًا أزرق أكثر بكثير من الشاشات")],
    ENFANT: [("ameli_enfant", "Signes qui demandent un examen, et dépistage selon l’âge", "علامات تستدعي الفحص، والكشف حسب العمر"),
             ("has_leuco", "Tache blanche dans la pupille : un examen dans les jours qui suivent", "بقعة بيضاء في الحدقة: فحص خلال الأيام الموالية")],
    PROGRESSIFS: [("has_lunettes", "La presbytie après 40 ans et ses signes", "قصو البصر الشيخوخي بعد 40 سنة وعلاماته"),
                  ("nei", "Une évolution normale, qui touche tout le monde avec l’âge", "تطور طبيعي يصيب الجميع مع التقدم في العمر")],
    SIGNES: [("has_lunettes", "Éloigner son journal pour lire : un signe de presbytie", "إبعاد الجريدة للقراءة: علامة على قصو البصر الشيخوخي"),
             ("ameli_enfant", "Les signes à surveiller chez l’enfant", "العلامات التي يجب مراقبتها عند الطفل"),
             ("ameli_retine", "Éclairs, points noirs, voile : les signes d’alerte", "ومضات أو نقط سوداء أو ستار: علامات الإنذار")],
    SOLEIL: [("inc", "Catégories de verres, teintes et conduite", "فئات العدسات وألوانها والسياقة"),
             ("route", "Pas de catégorie 4 ni de verres trop foncés au volant", "لا للفئة 4 ولا للعدسات الداكنة جدًا أثناء السياقة")],
}


def sources_html(slug):
    items = SOURCES.get(base(slug))
    if not items:
        return ""
    ar = lang_of(slug) == "ar"
    tag = {"fr": ("", "بالفرنسية"), "en": ("en anglais", "بالإنجليزية")}
    lis = ""
    for key, claim_fr, claim_ar in items:
        name, url, hl = SRC[key]
        note = tag[hl][ar]
        lis += f'<li>{fr(claim_ar if ar else claim_fr)}{" : " if not ar else ": "}<a href="{url}" hreflang="{hl}" rel="noopener"><bdi>{name}</bdi></a>{f" ({note})" if note else ""}</li>'
    return f'<section class="sources" aria-labelledby="sources"><div class="wrap"><h2 id="sources">{"المصادر" if ar else "Sources"}</h2><ul>{lis}</ul></div></section>\n'


def build_guide(lang):
    slug = HOME[lang] + GUIDE
    set_lang(lang)
    t = GUIDE_TEXT[lang]
    h1 = POST_H1[slug]
    msg = t["msg"]
    faces = {k: (n, sh) for k, n, sh, _t in ix.FACES[lang]}
    names = ix.SHAPES[lang]
    low = (lambda x: x.lower()) if lang == "fr" else (lambda x: x)
    cards = "".join(
        f'<li>{ix.frame_svg(faces[k][1][0], "frame")}<h3>{title}</h3><p>{fr(how)}</p>'
        f'<p><strong>{t["try_"]}{t["sep"].join(low(names[x]) for x in faces[k][1])}.</strong> {fr(why)}</p></li>'
        for k, title, how, why in t["faces"]
    )
    a = lambda target, text: f'<a href="{link(target, slug)}">{text}</a>'
    article = {"@type": "BlogPosting", "isPartOf": {"@id": SITE + HOME[lang] + BLOG + "#blog"}, "@id": SITE + slug + "#article", "headline": h1, "inLanguage": UI[lang]["html"],
               "datePublished": t["published"], "dateModified": TODAY, "image": share_img(slug),
               "author": author(lang), "publisher": {"@id": SITE + "#magasin"}, "mainEntityOfPage": {"@id": SITE + slug + "#page"}}
    gi = GUIDE_INTRO[lang]
    parts = [
        ("forme", t["steps_h2"], section(t["steps_h2"], steps(t["steps"]), "block--steps", "forme")),
        ("montures", t["faces_h2"], section(t["faces_h2"], illu_faces(gi["illu"]) + f'<p class="lead">{fr(t["faces_lead"])}</p><ul class="tiles tiles--faces">{cards}</ul>', "", "montures")),
        ("formes", ix.T[lang]["f_h2"], ix.finder_section(wa, lang)),
        ("essayage", t["check_h2"], section(t["check_h2"], checklist(t["check"]), "block--mist", "essayage")),
        ("ordonnance", t["rx_h2"], section(t["rx_h2"], paras(*t["rx"](a)), "", "ordonnance")),
        ("questions", t["faq_h2"], faq_block(t["faq_h2"], t["faq"], slug)),
    ]
    html = head(slug, extra=graph(slug, [article]) + "\n") + chrome_top(slug) + f"""
<main id="contenu">
{page_hero(slug, t["pill"], h1, " ".join(gi["summary"][:2]), msg, art_frames(["papillon", "carree"], "ecaille"))}
{article_intro(lang, gi["summary"], parts, t["published"], t["lead"], slug)}
{"".join(h for _a, _t, h in parts)}
{cta_band(t["cta"][0], t["cta"][1], msg, slug)}
{related(slug, [HOME[lang] + s for s in ["lunettes-de-vue/", "examen-de-vue/", "notre-boutique/"]])}
</main>
""" + chrome_bottom(slug)
    write(slug, html)



# ---------------------------------------------------------------- article: sunglasses for driving (French + Arabic)
SOLEIL_TEXT = {
    "fr": dict(
        published="2026-12-08", pill="Guide",
        msg="Bonjour UVISION, je cherche des lunettes de soleil pour conduire.",
        lead="Le soleil bas sur l’autoroute en fin de journée, le reflet du capot à midi : au volant, une paire mal choisie gêne plus qu’elle n’aide. Voici quoi regarder avant d’acheter, et ce qu’il vaut mieux laisser à la plage.",
        summary=[
            "Pour conduire de jour, prenez une catégorie 2 ou 3. La catégorie 4 ne convient pas à la conduite.",
            "Le gris, le brun et le vert respectent la couleur des feux ; évitez les verres bleus ou roses.",
            "Le polarisant coupe les reflets mais peut assombrir les écrans : essayez-le dans votre voiture.",
            "La nuit, aucun verre teinté, même jaune.",
        ],
        illu_cat="Les catégories de 0 à 4, de gauche à droite : plus le chiffre monte, plus le verre est foncé. La catégorie 4 porte le pictogramme de la voiture barrée.",
        illu_road="Au lever et au coucher, le soleil arrive bas, droit dans le pare-brise : c’est là que le choix des verres compte le plus.",
        sections=lambda a, t: [
            ("categorie", "Commencez par la catégorie du verre",
             paras("Chaque paire de lunettes de soleil porte une catégorie de filtre, de 0 à 4. Elle est souvent gravée à l’intérieur de la branche, à côté du marquage CE. C’est le premier chiffre à regarder avant de prendre la route.")
             + checklist([
                 "Catégories 0 et 1 : verres clairs ou à peine teintés. Agréables par temps couvert, ils protègent peu de l’éblouissement.",
                 "Catégorie 2 : soleil moyen. Une bonne teinte pour les matins d’hiver et les jours voilés.",
                 "Catégorie 3 : soleil fort. C’est la catégorie la plus utilisée pour conduire au Maroc une grande partie de l’année.",
                 "Catégorie 4 : soleil très intense, en montagne ou sur la mer. Ces verres laissent passer si peu de lumière qu’ils portent le pictogramme d’une voiture barrée : ils ne conviennent pas à la conduite.",
             ])
             + illu_categories(t["illu_cat"])
             + paras("Ce chiffre mesure la lumière filtrée. La protection contre les UV est une autre information, donnée par le fabricant : UV400 ou « 100 % UV ». Au magasin, nous vous montrons les deux pour chaque modèle."), ""),
            ("teinte", "Gris, brun ou vert : la teinte change ce que vous voyez",
             paras("Au volant, vous devez reconnaître sans hésiter le rouge d’un feu et le vert d’un panneau. Trois teintes respectent bien les couleurs.")
             + checklist([
                 "Gris : il assombrit sans changer les couleurs. C’est le choix le plus neutre.",
                 "Brun ou bronze : il renforce les contrastes, utile quand la lumière est plate ou que l’air est chargé de poussière.",
                 "Vert : entre les deux, assez neutre, avec un peu plus de contraste que le gris.",
             ])
             + paras("Évitez au volant les verres bleus, roses ou très colorés. Ils rendent bien en photo, mais ils modifient la couleur des feux et des panneaux.",
                     "Les verres dégradés, plus foncés en haut et plus clairs en bas, sont pratiques en voiture : le haut coupe le soleil, le bas laisse lire le tableau de bord et le GPS."), "block--mist"),
            ("polarisant", "Polarisant : moins de reflets, à essayer dans votre voiture", paras(
                "Un verre polarisant coupe les reflets : la route mouillée après la pluie, le capot blanc sous le soleil de midi, la vitre arrière brillante de la voiture qui vous précède. Beaucoup de conducteurs qui l’essaient le gardent.",
                "Il a deux limites. Certains écrans (GPS, téléphone, compteur numérique) paraissent sombres, voire noirs, à travers un verre polarisant selon l’angle. Et sur certains pare-brise, il fait apparaître des taches ou des motifs. Avant de choisir, regardez l’écran de votre téléphone avec les lunettes en le tournant, et si vous le pouvez, asseyez-vous avec elles dans votre voiture."), ""),
            ("photochromique", "Les verres qui foncent au soleil foncent peu derrière le pare-brise", paras(
                "Les verres photochromiques se teintent sous les UV et redeviennent clairs à l’intérieur. Or le pare-brise arrête une grande partie des UV : dans la voiture, ces verres foncent beaucoup moins que dans la rue.",
                f"Ils restent pratiques pour passer du bureau au trottoir sans changer de lunettes, mais pour conduire face au soleil, ils ne remplacent pas une vraie paire de soleil. Les différents verres sont présentés sur la page {a('lunettes-de-vue/', 'Lunettes de vue')}."), "block--mist"),
            ("monture", "La monture compte autant que le verre", checklist([
                "Des branches fines : une branche large cache ce qui arrive sur le côté au moment de regarder le rétroviseur ou de vous insérer.",
                "Des verres assez grands pour couvrir les yeux quand le soleil arrive de biais.",
                "Une monture qui ne bouge pas quand vous tournez la tête pour vérifier l’angle mort.",
                "Un appui confortable sur le nez et derrière les oreilles : un aller-retour Meknès–Rabat, ce sont plusieurs heures avec les lunettes sur le visage.",
            ]), ""),
            ("nuit", "Le soir et la nuit, pas de verre teinté", paras(
                "Dès que le soleil est couché, retirez vos lunettes de soleil, quelle que soit leur catégorie. Les verres jaunes vendus comme « lunettes de nuit » teintent eux aussi l’image : ils réduisent la lumière qui arrive à vos yeux au moment où vous en avez besoin de toute.",
                f"Les phares en face vous gênent plus qu’avant, ou vous lisez les panneaux plus tard ? Faites vérifier votre vue : le {a('examen-de-vue/', 'contrôle de la vue')} est gratuit au magasin. Il ne remplace pas une consultation chez l’ophtalmologue, qui reste nécessaire si la gêne persiste."), "block--mist"),
            ("correction", "Vous portez des lunettes de vue pour conduire ?", paras(
                "Une paire de soleil sans correction ne suffit pas si vous avez besoin de votre correction pour voir la route. Plusieurs solutions existent selon votre ordonnance et votre usage. Venez avec votre ordonnance et vos lunettes actuelles : nous regardons avec vous ce qui est possible, et le prix, avant toute commande.",
                f"Le choix de la forme de monture suit les mêmes repères que pour des lunettes de vue : notre guide {a(GUIDE, 'lunettes et forme du visage')} vous aide à savoir quoi essayer en premier."), ""),
            ("trajets", "Pour vos trajets autour de Meknès",
             illu_road(t["illu_road"]) + paras(
                 "En partant vers Fès le matin, vous roulez vers l’est, face au soleil levant. En rentrant de Rabat en fin d’après-midi, vous roulez vers l’ouest, face au soleil couchant. Ce sont les moments où l’on est le plus ébloui.",
                 "Pour ces trajets, une paire de catégorie 3, grise ou brune, couvre la plupart des besoins. Prenez-la en dégradé si vous suivez souvent un GPS, et en polarisant si les reflets vous fatiguent, après l’avoir essayée devant un écran."), "block--mist"),
        ],
        faq_h2="Questions fréquentes",
        faq=[
            ("Les verres polarisants sont-ils obligatoires pour conduire ?",
             "Non. Ils réduisent les reflets, mais une bonne paire de catégorie 2 ou 3 sans polarisant convient aussi. Le confort, la teinte et la tenue comptent davantage."),
            ("Puis-je garder mes lunettes de plage pour la voiture ?",
             "Regardez la catégorie sur la branche. Si c’est une catégorie 4, gardez-les pour la plage et prenez une autre paire pour conduire."),
            ("Comment savoir si mes lunettes protègent des UV ?",
             "La protection UV est indiquée par le fabricant, sur l’étiquette ou à l’intérieur de la branche (UV400 ou 100 % UV). Si rien n’est écrit, apportez-les au magasin : nous regardons avec vous."),
        ],
        cta=("Essayez-les avant de prendre la route", "Dites-nous sur WhatsApp vos trajets habituels et si vous portez des lunettes de vue : nous préparons quelques modèles à essayer au magasin, à Lot Ennaim II, Meknès."),
    ),
    "ar": dict(
        published="2026-12-08", pill="دليل",
        msg="السلام عليكم UVISION، كنقلب على نضاضر شمسية للسياقة.",
        lead="الشمس المنخفضة على الطريق السيار آخر النهار، وانعكاس غطاء المحرك في الظهيرة: خلف المقود، النظارة غير المناسبة تزعج أكثر مما تساعد. إليكم ما تنظرون إليه قبل الشراء، وما من الأفضل تركه للشاطئ.",
        summary=[
            "للقيادة نهاراً، اختاروا الفئة 2 أو 3. الفئة 4 لا تصلح للقيادة.",
            "الرمادي والبني والأخضر تحافظ على ألوان الإشارات الضوئية، وتجنّبوا العدسات الزرقاء أو الوردية.",
            "العدسة المستقطبة تقطع الانعكاسات لكنها قد تُظلم الشاشات: جرّبوها في سيارتكم.",
            "في الليل، لا عدسات ملوّنة، ولا حتى الصفراء.",
        ],
        illu_cat="الفئات من 0 إلى 4، من اليسار إلى اليمين: كلما ارتفع الرقم كانت العدسة أغمق. الفئة 4 تحمل رمز السيارة المشطوبة.",
        illu_road="عند طلوع الشمس وغروبها، تأتي منخفضة ومباشرة في الزجاج الأمامي: هنا يكون اختيار العدسات أهم.",
        sections=lambda a, t: [
            ("categorie", "ابدؤوا بفئة العدسة",
             paras("كل نظارة شمسية تحمل فئة فلتر من 0 إلى 4. غالباً ما تكون مكتوبة داخل ذراع النظارة، بجانب علامة CE. هذا أول رقم تنظرون إليه قبل الانطلاق.")
             + checklist([
                 "الفئتان 0 و1: عدسات فاتحة أو ملوّنة قليلاً. مريحة في الجو الغائم، لكنها تحمي قليلاً من الانبهار.",
                 "الفئة 2: شمس متوسطة. لون مناسب لصباحات الشتاء والأيام الغائمة جزئياً.",
                 "الفئة 3: شمس قوية. هي الفئة الأكثر استعمالاً للقيادة في المغرب معظم أيام السنة.",
                 "الفئة 4: شمس شديدة جداً، في الجبل أو على البحر. هذه العدسات تمرّر القليل جداً من الضوء، لذلك تحمل رمز سيارة مشطوبة: لا تصلح للقيادة.",
             ])
             + illu_categories(t["illu_cat"])
             + paras("هذا الرقم يقيس الضوء الذي تحجبه العدسة. أما الحماية من الأشعة فوق البنفسجية فمعلومة أخرى يعطيها المصنّع: UV400 أو «100% UV». في المحل نريكم المعلومتين لكل موديل."), ""),
            ("teinte", "رمادي أو بني أو أخضر: اللون يغيّر ما ترونه",
             paras("خلف المقود، يجب أن تميّزوا بدون تردد أحمر الإشارة الضوئية وأخضر اللوحات. ثلاثة ألوان تحافظ جيداً على الألوان.")
             + checklist([
                 "الرمادي: يخفّف الضوء بدون أن يغيّر الألوان. هو الاختيار الأكثر حياداً.",
                 "البني أو البرونزي: يقوّي التباين، وهو مفيد عندما يكون الضوء باهتاً أو الهواء محمّلاً بالغبار.",
                 "الأخضر: بين الاثنين، محايد إلى حد ما، مع تباين أكثر قليلاً من الرمادي.",
             ])
             + paras("تجنّبوا أثناء القيادة العدسات الزرقاء أو الوردية أو الملوّنة بقوة. تبدو جميلة في الصور، لكنها تغيّر لون الإشارات الضوئية واللوحات.",
                     "العدسات المتدرّجة، الداكنة في الأعلى والفاتحة في الأسفل، عملية في السيارة: الأعلى يحجب الشمس، والأسفل يترك لكم قراءة لوحة القيادة والـGPS."), "block--mist"),
            ("polarisant", "العدسات المستقطبة: انعكاسات أقل، جرّبوها في سيارتكم", paras(
                "العدسة المستقطبة تقطع الانعكاسات: الطريق المبلّل بعد المطر، غطاء المحرك الأبيض تحت شمس الظهيرة، الزجاج الخلفي اللامع للسيارة التي أمامكم. كثير من السائقين الذين يجربونها يحتفظون بها.",
                "لكن لها حدّين. بعض الشاشات (GPS، الهاتف، العدّاد الرقمي) تبدو داكنة أو سوداء من خلال عدسة مستقطبة حسب الزاوية. وعلى بعض الزجاج الأمامي تظهر بقع أو أشكال. قبل الاختيار، انظروا إلى شاشة هاتفكم بالنظارة وأنتم تديرونه، وإن أمكن اجلسوا بها في سيارتكم."), ""),
            ("photochromique", "العدسات التي تتلوّن في الشمس تتلوّن قليلاً خلف الزجاج الأمامي", paras(
                "العدسات الفوتوكروميك تتلوّن تحت الأشعة فوق البنفسجية وتعود شفافة في الداخل. لكن الزجاج الأمامي للسيارة يحجب جزءاً كبيراً من هذه الأشعة: داخل السيارة تتلوّن هذه العدسات أقل بكثير مما في الشارع.",
                f"تبقى عملية للانتقال من المكتب إلى الشارع بدون تبديل النظارات، لكنها لا تعوّض نظارة شمسية حقيقية للقيادة في مواجهة الشمس. أنواع الزجاج معروضة في صفحة {a('ar/lunettes-de-vue/', 'النظارات الطبية')}."), "block--mist"),
            ("monture", "الإطار مهم بقدر العدسة", checklist([
                "أذرع رفيعة: الذراع العريضة تخفي ما يأتي من الجانب عند النظر في المرآة أو عند الدخول إلى الطريق.",
                "عدسات كبيرة بما يكفي لتغطية العينين عندما تأتي الشمس من الجانب.",
                "إطار لا يتحرك عندما تديرون رأسكم للتحقق من الزاوية الميتة.",
                "ارتكاز مريح على الأنف وخلف الأذنين: ذهاب وإياب بين مكناس والرباط يعني عدة ساعات بالنظارة على الوجه.",
            ]), ""),
            ("nuit", "في المساء والليل، لا عدسات ملوّنة", paras(
                "بمجرد غروب الشمس، انزعوا نظارتكم الشمسية مهما كانت فئتها. العدسات الصفراء التي تُباع على أنها «نظارات ليلية» تلوّن الصورة هي أيضاً: تقلّل الضوء الذي يصل إلى أعينكم في الوقت الذي تحتاجون فيه إليه كله.",
                f"أضواء السيارات المقابلة تزعجكم أكثر من قبل، أو تقرؤون اللوحات متأخرين؟ تحققوا من نظركم: {a('ar/examen-de-vue/', 'فحص النظر')} بالمجان في المحل. لا يعوّض الاستشارة عند طبيب العيون، وهي ضرورية إذا استمر الإزعاج."), "block--mist"),
            ("correction", "تلبسون نظارات طبية للقيادة؟", paras(
                "نظارة شمسية بدون تصحيح لا تكفي إذا كنتم تحتاجون تصحيحكم لرؤية الطريق. هناك عدة حلول حسب وصفتكم واستعمالكم. تعالوا بوصفتكم ونظاراتكم الحالية: ننظر معكم فيما هو ممكن، وفي الثمن، قبل أي طلب.",
                f"اختيار شكل الإطار يتبع نفس الإشارات المتّبعة في النظارات الطبية: دليلنا {a('ar/' + GUIDE, 'النظارات وشكل الوجه')} يساعدكم على معرفة ما تجربونه أولاً."), ""),
            ("trajets", "لتنقلاتكم حول مكناس",
             illu_road(t["illu_road"]) + paras(
                 "عند الانطلاق نحو فاس صباحاً، تسيرون نحو الشرق في مواجهة الشمس الطالعة. وعند العودة من الرباط آخر النهار، تسيرون نحو الغرب في مواجهة الشمس الغاربة. هذه هي اللحظات التي يكون فيها الانبهار أقوى.",
                 "لهذه التنقلات، نظارة من الفئة 3، رمادية أو بنية، تغطي أغلب الاحتياجات. اختاروها متدرّجة إذا كنتم تتبعون الـGPS كثيراً، ومستقطبة إذا كانت الانعكاسات تتعبكم، بعد تجربتها أمام شاشة."), "block--mist"),
        ],
        faq_h2="أسئلة شائعة",
        faq=[
            ("هل العدسات المستقطبة ضرورية للقيادة؟",
             "لا. هي تقلّل الانعكاسات، لكن نظارة جيدة من الفئة 2 أو 3 بدون استقطاب تصلح أيضاً. الراحة واللون والثبات أهم."),
            ("هل يمكن استعمال نظارة الشاطئ في السيارة؟",
             "انظروا إلى الفئة المكتوبة على الذراع. إذا كانت الفئة 4، احتفظوا بها للشاطئ وخذوا نظارة أخرى للقيادة."),
            ("كيف أعرف إن كانت نظارتي تحمي من الأشعة فوق البنفسجية؟",
             "الحماية من الأشعة فوق البنفسجية يذكرها المصنّع على الملصق أو داخل الذراع (UV400 أو 100% UV). إذا لم يُكتب شيء، أحضروها إلى المحل وننظر معكم."),
        ],
        cta=("جرّبوها قبل أن تنطلقوا", "أخبرونا على واتساب بتنقلاتكم المعتادة وهل تلبسون نظارات طبية: نحضّر لكم بعض الموديلات لتجربتها في المحل، في تجزئة النعيم 2، مكناس."),
    ),
}


def build_soleil(lang):
    slug = HOME[lang] + SOLEIL
    set_lang(lang)
    t = SOLEIL_TEXT[lang]
    h1 = POST_H1[slug]
    msg = t["msg"]
    a = lambda target, text: f'<a href="{link(target, slug)}">{text}</a>'
    article = {"@type": "BlogPosting", "isPartOf": {"@id": SITE + HOME[lang] + BLOG + "#blog"}, "@id": SITE + slug + "#article", "headline": h1, "inLanguage": UI[lang]["html"],
               "datePublished": t["published"], "dateModified": TODAY, "image": share_img(slug), "citation": [SRC[k][1] for k, *_ in SOURCES[base(slug)]],
               "author": author(lang), "publisher": {"@id": SITE + "#magasin"}, "mainEntityOfPage": {"@id": SITE + slug + "#page"}}
    parts = [(anchor, title, section(title, inner, cls, anchor)) for anchor, title, inner, cls in t["sections"](a, t)]
    parts.append(("questions", t["faq_h2"], faq_block(t["faq_h2"], t["faq"], slug)))
    html = head(slug, extra=graph(slug, [article]) + "\n") + chrome_top(slug) + f"""
<main id="contenu">
{page_hero(slug, t["pill"], h1, " ".join(t["summary"][:2]), msg, art_frames(["aviateur", "rectangulaire"], "noir"))}
{article_intro(lang, t["summary"], parts, t["published"], t["lead"], slug)}
{"".join(h for _a, _t, h in parts)}
{sources_html(slug)}{cta_band(t["cta"][0], t["cta"][1], msg, slug)}
{related(slug, [HOME[lang] + s for s in ["lunettes-de-soleil/", "examen-de-vue/", "notre-boutique/"]])}
</main>
""" + chrome_bottom(slug)
    write(slug, html)


def illu_reading(caption):
    """Phone pushed to arm's length, eye on the left, red dashes = the growing reading distance."""
    return illu(f"""<svg {SVG_LINE.format("0 0 480 170")}>
<path d="M30 85Q70 50 110 85Q70 120 30 85Z"/><circle cx="72" cy="85" r="12"/><path d="M34 76Q70 64 106 76"/>
<rect x="250" y="50" width="44" height="76" rx="8"/><path d="M262 70h20M262 80h20M262 90h14"/>
<rect x="400" y="50" width="44" height="76" rx="8"/><path d="M412 70h20M412 80h20M412 90h14"/>
<path class="acc" stroke-dasharray="5 7" d="M120 150H422M422 142l8 8-8 8"/><path class="acc" d="M272 140v20"/>
<path stroke-dasharray="3 6" d="M120 85H240"/>
</svg>""", caption)


def illu_desk(caption):
    """Screen at arm's length, top of the screen at eye level, window to the side; red = the eye line and the far look."""
    return illu(f"""<svg {SVG_LINE.format("0 0 520 220")}>
<rect x="20" y="30" width="90" height="110" rx="4"/><path d="M65 30v110M20 85h90"/>
<circle cx="200" cy="70" r="24"/><path d="M170 200V120Q200 100 230 120V200"/>
<path d="M150 170H470M440 170v40M180 170v40"/><rect x="360" y="64" width="90" height="62" rx="5"/><path d="M405 126v22M385 148h40"/>
<path class="acc" stroke-dasharray="5 7" d="M222 66H362"/><path class="acc" d="M178 66H120M128 58l-8 8 8 8"/>
</svg>""", caption)


def illu_sun_screen(caption):
    """A large sun with long rays next to a small phone with short rays: who sends the most blue light."""
    rays = "".join(f'M{120 + 70 * c:.0f} {100 + 70 * s:.0f}L{120 + 98 * c:.0f} {100 + 98 * s:.0f}' for c, s in
                   ((1, 0), (0.71, 0.71), (0, 1), (-0.71, 0.71), (-1, 0), (-0.71, -0.71), (0, -1), (0.71, -0.71)))
    return illu(f"""<svg {SVG_LINE.format("0 0 480 200")}>
<circle cx="120" cy="100" r="52"/><path class="acc" d="{rays}"/>
<rect x="360" y="70" width="40" height="70" rx="7"/><path d="M374 128h12"/><path class="acc" d="M408 90l12-4M408 105h13M408 120l12 4"/>
<path stroke-dasharray="4 8" d="M240 100H330"/>
</svg>""", caption)


def illu_classroom(caption):
    """A child at a desk on the left, the board far on the right; red dashes = the long look to the board."""
    return illu(f"""<svg {SVG_LINE.format("0 0 520 200")}>
<rect x="330" y="20" width="170" height="100" rx="4"/><path d="M352 48h90M352 70h120M352 92h70"/>
<circle cx="92" cy="96" r="20"/><path d="M70 150V134Q92 118 114 134V150"/>
<path d="M40 150H190M56 150v40M174 150v40M122 146l34-6"/>
<path class="acc" stroke-dasharray="5 7" d="M116 90L318 62M308 58l10 4-8 7"/>
</svg>""", caption)


def illu_lenses(caption):
    """Three lenses: unifocal (plain), bifocal (reading segment + line), progressive (red corridor from far to near)."""
    return illu(f"""<svg {SVG_LINE.format("0 0 520 170")}>
<rect x="30" y="30" width="130" height="110" rx="40"/>
<rect x="195" y="30" width="130" height="110" rx="40"/><path d="M228 104H292Q292 130 260 132Q228 130 228 104Z"/>
<rect x="360" y="30" width="130" height="110" rx="40"/><path class="acc" d="M412 64Q418 92 406 122M438 64Q432 92 444 122"/>
<path stroke-dasharray="3 6" d="M374 98l18 26M476 98l-18 26"/>
</svg>""", caption)


def build_post(lang, base_slug, text, shapes, colour, rel_slugs):
    """Article built like build_soleil: hero, 'in short' + outline, anchored sections, FAQ, CTA, related."""
    set_lang(lang)
    slug = HOME[lang] + base_slug
    t = text
    h1 = POST_H1[slug]
    pill, faq_h2 = t.get("pill", "Guide"), t.get("faq_h2", "Questions fréquentes")
    a = lambda target, txt: f'<a href="{link(target, slug)}">{txt}</a>'
    article = {"@type": "BlogPosting", "isPartOf": {"@id": SITE + HOME[lang] + BLOG + "#blog"}, "@id": SITE + slug + "#article", "headline": h1, "inLanguage": UI[lang]["html"],
               "datePublished": t["published"], "dateModified": TODAY, "image": share_img(slug), "citation": [SRC[k][1] for k, *_ in SOURCES[base(slug)]],
               "author": author(lang), "publisher": {"@id": SITE + "#magasin"}, "mainEntityOfPage": {"@id": SITE + slug + "#page"}}
    # background alternates by position, so inserting a section never puts two grey blocks side by side
    parts = [(anchor, title, section(title, inner, "block--mist" if i % 2 else "", anchor)) for i, (anchor, title, inner, _cls) in enumerate(t["sections"](a, t))]
    parts.append(("questions", faq_h2, faq_block(faq_h2, t["faq"], slug)))
    html = head(slug, extra=graph(slug, [article]) + "\n") + chrome_top(slug) + f"""
<main id="contenu">
{page_hero(slug, pill, h1, " ".join(t["summary"][:2]), t["msg"], art_frames(shapes, colour))}
{article_intro(lang, t["summary"], parts, t["published"], t["lead"], slug)}
{"".join(h for _a, _t, h in parts)}
{sources_html(slug)}{cta_band(t["cta"][0], t["cta"][1], t["msg"], slug)}
{related(slug, [HOME[lang] + r for r in rel_slugs])}
</main>
""" + chrome_bottom(slug)
    write(slug, html)


HOURS_FR = "du lundi au vendredi de 10h à 13h30 et de 15h30 à 20h30, le samedi de 10h à 14h"

SIGNES_TEXT = dict(
    published="2026-12-11",
    msg="Bonjour UVISION, je voudrais faire contrôler ma vue.",
    lead="Vous plissez les yeux devant la télé, vous éloignez votre téléphone pour lire un message, vous avez mal à la tête après une journée d’écran ? Ces gênes s’installent lentement et l’on s’y habitue. Voici celles qui méritent un contrôle de la vue, et celles qui demandent un ophtalmologue sans attendre.",
    summary=[
        "Plisser les yeux, éloigner le téléphone, relire deux fois la même ligne : ces gênes s’installent doucement et justifient un contrôle de la vue.",
        "Des yeux fatigués ou une tête lourde après la lecture ou l’écran : vérifiez que votre correction est encore adaptée.",
        "Une baisse de vue brutale, des éclairs, un voile ou un œil rouge et douloureux : allez chez l’ophtalmologue ou aux urgences le jour même.",
        "Le contrôle de la vue est gratuit au magasin UVISION, au Lot Ennaim II à Meknès.",
    ],
    illu_read="Le téléphone part de plus en plus loin pour lire un message : un des signes les plus fréquents après 40 ans.",
    sections=lambda a, t: [
        ("loin", "Signe 1 : vous plissez les yeux pour lire de loin", paras(
            "Le numéro du bus, les panneaux sur la route de Fès, les sous-titres à la télévision : si vous devez plisser les yeux pour les lire, ou si vous les lisez après les personnes qui sont avec vous, votre vue de loin a peut-être changé.",
            "Plisser les paupières rend l’image un peu plus nette sur le moment. C’est un réflexe, et il fatigue. Beaucoup de gens le font depuis des mois sans s’en rendre compte : c’est souvent un proche qui le remarque le premier.",
            "La gêne est souvent plus forte le soir, quand la lumière baisse, ou en voiture de nuit, quand les phares d’en face éblouissent davantage."), ""),
        ("pres", "Signe 2 : vous éloignez votre téléphone pour lire",
         paras("Vous tenez le menu du restaurant à bout de bras, vous agrandissez le texte sur votre téléphone, vous lisez mieux en plein jour que sous la lampe du salon ? Après 40 ans, c’est l’un des changements les plus fréquents : la vision de près devient moins confortable, peu à peu.",
               "D’autres gestes trahissent la même gêne : vous enfilez une aiguille près de la fenêtre, vous demandez à quelqu’un de lire la notice d’un médicament, vous allumez une lampe de plus pour lire le journal.")
         + illu_reading(t["illu_read"])
         + paras(f"Un contrôle permet de savoir si une correction pour la lecture vous aiderait. Les verres unifocaux et progressifs sont présentés sur la page {a('lunettes-de-vue/', 'Lunettes de vue')}."), "block--mist"),
        ("fatigue", "Signe 3 : yeux fatigués et tête lourde en fin de journée", paras(
            "Une vue mal corrigée oblige les yeux à un effort continu pour garder l’image nette. Après une journée au bureau, devant l’ordinateur ou au volant, cet effort peut se sentir : yeux qui piquent, paupières lourdes, tête lourde le soir.",
            "Les maux de tête ont beaucoup d’autres causes. S’ils sont fréquents, forts ou inhabituels, parlez-en à votre médecin. Si la gêne arrive surtout après la lecture ou l’écran, faire vérifier votre vue est une étape simple.",
            f"Nos réglages pour le poste de travail sont réunis dans l’article {a(FATIGUE, 'Fatigue oculaire devant les écrans')}."), ""),
        ("lunettes", "Signe 4 : vos lunettes actuelles ne suffisent plus", paras(
            "Vous enlevez vos lunettes pour lire de près, vous les remontez sur le nez pour mieux voir, ou vous voyez mieux avec une ancienne paire qu’avec la nouvelle : la correction ne correspond peut-être plus à vos yeux.",
            "La gêne ne vient pas toujours de la correction. Des verres rayés, ou une monture qui a bougé et place les verres trop bas, peuvent aussi brouiller l’image.",
            "Une paire achetée il y a plusieurs années a été faite pour votre vue de l’époque. Si vous ne vous souvenez plus de votre dernier contrôle, c’est une raison suffisante d’en faire un.",
            "Venez avec vos lunettes actuelles et votre dernière ordonnance si vous l’avez : nous regardons d’abord d’où vient le problème, des verres, de la monture ou de la correction."), "block--mist"),
        ("enfants", "Signe 5 : chez l’enfant, des signes qu’il ne dira pas",
         paras("Un enfant qui voit flou pense souvent que tout le monde voit comme lui. Les signes viennent plutôt de son comportement.")
         + checklist([
             "Il s’approche très près de la télévision ou de sa tablette.",
             "Il plisse les yeux, cligne beaucoup ou se frotte souvent les yeux.",
             "Il penche la tête ou ferme un œil pour regarder.",
             "Il a du mal à recopier ce qui est écrit au tableau.",
         ])
         + paras(f"Chez l’enfant, le premier rendez-vous se prend chez l’ophtalmologue : c’est lui qui examine les yeux et prescrit. Avec l’ordonnance, nous choisissons ensuite une monture à sa taille (voir {a('lunettes-enfant/', 'Lunettes pour enfants')})."), ""),
        ("urgence", "Quand il faut voir l’ophtalmologue sans attendre",
         paras("Certains signes ne relèvent pas de l’opticien. Allez chez un ophtalmologue ou aux urgences le jour même si vous remarquez :")
         + checklist([
             "une baisse de vue brutale, d’un œil ou des deux ;",
             "des éclairs lumineux, une pluie de points noirs ou un voile qui descend devant un œil ;",
             "un œil rouge et douloureux, ou une forte gêne à la lumière ;",
             "une vision double qui apparaît d’un coup ;",
             "un choc ou un produit dans l’œil.",
         ])
         + paras("Dans ces cas, ne passez pas d’abord au magasin : allez directement chez le médecin.",
                 "Si vous avez du diabète ou de la tension, votre médecin vous indique à quel rythme faire surveiller vos yeux chez l’ophtalmologue."), "block--mist"),
        ("controle", "Quand faire un examen de vue chez l’opticien ?", paras(
            "Dès qu’un des quatre premiers signes de cet article apparaît, ou quand vos lunettes ont quelques années et que vous avez l’impression de moins bien voir.",
            "Chez UVISION, le contrôle de la vue est gratuit, au 58 Magasin, 1 Lot Ennaim II, à Meknès. C’est un contrôle d’opticien, pour savoir si votre vue a changé et si une correction peut vous aider. Ce n’est pas un examen médical : il ne cherche pas de maladie de l’œil et ne remplace pas une consultation chez l’ophtalmologue.")
         + checklist([
             "Apportez vos lunettes actuelles, même anciennes.",
             "Apportez votre dernière ordonnance si vous en avez une.",
             "Si vous portez des lentilles de contact, apportez leur boîte ou leur référence.",
         ])
         + paras(f"Le magasin est ouvert {HOURS_FR}. Tout le détail est sur la page {a('examen-de-vue/', 'Contrôle de la vue')}."), ""),
    ],
    faq=[
        ("Le contrôle de la vue chez UVISION est-il payant ?",
         "Non, il est gratuit au magasin de Lot Ennaim II, à Meknès. C’est un contrôle d’opticien, pas une consultation médicale."),
        ("Le contrôle de la vue remplace-t-il l’ophtalmologue ?",
         "Non. Il dit si votre vue a changé et si une correction peut aider. Pour un examen des yeux, une maladie ou un symptôme inhabituel, consultez un ophtalmologue."),
        ("Tous les combien faut-il faire contrôler sa vue ?",
         "Il n’y a pas de règle unique : votre ophtalmologue vous indique le bon rythme selon votre âge et votre santé. Côté lunettes, faites vérifier votre vue dès qu’un des signes de cet article apparaît."),
    ],
    cta=("Faites contrôler votre vue au magasin", "Le contrôle est gratuit, au 58 Magasin, 1 Lot Ennaim II à Meknès. Dites-nous sur WhatsApp quand vous comptez passer, et apportez vos lunettes actuelles."),
)

FATIGUE_TEXT = dict(
    published="2026-12-11",
    msg="Bonjour UVISION, j’ai les yeux fatigués devant l’écran, je voudrais faire contrôler ma vue.",
    lead="Les yeux qui piquent à 17 heures, la vue qui se brouille après deux heures sur un tableau Excel, l’envie de fermer les paupières dans le taxi du retour : la fatigue oculaire touche beaucoup de personnes qui passent leur journée devant un écran. Voici sept réglages à faire dès aujourd’hui, au bureau comme à la maison.",
    summary=[
        "Toutes les 20 minutes, regardez au loin pendant une vingtaine de secondes.",
        "Écran à bout de bras, haut de l’écran à hauteur des yeux ou un peu plus bas, fenêtre sur le côté.",
        "Devant un écran, on cligne moins des yeux : pensez-y, surtout sous la climatisation.",
        "Si la gêne revient chaque jour malgré ces réglages, faites contrôler votre vue ; avec douleur ou rougeur, consultez un ophtalmologue.",
    ],
    illu_desk="Le haut de l’écran à hauteur des yeux, à environ un bras de distance, la fenêtre sur le côté : et toutes les 20 minutes, un regard au loin.",
    sections=lambda a, t: [
        ("reconnaitre", "Fatigue oculaire : comment la reconnaître", paras(
            "Elle arrive en fin de matinée ou en fin de journée, après un long moment sur l’ordinateur, la tablette ou le téléphone. Les yeux piquent ou brûlent, ils semblent secs ou au contraire pleurent, la vue se brouille par moments, les paupières sont lourdes.",
            "Ces gênes s’atténuent souvent après une pause ou une nuit de repos. Les sept solutions ci-dessous visent les causes les plus courantes : regarder de près sans pause, un écran mal placé, des reflets, moins de clignements, une correction qui n’est plus adaptée."), ""),
        ("20-20-20", "1. Appliquez la règle des 20-20-20",
         paras("Toutes les 20 minutes, regardez quelque chose d’éloigné, à 6 mètres environ (20 pieds), pendant 20 secondes. Vos yeux font la mise au point de près en continu devant un écran ; regarder au loin les relâche.",
               "Le plus dur est d’y penser. Mettez un rappel sur votre téléphone, ou profitez de chaque appel pour regarder par la fenêtre.")
         + illu_desk(t["illu_desk"]), "block--mist"),
        ("distance", "2. Éloignez l’écran à bout de bras", paras(
            "Un écran d’ordinateur se place à environ un bras de distance, soit 50 à 70 cm. Plus près, les yeux travaillent davantage.",
            "Si le texte paraît trop petit à cette distance, agrandissez-le plutôt que d’avancer la tête. Le téléphone aussi gagne à être tenu un peu plus loin du visage."), ""),
        ("hauteur", "3. Placez le haut de l’écran à hauteur des yeux", paras(
            "Le haut de l’écran se règle à hauteur des yeux ou légèrement en dessous : vous regardez ainsi un peu vers le bas, les paupières couvrent davantage les yeux et ils sèchent moins vite.",
            "Avec un ordinateur portable, l’écran est souvent trop bas et l’on se penche. Surélevez-le sur un support ou quelques livres, et branchez un clavier séparé."), "block--mist"),
        ("lumiere", "4. Réglez la lumière et les reflets", paras(
            "Placez votre bureau pour que la fenêtre soit sur le côté de l’écran, pas derrière lui ni dans votre dos : en face, elle éblouit ; derrière vous, elle se reflète dans l’écran.",
            "Réglez la luminosité de l’écran proche de celle de la pièce. Un écran très lumineux dans une pièce sombre, le soir, fatigue vite. Une lampe d’appoint allumée derrière l’écran adoucit l’écart."), ""),
        ("cligner", "5. Clignez des yeux et surveillez l’air ambiant", paras(
            "Concentré sur un écran, on cligne moins souvent des yeux, et ils s’assèchent. Prenez l’habitude de cligner franchement quelques fois de suite pendant vos pauses.",
            "La climatisation et le ventilateur dirigés vers le visage assèchent aussi les yeux : orientez-les ailleurs. Pour des gouttes pour les yeux, demandez conseil à votre pharmacien ou à votre médecin."), "block--mist"),
        ("texte", "6. Agrandissez le texte et soignez le contraste", paras(
            "Un texte petit ou pâle oblige à forcer. Sur ordinateur, Ctrl et + agrandissent la page ; sur téléphone, la taille du texte se règle dans les paramètres d’affichage.",
            "Un texte sombre sur fond clair, ou clair sur fond sombre, se lit mieux qu’un gris sur gris. Le mode sombre convient à certaines personnes et pas à d’autres : gardez celui où vous lisez sans effort."), ""),
        ("correction", "7. Vérifiez que votre vue est bien corrigée", paras(
            "Une petite erreur de correction, sans gêne au quotidien, peut se faire sentir après des heures d’écran. Des lunettes vieilles de quelques années aussi.",
            "Après 40 ans, la question de la distance compte : des lunettes pour lire, prévues pour un livre tenu près des yeux, ne sont pas forcément confortables pour un écran placé plus loin. Dites-nous à quelle distance vous travaillez : la correction peut être pensée pour cet usage.",
            f"Le contrôle de la vue est gratuit au magasin (voir {a('examen-de-vue/', 'Contrôle de la vue')}). Les autres signes qui doivent vous y amener sont dans l’article {a(SIGNES, '5 signes qu’il faut faire contrôler votre vue')}."), "block--mist"),
        ("lumiere-bleue", "Et les lunettes anti-lumière bleue ?", paras(
            f"On les présente souvent comme la solution à la fatigue oculaire. Une revue Cochrane de 2023 n’a pas montré qu’elles la réduisent à court terme. Nous faisons le point dans l’article {a(BLEUE, 'Lunettes anti-lumière bleue : arnaque ou vraiment efficaces ?')}."), ""),
        ("ophtalmologue", "Quand consulter un ophtalmologue", paras(
            "Consultez un ophtalmologue si la gêne ne passe pas avec le repos, si un œil est rouge ou douloureux, si la lumière devient difficile à supporter, ou si vous voyez moins bien d’un coup. Dans ces cas, n’attendez pas de nouvelles lunettes pour consulter."), "block--mist"),
    ],
    faq=[
        ("Le mode sombre réduit-il la fatigue oculaire ?",
         "Cela dépend des personnes. Ce qui compte d’abord, c’est un texte bien contrasté et un écran dont la luminosité est proche de celle de la pièce. Essayez les deux modes et gardez celui où vous lisez sans effort."),
        ("Faut-il des lunettes spéciales pour l’ordinateur ?",
         "Pas forcément. Commencez par les réglages de cet article. Si vous portez déjà des lunettes et passez plusieurs heures sur écran, parlez-nous de la distance de votre écran : la correction peut être prévue pour cette distance."),
        ("Les gouttes pour les yeux aident-elles ?",
         "Demandez à votre pharmacien ou à votre médecin. En tant qu’opticien, nous ne conseillons pas de traitement."),
    ],
    cta=("Votre vue est-elle adaptée à votre écran ?", "Passez faire contrôler votre vue gratuitement au magasin de Lot Ennaim II, à Meknès. Dites-nous sur WhatsApp à quelle distance vous travaillez, et apportez vos lunettes actuelles."),
)

BLEUE_TEXT = dict(
    published="2026-12-11",
    msg="Bonjour UVISION, j’ai une question sur les lunettes anti-lumière bleue.",
    lead="« Protège vos yeux des écrans », « dormez mieux », « fini la fatigue » : les verres anti-lumière bleue sont vendus avec de grandes promesses. Voici ce que ces verres filtrent, ce que disent les études, et comment décider si vous en avez besoin.",
    summary=[
        "Les verres anti-lumière bleue filtrent une partie de la lumière bleue ; selon le verre, ils ont un reflet bleuté ou une légère teinte jaune.",
        "Une revue Cochrane publiée en 2023 n’a pas montré qu’ils réduisent la fatigue visuelle à court terme.",
        "Contre la fatigue devant l’écran, commencez par les pauses, la distance, la lumière et une correction à jour.",
        "Vous aimez ces verres et voyez bien avec ? Choisissez-les pour le confort, sans y voir une protection médicale.",
    ],
    illu_sun="Le soleil, même voilé, envoie bien plus de lumière bleue qu’un écran de téléphone tenu près des yeux.",
    sections=lambda a, t: [
        ("definition", "Lunettes anti-lumière bleue : de quoi parle-t-on ?", paras(
            "La lumière visible va du violet au rouge. La lumière bleue en est une partie, présente dans la lumière du jour, dans les ampoules LED et dans les écrans.",
            "Les verres dits « anti-lumière bleue » en filtrent une partie. Deux techniques existent : un traitement en surface, qui renvoie une partie du bleu et donne au verre un reflet bleuté quand on le regarde de côté, ou une matière qui absorbe le bleu et donne aux verres une légère teinte jaune.",
            "Ce filtre peut s’ajouter sur des verres correcteurs ou exister sur des verres sans correction, vendus comme « lunettes pour écran ».",
            "La part de bleu filtrée varie beaucoup d’un verre à l’autre. Sur une fiche produit, demandez le pourcentage, et sur quelle partie de la lumière bleue il est mesuré."), ""),
        ("soleil", "Un écran envoie beaucoup moins de lumière bleue que le soleil",
         paras("Les publicités montrent souvent un écran qui « bombarde » les yeux de lumière bleue. La plus grande source de lumière bleue de votre journée reste le soleil. Une matinée dehors à Meknès, même par temps couvert, en apporte en général bien plus que des heures devant un ordinateur.")
         + illu_sun_screen(t["illu_sun"])
         + paras(f"Dehors, ce sont donc les {a('lunettes-de-soleil/', 'lunettes de soleil')} qui réduisent le plus la lumière qui arrive à vos yeux, bleue comprise.",
                 "Les écrans fatiguent pour d’autres raisons, détaillées plus bas."), "block--mist"),
        ("etudes", "Ce que disent les études", paras(
            "En 2023, une revue Cochrane a rassemblé les essais qui comparent des verres filtrant la lumière bleue à des verres ordinaires. Cochrane est un réseau international qui fait la synthèse des études publiées pour en tirer ce qui est solide.",
            "Sa conclusion : ces verres pourraient ne pas réduire la fatigue visuelle liée à l’ordinateur à court terme, par rapport à des verres sans filtre. Sur le sommeil, les résultats ne permettent pas de conclure. Sur la santé de la rétine à long terme, les études manquent.",
            "Les promesses de protection ou de meilleur sommeil ne sont pas démontrées à ce jour. C’est pourquoi nous ne présentons pas ces verres comme une solution garantie.",
            "La revue ne signale pas de danger ; le bénéfice annoncé dans les publicités n’est pas démontré."), ""),
        ("anti-reflet", "Anti-lumière bleue et anti-reflet : deux choses différentes", paras(
            "On confond souvent les deux. Un traitement anti-reflet réduit les reflets à la surface des verres : ceux que vous voyez en regardant l’écran sous les néons du bureau, et ceux que les autres voient sur vos lunettes en photo ou en visioconférence. Il ne filtre pas la lumière bleue.",
            "Un verre anti-lumière bleue, lui, retient une partie du bleu. Certains verres combinent les deux. Si un vendeur vous propose « un verre pour les écrans », demandez lequel des deux il désigne."), "block--mist"),
        ("fatigue", "Pourquoi vos yeux fatiguent quand même devant l’écran", paras(
            "La fatigue devant un écran vient surtout de la façon dont on le regarde. On fixe une distance proche pendant des heures, on cligne moins des yeux, l’écran est mal placé ou plein de reflets, et la correction n’est parfois plus adaptée.",
            f"Ces causes se corrigent sans filtre. Nos sept réglages, de la règle des 20-20-20 à la hauteur de l’écran, sont dans l’article {a(FATIGUE, 'Fatigue oculaire devant les écrans')}."), "block--mist"),
        ("sommeil", "Et le sommeil ?", paras(
            "On lit souvent que la lumière bleue du téléphone, le soir, empêche de dormir. La revue Cochrane n’a pas trouvé assez de données pour dire que des verres filtrants améliorent le sommeil.",
            "Des gestes gratuits restent à essayer : baisser la luminosité le soir, activer le mode nuit du téléphone, poser le téléphone un moment avant de dormir. Si vous dormez mal de façon durable, parlez-en à votre médecin."), ""),
        ("arnaque", "Alors, arnaque ou pas ?", paras(
            "Le verre lui-même n’est pas une arnaque : il filtre bien une partie de la lumière bleue, et certaines personnes le trouvent agréable. Le problème vient des promesses qui l’accompagnent. Méfiez-vous d’un vendeur qui vous dit que ces verres :")
         + checklist([
             "« protègent la rétine » ou empêchent une maladie des yeux ;",
             "« suppriment » la fatigue oculaire ou les maux de tête ;",
             "sont indispensables pour un enfant qui utilise une tablette.",
         ])
         + paras("Aucune de ces promesses n’est démontrée. Un enfant qui se plaint de ses yeux ou s’approche de l’écran doit voir un ophtalmologue : un filtre ne remplace pas cet examen."), "block--mist"),
        ("ecrans", "Lunettes pour les écrans : ce qui aide vraiment à choisir",
         paras("Si vous passez vos journées devant un écran et cherchez des lunettes pour les écrans, voici ce qui compte, dans l’ordre.")
         + checklist([
             "Une correction à jour : c’est elle qui vous évite de forcer. Le contrôle de la vue est gratuit au magasin.",
             "Une correction pensée pour la distance de votre écran, surtout après 40 ans : un écran se regarde plus loin qu’un livre.",
             "Une monture stable, qui ne glisse pas quand vous baissez les yeux vers le clavier.",
             "Le filtre lumière bleue, en option si vous le souhaitez, en sachant ce qu’il fait et ce qu’il ne fait pas.",
         ])
         + paras(f"Les verres unifocaux et progressifs sont présentés sur la page {a('lunettes-de-vue/', 'Lunettes de vue')}. Si vous voyez parfaitement sans lunettes, des verres filtrants sans correction ne sont pas nécessaires pour travailler sur écran."), ""),
        ("couleurs", "Avant d’acheter : la teinte et les couleurs", paras(
            "Les verres qui absorbent davantage de bleu ont une teinte jaune plus visible. Elle modifie un peu les couleurs : à éviter si vous retouchez des photos, faites du graphisme ou choisissez des tissus. Les verres traités en surface restent presque clairs, avec un reflet bleuté sur les photos prises au flash.",
            "Le mieux est de regarder à travers les deux avant de décider, devant un écran et devant une feuille blanche.",
            f"Pour conduire la nuit, gardez des verres clairs : une teinte, même légère et jaune, réduit la lumière qui arrive aux yeux au moment où ils en manquent (voir {a(SOLEIL, 'Lunettes de soleil pour conduire')})."), "block--mist"),
        ("magasin", "Au magasin UVISION : comment nous en parlons avec vous", paras(
            "Nous proposons le traitement anti-lumière bleue parmi les options de verres, sans le présenter comme indispensable. Dites-nous combien d’heures vous passez sur écran et à quelle distance : nous vous expliquons les options et leur prix avant toute décision.",
            f"Le magasin est au 58 Magasin, 1 Lot Ennaim II, à Meknès, ouvert {HOURS_FR}. Pour tout symptôme qui inquiète (douleur, rougeur, baisse de vue), consultez un ophtalmologue."), ""),
    ],
    faq=[
        ("Peut-on porter des lunettes anti-lumière bleue toute la journée ?",
         "Oui, si vous voyez bien avec et qu’elles sont confortables. Si les verres ont une teinte jaune, gardez en tête qu’ils changent un peu les couleurs."),
        ("Les lunettes anti-lumière bleue aident-elles à dormir ?",
         "La revue Cochrane de 2023 n’a pas trouvé assez de données pour l’affirmer. Baisser la luminosité le soir et poser le téléphone avant de dormir sont des gestes simples à essayer d’abord."),
        ("Faut-il des verres anti-lumière bleue pour les enfants ?",
         "Rien ne montre qu’ils soient nécessaires. Si votre enfant se plaint de ses yeux ou s’approche de l’écran, consultez un ophtalmologue. Des pauses régulières et un écran tenu à bonne distance sont des réglages simples à mettre en place."),
        ("Le mode nuit du téléphone suffit-il ?",
         "Il rend l’écran plus chaud le soir, gratuitement. Ce n’est pas un traitement, mais beaucoup de personnes le trouvent plus agréable. Rien ne vous empêche de l’essayer avant d’acheter des verres."),
    ],
    cta=("Parlez-nous de vos journées d’écran", "Dites-nous sur WhatsApp combien d’heures vous passez sur écran et à quelle distance. Au magasin de Lot Ennaim II, à Meknès, nous regardons vos lunettes actuelles, et le contrôle de la vue est gratuit."),
)

ENFANT_TEXT = dict(
    published="2026-12-21",
    msg="Bonjour UVISION, j’ai l’ordonnance de mon enfant, je cherche des lunettes pour lui.",
    lead="Votre enfant s’approche de la télévision, plisse les yeux ou peine à recopier le tableau ? Ou rien de tout cela, et vous vous demandez simplement quand faire examiner sa vue. Voici qui examine les yeux d’un enfant, les signes à surveiller, et comment se passe ensuite le choix des lunettes.",
    summary=[
        "Le premier examen de vue d’un enfant se fait chez l’ophtalmologue : il examine les yeux, prescrit si besoin, et vous indique le rythme des contrôles suivants.",
        "Un enfant se rend rarement compte qu’il voit mal : ce sont ses gestes, à la maison et à l’école, qui vous alertent.",
        "Un signe apparaît ? N’attendez pas le prochain rendez-vous prévu. Un œil qui dévie, qui est rouge ou qui fait mal : montrez-le vite au médecin.",
        "Avec l’ordonnance, venez avec votre enfant au magasin UVISION, à Meknès, pour choisir une monture à sa taille.",
    ],
    illu_class="Au fond de la classe, le tableau est loin : un enfant qui voit flou le recopie avec peine, souvent sans le dire.",
    sections=lambda a, t: [
        ("quand", "Examen de vue enfant : quand le faire ?",
         paras("Il n’y a pas une date unique valable pour tous les enfants. Le médecin de votre enfant et l’ophtalmologue fixent le moment du premier examen des yeux, puis le rythme des contrôles. Notez-le dans son carnet de santé, comme les vaccins.",
               "Trois situations méritent de poser la question au médecin sans attendre :")
         + checklist([
             "vous remarquez un des signes décrits plus bas ;",
             "votre enfant entre à l’école, ou ses résultats baissent sans raison claire ;",
             "un parent, un frère ou une sœur porte des lunettes depuis l’enfance.",
         ])
         + paras("Dans ces cas, demandez s’il faut avancer le rendez-vous. La réponse revient au médecin."), ""),
        ("pourquoi", "Pourquoi ne pas attendre qu’il se plaigne", paras(
            "Un enfant qui voit flou pense que tout le monde voit comme lui. Il n’a pas de point de comparaison, et il ne vous dira pas « je vois mal ».",
            "Si un œil voit moins bien que l’autre, le meilleur œil fait souvent le travail. L’enfant semble voir normalement, à la maison comme dans la cour. Seul un examen vérifie chaque œil séparément.",
            "Inutile de s’inquiéter à chaque clignement d’yeux. Faites simplement examiner ses yeux au moment que le médecin indique, même si tout semble aller bien."), ""),
        ("signes", "Les signes à surveiller à la maison et à l’école",
         paras("Ce sont surtout ses gestes qui vous alertent.")
         + checklist([
             "Il s’approche très près de la télévision, de sa tablette ou de son cahier.",
             "Il plisse les yeux, cligne beaucoup ou se frotte souvent les yeux.",
             "Il penche la tête ou ferme un œil pour regarder.",
             "Il a du mal à recopier ce qui est écrit au tableau, ou saute des lignes en lisant.",
             "Il se plaint de maux de tête ou d’yeux fatigués après l’école.",
         ])
         + illu_classroom(t["illu_class"])
         + paras(f"L’enseignant voit votre enfant devant le tableau toute la journée : demandez-lui s’il a remarqué quelque chose. Ces signes sont aussi détaillés dans l’article {a(SIGNES, '5 signes qu’il faut faire contrôler votre vue')}."), ""),
        ("urgence", "Quand consulter rapidement",
         paras("Allez vite chez l’ophtalmologue, ou aux urgences le jour même pour un choc ou un produit dans l’œil, si vous remarquez :")
         + checklist([
             "un œil qui part en dedans ou en dehors, même par moments ;",
             "un reflet blanc dans la pupille, sur une photo ou à la lumière ;",
             "un œil rouge, douloureux ou qui coule beaucoup ;",
             "un choc à l’œil, ou un produit entré dans l’œil ;",
             "une baisse de vue que votre enfant vous signale lui-même.",
         ])
         + paras("Dans ces cas, ne passez pas d’abord au magasin : allez directement chez le médecin."), ""),
        ("ophtalmologue", "Qui fait l’examen : l’ophtalmologue, puis l’opticien",
         paras("L’ophtalmologue est le médecin des yeux. Il examine les yeux de votre enfant, recherche ce qui pourrait gêner sa vision, et rédige une ordonnance si des lunettes sont utiles. C’est aussi lui qui vous dit quand revenir.",
               "L’opticien intervient ensuite : il prépare les verres prescrits et ajuste la monture au visage de l’enfant.",
               "Chez UVISION, le contrôle de la vue gratuit est un contrôle d’opticien. Il ne remplace pas l’examen de l’ophtalmologue, et pour un enfant, le premier rendez-vous se prend chez l’ophtalmologue. Pour ce rendez-vous :")
         + checklist([
             "Apportez le carnet de santé de votre enfant.",
             "Apportez ses anciennes ordonnances, et ses lunettes s’il en porte déjà.",
             "Notez ce que vous avez remarqué, avec des exemples : la télévision, le tableau, les devoirs.",
         ]), ""),
        ("lunettes", "Après l’ordonnance : choisir ses lunettes au magasin", paras(
            "Venez avec votre enfant et son ordonnance. La monture doit être essayée sur lui : largeur, appui sur le nez, tenue derrière les oreilles. Une monture trop grande glisse, et l’enfant finit par regarder par-dessus ses verres.",
            "Laissez-le choisir parmi les montures qui lui vont : un enfant porte plus volontiers des lunettes qu’il a choisies.",
            f"Le prix vous est confirmé avant la commande, et nous préparons les documents pour le remboursement (voir {a('remboursement-amo-mutuelle/', 'Remboursement AMO et mutuelle')}). Les lunettes d’un enfant bougent : repassez au magasin pour les faire ajuster. L’essentiel est résumé sur la page {a('lunettes-enfant/', 'Lunettes pour enfants')}."), ""),
        ("ecrans", "À l’école et devant les écrans", paras(
            "Si votre enfant porte des lunettes, prévenez son enseignant : il pourra vérifier qu’il les garde en classe et, si besoin, le placer plus près du tableau.",
            "Devant la tablette ou la console, des pauses régulières et un écran tenu à bonne distance sont de bons réflexes. Chaque pause est l’occasion de regarder au loin, par la fenêtre ou dehors.",
            f"Rien ne montre que des verres anti-lumière bleue soient nécessaires pour un enfant (voir {a(BLEUE, 'Lunettes anti-lumière bleue')})."), ""),
    ],
    faq=[
        ("À quel âge faire le premier examen de vue d’un enfant ?",
         "Le médecin de votre enfant et l’ophtalmologue indiquent le bon moment, puis le rythme des contrôles. Sans attendre cette date, consultez si vous remarquez un des signes de cet article."),
        ("Le contrôle de la vue gratuit chez UVISION convient-il à un enfant ?",
         "C’est un contrôle d’opticien, pas un examen médical. Pour un enfant, le premier rendez-vous se prend chez l’ophtalmologue, qui examine les yeux et prescrit. Nous intervenons ensuite, pour les lunettes."),
        ("Mon enfant ne veut pas porter ses lunettes, que faire ?",
         "Vérifiez d’abord qu’elles tiennent bien : une monture qui glisse ou qui serre se porte mal. Repassez au magasin pour un ajustement. S’il dit mal voir avec, parlez-en à l’ophtalmologue."),
        ("Faut-il venir avec l’enfant pour choisir ses lunettes ?",
         "Oui. La monture s’essaie sur son visage : taille, appui sur le nez, tenue derrière les oreilles. Et il peut donner son avis."),
    ],
    cta=("Vous avez l’ordonnance de votre enfant ?", "Venez avec lui au 58 Magasin, 1 Lot Ennaim II, à Meknès, pour essayer les montures. Dites-nous son âge sur WhatsApp avant de passer."),
)

PROGRESSIFS_TEXT = dict(
    published="2026-12-21",
    msg="Bonjour UVISION, je voudrais un conseil sur les verres progressifs.",
    lead="Vous tenez le téléphone à bout de bras, et l’on vous parle de verres progressifs, de bifocaux, de lunettes de lecture. Voici ce que fait chaque type de verre, l’habitude qu’il demande, et comment choisir selon vos journées.",
    summary=[
        "Vers 40 ans, la vision de près devient souvent moins confortable : c’est un changement courant, appelé presbytie.",
        "Verres unifocaux : une seule distance, nette sur tout le verre. Bifocaux : deux zones séparées par une ligne visible. Progressifs : loin, intermédiaire et près dans le même verre, sans ligne.",
        "Les verres progressifs demandent un temps d’adaptation : on apprend à baisser les yeux pour lire et à tourner la tête pour regarder sur le côté.",
        "Le choix dépend de votre ordonnance et de vos journées. Chez UVISION, à Meknès, nous expliquons les options et leur prix avant la commande.",
    ],
    illu_lens="De gauche à droite : un verre unifocal, net partout ; un verre bifocal, avec sa zone de lecture en bas et sa ligne ; un verre progressif, avec son couloir (en rouge) qui descend du loin vers le près.",
    sections=lambda a, t: [
        ("40-ans", "Pourquoi la lecture se complique vers 40 ans", paras(
            "Le menu du restaurant tenu plus loin, les petits caractères d’une notice qui se brouillent, une lampe de plus pour lire le soir : ces gestes apparaissent souvent autour de 40 ou 45 ans, même chez des personnes qui ont toujours bien vu.",
            "Ce changement s’appelle la presbytie. Avec l’âge, l’œil fait moins facilement la mise au point de près. C’est une évolution normale, qui arrive à presque tout le monde, et la correction peut changer au fil des années.",
            f"Si vous portez déjà des lunettes pour voir de loin, la question devient : comment voir net de loin et de près avec une seule paire ? Les signes qui doivent vous amener à un contrôle sont réunis dans l’article {a(SIGNES, '5 signes qu’il faut faire contrôler votre vue')}."), ""),
        ("unifocaux", "Verres unifocaux (monofocaux) : une seule distance", paras(
            "Un verre unifocal, qu’on appelle aussi monofocal, corrige une seule distance. Toute la surface du verre donne la même correction : l’image est nette partout, sans zone à chercher.",
            "Pour la presbytie, c’est le principe des lunettes de lecture. Elles rendent le livre ou le téléphone nets, mais au-delà de la distance de lecture la vue se brouille : on les enlève pour regarder au loin, ou on regarde par-dessus.",
            "Si vous voyez bien de loin sans lunettes et que vous lisez surtout à la maison, une paire pour lire peut suffire. Si vous avez déjà une correction de loin, il vous faut deux paires, et passer de l’une à l’autre dans la journée."), ""),
        ("bifocaux", "Verres bifocaux : deux zones et une ligne", paras(
            "Le verre bifocal réunit deux corrections : le loin dans la partie haute, le près dans une petite zone en bas, séparée par une ligne visible.",
            "On passe du loin au près en baissant les yeux, sans changer de lunettes. Ses limites sont connues : la ligne se voit sur le verre, l’image saute quand le regard la franchit, et rien n’est prévu pour la distance intermédiaire, celle de l’écran ou du tableau de bord.",
            "Certaines personnes portent des bifocaux depuis des années et s’y sentent bien. Si c’est votre cas, apportez vos lunettes : nous vous disons ce que nous pouvons vous proposer."), ""),
        ("progressifs", "Verres progressifs : loin, intermédiaire et près dans un même verre",
         paras("Le verre progressif change de correction du haut vers le bas, sans ligne : le loin en haut, l’intermédiaire au milieu pour l’écran ou le tableau de bord, le près en bas pour lire.")
         + illu_lenses(t["illu_lens"])
         + paras("Entre ces zones, la correction passe par un couloir étroit. Sur les côtés du bas du verre, l’image est moins nette : c’est le fonctionnement normal d’un verre progressif. On prend l’habitude de tourner la tête plutôt que les yeux pour regarder de côté.",
                 "De l’extérieur, rien ne distingue un verre progressif d’un verre ordinaire. La même paire peut vous suivre du matin au soir : conduire, lire un message, travailler sur l’ordinateur."), ""),
        ("comparatif", "Unifocaux, bifocaux ou progressifs : le comparatif",
         checklist([
             "Unifocaux : une distance nette sur tout le verre, aucune adaptation, mais une paire par distance (lecture ou loin).",
             "Bifocaux : loin et près dans le même verre, une ligne visible, un saut d’image, pas de zone intermédiaire.",
             "Progressifs : loin, intermédiaire et près, sans ligne ; une zone de lecture plus étroite et un temps d’adaptation.",
         ])
         + paras("Aucun verre n’est le meilleur pour tout le monde. Celui qui vous convient dépend de votre correction, de vos habitudes et du compromis que vous acceptez."), ""),
        ("adaptation", "S’habituer aux verres progressifs",
         paras("Les premiers jours, le sol peut sembler un peu plus proche dans les escaliers, et les côtés un peu flous. Le temps d’adaptation varie d’une personne à l’autre : souvent quelques jours, parfois plus. Quelques gestes aident :")
         + checklist([
             "Portez-les toute la journée dès le début, plutôt que par moments.",
             "Pour lire, baissez les yeux et gardez la tête droite ; pour regarder sur le côté, tournez la tête.",
             "Dans les escaliers, regardez par le haut du verre en inclinant un peu la tête.",
             "Attendez d’être à l’aise avec vos nouveaux verres avant de reprendre le volant.",
         ])
         + paras("Si la gêne ne diminue pas, revenez au magasin avec vos lunettes : la position des verres devant les yeux compte beaucoup, et une monture qui a bougé se réajuste. Pour une gêne inhabituelle ou une vue qui baisse, consultez un ophtalmologue."), ""),
        ("choisir", "Lunettes progressives à 40 ans : comment choisir",
         paras("Partez de vos journées plutôt que du nom du verre. Dites-nous ce que vous faites, et à quelle distance : lecture, couture, ordinateur, comptoir, conduite.")
         + checklist([
             "Vous voyez bien de loin et lisez peu : une paire de lecture en verres unifocaux peut suffire.",
             "Vous portez déjà des lunettes de loin et lisez souvent : les verres progressifs évitent de changer de paire.",
             "Vous passez vos journées sur écran : dites-nous à quelle distance est votre écran, la zone intermédiaire compte.",
         ])
         + paras(f"La monture doit être assez haute pour loger les trois zones du verre progressif : nous le vérifions à l’essayage (voir aussi {a(GUIDE, 'Lunettes selon la forme du visage')}).",
                 f"Venez avec votre ordonnance et vos lunettes actuelles au 58 Magasin, 1 Lot Ennaim II, à Meknès, ouvert {HOURS_FR}. Nous proposons des verres unifocaux et progressifs, et nous vous expliquons les options et leur prix avant toute commande. Les types de verres sont aussi présentés sur la page {a('lunettes-de-vue/', 'Lunettes de vue')}.",
                 f"Pas d’ordonnance récente ? Le contrôle de la vue est gratuit au magasin (voir {a('examen-de-vue/', 'Contrôle de la vue')}). Pour un examen médical des yeux, consultez un ophtalmologue."), ""),
    ],
    faq=[
        ("Peut-on porter des verres progressifs dès 40 ans ?",
         "Oui, si votre ordonnance comporte une correction de près et que vous avez aussi besoin de voir net de loin. L’âge ne décide pas seul : votre correction et vos habitudes comptent davantage."),
        ("Combien de temps faut-il pour s’habituer aux verres progressifs ?",
         "Cela varie d’une personne à l’autre : souvent quelques jours, parfois plus. Portez-les toute la journée dès le début. Si la gêne persiste, revenez au magasin avec vos lunettes."),
        ("Des lunettes loupes toutes prêtes suffisent-elles ?",
         "Elles donnent la même correction aux deux yeux et ne tiennent pas compte d’une correction de loin. Faites d’abord contrôler votre vue ; pour un examen médical, consultez un ophtalmologue."),
        ("Les verres progressifs conviennent-ils pour l’ordinateur ?",
         "La zone intermédiaire sert à l’écran, mais elle est plus étroite que le reste du verre. Dites-nous combien d’heures vous passez sur écran et à quelle distance : nous vous expliquons les options."),
    ],
    cta=("Vous hésitez entre deux types de verres ?", "Apportez votre ordonnance et vos lunettes actuelles au magasin de Lot Ennaim II, à Meknès. Dites-nous d’abord sur WhatsApp ce que vous faites dans la journée : nous vous expliquons les options et leur prix avant la commande."),
)

# (slug, text, hero frames, hero colour, related pages); Arabic twins in POSTS_AR
POSTS_FR = [
    (PROGRESSIFS, PROGRESSIFS_TEXT, ["rectangulaire", "carree"], "rouge", ["lunettes-de-vue/", SIGNES, FATIGUE, "examen-de-vue/"]),
    (ENFANT, ENFANT_TEXT, ["ronde", "ovale"], "noir", ["lunettes-enfant/", SIGNES, "examen-de-vue/", "remboursement-amo-mutuelle/"]),
    (SIGNES, SIGNES_TEXT, ["rectangulaire", "ronde"], "rouge", ["examen-de-vue/", FATIGUE, "lunettes-de-vue/", "notre-boutique/"]),
    (FATIGUE, FATIGUE_TEXT, ["rectangulaire", "ovale"], "noir", ["examen-de-vue/", BLEUE, SIGNES, "lunettes-de-vue/"]),
    (BLEUE, BLEUE_TEXT, ["ronde", "rectangulaire"], "rouge", [FATIGUE, "lunettes-de-vue/", "examen-de-vue/", "notre-boutique/"]),
]

HOURS_AR = "من الاثنين إلى الجمعة من 10:00 إلى 13:30 ومن 15:30 إلى 20:30، ويوم السبت من 10:00 إلى 14:00"
SHOP_AR = f"{FACTS['street_ar']} ب{FACTS['city_ar']}"

SIGNES_AR = dict(
    published="2026-12-11", pill="دليل", faq_h2="أسئلة شائعة",
    msg="السلام عليكم UVISION، بغيت نفحص نظري.",
    lead="تغمضون أعينكم نصف إغماضة أمام التلفاز، تبعدون الهاتف لقراءة رسالة، أو تحسون بثقل في الرأس بعد يوم أمام الشاشة؟ هذا الإزعاج يأتي ببطء فنتعوّد عليه. إليكم العلامات التي تستحق فحص النظر، وتلك التي تستدعي طبيب العيون دون انتظار.",
    summary=[
        "تضييق العينين، إبعاد الهاتف، إعادة قراءة السطر نفسه مرتين: هذا الإزعاج يأتي بهدوء، وهو سبب كافٍ لفحص النظر.",
        "عيون متعبة أو رأس ثقيل بعد القراءة أو الشاشة: تأكدوا أن تصحيح نظركم ما زال مناسباً.",
        "انخفاض مفاجئ في النظر، ومضات ضوئية، غشاوة، أو عين حمراء ومؤلمة: اذهبوا إلى طبيب العيون أو المستعجلات في اليوم نفسه.",
        "فحص النظر بالمجان في محل UVISION، في تجزئة النعيم 2 بمكناس.",
    ],
    illu_read="الهاتف يبتعد أكثر فأكثر لقراءة رسالة: من أكثر العلامات انتشاراً بعد سن الأربعين.",
    sections=lambda a, t: [
        ("loin", "العلامة 1: تضيّقون أعينكم لتروا البعيد", paras(
            "رقم الحافلة، اللوحات على طريق فاس، الترجمة على التلفاز: إذا كنتم تضيّقون أعينكم لقراءتها، أو تقرؤونها بعد من معكم، فربما تغيّر نظركم إلى البعيد.",
            "تضييق الجفون يجعل الصورة أوضح قليلاً في اللحظة نفسها. إنها حركة تلقائية، وهي متعبة. كثيرون يفعلونها منذ شهور دون أن ينتبهوا، وغالباً ما يلاحظها أحد المقرّبين أولاً.",
            "يزداد الإزعاج عادة في المساء حين يقل الضوء، أو عند القيادة ليلاً حين تبهر أضواء السيارات المقابلة أكثر."), ""),
        ("pres", "العلامة 2: تبعدون الهاتف لتقرؤوا",
         paras("تمسكون قائمة المطعم بذراع ممدودة، تكبّرون الخط على الهاتف، تقرؤون في ضوء النهار أحسن مما تقرؤون تحت مصباح الصالون؟ بعد سن الأربعين، هذا من أكثر التغيّرات شيوعاً: الرؤية القريبة تصبح أقل راحة شيئاً فشيئاً.",
               "وهناك حركات أخرى تكشف الإزعاج نفسه: تدخلون الخيط في الإبرة قرب النافذة، تطلبون من أحد أن يقرأ لكم ورقة دواء، تشعلون مصباحاً إضافياً لقراءة الجريدة.")
         + illu_reading(t["illu_read"])
         + paras(f"الفحص يبيّن هل يساعدكم تصحيح للقراءة. الزجاج أحادي البؤرة والزجاج التدريجي معروضان في صفحة {a('ar/lunettes-de-vue/', 'النظارات الطبية')}."), "block--mist"),
        ("fatigue", "العلامة 3: عيون متعبة ورأس ثقيل آخر النهار", paras(
            "حين يكون النظر غير مصحّح جيداً، تبذل العينان جهداً مستمراً لإبقاء الصورة واضحة. بعد يوم في المكتب، أمام الحاسوب أو خلف المقود، قد يظهر هذا الجهد: عيون تحرق، جفون ثقيلة، ورأس ثقيل في المساء.",
            "لآلام الرأس أسباب أخرى كثيرة. إذا كانت متكررة أو قوية أو غير معتادة، تحدثوا مع طبيبكم. وإذا جاء الإزعاج خاصة بعد القراءة أو الشاشة، ففحص النظر خطوة بسيطة.",
            f"جمعنا نصائح تنظيم مكان العمل في مقال {a('ar/' + FATIGUE, 'تعب العين أمام الشاشات')}."), ""),
        ("lunettes", "العلامة 4: نظارتكم الحالية لم تعد تكفي", paras(
            "تنزعون النظارة لتقرؤوا من قريب، ترفعونها على الأنف لتروا أحسن، أو ترون بنظارة قديمة أحسن من الجديدة: ربما لم يعد التصحيح مناسباً لأعينكم.",
            "الإزعاج لا يأتي دائماً من التصحيح. زجاج مخدوش، أو إطار تحرّك فنزل الزجاج إلى الأسفل، قد يجعل الصورة ضبابية أيضاً.",
            "النظارة التي اشتريتموها منذ سنوات صُنعت لنظركم في ذلك الوقت. إذا لم تعودوا تتذكرون آخر فحص، فهذا سبب كافٍ لإجراء فحص جديد.",
            "تعالوا بنظارتكم الحالية وبآخر وصفة طبية إن كانت عندكم: ننظر أولاً من أين يأتي المشكل، من الزجاج أو الإطار أو التصحيح."), "block--mist"),
        ("enfants", "العلامة 5: عند الطفل، علامات لن يقولها لكم",
         paras("الطفل الذي يرى بشكل ضبابي يظن غالباً أن الجميع يرى مثله. العلامات تظهر في سلوكه أكثر من كلامه.")
         + checklist([
             "يقترب كثيراً من التلفاز أو من اللوحة الإلكترونية.",
             "يضيّق عينيه، يرمش كثيراً أو يفرك عينيه باستمرار.",
             "يميل رأسه أو يغمض عيناً واحدة لينظر.",
             "يجد صعوبة في نقل ما هو مكتوب على السبورة.",
         ])
         + paras(f"عند الطفل، يكون الموعد الأول عند طبيب العيون: هو من يفحص العينين ويكتب الوصفة. وبالوصفة نختار معكم إطاراً على مقاسه (انظروا {a('ar/lunettes-enfant/', 'نظارات الأطفال')})."), ""),
        ("urgence", "متى يجب الذهاب إلى طبيب العيون دون انتظار",
         paras("بعض العلامات ليست من اختصاص محل النظارات. اذهبوا إلى طبيب العيون أو إلى المستعجلات في اليوم نفسه إذا لاحظتم:")
         + checklist([
             "انخفاضاً مفاجئاً في النظر، في عين واحدة أو في العينين؛",
             "ومضات ضوئية، أو نقاطاً سوداء كثيرة، أو غشاوة تنزل أمام عين واحدة؛",
             "عيناً حمراء ومؤلمة، أو انزعاجاً قوياً من الضوء؛",
             "رؤية مزدوجة تظهر فجأة؛",
             "ضربة في العين أو دخول مادة إليها.",
         ])
         + paras("في هذه الحالات، لا تمرّوا على المحل أولاً: اذهبوا مباشرة إلى الطبيب.",
                 "إذا كان عندكم السكري أو ضغط الدم، فطبيبكم هو من يحدد كل كم تراقبون أعينكم عند طبيب العيون."), "block--mist"),
        ("controle", "متى تفحصون نظركم عند محل النظارات؟", paras(
            "بمجرد ظهور إحدى العلامات الأربع الأولى في هذا المقال، أو حين تمر على نظارتكم بضع سنوات وتحسون أنكم ترون أقل.",
            f"عند UVISION، فحص النظر بالمجان، في {SHOP_AR}. إنه فحص بصري لمعرفة هل تغيّر نظركم وهل يساعدكم تصحيح. ليس فحصاً طبياً: لا يبحث عن أمراض العين ولا يعوّض الاستشارة عند طبيب العيون.")
         + checklist([
             "أحضروا نظارتكم الحالية، حتى لو كانت قديمة.",
             "أحضروا آخر وصفة طبية إن كانت عندكم.",
             "إذا كنتم تلبسون عدسات لاصقة، أحضروا علبتها أو مرجعها.",
         ])
         + paras(f"المحل مفتوح {HOURS_AR}. كل التفاصيل في صفحة {a('ar/examen-de-vue/', 'فحص النظر')}."), ""),
    ],
    faq=[
        ("هل فحص النظر عند UVISION بالمقابل؟",
         "لا، هو بالمجان في المحل بتجزئة النعيم 2 بمكناس. إنه فحص بصري في محل النظارات، وليس استشارة طبية."),
        ("هل يعوّض فحص النظر طبيب العيون؟",
         "لا. هو يبيّن هل تغيّر نظركم وهل يساعدكم تصحيح. لفحص العينين، أو لمرض أو عرض غير معتاد، استشيروا طبيب العيون."),
        ("كل كم يجب فحص النظر؟",
         "لا توجد قاعدة واحدة: طبيب العيون يحدد لكم الإيقاع المناسب حسب سنكم وصحتكم. أما بالنسبة للنظارات، فافحصوا نظركم بمجرد ظهور إحدى علامات هذا المقال."),
    ],
    cta=("افحصوا نظركم في المحل", f"الفحص بالمجان، في {SHOP_AR}. أخبرونا على واتساب متى تنوون المرور، وأحضروا نظارتكم الحالية."),
)

FATIGUE_AR = dict(
    published="2026-12-11", pill="دليل", faq_h2="أسئلة شائعة",
    msg="السلام عليكم UVISION، عينيا كيعياو قدام الشاشة، بغيت نفحص نظري.",
    lead="عيون تحرق على الساعة الخامسة، نظر يضطرب بعد ساعتين على جدول Excel، رغبة في إغماض الجفون في طاكسي العودة: تعب العين يصيب كثيراً ممن يقضون يومهم أمام شاشة. إليكم سبعة تعديلات تبدؤون بها اليوم، في المكتب كما في البيت.",
    summary=[
        "كل 20 دقيقة، انظروا إلى البعيد لمدة عشرين ثانية تقريباً.",
        "الشاشة على بعد ذراع، أعلاها في مستوى العينين أو أسفل قليلاً، والنافذة على الجانب.",
        "أمام الشاشة نرمش أقل: انتبهوا لذلك، خاصة تحت المكيّف.",
        "إذا عاد الإزعاج كل يوم رغم هذه التعديلات، افحصوا نظركم؛ ومع الألم أو الاحمرار، استشيروا طبيب العيون.",
    ],
    illu_desk="أعلى الشاشة في مستوى العينين، على بعد ذراع تقريباً، والنافذة على الجانب: وكل 20 دقيقة، نظرة إلى البعيد.",
    sections=lambda a, t: [
        ("reconnaitre", "تعب العين: كيف تتعرفون عليه", paras(
            "يظهر في آخر الصباح أو آخر النهار، بعد وقت طويل على الحاسوب أو اللوحة الإلكترونية أو الهاتف. العيون تحك أو تحرق، تبدو جافة أو بالعكس تدمع، النظر يضطرب أحياناً، والجفون ثقيلة.",
            "غالباً ما يخف هذا الإزعاج بعد استراحة أو ليلة نوم. الحلول السبعة أسفله تستهدف الأسباب الأكثر شيوعاً: النظر من قريب دون توقف، شاشة في مكان غير مناسب، انعكاسات، رمش أقل، وتصحيح لم يعد مناسباً."), ""),
        ("20-20-20", "1. طبّقوا قاعدة 20-20-20",
         paras("كل 20 دقيقة، انظروا إلى شيء بعيد، على حوالي 6 أمتار (20 قدماً)، لمدة 20 ثانية. أمام الشاشة، تضبط أعينكم الرؤية القريبة بلا توقف؛ والنظر إلى البعيد يريحها.",
               "الصعب هو أن تتذكروا. ضعوا تذكيراً على هاتفكم، أو انظروا من النافذة مع كل مكالمة.")
         + illu_desk(t["illu_desk"]), "block--mist"),
        ("distance", "2. أبعدوا الشاشة بمسافة ذراع", paras(
            "شاشة الحاسوب توضع على بعد ذراع تقريباً، أي من 50 إلى 70 سنتيمتراً. كلما اقتربت، اشتغلت العينان أكثر.",
            "إذا بدا الخط صغيراً جداً على هذه المسافة، كبّروه بدل أن تقرّبوا رأسكم. والهاتف أيضاً من الأفضل أن تمسكوه أبعد قليلاً عن الوجه."), ""),
        ("hauteur", "3. ضعوا أعلى الشاشة في مستوى العينين", paras(
            "يُضبط أعلى الشاشة في مستوى العينين أو أسفل منه بقليل: هكذا تنظرون قليلاً إلى الأسفل، فتغطي الجفون العينين أكثر وتجفّان ببطء أكبر.",
            "مع الحاسوب المحمول، تكون الشاشة غالباً منخفضة جداً فننحني. ارفعوه على حامل أو على بعض الكتب، واستعملوا لوحة مفاتيح منفصلة."), "block--mist"),
        ("lumiere", "4. اضبطوا الإضاءة والانعكاسات", paras(
            "رتّبوا مكتبكم بحيث تكون النافذة على جانب الشاشة، لا خلفها ولا وراء ظهركم: أمامكم تبهركم، ووراءكم تنعكس على الشاشة.",
            "اجعلوا إضاءة الشاشة قريبة من إضاءة الغرفة. شاشة ساطعة جداً في غرفة مظلمة، في المساء، تتعب بسرعة. مصباح صغير مشتعل خلف الشاشة يخفف هذا الفرق."), ""),
        ("cligner", "5. ارمشوا وانتبهوا لهواء الغرفة", paras(
            "حين نركّز على الشاشة نرمش أقل، فتجف العيون. تعوّدوا أن ترمشوا جيداً عدة مرات متتالية أثناء استراحاتكم.",
            "المكيّف والمروحة الموجّهان نحو الوجه يجففان العيون أيضاً: وجّهوهما إلى مكان آخر. بالنسبة لقطرات العين، اطلبوا النصيحة من الصيدلي أو الطبيب."), "block--mist"),
        ("texte", "6. كبّروا الخط واعتنوا بالتباين", paras(
            "الخط الصغير أو الباهت يجبركم على الجهد. على الحاسوب، Ctrl و+ يكبّران الصفحة؛ وعلى الهاتف، يُضبط حجم الخط في إعدادات العرض.",
            "خط داكن على خلفية فاتحة، أو فاتح على خلفية داكنة، يُقرأ أحسن من رمادي على رمادي. الوضع الداكن يناسب البعض ولا يناسب آخرين: احتفظوا بالوضع الذي تقرؤون فيه دون جهد."), ""),
        ("correction", "7. تأكدوا أن نظركم مصحّح جيداً", paras(
            "خطأ صغير في التصحيح، لا يزعج في الحياة اليومية، قد يظهر بعد ساعات أمام الشاشة. وكذلك نظارة عمرها بضع سنوات.",
            "بعد سن الأربعين، تصبح المسافة مهمة: نظارة القراءة، المصممة لكتاب قريب من العينين، ليست بالضرورة مريحة لشاشة موضوعة أبعد. أخبرونا على أي مسافة تشتغلون: يمكن التفكير في التصحيح لهذا الاستعمال.",
            f"فحص النظر بالمجان في المحل (انظروا {a('ar/examen-de-vue/', 'فحص النظر')}). والعلامات الأخرى التي تستدعي المجيء موجودة في مقال {a('ar/' + SIGNES, '5 علامات تقول لكم إن وقت فحص النظر قد حان')}."), "block--mist"),
        ("lumiere-bleue", "وماذا عن نظارات الضوء الأزرق؟", paras(
            f"تُقدَّم غالباً على أنها الحل لتعب العين. مراجعة Cochrane لسنة 2023 لم تُظهر أنها تقلله على المدى القصير. نشرح ذلك في مقال {a('ar/' + BLEUE, 'نظارات الضوء الأزرق: خدعة أم فعّالة حقاً؟')}."), ""),
        ("ophtalmologue", "متى تستشيرون طبيب العيون", paras(
            "استشيروا طبيب العيون إذا لم يزل الإزعاج بالراحة، أو إذا كانت العين حمراء أو مؤلمة، أو إذا أصبح الضوء صعب التحمل، أو إذا صرتم ترون أقل فجأة. في هذه الحالات، لا تنتظروا نظارة جديدة لتستشيروا."), "block--mist"),
    ],
    faq=[
        ("هل يقلل الوضع الداكن تعب العين؟",
         "يختلف ذلك من شخص لآخر. المهم أولاً هو خط واضح التباين وشاشة إضاءتها قريبة من إضاءة الغرفة. جرّبوا الوضعين واحتفظوا بالذي تقرؤون فيه دون جهد."),
        ("هل نحتاج نظارات خاصة للحاسوب؟",
         "ليس بالضرورة. ابدؤوا بتعديلات هذا المقال. إذا كنتم تلبسون نظارات وتقضون عدة ساعات أمام الشاشة، أخبرونا بمسافة شاشتكم: يمكن أن يُصمَّم التصحيح لهذه المسافة."),
        ("هل تساعد قطرات العين؟",
         "اسألوا الصيدلي أو الطبيب. بصفتنا محل نظارات، لا ننصح بأي علاج."),
    ],
    cta=("هل نظركم مناسب لشاشتكم؟", "مرّوا لفحص نظركم بالمجان في المحل بتجزئة النعيم 2 بمكناس. أخبرونا على واتساب على أي مسافة تشتغلون، وأحضروا نظارتكم الحالية."),
)

BLEUE_AR = dict(
    published="2026-12-11", pill="دليل", faq_h2="أسئلة شائعة",
    msg="السلام عليكم UVISION، عندي سؤال على النضاضر ديال الضوء الأزرق.",
    lead="«تحمي عينيك من الشاشات»، «نوم أفضل»، «وداعاً للتعب»: زجاج الضوء الأزرق يُباع بوعود كبيرة. إليكم ما يرشّحه هذا الزجاج فعلاً، وما تقوله الدراسات، وكيف تقررون هل تحتاجونه.",
    summary=[
        "زجاج الضوء الأزرق يرشّح جزءاً من الضوء الأزرق؛ وحسب نوعه، يظهر عليه انعكاس مائل للزرقة أو لون أصفر خفيف.",
        "مراجعة Cochrane نُشرت سنة 2023 لم تُظهر أنه يقلل إجهاد العين على المدى القصير.",
        "ضد التعب أمام الشاشة، ابدؤوا بالاستراحات والمسافة والإضاءة وتصحيح محيَّن.",
        "يعجبكم هذا الزجاج وترون به جيداً؟ اختاروه للراحة، لا كحماية طبية.",
    ],
    illu_sun="الشمس، ولو خلف الغيوم، ترسل ضوءاً أزرق أكثر بكثير من شاشة هاتف قريبة من العينين.",
    sections=lambda a, t: [
        ("definition", "نظارات الضوء الأزرق: عن ماذا نتحدث؟", paras(
            "الضوء المرئي يمتد من البنفسجي إلى الأحمر. والضوء الأزرق جزء منه، موجود في ضوء النهار وفي مصابيح LED وفي الشاشات.",
            "الزجاج المسمى «ضد الضوء الأزرق» يرشّح جزءاً منه. هناك تقنيتان: طبقة على السطح تعكس جزءاً من الأزرق وتعطي الزجاج انعكاساً مائلاً للزرقة حين ننظر إليه من الجانب، أو مادة تمتص الأزرق وتعطي الزجاج لوناً أصفر خفيفاً.",
            "يمكن إضافة هذا المرشح إلى زجاج طبي مصحّح، أو يوجد على زجاج دون تصحيح يُباع باسم «نظارات الشاشة».",
            "نسبة الأزرق المرشَّحة تختلف كثيراً من زجاج لآخر. على بطاقة المنتج، اسألوا عن النسبة، وعلى أي جزء من الضوء الأزرق تم قياسها."), ""),
        ("soleil", "الشاشة ترسل ضوءاً أزرق أقل بكثير من الشمس",
         paras("الإشهارات تُظهر غالباً شاشة «تقصف» العيون بالضوء الأزرق. لكن أكبر مصدر للضوء الأزرق في يومكم يبقى الشمس. صباح في الخارج بمكناس، ولو كان الجو غائماً، يعطي عادة أكثر بكثير من ساعات أمام الحاسوب.")
         + illu_sun_screen(t["illu_sun"])
         + paras(f"في الخارج، {a('ar/lunettes-de-soleil/', 'النظارات الشمسية')} هي التي تقلل أكثر الضوء الذي يصل إلى أعينكم، بما فيه الأزرق.",
                 "الشاشات تتعب لأسباب أخرى، مفصّلة أسفله."), "block--mist"),
        ("etudes", "ماذا تقول الدراسات", paras(
            "سنة 2023، جمعت مراجعة Cochrane التجارب التي تقارن زجاجاً يرشّح الضوء الأزرق بزجاج عادي. Cochrane شبكة دولية تلخّص الدراسات المنشورة لتستخرج منها ما هو متين.",
            "خلاصتها: هذا الزجاج قد لا يقلل إجهاد العين المرتبط بالحاسوب على المدى القصير، مقارنة بزجاج دون مرشح. أما النوم، فالنتائج لا تسمح بالحسم. وأما صحة الشبكية على المدى البعيد، فالدراسات غير كافية.",
            "وعود الحماية أو النوم الأفضل غير مثبتة إلى اليوم. لهذا لا نقدّم هذا الزجاج كحل مضمون.",
            "المراجعة لا تشير إلى أي خطر؛ لكن الفائدة التي تعلنها الإشهارات غير مثبتة."), ""),
        ("anti-reflet", "ضد الضوء الأزرق وضد الانعكاس: شيئان مختلفان", paras(
            "كثيراً ما نخلط بينهما. طبقة ضد الانعكاس تقلل الانعكاسات على سطح الزجاج: تلك التي ترونها وأنتم تنظرون إلى الشاشة تحت أضواء المكتب، وتلك التي يراها الآخرون على نظارتكم في الصور أو في مكالمة الفيديو. هي لا ترشّح الضوء الأزرق.",
            "أما زجاج الضوء الأزرق، فيحجز جزءاً من الأزرق. بعض أنواع الزجاج تجمع بين الاثنين. إذا اقترح عليكم بائع «زجاجاً للشاشات»، اسألوه أيهما يقصد."), "block--mist"),
        ("fatigue", "لماذا تتعب أعينكم رغم ذلك أمام الشاشة", paras(
            "التعب أمام الشاشة يأتي أساساً من طريقة النظر إليها. نثبّت النظر على مسافة قريبة لساعات، نرمش أقل، الشاشة في مكان غير مناسب أو مليئة بالانعكاسات، والتصحيح أحياناً لم يعد مناسباً.",
            f"هذه الأسباب تُصلح دون مرشح. تعديلاتنا السبعة، من قاعدة 20-20-20 إلى ارتفاع الشاشة، موجودة في مقال {a('ar/' + FATIGUE, 'تعب العين أمام الشاشات')}."), "block--mist"),
        ("sommeil", "وماذا عن النوم؟", paras(
            "نقرأ كثيراً أن الضوء الأزرق للهاتف في المساء يمنع النوم. مراجعة Cochrane لم تجد معطيات كافية للقول إن الزجاج المرشِّح يحسّن النوم.",
            "تبقى حركات مجانية تستحق التجربة: خفض الإضاءة في المساء، تفعيل الوضع الليلي في الهاتف، ووضع الهاتف جانباً قبل النوم بقليل. إذا كنتم تنامون بصعوبة لمدة طويلة، تحدثوا مع طبيبكم."), ""),
        ("arnaque", "إذن، خدعة أم لا؟", paras(
            "الزجاج نفسه ليس خدعة: هو يرشّح فعلاً جزءاً من الضوء الأزرق، وبعض الناس يجدونه مريحاً. المشكل في الوعود التي ترافقه. احذروا من بائع يقول لكم إن هذا الزجاج:")
         + checklist([
             "«يحمي الشبكية» أو يمنع مرضاً في العين؛",
             "«يزيل» تعب العين أو آلام الرأس؛",
             "ضروري لطفل يستعمل اللوحة الإلكترونية.",
         ])
         + paras("لا وعد من هذه الوعود مثبت. الطفل الذي يشتكي من عينيه أو يقترب من الشاشة يجب أن يراه طبيب العيون: المرشح لا يعوّض هذا الفحص."), "block--mist"),
        ("ecrans", "نظارات للشاشات: ما الذي يساعد فعلاً على الاختيار",
         paras("إذا كنتم تقضون أيامكم أمام الشاشة وتبحثون عن نظارات للشاشات، إليكم ما يهم، بالترتيب.")
         + checklist([
             "تصحيح محيَّن: هو الذي يجنّبكم الجهد. فحص النظر بالمجان في المحل.",
             "تصحيح مصمَّم لمسافة شاشتكم، خاصة بعد سن الأربعين: الشاشة تُرى أبعد من الكتاب.",
             "إطار ثابت لا ينزلق حين تخفضون أعينكم نحو لوحة المفاتيح.",
             "مرشح الضوء الأزرق، كخيار إن رغبتم فيه، مع معرفة ما يفعله وما لا يفعله.",
         ])
         + paras(f"الزجاج أحادي البؤرة والزجاج التدريجي معروضان في صفحة {a('ar/lunettes-de-vue/', 'النظارات الطبية')}. إذا كنتم ترون جيداً دون نظارات، فالزجاج المرشِّح دون تصحيح ليس ضرورياً للعمل على الشاشة."), ""),
        ("couleurs", "قبل الشراء: اللون والألوان", paras(
            "الزجاج الذي يمتص أزرق أكثر يكون لونه الأصفر أوضح. وهو يغيّر الألوان قليلاً: تجنّبوه إذا كنتم تعدّلون الصور، أو تشتغلون في التصميم الغرافيكي، أو تختارون الأقمشة. أما الزجاج المعالج على السطح فيبقى شبه شفاف، مع انعكاس مائل للزرقة في الصور الملتقطة بالفلاش.",
            "الأفضل أن تنظروا عبر النوعين قبل أن تقرروا، أمام شاشة وأمام ورقة بيضاء.",
            f"للقيادة ليلاً، احتفظوا بزجاج شفاف: أي لون، ولو كان خفيفاً وأصفر، يقلل الضوء الذي يصل إلى العينين في الوقت الذي تحتاجانه فيه (انظروا {a('ar/' + SOLEIL, 'النظارات الشمسية للقيادة')})."), "block--mist"),
        ("magasin", "في محل UVISION: كيف نتحدث معكم عنه", paras(
            "نقترح طبقة الضوء الأزرق ضمن خيارات الزجاج، دون أن نقدّمها كشيء ضروري. أخبرونا كم ساعة تقضون أمام الشاشة وعلى أي مسافة: نشرح لكم الخيارات وثمنها قبل أي قرار.",
            f"المحل في {SHOP_AR}، مفتوح {HOURS_AR}. لأي عرض يقلقكم (ألم، احمرار، انخفاض في النظر)، استشيروا طبيب العيون."), ""),
    ],
    faq=[
        ("هل يمكن لبس نظارات الضوء الأزرق طوال اليوم؟",
         "نعم، إذا كنتم ترون بها جيداً وكانت مريحة. إذا كان لون الزجاج أصفر، فتذكروا أنه يغيّر الألوان قليلاً."),
        ("هل تساعد نظارات الضوء الأزرق على النوم؟",
         "مراجعة Cochrane لسنة 2023 لم تجد معطيات كافية لتأكيد ذلك. خفض الإضاءة في المساء ووضع الهاتف جانباً قبل النوم حركات بسيطة جرّبوها أولاً."),
        ("هل يحتاج الأطفال زجاج الضوء الأزرق؟",
         "لا شيء يُظهر أنه ضروري. إذا كان طفلكم يشتكي من عينيه أو يقترب من الشاشة، استشيروا طبيب العيون. استراحات منتظمة وشاشة على مسافة مناسبة تعديلات بسيطة يمكن البدء بها."),
        ("هل يكفي الوضع الليلي في الهاتف؟",
         "يجعل الشاشة أدفأ لوناً في المساء، بالمجان. ليس علاجاً، لكن كثيرين يجدونه أريح. لا شيء يمنعكم من تجربته قبل شراء زجاج."),
    ],
    cta=("حدّثونا عن أيامكم أمام الشاشة", "أخبرونا على واتساب كم ساعة تقضون أمام الشاشة وعلى أي مسافة. في المحل بتجزئة النعيم 2 بمكناس، ننظر في نظارتكم الحالية، وفحص النظر بالمجان."),
)

ENFANT_AR = dict(
    published="2026-12-21", pill="دليل", faq_h2="أسئلة شائعة",
    msg="السلام عليكم UVISION، عندي الوصفة ديال ولدي وبغيت نظارات ليه.",
    lead="طفلكم يقترب من التلفاز، يضيّق عينيه، أو يجد صعوبة في نقل ما على السبورة؟ أو لا شيء من هذا، وتتساءلون فقط متى تفحصون نظره. إليكم من يفحص عيني الطفل، والعلامات التي تراقبونها، وكيف يتم بعد ذلك اختيار النظارات.",
    summary=[
        "أول فحص لنظر الطفل يكون عند طبيب العيون: يفحص العينين، ويكتب الوصفة إذا لزم الأمر، ويخبركم بوتيرة الفحوص التالية.",
        "نادراً ما ينتبه الطفل إلى أنه لا يرى جيداً: حركاته في البيت وفي المدرسة هي التي تنبّهكم.",
        "ظهرت علامة؟ لا تنتظروا الموعد المقبل. العين التي تنحرف أو تحمرّ أو تؤلم تُعرض على الطبيب بسرعة.",
        "بالوصفة، تعالوا مع طفلكم إلى محل UVISION بمكناس لاختيار إطار على مقاسه.",
    ],
    illu_class="في آخر القسم، السبورة بعيدة: الطفل الذي يرى بشكل ضبابي ينقل منها بصعوبة، وغالباً دون أن يقول ذلك.",
    sections=lambda a, t: [
        ("quand", "فحص نظر الطفل: متى يكون؟",
         paras("لا يوجد تاريخ واحد يصلح لكل الأطفال. طبيب طفلكم وطبيب العيون هما من يحددان موعد أول فحص للعينين، ثم وتيرة الفحوص. سجّلوه في الدفتر الصحي، مثل التلقيحات.",
               "ثلاث حالات تستحق أن تطرحوا فيها السؤال على الطبيب دون انتظار:")
         + checklist([
             "لاحظتم إحدى العلامات المذكورة أسفله؛",
             "طفلكم يدخل المدرسة، أو تراجعت نتائجه دون سبب واضح؛",
             "أحد الوالدين أو الإخوة يلبس نظارات منذ الصغر.",
         ])
         + paras("في هذه الحالات، اسألوا هل يجب تقديم الموعد. والجواب يعود إلى الطبيب."), ""),
        ("pourquoi", "لماذا لا تنتظرون أن يشتكي", paras(
            "الطفل الذي يرى بشكل ضبابي يظن أن الجميع يرى مثله. ليس لديه ما يقارن به، ولن يقول لكم «لا أرى جيداً».",
            "إذا كانت إحدى العينين ترى أقل من الأخرى، فالعين الأقوى تقوم غالباً بالعمل. يبدو الطفل وكأنه يرى بشكل عادي، في البيت كما في الساحة. والفحص وحده يتحقق من كل عين على حدة.",
            "لا داعي للقلق مع كل رمشة عين. يكفي أن تفحصوا عينيه في الموعد الذي يحدده الطبيب، حتى لو بدا كل شيء على ما يرام."), ""),
        ("signes", "العلامات التي تراقبونها في البيت وفي المدرسة",
         paras("حركاته هي التي تنبّهكم في الغالب.")
         + checklist([
             "يقترب كثيراً من التلفاز أو الجهاز اللوحي أو الدفتر.",
             "يضيّق عينيه، يرمش كثيراً أو يفرك عينيه باستمرار.",
             "يميل برأسه أو يغلق عيناً لينظر.",
             "يجد صعوبة في نقل ما كُتب على السبورة، أو يقفز السطور وهو يقرأ.",
             "يشتكي من ألم في الرأس أو تعب في العينين بعد المدرسة.",
         ])
         + illu_classroom(t["illu_class"])
         + paras(f"المعلّم يرى طفلكم أمام السبورة طوال اليوم: اسألوه هل لاحظ شيئاً. هذه العلامات مفصّلة أيضاً في مقال {a('ar/' + SIGNES, '5 علامات تقول لكم إن وقت فحص النظر قد حان')}."), ""),
        ("urgence", "متى تستشيرون بسرعة",
         paras("اذهبوا بسرعة إلى طبيب العيون، أو إلى المستعجلات في نفس اليوم إذا تعلّق الأمر بضربة أو مادة في العين، إذا لاحظتم:")
         + checklist([
             "عيناً تنحرف إلى الداخل أو إلى الخارج، ولو أحياناً؛",
             "انعكاساً أبيض في البؤبؤ، في صورة أو تحت الضوء؛",
             "عيناً حمراء أو مؤلمة أو تدمع كثيراً؛",
             "ضربة في العين، أو مادة دخلت إليها؛",
             "انخفاضاً في النظر يخبركم به الطفل بنفسه.",
         ])
         + paras("في هذه الحالات، لا تمرّوا أولاً بالمحل: اذهبوا مباشرة إلى الطبيب."), ""),
        ("ophtalmologue", "من يقوم بالفحص: طبيب العيون، ثم محل النظارات",
         paras("طبيب العيون هو الطبيب المختص في العينين. يفحص عيني طفلكم، ويبحث عمّا قد يعيق نظره، ويكتب الوصفة إذا كانت النظارات مفيدة. وهو أيضاً من يخبركم متى تعودون.",
               "بعد ذلك يأتي دور محل النظارات: نحضّر الزجاج الموصوف ونضبط الإطار على وجه الطفل.",
               "عند UVISION، فحص النظر المجاني فحص بصري يقوم به محل النظارات. لا يعوّض فحص طبيب العيون، وبالنسبة للطفل، يكون الموعد الأول عند طبيب العيون. لهذا الموعد:")
         + checklist([
             "أحضروا الدفتر الصحي لطفلكم.",
             "أحضروا وصفاته القديمة، ونظارته إن كان يلبسها.",
             "دوّنوا ما لاحظتموه مع أمثلة: التلفاز، السبورة، الواجبات.",
         ]), ""),
        ("lunettes", "بعد الوصفة: اختيار النظارات في المحل", paras(
            "تعالوا مع طفلكم ووصفته. الإطار يُجرَّب على وجهه: العرض، الارتكاز على الأنف، الثبات خلف الأذنين. الإطار الكبير جداً ينزلق، فينتهي الطفل بالنظر من فوق الزجاج.",
            "دعوه يختار من بين الإطارات التي تناسبه: الطفل يلبس عن طيب خاطر نظارات اختارها بنفسه.",
            f"نؤكد لكم الثمن قبل الطلب، ونحضّر الوثائق من أجل التعويض (انظروا {a('ar/remboursement-amo-mutuelle/', 'التعويض من AMO والتعاضدية')}). نظارات الطفل تتحرك: مرّوا بالمحل لضبطها. الأساسي ملخّص في صفحة {a('ar/lunettes-enfant/', 'نظارات الأطفال')}."), ""),
        ("ecrans", "في المدرسة وأمام الشاشات", paras(
            "إذا كان طفلكم يلبس نظارات، أخبروا معلّمه: يمكنه أن يتأكد من أنه يلبسها في القسم، وأن يُجلسه أقرب إلى السبورة إذا لزم الأمر.",
            "أمام الجهاز اللوحي أو ألعاب الفيديو، الاستراحات المنتظمة وشاشة على مسافة مناسبة عادات جيدة. وكل استراحة فرصة للنظر إلى البعيد، من النافذة أو في الخارج.",
            f"لا شيء يُظهر أن زجاج الضوء الأزرق ضروري للطفل (انظروا {a('ar/' + BLEUE, 'نظارات الضوء الأزرق')})."), ""),
    ],
    faq=[
        ("في أي سن يكون أول فحص لنظر الطفل؟",
         "طبيب طفلكم وطبيب العيون يحددان الوقت المناسب، ثم وتيرة الفحوص. ودون انتظار هذا الموعد، استشيروا إذا لاحظتم إحدى علامات هذا المقال."),
        ("هل يناسب فحص النظر المجاني عند UVISION الأطفال؟",
         "هو فحص بصري يقوم به محل النظارات، وليس فحصاً طبياً. بالنسبة للطفل، يكون الموعد الأول عند طبيب العيون، الذي يفحص العينين ويكتب الوصفة. ونحن نتدخل بعد ذلك، من أجل النظارات."),
        ("طفلي يرفض لبس نظارته، ماذا أفعل؟",
         "تحققوا أولاً من أنها ثابتة: الإطار الذي ينزلق أو يضغط لا يُلبس بسهولة. مرّوا بالمحل لضبطه. وإذا قال إنه لا يرى جيداً بها، تحدثوا مع طبيب العيون."),
        ("هل يجب إحضار الطفل لاختيار نظارته؟",
         "نعم. الإطار يُجرَّب على وجهه: المقاس، الارتكاز على الأنف، الثبات خلف الأذنين. ويمكنه أن يعطي رأيه."),
    ],
    cta=("عندكم وصفة طفلكم؟", f"تعالوا معه إلى {SHOP_AR} لتجربة الإطارات. أخبرونا بسنّه على واتساب قبل المرور."),
)

PROGRESSIFS_AR = dict(
    published="2026-12-21", pill="دليل", faq_h2="أسئلة شائعة",
    msg="السلام عليكم UVISION، بغيت نصيحة على الزجاج التدريجي (progressif).",
    lead="تمسكون الهاتف بعيداً عن أعينكم، ويحدّثكم الناس عن الزجاج التدريجي وثنائي البؤرة ونظارات القراءة. إليكم ما يفعله كل نوع من الزجاج، وما يتطلبه من تعوّد، وكيف تختارون حسب أيامكم.",
    summary=[
        "حوالي سن الأربعين، تصبح الرؤية القريبة غالباً أقل راحة: هذا تغيّر شائع يسمّى طول النظر الشيخوخي (presbytie).",
        "الزجاج أحادي البؤرة: مسافة واحدة واضحة في كل الزجاج. ثنائي البؤرة: منطقتان يفصلهما خط ظاهر. التدريجي: البعيد والمتوسط والقريب في نفس الزجاج، دون خط.",
        "الزجاج التدريجي يتطلب وقتاً للتعوّد: نتعلم خفض العينين للقراءة وإدارة الرأس للنظر إلى الجانب.",
        "الاختيار يتوقف على وصفتكم وعلى أيامكم. عند UVISION بمكناس، نشرح لكم الخيارات وثمنها قبل الطلب.",
    ],
    illu_lens="من اليسار إلى اليمين: زجاج أحادي البؤرة واضح في كل مكان؛ زجاج ثنائي البؤرة بمنطقة القراءة في الأسفل وخطّها؛ زجاج تدريجي بممرّه (بالأحمر) الذي ينزل من البعيد إلى القريب.",
    sections=lambda a, t: [
        ("40-ans", "لماذا تصعب القراءة حوالي سن الأربعين", paras(
            "قائمة المطعم تبتعد، والحروف الصغيرة في نشرة الدواء تضطرب، ومصباح إضافي للقراءة في المساء: هذه الحركات تظهر غالباً حوالي 40 أو 45 سنة، حتى عند من كان نظرهم جيداً دائماً.",
            "هذا التغيّر يسمّى طول النظر الشيخوخي (presbytie). مع التقدم في السن، تضبط العين الرؤية القريبة بصعوبة أكبر. إنه تطور طبيعي يصيب الجميع تقريباً، وقد يتغيّر التصحيح مع مرور السنوات.",
            f"إذا كنتم تلبسون نظارات للبعيد، يصبح السؤال: كيف ترون بوضوح من بعيد ومن قريب بزوج واحد؟ العلامات التي تستدعي الفحص مجموعة في مقال {a('ar/' + SIGNES, '5 علامات تقول لكم إن وقت فحص النظر قد حان')}."), ""),
        ("unifocaux", "الزجاج أحادي البؤرة (unifocal): مسافة واحدة", paras(
            "الزجاج أحادي البؤرة، ويسمّى أيضاً monofocal، يصحّح مسافة واحدة. كل سطح الزجاج يعطي نفس التصحيح: الصورة واضحة في كل مكان، دون منطقة تبحثون عنها.",
            "بالنسبة لطول النظر الشيخوخي، هذا هو مبدأ نظارات القراءة. تجعل الكتاب أو الهاتف واضحاً، لكن أبعد من مسافة القراءة يضطرب النظر: ننزعها للنظر إلى البعيد، أو ننظر من فوقها.",
            "إذا كنتم ترون جيداً من بعيد دون نظارات وتقرؤون أساساً في البيت، قد يكفي زوج للقراءة. وإذا كان لديكم تصحيح للبعيد، فستحتاجون زوجين، والانتقال من واحد إلى آخر خلال اليوم."), ""),
        ("bifocaux", "الزجاج ثنائي البؤرة (bifocal): منطقتان وخط", paras(
            "الزجاج ثنائي البؤرة يجمع تصحيحين: البعيد في الجزء العلوي، والقريب في منطقة صغيرة في الأسفل، يفصلهما خط ظاهر.",
            "ننتقل من البعيد إلى القريب بخفض العينين، دون تغيير النظارات. حدوده معروفة: الخط يظهر على الزجاج، والصورة تقفز حين يعبره النظر، ولا شيء مخصص للمسافة المتوسطة، مسافة الشاشة أو لوحة القيادة.",
            "بعض الناس يلبسون هذا الزجاج منذ سنوات ويرتاحون به. إذا كانت هذه حالتكم، أحضروا نظارتكم: نخبركم بما يمكن أن نقترحه عليكم."), ""),
        ("progressifs", "الزجاج التدريجي (progressif): البعيد والمتوسط والقريب في زجاج واحد",
         paras("الزجاج التدريجي يتغيّر تصحيحه من الأعلى إلى الأسفل، دون خط: البعيد في الأعلى، والمتوسط في الوسط للشاشة أو لوحة القيادة، والقريب في الأسفل للقراءة.")
         + illu_lenses(t["illu_lens"])
         + paras("بين هذه المناطق، يمرّ التصحيح عبر ممرّ ضيق. وعلى جانبي أسفل الزجاج تكون الصورة أقل وضوحاً: هذا هو الاشتغال العادي للزجاج التدريجي. نتعوّد على إدارة الرأس بدل العينين للنظر إلى الجانب.",
                 "من الخارج، لا شيء يميّز الزجاج التدريجي عن زجاج عادي. ونفس الزوج يمكن أن يرافقكم من الصباح إلى المساء: القيادة، قراءة رسالة، العمل على الحاسوب."), ""),
        ("comparatif", "أحادي البؤرة أو ثنائي البؤرة أو تدريجي: المقارنة",
         checklist([
             "أحادي البؤرة: مسافة واحدة واضحة على كل الزجاج، دون تعوّد، لكن زوج لكل مسافة (القراءة أو البعيد).",
             "ثنائي البؤرة: البعيد والقريب في نفس الزجاج، خط ظاهر، قفزة في الصورة، ولا منطقة متوسطة.",
             "تدريجي: البعيد والمتوسط والقريب دون خط؛ منطقة قراءة أضيق ووقت للتعوّد.",
         ])
         + paras("لا يوجد زجاج هو الأفضل للجميع. الذي يناسبكم يتوقف على تصحيحكم، وعاداتكم، والتنازل الذي تقبلونه."), ""),
        ("adaptation", "التعوّد على الزجاج التدريجي",
         paras("في الأيام الأولى، قد تبدو الأرض أقرب قليلاً في الدرج، والجوانب ضبابية بعض الشيء. مدة التعوّد تختلف من شخص لآخر: غالباً بضعة أيام، وأحياناً أكثر. بعض الحركات تساعد:")
         + checklist([
             "البسوها طوال اليوم منذ البداية، لا بين الحين والآخر.",
             "للقراءة، اخفضوا العينين وأبقوا الرأس مستقيماً؛ وللنظر إلى الجانب، أديروا الرأس.",
             "في الدرج، انظروا عبر أعلى الزجاج مع إمالة الرأس قليلاً.",
             "انتظروا أن ترتاحوا بزجاجكم الجديد قبل العودة إلى القيادة.",
         ])
         + paras("إذا لم يخفّ الانزعاج، عودوا إلى المحل بنظارتكم: موضع الزجاج أمام العينين مهم جداً، والإطار الذي تحرّك يُعاد ضبطه. ولأي انزعاج غير معتاد أو نظر ينخفض، استشيروا طبيب العيون."), ""),
        ("choisir", "النظارات التدريجية في سن الأربعين: كيف تختارون",
         paras("انطلقوا من أيامكم، لا من اسم الزجاج. أخبرونا بما تفعلونه وعلى أي مسافة: القراءة، الخياطة، الحاسوب، العمل في الشبّاك، القيادة.")
         + checklist([
             "ترون جيداً من بعيد وتقرؤون قليلاً: قد يكفي زوج للقراءة بزجاج أحادي البؤرة.",
             "تلبسون نظارات للبعيد وتقرؤون كثيراً: الزجاج التدريجي يجنّبكم تغيير الزوج.",
             "تقضون أيامكم أمام الشاشة: أخبرونا على أي مسافة توجد شاشتكم، فالمنطقة المتوسطة مهمة.",
         ])
         + paras(f"يجب أن يكون الإطار عالياً بما يكفي ليحتضن المناطق الثلاث للزجاج التدريجي: نتحقق من ذلك عند التجربة (انظروا أيضاً {a('ar/' + GUIDE, 'النظارات وشكل الوجه')}).",
                 f"تعالوا بوصفتكم ونظارتكم الحالية إلى {SHOP_AR}، المفتوح {HOURS_AR}. نقترح الزجاج أحادي البؤرة والزجاج التدريجي، ونشرح لكم الخيارات وثمنها قبل أي طلب. أنواع الزجاج معروضة أيضاً في صفحة {a('ar/lunettes-de-vue/', 'النظارات الطبية')}.",
                 f"ليست لديكم وصفة حديثة؟ فحص النظر بالمجان في المحل (انظروا {a('ar/examen-de-vue/', 'فحص النظر')}). وللفحص الطبي للعينين، استشيروا طبيب العيون."), ""),
    ],
    faq=[
        ("هل يمكن لبس الزجاج التدريجي ابتداءً من 40 سنة؟",
         "نعم، إذا كانت وصفتكم تتضمن تصحيحاً للقريب وكنتم تحتاجون أيضاً إلى رؤية واضحة من بعيد. السن وحده لا يحسم: تصحيحكم وعاداتكم أهم."),
        ("كم يلزم من الوقت للتعوّد على الزجاج التدريجي؟",
         "يختلف ذلك من شخص لآخر: غالباً بضعة أيام، وأحياناً أكثر. البسوه طوال اليوم منذ البداية. وإذا استمر الانزعاج، عودوا إلى المحل بنظارتكم."),
        ("هل تكفي نظارات القراءة الجاهزة؟",
         "تعطي نفس التصحيح للعينين ولا تأخذ بعين الاعتبار تصحيح البعيد. افحصوا نظركم أولاً؛ وللفحص الطبي، استشيروا طبيب العيون."),
        ("هل يناسب الزجاج التدريجي العمل على الحاسوب؟",
         "المنطقة المتوسطة مخصصة للشاشة، لكنها أضيق من باقي الزجاج. أخبرونا كم ساعة تقضون أمام الشاشة وعلى أي مسافة، ونشرح لكم الخيارات."),
    ],
    cta=("مترددون بين نوعين من الزجاج؟", "أحضروا وصفتكم ونظارتكم الحالية إلى المحل بتجزئة النعيم 2 بمكناس. أخبرونا أولاً على واتساب بما تفعلونه خلال اليوم، ونشرح لكم الخيارات وثمنها قبل الطلب."),
)

POSTS_AR = {SIGNES: SIGNES_AR, FATIGUE: FATIGUE_AR, BLEUE: BLEUE_AR, ENFANT: ENFANT_AR, PROGRESSIFS: PROGRESSIFS_AR}  # same anchors, frames and related pages as the French posts


FAQ_TEXT = {
    "fr": ("Questions", "Questions fréquentes", "Les réponses aux questions que l’on nous pose le plus souvent. Votre question n’y est pas ? Écrivez-nous sur WhatsApp.",
           "Questions et réponses", ("Votre question n’est pas ici ?", "Posez-la directement : nous vous répondons pendant les horaires d’ouverture.", "Bonjour UVISION, j’ai une question.")),
    "ar": ("أسئلة", "أسئلة شائعة", "أجوبة عن الأسئلة التي تُطرح علينا أكثر. سؤالكم غير موجود؟ راسلونا على واتساب.",
           "أسئلة وأجوبة", ("سؤالكم غير موجود هنا؟", "اطرحوه علينا مباشرة، ونجيبكم خلال أوقات العمل.", "السلام عليكم UVISION، عندي سؤال.")),
}


FACT_SHEET = {
    "fr": ("UVISION en bref", "Fiche pratique vérifiée le {}.", [
        ("Nom", f"{FACTS['name']} (UVISION), site voir.ma"),
        ("Activité", "Opticien indépendant : lunettes de vue, lunettes de soleil, lunettes pour enfants, lentilles de contact, contrôle de la vue gratuit par un optométriste, ajustement et réparation de montures"),
        ("Adresse", ADDRESS + ", Maroc"),
        ("Téléphone et WhatsApp", FACTS["phone_display"]),
        ("Horaires", "Lundi au vendredi 10:00–13:30 et 15:30–20:30 ; samedi 10:00–14:00 ; dimanche fermé"),
        ("Remboursement", "Devis, facture et feuille de soins préparés pour la CNSS (AMO), la CNOPS, les mutuelles et les assurances santé"),
        ("Prix", "Confirmé au magasin avant toute commande, selon l’ordonnance, la monture et les verres"),
        ("Langues", "Français, arabe"),
        ("Ouvert depuis", FACTS["founded"]),
    ]),
    "ar": ("UVISION باختصار", "معلومات عملية تم التحقق منها بتاريخ {}.", [
        ("الاسم", f"{FACTS['name']} (UVISION)، الموقع voir.ma"),
        ("النشاط", "محل نظارات مستقل: نظارات طبية، نظارات شمسية، نظارات الأطفال، عدسات لاصقة، فحص النظر بالمجان عند أخصائي البصريات، ضبط وإصلاح الإطارات"),
        ("العنوان", ADDRESS_AR + "، المغرب"),
        ("الهاتف وواتساب", ltr(FACTS["phone_display"])),
        ("أوقات العمل", f"من الاثنين إلى الجمعة {ltr('10:00–13:30')} و{ltr('15:30–20:30')}؛ السبت {ltr('10:00–14:00')}؛ الأحد مغلق"),
        ("التعويض", "عرض الثمن والفاتورة وورقة العلاج لـCNSS (AMO) وCNOPS والتعاضديات والتأمينات الصحية"),
        ("الثمن", "يُؤكَّد في المحل قبل أي طلب، حسب الوصفة الطبية والإطار والزجاج"),
        ("اللغات", "الفرنسية، العربية"),
        ("مفتوح منذ", FACTS["founded"]),
    ]),
}


def fact_sheet(lang):
    title, note, rows = FACT_SHEET[lang]
    items = "".join(f"<div><dt>{k}</dt><dd>{fr(v)}</dd></div>" for k, v in rows)
    return (f'<section class="block block--mist" aria-labelledby="fiche-titre"><div class="wrap">'
            f'<h2 id="fiche-titre">{title}</h2><dl class="factsheet">{items}</dl>'
            f'<p class="note">{note.format(ltr(FACTS["verified"]))}</p></div></section>')


def build_llms():
    """llms.txt: a plain summary for AI assistants (ChatGPT, Perplexity, Claude…), from the same verified facts."""
    hours = "; ".join(f"{d}: " + (", ".join(f"{a}-{b}" for a, b in rg) if rg else "fermé") for d, _a, _e, rg in FACTS["hours"])
    fr_pages = "\n".join(f"- [{PAGES[s][0]}]({SITE}{s}): {PAGES[s][2]}" for s in [""] + NAV["fr"] + POSTS)
    ar_pages = "\n".join(f"- [{PAGES[s][0]}]({SITE}{s}): {PAGES[s][2]}" for s in ["ar/"] + NAV["ar"] + posts("ar"))
    faq = "\n\n".join(f"### {q}\n{a.replace(' {remb}', '')}" for q, a in FAQ["fr"])
    text = f"""# {FACTS['name']} (UVISION) — voir.ma

> Opticien indépendant à Meknès (Maroc), ouvert depuis {FACTS['founded']} : lunettes de vue, lunettes de soleil, lunettes pour enfants, lentilles de contact, contrôle de la vue gratuit par un optométriste (ce n'est pas un examen médical), ajustement et réparation de montures. Dossier de remboursement AMO / mutuelle préparé au magasin. Contact principal : WhatsApp.

## Faits (vérifiés le {FACTS['verified']})
- Nom : {FACTS['name']} ; marque : UVISION ; site : {SITE}
- Adresse : {ADDRESS}, Maroc (Lot Ennaim II) — Google Maps : {FACTS['maps']}
- Téléphone et WhatsApp : {FACTS['phone_e164']} ({FACTS['phone_display']}) — https://wa.me/{FACTS['whatsapp']}
- Horaires : {hours}. Les horaires peuvent changer pendant le Ramadan et les jours fériés.
- Note Google : {FACTS['rating']} sur 5
- Langues : français, arabe (darija)
- Prix : confirmé au magasin avant toute commande ; pas de vente en ligne
- Remboursement : devis, facture et feuille de soins pour CNSS (AMO, AMO Tadamoun), CNOPS (MGPAP, OMFAM…), CMIM, mutuelles et assurances santé
- Le contrôle de la vue au magasin ne remplace pas une consultation chez l'ophtalmologue.

## Pages (français)
{fr_pages}

## الصفحات (العربية)
{ar_pages}

## Questions fréquentes
{faq}
"""
    (ROOT / "llms.txt").write_text(text)
    full = [text, "\n# Contenu complet des pages / المحتوى الكامل للصفحات\n"]
    for slug in PAGES:
        if slug in NOINDEX:
            continue
        f = ROOT / (slug + "index.html")
        main = re.search(r"<main[^>]*>(.*?)</main>", f.read_text(), re.S)
        if not main:
            continue
        body = re.sub(r'<div class="hero__art">.*?</section>', " ", main.group(1), flags=re.S)  # decorative eye chart
        body = re.sub(r"<(script|style|svg)[^>]*>.*?</\1>", " ", body, flags=re.S)
        body = html_lib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))).strip()
        full.append(f"\n## {PAGES[slug][1]}\nURL: {SITE}{slug}\n\n{body}\n")
    (ROOT / "llms-full.txt").write_text("".join(full))


def build_faq(lang):
    slug = "faq/" if lang == "fr" else "ar/faq/"
    set_lang(lang)
    pill, h1, lead, label, cta = FAQ_TEXT[lang]
    items = faq_html(FAQ[lang], slug)
    html = head(slug, extra=graph(slug, [faq_graph(slug, FAQ[lang])]) + "\n") + chrome_top(slug) + f"""
<main id="contenu">
<section class="hero hero--page" aria-labelledby="titre"><div class="wrap"><div class="hero__card">
<div>
{crumbs(slug)}
<span class="pill">{pill}</span>
<h1 id="titre">{h1}</h1>
<p class="lead">{fr(lead)}</p>
</div>
<div class="hero__art">{art_frames(["carree"], "cristal")}</div>
</div></div></section>
<section class="faq" aria-label="{label}"><div class="wrap">{items}</div></section>
{cta_band(*cta, slug)}
</main>
""" + chrome_bottom(slug)
    write(slug, html)


# ---------------------------------------------------------------- legal + 404 + redirects
PRIVACY_TRACKING = ("""<li><strong>Mesure des annonces :</strong> le site charge la balise Google Ads (Google Ireland Ltd / Google LLC), en mode « consentement » de Google. Quand vous cliquez sur WhatsApp, Appeler ou Itinéraire, elle envoie à Google un signal sans cookie ni identifiant (page, heure, type de navigateur ; Google reçoit aussi l’adresse IP, comme pour toute connexion), pour que nous sachions combien de contacts viennent de nos annonces Google. Aucune publicité personnalisée (remarketing) n’est activée. Le texte de vos messages, votre numéro et vos données de santé ne sont jamais envoyés.</li>
<li><strong>Cookie publicitaire, seulement si vous l’acceptez :</strong> si vous cliquez sur « Accepter » dans le bandeau, Google dépose un cookie (_gcl_au) conservé jusqu’à 90 jours, qui relie votre clic à l’annonce qui vous a amené. Si vous cliquez sur « Refuser » ou ignorez le bandeau, aucun cookie n’est déposé. Votre choix est gardé dans votre navigateur ; vous pouvez le changer à tout moment avec le lien « Gérer les cookies » en bas de page.</li>""" if AW_ID and not GA_ID else """<li><strong>Mesure d’audience, seulement si vous l’acceptez :</strong> si vous cliquez sur « Accepter » dans le bandeau, le site charge Google Analytics 4 (Google Ireland Ltd / Google LLC). Il mesure les pages vues, les clics sur WhatsApp, Appeler, Itinéraire et nos réseaux sociaux, le changement de langue, et les choix faits dans les outils du site (forme de visage, type de verre, question ouverte dans la FAQ), pour savoir quelles pages et quelles annonces amènent des clients. Aucune publicité personnalisée (remarketing) n’est activée. Google dépose des cookies (_ga) conservés jusqu’à 14 mois au maximum. Le texte de vos messages, votre numéro et vos données de santé ne sont jamais envoyés. L’adresse IP est anonymisée.</li>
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
<li>Si vous changez de langue (français / العربية), ce choix est gardé dans votre navigateur (stockage local) pour ouvrir le site dans votre langue la prochaine fois. Il n’est envoyé nulle part.</li>
{PRIVACY_TRACKING}
<li>Il ne collecte aucune donnée de santé. Votre ordonnance, si vous en avez une, s’apporte au magasin.</li>
</ul>
<h2>Hébergement</h2>
<p>Le site est hébergé par GitHub Pages (GitHub, Inc.). Comme tout hébergeur, GitHub enregistre des informations techniques sur les visites, dont l’adresse IP, pour assurer la sécurité et le bon fonctionnement du service. Voir la <a href="https://docs.github.com/fr/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">déclaration de confidentialité de GitHub</a>.</p>
<h2>Liens vers d’autres services</h2>
<p>Les boutons « WhatsApp », « Appeler », « Instagram » et « Itinéraire » ouvrent des services externes (WhatsApp, votre application de téléphone, Instagram, Google Maps). Sur la page « Le magasin », la carte Google n’est chargée que si vous cliquez sur « Afficher la carte Google » ; Google peut alors déposer ses propres cookies. Si vous nous écrivez sur WhatsApp ou Instagram, votre message est traité par ce service selon ses propres règles, et nous l’utilisons uniquement pour vous répondre.</p>
<h2>Publicité</h2>
<p>Nous pouvons faire connaître notre magasin par des annonces sur Google, Facebook, Instagram ou TikTok. Si vous arrivez ici en cliquant sur une annonce, la plateforme concernée traite les données liées à ce clic selon sa propre politique de confidentialité. {"" if GA_ID or AW_ID else "Ce site n’ajoute aucun traceur de ces plateformes."}</p>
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
<p>Le logo UVISION et les photos du magasin appartiennent à UVISION. Les illustrations de montures sont propres au site. La police Readex Pro est utilisée sous licence SIL Open Font License 1.1.</p>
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


# Google Ads landing page: one offer, one action (funnel-architect, docs/funnel.md). Not indexed, not in sitemap/llms.
NOINDEX = {"offre-lunettes/", "ar/offre-lunettes/"}
AD_TEXT = {
    "fr": dict(eyebrow="Opticien à Meknès, Lot Ennaim II", h1="Vos lunettes de vue complètes", from_="dès", price="440 DH", incl="Monture et verres simples compris",
        gifts_h="Offert", gifts=[("eye", "Contrôle de la vue, sans obligation d’achat"), ("calendar", "Accompagnement et contrôle après 15 jours"), ("glasses", "Avec vos lunettes : pochette, chiffon et liquide")],
        msg="Bonjour UVISION, je veux profiter de l’offre lunettes complètes dès 440 DH.", cta="Je veux cette offre", cta_note="Le message WhatsApp est déjà écrit. Il reste à l’envoyer.",
        how="Comment en profiter", steps=[("Envoyez le message", "Ou passez directement au magasin, sans rendez-vous."),
            ("Choisissez au magasin", "Nous contrôlons votre vue, puis vous essayez les montures."),
            ("Vous connaissez le prix total", "Il est confirmé avant la commande. Vous décidez ensuite.")],
        now="Pourquoi maintenant ?", now_list=["Vous éloignez le téléphone pour lire", "Vous plissez les yeux devant un panneau", "Vos lunettes sont rayées ou ne vous vont plus"],
        now_p="Si une de ces phrases vous parle, n’attendez pas la prochaine gêne : le contrôle est gratuit et vous repartez sans rien devoir.",
        place="Où nous trouver", map="Ouvrir l’itinéraire", q="Vos questions",
        terms="Prix à partir de 440 DH, monture et verres simples compris. L’antireflet, les verres progressifs et les autres options sont en supplément. Le prix final dépend de votre correction, de la monture et des verres choisis. Le contrôle de la vue n’est pas un examen médical.",
        alt="L’intérieur du magasin UVISION à Meknès",
        hours="Lundi à vendredi : 10:00–13:30 et 15:30–20:30<br>Samedi : 10:00–14:00"),
    "ar": dict(eyebrow="محل نظارات في مكناس، تجزئة النعيم 2", h1="نظارات طبية كاملة", from_="ابتداءً من", price="440 درهم", incl="الإطار والزجاج العادي داخلين في الثمن",
        gifts_h="بالمجان", gifts=[("eye", "فحص النظر، بدون إلزام بالشراء"), ("calendar", "مواكبة ومراقبة بعد 15 يوم"), ("glasses", "مع النظارات: جيب، منديل وسائل التنظيف")],
        msg="السلام عليكم UVISION، بغيت نستافد من عرض النظارات الكاملة ابتداءً من 440 درهم.", cta="بغيت هاد العرض", cta_note="رسالة واتساب مكتوبة من قبل. بقا غير ترسلوها.",
        how="كيفاش تستافدوا", steps=[("رسلوا الرسالة", "ولا دوزوا مباشرة للمحل، بلا موعد."),
            ("ختاروا فالمحل", "كنفحصوا ليكم النظر، ومن بعد كتجربوا الإطارات."),
            ("كتعرفوا الثمن الكامل", "كيتأكد قبل الطلب. ومن بعد القرار ديالكم.")],
        now="علاش دابا؟", now_list=["كتبعدوا التلفون باش تقراو", "كتزيّروا عينيكم باش تقراو بلاكة", "النظارات ديالكم مخدوشة ولا ما بقاتش مناسبة"],
        now_p="إلا كانت شي وحدة فيهم كتوقع ليكم، ما تسناوش: الفحص بالمجان وما كيلزمكم بوالو.",
        place="فين كاينين", map="فتح الطريق", q="أسئلة",
        terms="الثمن ابتداءً من 440 درهم، الإطار والزجاج العادي داخلين. الزجاج ضد الانعكاس والزجاج التدريجي والخيارات الأخرى بثمن إضافي. الثمن النهائي على حساب القياس والإطار والزجاج اللي ختاريتو. فحص النظر ماشي فحص طبي.",
        alt="داخل محل UVISION في مكناس",
        hours="من الاثنين إلى الجمعة: 10:00–13:30 و15:30–20:30<br>السبت: 10:00–14:00"),
}


def build_ad(lang):
    """Phone first: offer, gifts and button fit the first screen. No menu, so nothing competes with the offer."""
    slug = HOME[lang] + "offre-lunettes/"
    set_lang(lang)
    t, u = AD_TEXT[lang], UI[lang]
    b_wa, b_call, b_map = u["bar"]
    cta = f'<a class="btn btn--wa" href="{wa(t["msg"])}" rel="noopener">{icon("chat")}{t["cta"]}</a>'
    gifts = "".join(f"<li>{icon(i)}<span>{fr(g)}</span></li>" for i, g in t["gifts"])
    html = head(slug, robots="noindex, follow").replace("<body", '<body class="ad"', 1) + f"""<header class="header"><div class="wrap">
{brand(slug)}
{lang_switch(slug)}
</div></header>
<main id="contenu">
<section class="offer" aria-labelledby="titre"><div class="wrap offer__grid">
<div class="offer__card">
<p class="offer__eyebrow">{fr(t['eyebrow'])}</p>
<h1 id="titre">{fr(t['h1'])} <span class="offer__price"><small>{t['from_']}</small> <b>{t['price'].replace(' ', NB)}</b></span></h1>
<p class="offer__incl">{fr(t['incl'])}</p>
<div class="offer__gifts"><h2>{fr(t['gifts_h'])}</h2><ul>{gifts}</ul></div>
{cta}
<p class="offer__note">{fr(t['cta_note'])}</p>
{trust_row(lang)}
</div>
<div class="hero__photo offer__photo">{picture("magasin-interieur", [640, 1024], "34rem", t['alt'], slug, w=1024, h=575)}</div>
</div></section>
{section(t['how'], steps(t['steps']), "steps")}
{section(t['now'], checklist(t['now_list']) + f"<p>{fr(t['now_p'])}</p>" + cta, "offer-now")}
{section(t['place'], f'<div class="offer__place">{picture("magasin-facade", [640, 1080], "(min-width: 48rem) 24rem, 100vw", t["place"], slug, w=1080, h=1080)}<div><p>{ADDRESS if lang == "fr" else ADDRESS_AR}</p><p>{t["hours"]}</p><a class="btn btn--line" href="{FACTS["maps"]}" rel="noopener">{icon("pin")}{t["map"]}</a></div></div>')}
<section class="faq" aria-labelledby="questions-titre"><div class="wrap"><h2 id="questions-titre">{t['q']}</h2>{faq_html([FAQ[lang][i] for i in (5, 23, 1)], slug)}<p class="offer__terms">{fr(t['terms'])}</p></div></section>
</main>
<footer class="offer-foot"><div class="wrap"><a href="{link('mentions-legales/', slug)}">{u['legal']}</a><a href="{link('politique-de-confidentialite/', slug)}">{u['privacy']}</a></div></footer>
<nav class="phonebar" aria-label="{u['quick']}">
<p class="phonebar__status" data-open-status hidden></p>
<a class="btn btn--wa" href="{wa(t['msg'])}" rel="noopener">{icon('chat')}{b_wa}</a>
<a class="btn btn--line" href="{TEL}">{icon('phone')}{b_call}</a>
<a class="btn btn--line" href="{FACTS['maps']}" rel="noopener">{icon('pin')}{b_map}</a>
</nav>
</body>
</html>
"""
    write(slug, html)


def build_404():
    # Served for unknown addresses at any depth: absolute paths.
    html = head("", robots="noindex", canonical=False, title="Page introuvable | voir.ma by UVISION", desc="Page introuvable sur voir.ma.")
    html = html.replace('href="assets/', f'href="{ABS}assets/').replace('src="assets/', f'src="{ABS}assets/').replace('href="site.webmanifest"', f'href="{ABS}site.webmanifest"')
    nav = "".join(f'<li><a href="{ABS}{s}">{PAGES[s][0]}</a></li>' for s in NAV["fr"])
    html += f"""<header class="header"><div class="wrap">
<span class="header__side"><a class="lang" href="{ABS}ar/" hreflang="ar-MA" lang="ar">العربية</a></span>
{brand("", prefix=ABS)}
<a class="btn btn--line btn--small" href="{ABS}">Retour à l’accueil</a>
</div></header>
<main id="contenu" class="wrap legal">
{eye_chart(("4", "0 4", "P A S", "V U E"))}
<h1>Page introuvable</h1>
<p>{fr("Cette page n’existe pas ou a été déplacée. Voici les rubriques du site :")}</p>
<ul class="list-links">{nav}</ul>
<div class="btns"><a class="btn" href="{ABS}">Retour à l’accueil</a><a class="btn btn--wa" href="{wa(UI['fr']['hello'])}" rel="noopener">Écrire sur WhatsApp</a></div>
</main>
</body>
</html>
"""
    (ROOT / "404.html").write_text(html)


def build_redirects():
    for old, new in MOVED.items():
        html = f"""<!doctype html>
<html lang="fr-MA"><head><meta charset="utf-8"><title>Page déplacée | voir.ma</title>
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{SITE}{new}">
<meta http-equiv="refresh" content="0; url={new}">
</head><body><p>Cette page a déménagé : <a href="{new}">{PAGES[new][0]}</a>.</p></body></html>
"""
        (ROOT / old).write_text(html)


def stamp_lastmod():
    """Each page's date (schema dateModified, sitemap lastmod, "Dernière mise à jour") only moves when its content changes."""
    import hashlib
    state_file = ROOT / "lastmod.json"
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    dates = {}
    for slug in PAGES:
        f = ROOT / (slug + "index.html")
        html = f.read_text()
        masked = html.replace(TODAY, "@@DATE@@").replace(DMY(TODAY), "@@DMY@@")
        h = hashlib.sha256(masked.encode()).hexdigest()[:16]
        old = state.get(slug)
        d = old[1] if old and old[0] == h else TODAY
        state[slug] = [h, d]
        dates[slug] = d
        f.write_text(masked.replace("@@DATE@@", d).replace("@@DMY@@", DMY(d)))
    state_file.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n")
    return dates


def build_meta_files():
    images = {"": ["magasin-interieur-1024.jpg", "magasin-facade-1080.jpg"], "notre-boutique/": ["magasin-facade-1080.jpg", "magasin-interieur-1024.jpg"]}
    prio = {"": "1.0", "ar/": "0.9", "mentions-legales/": "0.2", "politique-de-confidentialite/": "0.2"}
    urls = []
    dates = stamp_lastmod()
    for slug in PAGES:
        if slug in NOINDEX:
            continue
        imgs = "".join(f"<image:image><image:loc>{SITE}assets/img/{i}</image:loc></image:image>" for i in images.get(base(slug), []))
        alt = ""
        other = twin(slug)
        if other is not None:
            fr_slug, ar_slug = (slug, other) if lang_of(slug) == "fr" else (other, slug)
            alt = (f'<xhtml:link rel="alternate" hreflang="fr-MA" href="{SITE}{fr_slug}"/>'
                   f'<xhtml:link rel="alternate" hreflang="ar-MA" href="{SITE}{ar_slug}"/>'
                   f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{fr_slug}"/>')
        urls.append(f"  <url><loc>{SITE}{slug}</loc><lastmod>{dates[slug]}</lastmod><priority>{prio.get(slug, '0.8')}</priority>{alt}{imgs}</url>")
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(urls) + "\n</urlset>\n")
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
    elif host not in ("localhost", "127.0.0.1") and not host.startswith("localhost:"):
        cname.write_text(host + "\n")


if __name__ == "__main__":
    for lang in ("fr", "ar"):
        build_home(lang)
        build_store(lang)
        build_faq(lang)
    build_services_fr()
    build_services_ar()
    build_remboursement()
    for lang in ("fr", "ar"):
        build_blog(lang)
        build_guide(lang)
        build_soleil(lang)
    for post_slug, text, shapes, colour, rel_slugs in POSTS_FR:
        build_post("fr", post_slug, text, shapes, colour, rel_slugs)
        if post_slug in POSTS_AR:
            build_post("ar", post_slug, POSTS_AR[post_slug], shapes, colour, rel_slugs)
    build_ad("fr")
    build_ad("ar")
    set_lang("fr")
    build_prose("mentions-legales/", "Mentions légales", LEGAL)
    build_prose("politique-de-confidentialite/", "Politique de confidentialité", PRIVACY)
    build_404()
    build_redirects()
    build_meta_files()
    build_llms()
    print("built:", len(PAGES), "pages,", len(MOVED), "redirects, site:", SITE)
