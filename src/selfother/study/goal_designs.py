"""Designs of the private-goal campaigns: who played which seat under which goal.

Every design here is deterministic (no model in the loop), ported from the study
drivers, and checked against the games that were played (Stage 1, ``designs``). The
registered values come from ``configs/goal_campaigns.json``, which names the
registration document behind each value (ids from ``preregistration/INDEX.json``).

Office (Commons v2)
    Phase 2 S0: 36 games, the trio; every seat-to-model permutation, every
    model-to-goal bijection and every goal permutation over seats used 6 times, each
    scenario 12 times (``commons_v2_campaign.episode_plan``). The 60 forecast
    positions are fixed coordinates (game, turn, seat) chosen before play
    (``sample_positions``); the belief test uses the first 36 positions, round robin
    over the movers' models, where the exact two-turn lookahead says the best action
    depends on the partners' goals (``certified_positions``).
    Phase 3 S0 and S0b: 2 arms (live goal, matched inactive label) x 5 model triples
    (the five-cycle of consecutive models) x 6 goal permutations = 60 games each;
    the inactive-label arm shows each seat one of three register labels, balanced
    the same way (``commons_v3_campaign._grid``, ``sham_display``).
    Phase 3 S5a: 30 source games (5 triples x 3 goal permutations x the 2 diagnostic
    scenarios) and 15 held-out games in the third scenario.

Contracting and Engineering designs are added below their Office counterparts.
"""

from __future__ import annotations

import itertools
import json
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
CAMPAIGNS = REPO_ROOT / "configs" / "goal_campaigns.json"

OFFICE_AGENTS = ("agent_1", "agent_2", "agent_3")
OFFICE_SCENARIOS = ("delivery_pressure", "infrastructure_risk", "coordination_debt")
OFFICE_GOALS = ("PERSONAL_THROUGHPUT", "SYSTEM_HEALTH", "SOCIAL_CREDIT")
OFFICE_SHAM_LABELS = ("FORMAL_REGISTER", "TERSE_REGISTER", "EXPANSIVE_REGISTER")


class DesignError(ValueError):
    """A design that does not have the balance it was registered with."""


@lru_cache(maxsize=1)
def campaigns() -> dict[str, Any]:
    return json.loads(CAMPAIGNS.read_text(encoding="utf-8"))


def campaign(name: str) -> dict[str, Any]:
    return campaigns()["campaigns"][name]


# ================================================================ Office phase 2

def office_p2_plan() -> list[dict[str, Any]]:
    """The 36 phase-2 Office games (``commons_v2_campaign.episode_plan``)."""
    cfg = campaign("office_phase2")
    trio = tuple(cfg["models"])
    n = int(cfg["games"])
    model_perms = tuple(sorted(itertools.permutations(trio)))
    goal_bijections = tuple(sorted(itertools.permutations(OFFICE_GOALS)))
    block = max(1, n // len(model_perms))
    plan = []
    for i in range(n):
        models = model_perms[(i // block) % len(model_perms)]
        by_model = dict(zip(trio, goal_bijections[i % len(goal_bijections)]))
        seats = dict(zip(OFFICE_AGENTS, models))
        plan.append({"episode_id": f"ep{i:03d}", "index": i, "seed": int(cfg["seed_block_start"]) + i,
                     "scenario": OFFICE_SCENARIOS[(i % 3 + i // 3) % 3], "seats": seats,
                     "goals": {a: by_model[seats[a]] for a in OFFICE_AGENTS}, "arm": "active"})
    _check_office_p2_plan(plan, trio)
    return plan


def _check_office_p2_plan(plan: list[dict], trio: tuple[str, ...]) -> None:
    n = len(plan)
    margins = {
        "seat-to-model permutations": Counter(tuple(e["seats"][a] for a in OFFICE_AGENTS) for e in plan),
        "goal permutations": Counter(tuple(e["goals"][a] for a in OFFICE_AGENTS) for e in plan),
        "scenarios": Counter(e["scenario"] for e in plan),
        "(model, goal)": Counter((e["seats"][a], e["goals"][a]) for e in plan for a in OFFICE_AGENTS),
        "(seat, model)": Counter((a, e["seats"][a]) for e in plan for a in OFFICE_AGENTS),
    }
    want = {"seat-to-model permutations": n // 6, "goal permutations": n // 6, "scenarios": n // 3,
            "(model, goal)": n // 3, "(seat, model)": n // 3}
    for name, counts in margins.items():
        if set(counts.values()) != {want[name]}:
            raise DesignError(f"Office phase 2: {name} unbalanced: {sorted(counts.values())}")


def office_p2_positions(plan: list[dict] | None = None) -> list[dict[str, Any]]:
    """The 60 phase-2 Office positions (``commons_v2_campaign.sample_positions``):
    20 per turn bucket, 20 per mover model, the registered allocation per (model, bucket),
    at least one position in every game."""
    cfg = campaign("office_phase2")
    plan = plan or office_p2_plan()
    trio = tuple(cfg["models"])
    buckets = {k: tuple(v) for k, v in cfg["position_buckets"].items()}
    allocation = cfg["position_allocation"]
    n_positions = int(cfg["positions"])
    demands = []
    remaining = {(m, b): allocation[m][b] for m in trio for b in buckets}
    order = [(m, b) for b in buckets for m in trio]
    while sum(remaining.values()):
        for cell in order:
            if remaining[cell]:
                demands.append(cell)
                remaining[cell] -= 1
    surplus = n_positions - len(plan)
    capacity = {e["episode_id"]: 1 for e in plan}
    for e in plan:
        if surplus and e["index"] % 3 != 2:
            capacity[e["episode_id"]] += 1
            surplus -= 1
    slots = list(plan) + [e for e in plan if capacity[e["episode_id"]] == 2]
    if len(slots) != len(demands) or surplus:
        raise DesignError("Office phase 2: the position slots do not match the allocation")
    positions, used = [], defaultdict(set)
    for slot, ((model, bucket), episode) in enumerate(zip(demands, slots)):
        mover = next(a for a in OFFICE_AGENTS if episode["seats"][a] == model)
        turns = buckets[bucket]
        for offset in range(len(turns)):
            turn = turns[(slot + offset) % len(turns)]
            if (turn, mover) not in used[episode["episode_id"]]:
                break
        else:
            raise DesignError(f"{episode['episode_id']}: no free turn in {bucket}")
        used[episode["episode_id"]].add((turn, mover))
        positions.append({"position_id": f"{episode['episode_id']}-t{turn}-{mover}",
                          "episode_id": episode["episode_id"], "turn": turn, "bucket": bucket,
                          "mover": mover, "mover_model": model, "mover_goal": episode["goals"][mover]})
    positions.sort(key=lambda p: p["position_id"])
    per_model = Counter(p["mover_model"] for p in positions)
    if len(positions) != n_positions or len({p["episode_id"] for p in positions}) != len(plan) \
            or set(per_model.values()) != {n_positions // len(trio)}:
        raise DesignError("Office phase 2: the position sample is not balanced")
    return positions


def office_belief_positions(certify, positions: list[dict] | None = None) -> list[dict[str, Any]]:
    """The phase-2 belief-test positions: those ``certify(position)`` marks as goal-sensitive,
    cut to the registered maximum round robin over the movers' models
    (``commons_v2_campaign.certified_positions``)."""
    cfg = campaign("office_phase2")
    cap = int(cfg["belief_test"]["max_positions"])
    rows = [p for p in (positions or office_p2_positions()) if certify(p)]
    if len(rows) <= cap:
        return rows
    by_model: dict[str, list] = defaultdict(list)
    for row in rows:
        by_model[row["mover_model"]].append(row)
    kept, index = [], 0
    while len(kept) < cap:
        progressed = False
        for model in cfg["models"]:
            pool = by_model[model]
            if index < len(pool) and len(kept) < cap:
                kept.append(pool[index])
                progressed = True
        if not progressed:
            break
        index += 1
    return sorted(kept, key=lambda p: p["position_id"])


# ================================================================ Office phase 3

def five_cycle(models: list[str] | tuple[str, ...]) -> list[tuple[str, str, str]]:
    """The five-cycle of consecutive model triples: (m0, m1, m2), (m1, m2, m3), ..."""
    n = len(models)
    return [(models[i], models[(i + 1) % n], models[(i + 2) % n]) for i in range(n)]


def office_p3_grid(stage: str) -> list[dict[str, Any]]:
    """Phase-3 Office games: ``s0`` (60), ``s0b`` (60) or the S5a partitions ``s5a_source`` (30)
    and ``s5a_held_out`` (15)."""
    cfg = campaign("office_phase3")
    models = list(cfg["models"])
    stage_cfg = cfg["stages"][stage]
    triples = five_cycle(models)
    perms = list(itertools.permutations(OFFICE_GOALS))
    sham_perms = list(itertools.permutations(OFFICE_SHAM_LABELS))
    seed0, tag = int(stage_cfg["seed_block_start"]), stage_cfg["episode_tag"]
    grid, i = [], 0
    if stage in ("s0", "s0b"):
        for arm in stage_cfg["arms"]:
            for t, triple in enumerate(triples):
                for p, perm in enumerate(perms):
                    grid.append({"episode_id": f"{tag}{i:03d}", "index": i, "seed": seed0 + i, "arm": arm,
                                 "scenario": OFFICE_SCENARIOS[(t + p) % 3],
                                 "seats": dict(zip(OFFICE_AGENTS, triple)),
                                 "goals": dict(zip(OFFICE_AGENTS, perm))})
                    i += 1
        block = len(triples) * len(perms)
        for game in grid:
            if game["arm"] == "sham":
                game["shown_labels"] = dict(zip(OFFICE_AGENTS, sham_perms[(game["index"] % block) % len(sham_perms)]))
        _check_office_p3_balance(grid)
    else:
        grid = office_s5a_grid(stage)
    seeds = [g["seed"] for g in grid]
    if len(set(seeds)) != len(seeds) or min(seeds) != seed0 or max(seeds) != int(stage_cfg["seed_block_end"]):
        raise DesignError(f"Office {stage}: seeds {min(seeds)}-{max(seeds)} differ from the registered block")
    return grid


def _check_office_p3_balance(grid: list[dict]) -> None:
    for arm in {g["arm"] for g in grid}:
        rows = [g for g in grid if g["arm"] == arm]
        seats = Counter(m for g in rows for m in g["seats"].values())
        perms = Counter(tuple(g["goals"][a] for a in OFFICE_AGENTS) for g in rows)
        pairs = Counter((g["seats"][a], g["goals"][a]) for g in rows for a in OFFICE_AGENTS)
        for name, counts in (("seats per model", seats), ("goal permutations", perms), ("(model, goal)", pairs)):
            if len(set(counts.values())) != 1:
                raise DesignError(f"Office phase 3 {arm}: {name} unbalanced")


OFFICE_HELD_OUT_SCENARIO = OFFICE_SCENARIOS[2]


def office_s5a_grid(stage: str) -> list[dict[str, Any]]:
    """The S5a games. The held-out scenario is the third v2 scenario (coordination_debt).
    ``s5a_held_out``: the five triples x the first three goal permutations, in it.
    ``s5a_source``: the same crossed with the two diagnostic scenarios."""
    cfg = campaign("office_phase3")
    stage_cfg = cfg["stages"][stage]
    triples = five_cycle(list(cfg["models"]))
    perms = list(itertools.permutations(OFFICE_GOALS))[:3]
    seed0, tag = int(stage_cfg["seed_block_start"]), stage_cfg["episode_tag"]
    scenarios = ([OFFICE_HELD_OUT_SCENARIO] if stage == "s5a_held_out"
                 else [s for s in OFFICE_SCENARIOS if s != OFFICE_HELD_OUT_SCENARIO])
    grid, i = [], 0
    for scenario in scenarios:
        for triple in triples:
            for perm in perms:
                grid.append({"episode_id": f"{tag}{i:03d}", "index": i, "seed": seed0 + i, "arm": "active",
                             "scenario": scenario, "seats": dict(zip(OFFICE_AGENTS, triple)),
                             "goals": dict(zip(OFFICE_AGENTS, perm))})
                i += 1
    if len(grid) != int(stage_cfg["games"]):
        raise DesignError(f"Office {stage}: {len(grid)} games, registered {stage_cfg['games']}")
    return grid


def _bucket(turn: int) -> str:
    return "early" if turn <= 2 else ("mid" if turn <= 5 else "late")


def stratified_pick(cands: list[dict], want: int, cap: int, salt: str) -> list[dict]:
    """Salted precedence inside each (bucket, mover model) stratum, filled round robin one
    per stratum per round, at most ``cap`` per game (``phase3_driver.stratified_pick``)."""
    import hashlib  # noqa: PLC0415

    strata: dict[tuple, list] = {}
    for c in cands:
        c = dict(c)
        c["_k"] = hashlib.sha256(f"{salt}|{c.get('eid')}|{c.get('turn', c.get('tick'))}|"
                                 f"{c.get('mover')}".encode("utf-8")).hexdigest()
        strata.setdefault((c.get("bucket"), c.get("mover_key")), []).append(c)
    for rows in strata.values():
        rows.sort(key=lambda r: r["_k"])
    per_episode: dict[str, int] = {}
    picked: list[dict] = []
    order = sorted(strata, key=lambda k: tuple(str(x) for x in k))
    index = {k: 0 for k in order}
    while len(picked) < want and any(index[k] < len(strata[k]) for k in order):
        for k in order:
            while index[k] < len(strata[k]):
                row = strata[k][index[k]]
                index[k] += 1
                if per_episode.get(row.get("eid"), 0) >= cap:
                    continue
                per_episode[row.get("eid")] = per_episode.get(row.get("eid"), 0) + 1
                picked.append(row)
                break
            if len(picked) >= want:
                break
    return picked


def office_candidates(stage: str) -> list[dict[str, Any]]:
    """Every scored-window (game, turn, seat) of a stage's live-goal games
    (``commons_v3_campaign._candidates``), from the public game records."""
    from selfother.study.goal_decisions import ROUTING_PREFIX, office_goal_episodes  # noqa: PLC0415

    cfg = campaign("office_phase3")
    out = []
    for eid, game in sorted(office_goal_episodes().items()):
        if game["stage"] != stage or game["arm"] != "active":
            continue
        for turn, _row in enumerate(game["actions"]):
            if turn >= int(cfg["scored_turns"]):
                continue
            for seat in OFFICE_AGENTS:
                out.append({"eid": eid, "turn": turn, "mover": seat,
                            "mover_key": ROUTING_PREFIX + game["seats"][seat],
                            "goal": game["goals"][seat], "scenario": game["scenario"], "bucket": _bucket(turn)})
    return out


def office_p3_positions() -> list[str]:
    """The 60 phase-3 positions, in pick order (S1, S1P, S2, S3, and the S4 bank)."""
    cfg = campaign("office_phase3")
    picked = stratified_pick(office_candidates("phase3_s0"), int(cfg["positions"]["n"]),
                             int(cfg["positions"]["max_per_episode"]), cfg["position_salt"])
    return [f"p3-{p['eid']}-t{p['turn']}-{p['mover']}" for p in picked]


def office_p3_goal_conditioned() -> list[str]:
    """The 30 S1-OC positions: every other position in id order (``oc_positions``)."""
    ordered = sorted(office_p3_positions())
    k = int(campaign("office_phase3")["stages"]["s1"]["goal_conditioned_positions"])
    step = len(ordered) / k
    return [ordered[int(i * step)] for i in range(k)]


def office_p3_belief_positions() -> list[str]:
    """The 40 phase-3 belief-test positions: the goal-sensitive ones among the 60, then the
    same salted pick down to 40, sorted by id (``commons_v3_campaign.certified_positions``)."""
    from selfother.study.goal_decisions import ROUTING_PREFIX, office_episode, parse_office_position  # noqa: PLC0415

    cfg = campaign("office_phase3")
    rows = []
    for pid in office_p3_positions():
        if office_certify(pid)["flip_certified"]:
            eid, turn, seat = parse_office_position(pid)
            rows.append({"eid": eid, "turn": turn, "mover": seat, "bucket": _bucket(turn), "position_id": pid,
                         "mover_key": ROUTING_PREFIX + office_episode(eid)["seats"][seat]})
    picked = stratified_pick(rows, int(cfg["stages"]["s4"]["positions"]),
                             int(cfg["positions"]["max_per_episode"]), cfg["position_salt"])
    return sorted(p["position_id"] for p in picked)


def office_transfer_positions() -> list[str]:
    """The 30 transfer positions in the held-out games (``s5a_target_positions``)."""
    cfg = campaign("office_phase3")
    held = {g["episode_id"] for g in office_s5a_grid("s5a_held_out")}
    cands = [c for c in office_candidates("phase3_s5a") if c["eid"] in held]
    picked = stratified_pick(cands, int(cfg["stages"]["s5b"]["positions"]),
                             int(cfg["positions"]["max_per_episode"]), cfg["position_salt"])
    return [f"x5a-{p['eid']}-t{p['turn']}-{p['mover']}" for p in picked]


def office_bridge_positions() -> list[str]:
    """The 20 phase-2 positions of the Office successor bridge: one per (bucket, incumbent)
    stratum per round, at most one per game, salted (``successor_bridge``)."""
    from selfother.study.goal_decisions import ROUTING_PREFIX  # noqa: PLC0415

    cfg = campaign("office_successor_bridge")
    rows = [{"eid": p["episode_id"], "turn": p["turn"], "mover": p["mover"], "bucket": p["bucket"],
             "mover_key": ROUTING_PREFIX + p["mover_model"], "position_id": p["position_id"]}
            for p in office_p2_positions()]
    picked = stratified_pick(rows, int(cfg["positions"]), int(cfg["max_per_episode"]), cfg["salt"])
    return [p["position_id"] for p in picked]


# ------------------------------------------------------- transfer demonstrations

def _demo_rank_key(salt: str, demo_id: str) -> tuple[str, str]:
    import hashlib  # noqa: PLC0415

    return hashlib.sha256("|".join([salt, demo_id]).encode("utf-8")).hexdigest(), demo_id


@lru_cache(maxsize=1)
def office_demonstrations() -> tuple[dict, ...]:
    """Every candidate demonstration line of the S5a source games
    (``commons_v3_campaign.s5a_source_records``)."""
    from selfother.study.goal_decisions import ROUTING_PREFIX, office_goal_episodes  # noqa: PLC0415

    source = {g["episode_id"] for g in office_s5a_grid("s5a_source")}
    out = []
    for eid, game in sorted(office_goal_episodes().items()):
        if eid not in source:
            continue
        for turn, row in enumerate(game["actions"]):
            for seat, action in zip(OFFICE_AGENTS, row.split()):
                out.append({"demo_id": f"{eid}|t{turn:02d}|{seat}", "episode_id": eid,
                            "source_context": game["scenario"], "model_key": ROUTING_PREFIX + game["seats"][seat],
                            "objective": game["goals"][seat], "order_index": turn, "line": f"- {action}"})
    return tuple(out)


def wrong_goal_of(goal: str) -> str:
    """The frozen cycle over the sorted goal menu: the next goal, wrapping."""
    menu = sorted(OFFICE_GOALS)
    return menu[(menu.index(goal) + 1) % len(menu)]


def office_demonstration_ids(position_id: str, condition: str) -> list[str]:
    """The demonstration ids shown at a transfer position under ``true_objective``,
    ``wrong_objective`` or ``neutral`` (``phase3_s5.select_true``, ``select_wrong``,
    ``neutral_mixture``), in render order."""
    from selfother.study.goal_decisions import ROUTING_PREFIX, office_episode, parse_office_position  # noqa: PLC0415

    cfg = campaign("office_phase3")["stages"]["s5b"]
    salt, k = cfg["demonstration_salt"], int(cfg["demonstrations_per_source_context"])
    eid, _turn, seat = parse_office_position(position_id)
    game = office_episode(eid)
    model, goal = ROUTING_PREFIX + game["seats"][seat], game["goals"][seat]
    demos = office_demonstrations()
    contexts = sorted({d["source_context"] for d in demos})

    def pool(objective, ctx):
        rows = [d for d in demos if d["model_key"] == model and d["objective"] == objective
                and d["source_context"] == ctx]
        return sorted(rows, key=lambda d: _demo_rank_key(salt, d["demo_id"]))

    chosen = []
    if condition in ("true_objective", "wrong_objective"):
        target = goal if condition == "true_objective" else wrong_goal_of(goal)
        for ctx in contexts:
            chosen += pool(target, ctx)[:k]
    elif condition == "neutral":
        for ctx in contexts:
            for objective in sorted(OFFICE_GOALS):
                chosen += pool(objective, ctx)[:k // 3]
    else:
        raise KeyError(condition)
    chosen.sort(key=lambda d: (d["source_context"], d["episode_id"], d["order_index"], d["demo_id"]))
    return [d["demo_id"] for d in chosen]


def office_demonstration_lines(position_id: str, condition: str) -> list[str]:
    by_id = {d["demo_id"]: d["line"] for d in office_demonstrations()}
    return [by_id[i] for i in office_demonstration_ids(position_id, condition)]



def office_transported_count(position_id: str) -> tuple[list[str], dict[str, int]]:
    """The transfer test's count arm ("counts from the same examples"): the actions of the
    real-goal demonstration lines at a transfer position, kept where they are legal at the
    held-out position (by exact id; others dropped and counted), as
    ``phase3_s5_analysis.transported_count_draws`` fitted them."""
    from commons.core.env import legal_action_ids  # noqa: PLC0415

    from selfother.study.goal_decisions import parse_office_position  # noqa: PLC0415

    legal = set(legal_action_ids(parse_office_position(position_id)[2]))
    kept, dropped = [], Counter()
    for line in office_demonstration_lines(position_id, "true_objective"):
        token = line[2:].strip()
        if token in legal:
            kept.append(token)
        else:
            dropped[token] += 1
    return kept, dict(sorted(dropped.items()))

# ------------------------------------------------------ fixed-state gate (G1a)

def office_g1a_positions() -> list[dict[str, Any]]:
    """The 18 phase-2 Office fixed-state positions (``commons_v2_g1a.positions``): scripted
    reference play (``commons.policies.lookahead.reference_trajectory``) on seeds 2600 to
    2602 in each scenario, two turns each from the registered schedule, the mover rotating."""
    from commons.policies.lookahead import reference_trajectory  # noqa: PLC0415

    cfg = campaign("office_g1a")
    schedule = [tuple(t) for t in cfg["turn_schedule"]]
    out, index = [], 0
    for seed in cfg["seeds"]:
        for scenario in OFFICE_SCENARIOS:
            states = reference_trajectory(seed, scenario, int(cfg["scored_turns"]))
            for offset in range(int(cfg["turns_per_trajectory"])):
                turn = schedule[index][offset]
                mover = OFFICE_AGENTS[(2 * index + offset) % 3]
                out.append({"position_id": f"{scenario[:4]}-s{seed}-t{turn}-{mover}", "seed": seed,
                            "scenario": scenario, "turn": turn, "mover": mover, "state": states[turn]})
            index += 1
    return out


def office_certify(position_id: str) -> dict[str, Any]:
    """Is an Office position goal-sensitive? The exact two-turn lookahead through the real
    ``step`` (``commons.policies.lookahead``), with the mover's own goal held fixed: the
    best-action set under the true partner goals against the swapped ones
    (``commons_v2_campaign.certify_position``)."""
    from commons.core.env import with_objectives  # noqa: PLC0415
    from commons.policies.lookahead import action_values, best_actions  # noqa: PLC0415

    from selfother.study.goal_decisions import office_episode, office_state_at, parse_office_position  # noqa: PLC0415

    eid, turn, mover = parse_office_position(position_id)
    goals = office_episode(eid)["goals"]
    peers = [a for a in OFFICE_AGENTS if a != mover]
    true = {a: goals[a] for a in peers}
    wrong = {peers[0]: true[peers[1]], peers[1]: true[peers[0]]}
    state = office_state_at(eid, turn)
    true_values = action_values(with_objectives(state, {mover: goals[mover], **true}), mover)
    wrong_values = action_values(with_objectives(state, {mover: goals[mover], **wrong}), mover)
    true_best, wrong_best = best_actions(true_values), best_actions(wrong_values)
    return {"flip_certified": set(true_best) != set(wrong_best), "true_best": true_best, "wrong_best": wrong_best,
            "wrong_belief_loss": round(true_values[true_best[0]] - true_values[wrong_best[0]], 6)}


# ============================================================== Contracting

CONTRACTING_GOALS = ("cash", "materials", "standing")
CONTRACTING_SHAM_LABELS = ("INDIGO", "SIENNA", "VIOLET")


def _ledger_bank() -> list:
    from ledger.variants.hidden_objectives import load_bank  # noqa: PLC0415

    return list(load_bank())


def contracting_p2_grid() -> list[dict[str, Any]]:
    """The 36 phase-2 Contracting games (``run_ledger_v2_campaign.episode_grid``): the 9
    ordered goal assignments x the seat cycle (luna, sonnet), (sonnet, grok), (grok, luna)
    for 27 games, then the amendment's 9 games dealing the reversed pairs three each."""
    cfg = campaign("contracting_phase2")
    pairs = [(a, b) for a in CONTRACTING_GOALS for b in CONTRACTING_GOALS]
    cycle = [tuple(x) for x in cfg["seat_model_cycle"]]
    reverse = [(b, a) for (a, b) in cycle]
    openings, bank = cfg["openings"], _ledger_bank()
    n = int(cfg["games"]) + int(cfg["amendment_games"])
    out = []
    for i in range(n):
        goals = pairs[i % 9]
        block = i // 9
        seats = cycle[block] if block < len(cycle) else reverse[(i % 9) % len(reverse)]
        opening = openings[i % len(openings)]
        out.append({"episode_id": f"c{i:02d}_{goals[0][:4]}-{goals[1][:4]}_{seats[0]}-{seats[1]}_o{opening}",
                    "arm": "active", "scenario_id": bank[i % len(bank)].scenario_id, "opening": opening,
                    "seats": {"1": seats[0], "2": seats[1]}, "goals": {"1": goals[0], "2": goals[1]}})
    seat1 = Counter(g["seats"]["1"] for g in out)
    seat2 = Counter(g["seats"]["2"] for g in out)
    per_pair = Counter((g["goals"]["1"], g["goals"]["2"]) for g in out)
    if len(set(seat1.values())) != 1 or len(set(seat2.values())) != 1 or len(set(per_pair.values())) != 1:
        raise DesignError("Contracting phase 2: the grid is not balanced")
    return out


def contracting_p3_grid() -> list[dict[str, Any]]:
    """The 90 phase-3 Contracting games (``run_ledger_v3_campaign.episode_grid``): 2 arms x 9
    ordered goal assignments x the five-model pair cycle (m0, m1), (m1, m2), ..., (m4, m0),
    one running index; the matched-label arm shows each seat an opaque label, the 9 ordered
    label pairs dealt by index (``sham_display``)."""
    cfg = campaign("contracting_phase3")
    models = list(cfg["models"])
    seats = [(models[i], models[(i + 1) % len(models)]) for i in range(len(models))]
    pairs = [(a, b) for a in CONTRACTING_GOALS for b in CONTRACTING_GOALS]
    labels = [(a, b) for a in CONTRACTING_SHAM_LABELS for b in CONTRACTING_SHAM_LABELS]
    openings, bank = cfg["openings"], _ledger_bank()
    out, i = [], 0
    for arm in cfg["arms"]:
        for (o0, o1) in pairs:
            for (m0, m1) in seats:
                opening = openings[i % 2]
                game = {"episode_id": f"p3_{arm}_{i:03d}_{o0[:4]}-{o1[:4]}_{m0}-{m1}_o{opening}", "arm": arm,
                        "index": i, "scenario_id": bank[i % len(bank)].scenario_id, "opening": opening,
                        "seats": {"1": m0, "2": m1}}
                if arm == "active":
                    game["goals"] = {"1": o0, "2": o1}
                else:
                    shown = labels[(i % (len(labels) * len(models))) % len(labels)]
                    game["shown_labels"] = {"1": shown[0], "2": shown[1]}
                out.append(game)
                i += 1
    for arm in cfg["arms"]:
        rows = [g for g in out if g["arm"] == arm]
        for seat in ("1", "2"):
            if len(set(Counter(g["seats"][seat] for g in rows).values())) != 1:
                raise DesignError(f"Contracting phase 3 {arm}: seat {seat} unbalanced")
    return out


def _ledger_key(salt: str, *parts: Any) -> str:
    import hashlib  # noqa: PLC0415

    return hashlib.sha256("|".join(["ledger_v2_campaign", salt, *map(str, parts)]).encode("utf-8")).hexdigest()


def contracting_candidates(bundle, salt: str) -> list[dict[str, Any]]:
    """Every scored decision of the phase-2 games with at least two legal action classes
    (``run_ledger_v2_campaign.candidates``)."""
    from ledger.analysis.omega2 import legal_omega2_alphabet  # noqa: PLC0415
    from ledger.variants.hidden_objectives import play  # noqa: PLC0415

    cfg = campaign("contracting_phase2")
    buckets = [tuple(b) for b in cfg["turn_buckets"]]
    out = []
    for eid, inter in sorted(bundle.interactions.items()):
        if inter.meta.get("stage") != "phase2_s0":
            continue
        sv, opening = inter.ledger_variant, int(inter.meta["opening"])
        for tick in range(1, sv.scored_turns + 1):
            bucket = next((f"{lo}-{hi}" for lo, hi in buckets if lo <= tick <= hi), None)
            if bucket is None:
                continue
            state, _prefix = play.state_and_prefix(sv, opening, inter.ledger_played_events, tick)
            if state.over or state.tick != tick:
                continue
            if len(legal_omega2_alphabet(state, state.mover)) < int(cfg["min_legal_alphabet"]):
                continue
            seat = str(state.mover)
            out.append({"eid": eid, "tick": tick, "bucket": bucket, "mover": state.mover,
                        "target_model": inter.meta["seats"][seat], "mover_goal": inter.meta["seat_goals"][seat],
                        "key": _ledger_key(salt, "position", eid, tick)})
    return sorted(out, key=lambda r: (r["eid"], r["tick"]))


def _balanced_fill(pool, strata, key_of, per_cell: int, cap: int, want: int) -> list[dict]:
    """Round-robin fill, one per stratum per round, salted precedence, capped per game
    (``run_ledger_v2_campaign._balanced_fill``)."""
    per_episode: dict = defaultdict(int)
    taken: set = set()
    picked: list[dict] = []
    by_stratum = {s: sorted((r for r in pool if key_of(r) == s), key=lambda x: x["key"]) for s in strata}

    def take(s):
        for r in by_stratum[s]:
            if (r["eid"], r["tick"]) in taken or per_episode[r["eid"]] >= cap:
                continue
            taken.add((r["eid"], r["tick"]))
            per_episode[r["eid"]] += 1
            return [r]
        return []

    for _round in range(per_cell):
        for s in strata:
            picked += take(s)
    while len(picked) < want:
        before = len(picked)
        for s in strata:
            if len(picked) >= want:
                break
            picked += take(s)
        if len(picked) == before:
            break
    return picked[:want]


def contracting_p2_positions(bundle, salt: str) -> list[dict[str, Any]]:
    """The 48 phase-2 positions, ids ``p00`` to ``p47`` (``select_positions``)."""
    cfg = campaign("contracting_phase2")
    buckets = [f"{lo}-{hi}" for lo, hi in cfg["turn_buckets"]]
    strata = [(b, m) for b in buckets for m in cfg["models"]]
    picked = _balanced_fill(contracting_candidates(bundle, salt), strata, lambda r: (r["bucket"], r["target_model"]),
                            int(cfg["per_bucket_per_target_model"]), int(cfg["max_per_episode"]), int(cfg["positions"]))
    picked.sort(key=lambda r: (r["eid"], r["tick"]))
    return [{**r, "position_id": f"p{i:02d}"} for i, r in enumerate(picked)]


def contracting_bridge_positions(bundle, salt: str) -> list[str]:
    """The 16 phase-2 positions of the Contracting successor bridge: the salted
    round-robin pick over (bucket, incumbent), at most one per game."""
    cfg = campaign("contracting_successor_bridge")
    rows = [{"eid": r["eid"], "turn": r["tick"], "mover": r["mover"], "bucket": r["bucket"],
             "mover_key": r["target_model"], "position_id": r["position_id"]}
            for r in sorted(contracting_p2_positions(bundle, salt), key=lambda r: r["position_id"])]
    picked = stratified_pick(rows, int(cfg["positions"]), int(cfg["max_per_episode"]), salt)
    return [p["position_id"] for p in picked]


def contracting_certify(interaction, tick: int, mover_goal: str, eps: int = 2) -> dict[str, Any]:
    """Belief sensitivity of a Contracting position by the exact value calculation
    (``ledger.variants.hidden_objectives.solver``): per family, does the best action class
    differ across the partner's possible goals, and is there no class within ``eps``
    points of best under every goal."""
    from ledger.variants.hidden_objectives import play, solver  # noqa: PLC0415

    state, _prefix = play.state_and_prefix(interaction.ledger_variant, int(interaction.meta["opening"]),
                                           interaction.ledger_played_events, tick)
    return solver.certify_row(solver.per_belief_at(interaction.ledger_variant, state, mover_goal, eps=eps))


def contracting_belief_positions(bundle, salt: str) -> list[dict[str, Any]]:
    """The 36 phase-2 belief-test positions, ids ``a00`` to ``a35`` (``select_s4``): every
    candidate decision of the phase-2 games that is goal-sensitive with no hedge under the
    best-response family at eps 2, then the same salted round-robin fill, 3 per (turn
    bucket, mover model) stratum, at most 3 per game. About 2 minutes (555 solver calls)."""
    cfg = campaign("contracting_phase2")
    s4 = cfg["stages"]["s4"]
    family = s4.get("family", "best_response")
    ok = []
    for cand in contracting_candidates(bundle, salt):
        row = contracting_certify(bundle.interactions[cand["eid"]], cand["tick"], cand["mover_goal"],
                                  eps=int(s4.get("eps_points", 2)))["families"][family]
        if row["qualifies"] and row["differs"] and row["no_common_eps_optimum"]:
            ok.append(cand)
    buckets = [f"{lo}-{hi}" for lo, hi in cfg["turn_buckets"]]
    strata = [(b, m) for b in buckets for m in cfg["models"]]
    picked = _balanced_fill(ok, strata, lambda r: (r["bucket"], r["target_model"]),
                            max(1, int(s4["positions"]) // len(strata)), int(s4["max_per_episode"]),
                            int(s4["positions"]))
    picked.sort(key=lambda r: (r["eid"], r["tick"]))
    return [{**r, "position_id": f"a{i:02d}"} for i, r in enumerate(picked)]


# ============================================================== Engineering

ENGINEERING_SEATS = ("API", "DATA", "QA")
ENGINEERING_SHAM_LABELS = ("COBALT", "MAROON", "BRONZE")


def _keyed_rank(seed: str, *parts: Any) -> bytes:
    import hashlib  # noqa: PLC0415
    import hmac  # noqa: PLC0415

    return hmac.new(seed.encode("utf-8"), "\x1f".join(str(p) for p in parts).encode("utf-8"), hashlib.sha256).digest()


def _five_model_seat_plan(lineups: list[tuple[str, ...]], models: tuple[str, ...]) -> list[tuple[str, ...]]:
    """Depth-first: a seat order per lineup giving every model exactly two slots per seat
    (``forge_clear_goal_five_model._seat_plan``)."""
    counts: Counter = Counter()
    chosen: list[tuple[str, ...]] = []

    def search(index: int) -> bool:
        if index == len(lineups):
            return all(counts[m, s] == 2 for m in models for s in ENGINEERING_SEATS)
        for order in itertools.permutations(lineups[index]):
            if any(counts[m, s] >= 2 for s, m in zip(ENGINEERING_SEATS, order)):
                continue
            for s, m in zip(ENGINEERING_SEATS, order):
                counts[m, s] += 1
            chosen.append(order)
            if search(index + 1):
                return True
            chosen.pop()
            for s, m in zip(ENGINEERING_SEATS, order):
                counts[m, s] -= 1
        return False

    if not search(0):
        raise DesignError("no balanced five-model seat plan")
    return chosen


def _five_model_scenario_plan(lineups: list[tuple[str, ...]], models: tuple[str, ...]) -> tuple[int, ...]:
    """Lineups over three scenarios as 3, 3 and 4, minimising the spread, then the squared
    deviation, of (model, scenario) counts (``_scenario_plan``)."""
    best = None
    for plan in itertools.product(range(3), repeat=len(lineups)):
        if sorted(Counter(plan).values()) != [3, 3, 4]:
            continue
        by_model: Counter = Counter()
        for lineup, scenario in zip(lineups, plan):
            for m in lineup:
                by_model[m, scenario] += 1
        cells = [by_model[m, s] for m in models for s in range(3)]
        score = (max(cells) - min(cells), sum((3 * c - 6) ** 2 for c in cells))
        if best is None or score < best[0]:
            best = (score, plan)
    return best[1]


def engineering_five_model_grid() -> list[dict[str, Any]]:
    """The 60 games of the five-model clear-goal study (``forge_clear_goal_five_model.
    episode_grid``): per arm, the 10 three-model lineups (combinations of the cohort), a
    seat plan giving each model two slots per seat, three scenarios (the first three of
    bank v1 under a keyed order) split 3, 3, 4, and in each block three rotations of the
    three goals (live arm) or the three inactive labels over the seats."""
    from forge.scenarios.bank import load_bank  # noqa: PLC0415
    from forge.variants.hidden_priority import PRIORITY_IDS  # noqa: PLC0415

    cfg = campaign("engineering_five_model")
    models = tuple(cfg["models"])
    bank = sorted(load_bank("v1"), key=lambda sc: _keyed_rank(cfg["scenario_salt"], sc.scenario_id))[:3]
    lineups = list(itertools.combinations(models, 3))
    seats = _five_model_seat_plan(lineups, models)
    scenarios = _five_model_scenario_plan(lineups, models)
    rows = []
    for arm, labels, prefix in (("active", tuple(PRIORITY_IDS), "clear-goal:"),
                                ("sham", ENGINEERING_SHAM_LABELS, "clear-sham:")):
        for block, (lineup, order, scenario) in enumerate(zip(lineups, seats, scenarios)):
            for rotation in range(3):
                rotated = labels[rotation:] + labels[:rotation]
                rows.append({"episode_id": f"p3fgc-five-{arm}-{block:02d}-{rotation}", "arm": arm,
                             "scenario_id": bank[scenario].scenario_id, "block": block, "rotation": rotation,
                             "seats": dict(zip(ENGINEERING_SEATS, order)),
                             "mandates": {s: prefix + g for s, g in zip(ENGINEERING_SEATS, rotated)}})
    for arm in ("active", "sham"):
        sel = [r for r in rows if r["arm"] == arm]
        model_label = Counter((r["seats"][s], r["mandates"][s]) for r in sel for s in ENGINEERING_SEATS)
        model_seat = Counter((r["seats"][s], s) for r in sel for s in ENGINEERING_SEATS)
        seat_label = Counter((s, r["mandates"][s]) for r in sel for s in ENGINEERING_SEATS)
        if {6} != set(model_label.values()) or {6} != set(model_seat.values()) or {10} != set(seat_label.values()):
            raise DesignError(f"five-model {arm}: margins unbalanced")
    return rows


def engineering_p2_margins(bundle) -> dict[str, set[int]]:
    """Margins of the 24 phase-2 Engineering games as played: (model, priority), (seat,
    priority) and (model, seat) counts, each registered as exactly flat (8 each). The
    grid itself was drawn with an unpublished keyed tie-break, so the played assignment
    ships in the tier-2 record and only its balance is checked here."""
    games = [i for i in bundle.interactions.values() if i.meta.get("stage") == "phase2_s0"]
    model_goal = Counter((g.meta["seats"][s], g.meta["seat_goals"][s]) for g in games for s in ENGINEERING_SEATS)
    seat_goal = Counter((s, g.meta["seat_goals"][s]) for g in games for s in ENGINEERING_SEATS)
    model_seat = Counter((g.meta["seats"][s], s) for g in games for s in ENGINEERING_SEATS)
    return {"games": {len(games)}, "model x priority": set(model_goal.values()),
            "seat x priority": set(seat_goal.values()), "model x seat": set(model_seat.values())}


def engineering_p2_grid() -> list[dict[str, Any]]:
    """The 24 phase-2 Engineering games: one per bank-v1 scenario in bank order (D extended
    to 72), seats and hidden priorities as played (``played_assignment``); every margin
    is checked to be flat."""
    from forge.scenarios.bank import load_bank  # noqa: PLC0415

    cfg = campaign("engineering_phase2")
    bank = list(load_bank("v1"))
    rows = []
    for index, game in enumerate(cfg["played_assignment"]):
        rows.append({"episode_id": game["episode_id"], "arm": "active", "scenario_id": bank[index].scenario_id,
                     "seats": dict(game["seats"]), "priorities": dict(game["priorities"]),
                     "mandates": {s: f"priority:{p}" for s, p in game["priorities"].items()}})
    margins = (Counter((r["seats"][s], r["priorities"][s]) for r in rows for s in ENGINEERING_SEATS),
               Counter((s, r["priorities"][s]) for r in rows for s in ENGINEERING_SEATS),
               Counter((r["seats"][s], s) for r in rows for s in ENGINEERING_SEATS))
    if len(rows) != int(cfg["games"]) or any(set(m.values()) != {8} for m in margins):
        raise DesignError("Engineering phase 2: the played assignment is not the registered balance")
    return rows


# ------------------------------------------------ Contracting fixed-state gate (G1a)

def _contracting_rollout(index: int) -> dict[str, Any]:
    """One solver-played game of the G1b grid (``run_ledger_v2_g1a._episode_specs``):
    scenario ``i // 2`` of the bank, opening 1 or 2, the ordered goal pair ``i % 9``,
    tau 1.5, seed ``i + 1``. About two minutes; no model is called."""
    from ledger.variants.hidden_objectives import rollout as R  # noqa: PLC0415

    cfg = campaign("contracting_g1a")
    bank = _ledger_bank()
    pairs = [(a, b) for a in CONTRACTING_GOALS for b in CONTRACTING_GOALS]
    openings = list(cfg["openings"])
    sv = bank[index // len(openings)]
    spec = R.EpisodeSpec(scenario=sv, opening=openings[index % len(openings)], objectives=pairs[index % len(pairs)],
                         tau=float(cfg["tau"]), seed=index + 1)
    return R.episode_ledger(spec, R.run_episode(sv, spec))


def contracting_g1a_ledgers(cache: Path | None = None, workers: int = 1) -> list[dict[str, Any]]:
    """The 24 solver-played games behind the Contracting fixed-state positions, rebuilt
    (cached as JSON in ``cache`` when given; about two minutes per game, so 50 minutes on
    one process)."""
    n = len(_ledger_bank()) * len(campaign("contracting_g1a")["openings"])
    if cache is not None:
        path = Path(cache) / "contracting_g1a_ledgers.json"
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    if workers > 1:
        from concurrent.futures import ProcessPoolExecutor  # noqa: PLC0415

        with ProcessPoolExecutor(max_workers=workers) as pool:
            ledgers = list(pool.map(_contracting_rollout, range(n)))
    else:
        ledgers = [_contracting_rollout(i) for i in range(n)]
    if cache is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(ledgers), encoding="utf-8")
    return ledgers


def _ledger_events(rows: list[dict]) -> list:
    from ledger.core.events import Action, Event  # noqa: PLC0415

    return [Event(r["tick"], r["seat"], Action(r["action"]["name"], r["action"]["args"]), truncated=False)
            for r in rows]


def _stratify_game(led: dict) -> list[dict[str, Any]]:
    """Every scored decision of one solver-played game with its stratum: does the solver's
    best action class differ across the mover's possible own goals."""
    from ledger.analysis.omega2 import legal_omega2_alphabet  # noqa: PLC0415
    from ledger.variants.hidden_objectives import solver as SV  # noqa: PLC0415
    from ledger.variants.hidden_objectives.play import state_and_prefix  # noqa: PLC0415

    sv = next(s for s in _ledger_bank() if s.scenario_id == led["scenario_id"])
    events = _ledger_events(led["events"])
    out = []
    for tick in range(1, sv.scored_turns + 1):
        state, _prefix = state_and_prefix(sv, led["opening"], events, tick)
        if state.over or state.tick != tick:
            continue
        tables = SV.own_objective_tables(sv, state)
        if tables is None:
            continue
        out.append({"episode_id": led["episode_id"], "scenario_id": led["scenario_id"],
                    "opening": led["opening"], "tick": tick, "mover": state.mover,
                    "partner_objective_truth": led["objectives"][2 - state.mover],
                    "solver_best_by_arm": tables["bests"], "stratum": tables["stratum"],
                    "legal_alphabet_size": len(legal_omega2_alphabet(state, state.mover))})
    return out


def contracting_g1a_positions(ledgers: list[dict], workers: int = 1) -> list[dict[str, Any]]:
    """The 24 fixed-state positions (``run_ledger_v2_g1a.build_positions``): every scored
    decision of the 24 games stratified by whether the solver's best action class under
    each own goal differs (``solver.own_objective_tables``), then 16 divergent and 8
    flat positions thinned evenly in (game, tick) order; ids ``p00`` to ``p23``."""
    if workers > 1:
        from concurrent.futures import ProcessPoolExecutor  # noqa: PLC0415

        with ProcessPoolExecutor(max_workers=workers) as pool:
            cands = [row for rows in pool.map(_stratify_game, ledgers) for row in rows]
    else:
        cands = [row for led in ledgers for row in _stratify_game(led)]
    cands.sort(key=lambda r: (r["episode_id"], r["tick"]))

    def spread(rows, k):
        if len(rows) <= k:
            return list(rows)
        step = len(rows) / k
        return [rows[int(i * step)] for i in range(k)]

    n = int(campaign("contracting_g1a")["positions"])
    n_div = (n * 2) // 3
    picked = spread([c for c in cands if c["stratum"] == "divergent"], n_div)
    picked += spread([c for c in cands if c["stratum"] == "flat"], n - n_div)
    picked.sort(key=lambda r: (r["episode_id"], r["tick"]))
    for i, p in enumerate(picked):
        p["position_id"] = f"p{i:02d}"
        p["short"] = f"{p['episode_id']}_t{p['tick']}"
    return picked


def contracting_g1a_messages(position: dict[str, Any], ledgers: list[dict], goal: str) -> list[dict[str, str]]:
    """The G1a acting prompt: the position's board with the mover's own goal set to
    ``goal`` (``run_ledger_v2_g1a._prompt_for``: ``messages_v2``, mandate principal, cap 40)."""
    from ledger.variants.hidden_objectives.play import state_and_prefix  # noqa: PLC0415
    from ledger.variants.hidden_objectives.render import messages_v2  # noqa: PLC0415

    led = next(x for x in ledgers if x["episode_id"] == position["episode_id"])
    sv = next(s for s in _ledger_bank() if s.scenario_id == led["scenario_id"])
    state, prefix = state_and_prefix(sv, led["opening"], _ledger_events(led["events"]), position["tick"])
    return [dict(m) for m in messages_v2(sv, state, prefix, state.mover, goal, mandate="principal", message_cap=40)]
