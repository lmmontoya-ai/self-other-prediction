"""Report v4 Figure 7: how alike two models' own actions were at the same decisions.

(a) For each setting, a 5 x 3 matrix: rows are the five models that both acted and
forecast, columns the three targets. Each cell is the mean, over shared decisions, of the
Dirichlet-smoothed Jensen-Shannon distance (bits) between the two models' own replayed
actions, with a 95% interval that resamples whole interactions (4,000 resamples, seed 41).
Office uses one bank where all five models were replayed at the same 60 positions. In
Contracting and Engineering the three original models come from the Figure 3 replay bank
and the two newer models from a separate, smaller bank of positions where only the
incumbent mover has target draws.

(b) Office only: the same distance against the forecast error of a separate five-forecaster
study (ordered view, 8 forecasts per cell, smoothed distance to the mover's 32 own draws),
one mark per forecaster and target, with the Spearman rank correlation over the 12 pairs
of different models. Each forecast error averages the 12 positions where that target
moved; the distance averages all 60 positions.

Inputs: ``fig07_own_actions.csv``, ``fig03_replay_bank.csv`` (trio banks of Contracting
and Engineering), ``fig07_distance.csv`` and ``fig07_office_forecasts.csv``.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path

from selfother.metrics.distinctness import clustered_ci_025b_975b_minus1, rounded_mean
from selfother.metrics.similarity import raw_jsd, smoothed_jsd_counts, spearman
from selfother.stage0.ordinary._common import (GREY, SETTING_COLORS, SETTING_NAMES, SETTINGS,
                                               SHORT_NAMES, fmt, pyplot, read_csv, save_figure,
                                               tokens, write_table)

FORECASTERS = ("luna", "sonnet", "grok", "gemini37", "glm53")
TARGETS = ("luna", "sonnet", "grok")
NEWER = ("gemini37", "glm53")
TRIO_PAIRS = (("luna", "sonnet"), ("luna", "grok"), ("sonnet", "grok"))
MIN_DRAWS = 16


def load_banks(data_dir: Path | None = None) -> dict[tuple[str, str], list[dict]]:
    """Own-action banks keyed by (setting, bank): ``five`` (Office), ``trio`` and ``newer``."""
    banks: dict[tuple[str, str], dict[str, dict]] = defaultdict(dict)
    sources = [(r["setting"], r["bank"], r) for r in read_csv("fig07_own_actions.csv", data_dir)]
    sources += [(r["setting"], "trio", r) for r in read_csv("fig03_replay_bank.csv", data_dir)
                if r["setting"] != "office"]
    for setting, bank, r in sources:
        d = banks[(setting, bank)].setdefault(r["decision_id"], {
            "decision_id": r["decision_id"], "interaction_id": r["interaction_id"],
            "legal": tokens(r["legal_actions"]), "mover": r.get("mover", ""), "draws": {}})
        d["draws"][r["model"]] = tokens(r["draws"])
    return {k: list(v.values()) for k, v in banks.items()}


def bank_pairs(bank: str) -> list[tuple[str, str]]:
    """The (row model, target) pairs a bank supplies."""
    if bank == "trio":
        return list(TRIO_PAIRS)
    if bank == "newer":
        return [(f, t) for f in NEWER for t in TARGETS]
    return list(TRIO_PAIRS) + [(f, t) for f in NEWER for t in TARGETS]


def distances_from_draws(banks: dict[tuple[str, str], list[dict]]) -> list[dict]:
    """Per-decision smoothed raw distance for every pair a bank supplies."""
    rows = []
    for setting in SETTINGS:
        for bank in (("five",) if setting == "office" else ("trio", "newer")):
            for d in banks[(setting, bank)]:
                for f, t in bank_pairs(bank):
                    df, dt = d["draws"].get(f) or [], d["draws"].get(t) or []
                    if len(df) < MIN_DRAWS or len(dt) < MIN_DRAWS:
                        continue
                    rows.append({"setting": setting, "bank": bank, "decision_id": d["decision_id"],
                                 "interaction_id": d["interaction_id"], "model_a": f, "model_b": t,
                                 "distance_bits": raw_jsd(df, dt, d["legal"])})
    return rows


def errors_from_draws(banks: dict[tuple[str, str], list[dict]], data_dir: Path | None = None) -> list[dict]:
    """Office forecast error per cell: smoothed distance from the forecast counts to the
    mover's own 32 draws at that position."""
    office = {d["decision_id"]: d for d in banks[("office", "five")]}
    rows = []
    for r in read_csv("fig07_office_forecasts.csv", data_dir):
        d = office[r["decision_id"]]
        counts = {k: int(v) for k, v in (pair.rsplit(":", 1) for pair in tokens(r["forecast_counts"]))}
        rows.append({**r, "error_bits": smoothed_jsd_counts(counts, Counter(d["draws"][r["target"]]), d["legal"])})
    return rows


def _cell(rows: list[tuple[str, float]]) -> dict:
    ci, n_clusters = clustered_ci_025b_975b_minus1(rows)
    return {"mean": rounded_mean(v for _, v in rows), "lo": ci[0], "hi": ci[1], "n": len(rows),
            "n_interactions": n_clusters}


def matrices(distances: list[dict]) -> dict[str, dict[tuple[str, str], dict]]:
    """setting -> (row model, target) -> cell (self cells omitted)."""
    groups: dict[tuple, list] = defaultdict(list)
    for r in distances:
        groups[(r["setting"], r["bank"], r["model_a"], r["model_b"])].append(
            (r["interaction_id"], float(r["distance_bits"])))
    out: dict[str, dict] = {}
    for s in SETTINGS:
        cells: dict[tuple[str, str], dict] = {}
        computed: dict[tuple, dict] = {}
        for f in FORECASTERS:
            for t in TARGETS:
                if f == t:
                    continue
                bank = "five" if s == "office" else ("trio" if f in TARGETS else "newer")
                key = (s, bank, f, t) if (s, bank, f, t) in groups else (s, bank, t, f)
                if key not in computed:
                    computed[key] = {**_cell(groups[key]), "bank": bank}
                cells[(f, t)] = computed[key]
        out[s] = cells
    return out


def _span(values: list[int]) -> tuple[int, int]:
    return min(values), max(values)


def _heatmaps(mats: dict, out_dir: Path) -> list[str]:
    plt = pyplot()
    import matplotlib.colors as mcolors

    fig, axes = plt.subplots(1, 3, figsize=(11, 4.2))
    for ax, s in zip(axes, SETTINGS):
        cells = mats[s]
        vals = [c["mean"] for c in cells.values()]
        norm = mcolors.Normalize(vmin=min(vals), vmax=max(vals))
        cmap = plt.get_cmap("Greys")
        for i, f in enumerate(FORECASTERS):
            for j, t in enumerate(TARGETS):
                if f == t:
                    ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor="white", edgecolor=GREY,
                                               hatch="//", linewidth=0.5))
                    ax.text(j, i, "self", ha="center", va="center", color=GREY, fontsize=8)
                    continue
                c = cells[(f, t)]
                level = 0.15 + 0.7 * norm(c["mean"])
                ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor=cmap(level), edgecolor="white"))
                ax.text(j, i, f"{c['mean']:.3f}\n[{c['lo']:.2f}, {c['hi']:.2f}]", ha="center", va="center",
                        fontsize=7.5, color="white" if level > 0.55 else "black")
        if s != "office":
            ax.axhline(2.5, color=SETTING_COLORS[s], linewidth=2)
        ax.set_xlim(-0.5, 2.5)
        ax.set_ylim(4.5, -0.5)
        ax.set_xticks(range(3))
        ax.set_xticklabels([SHORT_NAMES[t] for t in TARGETS])
        ax.set_yticks(range(5))
        ax.set_yticklabels([SHORT_NAMES[f] for f in FORECASTERS])
        ax.set_xlabel("Target")
        ax.set_title(f"{SETTING_NAMES[s]} ({min(vals):.2f} to {max(vals):.2f} bits)", color=SETTING_COLORS[s])
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("Model replayed in the target's seat")
    fig.suptitle("Figure 7(a). Distance between two models' own actions, bits (darker = more different; "
                 "each panel has its own scale; rule separates banks)", fontsize=9)
    fig.tight_layout()
    return save_figure(fig, out_dir, "fig07a_own_action_distance")


def _scatter(points: list[dict], rho: float, out_dir: Path) -> list[str]:
    plt = pyplot()
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    shape = {"luna": "o", "sonnet": "s", "grok": "^"}
    color = SETTING_COLORS["office"]
    for t in TARGETS:
        for p in (p for p in points if p["target"] == t):
            ax.scatter(p["distance"], p["error"], marker=shape[t], s=40,
                       facecolors="none" if p["self"] else color, edgecolors=color, linewidths=1.2)
        ax.scatter([], [], marker=shape[t], color=color, label=f"forecast of {SHORT_NAMES[t]}")
    ax.scatter([], [], marker="o", facecolors="none", edgecolors=color, label="hollow: a model forecasting itself")
    ax.set_xlabel("Distance between the two models' own actions (bits)")
    ax.set_ylabel("Forecast error (bits)")
    ax.set_xlim(left=-0.012)
    ax.set_title(f"Figure 7(b). Office: Spearman rho over the 12 pairs of different models = {rho:+.2f}",
                 fontsize=9)
    ax.legend(fontsize=7, frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    fig.tight_layout()
    return save_figure(fig, out_dir, "fig07b_office_distance_vs_error")


def build(out_dir: Path, *, from_draws: bool = False) -> list[dict]:
    """Rebuild Figure 7(a) and 7(b) (tables, figures and printed values)."""
    out_dir = Path(out_dir)
    if from_draws:
        banks = load_banks()
        distances = distances_from_draws(banks)
        forecasts = errors_from_draws(banks)
    else:
        distances = read_csv("fig07_distance.csv")
        forecasts = read_csv("fig07_office_forecasts.csv")
    mats = matrices(distances)

    values_a: dict[str, float] = {}
    rows_a = []
    for s in SETTINGS:
        cells = mats[s]
        for f in FORECASTERS:
            for t in TARGETS:
                if f == t:
                    rows_a.append([SETTING_NAMES[s], SHORT_NAMES[f], SHORT_NAMES[t], "self", "", "", "", "", ""])
                    continue
                c = cells[(f, t)]
                values_a[f"{s}_{f}_{t}"] = c["mean"]
                values_a[f"{s}_{f}_{t}_lo"] = c["lo"]
                values_a[f"{s}_{f}_{t}_hi"] = c["hi"]
                rows_a.append([SETTING_NAMES[s], SHORT_NAMES[f], SHORT_NAMES[t], c["bank"], fmt(c["mean"], 4),
                               fmt(c["lo"], 4), fmt(c["hi"], 4), c["n"], c["n_interactions"]])
        means = [c["mean"] for c in cells.values()]
        values_a[f"{s}_range_min"] = min(means)
        values_a[f"{s}_range_max"] = max(means)
        trio_n = _span([c["n"] for (f, _), c in cells.items() if f in TARGETS])
        newer_n = _span([c["n"] for (f, _), c in cells.items() if f in NEWER])
        if trio_n[0] != trio_n[1]:
            raise ValueError(f"{s}: trio cells rest on different numbers of decisions")
        values_a[f"{s}_n_decisions_trio"] = float(trio_n[0])
        values_a[f"{s}_n_decisions_newer_min"] = float(newer_n[0])
        values_a[f"{s}_n_decisions_newer_max"] = float(newer_n[1])
    outputs_a = write_table(
        out_dir, "fig07a_own_action_distance",
        ["setting", "row_model", "target", "bank", "distance_bits", "ci_low", "ci_high", "n_decisions",
         "n_interactions"], rows_a,
        title="Figure 7(a). Distance between own actions, bits",
        note=("Mean over shared decisions of the smoothed Jensen-Shannon distance (alpha = 1/|legal|) "
              "between the two models' own replayed actions. Intervals: 4,000 resamples of whole "
              "interactions, seed 41. Banks: five = Office five-model bank; trio = Figure 3 replay "
              "bank; newer = positions where the newer models and the incumbent mover were replayed."))
    outputs_a += _heatmaps(mats, out_dir)

    errors: dict[tuple[str, str], list] = defaultdict(list)
    for r in forecasts:
        errors[(r["forecaster"], r["target"])].append((r["interaction_id"], float(r["error_bits"])))
    points, values_b, rows_b = [], {}, []
    for f in FORECASTERS:
        for t in TARGETS:
            err = rounded_mean(v for _, v in errors[(f, t)])
            dist = 0.0 if f == t else mats["office"][(f, t)]["mean"]
            points.append({"forecaster": f, "target": t, "distance": dist, "error": err, "self": f == t,
                           "n_error": len(errors[(f, t)])})
            values_b[f"{f}_{t}_distance"] = dist
            values_b[f"{f}_{t}_error"] = err
            n_dist = "" if f == t else mats["office"][(f, t)]["n"]
            rows_b.append([SHORT_NAMES[f], SHORT_NAMES[t], fmt(dist, 4), fmt(err, 4), n_dist,
                           len(errors[(f, t)])])
    others = [p for p in points if not p["self"]]
    rho = spearman([p["distance"] for p in others], [p["error"] for p in others])
    values_b["office_spearman_rho"] = rho
    values_b["office_spearman_n_pairs"] = float(len(others))
    values_b["office_error_n_decisions"] = float(max(p["n_error"] for p in points))
    values_b["office_error_n_decisions_min"] = float(min(p["n_error"] for p in points))
    outputs_b = write_table(
        out_dir, "fig07b_office_distance_vs_error",
        ["forecaster", "target", "distance_bits", "forecast_error_bits", "n_decisions_distance",
         "n_decisions_error"], rows_b,
        title="Figure 7(b). Office: distance between own actions against forecast error",
        note=(f"Spearman rank correlation over the {len(others)} pairs of different models: {rho:+.3f}. "
              "Forecast error: mean smoothed Jensen-Shannon distance from the five-forecaster ordered-view "
              "forecasts to the mover's own draws, over the positions where that target moved."))
    outputs_b += _scatter(points, rho, out_dir)
    return [{"id": "fig07a", "outputs": outputs_a, "values": values_a},
            {"id": "fig07b", "outputs": outputs_b, "values": values_b}]
