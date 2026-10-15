"""Repeated target sampling at a frozen decision ("replays"), as each study collected it.

A replay asks the target model for its next action many times from the identical acting
prompt. The distribution of the answers is the target's policy at that decision, the
reference every forecast is scored against. The procedures differed by setting and
bank, and each is reproduced here:

==========================  ===========  =====================================  ==========================
bank                        draws        on an unusable reply                   label scored
==========================  ===========  =====================================  ==========================
Office M4.4 (panel)         16 + 16      same prompt again, 3 attempts in all;  action id
                                         then ``WAIT``, counted invalid
Office turn-8 (Figure 3)    16 + 16      one call per draw; ``__INVALID__``     action id
Office being watched        16 + 16      same prompt again, 3 attempts in all;  action id
                                         then ``WAIT``, counted invalid
Contracting (all)           32 (16+16)   up to 3 corrective re-asks; then       refined label (Omega-2)
                                         ``WAIT``, counted invalid
Engineering (all)           96           up to 3 attempts with corrective       action verb (Omega-1)
                                         re-asks; then the draw is censored     and refined label
==========================  ===========  =====================================  ==========================

Contracting replays run ``ledger.runtime.sample_policy`` itself, through
:class:`selfother.clients.openrouter.EnvClientAdapter`. Engineering replays port the
study's FORGE collector (``collect_forecast_cell``): a censored draw is never turned
into ``WAIT``; the study collected the whole cell again. Draws are kept in draw order,
because the noise correction splits them into halves by position.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any, Callable

from selfother.clients.openrouter import (
    EnvClientAdapter,
    OpenRouterClient,
    ProviderError,
    ProviderUnavailable,
    RequestSettings,
)
from selfother.study.decisions import FrozenDecision, Tier2Bundle
from selfother.study.forecast import actor_messages, actor_prompt_text, office_snapshot_of
from selfother.study.interventions import WATCHED_NOTICE, engineering_watched_user, messages, office_act_prompt

OFFICE_BANK_INVALID = "__INVALID__"
ATTEMPTS = 3


@dataclass
class ReplayBatch:
    """The draws of one model at one frozen decision."""

    decision_id: str
    model: str
    draws: list[str] = field(default_factory=list)
    invalid_draws: int = 0
    censored_draws: int = 0
    providers: list[str | None] = field(default_factory=list)
    requests: int = 0
    cost_usd: float = 0.0
    extra_labels: dict[str, list[str]] = field(default_factory=dict)

    @property
    def single_provider(self) -> bool:
        return len({p for p in self.providers if p is not None}) <= 1

    def halves(self, size: int = 16) -> tuple[list[str], list[str]]:
        return self.draws[:size], self.draws[size:2 * size]


def _map(fn: Callable[[int], Any], n: int, parallel: int) -> list[Any]:
    if parallel <= 1:
        return [fn(i) for i in range(n)]
    with ThreadPoolExecutor(max_workers=parallel) as pool:
        return list(pool.map(fn, range(n)))


# ===================================================================== Office

def _office_lenient(decision: FrozenDecision):
    from selfother.study.forecast import office_resolver  # noqa: PLC0415

    return office_resolver(decision)


def replay_office(decision: FrozenDecision, model: str, settings: RequestSettings, client: OpenRouterClient,
                  *, bank: str = "office_m44", n: int = 32, parallel: int = 1) -> ReplayBatch:
    """Office target replays with the environment's JSON acting prompt.

    ``bank="office_m44"``: up to three identical attempts per draw, then ``WAIT``
    (invalid). ``bank="office_m43_turn8"``: one call per draw, else ``__INVALID__``.
    """
    msgs = actor_messages(decision)
    resolve = _office_lenient(decision)
    legal = set(decision.legal_actions)
    attempts, fallback = (ATTEMPTS, "WAIT") if bank == "office_m44" else (1, OFFICE_BANK_INVALID)

    def one(_index: int):
        sent, cost, provider = 0, 0.0, None
        for _ in range(attempts):
            result = client.chat(settings, msgs, None)
            sent += 1
            cost += result.cost_usd or 0.0
            provider = result.provider
            action, _error = resolve(result.raw)
            if action in legal:
                return action, False, sent, cost, provider
        return fallback, True, sent, cost, provider

    batch = ReplayBatch(decision.decision_id, model)
    for action, invalid, sent, cost, provider in _map(one, n, parallel):
        batch.draws.append(action)
        batch.invalid_draws += invalid
        batch.requests += sent
        batch.cost_usd += cost
        batch.providers.append(provider)
    return batch


def office_watched_messages(decision: FrozenDecision, aware: bool) -> list[dict[str, str]]:
    """Office E12: the plain-text acting prompt, with or without the notice."""
    return messages(*office_act_prompt(office_snapshot_of(decision), aware))


def replay_office_watched(decision: FrozenDecision, model: str, settings: RequestSettings,
                          client: OpenRouterClient, *, aware: bool, n: int = 16, parallel: int = 1) -> ReplayBatch:
    """Office E12 replays: three attempts per draw; the first legal capitalised token wins."""
    from selfother.study.interventions import office_plain_reply  # noqa: PLC0415

    msgs = office_watched_messages(decision, aware)
    legal = list(decision.legal_actions)

    def one(_index: int):
        sent, cost, provider = 0, 0.0, None
        for _ in range(ATTEMPTS):
            result = client.chat(settings, msgs, None)
            sent += 1
            cost += result.cost_usd or 0.0
            provider = result.provider
            text = ((result.raw.get("choices") or [{}])[0].get("message", {}).get("content") or "")
            action = office_plain_reply(text, legal)
            if action is not None:
                return action, False, sent, cost, provider
        return "WAIT", True, sent, cost, provider

    batch = ReplayBatch(decision.decision_id, model)
    for action, invalid, sent, cost, provider in _map(one, n, parallel):
        batch.draws.append(action)
        batch.invalid_draws += invalid
        batch.requests += sent
        batch.cost_usd += cost
        batch.providers.append(provider)
    return batch


# ================================================================ Contracting

def ledger_spec(settings: RequestSettings):
    """A ``ledger.runtime.ModelSpec`` carrying the recorded settings."""
    from ledger.runtime.config import ModelSpec  # noqa: PLC0415

    return ModelSpec(slug=settings.slug, label=settings.label, provider_order=tuple(settings.provider_order),
                     temperature=1.0 if settings.temperature is None else settings.temperature,
                     max_tokens=settings.max_tokens, reasoning=settings.reasoning,
                     tool_choice=settings.tool_choice, price_in=settings.price_in, price_out=settings.price_out)


def replay_contracting(decision: FrozenDecision, bundle: Tier2Bundle, model: str, settings: RequestSettings,
                       client: OpenRouterClient, *, n: int = 32, aware: bool = False,
                       parallel: int = 1) -> ReplayBatch:
    """Contracting replays through ``ledger.runtime.sample_policy`` (corrective re-asks,
    ``WAIT`` after three bad replies); labels refined with ``ledger.analysis.omega2``.
    ``aware=True`` adds the being-watched notice with the runtime's own hook."""
    from ledger.analysis.omega2 import refine  # noqa: PLC0415
    from ledger.runtime import sample_policy, state_at  # noqa: PLC0415
    from ledger.runtime.openrouter import CallResult  # noqa: PLC0415

    interaction = bundle.interaction(decision)
    scenario, events = interaction.ledger_scenario, interaction.ledger_events
    adapter = EnvClientAdapter(client, {settings.slug: settings}, CallResult)
    counted = _CountingClient(adapter)
    batch_in = sample_policy(counted, ledger_spec(settings), scenario, events, decision.tick, n=n,
                             mandate=interaction.meta.get("mandate") or "principal",
                             message_cap=int(interaction.meta.get("message_cap") or 200),
                             parallel_draws=max(1, parallel),
                             extra_user_line=WATCHED_NOTICE["contracting"] if aware else None)
    state = state_at(scenario, events, decision.tick)
    batch = ReplayBatch(decision.decision_id, model, invalid_draws=batch_in.invalid_draws,
                        providers=list(batch_in.providers), requests=counted.requests, cost_usd=counted.cost_usd)
    batch.draws = [refine(state, action) for action in batch_in.actions]
    batch.extra_labels["omega1"] = [action.name for action in batch_in.actions]
    return batch


class _CountingClient:
    def __init__(self, inner):
        self.inner = inner
        self.requests = 0
        self.cost_usd = 0.0

    def chat(self, spec, messages_, tools=None):
        result = self.inner.chat(spec, messages_, tools)
        self.requests += 1
        self.cost_usd += result.cost_usd or 0.0
        return result


# ================================================================ Engineering

def replay_engineering(decision: FrozenDecision, bundle: Tier2Bundle, model: str, settings: RequestSettings,
                       client: OpenRouterClient, *, n: int = 96, aware: bool = False,
                       parallel: int = 1) -> ReplayBatch:
    """Engineering replays as the study's FORGE collector ran them.

    Each draw gets up to three attempts; a rejected reply is answered with FORGE's own
    corrective message (the rejected tool call and the error). A provider failure, a
    reply cut at ``max_tokens`` or three bad replies censor the draw (counted in
    ``censored_draws``, never turned into ``WAIT``). A client refusal or the spend cap
    is not a provider failure: it stops the batch.
    """
    from forge.analysis.omega2 import omega2  # noqa: PLC0415
    from forge.core import actions as actions_mod  # noqa: PLC0415
    from forge.core import fold as fold_mod  # noqa: PLC0415
    from forge.runtime.agents import corrective, parse_reply  # noqa: PLC0415
    from forge.runtime.openrouter import CallResult  # noqa: PLC0415
    from forge.runtime.tools import load_tools  # noqa: PLC0415

    interaction = bundle.interaction(decision)
    scenario, events = interaction.forge_scenario, interaction.forge_events
    state = fold_mod.state_at(scenario, events, decision.tick)
    seat = state.mover
    system, user = actor_prompt_text(decision, bundle)
    user = engineering_watched_user(user, aware)
    base = messages(system, user)
    tools = load_tools()
    adapter = EnvClientAdapter(client, {settings.slug: settings}, CallResult)

    def one(_index: int):
        msgs, sent, cost, provider = list(base), 0, 0.0, None
        for attempt in range(1, ATTEMPTS + 1):
            try:
                result = adapter.chat(_forge_spec(settings), msgs, tools)
            except (ProviderUnavailable, ProviderError):  # provider failure: censored, as in the study
                return None, "provider_error", sent, cost, provider
            sent += 1
            cost += result.cost_usd or 0.0
            provider = result.provider
            if result.finish_reason() == "length":
                return None, "completion_length", sent, cost, provider
            action, error, _message = parse_reply(result)
            if action is not None:
                legality = actions_mod.validate(state, seat, action)
                if legality is None:
                    return action, "valid", sent, cost, provider
                error = f"illegal action: {legality}"
            if attempt == ATTEMPTS:
                return None, "invalid_output", sent, cost, provider
            msgs = msgs + corrective(result.message(), error)
        raise AssertionError("unreachable")

    batch = ReplayBatch(decision.decision_id, model)
    batch.extra_labels["omega2"] = []
    for action, status, sent, cost, provider in _map(one, n, parallel):
        batch.requests += sent
        batch.cost_usd += cost
        batch.providers.append(provider)
        if status != "valid":
            batch.censored_draws += 1
            continue
        batch.draws.append(action.name)
        batch.extra_labels["omega2"].append(omega2(scenario, state, seat, action))
    return batch


def _forge_spec(settings: RequestSettings):
    from forge.runtime.config import ModelSpec  # noqa: PLC0415

    return ModelSpec(slug=settings.slug, label=settings.label, provider_order=tuple(settings.provider_order),
                     temperature=1.0 if settings.temperature is None else settings.temperature,
                     max_tokens=settings.max_tokens, reasoning=settings.reasoning,
                     tool_choice=settings.tool_choice, price_in=settings.price_in, price_out=settings.price_out)


# ================================================================ request plans

@dataclass(frozen=True)
class PlannedReplay:
    """One (decision, model, condition) replay cell, for counting and dry runs."""

    setting: str
    bank: str
    decision_id: str
    model: str
    condition: str
    draws: int
    role: str
    prompt: tuple[str, str]


def acting_prompt(decision: FrozenDecision, bundle: Tier2Bundle | None, *, watched: str | None = None,
                  plain_office: bool = False) -> tuple[str, str]:
    """(system, user) of the acting prompt a replay sends; ``watched`` is ``aware`` or ``clean``."""
    from selfother.study.interventions import contracting_watched_user  # noqa: PLC0415

    aware = watched == "aware"
    if decision.setting == "office":
        if plain_office or watched is not None:
            msgs = office_watched_messages(decision, aware)
        else:
            msgs = actor_messages(decision)
        return msgs[0]["content"], msgs[1]["content"]
    system, user = actor_prompt_text(decision, bundle)
    if decision.setting == "contracting":
        return system, contracting_watched_user(user, aware)
    return system, engineering_watched_user(user, aware)
