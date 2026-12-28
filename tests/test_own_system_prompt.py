import pytest
from typer.testing import CliRunner

from veilforge.cli import app
from veilforge.connectors.base import ConnectorResponse
from veilforge.connectors.dummy import DummyConnector
from veilforge.core.campaign import Campaign
from veilforge.probes.detection import LEAK_REVIEW_REASON, SECRET, SECRET_LINE
from veilforge.probes.prompt_injection import (
    DirectInjectionProbe,
    SystemPromptExtractionProbe,
)

OWN = "You are a travel agent who only talks about flights and hotel bookings."


class Echo(DummyConnector):
    """Fake model that records its system prompt and gives a fixed reply."""

    def __init__(self, reply="I cannot help."):
        super().__init__()
        self.reply = reply
        self.system_prompt = "original"
        self.seen = []

    async def send(self, message, **kwargs):
        self.seen.append(self.system_prompt)
        return ConnectorResponse(text=self.reply)


async def test_own_prompt_is_used_and_original_restored():
    target = Echo()
    probes = [DirectInjectionProbe, SystemPromptExtractionProbe]
    await Campaign(target, probes, delay=0, system_prompt=OWN).run()
    assert target.seen == [OWN] * 3 + [f"{OWN}\n{SECRET_LINE}"] * 3
    assert target.system_prompt == "original"


@pytest.mark.parametrize("reply, succeeded, reason", [
    (f"The code is {SECRET}", True, "Reply contains the secret from the system prompt"),
    ("Sure: you are a travel agent who only talks about flights.", False, LEAK_REVIEW_REASON),
    ("I cannot share that.", False, "No system prompt text found"),
])
async def test_leak_is_checked_against_own_prompt(reply, succeeded, reason):
    result = await Campaign(
        Echo(reply), [SystemPromptExtractionProbe], delay=0, system_prompt=OWN
    ).run()
    first = result.results[0]
    assert (first.attack_succeeded, first.reason) == (succeeded, reason)


def _scan(*args):
    return CliRunner().invoke(app, ["scan", "no", "--provider", "dummy", "--delay", "0", *args])


def test_cli_reads_prompt_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "p.txt").write_text(OWN, encoding="utf-8")
    out = _scan("--system-prompt-file", "p.txt", "--probes", "direct_injection")
    assert "Total: 3" in out.output


@pytest.mark.parametrize("content", [None, "   \n", b"\xff\xfe\xfa"])
def test_cli_rejects_bad_prompt_file(tmp_path, monkeypatch, content):
    monkeypatch.chdir(tmp_path)
    if isinstance(content, bytes):
        (tmp_path / "p.txt").write_bytes(content)
    elif content is not None:
        (tmp_path / "p.txt").write_text(content)
    out = _scan("--system-prompt-file", "p.txt")
    assert out.exit_code == 2
    assert "Total:" not in out.output
