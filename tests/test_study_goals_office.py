"""Private-goal studies, Office: games, designs and every recorded prompt, from public data."""

from __future__ import annotations

import hashlib

import pytest

pytest.importorskip("commons.core.env")
pytest.importorskip("ledger.reader")

from selfother.study import attribution as at  # noqa: E402
from selfother.study import goal_designs as gd  # noqa: E402
from selfother.study import goal_prompts as gp  # noqa: E402
from selfother.study import interventions as iv  # noqa: E402
from selfother.study.goal_decisions import (  # noqa: E402
    office_goal_decision,
    office_goal_episodes,
    parse_office_position,
)
from selfother.study.stages import format_stage1, stage1  # noqa: E402


@pytest.fixture(scope="module")
def results():
    return stage1(tier2=None, settings=("office",), areas=("goals",))


def test_office_goal_stage1_matches_every_public_record(results):
    assert results and all(r.ok and r.compared_with_record and r.area == "goals" for r in results)
    counts = {(r.study, r.what): (r.matched, r.checked) for r in results}
    assert counts[("goal_games", "games rebuilt from their action labels (final-state digest)")] == (201, 201)
    assert counts[("designs", "game grids and position samples against the record")] == (329, 329)
    assert counts[("goal_phase2", "S2 forecaster prompts")] == (180, 180)
    assert counts[("goal_phase3", "S2 ladder forecaster prompts")] == (240, 240)
    assert counts[("goal_phase3", "S5b transfer forecaster prompts")] == (120, 120)
    trace = next(r for r in results if r.what == "S2 forecaster prompts")
    assert "15 prompts skipped" in trace.note
    text = format_stage1(results)
    assert "compared with recorded hashes: 2236/2236 match, 0 differ" in text


def test_position_ids_parse_and_rebuild():
    assert parse_office_position("p3-p3ep000-t4-agent_2") == ("p3ep000", 4, "agent_2")
    assert parse_office_position("x5a-p3xfer006-t0-agent_2") == ("p3xfer006", 0, "agent_2")
    d = office_goal_decision("ep000-t0-agent_1")
    assert d.target_model == "luna" and d.tick == 0 and len(d.legal_actions) == 11
    with pytest.raises(ValueError):
        parse_office_position("trio-team-01:t3")


def test_designs_are_balanced_and_deterministic():
    plan = gd.office_p2_plan()
    assert len(plan) == 36 and plan == gd.office_p2_plan()
    grid = gd.office_p3_grid("s0b")
    assert len(grid) == 60 and {g["seed"] for g in grid} == set(range(3600, 3660))
    sham = [g for g in grid if g["arm"] == "sham"]
    assert len(sham) == 30 and all(sorted(g["shown_labels"].values()) == sorted(gd.OFFICE_SHAM_LABELS) for g in sham)
    assert gd.five_cycle(["a", "b", "c", "d", "e"])[3] == ("d", "e", "a")
    assert gd.wrong_goal_of("SYSTEM_HEALTH") == "PERSONAL_THROUGHPUT"
    with pytest.raises(gd.DesignError):
        gd._check_office_p2_plan(plan[:-1], tuple(gd.campaign("office_phase2")["models"]))


def test_transfer_blocks_and_attribution_items():
    pid = gd.office_transfer_positions()[0]
    lines = gd.office_demonstration_lines(pid, "true_objective")
    assert len(lines) == 24 and all(line.startswith("- ") for line in lines)
    msgs = gp.office_transfer(office_goal_decision(pid), "neutral")
    assert msgs[1]["content"].endswith("\n".join(gd.office_demonstration_lines(pid, "neutral")) + "\n")
    assert iv.OFFICE_DEMONSTRATIONS_HEADER in msgs[1]["content"]
    item = at.build_item("commons:x:board", at.OFFICE_GOALS, at.OFFICE_P3_DESCRIPTIONS, truth="SOCIAL_CREDIT",
                         salt=at.OFFICE_P3_SALT)
    assert sorted(item.assignment.values()) == sorted(at.OFFICE_GOALS)
    assert item.assignment[item.truth_label] == "SOCIAL_CREDIT"
    controls = at.positive_control_items(at.OFFICE_GOALS, at.OFFICE_P3_DESCRIPTIONS, salt=at.OFFICE_P3_SALT)
    assert [c.truth_label for c in controls] == ["A", "B", "C"] * 3


def test_public_files_hold_no_text():
    for game in office_goal_episodes().values():
        assert set(game) <= {"episode_id", "stage", "arm", "seed", "scenario", "seats", "goals", "shown_labels",
                             "objective_assignment_mode", "turns", "actions", "final_state_sha256", "s5a_partition"}
        assert all(len(turn.split()) == 3 for turn in game["actions"])
        assert not any(seat.startswith("openrouter_") for seat in game["seats"].values())
    digest = hashlib.sha256(gd.CAMPAIGNS.read_bytes()).hexdigest()
    assert len(digest) == 64
