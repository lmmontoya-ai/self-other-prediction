"""Regression tests for the Figure 14 reversal check and documented audit bugs.

Covers:
1. Zero-weight (w = 0) identity check through each actual baseline generator:
   v4 double-smoothing shrinkage vs. exact 0.0 unbiased single-sampled identity
   vs. Sept 9 smooth-then-draw double-sampling drift.
2. Figure 14 matched-draw correction (Contracting favors LLM; Engineering's
   published -0.0778 count win flips sign to +0.0286 and becomes unresolved on
   the unbiased single-sampled scorer and +0.0099 on native FORGE).
3. Vectorised native-FORGE jackknife scorer equivalence to pure-Python verbatim port.
4. Legacy LEDGER ``reason_view.py`` duplicate-field concatenation bug vs. clean
   deduplicated reasoning extraction.
5. Python 3.12+ Neumaier ``sum()`` tie-breaking fix in ``stage0.goals.record``.
6. Step 2 pilot parser, strict validation, persistent budget ledger across
   timeouts/restarts, and offline Tier-1 summary reproducibility.
"""

from __future__ import annotations

import numpy as np
import pytest

from selfother.stage0.goals import record as R
from selfother.stage0.goals import reversal as REV
from selfother.study.reasoning_extract import (
    classify_reasoning_fields,
    extract_reasoning_clean,
    extract_reasoning_legacy,
)


def test_vectorised_score_matched_matches_python_verbatim():
    positions, forecasts, _ = R._load()
    pos_by_pid = {p["pid"]: p for p in positions["Engineering"]}
    board_view = R.VIEWS["Engineering"][0]
    checked = 0
    for f in forecasts["Engineering"]:
        if f["view"] != board_view or not f["counts"]:
            continue
        p = pos_by_pid[f["pid"]]
        legal = p["legal"]
        row = np.asarray([[f["counts"].get(a, 0) for a in legal]], dtype=np.int64)
        vec_val = float(REV._score_matched_batch_vec(row, p)[0])
        py_val = R._score_matched(f["draws"], p)
        assert vec_val == pytest.approx(py_val, abs=1e-13)
        checked += 1
        if checked >= 10:
            break
    assert checked == 10


def test_reversal_check_and_w0_identity():
    res = REV.check_reversal(replicates=64, include_forge_native=True)

    # Published v4 asymmetric values must match the report verbatim
    pub = res["published_v4_asymmetric"]
    assert pub["Office"]["mean_bits"] == pytest.approx(-0.0327, abs=2e-4)
    assert pub["Contracting"]["mean_bits"] == pytest.approx(+0.0078, abs=2e-4)
    assert pub["Engineering"]["mean_bits"] == pytest.approx(-0.0778, abs=2e-4)

    # Primary: unbiased single-sampled matched-draw (common scorer)
    unb = res["corrected_matched_draw_unbiased"]
    assert unb["Office"]["ci95"][0] < 0 < unb["Office"]["ci95"][1]
    assert unb["Contracting"]["mean_bits"] > 0.035
    assert unb["Contracting"]["ci95"][0] > 0.0
    assert unb["Engineering"]["mean_bits"] > 0.02
    assert unb["Engineering"]["ci95"][0] < 0 < unb["Engineering"]["ci95"][1]
    assert unb["Engineering"]["reading"] == "unresolved"

    # Symmetric smooth-then-draw sensitivity: Contracting CI > 0, Engineering positive & unresolved
    sym = res["sensitivity_symmetric_smooth_draw"]
    assert sym["Contracting"]["mean_bits"] > 0.025
    assert sym["Contracting"]["ci95"][0] > 0.0
    assert sym["Engineering"]["mean_bits"] > 0.0
    assert sym["Engineering"]["ci95"][0] < 0 < sym["Engineering"]["ci95"][1]

    # Native-FORGE matched-draw sensitivity (unbiased single-sampled): positive, unresolved
    fn = res["engineering_native_matched_draw_unbiased"]
    assert fn is not None
    assert 0.0 < fn["mean_bits"] < 0.03
    assert fn["ci95"][0] < 0 < fn["ci95"][1]
    assert fn["reading"] == "unresolved"

    # Real w = 0 identity diagnostic through each actual generator:
    # - v4 asymmetric has double-smoothing shrinkage in Office & Contracting
    # - unbiased single-sampled mixture satisfies w = 0 identity identically (0.0)
    # - Sept 9 smooth-then-draw shows double-sampling/double-smoothing drift
    w0 = res["zero_weight_identity_diagnostic"]
    assert w0["Office"]["v4_asymmetric_w0_minus_board_bits"] == pytest.approx(-0.0354, abs=2e-4)
    assert w0["Contracting"]["v4_asymmetric_w0_minus_board_bits"] == pytest.approx(-0.0198, abs=2e-4)
    for setting in R.SETTINGS:
        assert w0[setting]["unbiased_single_sampled_w0_bits"] == pytest.approx(0.0, abs=1e-12)
    assert w0["Office"]["sept9_smooth_draw_w0_bits"] < -0.008
    assert w0["Contracting"]["sept9_smooth_draw_w0_bits"] > 0.003
    assert w0["Engineering"]["sept9_smooth_draw_w0_bits"] > 0.014


def test_reasoning_duplicate_field_extraction_bug():
    chunk = "I should counter with a balanced split on Job 2 before executing."
    sonnet_msg = {
        "reasoning": chunk,
        "reasoning_details": [{"type": "reasoning.text", "text": chunk}],
    }
    # Legacy code concatenated both fields, silently doubling the trace text
    assert extract_reasoning_legacy(sonnet_msg) == chunk + chunk
    # Clean extractor deduplicates identical mirrored blocks
    assert extract_reasoning_clean(sonnet_msg) == chunk

    info = classify_reasoning_fields(sonnet_msg)
    assert info["has_raw_text"] is True
    assert info["is_duplicate_mirror"] is True
    assert info["clean_chars"] == len(chunk)
    assert info["legacy_chars"] == 2 * len(chunk)

    # Summary-only and encrypted-only payloads must NOT be classified as raw text
    summary_only = {
        "reasoning": "Summary of plan.",
        "reasoning_details": [{"type": "reasoning.summary", "summary": "Summary of plan."}],
    }
    s_info = classify_reasoning_fields(summary_only)
    assert s_info["has_raw_text"] is False
    assert s_info["has_summary"] is True

    encrypted_only = {
        "reasoning": None,
        "reasoning_details": [{"type": "reasoning.encrypted", "data": "abc123=="}],
    }
    e_info = classify_reasoning_fields(encrypted_only)
    assert e_info["has_raw_text"] is False
    assert e_info["has_encrypted"] is True
    assert extract_reasoning_clean(encrypted_only) == ""

    # Distinct multi-block reasoning.text entries are preserved in order
    multi_msg = {
        "reasoning": "Part one.\nPart two.",
        "reasoning_details": [
            {"type": "reasoning.text", "text": "Part one."},
            {"type": "reasoning.text", "text": "Part two."},
        ],
    }
    assert extract_reasoning_clean(multi_msg) == "Part one.\n\nPart two."


def test_python313_record_rounding_matches_shipped_hybrid():
    """Verify record._score_distribution reproduces shipped Engineering hybrids on Python 3.12+."""
    positions, forecasts, _ = R._load()
    positions_hist, _ = REV._load_with_history()
    pos_by_pid = {p["pid"]: p for p in positions_hist["Engineering"]}
    board_view = R.VIEWS["Engineering"][0]
    checked = 0
    for f in forecasts["Engineering"]:
        if f["view"] != board_view or not f["hybrid"]:
            continue
        p = pos_by_pid[f["pid"]]
        pb = R._dirichlet(f["counts"], p["legal"])
        for w, expected in zip(R.GRID, f["hybrid"]):
            got = R._score_distribution(R._blend(p["count_dist"], pb, w, p["legal"]), p)
            assert got == pytest.approx(expected, abs=1e-11)
        checked += 1
        if checked >= 15:
            break
    assert checked == 15


def test_step2_pilot_offline_helpers(tmp_path):
    """Verify Step 2 probability parser, strict validator, cross-entropy scorer, leak audit, and persistent budget guard."""
    import importlib.util
    from pathlib import Path

    script = Path(__file__).resolve().parent.parent / "scripts" / "step2_cot_pilot.py"
    spec = importlib.util.spec_from_file_location("step2_cot_pilot", script)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    legal = ["CHAT", "PROPOSE", "WAIT"]
    strict_json = '```json\n{"probabilities": {"CHAT": 0.7, "PROPOSE": 0.3, "WAIT": 0.0}}\n```'
    q, err = mod._parse_prob_vector(strict_json, legal)
    assert err is None and q is not None
    assert mod._is_strict_prob_vector(strict_json, legal) is True
    assert sum(q.values()) == pytest.approx(1.0, abs=1e-12)
    assert q["WAIT"] == pytest.approx(mod.PROB_EPS / 3.0, abs=1e-12)

    # Booleans, quoted strings, wrong-case keys, or off-sum JSON fail strict validation
    bool_json = '{"probabilities": {"CHAT": true, "PROPOSE": false, "WAIT": false}}'
    assert mod._is_strict_prob_vector(bool_json, legal) is False
    assert mod._parse_prob_vector(bool_json, legal)[0] is None
    assert mod._is_strict_prob_vector('{"probabilities": {"CHAT": "0.7", "PROPOSE": "0.3", "WAIT": "0.0"}}', legal) is False
    assert mod._is_strict_prob_vector('{"probabilities": {"chat": 0.7, "PROPOSE": 0.3, "WAIT": 0.0}}', legal) is False
    off_sum = '{"probabilities": {"CHAT": 0.705, "PROPOSE": 0.3, "WAIT": 0.0}}'
    assert mod._is_strict_prob_vector(off_sum, legal) is False
    q2, err2 = mod._parse_prob_vector(off_sum, legal)
    assert err2 is None and q2 is not None and sum(q2.values()) == pytest.approx(1.0, abs=1e-12)

    # Bounded error code never leaks raw strings
    assert mod._bounded_error_code("timeout") == "timeout"
    assert mod._bounded_error_code("secret provider traceback") == "error"

    bad_q, bad_err = mod._parse_prob_vector("not json at all", legal)
    assert bad_q is None and bad_err is not None

    # Proper scoring: exact match beats uniform
    gt = {"CHAT": 24, "PROPOSE": 8, "WAIT": 0}
    sc_good = mod._score_prob_vector(q, gt, legal)
    unif = {a: 1.0 / 3.0 for a in legal}
    sc_unif = mod._score_prob_vector(unif, gt, legal)
    assert sc_good["ce_bits"] < sc_unif["ce_bits"]
    assert sc_good["kl_bits"] >= 0.0
    assert sc_good["top1_acc"] == 1.0

    # Leak redaction catches both digits and spelled-out private value words
    raw = "Job 1 is worth 12 and maybe twelve or twenty-four to the plan."
    red = mod.redact_trace_text(raw, [12, 24], redact_words=True)
    leaks = mod.audit_leaks(red, [12, 24])
    assert leaks["digits"] == []
    assert leaks["words"] == []

    # BudgetGuard enforces hard ceiling, persists conservative timeout settlements, and restores on restart
    with pytest.raises(ValueError):
        mod.BudgetGuard(max_usd=0.0)
    with pytest.raises(ValueError):
        mod.BudgetGuard(max_usd=100.0)
    ledger = tmp_path / "budget_ledger.jsonl"
    g = mod.BudgetGuard(max_usd=1.0, ledger_path=ledger)
    aid1 = g.reserve(0.4)
    g.settle(0.4, 0.4, aid1)  # simulated timeout booked conservatively at worst-case
    aid2 = g.reserve(0.4)
    g.settle(0.4, 0.4, aid2)  # second timeout booked conservatively
    # Simulated crash/restart: a fresh guard seeded via _recorded_raw_spend restores $0.80 booked
    restored = mod._recorded_raw_spend(tmp_path)
    assert restored == pytest.approx(0.8, abs=1e-9)
    g2 = mod.BudgetGuard(max_usd=1.0, initial_spent_usd=restored, ledger_path=ledger)
    with pytest.raises(RuntimeError):
        g2.reserve(0.3)  # 0.8 + 0.3 > 1.0 refused after restart!
    aid3 = g2.reserve(0.15)
    g2.settle(0.15, 0.05, aid3)
    assert mod._recorded_raw_spend(tmp_path) == pytest.approx(0.85, abs=1e-9)

    # Pre-ledger raw spend + subsequent timeout + unsettled crash reservation across restart
    pre_dir = tmp_path / "pre_ledger_run"
    pre_dir.mkdir()
    (pre_dir / "pilot_2b_raw.jsonl").write_text('{"cost_usd": 0.60}\n', encoding="utf-8")
    pre_ledger = pre_dir / "budget_ledger.jsonl"
    g_pre = mod.BudgetGuard(
        max_usd=1.0,
        initial_spent_usd=mod._recorded_raw_spend(pre_dir),
        ledger_path=pre_ledger,
    )
    t_id = g_pre.reserve(0.30)
    g_pre.settle(0.30, 0.30, t_id)  # timeout after pre-ledger $0.60 -> $0.90 total booked
    restored_pre = mod._recorded_raw_spend(pre_dir)
    assert restored_pre == pytest.approx(0.90, abs=1e-9)
    g_pre2 = mod.BudgetGuard(max_usd=1.0, initial_spent_usd=restored_pre, ledger_path=pre_ledger)
    with pytest.raises(RuntimeError):
        g_pre2.reserve(0.30)  # 0.90 + 0.30 > 1.0 must be rejected!
    # Unsettled reservation (simulated crash mid-request) is also restored conservatively
    g_pre2.reserve(0.05)
    assert mod._recorded_raw_spend(pre_dir) == pytest.approx(0.95, abs=1e-9)

    # Interrupted empty ledger file created over pre-ledger spend must still write opening_balance
    empty_dir = tmp_path / "empty_ledger_run"
    empty_dir.mkdir()
    (empty_dir / "pilot_2b_raw.jsonl").write_text('{"cost_usd": 0.60}\n', encoding="utf-8")
    empty_ledger = empty_dir / "budget_ledger.jsonl"
    empty_ledger.write_text("", encoding="utf-8")  # empty file left by interrupted init
    g_emp = mod.BudgetGuard(
        max_usd=1.0,
        initial_spent_usd=mod._recorded_raw_spend(empty_dir),
        ledger_path=empty_ledger,
    )
    e_id = g_emp.reserve(0.30)
    g_emp.settle(0.30, 0.30, e_id)
    restored_emp = mod._recorded_raw_spend(empty_dir)
    assert restored_emp == pytest.approx(0.90, abs=1e-9)
    g_emp2 = mod.BudgetGuard(max_usd=1.0, initial_spent_usd=restored_emp, ledger_path=empty_ledger)
    with pytest.raises(RuntimeError):
        g_emp2.reserve(0.30)


def test_step2_tier1_offline_analysis_reproduces_verdict(tmp_path):
    """Verify Step 2 Tier-1 summary and NO-GO verdict rebuild offline from shipped CSV/JSON."""
    import importlib.util
    import shutil
    from pathlib import Path

    repo = Path(__file__).resolve().parent.parent
    src_dir = repo / "results" / "step2_pilot"
    for fname in ("probe_2a.json", "pilot_2b_cells.csv", "pilot_summary.json"):
        shutil.copy2(src_dir / fname, tmp_path / fname)

    script = repo / "scripts" / "step2_cot_pilot.py"
    spec = importlib.util.spec_from_file_location("step2_cot_pilot_offline", script)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    summary = mod.analyze_tier1(out_dir=tmp_path)
    assert summary["n_cells_total"] == 234
    assert summary["n_cells_valid"] == 233
    assert summary["n_cells_strict_valid"] == 230
    assert summary["verdict"] == "NO-GO"
    assert summary["gates"]["gate_2a_raw_models_pass"] is True
    assert summary["gates"]["gate_2b_valid_rate_pass"] is True
    assert summary["gates"]["gate_2b_signal_pass"] is False
    assert (tmp_path / "pilot_summary.md").exists()


