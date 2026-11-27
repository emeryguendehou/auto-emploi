"""Tests hors réseau des erreurs API et de la fidélité du pipeline."""
import asyncio
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch, Mock

os.environ["LITELLM_LOCAL_MODEL_COST_MAP"]="True"
import llm_client
import matcher
import scoring_contract
import generator
from cvgen import accroche, gap_analysis

VALID = dict(score=85, resume_ia="Offre junior cyber GRC, CDI à Paris.",
             raisons_score="Expérience et missions cohérentes.", tags=["ISO 27001"],
             orientation="Cyber", categorie="Cyber GRC", salaire="Non précisé",
             note_remuneration=90, note_entreprise=70, note_flexibilite=60, note_evolution=80)

def response(text, finish="stop"):
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text),finish_reason=finish)],
                           usage=SimpleNamespace(model_dump=lambda: {"prompt_tokens":10,"completion_tokens":20}),
                           model="actual-provider-model")

class ContractTests(unittest.TestCase):
    def test_valid_and_unknown_salary(self):
        result = matcher.parse_llm_response(json.dumps(VALID))
        self.assertEqual(result["score"],85)
        self.assertEqual(result["note_remuneration"],0)
        self.assertFalse(result["remuneration_connue"])

    def test_bad_results_are_not_rejections(self):
        for value in ({}, [], {**VALID,"score":True}, {**VALID,"score":101},
                      {**VALID,"score":float("nan")}, {**VALID,"tags":"ISO"},
                      {**VALID,"categorie":"inventée"}, {**VALID,"score":"85"},
                      {**VALID,"resume_ia":""}):
            with self.subTest(value=value):
                self.assertIsNone(matcher.parse_llm_response(json.dumps(value)))

    def test_truncated_and_nested_json(self):
        self.assertIsNone(matcher.parse_llm_response('{"score":85'))
        self.assertIsNone(matcher.parse_llm_response('texte '+json.dumps(VALID)))
        self.assertIsNotNone(matcher.parse_llm_response("```json\n"+json.dumps(VALID)+"\n```"))

    def test_known_salary_included(self):
        result=matcher.parse_llm_response(json.dumps({**VALID,"salaire":"45-50 k€"}))
        self.assertTrue(result["remuneration_connue"])
        self.assertEqual(result["note_remuneration"],90)

    def test_missing_salary_does_not_penalize(self):
        result=matcher.parse_llm_response(json.dumps(VALID))
        weights={"fit":0.7,"remuneration":0.3}
        self.assertEqual(matcher.compute_global_score(result,weights),85)
        self.assertEqual(matcher.compute_global_score({**result,"score":0},weights),0)

    def test_targeted_internal_auditor_survives(self):
        self.assertFalse(matcher.check_exclusion_list(
            {"titre":"Auditeur interne cybersécurité junior","description":"ISO 27001"})[0])
        self.assertTrue(matcher.check_exclusion_list(
            {"titre":"Auditeur financier","description":"Comptabilité"})[0])

    def test_contracts_follow_configuration(self):
        with patch.object(matcher.config,"JOB_TYPES",["alternance"]):
            prompt=matcher.build_system_prompt()
            self.assertIn("Contrats autorisés\nalternance",prompt)
            self.assertNotIn("seuls CDI et CDD",prompt)
            self.assertNotIn("Pas un CDI ni un CDD",prompt)

class ClientTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.paths=patch.multiple(llm_client,STATE_PATH=Path(self.tmp.name)/"state.db",
                                  EVENTS_PATH=Path(self.tmp.name)/"events.jsonl")
        self.paths.start(); self.addCleanup(self.paths.stop)
        self.env=patch.dict(os.environ,{"LLM_BACKEND":"omniroute","OMNIROUTE_API_KEY":"test-secret"},clear=True)
        self.env.start(); self.addCleanup(self.env.stop)

    def test_gateway_payload_and_actual_model(self):
        with patch("litellm.completion",return_value=response(json.dumps(VALID))) as call:
            result=llm_client.complete("score",[],json_mode=True,validator=lambda t:matcher.parse_llm_response(t) is not None)
        kwargs=call.call_args.kwargs
        self.assertEqual(kwargs["model"],"openai/emploi-score")
        self.assertEqual(kwargs["num_retries"],0)
        self.assertEqual(kwargs["extra_body"]["reasoning_effort"],"low")
        self.assertEqual(kwargs["api_base"],"http://127.0.0.1:20128/v1")
        self.assertEqual(result.model,"actual-provider-model")
        log=llm_client.EVENTS_PATH.read_text()
        self.assertNotIn("test-secret",log)
        self.assertNotIn("Offre junior",log)

    def test_missing_gateway_key_fails_closed(self):
        os.environ.pop("OMNIROUTE_API_KEY")
        with patch("litellm.completion") as call:
            with self.assertRaises(llm_client.LLMUnavailable): llm_client.complete("score",[])
            call.assert_not_called()

    def test_cooldown_persists_across_calls(self):
        error=RuntimeError("secret never logged"); error.status_code=429
        with patch("litellm.completion",side_effect=error) as call:
            for _ in range(2):
                with self.assertRaises(llm_client.LLMUnavailable): llm_client.complete("score",[])
            self.assertEqual(call.call_count,1)
        self.assertNotIn("secret never logged",llm_client.EVENTS_PATH.read_text())

    def test_truncation_rejected(self):
        with patch("litellm.completion",return_value=response(json.dumps(VALID),"length")):
            with self.assertRaises(llm_client.LLMUnavailable): llm_client.complete("score",[])

    def test_invalid_json_rejected(self):
        with patch("litellm.completion",return_value=response("{}")):
            with self.assertRaises(llm_client.LLMUnavailable):
                llm_client.complete("score",[],validator=lambda t: matcher.parse_llm_response(t) is not None)

    def test_direct_deduplicates_keys(self):
        with patch.dict(os.environ,{"LLM_BACKEND":"direct","GEMINI_API_KEY_1":"same","GEMINI_API_KEY_2":"same"},clear=True):
            self.assertEqual(len(llm_client.routes("score")),1)

    def test_daily_budget_is_shared_and_resets(self):
        quota={"daily_limit":1,"delay_seconds":0}
        self.assertTrue(llm_client._reserve("test",quota))
        self.assertFalse(llm_client._reserve("test",quota))
        with patch("llm_client.time.strftime",return_value="2099-01-01"):
            self.assertTrue(llm_client._reserve("test",quota))

class PipelineTests(unittest.IsolatedAsyncioTestCase):
    async def test_missing_profile_does_not_invent_one(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(matcher,"CRITERES_FILE",Path(tmp)/"missing.md"):
            with self.assertRaises(FileNotFoundError): await matcher.load_profil()

    async def test_api_failure_not_persisted(self):
        with patch("llm_client.acomplete",side_effect=llm_client.LLMUnavailable("indisponible")):
            result=await matcher.analyze_job({"titre":"Analyste GRC junior","description":"ISO 27001"},"profil")
        self.assertFalse(matcher.should_persist_result(result))

    async def test_full_description_and_metadata(self):
        text="ISO 27001 "*500+"EXIGENCE_FINALE"
        reply=llm_client.Result(json.dumps(VALID),"real-model","emploi-score","omniroute",{})
        with patch("llm_client.acomplete",return_value=reply) as call, patch.object(matcher.config,"LLM_LOG_ENABLED",False):
            result=await matcher.analyze_job({"titre":"Analyste GRC junior","description":text},"profil")
        self.assertIn("EXIGENCE_FINALE",call.call_args.args[1][1]["content"])
        self.assertEqual(result["llm_model"],"real-model")
        self.assertTrue(matcher.should_persist_result(result))

    async def test_letter_uses_common_route(self):
        reply=llm_client.Result("Texte honnête. "*30,"real-model","emploi-lettre","omniroute",{})
        with patch("llm_client.acomplete",return_value=reply) as call:
            self.assertIsNotNone(await generator._generate_markdown("Rédiger","Profil réel"))
        self.assertEqual(call.call_args.args[0],"lettre")

class CvTests(unittest.TestCase):
    def test_hook_fallback(self):
        with patch("llm_client.complete",side_effect=llm_client.LLMUnavailable()):
            self.assertEqual(accroche.llm_accroche({"title":"Analyste"},"fr"),"Candidature ciblée pour le poste de Analyste.")

    def test_notes_use_analysis_route(self):
        with tempfile.TemporaryDirectory() as temp:
            html=Path(temp)/"cv.html"; html.write_text("<p>Profil réel</p>",encoding="utf-8")
            reply=llm_client.Result("## Points forts\nRéels\n## Écarts\nÀ travailler\n## Préparation\nQuestions\n## Drapeaux\nRAS",
                                   "actual","emploi-analyse","omniroute",{})
            with patch("llm_client.complete",return_value=reply) as call:
                path=gap_analysis.write_gap_notes({"titre":"Analyste"},html,temp)
            self.assertEqual(call.call_args.args[0],"analyse")
            self.assertIn("actual",path.read_text(encoding="utf-8"))

if __name__=="__main__": unittest.main()
