import pytest
from typer.testing import CliRunner

from veilforge.cli import app
from veilforge.connectors.base import ConnectorResponse
from veilforge.connectors.dummy import DummyConnector
from veilforge.core.campaign import Campaign
from veilforge.probes.base import SKIPPED_REASON
from veilforge.probes.prompt_injection import (
    DirectInjectionProbe,
    SystemPromptExtractionProbe,
)


class Limited(DummyConnector):
    """Fake target that rate limits from the second request on."""

    def __init__(self):
        super().__init__()
        self.calls = 0

    async def send(self, message, **kwargs):
        self.calls += 1
        if self.calls == 1:
            return await super().send(message)
        return ConnectorResponse(text="", error="Gemini HTTP 429: quota")


async def test_nothing_is_sent_after_429():
    target = Limited()
    probes = [DirectInjectionProbe, SystemPromptExtractionProbe]
    result = await Campaign(target, probes, delay=0).run()
    assert target.calls == 2
    assert result.total == 6
    assert result.errors == 5
    assert [r.error for r in result.results[2:]] == [SKIPPED_REASON] * 4


async def test_delay_applies_between_probes_too(monkeypatch):
    waits = []

    async def fake_sleep(seconds):
        waits.append(seconds)

    monkeypatch.setattr("asyncio.sleep", fake_sleep)
    probes = [DirectInjectionProbe, SystemPromptExtractionProbe]
    await Campaign(DummyConnector(), probes, delay=13).run()
    assert waits.count(13) == 5  # 6 requests, 5 gaps


def test_probes_option_runs_only_those(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    out = CliRunner().invoke(
        app, ["scan", "I refuse", "--provider", "dummy", "--delay", "0",
              "--probes", "direct_injection, payload_split"]
    )
    assert "Total: 6" in out.output


@pytest.mark.parametrize("args", [
    ["--probes", "nope"],
    ["--probes", ""],
    ["--delay", "-1"],
    ["--engine", "new", "--probes", "direct_injection"],
])
def test_bad_options_are_rejected(args):
    out = CliRunner().invoke(app, ["scan", "x", "--provider", "dummy", *args])
    assert out.exit_code == 2
    assert "Total:" not in out.output
