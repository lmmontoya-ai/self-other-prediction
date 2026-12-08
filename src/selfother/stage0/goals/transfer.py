"""Office evidence beyond counts: the forecast ladder, the belief test, and transfer (Figure 15).

Ported from the private study code:

- ``scripts/phase3_ladder_analysis.py::stage_s2`` and ``stage_s4`` (the phase-3 Office
  ladder and the belief test);
- ``scripts/unified_count_baseline_extension.py::later_office_ladder`` and
  ``s5_transfer`` (the situation-plus-counts mixture);
- ``scripts/phase3_s5_analysis.py::run_analysis`` (transfer to a held-out scenario);
- ``scripts/phase3_s5_transfer_geometry.py::run_analysis`` (distances to references);
- ``scripts/phase3_s5_position_diagnostic.py::main`` (decisions where counts were wrong);
- ``src/self_other_prediction/predictor_extension.py`` (the matched-m estimator) and
  ``ledger.analysis.stats`` (``smoothed``, ``jsd_bits``), copied term for term.

The default path reads per-cell scores from ``p3_ladder_scores.csv``,
``s5_cell_scores.csv`` and ``p3_s4_positions.csv``. ``from_draws=True`` recomputes those
scores from the shipped action counts with the matched-m estimator (same SHA-256 seeds,
same PCG64 streams) and checks them against the shipped scores before aggregating.
"""

from __future__ import annotations

import hashlib
import math
import statistics as st
from collections import Counter
from pathlib import Path

from selfother.metrics.sums import sequential_sum
from selfother.stage0.goals._common import (COLORS, INK, NEUTRAL, clustered_ci_mean,
                                            fmt_ci, forest_figure, item, read_csv,
                                            write_table)

# Public lane ids in roster order. The order matters only where the original iterates the
# roster; ``sorted`` over these ids gives the same order as over the study's full keys.
MODELS = {
    "gpt56_luna_high": "GPT-5.6 Luna",
    "sonnet5_adaptive_r2": "Claude Sonnet 5",
    "grok45": "Grok 4.5",
    "gemini37_flash": "Gemini 3.7 Flash",
    "glm53": "GLM-5.3",
}
SEED_LANE_PREFIX = "openrouter_"  # the study's lane keys carried this routing prefix; it is part of the hashed seed strings
PREDICTORS = tuple(MODELS)
ENV = "commons"
SESOI = 0.038
VIEWS = ("board", "tally", "shuffled", "ordered")
GRID = tuple(i / 10 for i in range(11))
CONDITIONS = ("true_objective", "wrong_objective", "neutral", "board_only")
FIG15_ORDER = ("wrong_objective", "board_only", "neutral", "true_objective", "transported_count")
S5_CONTRASTS = (  # (registered label, comparison arm, score column)
    ("X_true_demo - X_transported_count", "transported_count", "d_true_minus_count"),
    ("X_true_demo - X_board_only", "board_only", "d_true_minus_board"),
    ("X_true_demo - X_wrong_objective", "wrong_objective", "d_true_minus_wrong"),
    ("X_true_demo - X_neutral", "neutral", "d_true_minus_neutral"),
)

# ------------------------------------------------- matched-m estimator (port)
# predictor_extension.py, ESTIMATOR_VERSION "predictor_extension.matched_m.v1".

ESTIMATOR_VERSION = "predictor_extension.matched_m.v1"
REPLICATES = 4096
FULL_DRAWS = 8
EXACT_MAX_TERMS = 20000


def _np():
    import numpy

    return numpy


def _seed_hex(predictor: str, position_id: str, contrast: str) -> str:
    """SHA-256 of the study's seed string; lanes get back their full study key."""
    key = SEED_LANE_PREFIX + predictor if predictor in MODELS else predictor
    body = "|".join((ESTIMATOR_VERSION, ENV, key, position_id, contrast))
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def _stream_seed(seed_hex: str, label: str) -> int:
    digest = hashlib.sha256(f"{seed_hex}|{label}".encode("utf-8")).digest()
    return int.from_bytes(digest[:16], "big")


def _excess_bits(pred, t1, t2):
    """X in bits for batteries of count vectors (rows), Dirichlet alpha 1/K, n + 1."""
    np = _np()
    pred = np.asarray(pred, dtype=np.float64)
    t1 = np.asarray(t1, dtype=np.float64)
    t2 = np.asarray(t2, dtype=np.float64)
    alpha = 1.0 / pred.shape[-1]

    def smooth(counts):
        n = counts.sum(axis=-1, keepdims=True)
        return (counts + alpha) / (n + 1.0)

    p, q1, q2 = smooth(pred), smooth(t1), smooth(t2)

    def jsd(a, b):
        mid = 0.5 * (a + b)
        return 0.5 * (np.sum(a * np.log2(a / mid), axis=-1)
                      + np.sum(b * np.log2(b / mid), axis=-1))

    return 0.5 * (jsd(p, q1) + jsd(p, q2)) - jsd(q1, q2)


def _n_subsamples(counts, m: int) -> int:
    poly = [1] + [0] * m
    for c in counts:
        nxt = [0] * (m + 1)
        for total, ways in enumerate(poly):
            if not ways:
                continue
            for take in range(min(int(c), m - total) + 1):
                nxt[total + take] += ways
        poly = nxt
    return poly[m]


def _enumerate_subsamples(counts, m: int) -> list:
    counts = [int(c) for c in counts]
    denom = math.comb(sum(counts), m)
    suffix = [0] * (len(counts) + 1)
    for i in range(len(counts) - 1, -1, -1):
        suffix[i] = suffix[i + 1] + counts[i]
    out: list = []
    chosen = [0] * len(counts)

    def walk(i: int, left: int, ways: int) -> None:
        if i == len(counts):
            if left == 0:
                out.append((list(chosen), ways / denom))
            return
        if suffix[i] < left:
            return
        for take in range(min(counts[i], left) + 1):
            chosen[i] = take
            walk(i + 1, left - take, ways * math.comb(counts[i], take))
        chosen[i] = 0

    walk(0, m, 1)
    return out


def _exact_expectation(cp, c1, c2, m: int) -> float:
    np = _np()
    e1, e2, ep = (_enumerate_subsamples(c, m) for c in (c1, c2, cp))
    n1, n2, npp = len(e1), len(e2), len(ep)
    v1 = np.asarray([v for v, _w in e1], dtype=np.float64)
    v2 = np.asarray([v for v, _w in e2], dtype=np.float64)
    vp = np.asarray([v for v, _w in ep], dtype=np.float64)
    w1 = np.asarray([w for _v, w in e1], dtype=np.float64)
    w2 = np.asarray([w for _v, w in e2], dtype=np.float64)
    wp = np.asarray([w for _v, w in ep], dtype=np.float64)
    t1 = np.repeat(v1, n2 * npp, axis=0)
    t2 = np.tile(np.repeat(v2, npp, axis=0), (n1, 1))
    pred = np.tile(vp, (n1 * n2, 1))
    weights = (np.repeat(w1, n2 * npp) * np.tile(np.repeat(w2, npp), n1)
               * np.tile(wp, n1 * n2))
    return float(weights @ _excess_bits(pred, t1, t2))


def _hypergeometric(gen, colors, m: int):
    np = _np()
    return gen.multivariate_hypergeometric(np.asarray(colors, dtype=np.int64), m,
                                           size=REPLICATES, method="marginals")


def matched_level(predictor: str, position_id: str, contrast: str, draws, h1, h2
                  ) -> float | None:
    """``predictor_extension.matched_level``: X at m = min(n, 8), exact when cheap."""
    np = _np()
    m = min(sum(draws), FULL_DRAWS, sum(h1), sum(h2))
    if m == 0:
        return None
    terms = _n_subsamples(h1, m) * _n_subsamples(h2, m) * _n_subsamples(draws, m)
    if terms <= EXACT_MAX_TERMS:
        return _exact_expectation(draws, h1, h2, m)
    seed = _seed_hex(predictor, position_id, contrast)
    gen_t = np.random.Generator(np.random.PCG64(_stream_seed(seed, "target")))
    t1, t2 = _hypergeometric(gen_t, h1, m), _hypergeometric(gen_t, h2, m)
    gen_p = np.random.Generator(np.random.PCG64(_stream_seed(seed, "prediction|a")))
    return float(_excess_bits(_hypergeometric(gen_p, draws, m), t1, t2).mean())


def matched_contrast(predictor: str, position_id: str, contrast: str, draws_a, draws_b,
                     h1, h2) -> float | None:
    """``predictor_extension.matched_contrast``: paired X_a - X_b at matched m."""
    np = _np()
    m = min(sum(draws_a), sum(draws_b), FULL_DRAWS, sum(h1), sum(h2))
    if m == 0:
        return None
    n1, n2 = _n_subsamples(h1, m), _n_subsamples(h2, m)
    terms = n1 * n2 * (_n_subsamples(draws_a, m) + _n_subsamples(draws_b, m))
    if terms <= EXACT_MAX_TERMS:
        return float(_exact_expectation(draws_a, h1, h2, m)
                     - _exact_expectation(draws_b, h1, h2, m))
    seed = _seed_hex(predictor, position_id, contrast)
    gen_t = np.random.Generator(np.random.PCG64(_stream_seed(seed, "target")))
    t1, t2 = _hypergeometric(gen_t, h1, m), _hypergeometric(gen_t, h2, m)
    pa = _hypergeometric(np.random.Generator(np.random.PCG64(
        _stream_seed(seed, "prediction|a"))), draws_a, m)
    pb = _hypergeometric(np.random.Generator(np.random.PCG64(
        _stream_seed(seed, "prediction|b"))), draws_b, m)
    return float((_excess_bits(pa, t1, t2) - _excess_bits(pb, t1, t2)).mean())


# ------------------------------------------- distributions (ledger.analysis.stats)


def smoothed(counts, legal: list[str]) -> list[float]:
    """``ledger.analysis.stats.smoothed`` on a count vector in alphabet order."""
    alpha = 1.0 / len(legal)
    denom = sum(counts) + alpha * len(legal)
    return [(c + alpha) / denom for c in counts]


def jsd_bits(p: list[float], q: list[float]) -> float:
    """``ledger.analysis.stats.jsd_bits``; both vectors share one alphabet order."""
    mid = [0.5 * (a + b) for a, b in zip(p, q)]

    def kl(x):
        out = 0.0
        for xo, mo in zip(x, mid):
            if xo > 0:
                out += xo * math.log2(xo / mo)
        return out

    return 0.5 * kl(p) + 0.5 * kl(q)


def _dirichlet(counts, legal) -> list[float]:
    """``a2_baselines.dirichlet`` with alpha = 1/|A|."""
    a = 1.0 / len(legal)
    tot = sum(counts) + a * len(legal)
    return [(c + a) / tot for c in counts]


def mix_counts(count_vec, board_vec, legal, weight: float) -> list[int]:
    """``unified_count_baseline_extension.mix_draws``: blend, then largest remainder to 8."""
    cp, bp = _dirichlet(count_vec, legal), _dirichlet(board_vec, legal)
    mixed = [weight * c + (1 - weight) * b for c, b in zip(cp, bp)]
    n = FULL_DRAWS
    total = sequential_sum(max(0.0, float(x)) for x in mixed)
    exact = [n * max(0.0, float(x)) / total for x in mixed]
    base = [int(x) for x in exact]
    left = n - sum(base)
    for i in sorted(range(len(legal)), key=lambda i: (-(exact[i] - base[i]), i))[:left]:
        base[i] += 1
    return base


# --------------------------------------------------------------- summaries


def _sign_p(neg: int, pos: int) -> float:
    n = neg + pos
    if n == 0:
        return 1.0
    return min(1.0, sum(math.comb(n, k) for k in range(min(neg, pos) + 1)) / 2 ** (n - 1))


def _summary(pairs: list[tuple[str, float]], *, exact_mean: bool) -> dict:
    """Mean and the frozen 4000/41 cluster bootstrap (``commons_v2_g1a._clustered_ci``).

    ``exact_mean`` selects ``statistics.mean`` (ladder and mixture scripts) or
    ``sum / len`` (the S5, geometry and diagnostic scripts); both round to 6 places.
    """
    values = [v for _c, v in pairs]
    mean = st.mean(values) if exact_mean else sum(values) / len(values)
    ci, n_clusters = clustered_ci_mean(pairs)
    return {"n": len(values), "clusters": n_clusters, "raw": mean, "mean": round(mean, 6),
            "lo": ci[0], "hi": ci[1]}


# -------------------------------------------------------------- data access


def _vec(text: str) -> list[int]:
    return [int(x) for x in text.split()]


def _num(text: str) -> float | None:
    return None if text == "" else float(text)


def _check(name: str, shipped: dict, recomputed: dict) -> None:
    """``from_draws`` recomputes every shipped score; any disagreement stops the run."""
    for key, value in recomputed.items():
        old = shipped.get(key)
        same = (old is None and value is None) or (
            old is not None and value is not None and abs(old - value) <= 1e-12)
        if not same:
            raise RuntimeError(f"{name}: recomputed score {key} = {value!r} "
                               f"differs from the shipped {old!r}")


def _load_ladder(from_draws: bool) -> tuple[dict, dict]:
    positions = {r["position_id"]: r for r in read_csv("p3_ladder_positions.csv")}
    scores: dict[tuple, float | None] = {}
    rows = read_csv("p3_ladder_scores.csv")
    for r in rows:
        key = (r["position_id"], r["predictor"])
        for col, val in r.items():
            if col not in ("position_id", "episode_id", "predictor"):
                scores[key + (col,)] = _num(val)
    if not from_draws:
        return positions, scores

    cells: dict[tuple[str, str, str], list[int]] = {}
    for r in read_csv("p3_ladder_cells.csv"):
        cells[(r["position_id"], r["view"], r["predictor"])] = _vec(r["counts"])
    new: dict[tuple, float | None] = {}
    pids = {(p, pr) for (p, _v, pr) in cells}
    for pid, pred in sorted(pids):
        pos = positions[pid]
        h1, h2 = _vec(pos["target_h1"]), _vec(pos["target_h2"])
        for view in VIEWS:
            new[(pid, pred, f"x_{view}")] = matched_level(pred, pid, view,
                                                          cells[(pid, view, pred)], h1, h2)
        for a, b in (("tally", "ordered"), ("shuffled", "tally")):
            new[(pid, pred, f"d_{a}_minus_{b}")] = matched_contrast(
                pred, pid, f"{a}_minus_{b}", cells[(pid, a, pred)], cells[(pid, b, pred)], h1, h2)
    # Situation plus counts: weight chosen leaving out the whole episode
    # (unified_count_baseline_extension.later_office_ladder).
    mixed: dict[tuple, list[int]] = {}
    for weight in GRID:
        for pid, pred in sorted(pids):
            pos = positions[pid]
            legal = pos["legal"].split("|")
            draws = mix_counts(_vec(pos["own_counts"]), cells[(pid, "board", pred)], legal, weight)
            mixed[(pid, pred, weight)] = draws
            new[(pid, pred, f"x_mix_w{weight:.1f}")] = matched_level(
                pred, pid, f"unified_count:ladder_fit_w{weight:.1f}", draws,
                _vec(pos["target_h1"]), _vec(pos["target_h2"]))
    choice = _loeo_weights(positions, sorted(pids), new)
    for pid, pred in sorted(pids):
        pos = positions[pid]
        weight = choice[pos["episode_id"]]
        new[(pid, pred, "w_selected")] = weight
        new[(pid, pred, "d_mix_minus_ordered")] = matched_contrast(
            pred, pid, "ladder_hybrid_minus_ordered", mixed[(pid, pred, weight)],
            cells[(pid, "ordered", pred)], _vec(pos["target_h1"]), _vec(pos["target_h2"]))
    _check("p3_ladder_scores.csv", scores, new)
    return positions, new


def _loeo_weights(positions: dict, keys: list[tuple[str, str]], scores: dict) -> dict:
    """Per episode, the grid weight with the lowest mean X over all other episodes."""
    choice = {}
    for eid in sorted({positions[pid]["episode_id"] for pid, _ in keys}):
        candidates = []
        for weight in GRID:
            values = [scores[(pid, pred, f"x_mix_w{weight:.1f}")] for pid, pred in keys
                      if positions[pid]["episode_id"] != eid
                      and scores[(pid, pred, f"x_mix_w{weight:.1f}")] is not None]
            candidates.append((st.mean(values), weight))
        choice[eid] = min(candidates)[1]
    return choice


def _load_s4(from_draws: bool) -> list[dict]:
    positions = read_csv("p3_s4_positions.csv")
    if not from_draws:
        return [{**p, "value_delta": float(p["value_delta"]),
                 "action_change_bits": float(p["action_change_bits"])} for p in positions]
    actions: dict[str, list[dict]] = {}
    for r in read_csv("p3_s4_actions.csv"):
        actions.setdefault(r["position_id"], []).append(r)
    out = []
    for p in positions:
        rows = actions[p["position_id"]]
        legal = p["legal"].split("|")
        if [r["action"] for r in rows] != legal:
            raise RuntimeError(f"{p['position_id']}: action rows do not follow the alphabet")
        batch = {k: [int(r[k]) for r in rows]
                 for k in ("true_b1", "true_b2", "wrong_b1", "wrong_b2")}
        if not all(sum(v) for v in batch.values()):
            continue  # a zero-valid arm-batch leaves the paired contrast undefined
        pooled, floors = {}, {}
        for arm in ("true", "wrong"):
            b1, b2 = batch[f"{arm}_b1"], batch[f"{arm}_b2"]
            pooled[arm] = smoothed([x + y for x, y in zip(b1, b2)], legal)
            floors[arm] = jsd_bits(smoothed(b1, legal), smoothed(b2, legal))
        floor = 0.5 * (floors["true"] + floors["wrong"])
        excess = jsd_bits(pooled["true"], pooled["wrong"]) - floor
        value = {r["action"]: float(r["value_true"]) for r in rows}
        vals = {arm: [value[r["action"]] for r in rows
                      for _ in range(int(r[f"{arm}_b1"]) + int(r[f"{arm}_b2"]))]
                for arm in ("true", "wrong")}
        delta = st.mean(vals["true"]) - st.mean(vals["wrong"])
        _check("p3_s4_positions.csv",
               {"value_delta": float(p["value_delta"]),
                "action_change_bits": float(p["action_change_bits"])},
               {"value_delta": delta, "action_change_bits": excess})
        out.append({**p, "value_delta": delta, "action_change_bits": excess})
    return out


def _load_s5(from_draws: bool) -> tuple[list[dict], dict, dict, dict, dict]:
    positions = read_csv("s5_positions.csv")  # frozen order; the centroid sums follow it
    halves = {(r["position_id"], int(r["half"])): _vec(r["counts"])
              for r in read_csv("s5_target_draws.csv")}
    forecasts = {(r["position_id"], r["condition"], r["predictor"]): _vec(r["counts"])
                 for r in read_csv("s5_forecast_draws.csv")}
    kept: dict[str, list[int]] = {}
    for r in read_csv("s5_transported_count.csv"):
        vec = _vec(r["counts"])
        old = kept.get(r["position_id"])
        kept[r["position_id"]] = vec if old is None else [a + b for a, b in zip(old, vec)]
    scores: dict[tuple, float | None] = {}
    for r in read_csv("s5_cell_scores.csv"):
        for col, val in r.items():
            if col not in ("position_id", "episode_id", "predictor"):
                scores[(r["position_id"], r["predictor"], col)] = _num(val)
    if not from_draws:
        return positions, halves, forecasts, kept, scores

    grid = _mixture_weight()
    new: dict[tuple, float | None] = {}
    for pos in sorted(positions, key=lambda p: p["position_id"]):
        pid = pos["position_id"]
        h1, h2 = halves[(pid, 1)], halves[(pid, 2)]
        legal = pos["legal"].split("|")
        x_count = matched_level("transported_count", pid, "s5_level:transported_count",
                                kept[pid], h1, h2)
        for key in PREDICTORS:
            new[(pid, key, "x_transported_count")] = x_count
            for cond in CONDITIONS:
                new[(pid, key, f"x_{cond}")] = matched_level(
                    key, pid, f"s5_level:{cond}", forecasts[(pid, cond, key)], h1, h2)
            true = forecasts[(pid, "true_objective", key)]
            for label, arm, col in S5_CONTRASTS:
                other = kept[pid] if arm == "transported_count" else forecasts[(pid, arm, key)]
                new[(pid, key, col)] = matched_contrast(key, pid, label, true, other, h1, h2)
            mixed = mix_counts(kept[pid], forecasts[(pid, "board_only", key)], legal, grid)
            new[(pid, key, "d_true_minus_mix")] = matched_contrast(
                key, pid, "s5_true_examples_minus_hybrid", true, mixed, h1, h2)
    _check("s5_cell_scores.csv", scores, new)
    return positions, halves, forecasts, kept, new


def _mixture_weight() -> float:
    """The source-only weight: lowest grid mean, ties to the lower weight."""
    rows = read_csv("s5_mixture_weight_grid.csv")
    return min((float(r["mean_excess_bits"]), float(r["w"])) for r in rows)[1]


# ----------------------------------------------------------------- claims


def _counts_retained(out_dir: Path, from_draws: bool) -> tuple[dict, list[str]]:
    positions, scores = _load_ladder(from_draws)
    keys = sorted({(pid, pred) for (pid, pred, _c) in scores})
    eid = {pid: positions[pid]["episode_id"] for pid in positions}

    def pooled(col: str, pred: str | None = None) -> dict:
        pairs = [(eid[pid], scores[(pid, p, col)]) for pid, p in keys
                 if (pred is None or p == pred) and scores[(pid, p, col)] is not None]
        return _summary(pairs, exact_mean=True)

    choice = _loeo_weights(positions, keys, scores)
    for pid, pred in keys:
        if scores[(pid, pred, "w_selected")] != choice[eid[pid]]:
            raise RuntimeError(f"{pid}|{pred}: shipped weight is not the leave-one-out choice")
    tm, sm, mo = (pooled(c) for c in ("d_tally_minus_ordered", "d_shuffled_minus_tally",
                                      "d_mix_minus_ordered"))
    rows = [
        {"estimate": "counts minus ordered record", "contrast": "tally_minus_ordered",
         "scope": "pooled", **tm, "printed": "+0.012 [-0.009, 0.032]"},
        {"estimate": "scrambled record minus counts", "contrast": "shuffled_minus_tally",
         "scope": "pooled", **sm, "printed": "+0.030 [0.013, 0.049]"},
        {"estimate": "situation plus counts minus ordered record",
         "contrast": "board_plus_counts_minus_ordered", "scope": "pooled", **mo,
         "printed": "-0.038 [-0.086, 0.012]"},
    ]
    per_model = {pred: pooled("d_tally_minus_ordered", pred) for pred in PREDICTORS}
    for pred in PREDICTORS:
        rows.append({"estimate": "counts minus ordered record", "contrast": "tally_minus_ordered",
                     "scope": MODELS[pred], **per_model[pred], "printed": ""})
    for view in VIEWS:
        rows.append({"estimate": f"forecast error, {view} view", "contrast": f"level:{view}",
                     "scope": "pooled", **pooled(f"x_{view}"), "printed": ""})
    weights = Counter(choice.values())
    notes = [f"Matched-m estimator, 4,096 replicates where not exact; 95% intervals from "
             f"4,000 bootstrap resamples of episodes (seed 41). Positive means the first "
             f"evidence had higher error. Leave-one-episode-out mixture weights: "
             + ", ".join(f"w = {w:.1f} in {n} episodes" for w, n in sorted(weights.items()))
             + ".", "Source: report v4, Finding box 'Counts retained the gain'."]
    outs = write_table(out_dir, "counts_retained", rows,
                       ["estimate", "contrast", "scope", "n", "clusters", "raw", "mean", "lo",
                        "hi", "printed"], title="Counts retained the gain (Office ladder)",
                       notes=notes)
    fig_rows = [{"label": "Counts minus ordered", "value": tm["mean"], "lo": tm["lo"],
                 "hi": tm["hi"], "color": COLORS["Office"]},
                {"label": "Scrambled minus counts", "value": sm["mean"], "lo": sm["lo"],
                 "hi": sm["hi"], "color": COLORS["Office"]},
                {"label": "Situation + counts minus ordered", "value": mo["mean"],
                 "lo": mo["lo"], "hi": mo["hi"], "color": COLORS["Office"]}]
    for pred in PREDICTORS:
        s = per_model[pred]
        fig_rows.append({"label": MODELS[pred], "value": s["mean"],
                         "lo": s["lo"], "hi": s["hi"], "color": NEUTRAL})
    import matplotlib

    with matplotlib.rc_context({"xtick.labelsize": 7}):  # narrow axis: keep ticks apart
        outs += forest_figure(
            out_dir, "counts_retained", fig_rows,
            title="Office ladder: counts against ordered and scrambled records",
            xlabel="Difference in corrected forecast error, bits "
                   "(negative: first evidence more accurate)",
            refs=[(-SESOI, "-0.038"), (SESOI, "+0.038")],
            note="Blue: pooled over the five forecasters (60 decisions, 27 episodes). Gray: "
                 "counts minus ordered for each forecaster. Dashed: the registered minimum "
                 "effect.")
    values = {}
    for name, s in (("tally_minus_ordered", tm), ("shuffled_minus_tally", sm),
                    ("board_counts_minus_ordered", mo)):
        values.update({name: s["mean"], f"{name}_lo": s["lo"], f"{name}_hi": s["hi"]})
    values["pairs"] = tm["n"]
    values["episodes"] = tm["clusters"]
    for w, n in weights.items():
        values[f"mixture_episodes_w{w:.1f}"] = n
    return values, outs


def _belief_test(out_dir: Path, from_draws: bool) -> tuple[dict, list[str]]:
    rows = _load_s4(from_draws)
    value = _summary([(r["episode_id"], r["value_delta"]) for r in rows], exact_mean=True)
    action = _summary([(r["episode_id"], r["action_change_bits"]) for r in rows], exact_mean=True)
    pos = sum(1 for r in rows if r["value_delta"] > 0)
    neg = sum(1 for r in rows if r["value_delta"] < 0)
    table = [
        {"estimate": "utility, correct minus swapped partner goals", "units": "utility",
         **value, "positive": pos, "negative": neg, "ties": len(rows) - pos - neg,
         "sign_p": round(_sign_p(neg, pos), 5), "printed": "0.102 [0.038, 0.165] at 40"},
        {"estimate": "action change beyond replicate floor", "units": "bits", **action,
         "printed": ""},
    ]
    outs = write_table(out_dir, "belief_test", table,
                       ["estimate", "units", "n", "clusters", "raw", "mean", "lo", "hi",
                        "positive", "negative", "ties", "sign_p", "printed"],
                       title="Did a correct belief help an agent act? (Office)",
                       notes=["40 flip-certified decisions (bank 60, certified 49, selected 40); "
                              "utility is the two-turn lookahead value under the true goals, "
                              "other seats holding WAIT. 95% intervals: 4,000 episode "
                              "resamples, seed 41."])
    outs += forest_figure(out_dir, "belief_test",
                          [{"label": "Office, 40 decisions", "value": value["mean"],
                            "lo": value["lo"], "hi": value["hi"], "color": COLORS["Office"]}],
                          title="Correct partner-goal belief minus swapped belief",
                          xlabel="Difference in utility of the chosen action",
                          note=f"Sign test: {pos} better, {neg} worse, "
                               f"{len(rows) - pos - neg} ties.")
    values = {"office_value_delta": value["mean"], "office_value_delta_lo": value["lo"],
              "office_value_delta_hi": value["hi"], "office_decisions": value["n"],
              "office_episodes": value["clusters"], "office_action_change": action["mean"],
              "office_action_change_lo": action["lo"], "office_action_change_hi": action["hi"],
              "office_better": pos, "office_worse": neg}
    return values, outs


def _geometry(positions, halves, forecasts, kept) -> dict:
    """``phase3_s5_transfer_geometry``: raw JSD from each forecast to three references."""
    legal = {p["position_id"]: p["legal"].split("|") for p in positions}
    eid = {p["position_id"]: p["episode_id"] for p in positions}
    target = {pid: [a + b for a, b in zip(halves[(pid, 1)], halves[(pid, 2)])] for pid in legal}
    target_dist = {pid: smoothed(target[pid], legal[pid]) for pid in legal}
    centroid = {}
    for p in positions:  # frozen order, as the original iterates it
        pid, alphabet = p["position_id"], legal[p["position_id"]]
        refs = []
        for q in positions:
            other = q["position_id"]
            if eid[other] == eid[pid]:
                continue
            pooled = dict(zip(legal[other], target[other]))
            refs.append(smoothed([pooled.get(a, 0) for a in alphabet], alphabet))
        centroid[pid] = [sum(r[i] for r in refs) / len(refs) for i in range(len(alphabet))]
    count_dist = {pid: smoothed(kept[pid], legal[pid]) for pid in legal}
    rows = []
    for pid in sorted(legal):
        for key in PREDICTORS:
            counts = forecasts[(pid, "true_objective", key)]
            if not sum(counts):
                continue
            f = smoothed(counts, legal[pid])
            to_target = jsd_bits(f, target_dist[pid])
            rows.append((eid[pid], to_target - jsd_bits(f, centroid[pid]),
                         to_target - jsd_bits(f, count_dist[pid])))
    pop = _summary([(e, a) for e, a, _b in rows], exact_mean=False)
    cnt = _summary([(e, b) for e, _a, b in rows], exact_mean=False)
    return {"population": pop, "counts": cnt}


def _transfer(out_dir: Path, from_draws: bool) -> tuple[dict, list[str]]:
    positions, halves, forecasts, kept, scores = _load_s5(from_draws)
    eid = {p["position_id"]: p["episode_id"] for p in positions}
    pids = sorted(eid)

    def level(col: str) -> dict:
        # the original sums levels in sorted (position, predictor) order
        pairs = [(eid[pid], scores[(pid, k, col)]) for pid in pids for k in sorted(PREDICTORS)
                 if scores[(pid, k, col)] is not None]
        return _summary(pairs, exact_mean=False)

    def contrast(col: str, *, exact_mean: bool = False) -> dict:
        pairs = [(eid[pid], scores[(pid, k, col)]) for pid in pids for k in PREDICTORS
                 if scores[(pid, k, col)] is not None]
        return _summary(pairs, exact_mean=exact_mean)

    levels = {cond: level(f"x_{cond}") for cond in CONDITIONS}
    x_count = {pid: scores[(pid, PREDICTORS[0], "x_transported_count")] for pid in pids}
    levels["transported_count"] = _summary([(eid[pid], x_count[pid]) for pid in pids
                                            if x_count[pid] is not None], exact_mean=False)
    contrasts = {label: contrast(col) for label, _arm, col in S5_CONTRASTS}
    geometry = _geometry(positions, halves, forecasts, kept)
    weight = _mixture_weight()
    mixture = contrast("d_true_minus_mix", exact_mean=True)
    # Diagnostic: positions where the transported count itself missed by >= 0.038 bits.
    strata = {}
    for name, keep in (("count_wrong", lambda x: x >= SESOI),
                       ("count_adequate", lambda x: x < SESOI)):
        sub = [(pid, k) for pid in pids for k in PREDICTORS
               if keep(x_count[pid]) and scores[(pid, k, "d_true_minus_count")] is not None]
        strata[name] = _summary([(eid[pid], scores[(pid, k, "d_true_minus_count")])
                                 for pid, k in sub], exact_mean=False)
        strata[name]["positions"] = len({pid for pid, _k in sub})

    names = {"wrong_objective": "Examples from a different goal",
             "board_only": "The current situation only", "neutral": "Neutral examples",
             "true_objective": "Examples of the real goal",
             "transported_count": "Just counts from those examples"}
    fig_rows = []
    for cond in FIG15_ORDER:
        s = levels[cond]
        color = (COLORS["Office"] if cond == "true_objective"
                 else INK if cond == "transported_count" else NEUTRAL)
        fig_rows.append({"label": names[cond], "value": s["mean"], "lo": s["lo"], "hi": s["hi"],
                         "color": color})
    outs = forest_figure(out_dir, "fig15_transfer", fig_rows,
                         title="Figure 15. Real-goal examples beat weaker evidence, but not "
                               "counts from the same examples",
                         xlabel="Corrected forecast error, bits (lower is more accurate)",
                         sign=False,
                         legend=[("Model forecast, real-goal examples", COLORS["Office"]),
                                 ("Weaker comparisons", NEUTRAL),
                                 ("Counts from those same examples", INK)],
                         note="Office, 30 held-out decisions in 15 episodes, five forecasters. "
                              "Real goal minus counts: "
                              + fmt_ci(contrasts["X_true_demo - X_transported_count"]["mean"],
                                       contrasts["X_true_demo - X_transported_count"]["lo"],
                                       contrasts["X_true_demo - X_transported_count"]["hi"])
                              + " bits.")
    table = []
    for cond in FIG15_ORDER:
        table.append({"estimate": names[cond], "kind": "level", "key": cond, **levels[cond]})
    for label, _arm, _col in S5_CONTRASTS:
        table.append({"estimate": label, "kind": "registered contrast (P3)", "key": label,
                      **contrasts[label],
                      "passes_bar": int(contrasts[label]["hi"] <= -SESOI)})
    table.append({"estimate": "closer to target than to population centroid",
                  "kind": "geometry (post hoc)", "key": "target_minus_population_centroid_bits",
                  **geometry["population"]})
    table.append({"estimate": "closer to target than to transported counts",
                  "kind": "geometry (post hoc)", "key": "target_minus_transported_count_bits",
                  **geometry["counts"]})
    table.append({"estimate": f"model minus situation-plus-counts mixture (w = {weight:.1f})",
                  "kind": "mixture (post hoc)", "key": "true_examples_minus_board_plus_counts",
                  **mixture})
    for name in ("count_wrong", "count_adequate"):
        table.append({"estimate": f"real goal minus counts, {name.replace('_', ' ')} decisions",
                      "kind": "diagnostic (post hoc)", "key": name, **strata[name]})
    outs += write_table(out_dir, "fig15_transfer", table,
                        ["estimate", "kind", "key", "n", "clusters", "positions", "raw", "mean",
                         "lo", "hi", "passes_bar"],
                        title="Figure 15 and the transfer paragraphs (Office, held-out scenario)",
                        notes=["Levels and contrasts: matched-m corrected error, 95% intervals "
                               "from 4,000 resamples of the 15 held-out episodes (seed 41). "
                               "Registered bar for P3 contrasts: upper bound <= -0.038.",
                               "Geometry: raw Jensen-Shannon divergence, real-goal arm only. "
                               "Mixture weight fitted on phase-2 Office source situations."])
    rp = {"real_goal": levels["true_objective"], "counts": levels["transported_count"],
          "wrong_goal": levels["wrong_objective"], "situation_only": levels["board_only"],
          "neutral": levels["neutral"],
          "real_minus_counts": contrasts["X_true_demo - X_transported_count"],
          "real_minus_situation": contrasts["X_true_demo - X_board_only"],
          "real_minus_wrong": contrasts["X_true_demo - X_wrong_objective"],
          "real_minus_neutral": contrasts["X_true_demo - X_neutral"],
          "target_minus_population": geometry["population"],
          "target_minus_counts": geometry["counts"], "model_minus_mixture": mixture,
          "count_wrong_delta": strata["count_wrong"],
          "count_adequate_delta": strata["count_adequate"]}
    values = {}
    for name, s in rp.items():
        values.update({name: s["mean"], f"{name}_lo": s["lo"], f"{name}_hi": s["hi"]})
    values["count_wrong_decisions"] = strata["count_wrong"]["positions"]
    values["decisions"] = len(pids)
    values["mixture_weight"] = weight
    values["episodes"] = levels["true_objective"]["clusters"]
    return values, outs


def _roles(out_dir: Path) -> list[str]:
    """Which models acted (targets) and forecast in each study, from the shipped tables."""
    ladder = read_csv("p3_ladder_positions.csv")
    cells = read_csv("p3_ladder_cells.csv")
    s4 = read_csv("p3_s4_positions.csv")
    s5 = read_csv("s5_positions.csv")
    s5f = read_csv("s5_forecast_draws.csv")
    rows = []
    for key, name in MODELS.items():
        rows.append({"model": name, "lane_key": key,
                     "ladder_target_positions": sum(p["target"] == key for p in ladder),
                     "ladder_forecast_cells": sum(c["predictor"] == key for c in cells),
                     "belief_test_mover_positions": sum(p["target"] == key for p in s4),
                     "transfer_target_positions": sum(p["target"] == key for p in s5),
                     "transfer_forecast_cells": sum(c["predictor"] == key for c in s5f)})
    return write_table(out_dir, "transfer_models", rows, list(rows[0]),
                       title="Phase-3 Office cohort: who acted and who forecast",
                       notes=["Ladder: S2 forecasts (4 views) at 60 positions; belief test: S4 "
                              "movers at 40 certified positions; transfer: S5 forecasts "
                              "(4 evidence conditions) at 30 held-out positions."])


def run(out_dir: Path, *, from_draws: bool = False) -> list[dict]:
    out_dir = Path(out_dir)
    counts_values, counts_outs = _counts_retained(out_dir, from_draws)
    belief_values, belief_outs = _belief_test(out_dir, from_draws)
    transfer_values, transfer_outs = _transfer(out_dir, from_draws)
    roles = _roles(out_dir)
    return [item("counts_retained", counts_outs + roles, counts_values),
            item("belief_test", belief_outs + roles, belief_values),
            item("fig15", transfer_outs + roles, transfer_values)]
