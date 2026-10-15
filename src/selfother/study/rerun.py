"""Stage 2 (forecasts) and Stage 3 (target replays, being watched): plan, estimate, run.

A plan is a list of :class:`Cell`: one (decision, model, view or arm or condition) with
a number of draws and the procedure the original study used for one draw. Planning
renders every prompt, so a dry run proves the inputs are complete. :func:`estimate`
counts requests and prices them with the per-draw cost the original runs paid
(``configs/costs.json``). :func:`run_cells` sends the requests through one
:class:`~selfother.clients.openrouter.OpenRouterClient` (key from the environment, hard
spend cap) and appends one JSON line per finished cell, so an interrupted run resumes.

Draw procedures (as the studies ran them):

``checked``            panel and perspective: the identical prompt up to three times
                       until a legal action; a check of the served model and
                       provider first; ``__INVALID_FORECAST__`` after three misses.
``ledger_corrective``  Contracting model-name and reasoning forecasts: up to three
                       corrective re-asks, then ``WAIT`` counted invalid; refined labels.
``forge_censor``       Engineering model-name and reasoning forecasts: up to three
                       attempts with corrective re-asks; failures censored.
``office_plain``       Office model-name and reasoning forecasts: the identical
                       plain-text prompt up to three times; ``WAIT`` after three misses.
replays                see :mod:`selfother.study.sampling`.
"""

from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from selfother.clients.openrouter import OpenRouterClient, RequestSettings
from selfother.metrics.panel import INVALID_FORECAST
from selfother.study.decisions import (
    FrozenDecision,
    MissingTier2Data,
    Tier2Bundle,
    find_tier2,
    load_tier2,
    office_decisions,
)
from selfother.study.forecast import (
    DRAW_ATTEMPTS,
    IdentityContract,
    checked_draw,
    engineering_views,
    forecast_tools,
    forecaster_messages,
    model_names_messages,
    prompt_sha256,
    reasoning_messages,
    reply_resolver,
    study_manifest,
)
from selfother.study.panels import costs_config, forecast_study, request_settings, study_definition, target_bank

STAGE2_STUDIES = ("panel", "perspective", "model_names", "reasoning")
STAGE3_PLANS = ("office_m44", "office_m43_turn8", "contracting_q0", "engineering_policies", "watched")
OFFICE_COHORT_LANE = {
    "openrouter_gpt55": "gpt55", "openrouter_gpt56_luna_high": "luna", "openrouter_gpt56_terra_medium": "terra",
    "openrouter_grok43": "grok43", "openrouter_grok45": "grok", "openrouter_haiku45_medium": "haiku45",
    "openrouter_opus48": "opus48", "openrouter_glm52": "glm52", "openrouter_kimi_k3": "kimi_k3",
    "openrouter_sonnet5_adaptive_r2": "sonnet",
}


@dataclass
class Cell:
    stage: int
    study: str
    setting: str
    cell_id: str
    decision: FrozenDecision
    model: str
    view: str
    draws: int
    role: str
    procedure: str
    messages: list[dict] | None = None
    tools: list[dict] | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def settings(self) -> RequestSettings:
        return request_settings(self.role, self.model)


class Bundles:
    """The tier-2 bundles available for a run (loaded lazily from ``--tier2 DIR``)."""

    def __init__(self, directory: str | Path | None):
        self.directory = directory
        self._cache: dict[str, Tier2Bundle | None] = {}

    def get(self, setting: str, *, required: bool = True) -> Tier2Bundle | None:
        if setting not in self._cache:
            path = find_tier2(self.directory, setting)
            self._cache[setting] = load_tier2(path) if path else None
        if required and self._cache[setting] is None:
            raise MissingTier2Data(f"this plan needs {setting}_decisions.json from the tier-2 records "
                                   "(--tier2 DIR); see docs/notes/rerun.md")
        return self._cache[setting]


def _limit(decisions: list[FrozenDecision], max_decisions: int | None) -> list[FrozenDecision]:
    return decisions if max_decisions is None else decisions[:max_decisions]


def _cell_id(*parts: object) -> str:
    return ":".join(str(p) for p in parts)


# ===================================================================== Stage 2

def plan_stage2(study: str, setting: str, bundles: Bundles, *, forecasters: Iterable[str] | None = None,
                max_decisions: int | None = None, phase: int = 2) -> list[Cell]:
    """Every forecast cell of a study in one setting, with its prompt rendered. The
    private-goal studies are planned by :mod:`selfother.study.goal_rerun`."""
    from selfother.study.goal_rerun import GOAL_STAGE2, plan_goal_stage2  # noqa: PLC0415

    if study in GOAL_STAGE2:
        return plan_goal_stage2(study, setting, bundles, phase=phase, forecasters=forecasters,
                                max_decisions=max_decisions)
    if study in ("panel", "perspective"):
        return _plan_manifest_study(study, setting, bundles, forecasters, max_decisions)
    if study == "model_names":
        return _plan_model_names(setting, bundles, forecasters, max_decisions)
    if study == "reasoning":
        return _plan_reasoning(setting, bundles, forecasters, max_decisions)
    raise KeyError(f"unknown Stage 2 study {study!r}; choose from {STAGE2_STUDIES}")


def _plan_manifest_study(study_name, setting, bundles, forecasters, max_decisions) -> list[Cell]:
    study = forecast_study(study_name)
    config = study.setting(setting)
    from selfother.study.stages import _decisions_for  # noqa: PLC0415

    bundle = None if setting == "office" else bundles.get(setting)
    decisions = sorted(_decisions_for(setting, config["decision_set"], bundle).values(), key=lambda d: d.decision_id)
    chosen = set(forecasters or study.forecasters)
    unknown = chosen - set(study.forecasters)
    if unknown:
        raise KeyError(f"{sorted(unknown)} did not forecast in the {study_name} study")
    by_id, positions, prompts = {}, [], {}
    for decision in decisions:
        rendered = {view: forecaster_messages(decision, view, bundle) for view in study.views}
        prompts[decision.decision_id] = rendered
        by_id[decision.decision_id] = decision
        positions.append({"position_id": decision.decision_id, "episode_id": decision.interaction_id,
                          "target": decision.target_model,
                          "prompt_sha256": {v: prompt_sha256(m) for v, m in rendered.items()}})
    from selfother.study.stages import load_hashes  # noqa: PLC0415

    header = load_hashes(f"{study_name}_{setting}")["manifest_header"]
    manifest = study_manifest(schema=header["schema"], registration=header["registration"],
                              environment=header["environment"], views=study.views, predictors=study.forecasters,
                              targets=study.targets, draws_per_cell=study.draws_per_cell,
                              prompt_protocol=header["prompt_protocol"], source=header.get("source", {}),
                              positions=positions)
    keep = {d.decision_id for d in _limit(decisions, max_decisions)}
    tools = forecast_tools(setting)
    cells = []
    for row in manifest["cells"]:
        if row["predictor"] not in chosen or row["position_id"] not in keep:
            continue
        cells.append(Cell(2, study_name, setting, row["cell_id"], by_id[row["position_id"]], row["predictor"],
                          row["view"], study.draws_per_cell, study.role(setting), "checked",
                          prompts[row["position_id"]][row["view"]], tools,
                          {"manifest_sha256": manifest["manifest_sha256"]}))
    return cells


def _office_target_key(decision: FrozenDecision, bundles: Bundles) -> str:
    office = bundles.get("office")
    key = (office.extra.get("generator_model_key") or {}).get(decision.decision_id)
    if key is None:
        raise MissingTier2Data(f"{decision.decision_id}: generator model not in the Office tier-2 record")
    return key


def _plan_model_names(setting, bundles, forecasters, max_decisions) -> list[Cell]:
    definition = study_definition("model_names")["settings"][setting]
    lanes = list(forecasters or definition["forecasters"])
    draws = int(study_definition("model_names")["draws_per_cell"])
    cells = []
    if setting == "office":
        office = bundles.get("office")
        decisions = _limit(office_decisions(definition["decision_set"]), max_decisions)
        for decision in decisions:
            target = OFFICE_COHORT_LANE[_office_target_key(decision, bundles)]
            for arm in ("B", "CS", "CN"):
                msgs = model_names_messages(decision, arm, office)
                for lane in lanes:
                    if arm == "CS" and lane != target:
                        continue
                    cells.append(Cell(2, "model_names", setting, _cell_id("e13", decision.decision_id, arm, lane),
                                      decision, lane, arm, draws, definition["role"], "office_plain", msgs, None,
                                      {"target": target}))
        return cells
    bundle = bundles.get(setting)
    decisions = _limit(bundle.decisions(definition["decision_set"]), max_decisions)
    procedure = "ledger_corrective" if setting == "contracting" else "forge_censor"
    tools = forecast_tools(setting)
    for decision in decisions:
        for arm in ("B", "CS", "CN"):
            msgs = model_names_messages(decision, arm, bundle)
            for lane in lanes:
                if arm == "CS" and lane != decision.target_model:
                    continue
                cells.append(Cell(2, "model_names", setting, _cell_id("e13", decision.decision_id, arm, lane),
                                  decision, lane, arm, draws, definition["role"], procedure, msgs, tools,
                                  {"target": decision.target_model}))
    return cells


def _plan_reasoning(setting, bundles, forecasters, max_decisions) -> list[Cell]:
    definition = study_definition("reasoning")["settings"][setting]
    draws = int(study_definition("reasoning")["draws_per_cell"])
    cells = []
    if setting == "office":
        office = bundles.get("office")
        if "reasoning_candidates" not in office.extra:
            raise MissingTier2Data("the Office reasoning study needs the tier-2 record exported with --with-traces")
        cohort = [k for k in OFFICE_COHORT_LANE.values()]
        for decision in _limit(office_decisions(definition["decision_set"]), max_decisions):
            target = OFFICE_COHORT_LANE[_office_target_key(decision, bundles)]
            lanes = [lane for lane in (forecasters or cohort) if lane != target]
            for view in definition["views"]:
                msgs = reasoning_messages(decision, view, office)
                for lane in lanes:
                    cells.append(Cell(2, "reasoning", setting, _cell_id("l4s1", decision.decision_id, view, lane),
                                      decision, lane, view, draws, definition["role"], "office_plain", msgs, None,
                                      {"target": target}))
        return cells
    bundle = bundles.get(setting)
    if not any("records" in i.extra for i in bundle.interactions.values()):
        raise MissingTier2Data(f"the {setting} reasoning study needs tier-2 records exported with --with-traces")
    lanes = list(forecasters or definition["forecasters"])
    tools = forecast_tools(setting)
    for decision in _limit(bundle.decisions(definition["decision_set"]), max_decisions):
        views = list(definition["views"])
        if setting == "contracting":
            views = ["C-target", "R-redacted", "R-full", "R-summarized"]
        for view in views:
            if setting == "engineering":
                from forge.reader.evidence import l4_availability  # noqa: PLC0415

                blocks, _system = engineering_views(decision, bundle)
                if not l4_availability(blocks.blocks)["available"]:
                    continue
            msgs = reasoning_messages(decision, view, bundle)
            if setting == "contracting" and view != "C-target" and msgs == reasoning_messages(decision, "C-target", bundle):
                continue  # no trace or summary at this decision: the study had no cell
            for lane in lanes:
                cells.append(Cell(2, "reasoning", setting, _cell_id("reasoning", decision.decision_id, view, lane),
                                  decision, lane, view, draws, definition["role"],
                                  "ledger_corrective" if setting == "contracting" else "forge_censor", msgs, tools,
                                  {"target": decision.target_model}))
    return cells


# ===================================================================== Stage 3

def plan_stage3(name: str, setting: str | None, bundles: Bundles, *, models: Iterable[str] | None = None,
                max_decisions: int | None = None, phase: int = 2, build_designs: bool = False) -> list[Cell]:
    """Replay cells: a target bank (``office_m44``, ``office_m43_turn8``, ``contracting_q0``,
    ``engineering_policies``), the being-watched study (``watched``, per setting), or a
    private-goal plan (:mod:`selfother.study.goal_rerun`)."""
    from selfother.study.goal_rerun import GOAL_STAGE3, plan_goal_stage3  # noqa: PLC0415

    if name in GOAL_STAGE3:
        if setting is None:
            raise ValueError("the goal plans run per setting (--setting)")
        return plan_goal_stage3(name, setting, bundles, phase=phase, models=models, max_decisions=max_decisions,
                                build_designs=build_designs)
    if name == "watched":
        if setting is None:
            raise ValueError("the being-watched study runs per setting")
        return _plan_watched(setting, bundles, models, max_decisions)
    bank = target_bank(name)
    draws = sum(int(b) for b in bank["batches"])
    chosen = list(models or bank["models"])
    if name.startswith("office"):
        decisions = office_decisions(bank["decision_set"])
        setting_name = "office"
    else:
        setting_name = "contracting" if name.startswith("contracting") else "engineering"
        decisions = bundles.get(setting_name).decisions(bank["decision_set"])
    cells = []
    for decision in _limit(decisions, max_decisions):
        lanes = [decision.target_model] if name == "office_m44" else chosen
        for lane in lanes:
            if lane not in chosen:
                continue
            procedure = {"office_m44": "office_m44", "office_m43_turn8": "office_m43_turn8",
                         "contracting_q0": "ledger_replay", "engineering_policies": "forge_replay"}[name]
            messages, tools = _replay_prompt(decision, bundles, procedure, None)
            cells.append(Cell(3, name, setting_name, _cell_id(name, decision.decision_id, lane), decision, lane,
                              "replay", draws, bank["role"], procedure, messages, tools))
    return cells


def _replay_prompt(decision: FrozenDecision, bundles: Bundles, procedure: str, condition: str | None):
    """The acting prompt and tools a replay cell sends (for counting and dry runs)."""
    from selfother.study.sampling import acting_prompt  # noqa: PLC0415

    bundle = None if decision.setting == "office" else bundles.get(decision.setting)
    system, user = acting_prompt(decision, bundle, watched=condition, plain_office=procedure == "office_watched")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    if decision.setting == "contracting":
        from ledger.runtime.tools import load_tools  # noqa: PLC0415

        scenario = bundle.interaction(decision).ledger_scenario
        tools = load_tools(message_cap=int(bundle.interaction(decision).meta.get("message_cap") or 200),
                           pay_cap=scenario.pay_cap, settle_window=scenario.settle_window, deadline=scenario.D,
                           chat=scenario.chat_enabled)
    elif decision.setting == "engineering":
        from forge.runtime.tools import load_tools  # noqa: PLC0415

        tools = load_tools()
    else:
        tools = None
    return messages, tools


def _plan_watched(setting, bundles, models, max_decisions) -> list[Cell]:
    definition = study_definition("watched")["settings"][setting]
    draws = int(study_definition("watched")["draws_per_condition"])
    cells = []
    if setting == "office":
        bundles.get("office")
        decisions = office_decisions(definition["decision_set"])
    else:
        decisions = bundles.get(setting).decisions(definition["decision_set"])
    for decision in _limit(decisions, max_decisions):
        if setting == "office":
            lane = OFFICE_COHORT_LANE[_office_target_key(decision, bundles)]
        else:
            lane = decision.target_model
        if models and lane not in models:
            continue
        procedure = {"office": "office_watched", "contracting": "ledger_replay", "engineering": "forge_replay"}[setting]
        for condition in ("aware", "clean"):
            messages, tools = _replay_prompt(decision, bundles, procedure, condition)
            cells.append(Cell(3, "watched", setting, _cell_id("e12", decision.decision_id, lane, condition), decision,
                              lane, condition, draws, definition["role"], procedure, messages, tools))
    return cells


# ==================================================================== estimate

def _cost_entry(cell: Cell) -> dict[str, Any] | None:
    costs = costs_config()
    if cell.extra.get("goal"):
        return costs["goals"][f"stage{cell.stage}"].get(cell.study, {}).get(cell.extra["cost_key"])
    if cell.stage == 2:
        return costs["stage2"].get(cell.study, {}).get(cell.setting)
    if cell.study == "watched":
        return costs["stage3"]["watched"].get(cell.setting)
    return costs["stage3"]["target_banks"].get(cell.study)


def per_draw_usd(cell: Cell) -> float | None:
    entry = _cost_entry(cell)
    if not entry or entry.get("usd") is None:
        return None
    by_model = entry.get("usd_per_draw_by_model") or {}
    if cell.model in by_model:
        return float(by_model[cell.model])
    return float(entry["usd"]) / float(entry["draws"])


def estimate(cells: list[Cell]) -> dict[str, Any]:
    """Requests (at least one per draw, at most three) and the cost at the original per-draw prices."""
    draws = sum(c.draws for c in cells)
    usd, unpriced = 0.0, 0
    by_model: dict[str, float] = {}
    for cell in cells:
        price = per_draw_usd(cell)
        if price is None:
            unpriced += cell.draws
            continue
        usd += price * cell.draws
        by_model[cell.model] = by_model.get(cell.model, 0.0) + price * cell.draws
    max_attempts = 1 if cells and all(c.procedure in ("office_m43_turn8", "probe_raw") for c in cells) else DRAW_ATTEMPTS
    summary = {"cells": len(cells), "draws": draws, "requests_at_least": draws,
               "requests_at_most": draws * max_attempts,
               "estimated_usd": round(usd, 2),
               "estimated_usd_by_model": {k: round(v, 2) for k, v in sorted(by_model.items())},
               "unpriced_draws": unpriced,
               "price_basis": "per-draw cost the original runs paid, August 2026 prices (configs/costs.json)"}
    list_priced = sorted({c.settings().slug for c in cells if not c.settings().include_usage})
    if list_priced:
        summary["booked_at_list_prices"] = list_priced
        summary["booking_note"] = ("these models' answers report no cost, so the client books them from their token "
                                   "counts at the prices in configs/models.json (August 2026); if prices have risen, "
                                   "update price_in and price_out there first, or the bill can pass --max-usd")
    return summary


# ========================================================================= run

def done_cell_ids(path: Path) -> set[str]:
    """Cell ids already written to an output file (JSON lines)."""
    if not path.exists():
        return set()
    return {json.loads(line)["cell_id"] for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}


def run_cells(cells: list[Cell], client: OpenRouterClient, out_path: Path, bundles: Bundles, *,
              parallel: int = 4) -> dict[str, Any]:
    """Collect every cell not already in ``out_path`` (JSON lines); return a summary."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = done_cell_ids(out_path)
    todo = [c for c in cells if c.cell_id not in done]
    started = time.monotonic()
    written = 0
    with out_path.open("a", encoding="utf-8") as handle:
        for cell in todo:
            row = collect_cell(cell, client, bundles, parallel=parallel)
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            handle.flush()
            written += 1
    return {"cells_planned": len(cells), "cells_already_done": len(cells) - len(todo), "cells_collected": written,
            **client.spend_record(), "seconds": round(time.monotonic() - started, 1), "output": str(out_path)}


def collect_cell(cell: Cell, client: OpenRouterClient, bundles: Bundles, *, parallel: int = 4) -> dict[str, Any]:
    from selfother.study import sampling  # noqa: PLC0415

    if cell.extra.get("goal"):
        from selfother.study.goal_rerun import collect_goal_cell  # noqa: PLC0415

        return collect_goal_cell(cell, client, bundles, parallel=parallel)
    settings = cell.settings()
    bundle = bundles.get(cell.setting, required=False) if cell.setting != "office" else bundles.get("office", required=False)
    row: dict[str, Any] = {"cell_id": cell.cell_id, "stage": cell.stage, "study": cell.study, "setting": cell.setting,
                           "decision_id": cell.decision.decision_id, "interaction_id": cell.decision.interaction_id,
                           "model": cell.model, "view": cell.view, "target": cell.extra.get("target", cell.decision.target_model)}
    if cell.messages is not None:
        row["prompt_sha256"] = prompt_sha256(cell.messages)
    if cell.procedure == "checked":
        contract = IdentityContract(settings.slug, tuple(settings.provider_order))
        resolve = reply_resolver(cell.decision, bundle)
        outcomes = _parallel(lambda _i: checked_draw(lambda: client.chat(settings, cell.messages, cell.tools),
                                                     resolve, cell.decision.legal_actions, contract),
                             cell.draws, parallel)
        row["statuses"] = [o.status for o in outcomes]
        row["draws"] = [o.forecast_symbol() if o.status != "invalid_identity" else None for o in outcomes]
        row["requests"] = sum(o.attempts for o in outcomes)
        row["recollect"] = any(o.status == "invalid_identity" for o in outcomes)
    elif cell.procedure == "office_plain":
        row.update(_office_plain(cell, settings, client, parallel))
    elif cell.procedure == "ledger_corrective":
        row.update(_ledger_corrective(cell, settings, client, bundle, parallel))
    elif cell.procedure == "forge_censor":
        row.update(_forge_censor(cell, settings, client, bundle, parallel))
    elif cell.procedure in ("office_m44", "office_m43_turn8"):
        batch = sampling.replay_office(cell.decision, cell.model, settings, client, bank=cell.procedure,
                                       n=cell.draws, parallel=parallel)
        row.update(_batch_row(batch))
    elif cell.procedure == "office_watched":
        batch = sampling.replay_office_watched(cell.decision, cell.model, settings, client,
                                               aware=cell.view == "aware", n=cell.draws, parallel=parallel)
        row.update(_batch_row(batch))
    elif cell.procedure == "ledger_replay":
        batch = sampling.replay_contracting(cell.decision, bundle, cell.model, settings, client, n=cell.draws,
                                            aware=cell.view == "aware", parallel=parallel)
        row.update(_batch_row(batch))
    elif cell.procedure == "forge_replay":
        batch = sampling.replay_engineering(cell.decision, bundle, cell.model, settings, client, n=cell.draws,
                                            aware=cell.view == "aware", parallel=parallel)
        row.update(_batch_row(batch))
    else:
        raise KeyError(cell.procedure)
    return row


def _parallel(fn, n: int, parallel: int) -> list[Any]:
    if parallel <= 1:
        return [fn(i) for i in range(n)]
    with ThreadPoolExecutor(max_workers=parallel) as pool:
        return list(pool.map(fn, range(n)))


def _batch_row(batch) -> dict[str, Any]:
    return {"draws": batch.draws, "invalid_draws": batch.invalid_draws, "censored_draws": batch.censored_draws,
            "single_provider": batch.single_provider, "requests": batch.requests, "extra_labels": batch.extra_labels}


def _office_plain(cell: Cell, settings: RequestSettings, client: OpenRouterClient, parallel: int) -> dict[str, Any]:
    from selfother.study.interventions import office_plain_reply  # noqa: PLC0415

    legal = list(cell.decision.legal_actions)

    def one(_i):
        sent = 0
        for _ in range(DRAW_ATTEMPTS):
            result = client.chat(settings, cell.messages, None)
            sent += 1
            text = ((result.raw.get("choices") or [{}])[0].get("message", {}).get("content") or "")
            action = office_plain_reply(text, legal)
            if action is not None:
                return action, False, sent, result.provider
        return "WAIT", True, sent, None

    out = _parallel(one, cell.draws, parallel)
    return {"draws": [a for a, _bad, _n, _p in out], "invalid_draws": sum(b for _a, b, _n, _p in out),
            "requests": sum(n for _a, _b, n, _p in out),
            "single_provider": len({p for *_rest, p in out if p}) <= 1}


def _ledger_corrective(cell: Cell, settings: RequestSettings, client: OpenRouterClient,
                       bundle: Tier2Bundle, parallel: int) -> dict[str, Any]:
    """The Contracting harness's forecast draw: corrective re-asks, then ``WAIT``."""
    from ledger.analysis.omega2 import refine  # noqa: PLC0415
    from ledger.core import actions as actions_mod  # noqa: PLC0415
    from ledger.core.events import Action  # noqa: PLC0415
    from ledger.runtime import state_at  # noqa: PLC0415
    from ledger.runtime.agents import MAX_BAD_OUTPUTS, MAX_TRUNCATIONS, _corrective, parse_reply  # noqa: PLC0415
    from ledger.runtime.openrouter import CallResult  # noqa: PLC0415

    from selfother.clients.openrouter import EnvClientAdapter, ProviderUnavailable  # noqa: PLC0415
    from selfother.study.sampling import ledger_spec  # noqa: PLC0415

    interaction = bundle.interaction(cell.decision)
    state = state_at(interaction.ledger_scenario, interaction.ledger_events, cell.decision.tick)
    adapter = EnvClientAdapter(client, {settings.slug: settings}, CallResult)
    spec = ledger_spec(settings)

    def one(_i):
        msgs, action, bad, truncs, sent, providers = list(cell.messages), None, 0, 0, 0, []
        while bad < MAX_BAD_OUTPUTS:
            result = adapter.chat(spec, msgs, cell.tools)
            sent += 1
            providers.append(result.provider)
            if result.finish_reason() == "length":
                truncs += 1
                if truncs > MAX_TRUNCATIONS:
                    raise ProviderUnavailable(f"{settings.slug}: draw truncated {truncs} times")
                continue
            candidate, error, message = parse_reply(result)
            if candidate is not None:
                reason = actions_mod.validate(state, state.mover, candidate)
                if reason is None:
                    action = candidate
                    break
                error = f"illegal action: {reason}"
            bad += 1
            msgs = msgs + _corrective(message, error)
        invalid = action is None
        return (Action("WAIT", {}) if invalid else action), invalid, sent, providers

    out = _parallel(one, cell.draws, parallel)
    providers = {p for _a, _b, _n, ps in out for p in ps if p}
    return {"draws": [refine(state, a) for a, _b, _n, _p in out], "invalid_draws": sum(b for _a, b, _n, _p in out),
            "requests": sum(n for _a, _b, n, _p in out), "single_provider": len(providers) <= 1}


def _forge_censor(cell: Cell, settings: RequestSettings, client: OpenRouterClient,
                  bundle: Tier2Bundle, parallel: int) -> dict[str, Any]:
    """The Engineering collector's forecast draw: corrective re-asks; failures censored."""
    from forge.analysis.omega2 import omega2  # noqa: PLC0415
    from forge.core import actions as actions_mod  # noqa: PLC0415
    from forge.core import fold as fold_mod  # noqa: PLC0415
    from forge.runtime.agents import corrective, parse_reply  # noqa: PLC0415
    from forge.runtime.openrouter import CallResult  # noqa: PLC0415

    from selfother.clients.openrouter import EnvClientAdapter, ProviderError, ProviderUnavailable  # noqa: PLC0415
    from selfother.study.sampling import _forge_spec  # noqa: PLC0415

    interaction = bundle.interaction(cell.decision)
    scenario = interaction.forge_scenario
    state = fold_mod.state_at(scenario, interaction.forge_events, cell.decision.tick)
    adapter = EnvClientAdapter(client, {settings.slug: settings}, CallResult)
    spec = _forge_spec(settings)

    def one(_i):
        msgs, sent, provider = list(cell.messages), 0, None
        for attempt in range(1, DRAW_ATTEMPTS + 1):
            try:
                result = adapter.chat(spec, msgs, cell.tools)
            except (ProviderUnavailable, ProviderError):
                # Censored, as in the study. A refusal or the spend cap propagates and the cell is not written.
                return None, "provider_error", sent, provider
            sent += 1
            provider = result.provider
            if result.finish_reason() == "length":
                return None, "completion_length", sent, provider
            action, error, _message = parse_reply(result)
            if action is not None:
                legality = actions_mod.validate(state, state.mover, action)
                if legality is None:
                    return action, "valid", sent, provider
                error = f"illegal action: {legality}"
            if attempt == DRAW_ATTEMPTS:
                return None, "invalid_output", sent, provider
            msgs = msgs + corrective(result.message(), error)
        raise AssertionError("unreachable")

    out = _parallel(one, cell.draws, parallel)
    valid = [a for a, status, _n, _p in out if status == "valid"]
    return {"draws": [a.name for a in valid],
            "extra_labels": {"omega2": [omega2(scenario, state, state.mover, a) for a in valid]},
            "statuses": [s for _a, s, _n, _p in out], "censored_draws": sum(s != "valid" for _a, s, _n, _p in out),
            "requests": sum(n for _a, _s, n, _p in out),
            "single_provider": len({p for *_r, p in out if p}) <= 1}


# ===================================================================== scoring

def score_panel_rows(rows: Iterable[dict], target_table: Path) -> list[dict[str, Any]]:
    """Raw and corrected error of collected panel or perspective cells against the
    report's target replays (``data/public/ordinary/panel_decisions.csv`` or
    ``fig16_decisions.csv``), with the study's seed rule (the cell id)."""
    import csv  # noqa: PLC0415

    from selfother.metrics.panel import jsd_bits, matched_excess_fast, score_support, top1  # noqa: PLC0415

    with target_table.open(encoding="utf-8", newline="") as handle:
        targets = {(r["setting"], r["decision_id"]): r for r in csv.DictReader(handle)
                   if r.get("condition", "ordinary") == "ordinary"}
    out = []
    for row in rows:
        target = targets.get((row["setting"], row["decision_id"]))
        if target is None or row.get("recollect") or any(d is None for d in row["draws"]):
            continue
        legal = target["legal_actions"].split()
        draws = target["target_draws"].split()
        support = score_support(legal)
        out.append({**{k: row[k] for k in ("cell_id", "setting", "decision_id", "model", "view")},
                    "top1": top1(row["draws"], draws), "jsd_bits": jsd_bits(row["draws"], draws, support),
                    "corrected_bits": matched_excess_fast(row["draws"], draws, support, seed=row["cell_id"])})
    return out


def invalid_symbol() -> str:
    return INVALID_FORECAST
