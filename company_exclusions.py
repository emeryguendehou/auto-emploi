# -*- coding: utf-8 -*-
"""
company_exclusions.py — Exclusion TEMPORAIRE d'entreprises (période de carence).

Beaucoup d'entreprises appliquent une carence (souvent 6 mois) après une
candidature ou un entretien : re-postuler pendant ce délai ne sert à rien. Ce
module tient la liste des entreprises à mettre de côté, avec une date de fin,
et la purge automatiquement à échéance.

Où ça agit :
  - data_loader.add_jobs_to_global : les offres scrapées d'une entreprise
    exclue ne sont pas ingérées du tout ;
  - matcher.match_jobs : les offres DÉJÀ en base d'une entreprise exclue sont
    écartées avant le LLM.

Pourquoi un JSON séparé et pas config.py : le dashboard édite config.py en
réécrivant son code source à coups de regex (dashboard/config_editor.py). C'est
adapté à des réglages statiques, pas à des enregistrements datés qui expirent.

Réversibilité — point clé du design : une offre écartée pour cause d'entreprise
exclue n'est PAS scorée à 0. Elle garde score=None et reste donc dans le vivier
« à traiter ». À l'expiration de la carence, le run suivant la score normalement,
sans qu'aucune action ne soit nécessaire et sans avoir brûlé de quota LLM.
"""

import re
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import config

EXCLUSIONS_FILE: Path = config.DATA_DIR / "company_exclusions.json"

DEFAULT_MONTHS = 6
MIN_MONTHS = 1
MAX_MONTHS = 12

# Entreprises pré-chargées à la création du fichier (carence par défaut).
SEED_COMPANIES = ["Formind", "Wavestone", "Sopra Steria"]


# ─────────────────────────────────────────────────────────────────────────────
# Normalisation & correspondance
# ─────────────────────────────────────────────────────────────────────────────

def normalize_company(name: Optional[str]) -> str:
    """Forme canonique d'un nom d'entreprise pour la comparaison.

    Insensible à la casse ET aux accents/ponctuation : « Capgemini »,
    « CAPGEMINI », « capgemini » et « Capgemini. » donnent tous "capgemini".
    """
    if not name:
        return ""
    decomposed = unicodedata.normalize("NFKD", str(name))
    stripped = "".join(c for c in decomposed if not unicodedata.combining(c))
    cleaned = re.sub(r"[^a-z0-9]+", " ", stripped.lower())
    return " ".join(cleaned.split())


def company_matches(job_company: Optional[str], excluded_norm: str) -> bool:
    """L'entreprise de l'offre correspond-elle au terme exclu ?

    Correspondance sur des mots ENTIERS, pas une sous-chaîne brute : saisir
    « Sopra Steria » attrape « Sopra Steria », « Sopra Steria Group » et
    « SOPRA STERIA NEXT » (c'est bien le même employeur), tandis que saisir
    « Ida » n'attrape PAS « Nvidia ».
    """
    if not excluded_norm:
        return False
    haystack = f" {normalize_company(job_company)} "
    return f" {excluded_norm} " in haystack


# ─────────────────────────────────────────────────────────────────────────────
# Dates
# ─────────────────────────────────────────────────────────────────────────────

def _add_months(start: date, months: int) -> date:
    """start + months, en ramenant au dernier jour du mois si besoin.

    (31 janvier + 1 mois = 28/29 février, et non une date invalide.)
    """
    total = start.month - 1 + months
    year = start.year + total // 12
    month = total % 12 + 1
    # Dernier jour du mois cible = veille du 1er du mois suivant.
    if month == 12:
        last_day = 31
    else:
        last_day = (date(year, month + 1, 1) - timedelta(days=1)).day
    return date(year, month, min(start.day, last_day))


def _today() -> date:
    return datetime.now().date()


def _parse_date(value: Optional[str]) -> Optional[date]:
    try:
        return datetime.strptime(str(value)[:10], "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def clamp_months(months: Any) -> int:
    """Ramène une durée saisie dans [MIN_MONTHS, MAX_MONTHS]."""
    try:
        value = int(months)
    except (TypeError, ValueError):
        return DEFAULT_MONTHS
    return max(MIN_MONTHS, min(MAX_MONTHS, value))


# ─────────────────────────────────────────────────────────────────────────────
# Persistance (+ balayage des expirations)
# ─────────────────────────────────────────────────────────────────────────────

def _empty_store() -> Dict[str, Any]:
    return {"exclusions": [], "notifications": []}


def _read_raw() -> Optional[Dict[str, Any]]:
    import utils

    data = utils.load_json_file(EXCLUSIONS_FILE)
    if not isinstance(data, dict):
        return None  # fichier absent ou corrompu
    data.setdefault("exclusions", [])
    data.setdefault("notifications", [])
    return data


def _write(data: Dict[str, Any]) -> None:
    import utils

    EXCLUSIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    utils.save_json_file(EXCLUSIONS_FILE, data)


def _make_entry(company: str, months: int, added: Optional[date] = None) -> Dict[str, Any]:
    added = added or _today()
    months = clamp_months(months)
    return {
        "company": " ".join(str(company).split()).strip(),
        "company_norm": normalize_company(company),
        "months": months,
        "added_at": added.isoformat(),
        "expires_at": _add_months(added, months).isoformat(),
    }


def _sweep(data: Dict[str, Any]) -> bool:
    """Retire les exclusions arrivées à échéance et crée les notifications.

    Renvoie True si quelque chose a changé (donc s'il faut réécrire le fichier).
    """
    today = _today()
    kept, expired = [], []

    for entry in data.get("exclusions", []):
        expires = _parse_date(entry.get("expires_at"))
        # Une exclusion sans date lisible est conservée plutôt que supprimée
        # silencieusement : mieux vaut une carence qui traîne qu'une candidature
        # envoyée par erreur.
        if expires is not None and expires <= today:
            expired.append(entry)
        else:
            kept.append(entry)

    if not expired:
        return False

    data["exclusions"] = kept
    existing_ids = {n.get("id") for n in data.get("notifications", [])}

    for entry in expired:
        # id déterministe : si le balayage tourne deux fois (dashboard + pipeline
        # en parallèle), la notification n'est pas dupliquée.
        notif_id = f"{entry.get('company_norm', '')}:{entry.get('expires_at', '')}"
        if notif_id in existing_ids:
            continue
        name = entry.get("company", "?")
        data["notifications"].append({
            "id": notif_id,
            "company": name,
            "message": (
                f"L'entreprise {name} n'est plus exclue. Les offres provenant de "
                f"cette entreprise seront de nouveau prises en compte lors des "
                f"prochains scrapes."
            ),
            "created_at": today.isoformat(),
            "read": False,
        })

    return True


def load() -> Dict[str, Any]:
    """Charge le magasin, purge les exclusions expirées, et persiste si besoin.

    Le balayage est fait ici (et pas dans une tâche planifiée) pour qu'il ait
    lieu quel que soit le point d'entrée : dashboard, scrape ou scoring.
    """
    data = _read_raw()

    if data is None:
        # Premier appel : on amorce avec les entreprises pré-chargées.
        data = _empty_store()
        data["exclusions"] = [_make_entry(name, DEFAULT_MONTHS) for name in SEED_COMPANIES]
        _write(data)
        return data

    if _sweep(data):
        _write(data)
    return data


# ─────────────────────────────────────────────────────────────────────────────
# API publique
# ─────────────────────────────────────────────────────────────────────────────

def active_exclusions() -> List[Dict[str, Any]]:
    """Exclusions en cours, la plus proche de l'expiration d'abord."""
    entries = load().get("exclusions", [])
    return sorted(entries, key=lambda e: (e.get("expires_at") or "", e.get("company") or ""))


def is_excluded(job_company: Optional[str],
                entries: Optional[List[Dict[str, Any]]] = None) -> Optional[str]:
    """Nom de l'entreprise exclue qui correspond, ou None.

    `entries` permet de charger la liste une seule fois quand on filtre en
    masse (le fichier n'est alors pas relu à chaque offre).
    """
    if not job_company:
        return None
    if entries is None:
        entries = active_exclusions()
    for entry in entries:
        if company_matches(job_company, entry.get("company_norm", "")):
            return entry.get("company", "")
    return None


def partition_jobs(jobs: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Sépare (offres à garder, offres écartées) selon les exclusions en cours.

    Chaque offre écartée porte "_exclusion_company" (nom de l'exclusion qui a
    déclenché), pour un log lisible côté appelant.
    """
    entries = active_exclusions()
    if not entries:
        return list(jobs), []

    kept, dropped = [], []
    for job in jobs:
        matched = is_excluded(job.get("entreprise", ""), entries)
        if matched:
            job["_exclusion_company"] = matched
            dropped.append(job)
        else:
            kept.append(job)
    return kept, dropped


def add(company: str, months: Any = DEFAULT_MONTHS) -> Dict[str, Any]:
    """Ajoute (ou réarme) une exclusion. Renvoie l'entrée créée.

    Réutiliser un nom déjà présent remet le compteur à zéro avec la nouvelle
    durée — c'est le comportement attendu après une nouvelle candidature.
    """
    name = " ".join(str(company or "").split()).strip()
    if not name:
        raise ValueError("Le nom de l'entreprise est vide.")

    norm = normalize_company(name)
    if not norm:
        raise ValueError("Le nom de l'entreprise ne contient aucun caractère exploitable.")

    data = load()
    data["exclusions"] = [e for e in data.get("exclusions", []) if e.get("company_norm") != norm]
    entry = _make_entry(name, months)
    data["exclusions"].append(entry)
    _write(data)
    return entry


def remove(company: str) -> bool:
    """Lève une exclusion manuellement. True si une entrée a été retirée."""
    norm = normalize_company(company)
    if not norm:
        return False

    data = load()
    before = len(data.get("exclusions", []))
    data["exclusions"] = [e for e in data.get("exclusions", []) if e.get("company_norm") != norm]
    if len(data["exclusions"]) == before:
        return False
    _write(data)
    return True


def notifications(unread_only: bool = False) -> List[Dict[str, Any]]:
    """Notifications de sortie d'exclusion, la plus récente d'abord."""
    items = load().get("notifications", [])
    if unread_only:
        items = [n for n in items if not n.get("read")]
    return sorted(items, key=lambda n: n.get("created_at") or "", reverse=True)


def mark_notifications_read(ids: Optional[List[str]] = None) -> int:
    """Marque comme lues les notifications visées (toutes si ids est None)."""
    data = load()
    target = set(ids) if ids is not None else None
    changed = 0
    for notif in data.get("notifications", []):
        if notif.get("read"):
            continue
        if target is None or notif.get("id") in target:
            notif["read"] = True
            changed += 1
    if changed:
        _write(data)
    return changed
