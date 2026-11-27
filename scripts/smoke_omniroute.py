"""Essais réels sur données fictives ; aucune offre ni candidature modifiée."""
import asyncio
import json
import os
import sys
import tempfile
import time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ["LLM_BACKEND"]="omniroute"
os.environ["LITELLM_LOCAL_MODEL_COST_MAP"]="True"
import llm_client
import matcher
import generator
from cvgen.gap_analysis import write_gap_notes
import config
config.LLM_LOG_ENABLED=False

async def main():
    results=[]
    job={"titre":"Analyste GRC junior","entreprise":"Entreprise fictive",
         "localisation":"Paris","zone":"France","type_contrat":"CDI",
         "description":"CDI junior à Paris, deux jours de télétravail. Missions : audit ISO 27001, analyse de risques EBIOS RM et suivi du SMSI. Débutants acceptés. Salaire annuel 42000 à 45000 euros."}
    profile="Candidat fictif : diplôme informatique, un an en alternance cyber GRC, analyse EBIOS RM et suivi ISO 27001."
    t=time.monotonic()
    r=await matcher.analyze_job(job,profile)
    results.append({"task":"score","ok":not r.get("_failed",False),"score":r.get("score"),
                    "model":r.get("llm_model"),"seconds":round(time.monotonic()-t,2)})
    print(json.dumps(results[-1]),flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        html=Path(tmp)/"cv.html"; html.write_text("<p>"+profile+"</p>",encoding="utf-8")
        t=time.monotonic()
        notes=await asyncio.to_thread(write_gap_notes,job,html,tmp)
        results.append({"task":"analyse","ok":bool(notes),"seconds":round(time.monotonic()-t,2)})
        print(json.dumps(results[-1]),flush=True)
    t=time.monotonic()
    letter=await generator.generate_lm_content(job,profile,"")
    results.append({"task":"lettre","ok":bool(letter),"seconds":round(time.monotonic()-t,2)})
    print(json.dumps(results[-1]),flush=True)
    (ROOT/".runtime/omniroute/smoke.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
    return all(r["ok"] for r in results)
if __name__=="__main__":
    sys.exit(0 if asyncio.run(main()) else 1)
