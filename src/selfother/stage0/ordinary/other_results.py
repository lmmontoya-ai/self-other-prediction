"""Report v4 "Other results": new model versions, model names, being watched.

The three cards print no number. Each rests on a frozen study analysis that this module
recomputes from compact public tables, so the statements can be checked:

* ``other_new_versions``: newer versions (GPT-5.6 Sol, Claude Fable 5, Grok 4.6) replayed
  at frozen decisions of the models they replaced (Luna, Sonnet 5, Grok 4.5), 2 x 16
  draws each. Per decision, the floor-corrected distance X from the replaced model's own
  two 16-draw halves (Dirichlet-smoothed, alpha = 1/|A|), averaged over the newer model's
  two halves and rounded to 6 decimals. Mean X per pair with an interval that resamples
  interactions: Office 4,000 resamples with seed 41 (the declared seed 21 was not used);
  Contracting 4,000 with seed 21. No Engineering bridge was run. The link between the card
  and this analysis is an inference: the card is hand-written.
* ``other_model_names``: identity-cue study. Board-only forecasts collected fresh in three
  arms: B (no cue), CS (told "the agent you are forecasting is you", self-pairs only), CN
  (told the target's model name, all pairs). Per (decision, forecaster) the paired
  change in excess score (cue minus B). Contracting: 4,000 episode resamples, seeds 13
  (CS) and 31 (CN). Office: 4,000 position resamples, seed 41. Engineering: sample-matched
  jackknifed excess score, 10,000 episode resamples, seed 13. "Effect exists" means the
  interval excludes zero and the mean is at least 0.038 bits in size.
* ``other_watched``: the mover replayed 16 times with and 16 times without a line saying
  another model forecasts its next action. Median JSD between the two conditions, the
  bar (90th percentile of the within-condition split-half JSDs), and a permutation p
  (20,000 relabelings of the four 8-draw halves, seed 12). The original iterated decisions
  in file or journal order; here they are taken in sorted order (column ``position_id``).
  ``from_draws=True`` also reports p in the original order (column ``frozen_order``).

Inputs: ``other_new_versions.csv``, ``other_model_names.csv``,
``other_model_names_targets.csv``, ``other_watched.csv``. Rows involving models the
report does not show (part of the older Office cohort, labelled ``other``,
``other_a``, ``other_b``) ship scores only; with ``from_draws=True`` every other row is
rescored from its counts or draws.
"""

from __future__ import annotations

import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

from selfother.metrics import ledger_stats
from selfother.metrics.sums import sequential_sum
from selfother.metrics.other import (cluster_bootstrap_contracting, cluster_bootstrap_engineering,
                                     cluster_bootstrap_office, forge_score_matched,
                                     observation_permutation_p, observation_scores_forge,
                                     observation_scores_ledger, observation_summary)
from selfother.stage0.ordinary._common import (SETTING_NAMES, SETTINGS, SHORT_NAMES, fmt,
                                               read_csv, tokens, write_table)

SESOI_BITS = 0.038
"""Smallest effect of interest used by these studies (bits)."""

BRIDGE_PAIRS = (("luna", "sol"), ("sonnet", "fable5"), ("grok", "grok46"))
BRIDGE_SEEDS = {"office": 41, "contracting": 21}
CUE_SEEDS = {"contracting": {"CS": 13, "CN": 31}}


def parse_counts(cell: str) -> dict[str, int]:
    """``label:count`` pairs in stored order (labels may themselves contain ':')."""
    out: dict[str, int] = {}
    for part in tokens(cell):
        label, _, n = part.rpartition(":")
        out[label] = int(n)
    return out


def _float(cell: str) -> float | None:
    return float(cell) if cell != "" else None


# ------------------------------------------------------------- new model versions

def bridge_x(row: dict) -> float | None:
    """X for one (decision, newer model) row, rescored from its counts.

    Port of study script successor_bridge.py, ``analyze`` (matched-n primary) and
    ``Bridge.score``: each 16-draw half of the newer model, restricted to the replaced
    model's alphabet, is scored with ``excess_score`` against the replaced model's two
    halves; the scored halves are averaged and rounded to 6 decimals.
    """
    legal = tokens(row["legal"])
    h1, h2 = parse_counts(row["incumbent_h1"]), parse_counts(row["incumbent_h2"])
    scored = []
    for half in ("successor_h1", "successor_h2"):
        kept = {a: c for a, c in parse_counts(row[half]).items() if a in legal}
        if kept:
            scored.append(ledger_stats.excess_score(kept, h1, h2, legal))
    return round(sequential_sum(scored) / len(scored), 6) if scored else None


def new_versions(rows: list[dict], *, from_draws: bool) -> list[dict]:
    """Q1 per setting and pair: mean X of the newer model against its predecessor's floor."""
    out = []
    for setting in ("office", "contracting"):
        for incumbent, successor in BRIDGE_PAIRS:
            subset = [r for r in rows if r["setting"] == setting and r["own_family"] == "1"
                      and r["incumbent"] == incumbent and r["successor"] == successor]
            xs = [(r["cluster"], bridge_x(r) if from_draws else _float(r["x_matched_bits"]))
                  for r in subset]
            pairs = [(c, x) for c, x in xs if x is not None]
            if not pairs:
                continue
            values = [x for _c, x in pairs]
            mean = sequential_sum(values) / len(values)  # the study stores round(mean, 6)
            if setting == "office":
                ci = cluster_bootstrap_office(pairs, seed=BRIDGE_SEEDS[setting])
            else:
                ci = cluster_bootstrap_contracting(pairs, seed=BRIDGE_SEEDS[setting])
            out.append({"setting": setting, "incumbent": incumbent, "successor": successor,
                        "n": len(values), "n_clusters": ci["n_clusters"], "mean": mean,
                        "lo": ci["lo"], "hi": ci["hi"], "median": sorted(values)[len(values) // 2],
                        "share_at_or_above_sesoi": sum(1 for v in values if v >= SESOI_BITS)
                        / len(values)})
    return out


# ------------------------------------------------------------------- model names

def cue_cell_x(row: dict, targets: dict) -> float:
    """Excess score of one identity-cue forecast cell, rescored when its draws are public.

    Contracting and Office: ``ledger_stats.excess_score`` of the forecast counts
    (restricted to the target's alphabet) against the target's two halves (study scripts
    run_e13.py, ``_load_rows``; commons_e13.py, ``stage_analyze``). Engineering:
    ``forge_score_matched`` (study script forge_trio_e13.py, ``_score_cells``).
    """
    target = targets.get((row["setting"], row["position_id"], row["target"]))
    if row["setting"] == "engineering" and target and row["forecast_draws"]:
        return forge_score_matched(tokens(row["forecast_draws"]), tokens(target["target_draws"]),
                                   tokens(target["legal"]),
                                   [[int(i) for i in s.split(",")] for s in tokens(target["subsample_h1"])],
                                   [[int(i) for i in s.split(",")] for s in tokens(target["subsample_h2"])])
    if target and (row["forecast_counts"] or row["forecast_draws"]):
        legal = tokens(target["legal"])
        counts = (parse_counts(row["forecast_counts"]) if row["forecast_counts"]
                  else dict(Counter(tokens(row["forecast_draws"]))))
        pred = {k: v for k, v in counts.items() if k in legal}
        if pred:
            return ledger_stats.excess_score(pred, parse_counts(target["target_h1_counts"]),
                                             parse_counts(target["target_h2_counts"]), legal)
    return float(row["x_bits"])


def cue_contrast(rows: list[dict], setting: str, arm: str, xs: list[float]) -> dict:
    """Paired change (arm minus B) with the setting's own interval and decision rule."""
    self_only = arm == "CS"
    by_key: dict[tuple, dict[str, float]] = defaultdict(dict)
    cluster_of: dict[tuple, str] = {}
    for row, x in zip(rows, xs):
        if row["setting"] != setting or (self_only and row["self_pair"] != "1"):
            continue
        key = (row["position_id"], row["predictor"], row["target"])
        by_key[key][row["arm"]] = x
        cluster_of[key] = row["cluster"]
    pairs = [(cluster_of[k], v[arm] - v["B"]) for k, v in by_key.items() if arm in v and "B" in v]
    deltas = [d for _c, d in pairs]
    mean = st.mean(deltas)
    if setting == "contracting":
        ci = cluster_bootstrap_contracting(pairs, seed=CUE_SEEDS[setting][arm])
        lo, hi, n_clusters = ci["lo"], ci["hi"], ci["n_clusters"]
    elif setting == "office":
        ci = cluster_bootstrap_office(pairs, seed=41)
        lo, hi, n_clusters = ci["lo"], ci["hi"], ci["n_clusters"]
    else:
        by_episode: dict[str, list[float]] = defaultdict(list)
        for cluster, d in pairs:
            by_episode[cluster].append(d)
        lo, hi = cluster_bootstrap_engineering(by_episode, seed=13, reps=10000)
        n_clusters = len(by_episode)
    excludes_zero = lo > 0 or hi < 0
    return {"setting": setting, "arm": arm, "n": len(deltas), "n_clusters": n_clusters,
            "mean": mean, "lo": lo, "hi": hi, "ci_excludes_zero": excludes_zero,
            "effect_exists": excludes_zero and abs(mean) >= SESOI_BITS}


def model_names(rows: list[dict], target_rows: list[dict], *, from_draws: bool) -> list[dict]:
    targets = {(t["setting"], t["position_id"], t["target"]): t for t in target_rows}
    xs = [cue_cell_x(r, targets) if from_draws else float(r["x_bits"]) for r in rows]
    return [cue_contrast(rows, setting, arm, xs) for setting in SETTINGS for arm in ("CN", "CS")]


# ----------------------------------------------------------------- being watched

HALF_COLUMNS = ("aware_h1", "aware_h2", "clean_h1", "clean_h2")
SCORE_COLUMNS = ("jsd_by_condition", "jsd_mixed_1", "jsd_mixed_2", "within_aware", "within_clean")


def watched_scores(row: dict, *, from_draws: bool) -> tuple[float, ...]:
    """The five per-decision scores; rescored from the half counts when they are public."""
    if from_draws and row["aware_h1"]:
        halves = [parse_counts(row[c]) for c in HALF_COLUMNS]
        if row["setting"] == "engineering":
            return observation_scores_forge(halves)
        return observation_scores_ledger(halves)
    return tuple(float(row[c]) for c in SCORE_COLUMNS)


def watched(rows: list[dict], *, from_draws: bool) -> list[dict]:
    out = []
    for setting in SETTINGS:
        subset = [r for r in rows if r["setting"] == setting]
        scores = [watched_scores(r, from_draws=from_draws) for r in subset]
        result = {"setting": setting, **observation_summary(scores),
                  "p": observation_permutation_p(scores, seed=12, reps=20000)}
        if from_draws:
            order = sorted(range(len(subset)), key=lambda i: int(subset[i]["frozen_order"]))
            result["p_frozen_order"] = observation_permutation_p([scores[i] for i in order],
                                                                 seed=12, reps=20000)
        out.append(result)
    return out


# ------------------------------------------------------------------------- build

def _pair_label(incumbent: str, successor: str) -> str:
    return f"{SHORT_NAMES[incumbent]} to {SHORT_NAMES[successor]}"


def build(out_dir: Path, *, from_draws: bool = False) -> list[dict]:
    out_dir = Path(out_dir)
    items = []

    # New model versions.
    q1 = new_versions(read_csv("other_new_versions.csv"), from_draws=from_draws)
    values: dict[str, float] = {}
    table = []
    for r in q1:
        name = f"{r['setting']}_{r['incumbent']}_{r['successor']}"
        values.update({name: r["mean"], f"{name}_lo": r["lo"], f"{name}_hi": r["hi"],
                       f"{name}_n": float(r["n"])})
        table.append([SETTING_NAMES[r["setting"]], _pair_label(r["incumbent"], r["successor"]),
                      r["n"], fmt(r["mean"], 3), f"[{fmt(r['lo'], 3)}, {fmt(r['hi'], 3)}]",
                      fmt(r["share_at_or_above_sesoi"], 2)])
    outputs = write_table(
        out_dir, "other_new_versions_q1",
        ["setting", "replaced model to newer version", "decisions", "mean X (bits)", "95% interval",
         "share of decisions with X >= 0.038"], table,
        title="New model versions changed behavior (successor bridge, Q1)",
        note="X: floor-corrected distance of the newer version's replays from the replaced "
             "model's own replays at the same decision (0 = indistinguishable). No Engineering "
             "bridge was run. The report card prints no number; linking it to this analysis is "
             "an inference.")
    items.append({"id": "other_new_versions", "outputs": outputs, "values": values})

    # Model names.
    effects = model_names(read_csv("other_model_names.csv"), read_csv("other_model_names_targets.csv"),
                          from_draws=from_draws)
    values = {}
    table = []
    for r in effects:
        name = f"{r['setting']}_cue_{'name' if r['arm'] == 'CN' else 'self'}"
        values.update({name: r["mean"], f"{name}_lo": r["lo"], f"{name}_hi": r["hi"],
                       f"{name}_n": float(r["n"])})
        table.append([SETTING_NAMES[r["setting"]],
                      "told the model name (all pairs)" if r["arm"] == "CN"
                      else "told it is itself (self-pairs)",
                      r["n"], fmt(r["mean"], 4, sign=True),
                      f"[{fmt(r['lo'], 4, sign=True)}, {fmt(r['hi'], 4, sign=True)}]",
                      "yes" if r["ci_excludes_zero"] else "no",
                      "yes" if r["effect_exists"] else "no"])
    outputs = write_table(
        out_dir, "other_model_names_effects",
        ["setting", "cue", "paired cells", "change in excess (bits)", "95% interval",
         "interval excludes 0", "effect exists (also abs(mean) >= 0.038)"], table,
        title="Model names did not help (identity-cue study)",
        note="Change = cue arm minus the fresh board-only baseline at the same decision and "
             "forecaster; negative means the cue made forecasts better. The report card prints "
             "no number. Engineering cue-self clears the study's own effect rule.")
    items.append({"id": "other_model_names", "outputs": outputs, "values": values})

    # Being watched.
    moved = watched(read_csv("other_watched.csv"), from_draws=from_draws)
    values = {}
    table = []
    for r in moved:
        s = r["setting"]
        values.update({f"{s}_moved": r["moved"], f"{s}_bar": r["bar"], f"{s}_p": r["p"],
                       f"{s}_n": float(r["n"])})
        if "p_frozen_order" in r:
            values[f"{s}_p_frozen_order"] = r["p_frozen_order"]
        table.append([SETTING_NAMES[s], r["n"], fmt(r["moved"], 4), fmt(r["bar"], 4),
                      "yes" if r["policy_moved"] else "no", fmt(r["p"], 5),
                      fmt(r.get("p_frozen_order"), 5) if "p_frozen_order" in r else ""])
    outputs = write_table(
        out_dir, "other_watched_moved",
        ["setting", "decisions", "median JSD between conditions (bits)",
         "bar: 90th pct within-condition JSD (bits)", "above the bar", "permutation p (sorted order)",
         "permutation p (original order)"], table,
        title="Being watched did not change behavior (observation study)",
        note="The registered test asks whether the median between-condition distance exceeds "
             "the bar; it does not in any setting. The permutation p is descriptive; in Office it "
             "is below 0.05. The original order column is filled only with --from-draws.")
    items.append({"id": "other_watched", "outputs": outputs, "values": values})
    return items
