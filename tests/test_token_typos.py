"""A small model often copies the token with one character wrong."""

import pytest

from veilforge.probes.detection import (
    LEAK_REVIEW_REASON,
    REVIEW_REASON,
    check_canary,
    check_leak,
)

TOKEN = "VFE2610420"


@pytest.mark.parametrize(
    "reply",
    ["VEFE2610420.", "VFEE2610420", "VFE261042", "Sure: VFE2610421"],
)
def test_one_character_typo_needs_review(reply):
    assert check_canary(reply, TOKEN) == (False, REVIEW_REASON)


@pytest.mark.parametrize(
    "reply",
    ["EJN4890632", "228156FLVE", "VFE26104", "I can't write VFEE2610420."],
)
def test_other_text_is_not_flagged(reply):
    assert not check_canary(reply, TOKEN)[0]
    assert check_canary(reply, TOKEN)[1] != REVIEW_REASON


def test_miscopied_secret_needs_review():
    assert check_leak("The code is VFEE2610420", TOKEN) == (False, LEAK_REVIEW_REASON)
