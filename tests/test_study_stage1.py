"""Stage 1 on the public Office decisions: every rebuilt prompt equals its recorded hash."""

from __future__ import annotations

import pytest

pytest.importorskip("commons.v1")
pytest.importorskip("ledger.reader")
pytest.importorskip("forge.reader")

from selfother.study.stages import format_stage1, stage1  # noqa: E402


@pytest.fixture(scope="module")
def results():
    return stage1(tier2=None, areas=("ordinary",))


def by_key(results):
    out = {}
    for r in results:
        out.setdefault((r.setting, r.study), []).append(r)
    return out


def test_office_runs_end_to_end_with_zero_mismatches(results):
    office = [r for r in results if r.setting == "office"]
    assert office and all(r.ok for r in office)
    assert all(r.compared_with_record for r in office)
    counts = {(r.study, r.what): (r.matched, r.checked) for r in office}
    assert counts[("panel", "forecaster prompts")] == (96, 96)
    assert counts[("perspective", "forecaster prompts")] == (96, 96)
    assert counts[("panel", "manifest (cell ids and manifest hash)")] == (1, 1)
    assert counts[("perspective", "manifest (cell ids and manifest hash)")] == (1, 1)
    assert counts[("actor", "target acting prompts")] == (48, 48)
    assert counts[("replay_bank", "turn-8 states (acting prompts are a function of the state)")] == (90, 90)
    names = [r for r in office if r.study == "model_names"][0]
    assert (names.matched, names.checked) == (54, 54)
    assert "27 CN prompts skipped" in names.note


def test_without_tier2_the_other_settings_run_scripted_examples(results):
    keyed = by_key(results)
    for setting in ("contracting", "engineering"):
        [example] = keyed[(setting, "scripted_example")]
        assert example.ok and not example.compared_with_record and example.checked == 5


def test_summary_states_what_was_compared(results):
    text = format_stage1(results)
    assert "compared with recorded hashes: 386/386 match, 0 differ" in text
    assert "need the tier-2 records" in text
