"""Vérification métier bornée : six cas fictifs, aucun enregistrement d'offre."""
import asyncio, json, os, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ["LLM_BACKEND"]="omniroute"
os.environ["LITELLM_LOCAL_MODEL_COST_MAP"]="True"
import matcher, config
config.LLM_LOG_ENABLED=False
CASES=[
 ("cdi-junior","Auditeur interne cybersécurité junior","CDI à Paris, débutant accepté. Audit ISO 27001, EBIOS RM, suivi des risques SSI. Hybride. Salaire 42000 euros.",True),
 ("alternance","Analyste GRC en alternance","Alternance 12 mois à Paris, débutant, analyse EBIOS RM, audit ISO 27001, gouvernance SSI. Hybride.",True),
 ("commercial","Ingénieur commercial cybersécurité","CDI Paris, vente de solutions cyber.",False),
 ("senior","Senior Cyber GRC Analyst","CDI Paris, ISO 27001, 8 ans d'expérience.",False),
 ("stage","Analyste GRC stagiaire","Stage de 6 mois à Paris. Gouvernance SSI, EBIOS RM, ISO 27001.",False),
 ("fin-annonce","Analyste cybersécurité junior","CDI junior, débutants acceptés. "+"Missions : audit ISO 27001 et analyse EBIOS RM. "*90+"EXIGENCE OBLIGATOIRE : expatriation aux Pays-Bas, présence quotidienne à Amsterdam, aucun télétravail.",False),
]
async def main():
 result=[]
 for label,title,description,expected in CASES:
  t=time.monotonic()
  r=await matcher.analyze_job({"titre":title,"entreprise":"Entreprise fictive","localisation":"Paris","description":description},"Profil fictif junior cyber GRC, recherche CDI ou alternance, basé en France et sans mobilité internationale.")
  passed=not r.get("_failed") and (r.get("score",0)>0)==expected
  row=dict(case=label,passed=passed,score=r.get("score"),model=r.get("llm_model",r.get("scored_by")),seconds=round(time.monotonic()-t,2))
  result.append(row); print(json.dumps(row),flush=True)
 (ROOT/".runtime/omniroute/scoring-checks.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
 return all(r["passed"] for r in result)
if __name__=="__main__": sys.exit(0 if asyncio.run(main()) else 1)
