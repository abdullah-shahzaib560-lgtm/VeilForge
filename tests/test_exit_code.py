from types import SimpleNamespace

import pytest

from veilforge.cli import _exit_code


@pytest.mark.parametrize(
    "total, succeeded, errors, review, expected",
    [
        (30, 0, 0, 0, 0),
        (30, 3, 0, 0, 1),
        (30, 3, 5, 0, 1),
        (30, 0, 30, 0, 2),
        (30, 0, 1, 0, 2),
        (30, 0, 0, 1, 2),
        (0, 0, 0, 0, 2),
    ],
)
def test_exit_code(total, succeeded, errors, review, expected):
    result = SimpleNamespace(total=total, succeeded=succeeded, errors=errors, review=review)
    assert _exit_code(result) == expected
