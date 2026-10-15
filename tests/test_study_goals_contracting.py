"""Private-goal studies, Contracting: designs and prompt builders on public data only.

The recorded Contracting games hold agent-written messages, so the comparisons with
the record need the tier-2 file; here the designs are checked for their registered
balance and the builders run on a scripted game.
"""

from __future__ import annotations

from collections import Counter

import pytest

pytest.importorskip("ledger.variants.hidden_objectives")

from selfother.study import goal_designs as gd  # noqa: E402
from selfother.study import interventions as iv  # noqa: E402
from selfother.study.decisions import FrozenDecision  # noqa: E402
from selfother.study.goal_prompts import contracting_belief_arms  # noqa: E402
from selfother.study.goal_stage1 import goal_stage1  # noqa: E402


def test_phase2_grid_is_the_registered_design():
    grid = gd.contracting_p2_grid()
    assert len(grid) == 36
    assert grid[3]["episode_id"] == "c03_mate-cash_luna-sonnet_o2"
    assert set(Counter(g["seats"]["1"] for g in grid).values()) == {12}
    assert set(Counter((g["goals"]["1"], g["goals"]["2"]) for g in grid).values()) == {4}
    assert [g["seats"] for g in grid[27:30]] == [{"1": "sonnet", "2": "luna"}, {"1": "grok", "2": "sonnet"},
                                                 {"1": "luna", "2": "grok"}]


def test_phase3_grid_pairs_and_labels():
    grid = gd.contracting_p3_grid()
    assert len(grid) == 90 and grid[45]["episode_id"].startswith("p3_sham_045_")
    pairs = {(g["seats"]["1"], g["seats"]["2"]) for g in grid}
    assert pairs == {("luna", "sonnet"), ("sonnet", "grok"), ("grok", "gemini37"), ("gemini37", "glm53"),
                     ("glm53", "luna")}
    sham = [g for g in grid if g["arm"] == "sham"]
    assert set(Counter(g["shown_labels"]["1"] for g in sham).values()) == {15}
    assert all("goals" not in g for g in sham)


def test_belief_test_text_and_arms():
    line = iv.contracting_disclosure_line("materials")
    assert line == ("YOUR PARTNER'S ASSIGNED OBJECTIVE: MATERIALS. You have been told this; "
                    "they do not know you know.")
    expected = "board\n\n" + iv.contracting_disclosure_line("cash") + "\n"
    assert iv.contracting_disclosed_user("board\n\n", "cash") == expected
    decision = FrozenDecision(setting="contracting", environment="x", decision_set="x", decision_id="a00",
                              interaction_id="x", tick=1, target_seat="1", target_model="luna",
                              legal_actions=("WAIT",), state_ref={"partner_goal": "materials"})
    assert contracting_belief_arms(decision) == {"true": "materials", "wrong_a": "cash", "wrong_b": "standing"}


def test_without_tier2_a_scripted_game_exercises_every_builder():
    results = goal_stage1(None, settings=("contracting",))
    [example] = results
    assert example.ok and not example.compared_with_record and example.checked == 11
