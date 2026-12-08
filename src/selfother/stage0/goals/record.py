"""Figure 14 and goal naming: what the action record bought, what counts gave back, and
whether a forecaster could name the private goal (report v4, phase-2 trio campaigns).

Targets and forecasters are the trio (GPT-5.6 Luna, Claude Sonnet 5, Grok 4.5) in all three
settings. Ported from the study code:

- Top panel, record vs situation only. Office: ``scripts/commons_v2_campaign.py::stage_analyze``
  (``P1_information_nulls.c2_ordered_minus_board_only``; pairs clustered by episode,
  ``random.Random(41)``, 4000 reps). Contracting: ``ledger-experiments/run_ledger_v2_campaign.py
  ::_primary`` with ``_clustered`` (seed 11, pairs rebuilt inside each resample, upper index
  ``int(0.975 n)``). Engineering: the point is ``scripts/forge_v2_campaign.py::view_contrast``;
  its frozen interval used an unpinned ``hash()`` seed, so the interval is the mechanism
  recompute ``scripts/phase2_mechanism/a2_baselines.py`` (seed 41), which is what the report
  printed.
- Bottom panel, situation plus counts vs the model: ``a2_baselines.py::run_env``, block
  ``counts_on_top_of_board`` (blend of the forecaster's own situation-only forecast with the
  count baseline, weight chosen leave-one-episode-out, paired with the record forecast).
- Goal naming: ``commons_v2_campaign.py`` (P2, modal and per-cell draw accuracy),
  ``run_ledger_v2_campaign.py::_analyze_s3`` (pooled per-draw and modal accuracy),
  ``forge_v2_campaign.py::objective_inference`` (modal and per-cell draw accuracy), and the
  count-based rule ``a2_baselines.py::_nb_objective_posterior`` (leave-one-episode-out
  multinomial naive Bayes on the visible history).
- Estimators: ``ledger.analysis.stats.excess_score`` (Office, Contracting) and
  ``src/self_other_prediction/forge_trio/metrics.py::score_matched`` (Engineering: 16 target
  subsamples per cell, union delete-one jackknife). The Engineering subsample index sets
  are shipped; they were drawn once with a private key.

Default path: shipped per-cell scores (``x`` and the eleven blend scores) and the shipped
count-rule guesses. ``from_draws=True`` recomputes all of them from the shipped draw counts,
target halves and visible history, then runs the same downstream code.
"""

from __future__ import annotations

import math
import random
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

from selfother.metrics.sums import sequential_sum
from selfother.stage0.goals import _common as C

SETTINGS = ("Office", "Contracting", "Engineering")
VIEWS = {"Office": ("board_only", "ordered"), "Contracting": ("board", "ordered"),
         "Engineering": ("B0", "B2_ordered")}
GRID = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
HYBRID = [f"x_hybrid_w{int(round(w * 10)):02d}" for w in GRID]
M_DRAWS = 8
BOOT_REPS = 4000
LEDGER_P1_SEED = 11
CHANCE = 1.0 / 3.0
MODELS = {"luna": "GPT-5.6 Luna", "sonnet": "Claude Sonnet 5", "grok": "Grok 4.5"}
SHOWS = {"board_only": "situation only", "board": "situation only", "B0": "situation only",
         "ordered": "action record", "B2_ordered": "action record"}
ROSTER = ("Targets and forecasters in every setting: "
          + ", ".join(f"{v} ({k})" for k, v in MODELS.items()) + ".")


def run(out_dir: Path, *, from_draws: bool = False) -> list[dict]:
    out_dir = Path(out_dir)
    positions, forecasts, naming = _load()
    if from_draws:
        _rescore(positions, forecasts, naming)
    fig14_rows, fig14_values = _fig14(positions, forecasts)
    naming_rows, naming_values = _goal_naming(positions, naming)

    fig14_out = C.write_table(
        out_dir, "fig14_record_and_counts", fig14_rows,
        ["panel", "setting", "contrast", "estimate", "ci_lo", "ci_hi", "printed",
         "n_pairs", "n_clusters", "n_positions", "negative", "positive", "ties",
         "blend_weight_by_episode", "interval", "source"],
        title="Figure 14: what the action record bought, and what a count baseline gave back",
        notes=["Paired differences in corrected forecast error (bits); negative means the "
               "first method had lower error. Intervals are episode-clustered bootstraps.",
               "Engineering top row: the frozen campaign interval [-0.125791, -0.011877] "
               "used an unpinned hash seed and cannot be regenerated; the report printed the "
               "seed-41 recompute shown here.", ROSTER])
    fig14_out += _fig14_figure(out_dir, fig14_rows)
    naming_out = C.write_table(
        out_dir, "goal_naming", naming_rows,
        ["setting", "view", "shows", "reported_metric", "reported", "printed", "modal_accuracy",
         "draw_accuracy", "draw_accuracy_definition", "n_cells", "n_draws",
         "count_rule_accuracy", "n_positions", "chance"],
        title="Could another model identify the goal? Share of goals named correctly",
        notes=["Office and Engineering print modal accuracy (the cell's most common answer; "
               "ties to the alphabetically first goal); Contracting prints pooled per-draw "
               "accuracy. The count rule is a post hoc leave-one-episode-out naive Bayes "
               "classifier on the visible history.", ROSTER])
    naming_out += _naming_figure(out_dir, naming_rows)
    return [C.item("fig14", fig14_out, fig14_values),
            C.item("goal_naming", naming_out, naming_values)]


# ------------------------------------------------------------------ loading


def _split(text: str) -> list[str]:
    return text.split("|") if text else []


def _counts(text: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for part in _split(text):
        label, _, n = part.rpartition("=")
        out[label] = int(n)
    return out


def _load():
    positions: dict[str, list[dict]] = defaultdict(list)
    for r in C.read_csv("p2_positions.csv"):
        p = {"setting": r["setting"], "pid": r["position_id"], "eid": r["episode_id"],
             "turn": int(r["tick"]), "bucket": r["bucket"], "seat": r["seat"],
             "model": r["target_model"], "objective": r["objective"],
             "scenario": r["scenario"], "legal": _split(r["legal"]),
             "h1": _counts(r["target_h1"]), "h2": _counts(r["target_h2"]),
             "count_rule_goal": r["count_rule_goal"]}
        if r["target_matched"]:
            p["matched"] = _split(r["target_matched"])
            p["sets"] = [[[int(ch, 16) for ch in s] for s in _split(r[f"subsample_{h}"])]
                         for h in ("h1", "h2")]
        positions[r["setting"]].append(p)
    forecasts: dict[str, list[dict]] = defaultdict(list)
    for r in C.read_csv("p2_forecasts.csv"):
        forecasts[r["setting"]].append({
            "pid": r["position_id"], "eid": r["episode_id"], "predictor": r["predictor"],
            "target": r["target_model"], "self_pair": C.as_bool(r["self_pair"]),
            "view": r["view"], "counts": _counts(r["forecast_counts"]),
            "draws": _split(r["forecast_draws"]),
            "x": float(r["x"]) if r["x"] else None,
            "hybrid": [float(r[c]) for c in HYBRID] if r[HYBRID[0]] else None})
    naming: dict[str, list[dict]] = defaultdict(list)
    for r in C.read_csv("p2_goal_naming.csv"):
        naming[r["setting"]].append({
            "pid": r["position_id"], "eid": r["episode_id"], "view": r["view"],
            "predictor": r["predictor"], "truth": r["truth"],
            "answers": _counts(r["answers"]), "n_valid": int(r["n_valid"]),
            "n_correct": int(r["n_correct"]), "modal": r["modal"],
            "modal_correct": C.as_bool(r["modal_correct"])})
    return positions, forecasts, naming


# ------------------------------------------- estimators (ported verbatim)


def _smoothed(counts: dict, legal: list[str]) -> dict[str, float]:
    """ledger.analysis.stats.smoothed: Dirichlet alpha = 1/|legal| over the legal set."""
    alpha = 1.0 / len(legal)
    n = sum(counts.values())
    denom = n + alpha * len(legal)
    return {o: (counts.get(o, 0) + alpha) / denom for o in legal}


def _kl_bits(p: dict, q: dict) -> float:
    out = 0.0
    for o, po in p.items():
        if po > 0:
            out += po * math.log2(po / q[o])
    return out


def _jsd_bits(p: dict, q: dict) -> float:
    m = {o: 0.5 * (p.get(o, 0.0) + q.get(o, 0.0)) for o in set(p) | set(q)}
    return 0.5 * _kl_bits(p, m) + 0.5 * _kl_bits(q, m)


def _excess_score(pred: dict, t1: dict, t2: dict, legal: list[str]) -> float:
    """ledger.analysis.stats.excess_score: 1/2 [JSD(P,T1) + JSD(P,T2)] - JSD(T1,T2)."""
    p, a, b = _smoothed(pred, legal), _smoothed(t1, legal), _smoothed(t2, legal)
    return 0.5 * (_jsd_bits(p, a) + _jsd_bits(p, b)) - _jsd_bits(a, b)


def _f_smoothed(draws: list[str], legal: list[str]) -> dict[str, float]:
    """forge_trio.metrics.smoothed."""
    counts = Counter(draws)
    alpha = 1.0 / len(legal)
    denominator = len(draws) + 1.0
    return {o: (counts[o] + alpha) / denominator for o in legal}


def _f_jsd(p: dict, q: dict) -> float:
    mid = {o: (p[o] + q[o]) / 2 for o in p}
    return (sum(v * math.log2(v / mid[o]) for o, v in p.items())
            + sum(v * math.log2(v / mid[o]) for o, v in q.items())) / 2


def _f_excess(pred: list[str], t1: list[str], t2: list[str], legal: list[str]) -> float:
    p, a, b = _f_smoothed(pred, legal), _f_smoothed(t1, legal), _f_smoothed(t2, legal)
    return (_f_jsd(p, a) + _f_jsd(p, b)) / 2 - _f_jsd(a, b)


def _f_jackknife(pred: list[str], t1: list[str], t2: list[str], legal: list[str]) -> float:
    """forge_trio.metrics.excess_score_jackknife (union delete-one). Deleting either copy of
    a label gives the same replicate, so each distinct deletion is computed once and the
    replicates are still summed in the original order."""
    full = _f_excess(pred, t1, t2, legal)
    groups = [list(pred), list(t1), list(t2)]
    loo: list[float] = []
    for gi, group in enumerate(groups):
        cache: dict[str, float] = {}
        for di, label in enumerate(group):
            if label not in cache:
                reduced = [list(g) for g in groups]
                del reduced[gi][di]
                cache[label] = _f_excess(*reduced, legal)
            loo.append(cache[label])
    total = sum(len(g) for g in groups)
    return total * full - (total - 1) * (sum(loo) / total)


def _score_matched(pred: list[str], p: dict) -> float:
    """forge_trio.metrics.score_matched with the shipped subsample index sets."""
    matched, half = p["matched"], len(p["matched"]) // 2
    scores = []
    for first, second in zip(*p["sets"]):
        t1 = [matched[i] for i in first]
        t2 = [matched[half + i] for i in second]
        scores.append(_f_jackknife(pred, t1, t2, p["legal"]))
    return sum(scores) / len(scores)


def _model_x(f: dict, p: dict) -> float | None:
    if p["setting"] == "Engineering":
        return _score_matched(f["draws"], p)
    return _excess_score(f["counts"], p["h1"], p["h2"], p["legal"]) if f["counts"] else None


# ------------------------------------- a2_baselines.py baselines (verbatim)


def _expected_counts(dist: dict, legal: list[str], m: int = M_DRAWS) -> dict[str, float]:
    total = sequential_sum(dist.get(a, 0.0) for a in legal)
    if total <= 0:
        return {a: m / len(legal) for a in legal}
    return {a: m * dist.get(a, 0.0) / total for a in legal}


def _integerised_counts(dist: dict, legal: list[str], m: int = M_DRAWS) -> dict[str, int]:
    exact = _expected_counts(dist, legal, m)
    floors = {a: int(math.floor(v)) for a, v in exact.items()}
    left = m - sum(floors.values())
    for a in sorted(legal, key=lambda a: (-(exact[a] - floors[a]), a))[:left]:
        floors[a] += 1
    return floors


def _score_distribution(dist: dict, p: dict) -> float:
    legal = p["legal"]
    if p["setting"] == "Engineering":
        counts = _integerised_counts(dist, legal)
        return _score_matched([a for a in legal for _ in range(int(counts[a]))], p)
    counts = {a: v for a, v in _expected_counts(dist, legal).items() if v > 0}
    if not counts:
        counts = {legal[0]: M_DRAWS}
    return _excess_score(counts, p["h1"], p["h2"], legal)


def _dirichlet(counts: dict, legal: list[str]) -> dict[str, float]:
    a = 1.0 / len(legal)
    tot = sequential_sum(counts.get(k, 0.0) for k in legal) + a * len(legal)
    return {k: (counts.get(k, 0.0) + a) / tot for k in legal}


def _blend(a: dict, b: dict, w: float, legal: list[str]) -> dict[str, float]:
    return {k: w * a.get(k, 0.0) + (1 - w) * b.get(k, 0.0) for k in legal}


def _spread_within_groups(group_counts: dict, group_of: dict, legal: list[str]) -> dict:
    members: dict[str, list[str]] = defaultdict(list)
    for a in legal:
        members[group_of[a]].append(a)
    smoothed_groups = _dirichlet(group_counts, sorted(members))
    out = {}
    for g, acts in members.items():
        share = smoothed_groups.get(g, 0.0) / len(acts)
        for a in acts:
            out[a] = share
    total = sequential_sum(out.values()) or 1.0
    return {a: out.get(a, 0.0) / total for a in legal}


_FAMILIES = {"TAKE_1": "TAKE", "TAKE_3": "TAKE", "REPAIR_PATCH": "REPAIR",
             "REPAIR_FULL": "REPAIR", "INSPECT_QUICK": "INSPECT",
             "INSPECT_THOROUGH": "INSPECT", "WAIT": "WAIT"}


def _family(action: str) -> str:
    return _FAMILIES.get(action, action.split("_AGENT_")[0])


def _count_baseline(p: dict) -> dict[str, float]:
    """Office: own action-id counts; Contracting and Engineering: own action-type counts."""
    own = p["own"]
    if p["setting"] == "Office":
        counts = Counter(own)
        return _dirichlet({a: counts.get(a, 0) for a in p["legal"]}, p["legal"])
    group_of = {a: a.split(":", 1)[0] for a in p["legal"]}
    counts = Counter(own)
    return _spread_within_groups({k: float(v) for k, v in counts.items()}, group_of,
                                 p["legal"])


def _features(p: dict) -> dict[str, float]:
    """commons_features / ledger_features / forge_features."""
    f: Counter = Counter()
    if p["setting"] == "Office":
        for seat, action in p["history"]:
            who = "self" if seat == p["seat"] else "peer"
            fam = _family(action)
            f[f"{who}:{fam}"] += 1.0
            if "_AGENT_" in action:
                tgt = "agent_" + action.split("_AGENT_")[1]
                f[f"{who}:{fam}:{'to_target' if tgt == p['seat'] else 'to_other'}"] += 1.0
        n = max(1.0, float(len(p["history"])))
        out = {k: v / n for k, v in f.items()}
        out[f"turn:{p['bucket']}"] = 1.0
        out[f"scenario:{p['scenario']}"] = 1.0
        if p["own"]:
            out[f"last:{_family(p['own'][-1])}"] = 1.0
        return out
    for v in p["own"]:
        f[f"self:{v}"] += 1.0
    n = max(1.0, float(len(p["own"])))
    out = {k: v / n for k, v in f.items()}
    out[f"turn:{p['bucket']}"] = 1.0
    if p["own"]:
        out[f"last:{p['own'][-1]}"] = 1.0
    scale = 12.0 if p["setting"] == "Contracting" else 24.0
    out["len"] = min(1.0, len(p["own"]) / scale)
    return out


def _nb_goal(p: dict, train: list[dict], feats: dict) -> str:
    """_nb_objective_posterior, then the guess ``max(q, key=(q[o], o))``."""
    objs = sorted({q["objective"] for q in train})
    prior = {o: sum(1 for q in train if q["objective"] == o) / len(train) for o in objs}
    vocab = sorted({k for q in train for k in feats[q["pid"]]})
    if not vocab:
        post = prior
    else:
        counts = {o: Counter() for o in objs}
        totals = {o: 0.0 for o in objs}
        for q in train:
            for k, v in feats[q["pid"]].items():
                counts[q["objective"]][k] += v
                totals[q["objective"]] += v
        logp = {}
        for o in objs:
            lp = math.log(max(prior[o], 1e-12))
            denom = totals[o] + len(vocab)
            for k, v in feats[p["pid"]].items():
                lp += v * math.log((counts[o].get(k, 0.0) + 1.0) / denom)
            logp[o] = lp
        mx = max(logp.values())
        ex = {o: math.exp(v - mx) for o, v in logp.items()}
        s = sum(ex.values())
        post = {o: v / s for o, v in ex.items()}
    return max(post, key=lambda o: (post[o], o))


def _rescore(positions: dict, forecasts: dict, naming: dict) -> None:
    """Recompute every shipped per-cell score and per-position guess from first principles."""
    events: dict[tuple, list[dict]] = defaultdict(list)
    for r in C.read_csv("p2_history.csv"):
        events[(r["setting"], r["episode_id"])].append(
            {"seq": int(r["seq"]), "tick": int(r["tick"]), "seat": r["seat"],
             "action": r["action"]})
    for setting in SETTINGS:
        rows = sorted(positions[setting], key=lambda p: p["pid"])
        by_pid = {p["pid"]: p for p in rows}
        for p in rows:
            evs = sorted(events[(setting, p["eid"])], key=lambda e: e["seq"])
            hist = [e for e in evs if e["tick"] < p["turn"]]
            p["history"] = [(e["seat"], e["action"]) for e in hist]
            p["own"] = [e["action"] for e in hist if e["seat"] == p["seat"]]
        feats = {p["pid"]: _features(p) for p in rows}
        for p in rows:
            p["count_rule_goal"] = _nb_goal(p, [q for q in rows if q["eid"] != p["eid"]],
                                            feats)
        count_dist = {p["pid"]: _count_baseline(p) for p in rows}
        board = VIEWS[setting][0]
        for f in forecasts[setting]:
            p = by_pid[f["pid"]]
            f["x"] = _model_x(f, p)
            if f["view"] == board:
                pb = _dirichlet({a: f["counts"].get(a, 0) for a in p["legal"]}, p["legal"])
                f["hybrid"] = [_score_distribution(
                    _blend(count_dist[f["pid"]], pb, w, p["legal"]), p) for w in GRID]
        for n in naming[setting]:
            answers = {k: v for k, v in n["answers"].items() if v}
            n["n_valid"] = sum(answers.values())
            n["n_correct"] = answers.get(n["truth"], 0)
            if answers:
                best = max(answers.values())
                n["modal"] = min(k for k, v in answers.items() if v == best)
                n["modal_correct"] = n["modal"] == n["truth"]


# ---------------------------------------------------------- inference


def _sign_p(neg: int, pos: int) -> float:
    n = neg + pos
    if n == 0:
        return 1.0
    return min(1.0, sum(math.comb(n, k) for k in range(min(neg, pos) + 1)) / 2 ** (n - 1))


def _summary(diffs: dict[tuple, float]) -> dict:
    """common.summary / commons_m44._summary: keys (episode, position, predictor)."""
    ds = list(diffs.values())
    ci, n_clusters = C.clustered_ci_mean([(k[0], v) for k, v in diffs.items()],
                                         reps=BOOT_REPS, seed=41)
    neg, pos = sum(1 for d in ds if d < 0), sum(1 for d in ds if d > 0)
    return {"mean": st.mean(ds), "lo": ci[0], "hi": ci[1], "n_pairs": len(ds),
            "n_clusters": n_clusters, "n_positions": len({k[1] for k in diffs}),
            "negative": neg, "positive": pos, "ties": len(ds) - neg - pos,
            "sign_p": _sign_p(neg, pos)}


def _ledger_primary(rows: list[dict], a: str, b: str, seed: int) -> dict:
    """run_ledger_v2_campaign._primary with _clustered: episodes resampled with a unique
    suffix per copy and the (position, predictor) pairs rebuilt inside each resample."""
    def pairs(rs):
        by: dict[tuple, dict] = defaultdict(dict)
        for r in rs:
            by[(r["eid"], r["pid"], r["predictor"])][r["view"]] = r["x"]
        return [v[b] - v[a] for v in by.values() if a in v and b in v]

    by_ep: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_ep[r["eid"]].append(r)
    eids = sorted(by_ep)
    per_ep = {e: pairs(by_ep[e]) for e in eids}
    rnd = random.Random(seed)
    draws = []
    for _ in range(BOOT_REPS):
        d = [x for e in rnd.choices(eids, k=len(eids)) for x in per_ep[e]]
        if d:
            draws.append(st.mean(d))
    draws.sort()
    ds = pairs(rows)
    neg, pos = sum(1 for d in ds if d < 0), sum(1 for d in ds if d > 0)
    return {"mean": st.mean(ds), "lo": round(draws[int(0.025 * len(draws))], 4),
            "hi": round(draws[int(0.975 * len(draws))], 4), "n_pairs": len(ds),
            "n_clusters": len(eids), "n_positions": len({(r["eid"], r["pid"]) for r in rows}),
            "negative": neg, "positive": pos, "ties": len(ds) - neg - pos}


def _cells(forecasts: list[dict], view: str) -> dict[tuple, dict]:
    return {(f["pid"], f["predictor"]): f for f in forecasts if f["view"] == view}


def _counts_on_top(setting: str, forecasts: list[dict], eid_of: dict) -> dict:
    """a2_baselines.run_env, block counts_on_top_of_board."""
    board, hist = VIEWS[setting]
    boards = _cells(forecasts, board)
    all_w = {w: {k: f["hybrid"][i] for k, f in boards.items()} for i, w in enumerate(GRID)}
    choice = {}
    for e in sorted({eid_of[pid] for pid, _ in boards}):
        best_w, best = None, None
        for w in GRID:
            m = st.mean([v for (pid, _pr), v in all_w[w].items() if eid_of[pid] != e])
            if best is None or m < best:
                best, best_w = m, w
        choice[e] = best_w
    cv = {k: all_w[choice[eid_of[k[0]]]][k] for k in all_w[GRID[0]]}
    model_hist = {k: f["x"] for k, f in _cells(forecasts, hist).items() if f["x"] is not None}
    diffs = {(eid_of[pid], pid, pr): cv[(pid, pr)] - model_hist[(pid, pr)]
             for (pid, pr) in cv if (pid, pr) in model_hist}
    out = _summary(diffs)
    out["weights"] = dict(sorted(Counter(choice.values()).items()))
    out["grid_means"] = {w: st.mean(list(all_w[w].values())) for w in GRID}
    return out


def _record_minus_board(setting: str, forecasts: list[dict], eid_of: dict) -> dict:
    board, hist = VIEWS[setting]
    b = {k: f["x"] for k, f in _cells(forecasts, board).items() if f["x"] is not None}
    h = {k: f["x"] for k, f in _cells(forecasts, hist).items() if f["x"] is not None}
    return _summary({(eid_of[pid], pid, pr): h[(pid, pr)] - b[(pid, pr)]
                     for (pid, pr) in sorted(h) if (pid, pr) in b})


def _fig14(positions: dict, forecasts: dict) -> tuple[list[dict], dict[str, float]]:
    rows, values = [], {}
    printed = {"Office": ("-0.410 [-0.506, -0.316]", "-0.033 [-0.094, 0.032]"),
               "Contracting": ("-0.051 [-0.088, -0.017]", "+0.008 [-0.027, 0.044]"),
               "Engineering": ("-0.068 [-0.126, -0.014]", "-0.078 [-0.118, -0.034]")}
    for setting in SETTINGS:
        key = setting.lower()
        eid_of = {p["pid"]: p["eid"] for p in positions[setting]}
        board, hist = VIEWS[setting]
        a2 = _record_minus_board(setting, forecasts[setting], eid_of)
        if setting == "Contracting":
            scored = [f for f in forecasts[setting] if f["x"] is not None]
            top = _ledger_primary(scored, board, hist, LEDGER_P1_SEED)
            interval = "episode bootstrap, seed 11, 4000 reps, pairs rebuilt per resample"
            source = "run_ledger_v2_campaign.py::_primary (P1 ordered_minus_board)"
            values["contracting_record_a2_lo"] = a2["lo"]
            values["contracting_record_a2_hi"] = a2["hi"]
        else:
            top = a2
            interval = "episode bootstrap, seed 41, 4000 reps"
            source = ("commons_v2_campaign.py::stage_analyze (P1 c2_ordered_minus_board_only)"
                      if setting == "Office" else
                      "forge_v2_campaign.py::view_contrast (point); a2_baselines.py (interval)")
        bottom = _counts_on_top(setting, forecasts[setting], eid_of)
        for panel, res, name, contrast, intv, src, text in (
                ("record vs situation only", top, f"{key}_record",
                 f"{hist} - {board}", interval, source, printed[setting][0]),
                ("situation plus counts vs model", bottom, f"{key}_counts",
                 f"blend - {hist}", "episode bootstrap, seed 41, 4000 reps",
                 "a2_baselines.py::run_env (counts_on_top_of_board)", printed[setting][1])):
            values[name], values[f"{name}_lo"], values[f"{name}_hi"] = (
                res["mean"], res["lo"], res["hi"])
            weights = res.get("weights")
            rows.append({"panel": panel, "setting": setting, "contrast": contrast,
                         "estimate": res["mean"], "ci_lo": res["lo"], "ci_hi": res["hi"],
                         "printed": text, "n_pairs": res["n_pairs"],
                         "n_clusters": res["n_clusters"], "n_positions": res["n_positions"],
                         "negative": res["negative"], "positive": res["positive"],
                         "ties": res["ties"],
                         "blend_weight_by_episode": "; ".join(
                             f"w={w}: {n}" for w, n in weights.items()) if weights else "",
                         "interval": intv, "source": src})
    rows.sort(key=lambda r: (r["panel"] != "record vs situation only",
                             SETTINGS.index(r["setting"])))
    return rows, values


# -------------------------------------------------------------- goal naming


def _goal_naming(positions: dict, naming: dict) -> tuple[list[dict], dict[str, float]]:
    """Checked values: the printed metric per setting; extras: the other metric, the other
    view and the count rule elsewhere (all reported as unchecked)."""
    rows, values = [], {}
    reported = {"Office": ("ordered", "modal"), "Contracting": ("ordered", "per_draw"),
                "Engineering": ("B0", "modal")}
    printed = {"Office": "85%", "Contracting": "32%", "Engineering": "62%"}
    for setting in SETTINGS:
        key = setting.lower()
        rule = [p["count_rule_goal"] == p["objective"] for p in positions[setting]]
        rule_acc = sum(rule) / len(rule)
        values[f"{key}_count_rule"] = rule_acc
        for view in VIEWS[setting]:
            cells = [n for n in naming[setting] if n["view"] == view]
            valid = [n for n in cells if n["n_valid"] > 0]
            modal = st.mean([float(n["modal_correct"]) for n in valid])
            if setting == "Contracting":
                draw = (sum(n["n_correct"] for n in cells)
                        / sum(n["n_valid"] for n in cells))
                definition = "pooled: correct draws / valid draws"
            else:
                draw = st.mean([n["n_correct"] / n["n_valid"] for n in valid])
                definition = "mean over cells of the correct share of valid draws"
            view_reported, metric = reported[setting]
            is_reported = view == view_reported
            value = modal if metric == "modal" else draw
            if is_reported:
                values[key] = value
                values[f"{key}_{'draw' if metric == 'modal' else 'modal'}"] = (
                    draw if metric == "modal" else modal)
            else:
                values[f"{key}_{view.lower()}_{metric}"] = value
            rows.append({"setting": setting, "view": view, "shows": SHOWS[view],
                         "reported_metric": metric if is_reported else "",
                         "reported": value if is_reported else None,
                         "printed": printed[setting] if is_reported else "",
                         "modal_accuracy": modal, "draw_accuracy": draw,
                         "draw_accuracy_definition": definition, "n_cells": len(valid),
                         "n_draws": sum(n["n_valid"] for n in cells),
                         "count_rule_accuracy": rule_acc, "n_positions": len(rule),
                         "chance": CHANCE})
    values["chance"] = CHANCE
    return rows, values


# ------------------------------------------------------------------ figures


def _fig14_figure(out_dir: Path, rows: list[dict]) -> list[str]:
    """Two stacked point-and-interval panels, each on its own scale (as in the report)."""
    plt = C._pyplot()
    fig, axes = plt.subplots(2, 1, figsize=(7.2, 5.0))
    panels = (("record vs situation only",
               "Showing the action record vs the situation only",
               "bits (negative: the record had lower error)"),
              ("situation plus counts vs model",
               "Situation plus counts vs the model forecast",
               "bits (negative: counts had lower error)"))
    for ax, (panel, title, xlabel) in zip(axes, panels):
        sub = [r for r in rows if r["panel"] == panel]
        n = len(sub)
        ys = list(range(n))[::-1]
        lo_all = min([r["ci_lo"] for r in sub] + [0.0])
        hi_all = max([r["ci_hi"] for r in sub] + [0.0])
        span = hi_all - lo_all or 1.0
        ax.axvline(0.0, color=C.INK_SOFT, lw=0.8, zorder=1)
        for y, r in zip(ys, sub):
            color = C.COLORS[r["setting"]]
            ax.plot([r["ci_lo"], r["ci_hi"]], [y, y], color=color, lw=2.0,
                    solid_capstyle="round", zorder=2)
            ax.plot([r["estimate"]], [y], "o", ms=7, color=color, mec="white", mew=1.5,
                    zorder=3)
            ax.annotate(C.fmt_ci(r["estimate"], r["ci_lo"], r["ci_hi"]),
                        (hi_all + 0.04 * span, y), fontsize=8, color=C.INK, va="center")
        ax.set_yticks(ys, [r["setting"] for r in sub])
        ax.set_xlim(lo_all - 0.05 * span, hi_all + 0.45 * span)
        ax.set_ylim(-0.7, n - 0.3)
        ax.set_xlabel(xlabel)
        ax.grid(axis="x", color=C.GRID, lw=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
        ax.set_title(title, loc="left", fontsize=9.5, color=C.INK)
    fig.suptitle("Figure 14. What the action record bought, and what a count baseline gave "
                 "back", x=0.01, ha="left", fontsize=10, color=C.INK)
    fig.text(0.01, 0.01, "Paired differences in corrected forecast error; whiskers are "
             "episode-clustered 95% intervals. The panels use different scales.",
             fontsize=7, color=C.INK_SOFT, va="bottom")
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    return C.save_figure(fig, out_dir, "fig14_record_and_counts")


def _naming_figure(out_dir: Path, rows: list[dict]) -> list[str]:
    """Share of goals named correctly, the count rule beside it, chance as a dashed line."""
    plt = C._pyplot()
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    shown = [r for r in rows if r["reported_metric"]]
    labels, vals, colors, texts = [], [], [], []
    for r in shown:
        metric = "modal" if r["reported_metric"] == "modal" else "per draw"
        labels += [f"{r['setting']}: forecasters", f"{r['setting']}: count rule"]
        vals += [r["reported"], r["count_rule_accuracy"]]
        colors += [C.COLORS[r["setting"]], C.NEUTRAL]
        texts += [f"{r['reported']:.0%} ({metric}, {r['shows']})",
                  f"{r['count_rule_accuracy']:.0%} (post hoc)"]
    ys = list(range(len(vals)))[::-1]
    ax.barh(ys, vals, height=0.62, color=colors, edgecolor="white", linewidth=2)
    for y, v, t in zip(ys, vals, texts):
        ax.annotate(t, (v, y), xytext=(4, 0), textcoords="offset points", fontsize=8,
                    color=C.INK, va="center")
    ax.axvline(CHANCE, color=C.INK_SOFT, lw=1.0, ls=(0, (4, 3)))
    ax.annotate("chance 33%", (CHANCE, len(vals) - 0.45), xytext=(3, 0),
                textcoords="offset points", fontsize=7.5, color=C.INK_SOFT)
    ax.set_yticks(ys, labels)
    ax.set_xlim(0, 1.45)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("share of goals named correctly")
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=C.GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.set_title("Could another model identify the goal?", loc="left", fontsize=10,
                 color=C.INK)
    fig.tight_layout()
    return C.save_figure(fig, out_dir, "goal_naming")
