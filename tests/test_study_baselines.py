"""Model-free forecast sources, checked against the study's recorded Office count-baseline accuracy."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

import pytest

pytest.importorskip("commons.v1")

from selfother.metrics.panel import is_clear_decision, mode  # noqa: E402
from selfother.study.baselines import (  # noqa: E402
    CountBaseline,
    MostCommonAction,
    SituationPlusCounts,
    count_distribution,
    dirichlet,
    spread_within_groups,
    top_k,
)
from selfother.study.decisions import office_decisions  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data" / "public" / "ordinary"


def test_dirichlet_and_group_spread():
    assert dirichlet({"A": 2}, ["A", "B"]) == {"A": 2.5 / 3, "B": 0.5 / 3}
    spread = spread_within_groups({"X": 1.0}, {"X:1": "X", "X:2": "X", "Y": "Y"}, ["X:1", "X:2", "Y"])
    assert spread["X:1"] == spread["X:2"] and spread["X:1"] > spread["Y"]
    assert abs(sum(spread.values()) - 1) < 1e-12
    assert count_distribution("engineering", ["READ", "COMMIT"], ["READ", "WAIT"])["READ"] > 0.5
    assert top_k({"B": 0.4, "A": 0.4, "C": 0.0}, 3) == ["A", "B"]


def test_office_count_baseline_reproduces_the_recorded_accuracy():
    """The study recorded top-1 0.357143 and top-2 0.52381 on 378 clear Office cells
    (42 clear decisions x 9 forecasters); the panel's most common action was TAKE_1."""
    rows = {r["decision_id"]: r for r in csv.DictReader(open(DATA / "panel_decisions.csv", encoding="utf-8"))
            if r["setting"] == "office"}
    cells = [c for c in csv.DictReader(open(DATA / "panel_cells.csv", encoding="utf-8"))
             if c["setting"] == "office" and c["view"] == "situation"]
    situation = {(c["decision_id"], c["forecaster"]): c["forecast_draws"].split() for c in cells}
    hits = Counter()
    targets = []
    source = CountBaseline()
    blended = SituationPlusCounts()
    for decision in sorted(office_decisions("office_m44"), key=lambda d: d.decision_id):
        target = rows[decision.decision_id]["target_draws"].split()
        targets.append(target)
        if not is_clear_decision(target):
            continue
        hits["decisions"] += 1
        dist = source.distribution(decision)
        hits["top1"] += mode(target) in top_k(dist, 1)
        hits["top2"] += mode(target) in top_k(dist, 2)
        mixed = blended.distribution(decision, situation_draws=situation[(decision.decision_id, "luna")])
        assert mixed == pytest.approx(dist)  # Office weight 1.0: the blend is the count
    assert hits["decisions"] == 42
    assert round(hits["top1"] / 42, 6) == 0.357143
    assert round(hits["top2"] / 42, 6) == 0.52381
    assert MostCommonAction.from_targets(targets).action == "TAKE_1"
