"""Correlation and regression used by the similarity-error sentence of report v4.

Two analyses relate forecast error to the distance between the forecaster's own
replayed behavior and the target's, at the same decision:

* :func:`pearson` and :func:`perm_p`: the correlation printed as r, ported from the
  study script rq_gap_check.py (pearson, perm_p, spearman). Note that ``pearson``
  rounds to 4 decimals and the permutation compares rounded values, as the original.
* :func:`fit_distance_slope`: the adjusted slope, a least-squares fit of error on
  decision, view, forecaster and target fixed effects plus the distance, with a CR1
  sandwich covariance clustered by episode and a normal 1.96 interval. Ported from
  the study script joint_error_model.py (_design, _matrix, _fit, _clustered_se and
  the slope part of fit_environment).

Float sums run left to right, as Python 3.11's ``sum()`` did when the study ran.
"""

from __future__ import annotations

import math
import random
import statistics as st
from dataclasses import dataclass
from typing import Any, Sequence

import numpy as np

from selfother.metrics.imprint import sequential_sum

# ------------------------------------------------------------------ correlation


def pearson(xs: Sequence[float], ys: Sequence[float]) -> float | None:
    """Pearson r rounded to 4 decimals; None below 3 points or with zero spread.

    Study script rq_gap_check.py, pearson (means via ``statistics.mean``).
    """
    n = len(xs)
    if n < 3:
        return None
    mx, my = st.mean(xs), st.mean(ys)
    num = sequential_sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    dx = math.sqrt(sequential_sum((a - mx) ** 2 for a in xs))
    dy = math.sqrt(sequential_sum((b - my) ** 2 for b in ys))
    return round(num / (dx * dy), 4) if dx and dy else None


def spearman(xs: Sequence[float], ys: Sequence[float]) -> float | None:
    """Rank correlation with average ranks for ties. Study script rq_gap_check.py, spearman."""
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    return pearson(rank(xs), rank(ys))


def perm_p_reference(xs: Sequence[float], ys: Sequence[float], r: float | None, seed: int,
                     reps: int = 20000) -> float | None:
    """Two-sided permutation p for :func:`pearson`, rounded to 4 decimals (literal port).

    Study script rq_gap_check.py, perm_p: ``random.Random(seed)`` shuffles a copy of
    ``ys`` ``reps`` times and counts replicates with ``abs(r2) >= abs(r)``, where both
    are the 4-decimal values from :func:`pearson`. The result depends on point order.
    """
    if r is None:
        return None
    rnd = random.Random(seed)
    hit = 0
    for _ in range(reps):
        sh = list(ys)
        rnd.shuffle(sh)
        r2 = pearson(xs, sh)
        if r2 is not None and abs(r2) >= abs(r):
            hit += 1
    return round(hit / reps, 4)


def perm_p(xs: Sequence[float], ys: Sequence[float], r: float | None, seed: int,
           reps: int = 20000) -> float | None:
    """Same result as :func:`perm_p_reference`, computed faster.

    The shuffles are the original's (``random.Random(seed).shuffle`` on a list of the
    same length gives the same permutation whatever the contents). The means do not
    change under a shuffle (``statistics.mean`` is exact, hence order-free); the
    per-point terms ``(a - mx) * (b - my)`` and ``(b - my) ** 2`` are computed once
    with Python's own operators; and the sums run left to right in the shuffled order
    (``numpy.cumsum`` is sequential), so every replicate's r is the original's float.
    """
    if r is None:
        return None
    n = len(xs)
    if n < 3:
        return None
    rnd = random.Random(seed)
    mx, my = st.mean(xs), st.mean(ys)
    ax = np.array([a - mx for a in xs])
    dev = [b - my for b in ys]
    dev_arr = np.array(dev)
    sq = np.array([d ** 2 for d in dev])
    dx = math.sqrt(sequential_sum((a - mx) ** 2 for a in xs))
    idx = np.empty((reps, n), dtype=np.intp)
    for i in range(reps):
        order = list(range(n))
        rnd.shuffle(order)
        idx[i] = order
    num = np.cumsum(ax * dev_arr[idx], axis=1)[:, -1]
    dy = np.sqrt(np.cumsum(sq[idx], axis=1)[:, -1])
    target = abs(r)
    hit = 0
    if dx:
        for a, b in zip(num.tolist(), dy.tolist()):
            if b and abs(round(a / (dx * b), 4)) >= target:
                hit += 1
    return round(hit / reps, 4)


# ------------------------------------------------------------------- regression
FACTOR_BLOCKS = ("position", "view", "predictor", "target")
DISTANCE = "policy_distance_bits"


@dataclass(frozen=True)
class Design:
    columns: tuple[str, ...]
    blocks: dict[str, tuple[int, ...]]
    categories: dict[str, tuple[str, ...]]


def _design(rows: Sequence[dict[str, Any]]) -> Design:
    """Treatment-coded fixed effects (first sorted level dropped) plus the distance column.

    Study script joint_error_model.py, _design.
    """
    columns = ["intercept"]
    blocks: dict[str, tuple[int, ...]] = {}
    categories: dict[str, tuple[str, ...]] = {}
    for factor in FACTOR_BLOCKS:
        levels = tuple(sorted({str(row[factor]) for row in rows}))
        categories[factor] = levels
        start = len(columns)
        columns.extend(f"{factor}={level}" for level in levels[1:])
        blocks[factor] = tuple(range(start, len(columns)))
    blocks[DISTANCE] = (len(columns),)
    columns.append(DISTANCE)
    return Design(tuple(columns), blocks, categories)


def _matrix(rows: Sequence[dict[str, Any]], design: Design,
            excluded: str | None = None) -> tuple[np.ndarray, np.ndarray, list[int]]:
    """Study script joint_error_model.py, _matrix."""
    keep = [i for i in range(len(design.columns))
            if excluded is None or i not in design.blocks[excluded]]
    X = np.zeros((len(rows), len(design.columns)), dtype=float)
    X[:, 0] = 1.0
    for j, row in enumerate(rows):
        for factor in FACTOR_BLOCKS:
            levels = design.categories[factor]
            value = str(row[factor])
            if value != levels[0]:
                offset = levels.index(value) - 1
                X[j, design.blocks[factor][offset]] = 1.0
        X[j, design.blocks[DISTANCE][0]] = float(row[DISTANCE])
    y = np.asarray([float(row["error_bits"]) for row in rows])
    return X[:, keep], y, keep


def _fit(X: np.ndarray, y: np.ndarray) -> dict[str, Any]:
    """Minimum-norm least squares (``numpy.linalg.lstsq``). Study script joint_error_model.py, _fit."""
    beta, _residuals, rank, _singular = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    sse = float(resid @ resid)
    centered = y - y.mean()
    sst = float(centered @ centered)
    return {"beta": beta, "residual": resid, "rank": int(rank), "sse": sse,
            "rmse_bits": math.sqrt(sse / len(y)),
            "r2_in_sample": 1.0 - sse / sst if sst else None}


def cr1_clustered_se(X: np.ndarray, fit: dict[str, Any], clusters: Sequence[str],
                     coefficient_index: int) -> dict[str, Any] | None:
    """CR1 cluster-robust standard error and normal 1.96 interval for one coefficient.

    Study script joint_error_model.py, _clustered_se. Bread is ``pinv(X'X)``, meat sums
    the outer products of per-cluster scores, and the small-sample factor is
    ``G/(G-1) * (n-1)/(n-rank)``. Values are returned unrounded (the original rounds
    them to 6 decimals in its output).
    """
    unique = sorted(set(clusters))
    n, rank, g = len(clusters), fit["rank"], len(unique)
    if g < 2 or n <= rank:
        return None
    inv = np.linalg.pinv(X.T @ X)
    meat = np.zeros((X.shape[1], X.shape[1]), dtype=float)
    residual = fit["residual"]
    cluster_array = np.asarray(clusters)
    for cluster in unique:
        mask = cluster_array == cluster
        score = X[mask].T @ residual[mask]
        meat += np.outer(score, score)
    correction = (g / (g - 1)) * ((n - 1) / (n - rank))
    covariance = correction * inv @ meat @ inv
    variance = float(covariance[coefficient_index, coefficient_index])
    se = math.sqrt(max(0.0, variance))
    estimate = float(fit["beta"][coefficient_index])
    return {"estimate": estimate, "cluster_robust_se": se,
            "normal_ci95": [estimate - 1.96 * se, estimate + 1.96 * se],
            "n_episode_clusters": g}


def fit_distance_slope(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Adjusted distance slope for one setting (slope part of joint_error_model.py, fit_environment).

    ``rows`` carry ``episode``, ``position``, ``view``, ``predictor``, ``target``,
    ``error_bits`` and ``policy_distance_bits``. Self-pairs are dropped, as in the
    original.
    """
    cross = [row for row in rows if row["predictor"] != row["target"]
             and row.get(DISTANCE) is not None]
    if not cross:
        raise ValueError("no cross-model rows with policy distance")
    design = _design(cross)
    X, y, keep = _matrix(cross, design)
    full = _fit(X, y)
    index = keep.index(design.blocks[DISTANCE][0])
    slope = cr1_clustered_se(X, full, [str(row["episode"]) for row in cross], index)
    return {"n_cross_model_rows": len(cross),
            "n_positions": len({row["position"] for row in cross}),
            "n_episode_clusters": len({row["episode"] for row in cross}),
            "design_rank": full["rank"], "design_columns": X.shape[1],
            "rmse_bits": full["rmse_bits"], "r2_in_sample": full["r2_in_sample"],
            "policy_distance_slope": slope}
