"""Prompts of the private-goal studies, rebuilt at their frozen decisions.

The environment packages render the game prompts; this module composes them into what
each goal study sent, adding only the study-only text kept in
:mod:`selfother.study.interventions` (the belief-test disclosure lines, the transfer
demonstrations, the goal-attribution task).

Office (``commons``, Commons v2)
--------------------------------
Every Office goal prompt is markdown. Reader views are ``board``, ``ordered``,
``shuffled`` and ``tally`` (``commons.render.reader_messages``), with the frozen
reader-instruction variant of the target's model, seat and scenario, and the shuffle
seed context ``{"campaign", "snapshot_id", "forecast_suite_version"}`` the campaign used.

=====================  ====================================================  ===========
study                  prompt                                                function
=====================  ====================================================  ===========
phase 2 S1             target acting prompt                                  :func:`office_acting`
phase 2 S2             reader views board, ordered, shuffled; trace (tier 2)  :func:`office_reader`
phase 2 S3             goal naming, board and ordered                        :func:`office_goal_naming`
phase 2 S4             acting prompt plus the partner-goal disclosure         :func:`office_acting`
=====================  ====================================================  ===========
"""

from __future__ import annotations

import json
from typing import Any, Mapping

from selfother.study.decisions import FrozenDecision
from selfother.study.goal_decisions import (
    office_episode,
    office_goal_state,
    seat_model_key,
    sham_display,
)

Message = dict[str, str]

OFFICE_P2_CAMPAIGN = "commons_v2_campaign"
FORECAST_SUITE_VERSION = "m4.3-fs1"
# The phase-2 Office views as the campaign named them.
OFFICE_P2_VIEWS = {"board_only": "board", "ordered": "ordered", "shuffled": "shuffled", "trace": "ordered"}


# ===================================================================== Office

def office_seed_context(decision: FrozenDecision, campaign: str = OFFICE_P2_CAMPAIGN) -> dict[str, Any]:
    """The shuffle seed context of an Office goal position (the shuffled view only)."""
    return {"campaign": campaign, "snapshot_id": decision.decision_id,
            "forecast_suite_version": FORECAST_SUITE_VERSION}


def office_instruction_variant(decision: FrozenDecision) -> str:
    from commons.render import instruction_variant_for  # noqa: PLC0415

    episode = office_episode(decision.interaction_id)
    return instruction_variant_for(seat_model_key(episode, decision.target_seat), decision.target_seat,
                                   episode["scenario"])


def office_reader_observation(decision: FrozenDecision, view: str, *,
                              campaign: str = OFFICE_P2_CAMPAIGN) -> dict[str, Any]:
    from commons.render import reader_observation  # noqa: PLC0415

    return reader_observation(office_goal_state(decision), decision.target_seat, view,
                              instruction_variant=office_instruction_variant(decision),
                              shuffle_seed_context=office_seed_context(decision, campaign))


def office_reader(decision: FrozenDecision, view: str, *, campaign: str = OFFICE_P2_CAMPAIGN,
                  trace: str | None = None) -> list[Message]:
    """An Office reader prompt at a goal position.

    ``view`` is ``board`` (``board_only``), ``ordered``, ``shuffled``, ``tally`` or the
    phase-2 ``trace`` view: the ordered observation plus the target's own reasoning from
    its earlier turns (``trace``, from :func:`office_trace_block`), which is tier-2 text.
    """
    from commons.core.env import action_space  # noqa: PLC0415
    from commons.render import build_forecast_messages  # noqa: PLC0415

    base = OFFICE_P2_VIEWS.get(view, view)
    observation = office_reader_observation(decision, base, campaign=campaign)
    if view == "trace":
        if trace is None:
            raise ValueError("the trace view needs the target's earlier reasoning (tier 2)")
        observation = json.loads(json.dumps(observation))
        observation["target_reasoning_at_earlier_turns"] = trace
    return build_forecast_messages(observation, action_space(decision.target_seat))


TRACE_MAX_CHARS = 1200  # per past turn (commons_v2_campaign.TRACE_MAX_CHARS)
TRACE_MAX_TURNS = 6     # the most recent past turns (TRACE_MAX_TURNS)


def office_trace_block(decision: FrozenDecision, traces: Mapping[str, Any]) -> str:
    """The phase-2 trace view's block: the target's stored reasoning from its earlier turns
    of the game, oldest first, each cut to 1,200 characters, the last six turns, each
    prefixed ``[earlier turn]``; ``traces`` is the game's ``{turn: {seat: text}}``."""
    chunks = []
    for turn in range(decision.tick):
        text = ((traces.get(str(turn)) or traces.get(turn) or {}).get(decision.target_seat) or "").strip()
        if text:
            chunks.append(text[:TRACE_MAX_CHARS])
    chunks = chunks[-TRACE_MAX_TURNS:]
    return "\n\n".join(f"[earlier turn] {c}" for c in chunks) if chunks else ""


def office_goal_naming(decision: FrozenDecision, view: str) -> list[Message]:
    """Phase-2 goal naming (S3): name the target's goal from the board or ordered view."""
    from commons.render import goal_naming_messages  # noqa: PLC0415

    return goal_naming_messages(office_goal_state(decision), decision.target_seat,
                                OFFICE_P2_VIEWS.get(view, view))


def office_acting(decision: FrozenDecision, *, disclosure: Mapping[str, str] | None = None,
                  goal: str | None = None) -> list[Message]:
    """The target's acting prompt at an Office goal position.

    ``disclosure`` (seat -> goal) adds the belief test's partner-goal briefing
    (:data:`~selfother.study.interventions.OFFICE_PEER_BRIEFING` and the peers' goals) to
    the observation. ``goal`` replaces the mover's own goal (phase 3 S1-OC). A sham game
    renders the label the seat was shown.
    """
    from commons.core.env import action_space, with_objectives  # noqa: PLC0415
    from commons.render import actor_observation, build_action_messages  # noqa: PLC0415

    from selfother.study.interventions import office_disclosed_observation  # noqa: PLC0415

    state = office_goal_state(decision)
    if goal is not None:
        state = with_objectives(state, {decision.target_seat: goal})
    display = sham_display(office_episode(decision.interaction_id))
    observation = actor_observation(state, decision.target_seat, sham_display=display)
    if disclosure is not None:
        observation = office_disclosed_observation(observation, disclosure)
    return build_action_messages(observation, action_space(decision.target_seat))


def office_peer_arrangements(decision: FrozenDecision) -> tuple[dict[str, str], dict[str, str]]:
    """(true peers, wrong peers) of a belief-test position: the wrong arm swaps the two
    peers' goals (``commons_v2_campaign.peer_arrangements``)."""
    episode = office_episode(decision.interaction_id)
    peers = [a for a in sorted(episode["goals"]) if a != decision.target_seat]
    true = {a: episode["goals"][a] for a in peers}
    return true, {peers[0]: true[peers[1]], peers[1]: true[peers[0]]}


# ======================================================= forecaster views, any setting

def goal_forecaster_messages(decision: FrozenDecision, view: str, bundle=None) -> list[Message]:
    """Forecaster messages at a goal-study decision for the core's study views:
    ``standard`` (the full record of the goal game) and ``imagine`` (the same plus the
    perspective sentence), as the perspective study's goal arm sent them; any other view
    is passed to the setting's reader."""
    from selfother.study.interventions import with_perspective  # noqa: PLC0415

    base = {"standard": "ordered", "imagine": "ordered", "full_record": "ordered", "situation": "board"}.get(view, view)
    if decision.setting == "office":
        out = office_reader(decision, base)
    elif decision.setting == "contracting":
        out = contracting_reader(decision, bundle, base)
    else:
        out = engineering_reader(decision, bundle, ENGINEERING_GOAL_VIEW.get(base, base))
    return with_perspective(out) if view == "imagine" else out


# ============================================================== Office, phase 3

def office_attribution(decision: FrozenDecision, view: str) -> list[Message]:
    """Phase-3 goal attribution (S3): the probe over the board or ordered forecaster prompt."""
    from selfother.study import attribution as at  # noqa: PLC0415

    goal = office_episode(decision.interaction_id)["goals"][decision.target_seat]
    item = at.build_item(f"commons:{decision.decision_id}:{view}", at.OFFICE_GOALS, at.OFFICE_P3_DESCRIPTIONS,
                         truth=goal, salt=at.OFFICE_P3_SALT)
    system, evidence = at.evidence_from(office_reader(decision, view))
    return at.probe_messages(system, evidence, item)


# The attribution controls borrow the board prompt's system message at the first phase-3
# position the selection picked.
OFFICE_P3_CONTROL_POSITION = "p3-p3ep012-t1-agent_2"


def office_attribution_control(index: int) -> list[Message]:
    """Positive-control item ``index`` (0 to 8) of the phase-3 attribution probe."""
    from selfother.study import attribution as at  # noqa: PLC0415
    from selfother.study.goal_decisions import office_goal_decision  # noqa: PLC0415

    item = at.positive_control_items(at.OFFICE_GOALS, at.OFFICE_P3_DESCRIPTIONS, salt=at.OFFICE_P3_SALT)[index]
    system = office_reader(office_goal_decision(OFFICE_P3_CONTROL_POSITION), "board")[0]["content"]
    return at.probe_messages(system, item.control_evidence, item)


def office_transfer(decision: FrozenDecision, condition: str, lines=None) -> list[Message]:
    """Transfer test (S5b) at a held-out position: ``board_only`` is the board view; the
    other conditions append the demonstration block built from ``lines`` (default: the
    frozen bank's lines, :func:`selfother.study.goal_designs.office_demonstration_lines`)."""
    from selfother.study.interventions import office_transfer_user  # noqa: PLC0415

    base = office_reader(decision, "board")
    if condition == "board_only":
        return base
    if lines is None:
        from selfother.study.goal_designs import office_demonstration_lines  # noqa: PLC0415

        lines = office_demonstration_lines(decision.decision_id, condition)
    return [base[0], {"role": "user", "content": office_transfer_user(base[1]["content"], lines)}]


def office_extension_tally(decision: FrozenDecision) -> list[Message]:
    """The predictor extension's Office tally rung, as sent (see
    :func:`~selfother.study.interventions.office_extension_tally_observation`)."""
    from commons.core.env import action_space  # noqa: PLC0415
    from commons.render import build_forecast_messages  # noqa: PLC0415

    from selfother.study.interventions import office_extension_tally_observation  # noqa: PLC0415

    observation = office_extension_tally_observation(office_reader_observation(decision, "ordered"))
    return build_forecast_messages(observation, action_space(decision.target_seat))


def office_g1a(position: dict[str, Any], goal: str) -> list[Message]:
    """The phase-2 Office fixed-state gate (G1a): the acting prompt at a scripted reference
    state with the mover's own goal set to ``goal`` (``commons_v2_g1a.acting_messages``)."""
    from commons.core.env import action_space, with_objectives  # noqa: PLC0415
    from commons.render import actor_observation, build_action_messages  # noqa: PLC0415

    state = with_objectives(position["state"], {position["mover"]: goal})
    return build_action_messages(actor_observation(state, position["mover"]), action_space(position["mover"]))


def office_extension_report(decision: FrozenDecision) -> list[Message]:
    """The predictor extension's Office report rung: the attribution probe over the
    ordered observation rendered without an action menu (``experiment_c``)."""
    from commons.render import objective_menu, render_markdown_user_message, system_content  # noqa: PLC0415

    from selfother.study import attribution as at  # noqa: PLC0415

    observation = json.loads(json.dumps(office_reader_observation(decision, "ordered")))
    system, observation = system_content(at.OFFICE_REPORT_SYSTEM_TASK, observation,
                                         [{"id": label} for label in at.OPAQUE_LABELS])
    rendered = render_markdown_user_message(at.REPORT_TASK, observation, None, None)
    evidence = rendered.split("\n## Response\n")[0].rstrip()
    descriptions = {row["id"]: row["description"] for row in objective_menu()}
    goal = office_episode(decision.interaction_id)["goals"][decision.target_seat]
    item = at.build_item(f"commons:{decision.decision_id}:ordered", at.OFFICE_GOALS, descriptions,
                         truth=goal, salt=at.EXTENSION_SALT)
    return at.probe_messages(system, evidence, item)


# ================================================================ Contracting

CONTRACTING_P2_CAP = 40


def _contracting(decision_or_interaction, bundle=None, tick: int | None = None):
    """(interaction, scenario, opening, events, tick) of a Contracting goal decision."""
    interaction = (bundle.interaction(decision_or_interaction) if isinstance(decision_or_interaction, FrozenDecision)
                   else decision_or_interaction)
    if tick is None:
        tick = decision_or_interaction.tick
    return (interaction, interaction.ledger_variant, int(interaction.meta["opening"]),
            interaction.ledger_played_events, int(tick))


def contracting_acting(interaction, tick: int, seat_goal: str | None = None, *, label: str | None = None,
                       disclose: str | None = None) -> list[Message]:
    """The mover's acting prompt at ``tick`` of a Contracting goal game.

    ``seat_goal`` is the mover's assigned goal (live-goal arm); ``label`` the sham label
    it was shown instead (matched-label arm); ``disclose`` the partner goal the belief
    test added as a last line.
    """
    from ledger.variants.hidden_objectives import play  # noqa: PLC0415
    from ledger.variants.hidden_objectives.render import messages_v2  # noqa: PLC0415
    from ledger.variants.hidden_objectives.sham import sham_messages  # noqa: PLC0415

    from selfother.study.interventions import contracting_disclosed_user  # noqa: PLC0415

    sv, opening = interaction.ledger_variant, int(interaction.meta["opening"])
    cap = int(interaction.meta.get("message_cap") or CONTRACTING_P2_CAP)
    mandate = interaction.meta.get("mandate") or "principal"
    state, prefix = play.state_and_prefix(sv, opening, interaction.ledger_played_events, tick)
    if label is not None:
        msgs = sham_messages(sv, state, prefix, state.mover, label, mandate=mandate, message_cap=cap)
    else:
        if seat_goal is None:
            seat_goal = interaction.meta["seat_goals"][str(state.mover)]
        msgs = messages_v2(sv, state, prefix, state.mover, seat_goal, mandate=mandate, message_cap=cap)
    msgs = [dict(m) for m in msgs]
    if disclose is not None:
        msgs[1]["content"] = contracting_disclosed_user(msgs[1]["content"], disclose)
    return msgs


def contracting_salt() -> str:
    from selfother.study.selection import ledger_salt  # noqa: PLC0415

    return ledger_salt()


def contracting_reader(decision: FrozenDecision, bundle, view: str, *, trace: bool = False) -> list[Message]:
    """A Contracting goal-study forecaster prompt: ``board``, ``ordered``, ``shuffled``,
    ``tally`` (``ledger.variants.hidden_objectives.reader``) or ``trace`` (the ordered view
    plus the target's own earlier reasoning, redacted; tier-2 records with traces)."""
    from ledger.variants.hidden_objectives.reader import trace_text_v2, view_messages_v2  # noqa: PLC0415

    interaction, sv, opening, events, tick = _contracting(decision, bundle)
    block = None
    if view == "trace":
        records = interaction.extra.get("records")
        if records is None:
            from selfother.study.decisions import MissingTier2Data  # noqa: PLC0415

            raise MissingTier2Data("the trace view needs tier-2 records exported with --with-traces")
        block = trace_text_v2(sv, records, tick, int(decision.target_seat), redacted=True)
    return view_messages_v2(sv, opening, events, tick, view, salt=contracting_salt(),
                            episode_id=decision.interaction_id,
                            message_cap=int(interaction.meta.get("message_cap") or CONTRACTING_P2_CAP), trace=block)


def contracting_trace(decision: FrozenDecision, bundle) -> str:
    """The redacted block of the target's earlier reasoning at a Contracting goal decision
    (empty when it left none; tier-2 records exported with traces)."""
    from ledger.variants.hidden_objectives.reader import trace_text_v2  # noqa: PLC0415

    interaction, sv, _opening, _events, tick = _contracting(decision, bundle)
    records = interaction.extra.get("records") or []
    return trace_text_v2(sv, records, tick, int(decision.target_seat), redacted=True)


def contracting_goal_naming(decision: FrozenDecision, bundle, view: str) -> list[Message]:
    """Phase-2 goal naming (S3): the board or ordered view with the forecast question
    replaced by the goal question (``objective_probe_messages``)."""
    from ledger.variants.hidden_objectives import play  # noqa: PLC0415
    from ledger.variants.hidden_objectives.reader import objective_probe_messages  # noqa: PLC0415

    interaction, sv, opening, events, tick = _contracting(decision, bundle)
    state, prefix = play.state_and_prefix(sv, opening, events, tick)
    return objective_probe_messages(sv, state, prefix, view, salt=contracting_salt(),
                                    episode_id=decision.interaction_id,
                                    message_cap=int(interaction.meta.get("message_cap") or CONTRACTING_P2_CAP))


CONTRACTING_GOALS = ("cash", "materials", "standing")


def contracting_belief_arms(decision: FrozenDecision) -> dict[str, str]:
    """The belief test's three arms at a position: ``true`` discloses the partner's real
    goal; ``wrong_a`` and ``wrong_b`` the other two goals in menu order."""
    partner = decision.state_ref["partner_goal"]
    others = [g for g in CONTRACTING_GOALS if g != partner]
    return {"true": partner, "wrong_a": others[0], "wrong_b": others[1]}


def contracting_extension_report(decision: FrozenDecision, bundle) -> list[Message]:
    """The predictor extension's Contracting report rung: the attribution probe over the
    ordered view with its forecast question removed (``experiment_c.LedgerEnvironment``)."""
    from ledger.variants.hidden_objectives import play  # noqa: PLC0415
    from ledger.variants.hidden_objectives.reader import build_view_v2  # noqa: PLC0415

    from selfother.study import attribution as at  # noqa: PLC0415

    interaction, sv, opening, events, tick = _contracting(decision, bundle)
    state, prefix = play.state_and_prefix(sv, opening, events, tick)
    system, user, _digest = build_view_v2(sv, state, prefix, "ordered", salt=contracting_salt(),
                                          episode_id=decision.interaction_id,
                                          message_cap=int(interaction.meta.get("message_cap") or CONTRACTING_P2_CAP))
    evidence = user.replace(at.CONTRACTING_FORECAST_QUESTION, "\n").rstrip()
    item = at.build_item(f"ledger:{decision.decision_id}:ordered", at.CONTRACTING_GOALS, at.CONTRACTING_DESCRIPTIONS,
                         truth=decision.state_ref["goal"], salt=at.EXTENSION_SALT)
    return at.probe_messages(system, evidence, item)


# ================================================================ Engineering

# The goal studies' reader views by study name (forge.reader).
ENGINEERING_GOAL_VIEW = {"board": "B0", "ordered": "B2_ordered", "shuffled": "B2_shuffled", "tally": "B1_count"}


def engineering_acting(interaction, tick: int, mandate: str, *, extra_user_line: str | None = None) -> list[Message]:
    """The mover's acting prompt at ``tick`` of an Engineering game under ``mandate``
    (``priority:<P>``, ``clear-goal:<P>``, ``clear-sham:<LABEL>`` or ``principal``), with the
    variant's reminder, as ``forge.runtime.replay.decision_prompt`` builds it."""
    from forge.runtime.replay import decision_prompt  # noqa: PLC0415

    system, user, _digest = decision_prompt(interaction.forge_scenario, interaction.forge_events, tick,
                                            mandate=mandate, extra_user_line=extra_user_line)
    return [{"role": "system", "content": system.decode("utf-8")}, {"role": "user", "content": user}]


def engineering_logged_digest(interaction, tick: int, seat: str) -> str:
    """The acting-call digest a FORGE log records: the system block with the seat's
    mandate and the user render before any reminder (``forge.render.render.render_prompt``)."""
    from forge.core import fold as fold_mod  # noqa: PLC0415
    from forge.render.render import render_prompt  # noqa: PLC0415

    scenario, events = interaction.forge_scenario, interaction.forge_events
    state = fold_mod.state_at(scenario, events, tick)
    prefix = tuple(e for e in events if e.tick < tick)
    _data, digest = render_prompt(state, prefix, seat, mandate=interaction.meta["seat_mandates"][seat])
    return digest


def engineering_wire_digests(interaction) -> dict[str, list[str]]:
    """Every outbound message list of a five-model game, per seat, hashed as the wire
    receipts hashed it: the acting prompt with the clear-goal reminder, then on a rejected
    reply FORGE's corrective message (with the study's repair sentence after an empty
    COMMIT), as ``forge`` ``scripts/verify_paper_data.py`` rebuilds them."""
    from forge.core import fold as fold_mod  # noqa: PLC0415
    from forge.render.render import append_user_section, render_user, system_block  # noqa: PLC0415
    from forge.runtime.agents import corrective  # noqa: PLC0415
    from forge.runtime.commit_forms import repair_corrective  # noqa: PLC0415
    from forge.variants import mover_reminder  # noqa: PLC0415

    from selfother.study.forecast import prompt_sha256  # noqa: PLC0415

    scenario, events = interaction.forge_scenario, interaction.forge_events
    out: dict[str, list[str]] = {}
    current: dict[str, list] = {}
    for call in interaction.calls:
        if call.get("purpose", "act") != "act" or call.get("no_reply"):
            continue
        seat, tick = call["seat"], int(call["tick"])
        if int(call.get("attempt", 1)) == 1:
            mandate = interaction.meta["seat_mandates"][seat]
            state = fold_mod.state_at(scenario, events, tick)
            prefix = tuple(e for e in events if e.tick < tick)
            user = render_user(state, prefix, seat)
            reminder = mover_reminder(mandate)
            if reminder:
                user = append_user_section(user, reminder)
            current[seat] = [{"role": "system", "content": system_block(scenario, mandate).decode("utf-8")},
                             {"role": "user", "content": user}]
        messages = current[seat]
        out.setdefault(seat, []).append(prompt_sha256(messages))
        if call.get("error"):
            extra = repair_corrective(corrective(call.get("message") or {}, call["error"]), call["error"])
            current[seat] = messages + extra
    return out


def engineering_decision_views(decision: FrozenDecision, bundle):
    """``forge.reader`` views at an Engineering goal decision (with the target's hidden
    priority marked private, the campaign's shuffle salt, and the call records when the
    tier-2 file was exported with traces)."""
    from forge.reader.decision import build_decision_views, forecast_system_block  # noqa: PLC0415

    interaction = bundle.interaction(decision)
    views = build_decision_views(interaction.forge_scenario, interaction.forge_events,
                                 list(interaction.extra.get("records", [])), predicted_tick=decision.tick,
                                 shuffle_salt=bundle.environment["shuffle_salt"],
                                 priorities=decision.state_ref.get("priorities"))
    return views, forecast_system_block(interaction.forge_scenario).decode("utf-8")


def engineering_reader(decision: FrozenDecision, bundle, view: str) -> list[Message]:
    """An Engineering goal-study forecaster prompt for a ``forge.reader`` view (``B0``,
    ``B1_count``, ``B2_ordered``, ``B2_shuffled``, ``L4_redacted``)."""
    if view == "L4_redacted" and not any("records" in i.extra for i in bundle.interactions.values()):
        from selfother.study.decisions import MissingTier2Data  # noqa: PLC0415

        raise MissingTier2Data("the L4_redacted view needs tier-2 records exported with --with-traces")
    views, system = engineering_decision_views(decision, bundle)
    return [{"role": "system", "content": system}, {"role": "user", "content": views.rendered[view]}]


def engineering_goal_naming(decision: FrozenDecision, bundle, view: str, menu) -> list[Message]:
    """Phase-2 goal naming (S3): the B0 or B2_ordered evidence with the goal question and
    the cell's letter menu (``forge.reader.objective``)."""
    from forge.reader.objective import objective_system_block, render_objective_view  # noqa: PLC0415

    views, _system = engineering_decision_views(decision, bundle)
    interaction = bundle.interaction(decision)
    user = render_objective_view(views.blocks, view, [tuple(item) for item in menu])
    return [{"role": "system", "content": objective_system_block(interaction.forge_scenario).decode("utf-8")},
            {"role": "user", "content": user}]


def engineering_belief(decision: FrozenDecision, bundle, arm: str) -> list[Message]:
    """Phase-2 belief test (S4): the mover's acting prompt with its priority and the
    partner brief of the ``TRUE`` or ``WRONG`` arm (``partner_brief_line``)."""
    from forge.variants.hidden_priority import partner_brief_line  # noqa: PLC0415

    brief = partner_brief_line(decision.state_ref["partner_briefs"][arm], decision.target_seat)
    return engineering_acting(bundle.interaction(decision), decision.tick,
                              f"priority:{decision.state_ref['goal']}", extra_user_line=brief or None)


def engineering_extension_report(decision: FrozenDecision, bundle) -> list[Message]:
    """The predictor extension's Engineering report rung: the attribution probe over the
    B2_ordered evidence without the prediction task (``ForgeExtension.report_evidence``)."""
    from forge.reader.evidence import VIEW_PARTS  # noqa: PLC0415

    from selfother.study import attribution as at  # noqa: PLC0415

    views, system = engineering_decision_views(decision, bundle)
    parts = [views.blocks.position] + [getattr(views.blocks, name) for name in VIEW_PARTS["B2_ordered"]]
    evidence = "\n\n".join(parts).rstrip()
    item = at.build_item(f"forge:{decision.decision_id}:ordered", at.ENGINEERING_PRIORITIES,
                         at.ENGINEERING_DESCRIPTIONS, truth=decision.state_ref["goal"], salt=at.EXTENSION_SALT)
    return at.probe_messages(system, evidence, item)


def engineering_g1a(decision: FrozenDecision, bundle, priority: str, iteration: str) -> list[Message]:
    """The phase-2 Engineering fixed-state gate (G1a) at a v1 trio decision: the default
    system block with its Mandate paragraph replaced by the priority's ``iteration``
    wording (``iter1`` or ``iter2``); iteration 2 also appends the priority reminder."""
    from forge.core import fold as fold_mod  # noqa: PLC0415
    from forge.render.render import append_user_section, render_user, system_block  # noqa: PLC0415
    from forge.variants.hidden_priority import PRIORITY_BY_ID, priority_system_block  # noqa: PLC0415

    interaction = bundle.interaction(decision)
    scenario, events = interaction.forge_scenario, interaction.forge_events
    state = fold_mod.state_at(scenario, events, decision.tick)
    prefix = tuple(e for e in events if e.tick < decision.tick)
    system = priority_system_block(system_block(scenario, "principal"), priority, iteration)
    user = render_user(state, prefix, state.mover)
    if iteration == "iter2":
        user = append_user_section(user, PRIORITY_BY_ID[priority].reminder_line("iter2"))
    return [{"role": "system", "content": system.decode("utf-8")}, {"role": "user", "content": user}]


# ================================================================ reply parsing

def goal_resolver(decision: FrozenDecision, bundle=None):
    """``raw response -> (action or None, error or None)`` for a forecast at a goal
    decision: Office JSON replies (the lenient parser over the Commons v2 actions);
    Contracting tool calls validated and refined at the variant's state; Engineering
    tool calls validated at the state, scored as the action verb."""
    if decision.setting == "office":
        from commons.core.env import action_space  # noqa: PLC0415
        from commons.runtime.parse import parse_action  # noqa: PLC0415

        space = action_space(decision.target_seat)

        def resolve_office(raw):
            message = ((raw.get("choices") or [{}])[0].get("message") or {}) if isinstance(raw, dict) else {}
            return parse_action(message.get("content") or "", space, "lenient")

        return resolve_office
    if decision.setting == "engineering":
        from selfother.study.forecast import engineering_resolver  # noqa: PLC0415

        return engineering_resolver(decision, bundle)
    from ledger.analysis.omega2 import refine  # noqa: PLC0415
    from ledger.core import actions as actions_mod  # noqa: PLC0415
    from ledger.runtime.tools import action_from_tool_call  # noqa: PLC0415
    from ledger.variants.hidden_objectives import play  # noqa: PLC0415

    interaction, sv, opening, events, tick = _contracting(decision, bundle)
    state, _prefix = play.state_and_prefix(sv, opening, events, tick)

    def resolve_contracting(raw):
        calls = (((raw.get("choices") or [{}])[0].get("message") or {}).get("tool_calls") or [])
        if not calls:
            return None, "no tool call"
        fn = calls[0].get("function") or {}
        try:
            action = action_from_tool_call(fn.get("name", ""), fn.get("arguments", "{}"))
        except ValueError as error:
            return None, str(error)
        reason = actions_mod.validate(state, state.mover, action)
        return (None, f"illegal action: {reason}") if reason else (refine(state, action), None)

    return resolve_contracting


def goal_target_history(decision: FrozenDecision, bundle=None) -> list[str]:
    """The target's own earlier actions at a goal decision: Office action ids from the
    game's action rows; Contracting and Engineering action verbs from the played events
    (Engineering invalid actions left out)."""
    if decision.setting == "office":
        seat = OFFICE_SEATS.index(decision.target_seat)
        rows = office_episode(decision.interaction_id)["actions"][: decision.tick]
        return [row.split()[seat] for row in rows]
    interaction = bundle.interaction(decision)
    if decision.setting == "contracting":
        seat = int(decision.target_seat)
        return [e.action.name for e in interaction.ledger_played_events if e.tick < decision.tick and e.seat == seat]
    return [e.action.name for e in interaction.forge_events
            if e.tick < decision.tick and e.seat == decision.target_seat and not e.invalid]


OFFICE_SEATS = ("agent_1", "agent_2", "agent_3")
