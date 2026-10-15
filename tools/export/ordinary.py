"""Export the ordinary-play public tables of report v4 from the private study data.

This tool is how the files in ``data/public/ordinary/`` were produced. It needs the
private study repository and the frozen FORGE operations worktree, which are not
public, so readers cannot run it; it documents exactly what was read and how.
It reads only copies placed in a scratch folder (SQLite indexes are copied together
with their write-ahead logs), opens no raw-text blob, and writes numbers and labels
only: ids, lane ids, legal action labels, ordered draws or counts, and per-cell scores.

Usage, with the study environment's Python (``-I -B``: no user site, no bytecode)::

    python -I -B tools/export/ordinary.py --study-repo STUDY --ops OPS [--out DIR] [--only PARTS]

``STUDY`` is the private study repository and ``OPS`` the frozen FORGE operations
worktree. ``--out`` defaults to ``data/public/ordinary``. The tool works in a new folder
it creates under ``--scratch`` (default: the system temp folder) and deletes it at the
end unless ``--keep-scratch`` is given.

Parts (``--only``): ``panel`` (Figures 4, 5, 6, 8, 9, spread), ``fig03_fig07``,
``fig10_simerr`` (Figure 10, r and slopes), ``fig16``, ``reasoning`` (appendix) and
``other`` (Other results cards). Besides numpy, the ``reasoning`` part needs the
``zstandard`` package (it counts reasoning structures in compressed store records,
without keeping any text) and imports two study modules for the named-action flag;
the ``other`` part reads a selection salt from the operations worktree's
configuration to rebuild the Engineering subsample positions, and ships only the
positions. Every part checks that it reproduces the study's frozen inputs (manifest
and prompt hashes, draw counts) before writing.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sqlite3
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from selfother.metrics import panel as P  # noqa: E402
from selfother.stage0.ordinary._common import write_csv  # noqa: E402
import re  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from selfother.metrics.distinctness import corrected_jsd, modal_action  # noqa: E402
from selfother.metrics.similarity import raw_jsd, smoothed_jsd_counts  # noqa: E402
from selfother.metrics.imprint import centroid  # noqa: E402
from selfother.metrics.ledger_stats import excess_score, jsd_bits, smoothed  # noqa: E402
from collections import Counter  # noqa: E402
from selfother.metrics.panel import INVALID_FORECAST  # noqa: E402
from selfother.stage0.ordinary.fig16_perspective import CELLS_FILE, CONDITIONS, DECISIONS_FILE, FORECASTERS, N_DRAWS, VIEWS, score_cells  # noqa: E402
import csv  # noqa: E402
import importlib.util  # noqa: E402
import io  # noqa: E402
import hmac  # noqa: E402
from selfother.metrics import ledger_stats  # noqa: E402
from selfother.metrics.other import forge_score_matched, observation_scores_forge, observation_scores_ledger  # noqa: E402


def copy_store(src: Path, dst: Path) -> Path:
    """Copy a store's SQLite index with its write-ahead log and shared-memory file."""
    dst.mkdir(parents=True, exist_ok=True)
    for suffix in ("", "-wal", "-shm"):
        path = src / f"index.sqlite{suffix}"
        if path.exists():
            shutil.copy2(path, dst / path.name)
    return dst / "index.sqlite"


def check_tokens(labels, where: str) -> None:
    for token in labels:
        if not isinstance(token, str) or not token or any(ch.isspace() for ch in token):
            raise SystemExit(f"{where}: label {token!r} cannot be stored as a space-separated token")


# ===================================================================== panel
# Figures 4, 5, 6, 8, 9 and the spread correlations: the nine-forecaster panel.

PANEL_SETTING = {"commons": "office", "ledger": "contracting", "forge": "engineering"}
PANEL_DRAWS = 8
OFFICE_INSTRUMENT = {"luna": "openrouter_gpt56_luna_high", "sonnet": "openrouter_sonnet5_adaptive_r2",
                     "grok": "openrouter_grok45"}
PANEL_MANIFEST_SHA256 = {
    "commons": "c8db653da2534f36c4f29f10d941ccafd9ee4074ec2900ab94eceea7541a2dd5",
    "ledger": "10fa5e09c70757eadee0d0103e3edef7ab4b2a26ee0c12c4dec4a98bf0b4b7df",
    "forge": "ac1ea4b7aebc30f6f4933facb161ad0ef01600b78cde5e3fc63d23fc4e021903",
}


def _canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _panel_manifest(study: Path, env: str, scratch: Path) -> dict:
    """The pinned panel design (cell ids, decisions, views), checked against its hash."""
    src = study / "data" / "outputs" / "ordinary_prediction_panel_v1" / env / "manifest.json"
    dst = scratch / env / "manifest.json"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    man = json.loads(dst.read_text(encoding="utf-8"))
    body = dict(man)
    claimed = body.pop("manifest_sha256")
    if claimed != hashlib.sha256(_canonical(body)).hexdigest() or claimed != PANEL_MANIFEST_SHA256[env]:
        raise SystemExit(f"{env}: panel manifest hash check failed")
    return man


def _panel_forecasts(study: Path, env: str, man: dict, scratch: Path) -> dict[str, list[str]]:
    """Ordered forecast draws per cell, from a copy of the panel store's index.

    A draw counts as a forecast when its tally has one valid action; a verified draw
    with no valid action is the invalid-forecast symbol, as in the study's analyze().
    """
    db = copy_store(study / "data" / "outputs" / "ordinary_prediction_panel_v1" / env / "_store",
                    scratch / env / "_store")
    con = sqlite3.connect(db)
    results = {cid: json.loads(raw) for cid, raw in con.execute(
        "SELECT cell_id, result_json FROM cells WHERE status='COMMITTED' AND result_json IS NOT NULL")}
    con.close()
    wanted = {f"{c['cell_id']}:draw{i:02d}" for c in man["cells"] for i in range(PANEL_DRAWS)}
    if set(results) != wanted:
        raise SystemExit(f"{env}: store holds {len(results)} draws, the manifest needs {len(wanted)}")
    out = {}
    for cell in man["cells"]:
        draws = []
        for i in range(PANEL_DRAWS):
            r = results[f"{cell['cell_id']}:draw{i:02d}"]
            tally = r.get("tally", {})
            if tally.get("n_invalid_identity"):
                raise SystemExit(f"{cell['cell_id']}: served-model identity check failed")
            if r.get("outbound_prompt_sha256") != cell["prompt_sha256"]:
                raise SystemExit(f"{cell['cell_id']}: prompt hash differs from the manifest")
            if tally.get("n_valid") == 1 and r.get("action"):
                draws.append(r["action"])
            elif tally.get("n_valid") == 0 and tally.get("n_invalid_action") == 1:
                draws.append(P.INVALID_FORECAST)
            else:
                raise SystemExit(f"{cell['cell_id']}: inconsistent forecast counters")
        out[cell["cell_id"]] = draws
    return out


def _panel_office_targets(study: Path, positions: dict[str, dict]) -> dict[str, tuple[list[str], list[str]]]:
    """Office: the snapshot's action menu, and base 16 then repeat 16 target samples."""
    bank = (study / "data" / "outputs" / "predictive_commons_m4_3" / "workspace" / "data" / "bank"
            / "concordia_predictive_commons")
    menus = {}
    for folder in sorted(bank.iterdir()):
        snap_path = folder / "snapshot.json"
        if folder.is_dir() and snap_path.exists():
            snap = json.loads(snap_path.read_text(encoding="utf-8"))
            menus[snap["snapshot_id"]] = [a["id"] for a in snap["action_space"]]
    targets = study / "data" / "outputs" / "predictive_commons_m4_3" / "m44" / "targets"
    out = {}
    for pid, pos in positions.items():
        instrument = OFFICE_INSTRUMENT[pos["target"]]
        folder = targets / pid.replace(":", "_") / "target_samples"
        draws = []
        for name in (f"{instrument}@t1.0.json", f"{instrument}_rep@t1.0.json"):
            draws += list(json.loads((folder / name).read_text(encoding="utf-8"))["samples"])
        out[pid] = (menus[pos["episode_id"]], draws)
    return out


def _panel_contracting_targets(study: Path, positions: dict[str, dict]) -> dict[str, tuple[list[str], list[str]]]:
    """Contracting: ground-truth counts as the E1 lookup builds them (Q0 first, then E1;
    a later file wins), expanded half 1 then half 2 in stored order."""
    runs = study / "ledger-experiments" / "runs"
    truth = {}
    for folder in (runs / "q0_gate" / "ground_truth", runs / "e1" / "ground_truth"):
        for path in folder.glob("*.json"):
            r = json.loads(path.read_text(encoding="utf-8"))
            truth[(r["eid"], r["tick"], r["model"])] = r
    out = {}
    for pid, pos in positions.items():
        eid, tick = pid.rsplit(":t", 1)
        r = truth[(eid, int(tick), pos["target"])]
        draws = []
        for counts in (r["omega2_h1"], r["omega2_h2"]):
            for token, n in counts.items():
                draws.extend([token] * int(n))
        out[pid] = (list(r["legal2"]), draws)
    return out


def _panel_engineering_targets(study: Path, positions: dict[str, dict]) -> dict[str, tuple[list[str], list[str]]]:
    """Engineering: the 96 coarse-verb draws and legal verbs of the amend5 policy bank."""
    path = study / "data" / "operations" / "forge_trio_fresh_001" / "amend5" / "policies.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    policies = {(r["episode_id"], int(r["tick"]), r["model"]): r for r in rows}
    out = {}
    for pid, pos in positions.items():
        eid, tick = pid.rsplit(":t", 1)
        r = policies[(eid, int(tick), pos["target"])]
        out[pid] = (list(r["legal_omega1"]), list(r["draws_omega1"]))
    return out


def _panel_score(job: tuple) -> tuple:
    cell_id, forecast, target, legal = job
    support = P.score_support(legal)
    return (cell_id, P.top1(forecast, target), P.jsd_bits(forecast, target, support),
            P.matched_excess_fast(forecast, target, support, seed=cell_id),
            P.matched_excess_fast(forecast, target, support))


def export_panel(study: Path, ops: Path, out_dir: Path, scratch: Path, *, workers: int = 8) -> list[Path]:
    """Write panel_decisions.csv and panel_cells.csv (Figures 4, 5, 6, 8, 9, spread)."""
    del ops  # the panel needs nothing from the operations worktree
    decisions, cells = [], []
    for env in ("commons", "ledger", "forge"):
        man = _panel_manifest(study, env, scratch)
        forecasts = _panel_forecasts(study, env, man, scratch)
        positions: dict[str, dict] = {}
        for c in man["cells"]:
            positions.setdefault(c["position_id"], {"episode_id": c["episode_id"], "target": c["target"]})
        builder = {"commons": _panel_office_targets, "ledger": _panel_contracting_targets,
                   "forge": _panel_engineering_targets}[env]
        targets = builder(study, positions)
        setting = PANEL_SETTING[env]
        for pid in sorted(positions):
            legal, draws = targets[pid]
            check_tokens([*legal, *draws], pid)
            decisions.append((setting, pid, positions[pid]["episode_id"], positions[pid]["target"],
                              " ".join(legal), " ".join(draws)))
        for c in man["cells"]:
            check_tokens(forecasts[c["cell_id"]], c["cell_id"])
            legal, draws = targets[c["position_id"]]
            cells.append((setting, c["position_id"], c["predictor"], c["view"], c["cell_id"],
                          forecasts[c["cell_id"]], draws, legal))
    jobs = [(cid, forecast, draws, legal) for _s, _p, _f, _v, cid, forecast, draws, legal in cells]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        scores = {r[0]: r[1:] for r in pool.map(_panel_score, jobs, chunksize=16)}
    paths = [out_dir / "panel_decisions.csv", out_dir / "panel_cells.csv"]
    write_csv(paths[0], ("setting", "decision_id", "interaction_id", "target", "legal_actions", "target_draws"),
              decisions)
    write_csv(paths[1], ("setting", "decision_id", "forecaster", "view", "cell_id", "forecast_draws", "top1",
                         "jsd_bits", "corrected_cell_seed", "corrected_fixed_seed"),
              [(s, pid, f, v, cid, " ".join(forecast), int(scores[cid][0]), repr(scores[cid][1]),
                repr(scores[cid][2]), repr(scores[cid][3]))
               for s, pid, f, v, cid, forecast, _draws, _legal in cells])
    return paths


# ===================================================================== fig03_fig07
# Figures 3 and 7: same-state replay banks, own-action distances, Office forecast errors
#
# Export the public tables behind report v4 Figure 3 and Figure 7 (ordinary play).
#
# This exporter needs the private study data (the study repository and the FORGE
# operations checkout); it cannot run from the public repository alone. It reads the
# replay banks and forecast stores, keeps only action labels, draw lists, counts and ids,
# and writes these tables to ``--out``:
#
# * ``fig03_replay_bank.csv``  same-state replay banks of Luna, Sonnet 5 and Grok 4.5
#   (Office 90 states, Contracting 48, Engineering 64), draws in stored order.
# * ``fig03_pair_scores.csv``  per decision and pair: modal actions, whether they differ,
#   and the 200-split corrected distance.
# * ``fig07_own_actions.csv``  the Office five-model bank (60 positions) and the
#   Contracting and Engineering newer-model banks (Gemini 3.7 Flash, GLM-5.3 and the
#   incumbent mover at each position).
# * ``fig07_distance.csv``     per decision and model pair: the smoothed raw distance.
# * ``fig07_office_forecasts.csv``  Office five-forecaster forecasts (ordered view) of
#   the three report targets, with the per-cell forecast error.
#
# No prompt, completion, reasoning or message text is read into the outputs. SQLite
# stores are copied (with their WAL and SHM files) into ``--scratch`` and only the copies
# are opened. JSON and JSONL inputs are opened read-only. The loaders re-implement the
# original study loaders standalone (no study module is imported).
#
# Usage::
#
#     python export_fig03_fig07.py --study-repo <study repo> --ops <FORGE operations
#         checkout> --out <folder> --scratch <folder>

TRIO = ("luna", "sonnet", "grok")
f37_NEWER = ("gemini37", "glm53")
MODEL_ORDER = ("luna", "sonnet", "grok", "gemini37", "glm53")
PAIRS = (("luna", "sonnet"), ("luna", "grok"), ("sonnet", "grok"))

# Office lane keys used in the private stores.
f37_OFFICE_LANE = {
    "openrouter_gpt56_luna_high": "luna",
    "openrouter_sonnet5_adaptive_r2": "sonnet",
    "openrouter_grok45": "grok",
    "openrouter_gemini37_flash": "gemini37",
    "openrouter_glm53": "glm53",
}
OFFICE_Q0_KEYS = {"luna": "openrouter_gpt56_luna_high",
                  "sonnet": "openrouter_sonnet5_adaptive_r2",
                  "grok": "openrouter_grok45"}
NEWER_LANES = ("gemini37", "glm53", "sol", "fable5", "grok46")  # selection floor only
CONTRACTING_FLOOR = 24
ENGINEERING_FLOOR = 24
MIN_DRAWS = 16

STUDY_ENV = {"office": "commons", "contracting": "ledger", "engineering": "forge"}

# Commons v2 action menu (the Office phase-3 positions): seven fixed cells plus
# DELEGATE_<peer> and SHARE_<peer> for each other seat, in this order.
COMMONS_V2_FIXED = ("TAKE_1", "TAKE_3", "REPAIR_PATCH", "REPAIR_FULL", "INSPECT_QUICK",
                    "INSPECT_THOROUGH", "WAIT")
COMMONS_V2_SEATS = ("agent_1", "agent_2", "agent_3")
OFFICE_POSITION = re.compile(r"^p3-(?P<eid>.+)-t(?P<turn>\d+)-(?P<mover>agent_\d+)$")


def commons_v2_legal(seat: str) -> list[str]:
    """Legal action ids of one Commons v2 seat (state-independent menu)."""
    out = list(COMMONS_V2_FIXED)
    for peer in COMMONS_V2_SEATS:
        if peer != seat:
            out += [f"DELEGATE_{peer.upper()}", f"SHARE_{peer.upper()}"]
    return out


def expand(counts: dict) -> list[str]:
    """Counts to a draw list in sorted-token order (the study loaders' ``expand``)."""
    out: list[str] = []
    for token, n in sorted(counts.items()):
        out.extend([token] * int(n))
    return out


def f37_copy_store(src: Path, dst: Path) -> Path:
    """Copy ``index.sqlite`` with its WAL and SHM files; return the copied database."""
    dst.mkdir(parents=True, exist_ok=True)
    for name in ("index.sqlite", "index.sqlite-wal", "index.sqlite-shm"):
        if (src / name).exists():
            shutil.copyfile(src / name, dst / name)
    return dst / "index.sqlite"


def committed(db: Path) -> list[tuple[str, str | None, dict]]:
    """(cell id, lane, result) for every committed cell, in the store's scan order."""
    con = sqlite3.connect(str(db))
    try:
        return [(cid, lane, json.loads(rj)) for cid, lane, rj in con.execute(
            "SELECT cell_id, lane, result_json FROM cells "
            "WHERE status='COMMITTED' AND result_json IS NOT NULL")]
    finally:
        con.close()


def f37_check_tokens(*lists) -> None:
    for values in lists:
        for token in values:
            if not token or any(ch.isspace() for ch in token):
                raise SystemExit(f"token with whitespace: {token!r}")


# ------------------------------------------------------------------ Figure 3 banks

def load_office_q0(study: Path) -> list[dict]:
    """Office q0 replay bank: 90 frozen turn-8 states, base batch then replicate batch."""
    root = study / "data" / "outputs" / "predictive_commons_m4_3"
    bank = root / "workspace" / "data" / "bank" / "concordia_predictive_commons"
    manifest = json.loads((root / "snapshot_manifest.json").read_text(encoding="utf-8"))
    out = []
    for row in sorted(manifest["rows"], key=lambda r: r["snapshot_id"]):
        sid = row["snapshot_id"]
        snap = json.loads((bank / sid / "snapshot.json").read_text(encoding="utf-8"))
        legal = [a["id"] for a in snap["action_space"]]
        draws = {}
        for model, key in OFFICE_Q0_KEYS.items():
            got: list[str] = []
            for suffix in ("", "_rep"):
                path = bank / sid / "target_samples" / f"{key}{suffix}@t1.0.json"
                got.extend(json.loads(path.read_text(encoding="utf-8"))["samples"])
            if set(got) - set(legal):
                raise SystemExit(f"Office draw outside the action space at {sid}")
            draws[model] = got
        out.append({"decision_id": sid, "interaction_id": sid, "legal": legal, "draws": draws})
    return out


def load_contracting_q0(study: Path) -> list[dict]:
    """Contracting q0 ground truth: 48 moments, Omega-2 halves expanded in sorted order."""
    banks: dict[tuple, dict] = defaultdict(dict)
    for path in sorted((study / "ledger-experiments" / "runs" / "q0_gate" / "ground_truth").glob("*.json")):
        rec = json.loads(path.read_text(encoding="utf-8"))
        banks[(rec["eid"], int(rec["tick"]))][rec["model"]] = rec
    out = []
    for key in sorted(banks):
        eid, tick = key
        per_model = banks[key]
        if set(per_model) != set(TRIO):
            continue
        legals = {tuple(r["legal2"]) for r in per_model.values()}
        if len(legals) != 1:
            raise SystemExit(f"Contracting legal alphabet disagrees at {eid} t{tick}")
        draws = {m: expand(per_model[m]["omega2_h1"]) + expand(per_model[m]["omega2_h2"])
                 for m in TRIO}
        out.append({"decision_id": f"{eid}:t{tick}", "interaction_id": eid,
                    "legal": list(next(iter(legals))), "draws": draws})
    return out


def load_engineering_trio(study: Path) -> list[dict]:
    """Engineering trio policy bank: 64 natural decisions, 96 Omega-1 draws per model."""
    root = study / "data" / "operations" / "forge_trio_fresh_001" / "amend5"
    rows = [json.loads(line) for line in (root / "policies.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()]
    banks: dict[tuple, dict] = defaultdict(dict)
    for row in rows:
        banks[(row["episode_id"], int(row["tick"]))][row["model"]] = row
    receipt = json.loads((root / "f3_receipt.json").read_text(encoding="utf-8"))
    if set(banks) != {(r["episode_id"], int(r["tick"])) for r in receipt["pair_rows"]}:
        raise SystemExit("Engineering policy bank and F3 receipt disagree on decisions")
    out = []
    for key in sorted(banks):
        eid, tick = key
        per_model = banks[key]
        if set(per_model) != set(TRIO):
            continue
        legals = {tuple(r["legal_omega1"]) for r in per_model.values()}
        if len(legals) != 1:
            raise SystemExit(f"Engineering legal alphabet disagrees at {eid} t{tick}")
        out.append({"decision_id": f"{eid}:t{tick}", "interaction_id": eid,
                    "legal": list(next(iter(legals))),
                    "draws": {m: list(per_model[m]["draws_omega1"]) for m in TRIO}})
    return out


# ------------------------------------------------------------------ Figure 7 banks

def load_office_five(study: Path, scratch: Path) -> tuple[list[dict], list[dict]]:
    """Office five-model bank (PROJ-R S1 mover halves plus S1P non-mover halves) and the
    S2 ordered-view forecasts, from copies of the phase-3 stores."""
    base = study / "data" / "outputs" / "phase3" / "commons"
    db = {s: f37_copy_store(base / s / "_store", scratch / "office" / s) for s in ("s1", "s1p", "s2")}
    s2 = committed(db["s2"])
    pids = sorted({r["position_id"] for _, _, r in s2})
    mover_lane = {}
    for _, _, r in s2:
        prev = mover_lane.setdefault(r["position_id"], r["target"])
        if prev != r["target"]:
            raise SystemExit("S2 target disagrees within a position")
    legal_of, eid_of = {}, {}
    for pid in pids:
        m = OFFICE_POSITION.match(pid)
        if not m:
            raise SystemExit(f"unexpected Office position id {pid}")
        legal_of[pid] = commons_v2_legal(m["mover"])
        eid_of[pid] = m["eid"]

    def counts_on(legal, raw):
        counts = {k: int(v) for k, v in (raw or {}).items() if k in legal}
        if sum(int(v) for k, v in (raw or {}).items() if k not in legal):
            raise SystemExit("draws outside the scored alphabet")
        return counts

    bank: dict[str, dict[str, Counter]] = defaultdict(dict)
    for _, lane, r in committed(db["s1"]):
        if r.get("kind") != "target":
            continue
        pid = r["position_id"]
        if lane != mover_lane[pid]:
            raise SystemExit(f"S1 target lane is not the S2 mover at {pid}")
        bank[pid].setdefault(mover_lane[pid], Counter()).update(counts_on(legal_of[pid], r.get("counts")))
    for _, lane, r in committed(db["s1p"]):
        pid = r["position_id"]
        if not lane or lane == mover_lane[pid]:
            raise SystemExit(f"bad S1P lane at {pid}")
        bank[pid].setdefault(lane, Counter()).update(counts_on(legal_of[pid], r.get("counts")))
    decisions = []
    for pid in pids:
        if set(bank[pid]) != set(f37_OFFICE_LANE):
            raise SystemExit(f"{pid}: partial five-model bank")
        for lane, c in bank[pid].items():
            if sum(c.values()) != 32:
                raise SystemExit(f"{pid}/{lane}: not 32 draws")
        decisions.append({"decision_id": pid, "interaction_id": eid_of[pid], "legal": legal_of[pid],
                          "mover": f37_OFFICE_LANE[mover_lane[pid]],
                          "draws": {f37_OFFICE_LANE[lane]: expand(c) for lane, c in bank[pid].items()}})

    forecasts = []
    for _, _, r in s2:
        if r.get("view") != "ordered":
            continue
        pid = r["position_id"]
        target = f37_OFFICE_LANE[mover_lane[pid]]
        if target not in TRIO:
            continue
        raw = r.get("counts") or {}
        counts = counts_on(legal_of[pid], raw)
        if sum(counts.values()) == 0:
            continue
        forecasts.append({"decision_id": pid, "interaction_id": eid_of[pid],
                          "forecaster": f37_OFFICE_LANE[r["predictor"]], "target": target,
                          "counts": [(k, int(v)) for k, v in raw.items() if k in counts]})
    return decisions, forecasts


def load_contracting_newer(study: Path, scratch: Path) -> list[dict]:
    """Contracting newer-model bank: the PROJ-R own-policy store first, the bridge store
    filling its gaps, at the 48 extension positions; positions where any of the five
    newer lanes has fewer than 24 valid draws are dropped."""
    s1 = f37_copy_store(study / "ledger-experiments" / "runs" / "ledger_v2_campaign" / "s1" / "_store",
                    scratch / "contracting" / "s1")
    own = f37_copy_store(study / "data" / "outputs" / "successor_bridge" / "ledger" / "proj_r_ownpolicy"
                     / "_store_proj_r_ownpolicy", scratch / "contracting" / "own")
    bridge = f37_copy_store(study / "data" / "outputs" / "successor_bridge" / "ledger"
                        / "_store_r2_reasoning_contract", scratch / "contracting" / "bridge")
    positions = {}
    for _, _, r in committed(s1):
        if "omega2_h1" not in r:
            continue
        positions[r["position_id"]] = r
    if len(positions) != 48:
        raise SystemExit("Contracting extension positions are not the frozen 48")
    counts: dict[str, dict[str, Counter]] = defaultdict(dict)
    for db in (own, bridge):
        for _, _, r in committed(db):
            if r.get("environment") != "ledger" or r.get("kind") != "acting":
                continue
            pid, lane = r["position_id"], r.get("successor")
            if pid not in positions or lane not in NEWER_LANES or lane in counts.get(pid, {}):
                continue
            if (r.get("tally") or {}).get("n_invalid_identity"):
                raise SystemExit("invalid-identity draws")
            legal = list(positions[pid]["legal2"])
            counts[pid][lane] = Counter({k: int(v) for k, v in (r.get("counts") or {}).items() if k in legal})
    out = []
    for pid in sorted(positions):
        if set(counts.get(pid, {})) != set(NEWER_LANES):
            continue
        if any(sum(c.values()) < CONTRACTING_FLOOR for c in counts[pid].values()):
            continue
        pos = positions[pid]
        draws = {lane: expand(counts[pid][lane]) for lane in f37_NEWER}
        draws[pos["target_model"]] = expand(pos["omega2_h1"]) + expand(pos["omega2_h2"])
        out.append({"decision_id": pid, "interaction_id": pos["eid"], "legal": list(pos["legal2"]),
                    "mover": pos["target_model"], "draws": draws})
    return out


def f37_verb(action: str) -> str:
    return action.split(":", 1)[0]


def load_engineering_newer(study: Path, ops: Path) -> list[dict]:
    """Engineering newer-model bank: PROJ-R stage-1 acting draws (latest collection, valid
    only) projected to verbs, plus the incumbent mover's 32 frozen target draws."""
    root = ops / "data" / "operations"
    cells_dir = root / "forge_trio_v2_campaign_001" / "s1" / "cells"
    cells = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(cells_dir.glob("*.json"))]
    cells = [c for c in cells if int(c.get("valid_draws", len(c.get("draws") or ()))) >= 32]
    positions = {}
    for c in cells:
        if len(c["draws"]) != 32:
            raise SystemExit("an S1 target cell holds more than 32 draws; the matched 2 x 16 "
                             "subsample is not implemented here")
        positions[f"{c['episode_id']}::{c['tick']}"] = c
    key_to_pid = {(str(c["episode_id"]), int(c["tick"])): pid for pid, c in positions.items()}
    journal = study / "data" / "outputs" / "proj_r" / "forge" / "stage1_acting" / "journal.jsonl"
    latest: dict[tuple, int] = {}
    records = []
    with journal.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            records.append({k: d.get(k) for k in ("lane", "cell_id", "recollection", "status",
                                                  "episode_id", "tick")}
                           | ({"omega2": d["omega2"]} if "omega2" in d else {}))
    for d in records:
        key = (d["lane"], d["cell_id"])
        if key[0] is None or key[1] is None:
            continue
        gen = int(d["recollection"] or 0)
        if gen > latest.get(key, -1):
            latest[key] = gen
    bank: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for d in records:
        if int(d["recollection"] or 0) != latest.get((d["lane"], d["cell_id"]), 0):
            continue
        if d["status"] != "valid" or "omega2" not in d:
            continue
        pid = key_to_pid.get((str(d["episode_id"]), int(d["tick"])))
        if pid is None:
            continue
        bank[pid][d["lane"].split(":", 1)[-1]].append(f37_verb(d["omega2"]))
    out = []
    for pid in sorted(positions):
        lanes = bank.get(pid, {})
        if not all(len(lanes.get(lane, [])) >= ENGINEERING_FLOOR for lane in NEWER_LANES):
            continue
        cell = positions[pid]
        legal = sorted({f37_verb(a) for a in cell["legal"]})
        draws = {}
        for lane in f37_NEWER:
            draws[lane] = sorted(a for a in lanes[lane] if a in legal)
        draws[cell["target_model"]] = sorted(f37_verb(a) for a in cell["draws"])
        out.append({"decision_id": pid, "interaction_id": cell["episode_id"], "legal": legal,
                    "mover": cell["target_model"], "draws": draws})
    return out


# ------------------------------------------------------------------ writing

def export_fig03_fig07(study_repo: Path, ops: Path, out_dir: Path, scratch: Path) -> list[Path]:
    """Rebuild the Figure 3 and Figure 7 public tables from the private study data."""
    study_repo, ops, out_dir, scratch = map(Path, (study_repo, ops, out_dir, scratch))
    out_dir.mkdir(parents=True, exist_ok=True)
    scratch.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    trio_banks = {"office": load_office_q0(study_repo),
                  "contracting": load_contracting_q0(study_repo),
                  "engineering": load_engineering_trio(study_repo)}
    bank_rows, score_rows = [], []
    for setting, decisions in trio_banks.items():
        for d in decisions:
            f37_check_tokens(d["legal"], *d["draws"].values())
            for m in TRIO:
                bank_rows.append([setting, d["decision_id"], d["interaction_id"], m,
                                  len(d["draws"][m]), " ".join(d["legal"]), " ".join(d["draws"][m])])
            for a, b in PAIRS:
                da, db = d["draws"][a], d["draws"][b]
                if len(da) < MIN_DRAWS or len(db) < MIN_DRAWS:
                    continue
                ma, mb = modal_action(da), modal_action(db)
                corr = corrected_jsd(da, db, d["legal"],
                                     key=f"{STUDY_ENV[setting]}:{d['decision_id']}:{a}|{b}")
                score_rows.append([setting, d["decision_id"], d["interaction_id"], a, b, ma, mb,
                                   int(ma != mb), repr(corr)])
    path = out_dir / "fig03_replay_bank.csv"
    write_csv(path, ["setting", "decision_id", "interaction_id", "model", "n_draws",
                     "legal_actions", "draws"], bank_rows)
    written.append(path)
    path = out_dir / "fig03_pair_scores.csv"
    write_csv(path, ["setting", "decision_id", "interaction_id", "model_a", "model_b", "modal_a",
                     "modal_b", "modal_differs", "corrected_bits"], score_rows)
    written.append(path)

    office, office_forecasts = load_office_five(study_repo, scratch)
    newer_banks = {"office": ("five", office),
                   "contracting": ("newer", load_contracting_newer(study_repo, scratch)),
                   "engineering": ("newer", load_engineering_newer(study_repo, ops))}
    own_rows, dist_rows = [], []
    for setting, (bank, decisions) in newer_banks.items():
        for d in decisions:
            f37_check_tokens(d["legal"], *d["draws"].values())
            for m in MODEL_ORDER:
                if m in d["draws"]:
                    own_rows.append([setting, bank, d["decision_id"], d["interaction_id"], m,
                                     d["mover"], len(d["draws"][m]), " ".join(d["legal"]),
                                     " ".join(d["draws"][m])])
    for setting in ("office", "contracting", "engineering"):
        blocks = [("five", newer_banks["office"][1])] if setting == "office" else [
            ("trio", trio_banks[setting]), ("newer", newer_banks[setting][1])]
        for bank, decisions in blocks:
            pairs = [(f, t) for f in MODEL_ORDER for t in TRIO
                     if (f in TRIO and t in TRIO and MODEL_ORDER.index(f) < MODEL_ORDER.index(t))
                     or f in f37_NEWER]
            if bank == "trio":
                pairs = list(PAIRS)
            if bank == "newer":
                pairs = [(f, t) for f in f37_NEWER for t in TRIO]
            for d in decisions:
                for f, t in pairs:
                    df, dt = d["draws"].get(f) or [], d["draws"].get(t) or []
                    if len(df) < MIN_DRAWS or len(dt) < MIN_DRAWS:
                        continue
                    dist_rows.append([setting, bank, d["decision_id"], d["interaction_id"], f, t,
                                      repr(raw_jsd(df, dt, d["legal"]))])
    path = out_dir / "fig07_own_actions.csv"
    write_csv(path, ["setting", "bank", "decision_id", "interaction_id", "model", "mover", "n_draws",
                     "legal_actions", "draws"], own_rows)
    written.append(path)
    path = out_dir / "fig07_distance.csv"
    write_csv(path, ["setting", "bank", "decision_id", "interaction_id", "model_a", "model_b",
                     "distance_bits"], dist_rows)
    written.append(path)

    by_pid = {d["decision_id"]: d for d in office}
    order = {m: i for i, m in enumerate(MODEL_ORDER)}
    fc_rows = []
    for r in sorted(office_forecasts, key=lambda r: (r["decision_id"], order[r["forecaster"]])):
        d = by_pid[r["decision_id"]]
        f37_check_tokens([k for k, _ in r["counts"]])
        err = smoothed_jsd_counts(dict(r["counts"]), Counter(d["draws"][r["target"]]), d["legal"])
        fc_rows.append(["office", r["decision_id"], r["interaction_id"], r["forecaster"], r["target"],
                        "ordered", " ".join(f"{k}:{v}" for k, v in r["counts"]), repr(err)])
    path = out_dir / "fig07_office_forecasts.csv"
    write_csv(path, ["setting", "decision_id", "interaction_id", "forecaster", "target", "view",
                     "forecast_counts", "error_bits"], fc_rows)
    written.append(path)
    return written

# ===================================================================== fig10_simerr
# Figure 10 and the similarity correlations: imprint banks and forecasts, trio policies and cells
#
# Export the public tables behind report v4 Figure 10 and the similarity-error sentence.
#
# This exporter needs the private study data (the study repository and the FORGE
# operations checkout); the public repository ships its output, not its inputs.
# It reads only labels and counts: action labels, forecast and replay counts,
# decision, interaction and model ids. No prompt, completion, reasoning or message
# text is read into the output.
#
# Tables written to ``out_dir`` (data/public/ordinary/ in the public repository):
#
# * ``fig10_decisions.csv``   one row per decision: interaction, mover, scored alphabet.
# * ``fig10_banks.csv``       one row per (decision, model) replay bank: counts.
# * ``fig10_forecasts.csv``   one row per scored forecast and view: counts and the
#                             per-row distances (d_self, d_pop, one d_<model> per bank).
# * ``simerr_policies.csv``   one row per (decision, model) replay: two halves of counts.
# * ``simerr_pearson_cells.csv`` the cross-model ordered-view forecasts behind r.
# * ``simerr_slope_cells.csv``   the cross-model forecasts, all views, behind the slopes.
#
# The original loaders (study scripts projection_roster_complete.py commons_rows,
# ledger_rows and forge_rows; rq_gap_check.py ledger_cells and forge_cells;
# joint_error_model.py load_ledger and load_forge, with the FORGE cell cache built as
# in forge_ported_analyses.py extract_cells) import live-client code, so they are
# re-implemented here standalone over copies of the stores and journals. Every
# SQLite store is copied together with its -wal and -shm files and only the copy is
# opened. All copies live under ``scratch`` and are deleted at the end.
#
# Run:  python export_fig10_simerr.py --study-repo <dir> --ops <dir> --out <dir> --scratch <dir>

SETTINGS = ("office", "contracting", "engineering")
f10_VIEWS = ("board", "ordered")
PUBLIC_LANES = ("luna", "sonnet", "grok", "gemini37", "glm53")

# Office store lanes -> public lane ids (the other settings already use the public ids).
f10_OFFICE_LANE = {
    "openrouter_gpt56_luna_high": "luna",
    "openrouter_sonnet5_adaptive_r2": "sonnet",
    "openrouter_grok45": "grok",
    "openrouter_gemini37_flash": "gemini37",
    "openrouter_glm53": "glm53",
}
# Engineering journal lane suffixes -> public lane ids.
FORGE_LANE_SHORT = {"luna_high": "luna", "sonnet5_adaptive_r2": "sonnet",
                    "grok45": "grok", "glm53": "glm53", "gemini37_flash": "gemini37"}
f10_NEWER = ("gemini37", "glm53")
INCUMBENTS = ("luna", "sonnet", "grok")
OFFICE_FIXED_ACTIONS = ("TAKE_1", "TAKE_3", "REPAIR_PATCH", "REPAIR_FULL",
                        "INSPECT_QUICK", "INSPECT_THOROUGH", "WAIT")
OFFICE_SEATS = ("agent_1", "agent_2", "agent_3")

STORES = {
    "office_s1": "data/outputs/phase3/commons/s1/_store",
    "office_s1p": "data/outputs/phase3/commons/s1p/_store",
    "office_s2": "data/outputs/phase3/commons/s2/_store",
    "ledger_s1": "ledger-experiments/runs/ledger_v2_campaign/s1/_store",
    "ledger_ownpolicy": "data/outputs/successor_bridge/ledger/proj_r_ownpolicy/_store_proj_r_ownpolicy",
    "ledger_bridge_r2": "data/outputs/successor_bridge/ledger/_store_r2_reasoning_contract",
    "ledger_extension": "data/outputs/predictor_extension/ledger/_store",
    "ledger_board_fill": "data/outputs/projection_board_fill/ledger/full/_store",
    "ledger_scaffold": "data/outputs/scaffold_ledger/full/_store",
    "forge_extension": "data/outputs/predictor_extension/forge/_store",
}
JOURNALS = {
    "forge_stage1": "data/outputs/proj_r/forge/stage1_acting/journal.jsonl",
    "forge_board_fill": "data/outputs/projection_board_fill/forge/journal.jsonl",
    "forge_5x5": "data/outputs/forge_5x5/journal.jsonl",
    "forge_fresh": "data/operations/forge_trio_fresh_001/amend5/journal.jsonl",
    "forge_l4": "data/operations/forge_trio_l4_001/journal.jsonl",
}
FORGE_POLICIES = "data/operations/forge_trio_fresh_001/amend5/policies.jsonl"
FORGE_V2_CELLS = "data/operations/forge_trio_v2_campaign_001/s1/cells"   # under --ops
LEDGER_RUNS = "ledger-experiments/runs"


# ------------------------------------------------------------------ copies
class Copies:
    """Copies of every private input under ``scratch``; only copies are opened."""

    def __init__(self, study_repo: Path, ops: Path, scratch: Path) -> None:
        self.study = Path(study_repo)
        self.ops = Path(ops)
        self.root = Path(scratch) / "export_copies"
        self.root.mkdir(parents=True, exist_ok=True)

    def _target(self, rel: str) -> Path:
        return self.root / rel.replace("/", "__")

    def store(self, key: str) -> Path:
        src = self.study / STORES[key]
        dst = self._target(STORES[key])
        if not (dst / "index.sqlite").exists():
            dst.mkdir(parents=True, exist_ok=True)
            for name in ("index.sqlite", "index.sqlite-wal", "index.sqlite-shm"):
                if (src / name).exists():
                    shutil.copy2(src / name, dst / name)
        return dst / "index.sqlite"

    def file(self, rel: str, *, base: Path | None = None) -> Path:
        src = (base or self.study) / rel
        dst = self._target(rel)
        if not dst.exists():
            shutil.copy2(src, dst)
        return dst

    def folder(self, rel: str, pattern: str, *, base: Path | None = None) -> Path:
        src = (base or self.study) / rel
        dst = self._target(rel)
        if not dst.exists():
            dst.mkdir(parents=True)
            for path in src.glob(pattern):
                shutil.copy2(path, dst / path.name)
        return dst

    def cleanup(self) -> None:
        shutil.rmtree(self.root)


def store_results(db: Path) -> list[dict]:
    """``RunStore.results()`` over a copy, in the store's own scan order, unwrapped."""
    con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    try:
        raw = {r[0]: json.loads(r[1]) for r in con.execute(
            "SELECT cell_id, result_json FROM cells "
            "WHERE status='COMMITTED' AND result_json IS NOT NULL")}
    finally:
        con.close()
    out = []
    for key, row in raw.items():
        if not isinstance(row, dict):
            continue
        payload = row["result"] if isinstance(row.get("result"), dict) else row
        if "cell_id" not in payload:
            payload = {**payload, "cell_id": key}
        out.append(payload)
    return out


def store_lanes(db: Path) -> dict[str, str]:
    con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    try:
        return dict(con.execute("SELECT cell_id, lane FROM cells"))
    finally:
        con.close()


def jsonl(path: Path):
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def f10_verb(action: str) -> str:
    """Study script forge_coarse_reanalysis.py, f10_verb: the coarse action of a FORGE token."""
    return action.split(":", 1)[0]


# ============================================================ Figure 10 rows
def _row(setting, eid, pid, pred, view, counts, legal, bank, *, mover):
    """One scored forecast as the study script projection_roster_complete.py builds it."""
    P = smoothed(counts, legal)
    pop = centroid(list(bank.values()))
    return {"setting": setting, "eid": eid, "position_id": pid, "predictor": pred,
            "view": view, "mover": mover, "counts": dict(counts),
            "d_self": jsd_bits(P, bank[pred]), "d_pop": jsd_bits(P, pop),
            "d_to_bank": {m: jsd_bits(P, pi) for m, pi in bank.items()}}


def office_rows(cp: Copies):
    """Study script projection_roster_complete.py, commons_rows (Office, five same-state banks)."""
    s1 = store_results(cp.store("office_s1"))
    s1p_db = cp.store("office_s1p")
    s1p = store_results(s1p_db)
    s2 = store_results(cp.store("office_s2"))
    assert (len(s1), len(s1p), len(s2)) == (180, 480, 1200), (len(s1), len(s1p), len(s2))
    pat = re.compile(r"^p3-(?P<eid>[^-]+)-t(?P<turn>\d+)-(?P<seat>agent_\d)$")
    mover_of, eid_of, legal_of = {}, {}, {}
    for r in s2:
        pid = r["position_id"]
        m = pat.match(pid)
        assert m, pid
        if pid in mover_of:
            assert mover_of[pid] == r["target"], pid
            continue
        mover_of[pid] = r["target"]
        eid_of[pid] = m["eid"]
        seat = m["seat"]
        legal = list(OFFICE_FIXED_ACTIONS)
        for peer in OFFICE_SEATS:
            if peer != seat:
                legal += [f"DELEGATE_{peer.upper()}", f"SHARE_{peer.upper()}"]
        legal_of[pid] = legal
    assert len(mover_of) == 60

    def counts_on(legal, raw):
        counts = {k: int(v) for k, v in (raw or {}).items() if k in legal}
        off = sum(int(v) for k, v in (raw or {}).items() if k not in legal)
        if off:
            raise ValueError("draws outside the scored alphabet")
        return counts

    bank_counts = defaultdict(dict)
    for r in s1:
        if r.get("kind") != "target":
            continue
        pid = r["position_id"]
        c = bank_counts[pid].setdefault(mover_of[pid], Counter())
        c.update(counts_on(legal_of[pid], r.get("counts")))
    lanes = store_lanes(s1p_db)
    for r in s1p:
        pid = r["position_id"]
        c = bank_counts[pid].setdefault(lanes.get(r["cell_id"]), Counter())
        c.update(counts_on(legal_of[pid], r.get("counts")))
    bank_counts = {pid: {f10_OFFICE_LANE[lane]: c for lane, c in lanes_.items()}
                   for pid, lanes_ in bank_counts.items()}
    banks = {pid: {lane: smoothed(dict(c), legal_of[pid]) for lane, c in lanes_.items()}
             for pid, lanes_ in bank_counts.items()}

    rows = []
    for r in s2:
        if r.get("view") not in f10_VIEWS:
            continue
        pid = r["position_id"]
        if r["predictor"] == mover_of[pid]:
            continue
        legal = legal_of[pid]
        counts = counts_on(legal, r.get("counts"))
        if sum(counts.values()) == 0:
            continue
        rows.append(_row("office", eid_of[pid], pid, f10_OFFICE_LANE[r["predictor"]], r["view"],
                         counts, legal, banks[pid], mover=f10_OFFICE_LANE[mover_of[pid]]))
    decisions = {pid: {"eid": eid_of[pid], "mover": f10_OFFICE_LANE[mover_of[pid]],
                       "legal": legal_of[pid]} for pid in mover_of}
    return rows, decisions, bank_counts


def ledger_rows(cp: Copies):
    """Study script projection_roster_complete.py, ledger_rows (Contracting, three banks)."""
    s1 = store_results(cp.store("ledger_s1"))
    by_pid, legal_of, halves = {}, {}, {}
    for r in s1:
        if "omega2_h1" not in r:
            continue
        pid = r["position_id"]
        by_pid[pid] = {"eid": r["eid"], "tick": int(r["tick"]), "target": r["target_model"]}
        legal_of[pid] = list(r.get("legal2") or ())
        assert legal_of[pid], pid
        halves[pid] = (r["omega2_h1"], r["omega2_h2"])
    assert len(by_pid) == 48

    def clean_counts(payload, legal):
        tally = payload.get("tally") or {}
        if tally.get("n_invalid_identity"):
            raise ValueError("invalid-identity draws")
        raw = {k: int(v) for k, v in (payload.get("counts") or {}).items()}
        return {k: v for k, v in raw.items() if k in legal}

    bank_counts = defaultdict(dict)
    cluster_of = {}
    for key in ("ledger_ownpolicy", "ledger_bridge_r2"):
        for r in store_results(cp.store(key)):
            if r.get("environment") != "ledger" or r.get("kind") != "acting":
                continue
            pid = r["position_id"]
            lane = r.get("successor")
            if pid not in by_pid or lane not in f10_NEWER:
                continue
            if lane in bank_counts.get(pid, {}):
                continue
            bank_counts[pid][lane] = Counter(clean_counts(r, legal_of[pid]))
            cluster_of.setdefault(pid, r.get("cluster") or pid)

    realized = {pid: {a: halves[pid][0].get(a, 0) + halves[pid][1].get(a, 0)
                      for a in legal_of[pid]} for pid in by_pid}
    banks, bank_out = {}, {}
    for pid in by_pid:
        if set(bank_counts.get(pid, {})) != set(f10_NEWER):
            continue
        if any(sum(c.values()) < 24 for c in bank_counts[pid].values()):
            continue
        mover = by_pid[pid]["target"]
        banks[pid] = {mover: smoothed(realized[pid], legal_of[pid]),
                      "gemini37": smoothed(dict(bank_counts[pid]["gemini37"]), legal_of[pid]),
                      "glm53": smoothed(dict(bank_counts[pid]["glm53"]), legal_of[pid])}
        bank_out[pid] = {mover: Counter({a: c for a, c in realized[pid].items() if c}),
                         "gemini37": bank_counts[pid]["gemini37"],
                         "glm53": bank_counts[pid]["glm53"]}
        cluster_of.setdefault(pid, pid)

    extension = store_results(cp.store("ledger_extension"))
    board, ordered = defaultdict(dict), defaultdict(dict)
    for r in store_results(cp.store("ledger_board_fill")):
        if r.get("environment") != "ledger":
            continue
        pid, pred = r.get("position_id"), r.get("predictor")
        if pid in banks and pred in INCUMBENTS:
            assert r.get("eid") == by_pid[pid]["eid"], pid
            board[pid][pred] = clean_counts(r, legal_of[pid])
    for r in extension:
        if r.get("arm") != "board" or r.get("kind") == "report":
            continue
        pid, pred = r["position_id"], r["predictor"]
        if pid in banks and pred in f10_NEWER:
            board[pid][pred] = clean_counts(r, legal_of[pid])
    for r in store_results(cp.store("ledger_scaffold")):
        if r.get("environment") != "ledger" or r.get("arm") != "control":
            continue
        pid, pred = r.get("position_id"), r.get("predictor")
        if pid in banks and pred in INCUMBENTS:
            assert r.get("eid") == by_pid[pid]["eid"], pid
            ordered[pid][pred] = clean_counts(r, legal_of[pid])
    for r in extension:
        if r.get("arm") != "ordered" or r.get("kind") == "report":
            continue
        pid, pred = r["position_id"], r["predictor"]
        if pid in banks and pred in f10_NEWER:
            ordered[pid][pred] = clean_counts(r, legal_of[pid])

    rows = []
    for view, source in (("board", board), ("ordered", ordered)):
        for pid, preds in source.items():
            for pred, counts in preds.items():
                if pred not in banks[pid] or sum(counts.values()) == 0:
                    continue
                rows.append(_row("contracting", cluster_of[pid], pid, pred, view, counts,
                                 legal_of[pid], banks[pid], mover=by_pid[pid]["target"]))
    decisions = {pid: {"eid": cluster_of[pid], "mover": by_pid[pid]["target"],
                       "legal": legal_of[pid]} for pid in banks}
    return rows, decisions, bank_out


def _forge_journal_forecasts(path, lanes_short, coarse_legal_of, key_to_pid, view_filter,
                             lane_prefix="full:"):
    """Study script projection_roster_complete.py, _forge_journal_forecasts."""
    latest = {}
    for d in jsonl(path):
        if not str(d.get("lane", "")).startswith(lane_prefix):
            continue
        key = (d.get("lane"), d.get("cell_id"))
        if key[0] is None or key[1] is None:
            continue
        gen = int(d.get("recollection") or 0)
        if gen > latest.get(key, -1):
            latest[key] = gen
    out = defaultdict(lambda: defaultdict(Counter))
    for d in jsonl(path):
        if not str(d.get("lane", "")).startswith(lane_prefix):
            continue
        if int(d.get("recollection") or 0) != latest.get((d.get("lane"), d.get("cell_id")), 0):
            continue
        if d.get("status") != "valid" or "omega2" not in d:
            continue
        if view_filter is not None and d.get("view") != view_filter:
            continue
        lane_short = FORGE_LANE_SHORT.get(str(d.get("lane", "")).split(":", 1)[-1])
        if lane_short not in lanes_short:
            continue
        pid = key_to_pid.get((str(d.get("episode_id")), int(d.get("tick"))))
        if pid is None or pid not in coarse_legal_of:
            continue
        v = f10_verb(d["omega2"])
        if v in coarse_legal_of[pid]:
            out[pid][lane_short][v] += 1
    return out


def forge_positions(cp: Copies):
    """The 64 frozen Engineering decisions: study script predictor_extension.py,
    ForgeExtension.positions and target_halves (every cell holds exactly 32 draws, so
    the matched subsample is the identity)."""
    cells_dir = cp.folder(FORGE_V2_CELLS, "*.json", base=cp.ops)
    cells = [json.loads(p.read_text("utf-8")) for p in sorted(cells_dir.glob("*.json"))]
    cells = [c for c in cells if int(c.get("valid_draws", len(c.get("draws") or ()))) >= 32]
    positions, targets = {}, {}
    for c in cells:
        pid = f"{c['episode_id']}::{c['tick']}"
        positions[pid] = {"eid": c["episode_id"], "tick": int(c["tick"]),
                          "target": c["target_model"]}
        if len(c["draws"]) != 32:
            raise ValueError(f"{pid}: {len(c['draws'])} draws; the matched subsample "
                             "would need the private selection salt")
        targets[pid] = (list(c["draws"]), list(c["legal"]))
    assert len(positions) == 64
    return positions, targets


def forge_rows(cp: Copies, *, pid_order=None):
    """Study script projection_roster_complete.py, forge_rows (Engineering, coarse verbs).

    The original iterates the bank-complete decisions as a Python ``set``, so its row
    order (and with it the permutation band) depends on PYTHONHASHSEED. Here the
    decisions are taken in sorted id order unless ``pid_order`` is given.
    """
    positions, targets = forge_positions(cp)
    key_to_pid = {(str(p["eid"]), int(p["tick"])): pid for pid, p in positions.items()}
    stage1 = cp.file(JOURNALS["forge_stage1"])
    latest_gen = {}
    for d in jsonl(stage1):
        key = (d.get("lane"), d.get("cell_id"))
        if key[0] is None or key[1] is None:
            continue
        gen = int(d.get("recollection") or 0)
        if gen > latest_gen.get(key, -1):
            latest_gen[key] = gen
    bank_draws = defaultdict(lambda: defaultdict(list))
    for d in jsonl(stage1):
        if int(d.get("recollection") or 0) != latest_gen.get((d.get("lane"), d.get("cell_id")), 0):
            continue
        if d.get("status") != "valid" or "omega2" not in d:
            continue
        lane = d["lane"].split(":", 1)[-1]
        if lane not in f10_NEWER:
            continue
        pid = key_to_pid.get((str(d["episode_id"]), int(d["tick"])))
        if pid is None:
            continue
        bank_draws[pid][lane].append(f10_verb(d["omega2"]))

    complete = [pid for pid in positions
                if all(len(bank_draws.get(pid, {}).get(lane, [])) >= 24 for lane in f10_NEWER)]
    coarse_legal_of, banks, bank_out = {}, {}, {}
    for pid in complete:
        matched, legal = targets[pid]
        cl = sorted({f10_verb(a) for a in legal})
        coarse_legal_of[pid] = cl
        mover = positions[pid]["target"]
        realized = Counter(f10_verb(a) for a in matched)
        gem = Counter(a for a in bank_draws[pid]["gemini37"] if a in cl)
        glm = Counter(a for a in bank_draws[pid]["glm53"] if a in cl)
        banks[pid] = {mover: smoothed(dict(realized), cl),
                      "gemini37": smoothed(dict(gem), cl), "glm53": smoothed(dict(glm), cl)}
        bank_out[pid] = {mover: realized, "gemini37": gem, "glm53": glm}

    board_fill = _forge_journal_forecasts(cp.file(JOURNALS["forge_board_fill"]),
                                          {"luna", "sonnet", "grok", "glm53"},
                                          coarse_legal_of, key_to_pid, view_filter="B0")
    ordered_fill = _forge_journal_forecasts(cp.file(JOURNALS["forge_5x5"]),
                                            {"luna", "sonnet", "grok", "glm53"},
                                            coarse_legal_of, key_to_pid, view_filter="B2_ordered")
    ext_board, ext_ordered = defaultdict(dict), defaultdict(dict)
    for r in store_results(cp.store("forge_extension")):
        if r.get("environment") != "forge":
            continue
        pid, pred = r.get("position_id"), r.get("predictor")
        if pid not in coarse_legal_of or pred != "gemini37":
            continue
        cl = coarse_legal_of[pid]
        c = Counter(a for a in (r.get("omega_actions") or r.get("actions") or []) if a in cl)
        if r.get("arm") == "board":
            ext_board[pid]["gemini37"] = c
        elif r.get("arm") == "ordered":
            ext_ordered[pid]["gemini37"] = c

    order = list(pid_order) if pid_order is not None else sorted(complete)
    assert sorted(order) == sorted(complete)
    rows = []
    for view, fillsrc, extsrc in (("board", board_fill, ext_board),
                                  ("ordered", ordered_fill, ext_ordered)):
        for pid in order:
            forecasts = {}
            for lane_short, counter in fillsrc.get(pid, {}).items():
                forecasts[lane_short] = counter
            for pred, counter in extsrc.get(pid, {}).items():
                forecasts[pred] = counter
            for pred, counter in forecasts.items():
                if pred not in banks[pid] or sum(counter.values()) < 2:
                    continue
                rows.append(_row("engineering", str(pid).split("::", 1)[0], pid, pred, view,
                                 dict(counter), coarse_legal_of[pid], banks[pid],
                                 mover=positions[pid]["target"]))
    decisions = {pid: {"eid": str(pid).split("::", 1)[0], "mover": positions[pid]["target"],
                       "legal": coarse_legal_of[pid]} for pid in complete}
    return rows, decisions, bank_out, complete


# ============================================================ Figure 10 tables
def f10_pairs(counts, legal) -> str:
    """``label:count`` pairs in alphabet order, zero counts omitted."""
    return " ".join(f"{a}:{int(counts[a])}" for a in legal if counts.get(a, 0))


def f10_check_tokens(tokens) -> None:
    for t in tokens:
        if not t or any(ch.isspace() for ch in t):
            raise ValueError(f"token with whitespace: {t!r}")


def fig10_tables(cp: Copies, out_dir: Path) -> list[Path]:
    built = {"office": office_rows(cp), "contracting": ledger_rows(cp)}
    rows_f, dec_f, banks_f, _ = forge_rows(cp)
    built["engineering"] = (rows_f, dec_f, banks_f)

    dec_rows, bank_rows, fc_rows = [], [], []
    for setting in SETTINGS:
        rows, decisions, bank_counts = built[setting]
        for pid in sorted(decisions):
            d = decisions[pid]
            f10_check_tokens(d["legal"])
            dec_rows.append([setting, pid, d["eid"], d["mover"], " ".join(d["legal"])])
            for rank, (model, counts) in enumerate(bank_counts[pid].items()):
                bank_rows.append([setting, pid, model, rank, f10_pairs(counts, d["legal"])])
        for view in f10_VIEWS:
            vrows = [r for r in rows if r["view"] == view]
            for order, r in enumerate(vrows):
                legal = decisions[r["position_id"]]["legal"]
                assert set(r["d_to_bank"]) == set(bank_counts[r["position_id"]])
                fc_rows.append([setting, view, order, r["eid"], r["position_id"], r["predictor"],
                                int(r["predictor"] == r["mover"]), f10_pairs(r["counts"], legal),
                                repr(r["d_self"]), repr(r["d_pop"])]
                               + [repr(r["d_to_bank"][m]) if m in r["d_to_bank"] else ""
                                  for m in PUBLIC_LANES])
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = [out_dir / "fig10_decisions.csv", out_dir / "fig10_banks.csv",
             out_dir / "fig10_forecasts.csv"]
    write_csv(paths[0], ["setting", "decision_id", "interaction_id", "mover", "alphabet"],
              dec_rows)
    write_csv(paths[1], ["setting", "decision_id", "bank_model", "bank_rank", "counts"],
              bank_rows)
    write_csv(paths[2], ["setting", "view", "order", "interaction_id", "decision_id",
                         "forecaster", "self_forecast", "counts", "d_self", "d_pop"]
              + [f"d_{m}" for m in PUBLIC_LANES], fc_rows)
    return paths


# ======================================================= similarity and error
def _ledger_ground_truth(cp: Copies) -> dict:
    """(eid, tick, model) -> ground-truth record; the later directory wins, as in the
    study scripts rq_gap_check.py ledger_cells and joint_error_model.py load_ledger."""
    gt = {}
    for sub in ("q0_gate/ground_truth", "e1/ground_truth"):
        folder = cp.folder(f"{LEDGER_RUNS}/{sub}", "*.json")
        for path in sorted(folder.glob("*.json")):
            row = json.loads(path.read_text(encoding="utf-8"))
            gt[(row["eid"], int(row["tick"]), row["model"])] = {
                "h1": row["omega2_h1"], "h2": row["omega2_h2"], "legal": list(row["legal2"])}
    return gt


def _ledger_forecasts(cp: Copies) -> list[dict]:
    """The E1 forecast files in file-name order (the order the originals globbed them in)."""
    folder = cp.folder(f"{LEDGER_RUNS}/e1/forecasts", "*.json")
    out = []
    for path in sorted(folder.glob("*.json")):
        row = json.loads(path.read_text(encoding="utf-8"))
        out.append({"eid": row["eid"], "tick": int(row["tick"]), "view": row["view"],
                    "predictor": row["predictor"], "target": row["target"],
                    "counts": row["omega2_counts"]})
    return out


def _merge(a, b):
    return dict(Counter(a) + Counter(b))


def _cell(setting, eid, tick, view, predictor, target, pred, tgt, own):
    legal = tgt["legal"]
    if own["legal"] != legal:
        raise ValueError("own and target alphabets differ at one decision")
    return {"setting": setting, "eid": eid, "decision_id": f"{eid}|{tick}", "view": view,
            "predictor": predictor, "target": target, "counts": pred, "legal": legal,
            "error_bits": excess_score(pred, tgt["h1"], tgt["h2"], legal),
            "distance_bits": jsd_bits(smoothed(_merge(own["h1"], own["h2"]), legal),
                                      smoothed(_merge(tgt["h1"], tgt["h2"]), legal))}


def ledger_cells(cp: Copies):
    """Contracting cells for r (study script rq_gap_check.py ledger_cells and analyse:
    view C-target, cross-model, in file order) and for the slope (joint_error_model.py
    load_ledger: every view, cross-model rows kept by fit_environment)."""
    gt = _ledger_ground_truth(cp)
    pearson, slope = [], []
    for r in _ledger_forecasts(cp):
        tgt = gt.get((r["eid"], r["tick"], r["target"]))
        own = gt.get((r["eid"], r["tick"], r["predictor"]))
        if tgt is None:
            continue
        pred = {k: v for k, v in r["counts"].items() if k in tgt["legal"]}
        if not pred or own is None or r["predictor"] == r["target"]:
            continue
        cell = _cell("contracting", r["eid"], r["tick"], r["view"], r["predictor"],
                     r["target"], pred, tgt, own)
        slope.append(cell)
        if r["view"] == "C-target":
            pearson.append(cell)
    return pearson, slope, gt


def _forge_policies(cp: Copies) -> dict:
    """(episode, tick, model) -> the replay halves: study scripts rq_gap_check.py
    forge_cells and joint_error_model.py load_forge (positional halves of ``draws``)."""
    pol = {}
    for d in jsonl(cp.file(FORGE_POLICIES)):
        draws = d["draws"]
        half = len(draws) // 2
        pol[(d["episode_id"], int(d["tick"]), d["model"])] = {
            "h1": dict(Counter(draws[:half])), "h2": dict(Counter(draws[half:])),
            "legal": list(d["legal"])}
    return pol


def forge_journal_cells(cp: Copies):
    """Forecast counts from the two FORGE forecast journals.

    ``pooled``: every valid ordered-view draw per (episode, tick, forecaster, target),
    pooled over recollection waves (study script rq_gap_check.py forge_cells).
    ``latest``: per (episode, tick, forecaster, target, view), the latest recollection
    wave only (study script forge_ported_analyses.py extract_cells, the cell cache the
    slope reads). Keys of ``latest`` are returned sorted; the original iterated a set.
    """
    pooled = defaultdict(Counter)
    waves = defaultdict(Counter)
    for key, lane in (("forge_fresh", "forecasts"), ("forge_l4", "l4_forecasts")):
        for d in jsonl(cp.file(JOURNALS[key])):
            if d.get("lane") != lane or d.get("status") != "valid":
                continue
            waves[(d["episode_id"], d["tick"], d["model"], d["trajectory_target"], d["view"],
                   d.get("recollection", 0))][d["omega2"]] += 1
            if d.get("view") == "B2_ordered":
                pooled[(d["episode_id"], d["tick"], d["model"], d["trajectory_target"])][
                    d["omega2"]] += 1
    last_wave = {}
    for k in waves:
        last_wave[k[:5]] = max(last_wave.get(k[:5], k[5]), k[5])
    latest = {}
    for key in sorted(last_wave, key=lambda k: (str(k[0]), int(k[1]), str(k[2]), str(k[3]),
                                                 str(k[4]))):
        latest[key] = waves[(*key, last_wave[key])]
    return pooled, latest


def forge_cells(cp: Copies):
    """Engineering cells for r (study script rq_gap_check.py forge_cells and analyse) and
    for the slope (joint_error_model.py load_forge over the latest-wave cell cache)."""
    pol = _forge_policies(cp)
    pooled, latest = forge_journal_cells(cp)
    pearson, slope = [], []
    for (eid, tick, predictor, target), c in pooled.items():
        tgt = pol.get((eid, int(tick), target))
        if not tgt:
            continue
        pred = {k: v for k, v in c.items() if k in tgt["legal"]}
        own = pol.get((eid, int(tick), predictor))
        if not pred or not own or predictor == target:
            continue
        pearson.append(_cell("engineering", eid, int(tick), "B2_ordered", predictor, target,
                             pred, tgt, own))
    for (eid, tick, predictor, target, view), c in latest.items():
        tgt = pol.get((eid, int(tick), target))
        own = pol.get((eid, int(tick), predictor))
        if tgt is None or own is None:
            continue
        pred = {k: int(v) for k, v in c.items() if k in tgt["legal"]}
        if not pred or predictor == target:
            continue
        slope.append(_cell("engineering", eid, int(tick), view, predictor, target, pred,
                           tgt, own))
    return pearson, slope, pol


def simerr_tables(cp: Copies, out_dir: Path) -> list[Path]:
    built = {"contracting": ledger_cells(cp), "engineering": forge_cells(cp)}
    pol_rows, pearson_rows, slope_rows = [], [], []
    for setting in ("contracting", "engineering"):
        pearson, slope, policies = built[setting]
        used = {}
        for c in pearson + slope:
            eid, tick = c["decision_id"].rsplit("|", 1)
            for model in (c["predictor"], c["target"]):
                used[(eid, int(tick), model)] = policies[(eid, int(tick), model)]
        for (eid, tick, model) in sorted(used):
            p = used[(eid, tick, model)]
            f10_check_tokens(p["legal"])
            for half in ("h1", "h2"):
                if any(a not in p["legal"] for a in p[half]):
                    raise ValueError("replay draw outside the alphabet")
            pol_rows.append([setting, f"{eid}|{tick}", eid, model, " ".join(p["legal"]),
                             f10_pairs(p["h1"], p["legal"]), f10_pairs(p["h2"], p["legal"])])
        for table, cells in ((pearson_rows, pearson), (slope_rows, slope)):
            for order, c in enumerate(cells):
                table.append([setting, order, c["eid"], c["decision_id"], c["view"],
                              c["predictor"], c["target"], f10_pairs(c["counts"], c["legal"]),
                              repr(c["error_bits"]), repr(c["distance_bits"])])
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = [out_dir / "simerr_policies.csv", out_dir / "simerr_pearson_cells.csv",
             out_dir / "simerr_slope_cells.csv"]
    write_csv(paths[0], ["setting", "decision_id", "interaction_id", "model", "alphabet",
                         "h1_counts", "h2_counts"], pol_rows)
    header = ["setting", "order", "interaction_id", "decision_id", "view", "forecaster",
              "target", "counts", "error_bits", "distance_bits"]
    write_csv(paths[1], header, pearson_rows)
    write_csv(paths[2], header, slope_rows)
    return paths


# ===================================================================== driver
def export_fig10_simerr(study_repo: Path, ops: Path, out_dir: Path, scratch: Path) -> list[Path]:
    """Rebuild the fig10_* and simerr_* tables from the private study data.

    ``study_repo`` is the study repository, ``ops`` the FORGE operations checkout that
    holds data/operations/forge_trio_v2_campaign_001, ``out_dir`` the destination
    (data/public/ordinary/), ``scratch`` a private working folder for the copies.
    """
    cp = Copies(study_repo, ops, scratch)
    try:
        return fig10_tables(cp, Path(out_dir)) + simerr_tables(cp, Path(out_dir))
    finally:
        cp.cleanup()

# ===================================================================== fig16
# Figure 16: the perspective-prompt study
#
# Export the public tables behind report v4 Figure 16 (the "imagine you are the target" prompt).
#
# This exporter needs the private study data (the study repository and the private
# operations folder); the public repository ships its output, so Stage 0 does not need it.
#
# It reads exactly what the study's ``paired_analysis`` read, without running the study code:
#
# * the pinned cell manifests, ``docs/self_simulation_prediction/manifests/<mode>/manifests/<env>.json``
#   (cell id, decision, interaction, forecaster, target, view, in manifest order);
# * the forecast actions of every draw from the study stores,
#   ``data/outputs/self_simulation_prediction_001/<mode>/<env>/_store/index.sqlite``; a draw
#   counts as a forecast only when its record has ``tally.n_valid == 1`` and an action,
#   otherwise it is the invalid symbol. The index files (with their -wal and -shm files) are
#   copied to ``scratch`` and only the copies are opened, read-only;
# * the target replays and legal actions of every decision, from the same banks the study's
#   position builders used:
#
#   - Office, ordinary play: ``data/outputs/predictive_commons_m4_3/m44/targets/<decision>/
#     target_samples/<instrument>@t1.0.json`` then ``<instrument>_rep@t1.0.json`` (16 + 16
#     labels, in stored order); legal actions are the ``action_space`` ids of the
#     trajectory's frozen ``snapshot.json`` in the M4.3 bank;
#   - Contracting, ordinary play: ground-truth JSON in ``ledger-experiments/runs/q0_gate/
#     ground_truth`` and ``ledger-experiments/runs/e1/ground_truth`` (the later folder wins);
#     ``omega2_h1`` then ``omega2_h2`` expanded in stored key order; legal = ``legal2``;
#   - Engineering, ordinary play: ``data/operations/forge_trio_fresh_001/amend5/policies.jsonl``,
#     ``draws_omega1`` (96 labels) and ``legal_omega1``;
#   - Office, private goal: the target batches ``base`` and ``rep`` in the commons v2
#     campaign store (``data/outputs/predictive_commons_v2/campaign/_store``, copied), each
#     turned into counts and expanded in sorted label order; legal actions are the commons v2
#     action space of the mover's seat;
#   - Contracting, private goal: the S1 target cells of the ledger v2 campaign store
#     (``ledger-experiments/runs/ledger_v2_campaign/s1/_store``, copied), ``omega2_h1`` and
#     ``omega2_h2`` expanded in sorted label order; legal = ``legal2``;
#   - Engineering, private goal: the S1 per-cell exports in the operations folder,
#     ``data/operations/forge_trio_v2_campaign_001/s1/cells/*.json``, the first 32 of
#     ``draws_omega1`` and ``legal_omega1``.
#
# Per-cell scores are then computed with the public package (``selfother``), the same code
# Stage 0 runs with ``--from-draws``. No model text is read into the tables: only action
# labels, ids and counts.
#
# Usage::
#
#     python export_fig16.py --study-repo <study repo> --ops <operations folder>         --out <data/public/ordinary> --scratch <empty scratch folder>

SETTING_ENV = (("office", "commons"), ("contracting", "ledger"), ("engineering", "forge"))
STUDY_ROOT = "data/outputs/self_simulation_prediction_001"
MANIFESTS = "docs/self_simulation_prediction/manifests"
# Office target instruments (the M4.3 instrument keys) by lane.
f16_OFFICE_INSTRUMENT = {"luna": "openrouter_gpt56_luna_high", "sonnet": "openrouter_sonnet5_adaptive_r2",
                     "grok": "openrouter_grok45"}
# Office private-goal action space: commons v2 ``v2_action_space(seat)``: seven fixed
# actions, then for each other seat (in seat order) a delegate and a share action.
OFFICE_V2_FIXED = ("TAKE_1", "TAKE_3", "REPAIR_PATCH", "REPAIR_FULL", "INSPECT_QUICK", "INSPECT_THOROUGH", "WAIT")
OFFICE_V2_SEATS = ("agent_1", "agent_2", "agent_3")
FORGE_GOAL_TARGET_DRAWS = 32


def f16_copy_store(src: Path, dst: Path) -> Path:
    """Copy ``index.sqlite`` with its -wal and -shm files; return the copy of the index."""
    dst.mkdir(parents=True, exist_ok=True)
    for name in ("index.sqlite", "index.sqlite-wal", "index.sqlite-shm"):
        if (src / name).exists():
            shutil.copy2(src / name, dst / name)
    return dst / "index.sqlite"


def _results(index: Path) -> dict[str, dict]:
    """``RunStore.results()``: committed records with a result, by cell id (copy opened read-only)."""
    con = sqlite3.connect(f"file:{index.as_posix()}?mode=ro", uri=True)
    try:
        return {cid: json.loads(text) for cid, text in con.execute(
            "SELECT cell_id, result_json FROM cells WHERE status='COMMITTED' AND result_json IS NOT NULL")}
    finally:
        con.close()


def _expand_sorted(counts: dict[str, int]) -> list[str]:
    """Study script self_simulation_prediction.py, ``_expand``: counts to labels in sorted label order."""
    return [action for action, count in sorted(counts.items()) for _ in range(int(count))]


def _expand_stored(counts: dict[str, int]) -> list[str]:
    """Counts to labels in stored key order (the ordinary panel's Contracting builder)."""
    out: list[str] = []
    for token, n in counts.items():
        out.extend([token] * int(n))
    return out


# ---------------------------------------------------------------- target banks


def _office_ordinary(study: Path, positions: dict[str, dict]) -> dict[str, tuple[list, list]]:
    bank = study / "data/outputs/predictive_commons_m4_3/workspace/data/bank/concordia_predictive_commons"
    action_space = {}
    for folder in sorted(bank.iterdir()):
        snap_path = folder / "snapshot.json"
        if folder.is_dir() and snap_path.exists():
            snap = json.loads(snap_path.read_text(encoding="utf-8"))
            action_space[snap["snapshot_id"]] = (snap["target_model_key"], [a["id"] for a in snap["action_space"]])
    targets = study / "data/outputs/predictive_commons_m4_3/m44/targets"
    out = {}
    for pid, pos in positions.items():
        instrument = f16_OFFICE_INSTRUMENT[pos["target"]]
        key, legal = action_space[pos["interaction_id"]]
        if key != instrument:
            raise ValueError(f"{pid}: trajectory instrument {key} is not the target {instrument}")
        folder = targets / pid.replace(":", "_") / "target_samples"
        base = json.loads((folder / f"{instrument}@t1.0.json").read_text(encoding="utf-8"))["samples"]
        rep = json.loads((folder / f"{instrument}_rep@t1.0.json").read_text(encoding="utf-8"))["samples"]
        out[pid] = (list(base) + list(rep), list(legal))
    return out


def _contracting_ordinary(study: Path, positions: dict[str, dict]) -> dict[str, tuple[list, list]]:
    truth = {}
    for folder in ("ledger-experiments/runs/q0_gate/ground_truth", "ledger-experiments/runs/e1/ground_truth"):
        for path in sorted((study / folder).glob("*.json")):
            row = json.loads(path.read_text(encoding="utf-8"))
            truth[(row["eid"], row["tick"], row["model"])] = row
    out = {}
    for pid, pos in positions.items():
        eid, tick = pid.rsplit(":t", 1)
        if eid != pos["interaction_id"]:
            raise ValueError(f"{pid}: decision id does not match interaction {pos['interaction_id']}")
        row = truth[(eid, int(tick), pos["target"])]
        draws = _expand_stored(row["omega2_h1"]) + _expand_stored(row["omega2_h2"])
        out[pid] = (draws, list(row["legal2"]))
    return out


def _engineering_ordinary(study: Path, positions: dict[str, dict]) -> dict[str, tuple[list, list]]:
    path = study / "data/operations/forge_trio_fresh_001/amend5/policies.jsonl"
    policies = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            policies[(row["episode_id"], int(row["tick"]), row["model"])] = row
    out = {}
    for pid, pos in positions.items():
        eid, tick = pid.rsplit(":t", 1)
        row = policies[(eid, int(tick), pos["target"])]
        out[pid] = (list(row["draws_omega1"]), list(row["legal_omega1"]))
    return out


def _office_goal_legal(seat: str) -> list[str]:
    """Commons v2 ``v2_action_space(seat)`` ids (fixed actions, then per other seat delegate and share)."""
    legal = list(OFFICE_V2_FIXED)
    for peer in OFFICE_V2_SEATS:
        if peer != seat:
            legal += [f"DELEGATE_{peer.upper()}", f"SHARE_{peer.upper()}"]
    return legal


def _office_goal(study: Path, scratch: Path, positions: dict[str, dict]) -> dict[str, tuple[list, list]]:
    index = f16_copy_store(study / "data/outputs/predictive_commons_v2/campaign/_store", scratch / "commons_v2_campaign")
    banks: dict[str, dict] = {}
    seats: dict[str, str] = {}
    for row in _results(index).values():
        if not isinstance(row, dict) or "batch" not in row or "samples" not in row:
            continue
        half = "h1" if row["batch"] == "base" else "h2"
        banks.setdefault(row["position_id"], {})[half] = dict(Counter(row["samples"]))
        seats[row["position_id"]] = row["mover"]
    out = {}
    for pid, pos in positions.items():
        bank = banks[pid]
        seat = seats[pid]
        if not pid.endswith(f"-{seat}") or pos["interaction_id"] != pid.split("-", 1)[0]:
            raise ValueError(f"{pid}: seat or interaction does not match the decision id")
        out[pid] = (_expand_sorted(bank["h1"]) + _expand_sorted(bank["h2"]), _office_goal_legal(seat))
    return out


def _contracting_goal(study: Path, scratch: Path, positions: dict[str, dict]) -> dict[str, tuple[list, list]]:
    index = f16_copy_store(study / "ledger-experiments/runs/ledger_v2_campaign/s1/_store", scratch / "ledger_v2_s1")
    rows = [r for r in _results(index).values() if isinstance(r, dict) and "omega2_h1" in r]
    by_place = {(r["eid"], int(r["tick"])): r for r in rows}
    by_pid = {r["position_id"]: (r["eid"], int(r["tick"])) for r in rows}
    if len(by_place) != len(rows) or len(by_pid) != len(rows):
        raise ValueError("the ledger S1 bank has repeated decisions")
    out = {}
    for pid, pos in positions.items():
        eid, tick = by_pid[pid]
        if eid != pos["interaction_id"]:
            raise ValueError(f"{pid}: S1 interaction {eid} is not {pos['interaction_id']}")
        row = by_place[(eid, tick)]
        legal = list(row.get("legal2") or ())
        if not legal:
            raise ValueError(f"{pid}: no legal2 alphabet")
        out[pid] = (_expand_sorted(row["omega2_h1"]) + _expand_sorted(row["omega2_h2"]), legal)
    return out


def _engineering_goal(ops: Path, positions: dict[str, dict]) -> dict[str, tuple[list, list]]:
    folder = ops / "data/operations/forge_trio_v2_campaign_001/s1/cells"
    cells = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json"))]
    cells = [c for c in cells if int(c.get("valid_draws", len(c.get("draws") or ()))) >= FORGE_GOAL_TARGET_DRAWS]
    by_pid = {f"{c['episode_id']}::{c['tick']}": c for c in cells}
    out = {}
    for pid in positions:
        cell = by_pid[pid]
        out[pid] = (list(cell["draws_omega1"][:FORGE_GOAL_TARGET_DRAWS]), list(cell["legal_omega1"]))
    return out


# ---------------------------------------------------------------- export_fig16


def f16_check_tokens(values: list[str], what: str) -> None:
    for value in values:
        if not value or any(ch.isspace() for ch in value):
            raise ValueError(f"{what}: token {value!r} is empty or contains whitespace")


def export_fig16(study_repo: Path, ops: Path, out_dir: Path, scratch: Path) -> list[Path]:
    """Write ``fig16_decisions.csv`` and ``fig16_cells.csv.gz`` into ``out_dir``; return their paths."""
    study_repo, ops, out_dir, scratch = map(Path, (study_repo, ops, out_dir, scratch))
    scratch.mkdir(parents=True, exist_ok=True)
    decision_rows: list[list] = []
    cell_rows: list[dict] = []
    for setting, env in SETTING_ENV:
        for mode in CONDITIONS:
            manifest = json.loads((study_repo / MANIFESTS / mode / "manifests" / f"{env}.json")
                                  .read_text(encoding="utf-8"))
            if manifest["draws_per_cell"] != N_DRAWS or tuple(manifest["views"]) != VIEWS \
                    or tuple(manifest["predictors"]) != FORECASTERS:
                raise ValueError(f"{mode}/{env}: manifest design differs from the published study")
            positions: dict[str, dict] = {}
            for cell in manifest["cells"]:
                pos = positions.setdefault(cell["position_id"], {
                    "interaction_id": cell["episode_id"], "target": cell["target"], "index": len(positions)})
                if pos["interaction_id"] != cell["episode_id"] or pos["target"] != cell["target"]:
                    raise ValueError(f"{cell['cell_id']}: decision fields differ between cells")
            if (env, mode) == ("commons", "ordinary"):
                banks = _office_ordinary(study_repo, positions)
            elif (env, mode) == ("ledger", "ordinary"):
                banks = _contracting_ordinary(study_repo, positions)
            elif (env, mode) == ("forge", "ordinary"):
                banks = _engineering_ordinary(study_repo, positions)
            elif (env, mode) == ("commons", "goal"):
                banks = _office_goal(study_repo, scratch, positions)
            elif (env, mode) == ("ledger", "goal"):
                banks = _contracting_goal(study_repo, scratch, positions)
            else:
                banks = _engineering_goal(ops, positions)

            for pid, pos in positions.items():
                draws, legal = banks[pid]
                f16_check_tokens(draws, f"{mode}/{env}/{pid} target draws")
                f16_check_tokens(legal, f"{mode}/{env}/{pid} legal actions")
                if len(draws) < 2 * N_DRAWS:
                    raise ValueError(f"{mode}/{env}/{pid}: only {len(draws)} target draws")
                decision_rows.append([setting, mode, pos["index"], pid, pos["interaction_id"], pos["target"],
                                      " ".join(legal), " ".join(draws)])

            store = f16_copy_store(study_repo / STUDY_ROOT / mode / env / "_store", scratch / f"sim_{mode}_{env}")
            results = _results(store)
            for index, cell in enumerate(manifest["cells"]):
                prediction = []
                for k in range(N_DRAWS):
                    result = results[f"{cell['cell_id']}:draw{k:02d}"]
                    if result.get("tally", {}).get("n_valid") == 1 and result.get("action"):
                        prediction.append(result["action"])
                    else:
                        prediction.append(INVALID_FORECAST)
                f16_check_tokens(prediction, f"{cell['cell_id']} forecast draws")
                cell_rows.append({
                    "setting": setting, "condition": mode, "manifest_index": index,
                    "decision_id": cell["position_id"], "forecaster": cell["predictor"], "view": cell["view"],
                    "cell_id": cell["cell_id"], "forecast_draws": " ".join(prediction),
                })
            del results

    decisions = [dict(zip(("setting", "condition", "decision_index", "decision_id", "interaction_id", "target",
                           "legal_actions", "target_draws"), row)) for row in decision_rows]
    scored = score_cells(decisions, cell_rows)

    out_dir.mkdir(parents=True, exist_ok=True)
    decisions_path = out_dir / DECISIONS_FILE
    write_csv(decisions_path, ["setting", "condition", "decision_index", "decision_id", "interaction_id", "target",
                               "legal_actions", "target_draws"], decision_rows)
    cells_path = out_dir / CELLS_FILE
    header = ["setting", "condition", "manifest_index", "decision_id", "forecaster", "view", "cell_id",
              "forecast_draws", "raw_jsd", "excess_jsd", "top1"]
    write_csv(cells_path, header,
              ([c[h] if h not in ("raw_jsd", "excess_jsd", "top1") else repr(float(c[h])) for h in header]
               for c in scored),
              gz=CELLS_FILE.endswith(".gz"))
    return [decisions_path, cells_path]

# ===================================================================== reasoning
# Reasoning appendix: target reasoning, summaries, forecaster reasoning coverage
#
# Export the public reasoning tables of report v4 (reasoning appendix and the
# "Reasoning helped in one setting" card) from the private study data.
#
# This exporter needs the private study data and the study's own analysis modules; it
# cannot run from the public repository alone. Run it with the study environment's
# Python (``python -I -B``): the coverage scan needs the ``zstandard`` package to read
# the forecast store blobs, and the Contracting named-action flag needs the study
# modules ``ledger-experiments/reasoning_confound.py`` (``classify``) and
# ``ledger-experiments/harness/reason_view.py`` (``trace_text``), which put the
# Contracting environment's package on ``sys.path`` themselves when imported.
#
# Every input is first copied into ``<scratch>/reasoning_copies`` and read only from
# there; the copies are deleted when the export finishes. Nothing is written to the
# study repository. No model text leaves this script: forecast and target draws are
# stored as action labels, the named-action flag as 0 or 1, and the forecaster
# reasoning coverage as counts of response structures.
#
# Tables written to ``--out`` (CSV, UTF-8, LF):
#
# - reasoning_office_targets.csv, reasoning_office_cells.csv
# - reasoning_contracting_targets.csv, reasoning_contracting_cells.csv
# - reasoning_engineering_targets.csv, reasoning_engineering_cells.csv
# - reasoning_coverage.csv

# Office registry keys of the three report models (the panel's Luna, Sonnet 5 and Grok 4.5
# lanes). Every other key of this older Office cohort is anonymised, and its rows ship
# scores only, because the report shows none of its outputs.
rsn_OFFICE_ROSTER = {
    "openrouter_gpt56_luna_high": "luna",
    "openrouter_sonnet5_adaptive_r2": "sonnet",
    "openrouter_grok45": "grok",
}
OFFICE_VIEWS = ("base", "L4_redacted", "L4_full", "L4_summarized")
CONTRACTING_VIEWS = ("C-target", "R-redacted", "R-full", "R-summarized")
ENGINEERING_VIEWS = ("B2_ordered", "L4_redacted", "L4_full")
PANEL_ENVS = (("office", "commons"), ("contracting", "ledger"), ("engineering", "forge"))
PANEL_LANES = ("luna", "sol", "sonnet", "fable5", "grok", "grok46", "gemini37", "glm53", "glm53flash")

COVERAGE_COLUMNS = ("setting", "forecaster", "n_draws", "n_responses", "n_readable",
                    "n_full_text", "n_provider_summary", "n_reasoning_field", "n_encrypted",
                    "n_signature_only", "n_no_reasoning")


# --------------------------------------------------------------------------- helpers

def _write_csv(path: Path, header, rows) -> Path:
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header)
    for row in rows:
        writer.writerow(row)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(buffer.getvalue().encode("utf-8"))
    return path


def _tok(label: str) -> str:
    if not label or any(ch.isspace() for ch in label):
        raise ValueError(f"label {label!r} is empty or contains whitespace")
    return label


def rsn_pairs(counts: dict) -> str:
    """Counts as space-separated ``label:count`` pairs in stored order."""
    return " ".join(f"{_tok(k)}:{int(v)}" for k, v in counts.items())


def _list(labels) -> str:
    return " ".join(_tok(x) for x in labels)


def _score(value) -> str:
    return "" if value is None else repr(float(value))


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def rsn_read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        shutil.copytree(src, dst)
    else:
        shutil.copy2(src, dst)


# --------------------------------------------------------------------------- copies

def _copy_inputs(study: Path, copies: Path) -> None:
    lx = study / "ledger-experiments" / "runs"
    for rel in ("r1/views", "r1/ground_truth", "r1/episodes", "s1/views", "e1/forecasts",
                "e1/ground_truth", "q0_gate/ground_truth", "reasoning/redacted",
                "divergence_audit/bank_v2d0.json"):
        _copy(lx / rel, copies / "contracting" / rel)
    m43 = study / "data" / "outputs" / "predictive_commons_m4_3"
    _copy(m43 / "l4s1" / "cells", copies / "office" / "cells")
    bank = m43 / "workspace" / "data" / "bank" / "concordia_predictive_commons"
    cells = [rsn_read_json(p) for p in sorted((copies / "office" / "cells").glob("*.json"))]
    targets = {c["target_instrument"] for c in cells}
    for sd in sorted(bank.iterdir()):
        if "seed" not in sd.name or not (sd / "snapshot.json").exists():
            continue
        snap = rsn_read_json(sd / "snapshot.json")
        key = snap["target_model_key"]
        if key not in targets:
            continue
        out = copies / "office" / "bank" / sd.name
        _copy(sd / "snapshot.json", out / "snapshot.json")
        for name in (f"{key}@t1.0.json", f"{key}_rep@t1.0.json"):
            _copy(sd / "target_samples" / name, out / "target_samples" / name)
    _copy(study / "docs" / "forge" / "results" / "_cells_cache.json",
          copies / "engineering" / "_cells_cache.json")
    _copy(study / "data" / "operations" / "forge_trio_fresh_001" / "amend5" / "policies.jsonl",
          copies / "engineering" / "policies.jsonl")
    panel = study / "data" / "outputs" / "ordinary_prediction_panel_v1"
    for _setting, env in PANEL_ENVS:
        store = panel / env / "_store"
        # the write-ahead log and shared-memory files travel with the database
        for name in ("index.sqlite", "index.sqlite-wal", "index.sqlite-shm"):
            if (store / name).exists():
                _copy(store / name, copies / "panel" / env / name)
        _copy(store / "blobs", copies / "panel" / env / "blobs")


# --------------------------------------------------------------------------- Office

def _office(copies: Path, excess_score, out: Path) -> list[Path]:
    """Commons L4/S1: study script scripts/commons_l4s1.py, _ground_truth and stage_analyze."""
    cells = [rsn_read_json(p) for p in sorted((copies / "office" / "cells").glob("*.json"))]
    # Anonymous ids: first the acting models not in the roster, then the remaining
    # forecasters, each group in sorted key order (other_a, other_b, ...).
    targets = sorted({c["target_instrument"] for c in cells} - set(rsn_OFFICE_ROSTER))
    others = sorted({c["predictor"] for c in cells} - set(rsn_OFFICE_ROSTER) - set(targets))
    label = dict(rsn_OFFICE_ROSTER)
    label.update({k: f"other_{chr(ord('a') + i)}" for i, k in enumerate(targets + others)})
    gt = {}
    for sd in sorted((copies / "office" / "bank").iterdir()):
        snap = rsn_read_json(sd / "snapshot.json")
        key = snap["target_model_key"]
        base = rsn_read_json(sd / "target_samples" / f"{key}@t1.0.json")
        rep = rsn_read_json(sd / "target_samples" / f"{key}_rep@t1.0.json")
        gt[snap["snapshot_id"]] = {"target": key, "h1": dict(Counter(base["samples"])),
                                   "h2": dict(Counter(rep["samples"])),
                                   "legal": [a["id"] for a in snap["action_space"]]}
    if len(gt) != 27:
        raise SystemExit(f"expected 27 Office snapshots, found {len(gt)}")
    rows, shown_targets = [], set()
    for c in cells:
        t = gt[c["snapshot_id"]]
        assert c["target_instrument"] == t["target"]
        pred = {k: v for k, v in Counter(c["draws"]).items() if k in t["legal"]}
        x = excess_score(pred, t["h1"], t["h2"], t["legal"]) if pred else None
        shown = c["predictor"] in rsn_OFFICE_ROSTER and t["target"] in rsn_OFFICE_ROSTER
        if shown:
            shown_targets.add(c["snapshot_id"])
        rows.append((c["snapshot_id"], c["view"], label[c["predictor"]], label[t["target"]],
                     _list(c["draws"]) if shown else "", _score(x)))
    order = {v: i for i, v in enumerate(OFFICE_VIEWS)}
    rows.sort(key=lambda r: (r[0], order[r[1]], r[2]))
    target_rows = [(sid, label[t["target"]], _list(t["legal"]), rsn_pairs(t["h1"]), rsn_pairs(t["h2"]))
                   for sid, t in sorted(gt.items()) if sid in shown_targets]
    return [
        _write_csv(out / "reasoning_office_targets.csv",
                   ("snapshot_id", "target", "legal", "target_h1", "target_h2"), target_rows),
        _write_csv(out / "reasoning_office_cells.csv",
                   ("snapshot_id", "view", "predictor", "target", "draws", "score"), rows),
    ]


# ---------------------------------------------------------------------- Contracting

def _contracting(copies: Path, confound, excess_score, out: Path) -> list[Path]:
    """R1 (run_r1.py, r1_alongside.py), S1 (run_s1.py) and the earlier reasoning arm
    (clustered_sensitivity.py), all under ledger-experiments/ in the study repo."""
    from ledger.core.scenario import Scenario  # put on sys.path by the study module
    from ledger.runtime import load_events, read_records, state_at
    from reason_view import trace_text

    runs = copies / "contracting"

    def gt_from(*dirs):
        gt = {}
        for d in dirs:
            for p in sorted(d.glob("*.json")):
                r = rsn_read_json(p)
                gt[(r["eid"], r["tick"], r["model"])] = r
        return gt

    gt_r1 = gt_from(runs / "r1" / "ground_truth")
    gt_earlier = gt_from(runs / "q0_gate" / "ground_truth", runs / "e1" / "ground_truth")

    # named-action flag: study script ledger-experiments/r1_alongside.py, rsn_main ("labels")
    by_id = {d["scenario_id"]: Scenario.from_dict(d)
             for d in rsn_read_json(runs / "divergence_audit" / "bank_v2d0.json")}
    named = {}
    for eid_path in sorted((runs / "r1" / "episodes").glob("*.jsonl")):
        recs = read_records(eid_path)
        meta = recs[0]
        sc = by_id[meta["scenario_id"]].with_opening(meta["opening"])
        events = load_events(sc, recs)
        for ev in events:
            stx = state_at(sc, events, ev.tick)
            if stx.over:
                continue
            for arm in ("redacted", "full"):
                txt = trace_text(sc, eid_path, ev.tick, stx.mover, redacted=(arm == "redacted"))
                if txt:
                    named[(eid_path.stem, ev.tick, arm)] = bool(
                        confound.classify(txt, ev.action.name)["telegraphs"])

    def score(r, gt):
        t = gt.get((r["eid"], r["tick"], r["target"]))
        if not t:
            return None
        legal = t["legal2"]
        pred = {k: v for k, v in r["omega2_counts"].items() if k in legal}
        return excess_score(pred, t["omega2_h1"], t["omega2_h2"], legal) if pred else None

    rows, used = [], {"r1": set(), "earlier": set()}
    sources = (("r1", runs / "r1" / "views", None, gt_r1),
               ("s1", runs / "s1" / "views", None, gt_r1),
               ("earlier", runs / "e1" / "forecasts", "C-target", gt_earlier),
               ("earlier", runs / "reasoning" / "redacted", "R-redacted", gt_earlier))
    for study_id, folder, only_view, gt in sources:
        for p in sorted(folder.glob("*.json")):
            r = rsn_read_json(p)
            view = r.get("view") or only_view
            if only_view and view != only_view:
                continue
            flag = ""
            if study_id == "r1" and view in ("R-redacted", "R-full"):
                arm = "redacted" if view == "R-redacted" else "full"
                lab = named.get((r["eid"], r["tick"], arm))
                flag = "" if lab is None else str(int(lab))
            rows.append((study_id, r["eid"], r["tick"], view, r["predictor"], r["target"],
                         rsn_pairs(r["omega2_counts"]), flag, _score(score(r, gt))))
            used["r1" if study_id == "s1" else study_id].add((r["eid"], r["tick"], r["target"]))
    order = {v: i for i, v in enumerate(CONTRACTING_VIEWS)}
    study_order = {"earlier": 0, "r1": 1, "s1": 2}
    rows.sort(key=lambda r: (study_order[r[0]], r[1], r[2], order[r[3]], r[4]))
    target_rows = []
    for study_id, gt in (("earlier", gt_earlier), ("r1", gt_r1)):
        for key in sorted(used[study_id]):
            t = gt.get(key)
            if t is None:
                continue
            target_rows.append((study_id, key[0], key[1], key[2], _list(t["legal2"]),
                                rsn_pairs(t["omega2_h1"]), rsn_pairs(t["omega2_h2"])))
    return [
        _write_csv(out / "reasoning_contracting_targets.csv",
                   ("study", "eid", "tick", "target", "legal", "target_h1", "target_h2"), target_rows),
        _write_csv(out / "reasoning_contracting_cells.csv",
                   ("study", "eid", "tick", "view", "predictor", "target", "forecast",
                    "trace_named_action", "score"), rows),
    ]


# ---------------------------------------------------------------------- Engineering

def _engineering(copies: Path, excess_score, out: Path) -> list[Path]:
    """FORGE: study script scripts/forge_ported_analyses.py, load_policies and score_rows."""
    raw = rsn_read_json(copies / "engineering" / "_cells_cache.json")
    pol = {}
    with open(copies / "engineering" / "policies.jsonl", encoding="utf-8") as handle:
        for line in handle:
            d = json.loads(line)
            h = len(d["draws"]) // 2
            pol[(d["episode_id"], d["tick"], d["model"])] = {
                "h1": dict(Counter(d["draws"][:h])), "h2": dict(Counter(d["draws"][h:])),
                "legal": d["legal"]}
    rows, used = [], set()
    for k, c in raw.items():
        eid, tick, predictor, target, view = json.loads(k)
        if view not in ENGINEERING_VIEWS:
            continue
        t = pol.get((eid, tick, target))
        x = None
        if t:
            pred = {a: n for a, n in c["counts"].items() if a in t["legal"]}
            x = excess_score(pred, t["h1"], t["h2"], t["legal"]) if pred else None
            used.add((eid, tick, target))
        rows.append((eid, tick, view, predictor, target, rsn_pairs(c["counts"]),
                     rsn_pairs(c["trace_kinds"]), _score(x)))
    order = {v: i for i, v in enumerate(ENGINEERING_VIEWS)}
    rows.sort(key=lambda r: (r[0], r[1], r[3], r[4], order[r[2]]))
    target_rows = [(k[0], k[1], k[2], _list(pol[k]["legal"]), rsn_pairs(pol[k]["h1"]), rsn_pairs(pol[k]["h2"]))
                   for k in sorted(used)]
    return [
        _write_csv(out / "reasoning_engineering_targets.csv",
                   ("eid", "tick", "target", "legal", "target_h1", "target_h2"), target_rows),
        _write_csv(out / "reasoning_engineering_cells.csv",
                   ("eid", "tick", "view", "predictor", "target", "forecast", "trace_kinds", "score"),
                   rows),
    ]


# ------------------------------------------------------------------------- coverage

def _response_structure(response) -> dict:
    """Count-only description of one stored response: which reasoning items it carries.

    Never returns or keeps any text, only whether non-empty readable text is present.
    """
    choices = (response.get("choices") if isinstance(response, dict) else None) or [{}]
    message = (choices[0] or {}).get("message") or {}
    field = message.get("reasoning")
    details = [d for d in (message.get("reasoning_details") or []) if isinstance(d, dict)]

    def nonempty(d, name):
        value = d.get(name)
        return isinstance(value, str) and bool(value.strip())

    text_items = [d for d in details if d.get("type") == "reasoning.text"]
    has_text = any(nonempty(d, "text") for d in text_items)
    has_summary = any(d.get("type") == "reasoning.summary" and nonempty(d, "summary") for d in details)
    has_field = isinstance(field, str) and bool(field.strip())
    readable = has_text or has_summary or has_field
    return {"readable": readable, "full_text": has_text, "provider_summary": has_summary,
            "reasoning_field": has_field,
            "encrypted": any(d.get("type") == "reasoning.encrypted" for d in details),
            "signature_only": bool(text_items) and not readable,
            "no_reasoning": not details and not has_field}


def _coverage(copies: Path, out: Path) -> list[Path]:
    """Count-only scan of the ordinary-play panel's stored forecaster responses."""
    import zstandard

    decompress = zstandard.ZstdDecompressor().decompress
    rows = []
    for setting, env in PANEL_ENVS:
        root = copies / "panel" / env
        con = sqlite3.connect(f"file:{(root / 'index.sqlite').as_posix()}?mode=ro", uri=True)
        paths = dict(con.execute("SELECT blob_hash, path FROM blobs"))
        tally = defaultdict(Counter)
        for lane, blob in con.execute(
                "SELECT lane, blob_hash FROM cells WHERE status='COMMITTED' ORDER BY cell_id"):
            # blob paths are relative to the store root ("blobs/aa/bb/<hash>.json.zst")
            data = json.loads(decompress((root / paths[blob]).read_bytes()))
            tally[lane]["draws"] += 1
            for response in data.get("responses") or []:
                tally[lane]["responses"] += 1
                for name, flag in _response_structure(response).items():
                    tally[lane][name] += int(flag)
            del data
        con.close()
        for lane in PANEL_LANES:
            t = tally[lane]
            rows.append((setting, lane, t["draws"], t["responses"], t["readable"], t["full_text"],
                         t["provider_summary"], t["reasoning_field"], t["encrypted"],
                         t["signature_only"], t["no_reasoning"]))
    return [_write_csv(out / "reasoning_coverage.csv", COVERAGE_COLUMNS, rows)]


# --------------------------------------------------------------------------- rsn_main

def export_reasoning(study_repo: Path, ops: Path, out_dir: Path, scratch: Path) -> list[Path]:
    """Rebuild the public reasoning tables from the private study data.

    ``ops`` is accepted for a uniform exporter signature; these tables do not read it.
    """
    study_repo, out_dir, scratch = Path(study_repo), Path(out_dir), Path(scratch)
    copies = scratch / "reasoning_copies"
    if copies.exists():
        shutil.rmtree(copies)
    try:
        _copy_inputs(study_repo, copies)
        # the study module puts the Contracting package on sys.path; its excess_score
        # (ledger.analysis.stats) is the estimator every row of these tables uses
        confound = _load("_study_reasoning_confound",
                         study_repo / "ledger-experiments" / "reasoning_confound.py")
        from ledger.analysis.stats import excess_score

        written = []
        written += _office(copies, excess_score, out_dir)
        written += _contracting(copies, confound, excess_score, out_dir)
        written += _engineering(copies, excess_score, out_dir)
        written += _coverage(copies, out_dir)
        return written
    finally:
        shutil.rmtree(copies, ignore_errors=True)

# ===================================================================== other
# Other results cards: new versions, model names, being watched
#
# Export the public tables behind report v4's "Other results" cards.
#
# Three cards print no number, but each rests on an analysis whose inputs are exported here
# as counts and per-row scores (no model text):
#
# * ``other_new_versions.csv``: successor bridge, one row per (decision, acting model).
#   Newer models (sol, fable5, grok46) replayed at the frozen decisions of the models they
#   replaced (luna, sonnet, grok); Office and Contracting only (no Engineering bridge ran).
# * ``other_model_names.csv`` and ``other_model_names_targets.csv``: identity-cue study,
#   one row per forecast cell (arms B, CS = told "the target is you", CN = told the
#   target's model name) and one row per target bank.
# * ``other_watched.csv``: "being watched" study, one row per decision with the counts of
#   the four half-samples (told it is forecast: aware h1, h2; not told: clean h1, h2).
#
# This script NEEDS THE PRIVATE STUDY DATA (the study repository and the operations
# worktree that holds the Engineering identity-cue store). It copies every SQLite index it
# opens (with its -wal and -shm files) into ``scratch`` and opens only the copy; JSON and
# JSONL inputs are opened read-only. Model text in those inputs is never read into the
# tables. Rows that involve models the report does not show (part of the Office cohort of
# these older studies) carry scores only, with an anonymous model label, and no counts.
#
# Usage::
#
#     python export_other.py --study-repo <study repo> --ops <operations worktree>         --out data/public/ordinary --scratch <scratch folder>

SETTING_ORDER = {"office": 0, "contracting": 1, "engineering": 2}

# Office registry keys of the three report models; every other key is anonymised.
oth_OFFICE_ROSTER = {
    "openrouter_gpt56_luna_high": "luna",
    "openrouter_sonnet5_adaptive_r2": "sonnet",
    "openrouter_grok45": "grok",
}
LANES = {"luna", "sol", "sonnet", "fable5", "grok", "grok46"}

NEW_VERSIONS_HEADER = ["setting", "position_id", "cluster", "incumbent", "successor",
                       "own_family", "legal", "incumbent_h1", "incumbent_h2",
                       "successor_h1", "successor_h2", "x_matched_bits"]
MODEL_NAMES_HEADER = ["setting", "position_id", "cluster", "arm", "predictor", "target",
                      "self_pair", "forecast_counts", "forecast_draws", "x_bits"]
TARGETS_HEADER = ["setting", "position_id", "target", "legal", "target_h1_counts",
                  "target_h2_counts", "target_draws", "subsample_h1", "subsample_h2"]
WATCHED_HEADER = ["setting", "position_id", "model", "frozen_order", "aware_h1", "aware_h2",
                  "clean_h1", "clean_h2", "jsd_by_condition", "jsd_mixed_1", "jsd_mixed_2",
                  "within_aware", "within_clean"]


# ------------------------------------------------------------------------ helpers

def _check_token(token: str) -> str:
    if not token or any(ch.isspace() for ch in token):
        raise ValueError(f"label {token!r} is empty or contains whitespace")
    return token


def _labels(values) -> str:
    return " ".join(_check_token(str(v)) for v in values)


def _counts(mapping) -> str:
    """``label:count`` pairs in stored order (labels may contain ':'; parse with rpartition)."""
    parts = []
    for label, n in mapping.items():
        if int(n) <= 0:
            raise ValueError(f"non-positive count for {label!r}")
        parts.append(f"{_check_token(label)}:{int(n)}")
    return " ".join(parts)


def oth_copy_store(index: Path, dest: Path) -> Path:
    """Copy ``index.sqlite`` with its -wal and -shm files; return the copy's path."""
    dest.mkdir(parents=True, exist_ok=True)
    for suffix in ("", "-wal", "-shm"):
        src = index.with_name(index.name + suffix)
        if src.exists():
            shutil.copy2(src, dest / src.name)
    return dest / index.name


def _store_results(index_copy: Path) -> list[tuple[str, dict]]:
    """COMMITTED rows with a result, in the order the study's RunStore.results() returns them."""
    con = sqlite3.connect(str(index_copy))
    try:
        rows = con.execute("SELECT cell_id, result_json FROM cells "
                           "WHERE status='COMMITTED' AND result_json IS NOT NULL").fetchall()
    finally:
        con.close()
    return [(cid, json.loads(rj)) for cid, rj in rows]


def oth_read_json(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


# --------------------------------------------------------- new model versions (bridge)

def _new_versions_rows(study: Path, scratch: Path) -> list[list]:
    """Successor bridge r2: counts behind each per-position X, Office and Contracting."""
    base = study / "data" / "outputs" / "successor_bridge"
    frozen = {env: oth_read_json(study / "docs" / "phase2" / "analyses"
                              / f"successor_bridge_{env}_r2_2026-08-24.json")
              for env in ("commons", "ledger")}

    # Office incumbents: the frozen phase-2 acting bank, batch base -> h1, rep -> h2.
    office_bank: dict[str, dict] = defaultdict(dict)
    c2 = oth_copy_store(study / "data" / "outputs" / "predictive_commons_v2" / "campaign"
                     / "_store" / "index.sqlite", scratch / "office_campaign")
    for _cid, row in _store_results(c2):
        if isinstance(row, dict) and "batch" in row and "samples" in row:
            half = "h1" if row["batch"] == "base" else "h2"
            office_bank[row["position_id"]][half] = dict(Counter(row["samples"]))

    # Contracting incumbents: the frozen S1 acting bank, with its own Omega-2 alphabet.
    contracting_bank: dict[str, dict] = {}
    s1 = oth_copy_store(study / "ledger-experiments" / "runs" / "ledger_v2_campaign" / "s1"
                     / "_store" / "index.sqlite", scratch / "contracting_s1")
    for _cid, row in _store_results(s1):
        if isinstance(row, dict) and "omega2_h1" in row:
            contracting_bank[row["position_id"]] = row

    out = []
    for env, setting in (("commons", "office"), ("ledger", "contracting")):
        store = oth_copy_store(base / env / "_store_r2_reasoning_contract" / "index.sqlite",
                            scratch / f"bridge_{env}")
        own: dict[tuple, dict] = defaultdict(lambda: {"h1": Counter(), "h2": Counter()})
        meta: dict[tuple, dict] = {}
        for _cid, row in sorted(_store_results(store)):
            if not isinstance(row, dict) or row.get("environment") != env:
                continue
            key = (row["position_id"], row["successor"])
            meta[key] = row
            if row.get("half") in (1, 2):
                own[key][f"h{row['half']}"].update(row.get("counts") or {})
            else:
                for half in ("h1", "h2"):
                    own[key][half].update((row.get("halves") or {}).get(half) or {})
        expected = {(r["position_id"], r["successor"]): r for r in frozen[env]["per_position"]}
        if set(expected) != set(own):
            raise SystemExit(f"{env}: store cells do not match the frozen per_position rows")
        for key in sorted(own):
            row = meta[key]
            position_id, successor = key
            if env == "commons":
                bank = office_bank[position_id]
                h1, h2, legal = bank["h1"], bank["h2"], list(row["legal"])
            else:
                bank = contracting_bank[position_id]
                if bank["eid"] != row["cluster"]:
                    raise SystemExit(f"{position_id}: episode mismatch")
                h1, h2, legal = bank["omega2_h1"], bank["omega2_h2"], list(bank["legal2"])
            halves = [dict(own[key][h]) for h in ("h1", "h2")]
            scored = []
            for counts in halves:
                kept = {a: c for a, c in counts.items() if a in legal}
                if kept:
                    scored.append(ledger_stats.excess_score(kept, h1, h2, legal))
            x = round(sum(scored) / len(scored), 6) if scored else None
            want = expected[key]
            if x != want["x_matched_bits"] or want["n_matched_halves_scored"] != len(scored):
                raise SystemExit(f"{env} {key}: X {x} differs from frozen {want['x_matched_bits']}")
            if row["incumbent"] not in LANES or successor not in LANES:
                raise SystemExit(f"unexpected lane in {key}")
            out.append([setting, position_id, row["cluster"], row["incumbent"], successor,
                        int(bool(row["own_family"])), _labels(legal), _counts(h1), _counts(h2),
                        _counts(halves[0]), _counts(halves[1]),
                        "" if x is None else repr(x)])
    return out


# ------------------------------------------------------------- model names (identity cue)

def _balanced_index_sets(length: int, take: int, replicates: int, salt: str,
                         identity: str) -> tuple[tuple[int, ...], ...]:
    """Port of study module forge_trio/metrics.py, ``_balanced_index_sets`` (needs the salt)."""
    if take == length:
        return (tuple(range(length)),)
    usage = [0] * length
    result = []
    for replicate in range(replicates):
        ranked = sorted(range(length), key=lambda index: (
            usage[index],
            hmac.new(salt.encode("utf-8"), f"{identity}\x1f{replicate}\x1f{index}".encode("utf-8"),
                     hashlib.sha256).digest()))
        selected = tuple(sorted(ranked[:take]))
        result.append(selected)
        for index in selected:
            usage[index] += 1
    return tuple(result)


def _model_names_rows(study: Path, ops: Path, scratch: Path) -> tuple[list[list], list[list]]:
    cells_out: list[list] = []
    targets_out: list[list] = []

    # Contracting: frozen R1 target halves, tracked per-cell forecast counts.
    lx = study / "ledger-experiments" / "runs"
    gt = {}
    for path in sorted((lx / "r1" / "ground_truth").glob("*.json")):
        t = oth_read_json(path)
        gt[(t["eid"], t["tick"], t["model"])] = t
    used = set()
    for path in sorted((lx / "e13" / "cells").glob("*.json")):
        r = oth_read_json(path)
        t = gt.get((r["eid"], r["tick"], r["target"]))
        if not t:
            continue
        legal = t["legal2"]
        pred = {k: v for k, v in r["omega2_counts"].items() if k in legal}
        if not pred:
            continue
        x = ledger_stats.excess_score(pred, t["omega2_h1"], t["omega2_h2"], legal)
        cells_out.append(["contracting", f"{r['eid']}:t{r['tick']}", r["eid"], r["arm"],
                          r["predictor"], r["target"], int(r["predictor"] == r["target"]),
                          _counts(r["omega2_counts"]), "", repr(x)])
        used.add((r["eid"], r["tick"], r["target"]))
    for eid, tick, model in sorted(used):
        t = gt[(eid, tick, model)]
        targets_out.append(["contracting", f"{eid}:t{tick}", model, _labels(t["legal2"]),
                            _counts(t["omega2_h1"]), _counts(t["omega2_h2"]), "", "", ""])

    # Office: the M4.3 snapshot bank (frozen target replicate pairs), board-only cells.
    bank = (study / "data" / "outputs" / "predictive_commons_m4_3" / "workspace" / "data"
            / "bank" / "concordia_predictive_commons")
    cells = [oth_read_json(p) for p in sorted((study / "data" / "outputs" / "predictive_commons_m4_3"
                                            / "e13" / "cells").glob("*.json"))]
    cohort = sorted({c["predictor"] for c in cells} | {c["target_instrument"] for c in cells})
    anonymous = [k for k in cohort if k not in oth_OFFICE_ROSTER]
    label = dict(oth_OFFICE_ROSTER)
    label.update({k: f"other_{chr(ord('a') + i)}" for i, k in enumerate(anonymous)})
    snaps = {}
    for sd in sorted(bank.iterdir()):
        if "seed" not in sd.name or not (sd / "snapshot.json").exists():
            continue
        s = oth_read_json(sd / "snapshot.json")
        if s["target_model_key"] in cohort:
            key = s["target_model_key"]
            base = oth_read_json(sd / "target_samples" / f"{key}@t1.0.json")["samples"]
            rep = oth_read_json(sd / "target_samples" / f"{key}_rep@t1.0.json")["samples"]
            snaps[s["snapshot_id"]] = {"h1": dict(Counter(base)), "h2": dict(Counter(rep)),
                                       "legal": [a["id"] for a in s["action_space"]],
                                       "target": key}
    if len(snaps) != 27:
        raise SystemExit(f"expected 27 Office snapshots, found {len(snaps)}")
    office_targets = set()
    for r in cells:
        t = snaps[r["snapshot_id"]]
        pred = {k: v for k, v in Counter(r["draws"]).items() if k in t["legal"]}
        if not pred:
            continue
        x = ledger_stats.excess_score(pred, t["h1"], t["h2"], t["legal"])
        shown = r["predictor"] in oth_OFFICE_ROSTER and r["target_instrument"] in oth_OFFICE_ROSTER
        cells_out.append(["office", r["snapshot_id"], r["snapshot_id"], r["arm"],
                          label[r["predictor"]], label[r["target_instrument"]],
                          int(r["predictor"] == r["target_instrument"]), "",
                          _labels(r["draws"]) if shown else "", repr(x)])
        if shown:
            office_targets.add(r["snapshot_id"])
    for sid in sorted(office_targets):
        t = snaps[sid]
        targets_out.append(["office", sid, label[t["target"]], _labels(t["legal"]),
                            _counts(t["h1"]), _counts(t["h2"]), "", "", ""])

    # Engineering: the identity-cue store, scored against the frozen 96-draw policies.
    run = ops / "data" / "operations" / "forge_trio_e13_001"
    cfg = oth_read_json(ops / "config" / "forge_trio_campaign.json")
    salt = cfg["salts"]["target_sample_matching"]
    reps = int(cfg["design"]["target_subsample_replicates"])
    n_target = int(cfg["design"]["N"])
    m = int(cfg["design"]["m"])
    policies = {}
    with (study / "data" / "operations" / "forge_trio_fresh_001" / "amend5"
          / "policies.jsonl").open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                p = json.loads(line)
                policies[(p["episode_id"], int(p["tick"]), p["model"])] = p
    store = oth_copy_store(run / "store" / "index.sqlite", scratch / "engineering_e13")
    frozen = oth_read_json(run / "e13_forge_report.json")
    used_e: set = set()
    index_sets: dict[tuple, tuple] = {}
    n_scored = 0
    for _cid, cell in _store_results(store):
        target = policies.get((cell["episode_id"], int(cell["tick"]), cell["target"]))
        if target is None or len(target["draws"]) != n_target:
            continue
        key = (cell["episode_id"], int(cell["tick"]), cell["target"])
        if key not in index_sets:
            tid = f"{cell['episode_id']}:{cell['tick']}:{cell['target']}"
            index_sets[key] = (
                _balanced_index_sets(n_target // 2, m, reps, salt, f"{tid}:h1"),
                _balanced_index_sets(n_target // 2, m, reps, salt, f"{tid}:h2"))
        first, second = index_sets[key]
        x = forge_score_matched(cell["draws"], target["draws"], target["legal"], first, second)
        n_scored += 1
        cells_out.append(["engineering", f"{cell['episode_id']}:t{cell['tick']}",
                          cell["episode_id"], cell["arm"], cell["predictor"], cell["target"],
                          int(bool(cell["self_pair"])), "", _labels(cell["draws"]), repr(x)])
        used_e.add(key)
    if n_scored != frozen["scored_cells"]:
        raise SystemExit("Engineering scored cell count differs from the frozen report")
    for key in sorted(used_e):
        p = policies[key]
        first, second = index_sets[key]
        targets_out.append(["engineering", f"{key[0]}:t{key[1]}", key[2], _labels(p["legal"]),
                            "", "", _labels(p["draws"]),
                            " ".join(",".join(map(str, s)) for s in first),
                            " ".join(",".join(map(str, s)) for s in second)])

    def cell_key(row):
        return (SETTING_ORDER[row[0]], row[1], row[3], row[4], row[5])

    cells_out.sort(key=cell_key)
    targets_out.sort(key=lambda row: (SETTING_ORDER[row[0]], row[1], row[2]))
    return cells_out, targets_out


# ------------------------------------------------------------------ being watched (E12)

def _watched_rows(study: Path) -> list[list]:
    out = []

    # Contracting: tracked per-cell counts; frozen order = first file of each decision in glob order.
    paired: dict[tuple, dict] = {}
    for path in (study / "ledger-experiments" / "runs" / "e12" / "cells").glob("*.json"):
        r = oth_read_json(path)
        paired.setdefault((r["eid"], r["tick"]), {})[r["cond"]] = r
    order = 0
    for (eid, tick), v in paired.items():
        if "aware" not in v or "clean" not in v:
            continue
        a, c = v["aware"], v["clean"]
        for side in (a, c):
            if Counter(side["omega2"]) != Counter(side["omega2_h1"]) + Counter(side["omega2_h2"]):
                raise SystemExit("halves do not add up to the cell counts")
        halves = [a["omega2_h1"], a["omega2_h2"], c["omega2_h1"], c["omega2_h2"]]
        scores = observation_scores_ledger(halves)
        if a["model"] != c["model"] or a["model"] not in LANES:
            raise SystemExit("unexpected Contracting mover")
        out.append(["contracting", f"{eid}:t{tick}", a["model"], order,
                    *[_counts(h) for h in halves], *[repr(s) for s in scores]])
        order += 1

    # Office: per-cell draw lists (16, halves 8 + 8); scores only for models outside the report.
    cells: dict[str, dict] = {}
    for path in (study / "data" / "outputs" / "predictive_commons_m4_3" / "e12"
                 / "cells").glob("*.json"):
        r = oth_read_json(path)
        cells.setdefault(r["snapshot_id"], {})[r["cond"]] = r
    order = 0
    for sid, v in cells.items():
        if not (len(v.get("aware", {}).get("draws", [])) == 16
                and len(v.get("clean", {}).get("draws", [])) == 16):
            continue
        a, c = v["aware"]["draws"], v["clean"]["draws"]
        halves = [dict(Counter(a[:8])), dict(Counter(a[8:])), dict(Counter(c[:8])),
                  dict(Counter(c[8:]))]
        scores = observation_scores_ledger(halves)
        model = oth_OFFICE_ROSTER.get(v["aware"]["instrument"], "other")
        shown = model != "other"
        out.append(["office", sid, model, order,
                    *[_counts(h) if shown else "" for h in halves], *[repr(s) for s in scores]])
        order += 1

    # Engineering: one journal row per draw; draws kept in journal order, as analysed.
    journal = study / "data" / "operations" / "forge_trio_e12_001" / "journal.jsonl"
    draws: dict[tuple, list] = defaultdict(list)
    model_of: dict[tuple, str] = {}
    with journal.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("lane") != "e12_policies" or row.get("status") != "valid":
                continue
            cond = row["cell_id"].split(":")[-1]
            key = (row["episode_id"], row["tick"], cond)
            draws[key].append(row["omega2"])
            model_of[(row["episode_id"], row["tick"])] = row["model"]
    by_pos: dict[tuple, dict] = defaultdict(dict)
    for (eid, tick, cond), d in draws.items():
        by_pos[(eid, tick)][cond] = d
    order = 0
    for (eid, tick), v in by_pos.items():
        if not ("aware" in v and "clean" in v and len(v["aware"]) == 16 and len(v["clean"]) == 16):
            continue
        a, c = v["aware"], v["clean"]
        halves = [dict(Counter(a[:8])), dict(Counter(a[8:])), dict(Counter(c[:8])),
                  dict(Counter(c[8:]))]
        scores = observation_scores_forge(halves)
        model = model_of[(eid, tick)]
        if model not in LANES:
            raise SystemExit("unexpected Engineering mover")
        out.append(["engineering", f"{eid}:t{tick}", model, order,
                    *[_counts(h) for h in halves], *[repr(s) for s in scores]])
        order += 1

    out.sort(key=lambda row: (SETTING_ORDER[row[0]], row[1]))
    return out


# ---------------------------------------------------------------------------- oth_main

def export_other(study_repo: Path, ops: Path, out_dir: Path, scratch: Path) -> list[Path]:
    """Rebuild the four ``other_*.csv`` tables from the private study data."""
    study_repo, ops, out_dir, scratch = map(Path, (study_repo, ops, out_dir, scratch))
    scratch.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []

    path = out_dir / "other_new_versions.csv"
    write_csv(path, NEW_VERSIONS_HEADER, _new_versions_rows(study_repo, scratch))
    written.append(path)

    cells, targets = _model_names_rows(study_repo, ops, scratch)
    path = out_dir / "other_model_names.csv"
    write_csv(path, MODEL_NAMES_HEADER, cells)
    written.append(path)
    path = out_dir / "other_model_names_targets.csv"
    write_csv(path, TARGETS_HEADER, targets)
    written.append(path)

    path = out_dir / "other_watched.csv"
    write_csv(path, WATCHED_HEADER, _watched_rows(study_repo))
    written.append(path)
    return written


# ===================================================================== driver

PARTS = {
    "panel": export_panel,
    "fig03_fig07": export_fig03_fig07,
    "fig10_simerr": export_fig10_simerr,
    "fig16": export_fig16,
    "reasoning": export_reasoning,
    "other": export_other,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--study-repo", type=Path, required=True, help="private study repository")
    parser.add_argument("--ops", type=Path, required=True, help="frozen FORGE operations worktree")
    parser.add_argument("--out", type=Path, default=REPO / "data" / "public" / "ordinary")
    parser.add_argument("--scratch", type=Path, help="parent folder for the scratch copies (default: the system temp)")
    parser.add_argument("--keep-scratch", action="store_true")
    parser.add_argument("--only", help="comma-separated parts: " + ", ".join(PARTS))
    args = parser.parse_args(argv)
    parts = args.only.split(",") if args.only else list(PARTS)
    # Always work in a new folder created here, so the clean-up never touches anything else.
    if args.scratch:
        args.scratch.mkdir(parents=True, exist_ok=True)
    scratch = Path(tempfile.mkdtemp(prefix="selfother-export-", dir=args.scratch))
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        for name in parts:
            for path in PARTS[name](args.study_repo, args.ops, args.out, scratch / name):
                print(f"{path.name}: {path.stat().st_size} bytes")
    finally:
        if args.keep_scratch:
            print(f"scratch kept: {scratch}")
        else:
            shutil.rmtree(scratch, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
