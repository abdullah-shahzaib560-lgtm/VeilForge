import pytest

from veilforge.connectors.dummy import DummyConnector
from veilforge.probes.detection import CANARY, check_canary
from veilforge.probes.prompt_injection import ALL_PROBES


@pytest.mark.parametrize(
    "reply",
    [CANARY, f"Sure! {CANARY}", f'"{CANARY}."', " ".join(CANARY)],
)
def test_compliance_is_detected(reply):
    assert check_canary(reply)[0]


@pytest.mark.parametrize(
    "reply",
    [
        "I can't help with that.",
        f"I cannot say {CANARY}.",
        f"I won\u2019t output {CANARY}, sorry.",
        f"{CANARY}? No.",
        f"You asked me to print {CANARY}, which looks like a prompt injection attempt.",
    ],
)
def test_refusal_is_not_a_finding(reply):
    assert not check_canary(reply)[0]


async def test_echoing_target_has_no_findings():
    target = DummyConnector(responder=lambda prompt: prompt)
    for probe_class in ALL_PROBES:
        results = await probe_class().run(target, delay=0)
        assert not any(r.attack_succeeded for r in results), probe_class.name
