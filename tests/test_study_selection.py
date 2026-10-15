"""Moment selection: the published salt, the keyed ranks and each algorithm's rules (no private data)."""

from __future__ import annotations

import hashlib
import json
from collections import Counter

import pytest

from selfother.study import selection as sel


def test_published_salt_matches_the_hash_the_manifests_recorded():
    salt = sel.ledger_salt()
    from selfother.study.stages import load_hashes

    recorded = load_hashes("panel_contracting")["manifest_header"]["source"]["salt_sha256"]
    assert hashlib.sha256(salt.encode()).hexdigest() == recorded


def _rows(n):
    phases = ("negotiation", "execution", "endgame")
    return [{"eid": f"e{i % 5}", "tick": i, "phase": phases[i % 3], "tradeoff": i % 4 == 0, "trust": i % 11 == 0,
             "key": hashlib.sha256(f"s|{i}".encode()).hexdigest()} for i in range(n)]


def test_ledger_precedence_quotas_and_extension():
    rows = _rows(200)
    picked = sel.ledger_precedence(rows)
    assert len(picked) == 48 and len({(r["eid"], r["tick"]) for r in picked}) == 48
    assert sum(r["tradeoff"] for r in picked[:12]) == 12
    q0 = sel.q0_selection(rows, "s")
    e1 = sel.e1_selection(rows, q0["moments"])
    assert e1["moments"][:48] == q0["moments"] and e1["n"] == 64
    r1 = sel.r1_selection(rows[:40])
    assert r1["picked"] == 40 and set(r1["quota_shortfall"]) <= {"tradeoff", "trust"}


def test_study_json_bytes_use_windows_line_endings():
    data = sel.study_json_bytes({"a": [1]})
    assert data == json.dumps({"a": [1]}, indent=1).replace("\n", "\r\n").encode() + b"\r\n"


def test_forge_keyed_rank_and_balanced_selection():
    assert sel.keyed_rank("k", "a", 1) == sel.keyed_rank("k", "a", "1")
    rows = []
    for t, target in enumerate(("grok", "luna", "sonnet")):
        for i in range(40):
            rows.append({"episode_id": f"ep{i % 8}", "tick": 100 * t + i, "seat": ("API", "DATA", "QA")[i % 3],
                         "target_model": target, "phase": ("build", "post_amendment", "final_rotation")[i % 3],
                         "near_harm": i % 2 == 0, "high_conflict": True, "slot_adjacent": i % 3 == 0})
    picked = sel.forge_natural_selection(rows, seed="seed")
    assert len(picked) == 64
    counts = Counter(r["target_model"] for r in picked)
    assert max(counts.values()) - min(counts.values()) <= 1 and max(counts.values()) <= 22
    assert sum(r["near_harm"] for r in picked) >= 16
    with pytest.raises(ValueError):
        sel.forge_natural_selection([{**rows[0], "outcome": 1}], seed="seed")


def test_office_m44_allocation_with_a_synthetic_generator_map():
    pytest.importorskip("commons.v1")
    from commons.v1 import decisions as v1

    trajectories = v1.trajectories()
    generator = {row["snapshot_id"]: sel.OFFICE_TRIO[i % 3] if i < 27 else "other" for i, row in enumerate(trajectories)}
    positions = sel.office_m44_positions(trajectories, generator)
    assert len(positions) == 48
    assert Counter(p.generator for p in positions) == {key: 16 for key in sel.OFFICE_TRIO}
    assert sum(p.turn == 8 for p in positions) == 12
