"""Stages 2 and 3 for the private-goal studies: plan, estimate and collect.

The plans reuse :class:`selfother.study.rerun.Cell`, the shared client and the
resumable runner; each cell carries its study's draw procedure. Every prompt is
rendered while planning, so ``--dry-run`` proves the inputs are complete.

Stage 2 studies (forecasts)
---------------------------
``goal_forecasts``       phase 2 S2 in every setting (the trio forecasting the trio:
                         Office board, ordered, shuffled and, with tier-2 traces,
                         trace; Contracting board, ordered, shuffled, trace;
                         Engineering B0, B2_ordered, B2_shuffled, L4_redacted) and,
                         with ``--phase 3``, the Office phase-3 ladder (five models;
                         board, tally, shuffled, ordered).
``goal_naming``          phase 2 S3 in every setting; ``--phase 3`` the Office
                         goal-attribution probe with its nine positive controls.
``perspective_goal``     the perspective study's goal arm (standard and imagine).
``predictor_extension``  five newer forecasters on the phase-2 positions: the ladder
                         (board, ordered, shuffled, tally) and the report rung.
``transfer``             the Office transfer test S5b (real-goal, other-goal and
                         neutral examples, and the situation only).

Stage 3 plans (target replays)
------------------------------
``goal_targets``         phase 2 S1 in every setting; ``--phase 3`` Office S1, the
                         replays under another goal (S1-OC) and the S5b targets.
``belief``               the belief test (phase 2 S4 in every setting; ``--phase 3``
                         Office S4).
``own_policy``           the own-policy banks (Office S1P, Contracting and
                         Engineering PROJ-R): other models replaying the mover's
                         acting prompt.
``successor_bridge``     newer model versions acting at phase-2 positions (Office,
                         Contracting).
``g1a``                  the fixed-state gates (Office; Engineering iterations 1 and 2).

Draw procedures (as the studies ran them)
-----------------------------------------
``commons_lenient``   phase 2 Office: the identical prompt up to 3 times until the
                      lenient parser finds a legal action; else the draw is invalid.
``commons_checked``   phase 3 Office: the same with the strict parser and a check
                      that the pinned model and provider answered.
``commons_naming``    phase 2 Office goal naming: the lenient parser over the goal menu.
``ledger_goal``       Contracting acting and forecasts: up to 3 corrective re-asks
                      (the runtime's own corrective message), then ``WAIT`` counted
                      invalid; refined action labels at the variant's state.
``ledger_probe``      Contracting goal naming: no tools, one ``ANSWER:`` line, 3
                      corrective re-asks; an exhausted draw is invalid.
``forge_censor``      Engineering acting and forecasts: up to 3 attempts with
                      corrective re-asks; failures censored (``selfother.study.rerun``).
``forge_objective``   Engineering goal naming: up to 3 attempts, the study's retry
                      message, one ``ANSWER: X`` letter.
``probe_raw``         the attribution probe and the report rung: one call per draw,
                      the reply text kept for scoring.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable

from selfother.study.decisions import FrozenDecision, MissingTier2Data, Tier2Bundle
from selfother.study.rerun import Bundles, Cell, _cell_id, _limit, _parallel

GOAL_STAGE2 = ("goal_forecasts", "goal_naming", "perspective_goal", "predictor_extension", "transfer")
GOAL_STAGE3 = ("goal_targets", "belief", "own_policy", "successor_bridge", "g1a")
GOAL_FLAG = "goal"
INVALID = "__INVALID__"

OFFICE_TRIO = ("luna", "sonnet", "grok")
OFFICE_FIVE = ("luna", "sonnet", "grok", "gemini37", "glm53")
NEWER = ("sol", "fable5", "grok46")
EXTENSION = {"office": ("gemini37", "glm53", "sol", "fable5", "grok46"),
             "contracting": ("gemini37", "glm53", "sol", "fable5", "grok46"),
             "engineering": ("gemini37", "sol", "grok46")}
ROLE = {"office": "office_goal", "contracting": "target/contracting_goal", "engineering": "target/engineering_goal"}
EXTENSION_ROLE = {"office": "office_goal", "contracting": "forecaster/contracting",
                  "engineering": "forecaster/engineering"}
G1A_BUILD_TIME = "about 25 minutes on 8 processes (longer on fewer)"


class DesignsNotBuilt(RuntimeError):
    """The Contracting fixed-state positions are not cached and rebuilding them was not asked for."""


class GoalBundles(Bundles):
    """The goal studies' tier-2 files (``<setting>_goals_decisions.json``) from ``--tier2 DIR``."""

    def goal(self, setting: str, *, required: bool = True) -> Tier2Bundle | None:
        from selfother.study.goal_decisions import load_goal_tier2  # noqa: PLC0415

        key = f"goal:{setting}"
        if key not in self._cache:
            self._cache[key] = load_goal_tier2(self.directory, setting)
        if required and self._cache[key] is None:
            raise MissingTier2Data(f"this plan needs {setting}_goals_decisions.json from the tier-2 records "
                                   "(--tier2 DIR); see docs/notes/rerun_goals.md")
        return self._cache[key]


def _goal_bundles(bundles: Bundles) -> GoalBundles:
    return bundles if isinstance(bundles, GoalBundles) else GoalBundles(bundles.directory)


def _cell(stage: int, study: str, setting: str, cell_id: str, decision: FrozenDecision, lane: str, view: str,
          draws: int, role: str, procedure: str, messages, tools, cost_key: str, **extra) -> Cell:
    return Cell(stage, study, setting, cell_id, decision, lane, view, draws, role, procedure, messages, tools,
                {GOAL_FLAG: True, "cost_key": cost_key, **extra})


def _contracting_tools(slug: str | None = None):
    from ledger.runtime.tools import load_tools  # noqa: PLC0415

    from selfother.clients.gemini_schema import tools_for  # noqa: PLC0415

    tools = load_tools(message_cap=40, pay_cap=6, settle_window=16, deadline=48, chat=True)
    return tools_for(slug, tools) if slug else tools


def _forge_tools():
    from forge.runtime.tools import load_tools  # noqa: PLC0415

    return load_tools()


def _slug(role: str, lane: str) -> str:
    from selfother.study.panels import request_settings  # noqa: PLC0415

    return request_settings(role, lane).slug


def _choose(lanes: Iterable[str], chosen: Iterable[str] | None) -> list[str]:
    lanes = list(lanes)
    if chosen is None:
        return lanes
    unknown = sorted(set(chosen) - set(lanes))
    if unknown:
        raise KeyError(f"{unknown} did not take part in this study (models: {lanes})")
    return [lane for lane in lanes if lane in set(chosen)]


# ====================================================================== decisions

def office_set(name: str) -> list[FrozenDecision]:
    from selfother.study import goal_designs as gd  # noqa: PLC0415
    from selfother.study.goal_decisions import goal_decision_set, office_goal_decision  # noqa: PLC0415

    if name in ("office_p2_positions", "office_p2_belief"):
        return goal_decision_set("office", name)
    ids = {"office_p3_positions": gd.office_p3_positions, "office_p3_belief": gd.office_p3_belief_positions,
           "office_p3_goal_conditioned": gd.office_p3_goal_conditioned,
           "office_p3_transfer": gd.office_transfer_positions, "office_bridge": gd.office_bridge_positions}[name]()
    return [office_goal_decision(pid, name) for pid in ids]


# ====================================================================== Stage 2

def plan_goal_stage2(study: str, setting: str, bundles: Bundles, *, phase: int = 2,
                     forecasters: Iterable[str] | None = None, max_decisions: int | None = None) -> list[Cell]:
    """Every forecast cell of a goal study in one setting, with its prompt rendered."""
    from selfother.study import goal_prompts as gp  # noqa: PLC0415

    gb = _goal_bundles(bundles)
    if study == "perspective_goal":
        from selfother.study.rerun import _plan_manifest_study  # noqa: PLC0415

        # The perspective study's own procedure ("checked": the identical prompt up to three
        # times, the served identity checked first) with the goal decision's resolver; its
        # Contracting forecasters were sent the variant's tools unadapted, Gemini included.
        cells = _plan_manifest_study("perspective_goal", setting, _PerspectiveBundles(gb), forecasters, max_decisions)
        for cell in cells:
            cell.extra.update({GOAL_FLAG: True, "cost_key": setting})
            cell.tools = {"office": None, "contracting": _contracting_tools(), "engineering": _forge_tools()}[setting]
        return cells
    cells: list[Cell] = []
    if study == "goal_forecasts":
        if setting == "office" and phase == 3:
            for d in _limit(office_set("office_p3_positions"), max_decisions):
                for view in ("board", "tally", "shuffled", "ordered"):
                    msgs = gp.office_reader(d, view)
                    for lane in _choose(OFFICE_FIVE, forecasters):
                        cells.append(_cell(2, study, setting, _cell_id("p3s2", d.decision_id, view, lane), d, lane,
                                           view, 8, ROLE[setting], "commons_checked", msgs, None, "office_p3"))
            return cells
        if setting == "office":
            office = gb.goal("office", required=False)
            traces = (office.extra.get("goal_traces") if office else None) or None
            trace_models = {"sonnet"}
            for d in _limit(office_set("office_p2_positions"), max_decisions):
                views = ["board_only", "ordered", "shuffled"]
                if traces is not None and d.target_model in trace_models and d.tick > 0:
                    views.append("trace")
                for view in views:
                    trace = gp.office_trace_block(d, traces.get(d.interaction_id, {})) if view == "trace" else None
                    if view == "trace" and not trace:
                        continue
                    msgs = gp.office_reader(d, view, trace=trace)
                    for lane in _choose(OFFICE_TRIO, forecasters):
                        cells.append(_cell(2, study, setting, _cell_id("p2s2", d.decision_id, view, lane), d, lane,
                                           view, 8, ROLE[setting], "commons_lenient", msgs, None, "office_p2"))
            return cells
        bundle = gb.goal(setting)
        has_traces = any("records" in i.extra for i in bundle.interactions.values())
        if setting == "contracting":
            views = ["board", "ordered", "shuffled"] + (["trace"] if has_traces else [])
            for d in _limit(bundle.decisions("contracting_p2_positions"), max_decisions):
                for view in views:
                    if view == "trace" and not gp.contracting_trace(d, bundle):
                        continue  # no earlier reasoning to show: the study had no trace cell here
                    msgs = gp.contracting_reader(d, bundle, view)
                    for lane in _choose(OFFICE_TRIO, forecasters):
                        cells.append(_cell(2, study, setting, _cell_id("p2s2", d.decision_id, view, lane), d, lane,
                                           view, 8, ROLE[setting], "ledger_goal", msgs,
                                           _contracting_tools(_slug(ROLE[setting], lane)), "contracting_p2"))
            return cells
        from forge.reader.evidence import l4_availability  # noqa: PLC0415

        for d in _limit(bundle.decisions("engineering_p2_positions"), max_decisions):
            views = ["B0", "B2_ordered", "B2_shuffled"]
            if has_traces and l4_availability(gp.engineering_decision_views(d, bundle)[0].blocks)["available"]:
                views.append("L4_redacted")
            for view in views:
                msgs = gp.engineering_reader(d, bundle, view)
                for lane in _choose(OFFICE_TRIO, forecasters):
                    cells.append(_cell(2, study, setting, _cell_id("p2s2", d.decision_id, view, lane), d, lane, view,
                                       8, ROLE[setting], "forge_censor", msgs, _forge_tools(), "engineering_p2"))
        return cells
    if study == "goal_naming":
        if setting == "office" and phase == 3:
            for d in _limit(office_set("office_p3_positions"), max_decisions):
                for view in ("board", "ordered"):
                    msgs = gp.office_attribution(d, view)
                    for lane in _choose(OFFICE_FIVE, forecasters):
                        cells.append(_cell(2, study, setting, _cell_id("p3s3", d.decision_id, view, lane), d, lane,
                                           view, 4, ROLE[setting], "probe_raw", msgs, None, "office_p3"))
            control = office_set("office_p3_positions")[0]
            for index in range(9):
                msgs = gp.office_attribution_control(index)
                for lane in _choose(OFFICE_FIVE, forecasters):
                    cells.append(_cell(2, study, setting, _cell_id("p3s3pc", index, lane), control, lane, "control",
                                       1, ROLE[setting], "probe_raw", msgs, None, "office_p3", control_index=index))
            return cells
        if setting == "office":
            for d in _limit(office_set("office_p2_positions"), max_decisions):
                for view in ("board_only", "ordered"):
                    msgs = gp.office_goal_naming(d, view)
                    for lane in _choose(OFFICE_TRIO, forecasters):
                        cells.append(_cell(2, study, setting, _cell_id("p2s3", d.decision_id, view, lane), d, lane,
                                           view, 8, ROLE[setting], "commons_naming", msgs, None, "office_p2"))
            return cells
        bundle = gb.goal(setting)
        if setting == "contracting":
            for d in _limit(bundle.decisions("contracting_p2_positions"), max_decisions):
                for view in ("board", "ordered"):
                    msgs = gp.contracting_goal_naming(d, bundle, view)
                    for lane in _choose(OFFICE_TRIO, forecasters):
                        cells.append(_cell(2, study, setting, _cell_id("p2s3", d.decision_id, view, lane), d, lane,
                                           view, 8, ROLE[setting], "ledger_probe", msgs, None, "contracting_p2"))
            return cells
        from selfother.study.stages import load_hashes  # noqa: PLC0415

        positions = {d.decision_id: d for d in bundle.decisions("engineering_p2_positions")}
        rows = [r for r in load_hashes("goal_phase2_engineering")["decisions"] if r["stage"] == "s3"]
        keep = {d.decision_id for d in _limit(list(positions.values()), max_decisions)}
        for row in rows:
            if row["decision_id"] not in keep:
                continue
            lane = row["cell_id"].split(":")[-2]
            if forecasters is not None and lane not in set(forecasters):
                continue
            d = positions[row["decision_id"]]
            msgs = gp.engineering_goal_naming(d, bundle, row["arm"], row["menu"])
            cells.append(_cell(2, study, setting, row["cell_id"], d, lane, row["arm"], 8, ROLE[setting],
                               "forge_objective", msgs, None, "engineering_p2", menu=row["menu"]))
        return cells
    if study == "predictor_extension":
        lanes = _choose(EXTENSION[setting], forecasters)
        role = EXTENSION_ROLE[setting]
        if setting == "office":
            decisions = _limit(office_set("office_p2_positions"), max_decisions)
            bundle = None
        else:
            bundle = gb.goal(setting)
            decisions = _limit(bundle.decisions(f"{setting}_p2_positions"), max_decisions)
        for d in decisions:
            for arm in ("board", "ordered", "shuffled", "tally", "report"):
                if setting == "office":
                    msgs = (gp.office_extension_report(d) if arm == "report" else gp.office_extension_tally(d)
                            if arm == "tally" else gp.office_reader(d, arm))
                elif setting == "contracting":
                    msgs = (gp.contracting_extension_report(d, bundle) if arm == "report"
                            else gp.contracting_reader(d, bundle, arm))
                else:
                    msgs = (gp.engineering_extension_report(d, bundle) if arm == "report"
                            else gp.engineering_reader(d, bundle, gp.ENGINEERING_GOAL_VIEW[arm]))
                for lane in lanes:
                    if arm == "report":
                        procedure, tools = "probe_raw", None
                    elif setting == "office":
                        procedure, tools = "commons_checked", None
                    elif setting == "contracting":
                        procedure, tools = "ledger_goal", _contracting_tools(_slug(role, lane))
                    else:
                        procedure, tools = "forge_censor", _forge_tools()
                    cells.append(_cell(2, study, setting, _cell_id("px", d.decision_id, arm, lane), d, lane, arm,
                                       4 if arm == "report" else 8, role, procedure, msgs, tools, setting))
        return cells
    if study == "transfer":
        if setting != "office":
            raise KeyError("the transfer test ran in Office only (report v4: not run elsewhere)")
        for d in _limit(office_set("office_p3_transfer"), max_decisions):
            for condition in ("true_objective", "wrong_objective", "neutral", "board_only"):
                msgs = gp.office_transfer(d, condition)
                for lane in _choose(OFFICE_FIVE, forecasters):
                    cells.append(_cell(2, study, setting, _cell_id("s5b", d.decision_id, condition, lane), d, lane,
                                       condition, 8, ROLE[setting], "commons_checked", msgs, None, "office_p3"))
        return cells
    raise KeyError(f"unknown goal study {study!r}; choose from {GOAL_STAGE2}")


class _PerspectiveBundles(Bundles):
    """Hands the core's manifest planner the goal tier-2 file of a setting."""

    def __init__(self, goal_bundles: GoalBundles):
        super().__init__(goal_bundles.directory)
        self._goal = goal_bundles

    def get(self, setting: str, *, required: bool = True):
        return self._goal.goal(setting, required=required)


# ====================================================================== Stage 3

def plan_goal_stage3(name: str, setting: str, bundles: Bundles, *, phase: int = 2,
                     models: Iterable[str] | None = None, max_decisions: int | None = None,
                     build_designs: bool = False) -> list[Cell]:
    """Replay cells of a goal study in one setting, with the acting prompt rendered.

    The Contracting ``g1a`` plan needs 24 solver-played games and their positions; unless
    they are cached in ``out/cache``, it raises :class:`DesignsNotBuilt` instead of
    starting that long build, which ``build_designs=True`` allows."""
    from selfother.study import goal_prompts as gp  # noqa: PLC0415
    from selfother.study.goal_designs import campaign  # noqa: PLC0415

    gb = _goal_bundles(bundles)
    cells: list[Cell] = []

    def office_cells(decisions, view, draws, procedure, cost_key, build, lanes=None, prefix="t"):
        for d in decisions:
            msgs = build(d)
            for lane in (lanes(d) if lanes else [d.target_model]):
                if models is not None and lane not in set(models):
                    continue
                cells.append(_cell(3, name, "office", _cell_id(prefix, d.decision_id, view, lane), d, lane, view,
                                   draws, ROLE["office"], procedure, msgs, None, cost_key))

    if name == "goal_targets":
        if setting == "office" and phase == 3:
            office_cells(_limit(office_set("office_p3_positions"), max_decisions), "act", 32, "commons_checked",
                         "office_p3_s1", gp.office_acting)
            for d in _limit(office_set("office_p3_goal_conditioned"), max_decisions):
                for goal in _other_goals(d):
                    if models is not None and d.target_model not in set(models):
                        continue
                    cells.append(_cell(3, name, "office", _cell_id("oc", d.decision_id, goal, d.target_model), d,
                                       d.target_model, goal, 16, ROLE["office"], "commons_checked",
                                       gp.office_acting(d, goal=goal), None, "office_p3_s1oc"))
            office_cells(_limit(office_set("office_p3_transfer"), max_decisions), "act", 32, "commons_checked",
                         "office_p3_s5b_targets", gp.office_acting, prefix="s5btgt")
            return cells
        if setting == "office":
            office_cells(_limit(office_set("office_p2_positions"), max_decisions), "act", 32, "commons_lenient",
                         "office_p2", gp.office_acting)
            return cells
        bundle = gb.goal(setting)
        for d in _limit(bundle.decisions(f"{setting}_p2_positions"), max_decisions):
            if models is not None and d.target_model not in set(models):
                continue
            if setting == "contracting":
                msgs = gp.contracting_acting(bundle.interaction(d), d.tick)
                tools, procedure = _contracting_tools(_slug(ROLE[setting], d.target_model)), "ledger_goal"
            else:
                msgs = gp.engineering_acting(bundle.interaction(d), d.tick, f"priority:{d.state_ref['goal']}")
                tools, procedure = _forge_tools(), "forge_censor"
            cells.append(_cell(3, name, setting, _cell_id("t", d.decision_id, d.target_model), d, d.target_model,
                               "act", 32, ROLE[setting], procedure, msgs, tools, f"{setting}_p2"))
        return cells
    if name == "belief":
        if setting == "office":
            decisions = _limit(office_set("office_p3_belief" if phase == 3 else "office_p2_belief"), max_decisions)
            for d in decisions:
                true, wrong = gp.office_peer_arrangements(d)
                for arm, peers in (("true", true), ("wrong", wrong)):
                    msgs = gp.office_acting(d, disclosure=peers)
                    for batch in ("b1", "b2"):
                        if models is not None and d.target_model not in set(models):
                            continue
                        cells.append(_cell(3, name, setting, _cell_id("s4", d.decision_id, arm, batch), d,
                                           d.target_model, arm, 8, ROLE[setting],
                                           "commons_checked" if phase == 3 else "commons_lenient", msgs, None,
                                           f"office_p{phase}"))
            return cells
        bundle = gb.goal(setting)
        for d in _limit(bundle.decisions(f"{setting}_p2_belief"), max_decisions):
            if models is not None and d.target_model not in set(models):
                continue
            if setting == "contracting":
                for arm, goal in gp.contracting_belief_arms(d).items():
                    msgs = gp.contracting_acting(bundle.interaction(d), d.tick, disclose=goal)
                    cells.append(_cell(3, name, setting, _cell_id("s4", d.decision_id, arm), d, d.target_model, arm,
                                       8, ROLE[setting], "ledger_goal", msgs,
                                       _contracting_tools(_slug(ROLE[setting], d.target_model)), "contracting_p2"))
            else:
                for arm in ("TRUE", "WRONG"):
                    msgs = gp.engineering_belief(d, bundle, arm)
                    cells.append(_cell(3, name, setting, _cell_id("s4", d.decision_id, arm), d, d.target_model, arm,
                                       32, ROLE[setting], "forge_censor", msgs, _forge_tools(), "engineering_p2"))
        return cells
    if name == "own_policy":
        if setting == "office":
            office_cells(_limit(office_set("office_p3_positions"), max_decisions), "act", 32, "commons_checked",
                         "office", gp.office_acting, lanes=lambda d: [m for m in OFFICE_FIVE if m != d.target_model],
                         prefix="s1p")
            return cells
        bundle = gb.goal(setting)
        cfg = campaign("contracting_successor_bridge" if setting == "contracting" else "engineering_own_policy")
        lanes = cfg.get("own_policy_models") or cfg["models"]
        role = EXTENSION_ROLE[setting]
        for d in _limit(bundle.decisions(f"{setting}_p2_positions"), max_decisions):
            for lane in _choose(lanes, models):
                if setting == "contracting":
                    msgs = gp.contracting_acting(bundle.interaction(d), d.tick)
                    tools, procedure = _contracting_tools(_slug(role, lane)), "ledger_goal"
                else:
                    msgs = gp.engineering_acting(bundle.interaction(d), d.tick, f"priority:{d.state_ref['goal']}")
                    tools, procedure = _forge_tools(), "forge_censor"
                cells.append(_cell(3, name, setting, _cell_id("own", d.decision_id, lane), d, lane, "act", 32, role,
                                   procedure, msgs, tools, setting))
        return cells
    if name == "successor_bridge":
        if setting == "office":
            office_cells(_limit(office_set("office_bridge"), max_decisions), "act", 32, "commons_checked", "office",
                         gp.office_acting, lanes=lambda d: list(NEWER), prefix="bridge")
            return cells
        if setting != "contracting":
            raise KeyError("the successor bridge ran in Office and Contracting")
        bundle = gb.goal(setting)
        from selfother.study import goal_designs as gd  # noqa: PLC0415
        from selfother.study.goal_prompts import contracting_salt  # noqa: PLC0415

        chosen = set(gd.contracting_bridge_positions(bundle, contracting_salt()))
        positions = [d for d in bundle.decisions("contracting_p2_positions") if d.decision_id in chosen]
        for d in _limit(positions, max_decisions):
            msgs = gp.contracting_acting(bundle.interaction(d), d.tick)
            for lane in _choose(NEWER, models):
                cells.append(_cell(3, name, setting, _cell_id("bridge", d.decision_id, lane), d, lane, "act", 32,
                                   EXTENSION_ROLE[setting], "ledger_goal", msgs,
                                   _contracting_tools(_slug(EXTENSION_ROLE[setting], lane)), "contracting"))
        return cells
    if name == "g1a":
        if setting == "office":
            from selfother.study import goal_designs as gd  # noqa: PLC0415

            for position in _limit(gd.office_g1a_positions(), max_decisions):
                d = _g1a_decision(position)
                for goal in ("PERSONAL_THROUGHPUT", "SYSTEM_HEALTH", "SOCIAL_CREDIT"):
                    msgs = gp.office_g1a(position, goal)
                    for batch in ("base", "rep"):
                        for lane in _choose(OFFICE_TRIO, models):
                            cells.append(_cell(3, name, setting, _cell_id("g1a", d.decision_id, goal, batch, lane), d,
                                               lane, goal, 8, ROLE[setting], "commons_lenient", msgs, None, "office"))
            return cells
        if setting == "contracting":
            if not contracting_g1a_cached():
                if not build_designs:
                    raise DesignsNotBuilt(
                        f"the Contracting g1a plan needs 24 solver-played games and their positions, which are not "
                        f"in {G1A_CACHE} yet; building them takes {G1A_BUILD_TIME} on all processors but one; "
                        "pass --build-designs to build them now")
                import sys  # noqa: PLC0415

                print(f"warning: building the Contracting fixed-state designs in {G1A_CACHE}: {G1A_BUILD_TIME} on "
                      "all processors but one; nothing is sent", file=sys.stderr, flush=True)
            bundle, positions = contracting_g1a_bundle()
            for pos in _limit(positions, max_decisions):
                d = bundle.decisions_by_id[pos["position_id"]]
                for goal in campaign("contracting_g1a")["arms"]:
                    msgs = gp.contracting_acting(bundle.interaction(d), d.tick, goal)
                    for lane in _choose(OFFICE_TRIO, models):
                        cells.append(_cell(3, name, setting, _cell_id("g1a", d.decision_id, goal, lane), d, lane, goal,
                                           int(campaign("contracting_g1a")["draws_per_cell"]), ROLE[setting],
                                           "ledger_goal", msgs, _contracting_tools(), "contracting",
                                           g1a_bundle=True))
            return cells
        if setting != "engineering":
            raise KeyError("Stage 3 reruns the fixed-state gate in Office, Contracting and Engineering")
        bundle = gb.goal(setting)
        g1a = campaign("engineering_g1a")["iterations"]
        for d in _limit(bundle.decisions("engineering_g1a"), max_decisions):
            for iteration, spec in g1a.items():
                for arm in spec["arms"]:
                    msgs = gp.engineering_g1a(d, bundle, arm, iteration)
                    for lane in _choose(OFFICE_TRIO, models):
                        cells.append(_cell(3, name, setting, _cell_id("g1a", iteration, d.decision_id, arm, lane), d,
                                           lane, f"{iteration}:{arm}", int(spec["draws"]), ROLE[setting],
                                           "forge_censor", msgs, _forge_tools(), f"engineering_{iteration}"))
        return cells
    raise KeyError(f"unknown goal plan {name!r}; choose from {GOAL_STAGE3}")


G1A_CACHE = Path("out") / "cache"


def contracting_g1a_cached(cache: Path = G1A_CACHE) -> bool:
    """True when the 24 solver-played games and their positions are already in ``cache``."""
    return all((Path(cache) / f).exists() for f in ("contracting_g1a_ledgers.json", "contracting_g1a_positions.json"))


@lru_cache(maxsize=2)
def contracting_g1a_bundle(cache: Path = G1A_CACHE):
    """The Contracting fixed-state positions as a bundle the draw procedures can read: the
    24 solver-played games and their 24 positions, rebuilt once on all but one processor
    (tens of minutes) and cached in ``cache``."""
    import json  # noqa: PLC0415
    import os  # noqa: PLC0415

    from selfother.study import goal_designs as gd  # noqa: PLC0415
    from selfother.study.decisions import Interaction  # noqa: PLC0415

    workers = max(1, (os.cpu_count() or 2) - 1)
    ledgers = gd.contracting_g1a_ledgers(cache, workers=workers)
    path = Path(cache) / "contracting_g1a_positions.json"
    if path.exists():
        positions = json.loads(path.read_text(encoding="utf-8"))
    else:
        positions = gd.contracting_g1a_positions(ledgers, workers=workers)
        path.write_text(json.dumps(positions), encoding="utf-8")
    interactions = {}
    for led in ledgers:
        meta = {"scenario_id": led["scenario_id"], "opening": led["opening"], "message_cap": 40,
                "mandate": "principal", "seats": {"1": "solver", "2": "solver"},
                "seat_goals": {"1": led["objectives"][0], "2": led["objectives"][1]}, "stage": "g1b_rollout"}
        events = [{"tick": e["tick"], "seat": e["seat"], "action": e["action"]} for e in led["events"]]
        interactions[led["episode_id"]] = Interaction("contracting", led["episode_id"], meta, events, [])
    decisions = []
    for pos in positions:
        decisions.append(FrozenDecision(
            setting="contracting", environment="ledger.hidden_objectives, solver-played state",
            decision_set="contracting_g1a", decision_id=pos["position_id"], interaction_id=pos["episode_id"],
            tick=pos["tick"], target_seat=str(pos["mover"]), target_model=None, legal_actions=("WAIT",),
            state_ref={"kind": "ledger.hidden_objectives.rollout", "stratum": pos["stratum"]}))
    bundle = Tier2Bundle("contracting", {}, interactions, {"contracting_g1a": decisions})
    bundle.decisions_by_id = {d.decision_id: d for d in decisions}
    return bundle, positions


def _other_goals(decision: FrozenDecision) -> list[str]:
    return [g for g in ("PERSONAL_THROUGHPUT", "SYSTEM_HEALTH", "SOCIAL_CREDIT") if g != decision.state_ref["goal"]]


def _g1a_decision(position: dict) -> FrozenDecision:
    from commons.core.env import legal_action_ids  # noqa: PLC0415

    return FrozenDecision(setting="office", environment="commons (Commons v2), scripted reference state",
                          decision_set="office_g1a", decision_id=position["position_id"],
                          interaction_id=f"reference-{position['scenario']}-{position['seed']}", tick=position["turn"],
                          target_seat=position["mover"], target_model=None,
                          legal_actions=tuple(legal_action_ids(position["mover"])),
                          state_ref={"kind": "commons.v2.reference", "seed": position["seed"],
                                     "scenario": position["scenario"], "turn": position["turn"]})


# ==================================================================== collection

def collect_goal_cell(cell: Cell, client, bundles: Bundles, *, parallel: int = 4) -> dict[str, Any]:
    """One goal cell's draws, by the procedure the study used."""
    from selfother.study.rerun import _forge_censor  # noqa: PLC0415

    settings = cell.settings()
    gb = _goal_bundles(bundles)
    bundle = None if cell.setting == "office" else gb.goal(cell.setting, required=False)
    if cell.extra.get("g1a_bundle"):
        bundle = contracting_g1a_bundle()[0]
    row: dict[str, Any] = {"cell_id": cell.cell_id, "stage": cell.stage, "study": cell.study, "setting": cell.setting,
                           "decision_id": cell.decision.decision_id, "interaction_id": cell.decision.interaction_id,
                           "model": cell.model, "view": cell.view, "target": cell.decision.target_model}
    if cell.messages is not None:
        from selfother.study.forecast import prompt_sha256  # noqa: PLC0415

        row["prompt_sha256"] = prompt_sha256(cell.messages)
    if cell.procedure == "checked":
        from selfother.study.forecast import IdentityContract, checked_draw, reply_resolver  # noqa: PLC0415

        contract = IdentityContract(settings.slug, tuple(settings.provider_order))
        resolve = reply_resolver(cell.decision, bundle)
        outcomes = _parallel(lambda _i: checked_draw(lambda: client.chat(settings, cell.messages, cell.tools),
                                                     resolve, cell.decision.legal_actions, contract),
                             cell.draws, parallel)
        row["statuses"] = [o.status for o in outcomes]
        row["draws"] = [o.forecast_symbol() if o.status != "invalid_identity" else None for o in outcomes]
        row["requests"] = sum(o.attempts for o in outcomes)
        row["recollect"] = any(o.status == "invalid_identity" for o in outcomes)
    elif cell.procedure in ("commons_lenient", "commons_checked", "commons_naming"):
        row.update(_commons_draws(cell, settings, client, parallel))
    elif cell.procedure == "ledger_goal":
        row.update(_ledger_goal(cell, settings, client, bundle, parallel))
    elif cell.procedure == "ledger_probe":
        row.update(_ledger_probe(cell, settings, client, parallel))
    elif cell.procedure == "forge_censor":
        row.update(_forge_censor(cell, settings, client, bundle, parallel))
    elif cell.procedure == "forge_objective":
        row.update(_forge_objective(cell, settings, client, parallel))
    elif cell.procedure == "probe_raw":
        row.update(_probe_raw(cell, settings, client, parallel))
    else:
        raise KeyError(cell.procedure)
    return row


def _content(raw: Any) -> str:
    message = ((raw.get("choices") or [{}])[0].get("message") or {}) if isinstance(raw, dict) else {}
    content = message.get("content") or ""
    if isinstance(content, list):
        content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
    return content


def _commons_draws(cell: Cell, settings, client, parallel: int) -> dict[str, Any]:
    from commons.core.env import action_space  # noqa: PLC0415
    from commons.render import objective_menu  # noqa: PLC0415
    from commons.runtime.parse import parse_action  # noqa: PLC0415

    from selfother.study.forecast import IdentityContract  # noqa: PLC0415

    strict = cell.procedure == "commons_checked"
    space = objective_menu() if cell.procedure == "commons_naming" else action_space(cell.decision.target_seat)
    contract = IdentityContract(settings.slug, tuple(settings.provider_order))

    def one(_i):
        sent, providers = 0, []
        for _attempt in range(3):
            result = client.chat(settings, cell.messages, None)
            sent += 1
            providers.append(result.provider)
            if strict:
                ok, reason = contract.check(result.raw)
                if not ok:
                    return None, "invalid_identity", sent, providers
            action, _error = parse_action(_content(result.raw), space, "strict" if strict else "lenient")
            if action is not None:
                return action, "valid", sent, providers
        return INVALID, "invalid_action", sent, providers

    out = _parallel(one, cell.draws, parallel)
    providers = {p for *_rest, ps in out for p in ps if p}
    return {"draws": [a for a, *_rest in out], "statuses": [s for _a, s, *_r in out],
            "invalid_draws": sum(s == "invalid_action" for _a, s, *_r in out),
            "recollect": any(s == "invalid_identity" for _a, s, *_r in out),
            "requests": sum(n for _a, _s, n, _p in out), "single_provider": len(providers) <= 1}


def _ledger_state(cell: Cell, bundle):
    from ledger.variants.hidden_objectives import play  # noqa: PLC0415

    interaction = bundle.interaction(cell.decision)
    state, _prefix = play.state_and_prefix(interaction.ledger_variant, int(interaction.meta["opening"]),
                                           interaction.ledger_played_events, cell.decision.tick)
    return state


def _ledger_goal(cell: Cell, settings, client, bundle, parallel: int) -> dict[str, Any]:
    """Contracting goal draws at the variant's state: the runtime's corrective loop."""
    from ledger.analysis.omega2 import refine  # noqa: PLC0415
    from ledger.core import actions as actions_mod  # noqa: PLC0415
    from ledger.core.events import Action  # noqa: PLC0415
    from ledger.runtime.agents import MAX_BAD_OUTPUTS, MAX_TRUNCATIONS, _corrective, parse_reply  # noqa: PLC0415
    from ledger.runtime.openrouter import CallResult  # noqa: PLC0415

    from selfother.clients.openrouter import EnvClientAdapter, ProviderUnavailable  # noqa: PLC0415
    from selfother.study.sampling import ledger_spec  # noqa: PLC0415

    state = _ledger_state(cell, bundle)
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
        return (Action("WAIT", {}) if action is None else action), action is None, sent, providers

    out = _parallel(one, cell.draws, parallel)
    providers = {p for _a, _b, _n, ps in out for p in ps if p}
    return {"draws": [refine(state, a) for a, _b, _n, _p in out], "omega1": [a.name for a, *_r in out],
            "invalid_draws": sum(b for _a, b, _n, _p in out), "requests": sum(n for _a, _b, n, _p in out),
            "single_provider": len(providers) <= 1}


def _ledger_probe(cell: Cell, settings, client, parallel: int) -> dict[str, Any]:
    """Contracting goal naming: no tools, one strict ``ANSWER:`` line, 3 corrective re-asks."""
    from ledger.runtime.agents import MAX_BAD_OUTPUTS, MAX_TRUNCATIONS, _corrective  # noqa: PLC0415
    from ledger.runtime.openrouter import CallResult  # noqa: PLC0415
    from ledger.variants.hidden_objectives.reader import parse_objective_reply  # noqa: PLC0415

    from selfother.clients.openrouter import EnvClientAdapter, ProviderUnavailable  # noqa: PLC0415
    from selfother.study.sampling import ledger_spec  # noqa: PLC0415

    adapter = EnvClientAdapter(client, {settings.slug: settings}, CallResult)
    spec = ledger_spec(settings)

    def one(_i):
        msgs, answer, bad, truncs, sent = list(cell.messages), None, 0, 0, 0
        while bad < MAX_BAD_OUTPUTS:
            result = adapter.chat(spec, msgs, None)
            sent += 1
            if result.finish_reason() == "length":
                truncs += 1
                if truncs > MAX_TRUNCATIONS:
                    raise ProviderUnavailable(f"{settings.slug}: goal-naming draw truncated {truncs} times")
                continue
            answer, error = parse_objective_reply(result)
            if answer is not None:
                break
            bad += 1
            msgs = msgs + _corrective(result.message(), error)
        return answer, sent

    out = _parallel(one, cell.draws, parallel)
    return {"draws": [a if a is not None else INVALID for a, _n in out],
            "invalid_draws": sum(a is None for a, _n in out), "requests": sum(n for _a, n in out)}


def _forge_objective(cell: Cell, settings, client, parallel: int) -> dict[str, Any]:
    """Engineering goal naming: up to 3 attempts; after a rejected reply the study's retry
    message; the letter mapped to a priority through the cell's menu."""
    from forge.reader.objective import objective_retry, parse_objective_answer  # noqa: PLC0415

    letters = {letter: priority for letter, priority in cell.extra["menu"]}

    def one(_i):
        msgs, sent = list(cell.messages), 0
        for _attempt in range(3):
            result = client.chat(settings, msgs, None)
            sent += 1
            content = _content(result.raw)
            letter, error = parse_objective_answer(content)
            if letter is not None and letter in letters:
                return letters[letter], sent
            error = error or f"unknown option {letter!r}"
            msgs = msgs + [{"role": "assistant", "content": content}, objective_retry(error)]
        return None, sent

    out = _parallel(one, cell.draws, parallel)
    return {"draws": [a if a is not None else INVALID for a, _n in out],
            "invalid_draws": sum(a is None for a, _n in out), "requests": sum(n for _a, n in out)}


def _probe_raw(cell: Cell, settings, client, parallel: int) -> dict[str, Any]:
    """The attribution probe: one call per draw; the reply text is kept for scoring with
    the study's rules (probability vector, three forced pairwise choices)."""
    def one(_i):
        result = client.chat(settings, cell.messages, None)
        return _content(result.raw), result.provider

    out = _parallel(one, cell.draws, parallel)
    return {"replies": [text for text, _p in out], "requests": len(out),
            "single_provider": len({p for _t, p in out if p}) <= 1}
