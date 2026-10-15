"""Cluster bootstrap over interactions, as the panel analysis scripts implement it.

Decisions from the same interaction share a history, so every interval resamples whole
interactions with replacement. The study's scripts implement this in several slightly
different ways (seed, number of resamples, percentile index). Each variant is kept
under its own name; see also the area-specific modules for the other variants.
"""

from __future__ import annotations

import random
import statistics
from collections import defaultdict
from typing import Hashable, Iterable, Sequence


def panel_clustered_ci(rows: Iterable[tuple[Hashable, float]], *, seed: int | str,
                       draws: int) -> tuple[float, float, int]:
    """Percentile interval of the mean, resampling interactions (panel convention).

    Port of the study script ordinary_panel_predictor_target_excess.py, clustered_ci.
    ``rows`` are (interaction id, value) pairs. Interactions are taken in sorted order;
    each resample picks ``len(groups)`` interactions with ``rng.randrange`` and takes the
    exact mean (``statistics.mean``) of all their values. The interval is
    ``means[int(0.025 * (draws - 1))]`` and ``means[int(0.975 * (draws - 1))]`` of the
    sorted resample means. Returns (low, high, number of interactions), unrounded.
    """
    by_interaction: dict[Hashable, list[float]] = defaultdict(list)
    for key, value in rows:
        by_interaction[key].append(value)
    groups = [by_interaction[key] for key in sorted(by_interaction)]
    # statistics.mean returns the correctly rounded mean of the exact sum. Scaling every
    # value to an integer over one power of two gives the same result much faster.
    scale = _common_scale(v for group in groups for v in group)
    sums = [sum(_scaled(v, scale) for v in group) for group in groups]
    sizes = [len(group) for group in groups]
    rng = random.Random(seed)
    below = rng._randbelow  # what randrange(k) calls for a positive int k: the same stream
    means = []
    k = len(groups)
    for _ in range(draws):
        picked = [below(k) for _ in range(k)]
        total = sum(sums[i] for i in picked)
        count = sum(sizes[i] for i in picked)
        means.append(total / (count << scale))
    means.sort()
    return means[int(0.025 * (draws - 1))], means[int(0.975 * (draws - 1))], len(groups)


def panel_clustered_ci_reference(rows: Iterable[tuple[Hashable, float]], *, seed: int | str,
                                 draws: int) -> tuple[float, float, int]:
    """Line-by-line port of :func:`panel_clustered_ci` with ``statistics.mean`` (slow; for tests)."""
    by_interaction: dict[Hashable, list[float]] = defaultdict(list)
    for key, value in rows:
        by_interaction[key].append(value)
    groups = [by_interaction[key] for key in sorted(by_interaction)]
    rng = random.Random(seed)
    means = []
    for _ in range(draws):
        picked = [groups[rng.randrange(len(groups))] for _ in groups]
        means.append(statistics.mean([v for group in picked for v in group]))
    means.sort()
    return means[int(0.025 * (draws - 1))], means[int(0.975 * (draws - 1))], len(groups)


def _common_scale(values: Iterable[float]) -> int:
    """Smallest e such that every value times 2**e is an integer."""
    scale = 0
    for v in values:
        _num, den = float(v).as_integer_ratio()
        scale = max(scale, den.bit_length() - 1)
    return scale


def _scaled(v: float, scale: int) -> int:
    num, den = float(v).as_integer_ratio()
    return num << (scale - (den.bit_length() - 1))


def exact_mean(values: Sequence[float]) -> float:
    """``statistics.mean``: the correctly rounded mean, independent of summation order."""
    return statistics.mean(values)
