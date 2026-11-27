"""Client IA commun : tâches, validation, télémétrie et incidents persistants."""
import asyncio
import hashlib
import json
import logging
import os
import sqlite3
import time
from dataclasses import dataclass
from contextlib import contextmanager
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
STATE_PATH = ROOT / "logs" / "llm_state.sqlite3"
EVENTS_PATH = ROOT / "logs" / "llm_calls.jsonl"
logger = logging.getLogger(__name__)

class LLMUnavailable(RuntimeError):
    pass

@dataclass
class Result:
    text: str
    model: str
    route: str
    backend: str
    usage: dict

def backend():
    value = os.getenv("LLM_BACKEND", "direct").lower()
    if value not in {"direct", "omniroute"}:
        raise ValueError("LLM_BACKEND doit être direct ou omniroute")
    return value

def routes(task):
    if task not in {"score", "analyse", "lettre", "accroche"}:
        raise ValueError("Tâche LLM inconnue")
    if backend() == "omniroute":
        name = os.getenv(f"OMNIROUTE_MODEL_{task.upper()}",
                         "emploi-score" if task == "accroche" else f"emploi-{task}")
        key = os.getenv("OMNIROUTE_API_KEY", "")
        if not key:
            raise LLMUnavailable("Clé de passerelle OmniRoute absente")
        return [(name, key, None)]
    import config
    model = os.getenv(f"LLM_DIRECT_MODEL_{task.upper()}", "gemini/gemini-2.5-flash-lite")
    if not model.startswith("gemini/"):
        raise ValueError("Le backend direct utilise les clés Gemini ; utiliser OmniRoute pour les autres fournisseurs")
    result, seen = [], set()
    for i in range(1, 10):
        key = os.getenv(f"GEMINI_API_KEY_{i}")
        if key and key not in seen:
            seen.add(key)
            result.append((model, key, config.LLM_QUOTAS.get(f"gemini_{i}", {})))
    return result

@contextmanager
def _db():
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(STATE_PATH, timeout=10)
    db.execute("CREATE TABLE IF NOT EXISTS slots (id TEXT PRIMARY KEY, day TEXT, used INTEGER, until REAL)")
    try:
        with db:
            yield db
    finally:
        db.close()

def _slot(model, key):
    return hashlib.sha256((model + "\0" + key).encode()).hexdigest()

def _reserve(slot, quota):
    now, day = time.time(), time.strftime("%Y-%m-%d")
    with _db() as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT day, used, until FROM slots WHERE id=?", (slot,)).fetchone()
        used = row[1] if row and row[0] == day else 0
        if row and row[2] > now:
            return False
        if quota is not None and used >= quota.get("daily_limit", 20):
            return False
        db.execute("INSERT OR REPLACE INTO slots VALUES (?, ?, ?, ?)",
                   (slot, day, used + 1, now + (quota or {}).get("delay_seconds", 0)))
    return True

def _cooldown(slot, seconds):
    with _db() as db:
        db.execute("UPDATE slots SET until=MAX(until, ?) WHERE id=?", (time.time()+seconds, slot))

def _event(data):
    # Jamais de secret, de prompt ou de texte d'exception.
    try:
        EVENTS_PATH.parent.mkdir(parents=True, exist_ok=True)
        with EVENTS_PATH.open("a", encoding="utf-8") as out:
            out.write(json.dumps({"timestamp": time.time(), **data}, ensure_ascii=False)+"\n")
    except OSError:
        logger.warning("Journal LLM indisponible")

def complete(task, messages, *, max_tokens=2048, temperature=0.1, validator=None, json_mode=False):
    import litellm
    selected_backend = backend()
    deadline = time.monotonic() + float(os.getenv("LLM_TOTAL_TIMEOUT_SECONDS", "150"))
    for model, key, quota in routes(task):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        slot = _slot(model, key)
        if not _reserve(slot, quota):
            continue
        started = time.monotonic()
        kwargs = dict(model=model, api_key=key, messages=messages, max_tokens=max_tokens,
                      temperature=temperature, timeout=min(remaining, float(os.getenv("LLM_TIMEOUT_SECONDS", "90"))),
                      num_retries=0)
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        if selected_backend == "omniroute":
            kwargs.update(model=f"openai/{model}", extra_body={"reasoning_effort": "none" if task == "accroche" else "low"},
                          api_base=os.getenv("OMNIROUTE_BASE_URL", "http://127.0.0.1:20128/v1"),
                          extra_headers={"X-OmniRoute-Budget-Fallback": "strict"})
        try:
            response = litellm.completion(**kwargs)
            choice = response.choices[0]
            text = (choice.message.content or "").strip()
            if not text or choice.finish_reason in {"length", "content_filter"}:
                raise ValueError("Sortie vide ou incomplète")
            if validator is not None and not validator(text):
                raise ValueError("Sortie non conforme")
            usage = response.usage.model_dump() if response.usage else {}
            actual = response.model or model
            _event(dict(task=task, backend=selected_backend, route=model, model=actual,
                        success=True, latency_ms=round((time.monotonic()-started)*1000), usage=usage))
            return Result(text, actual, model, selected_backend, usage)
        except Exception as exc:
            status = getattr(exc, "status_code", None)
            seconds = 86400 if status in {401, 403, 404} else 300 if status == 429 else 30
            response_headers = getattr(getattr(exc, "response", None), "headers", {})
            try:
                seconds = max(seconds, min(float(response_headers.get("retry-after", 0)), 86400))
            except (ValueError, TypeError):
                pass
            _cooldown(slot, seconds)
            _event(dict(task=task, backend=selected_backend, route=model, success=False,
                        status=status, error=type(exc).__name__,
                        latency_ms=round((time.monotonic()-started)*1000)))
    raise LLMUnavailable(f"Aucune réponse valide pour {task} ({selected_backend})")

async def acomplete(*args, **kwargs):
    return await asyncio.to_thread(complete, *args, **kwargs)
