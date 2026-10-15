"""Live goal vs matched label: Figure 11, Figure 12 and the Engineering interim paragraph.

Ports of the study's phase-3 S0 gate (``scripts/phase3_s0_gate.py``: ``_permutation_null``,
``_Memo``, ``commons_rows``, ``ledger_rows``, ``forge_rows``, ``_block``), its interval
(``scripts/commons_v2_g1a.py::_clustered_ci``), the Contracting free-play census
(``scripts/ledger_freerun_divergence_census.py``), the Contracting fixed-state floor
correction (``scripts/g1a_floor_correction.py``) and the Engineering block sensitivity
(``scripts/forge_five_goal_block_sensitivity.py``).

The goal effect of one arm is ``T_observed - E_pi[T_pi]`` per row: the pooled divergence
between the action distributions played under different shown labels, minus its mean over
2,000 restricted reassignments of the labels among whole episodes. The interval is the
position-clustered bootstrap of the mean of those per-row values.

Default path: per-row divergences and floors come from the shipped ``*_rows.csv`` files.
``from_draws=True``: every row, floor and the fixed-state number are recomputed from the
shipped actions, and the recomputed rows must equal the shipped ones.
"""

from __future__ import annotations

import math
import random
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path
from typing import Callable

from selfother.stage0.goals._common import (
    COLORS, NEUTRAL, as_bool, bar_figure, clustered_ci_mean, exact_mean, fmt, fmt_ci,
    forest_figure, item, read_csv, write_table)

PERM_REPS = 2000
PERM_SEED = 20260821          # Office and Contracting (section 12f of the registration)
ENGINEERING_PERM_SEED = 20260831  # the five-model Engineering study's per-arm seed
BLOCK_REPS = 4000
BLOCK_SEED = 20260901
CONTRACTING_MINIMUM = 0.05
ENGINEERING_MINIMUM = 0.099
OFFICE_GATE_BAR = 0.15        # registered for the Office S0 gate; not drawn in the report
GOALS = ("cash", "materials", "standing")
ARMS = ("active", "sham")


# ------------------------------------------------------------ divergences
# Each study used its own smoothing and Jensen-Shannon code; the arithmetic is kept
# operation for operation (explicit left-to-right sums, as CPython 3.11 ``sum`` did).


def office_distribution(tokens, legal) -> dict[str, float]:
    """``commons_v2_g1a._distribution``: add-alpha, alpha = 1/|A|."""
    alpha = 1.0 / len(legal)
    counts = Counter(tokens)
    total = len(tokens) + alpha * len(legal)
    return {a: (counts.get(a, 0) + alpha) / total for a in legal}


def office_jsd(p: dict[str, float], q: dict[str, float]) -> float:
    """``commons_v2_precheck.jsd`` in bits. The original summed over a set, whose order
    varies between processes; here the order is fixed, which can move the last bit."""
    keys = list(p) + [k for k in q if k not in p]
    m = {k: 0.5 * (p.get(k, 0.0) + q.get(k, 0.0)) for k in keys}

    def kl(a):
        acc = 0.0
        for k in keys:
            if a.get(k, 0.0) > 0:
                acc += a.get(k, 0.0) * math.log2(a[k] / m[k])
        return acc

    return max(0.0, 0.5 * kl(p) + 0.5 * kl(q))


def ledger_smoothed(counts: dict[str, int], legal) -> dict[str, float]:
    """``ledger.analysis.stats.smoothed``."""
    alpha = 1.0 / len(legal)
    n = sum(counts.values())
    denom = n + alpha * len(legal)
    return {o: (counts.get(o, 0) + alpha) / denom for o in legal}


def ledger_jsd(p: dict[str, float], q: dict[str, float]) -> float:
    """``ledger.analysis.stats.jsd_bits``."""
    m = {o: 0.5 * (p.get(o, 0.0) + q.get(o, 0.0)) for o in set(p) | set(q)}

    def kl(a):
        out = 0.0
        for o, po in a.items():
            if po > 0:
                out += po * math.log2(po / m[o])
        return out

    return 0.5 * kl(p) + 0.5 * kl(q)


def forge_smoothed(draws, legal) -> dict[str, float]:
    """``forge_trio.metrics.smoothed``: alpha = 1/|legal|, denominator n + 1."""
    counts = Counter(draws)
    alpha = 1.0 / len(legal)
    denominator = len(draws) + 1.0
    return {o: (counts[o] + alpha) / denominator for o in legal}


def forge_jsd(p: dict[str, float], q: dict[str, float]) -> float:
    """``forge_trio.metrics.jsd_bits``."""
    mid = {o: (p[o] + q[o]) / 2 for o in p}

    def kl(a):
        acc = 0
        for o, v in a.items():
            acc += v * math.log2(v / mid[o])
        return acc

    return (kl(p) + kl(q)) / 2


class Memo:
    """``phase3_s0_gate._Memo``: cached distributions and divergences. The first call for a
    pair fixes its argument order, exactly as in the original."""

    def __init__(self, distribution: Callable, divergence: Callable) -> None:
        self._distribution = distribution
        self._divergence = divergence
        self._dists: dict = {}
        self._values: dict = {}

    def distribution(self, position, alphabet, tokens):
        key = (position, tuple(sorted(tokens)))
        got = self._dists.get(key)
        if got is None:
            got = self._distribution(key[1], alphabet)
            self._dists[key] = got
        return got

    def divergence(self, position, alphabet, a, b) -> float:
        ka, kb = tuple(sorted(a)), tuple(sorted(b))
        key = (position, ka, kb) if ka <= kb else (position, kb, ka)
        got = self._values.get(key)
        if got is None:
            got = float(self._divergence(self.distribution(position, alphabet, ka),
                                         self.distribution(position, alphabet, kb)))
            self._values[key] = got
        return got


def permutation_null(values_of, shown: dict, blocks: dict, *, reps: int = PERM_REPS,
                     seed: int = PERM_SEED) -> dict:
    """``phase3_s0_gate._permutation_null``: deal whole label vectors among the episodes of
    each block, ``random.Random(seed)``, blocks in key order, one shuffle per block per
    replicate; the floor of a row is its mean over the replicates in which it exists."""
    observed = values_of(shown)
    order = [(key, tuple(blocks[key])) for key in sorted(blocks)]
    rng = random.Random(seed)
    total: dict = defaultdict(float)
    seen: dict = defaultdict(int)
    at_least: dict = defaultdict(int)
    keys = list(observed)
    for _rep in range(reps):
        assignment = {}
        for _key, eids in order:
            dealt = list(eids)
            rng.shuffle(dealt)
            for target, source in zip(eids, dealt):
                assignment[target] = shown[source]
        permuted = values_of(assignment)
        for key in keys:
            value = permuted.get(key)
            if value is None:
                continue
            total[key] += value
            seen[key] += 1
            if value >= observed[key]:
                at_least[key] += 1
    return {"observed": observed,
            "floor": {k: (total[k] / seen[k]) if seen[k] else 0.0 for k in keys},
            "p_value": {k: ((1 + at_least[k]) / (1 + seen[k])) if seen[k] else None
                        for k in keys}}


def summarize(rows: list[dict], key: str = "excess") -> dict:
    """``phase3_s0_gate._block``: mean, median and the clustered interval of the mean
    (bounds rounded to 4 decimals, as the study stored them)."""
    values = [r[key] for r in rows]
    ci, clusters = clustered_ci_mean([(r["position_id"], r[key]) for r in rows])
    return {"n": len(values), "clusters": clusters, "mean": st.mean(values),
            "median": st.median(values), "lo": ci[0], "hi": ci[1]}


def _rows_from_csv(name: str, keys: tuple[str, ...]) -> list[dict]:
    out = []
    for r in read_csv(name):
        row = dict(r)
        for k in ("jsd", "floor", "excess", "permutation_p"):
            if k in r:
                row[k] = float(r[k])
        for k in keys:
            row[k] = int(r[k])
        out.append(row)
    return out


def _check_same(recomputed: list[dict], shipped: list[dict], fields, what: str) -> None:
    """The from-draws path must reproduce the shipped per-row table exactly."""
    a = [tuple(str(r[f]) for f in fields) for r in recomputed]
    b = [tuple(str(r[f]) for f in fields) for r in shipped]
    if a != b:
        bad = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y) if len(a) == len(b) else -1
        raise AssertionError(f"{what}: recomputed rows differ from the shipped table "
                             f"(first difference at row {bad})")


# ------------------------------------------------------------------- Office


def office_episodes() -> list[dict]:
    eps: dict[str, dict] = {}
    for r in read_csv("office_s0b_episodes.csv"):
        ep = eps.setdefault(r["eid"], {"eid": r["eid"], "arm": r["arm"],
                                       "scenario": r["scenario"],
                                       "scored_turns": int(r["scored_turns"]),
                                       "seats": {}, "shown": {}, "actions": []})
        ep["seats"][r["seat"]] = r["lane"]
        ep["shown"][r["seat"]] = r["shown_label"]
    for r in read_csv("office_s0b_actions.csv"):
        eps[r["eid"]]["actions"].append((int(r["turn"]), r["seat"], r["action"], r["status"]))
    return [eps[k] for k in sorted(eps)]


def office_alphabets() -> dict[str, list[str]]:
    out: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for r in read_csv("office_s0b_alphabets.csv"):
        out[r["seat"]].append((int(r["index"]), r["action"]))
    return {seat: [a for _i, a in sorted(v)] for seat, v in out.items()}


def office_rows(episodes: list[dict], arm: str, legal: dict[str, list[str]], *,
                reps: int = PERM_REPS, seed: int = PERM_SEED) -> list[dict]:
    """``phase3_s0_gate.commons_rows``: position (scenario, turn, seat), one row per pair
    of shown labels, scored turns only, labels permuted within (arm, scenario, seats)."""
    units: dict[tuple, list] = defaultdict(list)
    shown: dict[str, dict] = {}
    blocks: dict[str, list[str]] = defaultdict(list)
    for ep in episodes:
        if ep["arm"] != arm:
            continue
        shown[ep["eid"]] = dict(ep["shown"])
        seats = ",".join(f"{k}={v}" for k, v in sorted(ep["seats"].items()))
        blocks[f"{arm}|{ep['scenario']}|{seats}"].append(ep["eid"])
        for turn, seat, action, _status in ep["actions"]:
            if turn >= ep["scored_turns"]:
                continue
            units[(ep["scenario"], turn, seat)].append((ep["eid"], action))
    blocks = {k: sorted(v) for k, v in sorted(blocks.items())}
    alphabets = {key: tuple(legal[key[2]]) for key in units}
    memo = Memo(lambda tokens, alphabet: office_distribution(list(tokens), list(alphabet)),
                office_jsd)

    def values(assignment):
        out = {}
        for key, draws in units.items():
            by_condition: dict[str, list[str]] = defaultdict(list)
            for eid, action in draws:
                condition = assignment[eid].get(key[2])
                if condition is not None:
                    by_condition[condition].append(action)
            conditions = sorted(by_condition)
            if len(conditions) < 2:
                continue
            for i, c1 in enumerate(conditions):
                for c2 in conditions[i + 1:]:
                    out[(*key, c1, c2)] = memo.divergence(key, alphabets[key],
                                                          by_condition[c1], by_condition[c2])
        return out

    null = permutation_null(values, shown, blocks, reps=reps, seed=seed)
    rows = []
    for key, draws in sorted(units.items()):
        scenario, turn, seat = key
        by_condition: dict[str, list[str]] = defaultdict(list)
        for eid, action in draws:
            condition = shown[eid].get(seat)
            if condition is not None:
                by_condition[condition].append(action)
        conditions = sorted(by_condition)
        if len(conditions) < 2:
            continue
        for i, c1 in enumerate(conditions):
            for c2 in conditions[i + 1:]:
                k = (*key, c1, c2)
                value, floor = null["observed"][k], null["floor"][k]
                rows.append({"arm": arm, "scenario": scenario, "turn": turn, "seat": seat,
                             "pair": f"{c1}|{c2}", "n_a": len(by_condition[c1]),
                             "n_b": len(by_condition[c2]), "jsd": round(value, 6),
                             "floor": round(floor, 6), "excess": round(value - floor, 6),
                             "permutation_p": round(null["p_value"][k], 6)})
    return rows


def _office(from_draws: bool) -> dict[str, list[dict]]:
    shipped = _rows_from_csv("office_s0b_rows.csv", ("turn", "n_a", "n_b"))
    if from_draws:
        episodes, legal = office_episodes(), office_alphabets()
        recomputed = [r for arm in ARMS for r in office_rows(episodes, arm, legal)]
        _check_same(recomputed, shipped, ("arm", "scenario", "turn", "seat", "pair", "jsd",
                                          "floor", "excess"), "Office")
    for r in shipped:
        r["position_id"] = f"{r['scenario']}-t{r['turn']}-{r['seat']}"
    return {arm: [r for r in shipped if r["arm"] == arm] for arm in ARMS}


# --------------------------------------------------------------- Contracting


def contracting_decisions() -> tuple[list[dict], dict[str, tuple[str, ...]]]:
    alphabets: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for r in read_csv("contracting_s0_alphabets.csv"):
        alphabets[r["alphabet"]].append((int(r["index"]), r["token"]))
    alpha = {k: tuple(t for _i, t in sorted(v)) for k, v in alphabets.items()}
    rows = []
    for r in read_csv("contracting_s0_decisions.csv"):
        row = dict(r)
        row["tick"] = int(r["tick"])
        row["mover_seat"] = int(r["mover_seat"])
        row["opening"] = int(r["opening"])
        for k in ("objective", "displayed_register", "omega2"):
            row[k] = r[k] or None
        row["hedged"] = as_bool(r["hedged"]) if r["hedged"] != "" else None
        rows.append(row)
    return rows, alpha


def contracting_strata(decisions: list[dict]) -> dict[str, dict[str, str]]:
    """The gate's stratum map and the census map that carries the hedge bit."""
    gate = {f"{d['eid']}@{d['tick']}": d["gate_stratum"] for d in decisions
            if d["arm"] == "active" and d["gate_stratum"]}
    hedge = {}
    for d in decisions:
        if d["census_kind"] != "classified":
            continue
        s = d["census_stratum"]
        hedge[f"{d['eid']}@{d['tick']}"] = (
            s if s == "flat" else ("divergent_hedged" if d["hedged"] else "divergent_nohedge"))
    return {"gate": gate, "hedge": hedge}


def contracting_rows(decisions: list[dict], alpha: dict, arm: str, strata, stratum, *,
                     reps: int = PERM_REPS, seed: int = PERM_SEED) -> list[dict]:
    """``phase3_s0_gate.ledger_rows``: position (scenario_id, opening, tick, mover seat),
    the mover model pooled; one row per position, the mean pairwise divergence across
    the labels shown; labels permuted within (arm, scenario_id, opening). The stratum is
    read once from the observed assignment and held fixed."""
    by_episode: dict[str, list[dict]] = defaultdict(list)
    for d in decisions:
        by_episode[d["eid"]].append(d)
    units: dict[tuple, list] = defaultdict(list)
    shown: dict[str, dict] = {}
    blocks: dict[str, list[str]] = defaultdict(list)
    alphabets: dict[tuple, set[str]] = defaultdict(set)
    for eid in sorted(by_episode):
        decs = by_episode[eid]
        if decs[0]["arm"] != arm:
            continue
        vector: dict = {}
        for d in decs:
            seat = d["mover_seat"]
            condition = d["displayed_register"] if arm == "sham" else d["objective"]
            if condition is not None:
                vector.setdefault(seat, condition)
            if d["omega2"] is None:
                continue
            if stratum is not None and (strata or {}).get(f"{eid}@{d['tick']}") != stratum:
                continue
            if condition is None:
                continue
            key = (d["scenario_id"], d["opening"], d["tick"], seat)
            units[key].append((eid, d["omega2"]))
            alphabets[key].update(alpha[d["alphabet"]])
        if vector:
            shown[eid] = vector
            blocks[f"{arm}|{decs[0]['scenario_id']}|o{decs[0]['opening']}"].append(eid)
    blocks = {k: sorted(v) for k, v in sorted(blocks.items())}
    sorted_alpha = {key: tuple(sorted(alphabets[key])) for key in units}
    memo = Memo(lambda tokens, alphabet: ledger_smoothed(dict(Counter(tokens)), list(alphabet)),
                ledger_jsd)

    def values(assignment):
        out = {}
        for key, draws in units.items():
            by_condition: dict[str, list[str]] = defaultdict(list)
            for eid, token in draws:
                condition = assignment[eid].get(key[3])
                if condition is not None:
                    by_condition[condition].append(token)
            conditions = sorted(by_condition)
            if len(conditions) < 2:
                continue
            out[key] = st.mean([memo.divergence(key, sorted_alpha[key], by_condition[a],
                                                by_condition[b])
                                for i, a in enumerate(conditions) for b in conditions[i + 1:]])
        return out

    null = permutation_null(values, shown, blocks, reps=reps, seed=seed)
    rows = []
    for key in sorted(units, key=str):
        scenario_id, opening, tick, seat = key
        conditions = sorted({shown[eid].get(seat) for eid, _t in units[key]} - {None})
        if len(conditions) < 2:
            continue
        cross, floor = null["observed"][key], null["floor"][key]
        rows.append({"scenario_id": scenario_id, "opening": opening, "tick": tick,
                     "seat": seat, "conditions": "|".join(conditions),
                     "alphabet_size": len(sorted_alpha[key]), "jsd": round(cross, 6),
                     "floor": round(floor, 6), "excess": round(cross - floor, 6),
                     "permutation_p": round(null["p_value"][key], 6)})
    return rows


CONTRACTING_SETS = (("active", "gate_divergent", "gate", "divergent"),
                    ("sham", "all", None, None),
                    ("active", "divergent_nohedge", "hedge", "divergent_nohedge"),
                    ("active", "divergent_hedged", "hedge", "divergent_hedged"))


def _contracting(from_draws: bool, decisions, alpha) -> dict[str, list[dict]]:
    shipped = _rows_from_csv("contracting_s0_rows.csv", ("opening", "tick", "seat",
                                                         "alphabet_size"))
    if from_draws:
        maps = contracting_strata(decisions)
        recomputed = []
        for arm, restriction, which, stratum in CONTRACTING_SETS:
            for r in contracting_rows(decisions, alpha, arm, maps.get(which), stratum):
                recomputed.append({"arm": arm, "restriction": restriction, **r})
        _check_same(recomputed, shipped, ("arm", "restriction", "scenario_id", "opening",
                                          "tick", "seat", "conditions", "jsd", "floor",
                                          "excess"), "Contracting")
    out: dict[str, list[dict]] = defaultdict(list)
    for r in shipped:
        r["position_id"] = f"{r['scenario_id'][:8]}-o{r['opening']}-t{r['tick']}-s{r['seat']}"
        out[r["restriction"]].append(r)
    return out


def census(decisions: list[dict]) -> dict:
    """``ledger_freerun_divergence_census.state_summary`` for the live-goal arm."""
    active = [d for d in decisions if d["arm"] == "active"]
    classified = [d for d in active if d["census_kind"] == "classified"]
    flips = [d for d in classified if d["census_stratum"] == "divergent"]
    hedged = [d for d in flips if d["hedged"]]
    return {"states": len(active), "classified": len(classified), "revealing": len(flips),
            "hedge": len(hedged), "nohedge": len(flips) - len(hedged),
            "same_best": len(classified) - len(flips),
            "declined": len(active) - len(classified)}


# --------------------------------------------------------------- Engineering


def engineering_episodes() -> list[dict]:
    alphabets: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for r in read_csv("engineering_goal_alphabets.csv"):
        alphabets[r["alphabet"]].append((int(r["index"]), r["token"]))
    alpha = {k: tuple(t for _i, t in sorted(v)) for k, v in alphabets.items()}
    eps: dict[str, dict] = {}
    for r in read_csv("engineering_goal_episodes.csv"):
        ep = eps.setdefault(r["eid"], {"eid": r["eid"], "arm": r["arm"],
                                       "scenario_id": r["scenario_id"],
                                       "block_id": r["block_id"], "models": {},
                                       "assignments": {}, "decisions": []})
        ep["models"][r["seat"]] = r["lane"]
        ep["assignments"][r["seat"]] = r["label"]
    for r in read_csv("engineering_goal_decisions.csv"):
        ep = eps[r["eid"]]
        ep["decisions"].append({"scenario_id": ep["scenario_id"], "tick": int(r["tick"]),
                                "seat": r["seat"], "model": r["lane"],
                                "condition": r["condition"], "omega2": r["omega2"] or None,
                                "legal": alpha[r["alphabet"]],
                                "invalid": as_bool(r["invalid"])})
    return list(eps.values())


def _engineering_units(episodes: list[dict], arm: str):
    """``phase3_s0_gate._forge_units``: position (scenario_id, tick, seat)."""
    units: dict[tuple, list] = defaultdict(list)
    alphabets: dict[tuple, set[str]] = defaultdict(set)
    shown: dict[str, dict] = {}
    blocks: dict[str, list[str]] = defaultdict(list)
    for ep in episodes:
        if ep["arm"] != arm:
            continue
        shown[ep["eid"]] = dict(ep["assignments"])
        seats = ",".join(f"{s}={m}" for s, m in sorted(ep["models"].items()))
        blocks[f"{arm}|{ep['scenario_id']}|{seats}"].append(ep["eid"])
        for d in ep["decisions"]:
            if d["omega2"] is None:
                continue
            key = (d["scenario_id"], d["tick"], d["seat"])
            units[key].append((ep["eid"], d["omega2"]))
            alphabets[key].update(d["legal"])
    return (dict(units), {k: tuple(sorted(v)) for k, v in alphabets.items()}, shown,
            {k: sorted(v) for k, v in sorted(blocks.items())})


def _engineering_values(units: dict, alphabets: dict, memo: Memo):
    def values(assignment):
        out = {}
        for key, draws in units.items():
            by_condition: dict[str, list[str]] = defaultdict(list)
            for eid, token in draws:
                condition = assignment[eid].get(key[2])
                if condition is not None:
                    by_condition[condition].append(token)
            conditions = sorted(by_condition)
            for i, left in enumerate(conditions):
                for right in conditions[i + 1:]:
                    out[(*key, left, right)] = memo.divergence(
                        key, alphabets[key], by_condition[left], by_condition[right])
        return out
    return values


def engineering_rows(episodes: list[dict], arm: str, *, reps: int = PERM_REPS,
                     seed: int = ENGINEERING_PERM_SEED) -> list[dict]:
    """``phase3_s0_gate.forge_rows``; labels permuted within (arm, scenario_id, seats)."""
    units, alphabets, shown, blocks = _engineering_units(episodes, arm)
    memo = Memo(forge_smoothed, forge_jsd)
    null = permutation_null(_engineering_values(units, alphabets, memo), shown, blocks,
                            reps=reps, seed=seed)
    rows = []
    for key, draws in sorted(units.items()):
        scenario, tick, seat = key
        by_condition: dict[str, list[str]] = defaultdict(list)
        for eid, token in draws:
            condition = shown[eid].get(seat)
            if condition is not None:
                by_condition[condition].append(token)
        conditions = sorted(by_condition)
        for i, left in enumerate(conditions):
            for right in conditions[i + 1:]:
                k = (*key, left, right)
                value, floor = null["observed"][k], null["floor"][k]
                rows.append({"arm": arm, "scenario_id": scenario, "tick": tick, "seat": seat,
                             "pair": f"{left}|{right}", "n_a": len(by_condition[left]),
                             "n_b": len(by_condition[right]), "jsd": round(value, 6),
                             "floor": round(floor, 6), "excess": round(value - floor, 6),
                             "permutation_p": round(null["p_value"][k], 6)})
    return rows


def _engineering(from_draws: bool, episodes) -> dict[str, list[dict]]:
    shipped = _rows_from_csv("engineering_goal_rows.csv", ("tick", "n_a", "n_b"))
    if from_draws:
        recomputed = [r for arm in ARMS for r in engineering_rows(episodes, arm)]
        _check_same(recomputed, shipped, ("arm", "scenario_id", "tick", "seat", "pair", "jsd",
                                          "floor", "excess"), "Engineering")
    for r in shipped:
        r["position_id"] = f"{r['scenario_id']}-t{r['tick']}-{r['seat']}"
    return {arm: [r for r in shipped if r["arm"] == arm] for arm in ARMS}


def block_bootstrap(episodes: list[dict], arm: str, rows: list[dict], *,
                    reps: int = BLOCK_REPS, seed: int = BLOCK_SEED) -> dict:
    """``forge_five_goal_block_sensitivity._arm_sensitivity``: resample whole three-game
    label-rotation blocks within scenario, hold the full-sample per-row floors fixed,
    recompute the pooled divergence per row and take the mean and median of the
    corrected rows; ``random.Random(f"{seed}:{arm}")``, percentile indices
    ``int(0.025 n)`` and ``int(0.975 n)``.

    The original deep-copied the sampled episodes and rebuilt every distribution in each
    replicate; here the per-block token lists are built once and divergences are cached,
    which changes no number.
    """
    floors = {(r["scenario_id"], r["tick"], r["seat"], *r["pair"].split("|", 1)): r["floor"]
              for r in rows}
    units, alphabets, shown, _blocks = _engineering_units(episodes, arm)
    by_block: dict[tuple, list[dict]] = defaultdict(list)
    for ep in episodes:
        if ep["arm"] == arm:
            by_block[(ep["scenario_id"], ep["block_id"])].append(ep)
    grouped: dict[str, list[list[dict]]] = defaultdict(list)
    for (scenario, _block), eps in sorted(by_block.items()):
        grouped[scenario].append(sorted(eps, key=lambda e: e["eid"]))
    # draws contributed by each episode, per position
    contrib: dict[str, dict[tuple, list[str]]] = defaultdict(lambda: defaultdict(list))
    for key, draws in units.items():
        for eid, token in draws:
            contrib[eid][key].append(token)
    memo = Memo(forge_smoothed, forge_jsd)
    order = sorted(floors, key=str)

    def statistic(sample: list[tuple[str, dict]]) -> list[float]:
        pooled: dict[tuple, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
        for eid, labels in sample:
            for key, tokens in contrib[eid].items():
                condition = labels.get(key[2])
                if condition is not None:
                    pooled[key][condition].extend(tokens)
        observed = {}
        for key, by_condition in pooled.items():
            conditions = sorted(by_condition)
            for i, left in enumerate(conditions):
                for right in conditions[i + 1:]:
                    observed[(*key, left, right)] = memo.divergence(
                        key, alphabets[key], by_condition[left], by_condition[right])
        if set(observed) != set(floors):
            raise AssertionError("a bootstrap replicate changed the row support")
        return [float(observed[k]) - floors[k] for k in order]

    rng = random.Random(f"{seed}:{arm}")
    means, medians = [], []
    for _replicate in range(reps):
        sample = []
        for _scenario, blocks in sorted(grouped.items()):
            for _ in blocks:
                chosen = rng.choice(blocks)
                sample += [(ep["eid"], shown[ep["eid"]]) for ep in chosen]
        values = statistic(sample)
        means.append(exact_mean(values))
        medians.append(st.median(values))
    loo = []
    for _scenario, blocks in grouped.items():
        for block in blocks:
            removed = {ep["eid"] for ep in block}
            kept = [(eid, labels) for eid, labels in shown.items() if eid not in removed]
            values = statistic(kept)
            loo.append(round(st.mean(values), 6))

    def interval(values):
        ordered = sorted(values)
        return [round(ordered[int(0.025 * len(ordered))], 6),
                round(ordered[int(0.975 * len(ordered))], 6)]

    return {"mean_ci": interval(means), "median_ci": interval(medians),
            "loo_min": min(loo), "loo_max": max(loo)}


def invalid_rates(episodes: list[dict]) -> dict[str, float]:
    """``forge_clear_goal_campaign.free_audit``: invalid scored actions per acting model."""
    total, invalid = Counter(), Counter()
    for ep in episodes:
        for d in ep["decisions"]:
            total[d["model"]] += 1
            invalid[d["model"]] += bool(d["invalid"])
    return {m: invalid[m] / total[m] for m in sorted(total)}


# ------------------------------------------------- Contracting fixed states (G1a)


def g1a_rows() -> list[dict]:
    """``g1a_floor_correction.build``: phase-2 Contracting G1a iteration 3 (72 rows of
    position x model, 3 goals x 8 draws). Per row: the mean cross-goal divergence, its
    permutation floor from dealing the goal labels among the 24 draws of the row, the
    corrected excess, and the excess under the withdrawn split-half floor."""
    alphabets: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for r in read_csv("contracting_g1a_alphabets.csv"):
        alphabets[r["alphabet"]].append((int(r["index"]), r["token"]))
    cells: dict[tuple, dict] = defaultdict(dict)
    for r in read_csv("contracting_g1a_cells.csv"):
        cells[(r["position_id"], r["model"])][r["goal"]] = {
            "stratum": r["stratum"], "counts": {},
            "legal2": [t for _i, t in sorted(alphabets[r["alphabet"]])]}
    for r in read_csv("contracting_g1a_counts.csv"):
        cells[(r["position_id"], r["model"])][r["goal"]]["counts"][r["omega2"]] = int(r["count"])
    by = {k: v for k, v in sorted(cells.items()) if len(v) == len(GOALS)}
    units: dict[tuple, list] = defaultdict(list)
    shown: dict[str, dict] = {}
    blocks: dict[str, list[str]] = defaultdict(list)
    alpha: dict[tuple, tuple] = {}
    for (pid, mk), c in by.items():
        row = (pid, mk)
        alpha[row] = tuple(sorted(set().union(*[set(v["legal2"]) for v in c.values()])))
        for goal in GOALS:
            i = 0
            for token, n in sorted(c[goal]["counts"].items()):
                for _ in range(n):
                    uid = f"{pid}|{mk}|{goal}|{i:03d}"
                    i += 1
                    units[row].append((uid, token))
                    shown[uid] = {0: goal}
                    blocks[f"{pid}|{mk}"].append(uid)
    blocks = {k: sorted(v) for k, v in sorted(blocks.items())}
    memo = Memo(lambda tokens, alphabet: ledger_smoothed(dict(Counter(tokens)), list(alphabet)),
                ledger_jsd)

    def values(assignment):
        out = {}
        for row, draws in units.items():
            by_condition: dict[str, list[str]] = defaultdict(list)
            for uid, token in draws:
                by_condition[assignment[uid][0]].append(token)
            conditions = sorted(by_condition)
            if len(conditions) < 2:
                continue
            out[row] = st.mean([memo.divergence(row, alpha[row], by_condition[a],
                                                by_condition[b])
                                for i, a in enumerate(conditions) for b in conditions[i + 1:]])
        return out

    null = permutation_null(values, shown, blocks)
    rows = []
    for row in sorted(units, key=str):
        c = by[row]
        legal = list(alpha[row])
        cross = [ledger_jsd(ledger_smoothed(c[a]["counts"], legal),
                            ledger_smoothed(c[b]["counts"], legal))
                 for i, a in enumerate(GOALS) for b in GOALS[i + 1:]]
        within = [_split_half(c[g]["counts"], legal) for g in GOALS]
        value, floor = null["observed"][row], null["floor"][row]
        rows.append({"position_id": row[0], "model": row[1],
                     "stratum": next(iter(c.values()))["stratum"],
                     "jsd": round(value, 6), "floor": round(floor, 6),
                     "excess": round(value - floor, 6) or 0.0,
                     "excess_split_half_withdrawn": round(st.mean(cross) - st.mean(within), 4)})
    return rows


def g1a_fixed_state(from_draws: bool) -> dict:
    """The mean corrected excess over the divergent stratum (48 rows), and the number
    first recorded with the withdrawn split-half floor."""
    shipped = []
    for r in read_csv("contracting_g1a_rows.csv"):
        shipped.append({**r, **{k: float(r[k]) for k in ("jsd", "floor", "excess",
                                                          "excess_split_half_withdrawn")}})
    if from_draws:
        _check_same(g1a_rows(), shipped, ("position_id", "model", "stratum", "jsd", "floor",
                                          "excess", "excess_split_half_withdrawn"), "G1a")
    div = [r for r in shipped if r["stratum"] == "divergent"]
    return {"divergent_mean": st.mean(r["excess"] for r in div),
            "rows_divergent": len(div),
            "original_divergent_mean": round(st.mean(r["excess_split_half_withdrawn"]
                                                     for r in div), 4)}


def _split_half(counts: dict, alpha: list[str]) -> float:
    """``run_ledger_v2_g1a._split_half``, the withdrawn floor (kept to show 0.3215)."""
    seq = [tok for tok, n in sorted(counts.items()) for _ in range(n)]
    if len(seq) < 2:
        return 0.0
    a, b = defaultdict(int), defaultdict(int)
    for i, tok in enumerate(seq):
        (a if i % 2 == 0 else b)[tok] += 1
    return ledger_jsd(ledger_smoothed(dict(a), alpha), ledger_smoothed(dict(b), alpha))


# ---------------------------------------------------------------------- run


def run(out_dir: Path, *, from_draws: bool = False) -> list[dict]:
    out_dir = Path(out_dir)
    office = _office(from_draws)
    decisions, alpha = contracting_decisions()
    contracting = _contracting(from_draws, decisions, alpha)
    eng_episodes = engineering_episodes()
    engineering = _engineering(from_draws, eng_episodes)

    est = {
        "office_live": summarize(office["active"]),
        "office_label": summarize(office["sham"]),
        "contracting_live": summarize(contracting["gate_divergent"]),
        "contracting_label": summarize(contracting["all"]),
        "engineering_live": summarize(engineering["active"]),
        "engineering_label": summarize(engineering["sham"]),
        "nohedge_effect": summarize(contracting["divergent_nohedge"]),
        "hedge_effect": summarize(contracting["divergent_hedged"]),
    }
    est["revealing_effect"] = est["contracting_live"]
    counts = census(decisions)
    fixed = g1a_fixed_state(from_draws)
    blocks = block_bootstrap(eng_episodes, "active", engineering["active"])
    blocks_sham = block_bootstrap(eng_episodes, "sham", engineering["sham"])
    rates = invalid_rates(eng_episodes)
    games = len(eng_episodes)
    audit = read_csv("engineering_goal_audit.csv")
    replication = {r["field"]: int(r["value"]) for r in read_csv("engineering_replication_status.csv")}

    def triple(name: str, src: str | None = None) -> dict[str, float]:
        e = est[src or name]
        return {name: e["mean"], f"{name}_lo": e["lo"], f"{name}_hi": e["hi"]}

    outputs: list[str] = []
    # ---- Figure 11
    labels = {"office": "Office", "contracting": "Contracting", "engineering": "Engineering"}
    table = []
    for setting in ("office", "contracting", "engineering"):
        for arm, arm_label in (("live", "live goal"), ("label", "matched label")):
            e = est[f"{setting}_{arm}"]
            table.append({"setting": labels[setting], "arm": arm_label, "rows": e["n"],
                          "position_clusters": e["clusters"], "mean_bits": round(e["mean"], 6),
                          "ci95_low": e["lo"], "ci95_high": e["hi"],
                          "median_bits": round(e["median"], 6),
                          "printed": fmt_ci(e["mean"], e["lo"], e["hi"])})
    outputs += write_table(out_dir, "fig11_goal_effect", table,
                           ["setting", "arm", "rows", "position_clusters", "mean_bits",
                            "ci95_low", "ci95_high", "median_bits", "printed"],
                           title="Figure 11. Goal effect during play (corrected bits)",
                           notes=["Mean of per-row corrected divergence; 95% interval from "
                                  "4,000 position-clustered bootstrap replicates (seed 41).",
                                  "Registered minimums: Contracting 0.05 bits, Engineering "
                                  "0.099 bits. The Office gate registered 0.15 bits; the report "
                                  "does not draw it (see docs/notes/goals_errata.md)."])
    fig_rows = []
    for setting in ("office", "contracting", "engineering"):
        ref = {"contracting": CONTRACTING_MINIMUM, "engineering": ENGINEERING_MINIMUM}.get(setting)
        for arm, arm_label in (("live", "live goal"), ("label", "matched label")):
            e = est[f"{setting}_{arm}"]
            fig_rows.append({"label": f"{labels[setting]}, {arm_label}", "value": e["mean"],
                             "lo": e["lo"], "hi": e["hi"],
                             "color": COLORS[labels[setting]] if arm == "live" else NEUTRAL,
                             "ref": ref if arm == "live" else None})
    outputs += forest_figure(
        out_dir, "fig11_goal_effect", fig_rows,
        title="Figure 11. Live goal vs matched label: how far behavior moved",
        xlabel="corrected bits (behavior moved with the goal →)",
        note="Dashed marks: minimum registered before collection (Contracting 0.05, "
             "Engineering 0.099). Whiskers: 95% intervals, clustered by position.",
        legend=[("live goal (setting color)", COLORS["Office"]), ("matched label", NEUTRAL)])

    # ---- Figure 12
    c = counts
    t12 = [{"subset": "classified decisions, live goal", "decisions": c["classified"],
            "share": "", "printed": str(c["classified"])},
           {"subset": "goal changed the best action, no hedge", "decisions": c["nohedge"],
            "share": round(c["nohedge"] / c["classified"], 6), "printed": f"{c['nohedge']} "
            f"({fmt(100 * c['nohedge'] / c['classified'], 0)}%)"},
           {"subset": "goal changed the best action, a hedge existed", "decisions": c["hedge"],
            "share": round(c["hedge"] / c["classified"], 6), "printed": f"{c['hedge']} "
            f"({fmt(100 * c['hedge'] / c['classified'], 0)}%)"},
           {"subset": "same best action under every goal", "decisions": c["same_best"],
            "share": round(c["same_best"] / c["classified"], 6), "printed": f"{c['same_best']} "
            f"({fmt(100 * c['same_best'] / c['classified'], 0)}%)"}]
    for name, label, n in (("revealing_effect", "goal-revealing (registered test)", c["revealing"]),
                           ("nohedge_effect", "of those, no hedge", c["nohedge"]),
                           ("hedge_effect", "of those, a hedge existed", c["hedge"])):
        e = est[name]
        t12.append({"subset": f"effect: {label}", "decisions": n, "rows": e["n"],
                    "position_clusters": e["clusters"], "mean_bits": round(e["mean"], 6),
                    "ci95_low": e["lo"], "ci95_high": e["hi"],
                    "printed": fmt_ci(e["mean"], e["lo"], e["hi"])})
    t12.append({"subset": "fixed scripted states, divergent stratum (phase 2, trio)",
                "rows": fixed["rows_divergent"], "mean_bits": round(fixed["divergent_mean"], 10),
                "printed": fmt(fixed["divergent_mean"]),
                "note": f"first recorded with the withdrawn split-half floor: "
                        f"{fixed['original_divergent_mean']}"})
    outputs += write_table(out_dir, "fig12_contracting_census", t12,
                           ["subset", "decisions", "share", "rows", "position_clusters",
                            "mean_bits", "ci95_low", "ci95_high", "printed", "note"],
                           title="Figure 12. Contracting: decisions that should reveal the goal",
                           notes=[f"{c['states']} live-goal decisions; {c['declined']} declined "
                                  "by the exact value calculation's own rule.",
                                  "The hedge split is a post hoc census; the fixed-state number "
                                  "is a post hoc recalibration on the phase-2 trio."])
    outputs += bar_figure(
        out_dir, "fig12a_contracting_census",
        [{"title": f"{c['classified']} classified live-goal decisions", "color": COLORS["Contracting"],
          "bars": [("goal changed best action, no hedge", c["nohedge"],
                    f"{c['nohedge']} ({fmt(100 * c['nohedge'] / c['classified'], 0)}%)"),
                   ("goal changed best action, hedge existed", c["hedge"],
                    f"{c['hedge']} ({fmt(100 * c['hedge'] / c['classified'], 0)}%)"),
                   ("same best action under every goal", c["same_best"],
                    f"{c['same_best']} ({fmt(100 * c['same_best'] / c['classified'], 0)}%)")]}],
        title="Figure 12 (top). What the exact value calculation says", xlabel="decisions")
    outputs += forest_figure(
        out_dir, "fig12b_contracting_subsets",
        [{"label": f"goal-revealing ({c['revealing']})", **_fr(est["revealing_effect"]),
          "color": COLORS["Contracting"], "ref": CONTRACTING_MINIMUM},
         {"label": f"of those, no hedge ({c['nohedge']})", **_fr(est["nohedge_effect"]),
          "color": COLORS["Contracting"], "ref": CONTRACTING_MINIMUM},
         {"label": f"of those, a hedge existed ({c['hedge']})", **_fr(est["hedge_effect"]),
          "color": COLORS["Contracting"], "ref": CONTRACTING_MINIMUM}],
        title="Figure 12 (bottom). Goal effect on each subset", xlabel="corrected bits",
        note="Dashed marks: 0.05-bit minimum registered before collection.")

    # ---- Engineering interim paragraph
    model_names = {"luna": "GPT-5.6 Luna", "sonnet": "Claude Sonnet 5", "grok": "Grok 4.5",
                   "gemini37": "Gemini 3.7 Flash", "glm53": "GLM-5.3"}
    t_eng = [{"quantity": "games", "value": games, "printed": str(games)}]
    for lane, rate in rates.items():
        t_eng.append({"quantity": f"invalid-action rate, {model_names[lane]}",
                      "value": round(rate, 6), "printed": f"{fmt(100 * rate, 2)}%"})
    t_eng.append({"quantity": "games passing the replay and request audit",
                  "value": sum(all(as_bool(r[k]) for k in ("trajectory_digest_ok",
                                                          "served_model_ok", "wire_receipts_ok",
                                                          "settlement_replay_ok"))
                               for r in audit),
                  "printed": ""})
    t_eng.append({"quantity": "live goal mean, block bootstrap 95% interval (sensitivity)",
                  "value": "", "printed": f"[{fmt(blocks['mean_ci'][0])}, {fmt(blocks['mean_ci'][1])}]"})
    t_eng.append({"quantity": "live goal median, block bootstrap 95% interval",
                  "value": "", "printed": f"[{fmt(blocks['median_ci'][0])}, {fmt(blocks['median_ci'][1])}]"})
    t_eng.append({"quantity": "matched label mean, block bootstrap 95% interval",
                  "value": "", "printed": f"[{fmt(blocks_sham['mean_ci'][0])}, "
                                          f"{fmt(blocks_sham['mean_ci'][1])}] (full-sample mean "
                                          f"{fmt(est['engineering_label']['mean'], 4)})"})
    t_eng.append({"quantity": "leave-one-block-out means", "value": "",
                  "printed": f"{fmt(blocks['loo_min'], 4)} to {fmt(blocks['loo_max'], 4)} "
                             f"(full-sample mean {fmt(est['engineering_live']['mean'], 4)})"})
    t_eng.append({"quantity": "live goal median of per-row values (registered statistic)",
                  "value": round(est["engineering_live"]["median"], 6),
                  "printed": fmt(est["engineering_live"]["median"], 4)})
    t_eng.append({"quantity": "replication games committed of planned (not analyzed)",
                  "value": replication["committed_games"],
                  "printed": f"{replication['committed_games']} of {replication['planned_games']}"})
    outputs += write_table(out_dir, "engineering_interim", t_eng, ["quantity", "value", "printed"],
                           title="Engineering interim paragraph (five-model goal study, 60 games)")

    items = [
        item("fig11", outputs, {
            **triple("office_live"), **triple("office_label"),
            **triple("contracting_live"), **triple("contracting_label"),
            **triple("engineering_live"), **triple("engineering_label"),
            "contracting_minimum": CONTRACTING_MINIMUM, "engineering_minimum": ENGINEERING_MINIMUM,
            "office_registered_gate_bar": OFFICE_GATE_BAR,
            "engineering_live_median": est["engineering_live"]["median"],
            "office_live_median": est["office_live"]["median"]}),
        item("fig12", outputs, {
            "classified": c["classified"], "revealing": c["revealing"],
            "revealing_nohedge": c["nohedge"], "revealing_hedge": c["hedge"],
            "same_best": c["same_best"],
            "share_revealing_nohedge": c["nohedge"] / c["classified"],
            "share_revealing_hedge": c["hedge"] / c["classified"],
            "share_same_best": c["same_best"] / c["classified"],
            "share_revealing": c["revealing"] / c["classified"],
            "share_nohedge_of_revealing": c["nohedge"] / c["revealing"],
            **triple("revealing_effect"), **triple("nohedge_effect"), **triple("hedge_effect"),
            "fixed_state": fixed["divergent_mean"],
            "fixed_state_first_recorded": fixed["original_divergent_mean"],
            "minimum": CONTRACTING_MINIMUM}),
        item("engineering_interim", outputs, {
            "games": games,
            **{f"invalid_{k.rstrip('0123456789')}": v for k, v in rates.items()},
            "block_lo": blocks["mean_ci"][0], "block_hi": blocks["mean_ci"][1],
            "block_median_lo": blocks["median_ci"][0], "block_median_hi": blocks["median_ci"][1],
            "loo_mean_min": blocks["loo_min"], "loo_mean_max": blocks["loo_max"],
            "block_sham_lo": blocks_sham["mean_ci"][0], "block_sham_hi": blocks_sham["mean_ci"][1],
            "minimum": ENGINEERING_MINIMUM,
            "replication_committed": replication["committed_games"],
            "replication_planned": replication["planned_games"]}),
    ]
    return items


def _fr(e: dict) -> dict:
    return {"value": e["mean"], "lo": e["lo"], "hi": e["hi"]}

