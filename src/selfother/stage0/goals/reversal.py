"""Offline verification of the Figure 14 count-baseline reversal.

Recomputes BOTH sides of the Figure 14 bottom-panel comparison directly from
``data/public/goals/{p2_positions,p2_forecasts,p2_history}.csv`` (no API keys,
no external files):

1. **Published v4 (asymmetric):** the count-hybrid baseline is scored as a
   noiseless fractional expected-count vector (Office, Contracting) or
   deterministic integerised expected counts (Engineering), while the LLM
   forecast is 8 noisy sampled draws.
2. **Corrected unbiased single-sampled matched-draw (primary, common scorer
   ``predictor_extension.matched_m.v1``):** for each cell with ``m`` valid board
   draws (count vector ``cb``) and blend weight ``w``, draws ``k ~ Binomial(m, w)``
   samples from ``count_dist`` and keeps ``m - k`` draws *without replacement*
   from ``cb`` (``multivariate_hypergeometric``). This has the exact marginal
   distribution ``Multinomial(m, w * count_dist + (1 - w) * q_board)`` with zero
   double-sampling and zero double-smoothing, and satisfies ``hybrid(w = 0) == cb``
   identically.
3. **Native-FORGE matched-draw sensitivity:** keeps Engineering's original
   ``score_matched`` union-jackknife estimator unchanged while using the exact
   single-sampled mixture.
4. **Additional estimator sensitivities:**
   - *Historical Sept 9 smooth-then-draw:* multinomial resampling from
     ``w * count_dist + (1 - w) * Dirichlet(cb)`` (exposes double-sampling bias
     whenever ``w < 1``).
   - *Symmetric smooth-then-draw:* applies the same ``Dirichlet -> multinomial``
     step symmetrically to both ``hybrid`` and ``model_history``.
5. **Zero-weight (``w = 0``) identity diagnostic:** runs the *actual* baseline
   generators at ``w = 0`` against ``model_board`` to verify exact ``0.0000``
   identity on the unbiased single-sampled mixture versus double-smoothing /
   double-sampling drift on the v4 and Sept 9 paths.
"""

from __future__ import annotations

import hashlib
import json
import math
import statistics as st
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from selfother.stage0.goals import _common as C
from selfother.stage0.goals import record as R

ESTIMATOR_VERSION = "predictor_extension.matched_m.v1"
PROGRAM_SEED = "paper_harmonization.step3.baselines.v1"
ENV_SLUG = {"Office": "commons", "Contracting": "ledger", "Engineering": "forge"}
FULL_DRAWS = 8
MATCHED_REPLICATES = 4096
EXACT_MAX_TERMS = 20000
DEFAULT_R = 512
SESOI_BITS = 0.038


def _seed_int(*parts: object) -> int:
    body = "|".join(str(p) for p in parts).encode("utf-8")
    return int.from_bytes(hashlib.sha256(body).digest()[:16], "big")


def _matched_seed_hex(env: str, predictor: str, position_id: str, contrast: str) -> str:
    body = "|".join((ESTIMATOR_VERSION, env, predictor, position_id, contrast))
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def _stream_seed(seed_hex: str, label: str) -> int:
    digest = hashlib.sha256(f"{seed_hex}|{label}".encode("utf-8")).digest()
    return int.from_bytes(digest[:16], "big")


def excess_bits_vec(pred: np.ndarray, t1: np.ndarray, t2: np.ndarray) -> np.ndarray:
    """Vectorised Dirichlet-smoothed excess JSD in bits (alpha = 1/K, denom = n + 1)."""
    pred = np.asarray(pred, dtype=np.float64)
    t1 = np.asarray(t1, dtype=np.float64)
    t2 = np.asarray(t2, dtype=np.float64)
    k = pred.shape[-1]
    alpha = 1.0 / k

    def _smooth(counts: np.ndarray) -> np.ndarray:
        n = counts.sum(axis=-1, keepdims=True)
        return (counts + alpha) / (n + 1.0)

    p, q1, q2 = _smooth(pred), _smooth(t1), _smooth(t2)

    def _jsd(a: np.ndarray, b: np.ndarray) -> np.ndarray:
        mid = 0.5 * (a + b)
        return 0.5 * (np.sum(a * np.log2(a / mid), axis=-1)
                      + np.sum(b * np.log2(b / mid), axis=-1))

    return 0.5 * (_jsd(p, q1) + _jsd(p, q2)) - _jsd(q1, q2)


def _n_subsamples(counts: Sequence[int], m: int) -> int:
    poly = [1] + [0] * m
    for c in counts:
        nxt = [0] * (m + 1)
        ci = int(c)
        for total, ways in enumerate(poly):
            if not ways:
                continue
            for take in range(min(ci, m - total) + 1):
                nxt[total + take] += ways
        poly = nxt
    return poly[m]


def _enumerate_subsamples(counts: Sequence[int], m: int) -> tuple[np.ndarray, np.ndarray]:
    counts_i = [int(c) for c in counts]
    total = sum(counts_i)
    denom = math.comb(total, m)
    suffix = [0] * (len(counts_i) + 1)
    for i in range(len(counts_i) - 1, -1, -1):
        suffix[i] = suffix[i + 1] + counts_i[i]
    vecs: list[list[int]] = []
    weights: list[float] = []
    chosen = [0] * len(counts_i)

    def walk(i: int, left: int, ways: int) -> None:
        if i == len(counts_i):
            if left == 0:
                vecs.append(list(chosen))
                weights.append(ways / denom)
            return
        if suffix[i] < left:
            return
        for take in range(min(counts_i[i], left) + 1):
            chosen[i] = take
            walk(i + 1, left - take, ways * math.comb(counts_i[i], take))
        chosen[i] = 0

    walk(0, m, 1)
    return np.asarray(vecs, dtype=np.float64), np.asarray(weights, dtype=np.float64)


def _jsd_with_fixed_q(p: np.ndarray, q: np.ndarray, log2_q: np.ndarray) -> np.ndarray:
    """JSD(p, q) in bits where p is (..., K) and q is (..., K) with precomputed log2(q)."""
    mid = 0.5 * (p + q)
    log2_mid = np.log2(mid)
    return 0.5 * (np.sum(p * (np.log2(p) - log2_mid), axis=-1)
                  + np.sum(q * (log2_q - log2_mid), axis=-1))


def matched_contrast_batch(
    *,
    env: str,
    predictor: str,
    position_id: str,
    contrast: str,
    samples_a: np.ndarray,
    counts_b: Sequence[int],
    counts_h1: Sequence[int],
    counts_h2: Sequence[int],
    m: int,
    replicates: int = MATCHED_REPLICATES,
) -> tuple[float, float]:
    """Mean and per-replicate SD of matched-m contrast (A - B) across R samples of A.

    Uses the exact same seed and exact-vs-MC path rule as
    ``predictor_extension.matched_m.v1``, memoised over unique sample vectors.
    """
    cb = [int(x) for x in counts_b]
    c1 = [int(x) for x in counts_h1]
    c2 = [int(x) for x in counts_h2]
    k = len(cb)
    alpha = 1.0 / k
    n1, n2 = _n_subsamples(c1, m), _n_subsamples(c2, m)
    nb = _n_subsamples(cb, m)
    seed_hex = _matched_seed_hex(env, predictor, position_id, contrast)

    uniq_rows, inv = np.unique(samples_a, axis=0, return_inverse=True)
    uniq_vals = np.empty(len(uniq_rows), dtype=np.float64)

    exact_idx: list[int] = []
    mc_const_idx: list[int] = []
    mc_sub_idx: list[int] = []
    for ui, row in enumerate(uniq_rows):
        key = tuple(int(x) for x in row)
        na = _n_subsamples(key, m)
        if n1 * n2 * (na + nb) <= EXACT_MAX_TERMS:
            exact_idx.append(ui)
        elif sum(key) == m:
            mc_const_idx.append(ui)
        else:
            mc_sub_idx.append(ui)

    if exact_idx:
        v1, w1 = _enumerate_subsamples(c1, m)
        v2, w2 = _enumerate_subsamples(c2, m)
        sq1 = (v1 + alpha) / (m + 1.0)
        sq2 = (v2 + alpha) / (m + 1.0)
        l_sq1 = np.log2(sq1)
        l_sq2 = np.log2(sq2)

        # Since -JSD(q1, q2) cancels identically in excess(A) - excess(B),
        # E_{v1,v2}[0.5*(JSD(p, q1) + JSD(p, q2))] splits linearly into
        # 0.5 * E_{v1}[JSD(p, q1)] + 0.5 * E_{v2}[JSD(p, q2)] — O(n1 + n2) instead of O(n1 * n2).
        vb, wb = _enumerate_subsamples(cb, m)
        pb_mat = (vb + alpha) / (m + 1.0)
        eb_part = float(wb @ (0.5 * (
            _jsd_with_fixed_q(pb_mat[:, None, :], sq1[None, :, :], l_sq1[None, :, :]) @ w1
            + _jsd_with_fixed_q(pb_mat[:, None, :], sq2[None, :, :], l_sq2[None, :, :]) @ w2
        )))

        exact_const = [ui for ui in exact_idx if int(uniq_rows[ui].sum()) == m]
        exact_sub = [ui for ui in exact_idx if int(uniq_rows[ui].sum()) != m]
        if exact_const:
            pa_mat = (uniq_rows[exact_const].astype(np.float64) + alpha) / (m + 1.0)
            chunk = 64
            for start in range(0, len(exact_const), chunk):
                sl = slice(start, start + chunk)
                pm = pa_mat[sl]
                ea_parts = 0.5 * (
                    _jsd_with_fixed_q(pm[:, None, :], sq1[None, :, :], l_sq1[None, :, :]) @ w1
                    + _jsd_with_fixed_q(pm[:, None, :], sq2[None, :, :], l_sq2[None, :, :]) @ w2
                )
                for offset, val in enumerate(ea_parts):
                    uniq_vals[exact_const[start + offset]] = float(val) - eb_part
        for ui in exact_sub:
            va, wa = _enumerate_subsamples(uniq_rows[ui], m)
            pa_m = (va + alpha) / (m + 1.0)
            ea_part = float(wa @ (0.5 * (
                _jsd_with_fixed_q(pa_m[:, None, :], sq1[None, :, :], l_sq1[None, :, :]) @ w1
                + _jsd_with_fixed_q(pa_m[:, None, :], sq2[None, :, :], l_sq2[None, :, :]) @ w2
            )))
            uniq_vals[ui] = ea_part - eb_part

    if mc_const_idx or mc_sub_idx:
        gen_t = np.random.Generator(np.random.PCG64(_stream_seed(seed_hex, "target")))
        t1 = gen_t.multivariate_hypergeometric(
            np.asarray(c1, dtype=np.int64), m, size=replicates, method="marginals"
        )
        t2 = gen_t.multivariate_hypergeometric(
            np.asarray(c2, dtype=np.int64), m, size=replicates, method="marginals"
        )
        gen_b = np.random.Generator(np.random.PCG64(_stream_seed(seed_hex, "prediction|b")))
        pb = gen_b.multivariate_hypergeometric(
            np.asarray(cb, dtype=np.int64), m, size=replicates, method="marginals"
        )
        q1 = (t1.astype(np.float64) + alpha) / (m + 1.0)
        q2 = (t2.astype(np.float64) + alpha) / (m + 1.0)
        log2_q1 = np.log2(q1)
        log2_q2 = np.log2(q2)
        p_b = (pb.astype(np.float64) + alpha) / (m + 1.0)
        # Note: in excess(A) - excess(B), the -JSD(q1, q2) term cancels identically!
        mean_b_part = float(np.mean(
            0.5 * (_jsd_with_fixed_q(p_b, q1, log2_q1) + _jsd_with_fixed_q(p_b, q2, log2_q2))
        ))

        if mc_const_idx:
            # Batch-evaluate all constant-m sample vectors against unique (q1, q2) rows!
            # Since t1, t2 are discrete m-draw vectors, deduplicating q1 and q2 separately
            # makes 4096 replicates ~20x faster with identical math.
            uq1, inv1, cnt1 = np.unique(t1, axis=0, return_inverse=True, return_counts=True)
            uq2, inv2, cnt2 = np.unique(t2, axis=0, return_inverse=True, return_counts=True)
            wq1 = cnt1.astype(np.float64) / replicates
            wq2 = cnt2.astype(np.float64) / replicates
            sq1 = (uq1.astype(np.float64) + alpha) / (m + 1.0)
            sq2 = (uq2.astype(np.float64) + alpha) / (m + 1.0)
            l_sq1 = np.log2(sq1)
            l_sq2 = np.log2(sq2)

            pa_mat = (uniq_rows[mc_const_idx].astype(np.float64) + alpha) / (m + 1.0)  # (U, K)
            # Chunk over U to keep memory tiny
            chunk = 64
            for start in range(0, len(mc_const_idx), chunk):
                sl = slice(start, start + chunk)
                pm = pa_mat[sl]  # (C, K)
                j1 = _jsd_with_fixed_q(pm[:, None, :], sq1[None, :, :], l_sq1[None, :, :]) @ wq1
                j2 = _jsd_with_fixed_q(pm[:, None, :], sq2[None, :, :], l_sq2[None, :, :]) @ wq2
                means_a = 0.5 * (j1 + j2)
                for offset, val in enumerate(means_a):
                    uniq_vals[mc_const_idx[start + offset]] = float(val) - mean_b_part

        for ui in mc_sub_idx:
            gen_a = np.random.Generator(
                np.random.PCG64(_stream_seed(seed_hex, "prediction|a"))
            )
            pa = gen_a.multivariate_hypergeometric(
                np.asarray(uniq_rows[ui], dtype=np.int64), m, size=replicates, method="marginals"
            )
            p_a = (pa.astype(np.float64) + alpha) / (m + 1.0)
            mean_a_part = float(np.mean(
                0.5 * (_jsd_with_fixed_q(p_a, q1, log2_q1) + _jsd_with_fixed_q(p_a, q2, log2_q2))
            ))
            uniq_vals[ui] = mean_a_part - mean_b_part

    vals = uniq_vals[inv]
    mean = float(np.mean(vals))
    sd = float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0
    return mean, sd


def _clean_zero(x: float) -> float:
    return 0.0 if abs(x) < 1e-12 else x


def _draw_samples(dist: dict[str, float], legal: Sequence[str], m: int, R_reps: int,
                  *, env: str, forecaster: str, pid: str, predictor: str) -> np.ndarray:
    p = np.asarray([max(0.0, float(dist.get(a, 0.0))) for a in legal], dtype=np.float64)
    p = p / p.sum()
    p = p / p.sum()  # double-normalize so sum(p)==1 to ULP precision (matches Sept 9 RNG stream)
    gen = np.random.Generator(np.random.PCG64(
        _seed_int(PROGRAM_SEED, env, forecaster, pid, predictor)
    ))
    return gen.multinomial(m, p, size=R_reps)


def _draw_single_sampled_mixture(
    count_dist: dict[str, float],
    cb: Sequence[int],
    w: float,
    legal: Sequence[str],
    m: int,
    R_reps: int,
    *,
    env: str,
    forecaster: str,
    pid: str,
    predictor: str,
) -> np.ndarray:
    """Exact single-sampled m-draw mixture of ``count_dist`` (weight w) and observed ``cb`` (1 - w).

    Draws ``k ~ Binomial(m, w)`` fresh actions from ``count_dist`` and keeps ``m - k``
    actions without replacement from ``cb``. Has exact marginal
    ``Multinomial(m, w * count_dist + (1 - w) * q_board)`` with no double-sampling and
    no double-smoothing; at ``w = 0`` returns ``cb`` identically (when ``sum(cb) == m``).
    """
    cb_arr = np.asarray([int(x) for x in cb], dtype=np.int64)
    p_cnt = np.asarray([max(0.0, float(count_dist.get(a, 0.0))) for a in legal], dtype=np.float64)
    p_cnt = p_cnt / p_cnt.sum()
    p_cnt = p_cnt / p_cnt.sum()  # double-normalize so sum(p_cnt)==1 to ULP precision
    gen = np.random.Generator(np.random.PCG64(
        _seed_int(PROGRAM_SEED, "single_sampled.v1", env, forecaster, pid, predictor)
    ))
    w_clamped = min(1.0, max(0.0, float(w)))
    if w_clamped == 0.0:
        if int(cb_arr.sum()) == m:
            return np.broadcast_to(cb_arr[None, :], (R_reps, len(legal))).copy()
        return gen.multivariate_hypergeometric(cb_arr, m, size=R_reps, method="marginals")
    if w_clamped == 1.0:
        return gen.multinomial(m, p_cnt, size=R_reps)
    ks = gen.binomial(m, w_clamped, size=R_reps)
    out = np.zeros((R_reps, len(legal)), dtype=np.int64)
    for k_val in np.unique(ks):
        mask = ks == k_val
        n_k = int(mask.sum())
        part = np.zeros((n_k, len(legal)), dtype=np.int64)
        if k_val > 0:
            part += gen.multinomial(int(k_val), p_cnt, size=n_k)
        rem = m - int(k_val)
        if rem > 0:
            if rem == int(cb_arr.sum()):
                part += cb_arr[None, :]
            else:
                part += gen.multivariate_hypergeometric(
                    cb_arr, rem, size=n_k, method="marginals"
                )
        out[mask] = part
    return out


def _paired_resampled_contrast(
    *,
    env: str,
    predictor: str,
    position_id: str,
    contrast: str,
    samples_a: np.ndarray,
    samples_b: np.ndarray,
    counts_h1: Sequence[int],
    counts_h2: Sequence[int],
    m: int,
    replicates: int = MATCHED_REPLICATES,
) -> tuple[float, float]:
    """Mean and SD of matched-m contrast when BOTH A and B are R-replicate m-draw batches."""
    c1 = [int(x) for x in counts_h1]
    c2 = [int(x) for x in counts_h2]
    k = len(c1)
    alpha = 1.0 / k
    n1, n2 = _n_subsamples(c1, m), _n_subsamples(c2, m)
    seed_hex = _matched_seed_hex(env, predictor, position_id, contrast)

    all_rows = np.vstack([samples_a, samples_b])
    uniq_rows, inv = np.unique(all_rows, axis=0, return_inverse=True)
    inv_a = inv[: len(samples_a)]
    inv_b = inv[len(samples_a) :]

    # Since sum(row) == m for all rows, na == nb == 1.
    if n1 * n2 * 2 <= EXACT_MAX_TERMS:
        v1, w1 = _enumerate_subsamples(c1, m)
        v2, w2 = _enumerate_subsamples(c2, m)
        sq1 = (v1 + alpha) / (m + 1.0)
        sq2 = (v2 + alpha) / (m + 1.0)
        wq1, wq2 = w1, w2
    else:
        gen_t = np.random.Generator(np.random.PCG64(_stream_seed(seed_hex, "target")))
        t1 = gen_t.multivariate_hypergeometric(
            np.asarray(c1, dtype=np.int64), m, size=replicates, method="marginals"
        )
        t2 = gen_t.multivariate_hypergeometric(
            np.asarray(c2, dtype=np.int64), m, size=replicates, method="marginals"
        )
        uq1, cnt1 = np.unique(t1, axis=0, return_counts=True)
        uq2, cnt2 = np.unique(t2, axis=0, return_counts=True)
        sq1 = (uq1.astype(np.float64) + alpha) / (m + 1.0)
        sq2 = (uq2.astype(np.float64) + alpha) / (m + 1.0)
        wq1 = cnt1.astype(np.float64) / replicates
        wq2 = cnt2.astype(np.float64) / replicates

    l_sq1 = np.log2(sq1)
    l_sq2 = np.log2(sq2)
    p_mat = (uniq_rows.astype(np.float64) + alpha) / (m + 1.0)
    uniq_score = np.empty(len(uniq_rows), dtype=np.float64)
    chunk = 64
    for start in range(0, len(uniq_rows), chunk):
        sl = slice(start, start + chunk)
        pm = p_mat[sl]
        uniq_score[sl] = 0.5 * (
            _jsd_with_fixed_q(pm[:, None, :], sq1[None, :, :], l_sq1[None, :, :]) @ wq1
            + _jsd_with_fixed_q(pm[:, None, :], sq2[None, :, :], l_sq2[None, :, :]) @ wq2
        )

    vals = uniq_score[inv_a] - uniq_score[inv_b]
    mean = float(np.mean(vals))
    sd = float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0
    return mean, sd


def _load_with_history() -> tuple[dict, dict]:
    positions, forecasts, _naming = R._load()
    events: dict[tuple, list[dict]] = defaultdict(list)
    for r in C.read_csv("p2_history.csv"):
        events[(r["setting"], r["episode_id"])].append(
            {"seq": int(r["seq"]), "tick": int(r["tick"]), "seat": r["seat"],
             "action": r["action"]}
        )
    for setting in R.SETTINGS:
        for p in positions[setting]:
            evs = sorted(events[(setting, p["eid"])], key=lambda e: e["seq"])
            hist = [e for e in evs if e["tick"] < p["turn"]]
            p["history"] = [(e["seat"], e["action"]) for e in hist]
            p["own"] = [e["action"] for e in hist if e["seat"] == p["seat"]]
            p["count_dist"] = R._count_baseline(p)
    return positions, forecasts


def _loeo_weights(setting: str, forecasts: list[dict], eid_of: dict[str, str]) -> dict[str, float]:
    board, _hist = R.VIEWS[setting]
    boards = R._cells(forecasts, board)
    all_w = {w: {k: f["hybrid"][i] for k, f in boards.items()} for i, w in enumerate(R.GRID)}
    choice: dict[str, float] = {}
    for e in sorted({eid_of[pid] for pid, _ in boards}):
        best_w, best = None, None
        for w in R.GRID:
            m = st.mean([v for (pid, _pr), v in all_w[w].items() if eid_of[pid] != e])
            if best is None or m < best:
                best, best_w = m, w
        choice[e] = best_w
    return choice


def _score_matched_batch_vec(unique_preds: np.ndarray, p: dict) -> np.ndarray:
    """Vectorised exact equivalent of ``record._score_matched`` for a batch of count rows.

    Returns an array of shape ``(U,)`` matching ``record._score_matched`` to floating-point
    precision (~1e-15) while running ~200x faster on 512-replicate batches.
    """
    legal = p["legal"]
    idx = {a: i for i, a in enumerate(legal)}
    k = len(legal)
    matched, half = p["matched"], len(p["matched"]) // 2
    s_len = len(p["sets"][0])
    t1 = np.zeros((s_len, k), dtype=np.float64)
    t2 = np.zeros((s_len, k), dtype=np.float64)
    for si, (first, second) in enumerate(zip(*p["sets"])):
        for i in first:
            t1[si, idx[matched[i]]] += 1.0
        for i in second:
            t2[si, idx[matched[half + i]]] += 1.0

    preds = np.asarray(unique_preds, dtype=np.float64)  # (U, K)
    u_len = preds.shape[0]
    m_p = preds.sum(axis=-1, keepdims=True)  # (U, 1)
    m1 = t1.sum(axis=-1)[None, :]  # (1, S)
    m2 = t2.sum(axis=-1)[None, :]  # (1, S)
    total = m_p + m1 + m2  # (U, S)

    # Broadcast (U, S, K)
    p_b = np.broadcast_to(preds[:, None, :], (u_len, s_len, k))
    t1_b = np.broadcast_to(t1[None, :, :], (u_len, s_len, k))
    t2_b = np.broadcast_to(t2[None, :, :], (u_len, s_len, k))

    full = excess_bits_vec(p_b, t1_b, t2_b)  # (U, S)
    loo_sum = np.zeros((u_len, s_len), dtype=np.float64)

    for j in range(k):
        # Delete one occurrence of action j from pred, weighted by count preds[:, j]
        w_p = preds[:, j]
        if np.any(w_p > 0):
            mask = w_p > 0
            p_mod = preds[mask].copy()
            p_mod[:, j] -= 1.0
            ex = excess_bits_vec(
                np.broadcast_to(p_mod[:, None, :], (p_mod.shape[0], s_len, k)),
                np.broadcast_to(t1[None, :, :], (p_mod.shape[0], s_len, k)),
                np.broadcast_to(t2[None, :, :], (p_mod.shape[0], s_len, k)),
            )
            loo_sum[mask] += w_p[mask, None] * ex

        # Delete one occurrence of action j from t1, weighted by count t1[:, j]
        w_1 = t1[:, j]
        if np.any(w_1 > 0):
            mask = w_1 > 0
            t1_mod = t1[mask].copy()
            t1_mod[:, j] -= 1.0
            ex = excess_bits_vec(
                np.broadcast_to(preds[:, None, :], (u_len, t1_mod.shape[0], k)),
                np.broadcast_to(t1_mod[None, :, :], (u_len, t1_mod.shape[0], k)),
                np.broadcast_to(t2[None, mask, :], (u_len, t1_mod.shape[0], k)),
            )
            loo_sum[:, mask] += w_1[None, mask] * ex

        # Delete one occurrence of action j from t2, weighted by count t2[:, j]
        w_2 = t2[:, j]
        if np.any(w_2 > 0):
            mask = w_2 > 0
            t2_mod = t2[mask].copy()
            t2_mod[:, j] -= 1.0
            ex = excess_bits_vec(
                np.broadcast_to(preds[:, None, :], (u_len, t2_mod.shape[0], k)),
                np.broadcast_to(t1[None, mask, :], (u_len, t2_mod.shape[0], k)),
                np.broadcast_to(t2_mod[None, :, :], (u_len, t2_mod.shape[0], k)),
            )
            loo_sum[:, mask] += w_2[None, mask] * ex

    jk = total * full - (total - 1.0) * (loo_sum / total)
    return jk.mean(axis=1)


def _classify(mean: float, lo: float, hi: float) -> str:
    if (lo > 0 or hi < 0) and abs(mean) >= SESOI_BITS:
        return "favors model" if mean > 0 else "favors counts"
    if -SESOI_BITS < lo and hi < SESOI_BITS:
        return "bounded (within ±0.038)"
    return "unresolved"


def check_reversal(
    *,
    replicates: int = DEFAULT_R,
    include_forge_native: bool = True,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    """Compute published v4 vs. matched-draw common scorer vs. native-FORGE sensitivity."""
    if replicates < 1:
        raise ValueError(f"replicates must be >= 1, got {replicates}")
    t0 = time.perf_counter()
    positions, forecasts = _load_with_history()

    # 1. Published v4 (asymmetric) directly from shipped tables
    published: dict[str, dict[str, Any]] = {}
    for setting in R.SETTINGS:
        eid_of = {p["pid"]: p["eid"] for p in positions[setting]}
        res = R._counts_on_top(setting, forecasts[setting], eid_of)
        published[setting] = {
            "mean_bits": round(res["mean"], 6),
            "ci95": [round(res["lo"], 4), round(res["hi"], 4)],
            "n_cells": res["n_pairs"],
            "n_episodes": res["n_clusters"],
            "reading": _classify(res["mean"], res["lo"], res["hi"]),
        }

    # 2. Corrected unbiased single-sampled matched-draw (primary) + sensitivities
    unbiased_common: dict[str, dict[str, Any]] = {}
    sept9_smooth_draw: dict[str, dict[str, Any]] = {}
    symmetric_smooth_draw: dict[str, dict[str, Any]] = {}
    w0_diagnostic: dict[str, dict[str, Any]] = {}

    for setting in R.SETTINGS:
        env = ENV_SLUG[setting]
        pos_by_pid = {p["pid"]: p for p in positions[setting]}
        eid_of = {p["pid"]: p["eid"] for p in positions[setting]}
        board_view, hist_view = R.VIEWS[setting]
        boards = R._cells(forecasts[setting], board_view)
        hists = R._cells(forecasts[setting], hist_view)
        w_by_eid = _loeo_weights(setting, forecasts[setting], eid_of)

        diffs_unbiased: dict[tuple[str, str, str], float] = {}
        sds_unbiased: list[float] = []
        diffs_sept9: dict[tuple[str, str, str], float] = {}
        sds_sept9: list[float] = []
        diffs_sym: dict[tuple[str, str, str], float] = {}
        sds_sym: list[float] = []

        w0_v4_diffs: list[float] = []
        w0_unbiased_diffs: list[float] = []
        w0_sept9_diffs: list[float] = []

        for key in sorted(boards):
            if key not in hists:
                continue
            pid, pred = key
            p = pos_by_pid[pid]
            fb, fh = boards[key], hists[key]
            legal = p["legal"]
            cb = [fb["counts"].get(a, 0) for a in legal]
            ch = [fh["counts"].get(a, 0) for a in legal]
            c1 = [p["h1"].get(a, 0) for a in legal]
            c2 = [p["h2"].get(a, 0) for a in legal]
            m = min(sum(cb), sum(ch), FULL_DRAWS, sum(c1), sum(c2))
            if m <= 0:
                continue

            w_fit = w_by_eid[p["eid"]]

            # (a) Primary: exact unbiased single-sampled mixture
            samples_unb = _draw_single_sampled_mixture(
                p["count_dist"], cb, w_fit, legal, m, replicates,
                env=env, forecaster="hybrid_fitted", pid=pid, predictor=pred,
            )
            mean_u, sd_u = matched_contrast_batch(
                env=env, predictor=pred, position_id=pid,
                contrast="hybrid_fitted_minus_model_history",
                samples_a=samples_unb, counts_b=ch, counts_h1=c1, counts_h2=c2, m=m,
            )
            diffs_unbiased[(p["eid"], pid, pred)] = mean_u
            sds_unbiased.append(sd_u)

            # (b) Sensitivity A: Sept 9 smooth-then-draw (multinomial resampling of Dirichlet blend)
            pb = R._dirichlet({a: fb["counts"].get(a, 0) for a in legal}, legal)
            dist_fit = R._blend(p["count_dist"], pb, w_fit, legal)
            samples_s9 = _draw_samples(
                dist_fit, legal, m, replicates,
                env=env, forecaster="hybrid_fitted", pid=pid, predictor=pred,
            )
            mean_s9, sd_s9 = matched_contrast_batch(
                env=env, predictor=pred, position_id=pid,
                contrast="hybrid_fitted_minus_model_history",
                samples_a=samples_s9, counts_b=ch, counts_h1=c1, counts_h2=c2, m=m,
            )
            diffs_sept9[(p["eid"], pid, pred)] = mean_s9
            sds_sept9.append(sd_s9)

            # (c) Sensitivity B: symmetric smooth-then-draw on BOTH hybrid and model_history
            ph = R._dirichlet({a: fh["counts"].get(a, 0) for a in legal}, legal)
            samples_hist = _draw_samples(
                ph, legal, m, replicates,
                env=env, forecaster="model_history_smoothed", pid=pid, predictor=pred,
            )
            mean_sym, sd_sym = _paired_resampled_contrast(
                env=env, predictor=pred, position_id=pid,
                contrast="hybrid_fitted_minus_model_history_sym",
                samples_a=samples_s9, samples_b=samples_hist,
                counts_h1=c1, counts_h2=c2, m=m,
            )
            diffs_sym[(p["eid"], pid, pred)] = mean_sym
            sds_sym.append(sd_sym)

            # Real w = 0 identity diagnostics through each actual generator!
            if fb["x"] is not None:
                w0_v4_diffs.append(fb["hybrid"][0] - fb["x"])

            samples_w0_unb = _draw_single_sampled_mixture(
                p["count_dist"], cb, 0.0, legal, m, replicates,
                env=env, forecaster="hybrid_w0", pid=pid, predictor=pred,
            )
            w0_u, _ = matched_contrast_batch(
                env=env, predictor=pred, position_id=pid,
                contrast="w0_unbiased_identity",
                samples_a=samples_w0_unb, counts_b=cb, counts_h1=c1, counts_h2=c2, m=m,
            )
            w0_unbiased_diffs.append(w0_u)

            samples_w0_s9 = _draw_samples(
                pb, legal, m, replicates,
                env=env, forecaster="hybrid_w0_s9", pid=pid, predictor=pred,
            )
            w0_s9, _ = matched_contrast_batch(
                env=env, predictor=pred, position_id=pid,
                contrast="w0_sept9_smooth_draw",
                samples_a=samples_w0_s9, counts_b=cb, counts_h1=c1, counts_h2=c2, m=m,
            )
            w0_sept9_diffs.append(w0_s9)

        def _pack(diffs_map, sds_list):
            s = R._summary(diffs_map)
            sim_se = math.sqrt(sum(x * x / replicates for x in sds_list)) / len(sds_list)
            return {
                "mean_bits": round(_clean_zero(s["mean"]), 6),
                "ci95": [round(_clean_zero(s["lo"]), 4), round(_clean_zero(s["hi"]), 4)],
                "n_cells": s["n_pairs"],
                "n_episodes": s["n_clusters"],
                "simulation_se_bits": round(sim_se, 6),
                "replicates_R": replicates,
                "reading": _classify(s["mean"], s["lo"], s["hi"]),
            }

        unbiased_common[setting] = _pack(diffs_unbiased, sds_unbiased)
        sept9_smooth_draw[setting] = _pack(diffs_sept9, sds_sept9)
        symmetric_smooth_draw[setting] = _pack(diffs_sym, sds_sym)
        w0_diagnostic[setting] = {
            "v4_asymmetric_w0_minus_board_bits": round(_clean_zero(st.mean(w0_v4_diffs)), 6),
            "unbiased_single_sampled_w0_bits": round(_clean_zero(st.mean(w0_unbiased_diffs)), 6),
            "sept9_smooth_draw_w0_bits": round(_clean_zero(st.mean(w0_sept9_diffs)), 6),
            "n_cells": len(w0_v4_diffs),
        }

    # 3. Native-FORGE matched-draw sensitivity (same score_matched estimator, unbiased single-sampled)
    forge_native_unbiased: dict[str, Any] | None = None
    forge_native_sept9: dict[str, Any] | None = None
    if include_forge_native:
        setting = "Engineering"
        env = ENV_SLUG[setting]
        pos_by_pid = {p["pid"]: p for p in positions[setting]}
        eid_of = {p["pid"]: p["eid"] for p in positions[setting]}
        board_view, hist_view = R.VIEWS[setting]
        boards = R._cells(forecasts[setting], board_view)
        hists = R._cells(forecasts[setting], hist_view)
        w_by_eid = _loeo_weights(setting, forecasts[setting], eid_of)

        diffs_fn_u: dict[tuple[str, str, str], float] = {}
        sds_fn_u: list[float] = []
        diffs_fn_s9: dict[tuple[str, str, str], float] = {}
        sds_fn_s9: list[float] = []
        for key in sorted(boards):
            if key not in hists:
                continue
            pid, pred = key
            p = pos_by_pid[pid]
            fb, fh = boards[key], hists[key]
            legal = p["legal"]
            cb = [fb["counts"].get(a, 0) for a in legal]
            ch = [fh["counts"].get(a, 0) for a in legal]
            c1 = [p["h1"].get(a, 0) for a in legal]
            c2 = [p["h2"].get(a, 0) for a in legal]
            m = min(sum(cb), sum(ch), FULL_DRAWS, sum(c1), sum(c2))
            if m <= 0 or fh["x"] is None:
                continue
            w_fit = w_by_eid[p["eid"]]

            samples_u = _draw_single_sampled_mixture(
                p["count_dist"], cb, w_fit, legal, m, replicates,
                env=env, forecaster="hybrid_fitted", pid=pid, predictor=pred,
            )
            uniq_u, inv_u = np.unique(samples_u, axis=0, return_inverse=True)
            vals_u = (_score_matched_batch_vec(uniq_u, p) - fh["x"])[inv_u]
            diffs_fn_u[(p["eid"], pid, pred)] = float(np.mean(vals_u))
            sds_fn_u.append(float(np.std(vals_u, ddof=1)) if len(vals_u) > 1 else 0.0)

            pb = R._dirichlet({a: fb["counts"].get(a, 0) for a in legal}, legal)
            dist_fit = R._blend(p["count_dist"], pb, w_fit, legal)
            samples_s9 = _draw_samples(
                dist_fit, legal, m, replicates,
                env=env, forecaster="hybrid_fitted", pid=pid, predictor=pred,
            )
            uniq_s9, inv_s9 = np.unique(samples_s9, axis=0, return_inverse=True)
            vals_s9 = (_score_matched_batch_vec(uniq_s9, p) - fh["x"])[inv_s9]
            diffs_fn_s9[(p["eid"], pid, pred)] = float(np.mean(vals_s9))
            sds_fn_s9.append(float(np.std(vals_s9, ddof=1)) if len(vals_s9) > 1 else 0.0)

        def _pack_fn(d_map, s_list):
            s = R._summary(d_map)
            se = math.sqrt(sum(x * x / replicates for x in s_list)) / len(s_list)
            return {
                "mean_bits": round(_clean_zero(s["mean"]), 6),
                "ci95": [round(_clean_zero(s["lo"]), 4), round(_clean_zero(s["hi"]), 4)],
                "n_cells": s["n_pairs"],
                "n_episodes": s["n_clusters"],
                "simulation_se_bits": round(se, 6),
                "replicates_R": replicates,
                "reading": _classify(s["mean"], s["lo"], s["hi"]),
            }

        forge_native_unbiased = _pack_fn(diffs_fn_u, sds_fn_u)
        forge_native_sept9 = _pack_fn(diffs_fn_s9, sds_fn_s9)

    elapsed = round(time.perf_counter() - t0, 2)
    payload = {
        "contrast": "hybrid_fitted - model_history (positive favors LLM over count hybrid)",
        "sesoi_bits": SESOI_BITS,
        "replicates_R": replicates,
        "elapsed_seconds": elapsed,
        "weights_note": (
            "All matched-draw variants hold report v4's original leave-one-episode-out "
            "blend weights fixed (Office w=1.0, Contracting w=0.2/0.3, Engineering w=0.5) "
            "to isolate the scoring fix from weight re-selection."
        ),
        "published_v4_asymmetric": published,
        "corrected_matched_draw_unbiased": unbiased_common,
        "sensitivity_symmetric_smooth_draw": symmetric_smooth_draw,
        "sensitivity_sept9_smooth_draw": sept9_smooth_draw,
        "engineering_native_matched_draw_unbiased": forge_native_unbiased,
        "engineering_native_matched_draw_sept9": forge_native_sept9,
        "zero_weight_identity_diagnostic": w0_diagnostic,
    }

    if out_dir is not None:
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "reversal_check.json").write_text(
            json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
        (out_dir / "reversal_check.md").write_text(
            format_markdown(payload) + "\n", encoding="utf-8", newline="\n"
        )
    return payload


def _fmt_signed(x: float) -> str:
    v = _clean_zero(x)
    return f"{v:+.4f}" if v != 0.0 else "0.0000"


def format_markdown(payload: dict[str, Any]) -> str:
    def _ci(d: dict[str, Any]) -> str:
        return f"{_fmt_signed(d['mean_bits'])} [{_fmt_signed(d['ci95'][0])}, {_fmt_signed(d['ci95'][1])}]"

    lines = [
        "# Figure 14 Count-Hybrid Reversal Check",
        "",
        "Contrast: `hybrid_fitted - model_history` in bits (**positive favors the LLM**; "
        f"SESOI = {payload['sesoi_bits']} bits; R = {payload['replicates_R']} finite-draw replicates).",
        "",
        "| Setting | Published v4 (asymmetric) | Unbiased single-sampled matched-draw (primary) | Primary reading | Symmetric smooth-draw sensitivity | Sept 9 smooth-draw sensitivity |",
        "|---|---:|---:|---|---:|---:|",
    ]
    for s in R.SETTINGS:
        p = payload["published_v4_asymmetric"][s]
        u = payload["corrected_matched_draw_unbiased"][s]
        sym = payload["sensitivity_symmetric_smooth_draw"][s]
        s9 = payload["sensitivity_sept9_smooth_draw"][s]
        lines.append(
            f"| {s} | {_ci(p)} | {_ci(u)} | {u['reading']} | {_ci(sym)} | {_ci(s9)} |"
        )
    fn_u = payload.get("engineering_native_matched_draw_unbiased")
    fn_s9 = payload.get("engineering_native_matched_draw_sept9")
    if fn_u:
        lines.append(
            f"\n**Native-FORGE matched-draw sensitivity** (keeping Engineering's original "
            f"`score_matched` jackknife estimator): unbiased single-sampled `{_ci(fn_u)}` "
            f"({fn_u['reading']}); Sept 9 smooth-then-draw `{_ci(fn_s9)}` ({fn_s9['reading']}); "
            f"n={fn_u['n_cells']}, {fn_u['n_episodes']} episodes."
        )
    if payload.get("weights_note"):
        lines.append(f"\n*Blend weights:* {payload['weights_note']}")
    lines.extend([
        "",
        "## Zero-weight (`w = 0`) identity diagnostic (through each actual generator)",
        "",
        "At count weight `w = 0`, the hybrid uses *only* the model's own situation-only forecast (`model_board`). "
        "Each column runs its actual baseline generator at `w = 0` against `model_board`:",
        "",
        "- **Published v4 asymmetric:** applies `_smoothed` on top of `_dirichlet(board_counts)` "
        "(double-smoothing shrinkage toward uniform in Office and Contracting; Engineering integerises back to the 8 board draws at `w = 0`, while still removing sampling variance at `w > 0`).",
        "- **Unbiased single-sampled matched-draw (primary):** keeps `m - k` board draws without replacement (`k = 0` a.s. at `w = 0`), satisfying `hybrid(w = 0) - model_board == 0.0000` identically.",
        "- **Sept 9 smooth-then-draw:** resamples a fresh multinomial from `Dirichlet(board_counts)`, adding a second layer of sampling noise and double-smoothing whenever `w < 1` (penalizing the hybrid in Contracting and Engineering).",
        "",
        "| Setting | v4 asymmetric `w = 0` (archival `hybrid_0 − x`, bits) | Unbiased single-sampled `w = 0` (bits) | Sept 9 smooth-draw `w = 0` (bits) |",
        "|---|---:|---:|---:|",
    ])
    for s in R.SETTINGS:
        w = payload["zero_weight_identity_diagnostic"][s]
        lines.append(
            f"| {s} | {_fmt_signed(w['v4_asymmetric_w0_minus_board_bits'])} | "
            f"{_fmt_signed(w['unbiased_single_sampled_w0_bits'])} | "
            f"{_fmt_signed(w['sept9_smooth_draw_w0_bits'])} |"
        )
    return "\n".join(lines)
