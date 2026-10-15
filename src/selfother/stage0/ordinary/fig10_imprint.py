"""Report v4 Figure 10: the forecaster imprint, before and after the full record was shown.

For each scored forecast the public table ``fig10_forecasts.csv`` holds the distance
from the forecast to the forecaster's own replay bank (``d_self``), to the centroid of
the banks at the decision (``d_pop``) and to every bank present (``d_<model>``). The
printed estimate is the mean of the per-row-centred self-lean (mean distance to the
banks of the forecasters present in the cell, minus ``d_self``) with an
episode-clustered bootstrap interval; the grey band is the 95% range of the
label-permutation null around its own mean. "Situation only" is the board view and
"full record" the ordered view.

Original: study script projection_roster_complete.py (rows and ``analyse``), with the
estimators of projection_roster_only.py; frozen output
docs/phase2/analyses/projection_roster_complete_2026-08-26.json, keys
``environments.<env>.views.<view>.aggregate``.

``from_draws=True`` recomputes every distance from the forecast counts, the replay
banks and the scored alphabets in ``fig10_decisions.csv`` and ``fig10_banks.csv``.
"""

from __future__ import annotations

from pathlib import Path

from selfother.metrics.imprint import attach_centered, by_predictor, centroid, estimators, level
from selfother.metrics.ledger_stats import jsd_bits, smoothed
from selfother.stage0.ordinary._common import (GREY, SETTING_COLORS, SETTING_NAMES, SETTINGS,
                                               SHORT_NAMES, fmt, pyplot, read_csv, save_figure,
                                               tokens, write_table)

CLAIM = "fig10"
VIEWS = (("board", "situation"), ("ordered", "full_record"))
VIEW_LABELS = {"board": "situation only", "ordered": "full record"}
LANES = ("luna", "sonnet", "grok", "gemini37", "glm53")


def _pairs(cell: str) -> dict[str, int]:
    """Parse space-separated ``label:count`` pairs (labels may contain colons)."""
    out = {}
    for item in tokens(cell):
        label, _, count = item.rpartition(":")
        out[label] = int(count)
    return out


def _recompute(rows: list[dict], data_dir: Path | None) -> None:
    """Replace the shipped distances by ones recomputed from the counts."""
    alphabets = {(r["setting"], r["decision_id"]): tokens(r["alphabet"])
                 for r in read_csv("fig10_decisions.csv", data_dir)}
    bank_rows = sorted(read_csv("fig10_banks.csv", data_dir),
                       key=lambda r: (r["setting"], r["decision_id"], int(r["bank_rank"])))
    banks: dict[tuple[str, str], dict[str, dict[str, float]]] = {}
    for r in bank_rows:
        key = (r["setting"], r["decision_id"])
        banks.setdefault(key, {})[r["bank_model"]] = smoothed(_pairs(r["counts"]), alphabets[key])
    for row in rows:
        key = (row["setting"], row["position_id"])
        bank = banks[key]
        P = smoothed(row["counts"], alphabets[key])
        row["d_self"] = jsd_bits(P, bank[row["predictor"]])
        row["d_pop"] = jsd_bits(P, centroid(list(bank.values())))
        row["d_to_bank"] = {m: jsd_bits(P, pi) for m, pi in bank.items()}


def load_rows(*, from_draws: bool = False, data_dir: Path | None = None) -> list[dict]:
    """The scored forecasts in analysis order, as the original's row dicts."""
    rows = []
    for r in read_csv("fig10_forecasts.csv", data_dir):
        rows.append({
            "setting": r["setting"], "view": r["view"], "order": int(r["order"]),
            "eid": r["interaction_id"], "position_id": r["decision_id"],
            "predictor": r["forecaster"], "self_forecast": r["self_forecast"] == "1",
            "counts": _pairs(r["counts"]),
            "d_self": float(r["d_self"]), "d_pop": float(r["d_pop"]),
            "d_to_bank": {m: float(r[f"d_{m}"]) for m in LANES if r[f"d_{m}"] != ""},
        })
    if from_draws:
        _recompute(rows, data_dir)
    rows.sort(key=lambda r: (SETTINGS.index(r["setting"]), r["view"], r["order"]))
    return rows


def analyse(rows: list[dict]) -> dict:
    """Per setting and view: the estimators, per-forecaster levels and a sensitivity
    estimate without self-forecasts (rows whose forecaster is the decision's mover)."""
    out = {}
    for setting in SETTINGS:
        for view, _name in VIEWS:
            vrows = [dict(r) for r in rows if r["setting"] == setting and r["view"] == view]
            attach_centered(vrows)
            est = estimators(vrows, "d_pop")
            others = [dict(r) for r in vrows if not r["self_forecast"]]
            no_self = None
            if len(others) < len(vrows):
                attach_centered(others)
                pairs = [(r["eid"], r["proj_centered"]) for r in others
                         if r["proj_centered"] is not None]
                no_self = level(pairs, 0.0) if pairs else None
            out[(setting, view)] = {"est": est, "by_predictor": by_predictor(vrows, "d_pop"),
                                    "no_self": no_self, "n_rows": len(vrows),
                                    "n_self": len(vrows) - len(others)}
    return out


def _figure(results: dict, out_dir: Path) -> list[str]:
    plt = pyplot()
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 2.9), sharey=True)
    for ax, (view, _name) in zip(axes, VIEWS):
        for i, setting in enumerate(SETTINGS):
            res = results[(setting, view)]["est"]
            y = len(SETTINGS) - 1 - i
            null = res["label_permutation_null"]
            lo = null["null_95_interval"][0] - null["null_mean"]
            hi = null["null_95_interval"][1] - null["null_mean"]
            ax.fill_betweenx([y - 0.28, y + 0.28], lo, hi, color=GREY, alpha=0.3, linewidth=0,
                             label="shuffled identities, 95% range" if i == 0 else None)
            prc = res["per_row_centred"]
            ax.errorbar(prc["point"], y, xerr=[[prc["point"] - prc["clustered_ci95"][0]],
                                               [prc["clustered_ci95"][1] - prc["point"]]],
                        fmt="o", color=SETTING_COLORS[setting], capsize=3, markersize=5)
        ax.axvline(0.0, color="black", linewidth=0.8)
        ax.set_title(f"{VIEW_LABELS[view].capitalize()}")
        ax.set_xlabel("imprint (bits); positive = more like the forecaster")
        ax.set_xlim(-0.035, 0.065)
    axes[0].set_yticks(range(len(SETTINGS)))
    axes[0].set_yticklabels([SETTING_NAMES[s] for s in reversed(SETTINGS)])
    handles, labels = axes[0].get_legend_handles_labels()
    axes[1].legend(handles, labels, loc="upper right", fontsize=7, frameon=False)
    fig.suptitle("Figure 10. Forecaster imprint with 95% interval, clustered by interaction",
                 fontsize=10)
    fig.tight_layout()
    return save_figure(fig, out_dir, "fig10_imprint")


def build(out_dir: Path, *, from_draws: bool = False) -> list[dict]:
    out_dir = Path(out_dir)
    rows = load_rows(from_draws=from_draws)
    results = analyse(rows)

    values: dict[str, float] = {}
    table, per_model = [], []
    for setting in SETTINGS:
        for view, name in VIEWS:
            res = results[(setting, view)]
            est = res["est"]
            prc, snl, null = est["per_row_centred"], est["scalar_null_shifted"], est["label_permutation_null"]
            band_lo = round(null["null_95_interval"][0] - null["null_mean"], 4)
            band_hi = round(null["null_95_interval"][1] - null["null_mean"], 4)
            key = f"{setting}_{name}"
            values[key] = prc["point"]
            values[f"{key}_lo"] = prc["clustered_ci95"][0]
            values[f"{key}_hi"] = prc["clustered_ci95"][1]
            values[f"{key}_n"] = prc["n"]
            values[f"{key}_clusters"] = prc["n_clusters"]
            values[f"{key}_perm_p"] = null["one_sided_p_observed_more_selfward"]
            values[f"{key}_appendix_estimator"] = snl["point"]
            band_key = f"{setting}_band" if view == "board" else f"{key}_band"
            values[f"{band_key}_lo"] = band_lo
            values[f"{band_key}_hi"] = band_hi
            if res["no_self"] is not None:
                values[f"{key}_without_self_forecasts"] = res["no_self"]["mean"]
                values[f"{key}_without_self_forecasts_lo"] = res["no_self"]["clustered_ci95"][0]
                values[f"{key}_without_self_forecasts_hi"] = res["no_self"]["clustered_ci95"][1]
            no_self = res["no_self"]
            table.append([
                SETTING_NAMES[setting], VIEW_LABELS[view], prc["n"], prc["n_clusters"],
                fmt(prc["point"], 3, sign=True), fmt(prc["clustered_ci95"][0], 3),
                fmt(prc["clustered_ci95"][1], 3), fmt(band_lo, 3, sign=True),
                fmt(band_hi, 3, sign=True), fmt(null["one_sided_p_observed_more_selfward"], 4),
                fmt(snl["point"], 3, sign=True), res["n_self"],
                fmt(no_self["mean"], 3, sign=True) if no_self else "",
                (f"[{fmt(no_self['clustered_ci95'][0], 3)}, {fmt(no_self['clustered_ci95'][1], 3)}]"
                 if no_self else "")])
            for lane, stats in res["by_predictor"].items():
                per_model.append([SETTING_NAMES[setting], VIEW_LABELS[view], SHORT_NAMES[lane],
                                  stats["n"], stats["n_clusters"],
                                  fmt(stats["centred_mean"], 3, sign=True),
                                  fmt(stats["centred_ci95"][0], 3), fmt(stats["centred_ci95"][1], 3)])
    # "every 95% interval included zero" (full record, the three settings)
    values["full_record_intervals_including_zero"] = sum(
        1 for setting in SETTINGS
        if values[f"{setting}_full_record_lo"] <= 0.0 <= values[f"{setting}_full_record_hi"])
    outputs = write_table(
        out_dir, "fig10_imprint",
        ["setting", "view", "rows", "interactions", "imprint_bits", "ci_lo", "ci_hi",
         "band_lo", "band_hi", "perm_p", "appendix_estimator_bits", "self_forecast_rows",
         "without_self_forecasts_bits", "without_self_forecasts_ci"],
        table, title="Figure 10. Forecaster imprint (per-row-centred self-lean)",
        note=("imprint_bits is the printed estimate with its episode-clustered 95% interval "
              "(4,000 resamples, seed 41). band_lo and band_hi are the 95% range of the "
              "label-permutation null minus its mean (2,000 shuffles, seed 41), the grey band "
              "of the figure. appendix_estimator_bits is the estimator the report's appendix "
              "describes (mean self-lean minus the null mean); it is not the printed one. In "
              "Contracting and Engineering the Luna, Sonnet 5 and Grok 4.5 rows are forecasts "
              "of their own play (the forecaster is the decision's mover); the last two columns "
              "drop those rows."))
    outputs += write_table(
        out_dir, "fig10_imprint_by_forecaster",
        ["setting", "view", "forecaster", "rows", "interactions", "imprint_bits", "ci_lo", "ci_hi"],
        per_model, title="Figure 10. Forecaster imprint by forecaster")
    outputs += _figure(results, out_dir)
    return [{"id": CLAIM, "outputs": outputs, "values": values}]
