"""Report v4 Figure 3: the three acting models chose different actions at the same decisions.

For each setting, every fixed decision of the same-state replay bank carries at least 32
replays of each of GPT-5.6 Luna, Claude Sonnet 5 and Grok 4.5. For every pair of models
the decision scores 1 when their most common actions differ (ties broken alphabetically)
and carries the pair's corrected distance (200-split, Dirichlet-smoothed). Shares and
corrected distances are averaged over decisions with 95% intervals that resample whole
interactions (4,000 resamples, seed 41).

Inputs: ``fig03_replay_bank.csv`` (draws) and ``fig03_pair_scores.csv`` (per-decision
scores). With ``from_draws=True`` the scores are recomputed from the draws.
"""

from __future__ import annotations

import os
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from selfother.metrics.distinctness import (clustered_ci_025b_975b_minus1, corrected_jsd,
                                            modal_action, rounded_mean)
from selfother.stage0.ordinary._common import (GREY, SETTING_COLORS, SETTING_NAMES, SETTINGS,
                                               SHORT_NAMES, fmt, pyplot, read_csv, save_figure,
                                               tokens, write_table)

CLAIM = "fig03"
MODELS = ("luna", "sonnet", "grok")
PAIRS = (("luna", "sonnet"), ("luna", "grok"), ("sonnet", "grok"))
MIN_DRAWS = 16
STUDY_ENV = {"office": "commons", "contracting": "ledger", "engineering": "forge"}
"""Environment names inside the corrected-distance seed (kept from the study)."""


def load_bank(data_dir: Path | None = None) -> dict[str, list[dict]]:
    """Decisions per setting, in stored order: id, interaction, legal actions, draws by model."""
    out: dict[str, dict[str, dict]] = {s: {} for s in SETTINGS}
    for row in read_csv("fig03_replay_bank.csv", data_dir):
        d = out[row["setting"]].setdefault(row["decision_id"], {
            "decision_id": row["decision_id"], "interaction_id": row["interaction_id"],
            "legal": tokens(row["legal_actions"]), "draws": {}})
        d["draws"][row["model"]] = tokens(row["draws"])
    return {s: list(v.values()) for s, v in out.items()}


def score_decision(setting: str, decision: dict) -> list[dict]:
    """Modal actions, modal difference and corrected distance for the three pairs."""
    rows = []
    for a, b in PAIRS:
        da, db = decision["draws"].get(a) or [], decision["draws"].get(b) or []
        if len(da) < MIN_DRAWS or len(db) < MIN_DRAWS:
            continue
        ma, mb = modal_action(da), modal_action(db)
        corr = corrected_jsd(da, db, decision["legal"],
                             key=f"{STUDY_ENV[setting]}:{decision['decision_id']}:{a}|{b}")
        rows.append({"setting": setting, "decision_id": decision["decision_id"],
                     "interaction_id": decision["interaction_id"], "model_a": a, "model_b": b,
                     "modal_a": ma, "modal_b": mb, "modal_differs": float(ma != mb),
                     "corrected_bits": corr})
    return rows


def _score_job(job: tuple[str, dict]) -> list[dict]:
    return score_decision(*job)


def pair_scores_from_draws(bank: dict[str, list[dict]], workers: int | None = None) -> list[dict]:
    """Recompute every per-decision score from the draws (parallel over decisions)."""
    jobs = [(s, d) for s in SETTINGS for d in bank[s]]
    workers = workers or min(8, os.cpu_count() or 1)
    if workers <= 1:
        results = [_score_job(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_score_job, jobs, chunksize=8))
    return [row for rows in results for row in rows]


def read_pair_scores(data_dir: Path | None = None) -> list[dict]:
    """The shipped per-decision scores."""
    return [{**r, "modal_differs": float(r["modal_differs"]), "corrected_bits": float(r["corrected_bits"])}
            for r in read_csv("fig03_pair_scores.csv", data_dir)]


def _block(rows: list[tuple[str, float]]) -> dict:
    ci, n_clusters = clustered_ci_025b_975b_minus1(rows)
    return {"mean": rounded_mean(v for _, v in rows), "lo": ci[0], "hi": ci[1],
            "n": len(rows), "n_interactions": n_clusters}


def summarise(scores: list[dict], bank: dict[str, list[dict]]) -> dict[str, dict]:
    """Per setting: pooled and per-pair blocks for both measures, counts, minimum replays."""
    out: dict[str, dict] = {}
    for s in SETTINGS:
        rows = [r for r in scores if r["setting"] == s]
        groups: dict[str, dict[str, list]] = defaultdict(lambda: {"modal": [], "corr": []})
        for r in rows:
            for key in ("pooled", f"{r['model_a']}_{r['model_b']}"):
                groups[key]["modal"].append((r["interaction_id"], r["modal_differs"]))
                groups[key]["corr"].append((r["interaction_id"], r["corrected_bits"]))
        out[s] = {
            "blocks": {key: {"share": _block(g["modal"]), "corrected": _block(g["corr"])}
                       for key, g in groups.items()},
            "n_decisions": len({r["decision_id"] for r in rows}),
            "n_interactions": len({r["interaction_id"] for r in rows}),
            "min_replays": min(len(v) for d in bank[s] for m, v in d["draws"].items() if m in MODELS),
        }
    return out


COMPARISONS = ("pooled", "luna_sonnet", "luna_grok", "sonnet_grok")


def _label(key: str) -> str:
    if key == "pooled":
        return "All three pairs"
    a, b = key.split("_")
    return f"{SHORT_NAMES[a]} vs {SHORT_NAMES[b]}"


def _figure(summary: dict, out_dir: Path) -> list[str]:
    plt = pyplot()
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6), sharey=True)
    for ax, s in zip(axes, SETTINGS):
        blocks = summary[s]["blocks"]
        xs = range(len(COMPARISONS))
        for x, key in zip(xs, COMPARISONS):
            b = blocks[key]["share"]
            ax.bar(x, 100 * b["mean"], color=SETTING_COLORS[s], alpha=1.0 if key == "pooled" else 0.55,
                   edgecolor=SETTING_COLORS[s], width=0.7)
            ax.errorbar(x, 100 * b["mean"], yerr=[[100 * (b["mean"] - b["lo"])], [100 * (b["hi"] - b["mean"])]],
                        color="black", capsize=3, linewidth=1)
            ax.text(x, 100 * b["hi"] + 2, f"{100 * b['mean']:.0f}%", ha="center", va="bottom", fontsize=8)
        ax.set_xticks(list(xs))
        ax.set_xticklabels([_label(k) for k in COMPARISONS], rotation=30, ha="right")
        ax.set_title(f"{SETTING_NAMES[s]} ({summary[s]['n_decisions']} decisions, "
                     f"{summary[s]['n_interactions']} interactions)")
        ax.set_ylim(0, 100)
        ax.axhline(0, color=GREY, linewidth=0.8)
    axes[0].set_ylabel("Decisions where the two models'\nmost common action differed (%)")
    fig.suptitle("Figure 3. Share of fixed decisions where two models' most common action differed "
                 "(95% intervals clustered by interaction)", fontsize=9)
    fig.tight_layout()
    return save_figure(fig, out_dir, "fig03_distinctness")


def build(out_dir: Path, *, from_draws: bool = False) -> list[dict]:
    """Rebuild Figure 3 (table, figure and printed values)."""
    out_dir = Path(out_dir)
    bank = load_bank()
    scores = pair_scores_from_draws(bank) if from_draws else read_pair_scores()
    summary = summarise(scores, bank)

    values: dict[str, float] = {}
    rows = []
    for s in SETTINGS:
        info = summary[s]
        for key in COMPARISONS:
            share, corr = info["blocks"][key]["share"], info["blocks"][key]["corrected"]
            values[f"{s}_{key}"] = share["mean"]
            values[f"{s}_{key}_lo"] = share["lo"]
            values[f"{s}_{key}_hi"] = share["hi"]
            values[f"{s}_corrected_{key}"] = corr["mean"]
            values[f"{s}_corrected_{key}_lo"] = corr["lo"]
            values[f"{s}_corrected_{key}_hi"] = corr["hi"]
            rows.append([SETTING_NAMES[s], _label(key), fmt(100 * share["mean"], 1), fmt(100 * share["lo"], 1),
                         fmt(100 * share["hi"], 1), fmt(corr["mean"], 4), fmt(corr["lo"], 4), fmt(corr["hi"], 4),
                         share["n"], share["n_interactions"]])
        values[f"{s}_n_decisions"] = float(info["n_decisions"])
        values[f"{s}_n_interactions"] = float(info["n_interactions"])
        values[f"{s}_min_replays"] = float(info["min_replays"])
        values[f"{s}_replays_at_least_32"] = float(info["min_replays"] >= 32)
    pair_means = [summary[s]["blocks"][k]["corrected"]["mean"] for s in SETTINGS for k in COMPARISONS[1:]]
    values["all_corrected_above_zero"] = float(all(v > 0 for v in pair_means))

    outputs = write_table(
        out_dir, "fig03_distinctness",
        ["setting", "comparison", "share_differs_pct", "ci_low_pct", "ci_high_pct", "corrected_bits",
         "corrected_ci_low", "corrected_ci_high", "n_decision_pairs", "n_interactions"], rows,
        title="Figure 3. Share of fixed decisions where two models' most common action differed",
        note=("Most common action: highest count, ties broken alphabetically. Corrected distance: "
              "smoothed Jensen-Shannon distance between the two models minus each model's own "
              "split-half noise (32 draws per model, halves of 16, 200 random splits). Intervals: "
              "4,000 resamples of whole interactions, seed 41."))
    outputs += _figure(summary, out_dir)
    return [{"id": CLAIM, "outputs": outputs, "values": values}]
