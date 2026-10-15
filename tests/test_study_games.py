"""Free-play drivers and goal-study plans (no network: a fake transport answers every call)."""

from __future__ import annotations

import json

import pytest

pytest.importorskip("commons.core.env")
pytest.importorskip("ledger.variants.hidden_objectives")
pytest.importorskip("forge.variants")

from selfother.clients.openrouter import OpenRouterClient  # noqa: E402
from selfother.study import games  # noqa: E402
from selfother.study.goal_rerun import plan_goal_stage2, plan_goal_stage3  # noqa: E402
from selfother.study.rerun import Bundles, estimate  # noqa: E402

KEY = {"OPENROUTER_API_KEY": "test-key"}


class WaitTransport:
    """Answers every request as its pinned model and provider would, choosing WAIT."""

    def __init__(self):
        self.bodies = []

    def __call__(self, url, data, headers, timeout):
        body = json.loads(data)
        self.bodies.append(body)
        message = {"content": '{"action": "WAIT"}'}
        if body.get("tools"):
            name = next(t["function"]["name"] for t in body["tools"] if t["function"]["name"].lower() == "wait")
            message = {"content": "", "tool_calls": [{"id": "c1", "type": "function",
                                                       "function": {"name": name, "arguments": "{}"}}]}
        reply = {"model": body["model"], "provider": body["provider"]["order"][0],
                 "choices": [{"message": message, "finish_reason": "stop"}],
                 "usage": {"cost": 0.00001, "prompt_tokens": 10, "completion_tokens": 2}}
        return 200, json.dumps(reply).encode("utf-8")


def test_campaign_plans_have_the_registered_sizes():
    sizes = {c: len(games.plan_games(c)) for c in games.CAMPAIGNS}
    assert sizes == {"office_phase2_s0": 36, "office_phase3_s0": 60, "office_phase3_s0b": 60, "office_phase3_s5a": 45,
                     "contracting_phase2_s0": 36, "contracting_phase3_s0": 90, "engineering_phase2_s0": 24,
                     "engineering_five_model": 60}
    est = games.estimate_games("engineering_five_model", games.plan_games("engineering_five_model"))
    assert est["games"] == 60 and est["estimated_usd"] == 85.13


@pytest.mark.parametrize("campaign", ["office_phase3_s0b", "contracting_phase3_s0", "engineering_five_model"])
def test_one_game_plays_end_to_end_through_the_shared_client(campaign, tmp_path):
    transport = WaitTransport()
    client = OpenRouterClient(max_usd=5.0, transport=transport, environ=KEY)
    summary = games.play_games(campaign, client, tmp_path, max_games=1)
    assert summary["played"] == 1 and summary["abandoned"] == []
    [log] = list(tmp_path.glob("*.jsonl"))
    records = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert any(r.get("kind") == "result" for r in records)
    assert transport.bodies and all(b["provider"]["allow_fallbacks"] is False for b in transport.bodies)
    again = games.play_games(campaign, client, tmp_path, max_games=1)
    assert again["already_done"] == 1 and again["played"] == 0


def test_cli_games_cap_stop_ends_in_one_line(monkeypatch, tmp_path):
    from selfother.study.__main__ import main  # noqa: PLC0415

    transport = WaitTransport()
    init = OpenRouterClient.__init__
    monkeypatch.setattr(OpenRouterClient, "__init__",
                        lambda self, *a, **k: init(self, *a, **{"transport": transport, **k}))
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    with pytest.raises(SystemExit) as stop:  # the cap is below one attempt's reservation
        main(["games", "--campaign", "engineering_five_model", "--max-games", "1", "--max-usd", "0.01",
              "--allow-partial", "--out", str(tmp_path)])
    text = str(stop.value.code)
    assert "\n" not in text and text.startswith("stopped: the spend cap was reached")
    assert "booked $0.00 of the $0.01 cap; 0 of 1 games are finished in " in text
    assert transport.bodies == []


def test_contracting_gemini_seats_get_the_adapted_tools(tmp_path):
    game = next(g for g in games.plan_games("contracting_phase3_s0") if "gemini37" in g["seats"].values())
    lanes = {lane for lane, _m, _t in games.first_prompts(game)}
    tools = {lane: t for lane, _m, t in games.first_prompts(game)}
    for lane in lanes:
        text = json.dumps(tools[lane])
        assert ("Allowed values:" in text) == (lane == "gemini37")


def test_office_goal_plans_render_every_prompt_and_price_it():
    cells = plan_goal_stage2("transfer", "office", Bundles(None))
    assert len(cells) == 600 and {c.view for c in cells} == {"true_objective", "wrong_objective", "neutral",
                                                             "board_only"}
    summary = estimate(cells)
    assert summary["draws"] == 4800 and summary["unpriced_draws"] == 0 and summary["estimated_usd"] == 13.53
    replays = plan_goal_stage3("goal_targets", "office", Bundles(None), phase=3)
    assert len(replays) == 150 and sum(c.draws for c in replays) == 3840
