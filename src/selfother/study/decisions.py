"""Frozen decisions: one record format for the three settings, and its loaders.

A frozen decision is one moment of a real interaction, paused just before the target
acts. Every rerun starts from one: the forecaster prompts and the target's acting
prompt are rebuilt from it, and replays sample the target at it.

:class:`FrozenDecision` holds what identifies the moment and how to rebuild it:

``setting``            ``office``, ``contracting`` or ``engineering``.
``environment``        the environment version, e.g. ``commons.v1``.
``decision_set``       the frozen set it belongs to (``office_m44``, ...).
``decision_id``        the id the study's manifests use.
``interaction_id``     the interaction (episode) it came from; the bootstrap cluster.
``tick``               the turn or tick of the decision.
``target_seat``        the seat that moves (``agent_1``, ``1``, ``API``, ...).
``target_model``       lane id of the model that held the seat in the recorded
                       interaction (``luna``, ``sonnet``, ``grok``), or ``None``
                       when it is not public.
``legal_actions``      the scoring alphabet of the study (the target's legal actions).
``state_ref``          how to rebuild the state (bank, scenario, seed, ...).
``history_ref``        where the history before the decision lives (public or tier 2).
``tier``               1 if everything needed is public, 2 if it needs restricted data.

Office decisions are public. Their states are rebuilt by ``commons.v1`` from seeds and
action labels (:func:`office_decisions`). Contracting and Engineering histories contain
agent-written messages and code, so they are tier-2 data, shared on request and never
committed. :func:`load_tier2` reads a tier-2 file in the layout below; the exporter
``tools/export/decisions.py`` writes it from the private study data.

Tier-2 layout (JSON, one file per setting)::

    {
      "schema": "selfother.tier2_decisions/1",
      "setting": "contracting" | "engineering",
      "environment": {...},              # package, bank, run code version, caps
      "interactions": {
        "<interaction_id>": {
          "meta":   {...},               # the episode log's meta record, seats as lane ids
          "events": [{"tick", "seat", "action": {"name", "args"}, ...}],
          "calls":  [{"tick", "seat", "purpose", "attempt", "digest"}],
          "log_sha256": "<sha256 of the source episode log>"
        }
      },
      "decision_sets": {"<decision_set>": [<FrozenDecision as a dict>, ...]}
    }

``events`` are the log's event records without wall-clock fields; they are what the
environment replays. ``calls`` keep only the acting-call digests, which Stage 1 checks
the rebuilt acting prompt against; no model reply is stored. Every episode of a run is
included, not only those holding a decision, because the selection census needs them
all; ``finished`` (per interaction) says whether the log ended with a result record.

Files exported with traces add, per interaction, ``records`` (the log's meta, call and
event records with the replies, for the reasoning views) and, at the top level,
``summaries`` (the machine-written summaries). The Office file has no interactions; it
holds ``generator_model_key`` (which model generated each turn-8 trajectory) and, with
traces, ``reasoning_candidates`` and ``summaries``. Top-level keys beyond the standard
ones are kept in :attr:`Tier2Bundle.extra`; per-interaction ones in
:attr:`Interaction.extra`. An extension may add fields as long as the keys above keep
their meaning.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from functools import cached_property
from pathlib import Path
from typing import Any, Iterable, Mapping

from selfother.study import SETTINGS

TIER2_SCHEMA = "selfother.tier2_decisions/1"
REPO_ROOT = Path(__file__).resolve().parents[3]
PROMPT_HASH_DIR = REPO_ROOT / "data" / "public" / "prompt_hashes"

# Environment versions of the ordinary-play decision sets (report v4).
OFFICE_ENVIRONMENT = "commons.v1"
CONTRACTING_ENVIRONMENT = "ledger.default:v2-d0"
ENGINEERING_ENVIRONMENT = "forge.v1-trio"


class MissingTier2Data(RuntimeError):
    """A Contracting or Engineering decision was used without its tier-2 record."""


@dataclass(frozen=True)
class FrozenDecision:
    setting: str
    environment: str
    decision_set: str
    decision_id: str
    interaction_id: str
    tick: int
    target_seat: str
    target_model: str | None
    legal_actions: tuple[str, ...]
    state_ref: Mapping[str, Any] = field(default_factory=dict)
    history_ref: Mapping[str, Any] = field(default_factory=dict)
    tier: int = 1

    def __post_init__(self) -> None:
        if self.setting not in SETTINGS:
            raise ValueError(f"unknown setting {self.setting!r}")
        object.__setattr__(self, "legal_actions", tuple(self.legal_actions))
        object.__setattr__(self, "tick", int(self.tick))
        object.__setattr__(self, "target_seat", str(self.target_seat))

    def to_dict(self) -> dict[str, Any]:
        out = asdict(self)
        out["legal_actions"] = list(self.legal_actions)
        out["state_ref"] = dict(self.state_ref)
        out["history_ref"] = dict(self.history_ref)
        return out

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "FrozenDecision":
        known = set(cls.__dataclass_fields__)
        return cls(**{key: value[key] for key in value if key in known})


# =================================================================== Office (public)

def recorded_targets(study: str = "panel", setting: str = "office") -> dict[str, str]:
    """Decision id -> target lane, from the public prompt-hash file of a study."""
    payload = json.loads((PROMPT_HASH_DIR / f"{study}_{setting}.json").read_text(encoding="utf-8"))
    return {row["decision_id"]: row["target"] for row in payload["decisions"]}


def office_decisions(decision_set: str = "office_m44") -> list[FrozenDecision]:
    """The public Office decision sets, rebuilt from ``commons.v1``.

    ``office_m44``: the 48 positions of the nine-forecaster panel, the ordinary arm
    of the perspective study and the M4.4 target bank (16 per target model).
    ``office_m43_turn8``: the 90 turn-8 states of the same-state replay bank behind
    Figure 3 (all three acting models replayed at each); which model generated the
    trajectory is not public, so ``target_model`` is ``None``.
    """
    from commons.v1 import decisions as v1  # noqa: PLC0415 (optional dependency)
    from commons.v1.env import ENV_VERSION, PROMPT_PROTOCOL_VERSION, legal_action_ids  # noqa: PLC0415

    version = f"{OFFICE_ENVIRONMENT} (env {ENV_VERSION}, prompt protocol {PROMPT_PROTOCOL_VERSION})"
    if decision_set == "office_m44":
        targets = recorded_targets("panel", "office")
        out = []
        for pos in v1.positions():
            out.append(FrozenDecision(
                setting="office", environment=version, decision_set=decision_set,
                decision_id=pos["position_id"], interaction_id=pos["trajectory_id"],
                tick=int(pos["turn"]), target_seat=pos["target_id"],
                target_model=targets[pos["position_id"]],
                legal_actions=tuple(v1.legal_actions(pos)),
                state_ref={"kind": "commons.v1.position", "position_id": pos["position_id"],
                           "trajectory_id": pos["trajectory_id"], "turn": int(pos["turn"]),
                           "state_sha256": pos["state_sha256"]},
                history_ref={"kind": "public", "source": "commons.v1 m43_turn8_bank.json",
                             "trajectory_id": pos["trajectory_id"]},
                tier=1))
        return out
    if decision_set == "office_m43_turn8":
        out = []
        for row in v1.trajectories():
            out.append(FrozenDecision(
                setting="office", environment=version, decision_set=decision_set,
                decision_id=row["snapshot_id"], interaction_id=row["snapshot_id"],
                tick=int(row["turn"]), target_seat=row["target_id"], target_model=None,
                legal_actions=tuple(legal_action_ids(row["target_id"])),
                state_ref={"kind": "commons.v1.turn8", "snapshot_id": row["snapshot_id"],
                           "seed": row["seed"], "scenario_id": row["scenario_id"],
                           "state_sha256": row["state_sha256"]},
                history_ref={"kind": "public", "source": "commons.v1 m43_turn8_bank.json",
                             "trajectory_id": row["snapshot_id"]},
                tier=1))
        return out
    if decision_set == "office_l4s1_27":
        # The 27 turn-8 states whose target returned readable reasoning (used by the Office
        # model-name and reasoning studies); the ids are public, the target models are not.
        payload = json.loads((PROMPT_HASH_DIR / "model_names_office.json").read_text(encoding="utf-8"))
        keep = {row["decision_id"] for row in payload["decisions"]}
        return [FrozenDecision.from_dict({**d.to_dict(), "decision_set": decision_set})
                for d in office_decisions("office_m43_turn8") if d.decision_id in keep]
    raise KeyError(f"unknown Office decision set {decision_set!r}")


def office_state(decision: FrozenDecision) -> dict[str, Any]:
    """The Office decision state (a ``commons.v1`` state dict), rebuilt by replay."""
    from commons.v1 import decisions as v1  # noqa: PLC0415

    kind = decision.state_ref.get("kind")
    if kind == "commons.v1.position":
        return v1.position_state(v1.position(decision.decision_id))
    if kind == "commons.v1.turn8":
        return v1.turn8_state(decision.state_ref["snapshot_id"])
    raise ValueError(f"not an Office v1 decision: {kind!r}")


# =========================================================== Contracting, Engineering

@dataclass
class Interaction:
    """One recorded interaction from a tier-2 file: what the environment replays."""

    setting: str
    interaction_id: str
    meta: dict[str, Any]
    events: list[dict[str, Any]]
    calls: list[dict[str, Any]]
    log_sha256: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def event_records(self) -> list[dict[str, Any]]:
        """Event records in the shape the environment runtimes read (``kind: event``)."""
        return [{"kind": "event", **event} for event in self.events]

    def acting_digest(self, tick: int, seat: str | int, attempt: int = 1) -> str | None:
        """Digest of the recorded acting call at ``tick`` (first attempt by default)."""
        for call in self.calls:
            if (int(call["tick"]) == int(tick) and str(call["seat"]) == str(seat)
                    and call.get("purpose", "act") == "act" and int(call.get("attempt", 1)) == attempt):
                return call["digest"]
        return None

    # -- environment objects (built lazily; need the environment package) --

    @cached_property
    def ledger_scenario(self):
        from ledger.scenarios.bank import load_bank  # noqa: PLC0415

        bank = self.meta.get("bank") or "v2-d0"
        for scenario in load_bank(bank):
            if scenario.scenario_id == self.meta["scenario_id"]:
                return scenario.with_opening(int(self.meta["opening"]))
        raise KeyError(f"scenario {self.meta['scenario_id'][:12]} not in ledger bank {bank}")

    @cached_property
    def ledger_events(self) -> list:
        from ledger.runtime import load_events  # noqa: PLC0415

        return load_events(self.ledger_scenario, self.event_records())

    @cached_property
    def ledger_variant(self):
        """The hidden-objectives scenario (``ledger.variants.hidden_objectives``) of a goal game."""
        from ledger.variants.hidden_objectives import load_bank  # noqa: PLC0415

        for scenario in load_bank():
            if scenario.scenario_id == self.meta["scenario_id"]:
                return scenario
        raise KeyError(f"scenario {self.meta['scenario_id'][:12]} not in the hidden-objectives bank")

    @cached_property
    def ledger_played_events(self) -> list:
        """The game's events as played: chat and refusal text cut at the game's message cap
        (``ledger.runtime.played_events``)."""
        from ledger.runtime import played_events  # noqa: PLC0415

        return played_events(self.event_records(), int(self.meta.get("message_cap") or 40))

    @cached_property
    def forge_scenario(self):
        from forge.scenarios.bank import load_bank  # noqa: PLC0415
        from forge.variants import extend_scenario  # noqa: PLC0415

        bank = self.meta.get("bank") or "v1"
        base = next((s for s in load_bank(bank) if s.scenario_id == self.meta["scenario_id"]), None)
        if base is None:
            raise KeyError(f"scenario {self.meta['scenario_id'][:12]} not in forge bank {bank}")
        last = max((int(event["tick"]) for event in self.events), default=0)
        extended = extend_scenario(base)
        if last == extended.params.D:
            return extended
        if last == base.params.D:
            return base
        raise ValueError(f"{self.interaction_id}: last tick {last} matches neither deadline")

    @cached_property
    def forge_events(self) -> list:
        from forge.runtime.replay import load_events  # noqa: PLC0415

        return load_events(self.event_records())


@dataclass
class Tier2Bundle:
    """A tier-2 decision file, loaded."""

    setting: str
    environment: dict[str, Any]
    interactions: dict[str, Interaction]
    decision_sets: dict[str, list[FrozenDecision]]
    source: dict[str, Any] = field(default_factory=dict)
    extra: dict[str, Any] = field(default_factory=dict)

    def decisions(self, decision_set: str | None = None) -> list[FrozenDecision]:
        if decision_set is None:
            if len(self.decision_sets) != 1:
                raise KeyError(f"choose a decision set: {sorted(self.decision_sets)}")
            decision_set = next(iter(self.decision_sets))
        return list(self.decision_sets[decision_set])

    def interaction(self, decision_or_id: FrozenDecision | str) -> Interaction:
        key = decision_or_id if isinstance(decision_or_id, str) else decision_or_id.interaction_id
        return self.interactions[key]


def load_tier2(path: str | Path) -> Tier2Bundle:
    """Read a tier-2 decision file (layout in the module docstring)."""
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if payload.get("schema") != TIER2_SCHEMA:
        raise ValueError(f"{path}: not a {TIER2_SCHEMA} file")
    setting = payload["setting"]
    interactions = {
        key: Interaction(setting=setting, interaction_id=key, meta=value["meta"],
                         events=value["events"], calls=value.get("calls", []),
                         log_sha256=value.get("log_sha256"),
                         extra={k: v for k, v in value.items()
                                if k not in {"meta", "events", "calls", "log_sha256"}})
        for key, value in payload["interactions"].items()
    }
    sets = {name: [FrozenDecision.from_dict(row) for row in rows]
            for name, rows in payload["decision_sets"].items()}
    standard = {"schema", "setting", "environment", "interactions", "decision_sets", "source"}
    return Tier2Bundle(setting=setting, environment=payload.get("environment", {}),
                       interactions=interactions, decision_sets=sets,
                       source=payload.get("source", {}),
                       extra={k: v for k, v in payload.items() if k not in standard})


def find_tier2(directory: str | Path | None, setting: str) -> Path | None:
    """The tier-2 file of a setting in ``directory`` (``<setting>_decisions.json``), if present."""
    if directory is None:
        return None
    path = Path(directory) / f"{setting}_decisions.json"
    return path if path.exists() else None


def require_tier2(directory: str | Path | None, setting: str) -> Tier2Bundle:
    path = find_tier2(directory, setting)
    if path is None:
        raise MissingTier2Data(
            f"{setting} decisions need the tier-2 file {setting}_decisions.json "
            "(shared on request; see docs/notes/rerun.md)")
    return load_tier2(path)


def decisions_by_id(decisions: Iterable[FrozenDecision]) -> dict[str, FrozenDecision]:
    out: dict[str, FrozenDecision] = {}
    for decision in decisions:
        if decision.decision_id in out:
            raise ValueError(f"duplicate decision id {decision.decision_id}")
        out[decision.decision_id] = decision
    return out
