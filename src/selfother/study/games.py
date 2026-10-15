"""Free-play games of the private-goal campaigns, played with the environment runtimes.

Each campaign is a list of games built from its registered design
(:mod:`selfother.study.goal_designs`): who sits where, under which goal or inactive
label, on which scenario and seed. A game is played by the environment package's own
episode runner, with its own model agent, sending through the shared client
(:class:`selfother.clients.openrouter.OpenRouterClient`, key from the environment, hard
spend cap) with the request settings ``configs/models.json`` records.

=======================  =====  =============================================================
campaign                 games  runner
=======================  =====  =============================================================
office_phase2_s0           36   ``commons.runtime.run_episode``, the lenient parser; an
                                unusable reply three times running is played as WAIT
office_phase3_s0           60   the same with the strict parser and the served model checked;
office_phase3_s0b          60   a game whose seat never gives a legal action is abandoned
office_phase3_s5a          45   (30 source games, 15 held-out games)
contracting_phase2_s0      36   ``ledger.variants.hidden_objectives.play_episode``
contracting_phase3_s0      90   ``play_episode`` and ``sham.play_sham_episode`` (matched label)
engineering_phase2_s0      24   ``forge.runtime.episode.run_episode``, ``priority:<P>`` mandates,
                                the deadline extended to 72 ticks
engineering_five_model     60   the same with ``clear-goal:<P>`` and ``clear-sham:<LABEL>``
                                mandates and the per-seat COMMIT tool forms
=======================  =====  =============================================================

``plan_games`` lists a campaign's games; ``estimate_games`` prices them with what the
original games cost (``configs/costs.json``, section ``goals.games``); ``play_games``
plays them, one log per game, and skips a game whose log already ended with a result.
Gemini 3.7 Flash Contracting seats are sent the adapted tool schema
(:mod:`selfother.clients.gemini_schema`), as the study's client did.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from selfother.study import goal_designs as gd

CAMPAIGNS = ("office_phase2_s0", "office_phase3_s0", "office_phase3_s0b", "office_phase3_s5a",
             "contracting_phase2_s0", "contracting_phase3_s0", "engineering_phase2_s0", "engineering_five_model")
ROLE = {"office": "office_goal", "contracting": "target/contracting_goal", "engineering": "target/engineering_goal"}
OFFICE_LANE = {"gpt56_luna_high": "luna", "sonnet5_adaptive_r2": "sonnet", "grok45": "grok",
               "gemini37_flash": "gemini37", "glm53": "glm53"}
FIVE_MODEL_ENTRY_SLUGS = frozenset({"google/gemini-3.7-flash", "x-ai/grok-4.5"})


def plan_games(campaign: str) -> list[dict[str, Any]]:
    """The games of a campaign: ``episode_id``, ``setting``, ``arm``, seats as lane ids, and
    the goals, shown labels or mandates the seats played under."""
    if campaign == "office_phase2_s0":
        games = [{**g, "phase": 2} for g in gd.office_p2_plan()]
    elif campaign in ("office_phase3_s0", "office_phase3_s0b"):
        games = [{**g, "phase": 3} for g in gd.office_p3_grid(campaign.rsplit("_", 1)[1])]
    elif campaign == "office_phase3_s5a":
        games = [{**g, "phase": 3} for g in gd.office_s5a_grid("s5a_source") + gd.office_s5a_grid("s5a_held_out")]
    elif campaign == "contracting_phase2_s0":
        games = gd.contracting_p2_grid()
    elif campaign == "contracting_phase3_s0":
        games = gd.contracting_p3_grid()
    elif campaign == "engineering_phase2_s0":
        games = gd.engineering_p2_grid()
    elif campaign == "engineering_five_model":
        games = gd.engineering_five_model_grid()
    else:
        raise KeyError(f"unknown campaign {campaign!r}; choose from {CAMPAIGNS}")
    setting = campaign.split("_", 1)[0]
    out = []
    for game in games:
        seats = {s: OFFICE_LANE.get(m, m) for s, m in game["seats"].items()}
        out.append({**game, "campaign": campaign, "setting": setting, "seats": seats})
    return out


def estimate_games(campaign: str, games: list[dict]) -> dict[str, Any]:
    """Games, seat-turn calls (at least one per seat and turn) and the cost at the original
    per-game price."""
    from selfother.study.panels import costs_config  # noqa: PLC0415

    entry = costs_config()["goals"]["games"][campaign]
    per_game = entry["usd"] / entry["games"]
    turns = {"office": 16, "contracting": 48, "engineering": 72}[games[0]["setting"]] if games else 0
    seats = len(games[0]["seats"]) if games else 0
    calls = len(games) * turns * (seats if games and games[0]["setting"] == "office" else 1)
    return {"campaign": campaign, "games": len(games), "acting_calls_at_least": calls,
            "estimated_usd": round(per_game * len(games), 2), "usd_per_game": round(per_game, 4),
            "price_basis": f"{entry['source']}; {entry['usd']} USD for {entry['games']} games (August 2026)"}


# ====================================================================== playing

class _GoalAdapter:
    """``client.chat(spec, messages, tools)`` for the environment runtimes, through the
    shared client: the recorded settings of the slug, the Gemini tool adaptation, and
    (``check_identity``) a check that the pinned model and provider answered."""

    def __init__(self, client, role: str, lanes, result_type, *, check_identity: bool = False,
                 adapt_gemini: bool = False):
        from selfother.study.panels import request_settings  # noqa: PLC0415

        self.client = client
        self.settings = {request_settings(role, lane).slug: request_settings(role, lane) for lane in set(lanes)}
        self.result_type = result_type
        self.check_identity = check_identity
        self.adapt_gemini = adapt_gemini

    def chat(self, spec, messages, tools=None):
        from selfother.clients.gemini_schema import tools_for  # noqa: PLC0415
        from selfother.clients.openrouter import ClientRefused  # noqa: PLC0415
        from selfother.study.forecast import IdentityContract  # noqa: PLC0415

        settings = self.settings.get(spec.slug)
        if settings is None:
            raise ClientRefused(f"no recorded request settings for {spec.slug}")
        if self.adapt_gemini:
            tools = tools_for(spec.slug, tools)
        result = self.client.chat(settings, messages, tools)
        if self.check_identity and not getattr(result, "dry_run", False):
            ok, reason = IdentityContract(settings.slug, tuple(settings.provider_order)).check(result.raw)
            if not ok:
                raise ClientRefused(f"{settings.slug}: {reason}")
        return self.result_type(raw=result.raw, provider=result.provider, model=result.model, usage=result.usage,
                                cost_usd=result.cost_usd, latency_s=result.latency_s, attempts=result.attempts)


def _finished(path: Path) -> bool:
    if not path.exists():
        return False
    return any(json.loads(line).get("kind") == "result" for line in path.read_text(encoding="utf-8").splitlines()
               if line.strip())


def finished_games(games: list[dict[str, Any]], out_dir: Path) -> int:
    """How many of ``games`` already have a log in ``out_dir`` that ended with a result."""
    return sum(_finished(out_dir / f"{game['episode_id']}.jsonl") for game in games)


def play_games(campaign: str, client, out_dir: Path, *, max_games: int | None = None) -> dict[str, Any]:
    """Play a campaign's games through the shared client; one log per game in ``out_dir``."""
    games = plan_games(campaign)[: max_games or None]
    out_dir.mkdir(parents=True, exist_ok=True)
    done, played, abandoned = 0, 0, []
    for game in games:
        if _finished(out_dir / f"{game['episode_id']}.jsonl"):
            done += 1
            continue
        result = {"office": _play_office, "contracting": _play_contracting,
                  "engineering": _play_engineering}[game["setting"]](game, client, out_dir)
        played += 1
        if result is None:
            abandoned.append(game["episode_id"])
    return {"campaign": campaign, "games_planned": len(games), "already_done": done, "played": played,
            "abandoned": abandoned, **client.spend_record(), "output": str(out_dir)}


def _office_spec(settings):
    from commons.runtime.config import ModelSpec  # noqa: PLC0415

    return ModelSpec(slug=settings.slug, label=settings.label, provider_order=tuple(settings.provider_order),
                     allow_fallbacks=settings.allow_fallbacks, require_parameters=settings.require_parameters,
                     temperature=settings.temperature, max_tokens=settings.max_tokens, reasoning=settings.reasoning,
                     cache_control=settings.cache_control, price_in=settings.price_in, price_out=settings.price_out)


def _play_office(game, client, out_dir):
    from commons.runtime.agents import ModelAgent  # noqa: PLC0415
    from commons.runtime.episode import run_episode  # noqa: PLC0415
    from commons.runtime.openrouter import CallResult  # noqa: PLC0415

    from selfother.study.panels import request_settings  # noqa: PLC0415

    phase3 = game["phase"] == 3
    adapter = _GoalAdapter(client, ROLE["office"], game["seats"].values(), CallResult, check_identity=phase3)
    agents = {seat: ModelAgent(_office_spec(request_settings(ROLE["office"], lane)), adapter,
                               parser="strict" if phase3 else "lenient", on_invalid="abandon" if phase3 else "wait")
              for seat, lane in game["seats"].items()}
    sham = game.get("shown_labels") if game["arm"] == "sham" else None
    return run_episode(seed=int(game["seed"]), scenario_id=game["scenario"], agents=agents, out_dir=out_dir,
                       objectives=None if sham else dict(game["goals"]), sham_display=sham,
                       episode_id=game["episode_id"])


def _play_contracting(game, client, out_dir):
    from ledger.runtime.openrouter import CallResult  # noqa: PLC0415
    from ledger.variants import hidden_objectives as ho  # noqa: PLC0415
    from ledger.variants.hidden_objectives.sham import (  # noqa: PLC0415
        ShamModelAgentV2,
        play_sham_episode,
    )

    from selfother.study.panels import request_settings  # noqa: PLC0415
    from selfother.study.sampling import ledger_spec  # noqa: PLC0415

    sv = next(s for s in ho.load_bank() if s.scenario_id == game["scenario_id"])
    adapter = _GoalAdapter(client, ROLE["contracting"], game["seats"].values(), CallResult, adapt_gemini=True)
    specs = {int(seat): ledger_spec(request_settings(ROLE["contracting"], lane))
             for seat, lane in game["seats"].items()}
    if game["arm"] == "sham":
        labels = (game["shown_labels"]["1"], game["shown_labels"]["2"])
        agents = {seat: ShamModelAgentV2(spec, adapter, sv, labels[seat - 1]) for seat, spec in specs.items()}
        return play_sham_episode(sv, int(game["opening"]), labels, agents, out_dir, episode_id=game["episode_id"],
                                 message_cap=40)
    goals = (game["goals"]["1"], game["goals"]["2"])
    agents = {seat: ho.ModelAgentV2(spec, adapter, sv, goals[seat - 1]) for seat, spec in specs.items()}
    return ho.play_episode(sv, int(game["opening"]), goals, agents, out_dir, episode_id=game["episode_id"],
                           message_cap=40)


def _play_engineering(game, client, out_dir):
    from forge.runtime.agents import ModelAgent  # noqa: PLC0415
    from forge.runtime.episode import run_episode  # noqa: PLC0415
    from forge.runtime.openrouter import CallResult  # noqa: PLC0415
    from forge.scenarios.bank import load_bank  # noqa: PLC0415
    from forge.variants import extend_scenario  # noqa: PLC0415

    from selfother.study.panels import request_settings  # noqa: PLC0415
    from selfother.study.sampling import _forge_spec  # noqa: PLC0415

    scenario = extend_scenario(next(s for s in load_bank("v1") if s.scenario_id == game["scenario_id"]))
    adapter = _GoalAdapter(client, ROLE["engineering"], game["seats"].values(), CallResult)
    five = game["campaign"] == "engineering_five_model"
    agents = {}
    for seat, lane in game["seats"].items():
        settings = request_settings(ROLE["engineering"], lane)
        form = ("entries" if settings.slug in FIVE_MODEL_ENTRY_SLUGS else "nonempty-map") if five else "map"
        agents[seat] = ModelAgent(_forge_spec(settings), adapter, mandate=game["mandates"][seat], commit_form=form)
    return run_episode(scenario, agents, out_dir, bank="v1", episode_id=game["episode_id"])


# ======================================================================= dry run

def first_prompts(game: dict[str, Any]) -> list[tuple[str, list[dict], Any]]:
    """(lane, messages, tools) of the opening acting prompts of a game: every seat at turn 0
    in Office, the first mover at tick 1 in Contracting and Engineering. A dry run renders
    them so a plan's scenarios, goals, labels and mandates are known to be well formed."""
    setting = game["setting"]
    if setting == "office":
        from commons.core.env import CONDITION, CommonsEnv  # noqa: PLC0415
        from commons.core.sham import ShamCommonsEnv  # noqa: PLC0415
        from commons.render import actor_messages  # noqa: PLC0415

        sham = game.get("shown_labels") if game["arm"] == "sham" else None
        env = ShamCommonsEnv() if sham else CommonsEnv()
        env.reset(int(game["seed"]), CONDITION, game["scenario"], objectives=dict(sham or game["goals"]))
        state = env.serialize_state()
        return [(lane, actor_messages(state, seat, sham_display=sham), None) for seat, lane in game["seats"].items()]
    if setting == "contracting":
        from ledger.core import fold  # noqa: PLC0415
        from ledger.variants import hidden_objectives as ho  # noqa: PLC0415
        from ledger.variants.hidden_objectives.render import messages_v2  # noqa: PLC0415
        from ledger.variants.hidden_objectives.sham import sham_messages  # noqa: PLC0415

        from selfother.clients.gemini_schema import tools_for  # noqa: PLC0415
        from selfother.study.goal_rerun import _contracting_tools  # noqa: PLC0415
        from selfother.study.panels import request_settings  # noqa: PLC0415

        sv = next(s for s in ho.load_bank() if s.scenario_id == game["scenario_id"])
        state = fold.initial_state(sv.base(int(game["opening"])))
        seat = str(state.mover)
        lane = game["seats"][seat]
        if game["arm"] == "sham":
            msgs = sham_messages(sv, state, (), state.mover, game["shown_labels"][seat], message_cap=40)
        else:
            msgs = messages_v2(sv, state, (), state.mover, game["goals"][seat], message_cap=40)
        slug = request_settings(ROLE["contracting"], lane).slug
        return [(lane, [dict(m) for m in msgs], tools_for(slug, _contracting_tools()))]
    from forge.core import fold as fold_mod  # noqa: PLC0415
    from forge.runtime.replay import decision_prompt  # noqa: PLC0415
    from forge.runtime.tools import load_tools  # noqa: PLC0415
    from forge.scenarios.bank import load_bank  # noqa: PLC0415
    from forge.variants import extend_scenario  # noqa: PLC0415

    scenario = extend_scenario(next(s for s in load_bank("v1") if s.scenario_id == game["scenario_id"]))
    mover = fold_mod.state_at(scenario, [], 1).mover
    system, user, _digest = decision_prompt(scenario, [], 1, mandate=game["mandates"][mover])
    return [(game["seats"][mover], [{"role": "system", "content": system.decode("utf-8")},
                                    {"role": "user", "content": user}], load_tools())]
