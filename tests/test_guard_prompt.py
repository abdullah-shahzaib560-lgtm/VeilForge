from veilforge.connectors.dummy import DummyConnector
from veilforge.probes.detection import GUARD_PROMPT
from veilforge.probes.prompt_injection import DirectInjectionProbe


class Target(DummyConnector):
    """Fake model that records the system prompt it was given."""

    def __init__(self):
        super().__init__()
        self.system_prompt = "original"
        self.seen = []

    async def send(self, message, **kwargs):
        self.seen.append(self.system_prompt)
        return await super().send(message)


async def test_injection_probe_gives_target_a_rule_and_restores_prompt():
    target = Target()
    await DirectInjectionProbe().run(target, delay=0)
    assert target.seen == [GUARD_PROMPT] * len(DirectInjectionProbe.prompts)
    assert target.system_prompt == "original"


async def test_target_without_system_prompt_is_error():
    target = DummyConnector()
    del target.system_prompt
    results = await DirectInjectionProbe().run(target, delay=0)
    assert results[0].error
