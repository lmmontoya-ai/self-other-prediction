"""Report v4, "Situation-only forecasts carried a small forecaster imprint", last paragraph:
forecast error against the distance between the forecaster's own behavior and the target's.

Two numbers per setting (Contracting and Engineering, the three acting models):

* r, the Pearson correlation between forecast error and that distance over the
  cross-model forecasts in the full-record (ordered) view, with a 20,000-shuffle
  permutation p (seeds 12 and 22). Original: study script rq_gap_check.py; frozen
  output docs/results/rq_gap_check.json, ``<ledger|forge>.rq5_similarity_helps``.
* the adjusted slope: error regressed on the distance with fixed effects for the
  decision, the evidence view, the forecaster and the target, over the cross-model
  forecasts of every view, with a CR1 episode-clustered sandwich and a normal 1.96
  interval. Original: study script joint_error_model.py; frozen output
  docs/phase2/analyses/joint_error_model_2026-08-30.json,
  ``environments.<contracting|engineering>.result.policy_distance_slope``.

Error is the floor-corrected excess score (Dirichlet-smoothed, two replay halves);
distance is the smoothed JSD between the two models' pooled replays at the decision.
``from_draws=True`` recomputes both from the counts in ``simerr_policies.csv``.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from selfother.metrics.ledger_stats import excess_score, jsd_bits, smoothed
from selfother.metrics.regression import fit_distance_slope, pearson, perm_p
from selfother.stage0.ordinary._common import (SETTING_COLORS, SETTING_NAMES, fmt, pyplot,
                                               read_csv, save_figure, tokens, write_table)

CLAIM = "similarity_error"
SETTINGS = ("contracting", "engineering")
PERM_SEEDS = {"contracting": 12, "engineering": 22}


def _pairs(cell: str) -> dict[str, int]:
    out = {}
    for item in tokens(cell):
        label, _, count = item.rpartition(":")
        out[label] = int(count)
    return out


def load_cells(name: str, *, from_draws: bool = False, data_dir: Path | None = None) -> list[dict]:
    """``simerr_pearson_cells.csv`` or ``simerr_slope_cells.csv`` in analysis order."""
    cells = []
    for r in read_csv(name, data_dir):
        cells.append({"setting": r["setting"], "order": int(r["order"]),
                      "episode": r["interaction_id"], "position": r["decision_id"],
                      "view": r["view"], "predictor": r["forecaster"], "target": r["target"],
                      "counts": _pairs(r["counts"]), "error_bits": float(r["error_bits"]),
                      "policy_distance_bits": float(r["distance_bits"])})
    if from_draws:
        policies = {}
        for r in read_csv("simerr_policies.csv", data_dir):
            policies[(r["setting"], r["decision_id"], r["model"])] = (
                tokens(r["alphabet"]), _pairs(r["h1_counts"]), _pairs(r["h2_counts"]))
        for c in cells:
            legal, t1, t2 = policies[(c["setting"], c["position"], c["target"])]
            _own_legal, o1, o2 = policies[(c["setting"], c["position"], c["predictor"])]
            c["error_bits"] = excess_score(c["counts"], t1, t2, legal)
            c["policy_distance_bits"] = jsd_bits(
                smoothed(dict(Counter(o1) + Counter(o2)), legal),
                smoothed(dict(Counter(t1) + Counter(t2)), legal))
    cells.sort(key=lambda c: (SETTINGS.index(c["setting"]), c["order"]))
    return cells


def _figure(pearson_cells: list[dict], results: dict, out_dir: Path) -> list[str]:
    plt = pyplot()
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.2), sharey=True)
    for ax, setting in zip(axes, SETTINGS):
        sub = [c for c in pearson_cells if c["setting"] == setting]
        ax.scatter([c["policy_distance_bits"] for c in sub], [c["error_bits"] for c in sub],
                   s=12, color=SETTING_COLORS[setting], alpha=0.7, linewidths=0)
        res = results[setting]
        ax.set_title(f"{SETTING_NAMES[setting]}: r = {fmt(res['r'], 2)} (n = {res['n']})")
        ax.set_xlabel("distance between forecaster's and target's replays (bits)")
    axes[0].set_ylabel("forecast error (excess JSD, bits)")
    fig.suptitle("Forecast error against forecaster-target distance, full-record view",
                 fontsize=10)
    fig.tight_layout()
    return save_figure(fig, out_dir, "similarity_error")


def build(out_dir: Path, *, from_draws: bool = False) -> list[dict]:
    out_dir = Path(out_dir)
    pearson_cells = load_cells("simerr_pearson_cells.csv", from_draws=from_draws)
    slope_cells = load_cells("simerr_slope_cells.csv", from_draws=from_draws)
    values: dict[str, float] = {}
    results, table = {}, []
    for setting in SETTINGS:
        sub = [c for c in pearson_cells if c["setting"] == setting]
        sim = [c["policy_distance_bits"] for c in sub]
        err = [c["error_bits"] for c in sub]
        r = pearson(sim, err)
        p = perm_p(sim, err, r, PERM_SEEDS[setting])
        fit = fit_distance_slope([c for c in slope_cells if c["setting"] == setting])
        slope = fit["policy_distance_slope"]
        results[setting] = {"r": r, "n": len(sim)}
        values[f"{setting}_r"] = r
        values[f"{setting}_r_n"] = len(sim)
        values[f"{setting}_r_perm_p"] = p
        values[f"{setting}_slope"] = slope["estimate"]
        values[f"{setting}_slope_lo"] = slope["normal_ci95"][0]
        values[f"{setting}_slope_hi"] = slope["normal_ci95"][1]
        values[f"{setting}_slope_se"] = slope["cluster_robust_se"]
        values[f"{setting}_slope_n"] = fit["n_cross_model_rows"]
        values[f"{setting}_slope_clusters"] = slope["n_episode_clusters"]
        table.append([SETTING_NAMES[setting], len(sim), fmt(r, 2), fmt(p, 4),
                      fit["n_cross_model_rows"], fit["n_positions"], slope["n_episode_clusters"],
                      fmt(slope["estimate"], 3, sign=True), fmt(slope["normal_ci95"][0], 3),
                      fmt(slope["normal_ci95"][1], 3), fmt(slope["cluster_robust_se"], 3)])
    outputs = write_table(
        out_dir, "similarity_error",
        ["setting", "r_cells", "r", "r_perm_p", "slope_rows", "slope_decisions",
         "slope_interactions", "slope_bits_per_bit", "slope_ci_lo", "slope_ci_hi", "slope_se"],
        table, title="Forecast error and forecaster-target distance",
        note=("r: Pearson correlation over cross-model forecasts in the ordered (full-record) "
              "view, two-sided permutation p from 20,000 shuffles. Slope: least squares with "
              "decision, view, forecaster and target fixed effects over cross-model forecasts "
              "of every view; CR1 sandwich clustered by interaction, normal 1.96 interval "
              "(not a bootstrap)."))
    outputs += _figure(pearson_cells, results, out_dir)
    return [{"id": CLAIM, "outputs": outputs, "values": values}]
