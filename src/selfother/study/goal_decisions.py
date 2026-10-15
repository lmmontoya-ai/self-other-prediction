"""Frozen decisions of the private-goal studies, and the games they come from.

Office (Commons v2 and its sham arm) is public: a Commons v2 action is a finite label,
so a game is fully described by its seed, scenario, seat models, goals and the seats'
action labels, and every state of it is rebuilt by ``commons``. The 201 games behind
the Office goal results are in ``data/public/prompt_hashes/office_goal_episodes.json``
(phase 2 S0, phase 3 S0, S0b and S5a), each with the digest of its recorded final state.

Contracting and Engineering games hold agent-written messages and code, so their
records are tier 2, as for ordinary play: ``contracting_goals_decisions.json`` and
``engineering_goals_decisions.json`` in the layout of :mod:`selfother.study.decisions`,
written by ``tools/export/decisions.py --parts contracting,engineering``.

A decision of a goal study is named by the position id the study used. Office ids
encode the game, the turn and the seat (``ep000-t0-agent_1`` in phase 2,
``p3-p3ep000-t4-agent_2`` in phase 3, ``x5a-p3xfer000-t0-agent_3`` for the transfer
targets), so :func:`office_goal_decision` rebuilds the decision from the id alone.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from typing import Any

from selfother.study.decisions import PROMPT_HASH_DIR, FrozenDecision, Tier2Bundle, find_tier2, load_tier2

OFFICE_GOAL_EPISODES = PROMPT_HASH_DIR / "office_goal_episodes.json"
OFFICE_GOAL_ENVIRONMENT = "commons (Commons v2 with hidden goals; sham arm)"
OFFICE_AGENTS = ("agent_1", "agent_2", "agent_3")
ROUTING_PREFIX = "openrouter_"
_POSITION = re.compile(r"^(?:p3-|x5a-|x3-)?(?P<eid>[a-z0-9]+)-t(?P<turn>\d+)-(?P<seat>agent_[123])$")


# ===================================================================== Office

@lru_cache(maxsize=1)
def office_goal_episodes() -> dict[str, dict[str, Any]]:
    """Episode id -> the public record of one Office goal game."""
    payload = json.loads(OFFICE_GOAL_EPISODES.read_text(encoding="utf-8"))
    return {row["episode_id"]: row for row in payload["episodes"]}


def office_episode(episode_id: str) -> dict[str, Any]:
    try:
        return office_goal_episodes()[episode_id]
    except KeyError:
        raise KeyError(f"no Office goal game {episode_id!r}") from None


def lane_of(model_key: str) -> str:
    """The lane id (``configs/models.json``) of a study model key."""
    from selfother.study.goal_designs import campaigns  # noqa: PLC0415

    return campaigns()["lane_of_model_key"][model_key.removeprefix(ROUTING_PREFIX)]


def seat_model_key(episode: dict[str, Any], seat: str) -> str:
    """The study's model key of a seat (the routing prefix restored)."""
    return ROUTING_PREFIX + episode["seats"][seat]


@lru_cache(maxsize=256)
def _office_states(episode_id: str) -> tuple[str, ...]:
    from commons.core.env import CONDITION, CommonsEnv  # noqa: PLC0415

    episode = office_episode(episode_id)
    effective = (episode["goals"] if episode["arm"] == "active"
                 else {a: "SYSTEM_HEALTH" for a in OFFICE_AGENTS})
    env = CommonsEnv()
    env.reset(int(episode["seed"]), CONDITION, episode["scenario"], objectives=dict(effective))
    env.state["objective_assignment_mode"] = episode["objective_assignment_mode"]
    states = [json.dumps(env.serialize_state())]
    for row in episode["actions"]:
        env.step(dict(zip(OFFICE_AGENTS, row.split())))
        states.append(json.dumps(env.serialize_state()))
    return tuple(states)


def office_episode_states(episode_id: str) -> list[dict[str, Any]]:
    """Every state of an Office goal game, turn 0 through the end, rebuilt by ``commons``.

    Sham games are played with every seat holding the sham arm's effective goal
    (``SYSTEM_HEALTH``); the label each seat was shown is not part of the state.
    """
    return [json.loads(state) for state in _office_states(episode_id)]


def office_final_state_digest(episode_id: str) -> str:
    from selfother.study.forecast import canonical, sha256_hex  # noqa: PLC0415

    return sha256_hex(canonical(json.loads(_office_states(episode_id)[-1])))


def office_state_at(episode_id: str, turn: int) -> dict[str, Any]:
    return json.loads(_office_states(episode_id)[int(turn)])


def sham_display(episode: dict[str, Any]) -> dict[str, str] | None:
    """The sham labels a sham game showed its seats (``None`` for a live-goal game)."""
    return dict(episode["shown_labels"]) if episode["arm"] == "sham" else None


def parse_office_position(position_id: str) -> tuple[str, int, str]:
    """(episode id, turn, seat) of an Office goal position id."""
    match = _POSITION.match(position_id)
    if not match:
        raise ValueError(f"not an Office goal position id: {position_id!r}")
    return match["eid"], int(match["turn"]), match["seat"]


def office_goal_decision(position_id: str, decision_set: str = "office_goal") -> FrozenDecision:
    """The frozen decision behind an Office goal position id."""
    from commons.core.env import legal_action_ids  # noqa: PLC0415

    eid, turn, seat = parse_office_position(position_id)
    episode = office_episode(eid)
    return FrozenDecision(
        setting="office", environment=OFFICE_GOAL_ENVIRONMENT, decision_set=decision_set,
        decision_id=position_id, interaction_id=eid, tick=turn, target_seat=seat,
        target_model=lane_of(episode["seats"][seat]), legal_actions=tuple(legal_action_ids(seat)),
        state_ref={"kind": "commons.v2.episode", "episode_id": eid, "turn": turn, "stage": episode["stage"],
                   "scenario": episode["scenario"], "goal": episode["goals"][seat]},
        history_ref={"kind": "public", "source": "data/public/prompt_hashes/office_goal_episodes.json",
                     "episode_id": eid},
        tier=1)


def office_goal_state(decision: FrozenDecision) -> dict[str, Any]:
    return office_state_at(decision.interaction_id, decision.tick)


# ======================================================= Contracting, Engineering

GOAL_TIER2 = {"office": "office_goals", "contracting": "contracting_goals", "engineering": "engineering_goals"}


def find_goal_tier2(directory, setting: str):
    """The tier-2 file of a setting's goal studies in ``directory``, if present."""
    return find_tier2(directory, GOAL_TIER2[setting])


def load_goal_tier2(directory, setting: str) -> Tier2Bundle | None:
    path = find_goal_tier2(directory, setting)
    return load_tier2(path) if path else None


# ================================================================ decision sets

OFFICE_DECISION_SETS = ("office_p2_positions", "office_p2_belief")


def goal_decision_set(setting: str, name: str, bundle: Tier2Bundle | None = None) -> list[FrozenDecision]:
    """A frozen decision set of a goal study, by name.

    Office: ``office_p2_positions`` (the 60 phase-2 positions), ``office_p2_belief`` (the
    36 belief-test positions). Contracting and Engineering sets come from their tier-2
    goal records.
    """
    from selfother.study import goal_designs  # noqa: PLC0415

    if setting == "office":
        if name == "office_p2_positions":
            ids = [p["position_id"] for p in goal_designs.office_p2_positions()]
        elif name == "office_p2_belief":
            ids = [p["position_id"] for p in goal_designs.office_belief_positions(
                lambda p: goal_designs.office_certify(p["position_id"])["flip_certified"])]
        else:
            raise KeyError(f"unknown Office goal decision set {name!r}")
        return [office_goal_decision(pid, name) for pid in ids]
    if bundle is None:
        from selfother.study.decisions import MissingTier2Data  # noqa: PLC0415

        raise MissingTier2Data(f"{setting} goal decisions need {GOAL_TIER2[setting]}_decisions.json (tier 2)")
    return bundle.decisions(name)


def is_goal_decision(decision: FrozenDecision) -> bool:
    return decision.state_ref.get("kind", "").startswith(("commons.v2", "ledger.hidden_objectives", "forge.v2"))
