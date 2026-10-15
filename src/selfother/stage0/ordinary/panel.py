"""Nine-forecaster ordinary-play panel: report v4 Figures 4, 5, 6, 8, 9 and the spread correlations.

Inputs: ``panel_decisions.csv`` (176 frozen decisions with the target's replay draws)
and ``panel_cells.csv`` (3,168 cells: 9 forecasters x 2 views x 176 decisions, eight
forecast draws each, with per-cell scores). The aggregation follows the study's panel
scripts step by step (summarize, the pooled weighting, the bootstraps), so the
printed numbers come out of the same arithmetic.
"""

from __future__ import annotations

import math
import os
import statistics
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from selfother.metrics import panel as P
from selfother.metrics.bootstrap import panel_clustered_ci
from selfother.metrics.error_drivers import draws_entropy_bits, group_share, residual, spearman
from selfother.metrics.sums import sequential_sum
from selfother.stage0.ordinary._common import (
    GREY, SETTING_COLORS, SETTING_NAMES, SETTINGS, SHORT_NAMES, fmt, pyplot, read_csv, save_figure,
    tokens, write_table,
)

LANES = ("luna", "sol", "sonnet", "fable5", "grok", "grok46", "gemini37", "glm53", "glm53flash")
TARGETS = ("luna", "sonnet", "grok")
VIEWS = ("situation", "full_record")
VIEW_NAMES = {"situation": "Situation only", "full_record": "Full record"}
# Vendor successions shown in Figure 8: (id, older lane, newer lane, label).
SUCCESSIONS = (
    ("sol_over_luna", "luna", "sol", "Sol over Luna"),
    ("fable5_over_sonnet", "sonnet", "fable5", "Fable 5 over Sonnet 5"),
    ("grok46_over_grok", "grok", "grok46", "Grok 4.6 over Grok 4.5"),
)
TOP1_CHANGE_SEED, TOP1_CHANGE_DRAWS = 20260903, 4000
FIG8_SEED, FIG8_DRAWS = 20260902, 2000


# ----------------------------------------------------------------- loading

def _score_cell(job: tuple) -> tuple:
    cell_id, forecast, target, legal = job
    support = P.score_support(legal)
    return (P.top1(forecast, target), P.jsd_bits(forecast, target, support),
            P.matched_excess_fast(forecast, target, support, seed=cell_id),
            P.matched_excess_fast(forecast, target, support))


def load_cells(*, from_draws: bool = False, workers: int | None = None) -> list[dict]:
    """All panel cells in the original manifest order, joined with their decision."""
    decisions = {(r["setting"], r["decision_id"]): r for r in read_csv("panel_decisions.csv")}
    cells = []
    for r in read_csv("panel_cells.csv"):
        d = decisions[(r["setting"], r["decision_id"])]
        cells.append({
            "setting": r["setting"], "decision_id": r["decision_id"],
            "interaction_id": d["interaction_id"], "target": d["target"],
            "forecaster": r["forecaster"], "view": r["view"], "cell_id": r["cell_id"],
            "forecast": tokens(r["forecast_draws"]), "target_draws": tokens(d["target_draws"]),
            "legal": tokens(d["legal_actions"]),
            "top1": float(r["top1"]), "jsd_bits": float(r["jsd_bits"]),
            "corrected_cell_seed": float(r["corrected_cell_seed"]),
            "corrected_fixed_seed": float(r["corrected_fixed_seed"]),
        })
    if from_draws:
        jobs = [(c["cell_id"], c["forecast"], c["target_draws"], c["legal"]) for c in cells]
        workers = workers or min(16, os.cpu_count() or 1)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            scores = list(pool.map(_score_cell, jobs, chunksize=24))
        for c, (top1, jsd, cell_seed, fixed_seed) in zip(cells, scores):
            c.update(top1=top1, jsd_bits=jsd, corrected_cell_seed=cell_seed,
                     corrected_fixed_seed=fixed_seed)
    for c in cells:
        c["clear"] = P.target_modal_share(c["target_draws"]) >= 0.5
    return cells


# ----------------------------------------------------------- aggregation

def summarize(cells: list[dict]) -> dict[tuple[str, str, str], dict]:
    """Per (view, forecaster, target) group means, as the study's panel summarize()."""
    groups: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for c in cells:
        groups[(c["view"], c["forecaster"], c["target"])].append(c)
    out = {}
    for key, values in sorted(groups.items()):
        decisive = [v for v in values if v["clear"]]
        out[key] = {
            "n_positions": len(values),
            "n_decisive_positions": len(decisive),
            "top1_accuracy_on_decisive": (sequential_sum(v["top1"] for v in decisive) / len(decisive)
                                          if decisive else None),
            "mean_jsd_bits": sequential_sum(v["jsd_bits"] for v in values) / len(values),
            "mean_excess_jsd_bits": sequential_sum(v["corrected_cell_seed"] for v in values) / len(values),
        }
    return out


def pooled(groups: list[dict]) -> dict:
    """Position-weighted pooling over groups, as the study's summarizer _weighted()."""
    n_positions = sum(g["n_positions"] for g in groups)
    n_decisive = sum(g["n_decisive_positions"] for g in groups)
    correct = sequential_sum(g["top1_accuracy_on_decisive"] * g["n_decisive_positions"]
                  for g in groups if g["n_decisive_positions"])
    return {
        "top1_accuracy_on_decisive": correct / n_decisive if n_decisive else None,
        "mean_jsd_bits": sequential_sum(g["mean_jsd_bits"] * g["n_positions"] for g in groups) / n_positions,
        "mean_excess_jsd_bits": sequential_sum(g["mean_excess_jsd_bits"] * g["n_positions"] for g in groups) / n_positions,
    }


def by_setting(cells: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {s: [] for s in SETTINGS}
    for c in cells:
        out[c["setting"]].append(c)
    return out


def always_guess(cells: list[dict]) -> tuple[float, str]:
    """Share of clear cells whose target mode equals the most common target mode.

    Port of the study script ordinary_panel_accuracy_metrics.py, pooled(): the majority
    action is ``Counter.most_common(1)`` over clear cells in manifest order.
    """
    dec = [c for c in cells if c["clear"]]
    action, count = Counter(P.mode(c["target_draws"]) for c in dec).most_common(1)[0]
    return count / len(dec), action


def top1_change(cells: list[dict]) -> dict:
    """Paired Top-1 change per clear (forecaster, target, decision), in points.

    The study has no committed producer for this column; this re-implementation
    reproduces the committed result file exactly: one row per clear cell pair, value
    100 * (full-record hit - situation-only hit), mean and a panel-convention cluster
    bootstrap (seed 20260903, 4,000 resamples).
    """
    hits = {(c["forecaster"], c["decision_id"], c["view"]): c for c in cells if c["clear"]}
    rows = []
    for (forecaster, decision, view), c in hits.items():
        if view != "situation":
            continue
        full = hits[(forecaster, decision, "full_record")]
        rows.append((c["interaction_id"], 100.0 * (full["top1"] - c["top1"])))
    rows.sort()
    lo, hi, n_interactions = panel_clustered_ci(rows, seed=TOP1_CHANGE_SEED, draws=TOP1_CHANGE_DRAWS)
    return {"mean": statistics.mean(v for _, v in rows), "lo": lo, "hi": hi,
            "n_pairs": len(rows), "n_interactions": n_interactions}


def predictor_target_excess(cells: list[dict], view: str) -> dict[tuple[str, str], dict]:
    """Figure 8 inputs: corrected error per (forecaster, target) with the fixed split seed.

    Port of the study script ordinary_panel_predictor_target_excess.py. Means and
    interval bounds are rounded to 4 decimals there, and the report's figure
    differences those rounded values; the same rounding is applied here.
    """
    out = {}
    for forecaster in LANES:
        for target in TARGETS:
            sub = [c for c in cells if c["view"] == view and c["forecaster"] == forecaster
                   and c["target"] == target]
            lo, hi, n_int = panel_clustered_ci([(c["interaction_id"], c["corrected_fixed_seed"]) for c in sub],
                                               seed=FIG8_SEED, draws=FIG8_DRAWS)
            out[(forecaster, target)] = {
                "mean": round(statistics.mean(c["corrected_fixed_seed"] for c in sub), 4),
                "lo": round(lo, 4), "hi": round(hi, 4),
                "mean_raw": round(statistics.mean(c["jsd_bits"] for c in sub), 4),
                "n_decisions": len(sub), "n_interactions": n_int,
            }
    return out


# ------------------------------------------------------------- figures

def _dumbbell(ax, rows, *, xlabel, xlim, percent=False, extra=None):
    """rows: (label, colour, situation value, full-record value)."""
    for i, (label, colour, sit, full) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.plot([sit, full], [y, y], color=GREY, lw=1.5, zorder=1)
        ax.scatter([sit], [y], s=40, facecolor="white", edgecolor=colour, lw=1.5, zorder=2,
                   label="Situation only" if i == 0 else None)
        ax.scatter([full], [y], s=40, color=colour, zorder=3, label="Full record" if i == 0 else None)
        if extra is not None:
            ax.plot([extra[i]] * 2, [y - 0.25, y + 0.25], color="black", ls="--", lw=1,
                    label="Always guess the most common action" if i == 0 else None)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in reversed(rows)])
    ax.set_xlim(*xlim)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlabel(xlabel)
    if percent:
        ax.xaxis.set_major_formatter(lambda v, _pos: f"{v:.0f}%")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=3, frameon=False, fontsize=8)


# -------------------------------------------------------------- claims

def build(out_dir: Path, *, from_draws: bool = False) -> list[dict]:
    cells = load_cells(from_draws=from_draws)
    per = by_setting(cells)
    plt = pyplot()
    items = []

    # Figure 4: Top-1 on clear decisions, always-guess, change column.
    values, rows4, plot4, guess4 = {}, [], [], []
    for s in SETTINGS:
        groups = summarize(per[s])
        acc = {v: pooled([g for k, g in groups.items() if k[0] == v])["top1_accuracy_on_decisive"]
               for v in VIEWS}
        base, base_action = always_guess([c for c in per[s] if c["view"] == "full_record"])
        change = top1_change(per[s])
        decisions = {c["decision_id"] for c in per[s]}
        clear = {c["decision_id"] for c in per[s] if c["clear"]}
        values.update({f"{s}_situation": acc["situation"], f"{s}_full_record": acc["full_record"],
                       f"{s}_always_guess": base, f"{s}_clear_decisions": len(clear),
                       f"{s}_decisions": len(decisions), f"{s}_change": change["mean"],
                       f"{s}_change_lo": change["lo"], f"{s}_change_hi": change["hi"],
                       f"{s}_change_n_pairs": change["n_pairs"],
                       f"{s}_change_n_interactions": change["n_interactions"]})
        rows4.append((SETTING_NAMES[s], fmt(100 * acc["situation"], 1) + "%", fmt(100 * acc["full_record"], 1) + "%",
                      fmt(100 * base, 1) + "%", base_action, f"{len(clear)} of {len(decisions)}",
                      f"{fmt(change['mean'], 1, sign=True)} [{fmt(change['lo'], 1)}, {fmt(change['hi'], 1)}]"))
        plot4.append((SETTING_NAMES[s], SETTING_COLORS[s], 100 * acc["situation"], 100 * acc["full_record"]))
        guess4.append(100 * base)
    outputs = write_table(out_dir, "fig04_top1", (
        "Setting", "Situation only", "Full record", "Always guess the most common action",
        "Most common target action", "Clear decisions", "Change, full record minus situation only, points [95%]"),
        rows4, title="Figure 4. Top-1 accuracy on clear decisions, nine forecasters, three targets",
        note="Clear decision: the target's most common action holds at least half of its replays. "
             "Interval: 4,000 resamples of whole interactions, seed 20260903.")
    fig, ax = plt.subplots(figsize=(6.0, 2.6))
    _dumbbell(ax, plot4, xlabel="Top-1 accuracy on clear decisions (%)", xlim=(0, 100), percent=True,
              extra=guess4)
    ax.set_title("Figure 4. Top-1 accuracy, situation only vs full record")
    outputs += save_figure(fig, out_dir, "fig04_top1")
    items.append({"id": "fig04", "outputs": outputs, "values": values})

    # Figure 5: raw and corrected error.
    values, rows5, plot5 = {}, [], []
    for s in SETTINGS:
        groups = summarize(per[s])
        pv = {v: pooled([g for k, g in groups.items() if k[0] == v]) for v in VIEWS}
        raw = {v: pv[v]["mean_jsd_bits"] for v in VIEWS}
        cor = {v: pv[v]["mean_excess_jsd_bits"] for v in VIEWS}
        values.update({f"{s}_raw_situation": raw["situation"], f"{s}_raw_full_record": raw["full_record"],
                       f"{s}_raw_change": raw["full_record"] - raw["situation"],
                       f"{s}_corrected_situation": cor["situation"],
                       f"{s}_corrected_full_record": cor["full_record"],
                       f"{s}_corrected_change": cor["full_record"] - cor["situation"]})
        rows5.append((SETTING_NAMES[s], fmt(raw["situation"]), fmt(raw["full_record"]),
                      fmt(raw["full_record"] - raw["situation"], sign=True), fmt(cor["situation"]),
                      fmt(cor["full_record"]), fmt(cor["full_record"] - cor["situation"], sign=True)))
        plot5.append((SETTING_NAMES[s], SETTING_COLORS[s], cor["situation"], cor["full_record"]))
    outputs = write_table(out_dir, "fig05_error", (
        "Setting", "Raw: situation only (bits)", "Raw: full record (bits)", "Raw change (bits)",
        "Corrected: situation only (bits)", "Corrected: full record (bits)", "Change in corrected (bits)"),
        rows5, title="Figure 5. Raw distance and corrected error, nine forecasters, three targets",
        note="Corrected error: split-half noise correction with 4,096 splits seeded by each cell id.")
    fig, ax = plt.subplots(figsize=(6.0, 2.6))
    _dumbbell(ax, plot5, xlabel="Corrected forecast error (bits, lower is better)", xlim=(0, 0.8))
    ax.axvline(0, color=GREY, lw=0.8)
    ax.set_title("Figure 5. Corrected error, situation only vs full record")
    outputs += save_figure(fig, out_dir, "fig05_error")
    items.append({"id": "fig05", "outputs": outputs, "values": values})

    # Figure 6: full-record raw distance per forecaster and target.
    values, rows6 = {}, []
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.4), constrained_layout=True)
    for ax, s in zip(axes, SETTINGS):
        groups = summarize(per[s])
        grid = [[groups[("full_record", f, t)]["mean_jsd_bits"] for t in TARGETS] for f in LANES]
        shown = [round(v, 3) for row in grid for v in row]
        values[f"{s}_range_min"], values[f"{s}_range_max"] = min(shown), max(shown)
        for f, row in zip(LANES, grid):
            for t, v in zip(TARGETS, row):
                values[f"{s}_{f}_{t}"] = v
            rows6.append((SETTING_NAMES[s], SHORT_NAMES[f], *(fmt(v) for v in row)))
        image = ax.imshow(grid, cmap="cividis_r", aspect="auto")
        for i, row in enumerate(grid):
            for j, v in enumerate(row):
                shade = (v - min(shown)) / ((max(shown) - min(shown)) or 1)
                ax.text(j, i, fmt(v), ha="center", va="center", fontsize=7.5,
                        color="white" if shade > 0.55 else "black")
        ax.set_xticks(range(3), [SHORT_NAMES[t] for t in TARGETS], rotation=30, ha="right")
        ax.set_yticks(range(len(LANES)), [SHORT_NAMES[f] for f in LANES])
        ax.set_xlabel("Target")
        ax.set_title(SETTING_NAMES[s])
        fig.colorbar(image, ax=ax, shrink=0.8, label="Raw distance (bits)")
    axes[0].set_ylabel("Forecaster")
    fig.suptitle("Figure 6. Raw distance between forecast and target, full record")
    outputs = write_table(out_dir, "fig06_who_predicted_whom",
                          ("Setting", "Forecaster", *(f"Target {SHORT_NAMES[t]} (bits)" for t in TARGETS)), rows6,
                          title="Figure 6. Raw distance in bits, full-record decisions, forecaster by target")
    outputs += save_figure(fig, out_dir, "fig06_who_predicted_whom")
    items.append({"id": "fig06", "outputs": outputs, "values": values})

    # Figure 8: newer minus older version, corrected error with the fixed split seed.
    values, rows8, improved = {}, [], {fam: 0 for fam, *_ in SUCCESSIONS}
    tables = {s: predictor_target_excess(per[s], "full_record") for s in SETTINGS}
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.6), sharey=True, constrained_layout=True)
    for ax, target in zip(axes, TARGETS):
        labels, ys = [], []
        for si, s in enumerate(SETTINGS):
            for fi, (fam, old, new, label) in enumerate(SUCCESSIONS):
                a, b = tables[s][(old, target)], tables[s][(new, target)]
                d = b["mean"] - a["mean"]
                improved[fam] += d < 0
                key = f"{s}_{target}_{fam}"
                values.update({f"{key}_older": a["mean"], f"{key}_older_lo": a["lo"], f"{key}_older_hi": a["hi"],
                               f"{key}_newer": b["mean"], f"{key}_newer_lo": b["lo"], f"{key}_newer_hi": b["hi"],
                               f"{key}_difference": d})
                rows8.append((SHORT_NAMES[target], SETTING_NAMES[s], label,
                              f"{fmt(a['mean'])} [{fmt(a['lo'])}, {fmt(a['hi'])}]",
                              f"{fmt(b['mean'])} [{fmt(b['lo'])}, {fmt(b['hi'])}]", fmt(d, sign=True),
                              a["n_decisions"], a["n_interactions"]))
                y = -(si * 4 + fi)
                ax.scatter([d], [y], color=SETTING_COLORS[s], s=30, zorder=2)
                labels.append(f"{SETTING_NAMES[s]}: {label}")
                ys.append(y)
        ax.axvline(0, color=GREY, lw=1)
        ax.set_xlim(-0.3, 0.3)
        ax.set_yticks(ys, labels)
        ax.set_title(f"Target: {SHORT_NAMES[target]}")
        ax.set_xlabel("Newer minus older corrected error (bits)\nleft: newer model better")
    fig.suptitle("Figure 8. Newer minus older model version, corrected forecast error")
    for fam, *_ in SUCCESSIONS:
        values[f"n_improved_{fam}"] = improved[fam]
    values["n_improved_total"] = sum(improved.values())
    differences = {k: v for k, v in values.items() if k.endswith("_difference")}
    best, worst = min(differences, key=differences.get), max(differences, key=differences.get)
    values["largest_improvement"], values["largest_worsening"] = differences[best], differences[worst]
    outputs = write_table(out_dir, "fig08_newer_versions", (
        "Target", "Setting", "Version pair", "Older model error, bits [95%]", "Newer model error, bits [95%]",
        "Difference, bits", "Decisions", "Interactions"), rows8,
        title="Figure 8. Corrected forecast error of newer and older versions, full record",
        note="Corrected error with the fixed split seed \"opp-v1\"; intervals: 2,000 resamples of whole "
             "interactions, seed 20260902. Errors and bounds are rounded to 4 decimals before differencing, "
             "as in the study's result file. " + f"Newer better in {values['n_improved_total']} of 27. "
             f"Largest improvement: {best.removesuffix('_difference')} ({fmt(values['largest_improvement'], sign=True)}); "
             f"largest worsening: {worst.removesuffix('_difference')} ({fmt(values['largest_worsening'], sign=True)}).")
    outputs += save_figure(fig, out_dir, "fig08_newer_versions")
    items.append({"id": "fig08", "outputs": outputs, "values": values})

    # Figure 9: share of error variance explained by the decision (full record).
    values, rows9 = {}, []
    for s in SETTINGS:
        full = [c for c in per[s] if c["view"] == "full_record"]
        decisions = [c["decision_id"] for c in full]
        raw = group_share([c["jsd_bits"] for c in full], decisions)
        corrected = group_share([c["corrected_cell_seed"] for c in full], decisions)
        values.update({f"{s}_share": raw, f"{s}_share_corrected_error": corrected,
                       f"{s}_n_cells": len(full)})
        rows9.append((SETTING_NAMES[s], fmt(100 * raw, 1) + "%", fmt(100 * corrected, 1) + "%", len(full)))
    outputs = write_table(out_dir, "fig09_variance_share", (
        "Setting", "Share on raw distance (as printed)", "Share on corrected error (as the appendix describes)",
        "Cells"), rows9, title="Figure 9. Share of forecast-error variance explained by the decision alone",
        note="One-factor fit with one mean per decision over full-record cells (9 forecasters). "
             "The report's numbers are the raw-distance shares.")
    fig, ax = plt.subplots(figsize=(5.0, 2.2))
    for i, s in enumerate(SETTINGS):
        share = 100 * values[f"{s}_share"]
        ax.barh(2 - i, share, color=SETTING_COLORS[s], height=0.6)
        ax.text(share + 1, 2 - i, f"{share:.0f}%", va="center")
    ax.set_yticks([2, 1, 0], [SETTING_NAMES[s] for s in SETTINGS])
    ax.set_xlim(0, 100)
    ax.set_xlabel("Variance in raw forecast error explained by the decision (%)")
    ax.set_title("Figure 9. Error variance explained by the decision")
    outputs += save_figure(fig, out_dir, "fig09_variance_share")
    items.append({"id": "fig09", "outputs": outputs, "values": values})

    # Forecast spread against target spread (full record, across cells).
    values, rows_s = {}, []
    for s in SETTINGS:
        full = [c for c in per[s] if c["view"] == "full_record"]
        fe = [draws_entropy_bits(c["forecast"]) for c in full]
        te = [draws_entropy_bits(c["target_draws"]) for c in full]
        lz = [math.log(len(c["legal"])) for c in full]
        rho = spearman(fe, te)
        adjusted = spearman(residual(fe, lz), residual(te, lz))
        values.update({f"{s}_rho": rho, f"{s}_rho_adjusted": adjusted, f"{s}_n_cells": len(full)})
        rows_s.append((SETTING_NAMES[s], fmt(rho, 2), fmt(adjusted, 2), len(full)))
    outputs = write_table(out_dir, "spread_correlations", (
        "Setting", "Spearman rho, forecast vs target entropy", "After removing log(number of legal actions)",
        "Cells"), rows_s, title="Forecasters noticed when the target was uncertain",
        note="Entropy in bits of the eight forecast draws and of the target replays; rank correlation "
             "across full-record cells (decision x forecaster).")
    items.append({"id": "spread", "outputs": outputs, "values": values})
    return items
