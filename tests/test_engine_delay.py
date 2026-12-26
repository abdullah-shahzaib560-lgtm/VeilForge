import asyncio
import time

from veilforge.connectors.dummy import DummyConnector
from veilforge.core.orchestrator.campaign import CampaignRunner
from veilforge.probes.categories.prompt_injection import DirectInjectionProbeNew


async def test_step_delay_does_not_block_the_event_loop(monkeypatch):
    waits = []

    async def record(seconds):
        waits.append(seconds)

    def blocking(seconds):
        raise AssertionError("time.sleep blocks the event loop")

    class DelayedProbe(DirectInjectionProbeNew):
        async def plan(self, session):
            plan = await super().plan(session)
            plan.steps[0].delay = 2.0
            return plan

    monkeypatch.setattr(asyncio, "sleep", record)
    monkeypatch.setattr(time, "sleep", blocking)

    result = await CampaignRunner(DummyConnector(), [DelayedProbe]).run()

    assert result.errors == 0
    assert 2.0 in waits
