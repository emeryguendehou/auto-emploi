"""Validation de sortie : aucune analyse manquante ne devient un rejet."""
import json
import math
import re

NUMBERS = ("score", "note_remuneration", "note_entreprise", "note_flexibilite", "note_evolution")
TEXTS = ("resume_ia", "raisons_score", "orientation", "categorie", "salaire")

def parse(text, categories):
    if not isinstance(text, str):
        return None
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^\x60{3}(?:json)?\s*|\s*\x60{3}$", "", text)
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        return None
    if not isinstance(data, dict):
        return None
    if any(not isinstance(data.get(k), str) or not data[k].strip() for k in TEXTS):
        return None
    for key in NUMBERS:
        value = data.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return None
        if not math.isfinite(value) or not 0 <= value <= 100:
            return None
    if data["categorie"] not in categories or data["orientation"] not in {"Cyber", "IA", "Cyber+IA", "Autre"}:
        return None
    if not isinstance(data.get("tags"), list) or any(not isinstance(t, str) for t in data["tags"]):
        return None
    result = {key: int(round(data[key])) for key in NUMBERS}
    result.update({key: data[key].strip() for key in TEXTS})
    result["tags"] = data["tags"][:5]
    result["resume_ia"] = result["resume_ia"][:600]
    result["raisons_score"] = result["raisons_score"][:400]
    result["remuneration_connue"] = bool(re.search(r"\d", result["salaire"]))
    if not result["remuneration_connue"]:
        result["salaire"] = "Non précisé"
        result["note_remuneration"] = 0
    return result
