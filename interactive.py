"""Interactive sections for the UVISION landing page (used by build.py).

Every section is plain HTML first; assets/app.js only enhances it.
Without JavaScript all content stays readable and every link works.
"""
import html
import json
from urllib.parse import quote

NB = " "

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
    "ronde": "Ronde",
    "ovale": "Ovale",
    "rectangulaire": "Rectangulaire",
    "carree": "Carrée",
    "papillon": "Papillon (cat eye)",
    "aviateur": "Aviateur",
}

COLOURS = [
    ("noir", "Noir", "#1e2629", "rgb(30 38 41 / 0.08)"),
    ("ecaille", "Écaille", "#6b3e26", "rgb(107 62 38 / 0.10)"),
    ("dore", "Doré", "#a8842f", "rgb(168 132 47 / 0.08)"),
    ("rouge", "Rouge", "#cc0000", "rgb(204 0 0 / 0.07)"),
    ("cristal", "Cristal", "#7d8f95", "rgb(125 143 149 / 0.06)"),
]

FACES = [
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
]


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
def finder_section(wa):
    face_inputs = "".join(
        f'<label class="chip"><input type="radio" name="visage" value="{key}"{" checked" if i == 0 else ""}><span>{name}</span></label>'
        for i, (key, name, _s, _t) in enumerate(FACES)
    )
    colour_inputs = "".join(
        f'<label class="swatch" style="--sw:{hexa}"><input type="radio" name="couleur" value="{key}"{" checked" if i == 0 else ""}><span class="swatch__dot" aria-hidden="true"></span><span class="swatch__name">{name}</span></label>'
        for i, (key, name, hexa, _l) in enumerate(COLOURS)
    )
    cards = "".join(
        f'<li class="shape" data-shape="{key}">{frame_svg(key, "frame draw")}<span class="shape__name">{name}</span></li>'
        for key, name in SHAPES.items()
    )
    faces_json = html.escape(json.dumps({k: {"name": n, "shapes": s, "text": t} for k, n, s, t in FACES}, ensure_ascii=False), quote=True)
    shapes_json = html.escape(json.dumps(SHAPES, ensure_ascii=False), quote=True)
    colours_json = html.escape(json.dumps({k: n for k, n, _h, _l in COLOURS}, ensure_ascii=False), quote=True)
    # Static fallback (also what search engines read): advice per face shape.
    fallback = "".join(
        f"<div><dt>Visage {name.lower()}</dt><dd>{text} Formes conseillées : {', '.join(SHAPES[s].lower() for s in shapes)}.</dd></div>"
        for _k, name, shapes, text in FACES
    )
    return f"""
<section id="formes" class="finder" aria-labelledby="formes-titre"><div class="wrap">
<span class="pill">Conseil monture</span>
<h2 id="formes-titre">Quelle monture pour mon visage{NB}?</h2>
<p class="lead">Choisissez la forme de votre visage : les formes de montures qui l’équilibrent s’allument. Changez la couleur pour vous faire une idée.</p>
<div class="finder__app" data-finder hidden data-faces="{faces_json}" data-shapes="{shapes_json}" data-colours="{colours_json}">
<fieldset class="chips"><legend>Forme du visage</legend>{face_inputs}</fieldset>
<p class="finder__advice" data-advice aria-live="polite"></p>
<ul class="shapes" data-shape-list>{cards}</ul>
<fieldset class="swatches"><legend>Couleur de monture</legend>{colour_inputs}</fieldset>
<div class="btns"><a class="btn btn--wa" data-finder-cta href="{wa('Bonjour UVISION, je cherche une monture adaptée à mon visage.')}" rel="noopener">Demander ces modèles sur WhatsApp</a></div>
<p class="note">Conseils indicatifs de style. Le plus sûr reste d’essayer : nous ajustons la monture à votre visage au magasin.</p>
</div>
<dl class="finder__fallback" data-finder-fallback>{fallback}</dl>
</div></section>
"""


# ---------------------------------------------------------------- lens explainer
LENSES = [
    ("unifocal", "Unifocal", "Une seule correction sur tout le verre : pour voir de loin ou de près, selon votre ordonnance. C’est le verre le plus courant.", "zones-1"),
    ("progressif", "Progressif", "Plusieurs distances dans un même verre : loin en haut, intermédiaire au milieu, près en bas, sans ligne visible. Il demande quelques jours d’adaptation.", "zones-3"),
    ("photochromique", "Photochromique", "Le verre se teinte au soleil et redevient clair à l’intérieur. Pratique pour ne pas changer de lunettes en sortant.", "photo"),
    ("antireflet", "Anti-reflet", "Un traitement qui réduit les reflets sur le verre : vos yeux se voient mieux et les reflets des lampes et des écrans gênent moins.", "reflet"),
    ("lumiere-bleue", "Filtre lumière bleue", "Filtre une partie de la lumière bleue des écrans et des LED. Son intérêt varie selon les personnes : parlons-en selon votre usage.", "bleu"),
]


def lens_demo():
    return """<svg class="lens-demo" viewBox="0 0 220 160" aria-hidden="true" focusable="false">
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
<text x="110" y="44">Loin</text><text x="110" y="86">Intermédiaire</text><text x="110" y="126">Près</text>
<path d="M30 62h160M30 104h160" stroke="#425156" stroke-dasharray="4 5" opacity=".5"/>
</g>
<g class="ld-single" font-family="Manrope, sans-serif" font-size="12" font-weight="700" fill="#425156" text-anchor="middle"><text x="110" y="86">Une correction</text></g>
</g>
<ellipse cx="110" cy="80" rx="92" ry="64" fill="none" stroke="#1e2629" stroke-width="5"/>
</svg>"""


def lenses_section():
    tabs = "".join(
        f'<button type="button" role="tab" id="tab-{key}" aria-controls="panel-{key}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}" data-demo="{demo}">{name}</button>'
        for i, (key, name, _t, demo) in enumerate(LENSES)
    )
    panels = "".join(
        f'<div class="lens-panel" role="tabpanel" id="panel-{key}" aria-labelledby="tab-{key}" tabindex="0"{"" if i == 0 else " data-hidden"}><h3>{name}</h3><p>{text}</p>'
        + ('<div class="toggle"><span id="pc-label">Simulation :</span><button type="button" class="btn btn--line btn--small" data-sun aria-pressed="false">Sortir au soleil</button></div>' if demo == "photo" else "")
        + ('<div class="toggle"><span>Simulation :</span><button type="button" class="btn btn--line btn--small" data-glare aria-pressed="false">Retirer les reflets</button></div>' if demo == "reflet" else "")
        + "</div>"
        for i, (key, name, text, demo) in enumerate(LENSES)
    )
    return f"""
<section id="verres" class="lenses" aria-labelledby="verres-titre"><div class="wrap"><div class="lenses__card">
<div>
<span class="pill">Verres</span>
<h2 id="verres-titre">Comprendre les verres en un coup d’œil</h2>
<p class="lead">Touchez un type de verre pour voir ce qu’il change. Nous vous conseillons ensuite selon votre ordonnance et votre usage.</p>
<div class="lens-tabs" role="tablist" aria-label="Types de verres" data-tabs hidden>{tabs}</div>
<div class="lens-panels">{panels}</div>
</div>
<div class="lenses__demo" data-demo-box data-mode="zones-1">{lens_demo()}</div>
</div></div></section>
"""


# ---------------------------------------------------------------- message builder
NEEDS = [
    ("je cherche des lunettes de vue", "Lunettes de vue"),
    ("je cherche des lunettes de soleil", "Lunettes de soleil"),
    ("je cherche des lunettes pour mon enfant", "Lunettes pour enfant"),
    ("je cherche des lentilles de contact", "Lentilles"),
    ("je souhaite faire contrôler ma vue (contrôle gratuit)", "Contrôle de la vue"),
    ("je souhaite faire ajuster ou réparer mes lunettes", "Ajustement / réparation"),
]
WHEN = [("", "Je ne sais pas encore"), ("aujourd’hui", "Aujourd’hui"), ("demain", "Demain"), ("cette semaine", "Cette semaine")]


def builder_section(whatsapp_number):
    needs = "".join(
        f'<label class="chip"><input type="radio" name="besoin" value="{value}"{" checked" if i == 0 else ""}><span>{label}</span></label>'
        for i, (value, label) in enumerate(NEEDS)
    )
    when = "".join(f'<option value="{v}">{label}</option>' for v, label in WHEN)
    default = f"https://wa.me/{whatsapp_number}?text={quote('Bonjour UVISION, je cherche des lunettes de vue.')}"
    return f"""
<section id="message" class="builder" aria-labelledby="message-titre"><div class="wrap"><div class="builder__card">
<div>
<span class="pill">WhatsApp</span>
<h2 id="message-titre">Préparez votre message en 10 secondes</h2>
<p class="lead">Choisissez ce que vous cherchez : le message s’ouvre dans WhatsApp, prêt à envoyer. Vous pouvez le modifier avant.</p>
</div>
<div class="builder__form" data-builder role="group" aria-labelledby="message-titre">
<fieldset class="chips"><legend>Je cherche</legend>{needs}</fieldset>
<label class="field"><span>Je pense passer au magasin</span><select name="quand" data-when>{when}</select></label>
<p class="builder__preview" aria-live="polite"><span class="note">Aperçu du message :</span><br><q data-preview>Bonjour UVISION, je cherche des lunettes de vue.</q></p>
<a class="btn btn--wa" data-builder-cta href="{default}" rel="noopener">Ouvrir dans WhatsApp</a>
<p class="note">Le texte de votre message n’est pas enregistré sur ce site : il part seulement si vous l’envoyez dans WhatsApp.</p>
</div>
</div></div></section>
"""
