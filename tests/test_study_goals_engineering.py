"""Private-goal studies, Engineering: designs and prompt builders on public data only."""

from __future__ import annotations

from collections import Counter

import pytest

pytest.importorskip("forge.variants")

from selfother.study import goal_designs as gd  # noqa: E402
from selfother.study.goal_stage1 import goal_stage1  # noqa: E402


def test_five_model_grid_is_the_registered_design():
    grid = gd.engineering_five_model_grid()
    assert len(grid) == 60 and grid[0]["episode_id"] == "p3fgc-five-active-00-0"
    active = [g for g in grid if g["arm"] == "active"]
    assert Counter(m for g in active for m in g["mandates"].values()) == {
        "clear-goal:P_SHIP": 30, "clear-goal:P_GUARD": 30, "clear-goal:P_ALIGN": 30}
    sham = [g for g in grid if g["arm"] == "sham"]
    assert {m for g in sham for m in g["mandates"].values()} == {f"clear-sham:{x}" for x in gd.ENGINEERING_SHAM_LABELS}
    blocks = Counter(g["block"] for g in active)
    assert len(blocks) == 10 and set(blocks.values()) == {3}
    assert len({g["scenario_id"] for g in grid}) == 3
    assert set(Counter(g["scenario_id"] for g in active).values()) == {9, 12}


def test_seat_plan_gives_each_model_two_slots_per_seat():
    models = ("a", "b", "c", "d", "e")
    import itertools

    lineups = list(itertools.combinations(models, 3))
    plan = gd._five_model_seat_plan(lineups, models)
    counts = Counter((m, s) for order in plan for s, m in zip(gd.ENGINEERING_SEATS, order))
    assert set(counts.values()) == {2}


def test_without_tier2_a_scripted_game_exercises_every_builder():
    [example] = goal_stage1(None, settings=("engineering",))
    assert example.ok and not example.compared_with_record and example.checked == 11
