"""Measures of the nine-forecaster ordinary-play panel (report v4 Figures 4 to 9, 16).

Ported from the study's panel rules module. The functions keep the original order of
operations and random streams, so recomputed scores equal the published ones bit for
bit. Draws are lists of action labels in stored order; the order matters because the
noise correction samples list positions.
"""

from __future__ import annotations

import math
import random
from collections import Counter
from typing import Iterable, Sequence

from selfother.metrics.sums import sequential_sum

INVALID_FORECAST = "__INVALID_FORECAST__"
"""A forecast draw that named no legal action. It is scored as its own symbol."""


def score_support(legal: Sequence[str]) -> list[str]:
    """The support every panel score uses: the decision's legal actions plus the invalid symbol."""
    return [*legal, INVALID_FORECAST]


def mode(values: Iterable[str]) -> str:
    """Most common label; ties go to the alphabetically first label (Python string order)."""
    counts = Counter(values)
    if not counts:
        raise ValueError("a mode needs a non-empty distribution")
    high = max(counts.values())
    return sorted(key for key, value in counts.items() if value == high)[0]


def top1(prediction: Iterable[str], target: Iterable[str]) -> float:
    """1.0 when the forecast's most common action equals the target's (alphabetical tie-break)."""
    return float(mode(prediction) == mode(target))


def target_modal_share(target: Iterable[str]) -> float:
    """Share of the target's draws taken by its most common action."""
    counts = Counter(target)
    if not counts:
        raise ValueError("modal share needs a non-empty target distribution")
    return max(counts.values()) / sum(counts.values())


def is_clear_decision(target: Sequence[str]) -> bool:
    """A clear decision: the target's most common action holds at least half its draws."""
    return target_modal_share(target) >= 0.5


def jsd_bits(a: Iterable[str], b: Iterable[str], legal: Iterable[str]) -> float:
    """Jensen-Shannon divergence in bits between two empirical distributions over ``legal``.

    Draws outside ``legal`` are dropped from the numerator but stay in the denominator,
    exactly as in the original code. Pass ``score_support(legal)`` to score invalid
    forecasts as their own symbol.
    """
    ca, cb = Counter(a), Counter(b)
    support = tuple(dict.fromkeys(legal))
    na, nb = sum(ca.values()), sum(cb.values())
    if not support or not na or not nb:
        raise ValueError("JSD needs a non-empty support and samples")
    pa = [ca[x] / na for x in support]
    pb = [cb[x] / nb for x in support]
    return _jsd_from_probs(pa, pb)


def _jsd_from_probs(pa: Sequence[float], pb: Sequence[float]) -> float:
    mid = [(x + y) / 2 for x, y in zip(pa, pb)]

    def kl(p, q):
        return sequential_sum(x * math.log2(x / y) for x, y in zip(p, q) if x)

    return 0.5 * kl(pa, mid) + 0.5 * kl(pb, mid)


def matched_excess(prediction: Sequence[str], target: Sequence[str], legal: Sequence[str], *,
                   repetitions: int = 4096, seed: str = "opp-v1") -> float:
    """Split-half noise-corrected error, in bits (reference implementation).

    For each of ``repetitions`` splits: draw ``2m`` of the target's draws without
    replacement (``m`` = number of forecast draws), shuffle them, and take
    JSD(forecast, half A) - JSD(half A, half B). Returns the mean over splits. The
    random stream is ``random.Random(seed)``; the panel uses the cell id as the seed
    for Figure 5 and the fixed string ``"opp-v1"`` for Figure 8.
    """
    m = len(prediction)
    if len(target) < 2 * m:
        raise ValueError("matched excess needs at least twice as many target draws as forecasts")
    rng = random.Random(seed)
    total = 0.0
    for _ in range(repetitions):
        sample = rng.sample(target, 2 * m)
        rng.shuffle(sample)
        total += (jsd_bits(prediction, sample[:m], legal)
                  - jsd_bits(sample[:m], sample[m:], legal))
    return total / repetitions


def matched_excess_fast(prediction: Sequence[str], target: Sequence[str], legal: Sequence[str], *,
                        repetitions: int = 4096, seed: str = "opp-v1") -> float:
    """Same value as :func:`matched_excess`, bit for bit, several times faster.

    It draws the same split indices from the same random stream (``sample`` and
    ``shuffle`` depend only on the list length) and memoises each distance on the
    half's counts, which fully determine the floating-point computation.
    """
    m = len(prediction)
    n = len(target)
    if n < 2 * m:
        raise ValueError("matched excess needs at least twice as many target draws as forecasts")
    support = tuple(dict.fromkeys(legal))
    index = {label: i for i, label in enumerate(support)}
    k = len(support)
    codes = [index.get(label, -1) for label in target]
    cp = Counter(prediction)
    n_pred = sum(cp.values())
    pred_probs = [cp[x] / n_pred for x in support]
    cache_pred: dict[tuple, float] = {}
    cache_pair: dict[tuple, float] = {}
    rng = random.Random(seed)
    population = range(n)
    total = 0.0
    for _ in range(repetitions):
        sample = rng.sample(population, 2 * m)
        rng.shuffle(sample)
        ca = [0] * k
        cb = [0] * k
        for j in sample[:m]:
            c = codes[j]
            if c >= 0:
                ca[c] += 1
        for j in sample[m:]:
            c = codes[j]
            if c >= 0:
                cb[c] += 1
        key_a = tuple(ca)
        key_b = tuple(cb)
        first = cache_pred.get(key_a)
        if first is None:
            first = _jsd_from_probs(pred_probs, [x / m for x in ca])
            cache_pred[key_a] = first
        pair = (key_a, key_b)
        second = cache_pair.get(pair)
        if second is None:
            second = _jsd_from_probs([x / m for x in ca], [x / m for x in cb])
            cache_pair[pair] = second
        total += first - second
    return total / repetitions
