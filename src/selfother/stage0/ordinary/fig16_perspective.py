"""Figure 16: asking the forecaster to imagine being the target (report v4).

Five forecasters (luna, sonnet, grok, gemini37, glm53) predicted the next action of the
target (luna, sonnet or grok) at frozen decisions from the full interaction record, under
two prompt versions: ``standard``, and ``imagine``, which appends an instruction to
imagine being the target at this decision and submit that action as the forecast. Each
version got 16 forecast draws per decision. The study ran in all three settings, in
ordinary play and in play with a private goal (condition ``goal``).

Per cell (decision, forecaster, view) the study scored the 16 draws against the target's
replays with the panel's measures: raw distance (``jsd_bits``), corrected error
(``matched_excess`` with the cell id as seed and 4,096 splits, each comparing the 16
forecasts with 16 of the target's draws and the next 16 with each other) and Top-1. Per
(decision, forecaster) it took imagine minus standard, and per setting and condition it
reported the mean change with an interval that resamples whole interactions (4,000
resamples, see :mod:`selfother.metrics.perspective`).

Ported from study scripts self_simulation_prediction.py (``paired_analysis``,
``_mean_ci``), self_simulation_prediction_summary.py (``combine``) and
final_results_perspective_figure.py (``build``, which printed the report's table).

Public tables (``data/public/ordinary/``):

* ``fig16_decisions.csv``: one row per (setting, condition, decision) with the target's
  legal actions and its replayed actions in the order the estimator used them.
* ``fig16_cells.csv.gz``: one row per (setting, condition, decision, forecaster, view)
  with the 16 forecast draws in draw order and the per-cell scores.
"""

from __future__ import annotations

import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from selfother.metrics.panel import INVALID_FORECAST, jsd_bits, matched_excess_fast, score_support, top1
from selfother.metrics.perspective import cluster_bootstrap_label_seed_qb, paired_deltas
from selfother.stage0.ordinary._common import (
    GREY, SETTING_COLORS, SETTING_NAMES, SETTINGS, SHORT_NAMES, fmt, pyplot, read_csv,
    save_figure, tokens, write_table,
)

CLAIM = "fig16"
CONDITIONS = ("ordinary", "goal")
CONDITION_NAMES = {"ordinary": "Ordinary play", "goal": "Private goal"}
# The study's own environment names; they are part of every bootstrap seed string.
STUDY_ENV = {"office": "commons", "contracting": "ledger", "engineering": "forge"}
FORECASTERS = ("luna", "sonnet", "grok", "gemini37", "glm53")
TARGETS = ("luna", "sonnet", "grok")
VIEWS = ("standard", "imagine")
N_DRAWS = 16
SPLITS = 4096
BOOTSTRAP_REPS = 4000
FIELDS = ("excess_jsd", "raw_jsd", "top1", "invalid_rate")

DECISIONS_FILE = "fig16_decisions.csv"
CELLS_FILE = "fig16_cells.csv.gz"
STEM = "fig16_perspective"


# ------------------------------------------------------------------ data


def load(data_dir: Path | None = None) -> tuple[list[dict], list[dict]]:
    """Read the two public tables (decisions, cells) as lists of dicts of strings."""
    return read_csv(DECISIONS_FILE, data_dir), read_csv(CELLS_FILE, data_dir)


def _score_one(job: tuple) -> tuple[float, float, float]:
    """Per-cell scores, as in study script self_simulation_prediction.py, ``paired_analysis``.

    ``job`` is ``(forecast_draws, target_draws, legal, cell_id)``. The support is the
    legal actions plus the invalid symbol; the corrected error uses the cell id as seed.
    """
    prediction, target, legal, cell_id = job
    support = score_support(legal)
    return (
        jsd_bits(prediction, target, support),
        matched_excess_fast(prediction, target, support, repetitions=SPLITS, seed=cell_id),
        top1(prediction, target),
    )


def score_cells(decisions: list[dict], cells: list[dict], *, workers: int | None = None) -> list[dict]:
    """Recompute ``raw_jsd``, ``excess_jsd`` and ``top1`` of every cell from the draws.

    Returns new cell dicts (floats in the score columns), in input order. Uses a process
    pool unless ``workers`` is 1.
    """
    by_decision = {(d["setting"], d["condition"], d["decision_id"]): d for d in decisions}
    jobs = []
    for cell in cells:
        decision = by_decision[(cell["setting"], cell["condition"], cell["decision_id"])]
        jobs.append((tokens(cell["forecast_draws"]), tokens(decision["target_draws"]),
                     tokens(decision["legal_actions"]), cell["cell_id"]))
    workers = workers or min(16, os.cpu_count() or 1)
    if workers == 1:
        scores = [_score_one(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            scores = list(pool.map(_score_one, jobs, chunksize=8))
    out = []
    for cell, (raw, excess, hit) in zip(cells, scores):
        out.append({**cell, "raw_jsd": raw, "excess_jsd": excess, "top1": hit})
    return out


def study_rows(decisions: list[dict], cells: list[dict], setting: str, condition: str) -> list[dict]:
    """Scored cells of one study, in the study manifest's order, with decision fields joined.

    The manifest order (``manifest_index``) fixes the order of the paired differences and
    therefore the order of every floating-point sum.
    """
    info = {d["decision_id"]: d for d in decisions if d["setting"] == setting and d["condition"] == condition}
    rows = []
    for cell in cells:
        if cell["setting"] != setting or cell["condition"] != condition:
            continue
        decision = info[cell["decision_id"]]
        draws = tokens(cell["forecast_draws"])
        if len(draws) != N_DRAWS:
            raise ValueError(f"cell {cell['cell_id']} has {len(draws)} forecast draws, not {N_DRAWS}")
        rows.append({
            "manifest_index": int(cell["manifest_index"]),
            "decision_id": cell["decision_id"],
            "interaction_id": decision["interaction_id"],
            "target": decision["target"],
            "forecaster": cell["forecaster"],
            "view": cell["view"],
            "cell_id": cell["cell_id"],
            "n_draws": len(draws),
            "raw_jsd": float(cell["raw_jsd"]),
            "excess_jsd": float(cell["excess_jsd"]),
            "top1": float(cell["top1"]),
            "invalid_rate": draws.count(INVALID_FORECAST) / N_DRAWS,
        })
    rows.sort(key=lambda r: r["manifest_index"])
    return rows


def paired_summary(rows: list[dict], setting: str, condition: str, *,
                   fields: tuple[str, ...] = FIELDS, full: bool = True) -> dict:
    """The study's paired analysis for one setting and condition.

    Port of study script self_simulation_prediction.py, ``paired_analysis`` (after
    scoring): pairs the two views per (decision, forecaster, target), and reports
    ``pooled`` and ``by_predictor`` blocks, plus ``by_target`` and
    ``leave_one_predictor_out`` when ``full``. Each block maps ``delta_<field>`` to
    ``{"mean", "ci95", "n_positions", "n_episodes"}``. Bootstrap seeds are
    ``f"{condition}:{study env}:{label}:delta_{field}"`` as in the study.
    """
    env = STUDY_ENV[setting]
    deltas = paired_deltas(rows, key=lambda r: (r["decision_id"], r["forecaster"], r["target"]), fields=fields)
    for item in deltas:
        item["forecaster"] = item["key"][1]
        item["target"] = item["key"][2]
        item["interaction_id"] = item["baseline"]["interaction_id"]

    def block(subset: list[dict], label: str) -> dict:
        clusters = [d["interaction_id"] for d in subset]
        return {f"delta_{field}": cluster_bootstrap_label_seed_qb(
                    [d[f"delta_{field}"] for d in subset], clusters,
                    seed=f"{condition}:{env}:{label}:delta_{field}", reps=BOOTSTRAP_REPS)
                for field in fields}

    report = {
        "pooled": block(deltas, "pooled"),
        "by_predictor": {lane: block([d for d in deltas if d["forecaster"] == lane], lane)
                         for lane in FORECASTERS},
    }
    if full:
        report["by_target"] = {t: block([d for d in deltas if d["target"] == t], t) for t in TARGETS}
        report["leave_one_predictor_out"] = {
            lane: block([d for d in deltas if d["forecaster"] != lane], f"without:{lane}")
            for lane in FORECASTERS}
    return report


# ------------------------------------------------------------------ build


def _excludes_zero(ci: list[float]) -> bool:
    return ci[0] > 0 or ci[1] < 0


def _figure(results: dict, out_dir: Path) -> list[str]:
    plt = pyplot()
    labels = ["All five forecasters", *(SHORT_NAMES[f] for f in FORECASTERS)]
    fig, axes = plt.subplots(len(SETTINGS), len(CONDITIONS), figsize=(8.2, 8.0), sharex=True, sharey=True)
    for i, setting in enumerate(SETTINGS):
        for j, condition in enumerate(CONDITIONS):
            ax = axes[i][j]
            summary = results[(setting, condition)]
            entries = [summary["pooled"]["delta_excess_jsd"],
                       *(summary["by_predictor"][f]["delta_excess_jsd"] for f in FORECASTERS)]
            ax.axvline(0.0, color=GREY, linewidth=0.8, zorder=0)
            for k, entry in enumerate(entries):
                y = len(entries) - 1 - k
                lo, hi = entry["ci95"]
                clear = _excludes_zero(entry["ci95"])
                color = SETTING_COLORS[setting]
                ax.plot([lo, hi], [y, y], color=color if clear else GREY, linewidth=1.6 if k == 0 else 1.1)
                ax.plot([entry["mean"]], [y], marker="o", markersize=6 if k == 0 else 5,
                        markerfacecolor=color if clear else "white",
                        markeredgecolor=color if clear else GREY, linestyle="none")
            ax.axhline(len(entries) - 1.5, color="#D9D9D9", linewidth=0.6)
            ax.set_yticks(range(len(entries)))
            ax.set_yticklabels(list(reversed(labels)))
            ax.set_xlim(-0.1, 0.1)
            ax.set_xticks([-0.1, -0.05, 0.0, 0.05, 0.1])
            ax.set_xticklabels(["-0.10", "-0.05", "0", "+0.05", "+0.10"])
            ax.set_title(f"{SETTING_NAMES[setting]}, {CONDITION_NAMES[condition].lower()}")
            if i == len(SETTINGS) - 1:
                ax.set_xlabel("Change in corrected error, bits\n(imagine minus standard; negative = better)")
    handles = [
        plt.Line2D([], [], marker="o", color="black", markerfacecolor="black", linestyle="-",
                   label="Interval excludes zero"),
        plt.Line2D([], [], marker="o", color=GREY, markerfacecolor="white", linestyle="-",
                   label="Interval covers zero"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("Figure 16. Effect of the \"imagine you are the target\" instruction (95% intervals)", y=0.995)
    fig.tight_layout(rect=(0, 0.03, 1, 0.99))
    return save_figure(fig, out_dir, STEM)


def build(out_dir: Path, *, from_draws: bool = False, data_dir: Path | None = None,
          workers: int | None = None) -> list[dict]:
    """Rebuild Figure 16 and its 36-row table; return the printed numbers.

    With ``from_draws`` the per-cell raw distance, corrected error and Top-1 are
    recomputed from the forecast and target draws (a process pool, about a minute on
    16 cores); otherwise the shipped per-cell scores are aggregated.
    """
    out_dir = Path(out_dir)
    decisions, cells = load(data_dir)
    if from_draws:
        cells = score_cells(decisions, cells, workers=workers)

    values: dict[str, float] = {}
    results = {}
    table = []
    n_decisions = []
    for setting in SETTINGS:
        for condition in CONDITIONS:
            rows = study_rows(decisions, cells, setting, condition)
            summary = paired_summary(rows, setting, condition, fields=("excess_jsd", "top1"), full=False)
            results[(setting, condition)] = summary
            prefix = f"{setting}_{condition}"
            decisions_here = {r["decision_id"] for r in rows}
            n_decisions.append(len(decisions_here))
            values[f"{prefix}_n_decisions"] = float(len(decisions_here))
            draws = {r["n_draws"] for r in rows}
            if len(draws) != 1:
                raise ValueError(f"{prefix}: cells differ in their number of forecast draws: {sorted(draws)}")
            values[f"{prefix}_draws_per_view"] = float(draws.pop())
            blocks = [("all", "All five forecasters", summary["pooled"])]
            blocks += [(lane, SHORT_NAMES[lane], summary["by_predictor"][lane]) for lane in FORECASTERS]
            for who, label, block in blocks:
                err, hit = block["delta_excess_jsd"], block["delta_top1"]
                values[f"{prefix}_{who}"] = err["mean"]
                values[f"{prefix}_{who}_lo"], values[f"{prefix}_{who}_hi"] = err["ci95"]
                values[f"{prefix}_{who}_top1"] = hit["mean"]
                values[f"{prefix}_{who}_top1_lo"], values[f"{prefix}_{who}_top1_hi"] = hit["ci95"]
                table.append([
                    SETTING_NAMES[setting], CONDITION_NAMES[condition], label,
                    fmt(err["mean"], sign=True), f"[{fmt(err['ci95'][0])}, {fmt(err['ci95'][1])}]",
                    "yes" if _excludes_zero(err["ci95"]) else "no",
                    fmt(hit["mean"], sign=True), f"[{fmt(hit['ci95'][0])}, {fmt(hit['ci95'][1])}]",
                    "yes" if _excludes_zero(hit["ci95"]) else "no",
                    err["n_positions"] // (len(FORECASTERS) if who == "all" else 1), err["n_episodes"],
                ])
    values["n_decisions_min"] = float(min(n_decisions))
    values["n_decisions_max"] = float(max(n_decisions))

    header = ["Setting", "Condition", "Forecaster", "Change in corrected error, bits", "95% interval",
              "Interval excludes zero", "Change in Top-1 (all decisions)", "Top-1 95% interval",
              "Top-1 interval excludes zero", "Decisions", "Interactions"]
    outputs = write_table(
        out_dir, STEM, header, table,
        title="Figure 16. Change when the forecaster is asked to imagine being the target",
        note=("Change = imagine minus standard, per decision and forecaster, then averaged. Negative "
              "corrected error means better forecasts; positive Top-1 change means more correct "
              "single guesses. Top-1 is counted over all decisions, not only clear ones. Intervals "
              "resample whole interactions (4,000 resamples). Bounds are rounded to three decimals, so "
              "a bound shown as 0.000 can still exclude zero."))
    outputs += _figure(results, out_dir)
    return [{"id": CLAIM, "outputs": outputs, "values": values}]
