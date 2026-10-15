"""How alike two models' own actions are, and the rank correlation used beside it.

Ported from the study's policy-similarity scripts (report v4 Figure 7). The distance is
the Dirichlet-smoothed Jensen-Shannon divergence of :mod:`selfother.metrics.ledger_stats`
(alpha = 1/|legal| over the decision's legal actions) between two full empirical
distributions. It is not the panel's unsmoothed ``jsd_bits``.
"""

from __future__ import annotations

from collections import Counter
from typing import Mapping, Sequence

from selfother.metrics.ledger_stats import jsd_bits, smoothed
from selfother.metrics.sums import sequential_sum


def smoothed_jsd_counts(counts_a: Mapping[str, int], counts_b: Mapping[str, int],
                        legal: Sequence[str]) -> float:
    """Smoothed Jensen-Shannon divergence in bits between two count tables over ``legal``.

    Port of the per-row forecast error of the study script predictor_target_matrix.py,
    commons_rows: ``jsd_bits(smoothed(forecast counts), smoothed(target counts))``.
    """
    return jsd_bits(smoothed(dict(counts_a), legal), smoothed(dict(counts_b), legal))


def raw_jsd(draws_a: Sequence[str], draws_b: Sequence[str], legal: Sequence[str]) -> float:
    """Smoothed raw distance in bits between two full draw lists.

    Port of the study script policy_similarity_matrix.py, raw_jsd. The result does not
    depend on draw order and is exactly symmetric in its two arguments.
    """
    return smoothed_jsd_counts(Counter(draws_a), Counter(draws_b), legal)


def spearman(xs: Sequence[float], ys: Sequence[float]) -> float:
    """Spearman rank correlation with average ranks for ties.

    Port of the study script final_results_similarity_figure.py, spearman: Pearson
    correlation of the two rank vectors (1-based, ties share their mean rank).
    """
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2 + 1
            i = j + 1
        return r

    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    mx, my = sequential_sum(rx) / n, sequential_sum(ry) / n
    cov = sequential_sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sequential_sum((a - mx) ** 2 for a in rx) ** 0.5
    vy = sequential_sum((b - my) ** 2 for b in ry) ** 0.5
    return cov / (vx * vy)
