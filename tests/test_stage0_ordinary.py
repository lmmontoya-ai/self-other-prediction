"""Stage 0, ordinary play: the public data files and every number report v4 prints in this area."""

from __future__ import annotations

import json
import random
import re
from collections import defaultdict

import pytest

from selfother.metrics import panel as P
from selfother.metrics.distinctness import corrected_jsd, modal_action
from selfother.metrics.similarity import raw_jsd
from selfother.stage0 import ordinary
from selfother.stage0.__main__ import EXPECTED_DIR, _matches
from selfother.stage0.ordinary import _common, panel as panel_module
from selfother.stage0.ordinary._common import read_csv, tokens

EXPECTED = json.loads((EXPECTED_DIR / "ordinary.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def run_items(tmp_path_factory):
    out = tmp_path_factory.mktemp("ordinary")
    items = ordinary.run(out)
    return {item["id"]: item for item in items}, out


def test_every_expected_value_is_produced(run_items):
    items, _out = run_items
    missing = [(claim, name) for claim, spec in EXPECTED.items() for name in spec
               if name not in items.get(claim, {}).get("values", {})]
    assert not missing


def test_every_printed_value_matches(run_items):
    items, _out = run_items
    failures = []
    for claim, spec in EXPECTED.items():
        for name, want in spec.items():
            value = items[claim]["values"][name]
            if not _matches(float(value), want) and not want.get("known_difference"):
                failures.append((claim, name, value, want["printed"]))
    assert not failures


def test_outputs_are_written(run_items):
    items, out = run_items
    for item in items.values():
        assert item["outputs"], item["id"]
        for name in item["outputs"]:
            path = out / name
            assert path.exists() and path.stat().st_size > 0, name
            assert re.match(r"(fig\d\d|spread|similarity|appendix|other)", name), name


def test_panel_scores_recompute_from_draws():
    """The shipped per-cell scores equal a recomputation from the draws, bit for bit."""
    cells = panel_module.load_cells()
    rng = random.Random(0)
    for c in rng.sample(cells, 12):
        support = P.score_support(c["legal"])
        assert P.top1(c["forecast"], c["target_draws"]) == c["top1"]
        assert P.jsd_bits(c["forecast"], c["target_draws"], support) == pytest.approx(c["jsd_bits"], abs=1e-12)
        assert P.matched_excess_fast(c["forecast"], c["target_draws"], support,
                                     seed=c["cell_id"]) == pytest.approx(c["corrected_cell_seed"], abs=1e-12)
        assert P.matched_excess_fast(c["forecast"], c["target_draws"], support) == pytest.approx(c["corrected_fixed_seed"], abs=1e-12)


def test_panel_design_counts():
    cells = panel_module.load_cells()
    assert len(cells) == 3168
    for setting, n in (("office", 48), ("contracting", 64), ("engineering", 64)):
        sub = [c for c in cells if c["setting"] == setting]
        assert len({c["decision_id"] for c in sub}) == n
        assert all(len(c["forecast"]) == 8 for c in sub)
        assert len(sub) == n * 9 * 2


FORBIDDEN = [
    re.compile(r"[A-Za-z]:[\\/]"),           # absolute Windows paths
    re.compile(r"/(home|Users|mnt)/"),       # absolute POSIX paths
    re.compile(r"sk-[A-Za-z0-9]{8,}"),       # API-key-like strings
    re.compile(r"https?://"),
    re.compile(r"cost_usd|response_id|gen-[0-9a-f]{8}", re.I),
]


def test_public_data_files_are_clean():
    files = sorted(p for p in _common.DATA_DIR.iterdir() if p.is_file())
    assert files
    for path in files:
        raw = path.read_bytes()
        if path.suffix == ".gz":
            import gzip

            raw = gzip.decompress(raw)
        text = raw.decode("utf-8")
        assert "\r" not in text, path.name
        for pattern in FORBIDDEN:
            assert not pattern.search(text), (path.name, pattern.pattern)


# ---------------------------------------------------------------------
# Figures 3 and 7: modal actions, corrected distance, smoothed distance, bootstrap


def test_shipped_scores_recompute_from_shipped_draws():
    bank = defaultdict(dict)
    legal = {}
    for r in read_csv("fig03_replay_bank.csv"):
        bank[(r["setting"], r["decision_id"])][r["model"]] = tokens(r["draws"])
        legal[(r["setting"], r["decision_id"])] = tokens(r["legal_actions"])
    env = {"office": "commons", "contracting": "ledger", "engineering": "forge"}
    scores = read_csv("fig03_pair_scores.csv")
    for row in (scores[0], scores[len(scores) // 2], scores[-1]):
        key = (row["setting"], row["decision_id"])
        da, db = bank[key][row["model_a"]], bank[key][row["model_b"]]
        assert modal_action(da) == row["modal_a"] and modal_action(db) == row["modal_b"]
        value = corrected_jsd(da, db, legal[key],
                              key=f"{env[row['setting']]}:{row['decision_id']}:{row['model_a']}|{row['model_b']}")
        assert value == pytest.approx(float(row["corrected_bits"]), abs=1e-12)
    own = defaultdict(dict)
    for r in read_csv("fig07_own_actions.csv"):
        own[(r["setting"], r["bank"], r["decision_id"])][r["model"]] = (tokens(r["draws"]), tokens(r["legal_actions"]))
    for row in read_csv("fig07_distance.csv")[::97]:
        if row["bank"] == "trio":
            continue
        cell = own[(row["setting"], row["bank"], row["decision_id"])]
        (da, lg), (db, _) = cell[row["model_a"]], cell[row["model_b"]]
        assert raw_jsd(da, db, lg) == pytest.approx(float(row["distance_bits"]), abs=1e-12)


def test_build_reproduces_printed_values(tmp_path):
    from selfother.stage0.ordinary import fig03_distinctness, fig07_similarity

    fig03 = fig03_distinctness.build(tmp_path, from_draws=False)[0]["values"]
    assert round(100 * fig03["office_pooled"]) == 62
    assert (round(100 * fig03["contracting_sonnet_grok_lo"]), round(100 * fig03["contracting_sonnet_grok_hi"])) == (17, 40)
    assert fig03["engineering_n_interactions"] == 23 and fig03["all_corrected_above_zero"] == 1.0
    items = {it["id"]: it["values"] for it in fig07_similarity.build(tmp_path, from_draws=False)}
    assert f"{items['fig07a']['contracting_gemini37_sonnet']:.3f}" == "0.535"
    assert f"{items['fig07a']['engineering_glm53_grok_hi']:.2f}" == "0.40"
    assert items["fig07a"]["office_luna_sonnet"] == items["fig07a"]["office_sonnet_luna"]
    assert f"{items['fig07b']['office_spearman_rho']:.2f}" == "-0.27"
    assert f"{items['fig07b']['sonnet_grok_error']:.3f}" == "0.470"
    for name in ("fig03_distinctness.csv", "fig03_distinctness.svg", "fig07a_own_action_distance.png",
                 "fig07b_office_distance_vs_error.md"):
        assert (tmp_path / name).exists()


# ---------------------------------------------------------------------
# Figure 10 and the similarity correlations: imprint, permutation null, CR1 slopes


def test_fig10_build_reproduces_report(tmp_path):
    from selfother.stage0.ordinary import fig10_imprint
    (item,) = fig10_imprint.build(tmp_path, from_draws=False)
    v = item["values"]
    assert item["id"] == "fig10"
    # the frozen output's 4-decimal values, which the report rounds to 3
    assert (v["office_situation"], v["office_situation_lo"], v["office_situation_hi"]) == (0.0319, 0.0165, 0.0501)
    assert (v["contracting_situation"], v["contracting_situation_lo"], v["contracting_situation_hi"]) == (0.0176, 0.0, 0.0394)
    assert (v["engineering_situation"], v["engineering_situation_lo"], v["engineering_situation_hi"]) == (0.0256, 0.0074, 0.0461)
    assert (v["office_full_record"], v["contracting_full_record"], v["engineering_full_record"]) == (0.0093, 0.0088, 0.0158)
    assert v["full_record_intervals_including_zero"] == 3
    assert (v["office_band_lo"], v["office_band_hi"]) == (-0.0149, 0.0144)
    assert v["contracting_full_record_appendix_estimator"] == 0.0056
    for name in item["outputs"]:
        assert (tmp_path / name).exists()


def test_fig10_distances_recompute_bit_identical():
    from selfother.stage0.ordinary.fig10_imprint import load_rows
    shipped, again = load_rows(), load_rows(from_draws=True)
    assert len(shipped) == len(again) == 997
    for a, b in zip(shipped, again):
        assert a["d_self"] == pytest.approx(b["d_self"], abs=1e-12)
        assert a["d_pop"] == pytest.approx(b["d_pop"], abs=1e-12)
        assert a["d_to_bank"] == pytest.approx(b["d_to_bank"], abs=1e-12)


def test_similarity_error_build_reproduces_report(tmp_path):
    from selfother.stage0.ordinary import similarity_error
    from selfother.stage0.ordinary.similarity_error import load_cells
    for name in ("simerr_pearson_cells.csv", "simerr_slope_cells.csv"):
        a, b = load_cells(name), load_cells(name, from_draws=True)
        for ca, cb in zip(a, b):
            assert ca["error_bits"] == pytest.approx(cb["error_bits"], abs=1e-12)
            assert ca["policy_distance_bits"] == pytest.approx(cb["policy_distance_bits"], abs=1e-12)
    (item,) = similarity_error.build(tmp_path, from_draws=False)
    v = item["values"]
    assert (v["contracting_r"], v["engineering_r"]) == (0.4258, 0.2273)
    assert (v["contracting_r_n"], v["engineering_r_n"]) == (128, 128)
    assert (v["contracting_r_perm_p"], v["engineering_r_perm_p"]) == (0.0, 0.0093)
    assert round(v["contracting_slope"], 6) == 0.08956
    assert [round(x, 6) for x in (v["contracting_slope_lo"], v["contracting_slope_hi"])] == [-0.195114, 0.374234]
    assert round(v["engineering_slope"], 6) == 0.063683
    assert [round(x, 6) for x in (v["engineering_slope_lo"], v["engineering_slope_hi"])] == [-0.110724, 0.23809]


# ---------------------------------------------------------------------
# Figure 16: the perspective study's bootstrap and paired differences


def test_fig16_build(tmp_path):
    from selfother.stage0.ordinary import fig16_perspective as F

    (item,) = F.build(tmp_path, from_draws=False)
    assert item["id"] == "fig16"
    for name in item["outputs"]:
        assert (tmp_path / name).exists()
    values = item["values"]
    # frozen study output (results.json), bit for bit
    assert values["office_ordinary_all"] == 0.011917217244453056
    assert values["office_ordinary_all_lo"] == 0.0003824472154712448
    assert values["office_ordinary_all_hi"] == 0.025885145047290777
    assert values["contracting_ordinary_all"] == 0.0003094035103973901
    assert values["engineering_goal_all_hi"] == 0.012242695793550026
    assert values["office_ordinary_all_top1"] == -0.0125
    assert values["engineering_goal_all_top1_hi"] == 0.0626865671641791
    assert values["n_decisions_min"] == 48 and values["n_decisions_max"] == 64
    assert all(values[f"{s}_{c}_draws_per_view"] == 16 for s in F.SETTINGS for c in F.CONDITIONS)
    # no Top-1 interval excludes zero
    for s in F.SETTINGS:
        for c in F.CONDITIONS:
            for who in ("all", *F.FORECASTERS):
                lo, hi = values[f"{s}_{c}_{who}_top1_lo"], values[f"{s}_{c}_{who}_top1_hi"]
                assert lo <= 0.0 <= hi


def test_fig16_scores_from_draws_match_shipped_columns():
    from selfother.stage0.ordinary import fig16_perspective as F

    decisions, cells = F.load()
    picked = [cells[i] for i in range(0, len(cells), 290)]      # 12 cells across all six studies
    scored = F.score_cells(decisions, picked, workers=1)
    for shipped, again in zip(picked, scored):
        assert again["raw_jsd"] == pytest.approx(float(shipped["raw_jsd"]), abs=1e-12)
        assert again["excess_jsd"] == pytest.approx(float(shipped["excess_jsd"]), abs=1e-12)
        assert repr(again["top1"]) == shipped["top1"]


# ---------------------------------------------------------------------
# Reasoning appendix: exact means, bootstraps, excess scores


def test_stage0_reasoning_build(tmp_path):
    from selfother.stage0.ordinary import reasoning

    items = {it["id"]: it for it in reasoning.build(tmp_path, from_draws=True)}
    assert set(items) == {"reasoning_target", "reasoning_summaries", "reasoning_coverage"}
    for it in items.values():
        for name in it["outputs"]:
            assert (tmp_path / name).exists()
    v = items["reasoning_target"]["values"]
    assert (v["office_n"], v["contracting_n"], v["engineering_n"]) == (243, 129, 186)
    assert f"{v['contracting_change']:.3f}" == "-0.046"
    assert (f"{v['contracting_change_lo']:.3f}", f"{v['contracting_change_hi']:.3f}") == ("-0.057", "-0.030")
    assert f"{v['engineering_change']:.3f}" == "0.008"
    assert f"{v['engineering_redacted_change']:.3f}" == "0.031"
    assert (v["contracting_named_n"], v["contracting_unnamed_n"]) == (24, 105)
    assert f"{v['contracting_named_change']:.3f}" == "-0.117"
    assert f"{v['card_contracting_gain']:.2f}" == "0.04"
    # the report prints 0.047; the stored bound rounds to 0.046 (see docs/ERRATA.md)
    assert f"{v['office_change_hi']:.3f}" == "0.046"
    s = items["reasoning_summaries"]["values"]
    assert [f"{s[k]:.3f}" for k in ("office_summary_vs_full", "office_summary_vs_full_lo",
                                     "office_summary_vs_full_hi")] == ["0.042", "0.007", "0.081"]
    c = items["reasoning_coverage"]["values"]
    assert (c["office_luna_readable"], c["contracting_luna_readable"], c["engineering_luna_readable"]) == (0, 640, 623)
    assert (c["office_luna_responses"], c["contracting_luna_responses"], c["engineering_luna_responses"]) == (768, 1312, 1099)


# ---------------------------------------------------------------------
# Other results cards: bootstraps, permutation test, Engineering estimator


def test_other_results_build(tmp_path):
    from selfother.stage0.ordinary import other_results

    items = {item["id"]: item for item in other_results.build(tmp_path, from_draws=False)}
    assert set(items) == {"other_new_versions", "other_model_names", "other_watched"}
    for item in items.values():
        for name in item["outputs"]:
            assert (tmp_path / name).exists()
    nv = items["other_new_versions"]["values"]
    assert round(nv["office_luna_sol"], 6) == 0.136203
    assert [round(nv["office_luna_sol_lo"], 4), round(nv["office_luna_sol_hi"], 4)] == [0.0342, 0.2551]
    assert round(nv["contracting_sonnet_fable5"], 6) == 0.156802
    assert [round(nv["office_grok_grok46_lo"], 4), round(nv["office_grok_grok46_hi"], 4)] == [0.0043, 0.0266]
    mn = items["other_model_names"]["values"]
    assert [round(mn[k], 4) for k in ("contracting_cue_self", "contracting_cue_self_lo",
                                      "contracting_cue_self_hi")] == [-0.0191, -0.036, -0.0053]
    assert round(mn["office_cue_name"], 4) == 0.0002
    assert mn["engineering_cue_self"] == -0.04968147902751373
    assert mn["engineering_cue_self_lo"] == -0.08562243450070553
    assert abs(mn["engineering_cue_name_hi"] - 0.002400377966321636) < 1e-15
    w = items["other_watched"]["values"]
    assert (round(w["office_moved"], 4), round(w["office_bar"], 4)) == (0.0336, 0.1526)
    assert (w["office_p"], w["contracting_p"], w["engineering_p"]) == (0.0389, 0.3842, 0.71975)


def test_other_results_scores_recompute_from_counts():
    """The shipped per-row scores equal a rescoring from the shipped counts and draws."""
    from selfother.stage0.ordinary import other_results as m
    from selfother.stage0.ordinary._common import read_csv

    for row in read_csv("other_new_versions.csv"):
        assert m.bridge_x(row) == float(row["x_matched_bits"])
    targets = {(t["setting"], t["position_id"], t["target"]): t
               for t in read_csv("other_model_names_targets.csv")}
    rows = read_csv("other_model_names.csv")
    engineering = [r for r in rows if r["setting"] == "engineering"][:24]
    for row in [r for r in rows if r["setting"] != "engineering"] + engineering:
        assert m.cue_cell_x(row, targets) == pytest.approx(float(row["x_bits"]), abs=1e-12)
    for row in read_csv("other_watched.csv"):
        shipped = m.watched_scores(row, from_draws=False)
        assert m.watched_scores(row, from_draws=True) == pytest.approx(shipped, abs=1e-12)
