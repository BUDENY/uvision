"""Interactive sections for the UVISION site (used by build.py), in French and Arabic.

Every section is plain HTML first; assets/app.js only enhances it.
Without JavaScript all content stays readable and every link works.
Texts that app.js needs (advice, WhatsApp templates, button labels) travel in data-* attributes,
so the script itself holds no French or Arabic.
"""
import html
import json
from urllib.parse import quote

NB = " "


def attr(obj):
    return html.escape(json.dumps(obj, ensure_ascii=False), quote=True)


# ---------------------------------------------------------------- frame drawings
# viewBox 0 0 240 110. Lenses are filled with --lens, frames stroked with --frame.
LENS = {
    "ronde": "<circle cx='66' cy='56' r='31'/><circle cx='174' cy='56' r='31'/>",
    "ovale": "<ellipse cx='66' cy='56' rx='37' ry='27'/><ellipse cx='174' cy='56' rx='37' ry='27'/>",
    "rectangulaire": "<rect x='27' y='34' width='78' height='44' rx='9'/><rect x='135' y='34' width='78' height='44' rx='9'/>",
    "carree": "<rect x='32' y='26' width='68' height='60' rx='12'/><rect x='140' y='26' width='68' height='60' rx='12'/>",
    "papillon": "<path d='M24 40c14-10 52-12 80-4 2 14-2 34-14 42-18 10-50 6-60-8-6-10-8-22-6-30z'/><path d='M216 40c-14-10-52-12-80-4-2 14 2 34 14 42 18 10 50 6 60-8 6-10 8-22 6-30z'/>",
    "aviateur": "<path d='M28 36c18-8 56-8 74 0 4 18-2 40-22 46-20 6-44-2-52-20-4-10-4-18 0-26z'/><path d='M212 36c-18-8-56-8-74 0-4 18 2 40 22 46 20 6 44-2 52-20 4-10 4-18 0-26z'/>",
}
BRIDGE = {
    "ronde": "M97 52c6-7 40-7 46 0",
    "ovale": "M103 52c6-6 28-6 34 0",
    "rectangulaire": "M105 48c6-6 24-6 30 0",
    "carree": "M100 46c8-7 32-7 40 0",
    "papillon": "M104 42c8-5 24-5 32 0",
    "aviateur": "M102 38h36M100 46c8-5 32-5 40 0",
}
TEMPLE = "M8 48l20-6M232 48l-20-6"

SHAPES = {
    "fr": {"ronde": "Ronde", "ovale": "Ovale", "rectangulaire": "Rectangulaire", "carree": "Carrée", "papillon": "Papillon (cat eye)", "aviateur": "Aviateur"},
    "ar": {"ronde": "مستديرة", "ovale": "بيضاوية", "rectangulaire": "مستطيلة", "carree": "مربعة", "papillon": "عين القطة", "aviateur": "طيّار (أفياتور)"},
}

COLOURS = [  # key, fr, ar, frame colour, lens tint
    ("noir", "Noir", "أسود", "#1e2629", "rgb(30 38 41 / 0.08)"),
    ("ecaille", "Écaille", "بني مرقّط", "#6b3e26", "rgb(107 62 38 / 0.10)"),
    ("dore", "Doré", "ذهبي", "#a8842f", "rgb(168 132 47 / 0.08)"),
    ("rouge", "Rouge", "أحمر", "#cc0000", "rgb(204 0 0 / 0.07)"),
    ("cristal", "Cristal", "شفاف", "#7d8f95", "rgb(125 143 149 / 0.06)"),
]

FACES = {
    "fr": [
        ("ovale", "Ovale", ["rectangulaire", "aviateur", "ronde", "carree"],
         "Un visage ovale est équilibré : la plupart des formes lui vont. Choisissez surtout selon votre style et la taille de votre visage."),
        ("rond", "Rond", ["rectangulaire", "carree", "papillon"],
         "Des formes plus anguleuses structurent un visage rond et l’allongent visuellement."),
        ("carre", "Carré", ["ronde", "ovale", "aviateur"],
         "Des formes arrondies adoucissent une mâchoire marquée et un front large."),
        ("coeur", "Cœur", ["ovale", "ronde", "aviateur"],
         "Un front plus large que le menton : des montures légères, plus larges en bas, équilibrent le visage."),
        ("long", "Long", ["carree", "ronde", "aviateur"],
         "Des montures assez hautes, avec un pont marqué, raccourcissent visuellement un visage long."),
    ],
    "ar": [
        ("ovale", "بيضاوي", ["rectangulaire", "aviateur", "ronde", "carree"],
         "الوجه البيضاوي متوازن، وأغلب الأشكال تناسبه. اختاروا حسب ذوقكم ومقاس وجهكم."),
        ("rond", "مستدير", ["rectangulaire", "carree", "papillon"],
         "الأشكال ذات الزوايا تعطي للوجه المستدير ملامح أوضح وتجعله يبدو أطول."),
        ("carre", "مربع", ["ronde", "ovale", "aviateur"],
         "الأشكال المستديرة تلطّف الفك البارز والجبهة العريضة."),
        ("coeur", "على شكل قلب", ["ovale", "ronde", "aviateur"],
         "الجبهة أعرض من الذقن، فالإطارات الخفيفة والأعرض من الأسفل توازن الوجه."),
        ("long", "طويل", ["carree", "ronde", "aviateur"],
         "الإطارات العالية نسبياً، مع جسر واضح فوق الأنف، تجعل الوجه الطويل يبدو أقصر."),
    ],
}

T = {
    "fr": {
        "f_pill": "Conseil monture", "f_h2": f"Quelle monture pour mon visage{NB}?",
        "f_lead": "Choisissez la forme de votre visage : les formes de montures qui l’équilibrent s’allument. Changez la couleur pour vous faire une idée.",
        "f_face": "Forme du visage", "f_colour": "Couleur de monture",
        "f_cta": "Demander ces modèles sur WhatsApp", "f_cta_msg": "Bonjour UVISION, je cherche une monture adaptée à mon visage.",
        "f_note": "Conseils indicatifs de style. Le plus sûr reste d’essayer : nous ajustons la monture à votre visage au magasin.",
        "f_dt": "Visage {name}", "f_shapes": "Formes conseillées : ", "f_sep": ", ", "f_or": " ou ", "f_match": " : conseillée",
        "f_msg": "Bonjour UVISION, j’ai un visage {face}. Je cherche une monture {shapes}, de couleur {colour}. Quels modèles avez-vous ?",
        "l_pill": "Verres", "l_h2": "Comprendre les verres en un coup d’œil",
        "l_lead": "Touchez un type de verre pour voir ce qu’il change. Nous vous conseillons ensuite selon votre ordonnance et votre usage.",
        "l_tabs": "Types de verres", "l_sim": "Simulation :",
        "l_sun": ("Sortir au soleil", "Revenir à l’intérieur"), "l_glare": ("Retirer les reflets", "Remettre les reflets"),
        "l_svg": ("Loin", "Intermédiaire", "Près", "Une correction"),
        "b_h2": "Préparez votre message en 10 secondes",
        "b_lead": "Choisissez ce que vous cherchez : le message s’ouvre dans WhatsApp, prêt à envoyer. Vous pouvez le modifier avant.",
        "b_need": "Je cherche", "b_when": "Je pense passer au magasin", "b_preview": "Aperçu du message :", "b_cta": "Ouvrir dans WhatsApp",
        "b_note": "Le texte de votre message n’est pas enregistré sur ce site : il part seulement si vous l’envoyez dans WhatsApp.",
        "b_msg": "Bonjour UVISION, {need}.", "b_msg_when": " Je pense passer au magasin {when}.",
    },
    "ar": {
        "f_pill": "نصيحة الإطار", "f_h2": "أي إطار يناسب وجهي؟",
        "f_lead": "اختاروا شكل وجهكم، فتظهر أشكال الإطارات التي تناسبه. غيّروا اللون لتتخيلوا النتيجة.",
        "f_face": "شكل الوجه", "f_colour": "لون الإطار",
        "f_cta": "اسألوا عن هذه الموديلات على واتساب", "f_cta_msg": "السلام عليكم UVISION، كنقلب على مونطير يناسب الوجه ديالي.",
        "f_note": "نصائح تقريبية حسب الذوق. الأضمن هو التجربة: نضبط الإطار على وجهكم في المحل.",
        "f_dt": "وجه {name}", "f_shapes": "الأشكال المناسبة: ", "f_sep": "، ", "f_or": " ولا ", "f_match": ": مناسبة",
        "f_msg": "السلام عليكم UVISION، الوجه ديالي {face}. كنقلب على مونطير {shapes}، باللون {colour}. شنو عندكم من موديلات؟",
        "l_pill": "الزجاج", "l_h2": "أنواع زجاج النظارات في لمحة",
        "l_lead": "اضغطوا على نوع من الزجاج لتروا ما يغيّره. بعد ذلك ننصحكم حسب وصفتكم الطبية واستعمالكم.",
        "l_tabs": "أنواع الزجاج", "l_sim": "محاكاة:",
        "l_sun": ("الخروج إلى الشمس", "العودة إلى الداخل"), "l_glare": ("إزالة الانعكاسات", "إرجاع الانعكاسات"),
        "l_svg": ("بعيد", "متوسط", "قريب", "تصحيح واحد"),
        "b_h2": "حضّروا رسالتكم في 10 ثوانٍ",
        "b_lead": "اختاروا ما تبحثون عنه، فتُفتح الرسالة في واتساب جاهزة للإرسال. يمكنكم تعديلها قبل إرسالها.",
        "b_need": "أبحث عن", "b_when": "أفكر في المرور إلى المحل", "b_preview": "معاينة الرسالة:", "b_cta": "فتح في واتساب",
        "b_note": "نص رسالتكم لا يُحفظ في هذا الموقع، ولا يُرسل إلا إذا أرسلتموه بأنفسكم في واتساب.",
        "b_msg": "السلام عليكم UVISION، {need}.", "b_msg_when": " غادي ندوز للمحل {when}.",
    },
}


def frame_svg(shape, cls="frame", title=None):
    """Inline SVG of one frame. Decorative unless a title is given."""
    label = f'role="img" aria-label="{title}"' if title else 'aria-hidden="true" focusable="false"'
    return (
        f'<svg class="{cls}" viewBox="0 0 240 110" {label}>'
        f'<g class="frame__lens">{LENS[shape]}</g>'
        f'<path class="frame__line" pathLength="1" d="{BRIDGE[shape]} {TEMPLE}"/>'
        f'<g class="frame__rim">{LENS[shape].replace("/>", " pathLength=" + chr(39) + "1" + chr(39) + "/>")}</g>'
        "</svg>"
    ).replace("'", '"')


def hero_glasses():
    return f'<div class="hero__glasses" aria-hidden="true">{frame_svg("papillon", "frame frame--float draw c-rouge")}</div>'


# ---------------------------------------------------------------- frame finder
def finder_section(wa, lang="fr"):
    t, shapes, faces = T[lang], SHAPES[lang], FACES[lang]
    ci = 1 if lang == "fr" else 2
    face_inputs = "".join(
        f'<label class="chip"><input type="radio" name="visage" value="{key}"{" checked" if i == 0 else ""}><span>{name}</span></label>'
        for i, (key, name, _s, _t) in enumerate(faces)
    )
    colour_inputs = "".join(
        f'<label class="swatch" style="--sw:{c[3]}"><input type="radio" name="couleur" value="{c[0]}"{" checked" if i == 0 else ""}><span class="swatch__dot" aria-hidden="true"></span><span class="swatch__name">{c[ci]}</span></label>'
        for i, c in enumerate(COLOURS)
    )
    cards = "".join(
        f'<li class="shape" data-shape="{key}">{frame_svg(key, "frame draw")}<span class="shape__name">{name}</span></li>'
        for key, name in shapes.items()
    )
    words = {k: t[k] for k in ("f_shapes", "f_sep", "f_or", "f_match", "f_msg")}
    low = (lambda s: s.lower()) if lang == "fr" else (lambda s: s)
    fallback = "".join(
        f"<div><dt>{t['f_dt'].format(name=low(name))}</dt><dd>{text} {t['f_shapes']}{t['f_sep'].join(low(shapes[s]) for s in sh)}.</dd></div>"
        for _k, name, sh, text in faces
    )
    return f"""
<section id="formes" class="finder" aria-labelledby="formes-titre"><div class="wrap">
<span class="pill">{t['f_pill']}</span>
<h2 id="formes-titre">{t['f_h2']}</h2>
<p class="lead">{t['f_lead']}</p>
<div class="finder__app" data-finder hidden data-faces="{attr({k: {"name": n, "shapes": s, "text": x} for k, n, s, x in faces})}" data-shapes="{attr(shapes)}" data-colours="{attr({c[0]: c[ci] for c in COLOURS})}" data-t="{attr(words)}" data-lower="{1 if lang == 'fr' else 0}">
<fieldset class="chips"><legend>{t['f_face']}</legend>{face_inputs}</fieldset>
<p class="finder__advice" data-advice aria-live="polite"></p>
<ul class="shapes" data-shape-list>{cards}</ul>
<fieldset class="swatches"><legend>{t['f_colour']}</legend>{colour_inputs}</fieldset>
<div class="btns"><a class="btn btn--wa" data-finder-cta href="{wa(t['f_cta_msg'])}" rel="noopener">{t['f_cta']}</a></div>
<p class="note">{t['f_note']}</p>
</div>
<dl class="finder__fallback" data-finder-fallback>{fallback}</dl>
</div></section>
"""


# ---------------------------------------------------------------- lens explainer
LENSES = {
    "fr": [
        ("unifocal", "Unifocal", "Une seule correction sur tout le verre : pour voir de loin ou de près, selon votre ordonnance. C’est le verre le plus courant.", "zones-1"),
        ("progressif", "Progressif", "Plusieurs distances dans un même verre : loin en haut, intermédiaire au milieu, près en bas, sans ligne visible. Il demande quelques jours d’adaptation.", "zones-3"),
        ("photochromique", "Photochromique", "Le verre se teinte au soleil et redevient clair à l’intérieur. Pratique pour ne pas changer de lunettes en sortant.", "photo"),
        ("antireflet", "Anti-reflet", "Un traitement qui réduit les reflets sur le verre : vos yeux se voient mieux et les reflets des lampes et des écrans gênent moins.", "reflet"),
        ("lumiere-bleue", "Filtre lumière bleue", "Filtre une partie de la lumière bleue des écrans et des LED. Son intérêt varie selon les personnes : parlons-en selon votre usage.", "bleu"),
    ],
    "ar": [
        ("unifocal", "أحادي البؤرة", "تصحيح واحد على كامل الزجاج، للرؤية من بعيد أو من قريب حسب وصفتكم الطبية. هو الزجاج الأكثر استعمالاً.", "zones-1"),
        ("progressif", "تقدّمي", "عدة مسافات في زجاج واحد: البعيد في الأعلى، والمتوسط في الوسط، والقريب في الأسفل، بدون خط ظاهر. يحتاج إلى بضعة أيام للتعوّد عليه.", "zones-3"),
        ("photochromique", "فوتوكروميك", "يتلوّن الزجاج تحت الشمس ويعود شفافاً في الداخل، فلا تحتاجون إلى تبديل النظارات عند الخروج.", "photo"),
        ("antireflet", "مضاد للانعكاس", "معالجة تقلّل الانعكاسات على الزجاج: تظهر عيناكم بوضوح، وتزعجكم أضواء المصابيح والشاشات بدرجة أقل.", "reflet"),
        ("lumiere-bleue", "فلتر الضوء الأزرق", "يصفّي جزءاً من الضوء الأزرق الصادر عن الشاشات ومصابيح LED. فائدته تختلف من شخص لآخر، فلنتحدث عنها حسب استعمالكم.", "bleu"),
    ],
}


def lens_demo(lang="fr"):
    far, mid, near, one = T[lang]["l_svg"]
    return f"""<svg class="lens-demo" viewBox="0 0 220 160" aria-hidden="true" focusable="false">
<defs>
<clipPath id="lens-clip"><ellipse cx="110" cy="80" rx="92" ry="64"/></clipPath>
<linearGradient id="lens-prog" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e8f0f2"/><stop offset=".5" stop-color="#f4f7f8"/><stop offset="1" stop-color="#fbe6e6"/></linearGradient>
</defs>
<g clip-path="url(#lens-clip)">
<rect class="ld-base" width="220" height="160" fill="#eef3f4"/>
<rect class="ld-prog" width="220" height="160" fill="url(#lens-prog)"/>
<rect class="ld-tint" width="220" height="160" fill="#2b3a40"/>
<rect class="ld-blue" width="220" height="160" fill="#ffd27a"/>
<path class="ld-glare" d="M40 30 120 30 70 140 0 140z" fill="#fff"/>
<g class="ld-zones" font-family="Manrope, sans-serif" font-size="12" font-weight="700" fill="#425156" text-anchor="middle">
<text x="110" y="44">{far}</text><text x="110" y="86">{mid}</text><text x="110" y="126">{near}</text>
<path d="M30 62h160M30 104h160" stroke="#425156" stroke-dasharray="4 5" opacity=".5"/>
</g>
<g class="ld-single" font-family="Manrope, sans-serif" font-size="12" font-weight="700" fill="#425156" text-anchor="middle"><text x="110" y="86">{one}</text></g>
</g>
<ellipse cx="110" cy="80" rx="92" ry="64" fill="none" stroke="#1e2629" stroke-width="5"/>
</svg>"""


def lenses_section(lang="fr"):
    t = T[lang]
    sun, glare = t["l_sun"], t["l_glare"]
    tabs = "".join(
        f'<button type="button" role="tab" id="tab-{key}" aria-controls="panel-{key}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}" data-demo="{demo}">{name}</button>'
        for i, (key, name, _t, demo) in enumerate(LENSES[lang])
    )
    panels = "".join(
        f'<div class="lens-panel" role="tabpanel" id="panel-{key}" aria-labelledby="tab-{key}" tabindex="0"{"" if i == 0 else " data-hidden"}><h3>{name}</h3><p>{text}</p>'
        + (f'<div class="toggle"><span>{t["l_sim"]}</span><button type="button" class="btn btn--line btn--small" data-sun data-off="{sun[0]}" data-on="{sun[1]}" aria-pressed="false">{sun[0]}</button></div>' if demo == "photo" else "")
        + (f'<div class="toggle"><span>{t["l_sim"]}</span><button type="button" class="btn btn--line btn--small" data-glare data-off="{glare[0]}" data-on="{glare[1]}" aria-pressed="false">{glare[0]}</button></div>' if demo == "reflet" else "")
        + "</div>"
        for i, (key, name, text, demo) in enumerate(LENSES[lang])
    )
    return f"""
<section id="verres" class="lenses" aria-labelledby="verres-titre"><div class="wrap"><div class="lenses__card">
<div>
<span class="pill">{t['l_pill']}</span>
<h2 id="verres-titre">{t['l_h2']}</h2>
<p class="lead">{t['l_lead']}</p>
<div class="lens-tabs" role="tablist" aria-label="{t['l_tabs']}" data-tabs hidden>{tabs}</div>
<div class="lens-panels">{panels}</div>
</div>
<div class="lenses__demo" data-demo-box data-mode="zones-1">{lens_demo(lang)}</div>
</div></div></section>
"""


# ---------------------------------------------------------------- message builder
NEEDS = {
    "fr": [
        ("je cherche des lunettes de vue", "Lunettes de vue"),
        ("je cherche des lunettes de soleil", "Lunettes de soleil"),
        ("je cherche des lunettes pour mon enfant", "Lunettes pour enfant"),
        ("je cherche des lentilles de contact", "Lentilles"),
        ("je souhaite faire contrôler ma vue (contrôle gratuit)", "Contrôle de la vue"),
        ("je souhaite faire ajuster ou réparer mes lunettes", "Ajustement / réparation"),
    ],
    # Values are the WhatsApp text, in Darija as customers write it; labels are in Arabic.
    "ar": [
        ("بغيت نضاضر ديال الشوف", "نظارات طبية"),
        ("بغيت نضاضر ديال الشمس", "نظارات شمسية"),
        ("بغيت نضاضر للطفل ديالي", "نظارات لطفل"),
        ("بغيت لونتيات (عدسات لاصقة)", "عدسات لاصقة"),
        ("بغيت ندير فحص النظر (بالمجان)", "فحص النظر"),
        ("بغيت نضبط ولا نصلح النضاضر ديالي", "ضبط أو إصلاح"),
    ],
}
WHEN = {
    "fr": [("", "Je ne sais pas encore"), ("aujourd’hui", "Aujourd’hui"), ("demain", "Demain"), ("cette semaine", "Cette semaine")],
    "ar": [("", "لا أعرف بعد"), ("اليوم", "اليوم"), ("غدا", "غداً"), ("هاد السيمانة", "هذا الأسبوع")],
}


def builder_section(whatsapp_number, lang="fr"):
    t = T[lang]
    needs = "".join(
        f'<label class="chip"><input type="radio" name="besoin" value="{value}"{" checked" if i == 0 else ""}><span>{label}</span></label>'
        for i, (value, label) in enumerate(NEEDS[lang])
    )
    when = "".join(f'<option value="{v}">{label}</option>' for v, label in WHEN[lang])
    first = t["b_msg"].format(need=NEEDS[lang][0][0])
    default = f"https://wa.me/{whatsapp_number}?text={quote(first)}"
    return f"""
<section id="message" class="builder" aria-labelledby="message-titre"><div class="wrap"><div class="builder__card">
<div>
<span class="pill">WhatsApp</span>
<h2 id="message-titre">{t['b_h2']}</h2>
<p class="lead">{t['b_lead']}</p>
</div>
<div class="builder__form" data-builder data-msg="{html.escape(t['b_msg'], quote=True)}" data-msg-when="{html.escape(t['b_msg_when'], quote=True)}" role="group" aria-labelledby="message-titre">
<fieldset class="chips"><legend>{t['b_need']}</legend>{needs}</fieldset>
<label class="field"><span>{t['b_when']}</span><select name="quand" data-when>{when}</select></label>
<p class="builder__preview" aria-live="polite"><span class="note">{t['b_preview']}</span><br><q data-preview>{first}</q></p>
<a class="btn btn--wa" data-builder-cta href="{default}" rel="noopener">{t['b_cta']}</a>
<p class="note">{t['b_note']}</p>
</div>
</div></div></section>
"""
