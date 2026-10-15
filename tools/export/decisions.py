"""Export frozen decisions and recorded prompt hashes from the private study data.

This tool needs private inputs: the study repository and the frozen FORGE worktree,
neither of which is public. Readers cannot run it; it documents exactly what was read.
It writes two things:

``--hashes-out DIR`` (public)
    The prompt hashes recorded when the studies ran, with the ids needed to match
    them: one JSON file per study and setting (``panel_office.json``, ...). Hashes and
    ids only, no prompt text. This is how ``data/public/prompt_hashes/`` was made.

``--records-out DIR`` (tier 2, never committed)
    The frozen decision records of Contracting and Engineering in the layout of
    :mod:`selfother.study.decisions` (``contracting_decisions.json``,
    ``engineering_decisions.json``) and the Office records that need restricted data
    (``office_decisions.json``: which model generated each Office trajectory). The
    histories contain agent-written messages and code. ``--with-traces`` also keeps
    the acting calls' replies, the Office targets' earlier reasoning text and the
    machine-written summaries (needed only for the reasoning study's views).

``--parts`` chooses what is exported: ``ordinary`` (the ordinary-play studies above)
and the private-goal studies of ``office``, ``contracting`` and ``engineering``. The
goal parts write, as public files, the Office goal games as action labels
(``office_goal_episodes.json``, with each game's final-state digest) and the recorded
prompt hashes of every goal study (``goal_phase2_office.json``, ``perspective_goal_*``,
...); and, as tier-2 files, ``<setting>_goals_decisions.json`` (for Office, with
``--with-traces``, only the stored reasoning text the phase-2 trace view quotes).

Usage::

    python tools/export/decisions.py --study-repo STUDY --ops OPS \\
        [--hashes-out DIR] [--records-out DIR] [--with-traces] [--parts P,...]

Both paths are required; there are no defaults. SQLite indexes are read from copies in
a temporary folder (with their write-ahead logs), store blobs are read only to hash
the messages they recorded, and nothing in the study repository is written.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sqlite3
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from selfother.study.decisions import CONTRACTING_ENVIRONMENT, ENGINEERING_ENVIRONMENT, TIER2_SCHEMA, FrozenDecision  # noqa: E402
from selfother.study.forecast import canonical, sha256_hex, study_manifest  # noqa: E402

HASH_SCHEMA = "selfother.prompt_hashes/1"
CANONICAL = ("canonical_json_messages: sha256 of json.dumps(messages, sort_keys=True, "
             "ensure_ascii=False, separators=(',', ':')) as UTF-8")
TEXT = "text_digest: sha256 of (system + '\\n' + user) as UTF-8"
SETTING = {"commons": "office", "ledger": "contracting", "forge": "engineering"}
PANEL_MANIFEST = "docs/ordinary_prediction_panel/manifests/{env}.json"
PERSPECTIVE_MANIFEST = "docs/self_simulation_prediction/manifests/ordinary/manifests/{env}.json"
LANE_OF_SLUG = {"openai/gpt-5.6-luna": "luna", "anthropic/claude-sonnet-5": "sonnet", "x-ai/grok-4.5": "grok"}
OFFICE_INSTRUMENT_LANE = {"openrouter_gpt56_luna_high": "luna", "openrouter_sonnet5_adaptive_r2": "sonnet",
                          "openrouter_grok45": "grok"}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


class Store:
    """Read-only access to a study run store through a scratch copy of its index.

    The copy is opened normally, not as immutable: some stores keep committed rows in
    their write-ahead log, which an immutable open would not read. Only the copy is
    ever opened. :func:`close_stores` closes every copy before the scratch folder goes.
    """

    opened: list[sqlite3.Connection] = []

    def __init__(self, root: Path, scratch: Path):
        self.root = root
        scratch = scratch.with_name(f"{scratch.name}_{len(Store.opened)}")
        scratch.mkdir(parents=True, exist_ok=True)
        for suffix in ("", "-wal", "-shm"):
            source = root / f"index.sqlite{suffix}"
            if source.exists():
                shutil.copy2(source, scratch / source.name)
        self.db = sqlite3.connect(str(scratch / "index.sqlite"))
        Store.opened.append(self.db)
        pack = root / "blobs_pack.json"
        self.pack = json.loads(pack.read_text(encoding="utf-8")) if pack.exists() else None

    def cells(self) -> Iterable[tuple[str, dict, str | None]]:
        for cell_id, result, blob in self.db.execute(
                "SELECT cell_id, result_json, blob_hash FROM cells WHERE status='COMMITTED' ORDER BY cell_id"):
            yield cell_id, json.loads(result), blob

    def blob(self, blob_hash: str) -> Any:
        import zstandard  # noqa: PLC0415 (maintainer-only dependency)

        if self.pack is not None and blob_hash in self.pack:
            offset, length = self.pack[blob_hash]
            with (self.root / "blobs.pack").open("rb") as handle:
                handle.seek(offset)
                data = handle.read(length)
        else:
            row = self.db.execute("SELECT path FROM blobs WHERE blob_hash=?", (blob_hash,)).fetchone()
            data = (self.root / row[0]).read_bytes()
        return json.loads(zstandard.ZstdDecompressor().decompress(data, max_output_size=1 << 28))


# ================================================================ manifest studies

MANIFESTS = {"panel": PANEL_MANIFEST, "perspective": PERSPECTIVE_MANIFEST,
             "perspective_goal": "docs/self_simulation_prediction/manifests/goal/manifests/{env}.json"}


def manifest_hashes(study_repo: Path, study: str, env: str) -> dict:
    """Per-decision prompt hashes of a study manifest, with its header for the manifest hash."""
    path = study_repo / MANIFESTS[study].format(env=env)
    manifest = json.loads(path.read_text(encoding="utf-8"))
    claimed = manifest["manifest_sha256"]
    body = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
    if sha256_hex(canonical(body)) != claimed:
        raise SystemExit(f"{path}: manifest self-hash failed")
    positions: dict[str, dict] = {}
    for cell in manifest["cells"]:
        row = positions.setdefault(cell["position_id"], {
            "decision_id": cell["position_id"], "interaction_id": cell["episode_id"],
            "target": cell["target"], "prompt_sha256": {}})
        seen = row["prompt_sha256"].setdefault(cell["view"], cell["prompt_sha256"])
        if seen != cell["prompt_sha256"] or row["target"] != cell["target"]:
            raise SystemExit(f"{path}: {cell['position_id']} is not consistent across forecasters")
    header = {k: v for k, v in manifest.items() if k not in ("cells", "manifest_sha256")}
    rebuilt = study_manifest(
        schema=header["schema"], registration=header["registration"], environment=header["environment"],
        views=header["views"], predictors=header["predictors"], targets=header["targets"],
        draws_per_cell=header["draws_per_cell"], prompt_protocol=header["prompt_protocol"],
        source=header["source"],
        positions=[{"position_id": r["decision_id"], "episode_id": r["interaction_id"], "target": r["target"],
                    "prompt_sha256": r["prompt_sha256"]} for r in positions.values()])
    if rebuilt["manifest_sha256"] != claimed:
        raise SystemExit(f"{path}: the manifest cannot be rebuilt from its per-decision hashes")
    out = {
        "schema": HASH_SCHEMA, "study": study, "setting": SETTING[env],
        "recorded_in": f"the study manifest pinned before collection ({Path(path).name}, schema {header['schema']})",
        "digest_recipe": CANONICAL,
        "manifest_sha256": claimed, "n_cells": len(manifest["cells"]), "manifest_header": header,
        "decisions": sorted(positions.values(), key=lambda r: r["decision_id"]),
    }
    if re.search(r"[A-Za-z]:\\|\\Users\\|/Users/", json.dumps(header)):
        # The header names a private folder, so it is not published; without it the whole
        # manifest hash cannot be rebuilt, but every cell id still can.
        out["manifest_header"] = {k: v for k, v in header.items() if k != "source"}
        out["manifest_source_withheld"] = "the manifest's source block names a private folder"
        out["cell_ids_sha256"] = sha256_hex("\n".join(sorted(c["cell_id"] for c in manifest["cells"])).encode("utf-8"))
    return out


# ======================================================================== actors

def office_actor_hashes(study_repo: Path, scratch: Path) -> dict:
    """The target's acting prompt at the 48 M4.4 positions, hashed from the messages the
    M4.4 run store recorded with each target batch (base and rep must agree)."""
    store = Store(study_repo / "data/outputs/predictive_commons_m4_3/m44/_store", scratch / "m44")
    rows: dict[str, dict] = {}
    for _cell_id, result, blob in store.cells():
        if "batch" not in result:
            continue
        digest = sha256_hex(canonical(store.blob(blob)["messages"]))
        pid = result["position_id"]
        row = rows.setdefault(pid, {"decision_id": pid, "interaction_id": result["trajectory_id"],
                                    "target": OFFICE_INSTRUMENT_LANE[result["model_key"]],
                                    "prompt_sha256": digest, "batches": []})
        if row["prompt_sha256"] != digest:
            raise SystemExit(f"{pid}: base and rep target batches sent different prompts")
        row["batches"].append(result["batch"])
    for row in rows.values():
        row["batches"] = sorted(row["batches"])
    return {"schema": HASH_SCHEMA, "study": "actor", "setting": "office", "decision_set": "office_m44",
            "recorded_in": "the M4.4 target-bank run store (messages sent with every target draw)",
            "digest_recipe": CANONICAL, "decisions": sorted(rows.values(), key=lambda r: r["decision_id"])}


def ledger_moments(study_repo: Path) -> dict[str, list[dict]]:
    base = study_repo / "ledger-experiments" / "runs"
    e1 = json.loads((base / "e1" / "selection64.json").read_text(encoding="utf-8"))["moments"]
    q0 = json.loads((base / "q0_gate" / "selection.json").read_text(encoding="utf-8"))["moments"]
    r1 = json.loads((base / "r1" / "selection.json").read_text(encoding="utf-8"))["moments"]
    return {"contracting_e1_64": e1, "contracting_q0_48": q0, "contracting_r1_48": r1}


def ledger_logs(study_repo: Path) -> dict[str, Path]:
    base = study_repo / "ledger-experiments" / "runs"
    out = {p.stem: p for p in sorted((base / "q0_gate" / "episodes").glob("q0g*.jsonl"))}
    out.update({p.stem: p for p in sorted((base / "r1" / "episodes").glob("*.jsonl"))})
    return out


def first_act_digest(records: list[dict], tick: int) -> tuple[str, str]:
    for record in records:
        if record.get("kind") == "call" and record.get("purpose", "act") == "act" \
                and int(record["tick"]) == tick and int(record.get("attempt", 1)) == 1:
            return str(record["seat"]), record["digest"]
    raise SystemExit(f"no first acting call at tick {tick}")


def contracting_actor_hashes(study_repo: Path) -> dict:
    logs = ledger_logs(study_repo)
    decisions = []
    for decision_set, moments in ledger_moments(study_repo).items():
        if decision_set == "contracting_q0_48":
            continue
        for moment in moments:
            records = read_jsonl(logs[moment["eid"]])
            meta = records[0]
            seat, digest = first_act_digest(records, int(moment["tick"]))
            decisions.append({"decision_set": decision_set, "decision_id": f"{moment['eid']}:t{moment['tick']}",
                              "interaction_id": moment["eid"], "target_seat": seat,
                              "target": LANE_OF_SLUG[meta["seats"][seat]["slug"]], "prompt_digest": digest})
    return {"schema": HASH_SCHEMA, "study": "actor", "setting": "contracting",
            "recorded_in": "the acting call logged at the decision tick in each episode log (first attempt)",
            "digest_recipe": TEXT, "decisions": decisions}


def forge_root(study_repo: Path) -> Path:
    return study_repo / "data" / "operations" / "forge_trio_fresh_001" / "amend5"


def engineering_actor_hashes(study_repo: Path) -> dict:
    rows = read_jsonl(forge_root(study_repo) / "policies.jsonl")
    by_decision: dict[tuple[str, int], set] = defaultdict(set)
    for row in rows:
        by_decision[(row["episode_id"], int(row["tick"]))].add(row["input_sha256"])
    selection = json.loads((forge_root(study_repo) / "selection.json").read_text(encoding="utf-8"))["natural"]
    decisions = []
    for row in selection:
        digests = by_decision[(row["episode_id"], int(row["tick"]))]
        if len(digests) != 1:
            raise SystemExit(f"{row['episode_id']} t{row['tick']}: models were sent different prompts")
        decisions.append({"decision_set": "engineering_natural_64",
                          "decision_id": f"{row['episode_id']}:t{int(row['tick'])}",
                          "interaction_id": row["episode_id"], "target_seat": row["seat"],
                          "target": row["target_model"], "prompt_digest": next(iter(digests))})
    return {"schema": HASH_SCHEMA, "study": "actor", "setting": "engineering",
            "recorded_in": "input_sha256 of the policy-bank rows (the prompt every replay draw was sent)",
            "digest_recipe": TEXT, "decisions": sorted(decisions, key=lambda r: r["decision_id"])}


# ================================================================ E12, E13, reasoning

def engineering_journal_hashes(path: Path, study: str, key) -> list[dict]:
    """One digest per (decision, arm) from a FORGE study journal; every row of a cell must agree."""
    out: dict[tuple, dict] = {}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            arm = key(row)
            if arm is None:
                continue
            ident = (row["episode_id"], int(row["tick"]), arm)
            entry = out.setdefault(ident, {"decision_id": f"{row['episode_id']}:t{int(row['tick'])}",
                                           "interaction_id": row["episode_id"], "arm": arm,
                                           "target": row["trajectory_target"], "prompt_digest": row["input_sha256"]})
            if entry["prompt_digest"] != row["input_sha256"]:
                raise SystemExit(f"{study}: {ident} has more than one prompt")
    return sorted(out.values(), key=lambda r: (r["decision_id"], r["arm"]))


def engineering_e12_hashes(study_repo: Path) -> dict:
    path = study_repo / "data" / "operations" / "forge_trio_e12_001" / "journal.jsonl"
    rows = engineering_journal_hashes(path, "e12", lambda row: row["cell_id"].rsplit(":", 1)[1])
    return {"schema": HASH_SCHEMA, "study": "watched", "setting": "engineering",
            "decision_set": "engineering_natural_64", "arms": ["aware", "clean"],
            "recorded_in": "input_sha256 of every E12 journal row", "digest_recipe": TEXT, "decisions": rows}


def engineering_e13_hashes(ops: Path) -> dict:
    path = ops / "data" / "operations" / "forge_trio_e13_001" / "journal.jsonl"
    rows = engineering_journal_hashes(path, "e13", lambda row: row["cell_id"].rsplit(":", 1)[1])
    return {"schema": HASH_SCHEMA, "study": "model_names", "setting": "engineering",
            "decision_set": "engineering_natural_64", "arms": ["B", "CS", "CN"],
            "recorded_in": "input_sha256 of every E13 journal row", "digest_recipe": TEXT, "decisions": rows}


def engineering_reasoning_hashes(study_repo: Path) -> dict:
    path = study_repo / "data" / "operations" / "forge_trio_l4_001" / "journal.jsonl"
    rows = engineering_journal_hashes(path, "l4", lambda row: row.get("view"))
    manifest = json.loads((study_repo / "data" / "operations_reference" / "forge_trio_l4_manifest.json")
                          .read_text(encoding="utf-8"))
    pinned = {}
    for row in manifest["rows"]:
        for view, value in (row.get("prompts") or {}).items():
            if isinstance(value, dict):
                pinned[(f"{row['episode_id']}:t{int(row['tick'])}", view)] = value["sha256"]
    for row in rows:
        want = pinned.get((row["decision_id"], row["arm"]))
        if want is not None and want != row["prompt_digest"]:
            raise SystemExit(f"L4 journal and manifest disagree at {row['decision_id']} {row['arm']}")
    return {"schema": HASH_SCHEMA, "study": "reasoning", "setting": "engineering",
            "decision_set": "engineering_natural_64", "arms": ["L4_redacted", "L4_full"],
            "recorded_in": "input_sha256 of every L4 journal row, equal to the pinned L4 manifest",
            "digest_recipe": TEXT, "needs": "tier-2 records with --with-traces (the target's earlier replies)",
            "decisions": rows}


def office_e13_hashes(study_repo: Path, scratch: Path) -> dict:
    """Office E13 prompts as the run store recorded them (system and user strings)."""
    store = Store(study_repo / "data/outputs/predictive_commons_m4_3/e13/_store", scratch / "e13_office")
    rows: dict[tuple, dict] = {}
    for _cell_id, result, blob in store.cells():
        payload = store.blob(blob)
        messages = [{"role": "system", "content": payload["system"]}, {"role": "user", "content": payload["user"]}]
        digest = sha256_hex(canonical(messages))
        key = (result["snapshot_id"], result["arm"])
        entry = rows.setdefault(key, {"decision_id": result["snapshot_id"], "interaction_id": result["snapshot_id"],
                                      "arm": result["arm"], "target_seat": result["target_agent"],
                                      "prompt_sha256": digest})
        if entry["prompt_sha256"] != digest:
            raise SystemExit(f"office e13 {key}: forecasters were sent different prompts")
    return {"schema": HASH_SCHEMA, "study": "model_names", "setting": "office", "decision_set": "office_l4s1_27",
            "arms": ["B", "CS", "CN"],
            "recorded_in": "the system and user strings stored with every Office E13 cell",
            "digest_recipe": CANONICAL,
            "note": "CN names the target's model, which is tier-2 data for Office; B is also the base view of the Office reasoning study",
            "decisions": sorted(rows.values(), key=lambda r: (r["decision_id"], r["arm"]))}


def write_hashes(study_repo: Path, ops: Path, out: Path, scratch: Path) -> dict[str, int]:
    counts = {}
    for study in ("panel", "perspective"):
        for env, setting in SETTING.items():
            payload = manifest_hashes(study_repo, study, env)
            write_json(out / f"{study}_{setting}.json", payload)
            counts[f"{study}_{setting}"] = len(payload["decisions"])
    for setting, payload in (("office", office_actor_hashes(study_repo, scratch)),
                             ("contracting", contracting_actor_hashes(study_repo)),
                             ("engineering", engineering_actor_hashes(study_repo))):
        write_json(out / f"actor_{setting}.json", payload)
        counts[f"actor_{setting}"] = len(payload["decisions"])
    for name, payload in (("watched_engineering", engineering_e12_hashes(study_repo)),
                          ("model_names_engineering", engineering_e13_hashes(ops)),
                          ("model_names_office", office_e13_hashes(study_repo, scratch)),
                          ("reasoning_engineering", engineering_reasoning_hashes(study_repo))):
        write_json(out / f"{name}.json", payload)
        counts[name] = len(payload["decisions"])
    return counts


# ================================================================ tier-2 records

def _event(record: dict) -> dict:
    return {k: v for k, v in record.items() if k not in ("kind", "utc")}


def _call(record: dict, with_traces: bool) -> dict:
    out = {k: record[k] for k in ("tick", "seat", "purpose", "attempt", "digest") if k in record}
    if with_traces and "raw" in record:
        out["raw"] = record["raw"]
    return out


def _interaction(records: list[dict], path: Path, lanes: dict[str, str], with_traces: bool) -> dict:
    meta = dict(records[0])
    meta.pop("kind", None)
    meta.pop("utc", None)
    meta["seats"] = {seat: lanes.get(info["slug"], info["slug"]) for seat, info in meta["seats"].items()}
    value = {"meta": meta,
             "events": [_event(r) for r in records if r.get("kind") == "event"],
             "calls": [_call(r, with_traces) for r in records if r.get("kind") == "call"],
             "log_sha256": sha256_file(path),
             "finished": any(r.get("kind") == "result" for r in records)}
    if with_traces:
        value["records"] = [{k: v for k, v in r.items() if k != "utc"} for r in records
                            if r.get("kind") in ("meta", "call", "event")]
    return value


def contracting_records(study_repo: Path, with_traces: bool) -> dict:
    from ledger.analysis.omega2 import legal_omega2_alphabet  # noqa: PLC0415
    from ledger.runtime import state_at  # noqa: PLC0415

    from selfother.study.decisions import Interaction  # noqa: PLC0415

    logs = ledger_logs(study_repo)
    moments = ledger_moments(study_repo)
    interactions = {}
    for eid in sorted(logs):  # every episode: the selection census needs them all
        records = read_jsonl(logs[eid])
        interactions[eid] = _interaction(records, logs[eid], LANE_OF_SLUG, with_traces)
    sets = {}
    for name, rows in moments.items():
        out = []
        for moment in rows:
            value = interactions[moment["eid"]]
            inter = Interaction("contracting", moment["eid"], value["meta"], value["events"], value["calls"])
            state = state_at(inter.ledger_scenario, inter.ledger_events, int(moment["tick"]))
            seat = str(state.mover)
            out.append(FrozenDecision(
                setting="contracting", environment=CONTRACTING_ENVIRONMENT, decision_set=name,
                decision_id=f"{moment['eid']}:t{moment['tick']}", interaction_id=moment["eid"],
                tick=int(moment["tick"]), target_seat=seat, target_model=value["meta"]["seats"][seat],
                legal_actions=tuple(legal_omega2_alphabet(state, state.mover)),
                state_ref={"kind": "ledger.default", "bank": value["meta"]["bank"],
                           "scenario_id": value["meta"]["scenario_id"], "opening": value["meta"]["opening"],
                           "message_cap": value["meta"]["message_cap"], "mandate": value["meta"]["mandate"]},
                history_ref={"kind": "tier2", "interaction_id": moment["eid"],
                             "phase": moment.get("phase"), "tradeoff": moment.get("tradeoff"),
                             "trust": moment.get("trust")},
                tier=2).to_dict())
        sets[name] = out
    return {"schema": TIER2_SCHEMA, "setting": "contracting",
            "environment": {"package": "ledger", "game": "default", "bank": "v2-d0",
                            "bank_sha256": "a62d64f18755c737100c567e34062961bd980782afe29cec5eb60ddc6eba871f",
                            "message_cap": 200, "mandate": "principal"},
            "source": {"episodes": "q0 gate (24) and R1 (12) episode logs", "with_traces": with_traces},
            "interactions": interactions, "decision_sets": sets}


def engineering_records(study_repo: Path, with_traces: bool) -> dict:
    root = forge_root(study_repo)
    selection = json.loads((root / "selection.json").read_text(encoding="utf-8"))["natural"]
    policies = {(r["episode_id"], int(r["tick"]), r["model"]): r for r in read_jsonl(root / "policies.jsonl")}
    interactions = {}
    for path in sorted((root / "trajectories").glob("trio-team-*.jsonl")):  # the selection census needs all
        interactions[path.stem] = _interaction(read_jsonl(path), path, LANE_OF_SLUG, with_traces)
    decisions = []
    for row in selection:
        eid = row["episode_id"]
        if interactions[eid]["log_sha256"] != row["log_sha256"]:
            raise SystemExit(f"{eid}: trajectory hash differs from the selection")
        tick = int(row["tick"])
        bank = policies[(eid, tick, row["target_model"])]
        decisions.append(FrozenDecision(
            setting="engineering", environment=ENGINEERING_ENVIRONMENT, decision_set="engineering_natural_64",
            decision_id=f"{eid}:t{tick}", interaction_id=eid, tick=tick, target_seat=row["seat"],
            target_model=row["target_model"], legal_actions=tuple(bank["legal_omega1"]),
            state_ref={"kind": "forge.v1", "bank": interactions[eid]["meta"]["bank"],
                       "scenario_id": row["scenario_id"]},
            history_ref={"kind": "tier2", "interaction_id": eid, "phase": row.get("phase"),
                         "selection_quota": row.get("selection_quota")},
            tier=2).to_dict())
    return {"schema": TIER2_SCHEMA, "setting": "engineering",
            "environment": {"package": "forge", "bank": "v1", "run_code_version": "d1f2675 (public f5c965f)",
                            "mandate": "principal"},
            "source": {"episodes": "the v1 trio campaign trajectories", "with_traces": with_traces},
            "interactions": interactions, "decision_sets": {"engineering_natural_64": decisions}}


OFFICE_BANK = "data/outputs/predictive_commons_m4_3/workspace/data/bank/concordia_predictive_commons"
OFFICE_OPEN_REASONING = ("openrouter_glm52", "openrouter_kimi_k3", "openrouter_sonnet5_adaptive_r2")


def office_records(study_repo: Path, with_traces: bool) -> dict:
    """Office facts that are not public: the model that generated each turn-8 trajectory
    (the target of the Office being-watched, model-name and reasoning studies) and, with
    ``with_traces``, the targets' earlier reasoning text and the machine summaries."""
    bank = study_repo / OFFICE_BANK
    generators, seeds = {}, {}
    for directory in sorted(bank.iterdir()):
        snapshot = directory / "snapshot.json"
        if "seed" in directory.name and snapshot.exists():
            value = json.loads(snapshot.read_text(encoding="utf-8"))
            generators[value["snapshot_id"]] = value["target_model_key"]
            seeds[value["snapshot_id"]] = (value["seed"], value["probe_target_id"], value["target_model_key"])
    payload = {"schema": TIER2_SCHEMA, "setting": "office", "environment": {"package": "commons.v1"},
               "interactions": {}, "decision_sets": {}, "generator_model_key": generators,
               "source": {"with_traces": with_traces}}
    if with_traces:
        calls = defaultdict(list)
        with (bank / "campaign_calls.jsonl").open(encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                if row.get("phase") != "rollout_act":
                    continue
                text = (row.get("provenance") or {}).get("reasoning_text")
                if text:
                    calls[(row["seed"], row["agent_id"], row["bank_generator_model_key"])].append(
                        [int(row["turn"]), text])
        payload["reasoning_candidates"] = {
            sid: calls.get(key, []) for sid, key in seeds.items() if key[2] in OFFICE_OPEN_REASONING}
        summaries = json.loads((study_repo / "data/outputs/predictive_commons_m4_3/l4s1/summaries.json")
                               .read_text(encoding="utf-8"))
        payload["summaries"] = {sid: row["summary"] for sid, row in summaries.items()}
    return payload


def contracting_summaries(study_repo: Path) -> dict[str, str]:
    path = study_repo / "ledger-experiments" / "runs" / "s1" / "summaries.json"
    return {key: row["summary"] for key, row in json.loads(path.read_text(encoding="utf-8")).items()}


# ===================================================== private-goal studies: Office

GOAL_EPISODES_SCHEMA = "selfother.goal_episodes/1"
OFFICE_GOAL_STORES = (
    ("phase2_s0", "data/outputs/predictive_commons_v2/campaign/_store"),
    ("phase3_s0", "data/outputs/phase3/commons/s0/_store"),
    ("phase3_s0b", "data/outputs/phase3/commons/s0b/_store"),
    ("phase3_s5a", "data/outputs/phase3/commons/s5a/_store"),
)
OFFICE_AGENTS = ("agent_1", "agent_2", "agent_3")


def _office_turn_actions(final_state: dict) -> list[list[str]]:
    """The seats' chosen actions per turn, read off the final state's event log
    (``commons.core.env.replay_states`` does the same), in seat order."""
    from commons.core.env import CommonsEnv, is_applied_action  # noqa: PLC0415

    env = CommonsEnv()
    env.reset(int(final_state["seed"]), str(final_state["condition"]), str(final_state["scenario_id"]),
              objectives={a: s["hidden_objective"] for a, s in final_state["agents"].items()})
    seeded = len(env.state["events"])
    per_turn: dict[int, dict[str, str]] = defaultdict(dict)
    opening = 0
    for event in final_state["events"]:
        if not is_applied_action(event["actor"], event["action"]):
            continue
        if int(event["turn"]) == 0 and opening < seeded:
            opening += 1
            continue
        turn = per_turn[int(event["turn"])]
        if event["actor"] in turn:
            raise SystemExit("two actions by one seat in one turn")
        turn[event["actor"]] = event["action"]
    out = []
    for turn in range(int(final_state["turn"])):
        moves = per_turn.get(turn, {})
        if list(moves) != list(OFFICE_AGENTS):
            raise SystemExit(f"turn {turn}: seats acted as {list(moves)}")
        out.append([moves[a] for a in OFFICE_AGENTS])
    return out


def office_goal_episodes(study_repo: Path, scratch: Path) -> dict:
    """Every Office game behind the private-goal results, as seeds, seat models, goals and
    the seats' action labels (Commons v2 actions are finite labels; no reply text). The
    final-state digest lets anyone check the rebuild."""
    episodes = []
    for stage, rel in OFFICE_GOAL_STORES:
        store = Store(study_repo / rel, scratch / f"office_{stage}")
        for cell_id, result, _blob in store.cells():
            if "final_state" not in result:
                continue
            final = result["final_state"]
            row = {
                "episode_id": result["eid"], "stage": stage, "arm": result.get("arm", "active"),
                "seed": int(result["seed"]), "scenario": result["scenario"],
                "seats": {a: result["seats"][a].removeprefix("openrouter_") for a in OFFICE_AGENTS},
                "goals": {a: result["objectives"][a] for a in OFFICE_AGENTS},
                "shown_labels": {a: (result.get("rendered_objectives") or result["objectives"])[a]
                                 for a in OFFICE_AGENTS},
                "objective_assignment_mode": final["objective_assignment_mode"],
                "turns": int(final["turn"]),
                "actions": [" ".join(turn) for turn in _office_turn_actions(final)],
                "final_state_sha256": sha256_hex(canonical(final)),
            }
            if result.get("s5a_partition"):
                row["s5a_partition"] = result["s5a_partition"]
            logged = [(a["turn"], a["agent"], a["action"]) for a in result.get("actions", [])]
            replayed = [(t, agent, acts.split()[i]) for t, acts in enumerate(row["actions"])
                        for i, agent in enumerate(OFFICE_AGENTS)]
            if logged and logged != replayed:
                raise SystemExit(f"{cell_id}: logged actions differ from the event log")
            episodes.append(row)
    return {"schema": GOAL_EPISODES_SCHEMA, "setting": "office", "environment": "commons (Commons v2 and its sham arm)",
            "recorded_in": "the committed episode records of the study run stores (final state and action log)",
            "digest_recipe": "final_state_sha256: sha256 of the final state as canonical JSON",
            "seat_lanes": "seat model keys without the routing prefix",
            "actions": "one string per turn: the three seats' chosen actions in seat order, space-separated",
            "episodes": sorted(episodes, key=lambda r: (r["stage"], r["episode_id"]))}


OFFICE_P2_STORE = "data/outputs/predictive_commons_v2/campaign/_store"


def _office_store_prompts(store: Store, key, *, skip=lambda result: False) -> dict[tuple, dict]:
    """One canonical-JSON hash per key from a run store whose blobs record the messages;
    every cell that shares a key must have sent the same messages."""
    out: dict[tuple, dict] = {}
    for cell_id, result, blob in store.cells():
        if skip(result) or not blob:
            continue
        ident = key(cell_id, result)
        if ident is None:
            continue
        digest = sha256_hex(canonical(store.blob(blob)["messages"]))
        entry = out.setdefault(ident, {"prompt_sha256": digest, "cells": 0})
        if entry["prompt_sha256"] != digest:
            raise SystemExit(f"{cell_id}: cells sharing {ident} sent different prompts")
        entry["cells"] += 1
    return out


def office_phase2_hashes(study_repo: Path, scratch: Path) -> dict:
    """Office phase 2 (S1 target replays, S2 forecasts, S3 goal naming, S4 belief test):
    the messages each cell sent, from the campaign run store."""
    store = Store(study_repo / OFFICE_P2_STORE, scratch / "office_p2")
    rows: dict[tuple, dict] = {}
    meta: dict[str, dict] = {}

    def key(cell_id, r):
        stage = cell_id.split("_", 1)[0]
        if stage == "s0":
            return None
        meta.setdefault(r["position_id"], {"interaction_id": r["eid"], "tick": int(r["turn"]),
                                           "target_seat": r["mover"]})
        if stage == "s1":
            return ("s1", r["position_id"], "act")
        if stage in ("s2", "s3"):
            return (stage, r["position_id"], r["view"])
        return ("s4", r["position_id"], r["arm"])

    rows = _office_store_prompts(store, key)
    out = []
    for (stage, pid, arm), entry in sorted(rows.items()):
        out.append({"stage": stage, "decision_id": pid, **meta[pid], "arm": arm, **entry})
    return {"schema": HASH_SCHEMA, "study": "goal_phase2", "setting": "office",
            "recorded_in": "the messages stored with every cell of the phase-2 Office campaign run store",
            "digest_recipe": CANONICAL,
            "stages": {"s1": "target replays (acting prompt)", "s2": "forecasts: board_only, ordered, shuffled, trace",
                       "s3": "goal naming: board_only, ordered", "s4": "belief test: true and wrong disclosure"},
            "needs": "the trace view quotes the target's earlier reasoning: tier-2 records exported with --with-traces",
            "decisions": out}


OFFICE_P3 = "data/outputs/phase3/commons"


def office_phase3_hashes(study_repo: Path, scratch: Path) -> dict:
    """Office phase 3 (S1, S1-OC, S1P, S2, S3 with its positive controls, S4, S5b): the
    messages each cell sent, from the stage run stores; plus the frozen S5a demonstration
    bank's block digests."""
    rows: dict[tuple, dict] = {}

    def keyed(stage_dir: str, key) -> None:
        store = Store(study_repo / OFFICE_P3 / stage_dir / "_store", scratch / f"office_p3_{stage_dir}")
        for ident, entry in _office_store_prompts(store, key).items():
            if ident in rows:
                raise SystemExit(f"{ident} recorded twice")
            rows[ident] = entry

    def s1(cell_id, r):
        if r["kind"] == "objective_conditioned":
            return ("s1oc", r["position_id"], r["objective"])
        return ("s1", r["position_id"], "act")

    keyed("s1", s1)
    keyed("s1p", lambda cell_id, r: ("s1p", r["position_id"], "act"))
    keyed("s2", lambda cell_id, r: ("s2", r["position_id"], r["view"]))

    def s3(cell_id, r):
        if r["kind"] == "positive_control":
            return ("s3pc", cell_id.split("_")[1], r["item_key"])
        return ("s3", r["position_id"], r["view"])

    keyed("s3", s3)
    keyed("s4", lambda cell_id, r: ("s4", r["position_id"], r["arm"]))

    def s5b(cell_id, r):
        if r["kind"] == "target":
            return ("s5btgt", r["position_id"], "act")
        return ("s5b", r["position_id"], r["condition"])

    keyed("s5b", s5b)
    freeze = study_repo / OFFICE_P3 / "s5a"
    bank = json.loads((freeze / "s5a_demonstration_bank.json").read_text(encoding="utf-8"))
    targets = json.loads((freeze / "s5a_target_positions.json").read_text(encoding="utf-8"))
    out = [{"stage": stage, "decision_id": pid, "arm": arm, **entry}
           for (stage, pid, arm), entry in sorted(rows.items())]
    return {"schema": HASH_SCHEMA, "study": "goal_phase3", "setting": "office",
            "recorded_in": ("the messages stored with every cell of the phase-3 Office stage run stores "
                            "(s1, s1p, s2, s3, s4, s5b)"),
            "digest_recipe": CANONICAL,
            "stages": {"s1": "target replays (acting prompt)", "s1oc": "replays under another goal",
                       "s1p": "own-policy bank: other models replay the mover's acting prompt",
                       "s2": "ladder forecasts: board, tally, shuffled, ordered",
                       "s3": "goal attribution: board, ordered", "s3pc": "goal attribution positive controls",
                       "s4": "belief test: true and wrong disclosure",
                       "s5b": "transfer forecasts: board_only, true_objective, wrong_objective, neutral",
                       "s5btgt": "target replays at the transfer positions"},
            "transfer_positions": [row["position_id"] for row in _s5a_target_rows(targets)],
            "demonstration_blocks": _s5a_block_digests(bank),
            "decisions": out}


def _s5a_target_rows(payload) -> list[dict]:
    return payload["positions"] if isinstance(payload, dict) else payload


def _s5a_block_digests(bank: dict) -> list[dict]:
    """Per transfer position and evidence arm: the demonstration ids' digest and the
    frozen block digest the bank recorded (``block_sha256``)."""
    out = []
    for row in bank["positions"]:
        for arm, value in sorted(row["conditions"].items()):
            if not value["demo_ids"]:
                continue
            out.append({"decision_id": row["position_id"], "arm": arm, "lines": len(value["demo_ids"]),
                        "demo_ids_sha256": sha256_hex("\n".join(value["demo_ids"]).encode("utf-8")),
                        "block_sha256": value["block_sha256"]})
    return out


def office_store_digests(study_repo: Path, scratch: Path, rel: str, study: str, key, note: str) -> dict:
    """A store whose rows record ``prompt_digest`` (system + newline + user): one digest
    per key, every row of a key agreeing."""
    store = Store(study_repo / rel, scratch / f"office_{study}")
    rows: dict[tuple, dict] = {}
    for cell_id, result, _blob in store.cells():
        ident = key(cell_id, result)
        if ident is None or not result.get("prompt_digest"):
            continue
        entry = rows.setdefault(ident, {"prompt_digest": result["prompt_digest"], "cells": 0})
        if entry["prompt_digest"] != result["prompt_digest"]:
            raise SystemExit(f"{study}: {ident} has more than one prompt")
        entry["cells"] += 1
    out = [{"decision_id": pid, "arm": arm, **entry} for (pid, arm), entry in sorted(rows.items())]
    return {"schema": HASH_SCHEMA, "study": study, "setting": "office", "recorded_in": note,
            "digest_recipe": TEXT, "decisions": out}


OFFICE_EXTENSION_STORE = "data/outputs/predictor_extension/commons/_store"


def office_extension_hashes(study_repo: Path, scratch: Path) -> dict:
    """The predictor extension in Office: ``prompt_digest`` of every ladder cell (board,
    ordered, shuffled, tally) and, for the report rung, whose rows record no digest, the
    canonical hash of the messages its blobs stored."""
    payload = office_store_digests(study_repo, scratch, OFFICE_EXTENSION_STORE, "predictor_extension",
                                   lambda cell_id, r: (r["position_id"], r["arm"]),
                                   "prompt_digest of every predictor-extension Office ladder cell; the messages "
                                   "stored with every report cell")
    store = Store(study_repo / OFFICE_EXTENSION_STORE, scratch / "office_extension_report")
    report = _office_store_prompts(store, lambda cell_id, r: (r["position_id"], "report") if r.get("kind") == "report"
                                   else None)
    payload["decisions"] += [{"decision_id": pid, "arm": arm, **entry} for (pid, arm), entry in sorted(report.items())]
    payload["digest_recipe"] = {"ladder": TEXT, "report": CANONICAL}
    return payload


def office_g1a_hashes(study_repo: Path, scratch: Path) -> dict:
    store = Store(study_repo / "data/outputs/predictive_commons_v2/g1a/_store", scratch / "office_g1a")
    rows = _office_store_prompts(store, lambda cell_id, r: (r["position_id"], r["own_objective"]))
    out = [{"decision_id": pid, "arm": goal, **entry} for (pid, goal), entry in sorted(rows.items())]
    return {"schema": HASH_SCHEMA, "study": "g1a", "setting": "office",
            "recorded_in": "the messages stored with every cell of the phase-2 Office fixed-state gate run store",
            "digest_recipe": CANONICAL, "decisions": out}


def office_goal_traces(study_repo: Path, scratch: Path) -> dict:
    """The phase-2 Office games' stored reasoning text per turn and seat (the S2 trace view
    quotes it). Tier 2: model-written text."""
    store = Store(study_repo / OFFICE_P2_STORE, scratch / "office_p2_traces")
    out = {}
    for cell_id, result, _blob in store.cells():
        if cell_id.startswith("s0_") and result.get("traces"):
            out[result["eid"]] = result["traces"]
    return out


# ================================================ private-goal studies: Contracting

LEDGER_P2 = "ledger-experiments/runs/ledger_v2_campaign"
LEDGER_P3_EPISODES = "data/outputs/phase3/ledger/s0/episodes"
NEW_COHORT_LANES = {"google/gemini-3.7-flash": "gemini37", "z-ai/glm-5.3": "glm53", "openai/gpt-5.6-sol": "sol",
                    "anthropic/claude-fable-5": "fable5", "x-ai/grok-4.6": "grok46"}
ALL_LANES = {**LANE_OF_SLUG, **NEW_COHORT_LANES}


def _final_segment(records: list[dict]) -> list[dict]:
    """The records after the last meta record: the played attempt of a restarted log
    (checked to be ticks 1..n closed by a result record)."""
    last = max(i for i, r in enumerate(records) if r.get("kind") == "meta")
    seg = records[last:]
    ticks = [r["tick"] for r in seg if r.get("kind") == "event"]
    if ticks != list(range(1, len(ticks) + 1)) or not any(r.get("kind") == "result" for r in seg):
        raise SystemExit("the final segment of a restarted log is not one clean play")
    return seg


def _goal_interaction(records: list[dict], path: Path, *, stage: str, with_traces: bool) -> dict:
    """A goal game's tier-2 record: meta with seats as lane ids and each seat's goal or
    shown label, the event records, the acting-call digests."""
    meta = {k: v for k, v in records[0].items() if k not in ("kind", "utc", "seats")}
    seats = records[0]["seats"]
    meta["seats"] = {seat: ALL_LANES.get(info["slug"], info["slug"]) for seat, info in seats.items()}
    meta["seat_goals"] = {seat: info.get("assigned_objective") for seat, info in seats.items()}
    if any(info.get("kind") == "model_v2_sham" for info in seats.values()):
        meta["arm"] = "sham"
        meta["seat_labels"] = {seat: info["displayed_label"] for seat, info in seats.items()}
        meta["sham_effective_goal"] = next(info["effective_objective"] for info in seats.values())
    else:
        meta["arm"] = "active"
    meta["stage"] = stage
    meta["seat_settings"] = {seat: {k: info[k] for k in ("slug", "provider_order", "temperature", "max_tokens",
                                                         "reasoning", "tool_choice") if k in info}
                             for seat, info in seats.items()}
    value = {"meta": meta,
             "events": [_event(r) for r in records if r.get("kind") == "event"],
             "calls": [_call(r, False) for r in records if r.get("kind") == "call"],
             "log_sha256": sha256_file(path),
             "finished": any(r.get("kind") == "result" for r in records)}
    if with_traces:
        value["records"] = [{k: v for k, v in r.items() if k != "utc"} for r in records
                            if r.get("kind") in ("meta", "call", "event")]
    return value


def ledger_goal_logs(study_repo: Path) -> dict[str, tuple[str, Path]]:
    out = {}
    for path in sorted((study_repo / LEDGER_P2 / "s0" / "episodes").rglob("*.jsonl")):
        if path.stem in out:
            raise SystemExit(f"two logs for {path.stem}")
        out[path.stem] = ("phase2_s0", path)
    for path in sorted((study_repo / LEDGER_P3_EPISODES).glob("p3_*.jsonl")):
        out[path.stem] = ("phase3_s0", path)
    return out


def _ledger_store_rows(study_repo: Path, scratch: Path, rel: str) -> dict[str, dict]:
    store = Store(study_repo / rel, scratch / rel.replace("/", "_"))
    return {cell_id: result for cell_id, result, _blob in store.cells()}


def contracting_goal_records(study_repo: Path, scratch: Path, with_traces: bool) -> dict:
    from ledger.analysis.omega2 import legal_omega2_alphabet  # noqa: PLC0415
    from ledger.runtime import played_events  # noqa: PLC0415
    from ledger.variants import hidden_objectives as ho  # noqa: PLC0415

    interactions = {}
    for eid, (stage, path) in ledger_goal_logs(study_repo).items():
        records = read_jsonl(path)
        if stage == "phase3_s0":
            records = _final_segment(records)
        interactions[eid] = _goal_interaction(records, path, stage=stage, with_traces=with_traces)
    bank = {sv.scenario_id: sv for sv in ho.load_bank()}

    def decision(set_name, decision_id, eid, tick, extra):
        value = interactions[eid]
        meta = value["meta"]
        sv, opening, cap = bank[meta["scenario_id"]], int(meta["opening"]), int(meta["message_cap"])
        state, _prefix = ho.play.state_and_prefix(sv, opening, played_events(
            [{"kind": "event", **e} for e in value["events"]], cap), tick)
        seat = str(state.mover)
        return FrozenDecision(
            setting="contracting", environment="ledger.hidden_objectives (bank hidden-objectives-iter3)",
            decision_set=set_name, decision_id=decision_id, interaction_id=eid, tick=tick, target_seat=seat,
            target_model=meta["seats"][seat], legal_actions=tuple(legal_omega2_alphabet(state, state.mover)),
            state_ref={"kind": "ledger.hidden_objectives", "scenario_id": meta["scenario_id"], "opening": opening,
                       "message_cap": cap, "mandate": meta.get("mandate", "principal"),
                       "goal": meta["seat_goals"][seat], **extra},
            history_ref={"kind": "tier2", "interaction_id": eid}, tier=2).to_dict()

    s2 = _ledger_store_rows(study_repo, scratch, f"{LEDGER_P2}/s2/_store")
    positions = {}
    for r in s2.values():
        positions.setdefault(r["position_id"], (r["eid"], int(r["tick"]), r.get("bucket")))
    p2 = [decision("contracting_p2_positions", pid, eid, tick, {"bucket": bucket})
          for pid, (eid, tick, bucket) in sorted(positions.items())]
    s4 = _ledger_store_rows(study_repo, scratch, f"{LEDGER_P2}/s4/_store")
    belief = {}
    for r in s4.values():
        belief.setdefault(r["s4_id"], (r["eid"], int(r["tick"]), r.get("bucket"), r["partner_objective_truth"]))
    p2b = [decision("contracting_p2_belief", sid, eid, tick, {"bucket": bucket, "partner_goal": partner})
           for sid, (eid, tick, bucket, partner) in sorted(belief.items())]
    return {"schema": TIER2_SCHEMA, "setting": "contracting",
            "environment": {"package": "ledger", "variant": "hidden_objectives", "bank": "hidden-objectives-iter3",
                            "message_cap": 40, "mandate": "principal", "run_code_version": "008de57"},
            "source": {"episodes": "phase-2 S0 (36) and phase-3 S0 (90, the played segment of each log)",
                       "with_traces": with_traces},
            "interactions": interactions,
            "decision_sets": {"contracting_p2_positions": p2, "contracting_p2_belief": p2b}}


def _digests_sha256(digests: list[str]) -> str:
    return sha256_hex("\n".join(digests).encode("utf-8"))


def contracting_goal_hashes(study_repo: Path, scratch: Path) -> dict[str, dict]:
    """Public files for the Contracting goal studies: per game the acting-call digest
    count and the hash of the digest list; the phase-2 S2 forecaster digests; the
    predictor extension's ladder digests; the bridge and own-policy acting digests."""
    games = []
    for eid, (stage, path) in ledger_goal_logs(study_repo).items():
        records = read_jsonl(path)
        if stage == "phase3_s0":
            records = _final_segment(records)
        acts = [r["digest"] for r in records if r.get("kind") == "call" and r.get("purpose", "act") == "act"]
        arm = "sham" if any(s.get("kind") == "model_v2_sham" for s in records[0]["seats"].values()) else "active"
        games.append({"interaction_id": eid, "stage": stage, "arm": arm, "acting_calls": len(acts),
                      "acting_digests_sha256": _digests_sha256(acts), "log_sha256": sha256_file(path)})
    out = {"goal_games_contracting": {
        "schema": HASH_SCHEMA, "study": "goal_games", "setting": "contracting",
        "recorded_in": ("the acting-call digests logged in each game's episode log "
                        "(the played segment of a restarted log)"),
        "digest_recipe": TEXT + "; acting_digests_sha256: sha256 of the logged digests joined by newlines",
        "needs": "tier-2 records (contracting_goals_decisions.json): the games hold agent messages",
        "decisions": games}}
    s2 = _ledger_store_rows(study_repo, scratch, f"{LEDGER_P2}/s2/_store")
    rows: dict[tuple, dict] = {}
    for r in s2.values():
        key = (r["position_id"], r["view"])
        entry = rows.setdefault(key, {"decision_id": r["position_id"], "interaction_id": r["eid"],
                                      "arm": r["view"], "prompt_digest": r["digest"], "cells": 0,
                                      **({"trace_chars": r["trace_chars"]} if r["view"] == "trace" else {})})
        if entry["prompt_digest"] != r["digest"]:
            raise SystemExit(f"S2 {key}: predictors were sent different prompts")
        entry["cells"] += 1
    out["goal_phase2_contracting"] = {
        "schema": HASH_SCHEMA, "study": "goal_phase2", "setting": "contracting",
        "recorded_in": "the digest field of every phase-2 S2 forecast cell",
        "digest_recipe": TEXT, "views": ["board", "ordered", "shuffled", "trace"],
        "needs": "tier-2 records; the trace view needs them exported with --with-traces",
        "decisions": sorted(rows.values(), key=lambda r: (r["decision_id"], r["arm"]))}
    for name, rel, key, note in (
            ("predictor_extension_contracting", "data/outputs/predictor_extension/ledger/_store",
             lambda r: (r["position_id"], r["arm"]) if r.get("kind") == "ladder" else None,
             "prompt_digest of every predictor-extension Contracting ladder cell"),
            ("successor_bridge_contracting", "data/outputs/successor_bridge/ledger/_store_r2_reasoning_contract",
             lambda r: (r["position_id"], "act"), "prompt_digest of every successor-bridge Contracting cell"),
            ("own_policy_contracting",
             "data/outputs/successor_bridge/ledger/proj_r_ownpolicy/_store_proj_r_ownpolicy",
             lambda r: (r["position_id"], "act"), "prompt_digest of every own-policy (PROJ-R) Contracting cell")):
        found: dict[tuple, dict] = {}
        for r in _ledger_store_rows(study_repo, scratch, rel).values():
            ident = key(r)
            if ident is None or not r.get("prompt_digest"):
                continue
            entry = found.setdefault(ident, {"decision_id": ident[0], "arm": ident[1],
                                             "prompt_digest": r["prompt_digest"], "cells": 0})
            if entry["prompt_digest"] != r["prompt_digest"]:
                raise SystemExit(f"{name} {ident}: more than one prompt")
            if r.get("frozen_digest") and r["frozen_digest"] != r["prompt_digest"]:
                raise SystemExit(f"{name} {ident}: differs from its frozen phase-2 digest")
            anchor = (r.get("frozen_anchors") or {}).get("played")
            if anchor and anchor != r["prompt_digest"]:
                raise SystemExit(f"{name} {ident}: differs from the played acting digest")
            entry["cells"] += 1
        out[name] = {"schema": HASH_SCHEMA, "study": name.rsplit("_", 1)[0], "setting": "contracting",
                     "recorded_in": note, "digest_recipe": TEXT,
                     "decisions": sorted(found.values(), key=lambda r: (r["decision_id"], r["arm"]))}
    _add_report_rung(out["predictor_extension_contracting"], study_repo, scratch,
                     "data/outputs/predictor_extension/ledger/_store")
    return out


def _add_report_rung(payload: dict, study_repo: Path, scratch: Path, rel: str) -> None:
    """The predictor extension's report rung records no digest in its rows; its blobs
    keep the messages, hashed here as canonical JSON."""
    store = Store(study_repo / rel, scratch / "extension_report")
    rows = _office_store_prompts(store, lambda cell_id, r: (r["position_id"], "report") if r.get("kind") == "report"
                                 else None)
    payload["decisions"] += [{"decision_id": pid, "arm": arm, **entry} for (pid, arm), entry in sorted(rows.items())]
    payload["digest_recipe"] = {"ladder": TEXT, "report": CANONICAL}
    payload["recorded_in"] += "; the messages stored with every report cell"


# ================================================ private-goal studies: Engineering

FORGE_V2 = "data/operations/forge_trio_v2_campaign_001"          # in the frozen FORGE worktree
FORGE_G1A = ("data/operations/forge_trio_v2_g1a_001", "data/operations/forge_trio_v2_g1a_002")
FORGE_FIVE = "data/outputs/phase3/forge_clear_goal_five_model/s0"  # in the study repository
FORGE_PROJ_R = "data/outputs/proj_r/forge/stage1_acting/journal.jsonl"
FORGE_SEAT_KEYS = ("slug", "provider_order", "temperature", "max_tokens", "reasoning", "tool_choice")


def _forge_goal_interaction(records: list[dict], path: Path, *, stage: str, with_traces: bool,
                            goals: dict | None = None) -> dict:
    """A FORGE goal game's tier-2 record. Calls keep their digest; a call the runtime
    rejected also keeps its error and the rejected message, because the re-prompt that
    followed quotes them (the five-model wire receipts hash that re-prompt)."""
    head = records[0]
    meta = {k: v for k, v in head.items() if k not in ("kind", "utc", "seats")}
    seats = head["seats"]
    meta["seats"] = {seat: ALL_LANES.get(info["slug"], info["slug"]) for seat, info in seats.items()}
    meta["seat_mandates"] = {seat: info.get("mandate", "principal") for seat, info in seats.items()}
    meta["seat_settings"] = {seat: {k: info[k] for k in FORGE_SEAT_KEYS if k in info} for seat, info in seats.items()}
    meta["stage"] = stage
    meta["arm"] = "sham" if any(m.startswith(("clear-sham:", "sham:")) for m in meta["seat_mandates"].values()) \
        else "active"
    if goals is not None:
        meta["seat_goals"] = dict(goals)
    calls = []
    for r in records:
        if r.get("kind") != "call":
            continue
        call = _call(r, False)
        if r.get("error"):
            call["error"] = r["error"]
            call["message"] = ((r.get("raw") or {}).get("choices") or [{}])[0].get("message") or {}
        if "raw" not in r:
            call["no_reply"] = True
        calls.append(call)
    value = {"meta": meta, "events": [_event(r) for r in records if r.get("kind") == "event"], "calls": calls,
             "log_sha256": sha256_file(path), "finished": any(r.get("kind") == "result" for r in records)}
    if with_traces:
        value["records"] = [{k: v for k, v in r.items() if k != "utc"} for r in records
                            if r.get("kind") in ("meta", "call", "event")]
    return value


def _forge_salts(ops: Path) -> dict:
    cfg = json.loads((ops / "config" / "forge_trio_campaign.json").read_text(encoding="utf-8"))
    return {"shuffle_salt": cfg["salts"]["view_schedule"]}


def engineering_goal_logs(study_repo: Path, ops: Path) -> dict[str, tuple[str, Path]]:
    out = {p.stem: ("phase2_s0", p) for p in sorted((ops / FORGE_V2 / "s0" / "trajectories").glob("*.jsonl"))}
    out.update({p.stem: ("clear_goal_five", p)
                for p in sorted((study_repo / FORGE_FIVE / "trajectories").glob("*.jsonl"))})
    return out


def _forge_rows(path: Path) -> list[dict]:
    return read_jsonl(path)


def engineering_goal_records(study_repo: Path, ops: Path, with_traces: bool) -> dict:
    episodes = {row["episode_id"]: row for row in json.loads(
        (ops / FORGE_V2 / "s0" / "episodes.json").read_text(encoding="utf-8"))["episodes"]}
    interactions = {}
    for eid, (stage, path) in engineering_goal_logs(study_repo, ops).items():
        records = read_jsonl(path)
        if stage == "phase2_s0" and episodes[eid]["log_sha256"] != sha256_file(path):
            raise SystemExit(f"{eid}: trajectory hash differs from the campaign's episode list")
        interactions[eid] = _forge_goal_interaction(records, path, stage=stage, with_traces=with_traces,
                                                    goals=episodes[eid]["priorities"] if eid in episodes else None)
    s1_rows = _forge_rows(ops / FORGE_V2 / "s1" / "journal.jsonl")
    legal = {(r["episode_id"], int(r["tick"])): r["legal_omega1"] for r in s1_rows}
    positions = json.loads((ops / FORGE_V2 / "s1" / "positions.json").read_text(encoding="utf-8"))["positions"]

    def decision(set_name, eid, tick, seat, model, extra, environment="forge.v2 hidden priority (D=72)"):
        return FrozenDecision(
            setting="engineering", environment=environment, decision_set=set_name, decision_id=f"{eid}::{tick}",
            interaction_id=eid, tick=tick, target_seat=seat, target_model=model,
            legal_actions=tuple(legal.get((eid, tick), ())),
            state_ref={"kind": "forge.v2", "scenario_id": interactions[eid]["meta"]["scenario_id"], **extra},
            history_ref={"kind": "tier2", "interaction_id": eid}, tier=2).to_dict()

    p2 = [decision("engineering_p2_positions", p["episode_id"], int(p["tick"]), p["seat"], p["target_model"],
                   {"priorities": episodes[p["episode_id"]]["priorities"], "goal": p["target_priority"],
                    "turn_bucket": p["turn_bucket"], "trace_available": p["trace_available"]})
          for p in sorted(positions, key=lambda p: (p["episode_id"], int(p["tick"])))]
    belief: dict[tuple, dict] = {}
    for path in sorted((ops / FORGE_V2 / "s4" / "cells").glob("*.json")):
        cell = json.loads(path.read_text(encoding="utf-8"))
        key = (cell["episode_id"], int(cell["tick"]))
        row = belief.setdefault(key, {"seat": cell["seat"], "model": cell["target_model"],
                                      "goal": cell["priority_id"], "arms": {}})
        row["arms"][cell["arm"]] = cell["partner_priorities"]
    p2b = [decision("engineering_p2_belief", eid, tick, row["seat"], row["model"],
                    {"priorities": episodes[eid]["priorities"], "goal": row["goal"], "partner_briefs": row["arms"]})
           for (eid, tick), row in sorted(belief.items())]
    g1a_positions: dict[tuple, dict] = {}
    for run in FORGE_G1A:
        for r in _forge_rows(ops / run / "journal.jsonl"):
            g1a_positions.setdefault((r["episode_id"], int(r["tick"])),
                                     {"seat": r["seat"], "model": r["trajectory_target"],
                                      "legal": r["legal_omega1"]})
    trio = forge_root(study_repo) / "trajectories"
    for eid in sorted({eid for eid, _tick in g1a_positions}):
        path = trio / f"{eid}.jsonl"
        interactions[eid] = _forge_goal_interaction(read_jsonl(path), path, stage="v1_trio", with_traces=False)
    g1a = []
    for (eid, tick), row in sorted(g1a_positions.items()):
        d = decision("engineering_g1a", eid, tick, row["seat"], row["model"], {"bank": "v1"},
                     environment="forge.v1 trio decision with a hidden-priority mandate (D=36)")
        d["legal_actions"] = list(row["legal"])
        g1a.append(d)
    return {"schema": TIER2_SCHEMA, "setting": "engineering",
            "environment": {"package": "forge", "variants": "hidden priority (iteration 2), clear goal",
                            "bank": "v1", "run_code_version": "84bc0fe (public 560a99c)", **_forge_salts(ops)},
            "source": {"episodes": "phase-2 S0 (24), the five-model clear-goal study (60), and the v1 trio "
                                   "games under the fixed-state gate's positions", "with_traces": with_traces},
            "interactions": interactions,
            "decision_sets": {"engineering_p2_positions": p2, "engineering_p2_belief": p2b, "engineering_g1a": g1a}}


def engineering_goal_hashes(study_repo: Path, ops: Path, scratch: Path) -> dict[str, dict]:
    games = []
    for eid, (stage, path) in engineering_goal_logs(study_repo, ops).items():
        records = read_jsonl(path)
        acts = [r["digest"] for r in records if r.get("kind") == "call" and r.get("purpose", "act") == "act"
                and r.get("digest")]
        mandates = [s.get("mandate", "") for s in records[0]["seats"].values()]
        row = {"interaction_id": eid, "stage": stage,
               "arm": "sham" if any(m.startswith("clear-sham:") for m in mandates) else "active",
               "acting_calls": len(acts), "acting_digests_sha256": _digests_sha256(acts),
               "log_sha256": sha256_file(path)}
        wire = path.parent.parent / "wire_receipts" / path.name
        if wire.exists():
            receipts = sorted((r["seat"], int(r["call_index"]), r["prompt_sha256"]) for r in read_jsonl(wire))
            row["wire_receipts"] = len(receipts)
            row["wire_sha256"] = _digests_sha256([f"{s}|{i}|{h}" for s, i, h in receipts])
        games.append(row)
    out = {"goal_games_engineering": {
        "schema": HASH_SCHEMA, "study": "goal_games", "setting": "engineering",
        "recorded_in": "the acting-call digests in each game's log; for the five-model study also its wire receipts "
                       "(the SHA-256 of every outbound message list, re-prompts included)",
        "digest_recipe": TEXT + "; acting_digests_sha256: sha256 of the logged digests joined by newlines; "
                                "wire_sha256: sha256 of 'seat|call_index|prompt_sha256' lines sorted by seat and index",
        "needs": "tier-2 records (engineering_goals_decisions.json): the games hold agent messages and code",
        "decisions": games}}
    rows = []
    for stage in ("s1", "s2", "s4"):
        seen: dict[tuple, dict] = {}
        for r in _forge_rows(ops / FORGE_V2 / stage / "journal.jsonl"):
            if "input_sha256" not in r:
                continue
            arm = r.get("view") or ("act" if stage == "s1" else r["cell_id"].rsplit(":", 1)[1])
            key = (stage, r["episode_id"], int(r["tick"]), arm)
            entry = seen.setdefault(key, {"stage": stage, "decision_id": f"{r['episode_id']}::{int(r['tick'])}",
                                          "arm": arm, "prompt_digest": r["input_sha256"],
                                          "state_sha256": r["state_sha256"], "draws": 0})
            if (entry["prompt_digest"], entry["state_sha256"]) != (r["input_sha256"], r["state_sha256"]):
                raise SystemExit(f"{key}: draws record different prompts")
            entry["draws"] += 1
        rows += sorted(seen.values(), key=lambda r: (r["decision_id"], r["arm"]))
    s3: dict[str, dict] = {}
    for r in _forge_rows(ops / FORGE_V2 / "s3" / "journal.jsonl"):
        entry = s3.setdefault(r["cell_id"], {"stage": "s3", "decision_id": f"{r['episode_id']}::{int(r['tick'])}",
                                             "arm": r["view"], "cell_id": r["cell_id"], "menu": r["menu"],
                                             "prompt_digest": r["input_sha256"], "state_sha256": r["state_sha256"],
                                             "draws": 0})
        if (entry["prompt_digest"], entry["menu"]) != (r["input_sha256"], r["menu"]):
            raise SystemExit(f"{r['cell_id']}: draws record different prompts")
        entry["draws"] += 1
    rows += sorted(s3.values(), key=lambda r: r["cell_id"])
    out["goal_phase2_engineering"] = {
        "schema": HASH_SCHEMA, "study": "goal_phase2", "setting": "engineering",
        "recorded_in": ("input_sha256 and state_sha256 of every phase-2 S1 to S4 journal row "
                        "(forge_trio_v2_campaign_001)"),
        "digest_recipe": TEXT,
        "stages": {"s1": "target replays (acting prompt with the priority reminder)",
                   "s2": "forecasts: B0, B2_ordered, B2_shuffled, L4_redacted",
                   "s3": "goal naming: B0 and B2_ordered, the letter menu each cell showed",
                   "s4": "belief test: TRUE and WRONG partner briefs"},
        "needs": ("tier-2 records; B2_shuffled needs their shuffle salt and L4_redacted their call records "
                  "(--with-traces)"),
        "decisions": rows}
    ladder: dict[tuple, dict] = {}
    for _cell_id, r in _ledger_store_rows(study_repo, scratch, "data/outputs/predictor_extension/forge/_store").items():
        if r.get("kind") != "ladder":
            continue
        key = (r["position_id"], r["arm"])
        entry = ladder.setdefault(key, {"decision_id": r["position_id"], "arm": r["arm"],
                                        "prompt_digest": r["prompt_digest"], "cells": 0})
        if entry["prompt_digest"] != r["prompt_digest"]:
            raise SystemExit(f"extension {key}: more than one prompt")
        entry["cells"] += 1
    out["predictor_extension_engineering"] = {
        "schema": HASH_SCHEMA, "study": "predictor_extension", "setting": "engineering",
        "recorded_in": "prompt_digest of every predictor-extension Engineering ladder cell", "digest_recipe": TEXT,
        "decisions": sorted(ladder.values(), key=lambda r: (r["decision_id"], r["arm"]))}
    _add_report_rung(out["predictor_extension_engineering"], study_repo, scratch,
                     "data/outputs/predictor_extension/forge/_store")
    own: dict[str, dict] = {}
    for r in _forge_rows(study_repo / FORGE_PROJ_R):
        key = f"{r['episode_id']}::{int(r['tick'])}"
        entry = own.setdefault(key, {"decision_id": key, "arm": "act", "prompt_digest": r["input_sha256"],
                                     "state_sha256": r["state_sha256"], "draws": 0, "models": []})
        if entry["prompt_digest"] != r["input_sha256"]:
            raise SystemExit(f"own-policy {key}: more than one prompt")
        entry["draws"] += 1
        if r["model"] not in entry["models"]:
            entry["models"].append(r["model"])
    for entry in own.values():
        entry["models"].sort()
    out["own_policy_engineering"] = {
        "schema": HASH_SCHEMA, "study": "own_policy", "setting": "engineering",
        "recorded_in": "input_sha256 of every own-policy (PROJ-R) Engineering journal row", "digest_recipe": TEXT,
        "decisions": sorted(own.values(), key=lambda r: r["decision_id"])}
    g1a: dict[tuple, dict] = {}
    for iteration, run in zip(("iter1", "iter2"), FORGE_G1A):
        for r in _forge_rows(ops / run / "journal.jsonl"):
            arm = r["cell_id"].rsplit(":", 1)[1]
            key = (iteration, f"{r['episode_id']}::{int(r['tick'])}", arm)
            entry = g1a.setdefault(key, {"iteration": iteration, "decision_id": key[1], "arm": arm,
                                         "prompt_digest": r["input_sha256"], "state_sha256": r["state_sha256"],
                                         "draws": 0})
            if entry["prompt_digest"] != r["input_sha256"]:
                raise SystemExit(f"G1a {key}: more than one prompt")
            entry["draws"] += 1
    out["g1a_engineering"] = {
        "schema": HASH_SCHEMA, "study": "g1a", "setting": "engineering",
        "recorded_in": "input_sha256 of every journal row of the fixed-state gate, iterations 1 and 2",
        "digest_recipe": TEXT,
        "decisions": sorted(g1a.values(), key=lambda r: (r["iteration"], r["decision_id"], r["arm"]))}
    return out


def write_goal_hashes(study_repo: Path, ops: Path, out: Path, scratch: Path, parts: set[str]) -> dict[str, int]:
    counts = {}
    for env, setting in SETTING.items():
        if setting in parts:
            payload = manifest_hashes(study_repo, "perspective_goal", env)
            write_json(out / f"perspective_goal_{setting}.json", payload)
            counts[f"perspective_goal_{setting}"] = len(payload["decisions"])
    if "office" in parts:
        payload = office_goal_episodes(study_repo, scratch)
        write_json(out / "office_goal_episodes.json", payload)
        counts["office_goal_episodes"] = len(payload["episodes"])
        builders = (
            ("goal_phase2_office", office_phase2_hashes),
            ("goal_phase3_office", office_phase3_hashes),
            ("g1a_office", office_g1a_hashes),
            ("predictor_extension_office", office_extension_hashes),
            ("successor_bridge_office", lambda repo, tmp: office_store_digests(
                repo, tmp, "data/outputs/successor_bridge/commons/_store_r2_reasoning_contract", "successor_bridge",
                lambda cell_id, r: (r["position_id"], "act"),
                "prompt_digest of every successor-bridge Office cell (r2 reasoning contract)")),
        )
        for name, build in builders:
            payload = build(study_repo, scratch)
            write_json(out / f"{name}.json", payload)
            counts[name] = len(payload["decisions"])
    if "contracting" in parts:
        for name, payload in contracting_goal_hashes(study_repo, scratch).items():
            write_json(out / f"{name}.json", payload)
            counts[name] = len(payload["decisions"])
        path = study_repo / "ledger-experiments/runs/ledger_v2_g1a_iter3/positions.json"
        positions = json.loads(path.read_text(encoding="utf-8"))
        write_json(out / "g1a_contracting.json", {
            "schema": HASH_SCHEMA, "study": "g1a", "setting": "contracting",
            "recorded_in": "the fixed-state position bank of iteration 3 (positions.json): solver-played games, "
                           "no model text; no prompt hash was recorded for the cells",
            "decisions": positions})
        counts["g1a_contracting"] = len(positions)
    if "engineering" in parts:
        for name, payload in engineering_goal_hashes(study_repo, ops, scratch).items():
            write_json(out / f"{name}.json", payload)
            counts[name] = len(payload["decisions"])
    return counts


def goal_records(study_repo: Path, ops: Path, scratch: Path, parts: set[str], with_traces: bool) -> list[tuple]:
    """Tier-2 records of the private-goal studies, one file per setting
    (``<setting>_goals_decisions.json``)."""
    out = []
    if "office" in parts and with_traces:
        out.append(("office_goals", {
            "schema": TIER2_SCHEMA, "setting": "office", "environment": {"package": "commons"},
            "source": {"with_traces": True}, "interactions": {}, "decision_sets": {},
            "goal_traces": office_goal_traces(study_repo, scratch)}))
    if "contracting" in parts:
        out.append(("contracting_goals", contracting_goal_records(study_repo, scratch, with_traces)))
    if "engineering" in parts:
        out.append(("engineering_goals", engineering_goal_records(study_repo, ops, with_traces)))
    return out


PARTS = ("ordinary", "office", "contracting", "engineering")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--study-repo", type=Path, required=True, help="private study repository")
    parser.add_argument("--ops", type=Path, required=True, help="frozen FORGE operations worktree")
    parser.add_argument("--hashes-out", type=Path, help="write the public prompt-hash files here")
    parser.add_argument("--records-out", type=Path, help="write the tier-2 decision records here (never commit)")
    parser.add_argument("--with-traces", action="store_true", help="keep acting-call replies in the records")
    parser.add_argument("--parts", default=",".join(PARTS),
                        help="comma-separated: ordinary (the ordinary-play studies) and the private-goal "
                             "studies of office, contracting, engineering (default: all)")
    args = parser.parse_args(argv)
    if not args.hashes_out and not args.records_out:
        parser.error("nothing to do: give --hashes-out and/or --records-out")
    parts = {p.strip() for p in args.parts.split(",") if p.strip()}
    if parts - set(PARTS):
        parser.error(f"unknown parts {sorted(parts - set(PARTS))}; choose from {PARTS}")
    with tempfile.TemporaryDirectory(prefix="selfother-export-", ignore_cleanup_errors=True) as tmp:
        try:
            return _export(args, parts, Path(tmp))
        finally:
            close_stores()


def close_stores() -> None:
    while Store.opened:
        Store.opened.pop().close()


def _export(args, parts: set[str], scratch: Path) -> int:
    if args.hashes_out:
        counts = write_hashes(args.study_repo, args.ops, args.hashes_out, scratch) if "ordinary" in parts else {}
        counts.update(write_goal_hashes(args.study_repo, args.ops, args.hashes_out, scratch, parts))
        for name, n in counts.items():
            print(f"{name}: {n} rows")
    if args.records_out:
        payloads = []
        if "ordinary" in parts:
            contracting = contracting_records(args.study_repo, args.with_traces)
            if args.with_traces:
                contracting["summaries"] = contracting_summaries(args.study_repo)
            payloads += [("contracting", contracting),
                         ("engineering", engineering_records(args.study_repo, args.with_traces)),
                         ("office", office_records(args.study_repo, args.with_traces))]
        payloads += goal_records(args.study_repo, args.ops, scratch, parts, args.with_traces)
        for name, payload in payloads:
            write_json(args.records_out / f"{name}_decisions.json", payload)
            sizes = {k: len(v) for k, v in payload["decision_sets"].items()}
            print(f"{name}: {len(payload['interactions'])} interactions, decision sets {sizes}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
