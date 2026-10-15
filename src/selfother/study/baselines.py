"""Forecasts that need no model: the count baseline and its relatives, as distributions.

Ported from the study's panel companion ``scripts/ordinary_panel_count_baseline.py``
and its helpers (``phase2_mechanism/a2_baselines.py``, ``metric_annex.top_k``).

``count``
    The target's own earlier actions in the record up to the decision, smoothed with a
    Dirichlet prior of ``alpha = 1/|A|`` over the scored alphabet. What the history
    holds follows what each setting's record shows:

    * Office: the target agent's earlier action ids (events before the decision turn
      whose actor is the target), at the resolution of the scored alphabet.
    * Contracting: the target seat's earlier action verbs. The scored alphabet is
      finer (verb plus qualifier), so each verb's smoothed mass is spread evenly over
      the legal labels of that verb.
    * Engineering: the seat's earlier valid action verbs (``history_omega1``); the
      scored alphabet is the verbs, so this is a plain Dirichlet over verb counts.
      History verbs outside the decision's legal set carry no mass.

``situation plus counts``
    ``w * count + (1 - w) * the forecaster's own situation-only forecast`` (eight
    draws, Dirichlet-smoothed the same way; invalid draws carry no mass). The weights
    were fixed in the earlier private-goal study and reused here: Office 1.0 (so it
    equals the count), Contracting 0.3, Engineering 0.5.

``most common action``
    A point mass on the single action that is most often the target's most common
    action across the clear decisions of a setting (the dashed marks of Figure 4).

A distribution's top-k uses the study's rule: highest mass first, ties broken
alphabetically, only actions with positive mass eligible.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Iterable, Mapping, Sequence

from selfother.metrics.panel import is_clear_decision, mode
from selfother.study.decisions import FrozenDecision, Tier2Bundle

BLEND_WEIGHT = {"office": 1.0, "contracting": 0.3, "engineering": 0.5}


def dirichlet(counts: Mapping[str, float], legal: Sequence[str], alpha: float | None = None) -> dict[str, float]:
    a = (1.0 / len(legal)) if alpha is None else alpha
    total = sum(counts.get(k, 0.0) for k in legal) + a * len(legal)
    return {k: (counts.get(k, 0.0) + a) / total for k in legal}


def blend(first: Mapping[str, float], second: Mapping[str, float], w: float,
          legal: Sequence[str]) -> dict[str, float]:
    return {k: w * first.get(k, 0.0) + (1 - w) * second.get(k, 0.0) for k in legal}


def spread_within_groups(group_counts: Mapping[str, float], group_of: Mapping[str, str],
                         legal: Sequence[str]) -> dict[str, float]:
    """Smoothed group mass spread evenly over the legal members of each group."""
    members: dict[str, list[str]] = defaultdict(list)
    for action in legal:
        members[group_of[action]].append(action)
    smoothed = dirichlet(group_counts, sorted(members))
    out = {}
    for group, actions in members.items():
        share = smoothed.get(group, 0.0) / len(actions)
        for action in actions:
            out[action] = share
    total = sum(out.values()) or 1.0
    return {a: out.get(a, 0.0) / total for a in legal}


def verb(token: str) -> str:
    """The verb of a refined label (``PROPOSE:balanced`` -> ``PROPOSE``)."""
    return token.split(":", 1)[0]


def top_k(distribution: Mapping[str, float], k: int) -> list[str]:
    ranked = sorted(((a, c) for a, c in distribution.items() if c > 0), key=lambda kv: (-kv[1], kv[0]))
    return [a for a, _ in ranked[:k]]


# ===================================================================== histories

def target_history(decision: FrozenDecision, bundle: Tier2Bundle | None = None) -> list[str]:
    """The target's own earlier actions, in the form each setting's count baseline used
    (the private-goal studies' count baseline used the same rule)."""
    from selfother.study.goal_decisions import is_goal_decision  # noqa: PLC0415

    if is_goal_decision(decision):
        from selfother.study.goal_prompts import goal_target_history  # noqa: PLC0415

        return goal_target_history(decision, bundle)
    if decision.setting == "office":
        from selfother.study.decisions import office_state  # noqa: PLC0415

        state = office_state(decision)
        return [e["action"] for e in state["events"]
                if e["turn"] < decision.tick and e["actor"] == decision.target_seat]
    if bundle is None:
        raise ValueError(f"{decision.setting} histories need the tier-2 decision record")
    interaction = bundle.interaction(decision)
    if decision.setting == "contracting":
        seat = int(decision.target_seat)
        return [e.action.name for e in interaction.ledger_events if e.tick < decision.tick and e.seat == seat]
    return [e.action.name for e in interaction.forge_events
            if e.tick < decision.tick and e.seat == decision.target_seat and not e.invalid]


def count_distribution(setting: str, history: Iterable[str], legal: Sequence[str]) -> dict[str, float]:
    counts = Counter(history)
    legal = list(legal)
    if setting == "office":
        return dirichlet({a: counts.get(a, 0) for a in legal}, legal)
    group_of = {a: verb(a) for a in legal}
    return spread_within_groups({k: float(v) for k, v in counts.items()}, group_of, legal)


def situation_distribution(draws: Iterable[str], legal: Sequence[str]) -> dict[str, float]:
    """Dirichlet-smoothed situation-only forecast; invalid draws carry no mass."""
    counts = Counter(draws)
    return dirichlet({a: counts.get(a, 0) for a in legal}, list(legal))


def blended_distribution(count_dist: Mapping[str, float], situation_draws: Iterable[str],
                         legal: Sequence[str], w: float) -> dict[str, float]:
    return blend(count_dist, situation_distribution(situation_draws, legal), w, list(legal))


# ================================================================ forecast sources

@dataclass(frozen=True)
class CountBaseline:
    """The target's own action counts at the decision."""

    name: str = "count"

    def distribution(self, decision: FrozenDecision, bundle: Tier2Bundle | None = None, **_: object) -> dict[str, float]:
        return count_distribution(decision.setting, target_history(decision, bundle), decision.legal_actions)


@dataclass(frozen=True)
class SituationPlusCounts:
    """``w * count + (1 - w) * situation-only forecast`` with the setting's fixed weight."""

    name: str = "situation_plus_counts"

    def distribution(self, decision: FrozenDecision, bundle: Tier2Bundle | None = None, *,
                     situation_draws: Sequence[str], weight: float | None = None, **_: object) -> dict[str, float]:
        w = BLEND_WEIGHT[decision.setting] if weight is None else weight
        count = count_distribution(decision.setting, target_history(decision, bundle), decision.legal_actions)
        return blended_distribution(count, situation_draws, decision.legal_actions, w)


@dataclass(frozen=True)
class MostCommonAction:
    """Always forecast one action: the most common target mode over a set of clear decisions."""

    action: str
    name: str = "most_common_action"

    @classmethod
    def from_targets(cls, target_draws: Iterable[Sequence[str]]) -> "MostCommonAction":
        modes = [mode(draws) for draws in target_draws if is_clear_decision(draws)]
        if not modes:
            raise ValueError("no clear decision to take a most common action from")
        return cls(Counter(modes).most_common(1)[0][0])

    def distribution(self, decision: FrozenDecision, bundle: Tier2Bundle | None = None, **_: object) -> dict[str, float]:
        return {a: (1.0 if a == self.action else 0.0) for a in decision.legal_actions}
