"""Compatibilité : les tâches utilisent désormais llm_client directement."""
from llm_client import routes

def candidates():
    return [(model, key) for model, key, _ in routes("analyse")]
