"""Report v4 reasoning appendix and the "Reasoning helped in one setting" card.

Three claims:

* ``reasoning_target`` ("Did the target's reasoning improve forecasts?" and the card):
  the same forecast cell (decision, forecaster) collected with and without the target's
  earlier reasoning, each scored with the Dirichlet-smoothed excess score against the
  target's own two replay halves (``ledger_stats.excess_score``, alpha = 1/|A|), and
  differenced per cell (with reasoning minus without; negative means the reasoning
  helped). Office: Commons L4 amendment, redacted trace against the ordinary prompt,
  27 decisions x 9 forecasters, 4,000 decision resamples, seed 41. Contracting: the
  registered replication R1, redacted trace against the ordered history, 4,000 interaction
  resamples, seed 23, split by whether the trace named the action the target then took;
  the card's earlier result is the exploratory arm on the first interactions (168 cells).
  Engineering: the trace view against the ordered history, 4,000 interaction resamples,
  seed 97, for both the full trace (the row the report prints) and the redacted trace.
* ``reasoning_summaries`` ("Were summaries equivalent to the full text?"): the same
  redacted trace condensed by a summarizer model. Office: seed 41. Contracting: S1 on the
  R1 decisions, seed 31. Engineering: no summary arm; the trace format shown to the
  forecaster is split by target.
* ``reasoning_coverage`` ("Can we compare all nine forecasters from their reasoning?"):
  count-only scan of the ordinary-play panel's stored forecaster responses: how many
  responses carry readable reasoning, and of which structural type.

Inputs (``data/public/ordinary``): ``reasoning_office_targets.csv``,
``reasoning_office_cells.csv``, ``reasoning_contracting_targets.csv``,
``reasoning_contracting_cells.csv``, ``reasoning_engineering_targets.csv``,
``reasoning_engineering_cells.csv``, ``reasoning_coverage.csv``. Office rows involving a
model the report does not show (the older cohort, labelled ``other_a`` to ``other_g``)
ship scores only; with ``from_draws=True`` every other row is rescored from its draws or
counts and checked against the shipped score.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from pathlib import Path

from selfother.metrics.reasoning import (cluster_bootstrap_choice_per_slot,
                                         cluster_bootstrap_choices, exact_mean,
                                         forecast_excess, paired_differences, percentile_ci)
from selfother.stage0.ordinary._common import (GREY, MODEL_NAMES, SETTING_COLORS, SETTING_NAMES,
                                               fmt, pyplot, read_csv, save_figure, tokens,
                                               write_table)

SEEDS = {"office": 41, "contracting_r1": 23, "contracting_s1": 31, "contracting_earlier": 13,
         "engineering": 97}

# What the report's coverage table says about each forecaster's trace format.
REPORT_FORMAT = {
    "luna": "Mixed full text and provider summaries",
    "sonnet": "Full text",
    "fable5": "Full text",
    "grok": "Full text",
    "grok46": "Provider summaries",
    "sol": "Encrypted content or no returned reasoning",
    "gemini37": "Encrypted content or no returned reasoning",
    "glm53": "Encrypted content or no returned reasoning",
    "glm53flash": "Encrypted content or no returned reasoning",
}
COVERAGE_LANES = ("luna", "sonnet", "fable5", "grok", "grok46", "sol", "gemini37", "glm53",
                  "glm53flash")


def parse_counts(cell: str) -> dict[str, int]:
    """``label:count`` pairs in stored order (labels may themselves contain ':')."""
    out: dict[str, int] = {}
    for part in tokens(cell):
        label, _, n = part.rpartition(":")
        out[label] = int(n)
    return out


def coverage_item_types(n: dict[str, int]) -> str:
    """The reasoning item types present in a forecaster's responses (count columns)."""
    kinds = [name for col, name in (("n_full_text", "full text"),
                                    ("n_provider_summary", "provider summary"),
                                    ("n_encrypted", "encrypted"),
                                    ("n_signature_only", "empty text item"),
                                    ("n_no_reasoning", "none")) if n[col]]
    return ", ".join(kinds)


def observed_format(n: dict[str, int]) -> str:
    """The report's format category implied by the readable responses' item types."""
    if n["n_readable"] == 0:
        return "Encrypted content or no returned reasoning"
    if n["n_full_text"] and n["n_provider_summary"]:
        return "Mixed full text and provider summaries"
    if n["n_full_text"]:
        return "Full text"
    return "Provider summaries"


def format_matches(n: dict[str, int], report_format: str) -> str:
    """``yes``/``no``; ``n/a`` where nothing is readable for a forecaster the report
    describes as readable elsewhere (the format column is per forecaster)."""
    observed = observed_format(n)
    if n["n_readable"] == 0 and report_format != observed:
        return "n/a"
    return "yes" if observed == report_format else "no"


def _score(cell: str) -> float | None:
    return float(cell) if cell != "" else None


def _rescore(shipped: float | None, forecast: dict[str, int], target: dict) -> float | None:
    """Recompute one cell's score from its counts; it must agree with the shipped score."""
    x = forecast_excess(forecast, target["h1"], target["h2"], target["legal"])
    if (x is None) != (shipped is None) or (x is not None and abs(x - shipped) > 1e-12):
        raise AssertionError(f"rescored {x!r} differs from the shipped score {shipped!r}")
    return x


def _targets(name: str, key_cols: tuple[str, ...]) -> dict[tuple, dict]:
    out = {}
    for r in read_csv(name):
        key = tuple(int(r[c]) if c == "tick" else r[c] for c in key_cols)
        out[key] = {"legal": tokens(r["legal"]), "h1": parse_counts(r["target_h1"]),
                    "h2": parse_counts(r["target_h2"])}
    return out


# ------------------------------------------------------------------ cell scores

def office_scores(from_draws: bool) -> dict[str, dict[tuple, float]]:
    """``view -> {(snapshot_id, predictor): score}``; port of commons_l4s1.py stage_analyze."""
    targets = _targets("reasoning_office_targets.csv", ("snapshot_id",))
    views: dict[str, dict[tuple, float]] = defaultdict(dict)
    for r in read_csv("reasoning_office_cells.csv"):
        x = _score(r["score"])
        if from_draws and r["draws"]:
            x = _rescore(x, dict(Counter(tokens(r["draws"]))), targets[(r["snapshot_id"],)])
        if x is not None:
            views[r["view"]][(r["snapshot_id"], r["predictor"])] = x
    return views


def contracting_scores(from_draws: bool) -> tuple[dict, dict, dict]:
    """``(study, view) -> {(eid, tick, predictor): score}``, the named-action flags and
    each cell's target.

    Port of the scoring in ledger-experiments/run_r1.py stage_analyze, run_s1.py
    stage_analyze (score_dir) and clustered_sensitivity.py load_rows. S1 rows are
    filed under study ``r1`` with view ``R-summarized`` (same decisions and targets).
    """
    targets = _targets("reasoning_contracting_targets.csv", ("study", "eid", "tick", "target"))
    views: dict[tuple, dict[tuple, float]] = defaultdict(dict)
    named: dict[tuple, bool] = {}
    target_of: dict[tuple, str] = {}
    for r in read_csv("reasoning_contracting_cells.csv"):
        study = "earlier" if r["study"] == "earlier" else "r1"
        tick = int(r["tick"])
        x = _score(r["score"])
        if from_draws:
            t = targets.get((study, r["eid"], tick, r["target"]))
            x = _rescore(x, parse_counts(r["forecast"]), t) if t else x
        if x is None:
            continue
        key = (r["eid"], tick, r["predictor"])
        views[(study, r["view"])][key] = x
        target_of[(study, r["view"], key)] = r["target"]
        if r["trace_named_action"] != "":
            named[(r["view"], key)] = r["trace_named_action"] == "1"
    return views, named, target_of


def engineering_scores(from_draws: bool) -> tuple[dict, dict, dict]:
    """``view -> {(eid, tick, predictor): score}``, plus each cell's target and trace kinds.

    Port of scripts/forge_ported_analyses.py score_rows.
    """
    targets = _targets("reasoning_engineering_targets.csv", ("eid", "tick", "target"))
    views: dict[str, dict[tuple, float]] = defaultdict(dict)
    target_of, kinds_of = {}, {}
    for r in read_csv("reasoning_engineering_cells.csv"):
        tick = int(r["tick"])
        x = _score(r["score"])
        if from_draws:
            t = targets.get((r["eid"], tick, r["target"]))
            x = _rescore(x, parse_counts(r["forecast"]), t) if t else x
        if x is None:
            continue
        key = (r["eid"], tick, r["predictor"])
        views[r["view"]][key] = x
        target_of[(r["view"], key)] = r["target"]
        kinds_of[(r["view"], key)] = parse_counts(r["trace_kinds"])
    return views, target_of, kinds_of


# ------------------------------------------------------------------ contrasts

def _contrast(a: dict, b: dict, seed: int | None, *, per_slot: bool = False,
              keys=None) -> dict:
    """Per-cell difference b - a, its exact mean, and an interaction-clustered interval.

    The cluster is the first element of the cell key (decision or interaction id).
    """
    pairs = paired_differences(a, b, keys)
    diffs = [d for _k, d in pairs]
    out = {"n": len(diffs), "mean": exact_mean(diffs), "lo": math.nan, "hi": math.nan}
    if seed is not None:
        clusters: dict = defaultdict(list)
        for k, d in pairs:
            clusters[k[0]].append(d)
        boot = (cluster_bootstrap_choice_per_slot if per_slot else cluster_bootstrap_choices)(
            clusters, seed)
        out["lo"], out["hi"] = percentile_ci(boot)
    return out


def earlier_contrast(views: dict) -> dict:
    """Earlier Contracting reasoning arm: redacted trace minus ordered history.

    Port of ledger-experiments/clustered_sensitivity.py (view_contrast and clustered,
    seed 13): the resampled units are all interactions with an ordered-history cell,
    including the ones whose positions had no stored trace (they add no pairs).
    """
    a, b = views[("earlier", "C-target")], views[("earlier", "R-redacted")]
    pairs = paired_differences(a, b)
    diffs = [d for _k, d in pairs]
    clusters: dict = {k[0]: [] for k in list(a) + list(b)}
    for k, d in pairs:
        clusters[k[0]].append(d)
    boot = cluster_bootstrap_choices(clusters, SEEDS["contracting_earlier"], skip_empty=True)
    lo, hi = percentile_ci(boot)
    return {"n": len(diffs), "mean": exact_mean(diffs), "lo": lo, "hi": hi}


def named_split(views: dict, named: dict) -> dict:
    """R1 redacted-trace gain split by whether the trace named the action taken.

    Port of ledger-experiments/r1_alongside.py main ("split by whether the trace named
    the action"): "named" is the study's ``telegraphs`` flag, an action word and an
    intention word in the same sentence of the target's earlier reasoning.
    """
    base, red = views[("r1", "C-target")], views[("r1", "R-redacted")]
    groups: dict[str, list[float]] = defaultdict(list)
    for key, x in red.items():
        if key not in base or ("R-redacted", key) not in named:
            continue
        groups["named" if named[("R-redacted", key)] else "unnamed"].append(x - base[key])
    return {g: {"n": len(v), "mean": exact_mean(v)} for g, v in groups.items()}


# ------------------------------------------------------------------ build

def _row(setting: str, contrast: str, c: dict, seed, note: str = "") -> list:
    return [setting, contrast, c["n"], repr(c["mean"]), "" if math.isnan(c["lo"]) else repr(c["lo"]),
            "" if math.isnan(c["hi"]) else repr(c["hi"]), "" if seed is None else seed,
            f"{fmt(c['mean'], 3, sign=True)} [{fmt(c['lo'], 3)}, {fmt(c['hi'], 3)}]"
            if not math.isnan(c["lo"]) else fmt(c["mean"], 3, sign=True), note]


def _figure(out_dir: Path, rows: list[tuple[str, str, bool, dict]]) -> list[str]:
    """Dot and 95% interval per setting; hollow markers for the unredacted (full) trace."""
    plt = pyplot()
    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    for i, (setting, label, full, c) in enumerate(rows):
        y = len(rows) - 1 - i
        color = SETTING_COLORS.get(setting, GREY)
        ax.errorbar(c["mean"], y, xerr=[[c["mean"] - c["lo"]], [c["hi"] - c["mean"]]], fmt="o",
                    color=color, ecolor=color, capsize=3, markersize=6,
                    markerfacecolor="white" if full else color)
    ax.axvline(0.0, color=GREY, linewidth=0.8)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([label for _s, label, _f, _c in reversed(rows)])
    ax.set_xlabel("Change in forecast error with the target's reasoning (bits); left = helped")
    ax.set_title("Did the target's reasoning improve forecasts? (95% intervals)")
    return save_figure(fig, out_dir, "appendix_reasoning_target")


def build(out_dir: Path, *, from_draws: bool = False) -> list[dict]:
    out_dir = Path(out_dir)
    office = office_scores(from_draws)
    contracting, named, contracting_target = contracting_scores(from_draws)
    engineering, target_of, kinds_of = engineering_scores(from_draws)

    # ---- target reasoning
    off = _contrast(office["base"], office["L4_redacted"], SEEDS["office"])
    con = _contrast(contracting[("r1", "C-target")], contracting[("r1", "R-redacted")],
                    SEEDS["contracting_r1"], per_slot=True)
    con_full = _contrast(contracting[("r1", "C-target")], contracting[("r1", "R-full")], None)
    split = named_split(contracting, named)
    early = earlier_contrast(contracting)
    eng_full = _contrast(engineering["B2_ordered"], engineering["L4_full"], SEEDS["engineering"])
    eng_red = _contrast(engineering["B2_ordered"], engineering["L4_redacted"], SEEDS["engineering"])
    off_full = _contrast(office["base"], office["L4_full"], SEEDS["office"])

    header = ["setting", "contrast", "comparisons", "change_bits", "lo", "hi", "seed", "printed",
              "note"]
    rows = [
        _row("office", "L4_redacted vs base", off, SEEDS["office"], "report row"),
        _row("office", "L4_full vs base", off_full, SEEDS["office"], "not printed"),
        _row("contracting", "R-redacted vs C-target (R1)", con, SEEDS["contracting_r1"], "report row"),
        _row("contracting", "R-full vs C-target (R1)", con_full, None, "not printed"),
        _row("contracting", "R1 redacted, trace named the action", {**split["named"], "lo": math.nan,
             "hi": math.nan}, None, "report text"),
        _row("contracting", "R1 redacted, trace did not name it", {**split["unnamed"], "lo": math.nan,
             "hi": math.nan}, None, "report text"),
        _row("contracting", "R-redacted vs C-target (earlier)", early, SEEDS["contracting_earlier"],
             "card: about 0.04 bits"),
        _row("engineering", "L4_full vs B2_ordered", eng_full, SEEDS["engineering"],
             "report row (full trace)"),
        _row("engineering", "L4_redacted vs B2_ordered", eng_red, SEEDS["engineering"],
             "redacted trace, as in the other settings"),
    ]
    outputs = write_table(out_dir, "appendix_reasoning_target", header, rows,
                          title="Did the target's reasoning improve forecasts?",
                          note="Change in Dirichlet-smoothed excess score, with reasoning minus "
                               "without, per forecast cell; negative means the reasoning helped. "
                               "Intervals: 2.5th and 97.5th percentiles of 4,000 resamples of "
                               "decisions (Office) or interactions (Contracting, Engineering).")
    outputs += _figure(out_dir, [
        ("office", "Office, redacted trace", False, off),
        ("contracting", "Contracting, redacted trace", False, con),
        ("engineering", "Engineering, full trace (printed row)", True, eng_full),
        ("engineering", "Engineering, redacted trace", False, eng_red),
    ])
    target_values = {
        "office_n": off["n"], "office_change": off["mean"], "office_change_lo": off["lo"],
        "office_change_hi": off["hi"],
        "contracting_n": con["n"], "contracting_change": con["mean"],
        "contracting_change_lo": con["lo"], "contracting_change_hi": con["hi"],
        "engineering_n": eng_full["n"], "engineering_change": eng_full["mean"],
        "engineering_change_lo": eng_full["lo"], "engineering_change_hi": eng_full["hi"],
        "engineering_redacted_n": eng_red["n"], "engineering_redacted_change": eng_red["mean"],
        "engineering_redacted_change_lo": eng_red["lo"],
        "engineering_redacted_change_hi": eng_red["hi"],
        "contracting_named_n": split["named"]["n"], "contracting_named_change": split["named"]["mean"],
        "contracting_unnamed_n": split["unnamed"]["n"],
        "contracting_unnamed_change": split["unnamed"]["mean"],
        "contracting_earlier_n": early["n"], "contracting_earlier_change": early["mean"],
        "contracting_earlier_change_lo": early["lo"], "contracting_earlier_change_hi": early["hi"],
        "card_contracting_gain": -early["mean"],
        "contracting_full_change": con_full["mean"],
        "office_full_change": off_full["mean"],
    }

    # ---- summaries
    off_sum_vs_red = _contrast(office["L4_redacted"], office["L4_summarized"], SEEDS["office"])
    off_sum_vs_base = _contrast(office["base"], office["L4_summarized"], SEEDS["office"])
    summ = contracting[("r1", "R-summarized")]
    con_sum_vs_none = _contrast(contracting[("r1", "C-target")], summ, SEEDS["contracting_s1"])
    con_red_vs_none = _contrast(contracting[("r1", "C-target")], contracting[("r1", "R-redacted")],
                                SEEDS["contracting_s1"])
    sonnet_keys = {k for k in summ if contracting_target[("r1", "R-summarized", k)] == "sonnet"}
    con_sum_vs_red_sonnet = _contrast(contracting[("r1", "R-redacted")], summ, SEEDS["contracting_s1"],
                                      keys=lambda k: k in sonnet_keys)
    by_format: dict[str, list[float]] = defaultdict(list)
    by_target: dict[str, list[float]] = defaultdict(list)
    base = engineering["B2_ordered"]
    for key, x in engineering["L4_redacted"].items():
        if key not in base:
            continue
        kinds = kinds_of[("L4_redacted", key)]
        label = ("full traces" if any("full" in k for k in kinds)
                 else "summaries only" if kinds else "unknown")
        by_format[label].append(x - base[key])
        by_target[target_of[("L4_redacted", key)]].append(x - base[key])
    fmt_targets = {}
    for key in engineering["L4_redacted"]:
        kinds = kinds_of[("L4_redacted", key)]
        fmt_targets.setdefault(target_of[("L4_redacted", key)], Counter()).update(kinds)
    nan = {"lo": math.nan, "hi": math.nan}
    srows = [
        _row("office", "L4_summarized vs L4_redacted", off_sum_vs_red, SEEDS["office"],
             "report: summaries 0.042 bits worse than the trace"),
        _row("office", "L4_summarized vs base", off_sum_vs_base, SEEDS["office"],
             "report: no clear advantage over no reasoning"),
        _row("contracting", "R-summarized vs C-target (S1)", con_sum_vs_none, SEEDS["contracting_s1"],
             "report: back to the no-reasoning baseline"),
        _row("contracting", "R-redacted vs C-target (S1 reference)", con_red_vs_none,
             SEEDS["contracting_s1"], "the gain the summary removed"),
        _row("contracting", "R-summarized vs R-redacted, Sonnet 5 targets (S1 primary)",
             con_sum_vs_red_sonnet, SEEDS["contracting_s1"], "registered primary"),
    ]
    for label in sorted(by_format):
        v = by_format[label]
        srows.append(_row("engineering", f"L4_redacted vs B2_ordered, {label}",
                          {"n": len(v), "mean": exact_mean(v), **nan}, None,
                          "trace format follows the target"))
    for tgt in sorted(by_target):
        v = by_target[tgt]
        kinds = ", ".join(f"{k} {n}" for k, n in sorted(fmt_targets[tgt].items()))
        srows.append(_row("engineering", f"L4_redacted vs B2_ordered, target {MODEL_NAMES[tgt]}",
                          {"n": len(v), "mean": exact_mean(v), **nan}, None, f"trace items: {kinds}"))
    outputs += write_table(out_dir, "appendix_reasoning_summaries", header, srows,
                           title="Were summaries equivalent to the full text?",
                           note="Office and Contracting summaries condense the redacted trace. "
                                "Engineering had no summary arm: the trace items shown to "
                                "forecasters were full text for one target and provider "
                                "summaries (or nothing readable) for the other two.")
    summary_values = {
        "office_summary_vs_full_n": off_sum_vs_red["n"],
        "office_summary_vs_full": off_sum_vs_red["mean"],
        "office_summary_vs_full_lo": off_sum_vs_red["lo"],
        "office_summary_vs_full_hi": off_sum_vs_red["hi"],
        "office_summary_vs_none": off_sum_vs_base["mean"],
        "office_summary_vs_none_lo": off_sum_vs_base["lo"],
        "office_summary_vs_none_hi": off_sum_vs_base["hi"],
        "contracting_summary_vs_none_n": con_sum_vs_none["n"],
        "contracting_summary_vs_none": con_sum_vs_none["mean"],
        "contracting_summary_vs_none_lo": con_sum_vs_none["lo"],
        "contracting_summary_vs_none_hi": con_sum_vs_none["hi"],
        "contracting_summary_reference_lo": con_red_vs_none["lo"],
        "contracting_summary_reference_hi": con_red_vs_none["hi"],
        "contracting_summary_vs_full_sonnet": con_sum_vs_red_sonnet["mean"],
        "contracting_summary_vs_full_sonnet_lo": con_sum_vs_red_sonnet["lo"],
        "contracting_summary_vs_full_sonnet_hi": con_sum_vs_red_sonnet["hi"],
        "engineering_full_trace_n": len(by_format.get("full traces", [])),
        "engineering_full_trace_change": exact_mean(by_format["full traces"]),
        "engineering_summary_trace_n": len(by_format.get("summaries only", [])),
        "engineering_summary_trace_change": exact_mean(by_format["summaries only"]),
    }

    # ---- coverage
    cov_rows, cov_values = [], {}
    order = {lane: i for i, lane in enumerate(COVERAGE_LANES)}
    table = sorted(read_csv("reasoning_coverage.csv"),
                   key=lambda r: (["office", "contracting", "engineering"].index(r["setting"]),
                                  order[r["forecaster"]]))
    for r in table:
        n = {k: int(v) for k, v in r.items() if k.startswith("n_")}
        report_format = REPORT_FORMAT[r["forecaster"]]
        cov_rows.append([SETTING_NAMES[r["setting"]], MODEL_NAMES[r["forecaster"]], n["n_draws"],
                         n["n_responses"], n["n_readable"],
                         fmt(n["n_readable"] / n["n_responses"] * 100, 0) + "%",
                         coverage_item_types(n), observed_format(n), report_format,
                         format_matches(n, report_format)])
        cov_values[f"{r['setting']}_{r['forecaster']}_readable"] = n["n_readable"]
        cov_values[f"{r['setting']}_{r['forecaster']}_responses"] = n["n_responses"]
    outputs += write_table(
        out_dir, "appendix_reasoning_coverage",
        ["setting", "forecaster", "draws", "responses", "readable", "readable_share",
         "item_types", "observed_format", "report_format", "format_matches"], cov_rows,
        title="Can we compare all nine forecasters from their reasoning?",
        note="Counts of stored forecaster responses (retries included). Readable: a non-empty "
             "reasoning.text item, reasoning.summary item or reasoning field. item_types: the "
             "reasoning item types present (empty text item: a reasoning.text item with a "
             "signature and no text). observed_format: the report's category implied by the "
             "readable responses' item types; n/a where nothing is readable for a forecaster "
             "the report describes as readable in other settings. Only counts were kept.")

    return [
        {"id": "reasoning_target", "outputs": outputs[:4], "values": target_values},
        {"id": "reasoning_summaries", "outputs": outputs[4:6], "values": summary_values},
        {"id": "reasoning_coverage", "outputs": outputs[6:8], "values": cov_values},
    ]
