# -*- coding: utf-8 -*-
"""
city_templates.py — Les 27 gabarits visuels de JobLeads (resume-builder),
reproduits d'après une inspection réelle de chacun (couleurs, structure,
police des titres, forme de photo… extraites du DOM et des styles calculés,
pas devinées depuis des vignettes). Chaque entrée pilote soit `single.html`
soit `sidebar.html` (voir cvgen/templates/) via un petit jeu de paramètres.

Ce fichier est la couche "identité visuelle par ville" ; `template_options.py`
expose la liste au frontend et gère les réglages génériques (couleur de
substitution, police, papier, photo) qui restent surchageables PAR-DESSUS
la ville choisie — exactement comme chez JobLeads (Modèle ≠ Couleur).

Les couleurs sont les couleurs RÉELLES observées (avant toute personnalisation
utilisateur) ; elles servent de couleur par défaut tant que l'utilisateur ne
choisit pas explicitement une autre couleur dans le sélecteur.
"""

# Couleur d'encre par défaut de JobLeads (texte courant) — utilisée telle
# quelle par la quasi-totalité des 27 gabarits, accent mis à part.
INK = "#484745"

# name_color/sidebar_text : "accent" | "ink" | "white"
# photo_mode : "center" (flux normal, centré ou aligné selon name_align)
#              | "overlay" (photo en position absolue en haut à gauche,
#                the texte de personal-data lui laisse la place par un
#                padding-left — comme New York, Delhi, Stockholm…)
# title_style : "plain" | "upper" | "upper-border" | "bar" (barre pleine
#               couleur, texte blanc) | "bar-dark" (barre noire, texte
#               blanc) | "thick-border" (bordure basse épaisse colorée)
# header : "none" | "band" (bandeau plein-largeur coloré) | "band-tint"
#          (bandeau teinté translucide)

CITY_TEMPLATES = [
    {"id": "new-york", "label": "New York", "layout": "single",
     "description": "Photo en médaillon, titres gris en majuscules — sobre et ATS.",
     "accent": "#484745", "photo_shape": "rounded", "photo_size": 96, "photo_mode": "overlay",
     "name_align": "left", "name_size": "md", "name_weight": 500, "name_color": "ink",
     "title_style": "upper", "header": "none", "header_align": "left"},

    {"id": "paris", "label": "Paris", "layout": "single",
     "description": "Bandeau bleu plein-largeur, photo et nom centrés.",
     "accent": "#144272", "photo_shape": "circle", "photo_size": 96, "photo_mode": "center",
     "name_align": "center", "name_size": "md", "name_weight": 500, "name_color": "white",
     "title_style": "plain", "header": "band", "header_align": "center"},

    {"id": "toronto", "label": "Toronto", "layout": "single",
     "description": "Centré, accent bordeaux, photo carrée.",
     "accent": "#903749", "photo_shape": "square", "photo_size": 125, "photo_mode": "center",
     "name_align": "center", "name_size": "lg", "name_weight": 500, "name_color": "accent",
     "title_style": "upper", "header": "none", "header_align": "center"},

    {"id": "chicago", "label": "Chicago", "layout": "single",
     "description": "Centré, bleu, titres soulignés en gras.",
     "accent": "#3f72af", "photo_shape": "circle", "photo_size": 96, "photo_mode": "center",
     "name_align": "center", "name_size": "lg", "name_weight": 700, "name_color": "accent",
     "title_style": "upper-border", "header": "none", "header_align": "center"},

    {"id": "madrid", "label": "Madrid", "layout": "single",
     "description": "Titres en bandeau rose plein, nom centré.",
     "accent": "#c06c84", "photo_shape": "circle", "photo_size": 96, "photo_mode": "center",
     "name_align": "center", "name_size": "lg", "name_weight": 700, "name_color": "ink",
     "title_style": "bar", "header": "none", "header_align": "center"},

    {"id": "santiago", "label": "Santiago", "layout": "single",
     "description": "Bandeau bleu aligné à gauche, titres soulignés.",
     "accent": "#3f72af", "photo_shape": "square", "photo_size": 128, "photo_mode": "center",
     "name_align": "left", "name_size": "md", "name_weight": 400, "name_color": "white",
     "title_style": "upper-border", "header": "band", "header_align": "left"},

    {"id": "istanbul", "label": "Istanbul", "layout": "single",
     "description": "Sobre, accent beige en fine bordure.",
     "accent": "#ad8b73", "photo_shape": "square", "photo_size": 125, "photo_mode": "center",
     "name_align": "left", "name_size": "md", "name_weight": 400, "name_color": "ink",
     "title_style": "upper-border", "header": "none", "header_align": "left"},

    {"id": "london", "label": "London", "layout": "single",
     "description": "Aligné à gauche, accent bleu clair discret.",
     "accent": "#6096b4", "photo_shape": "square", "photo_size": 128, "photo_mode": "center",
     "name_align": "left", "name_size": "md", "name_weight": 400, "name_color": "ink",
     "title_style": "upper", "header": "none", "header_align": "left"},

    {"id": "karachi", "label": "Karachi", "layout": "single",
     "description": "Noir et blanc, très compact.",
     "accent": "#000000", "photo_shape": "square", "photo_size": 80, "photo_mode": "center",
     "name_align": "left", "name_size": "md", "name_weight": 400, "name_color": "ink",
     "title_style": "upper", "header": "none", "header_align": "left"},

    {"id": "mumbai", "label": "Mumbai", "layout": "single",
     "description": "Aligné à gauche, accent violet.",
     "accent": "#8675a9", "photo_shape": "square", "photo_size": 128, "photo_mode": "center",
     "name_align": "left", "name_size": "md", "name_weight": 600, "name_color": "accent",
     "title_style": "upper", "header": "none", "header_align": "left"},

    {"id": "delhi", "label": "Delhi", "layout": "single",
     "description": "Photo en surimpression, nom bleu gras.",
     "accent": "#3f72af", "photo_shape": "square", "photo_size": 128, "photo_mode": "overlay",
     "name_align": "left", "name_size": "md", "name_weight": 700, "name_color": "accent",
     "title_style": "upper", "header": "none", "header_align": "left"},

    {"id": "san-francisco", "label": "San Francisco", "layout": "sidebar",
     "description": "Barre latérale bleu clair, photo dans la barre.",
     "accent": "#6096b4", "photo_shape": "square", "photo_size": 96, "photo_mode": "center",
     "name_align": "center", "name_size": "md", "name_weight": 500, "name_color": "white",
     "title_style": "plain", "header": "none", "header_align": "center",
     "sidebar_side": "left", "sidebar_bg": "accent", "sidebar_text": "white"},

    {"id": "boston", "label": "Boston", "layout": "sidebar",
     "description": "Barre latérale blanche, titres minuscules en gras.",
     "accent": "#393e46", "photo_shape": "square", "photo_size": 64, "photo_mode": "center",
     "name_align": "center", "name_size": "md", "name_weight": 700, "name_color": "ink",
     "title_style": "upper", "header": "none", "header_align": "center",
     "sidebar_side": "left", "sidebar_bg": "white", "sidebar_text": "ink"},

    {"id": "seattle", "label": "Seattle", "layout": "sidebar",
     "description": "Bandeau bordeaux avec grande photo, barre latérale.",
     "accent": "#903749", "photo_shape": "square", "photo_size": 128, "photo_mode": "center",
     "name_align": "left", "name_size": "xl", "name_weight": 600, "name_color": "white",
     "title_style": "upper", "header": "band", "header_align": "left",
     "sidebar_side": "left", "sidebar_bg": "white", "sidebar_text": "ink"},

    {"id": "amsterdam", "label": "Amsterdam", "layout": "sidebar",
     "description": "Barre latérale à droite bleu clair, très grand nom noir.",
     "accent": "#6096b4", "photo_shape": "square", "photo_size": 80, "photo_mode": "center",
     "name_align": "left", "name_size": "xxl", "name_weight": 900, "name_color": "ink",
     "title_style": "plain", "header": "none", "header_align": "left",
     "sidebar_side": "right", "sidebar_bg": "accent", "sidebar_text": "white"},

    {"id": "singapore", "label": "Singapore", "layout": "sidebar",
     "description": "Deux colonnes sobres, fine bordure sous les titres.",
     "accent": "#111111", "photo_shape": "square", "photo_size": 96, "photo_mode": "center",
     "name_align": "left", "name_size": "lg", "name_weight": 600, "name_color": "ink",
     "title_style": "upper-border", "header": "none", "header_align": "left",
     "sidebar_side": "left", "sidebar_bg": "white", "sidebar_text": "ink"},

    {"id": "tokyo", "label": "Tokyo", "layout": "single",
     "description": "Bandeau noir, titres en bandeaux noirs.",
     "accent": "#000000", "photo_shape": "square", "photo_size": 120, "photo_mode": "center",
     "name_align": "left", "name_size": "lg", "name_weight": 500, "name_color": "white",
     "title_style": "bar-dark", "header": "band", "header_align": "left"},

    {"id": "stockholm", "label": "Stockholm", "layout": "single",
     "description": "Minimaliste, tout en noir, sans majuscules.",
     "accent": "#000000", "photo_shape": "square", "photo_size": 96, "photo_mode": "overlay",
     "name_align": "left", "name_size": "lg", "name_weight": 600, "name_color": "ink",
     "title_style": "plain", "header": "none", "header_align": "left"},

    {"id": "sydney", "label": "Sydney", "layout": "single",
     "description": "Bandeau beige translucide, photo légèrement arrondie.",
     "accent": "#ad8b73", "photo_shape": "rounded", "photo_size": 120, "photo_mode": "overlay",
     "name_align": "left", "name_size": "md", "name_weight": 600, "name_color": "ink",
     "title_style": "plain", "header": "band-tint", "header_align": "left"},

    {"id": "sao-paulo", "label": "São Paulo", "layout": "sidebar",
     "description": "Barre latérale à droite, très grande photo, accent violet.",
     "accent": "#8675a9", "photo_shape": "square", "photo_size": 200, "photo_mode": "center",
     "name_align": "left", "name_size": "xxl", "name_weight": 600, "name_color": "accent",
     "title_style": "plain", "header": "none", "header_align": "left",
     "sidebar_side": "right", "sidebar_bg": "white", "sidebar_text": "ink"},

    {"id": "seoul", "label": "Seoul", "layout": "sidebar",
     "description": "Barre latérale beige, compacte.",
     "accent": "#ad8b73", "photo_shape": "square", "photo_size": 76, "photo_mode": "center",
     "name_align": "left", "name_size": "lg", "name_weight": 600, "name_color": "ink",
     "title_style": "plain", "header": "none", "header_align": "left",
     "sidebar_side": "left", "sidebar_bg": "white", "sidebar_text": "ink"},

    {"id": "berlin", "label": "Berlin", "layout": "sidebar",
     "description": "Très grand nom noir, barre latérale à droite.",
     "accent": "#000000", "photo_shape": "square", "photo_size": 96, "photo_mode": "center",
     "name_align": "left", "name_size": "xxl", "name_weight": 600, "name_color": "ink",
     "title_style": "upper", "header": "none", "header_align": "left",
     "sidebar_side": "right", "sidebar_bg": "white", "sidebar_text": "ink"},

    {"id": "zurich", "label": "Zurich", "layout": "sidebar",
     "description": "Neutre et gris, barre latérale à droite.",
     "accent": "#484745", "photo_shape": "square", "photo_size": 72, "photo_mode": "center",
     "name_align": "left", "name_size": "xl", "name_weight": 600, "name_color": "ink",
     "title_style": "plain", "header": "none", "header_align": "left",
     "sidebar_side": "right", "sidebar_bg": "white", "sidebar_text": "ink"},

    {"id": "vienna", "label": "Vienna", "layout": "sidebar",
     "description": "Barre latérale étroite à droite, accent bleu.",
     "accent": "#3f72af", "photo_shape": "square", "photo_size": 82, "photo_mode": "center",
     "name_align": "left", "name_size": "xl", "name_weight": 600, "name_color": "accent",
     "title_style": "upper", "header": "none", "header_align": "left",
     "sidebar_side": "right", "sidebar_bg": "white", "sidebar_text": "ink"},

    {"id": "mexico-city", "label": "Mexico City", "layout": "single",
     "description": "Titres violets soulignés, colonne unique.",
     "accent": "#8675a9", "photo_shape": "square", "photo_size": 132, "photo_mode": "center",
     "name_align": "left", "name_size": "xl", "name_weight": 600, "name_color": "accent",
     "title_style": "upper-border", "header": "none", "header_align": "left"},

    {"id": "dubai", "label": "Dubai", "layout": "single",
     "description": "Titres noirs gras, bordure bleue épaisse.",
     "accent": "#144272", "photo_shape": "square", "photo_size": 96, "photo_mode": "overlay",
     "name_align": "left", "name_size": "xl", "name_weight": 700, "name_color": "ink",
     "title_style": "thick-border", "header": "none", "header_align": "left"},

    {"id": "cape-town", "label": "Cape Town", "layout": "sidebar",
     "description": "Bandeau anthracite, barre latérale grise à droite.",
     "accent": "#393e46", "photo_shape": "square", "photo_size": 88, "photo_mode": "overlay",
     "name_align": "left", "name_size": "lg", "name_weight": 600, "name_color": "white",
     "title_style": "upper-border", "header": "band", "header_align": "left",
     "sidebar_side": "right", "sidebar_bg": "gray", "sidebar_text": "ink"},
]

CITY_IDS = {t["id"] for t in CITY_TEMPLATES}
CITY_BY_ID = {t["id"]: t for t in CITY_TEMPLATES}

# Tailles nominales (px web arrondis en pt d'impression) par catégorie.
NAME_SIZE_PT = {"md": 17, "lg": 19, "xl": 23, "xxl": 27}


def _px_to_mm(px: int) -> float:
    return round(min(32, max(14, px * 0.2)), 1)


def resolve_city_style(city_id: str, accent_override: str = None, tint: str = None) -> dict:
    """Résout un profil de ville en valeurs CSS prêtes à l'emploi pour les
    gabarits single.html / sidebar.html. `accent_override` : si l'utilisateur
    a choisi une couleur explicite (autre que "default"), elle remplace la
    couleur native de la ville partout où l'accent est utilisé."""
    t = CITY_BY_ID[city_id]
    accent = accent_override or t["accent"]

    def resolve_color(token):
        return {"accent": accent, "ink": INK, "white": "#fff"}.get(token, token)

    sidebar = None
    if t["layout"] == "sidebar":
        sidebar = {
            "side": t["sidebar_side"],
            "bg": resolve_color(t["sidebar_bg"]) if t["sidebar_bg"] != "gray" else "#f3f3f3",
            "text": resolve_color(t["sidebar_text"]),
        }

    return {
        "layout": t["layout"],
        "accent": accent,
        "ink": INK,
        "tint": tint or "#f0f0f0",
        "photo_shape": t["photo_shape"],
        "photo_mm": _px_to_mm(t["photo_size"]),
        "photo_mode": t["photo_mode"],
        "name_align": t["name_align"],
        "name_pt": NAME_SIZE_PT[t["name_size"]],
        "name_weight": t["name_weight"],
        "name_color": resolve_color(t["name_color"]),
        "title_style": t["title_style"],
        "header": t["header"],
        "header_align": t["header_align"],
        "sidebar": sidebar,
    }
