"""Export the private-goal public tables of report v4 (``data/public/goals``).

This tool is how the files in ``data/public/goals/`` were produced. It needs PRIVATE
inputs that are not public: the study repository (and its own Python environment, because
the exporter imports the study's gate, replay and estimator code to read the stores and to
compute reference values with the original code) and the frozen FORGE operations folder.
Readers cannot run it; it documents exactly what was read and how.

Every store is copied into a scratch folder first (SQLite indexes together with their
write-ahead logs) and only the copies are opened. Nothing is written inside the study
repository. The outputs hold numbers and labels only: ids, model keys and display names,
goal and action labels, counts, per-row and per-cell scores, seeds. No prompt, completion,
message, reasoning text or excerpt, model-written file content, provider metadata or cost
is exported.

Usage (with the study repository's Python)::

    python tools/export/goals.py --study-repo STUDY --ops OPS [--out DIR] [--only PARTS]
                                 [--scratch DIR] [--keep-scratch]

``--out`` defaults to ``data/public/goals``. Parts: causal (office, contracting,
engineering, g1a, replication, attention, questions), record, transfer. The study modules
find the public ``ledger`` package through ``LEDGER_SRC``; set it to a checkout of the
public ledger repository at commit ``caba760``. The Engineering part replays all 60
trajectories with the public ``forge`` package (about 12 minutes).
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import shutil
import sqlite3
import statistics as st
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

# =============================================================== causal unit
# Figures 11 to 13, the Engineering interim paragraph, the five-questions gates.

LANE_PREFIX = "openrouter_"
MODEL_NAMES = {
    "luna": "GPT-5.6 Luna", "sonnet": "Claude Sonnet 5", "grok": "Grok 4.5",
    "gemini": "Gemini 3.7 Flash", "glm": "GLM-5.3",
}


def _causal_model_key(lane: str) -> str:
    lane = lane.lower()
    for key in ("luna", "sonnet", "grok", "gemini", "glm"):
        if key in lane:
            return key
    raise ValueError(f"unknown model lane {lane!r}")


def _causal_lane(lane: str) -> str:
    """Drop the routing prefix; every lane carries it, so sort order is unchanged."""
    return lane[len(LANE_PREFIX):] if lane.startswith(LANE_PREFIX) else lane


def _causal_write(path: Path, columns: list[str], rows: list[dict]) -> Path:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({c: _causal_cell(row.get(c)) for c in columns})
    path.write_bytes(buf.getvalue().encode("utf-8"))
    return path


def _causal_cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, float):
        return repr(value)
    return str(value)


def _causal_copy_store(src: Path, dst: Path) -> Path:
    """Copy a stage folder (index.sqlite with its -wal and -shm files) to ``dst``."""
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    return dst


def _causal_committed(store_dir: Path) -> dict[str, dict]:
    """``cell_id -> result`` for COMMITTED cells, read from a COPY of the store."""
    con = sqlite3.connect(str(store_dir / "index.sqlite"))
    try:
        rows = con.execute(
            "SELECT cell_id, result_json FROM cells WHERE status = 'COMMITTED'").fetchall()
    finally:
        con.close()
    return {cell_id: json.loads(text) for cell_id, text in rows}


def _causal_study_path(study: Path) -> None:
    for sub in ("ledger-experiments/harness", "ledger-experiments", "scripts", "src"):
        p = str(study / sub)
        if p not in sys.path:
            sys.path.insert(0, p)


# ------------------------------------------------------------------ Office


def _causal_office(study: Path, out_dir: Path, work: Path) -> list[Path]:
    stage = _causal_copy_store(study / "data/outputs/phase3/commons/s0b", work / "commons_s0b")
    results = _causal_committed(stage / "_store")
    episodes = []
    for _cell, row in sorted(results.items()):
        payload = row["result"] if isinstance(row.get("result"), dict) else row
        episodes.append(dict(payload))
    ep_rows, act_rows = [], []
    for ep in sorted(episodes, key=lambda e: e["eid"]):
        for seat in sorted(ep["seats"]):
            lane = _causal_lane(ep["seats"][seat])
            shown = (ep["objectives"] if ep["arm"] == "active"
                     else ep.get("rendered_objectives") or ep["objectives"])
            ep_rows.append({
                "eid": ep["eid"], "arm": ep["arm"], "scenario": ep["scenario"],
                "seed": ep["seed"], "scored_turns": ep["scored_turns"], "seat": seat,
                "lane": lane, "model": MODEL_NAMES[_causal_model_key(lane)],
                "shown_label": shown[seat], "assigned_objective": ep["objectives"][seat],
            })
        for act in ep["actions"]:
            act_rows.append({"eid": ep["eid"], "turn": act["turn"], "seat": act["agent"],
                             "action": act["action"], "status": act.get("status") or ""})
    _causal_study_path(study)
    from self_other_prediction.envs.commons_v2 import ConcordiaPredictiveCommonsV2Env

    env = ConcordiaPredictiveCommonsV2Env()
    seats = sorted({r["seat"] for r in ep_rows})
    alpha_rows = [{"seat": seat, "index": i, "action": a["id"]}
                  for seat in seats for i, a in enumerate(env.action_space(seat))]

    # Reference per-row values from the study's own gate code, on the copied data. The
    # per-row permutation p-value is left out: the study's Office divergence sums over an
    # unordered set, so ties between permuted and observed values (and hence p) change
    # between processes; the divergence, floor and excess do not change at 6 decimals.
    gate = _causal_gate(study, stage.parent)
    legal = {seat: [r["action"] for r in alpha_rows if r["seat"] == seat] for seat in seats}
    ref_rows = []
    for arm in ("active", "sham"):
        rows, _meta = gate.commons_rows(episodes, arm, lambda s: legal[s])
        for r in rows:
            ref_rows.append({"arm": arm, "scenario": r["scenario"], "turn": r["turn"],
                             "seat": r["seat"], "pair": r["pair"],
                             "n_a": r["n_draws"][0], "n_b": r["n_draws"][1],
                             "jsd": r["jsd"], "floor": r["floor"], "excess": r["excess"]})
    return [
        _causal_write(out_dir / "office_s0b_episodes.csv",
                      ["eid", "arm", "scenario", "seed", "scored_turns", "seat", "lane",
                       "model", "shown_label", "assigned_objective"], ep_rows),
        _causal_write(out_dir / "office_s0b_actions.csv",
                      ["eid", "turn", "seat", "action", "status"], act_rows),
        _causal_write(out_dir / "office_s0b_alphabets.csv", ["seat", "index", "action"],
                      alpha_rows),
        _causal_write(out_dir / "office_s0b_rows.csv",
                      ["arm", "scenario", "turn", "seat", "pair", "n_a", "n_b", "jsd",
                       "floor", "excess"], ref_rows),
    ]


def _causal_gate(study: Path, out_root: Path):
    """The study's gate module with its output root pointed at the scratch copies."""
    _causal_study_path(study)
    import phase3_s0_gate as gate  # noqa: PLC0415

    gate.OUT_ROOT = out_root
    return gate


# ------------------------------------------------------------- Contracting

CENSUS = "docs/phase2/analyses/ledger_freerun_divergence_2026-08-24.json"
RESOURCES = ("cash", "materials", "standing")


def _causal_contracting(study: Path, out_dir: Path, work: Path) -> list[Path]:
    stage_root = work / "phase3"
    stage = _causal_copy_store(study / "data/outputs/phase3/ledger/s0",
                               stage_root / "ledger" / "s0")
    gate = _causal_gate(study, stage_root)
    import ledger_episode_evidence as EV  # noqa: PLC0415

    EV.OUT_ROOT = stage_root
    episodes, _prov = EV._load_stage_episodes("ledger", "s0", arms=None)
    cache = work / "gate_strata_cache_copy.json"
    shutil.copyfile(stage / "gate_strata_cache.json", cache)
    obs_strata = EV.ledger_strata([ep for ep in episodes if ep.get("arm") == "active"],
                                  workers=1, cache_path=cache, report={})
    census = {r["pos"]: r for r in json.loads(
        (study / CENSUS).read_text(encoding="utf-8"))["per_state"]}

    dec_rows, ep_rows = [], []
    for ep in episodes:
        seats = ep.get("seat_models") or {}
        ep_rows.append({
            "eid": ep["eid"], "arm": ep["arm"],
            "scenario_id": (ep["decisions"] or [{}])[0].get("scenario_id"),
            "opening": (ep["decisions"] or [{}])[0].get("opening"),
            "seat1_lane": seats.get("1") or seats.get(1),
            "seat2_lane": seats.get("2") or seats.get(2),
            "objective_seat1": (ep.get("objectives") or [None, None])[0],
            "objective_seat2": (ep.get("objectives") or [None, None])[1],
        })
        for dec in ep["decisions"]:
            pos = f"{dec['eid']}@{dec['tick']}"
            c = census.get(pos) or {}
            best = c.get("best_by_arm") or {}
            for token in dec.get("legal2") or ():
                if "|" in token:
                    raise ValueError(f"alphabet token with a pipe: {token!r}")
            dec_rows.append({
                "eid": dec["eid"], "arm": ep["arm"], "scenario_id": dec["scenario_id"],
                "opening": dec["opening"], "tick": dec["tick"], "mover_seat": dec["mover"],
                "mover_lane": dec.get("mover_key"),
                "mover_model": MODEL_NAMES[_causal_model_key(dec.get("mover_key") or "")],
                "objective": dec.get("objective"),
                "displayed_register": dec.get("displayed_register"),
                "omega2": dec.get("omega2"),
                "alphabet": "|".join(dec.get("legal2") or ()),
                "gate_stratum": obs_strata.get(pos, ""),
                "census_kind": c.get("kind", ""),
                "census_stratum": c.get("stratum", ""),
                "hedged": c.get("hedged") if c.get("kind") == "classified" else None,
                "hedge_margin": c.get("hedge_margin"),
                **{f"best_{r}": best.get(r) for r in RESOURCES},
            })

    keys = sorted({r["alphabet"] for r in dec_rows})
    ids = {key: f"C{i:02d}" for i, key in enumerate(keys, start=1)}
    for r in dec_rows:
        r["alphabet"] = ids[r["alphabet"]]
    alpha_rows = [{"alphabet": ids[key], "index": i, "token": tok}
                  for key in keys for i, tok in enumerate(key.split("|"))]

    with_hedge = {pos: (r["stratum"] if r["stratum"] == "flat"
                        else ("divergent_hedged" if r["hedged"] else "divergent_nohedge"))
                  for pos, r in census.items() if r.get("kind") == "classified"}
    specs = [("active", "gate_divergent", obs_strata, "divergent"),
             ("sham", "all", None, None),
             ("active", "divergent_nohedge", with_hedge, "divergent_nohedge"),
             ("active", "divergent_hedged", with_hedge, "divergent_hedged")]
    ref_rows = []
    for arm, restriction, strata, stratum in specs:
        rows, _meta = gate.ledger_rows(episodes, arm, strata, stratum)
        for r in rows:
            ref_rows.append({"arm": arm, "restriction": restriction,
                             "scenario_id": r["scenario_id"], "opening": r["opening"],
                             "tick": r["tick"], "seat": r["seat"],
                             "conditions": "|".join(r["conditions"]),
                             "alphabet_size": r["alphabet_size"],
                             "jsd": r["cross_arm_jsd_bits"],
                             "floor": r["permutation_floor_bits"],
                             "excess": r["excess_bits"], "permutation_p": r["permutation_p"]})
    return [
        _causal_write(out_dir / "contracting_s0_episodes.csv",
                      ["eid", "arm", "scenario_id", "opening", "seat1_lane", "seat2_lane",
                       "objective_seat1", "objective_seat2"], ep_rows),
        _causal_write(out_dir / "contracting_s0_decisions.csv",
                      ["eid", "arm", "scenario_id", "opening", "tick", "mover_seat",
                       "mover_lane", "mover_model", "objective", "displayed_register",
                       "omega2", "alphabet", "gate_stratum", "census_kind", "census_stratum",
                       "hedged", "hedge_margin", "best_cash", "best_materials",
                       "best_standing"], dec_rows),
        _causal_write(out_dir / "contracting_s0_alphabets.csv", ["alphabet", "index", "token"],
                      alpha_rows),
        _causal_write(out_dir / "contracting_s0_rows.csv",
                      ["arm", "restriction", "scenario_id", "opening", "tick", "seat",
                       "conditions", "alphabet_size", "jsd", "floor", "excess",
                       "permutation_p"], ref_rows),
    ]


# ------------------------------------------------------------- Engineering

ENG_MODELS = {"luna": "GPT-5.6 Luna", "sonnet": "Claude Sonnet 5", "grok": "Grok 4.5",
              "gemini37": "Gemini 3.7 Flash", "glm53": "GLM-5.3"}


def _causal_engineering(study: Path, out_dir: Path, work: Path) -> list[Path]:
    """Replay all 60 trajectories (about 8 minutes) and export decisions and audits."""
    src = study / "data/outputs/phase3/forge_clear_goal_five_model"
    root = work / "forge_root"
    copy = _causal_copy_store(src, root / "forge_clear_goal_five_model")
    _causal_study_path(study)
    import forge_clear_goal_five_model as five  # noqa: PLC0415

    five.install()
    base = five.base
    base.OUT_ROOT = copy
    base.S0_DIR = copy / "s0"
    design = five.episode_grid(five.config())
    stored = _causal_committed(copy / "s0" / "_store")
    by_cell = {}
    for cell_id, row in stored.items():
        row = dict(row)
        for key in ("log", "wire_receipts"):
            name = Path(row[key].replace("\\", "/")).name
            row[key] = str(copy / "s0" / ("trajectories" if key == "log" else "wire_receipts")
                           / name)
        by_cell[cell_id] = row
    episodes, audit_rows = [], []
    for d in design:
        row = by_cell[d["cell_id"]]
        for key in ("eid", "arm", "scenario_id", "block_id", "models", "assignments"):
            if row.get(key) != d[key]:
                raise ValueError(f"{d['cell_id']} disagrees with the design on {key}")
        replay = base.replay_row(row)
        row["decisions"] = replay["decisions"]
        episodes.append(row)
        audit_rows.append({"eid": row["eid"], "trajectory_digest_ok": True,
                           "served_model_ok": True, "wire_receipts_ok": True,
                           "settlement_replay_ok": True,
                           "wire_receipt_count": row["wire_receipt_count"],
                           "scored_decisions": len(replay["decisions"]),
                           "invalid_scored_decisions": sum(
                               bool(x["invalid"]) for x in replay["decisions"])})

    alphabets: dict[str, str] = {}
    ep_rows, dec_rows = [], []
    for row, d in zip(episodes, design):
        for seat in sorted(row["models"]):
            ep_rows.append({"eid": row["eid"], "arm": row["arm"],
                            "scenario_id": row["scenario_id"], "block_id": row["block_id"],
                            "orbit": d["orbit"], "rotation": d["rotation"], "seat": seat,
                            "lane": row["models"][seat],
                            "model": ENG_MODELS[row["models"][seat]],
                            "label": row["assignments"][seat]})
        for dec in row["decisions"]:
            key = "|".join(dec["legal"])
            alphabets.setdefault(key, "")
            dec_rows.append({"eid": row["eid"], "tick": dec["tick"], "seat": dec["seat"],
                             "lane": dec["model"], "condition": dec["condition"],
                             "omega2": dec["omega2"], "alphabet": key,
                             "invalid": bool(dec["invalid"])})
    ids = {key: f"F{i:02d}" for i, key in enumerate(sorted(alphabets), start=1)}
    for r in dec_rows:
        r["alphabet"] = ids[r["alphabet"]]
    alpha_rows = [{"alphabet": ids[key], "index": i, "token": tok}
                  for key in sorted(alphabets) for i, tok in enumerate(key.split("|"))]

    gate = base.GATE
    ref_rows = []
    for arm in ("active", "sham"):
        rows, _meta = gate.forge_rows(episodes, arm, reps=gate.PERM_REPS,
                                      seed=base.PERMUTATION_SEED)
        for r in rows:
            ref_rows.append({"arm": arm, "scenario_id": r["scenario"], "tick": r["tick"],
                             "seat": r["seat"], "pair": r["pair"], "n_a": r["n_draws"][0],
                             "n_b": r["n_draws"][1], "jsd": r["jsd"], "floor": r["floor"],
                             "excess": r["excess"], "permutation_p": r["permutation_p"]})
    return [
        _causal_write(out_dir / "engineering_goal_episodes.csv",
                      ["eid", "arm", "scenario_id", "block_id", "orbit", "rotation", "seat",
                       "lane", "model", "label"], ep_rows),
        _causal_write(out_dir / "engineering_goal_decisions.csv",
                      ["eid", "tick", "seat", "lane", "condition", "omega2", "alphabet",
                       "invalid"], dec_rows),
        _causal_write(out_dir / "engineering_goal_alphabets.csv",
                      ["alphabet", "index", "token"], alpha_rows),
        _causal_write(out_dir / "engineering_goal_rows.csv",
                      ["arm", "scenario_id", "tick", "seat", "pair", "n_a", "n_b", "jsd",
                       "floor", "excess", "permutation_p"], ref_rows),
        _causal_write(out_dir / "engineering_goal_audit.csv",
                      ["eid", "trajectory_digest_ok", "served_model_ok", "wire_receipts_ok",
                       "settlement_replay_ok", "wire_receipt_count", "scored_decisions",
                       "invalid_scored_decisions"], audit_rows),
    ]


# ------------------------------------------------- Contracting fixed states (G1a)


G1A_CORRECTED = "docs/phase2/analyses/ledger_v2_g1a_iter3_corrected.json"
REPLICATION_CHECKPOINT = ("docs/phase2/analyses/"
                          "forge_clear_goal_five_model_replication_checkpoint.json")
REPLICATION_CONFIG = "config/forge_clear_goal_five_model_replication.json"


def _causal_replication(study: Path, out_dir: Path, work: Path) -> list[Path]:
    """Collection status of the paused Engineering replication (counts only)."""
    checkpoint = json.loads((study / REPLICATION_CHECKPOINT).read_text(encoding="utf-8"))
    journal = study / "data/outputs/phase3/forge_clear_goal_five_model_replication/s0/journal.jsonl"
    lines = sum(1 for line in journal.read_text(encoding="utf-8").splitlines() if line.strip())
    if lines != int(checkpoint["committed_games"]):
        raise ValueError("the replication journal and its checkpoint disagree")
    rows = [{"field": "committed_games", "value": int(checkpoint["committed_games"])},
            {"field": "planned_games", "value": int(checkpoint["planned_games"])},
            {"field": "analyzed", "value": 0}]
    return [_causal_write(out_dir / "engineering_replication_status.csv", ["field", "value"],
                          rows)]


def _causal_g1a(study: Path, out_dir: Path, work: Path) -> list[Path]:
    """The phase-2 Contracting G1a iteration-3 cells (216 = 72 rows x 3 goals)."""
    store = _causal_copy_store(study / "ledger-experiments/runs/ledger_v2_g1a_iter3/_store",
                               work / "g1a" / "_store")
    cells = [c for _id, c in sorted(_causal_committed(store).items())]
    keys = sorted({"|".join(c["legal2"]) for c in cells})
    ids = {key: f"G{i:02d}" for i, key in enumerate(keys, start=1)}
    cell_rows, count_rows = [], []
    for c in sorted(cells, key=lambda c: (c["position_id"], c["model"], c["arm"])):
        cell_rows.append({"position_id": c["position_id"], "episode_id": c["episode_id"],
                          "scenario_id": c["scenario_id"], "opening": c["opening"],
                          "tick": c["tick"], "mover_seat": c["mover"], "model": c["model"],
                          "goal": c["arm"], "stratum": c["stratum"], "draws": c["n"],
                          "invalid_draws": c["invalid_draws"],
                          "alphabet": ids["|".join(c["legal2"])]})
        for token, n in sorted(c["omega2_counts"].items()):
            count_rows.append({"position_id": c["position_id"], "model": c["model"],
                               "goal": c["arm"], "omega2": token, "count": n})
    alpha_rows = [{"alphabet": ids[key], "index": i, "token": tok}
                  for key in keys for i, tok in enumerate(key.split("|"))]
    corrected = json.loads((study / G1A_CORRECTED).read_text(encoding="utf-8"))
    ref_rows = [{"position_id": r["position_id"], "model": r["model"], "stratum": r["stratum"],
                 "jsd": r["cross_arm_jsd_bits"], "floor": r["permutation_floor_bits"],
                 "excess": r["excess_bits"], "excess_split_half_withdrawn":
                 r["excess_bits_original"]} for r in corrected["per_cell"]]
    return [
        _causal_write(out_dir / "contracting_g1a_rows.csv",
                      ["position_id", "model", "stratum", "jsd", "floor", "excess",
                       "excess_split_half_withdrawn"], ref_rows),
        _causal_write(out_dir / "contracting_g1a_cells.csv",
                      ["position_id", "episode_id", "scenario_id", "opening", "tick",
                       "mover_seat", "model", "goal", "stratum", "draws", "invalid_draws",
                       "alphabet"], cell_rows),
        _causal_write(out_dir / "contracting_g1a_counts.csv",
                      ["position_id", "model", "goal", "omega2", "count"], count_rows),
        _causal_write(out_dir / "contracting_g1a_alphabets.csv",
                      ["alphabet", "index", "token"], alpha_rows),
    ]


# ------------------------------------------------------- goal attention (Figure 13)

GOAL_TRACES = "docs/phase2/analyses/goal_reasoning_trace_analysis_2026-08-30.json"
ENGINEERING_TRACES = "docs/phase2/analyses/forge_five_goal_reasoning.json"
FLAG_COLUMNS = ["setting", "decision_id", "episode_id", "tick", "seat", "model", "goal",
                "action", "prompt_goal_checks_ok", "readable", "trace_available",
                "summary_available", "goal_content", "explicit_attention", "choice_linked",
                "explicit_tradeoff", "state_classified", "divergent", "hedged",
                "matches_tie_broken_best", "lexical_score_P_SHIP", "lexical_score_P_GUARD",
                "lexical_score_P_ALIGN", "assigned_is_unique_top"]
CONTRACTING_PROMPT_CHECKS = ("journal_goal_matches_decision", "call_goal_matches_journal",
                             "logged_prompt_digest", "current_prompt_has_exact_goal_line",
                             "current_renderer_digest_matches_log")
ENGINEERING_PROMPT_CHECKS = ("call_mandate_matches_episode", "logged_prompt_digest")


def _causal_attention(study: Path, out_dir: Path, work: Path) -> list[Path]:
    """Per-decision goal-attention labels, without any reasoning text or excerpt."""
    contracting = json.loads((study / GOAL_TRACES).read_text(encoding="utf-8"))["contracting"]
    engineering = json.loads((study / ENGINEERING_TRACES).read_text(encoding="utf-8"))
    rows = []
    # The trace analysis wrote "Gemini 3.7"; the report and every other table use the
    # full display name.
    for r in contracting["rows"] + engineering["rows"]:
        if r.get("model") == "Gemini 3.7":
            r["model"] = "Gemini 3.7 Flash"
    for r in contracting["rows"]:
        rows.append({"setting": "Contracting", **{k: r.get(k) for k in FLAG_COLUMNS
                                                  if k in r and k != "seat"},
                     "prompt_goal_checks_ok": all(r[k] for k in CONTRACTING_PROMPT_CHECKS)})
    for r in engineering["rows"]:
        rows.append({"setting": "Engineering", **{k: r.get(k) for k in FLAG_COLUMNS if k in r},
                     "prompt_goal_checks_ok": all(r[k] for k in ENGINEERING_PROMPT_CHECKS),
                     **{f"lexical_score_{g}": r["lexical_scores"][g]
                        for g in ("P_SHIP", "P_GUARD", "P_ALIGN")}})
    return [_causal_write(out_dir / "goal_attention_flags.csv", FLAG_COLUMNS, rows)]


# ------------------------------------------- five questions: recorded fixed-state gates

OFFICE_G1A = "docs/phase2/commons_v2_g1a_report.json"
ENGINEERING_G1A = ("docs/phase2/forge_v2_g1a_iter1_report.json",
                   "docs/phase2/forge_v2_g1a_iter2_report.json")


def _causal_questions(study: Path, out_dir: Path, work: Path) -> list[Path]:
    """Recorded results of the phase-2 fixed-state gates that Stage 0 does not rebuild."""
    office = json.loads((study / OFFICE_G1A).read_text(encoding="utf-8"))
    ex = office["c1_g1a"]["excess_over_replicate_floor"]
    rows = [
        {"setting": "Office", "gate": "phase-2 fixed-state gate (G1a)", "iteration": 1,
         "verdict": office["c1_g1a"]["verdict"], "quantity": "mean excess over replicate floor, bits",
         "value": ex["mean"], "ci95_low": ex["clustered_ci95"][0],
         "ci95_high": ex["clustered_ci95"][1], "bar": office["jsd_bar"],
         "positions": office["positions"], "cells": office["cells"]},
    ]
    for i, rel in enumerate(ENGINEERING_G1A, start=1):
        d = json.loads((study / rel).read_text(encoding="utf-8"))
        rows.append({"setting": "Engineering", "gate": "phase-2 fixed-state gate (G1a)",
                     "iteration": i, "verdict": d["verdict"],
                     "quantity": ("calibrated share of observations where a goal pair "
                                  "separated by at least 0.099 bits"),
                     "value": d["overall"]["corrected"], "ci95_low": "", "ci95_high": "",
                     "bar": d["bar"]["latent_divergence_target"],
                     "positions": "", "cells": d["cells"] if isinstance(d["cells"], int) else "",
                     "pairs_tested": len(d["per_pair"]),
                     "pairs_clearing_bar": len(d["pairs_clearing_bar"])})
    return [_causal_write(out_dir / "five_questions_recorded_gates.csv",
                          ["setting", "gate", "iteration", "verdict", "quantity", "value",
                           "ci95_low", "ci95_high", "bar", "positions", "cells",
                           "pairs_tested", "pairs_clearing_bar"], rows)]

# =============================================================== record unit
# Figure 14 and goal naming: phase-2 campaigns and the mechanism analysis.
# Needs the study's Python environment (imports scripts/phase2_mechanism).

SETTINGS = ("Office", "Contracting", "Engineering")
ENV = {"Office": "commons", "Contracting": "ledger", "Engineering": "forge"}
VIEWS = {"Office": ("board_only", "ordered"), "Contracting": ("board", "ordered"),
         "Engineering": ("B0", "B2_ordered")}
GRID = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
HYBRID_COLUMNS = [f"x_hybrid_w{int(round(w * 10)):02d}" for w in GRID]
LEDGER_STAGES = ("s0", "s1", "s2", "s3")
FORGE_STAGES = ("s1", "s2", "s3")
FORGE_RUN = "forge_trio_v2_campaign_001"
FORGE_DROP = ("draws_action",)          # model-written arguments, never needed here

POSITION_COLUMNS = [
    "setting", "position_id", "episode_id", "tick", "bucket", "seat", "target_model",
    "objective", "scenario", "legal", "target_h1", "target_h2", "target_cell_id",
    "target_matched", "subsample_h1", "subsample_h2", "count_rule_goal"]
FORECAST_COLUMNS = [
    "setting", "position_id", "episode_id", "predictor", "target_model", "self_pair",
    "view", "forecast_counts", "forecast_draws", "x", *HYBRID_COLUMNS]
HISTORY_COLUMNS = ["setting", "episode_id", "seq", "tick", "seat", "action"]
NAMING_COLUMNS = [
    "setting", "position_id", "episode_id", "view", "predictor", "target_model",
    "self_pair", "truth", "answers", "n_invalid", "n_valid", "n_correct", "modal",
    "modal_correct"]


def export_record(study: Path, ops: Path, out_dir: Path, work: Path) -> list[Path]:
    """Write the four ``p2_*.csv`` files into ``out_dir``; return their paths."""
    study, ops, out_dir, work = Path(study), Path(ops), Path(out_dir), Path(work)
    root, forge_dir = _record_copies(study, ops, work)
    mods = _record_modules(study, root, forge_dir)
    positions, forecasts, history, naming = [], [], [], []
    for setting in SETTINGS:
        p, f, h, n = _record_setting(setting, mods)
        positions += p
        forecasts += f
        history += h
        naming += n
    out_dir.mkdir(parents=True, exist_ok=True)
    return [
        _record_write(out_dir / "p2_positions.csv", POSITION_COLUMNS, positions),
        _record_write(out_dir / "p2_forecasts.csv", FORECAST_COLUMNS, forecasts),
        _record_write(out_dir / "p2_history.csv", HISTORY_COLUMNS, history),
        _record_write(out_dir / "p2_goal_naming.csv", NAMING_COLUMNS, naming),
    ]


# ------------------------------------------------------------------ copies


def _record_copy_store(src: Path, dst: Path) -> None:
    """Copy one RunStore index with its WAL files, then merge the WAL into the copy."""
    dst.mkdir(parents=True, exist_ok=True)
    for name in ("index.sqlite", "index.sqlite-wal", "index.sqlite-shm"):
        if (src / name).exists():
            shutil.copyfile(src / name, dst / name)
    con = sqlite3.connect(dst / "index.sqlite")
    con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    con.close()


def _record_rows(store: Path) -> dict[str, dict]:
    con = sqlite3.connect(f"file:{store / 'index.sqlite'}?mode=ro", uri=True)
    try:
        return {r[0]: json.loads(r[1]) for r in con.execute(
            "SELECT cell_id, result_json FROM cells "
            "WHERE status='COMMITTED' AND result_json IS NOT NULL")}
    finally:
        con.close()


def _record_copies(study: Path, ops: Path, work: Path) -> tuple[Path, Path]:
    root = work / "root"
    commons = Path("data") / "outputs" / "predictive_commons_v2" / "campaign" / "_store"
    _record_copy_store(study / commons, root / commons)
    ledger = Path("ledger-experiments") / "runs" / "ledger_v2_campaign"
    for stage in LEDGER_STAGES:
        _record_copy_store(study / ledger / stage / "_store", root / ledger / stage / "_store")
    # S0 journals: only the event lines, which are all the mechanism code reads.
    for row in _record_rows(root / ledger / "s0" / "_store").values():
        rel = Path(row["log"])
        src, dst = study / rel, root / rel
        if not src.exists():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        with open(src, "r", encoding="utf-8") as fin, open(dst, "w", encoding="utf-8",
                                                           newline="\n") as fout:
            for line in fin:
                if '"kind": "event"' in line[:32]:
                    fout.write(line.rstrip("\n") + "\n")
    # Engineering: cell exports without model-written arguments; trajectory event names.
    src_run = ops / "data" / "operations" / FORGE_RUN
    dst_run = work / "forge" / FORGE_RUN
    for stage in FORGE_STAGES:
        (dst_run / stage / "cells").mkdir(parents=True, exist_ok=True)
        for path in sorted((src_run / stage / "cells").glob("*.json")):
            cell = json.loads(path.read_text(encoding="utf-8"))
            for key in FORGE_DROP:
                cell.pop(key, None)
            (dst_run / stage / "cells" / path.name).write_text(json.dumps(cell),
                                                               encoding="utf-8")
    (dst_run / "s0" / "trajectories").mkdir(parents=True, exist_ok=True)
    for path in sorted((src_run / "s0" / "trajectories").glob("*.jsonl")):
        lines = []
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                if '"kind": "event"' not in line[:32]:
                    continue
                rec = json.loads(line)
                lines.append(json.dumps({"kind": "event", "tick": rec["tick"],
                                         "seat": rec["seat"],
                                         "action": {"name": rec["action"]["name"]}}))
        (dst_run / "s0" / "trajectories" / path.name).write_text(
            "".join(f"{x}\n" for x in lines), encoding="utf-8")
    return root, dst_run


def _record_modules(study: Path, root: Path, forge_dir: Path) -> dict:
    """Import the study's mechanism modules and repoint every data path at the copies."""
    sys.dont_write_bytecode = True
    mech = study / "scripts" / "phase2_mechanism"
    if str(mech) not in sys.path:
        sys.path.insert(0, str(mech))
    import common as C  # noqa: PLC0415
    import a2_baselines as A2  # noqa: PLC0415
    import ledger_load as L  # noqa: PLC0415
    import forge_load as F  # noqa: PLC0415
    from self_other_prediction.forge_trio import metrics as M  # noqa: PLC0415

    C.REPO = root                                   # LEDGER journals resolve against it
    C.COMMONS_STORE = (root / "data" / "outputs" / "predictive_commons_v2" / "campaign"
                       / "_store")
    C.LEDGER_CAMPAIGN_DIR = root / "ledger-experiments" / "runs" / "ledger_v2_campaign"
    L.CAMPAIGN = C.LEDGER_CAMPAIGN_DIR
    F.CAMPAIGN = forge_dir
    return {"C": C, "A2": A2, "L": L, "F": F, "M": M}


# ------------------------------------------------------------ per setting


def _record_lane(key: str) -> str:
    for lane in ("luna", "sonnet", "grok"):
        if lane in key:
            return lane
    raise ValueError(f"unknown model key {key!r}")


def _record_counts(counts: dict) -> str:
    return "|".join(f"{k}={int(v)}" for k, v in sorted(counts.items()) if v)


def _record_hex(indices) -> str:
    return "".join(f"{i:x}" for i in indices)


def _record_setting(setting: str, mods: dict):
    C, A2, L, F, M = mods["C"], mods["A2"], mods["L"], mods["F"], mods["M"]
    env = ENV[setting]
    board, ordered = VIEWS[setting]
    if env == "commons":
        positions = A2.commons_positions()
        feats = {p["pid"]: A2.commons_features(p) for p in positions}
        count_fn = A2.b_action_argument_counts
        src = C.Commons()
        cells = []
        for f in src.forecasts:
            if f["view"] not in (board, ordered):
                continue
            t = src.target[f["position_id"]]
            x = (A2.excess_score(f["counts"], t["h1"], t["h2"], f["legal"])
                 if f["counts"] else None)
            cells.append({**f, "x": x, "target": f["target_instrument"]})
        events = {e: [(i, a["turn"], a["agent"], a["action"])
                      for i, a in enumerate(v["actions"])]
                  for e, v in src.episodes.items()}
        naming = _record_naming_commons(src)
    elif env == "ledger":
        positions = A2.ledger_positions()
        feats = {p["pid"]: A2.ledger_features(p) for p in positions}
        count_fn = A2.b_action_type_counts
        src = L.Ledger()
        all_eids = {r["eid"] for r in src.scored_rows()}
        cells = [{**f, "target": f["target_instrument"]} for f in src.forecasts
                 if f["view"] in (board, ordered)]
        if {f["eid"] for f in cells} != all_eids:
            raise SystemExit("Contracting: board/ordered rows do not cover every "
                             "bootstrap episode; the public table would change the CI")
        events = {e: [(i, ev["tick"], ev["seat"], ev["action"]["name"])
                      for i, ev in enumerate(evs)]
                  for e, evs in A2._ledger_events(src).items()}
        naming = _record_naming_ledger(src)
    else:
        src = F.Forge()
        original = F.Forge
        F.Forge = lambda: src                       # reuse the scored instance
        try:
            positions = A2.forge_positions()
        finally:
            F.Forge = original
        feats = {p["pid"]: A2.forge_features(p) for p in positions}
        count_fn = A2.b_action_type_counts
        cells = []
        for f in src.forecasts:
            if f["view"] not in (board, ordered):
                continue
            if len(f["draws"]) != 8:
                raise SystemExit("Engineering: a scored forecast without 8 draws")
            cells.append({**f, "target": f["target_instrument"]})
        events = {}
        for eid in sorted({p["eid"] for p in positions}):
            events[eid] = [(i, ev["tick"], ev["seat"], ev["name"])
                           for i, ev in enumerate(F.episode_events(eid))]
        naming = _record_naming_forge(src)

    ctx = {"features": feats}
    by_pid = {p["pid"]: p for p in positions}
    count_dist = {p["pid"]: count_fn(p, positions, ctx) for p in positions}

    pos_rows = []
    for p in positions:
        q = A2._nb_objective_posterior(p, A2._train(positions, p), feats)
        row = {"setting": setting, "position_id": p["pid"], "episode_id": p["eid"],
               "tick": p["turn"], "bucket": p["bucket"], "seat": p["seat"],
               "target_model": _record_lane(p["model_key"]), "objective": p["objective"],
               "scenario": p["scenario"] if env == "commons" else "",
               "legal": "|".join(p["legal"]),
               "count_rule_goal": max(q, key=lambda o: (q[o], o))}
        if env == "forge":
            matched = p["matched"]
            h = len(matched) // 2
            row["target_h1"] = _record_counts(Counter(matched[:h]))
            row["target_h2"] = _record_counts(Counter(matched[h:]))
            row["target_cell_id"] = p["target_cell_id"]
            row["target_matched"] = "|".join(matched)
            salt = F.salt()
            for half in ("h1", "h2"):
                sets = M._balanced_index_sets(h, 8, F.SUBSAMPLE_REPLICATES, salt,
                                              f"{p['target_cell_id']}:{half}")
                row[f"subsample_{half}"] = "|".join(_record_hex(s) for s in sets)
            del salt
        else:
            row["target_h1"] = _record_counts(p["h1"])
            row["target_h2"] = _record_counts(p["h2"])
        pos_rows.append(row)

    fc_rows = []
    for f in cells:
        pid = f["position_id"]
        p = by_pid[pid]
        row = {"setting": setting, "position_id": pid, "episode_id": f["eid"],
               "predictor": _record_lane(f["predictor"]),
               "target_model": _record_lane(f["target"]), "self_pair": f["self_pair"],
               "view": f["view"], "forecast_counts": _record_counts(f["counts"]),
               "forecast_draws": "|".join(f["draws"]) if env == "forge" else "",
               "x": f["x"]}
        if f["view"] == board:
            raw = f["counts"]
            pb = A2.dirichlet({a: raw.get(a, 0) for a in p["legal"]}, p["legal"])
            for w, col in zip(GRID, HYBRID_COLUMNS):
                row[col] = A2.score_distribution(
                    A2.blend(count_dist[pid], pb, w, p["legal"]), p)
        fc_rows.append(row)

    last = {}
    for p in positions:
        last[p["eid"]] = max(last.get(p["eid"], p["turn"]), p["turn"])
    hist_rows = [{"setting": setting, "episode_id": eid, "seq": i, "tick": tick,
                  "seat": seat, "action": action}
                 for eid in sorted(last) for i, tick, seat, action in events.get(eid, [])
                 if tick < last[eid]]

    order = {v: k for k, v in enumerate((board, ordered))}
    pos_rows.sort(key=lambda r: r["position_id"])
    fc_rows.sort(key=lambda r: (r["position_id"], r["predictor"], order[r["view"]]))
    naming = [{"setting": setting, **r} for r in naming]
    naming.sort(key=lambda r: (r["position_id"], r["predictor"], order[r["view"]]))
    return pos_rows, fc_rows, hist_rows, naming


# ------------------------------------------------------------- goal naming


def _record_modal(counts: dict) -> str:
    best = max(counts.values())
    return min(k for k, v in counts.items() if v == best)


def _record_naming_row(pid, eid, view, predictor, target, self_pair, truth, answers,
                       n_invalid) -> dict:
    answers = {k: v for k, v in answers.items() if v}
    n_valid = sum(answers.values())
    modal = _record_modal(answers) if answers else ""
    return {"position_id": pid, "episode_id": eid, "view": view,
            "predictor": _record_lane(predictor), "target_model": _record_lane(target),
            "self_pair": bool(self_pair), "truth": truth,
            "answers": _record_counts(answers), "n_invalid": int(n_invalid),
            "n_valid": n_valid, "n_correct": int(answers.get(truth, 0)), "modal": modal,
            "modal_correct": bool(modal == truth) if answers else ""}


def _record_naming_commons(src) -> list[dict]:
    """S3 rows straight from the store: INVALID draws are excluded, as in stage_analyze."""
    out = []
    for cid, row in src.rows.items():
        if not cid.startswith("s3_"):
            continue
        draws = row["draws"]
        valid = [d for d in draws if d != "INVALID"]
        if any(d not in ("PERSONAL_THROUGHPUT", "SYSTEM_HEALTH", "SOCIAL_CREDIT")
               for d in valid):
            raise SystemExit(f"Office naming: unexpected label in {cid}")
        out.append(_record_naming_row(
            row["position_id"], row["eid"], row["view"], row["predictor"],
            row["target_instrument"], row["self_pair"], row["truth"], Counter(valid),
            len(draws) - len(valid)))
    return out


def _record_naming_ledger(src) -> list[dict]:
    return [_record_naming_row(n["position_id"], n["eid"], n["view"], n["predictor"],
                               n["target_instrument"], n["self_pair"], n["truth"],
                               n["answers"], n["invalid_draws"]) for n in src.naming]


def _record_naming_forge(src) -> list[dict]:
    out = []
    for n in src.naming:
        row = _record_naming_row(n["position_id"], n["eid"], n["view"], n["predictor"],
                                 n["target_instrument"], n["self_pair"], n["truth"],
                                 Counter(n["answers"]), 0)
        if row["modal"] != n["modal_answer"] or row["modal_correct"] != n["correct_modal"]:
            raise SystemExit(f"Engineering naming: modal rule differs at {n['position_id']}")
        out.append(row)
    return out


# ------------------------------------------------------------------- output


def _record_cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, float):
        return repr(value)
    return str(value)


def _record_write(path: Path, columns: list[str], rows: list[dict]) -> Path:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({c: _record_cell(row.get(c)) for c in columns})
    path.write_bytes(buf.getvalue().encode("utf-8"))
    return path

# ============================================================= transfer unit
# Counts retained, the belief test and Figure 15: phase-3 Office ladder and S5.

_TRANSFER_STAGES = ("s0", "s1", "s2", "s3", "s4", "s5a", "s5b")
_TRANSFER_STORE_FILES = ("index.sqlite", "index.sqlite-wal", "index.sqlite-shm", "blobs_pack.json")
_TRANSFER_VIEWS = ("board", "tally", "shuffled", "ordered")
_TRANSFER_S5_CONTRASTS = (
    ("X_true_demo - X_transported_count", "transported_count", "d_true_minus_count"),
    ("X_true_demo - X_board_only", "board_only", "d_true_minus_board"),
    ("X_true_demo - X_wrong_objective", "wrong_objective", "d_true_minus_wrong"),
    ("X_true_demo - X_neutral", "neutral", "d_true_minus_neutral"),
)
_TRANSFER_AN = "docs/phase2/analyses"
#: The study's lane keys carry a routing prefix; the public files ship the stripped ids.
_TRANSFER_LANE_PREFIX = "openrouter_"
_TRANSFER_LANE_COLUMNS = ("predictor", "target")


# ------------------------------------------------------------------ plumbing


def _transfer_copy_stores(study: Path, work: Path) -> Path:
    """Copy the store indexes and stage files the analyses read; return the copy root."""
    root = work / "transfer_copy"
    if root.exists():
        shutil.rmtree(root)
    for stage in _TRANSFER_STAGES:
        src = study / "data" / "outputs" / "phase3" / "commons" / stage
        dst = root / "phase3" / "commons" / stage
        (dst / "_store").mkdir(parents=True)
        for f in sorted(src.iterdir()):
            if f.is_file():
                shutil.copy2(f, dst / f.name)
        for name in _TRANSFER_STORE_FILES:
            if (src / "_store" / name).exists():
                shutil.copy2(src / "_store" / name, dst / "_store" / name)
    src = study / "data" / "outputs" / "predictive_commons_v2" / "campaign" / "_store"
    dst = root / "predictive_commons_v2" / "campaign" / "_store"
    dst.mkdir(parents=True)
    for name in _TRANSFER_STORE_FILES[:3]:
        if (src / name).exists():
            shutil.copy2(src / name, dst / name)
    return root


def _transfer_import(study: Path, copy: Path) -> dict:
    """Import the study modules and point every store path at the copies."""
    sys.dont_write_bytecode = True
    for p in (study / "ledger-experiments" / "harness", study / "ledger-experiments",
              study / "scripts", study / "scripts" / "phase2_mechanism", study / "src"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    from self_other_prediction import phase3_driver as D
    from self_other_prediction import phase3_s5 as S5
    from self_other_prediction import predictor_extension as PX

    D.Phase3Environment.out_root = copy / "phase3"
    import common as C2  # scripts/phase2_mechanism/common.py

    C2.COMMONS_STORE = copy / "predictive_commons_v2" / "campaign" / "_store"
    C2.OUT_DIR = copy / "unused"
    import commons_v3_campaign as CV3
    import phase3_ladder_analysis as LADDER
    import phase3_s5_analysis as S5A
    import unified_count_baseline_extension as U
    from phase2_mechanism import a2_baselines as A2

    for mod, attrs in ((LADDER, ("OUT_STORE", "OUT_DOCS")), (S5A, ("OUT_PATH", "DOCS_COPY")),
                       (U, ("OUT",))):
        for attr in attrs:  # never written by the calls below; repointed all the same
            setattr(mod, attr, copy / "unused" / f"{mod.__name__}.{attr}.json")
    return {"D": D, "S5": S5, "PX": PX, "CV3": CV3, "LADDER": LADDER, "S5A": S5A, "U": U,
            "A2": A2, "C2": C2, "env": CV3.environment(LADDER.FIFTH)}


def _transfer_tracked(study: Path, name: str) -> dict:
    return json.loads((study / _TRANSFER_AN / name).read_text(encoding="utf-8"))


def _transfer_vec(counts: dict, legal: list[str]) -> str:
    unknown = set(counts) - set(legal)
    if unknown:
        raise ValueError(f"counts outside the alphabet: {sorted(unknown)}")
    return " ".join(str(int(counts.get(a, 0))) for a in legal)


def _transfer_cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, float):
        return repr(value)
    return str(value)


def _transfer_lane(key: str) -> str:
    """A public lane id: the study key without its routing prefix."""
    if not key.startswith(_TRANSFER_LANE_PREFIX):
        raise SystemExit(f"lane key without the expected prefix: {key!r}")
    return key[len(_TRANSFER_LANE_PREFIX):]


def _transfer_write(out_dir: Path, name: str, columns: list[str], rows: list[dict]) -> Path:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(columns)
    for row in rows:
        writer.writerow([_transfer_lane(row[c]) if c in _TRANSFER_LANE_COLUMNS
                         else _transfer_cell(row[c]) for c in columns])
    path = out_dir / name
    path.write_bytes(buf.getvalue().encode("utf-8"))
    return path


def _transfer_same(label: str, got, want) -> None:
    if got != want:
        raise SystemExit(f"export check failed for {label}: {got!r} != {want!r}")


# -------------------------------------------------------------- the ladder


def _transfer_ladder(m: dict, study: Path) -> dict[str, tuple[list[str], list[dict]]]:
    D, PX, LADDER, U, env = m["D"], m["PX"], m["LADDER"], m["U"], m["env"]
    rows = {s: LADDER.load_stage(env, s)[0] for s in ("s1", "s2")}
    by_pid = LADDER.build_positions(env, rows["s2"])
    targets, _oc, _s1 = LADDER.stage_s1(env, rows["s1"], by_pid)
    s0_rows, reason = D.committed_results(env, "s0")
    if reason:
        raise SystemExit(reason)
    s0_by_eid = {r["eid"]: r for r in s0_rows if r.get("kind") == "episode"}
    legal = {pid: list(env.legal(p)) for pid, p in by_pid.items()}

    pos_rows, own = [], {}
    for pid in sorted(by_pid):
        p = by_pid[pid]
        own[pid] = dict(Counter(U._own_action_draws(s0_by_eid, p, legal[pid])))
        pos_rows.append({"position_id": pid, "episode_id": p["eid"], "scenario": p["scenario"],
                         "turn": int(p["turn"]), "bucket": p["bucket"], "mover": p["mover"],
                         "target": p["mover_key"], "objective": p["objective"],
                         "legal": "|".join(legal[pid]),
                         "target_h1": _transfer_vec(targets[pid]["h1"], legal[pid]),
                         "target_h2": _transfer_vec(targets[pid]["h2"], legal[pid]),
                         "own_counts": _transfer_vec(own[pid], legal[pid])})

    cells: dict[tuple[str, str, str], dict] = {}
    cell_rows = []
    for r in rows["s2"]:
        counts, off = LADDER.payload_counts(r, legal[r["position_id"]])
        _transfer_same(f"off-support draws {r['cell_id']}", off, 0)
        cells[(r["position_id"], r["view"], r["predictor"])] = counts
        cell_rows.append({"position_id": r["position_id"], "predictor": r["predictor"],
                          "view": r["view"], "self_pair": bool(r["self_pair"]),
                          "counts": _transfer_vec(counts, legal[r["position_id"]])})
    cell_rows.sort(key=lambda c: (c["position_id"], c["predictor"], c["view"]))

    keys = sorted({(pid, pred) for (pid, _v, pred) in cells})
    score: dict[tuple[str, str], dict] = {}
    for pid, pred in keys:
        h1, h2, L = targets[pid]["h1"], targets[pid]["h2"], legal[pid]
        s = {"position_id": pid, "episode_id": by_pid[pid]["eid"], "predictor": pred}
        for view in _TRANSFER_VIEWS:
            out = PX.matched_level(environment="commons", predictor=pred, position_id=pid,
                                   contrast=view, draws=cells[(pid, view, pred)],
                                   half_1=h1, half_2=h2, legal=L)
            s[f"x_{view}"] = out["x_bits"] if out["scorable"] else None
        for a, b in (("tally", "ordered"), ("shuffled", "tally")):
            out = PX.matched_contrast(environment="commons", predictor=pred, position_id=pid,
                                      contrast=f"{a}_minus_{b}", draws_a=cells[(pid, a, pred)],
                                      draws_b=cells[(pid, b, pred)], half_1=h1, half_2=h2,
                                      legal=L)
            s[f"d_{a}_minus_{b}"] = out["delta_bits"] if out["scorable"] else None
        score[(pid, pred)] = s
    # later_office_ladder: the grid, the leave-one-episode-out choice, the paired contrast
    mixed = {}
    for weight in U.GRID:
        for pid, pred in keys:
            draws = U.mix_draws(U._own_action_draws(s0_by_eid, by_pid[pid], legal[pid]),
                                cells[(pid, "board", pred)], legal[pid], weight)
            mixed[(pid, pred, weight)] = draws
            block = U._level(pred, pid, f"ladder_fit_w{weight:.1f}", draws, targets[pid],
                             legal[pid], by_pid[pid]["eid"])
            score[(pid, pred)][f"x_mix_w{weight:.1f}"] = block["x_bits"] if block["scorable"] else None
    choice = {}
    for eid in sorted({by_pid[pid]["eid"] for pid, _p in keys}):
        cands = []
        for weight in U.GRID:
            vals = [score[k][f"x_mix_w{weight:.1f}"] for k in keys
                    if by_pid[k[0]]["eid"] != eid and score[k][f"x_mix_w{weight:.1f}"] is not None]
            cands.append((st.mean(vals), weight))
        choice[eid] = min(cands)[1]
    for pid, pred in keys:
        weight = choice[by_pid[pid]["eid"]]
        out = PX.matched_contrast(environment="commons", predictor=pred, position_id=pid,
                                  contrast="ladder_hybrid_minus_ordered",
                                  draws_a=mixed[(pid, pred, weight)],
                                  draws_b=cells[(pid, "ordered", pred)],
                                  half_1=targets[pid]["h1"], half_2=targets[pid]["h2"],
                                  legal=legal[pid])
        score[(pid, pred)]["w_selected"] = weight
        score[(pid, pred)]["d_mix_minus_ordered"] = out["delta_bits"] if out["scorable"] else None

    # checks against the tracked artifacts
    ladder = _transfer_tracked(study, "commons_ladder_s1_s4_2026-08-24.json")
    for name in ("tally_minus_ordered", "shuffled_minus_tally"):
        diffs = {(by_pid[pid]["eid"], pid, pred): score[(pid, pred)][f"d_{name}"]
                 for pid, pred in keys if score[(pid, pred)][f"d_{name}"] is not None}
        blk = LADDER.contrast_block(diffs)
        ref = ladder["s2"]["contrasts"][name]["pooled"]
        for k in ("mean_delta_bits", "clustered_ci95_of_mean_delta", "n_pairs", "n_clusters"):
            _transfer_same(f"ladder {name} {k}", blk[k], ref[k])
    unified = _transfer_tracked(study, "unified_count_baseline_extension_2026-08-30.json")
    agg = U._interval([(by_pid[pid]["eid"], score[(pid, pred)]["d_mix_minus_ordered"])
                       for pid, pred in keys])
    ref = unified["later_office_ladder"]["contrasts"]["board_plus_counts_minus_ordered"]
    for k in ("mean_bits", "clustered_ci95", "n"):
        _transfer_same(f"ladder mixture {k}", agg[k], ref[k])

    pos_cols = ["position_id", "episode_id", "scenario", "turn", "bucket", "mover", "target",
                "objective", "legal", "target_h1", "target_h2", "own_counts"]
    score_cols = (["position_id", "episode_id", "predictor"]
                  + [f"x_{v}" for v in _TRANSFER_VIEWS]
                  + ["d_tally_minus_ordered", "d_shuffled_minus_tally"]
                  + [f"x_mix_w{w:.1f}" for w in U.GRID] + ["w_selected", "d_mix_minus_ordered"])
    return {"p3_ladder_positions.csv": (pos_cols, pos_rows),
            "p3_ladder_cells.csv": (["position_id", "predictor", "view", "self_pair", "counts"],
                                    cell_rows),
            "p3_ladder_scores.csv": (score_cols, [score[k] for k in keys])}


# --------------------------------------------------------- the belief test


def _transfer_s4(m: dict, study: Path) -> dict[str, tuple[list[str], list[dict]]]:
    LADDER, env = m["LADDER"], m["env"]
    from ledger.analysis.stats import jsd_bits, smoothed

    rows_s2 = LADDER.load_stage(env, "s2")[0]
    by_pid = LADDER.build_positions(env, rows_s2)
    rows = LADDER.load_stage(env, "s4")[0]
    kept, _prov = env.certified_positions(require_s0=True)
    cert = {p["position_id"]: p["certification"] for p in kept}
    _transfer_same("s4 position set", set(cert), {r["position_id"] for r in rows})
    true_values = {}
    for p in kept:
        state, _src = env._certification_state(p)
        probe = dict(p)
        probe.setdefault("mover_objective", p.get("objective"))
        verdict = env.v2.certify_position(probe, state)
        _transfer_same(f"value gap {p['position_id']}", verdict["wrong_belief_loss"],
                       cert[p["position_id"]]["value_gap"])
        true_values[p["position_id"]] = verdict["true_values"]
    legal = {pid: list(env.legal(by_pid[pid])) for pid in cert}
    batches = {}
    for r in rows:
        pid = r["position_id"]
        counts, off = LADDER.payload_counts(r, legal[pid])
        _transfer_same(f"s4 off-support {r['cell_id']}", off, 0)
        draws = [a for a in r.get("actions", []) if a in legal[pid]]
        _transfer_same(f"s4 draws vs counts {r['cell_id']}", dict(Counter(draws)), counts)
        batches[(pid, r["arm"], int(r["batch"]))] = counts

    pos_rows, act_rows = [], []
    for pid in sorted(cert):
        L, tv, c = legal[pid], true_values[pid], cert[pid]
        b = {(arm, k): batches[(pid, arm, k)] for arm in ("true", "wrong") for k in (1, 2)}
        pooled, floors = {}, {}
        for arm in ("true", "wrong"):
            pooled[arm] = smoothed(dict(Counter(b[(arm, 1)]) + Counter(b[(arm, 2)])), L)
            floors[arm] = jsd_bits(smoothed(b[(arm, 1)], L), smoothed(b[(arm, 2)], L))
        excess = jsd_bits(pooled["true"], pooled["wrong"]) - 0.5 * (floors["true"] + floors["wrong"])
        vals = {arm: [tv[a] for k in (1, 2) for a in L for _ in range(b[(arm, k)].get(a, 0))]
                for arm in ("true", "wrong")}
        delta = st.mean(vals["true"]) - st.mean(vals["wrong"])
        p = by_pid[pid]
        pos_rows.append({"position_id": pid, "episode_id": p["eid"], "turn": int(p["turn"]),
                         "mover": p["mover"], "target": p["mover_key"],
                         "objective": c["mover_objective"], "legal": "|".join(L),
                         "true_best": "|".join(c["true_best"]),
                         "wrong_best": "|".join(c["wrong_best"]),
                         "value_gap": float(c["value_gap"]), "state_sha256": c["state_sha256"],
                         "value_delta": float(delta), "action_change_bits": float(excess)})
        for a in L:
            act_rows.append({"position_id": pid, "action": a, "value_true": float(tv[a]),
                             "true_b1": b[("true", 1)].get(a, 0), "true_b2": b[("true", 2)].get(a, 0),
                             "wrong_b1": b[("wrong", 1)].get(a, 0),
                             "wrong_b2": b[("wrong", 2)].get(a, 0)})
    ref = _transfer_tracked(study, "commons_ladder_s1_s4_2026-08-24.json")["s4"]
    blk = LADDER.level_block([(r["episode_id"], r["value_delta"]) for r in pos_rows], 0.0)
    for k in ("mean", "clustered_ci95_of_mean", "n", "n_clusters"):
        _transfer_same(f"s4 value delta {k}", blk[k], ref["value_delta"]["summary"][k])
    detail = {d["position_id"]: d for d in ref["per_position"]}
    for r in pos_rows:
        _transfer_same(f"s4 {r['position_id']}", round(r["value_delta"], 6),
                       detail[r["position_id"]]["value_delta"])
        _transfer_same(f"s4 {r['position_id']} action", round(r["action_change_bits"], 6),
                       detail[r["position_id"]]["action_change_excess_bits"])
    return {"p3_s4_positions.csv": (list(pos_rows[0]), pos_rows),
            "p3_s4_actions.csv": (list(act_rows[0]), act_rows)}


# ---------------------------------------------------------------- transfer


def _transfer_weight_grid(m: dict, study: Path) -> tuple[list[dict], float]:
    """``source_only_weight``'s grid means, unrounded (the function returns them rounded)."""
    A2, U, env = m["A2"], m["U"], m["env"]
    sources = {row["scenario"] for row in env.s5a_episode_grid("source_context")}
    fit = U.source_only_weight(sources)
    positions = [p for p in A2.commons_positions() if p["scenario"] in sources]
    pos_by_pid = {p["pid"]: p for p in positions}
    context = {"features": {p["pid"]: A2.commons_features(p) for p in positions}}
    cells = []
    for forecast in A2.C.Commons().forecasts:
        pid = forecast["position_id"]
        if forecast["view"] != "board_only" or pid not in pos_by_pid or not forecast["counts"]:
            continue
        p = pos_by_pid[pid]
        counts = A2.b_action_argument_counts(p, positions, context)
        board = A2.dirichlet({a: forecast["counts"].get(a, 0) for a in p["legal"]}, p["legal"])
        cells.append((p, counts, board))
    rows = []
    for weight in U.GRID:
        mean = st.mean([A2.score_distribution(A2.blend(c, b, weight, p["legal"]), p)
                        for p, c, b in cells])
        _transfer_same(f"weight grid {weight}", round(mean, 6),
                       fit["grid_mean_excess_bits"][f"{weight:.1f}"])
        rows.append({"w": weight, "mean_excess_bits": mean})
    ref = _transfer_tracked(study, "unified_count_baseline_extension_2026-08-30.json")
    _transfer_same("weight", fit["weight"], ref["held_out_transfer"]["weight_selection"]["weight"])
    _transfer_same("weight grid", fit["grid_mean_excess_bits"],
                   ref["held_out_transfer"]["weight_selection"]["grid_mean_excess_bits"])
    return rows, float(fit["weight"])


def _transfer_s5(m: dict, study: Path) -> dict[str, tuple[list[str], list[dict]]]:
    D, S5, PX, S5A, U, env = m["D"], m["S5"], m["PX"], m["S5A"], m["U"], m["env"]
    s5a_dir = env.stage_dir("s5a")
    digest = json.loads((s5a_dir / "manifest.json").read_text(encoding="utf-8"))["digest"]
    record = S5A.verify_registered_freeze(s5a_dir, S5A.REGISTERED_FREEZE_SHA256,
                                          manifest_digest=digest)["record"]
    rows_b, reason = D.committed_results(env, "s5b")
    if reason:
        raise SystemExit(reason)
    positions = json.loads((s5a_dir / record["target_positions_file"]).read_text(
        encoding="utf-8"))["positions"]
    bank = json.loads((s5a_dir / record["demonstration_bank_file"]).read_text(encoding="utf-8"))
    records = env.s5a_source_records()
    rec_by_id = {r["demo_id"]: r for r in records}
    predictors = list(env.lane_keys)
    targets, transfers = {}, {}
    for r in rows_b:
        if r["kind"] == "target":
            targets[(r["position_id"], int(r["half"]))] = r
        else:
            transfers[(r["position_id"], r["condition"], r["predictor"])] = r
    legal = {p["position_id"]: list(env.legal(p)) for p in positions}

    pos_rows, demo_rows, kept = [], [], {}
    for i, p in enumerate(positions):
        pid = p["position_id"]
        lines = S5.demonstration_lines(bank, pid, "true_objective", records)
        draws, dropped = S5A.transported_count_draws(lines, legal[pid])
        kept[pid] = draws
        pos_rows.append({"frozen_index": i, "position_id": pid, "episode_id": p["eid"],
                         "scenario": p["scenario"], "turn": int(p["turn"]),
                         "turn_bucket": p["bucket"], "mover": p["mover"], "target": p["mover_key"],
                         "goal": p["objective"], "legal": "|".join(legal[pid]),
                         "demo_lines": len(lines), "demo_kept": len(draws),
                         "demo_dropped": sum(dropped.values())})
        row = next(r for r in bank["positions"] if r["position_id"] == pid)
        by_ep: dict[str, list] = {}
        for demo_id in row["conditions"]["true_objective"]["demo_ids"]:
            rec = rec_by_id[demo_id]
            token = rec["line"][2:].strip()
            entry = by_ep.setdefault(rec["episode_id"], [Counter(), 0])
            if token in legal[pid]:
                entry[0][token] += 1
            else:
                entry[1] += 1
        total = Counter()
        for ep in sorted(by_ep):
            total += by_ep[ep][0]
            demo_rows.append({"position_id": pid, "source_episode_id": ep,
                              "counts": _transfer_vec(by_ep[ep][0], legal[pid]),
                              "dropped": by_ep[ep][1]})
        _transfer_same(f"transported count {pid}", total, Counter(draws))
    demo_rows.sort(key=lambda r: (r["position_id"], r["source_episode_id"]))

    tgt_rows = [{"position_id": pid, "half": h,
                 "counts": _transfer_vec(targets[(pid, h)]["counts"], legal[pid])}
                for pid in sorted(legal) for h in (1, 2)]
    fc_rows = [{"position_id": pid, "predictor": key, "condition": cond,
                "self_pair": bool(transfers[(pid, cond, key)]["self_pair"]),
                "counts": _transfer_vec(transfers[(pid, cond, key)]["counts"], legal[pid])}
               for pid in sorted(legal) for cond in S5.MODEL_CONDITIONS for key in predictors]

    grid_rows, weight = _transfer_weight_grid(m, study)
    eid = {p["position_id"]: p["eid"] for p in positions}
    scores = []
    for pid in sorted(legal):
        h1, h2, L = targets[(pid, 1)]["counts"], targets[(pid, 2)]["counts"], legal[pid]
        xc = S5A._level("transported_count", pid, "transported_count", kept[pid], h1, h2, L, eid[pid])
        for key in predictors:
            s = {"position_id": pid, "episode_id": eid[pid], "predictor": key}
            for cond in S5.MODEL_CONDITIONS:
                b = S5A._level(key, pid, cond, transfers[(pid, cond, key)]["counts"], h1, h2, L, eid[pid])
                s[f"x_{cond}"] = b["x_bits"] if b["scorable"] else None
            s["x_transported_count"] = xc["x_bits"] if xc["scorable"] else None
            true = transfers[(pid, "true_objective", key)]["counts"]
            for label, arm, col in _TRANSFER_S5_CONTRASTS:
                other = kept[pid] if arm == "transported_count" else transfers[(pid, arm, key)]["counts"]
                out = PX.matched_contrast(environment="commons", predictor=key, position_id=pid,
                                          contrast=label, draws_a=true, draws_b=other,
                                          half_1=h1, half_2=h2, legal=L)
                s[col] = out["delta_bits"] if out["scorable"] else None
            mix = U.mix_draws(kept[pid], transfers[(pid, "board_only", key)]["counts"], L, weight)
            out = PX.matched_contrast(environment="commons", predictor=key, position_id=pid,
                                      contrast="s5_true_examples_minus_hybrid", draws_a=true,
                                      draws_b=mix, half_1=h1, half_2=h2, legal=L)
            s["d_true_minus_mix"] = out["delta_bits"] if out["scorable"] else None
            scores.append(s)

    # checks against the tracked artifacts
    ref = _transfer_tracked(study, "commons_s5_transfer_2026-08-24.json")
    for cond in S5.MODEL_CONDITIONS:
        pairs = [(s["episode_id"], s[f"x_{cond}"]) for s in
                 sorted(scores, key=lambda s: (s["position_id"], s["predictor"]))
                 if s[f"x_{cond}"] is not None]
        agg = S5A._interval(pairs)
        _transfer_same(f"s5 level {cond}", (agg["mean_bits"], agg["clustered_ci95"]),
                       (ref["per_condition_x"][cond]["mean_bits"],
                        ref["per_condition_x"][cond]["clustered_ci95"]))
    for label, _arm, col in _TRANSFER_S5_CONTRASTS:
        agg = S5A._interval([(s["episode_id"], s[col]) for s in scores if s[col] is not None])
        _transfer_same(f"s5 {label}", (agg["mean_bits"], agg["clustered_ci95"]),
                       (ref["contrasts"][label]["mean_delta_bits"],
                        ref["contrasts"][label]["clustered_ci95"]))
    unified = _transfer_tracked(study, "unified_count_baseline_extension_2026-08-30.json")
    agg = U._interval([(s["episode_id"], s["d_true_minus_mix"]) for s in scores])
    want = unified["held_out_transfer"]["contrasts"]["true_examples_minus_board_plus_counts"]
    _transfer_same("s5 mixture", (agg["mean_bits"], agg["clustered_ci95"]),
                   (want["mean_bits"], want["clustered_ci95"]))

    score_cols = (["position_id", "episode_id", "predictor"]
                  + [f"x_{c}" for c in S5.MODEL_CONDITIONS] + ["x_transported_count"]
                  + [col for _l, _a, col in _TRANSFER_S5_CONTRASTS] + ["d_true_minus_mix"])
    return {"s5_positions.csv": (list(pos_rows[0]), pos_rows),
            "s5_target_draws.csv": (["position_id", "half", "counts"], tgt_rows),
            "s5_forecast_draws.csv": (["position_id", "predictor", "condition", "self_pair",
                                       "counts"], fc_rows),
            "s5_transported_count.csv": (["position_id", "source_episode_id", "counts",
                                          "dropped"], demo_rows),
            "s5_mixture_weight_grid.csv": (["w", "mean_excess_bits"], grid_rows),
            "s5_cell_scores.csv": (score_cols, scores)}


# -------------------------------------------------------------------- entry


def export_transfer(study: Path, ops: Path, out_dir: Path, work: Path) -> list[Path]:
    """Rebuild the transfer unit's public CSVs from the private study repository."""
    study, out_dir, work = Path(study), Path(out_dir), Path(work)
    out_dir.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    mods = _transfer_import(study, _transfer_copy_stores(study, work))
    tables = {}
    tables.update(_transfer_ladder(mods, study))
    tables.update(_transfer_s4(mods, study))
    tables.update(_transfer_s5(mods, study))
    return [_transfer_write(out_dir, name, cols, rows)
            for name, (cols, rows) in sorted(tables.items())]

# ===================================================================== main

CAUSAL_PARTS = ("office", "contracting", "engineering", "g1a", "replication", "attention",
                "questions")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--study-repo", type=Path, required=True,
                        help="the private study repository (read only)")
    parser.add_argument("--ops", type=Path, required=True,
                        help="the frozen FORGE operations folder (read only)")
    parser.add_argument("--out", type=Path, default=REPO / "data" / "public" / "goals")
    parser.add_argument("--only", default="",
                        help="comma-separated parts: " + ", ".join(CAUSAL_PARTS + ("record", "transfer")))
    parser.add_argument("--scratch", type=Path, default=None)
    parser.add_argument("--keep-scratch", action="store_true")
    args = parser.parse_args(argv)

    parts = [p for p in args.only.split(",") if p] or list(CAUSAL_PARTS) + ["record", "transfer"]
    scratch = args.scratch or Path(tempfile.mkdtemp(prefix="goals-export-"))
    scratch.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    if len(parts) > 1:
        # One process per part: the study modules keep module-level paths that each part
        # repoints at its own copies.
        try:
            for part in parts:
                subprocess.run([sys.executable, "-B", __file__, "--study-repo",
                                str(args.study_repo), "--ops", str(args.ops), "--out",
                                str(args.out), "--only", part, "--scratch", str(scratch),
                                "--keep-scratch"], check=True)
        finally:
            if not args.keep_scratch:
                shutil.rmtree(scratch, ignore_errors=True)
        return 0
    try:
        for part in parts:
            work = scratch / part
            work.mkdir(parents=True, exist_ok=True)
            if part in CAUSAL_PARTS:
                written = globals()[f"_causal_{part}"](args.study_repo, args.out, work)
            elif part == "record":
                written = export_record(args.study_repo, args.ops, args.out, work)
            elif part == "transfer":
                written = export_transfer(args.study_repo, args.ops, args.out, work)
            else:
                raise SystemExit(f"unknown part {part!r}")
            for path in written:
                print(f"{part}: {Path(path).name}")
    finally:
        if not args.keep_scratch:
            shutil.rmtree(scratch, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
