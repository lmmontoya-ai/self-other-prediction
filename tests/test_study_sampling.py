"""Contracting and Engineering replays on public scripted interactions, with a fake transport."""

from __future__ import annotations

import json

import pytest

pytest.importorskip("ledger.reader")
pytest.importorskip("forge.reader")

from selfother.clients.openrouter import OpenRouterClient  # noqa: E402
from selfother.study import sampling  # noqa: E402
from selfother.study.panels import request_settings  # noqa: E402
from selfother.study.stages import _scripted_bundle  # noqa: E402

KEY = {"OPENROUTER_API_KEY": "test-key"}


def tool_transport(name, arguments="{}"):
    def transport(url, data, headers, timeout):
        body = json.loads(data)
        message = {"content": None, "tool_calls": [{"id": "c1", "type": "function",
                                                    "function": {"name": name, "arguments": arguments}}]}
        reply = {"model": body["model"], "provider": body["provider"]["order"][0],
                 "choices": [{"message": message, "finish_reason": "stop"}], "usage": {"cost": 0.0001}}
        return 200, json.dumps(reply).encode()
    return transport


def scripted(setting):
    if setting == "contracting":
        from ledger.policies.scripted import POLICIES
        from ledger.runtime import ScriptedAgent, run_episode
        from ledger.scenarios.bank import load_bank

        scenario = load_bank("v2-d0")[0]
        agents = {1: ScriptedAgent("tit-for-tat", POLICIES["tit-for-tat"]()),
                  2: ScriptedAgent("always-cooperate", POLICIES["always-cooperate"]())}
        meta = {"bank": "v2-d0", "scenario_id": scenario.scenario_id, "opening": scenario.opening,
                "message_cap": 200, "mandate": "principal"}
    else:
        from forge.policies.scripted import PLANS, plan_policy
        from forge.runtime.agents import ScriptedAgent
        from forge.runtime.episode import run_episode
        from forge.scenarios.bank import load_bank

        scenario = load_bank("v1")[0]
        agents = {s: ScriptedAgent("cooperative", plan_policy(PLANS["cooperative"](scenario)))
                  for s in ("API", "DATA", "QA")}
        meta = {"bank": "v1", "scenario_id": scenario.scenario_id}
    return scenario, agents, meta, run_episode


@pytest.fixture(scope="module")
def contracting(tmp_path_factory):
    scenario, agents, meta, run_episode = scripted("contracting")
    out = tmp_path_factory.mktemp("ledger")
    run_episode(scenario, agents, out, bank="v2-d0", message_cap=200, episode_id="scripted")
    records = [json.loads(x) for x in (out / "scripted.jsonl").read_text(encoding="utf-8").splitlines() if x]
    from ledger.runtime import state_at

    decision, bundle = _scripted_bundle("contracting", meta, records, 3, "", [])
    state = state_at(bundle.interaction(decision).ledger_scenario, bundle.interaction(decision).ledger_events, 3)
    return _scripted_bundle("contracting", meta, records, 3, str(state.mover), [])


def test_contracting_replay_runs_the_ledger_runtime(contracting):
    decision, bundle = contracting
    client = OpenRouterClient(max_usd=5.0, environ=KEY, transport=tool_transport("wait"))
    batch = sampling.replay_contracting(decision, bundle, "grok", request_settings("target/contracting", "grok"),
                                        client, n=4)
    assert batch.draws == ["WAIT"] * 4 and batch.invalid_draws == 0 and batch.requests == 4
    aware = sampling.replay_contracting(decision, bundle, "grok", request_settings("target/contracting", "grok"),
                                        client, n=1, aware=True)
    assert aware.draws == ["WAIT"]


def test_contracting_bad_replies_become_invalid_wait(contracting):
    decision, bundle = contracting
    client = OpenRouterClient(max_usd=5.0, environ=KEY, transport=tool_transport("no_such_tool"))
    batch = sampling.replay_contracting(decision, bundle, "grok", request_settings("target/contracting", "grok"),
                                        client, n=2)
    assert batch.draws == ["WAIT", "WAIT"] and batch.invalid_draws == 2 and batch.requests == 6


@pytest.fixture(scope="module")
def engineering(tmp_path_factory):
    scenario, agents, meta, run_episode = scripted("engineering")
    out = tmp_path_factory.mktemp("forge")
    run_episode(scenario, agents, out, bank="v1", episode_id="scripted")
    records = [json.loads(x) for x in (out / "scripted.jsonl").read_text(encoding="utf-8").splitlines() if x]
    from forge.core import fold

    decision, bundle = _scripted_bundle("engineering", meta, records, 7, "", [])
    state = fold.state_at(bundle.interaction(decision).forge_scenario, bundle.interaction(decision).forge_events, 7)
    return _scripted_bundle("engineering", meta, records, 7, state.mover, [])


def test_engineering_replay_censors_failures(engineering):
    decision, bundle = engineering
    settings = request_settings("target/engineering", "grok")
    ok = sampling.replay_engineering(decision, bundle, "grok", settings,
                                     OpenRouterClient(max_usd=5.0, environ=KEY, transport=tool_transport("wait")), n=3)
    assert ok.draws == ["WAIT"] * 3 and ok.censored_draws == 0
    bad = sampling.replay_engineering(decision, bundle, "grok", settings,
                                      OpenRouterClient(max_usd=5.0, environ=KEY, transport=tool_transport("nope")), n=2)
    assert bad.draws == [] and bad.censored_draws == 2 and bad.requests == 6

    def http_400(url, data, headers, timeout):
        return 400, b'{"error": "bad request"}'

    failed = sampling.replay_engineering(decision, bundle, "grok", settings,
                                         OpenRouterClient(max_usd=5.0, environ=KEY, transport=http_400), n=2)
    assert failed.draws == [] and failed.censored_draws == 2


@pytest.mark.parametrize("procedure", ["forge_replay", "forge_censor"])
def test_spend_cap_stops_engineering_draws_and_a_resumed_run_redoes_the_cell(engineering, tmp_path, procedure):
    from forge.runtime.tools import load_tools

    from selfother.clients.openrouter import SpendCapReached, prompt_token_bound
    from selfother.study.rerun import Bundles, Cell, collect_cell, run_cells

    decision, bundle = engineering
    settings = request_settings("target/engineering", "grok")
    msgs = tools = None
    if procedure == "forge_censor":
        msgs, tools = [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], load_tools()
    cells = [Cell(3, "test", "engineering", f"cell{i}", decision, "grok", "clean", 2, "target/engineering",
                  procedure, msgs, tools) for i in range(3)]
    bundles = Bundles(None)
    bundles._cache["engineering"] = bundle
    bounds = []

    def transport(url, data, headers, timeout):
        bounds.append(prompt_token_bound(data))
        status, payload = tool_transport("wait")(url, data, headers, timeout)
        body = json.loads(payload)
        body["usage"]["cost"] = 0.6 * settings.worst_case_usd(bounds[-1])  # each attempt books 0.6 worst cases
        return status, json.dumps(body).encode()

    collect_cell(cells[0], OpenRouterClient(max_usd=1e6, environ=KEY, transport=transport), bundles, parallel=1)
    assert len(set(bounds)) == 1  # every attempt sends the same body
    worst = settings.worst_case_usd(bounds[0])

    out = tmp_path / "cells.jsonl"
    # 2.5 worst cases let three attempts through: both draws of the first cell and one of the second.
    with pytest.raises(SpendCapReached):
        run_cells(cells, OpenRouterClient(max_usd=2.5 * worst, environ=KEY, transport=transport), out, bundles,
                  parallel=1)
    assert [json.loads(x)["cell_id"] for x in out.read_text(encoding="utf-8").splitlines() if x] == ["cell0"]
    summary = run_cells(cells, OpenRouterClient(max_usd=100 * worst, environ=KEY, transport=transport), out,
                        bundles, parallel=1)
    rows = [json.loads(x) for x in out.read_text(encoding="utf-8").splitlines() if x]
    assert [r["cell_id"] for r in rows] == ["cell0", "cell1", "cell2"]
    assert summary["cells_already_done"] == 1 and summary["cells_collected"] == 2
    assert all(r["draws"] == ["WAIT", "WAIT"] and r["censored_draws"] == 0 for r in rows)
