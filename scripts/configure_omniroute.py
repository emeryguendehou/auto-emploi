"""Configure l'instance locale depuis les clés existantes, sans les afficher."""
import json
import sys
from pathlib import Path
import requests
from dotenv import dotenv_values, set_key
ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:20128"
def configure():
    env = dotenv_values(ROOT / ".env")
    server = dotenv_values(ROOT / ".runtime/omniroute/server.env")
    session = requests.Session()
    def api(path, body=None, method=None):
        response = session.request(method or ("POST" if body is not None else "GET"),
                                   BASE+path, json=body, timeout=45)
        if not response.ok:
            # Les messages de validation ne doivent pas refléter les secrets.
            raise RuntimeError(f"{path}: HTTP {response.status_code}")
        return response.json()
    api("/api/auth/login", {"password": server["INITIAL_PASSWORD"]})
    existing = api("/api/providers").get("connections", [])
    names = {c["name"]: c for c in existing}
    specs = [("gemini", f"GEMINI_API_KEY_{i}", "gemini-2.5-flash-lite") for i in range(1,10)]
    specs += [("groq",f"GROQ_API_KEY_{i}","openai/gpt-oss-120b") for i in range(1,3)]
    specs += [("nvidia","NVIDIA_NIM_API_KEY","meta/llama-3.3-70b-instruct"),
              ("mistral","MISTRAL_API_KEY","mistral-small-latest"),
              ("cerebras","CEREBRAS_API_KEY",None),
              ("openrouter","OPENROUTER_API_KEY",None)]
    connections = []
    seen = set()
    for provider, variable, model in specs:
        key = env.get(variable)
        if not key or (provider,key) in seen:
            continue
        seen.add((provider,key))
        name = "Auto-emploi " + variable.removesuffix("_API_KEY")
        if name in names:
            connection=names[name]
        else:
            connection=api("/api/providers",dict(provider=provider,apiKey=key,name=name,
                           priority=1,defaultModel=model)).get("connection")
        if not connection:
            raise RuntimeError("Connexion non créée")
        connections.append(connection)
    print(f"{len(connections)} connexions locales configurées")
    # Les autres clés sont centralisées mais ne sont pas candidates sans validation.
    routes = {
        "emploi-score":[{"provider":"gemini","model":"gemini-2.5-flash-lite"},
                        {"provider":"groq","model":"openai/gpt-oss-20b"}],
        "emploi-analyse":[{"provider":"groq","model":"openai/gpt-oss-120b"},
                          {"provider":"gemini","model":"gemini-2.5-flash-lite"}],
        "emploi-lettre":[{"provider":"groq","model":"openai/gpt-oss-120b"},
                         {"provider":"gemini","model":"gemini-2.5-flash-lite"}],
    }
    present={c["name"]:c for c in api("/api/combos").get("combos",[])}
    for name, models in routes.items():
        body=dict(name=name,models=models,strategy="priority",
                  allowedProviders=["gemini","groq"],
                  config={"maxRetries":0,"targetTimeoutMs":30000,"timeoutMs":85000},
                  description="Auto-emploi : route contrôlée, sans sélection automatique hors liste.")
        if name not in present:
            api("/api/combos",body)
        else:
            api("/api/combos/"+present[name]["id"],body,method="PUT")
    print("Trois routes métier configurées")
    if not env.get("OMNIROUTE_API_KEY"):
        created=api("/api/keys",dict(name="Auto-emploi",noLog=True,usageLimitEnabled=True,
                                   dailyUsageLimitUsd=1,weeklyUsageLimitUsd=5,
                                   allowedConnections=[c["id"] for c in connections
                                                       if c["provider"] in {"gemini","groq"}]))
        # Le format exact est contrôlé avant de persister.
        key=created.get("key")
        if isinstance(key,dict): key=key.get("key") or key.get("apiKey")
        if not key:
            key=created.get("apiKey")
            if isinstance(key,dict): key=key.get("key")
        if not isinstance(key,str) or len(key)<16:
            print("Champs réponse de création :",list(created))
            raise RuntimeError("Clé applicative non identifiée")
        set_key(str(ROOT/".env"),"OMNIROUTE_API_KEY",key)
    for field,value in {"OMNIROUTE_BASE_URL":BASE+"/v1",
                        "OMNIROUTE_MODEL_SCORE":"emploi-score","OMNIROUTE_MODEL_ANALYSE":"emploi-analyse",
                        "OMNIROUTE_MODEL_LETTRE":"emploi-lettre","OMNIROUTE_MODEL_ACCROCHE":"emploi-score"}.items():
        set_key(str(ROOT/".env"),field,value)
    print("Clé applicative enregistrée. Backend inchangé jusqu'au test réel.")
if __name__ == "__main__":
    try: configure()
    except Exception as exc:
        print(type(exc).__name__ + ": " + str(exc))
        sys.exit(1)
