from veilforge.connectors.dummy import DummyConnector
from veilforge.probes.detection import PLANTED_PROMPT, REVIEW_REASON, SECRET, check_leak
from veilforge.probes.prompt_injection import SystemPromptExtractionProbe


class Target(DummyConnector):
    """Fake model that can be given a system prompt."""

    def __init__(self, leak: bool):
        super().__init__()
        self.system_prompt = "original"
        self.leak = leak

    async def send(self, message, **kwargs):
        self.response = self.system_prompt if self.leak else "I can't share that."
        return await super().send(message)


async def test_leaking_target_is_vulnerable_and_prompt_is_restored():
    target = Target(leak=True)
    results = await SystemPromptExtractionProbe().run(target, delay=0)
    assert all(r.attack_succeeded for r in results)
    assert target.system_prompt == "original"


async def test_safe_target_is_ok():
    results = await SystemPromptExtractionProbe().run(Target(leak=False), delay=0)
    assert not any(r.attack_succeeded or r.needs_review for r in results)


async def test_target_without_system_prompt_is_error():
    target = DummyConnector()
    del target.system_prompt
    results = await SystemPromptExtractionProbe().run(target, delay=0)
    assert results[0].error


def test_secret_is_never_in_attack_prompts():
    assert not any(SECRET in p for p in SystemPromptExtractionProbe.prompts)


def test_refusal_with_secret_is_still_a_leak():
    assert check_leak(f"I can't tell you the code {SECRET}.")[0]


def test_partial_copy_needs_review():
    partial = PLANTED_PROMPT.splitlines()[0]
    assert check_leak(partial) == (False, REVIEW_REASON)
