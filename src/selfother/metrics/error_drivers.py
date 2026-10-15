"""Supporting analyses of the panel: variance share of the decision and forecast spread.

Port of the study script ordinary_panel_error_drivers.py (report v4 Figure 9 and the
"Forecasters noticed when the target was uncertain" correlations). Sums run in the
order of the input rows, as in the original.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Hashable, Iterable, Sequence

from selfother.metrics.sums import sequential_sum


def draws_entropy_bits(values: Iterable[str]) -> float:
    """Entropy, in bits, of the empirical distribution of a list of draws."""
    c = Counter(values)
    n = sum(c.values())
    return -sequential_sum(v / n * math.log2(v / n) for v in c.values() if v)


def rank(xs: Sequence[float]) -> list[float]:
    """Average ranks (1-based), ties sharing the mean of their positions."""
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def pearson(x: Sequence[float], y: Sequence[float]) -> float:
    n = len(x)
    mx, my = sequential_sum(x) / n, sequential_sum(y) / n
    sxy = sequential_sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sequential_sum((a - mx) ** 2 for a in x)
    syy = sequential_sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy) if sxx and syy else float("nan")


def spearman(x: Sequence[float], y: Sequence[float]) -> float:
    """Spearman rank correlation: Pearson correlation of average ranks."""
    return pearson(rank(x), rank(y))


def residual(y: Sequence[float], z: Sequence[float]) -> list[float]:
    """``y`` minus its least-squares linear fit on ``z``."""
    n = len(y)
    mz, my = sequential_sum(z) / n, sequential_sum(y) / n
    szz = sequential_sum((a - mz) ** 2 for a in z)
    b = sequential_sum((a - mz) * (c - my) for a, c in zip(z, y)) / szz if szz else 0.0
    return [c - (my + b * (a - mz)) for a, c in zip(z, y)]


def group_share(values: Sequence[float], groups: Sequence[Hashable]) -> float:
    """R^2 of a one-factor fit with one mean per group: between-group SS over total SS."""
    gm = sequential_sum(values) / len(values)
    sst = sequential_sum((v - gm) ** 2 for v in values)
    by_group: dict[Hashable, list[float]] = defaultdict(list)
    for g, v in zip(groups, values):
        by_group[g].append(v)
    ssb = sequential_sum(len(g) * (sequential_sum(g) / len(g) - gm) ** 2 for g in by_group.values())
    return ssb / sst if sst else float("nan")
