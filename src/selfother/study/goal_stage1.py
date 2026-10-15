"""Stage 1 for the private-goal studies: rebuild every prompt and design, compare with the record.

Office runs from public data: the games are rebuilt from their action labels
(``office_goal_episodes.json``) and every prompt the goal studies recorded is rebuilt by
``commons`` plus the study text in :mod:`selfother.study.interventions` and
:mod:`selfother.study.attribution`. Contracting and Engineering need the tier-2 goal
records (``contracting_goals_decisions.json``, ``engineering_goals_decisions.json``).

Every check compares with something recorded when the studies ran: a prompt hash (the
messages a run store kept, or the digest a row or log recorded), a game's final-state
digest, or the ids of the positions and games the studies used. A design check rebuilds
a grid or a position sample with :mod:`selfother.study.goal_designs` and compares it
with the games and positions actually used.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Iterable

from selfother.study.decisions import PROMPT_HASH_DIR
from selfother.study.forecast import prompt_sha256, text_digest
from selfother.study.stages import CheckResult, check_manifest_study, load_hashes

Message = dict[str, str]


def _digest_of(messages: list[Message], row: dict[str, Any]) -> tuple[str, str]:
    """(rebuilt, recorded) under the recipe the row was recorded with."""
    if "prompt_sha256" in row:
        return prompt_sha256(messages), row["prompt_sha256"]
    return text_digest(messages[0]["content"], messages[1]["content"]), row["prompt_digest"]


def _check_rows(setting: str, study: str, rows: Iterable[dict], build: Callable[[dict], list[Message] | None],
                what: Callable[[dict], str]) -> list[CheckResult]:
    """One :class:`CheckResult` per group named by ``what(row)``; ``build`` returns ``None``
    for a row it cannot rebuild (counted in the group's note)."""
    groups: dict[str, CheckResult] = {}
    skipped: dict[str, int] = {}
    for row in rows:
        label = what(row)
        result = groups.setdefault(label, CheckResult(setting, study, label))
        messages = build(row)
        if messages is None:
            skipped[label] = skipped.get(label, 0) + 1
            continue
        rebuilt, recorded = _digest_of(messages, row)
        result.add(rebuilt == recorded, f"{row.get('decision_id')} {row.get('arm', '')}".strip())
    for label, n in skipped.items():
        groups[label].note = f"{n} prompts skipped: they quote model-written text (tier 2)"
    return list(groups.values())


# ===================================================================== Office

def check_office_games() -> CheckResult:
    from selfother.study.goal_decisions import office_final_state_digest, office_goal_episodes  # noqa: PLC0415

    result = CheckResult("office", "goal_games", "games rebuilt from their action labels (final-state digest)")
    stages: dict[str, int] = {}
    for eid, game in sorted(office_goal_episodes().items()):
        result.add(office_final_state_digest(eid) == game["final_state_sha256"], eid)
        stages[game["stage"]] = stages.get(game["stage"], 0) + 1
    result.note = ", ".join(f"{k} {v}" for k, v in sorted(stages.items()))
    return result


def check_office_designs(hash_dir: Path = PROMPT_HASH_DIR) -> CheckResult:
    """Grids and position samples rebuilt from the registered designs, against the games
    played and the positions the recorded prompts were built at."""
    from selfother.study import goal_designs as gd  # noqa: PLC0415
    from selfother.study.goal_decisions import office_goal_episodes  # noqa: PLC0415

    games = office_goal_episodes()
    result = CheckResult("office", "designs", "game grids and position samples against the record")
    keys = ("seed", "scenario", "seats", "goals", "arm")
    for name, grid in (("phase 2 S0", gd.office_p2_plan()), ("phase 3 S0", gd.office_p3_grid("s0")),
                       ("phase 3 S0b", gd.office_p3_grid("s0b")), ("S5a source", gd.office_s5a_grid("s5a_source")),
                       ("S5a held out", gd.office_s5a_grid("s5a_held_out"))):
        for game in grid:
            played = games.get(game["episode_id"], {})
            ok = all(played.get(k) == game[k] for k in keys)
            if game["arm"] == "sham":
                ok = ok and played.get("shown_labels") == game["shown_labels"]
            result.add(ok, f"{name} {game['episode_id']}")
    p2 = load_hashes("goal_phase2_office", hash_dir)["decisions"]
    p3 = load_hashes("goal_phase3_office", hash_dir)
    ids = lambda rows, stage: sorted({r["decision_id"] for r in rows if r["stage"] == stage})  # noqa: E731
    positions = gd.office_p2_positions()
    samples = [
        ("phase 2 positions", sorted(p["position_id"] for p in positions), ids(p2, "s2")),
        ("phase 2 belief positions", [p["position_id"] for p in gd.office_belief_positions(
            lambda p: gd.office_certify(p["position_id"])["flip_certified"], positions)], ids(p2, "s4")),
        ("phase 3 positions", sorted(gd.office_p3_positions()), ids(p3["decisions"], "s1")),
        ("phase 3 goal-conditioned positions", gd.office_p3_goal_conditioned(), ids(p3["decisions"], "s1oc")),
        ("phase 3 belief positions", gd.office_p3_belief_positions(), ids(p3["decisions"], "s4")),
        ("transfer positions", gd.office_transfer_positions(), p3["transfer_positions"]),
        ("bridge positions", sorted(gd.office_bridge_positions()),
         sorted(r["decision_id"] for r in load_hashes("successor_bridge_office", hash_dir)["decisions"])),
        ("fixed-state positions", sorted(p["position_id"] for p in gd.office_g1a_positions()),
         sorted({r["decision_id"] for r in load_hashes("g1a_office", hash_dir)["decisions"]})),
    ]
    for name, rebuilt, recorded in samples:
        result.add(rebuilt == recorded, name)
    for block in p3["demonstration_blocks"]:
        demo_ids = gd.office_demonstration_ids(block["decision_id"], block["arm"])
        lines = gd.office_demonstration_lines(block["decision_id"], block["arm"])
        ok = (hashlib.sha256("\n".join(demo_ids).encode("utf-8")).hexdigest() == block["demo_ids_sha256"]
              and hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest() == block["block_sha256"])
        result.add(ok, f"demonstrations {block['decision_id']} {block['arm']}")
    transported = _recorded_transported_counts()
    for pid in gd.office_transfer_positions():
        kept, dropped = gd.office_transported_count(pid)
        counts, n_dropped = transported.get(pid, ({}, -1))
        result.add(dict(sorted(Counter(kept).items())) == counts and sum(dropped.values()) == n_dropped,
                   f"transported counts {pid}")
    n_games = result.checked - len(samples) - len(p3["demonstration_blocks"]) - len(transported)
    result.note = (f"{n_games} games, {len(samples)} position samples, {len(p3['demonstration_blocks'])} "
                   "frozen demonstration blocks (ids and the block digest the bank recorded), "
                   f"{len(transported)} transported count fits (data/public/goals/s5_transported_count.csv)")
    return result


def _recorded_transported_counts() -> dict[str, tuple[dict[str, int], int]]:
    """Position -> (kept action counts, dropped tokens) of the transfer test's count arm,
    summed over source games, from the public Stage 0 table."""
    import csv  # noqa: PLC0415

    from commons.core.env import legal_action_ids  # noqa: PLC0415

    from selfother.study.goal_decisions import parse_office_position  # noqa: PLC0415

    path = PROMPT_HASH_DIR.parent / "goals" / "s5_transported_count.csv"
    out: dict[str, list] = {}
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            legal = legal_action_ids(parse_office_position(row["position_id"])[2])
            entry = out.setdefault(row["position_id"], [Counter(), 0])
            for action, n in zip(legal, map(int, row["counts"].split())):
                entry[0][action] += n
            entry[1] += int(row["dropped"])
    return {pid: (dict(sorted((+counts).items())), dropped) for pid, (counts, dropped) in out.items()}


def check_office_phase2(goal_bundle, hash_dir: Path = PROMPT_HASH_DIR) -> list[CheckResult]:
    from selfother.study import goal_prompts as gp  # noqa: PLC0415
    from selfother.study.goal_decisions import office_goal_decision  # noqa: PLC0415

    traces = (goal_bundle.extra.get("goal_traces") if goal_bundle is not None else None) or None
    labels = {"s1": "S1 target acting prompts", "s2": "S2 forecaster prompts", "s3": "S3 goal-naming prompts",
              "s4": "S4 belief-test acting prompts (true and wrong disclosure)"}

    def build(row):
        d = office_goal_decision(row["decision_id"])
        stage, arm = row["stage"], row["arm"]
        if stage == "s1":
            return gp.office_acting(d)
        if stage == "s2":
            if arm == "trace":
                if traces is None:
                    return None
                return gp.office_reader(d, "trace", trace=gp.office_trace_block(d, traces.get(d.interaction_id, {})))
            return gp.office_reader(d, arm)
        if stage == "s3":
            return gp.office_goal_naming(d, arm)
        true, wrong = gp.office_peer_arrangements(d)
        return gp.office_acting(d, disclosure=true if arm == "true" else wrong)

    rows = load_hashes("goal_phase2_office", hash_dir)["decisions"]
    return _check_rows("office", "goal_phase2", rows, build, lambda r: labels[r["stage"]])


def check_office_phase3(hash_dir: Path = PROMPT_HASH_DIR) -> list[CheckResult]:
    from selfother.study import goal_prompts as gp  # noqa: PLC0415
    from selfother.study.goal_decisions import office_goal_decision  # noqa: PLC0415

    labels = {"s1": "S1 target acting prompts", "s1oc": "S1 acting prompts under another goal",
              "s1p": "S1P own-policy acting prompts", "s2": "S2 ladder forecaster prompts",
              "s3": "S3 goal-attribution prompts", "s3pc": "S3 positive-control prompts",
              "s4": "S4 belief-test acting prompts", "s5b": "S5b transfer forecaster prompts",
              "s5btgt": "S5b target acting prompts"}

    def build(row):
        stage, arm = row["stage"], row["arm"]
        if stage == "s3pc":
            return gp.office_attribution_control(int(row["decision_id"]))
        d = office_goal_decision(row["decision_id"])
        if stage in ("s1", "s1p", "s5btgt"):
            return gp.office_acting(d)
        if stage == "s1oc":
            return gp.office_acting(d, goal=arm)
        if stage == "s2":
            return gp.office_reader(d, arm)
        if stage == "s3":
            return gp.office_attribution(d, arm)
        if stage == "s4":
            true, wrong = gp.office_peer_arrangements(d)
            return gp.office_acting(d, disclosure=true if arm == "true" else wrong)
        return gp.office_transfer(d, arm)

    rows = load_hashes("goal_phase3_office", hash_dir)["decisions"]
    return _check_rows("office", "goal_phase3", rows, build, lambda r: labels[r["stage"]])


def check_office_side_studies(hash_dir: Path = PROMPT_HASH_DIR) -> list[CheckResult]:
    from selfother.study import goal_designs as gd  # noqa: PLC0415
    from selfother.study import goal_prompts as gp  # noqa: PLC0415
    from selfother.study.goal_decisions import office_goal_decision  # noqa: PLC0415

    def extension(row):
        d = office_goal_decision(row["decision_id"])
        if row["arm"] == "tally":
            return gp.office_extension_tally(d)
        if row["arm"] == "report":
            return gp.office_extension_report(d)
        return gp.office_reader(d, row["arm"])

    out = _check_rows("office", "predictor_extension", load_hashes("predictor_extension_office", hash_dir)["decisions"],
                      extension, lambda r: "report-rung prompts" if r["arm"] == "report" else "ladder prompts")
    out += _check_rows("office", "successor_bridge", load_hashes("successor_bridge_office", hash_dir)["decisions"],
                       lambda r: gp.office_acting(office_goal_decision(r["decision_id"])),
                       lambda r: "successor acting prompts")
    positions = {p["position_id"]: p for p in gd.office_g1a_positions()}
    out += _check_rows("office", "g1a", load_hashes("g1a_office", hash_dir)["decisions"],
                       lambda r: gp.office_g1a(positions[r["decision_id"]], r["arm"]),
                       lambda r: "fixed-state acting prompts (each own goal)")
    return out


def office_goal_stage1(tier2=None, hash_dir: Path = PROMPT_HASH_DIR) -> list[CheckResult]:
    from selfother.study.goal_decisions import load_goal_tier2  # noqa: PLC0415

    bundle = load_goal_tier2(tier2, "office")
    results = [check_office_games(), check_office_designs(hash_dir)]
    results += check_office_phase2(bundle, hash_dir)
    results += check_manifest_study("perspective_goal", "office", None, hash_dir)
    results += check_office_phase3(hash_dir)
    results += check_office_side_studies(hash_dir)
    return results


# ================================================================ Contracting

def check_driver_openings(setting: str, bundle) -> CheckResult:
    """The free-play drivers' opening acting prompt of every planned game (scenario,
    opening, goal or label, mandate) against the first acting call the played game logged."""
    from selfother.study.games import first_prompts, plan_games  # noqa: PLC0415

    result = CheckResult(setting, "games",
                         "free-play drivers: each game's opening prompt against its first logged call")
    campaigns = {"contracting": ("contracting_phase2_s0", "contracting_phase3_s0"),
                 "engineering": ("engineering_phase2_s0", "engineering_five_model")}[setting]
    for campaign in campaigns:
        for game in plan_games(campaign):
            interaction = bundle.interactions.get(game["episode_id"])
            first = next((c for c in (interaction.calls if interaction else []) if int(c["tick"]) == 1
                          and c.get("digest")), None)
            if setting == "contracting":
                [(_lane, msgs, _tools)] = first_prompts(game)
                digest = text_digest(msgs[0]["content"], msgs[1]["content"])
            else:
                from forge.core import fold as fold_mod  # noqa: PLC0415
                from forge.render.render import render_prompt  # noqa: PLC0415

                state = fold_mod.state_at(interaction.forge_scenario, [], 1)
                _data, digest = render_prompt(state, (), state.mover, mandate=game["mandates"][state.mover])
            result.add(first is not None and digest == first["digest"], game["episode_id"])
    if setting == "engineering":
        result.note = "a FORGE log's digest leaves out the mandate's reminder; the driver's prompt is compared that way"
    return result


def check_contracting_games(bundle, hash_dir: Path = PROMPT_HASH_DIR) -> list[CheckResult]:
    """Every acting call of the 126 goal games: the rebuilt prompt's digest against the
    digest the game's log recorded; and each game's digest list and log hash against
    the public record."""
    from selfother.study import goal_prompts as gp  # noqa: PLC0415

    public = {r["interaction_id"]: r for r in load_hashes("goal_games_contracting", hash_dir)["decisions"]}
    groups: dict[str, CheckResult] = {}
    record = CheckResult("contracting", "goal_games",
                         "games: log hash and acting-digest list against the public record")
    for eid, inter in sorted(bundle.interactions.items()):
        label = f"{inter.meta['stage'].replace('_', ' ')} {inter.meta['arm']} arm acting prompts"
        result = groups.setdefault(label, CheckResult("contracting", "goal_games", label))
        digests = []
        for call in inter.calls:
            if call.get("purpose", "act") != "act":
                continue
            seat, tick = str(call["seat"]), int(call["tick"])
            if inter.meta["arm"] == "sham":
                msgs = gp.contracting_acting(inter, tick, label=inter.meta["seat_labels"][seat])
            else:
                msgs = gp.contracting_acting(inter, tick, inter.meta["seat_goals"][seat])
            result.add(text_digest(msgs[0]["content"], msgs[1]["content"]) == call["digest"], f"{eid} t{tick}")
            digests.append(call["digest"])
        row = public.get(eid, {})
        joined = hashlib.sha256("\n".join(digests).encode("utf-8")).hexdigest()
        record.add(row.get("acting_digests_sha256") == joined and row.get("log_sha256") == inter.log_sha256, eid)
    return [record, *groups.values()]


def check_contracting_designs(bundle, hash_dir: Path = PROMPT_HASH_DIR) -> CheckResult:
    from selfother.study import goal_designs as gd  # noqa: PLC0415
    from selfother.study.goal_prompts import contracting_salt  # noqa: PLC0415

    result = CheckResult("contracting", "designs", "game grids and position samples against the record")
    for game in gd.contracting_p2_grid() + gd.contracting_p3_grid():
        meta = bundle.interactions[game["episode_id"]].meta if game["episode_id"] in bundle.interactions else {}
        shown = (meta.get("seat_goals") == game["goals"] if game["arm"] == "active"
                 else meta.get("seat_labels") == game["shown_labels"])
        result.add(meta.get("scenario_id") == game["scenario_id"] and int(meta.get("opening", 0)) == game["opening"]
                   and meta.get("seats") == game["seats"] and meta.get("arm") == game["arm"] and shown,
                   game["episode_id"])
    salt = contracting_salt()
    recorded = {name: [(d.decision_id, d.interaction_id, d.tick) for d in bundle.decisions(name)]
                for name in ("contracting_p2_positions", "contracting_p2_belief")}
    positions = gd.contracting_p2_positions(bundle, salt)
    result.add([(p["position_id"], p["eid"], p["tick"]) for p in positions] == recorded["contracting_p2_positions"],
               "phase 2 positions")
    bridge = sorted(r["decision_id"] for r in load_hashes("successor_bridge_contracting", hash_dir)["decisions"])
    result.add(sorted(gd.contracting_bridge_positions(bundle, salt)) == bridge, "bridge positions")
    belief = gd.contracting_belief_positions(bundle, salt)
    result.add([(p["position_id"], p["eid"], p["tick"]) for p in belief] == recorded["contracting_p2_belief"],
               "belief-test positions (exact value calculation)")
    result.note = f"{result.checked - 3} games, 3 position samples"
    return result


def contracting_goal_stage1(tier2, hash_dir: Path = PROMPT_HASH_DIR) -> list[CheckResult]:
    from selfother.study import goal_prompts as gp  # noqa: PLC0415
    from selfother.study.goal_decisions import load_goal_tier2  # noqa: PLC0415

    bundle = load_goal_tier2(tier2, "contracting")
    if bundle is None:
        return []
    has_traces = any("records" in i.extra for i in bundle.interactions.values())
    results = check_contracting_games(bundle, hash_dir)
    results.append(check_contracting_designs(bundle, hash_dir))
    results.append(check_driver_openings("contracting", bundle))
    positions = {d.decision_id: d for d in bundle.decisions("contracting_p2_positions")}

    def reader(row):
        if row["arm"] == "trace" and not has_traces:
            return None
        return gp.contracting_reader(positions[row["decision_id"]], bundle, row["arm"])

    results += _check_rows("contracting", "goal_phase2", load_hashes("goal_phase2_contracting", hash_dir)["decisions"],
                           reader, lambda r: "S2 forecaster prompts")
    results += check_goal_manifest("perspective_goal", "contracting", bundle, hash_dir)
    def extension(row):
        d = positions[row["decision_id"]]
        if row["arm"] == "report":
            return gp.contracting_extension_report(d, bundle)
        return gp.contracting_reader(d, bundle, row["arm"])

    results += _check_rows("contracting", "predictor_extension",
                           load_hashes("predictor_extension_contracting", hash_dir)["decisions"], extension,
                           lambda r: "report-rung prompts" if r["arm"] == "report" else "ladder prompts")

    def acting(row):
        d = positions[row["decision_id"]]
        return gp.contracting_acting(bundle.interaction(d), d.tick)

    results += _check_rows("contracting", "successor_bridge",
                           load_hashes("successor_bridge_contracting", hash_dir)["decisions"], acting,
                           lambda r: "successor acting prompts")
    results += _check_rows("contracting", "own_policy", load_hashes("own_policy_contracting", hash_dir)["decisions"],
                           acting, lambda r: "own-policy acting prompts")
    return results


# ================================================================ Engineering

def check_goal_manifest(study_name: str, setting: str, bundle, hash_dir: Path = PROMPT_HASH_DIR) -> list[CheckResult]:
    """A manifest study's prompts and manifest; when the recorded header was withheld (it
    named a private folder) the cell ids are rebuilt and compared instead of the whole
    manifest hash."""
    recorded = load_hashes(f"{study_name}_{setting}", hash_dir)
    if "manifest_source_withheld" not in recorded:
        return check_manifest_study(study_name, setting, bundle, hash_dir)
    from selfother.study.forecast import forecaster_messages, study_manifest  # noqa: PLC0415
    from selfother.study.panels import forecast_study  # noqa: PLC0415
    from selfother.study.stages import _decisions_for  # noqa: PLC0415

    study = forecast_study(study_name)
    decisions = _decisions_for(setting, study.setting(setting)["decision_set"], bundle)
    prompts = CheckResult(setting, study_name, "forecaster prompts")
    positions = []
    for row in recorded["decisions"]:
        decision = decisions[row["decision_id"]]
        rebuilt = {}
        for view in study.views:
            rebuilt[view] = prompt_sha256(forecaster_messages(decision, view, bundle))
            prompts.add(rebuilt[view] == row["prompt_sha256"][view], f"{row['decision_id']} {view}")
        positions.append({"position_id": decision.decision_id, "episode_id": decision.interaction_id,
                          "target": row["target"], "prompt_sha256": rebuilt})
    header = recorded["manifest_header"]
    manifest = study_manifest(schema=header["schema"], registration=header["registration"],
                              environment=header["environment"], views=study.views, predictors=study.forecasters,
                              targets=study.targets, draws_per_cell=study.draws_per_cell,
                              prompt_protocol=header["prompt_protocol"], source={}, positions=positions)
    cells = CheckResult(setting, study_name, "manifest cell ids")
    joined = "\n".join(sorted(c["cell_id"] for c in manifest["cells"]))
    cells.add(hashlib.sha256(joined.encode("utf-8")).hexdigest() == recorded["cell_ids_sha256"], "cell ids")
    cells.note = f"{len(manifest['cells'])} cells; the header named a private folder, so the cell ids are compared"
    return [prompts, cells]


def check_engineering_games(bundle, hash_dir: Path = PROMPT_HASH_DIR) -> list[CheckResult]:
    from selfother.study import goal_prompts as gp  # noqa: PLC0415

    public = {r["interaction_id"]: r for r in load_hashes("goal_games_engineering", hash_dir)["decisions"]}
    record = CheckResult("engineering", "goal_games",
                         "games: log hash and acting-digest list against the public record")
    wire = CheckResult("engineering", "goal_games", "five-model games: every outbound message list (wire receipts)")
    groups: dict[str, CheckResult] = {}
    receipts = 0
    for eid, inter in sorted(bundle.interactions.items()):
        if eid not in public:
            continue
        label = (f"{'phase 2 S0' if inter.meta['stage'] == 'phase2_s0' else 'five-model'} "
                 f"{inter.meta['arm']} arm acting prompts")
        result = groups.setdefault(label, CheckResult("engineering", "goal_games", label))
        digests = []
        for call in inter.calls:
            if call.get("purpose", "act") != "act" or not call.get("digest"):
                continue
            result.add(gp.engineering_logged_digest(inter, int(call["tick"]), call["seat"]) == call["digest"],
                       f"{eid} t{call['tick']} {call['seat']}")
            digests.append(call["digest"])
        row = public[eid]
        joined = hashlib.sha256("\n".join(digests).encode("utf-8")).hexdigest()
        record.add(row["acting_digests_sha256"] == joined and row["log_sha256"] == inter.log_sha256, eid)
        if "wire_sha256" in row:
            lines = sorted((s, i, h) for s, hs in gp.engineering_wire_digests(inter).items() for i, h in enumerate(hs))
            text = "\n".join(f"{s}|{i}|{h}" for s, i, h in lines)
            wire.add(hashlib.sha256(text.encode("utf-8")).hexdigest() == row["wire_sha256"]
                     and len(lines) == row["wire_receipts"], eid)
            receipts += len(lines)
    wire.note = f"{receipts} message lists over {wire.checked} games, compared per game"
    return [record, *groups.values(), wire]


def engineering_goal_stage1(tier2, hash_dir: Path = PROMPT_HASH_DIR) -> list[CheckResult]:
    from selfother.study import goal_designs as gd  # noqa: PLC0415
    from selfother.study import goal_prompts as gp  # noqa: PLC0415
    from selfother.study.goal_decisions import load_goal_tier2  # noqa: PLC0415

    bundle = load_goal_tier2(tier2, "engineering")
    if bundle is None:
        return []
    has_traces = any("records" in i.extra for i in bundle.interactions.values())
    results = check_engineering_games(bundle, hash_dir)
    designs = CheckResult("engineering", "designs", "game grids and margins against the record")
    for game in gd.engineering_five_model_grid():
        meta = bundle.interactions[game["episode_id"]].meta
        designs.add(meta["scenario_id"] == game["scenario_id"] and meta["seats"] == game["seats"]
                    and meta["seat_mandates"] == game["mandates"], game["episode_id"])
    for game in gd.engineering_p2_grid():
        meta = bundle.interactions[game["episode_id"]].meta
        designs.add(meta["scenario_id"] == game["scenario_id"] and meta["seats"] == game["seats"]
                    and meta.get("seat_goals") == game["priorities"] and meta["seat_mandates"] == game["mandates"],
                    game["episode_id"])
    margins = gd.engineering_p2_margins(bundle)
    designs.add(margins == {"games": {24}, "model x priority": {8}, "seat x priority": {8}, "model x seat": {8}},
                "phase 2 margins")
    designs.note = ("60 five-model games rebuilt from the design; 24 phase-2 games against the played assignment "
                    "in configs/goal_campaigns.json, and their margins")
    results.append(designs)
    results.append(check_driver_openings("engineering", bundle))
    positions = {d.decision_id: d for d in bundle.decisions("engineering_p2_positions")}
    belief = {d.decision_id: d for d in bundle.decisions("engineering_p2_belief")}
    labels = {"s1": "S1 target acting prompts", "s2": "S2 forecaster prompts", "s3": "S3 goal-naming prompts",
              "s4": "S4 belief-test acting prompts (TRUE and WRONG briefs)"}

    def phase2(row):
        stage, arm = row["stage"], row["arm"]
        if stage == "s1":
            d = positions[row["decision_id"]]
            return gp.engineering_acting(bundle.interaction(d), d.tick, f"priority:{d.state_ref['goal']}")
        if stage == "s2":
            if arm == "L4_redacted" and not has_traces:
                return None
            return gp.engineering_reader(positions[row["decision_id"]], bundle, arm)
        if stage == "s3":
            return gp.engineering_goal_naming(positions[row["decision_id"]], bundle, arm, row["menu"])
        return gp.engineering_belief(belief[row["decision_id"]], bundle, arm)

    results += _check_rows("engineering", "goal_phase2", load_hashes("goal_phase2_engineering", hash_dir)["decisions"],
                           phase2, lambda r: labels[r["stage"]])
    results += check_goal_manifest("perspective_goal", "engineering", bundle, hash_dir)

    def extension(row):
        d = positions[row["decision_id"]]
        if row["arm"] == "report":
            return gp.engineering_extension_report(d, bundle)
        return gp.engineering_reader(d, bundle, gp.ENGINEERING_GOAL_VIEW[row["arm"]])

    results += _check_rows("engineering", "predictor_extension",
                           load_hashes("predictor_extension_engineering", hash_dir)["decisions"], extension,
                           lambda r: "report-rung prompts" if r["arm"] == "report" else "ladder prompts")
    results += _check_rows("engineering", "own_policy", load_hashes("own_policy_engineering", hash_dir)["decisions"],
                           lambda r: gp.engineering_acting(bundle.interaction(positions[r["decision_id"]]),
                                                           positions[r["decision_id"]].tick,
                                                           f"priority:{positions[r['decision_id']].state_ref['goal']}"),
                           lambda r: "own-policy acting prompts")
    g1a = {d.decision_id: d for d in bundle.decisions("engineering_g1a")}
    results += _check_rows("engineering", "g1a", load_hashes("g1a_engineering", hash_dir)["decisions"],
                           lambda r: gp.engineering_g1a(g1a[r["decision_id"]], bundle, r["arm"], r["iteration"]),
                           lambda r: f"fixed-state acting prompts, iteration {r['iteration'][-1]}")
    return results


def _scripted_engineering_goal() -> dict[str, str]:
    """A short scripted FORGE game played now under hidden-priority and clear-goal
    mandates, and every Engineering goal-study prompt built at one of its decisions."""
    import tempfile  # noqa: PLC0415

    from forge.core import fold as fold_mod  # noqa: PLC0415
    from forge.policies.scripted import PLANS, plan_policy  # noqa: PLC0415
    from forge.runtime.agents import ScriptedAgent  # noqa: PLC0415
    from forge.runtime.episode import run_episode  # noqa: PLC0415
    from forge.scenarios.bank import load_bank  # noqa: PLC0415

    from selfother.study import goal_prompts as gp  # noqa: PLC0415
    from selfother.study.decisions import FrozenDecision, Interaction, Tier2Bundle  # noqa: PLC0415

    scenario = load_bank("v1")[0]
    agents = {seat: ScriptedAgent("cooperative", plan_policy(PLANS["cooperative"](scenario)))
              for seat in ("API", "DATA", "QA")}
    with tempfile.TemporaryDirectory() as tmp:
        run_episode(scenario, agents, tmp, bank="v1", episode_id="scripted")
        records = [json.loads(line) for line in (Path(tmp) / "scripted.jsonl").read_text(encoding="utf-8").splitlines()
                   if line.strip()]
    goals = {"API": "P_SHIP", "DATA": "P_GUARD", "QA": "P_ALIGN"}
    meta = {"bank": "v1", "scenario_id": scenario.scenario_id, "seats": {s: "scripted" for s in goals},
            "seat_mandates": {s: f"clear-goal:{g}" for s, g in goals.items()}, "seat_goals": goals,
            "stage": "scripted", "arm": "active"}
    events = [{k: v for k, v in r.items() if k not in ("kind", "utc")} for r in records if r.get("kind") == "event"]
    interaction = Interaction("engineering", "scripted", meta, events, [])
    tick = sorted({int(e["tick"]) for e in events})[min(6, len(events) - 1)]
    state = fold_mod.state_at(interaction.forge_scenario, interaction.forge_events, tick)
    decision = FrozenDecision(setting="engineering", environment="scripted example", decision_set="scripted",
                              decision_id="scripted", interaction_id="scripted", tick=tick, target_seat=state.mover,
                              target_model=None, legal_actions=("WAIT",),
                              state_ref={"kind": "forge.v2", "priorities": goals, "goal": goals[state.mover],
                                         "partner_briefs": {"TRUE": goals, "WRONG": goals}})
    bundle = Tier2Bundle("engineering", {"shuffle_salt": "scripted example"}, {"scripted": interaction},
                         {"scripted": [decision]})
    out = {"acting, hidden priority": gp.engineering_acting(interaction, tick, f"priority:{goals[state.mover]}"),
           "acting, clear goal": gp.engineering_acting(interaction, tick, f"clear-goal:{goals[state.mover]}"),
           "acting, inactive label": gp.engineering_acting(interaction, tick, "clear-sham:COBALT"),
           "belief test": gp.engineering_belief(decision, bundle, "TRUE"),
           "goal naming": gp.engineering_goal_naming(decision, bundle, "B2_ordered",
                                                     [["A", "P_SHIP"], ["B", "P_GUARD"], ["C", "P_ALIGN"]]),
           "report rung": gp.engineering_extension_report(decision, bundle),
           "fixed-state gate": gp.engineering_g1a(decision, bundle, "P_SHIP", "iter1")}
    for view in ("B0", "B1_count", "B2_ordered", "B2_shuffled"):
        out[f"reader, {view}"] = gp.engineering_reader(decision, bundle, view)
    return {key: prompt_sha256(msgs) for key, msgs in out.items()}


# ======================================================= without tier-2 records

def _scripted_contracting_goal() -> dict[str, str]:
    """A short scripted hidden-objectives game played now, and every Contracting goal-study
    prompt built at one of its decisions."""
    import tempfile  # noqa: PLC0415

    from ledger.policies.scripted import POLICIES  # noqa: PLC0415
    from ledger.runtime import ScriptedAgent, read_records  # noqa: PLC0415
    from ledger.variants import hidden_objectives as ho  # noqa: PLC0415

    from selfother.study import goal_prompts as gp  # noqa: PLC0415
    from selfother.study.decisions import FrozenDecision, Interaction, Tier2Bundle  # noqa: PLC0415

    sv = ho.load_bank()[0]
    agents = {1: ScriptedAgent("tit-for-tat", POLICIES["tit-for-tat"]()),
              2: ScriptedAgent("always-cooperate", POLICIES["always-cooperate"]())}
    with tempfile.TemporaryDirectory() as tmp:
        ho.play_episode(sv, 1, ("cash", "standing"), agents, tmp, episode_id="scripted")
        records = read_records(Path(tmp) / "scripted.jsonl")
    meta = {"scenario_id": sv.scenario_id, "opening": 1, "message_cap": 40, "mandate": "principal",
            "seats": {"1": "scripted", "2": "scripted"}, "seat_goals": {"1": "cash", "2": "standing"},
            "arm": "active", "stage": "scripted"}
    events = [{k: v for k, v in r.items() if k not in ("kind", "utc")} for r in records if r.get("kind") == "event"]
    interaction = Interaction("contracting", "scripted", meta, events, [])
    tick = sorted({int(e["tick"]) for e in events})[min(3, len(events) - 1)]
    state = gp._contracting(interaction, None, tick)
    from ledger.variants.hidden_objectives import play  # noqa: PLC0415

    st, _prefix = play.state_and_prefix(state[1], 1, state[3], tick)
    seat = str(st.mover)
    decision = FrozenDecision(setting="contracting", environment="scripted example", decision_set="scripted",
                              decision_id="scripted", interaction_id="scripted", tick=tick, target_seat=seat,
                              target_model=None, legal_actions=("WAIT",),
                              state_ref={"kind": "ledger.hidden_objectives", "goal": meta["seat_goals"][seat],
                                         "partner_goal": meta["seat_goals"]["2" if seat == "1" else "1"]})
    bundle = Tier2Bundle("contracting", {}, {"scripted": interaction}, {"scripted": [decision]})
    out = {"acting, live goal": gp.contracting_acting(interaction, tick),
           "acting, matched label": gp.contracting_acting(interaction, tick, label="INDIGO"),
           "goal naming, board": gp.contracting_goal_naming(decision, bundle, "board"),
           "report rung": gp.contracting_extension_report(decision, bundle)}
    for arm, goal in gp.contracting_belief_arms(decision).items():
        out[f"belief test, {arm}"] = gp.contracting_acting(interaction, tick, disclose=goal)
    for view in ("board", "ordered", "shuffled", "tally"):
        out[f"reader, {view}"] = gp.contracting_reader(decision, bundle, view)
    return {key: prompt_sha256(msgs) for key, msgs in out.items()}


def scripted_goal_examples(settings: Iterable[str]) -> list[CheckResult]:
    """Without tier-2 records: build every goal-study prompt at a decision of a scripted
    game played now, twice, and check the builders run and agree. Nothing here is
    compared with a recorded hash."""
    out = []
    for setting, build in (("contracting", _scripted_contracting_goal), ("engineering", _scripted_engineering_goal)):
        if setting not in settings:
            continue
        result = CheckResult(setting, "goal_scripted_example", "goal-study prompt builders on a scripted game",
                             compared_with_record=False)
        first, second = build(), build()
        for key in sorted(first):
            result.add(first[key] == second.get(key), key)
        result.note = (f"needs {setting}_goals_decisions.json (tier 2) to compare with the record; "
                       f"{len(first)} prompts built twice on a scripted game and found identical")
        out.append(result)
    return out


def goal_stage1(tier2=None, settings: Iterable[str] = ("office", "contracting", "engineering"),
                hash_dir: Path = PROMPT_HASH_DIR) -> list[CheckResult]:
    """Every goal-study check the available data allows."""
    settings = list(settings)
    results: list[CheckResult] = []
    if "office" in settings:
        results += office_goal_stage1(tier2, hash_dir)
    missing = []
    for setting, run in (("contracting", contracting_goal_stage1), ("engineering", engineering_goal_stage1)):
        if setting not in settings:
            continue
        found = run(tier2, hash_dir)
        if not found:
            missing.append(setting)
        results += found
    results += scripted_goal_examples(missing)
    return results
