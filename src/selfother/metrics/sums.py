"""Left-to-right summation, so ported scores do not depend on the Python version."""

from __future__ import annotations

from typing import Iterable


def sequential_sum(values: Iterable[float]) -> float:
    """Add floats one by one from the left, starting at 0.

    This is what the built-in ``sum`` does on Python 3.11, where the study's numbers
    were computed. Python 3.12 and later use compensated summation in ``sum``, which
    can change the last bits of a result.
    """
    total = 0
    for value in values:
        total += value
    return total
