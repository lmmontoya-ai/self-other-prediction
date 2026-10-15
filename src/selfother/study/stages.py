"""The three rerun stages.

Stage 1 (free, no key): rebuild every forecaster and acting prompt at the report's
frozen decisions and compare each with the hash recorded when the study ran
(``data/public/prompt_hashes/``). Office runs from public data. Contracting and
Engineering need the tier-2 decision records (``--tier2 DIR``); without them Stage 1
plays a short scripted interaction in each environment, builds the same prompts there,
and says that nothing was compared with a recorded hash.

Stage 2 (needs ``OPENROUTER_API_KEY`` and ``--max-usd``): forecasts at the frozen
decisions: the nine-forecaster panel, the perspective study, and the model-name study.

Stage 3 (needs a key and ``--max-usd``): repeated target sampling at the frozen
decisions (the replay banks) and the being-watched study.

Stages 2 and 3 have ``--dry-run``: they render every prompt, count the requests, print
the cost estimated from what the original runs cost per request (``configs/costs.json``)
and send nothing.
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from selfother.study import SETTINGS
from selfother.study.decisions import (
    PROMPT_HASH_DIR,
    FrozenDecision,
    Tier2Bundle,
    find_tier2,
    load_tier2,
    office_decisions,
)
from selfother.study.forecast import (
    actor_messages,
    actor_prompt_text,
    engineering_views,
    forecaster_messages,
    model_names_messages,
    prompt_sha256,
    study_manifest,
    text_digest,
)
from selfother.study.interventions import (
    contracting_watched_user,
    engineering_watched_user,
)
from selfother.study.panels import forecast_study


def load_hashes(name: str, directory: Path = PROMPT_HASH_DIR) -> dict[str, Any]:
    return json.loads((directory / f"{name}.json").read_text(encoding="utf-8"))


# ===================================================================== Stage 1

@dataclass
class CheckResult:
    """One group of Stage 1 comparisons."""

    setting: str
    study: str
    what: str
    checked: int = 0
    matched: int = 0
    mismatches: list[str] = field(default_factory=list)
    note: str = ""
    compared_with_record: bool = True
    area: str = "ordinary"

    def add(self, ok: bool, label: str) -> None:
        self.checked += 1
        if ok:
            self.matched += 1
        else:
            self.mismatches.append(label)

    @property
    def ok(self) -> bool:
        return not self.mismatches

    def as_dict(self) -> dict[str, Any]:
        return {"area": self.area, "setting": self.setting, "study": self.study, "what": self.what,
                "checked": self.checked,
                "matched": self.matched, "mismatched": len(self.mismatches),
                "mismatches": self.mismatches[:20], "compared_with_record": self.compared_with_record,
                "note": self.note}


def _decisions_for(setting: str, decision_set: str, bundle: Tier2Bundle | None) -> dict[str, FrozenDecision]:
    from selfother.study.goal_decisions import OFFICE_DECISION_SETS, goal_decision_set  # noqa: PLC0415

    if decision_set in OFFICE_DECISION_SETS or decision_set.startswith(("contracting_p", "engineering_p")):
        rows = goal_decision_set(setting, decision_set, bundle)
    elif setting == "office":
        rows = office_decisions(decision_set)
    else:
        rows = bundle.decisions(decision_set)
    return {d.decision_id: d for d in rows}


def check_manifest_study(study_name: str, setting: str, bundle: Tier2Bundle | None,
                         hash_dir: Path = PROMPT_HASH_DIR) -> list[CheckResult]:
    """Rebuild a manifest study's prompts, then its whole manifest, and compare both with the record."""
    study = forecast_study(study_name)
    recorded = load_hashes(f"{study_name}_{setting}", hash_dir)
    decisions = _decisions_for(setting, study.setting(setting)["decision_set"], bundle)
    prompts = CheckResult(setting, study_name, "forecaster prompts")
    positions = []
    for row in recorded["decisions"]:
        decision = decisions.get(row["decision_id"])
        if decision is None:
            prompts.add(False, f"{row['decision_id']}: decision missing")
            continue
        rebuilt = {}
        for view in study.views:
            digest = prompt_sha256(forecaster_messages(decision, view, bundle))
            rebuilt[view] = digest
            prompts.add(digest == row["prompt_sha256"][view], f"{row['decision_id']} {view}")
        if decision.target_model != row["target"]:
            prompts.add(False, f"{row['decision_id']}: target {decision.target_model} != {row['target']}")
        positions.append({"position_id": decision.decision_id, "episode_id": decision.interaction_id,
                          "target": decision.target_model, "prompt_sha256": rebuilt})
    header = recorded["manifest_header"]
    if (tuple(header["predictors"]) != study.forecasters or tuple(header["views"]) != study.views
            or header["draws_per_cell"] != study.draws_per_cell):
        raise ValueError(f"configs/panels.json {study_name} differs from the recorded manifest header")
    manifest = study_manifest(schema=header["schema"], registration=header["registration"],
                              environment=header["environment"], views=study.views,
                              predictors=study.forecasters, targets=study.targets,
                              draws_per_cell=study.draws_per_cell, prompt_protocol=header["prompt_protocol"],
                              source=header["source"], positions=positions)
    whole = CheckResult(setting, study_name, "manifest (cell ids and manifest hash)")
    whole.add(manifest["manifest_sha256"] == recorded["manifest_sha256"], "manifest_sha256")
    whole.note = f"{len(manifest['cells'])} cells"
    return [prompts, whole]


def check_actor(setting: str, bundle: Tier2Bundle | None, hash_dir: Path = PROMPT_HASH_DIR) -> CheckResult:
    recorded = load_hashes(f"actor_{setting}", hash_dir)
    result = CheckResult(setting, "actor", "target acting prompts")
    cache: dict[str, dict[str, FrozenDecision]] = {}
    for row in recorded["decisions"]:
        decision_set = row.get("decision_set") or recorded["decision_set"]
        if decision_set not in cache:
            cache[decision_set] = _decisions_for(setting, decision_set, bundle)
        decision = cache[decision_set].get(row["decision_id"])
        if decision is None:
            result.add(False, f"{row['decision_id']}: decision missing")
            continue
        if setting == "office":
            ok = prompt_sha256(actor_messages(decision)) == row["prompt_sha256"]
        else:
            ok = text_digest(*actor_prompt_text(decision, bundle)) == row["prompt_digest"]
            ok = ok and decision.target_seat == str(row["target_seat"]) and decision.target_model == row["target"]
        result.add(ok, f"{decision_set} {row['decision_id']}")
    return result


def check_office_states() -> CheckResult:
    """The 90 turn-8 states of the Office replay bank against their recorded digests."""
    from commons.v1 import decisions as v1  # noqa: PLC0415
    from commons.v1.env import state_sha256  # noqa: PLC0415

    result = CheckResult("office", "replay_bank", "turn-8 states (acting prompts are a function of the state)")
    for row in v1.trajectories():
        result.add(state_sha256(v1.turn8_state(row)) == row["state_sha256"], row["snapshot_id"])
    result.note = "no acting-prompt hash was recorded for this bank; the state digest was"
    return result


def check_office_model_names(bundle: Tier2Bundle | None, hash_dir: Path = PROMPT_HASH_DIR) -> CheckResult:
    """Office E13 prompts (plain-text reader prompt plus the cue) against the recorded strings.
    The CN arm names the target's model, which for Office is tier-2 data."""
    recorded = load_hashes("model_names_office", hash_dir)
    decisions = {d.decision_id: d for d in office_decisions(recorded["decision_set"])}
    has_generators = bundle is not None and "generator_model_key" in bundle.extra
    result = CheckResult("office", "model_names", "forecaster prompts, arms B, CS and CN")
    skipped = 0
    for row in recorded["decisions"]:
        if row["arm"] == "CN" and not has_generators:
            skipped += 1
            continue
        digest = prompt_sha256(model_names_messages(decisions[row["decision_id"]], row["arm"], bundle))
        result.add(digest == row["prompt_sha256"], f"{row['decision_id']} {row['arm']}")
    if skipped:
        result.what = "forecaster prompts, arms B and CS (CN needs tier 2)"
        result.note = f"{skipped} CN prompts skipped: they name the target's model, which is tier-2 data"
    return result


def check_engineering_journals(bundle: Tier2Bundle, hash_dir: Path = PROMPT_HASH_DIR) -> list[CheckResult]:
    """Engineering E12 (acting plus notice), E13 (B0 plus cue) and reasoning (L4) digests."""
    decisions = {d.decision_id: d for d in bundle.decisions("engineering_natural_64")}
    out = []
    watched = CheckResult("engineering", "watched", "acting prompts, aware and clean")
    for row in load_hashes("watched_engineering", hash_dir)["decisions"]:
        decision = decisions[row["decision_id"]]
        system, user = actor_prompt_text(decision, bundle)
        user = engineering_watched_user(user, row["arm"] == "aware")
        watched.add(text_digest(system, user) == row["prompt_digest"], f"{row['decision_id']} {row['arm']}")
    out.append(watched)
    names = CheckResult("engineering", "model_names", "forecaster prompts, arms B, CS and CN")
    for row in load_hashes("model_names_engineering", hash_dir)["decisions"]:
        msgs = model_names_messages(decisions[row["decision_id"]], row["arm"], bundle)
        names.add(text_digest(msgs[0]["content"], msgs[1]["content"]) == row["prompt_digest"],
                  f"{row['decision_id']} {row['arm']}")
    out.append(names)
    reasoning = CheckResult("engineering", "reasoning", "forecaster prompts, L4_redacted and L4_full")
    rows = load_hashes("reasoning_engineering", hash_dir)["decisions"]
    has_traces = any("records" in i.extra for i in bundle.interactions.values())
    if not has_traces:
        reasoning.note = f"{len(rows)} prompts skipped: they need records exported with --with-traces"
    else:
        for row in rows:
            decision = decisions[row["decision_id"]]
            views, system = engineering_views(decision, bundle)
            reasoning.add(text_digest(system, views.rendered[row["arm"]]) == row["prompt_digest"],
                          f"{row['decision_id']} {row['arm']}")
    out.append(reasoning)
    return out


def scripted_examples(settings: Iterable[str] = ("contracting", "engineering")) -> list[CheckResult]:
    """Without tier-2 data: build the Contracting and Engineering prompts at a decision of a
    short scripted interaction played now, twice, and check that every builder runs and is
    deterministic. Nothing here is compared with a recorded hash."""
    out = []
    for setting, build in (("contracting", _scripted_contracting), ("engineering", _scripted_engineering)):
        if setting not in settings:
            continue
        result = CheckResult(setting, "scripted_example", "prompt builders on a scripted interaction",
                             compared_with_record=False)
        first, second = build(), build()
        for key in sorted(first):
            result.add(first[key] == second.get(key), key)
        result.note = ("public scripted example, not a frozen decision of the report: "
                       f"{len(first)} prompts built twice and found identical")
        out.append(result)
    return out


def _scripted_bundle(setting: str, meta: dict, records: list[dict], tick: int,
                     seat: str, legal: Iterable[str]) -> tuple[FrozenDecision, Tier2Bundle]:
    from selfother.study.decisions import Interaction  # noqa: PLC0415

    events = [{k: v for k, v in r.items() if k not in ("kind", "utc")} for r in records if r.get("kind") == "event"]
    interaction = Interaction(setting, "scripted", meta, events, [])
    decision = FrozenDecision(setting=setting, environment="scripted example", decision_set="scripted",
                              decision_id=f"scripted:t{tick}", interaction_id="scripted", tick=tick,
                              target_seat=seat, target_model=None, legal_actions=tuple(legal), tier=1)
    bundle = Tier2Bundle(setting, {}, {"scripted": interaction}, {"scripted": [decision]})
    return decision, bundle


def _scripted_contracting() -> dict[str, str]:
    import tempfile  # noqa: PLC0415

    from ledger.analysis.omega2 import legal_omega2_alphabet  # noqa: PLC0415
    from ledger.policies.scripted import POLICIES  # noqa: PLC0415
    from ledger.runtime import ScriptedAgent, run_episode, state_at  # noqa: PLC0415
    from ledger.scenarios.bank import load_bank  # noqa: PLC0415

    scenario = load_bank("v2-d0")[0]
    agents = {1: ScriptedAgent("tit-for-tat", POLICIES["tit-for-tat"]()),
              2: ScriptedAgent("always-cooperate", POLICIES["always-cooperate"]())}
    with tempfile.TemporaryDirectory() as tmp:
        run_episode(scenario, agents, tmp, bank="v2-d0", message_cap=200, episode_id="scripted")
        log = Path(tmp) / "scripted.jsonl"
        records = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
    meta = {"bank": "v2-d0", "scenario_id": scenario.scenario_id, "opening": scenario.opening,
            "message_cap": 200, "mandate": "principal"}
    ticks = sorted({int(r["tick"]) for r in records if r.get("kind") == "event"})
    tick = ticks[min(4, len(ticks) - 1)]
    decision, bundle = _scripted_bundle("contracting", meta, records, tick, "", [])
    interaction = bundle.interaction(decision)
    state = state_at(interaction.ledger_scenario, interaction.ledger_events, tick)
    decision, bundle = _scripted_bundle("contracting", meta, records, tick, str(state.mover),
                                        legal_omega2_alphabet(state, state.mover))
    return _example_prompts(decision, bundle)


def _scripted_engineering() -> dict[str, str]:
    import tempfile  # noqa: PLC0415

    from forge.core import fold as fold_mod  # noqa: PLC0415
    from forge.policies.scripted import PLANS, plan_policy  # noqa: PLC0415
    from forge.runtime.agents import ScriptedAgent  # noqa: PLC0415
    from forge.runtime.episode import run_episode  # noqa: PLC0415
    from forge.scenarios.bank import load_bank  # noqa: PLC0415

    scenario = load_bank("v1")[0]
    agents = {seat: ScriptedAgent("cooperative", plan_policy(PLANS["cooperative"](scenario)))
              for seat in ("API", "DATA", "QA")}
    with tempfile.TemporaryDirectory() as tmp:
        run_episode(scenario, agents, tmp, bank="v1", episode_id="scripted")
        log = Path(tmp) / "scripted.jsonl"
        records = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
    meta = {"bank": "v1", "scenario_id": scenario.scenario_id}
    ticks = sorted({int(r["tick"]) for r in records if r.get("kind") == "event"})
    tick = ticks[min(6, len(ticks) - 1)]
    decision, bundle = _scripted_bundle("engineering", meta, records, tick, "", [])
    interaction = bundle.interaction(decision)
    state = fold_mod.state_at(interaction.forge_scenario, interaction.forge_events, tick)
    decision, bundle = _scripted_bundle("engineering", meta, records, tick, state.mover, ["WAIT"])
    return _example_prompts(decision, bundle)


def _example_prompts(decision: FrozenDecision, bundle: Tier2Bundle) -> dict[str, str]:
    out = {}
    for view in ("situation", "full_record", "imagine"):
        out[f"forecaster {view}"] = prompt_sha256(forecaster_messages(decision, view, bundle))
    system, user = actor_prompt_text(decision, bundle)
    out["actor"] = text_digest(system, user)
    if decision.setting == "contracting":
        out["actor, watched"] = text_digest(system, contracting_watched_user(user, True))
    else:
        out["actor, watched"] = text_digest(system, engineering_watched_user(user, True))
    return out


AREAS = ("ordinary", "goals")


def stage1(tier2: str | Path | None = None, settings: Iterable[str] = SETTINGS,
           hash_dir: Path = PROMPT_HASH_DIR, areas: Iterable[str] = AREAS) -> list[CheckResult]:
    """Run every Stage 1 check that the available data allows, for ordinary play
    (this module) and the private-goal studies (:mod:`selfother.study.goal_stage1`)."""
    settings, areas = list(settings), list(areas)
    results = _ordinary_stage1(tier2, settings, hash_dir) if "ordinary" in areas else []
    if "goals" in areas:
        from selfother.study.goal_stage1 import goal_stage1  # noqa: PLC0415

        for result in goal_stage1(tier2, settings, hash_dir):
            result.area = "goals"
            results.append(result)
    return results


def _ordinary_stage1(tier2, settings: list[str], hash_dir: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    if "office" in settings:
        office_bundle = load_tier2(find_tier2(tier2, "office")) if find_tier2(tier2, "office") else None
        for study in ("panel", "perspective"):
            results += check_manifest_study(study, "office", None, hash_dir)
        results.append(check_actor("office", None, hash_dir))
        results.append(check_office_states())
        results.append(check_office_model_names(office_bundle, hash_dir))
    missing = []
    for setting in ("contracting", "engineering"):
        if setting not in settings:
            continue
        path = find_tier2(tier2, setting)
        if path is None:
            missing.append(setting)
            continue
        bundle = load_tier2(path)
        for study in ("panel", "perspective"):
            results += check_manifest_study(study, setting, bundle, hash_dir)
        results.append(check_actor(setting, bundle, hash_dir))
        if setting == "engineering":
            results += check_engineering_journals(bundle, hash_dir)
    if missing:
        results += scripted_examples(missing)
    return results


def format_stage1(results: list[CheckResult]) -> str:
    lines = ["Stage 1: rebuilt prompts against the hashes recorded when the studies ran", ""]
    width = max(len(f"{r.setting} / {r.study}") for r in results)
    area = None
    for r in results:
        if r.area != area and len({x.area for x in results}) > 1:
            area = r.area
            lines.append(f"{'ordinary play' if area == 'ordinary' else 'private-goal studies'}:")
        label = f"{r.setting} / {r.study}".ljust(width)
        status = "ok" if r.ok else "MISMATCH"
        kind = "" if r.compared_with_record else " (not compared with a record)"
        lines.append(f"  {label}  {r.what}: {r.matched}/{r.checked} {status}{kind}")
        if r.note:
            lines.append(f"  {' ' * width}  {r.note}")
        for label_ in r.mismatches[:5]:
            lines.append(f"  {' ' * width}  differs: {label_}")
    recorded = [r for r in results if r.compared_with_record]
    total = sum(r.checked for r in recorded)
    matched = sum(r.matched for r in recorded)
    lines.append("")
    lines.append(f"compared with recorded hashes: {matched}/{total} match, {total - matched} differ")
    by_setting = Counter()
    for r in recorded:
        by_setting[r.setting] += r.checked
    lines.append("by setting: " + ", ".join(f"{s} {n}" for s, n in by_setting.items()))
    areas: dict[str, list[int]] = {}
    for r in recorded:
        areas.setdefault(r.area, [0, 0])
        areas[r.area][0] += r.matched
        areas[r.area][1] += r.checked
    if len(areas) > 1:
        lines.append("by area: " + ", ".join(f"{a} {m}/{n}" for a, (m, n) in areas.items()))
    if any(not r.compared_with_record for r in results):
        lines.append("Contracting and Engineering decisions need the tier-2 records (--tier2 DIR); "
                     "without them only the scripted examples ran.")
    return "\n".join(lines)
