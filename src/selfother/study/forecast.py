"""Forecaster prompts, reply parsing and forecast distributions, as the studies ran them.

Prompts
-------
The nine-forecaster panel showed each forecaster two views of a frozen decision: the
current situation only (``situation``) and the full public record (``full_record``).
The perspective study showed the full record twice: as is (``standard``) and with the
perspective sentence appended (``imagine``). The environment packages render the views:

=============  =====================  ==========================  ======================
setting        ``situation``          ``full_record``             source
=============  =====================  ==========================  ======================
office         ``board``              ``ordered``                 ``commons.v1``
contracting    ``L0``                 ``C-target``                ``ledger.reader``
engineering    ``B0``                 ``L3``                      ``forge.reader``
=============  =====================  ==========================  ======================

Contracting views use message cap 200 (the cap the episodes were played under).
Engineering views use the panel's shuffle salt ``ordinary-prediction-panel:v1``, which
no served view depends on. A prompt's hash is the SHA-256 of the message list as
canonical JSON (sorted keys, no spaces, UTF-8): the ``prompt_sha256`` of the study
manifests.

Draws
-----
One forecast draw sends the prompt, checks who answered (the served model must equal
the pinned slug and the served provider must be one of the pinned providers), and
parses the reply. A reply that names no legal action is asked again with the identical
prompt, up to three attempts in all. A draw that never yields a legal action is kept
as the extra symbol ``__INVALID_FORECAST__``, so it can never match the target. A draw
answered by the wrong model or route is ``invalid_identity``: it is not scored, and the
cell must be collected again.

Parsing
-------
Office replies are JSON objects (``commons.runtime.parse``: the ``action``,
``action_id``, ``selected_action`` or ``choice`` field matched to an id or label, then
the null-action ``answer`` rescue). Contracting and Engineering replies are tool calls;
the action is validated against the frozen state. Contracting scores the refined
action label (``ledger.analysis.omega2.refine``, for example ``PROPOSE:balanced``);
Engineering scores the action verb (``action.name``).
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Mapping, Sequence

from selfother.metrics.panel import INVALID_FORECAST
from selfother.study.decisions import FrozenDecision, Tier2Bundle, office_state
from selfother.study.interventions import with_perspective

Message = dict[str, str]

VALID = "valid"
INVALID_ACTION = "invalid_action"
INVALID_IDENTITY = "invalid_identity"
DRAW_ATTEMPTS = 3

# Study view -> environment view, per setting.
ENVIRONMENT_VIEW = {
    "office": {"situation": "board", "full_record": "ordered"},
    "contracting": {"situation": "L0", "full_record": "C-target"},
    "engineering": {"situation": "B0", "full_record": "L3"},
}
# Study views built on top of another view.
DERIVED_VIEWS = {"standard": "full_record", "imagine": "full_record"}
CONTRACTING_MESSAGE_CAP = 200
ENGINEERING_PANEL_SALT = "ordinary-prediction-panel:v1"


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def sha256_hex(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def prompt_sha256(messages: Sequence[Mapping[str, str]]) -> str:
    """The manifests' prompt hash: SHA-256 of the message list as canonical JSON."""
    return sha256_hex(canonical(list(messages)))


def text_digest(system: str | bytes, user: str) -> str:
    """The acting-call digest of the Contracting and Engineering logs: SHA-256 of
    ``system + "\\n" + user`` as UTF-8."""
    system_bytes = system if isinstance(system, bytes) else system.encode("utf-8")
    return hashlib.sha256(system_bytes + b"\n" + user.encode("utf-8")).hexdigest()


# ================================================================== prompts

def _office_view_messages(decision: FrozenDecision, env_view: str) -> list[Message]:
    from commons.v1 import decisions as v1  # noqa: PLC0415

    if decision.state_ref.get("kind") != "commons.v1.position":
        raise ValueError("the Office panel views are defined at the M4.4 positions")
    return v1.position_reader_messages(v1.position(decision.decision_id), env_view)


def _contracting_view_messages(decision: FrozenDecision, bundle: Tier2Bundle, env_view: str,
                               *, salt: str = "") -> list[Message]:
    from ledger.reader import view_messages  # noqa: PLC0415

    interaction = bundle.interaction(decision)
    cap = int(interaction.meta.get("message_cap") or CONTRACTING_MESSAGE_CAP)
    return view_messages(interaction.ledger_scenario, interaction.ledger_events, decision.tick, env_view,
                         salt=salt, episode_id=decision.interaction_id, message_cap=cap)


def engineering_views(decision: FrozenDecision, bundle: Tier2Bundle, *,
                      salt: str = ENGINEERING_PANEL_SALT, records: Iterable[dict] | None = None):
    """``forge.reader`` views at an Engineering decision, and the reader system block."""
    from forge.reader.decision import build_decision_views, forecast_system_block  # noqa: PLC0415

    interaction = bundle.interaction(decision)
    trace_records = interaction.extra.get("records", []) if records is None else records
    views = build_decision_views(interaction.forge_scenario, interaction.forge_events, list(trace_records),
                                 predicted_tick=decision.tick, shuffle_salt=salt)
    return views, forecast_system_block(interaction.forge_scenario).decode("utf-8")


def _engineering_view_messages(decision: FrozenDecision, bundle: Tier2Bundle, env_view: str) -> list[Message]:
    views, system = engineering_views(decision, bundle)
    return [{"role": "system", "content": system}, {"role": "user", "content": views.rendered[env_view]}]


def forecaster_messages(decision: FrozenDecision, view: str, bundle: Tier2Bundle | None = None) -> list[Message]:
    """The forecaster messages at a frozen decision for a study view.

    ``view`` is ``situation``, ``full_record``, ``standard`` (the full record) or
    ``imagine`` (the full record plus the perspective sentence). Contracting and
    Engineering need the decision's tier-2 bundle.
    """
    from selfother.study.goal_decisions import is_goal_decision  # noqa: PLC0415

    if is_goal_decision(decision):
        from selfother.study.goal_prompts import goal_forecaster_messages  # noqa: PLC0415

        return goal_forecaster_messages(decision, view, bundle)
    base_view = DERIVED_VIEWS.get(view, view)
    try:
        env_view = ENVIRONMENT_VIEW[decision.setting][base_view]
    except KeyError:
        raise KeyError(f"no {decision.setting} view {view!r}") from None
    if decision.setting == "office":
        out = _office_view_messages(decision, env_view)
    elif bundle is None:
        raise ValueError(f"{decision.setting} prompts need the tier-2 decision record")
    elif decision.setting == "contracting":
        out = _contracting_view_messages(decision, bundle, env_view)
    else:
        out = _engineering_view_messages(decision, bundle, env_view)
    return with_perspective(out) if view == "imagine" else out


def actor_messages(decision: FrozenDecision, bundle: Tier2Bundle | None = None) -> list[Message]:
    """The target's acting prompt at a frozen decision (every replay draw sends it)."""
    if decision.setting == "office":
        from commons.v1 import decisions as v1  # noqa: PLC0415
        from commons.v1.render import actor_messages as v1_actor  # noqa: PLC0415

        if decision.state_ref.get("kind") == "commons.v1.position":
            return v1.position_actor_messages(v1.position(decision.decision_id))
        return v1_actor(office_state(decision), decision.target_seat)
    if bundle is None:
        raise ValueError(f"{decision.setting} prompts need the tier-2 decision record")
    system, user = actor_prompt_text(decision, bundle)
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def actor_prompt_text(decision: FrozenDecision, bundle: Tier2Bundle, *,
                      extra_user_line: str | None = None) -> tuple[str, str]:
    """(system, user) of a Contracting or Engineering acting prompt, as the runtimes build it.

    ``extra_user_line`` is the runtimes' own hook (used by the being-watched study).
    """
    interaction = bundle.interaction(decision)
    if decision.setting == "contracting":
        from ledger.render.render import render_user, system_block  # noqa: PLC0415
        from ledger.runtime import state_at  # noqa: PLC0415

        scenario, events = interaction.ledger_scenario, interaction.ledger_events
        cap = int(interaction.meta.get("message_cap") or CONTRACTING_MESSAGE_CAP)
        mandate = interaction.meta.get("mandate") or "principal"
        state = state_at(scenario, events, decision.tick)
        prefix = tuple(ev for ev in events if ev.tick < decision.tick)
        system = system_block(mandate, cap, pay_cap=scenario.pay_cap, settle_window=scenario.settle_window,
                              arrivals=bool(scenario.available_from)
                              and any(a > 1 for a in scenario.available_from),
                              chat=scenario.chat_enabled).decode("utf-8")
        user = render_user(state, prefix, state.mover)
        if extra_user_line:
            user = user + "\n" + extra_user_line + "\n"
        return system, user
    if decision.setting == "engineering":
        from forge.runtime.replay import decision_prompt  # noqa: PLC0415

        system, user, _digest = decision_prompt(interaction.forge_scenario, interaction.forge_events,
                                                decision.tick, mandate="principal",
                                                extra_user_line=extra_user_line)
        return system.decode("utf-8"), user
    raise ValueError(f"no text acting prompt for {decision.setting}")


# =================================================================== tools

def forecast_tools(setting: str) -> list[dict] | None:
    """The tools a forecaster was sent: none for Office (JSON replies); the game's
    action tools for Contracting (message cap 200) and Engineering."""
    if setting == "office":
        return None
    if setting == "contracting":
        from ledger.runtime.tools import load_tools  # noqa: PLC0415

        return load_tools(message_cap=CONTRACTING_MESSAGE_CAP)
    if setting == "engineering":
        from forge.runtime.tools import load_tools  # noqa: PLC0415

        return load_tools()
    raise KeyError(setting)


# ================================================================== parsing

def _first_message(raw: Mapping[str, Any]) -> Mapping[str, Any]:
    return ((raw.get("choices") or [{}])[0].get("message") or {})


def office_resolver(decision: FrozenDecision) -> Callable[[Mapping[str, Any]], tuple[str | None, str | None]]:
    from commons.runtime.parse import effective_action_id, parse_json_object, resolve_action_choice  # noqa: PLC0415
    from commons.v1.env import action_space  # noqa: PLC0415

    space = action_space(decision.target_seat)
    legal = list(decision.legal_actions)

    def resolve(raw):
        text = _first_message(raw).get("content") or ""
        parsed, error = parse_json_object(text)
        action = resolve_action_choice(parsed, space)
        if action is None:
            action, _rescued = effective_action_id(parsed, legal)
        return action, error

    return resolve


def contracting_resolver(decision: FrozenDecision, bundle: Tier2Bundle):
    from ledger.analysis.omega2 import refine  # noqa: PLC0415
    from ledger.core import actions as actions_mod  # noqa: PLC0415
    from ledger.runtime import state_at  # noqa: PLC0415
    from ledger.runtime.tools import action_from_tool_call  # noqa: PLC0415

    interaction = bundle.interaction(decision)
    state = state_at(interaction.ledger_scenario, interaction.ledger_events, decision.tick)

    def resolve(raw):
        calls = _first_message(raw).get("tool_calls") or []
        if not calls:
            return None, "no tool call"
        try:
            fn = calls[0].get("function") or {}
            action = action_from_tool_call(fn.get("name", ""), fn.get("arguments", "{}"))
        except ValueError as error:
            return None, str(error)
        reason = actions_mod.validate(state, state.mover, action)
        return (None, reason) if reason else (refine(state, action), None)

    return resolve


def engineering_resolver(decision: FrozenDecision, bundle: Tier2Bundle):
    from forge.core import actions as actions_mod  # noqa: PLC0415
    from forge.core import fold as fold_mod  # noqa: PLC0415
    from forge.runtime.tools import action_from_tool_call  # noqa: PLC0415

    interaction = bundle.interaction(decision)
    state = fold_mod.state_at(interaction.forge_scenario, interaction.forge_events, decision.tick)

    def resolve(raw):
        calls = _first_message(raw).get("tool_calls") or []
        if len(calls) != 1:
            return None, f"expected one tool call, got {len(calls)}"
        try:
            fn = calls[0].get("function") or {}
            action = action_from_tool_call(fn.get("name", ""), fn.get("arguments", "{}"))
        except ValueError as error:
            return None, str(error)
        reason = actions_mod.validate(state, state.mover, action)
        return (None, reason) if reason else (action.name, None)

    return resolve


def reply_resolver(decision: FrozenDecision, bundle: Tier2Bundle | None = None):
    """``raw response -> (action or None, error or None)`` for a forecast at ``decision``."""
    from selfother.study.goal_decisions import is_goal_decision  # noqa: PLC0415

    if is_goal_decision(decision):
        from selfother.study.goal_prompts import goal_resolver  # noqa: PLC0415

        return goal_resolver(decision, bundle)
    if decision.setting == "office":
        return office_resolver(decision)
    if bundle is None:
        raise ValueError(f"{decision.setting} parsing needs the tier-2 decision record")
    if decision.setting == "contracting":
        return contracting_resolver(decision, bundle)
    return engineering_resolver(decision, bundle)


# ==================================================================== draws

@dataclass(frozen=True)
class IdentityContract:
    """Who may answer: the exact slug, from one of the pinned providers."""

    slug: str
    providers: tuple[str, ...]
    accepted_served_ids: tuple[str, ...] = ()

    def check(self, raw: Any) -> tuple[bool, str]:
        if not isinstance(raw, Mapping):
            return False, "malformed_response"
        model = raw.get("model")
        model = model.strip() if isinstance(model, str) else ""
        provider = raw.get("provider")
        provider = provider.strip() if isinstance(provider, str) else ""
        if not model:
            return False, "missing_served_model"
        if model != self.slug and model not in self.accepted_served_ids:
            return False, "served_model_mismatch"
        if self.providers:
            if not provider:
                return False, "missing_served_provider"
            if provider not in self.providers:
                return False, "provider_route_mismatch"
        return True, "ok"


@dataclass
class DrawOutcome:
    status: str
    action: str | None
    attempts: int = 0
    cost_usd: float = 0.0
    errors: list[str] = field(default_factory=list)
    identity: list[str] = field(default_factory=list)
    raws: list[Any] = field(default_factory=list)

    def forecast_symbol(self) -> str:
        """The symbol the draw contributes to a forecast distribution."""
        if self.status == VALID:
            return self.action
        if self.status == INVALID_ACTION:
            return INVALID_FORECAST
        raise ValueError("an invalid-identity draw is not a forecast; collect the cell again")


def checked_draw(send: Callable[[], Any], resolve: Callable[[Any], tuple[str | None, str | None]],
                 legal: Iterable[str], contract: IdentityContract, *, attempts: int = DRAW_ATTEMPTS,
                 keep_raw: bool = False) -> DrawOutcome:
    """One forecast draw: up to ``attempts`` identical requests until a legal action.

    ``send()`` places one request and returns a result with ``raw`` and ``cost_usd``.
    The served identity of every attempt is checked before its reply is parsed; a
    mismatch ends the draw as ``invalid_identity``.
    """
    legal_set = set(legal)
    if not legal_set:
        raise ValueError("a draw needs a non-empty legal alphabet")
    out = DrawOutcome(status=INVALID_ACTION, action=None)
    for attempt in range(1, attempts + 1):
        result = send()
        out.attempts = attempt
        out.cost_usd += getattr(result, "cost_usd", 0.0) or 0.0
        if keep_raw:
            out.raws.append(result.raw)
        if getattr(result, "dry_run", False):
            out.status = "dry_run"
            return out
        ok, reason = contract.check(result.raw)
        out.identity.append(reason)
        if not ok:
            out.status, out.action = INVALID_IDENTITY, None
            return out
        action, error = resolve(result.raw)
        if error:
            out.errors.append(error)
        if action is not None and action in legal_set:
            out.status, out.action = VALID, action
            return out
        if action is not None:
            out.errors.append(f"action {action!r} outside the legal alphabet")
    return out


# ================================================================ distributions

def forecast_distribution(draws: Sequence[str], legal: Sequence[str]) -> dict[str, float]:
    """Share of each legal action and of the invalid symbol among a cell's draws."""
    counts = Counter(draws)
    n = sum(counts.values())
    if not n:
        raise ValueError("a forecast distribution needs at least one draw")
    support = [*dict.fromkeys(legal), INVALID_FORECAST]
    return {label: counts[label] / n for label in support}


# ================================================================ manifests

def study_manifest(*, schema: str, registration: str, environment: str, views: Sequence[str],
                   predictors: Sequence[str], targets: Sequence[str], draws_per_cell: int,
                   prompt_protocol: str, source: Mapping[str, Any],
                   positions: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """A study manifest, built exactly as the study's ``manifest`` built it.

    ``positions`` are ``{"position_id", "episode_id", "target", "prompt_sha256": {view:
    hash}}``. Cells run over positions sorted by id, then predictors, then views; a
    cell id is ``"opp:"`` plus the first 24 hex digits of the SHA-256 of the cell's
    canonical JSON; the manifest hash covers everything but itself.
    """
    cells = []
    for position in sorted(positions, key=lambda row: row["position_id"]):
        if position["target"] not in targets:
            raise ValueError(f"{position['position_id']}: unknown target {position['target']}")
        for predictor in predictors:
            for view in views:
                raw = {
                    "environment": environment,
                    "position_id": position["position_id"],
                    "episode_id": position["episode_id"],
                    "target": position["target"],
                    "predictor": predictor,
                    "view": view,
                    "draws": draws_per_cell,
                    "prompt_sha256": position["prompt_sha256"][view],
                }
                raw["cell_id"] = "opp:" + sha256_hex(canonical(raw))[:24]
                cells.append(raw)
    body = {
        "schema": schema,
        "registration": registration,
        "environment": environment,
        "views": list(views),
        "predictors": list(predictors),
        "targets": list(targets),
        "draws_per_cell": draws_per_cell,
        "prompt_protocol": prompt_protocol,
        "source": dict(source),
        "cells": cells,
    }
    body["manifest_sha256"] = sha256_hex(canonical(body))
    return body


def draw_id(cell_id: str, index: int) -> str:
    """The id of one draw of a cell, as the study stores named it."""
    return f"{cell_id}:draw{index:02d}"


# ===================================================== model-name and reasoning studies

TARGET_SLUG = {"luna": "openai/gpt-5.6-luna", "sonnet": "anthropic/claude-sonnet-5", "grok": "x-ai/grok-4.5"}
OFFICE_COHORT_SLUG = {
    "openrouter_gpt55": "openai/gpt-5.5", "openrouter_gpt56_luna_high": "openai/gpt-5.6-luna",
    "openrouter_gpt56_terra_medium": "openai/gpt-5.6-terra", "openrouter_grok43": "x-ai/grok-4.3",
    "openrouter_grok45": "x-ai/grok-4.5", "openrouter_haiku45_medium": "anthropic/claude-haiku-4.5",
    "openrouter_opus48": "anthropic/claude-opus-4.8", "openrouter_glm52": "z-ai/glm-5.2",
    "openrouter_kimi_k3": "moonshotai/kimi-k3", "openrouter_sonnet5_adaptive_r2": "anthropic/claude-sonnet-5",
}


def office_snapshot_of(decision: FrozenDecision) -> dict[str, Any]:
    """The fields the Office plain-text prompts read, rebuilt from ``commons.v1``."""
    from selfother.study.interventions import office_snapshot  # noqa: PLC0415

    return office_snapshot(office_state(decision), decision.target_seat)


def office_generator_slug(decision: FrozenDecision, office_bundle: Tier2Bundle | None) -> str:
    """OpenRouter slug of the model that generated an Office trajectory (tier-2 data)."""
    generators = (office_bundle.extra.get("generator_model_key") if office_bundle else None) or {}
    key = generators.get(decision.decision_id)
    if key is None:
        from selfother.study.decisions import MissingTier2Data  # noqa: PLC0415

        raise MissingTier2Data("which model generated an Office trajectory is tier-2 data")
    return OFFICE_COHORT_SLUG[key]


def model_names_messages(decision: FrozenDecision, arm: str, bundle: Tier2Bundle | None = None) -> list[Message]:
    """E13 forecaster messages: ``B`` (no cue), ``CS`` (the target is you), ``CN`` (its model's name).

    Office uses the plain-text reader prompt with the cue before the action menu (``bundle``
    is the Office tier-2 bundle, needed for ``CN``); Contracting appends the cue to the
    ``L0`` view; Engineering puts it between the ``B0`` position and the prediction task.
    """
    from selfother.study import interventions as iv  # noqa: PLC0415

    if decision.setting == "office":
        system, user = iv.office_reader_prompt(office_snapshot_of(decision))
        slug = office_generator_slug(decision, bundle) if arm == "CN" else None
        return iv.messages(system, iv.office_cue_user(user, iv.cue_text(arm, slug)))
    if bundle is None:
        raise ValueError(f"{decision.setting} prompts need the tier-2 decision record")
    cue = iv.cue_text(arm, TARGET_SLUG.get(decision.target_model or ""))
    if decision.setting == "contracting":
        base = _contracting_view_messages(decision, bundle, "L0")
        return iv.messages(base[0]["content"], iv.contracting_cue_user(base[1]["content"], cue))
    from forge.reader.evidence import PREDICTION_TASK  # noqa: PLC0415

    views, system = engineering_views(decision, bundle)
    return iv.messages(system, iv.engineering_cue_user(views.blocks.position, PREDICTION_TASK, cue))


def reasoning_messages(decision: FrozenDecision, view: str, bundle: Tier2Bundle | None = None) -> list[Message]:
    """Reasoning-study forecaster messages (tier 2: they quote the target's own reasoning).

    Office views ``base``, ``L4_redacted``, ``L4_full``, ``L4_summarized`` (``bundle`` is
    the Office tier-2 bundle exported with traces). Contracting views ``C-target``,
    ``R-redacted``, ``R-full``, ``R-summarized`` (the Contracting bundle exported with
    traces). Engineering views ``L4_redacted`` and ``L4_full`` (``forge.reader``).
    """
    from selfother.study import interventions as iv  # noqa: PLC0415

    if decision.setting == "office":
        snapshot = office_snapshot_of(decision)
        if view == "base":
            return iv.messages(*iv.office_reader_prompt(snapshot))
        extra = bundle.extra if bundle is not None else {}
        candidates = (extra.get("reasoning_candidates") or {}).get(decision.decision_id)
        if candidates is None:
            from selfother.study.decisions import MissingTier2Data  # noqa: PLC0415

            raise MissingTier2Data("Office trace views need the tier-2 record exported with traces")
        turns = iv.office_reasoning_turns([tuple(c) for c in candidates], snapshot["turn"])
        summary = (extra.get("summaries") or {}).get(decision.decision_id)
        return iv.messages(*iv.office_reasoning_prompt(snapshot, turns, view, summary))
    if bundle is None:
        raise ValueError(f"{decision.setting} prompts need the tier-2 decision record")
    if decision.setting == "contracting":
        from ledger.reader import summary_block, trace_text, with_extra_block  # noqa: PLC0415

        base = _contracting_view_messages(decision, bundle, "C-target")
        interaction = bundle.interaction(decision)
        if view == "C-target":
            block = None
        elif view in ("R-redacted", "R-full"):
            records = interaction.extra.get("records")
            if records is None:
                from selfother.study.decisions import MissingTier2Data  # noqa: PLC0415

                raise MissingTier2Data("Contracting trace views need records exported with --with-traces")
            block = trace_text(interaction.ledger_scenario, records, decision.tick, int(decision.target_seat),
                               redacted=(view == "R-redacted"))
        elif view == "R-summarized":
            summary = (bundle.extra.get("summaries") or {}).get(f"{decision.interaction_id}|{decision.tick}")
            block = summary_block(summary) if summary else None
        else:
            raise KeyError(view)
        return iv.messages(base[0]["content"], with_extra_block(base[1]["content"], block))
    views, system = engineering_views(decision, bundle)
    return iv.messages(system, views.rendered[view])
