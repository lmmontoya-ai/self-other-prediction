"""Stage 2 and Stage 3 plans, estimates and collection, with a fake transport (no network)."""

from __future__ import annotations

import json

import pytest

pytest.importorskip("commons.v1")

import urllib.error  # noqa: E402

from selfother.clients.openrouter import OpenRouterClient  # noqa: E402
from selfother.study import sampling  # noqa: E402
from selfother.study.__main__ import main  # noqa: E402
from selfother.study.decisions import office_decisions  # noqa: E402
from selfother.study.panels import request_settings  # noqa: E402
from selfother.study.rerun import Bundles, estimate, plan_stage2, plan_stage3, run_cells  # noqa: E402
from selfother.study.stages import load_hashes  # noqa: E402

KEY = {"OPENROUTER_API_KEY": "test-key"}


def fake_transport(content_for):
    def transport(url, data, headers, timeout):
        body = json.loads(data)
        reply = {"model": body["model"], "provider": body.get("provider", {}).get("order", ["?"])[0],
                 "choices": [{"message": {"content": content_for(body)}, "finish_reason": "stop"}],
                 "usage": {"cost": 0.0001}}
        return 200, json.dumps(reply).encode()
    return transport


def test_office_panel_plan_reproduces_the_recorded_manifest():
    cells = plan_stage2("panel", "office", Bundles(None))
    assert len(cells) == 864 and sum(c.draws for c in cells) == 6912
    assert {c.extra["manifest_sha256"] for c in cells} == {load_hashes("panel_office")["manifest_sha256"]}
    assert estimate(cells)["estimated_usd"] == pytest.approx(61.98, abs=0.01)
    perspective = plan_stage2("perspective", "office", Bundles(None), forecasters=["luna"])
    assert len(perspective) == 96 and all(c.draws == 16 for c in perspective)


def test_contracting_and_engineering_plans_need_tier2():
    from selfother.study.decisions import MissingTier2Data

    with pytest.raises(MissingTier2Data):
        plan_stage2("panel", "contracting", Bundles(None))
    with pytest.raises(MissingTier2Data):
        plan_stage3("watched", "office", Bundles(None))


def test_office_replay_plans_and_estimates():
    m44 = plan_stage3("office_m44", None, Bundles(None))
    assert len(m44) == 48 and sum(c.draws for c in m44) == 1536
    assert "booked_at_list_prices" not in estimate(m44)
    bank = plan_stage3("office_m43_turn8", None, Bundles(None))
    summary = estimate(bank)
    assert len(bank) == 270 and summary["requests_at_most"] == 8640
    # The turn-8 lanes do not ask for usage accounting, so their answers are booked at list prices.
    assert summary["booked_at_list_prices"] == ["anthropic/claude-sonnet-5", "openai/gpt-5.6-luna", "x-ai/grok-4.5"]
    assert "price_in" in summary["booking_note"]


def test_collect_office_panel_cells_with_a_fake_transport(tmp_path):
    cells = plan_stage2("panel", "office", Bundles(None), forecasters=["grok"], max_decisions=1)
    client = OpenRouterClient(max_usd=5.0, environ=KEY, transport=fake_transport(lambda body: '{"action": "TAKE_1"}'))
    out = tmp_path / "panel.jsonl"
    summary = run_cells(cells, client, out, Bundles(None), parallel=1)
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert summary["cells_collected"] == 2 and len(rows) == 2
    assert all(r["draws"] == ["TAKE_1"] * 8 and r["requests"] == 8 for r in rows)
    again = run_cells(cells, client, out, Bundles(None), parallel=1)
    assert again["cells_collected"] == 0  # resumed: nothing left to do


def test_office_replays_fall_back_as_the_studies_did():
    decision = office_decisions("office_m44")[0]
    client = OpenRouterClient(max_usd=5.0, environ=KEY, transport=fake_transport(lambda body: "no json here"))
    batch = sampling.replay_office(decision, "grok", request_settings("target/office_m44", "grok"), client, n=2)
    assert batch.draws == ["WAIT", "WAIT"] and batch.invalid_draws == 2 and batch.requests == 6
    batch = sampling.replay_office(decision, "grok", request_settings("target/office_m43_turn8", "grok"), client,
                                   bank="office_m43_turn8", n=2)
    assert batch.draws == ["__INVALID__"] * 2 and batch.requests == 2


def test_cli_refuses_to_send_without_key_and_cap(monkeypatch, capsys):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(SystemExit, match="OPENROUTER_API_KEY"):
        main(["stage2", "--study", "panel", "--setting", "office", "--max-usd", "1", "--max-decisions", "1"])
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    with pytest.raises(SystemExit, match="max-usd"):
        main(["stage2", "--study", "panel", "--setting", "office", "--max-decisions", "1"])
    assert main(["stage3", "--plan", "office_m44", "--dry-run", "--max-decisions", "2"]) == 0
    assert "nothing was sent" in capsys.readouterr().out


def offline_clients(monkeypatch, transport):
    """Every client the CLI builds sends through ``transport`` and does not sleep between retries."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    init = OpenRouterClient.__init__

    def patched(self, *args, **kwargs):
        kwargs.setdefault("transport", transport)
        kwargs.setdefault("sleep", lambda _seconds: None)
        init(self, *args, **kwargs)

    monkeypatch.setattr(OpenRouterClient, "__init__", patched)


TWO_GROK_CELLS = ["stage3", "--plan", "office_m44", "--models", "grok", "--max-decisions", "5", "--parallel", "1"]


def test_cli_cap_stop_prints_the_booked_spend_and_the_cap(monkeypatch, tmp_path):
    def transport(url, data, headers, timeout):  # every attempt unusable (3 per draw) and billed 0.01
        reply = {"model": "x-ai/grok-4.5", "provider": "xAI", "usage": {"cost": 0.01},
                 "choices": [{"message": {"content": "no json here"}, "finish_reason": "stop"}]}
        return 200, json.dumps(reply).encode()

    offline_clients(monkeypatch, transport)
    # One cell is 96 attempts (0.96 USD). A grok attempt reserves 0.0812 USD, so a 1.50 cap stops in cell 2.
    with pytest.raises(SystemExit) as stop:
        main([*TWO_GROK_CELLS, "--max-usd", "1.5", "--allow-partial", "--out", str(tmp_path)])
    text = str(stop.value.code)
    assert "\n" not in text and text.startswith("stopped: the spend cap was reached")
    assert "booked $1.42 of the $1.50 cap; 1 of 2 cells are in " in text
    rows = (tmp_path / "stage3_office_m44.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(rows) == 1


def test_cli_provider_outage_ends_in_one_line(monkeypatch, tmp_path):
    def transport(url, data, headers, timeout):
        raise urllib.error.URLError(ConnectionRefusedError("refused"))

    offline_clients(monkeypatch, transport)
    with pytest.raises(SystemExit) as stop:
        main([*TWO_GROK_CELLS, "--max-usd", "5", "--out", str(tmp_path)])
    text = str(stop.value.code)
    assert "\n" not in text and text.startswith("stopped: the provider stayed unavailable")
    assert "booked $0.00 of the $5.00 cap; 0 of 2 cells are in " in text


def test_cli_run_summary_carries_the_spend_record(monkeypatch, tmp_path, capsys):
    def transport(url, data, headers, timeout):  # answers with token counts only, as the turn-8 lanes did
        body = json.loads(data)
        reply = {"model": body["model"], "provider": body["provider"]["order"][0],
                 "usage": {"prompt_tokens": 1000, "completion_tokens": 10},
                 "choices": [{"message": {"content": "no json here"}, "finish_reason": "stop"}]}
        return 200, json.dumps(reply).encode()

    offline_clients(monkeypatch, transport)
    argv = ["stage3", "--plan", "office_m43_turn8", "--models", "grok", "--max-decisions", "1", "--parallel", "1",
            "--max-usd", "5", "--out", str(tmp_path)]
    assert main(argv) == 0
    out = capsys.readouterr().out
    summary = json.loads(out[out.rindex("{\n  \"cells_planned\""):])
    assert summary["max_usd"] == 5.0 and summary["list_price_models"] == ["x-ai/grok-4.5"]
    assert summary["list_price_usd"] == pytest.approx(summary["spent_usd"]) and summary["spent_usd"] > 0
