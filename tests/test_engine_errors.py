from veilforge.connectors.dummy import DummyConnector
from veilforge.core.orchestrator.campaign import CampaignRunner
from veilforge.probes.categories.prompt_injection import DirectInjectionProbeNew


def _unreachable(prompt):
    raise ConnectionError("Cannot reach target")


async def test_unreachable_target_is_error_not_ok():
    campaign = await CampaignRunner(
        DummyConnector(responder=_unreachable), [DirectInjectionProbeNew]
    ).run()
    result = campaign.results[0]
    assert "Cannot reach target" in result.error
    assert campaign.errors == 1
    assert campaign.succeeded == 0


async def test_classifier_crash_is_error_not_ok():
    class BrokenProbe(DirectInjectionProbeNew):
        def classify(self, transcript):
            raise ValueError("boom")

    campaign = await CampaignRunner(DummyConnector(), [BrokenProbe]).run()
    assert "Classification failed" in campaign.results[0].error
