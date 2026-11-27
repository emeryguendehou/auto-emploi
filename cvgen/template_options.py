# -*- coding: utf-8 -*-
"""
template_options.py — Catalogue des réglages de RENDU du CV : structure
(gabarit), couleur, police, format papier, photo. Séparé du CONTENU
(profile_master.yaml) et de la SÉLECTION (generate_cv.py) : changer un
réglage ici ne touche jamais à ce qui est écrit sur le CV, seulement à sa
mise en page — même principe que country_rules.yaml pour la langue.

Gabarits : "classic" (le gabarit historique d'Auto Emploi, sans changement)
+ 27 gabarits nommés par ville, reproduits d'après le vrai catalogue de
JobLeads (voir cvgen/city_templates.py pour le détail par ville). Un
gabarit ville pilote `templates/single.html` ou `templates/sidebar.html`
selon sa disposition, avec ses propres couleur/police/forme de photo par
défaut — Couleur/Police/Papier restent des réglages SÉPARÉS, surchageables
par-dessus n'importe quel gabarit (comme chez JobLeads).

Source unique réutilisée par l'API du dashboard (`/api/cv-template-options`)
pour ne pas dupliquer ces listes côté frontend.
"""

from . import city_templates as city

# `preview` : indices légers (pas les réglages de rendu complets) pour que le
# frontend dessine une vignette abstraite par carte (bande d'en-tête, barre
# latérale, couleur…) sans avoir à charger 28 aperçus HTML en direct.
TEMPLATES = [
    {"id": "classic", "label": "Classique",
     "description": "Colonne unique, style ATS. Le gabarit historique d'Auto Emploi, sans photo par défaut.",
     "preview": {"accent": "#000", "header": "none", "sidebar_side": None, "name_align": "center"}},
] + [
    {"id": t["id"], "label": t["label"], "description": t["description"],
     "preview": {
         "accent": t["accent"],
         "header": t["header"],
         "sidebar_side": t.get("sidebar_side"),
         "name_align": t["name_align"],
     }}
    for t in city.CITY_TEMPLATES
]

# Couleur par défaut = "#000" (noir, aucun accent) pour le gabarit "classic",
# afin de reproduire EXACTEMENT son rendu historique. Pour un gabarit ville,
# "default" ne pointe vers aucun hex ici : resolve() retombe alors sur la
# couleur NATIVE de la ville (voir city_templates.CITY_BY_ID) plutôt que sur
# cette entrée — le choix explicite d'une des couleurs ci-dessous reste
# prioritaire quel que soit le gabarit.
PALETTES = [
    {"id": "default", "label": "Noir (aucun accent) / couleur native du modèle", "hex": "#000", "tint": "#f0f0f0"},
    {"id": "slate", "label": "Ardoise", "hex": "#3b4a63", "tint": "#eef1f5"},
    {"id": "blue", "label": "Bleu", "hex": "#2054a6", "tint": "#eaf1fb"},
    {"id": "teal", "label": "Sarcelle", "hex": "#0f766e", "tint": "#e8f5f3"},
    {"id": "burgundy", "label": "Bordeaux", "hex": "#7a1f3d", "tint": "#f8ecf0"},
    {"id": "charcoal", "label": "Anthracite", "hex": "#2b2b2b", "tint": "#eeeeee"},
]

# La pile "classic" reproduit exactement la police historique du gabarit
# Classique ; "system" (Arimo) est la police par défaut des gabarits ville,
# la plus proche de celle réellement utilisée par JobLeads.
FONTS = [
    {"id": "classic", "label": "Sans classique", "css": '"Carlito", "Calibri", "Helvetica Neue", Arial, sans-serif'},
    {"id": "system", "label": "Sans (JobLeads)", "css": 'Arimo, "Helvetica Neue", Arial, sans-serif'},
    {"id": "modern", "label": "Sans moderne", "css": '"Helvetica Neue", Arial, sans-serif'},
    {"id": "serif", "label": "Serif", "css": 'Georgia, "Times New Roman", Times, serif'},
]

PAPER_FORMATS = [
    {"id": "A4", "label": "A4 (Europe)"},
    {"id": "letter", "label": "US Letter (Amérique du Nord)"},
]

_TEMPLATE_IDS = {t["id"] for t in TEMPLATES}
_PALETTE_HEX = {p["id"]: p["hex"] for p in PALETTES}
_PALETTE_TINT = {p["id"]: p["tint"] for p in PALETTES}
_FONT_CSS = {f["id"]: f["css"] for f in FONTS}
_PAPER_IDS = {p["id"] for p in PAPER_FORMATS}

DEFAULTS = {
    "template": "classic", "color": "default", "font": "classic",
    "paper_format": "A4", "show_photo": False,
}


def catalog() -> dict:
    """Catalogue statique exposé tel quel par l'API au frontend."""
    return {
        "templates": TEMPLATES, "palettes": PALETTES,
        "fonts": FONTS, "paper_formats": PAPER_FORMATS,
    }


def resolve(rule: dict, template=None, color=None, font=None, paper=None, show_photo=None) -> dict:
    """Résout les réglages effectifs de rendu.

    Priorité : override explicite (non None) > valeur du pays (`rule`,
    tirée de country_rules.yaml) > repli codé en dur (DEFAULTS). Une valeur
    de pays ou un override inconnu retombe silencieusement sur le défaut
    plutôt que de faire planter la génération.

    Le fichier Jinja à charger dépend du gabarit : "classic" -> classic.html ;
    une ville -> templates/{single,sidebar}.html selon sa disposition, avec
    un dict `city_style` supplémentaire (voir city_templates.resolve_city_style)
    à injecter dans le contexte de rendu.
    """
    tpl = template or rule.get("template") or DEFAULTS["template"]
    if tpl not in _TEMPLATE_IDS:
        tpl = DEFAULTS["template"]
    is_city = tpl in city.CITY_IDS

    col = color or rule.get("color") or DEFAULTS["color"]
    if col not in _PALETTE_HEX:
        col = DEFAULTS["color"]
    # "default" sur un gabarit ville = couleur NATIVE de la ville (pas de
    # substitution) ; sur "classic" ou une couleur explicite, la palette fait foi.
    accent_override = None if (col == "default" and is_city) else _PALETTE_HEX[col]
    tint = _PALETTE_TINT[col]

    fnt = font or rule.get("font") or DEFAULTS["font"]
    if fnt not in _FONT_CSS:
        fnt = DEFAULTS["font"]
    font_family = _FONT_CSS[fnt]

    paper_format = paper or rule.get("paper_format") or DEFAULTS["paper_format"]
    if paper_format not in _PAPER_IDS:
        paper_format = DEFAULTS["paper_format"]
    page_size = "letter" if paper_format == "letter" else "A4"

    photo_on = bool(rule.get("show_photo", DEFAULTS["show_photo"])) if show_photo is None else bool(show_photo)

    out = {
        "template": tpl, "color": col,
        "accent": accent_override or "#000", "tint": tint,
        "font": fnt, "font_family": font_family,
        "paper_format": paper_format, "page_size": page_size,
        "show_photo": photo_on,
        "template_file": "classic", "city_style": None,
    }
    if is_city:
        c = city.CITY_BY_ID[tpl]
        style = city.resolve_city_style(tpl, accent_override=accent_override, tint=tint)
        out["template_file"] = c["layout"]  # "single" | "sidebar"
        out["accent"] = style["accent"]
        out["city_style"] = style
    return out
