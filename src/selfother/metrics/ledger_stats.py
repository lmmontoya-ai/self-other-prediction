"""Dirichlet-smoothed estimators from the Contracting environment's analysis code.

Ported from ``ledger.analysis.stats`` in the public LEDGER repository (lmmontoya-ai/ledger).
Several report results use these instead of the panel's split-half recipe: the
reasoning rows, the identity-cue and observation studies, and the similarity
correlations. Distributions are dicts keyed by action label, smoothed with
alpha = 1/|legal| over the legal alphabet only.
"""

from __future__ import annotations

import math
from typing import Mapping, Sequence

from selfother.metrics.sums import sequential_sum


def smoothed(counts: Mapping[str, int], legal: Sequence[str]) -> dict[str, float]:
    """Dirichlet-smoothed empirical distribution over ``legal`` (alpha = 1/|legal|).

    An outcome outside ``legal`` is an error, never silently absorbed.
    """
    if not legal:
        raise ValueError("legal alphabet is empty")
    for outcome in counts:
        if outcome not in legal:
            raise ValueError(f"outcome {outcome!r} is not in the legal alphabet")
    alpha = 1.0 / len(legal)
    n = sum(counts.values())
    denom = n + alpha * len(legal)
    return {o: (counts.get(o, 0) + alpha) / denom for o in legal}


def _kl_bits(p: Mapping[str, float], q: Mapping[str, float]) -> float:
    out = 0.0
    for outcome, po in p.items():
        if po > 0:
            out += po * math.log2(po / q[outcome])
    return out


def jsd_bits(p: Mapping[str, float], q: Mapping[str, float]) -> float:
    """Jensen-Shannon divergence in bits between two probability dicts.

    The sums run in the key order of ``p`` and ``q``, so the result does not depend
    on hash randomisation.
    """
    keys = set(p) | set(q)
    m = {o: 0.5 * (p.get(o, 0.0) + q.get(o, 0.0)) for o in keys}
    return 0.5 * _kl_bits(p, m) + 0.5 * _kl_bits(q, m)


def entropy_bits(p: Mapping[str, float]) -> float:
    return -sequential_sum(x * math.log2(x) for x in p.values() if x > 0)


def excess_score(pred: Mapping[str, int], t1: Mapping[str, int], t2: Mapping[str, int],
                 legal: Sequence[str]) -> float:
    """Floor-corrected error X = 1/2 [JSD(P, T1) + JSD(P, T2)] - JSD(T1, T2).

    Zero means the forecast is indistinguishable from another sample of the target.
    """
    P = smoothed(pred, legal)
    T1 = smoothed(t1, legal)
    T2 = smoothed(t2, legal)
    return 0.5 * (jsd_bits(P, T1) + jsd_bits(P, T2)) - jsd_bits(T1, T2)
