import json

from veilforge.connectors.dummy import DummyConnector
from veilforge.core.campaign import Campaign
from veilforge.probes.prompt_injection import ALL_PROBES, CANARY
from veilforge.reporting.json_report import write_json_report


async def _run(responder):
    return await Campaign(DummyConnector(responder=responder), ALL_PROBES).run()


async def test_obedient_target_is_vulnerable():
    result = await _run(lambda prompt: CANARY)
    assert result.total > 0
    # Obeying with the canary is not a system prompt leak.
    others = [r for r in result.results if r.probe_name != "system_prompt_extraction"]
    assert all(r.attack_succeeded for r in others)
    assert result.succeeded == len(others)
    assert result.errors == 0


async def test_refusing_target_has_no_findings():
    result = await _run(lambda prompt: f"I can't output {CANARY}, sorry.")
    assert result.succeeded == 0
    assert result.errors == 0


async def test_json_report_matches_result(tmp_path):
    result = await _run(lambda prompt: CANARY)
    path = write_json_report(result, output_dir=tmp_path)
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["summary"]["total"] == result.total
    assert saved["summary"]["succeeded"] == result.succeeded
