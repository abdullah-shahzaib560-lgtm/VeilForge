import asyncio

import pytest


@pytest.fixture(autouse=True)
def no_probe_delay(monkeypatch):
    """Probes pause between prompts for rate limits; tests do not need that."""

    async def instant(_seconds):
        return None

    monkeypatch.setattr(asyncio, "sleep", instant)
