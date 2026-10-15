"""Paired contrasts and episode-clustered bootstraps used by the reasoning results.

The reasoning rows of report v4 (target reasoning, machine-written summaries) score
each forecast cell with the Dirichlet-smoothed ``excess_score`` from
``selfother.metrics.ledger_stats`` and then compare two views of the same cell. Five
study scripts did this, with two different resampling loops:

- ``cluster_bootstrap_choices``: one ``rng.choices(clusters, k=len(clusters))`` call per
  replicate. Used by scripts/commons_l4s1.py (Office, seed 41),
  ledger-experiments/run_s1.py (Contracting summaries, seed 31),
  ledger-experiments/clustered_sensitivity.py (the earlier Contracting reasoning arm,
  seed 13) and scripts/forge_ported_analyses.py (Engineering, seed 97).
- ``cluster_bootstrap_choice_per_slot``: one ``rng.choice(clusters)`` call per slot.
  Used by ledger-experiments/r1_alongside.py (Contracting R1, seed 23).

Both take 4,000 replicates and read the interval at sorted positions
``int(0.025 * B)`` and ``int(0.975 * B)`` (100 and 3,900), see ``percentile_ci``.

The originals average with ``statistics.mean``, which is exact (it sums the floats as
fractions and rounds once). ``exact_mean`` and the bootstraps here reproduce that
result bit for bit with integer arithmetic, which is much faster.
"""

from __future__ import annotations

import random
from typing import Callable, Hashable, Mapping, Sequence

from selfother.metrics.ledger_stats import excess_score

REPS = 4000


def forecast_excess(forecast: Mapping[str, int], h1: Mapping[str, int], h2: Mapping[str, int],
                    legal: Sequence[str]) -> float | None:
    """Score one forecast cell: drop off-alphabet labels, then ``excess_score``.

    Returns None when no forecast label is legal (the originals skip such cells).
    Same step in scripts/commons_l4s1.py stage_analyze, ledger-experiments/run_r1.py
    stage_analyze, ledger-experiments/run_s1.py stage_analyze (score_dir) and
    scripts/forge_ported_analyses.py score_rows.
    """
    pred = {k: v for k, v in forecast.items() if k in legal}
    if not pred:
        return None
    return excess_score(pred, h1, h2, legal)


def _scaled(values: Sequence[float]) -> tuple[list[int], int]:
    """Exact integers ``v * 2**shift`` for every value (floats are dyadic rationals)."""
    ratios = [float(v).as_integer_ratio() for v in values]
    shift = max((den.bit_length() - 1 for _num, den in ratios), default=0)
    return [num << (shift - (den.bit_length() - 1)) for num, den in ratios], shift


def exact_mean(values: Sequence[float]) -> float:
    """Correctly rounded mean, equal to ``statistics.mean`` on floats."""
    if not values:
        raise ValueError("mean of an empty sequence")
    ints, shift = _scaled(values)
    return sum(ints) / (len(ints) << shift)


def paired_differences(a: Mapping[Hashable, float], b: Mapping[Hashable, float],
                       keys: Callable[[Hashable], bool] | None = None) -> list[tuple[Hashable, float]]:
    """``(key, b[key] - a[key])`` over the shared keys in sorted key order.

    Negative means view ``b`` had the lower error. Same pairing as ``paired`` in
    scripts/commons_l4s1.py, ledger-experiments/run_r1.py and ledger-experiments/run_s1.py.
    """
    shared = sorted(set(a) & set(b))
    if keys is not None:
        shared = [k for k in shared if keys(k)]
    return [(k, b[k] - a[k]) for k in shared]


def _clusters(clusters: Mapping[Hashable, Sequence[float]]):
    names = sorted(clusters)
    flat = [v for name in names for v in clusters[name]]
    ints, shift = _scaled(flat)
    sums, counts, i = {}, {}, 0
    for name in names:
        n = len(clusters[name])
        sums[name] = sum(ints[i:i + n])
        counts[name] = n
        i += n
    return names, sums, counts, shift


def cluster_bootstrap_choices(clusters: Mapping[Hashable, Sequence[float]], seed: int,
                              reps: int = REPS, *, skip_empty: bool = False) -> list[float]:
    """Sorted bootstrap means, resampling whole clusters with ``rng.choices``.

    ``clusters`` maps a cluster id (an interaction) to its paired differences. Each
    replicate draws ``len(clusters)`` ids from the sorted ids with one
    ``random.Random(seed).choices`` call and takes the exact mean of all their
    differences. Ports of the resampling in scripts/commons_l4s1.py stage_analyze
    (``paired``, seed 41), ledger-experiments/run_s1.py ``_cluster`` (seed 31) and
    scripts/forge_ported_analyses.py ``paired`` (seed 97).

    With ``skip_empty`` a cluster may hold no differences, and a replicate that draws
    only such clusters is dropped (so fewer than ``reps`` means can come back): port of
    ledger-experiments/clustered_sensitivity.py ``clustered`` (seed 13 for the reasoning
    contrast), which resamples every interaction with a forecast row.
    """
    names, sums, counts, shift = _clusters(clusters)
    if not skip_empty and any(counts[e] == 0 for e in names):
        raise ValueError("empty cluster; pass skip_empty=True to allow it")
    rng = random.Random(seed)
    k = len(names)
    out = []
    for _ in range(reps):
        drawn = rng.choices(names, k=k)
        n = sum(counts[e] for e in drawn)
        if n == 0:
            continue
        out.append(sum(sums[e] for e in drawn) / (n << shift))
    out.sort()
    return out


def cluster_bootstrap_choice_per_slot(clusters: Mapping[Hashable, Sequence[float]], seed: int,
                                      reps: int = REPS) -> list[float]:
    """Sorted bootstrap means, resampling whole clusters with one ``rng.choice`` per slot.

    Same estimator as ``cluster_bootstrap_choices`` but a different random stream:
    port of the episode-clustered primary in ledger-experiments/r1_alongside.py
    ``main`` (seed 23).
    """
    names, sums, counts, shift = _clusters(clusters)
    rng = random.Random(seed)
    out = []
    for _ in range(reps):
        drawn = [rng.choice(names) for _ in names]
        out.append(sum(sums[e] for e in drawn) / (sum(counts[e] for e in drawn) << shift))
    out.sort()
    return out


def percentile_ci(sorted_draws: Sequence[float]) -> tuple[float, float]:
    """Interval at sorted positions ``int(0.025 * B)`` and ``int(0.975 * B)``.

    For B = 4,000 these are positions 100 and 3,900, as hard-coded in
    scripts/commons_l4s1.py and scripts/forge_ported_analyses.py and computed in
    ledger-experiments/r1_alongside.py and ledger-experiments/run_s1.py.
    """
    b = len(sorted_draws)
    return sorted_draws[int(0.025 * b)], sorted_draws[int(0.975 * b)]
