"""Stage 0, private goals: the ported estimators, the public data files and every printed number."""

from __future__ import annotations

import json
import math
import random
import re
import statistics as st
from collections import defaultdict
from pathlib import Path

import pytest

from selfother.stage0.__main__ import _matches
from selfother.stage0.goals import causal
from selfother.stage0.goals._common import DATA_DIR, REPO_ROOT, clustered_ci_mean, exact_mean

EXPECTED = json.loads((REPO_ROOT / "results" / "expected" / "goals.json").read_text(encoding="utf-8"))


# ------------------------------------------------------------------ estimators


def _clustered_ci_reference(pairs, reps=4000, seed=41):
    """``commons_v2_g1a._clustered_ci`` as the study wrote it, for comparison."""
    by_cluster = defaultdict(list)
    for cluster, value in pairs:
        by_cluster[cluster].append(value)
    clusters = sorted(by_cluster)
    rng = random.Random(seed)
    boot = []
    for _ in range(reps):
        copies = {}
        for i, cluster in enumerate(rng.choices(clusters, k=len(clusters))):
            copies[f"{cluster}~{i}"] = by_cluster[cluster]
        values = [v for group in copies.values() for v in group]
        if values:
            boot.append(st.mean(values))
    boot.sort()
    return ([round(boot[int(0.025 * len(boot))], 4),
             round(boot[int(0.975 * len(boot)) - 1], 4)], len(clusters))


def test_exact_mean_equals_statistics_mean():
    rng = random.Random(7)
    for _ in range(500):
        values = [rng.uniform(-1, 1) * 10 ** rng.randint(-9, 2) for _ in range(rng.randint(1, 200))]
        assert exact_mean(values) == st.mean(values)


def test_clustered_ci_matches_the_study_function():
    rng = random.Random(3)
    pairs = [(f"p{rng.randint(0, 30):02d}", round(rng.gauss(0.05, 0.1), 6)) for _ in range(120)]
    assert clustered_ci_mean(pairs, reps=500) == _clustered_ci_reference(pairs, reps=500)


@pytest.mark.parametrize("dist,jsd", [
    (lambda t, a: causal.office_distribution(t, a), causal.office_jsd),
    (lambda t, a: causal.ledger_smoothed({x: t.count(x) for x in set(t)}, a), causal.ledger_jsd),
    (causal.forge_smoothed, causal.forge_jsd),
])
def test_divergences_are_symmetric_bounded_and_zero_on_identical(dist, jsd):
    legal = ["A", "B", "C", "D"]
    p, q = dist(["A", "A", "B"], legal), dist(["C", "D", "D"], legal)
    assert jsd(p, q) == jsd(q, p)
    assert 0.0 < jsd(p, q) < 1.0
    assert abs(jsd(p, p)) < 1e-15


def test_permutation_null_on_a_two_episode_block():
    """Two episodes, one block: the only relabelings are identity and swap, so every
    replicate returns the observed value and the floor equals it."""
    shown = {"e1": {"s": "X"}, "e2": {"s": "Y"}}
    draws = {"e1": "a", "e2": "b"}

    def values(assignment):
        labels = sorted(assignment)
        return {"row": 1.0 if assignment[labels[0]]["s"] != assignment[labels[1]]["s"] else 0.0}

    null = causal.permutation_null(values, shown, {"blk": ["e1", "e2"]}, reps=50, seed=1)
    assert null["observed"]["row"] == 1.0
    assert null["floor"]["row"] == 1.0
    assert null["p_value"]["row"] == 1.0
    assert draws  # the draws never move; only labels do


def test_office_rows_rebuild_from_actions():
    """The from-draws path reproduces the shipped Office per-row table exactly."""
    episodes, legal = causal.office_episodes(), causal.office_alphabets()
    shipped = causal._office(False)
    for arm in causal.ARMS:
        rebuilt = causal.office_rows(episodes, arm, legal)
        key = ("scenario", "turn", "seat", "pair", "jsd", "floor", "excess")
        assert [tuple(r[k] for k in key) for r in rebuilt] == \
               [tuple(r[k] for k in key) for r in shipped[arm]]


# ------------------------------------------------------------------ data files

FORBIDDEN = [r"openrouter", r"cost_usd", r"\bsk-", r"[A-Za-z]:\\", r"/Users/", r"\\Users\\",
             r"gen-[0-9A-Za-z]{8,}", r"response_id", r"salt"]


def _data_files():
    return sorted(p for p in DATA_DIR.iterdir() if p.is_file())


def test_public_data_files_are_clean_utf8_lf_and_documented():
    files = _data_files()
    assert files, "no public data files"
    schema = (DATA_DIR / "SCHEMA.md").read_text(encoding="utf-8")
    for path in files:
        raw = path.read_bytes()
        if path.suffix == ".gz":
            import gzip

            raw = gzip.decompress(raw)
        text = raw.decode("utf-8")
        assert "\r" not in text, f"{path.name} has CR line endings"
        for pattern in FORBIDDEN:
            assert not re.search(pattern, text, flags=re.IGNORECASE), f"{path.name}: {pattern}"
        if path.name != "SCHEMA.md":
            assert f"`{path.name}`" in schema, f"{path.name} is not described in SCHEMA.md"
            if path.suffix == ".gz":
                assert len(raw) > 1_000_000
            else:
                assert len(raw) < 1_500_000, f"{path.name} is large; gzip it"


# ----------------------------------------------------------- every printed number


@pytest.fixture(scope="module")
def stage0_items(tmp_path_factory):
    from selfother.stage0 import goals

    return goals.run(tmp_path_factory.mktemp("goals"))


def test_every_expected_value_is_produced_and_matches(stage0_items):
    produced = {it["id"]: it["values"] for it in stage0_items}
    missing, wrong = [], []
    for claim, specs in EXPECTED.items():
        for name, spec in specs.items():
            if name not in produced.get(claim, {}):
                missing.append(f"{claim}.{name}")
                continue
            value = produced[claim][name]
            assert math.isfinite(value)
            if not _matches(value, spec) and not spec.get("known_difference"):
                wrong.append(f"{claim}.{name}: {value!r} vs {spec['printed'] if 'printed' in spec else spec}")
    assert not missing, missing
    assert not wrong, wrong


def test_outputs_exist(stage0_items, tmp_path_factory):
    for it in stage0_items:
        assert it["outputs"], it["id"]
        for name in it["outputs"]:
            assert re.fullmatch(r"[a-z0-9_]+\.(csv|md|svg|png)", name), name
