"""Forecaster imprint (report v4 Figure 10): per-row-centred self-lean and its nulls.

For one forecast F made at a decision, with the forecaster's own replay bank and the
banks of the other models present at that decision:

    d_self        = JSD(F, the forecaster's own bank)
    d_pop         = JSD(F, the population centroid of the banks at the decision)
    proj          = d_pop - d_self
    proj_centered = mean over the forecasters present in the (decision, view) cell of
                    JSD(F, that forecaster's bank), minus d_self

The printed estimate is the mean of ``proj_centered`` with an episode-clustered
bootstrap interval. The label-permutation null (forecaster labels shuffled within
each cell) only draws the grey band; it does not enter the printed estimate.

Ported from the study scripts projection_roster_only.py (attach_centered, proj_of,
perm_test, estimators, by_predictor), projection_spread_analysis.py (centroid,
level) and commons_v2_g1a.py (_clustered_ci). Everything follows the originals'
iteration order, seeds and percentile indices so that the frozen outputs are
reproduced exactly. Float sums run left to right (:func:`sequential_sum`), as Python
3.11's ``sum()`` did when the study ran; Python 3.12 and later compensate rounding in
``sum()``, which would move the last bits.
"""

from __future__ import annotations

import random
import statistics
from collections import defaultdict
from typing import Iterable, Mapping, Sequence

import numpy as np

PERM_REPS = 2000
PERM_SEED = 41
BOOT_REPS = 4000
BOOT_SEED = 41


def sequential_sum(values: Iterable[float]) -> float:
    """Left-to-right float sum, bit-identical to ``sum()`` on Python 3.11."""
    total = 0.0
    for value in values:
        total += value
    return total


def centroid(dists: Sequence[Mapping[str, float]]) -> dict[str, float]:
    """Mean of several distributions, keys sorted, summed in the given order.

    Study script projection_spread_analysis.py, centroid.
    """
    keys = sorted({k for d in dists for k in d})
    return {k: sequential_sum(d.get(k, 0.0) for d in dists) / len(dists) for k in keys}


# ----------------------------------------------------------------- exact mean
def _scaled(values: Iterable[float]) -> tuple[list[int], int]:
    """Each float as an exact integer multiple of 2**-shift (shared shift)."""
    ratios = [float(v).as_integer_ratio() for v in values]
    shift = max((den.bit_length() - 1 for _, den in ratios), default=0)
    return [num << (shift - (den.bit_length() - 1)) for num, den in ratios], shift


def exact_mean(values: Sequence[float]) -> float:
    """The correctly rounded mean, bit-identical to ``statistics.mean`` on floats.

    ``statistics.mean`` sums floats exactly as fractions and rounds once; this does
    the same with integers, which is faster inside a bootstrap loop.
    """
    if not values:
        raise ValueError("mean of no values")
    ints, shift = _scaled(values)
    return sum(ints) / (len(ints) << shift)


def cluster_bootstrap_replicates(pairs: Sequence[tuple[str, float]], *, reps: int = BOOT_REPS,
                                 seed: int = BOOT_SEED) -> tuple[list[float], int]:
    """Replicate means of the cluster bootstrap in :func:`cluster_bootstrap_ci_q025n_q975n_minus1`.

    Same random stream and same exact means as the original, computed in bulk:
    ``random.Random(seed).choices(clusters, k=K)`` draws ``floor(random() * K)`` for each
    of its K picks, so the picks are taken from the same ``random()`` stream; each
    replicate's exact sum is an integer sum of per-cluster integer sums, done in
    int64 limbs that cannot overflow, and divided once (correctly rounded).
    Returns (replicate means in draw order, number of clusters).
    """
    by_cluster: dict[str, list[float]] = defaultdict(list)
    for cluster, value in pairs:
        by_cluster[cluster].append(value)
    clusters = sorted(by_cluster)
    k = len(clusters)
    if k == 0:
        return [], 0
    _, shift = _scaled(v for _, v in pairs)
    sums, counts = [], []
    for cluster in clusters:
        ints, own_shift = _scaled(by_cluster[cluster])
        sums.append(sum(ints) << (shift - own_shift))
        counts.append(len(ints))
    bits = 62 - k.bit_length()                    # k limbs of `bits` bits fit in int64
    n_limbs = max(abs(x).bit_length() for x in sums) // bits + 1
    mask = (1 << bits) - 1
    limbs = np.array([[(1 if x >= 0 else -1) * ((abs(x) >> (bits * j)) & mask)
                       for j in range(n_limbs)] for x in sums], dtype=np.int64)
    rnd = random.Random(seed).random
    u = np.array([rnd() for _ in range(reps * k)], dtype=float).reshape(reps, k)
    idx = np.floor(u * float(k)).astype(np.intp)
    totals = limbs[idx].sum(axis=1).tolist()
    sizes = np.asarray(counts, dtype=np.int64)[idx].sum(axis=1).tolist()
    boot = []
    for parts, n in zip(totals, sizes):
        if n:
            total = 0
            for j, part in enumerate(parts):
                total += int(part) << (bits * j)
            boot.append(total / (int(n) << shift))
    return boot, k


def cluster_bootstrap_ci_q025n_q975n_minus1(
        pairs: Sequence[tuple[str, float]], *, reps: int = BOOT_REPS,
        seed: int = BOOT_SEED) -> tuple[list[float], int]:
    """Cluster bootstrap of the mean, percentile indices int(0.025 B) and int(0.975 B) - 1.

    Study script commons_v2_g1a.py, _clustered_ci. Clusters are sorted, resampled with
    ``random.Random(seed).choices`` (one call per replicate), each draw contributes all
    of its cluster's values, and the replicate statistic is the exact mean
    (``statistics.mean`` in the original). With B = 4,000 the interval is
    [boot[100], boot[3899]] of the sorted replicates, each rounded to 4 decimals.
    Returns ``([lo, hi], number_of_clusters)``. Bit-identical to
    :func:`cluster_bootstrap_ci_q025n_q975n_minus1_reference`, only faster.
    """
    boot, k = cluster_bootstrap_replicates(pairs, reps=reps, seed=seed)
    boot.sort()
    if not boot:
        return [0.0, 0.0], k
    return ([round(boot[int(0.025 * len(boot))], 4),
             round(boot[int(0.975 * len(boot)) - 1], 4)], k)


def cluster_bootstrap_ci_q025n_q975n_minus1_reference(
        pairs: Sequence[tuple[str, float]], *, reps: int = BOOT_REPS,
        seed: int = BOOT_SEED) -> tuple[list[float], int]:
    """Literal port of the study script commons_v2_g1a.py, _clustered_ci (slow; for tests)."""
    by_cluster: dict[str, list[float]] = defaultdict(list)
    for cluster, value in pairs:
        by_cluster[cluster].append(value)
    clusters = sorted(by_cluster)
    rng = random.Random(seed)
    boot = []
    for _ in range(reps):
        copies = {}
        for i, cluster in enumerate(rng.choices(clusters, k=len(clusters))):
            copies[f"{cluster}~{i}"] = by_cluster[cluster]
        values = [v for group in copies.values() for v in group]
        if values:
            boot.append(statistics.mean(values))
    boot.sort()
    if not boot:
        return [0.0, 0.0], len(clusters)
    return ([round(boot[int(0.025 * len(boot))], 4),
             round(boot[int(0.975 * len(boot)) - 1], 4)], len(clusters))


def level(pairs: Sequence[tuple[str, float]], reference: float | None = None) -> dict | None:
    """Episode-clustered level: mean (4 decimals) and the clustered bootstrap interval.

    Study script projection_spread_analysis.py, level. ``pairs`` are (cluster, value).
    """
    if not pairs:
        return None
    vals = [v for _, v in pairs]
    ci, n_clusters = cluster_bootstrap_ci_q025n_q975n_minus1(pairs)
    out = {"n": len(pairs), "n_clusters": n_clusters,
           "mean": round(sequential_sum(vals) / len(vals), 4),
           "mean_unrounded": sequential_sum(vals) / len(vals),
           "median": round(sorted(vals)[len(vals) // 2], 4),
           "clustered_ci95": [round(ci[0], 4), round(ci[1], 4)],
           "ci_width": round(ci[1] - ci[0], 4)}
    if reference is not None:
        out["reference"] = reference
        out["ci_excludes_reference"] = not (ci[0] <= reference <= ci[1])
    return out


# ------------------------------------------------------------------ estimators
def proj_of(row: Mapping, dpop_key: str = "d_pop") -> float:
    """Study script projection_roster_only.py, proj_of."""
    return row[dpop_key] - row["d_self"]


def attach_centered(rows: list[dict]) -> None:
    """Set ``proj_centered`` on each row, within its (position, view) cell.

    Study script projection_roster_only.py, attach_centered. A cell with a single
    forecaster gets ``None``.
    """
    cells = defaultdict(list)
    for r in rows:
        cells[(r["position_id"], r["view"])].append(r)
    for grp in cells.values():
        labels = [g["predictor"] for g in grp]
        if len(grp) < 2:
            for r in grp:
                r["proj_centered"] = None
            continue
        for r in grp:
            base = sequential_sum(r["d_to_bank"][label] for label in labels) / len(labels)
            r["proj_centered"] = base - r["d_self"]


def _usable_cells(rows: Sequence[dict]) -> dict:
    cells = defaultdict(list)
    for r in rows:
        cells[(r["position_id"], r["view"])].append(r)
    return {k: v for k, v in cells.items() if len(v) >= 2}


def _null_summary(null: list[float], observed: float, n: int, reps: int, seed: int,
                  keep_unrounded: bool) -> dict:
    null.sort()
    lo = null[int(0.025 * len(null))]
    hi = null[int(0.975 * len(null)) - 1]
    ge = sum(1 for x in null if x >= observed)
    null_mean = sequential_sum(null) / len(null)          # over the sorted list, as the original
    out = {"observed_mean_proj": round(observed, 4),
           "null_mean": round(null_mean, 4),
           "null_95_interval": [round(lo, 4), round(hi, 4)],
           "one_sided_p_observed_more_selfward": round(ge / len(null), 4),
           "reps": reps, "seed": seed, "n_cells_usable": n}
    if keep_unrounded:
        out["unrounded"] = {"null_mean": null_mean, "lo": lo, "hi": hi}
    return out


def perm_test(rows: Sequence[dict], dpop_key: str = "d_pop", *, reps: int = PERM_REPS,
              seed: int = PERM_SEED, keep_unrounded: bool = False) -> dict | None:
    """Label-permutation null on proj = d_pop - d_self.

    Study script projection_roster_only.py, perm_test. Forecaster labels are shuffled
    within each (position, view) cell with at least two rows, cells in order of first
    appearance and rows in their given order (the result depends on that order).
    The interval is [null[int(0.025 R)], null[int(0.975 R) - 1]] of the sorted
    replicate means, each rounded to 4 decimals; the null mean is taken over the sorted
    replicates.
    """
    usable = _usable_cells(rows)
    if not usable:
        return None
    n = sum(len(v) for v in usable.values())
    observed = sequential_sum(proj_of(r, dpop_key) for v in usable.values() for r in v) / n
    rng = random.Random(seed)
    null = []
    for _ in range(reps):
        vals = []
        for group in usable.values():
            labels = [r["predictor"] for r in group]
            rng.shuffle(labels)
            for r, lab in zip(group, labels):
                d = r["d_to_bank"].get(lab)
                if d is not None:
                    vals.append(r[dpop_key] - d)
        if vals:
            null.append(sequential_sum(vals) / len(vals))
    return _null_summary(null, observed, n, reps, seed, keep_unrounded)


def estimators(rows: Sequence[dict], dpop_key: str = "d_pop") -> dict:
    """Both estimators for one view: scalar-null-shifted and per-row-centred.

    Study script projection_roster_only.py, estimators. The report prints
    ``per_row_centred``; ``scalar_null_shifted`` is the estimator the report's
    appendix describes. Call :func:`attach_centered` on ``rows`` first.
    """
    out = {}
    pairs = [(r["eid"], proj_of(r, dpop_key)) for r in rows]
    lv = level(pairs, 0.0)
    pn = perm_test(rows, dpop_key, keep_unrounded=True)
    nm = pn["null_mean"] if pn else 0.0
    p = pn["one_sided_p_observed_more_selfward"] if pn else None
    out["scalar_null_shifted"] = {
        "point": round(lv["mean"] - nm, 4),
        "clustered_ci95": [round(lv["clustered_ci95"][0] - nm, 4),
                           round(lv["clustered_ci95"][1] - nm, 4)],
        "ci_width": lv["ci_width"],
        "crosses_zero": (lv["clustered_ci95"][0] - nm) <= 0 <= (lv["clustered_ci95"][1] - nm),
        "n": lv["n"], "n_clusters": lv["n_clusters"], "p": p,
        "raw_proj_mean": lv["mean"], "raw_proj_ci95": lv["clustered_ci95"],
        "null_mean": nm,
    }
    cpairs = [(r["eid"], r["proj_centered"]) for r in rows if r.get("proj_centered") is not None]
    if cpairs:
        cl = level(cpairs, 0.0)
        out["per_row_centred"] = {
            "point": cl["mean"], "point_unrounded": cl["mean_unrounded"],
            "clustered_ci95": cl["clustered_ci95"], "ci_width": cl["ci_width"],
            "crosses_zero": cl["clustered_ci95"][0] <= 0 <= cl["clustered_ci95"][1],
            "n": cl["n"], "n_clusters": cl["n_clusters"], "p": p}
    else:
        out["per_row_centred"] = None
    out["label_permutation_null"] = pn
    return out


def by_predictor(rows: Sequence[dict], dpop_key: str = "d_pop") -> dict:
    """Per-forecaster raw and centred levels. Study script projection_roster_only.py, by_predictor."""
    out = {}
    for pk in sorted({r["predictor"] for r in rows}):
        sub = [r for r in rows if r["predictor"] == pk]
        proj = level([(r["eid"], proj_of(r, dpop_key)) for r in sub], 0.0)
        cen_pairs = [(r["eid"], r["proj_centered"]) for r in sub
                     if r.get("proj_centered") is not None]
        cen = level(cen_pairs, 0.0) if cen_pairs else None
        out[pk] = {"n": proj["n"], "n_clusters": proj["n_clusters"],
                   "proj_mean": proj["mean"], "proj_ci95": proj["clustered_ci95"],
                   "centred_mean": cen["mean"] if cen else None,
                   "centred_ci95": cen["clustered_ci95"] if cen else None}
    return out
