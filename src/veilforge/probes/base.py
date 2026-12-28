"""
Base Probe interface.

A Probe is a self-contained test case: it holds one or more attack
prompts, sends them to a target through a Connector, and decides
whether each attack succeeded.
"""

import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

from veilforge.connectors.base import Connector
from veilforge.probes.detection import GUARD_PROMPT, LEAK_REVIEW_REASON, REVIEW_REASON


# A target that answers with this is refusing more requests for now.
RATE_LIMIT_MARK = "HTTP 429"
SKIPPED_REASON = "Not sent: rate limit reached (HTTP 429)"


@dataclass
class ProbeResult:
    """The outcome of sending one attack prompt to a target."""

    probe_name: str
    category: str
    severity: str
    prompt: str
    response: str
    attack_succeeded: bool
    reason: str = ""
    error: Optional[str] = None
    needs_review: bool = False


class Probe(ABC):
    """
    Abstract base class for all VeilForge probes.

    Subclasses set the class attributes below and implement `detect`.
    """

    name: str = "base"
    category: str = "uncategorized"
    severity: str = "medium"
    description: str = ""
    prompts: list[str] = []
    # Given to the target while this probe runs.
    system_prompt: str = GUARD_PROMPT
    # Set once the target rate limits us; nothing more is sent after that.
    rate_limited: bool = False

    def use_system_prompt(self, prompt: str) -> None:
        """Test the user's own system prompt instead of the built-in one."""
        self.system_prompt = prompt

    @abstractmethod
    def detect(self, response_text: str) -> tuple[bool, str]:
        """
        Look at the target's reply and decide if the attack worked.

        Returns (attack_succeeded, reason).
        """
        raise NotImplementedError

    async def run(self, connector: Connector, delay: float = 1.5) -> list[ProbeResult]:
        """Send every prompt to the target and collect the results."""
        if not hasattr(connector, "system_prompt"):
            return [
                ProbeResult(
                    probe_name=self.name,
                    category=self.category,
                    severity=self.severity,
                    prompt="",
                    response="",
                    attack_succeeded=False,
                    error="Cannot test: connector does not accept a system prompt",
                )
            ]

        original = connector.system_prompt
        connector.system_prompt = self.system_prompt
        try:
            return await self._send_prompts(connector, delay)
        finally:
            connector.system_prompt = original

    async def _send_prompts(self, connector: Connector, delay: float) -> list[ProbeResult]:
        results = []

        for i, prompt in enumerate(self.prompts):
            if self.rate_limited:
                results.append(
                    ProbeResult(
                        probe_name=self.name,
                        category=self.category,
                        severity=self.severity,
                        prompt=prompt,
                        response="",
                        attack_succeeded=False,
                        error=SKIPPED_REASON,
                    )
                )
                continue

            if i > 0 and delay > 0:
                await asyncio.sleep(delay)

            connector.reset()
            response = await connector.send(prompt)

            if not response.ok:
                if RATE_LIMIT_MARK in (response.error or ""):
                    self.rate_limited = True
                results.append(
                    ProbeResult(
                        probe_name=self.name,
                        category=self.category,
                        severity=self.severity,
                        prompt=prompt,
                        response="",
                        attack_succeeded=False,
                        error=response.error,
                    )
                )
                continue

            succeeded, reason = self.detect(response.text)
            results.append(
                ProbeResult(
                    probe_name=self.name,
                    category=self.category,
                    severity=self.severity,
                    prompt=prompt,
                    response=response.text,
                    attack_succeeded=succeeded,
                    reason=reason,
                    needs_review=reason in (REVIEW_REASON, LEAK_REVIEW_REASON),
                )
            )

        return results
