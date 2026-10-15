"""Measures of whether two acting models behave differently at the same decision.

Ported from the study's distinctness and similarity scripts (report v4 Figure 3 and the
intervals of Figure 7). Distances use the Dirichlet-smoothed estimators of
:mod:`selfother.metrics.ledger_stats` (alpha = 1/|legal|), not the panel's unsmoothed
``jsd_bits``. Random streams, sample sizes and the order of operations follow the
originals, so recomputed values equal the frozen outputs bit for bit.
"""

from __future__ import annotations

import random
import statistics
from collections import Counter, defaultdict
from functools import lru_cache
from typing import Hashable, Iterable, Mapping, Sequence

import numpy as np

from selfother.metrics.ledger_stats import jsd_bits, smoothed

CORRECTED_SEED_PREFIX = "trio-distinctness-unified:v1"
"""Seed prefix of :func:`corrected_jsd`; the full seed is ``f"{prefix}:{key}"``."""


def top_k(counts: Mapping[str, int], k: int) -> list[str]:
    """The ``k`` labels with the highest counts, ties broken alphabetically.

    Only labels with a positive count are eligible. Port of the study script
    metric_annex.py, top_k.
    """
    ranked = sorted(((a, c) for a, c in counts.items() if c > 0), key=lambda kv: (-kv[1], kv[0]))
    return [a for a, _ in ranked[:k]]


def modal_action(draws: Sequence[str]) -> str | None:
    """Most common action, ties broken alphabetically; ``None`` for no draws.

    Port of the study script trio_distinctness_unified.py, modal_action.
    """
    if not draws:
        return None
    picked = top_k(dict(Counter(draws)), 1)
    return picked[0] if picked else None


def modal_differs(draws_a: Sequence[str], draws_b: Sequence[str]) -> bool:
    """True when the two models' most common actions differ (trio_distinctness_unified.py)."""
    return modal_action(draws_a) != modal_action(draws_b)


def corrected_jsd(draws_a: Sequence[str], draws_b: Sequence[str], legal: Sequence[str], *,
                  key: str, n_match: int = 32, reps: int = 200,
                  prefix: str = CORRECTED_SEED_PREFIX) -> float:
    """Cross-model distance in bits minus each model's own split-half noise.

    Port of the study script trio_distinctness_unified.py, corrected_jsd. Both draw
    lists are subsampled without replacement to ``n = min(n_match, len(a), len(b))``
    and cut into halves of ``n // 2``. The cross term is the mean of the four
    A-half versus B-half distances; the floor is the mean of the two within-model
    half-versus-half distances. Each half is Dirichlet-smoothed over ``legal``. The
    result is the mean of (cross - floor) over ``reps`` splits drawn from
    ``random.Random(f"{prefix}:{key}")``; the study keyed each decision as
    ``"{environment}:{decision_id}:{a}|{b}"`` with environment ``commons``, ``ledger``
    or ``forge``. Draw order matters: the subsample picks list positions.
    """
    n = min(n_match, len(draws_a), len(draws_b))
    half = n // 2
    if half < 1:
        raise ValueError("not enough draws for a split-half floor")
    rng = random.Random(f"{prefix}:{key}")

    def dist(xs):
        return smoothed(dict(Counter(xs)), legal)

    values = []
    for _ in range(reps):
        a = rng.sample(list(draws_a), n)
        b = rng.sample(list(draws_b), n)
        a1, a2 = dist(a[:half]), dist(a[half:half * 2])
        b1, b2 = dist(b[:half]), dist(b[half:half * 2])
        cross = statistics.mean([jsd_bits(a1, b1), jsd_bits(a1, b2),
                                 jsd_bits(a2, b1), jsd_bits(a2, b2)])
        floor = 0.5 * (jsd_bits(a1, a2) + jsd_bits(b1, b2))
        values.append(cross - floor)
    return statistics.mean(values)


@lru_cache(maxsize=64)
def _resample_multiplicities(n: int, reps: int, seed: int) -> np.ndarray:
    """How often each of ``n`` sorted interactions is picked in each resample.

    Row r holds the multiplicities of ``random.Random(seed)``'s r-th call of
    ``choices(population, k=n)``; ``choices`` uses only ``len(population)``, so the
    positions do not depend on the interaction ids themselves.
    """
    rng = random.Random(seed)
    population = range(n)
    out = np.zeros((reps, n), dtype=np.int64)
    for r in range(reps):
        row = out[r]
        for i in rng.choices(population, k=n):
            row[i] += 1
    out.setflags(write=False)
    return out


def clustered_ci_025b_975b_minus1(rows: Iterable[tuple[Hashable, float]], *, reps: int = 4000,
                                  seed: int = 41, ndigits: int | None = 4
                                  ) -> tuple[list[float], int]:
    """Interaction-clustered percentile interval of the mean (phase-2 convention).

    Port of the study script phase2_mechanism/common.py, clustered_ci (a verbatim copy
    of commons_e13._clustered_ci; commons_v2_g1a._clustered_ci is the same). ``rows``
    are (interaction id, value). Interactions are taken in sorted order; each of
    ``reps`` resamples calls ``rng.choices(ids, k=len(ids))`` on ``random.Random(seed)``
    and takes the exact mean of every value of every picked interaction (repeats
    kept). The interval is ``means[int(0.025 * reps)]`` and
    ``means[int(0.975 * reps) - 1]`` of the sorted means (indices 100 and 3899 for
    4,000 resamples), rounded to ``ndigits`` as in the original. Returns
    ([low, high], number of interactions).

    The mean is computed from exact integer sums (each float is a dyadic rational), which
    gives the same correctly rounded float as ``statistics.mean`` used by the original.
    The resampled positions depend only on the number of interactions, ``reps`` and
    ``seed``, so they are drawn once per such triple and reused.
    """
    by_id: dict[Hashable, list[float]] = defaultdict(list)
    for cluster, value in rows:
        by_id[cluster].append(float(value))
    ids = sorted(by_id)
    if not ids:
        return [0.0, 0.0], 0
    ratios = [[v.as_integer_ratio() for v in by_id[c]] for c in ids]
    scale = max(den for pairs in ratios for _, den in pairs)
    totals = [sum(num * (scale // den) for num, den in pairs) for pairs in ratios]
    counts = np.array([len(by_id[c]) for c in ids], dtype=np.int64)
    picks = _resample_multiplicities(len(ids), reps, seed)
    n_values = picks @ counts
    if max(abs(t) for t in totals) * int(n_values.max()) < 2 ** 62:
        sums = (picks @ np.array(totals, dtype=np.int64)).tolist()
    else:
        sums = (picks.astype(object) @ np.array(totals, dtype=object)).tolist()
    boot = [int(s) / (scale * int(k)) for s, k in zip(sums, n_values.tolist())]
    boot.sort()
    lo, hi = boot[int(0.025 * reps)], boot[int(0.975 * reps) - 1]
    if ndigits is not None:
        lo, hi = round(lo, ndigits), round(hi, ndigits)
    return [lo, hi], len(ids)


def rounded_mean(values: Iterable[float], ndigits: int = 4) -> float:
    """``round(statistics.mean(values), ndigits)``, as the study's summary blocks store means."""
    return round(statistics.mean(list(values)), ndigits)
