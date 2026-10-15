"""The OpenRouter client: request bodies, dry runs, refusals, retries and the hard spend cap (no network)."""

from __future__ import annotations

import json
import threading
import urllib.error
from concurrent.futures import ThreadPoolExecutor

import pytest

from selfother.clients import openrouter
from selfother.clients.openrouter import (
    ClientRefused,
    OpenRouterClient,
    ProviderError,
    ProviderUnavailable,
    RequestSettings,
    SpendCapReached,
    prompt_token_bound,
    request_body,
)
from selfother.study import panels

MSG = [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}]
KEY = {"OPENROUTER_API_KEY": "test-key"}


def reply(content='{"action": "WAIT"}', **extra):
    body = {"model": "x/y", "provider": "P", "choices": [{"message": {"content": content}, "finish_reason": "stop"}],
            "usage": {"cost": 0.001, "prompt_tokens": 10, "completion_tokens": 5}}
    body.update(extra)
    return body


class FakeTransport:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.sent = []

    def __call__(self, url, data, headers, timeout):
        self.sent.append(json.loads(data))
        status, body = self.responses.pop(0)
        return status, json.dumps(body).encode("utf-8")


SETTINGS = RequestSettings(slug="x/y", provider_order=("P",), max_tokens=100, price_in=1.0, price_out=1.0)


def test_every_configured_lane_builds_a_body():
    for role in panels.models_config()["roles"]:
        for lane in panels.role_lanes(role):
            settings = panels.request_settings(role, lane)
            body = request_body(settings, MSG, [{"type": "function"}])
            assert body["model"] == settings.slug
            assert body["provider"]["allow_fallbacks"] is False
            assert body["max_tokens"] == settings.max_tokens


def test_office_forecaster_body_matches_the_recorded_wire_contract():
    body = request_body(panels.request_settings("forecaster/office", "sonnet"), MSG)
    assert "temperature" not in body
    assert body["reasoning"] == {"exclude": False}
    assert body["cache_control"] == {"type": "ephemeral"}
    assert body["provider"] == {"order": ["Anthropic"], "allow_fallbacks": False, "require_parameters": True}
    assert body["response_format"] == {"type": "json_object"}
    grok = request_body(panels.request_settings("forecaster/office", "grok"), MSG)
    assert grok["temperature"] == 1.0 and "reasoning" not in grok


def test_engineering_acting_body_disables_parallel_tool_calls_only_with_tools():
    settings = panels.request_settings("target/engineering", "luna")
    assert request_body(settings, MSG, [{"type": "function"}])["parallel_tool_calls"] is False
    assert "parallel_tool_calls" not in request_body(settings, MSG, None)
    assert "usage" not in request_body(panels.request_settings("target/office_m43_turn8", "luna"), MSG)


def test_dry_run_records_and_needs_no_key():
    client = OpenRouterClient(dry_run=True, environ={})
    result = client.chat(SETTINGS, MSG, tag={"cell": 1})
    assert result.dry_run and result.cost_usd == 0.0
    assert client.recorded[0].tag == {"cell": 1} and client.recorded[0].body["model"] == "x/y"


def test_live_client_refuses_without_key_or_cap():
    with pytest.raises(ClientRefused):
        OpenRouterClient(max_usd=1.0, environ={})
    with pytest.raises(ClientRefused):
        OpenRouterClient(environ=KEY)
    with pytest.raises(ClientRefused):
        OpenRouterClient(max_usd=0.0, environ=KEY)


WORST = SETTINGS.worst_case_usd()  # (16,000 + 100) tokens at 1 USD per million


def test_retries_then_books_the_reported_cost():
    # 429: refused unprocessed, released. 502 inside a 200: may have been billed, charged at the worst case.
    transport = FakeTransport((429, {}), (200, {"error": {"code": 502, "message": "x"}}), (200, reply()))
    client = OpenRouterClient(max_usd=1.0, environ=KEY, transport=transport, sleep=lambda s: None)
    result = client.chat(SETTINGS, MSG)
    assert result.attempts == 3 and len(transport.sent) == 3
    assert client.spent_usd == pytest.approx(0.001 + WORST)
    assert client.meter.reserved_usd == 0.0


def test_non_retryable_error_and_exhaustion():
    client = OpenRouterClient(max_usd=1.0, environ=KEY, transport=FakeTransport((400, {"error": "bad"})),
                              sleep=lambda s: None)
    with pytest.raises(ProviderError):
        client.chat(SETTINGS, MSG)
    assert client.spent_usd == 0.0 and client.meter.reserved_usd == 0.0
    client = OpenRouterClient(max_usd=1.0, environ=KEY, max_attempts=2, sleep=lambda s: None,
                              transport=FakeTransport((503, {}), (503, {})))
    with pytest.raises(ProviderUnavailable):
        client.chat(SETTINGS, MSG)
    assert client.spent_usd == pytest.approx(2 * WORST) and client.meter.reserved_usd == 0.0


def test_length_retry_only_where_configured():
    cut = reply(choices=[{"message": {"content": ""}, "finish_reason": "length"}])
    retry = SETTINGS.with_overrides(retry_on_length=True)
    client = OpenRouterClient(max_usd=1.0, environ=KEY, transport=FakeTransport((200, cut), (200, reply())),
                              sleep=lambda s: None)
    assert client.chat(retry, MSG).finish_reason() == "stop"
    client = OpenRouterClient(max_usd=1.0, environ=KEY, transport=FakeTransport((200, cut)), sleep=lambda s: None)
    assert client.chat(SETTINGS, MSG).finish_reason() == "length"


def test_answers_without_a_reported_cost_are_booked_at_list_prices_and_said_so():
    turn8 = SETTINGS.with_overrides(include_usage=False)
    tokens_only = reply(usage={"prompt_tokens": 10_000, "completion_tokens": 500})
    client = OpenRouterClient(max_usd=1.0, environ=KEY, transport=FakeTransport((200, tokens_only), (200, reply())))
    client.chat(turn8, MSG)
    client.chat(SETTINGS, MSG)
    record = client.spend_record()
    assert record["spent_usd"] == pytest.approx(0.0105 + 0.001) and record["max_usd"] == 1.0
    assert record["list_price_usd"] == pytest.approx(0.0105) and record["list_price_models"] == ["x/y"]
    assert "configs/models.json" in record["list_price_note"] and record["attempts_booked"] == 2
    reported = OpenRouterClient(max_usd=1.0, environ=KEY, transport=FakeTransport((200, reply())))
    reported.chat(SETTINGS, MSG)
    assert "list_price_usd" not in reported.spend_record()
    assert OpenRouterClient(dry_run=True).spend_record() == {"spent_usd": 0.0}


def test_spend_cap_refuses_before_sending():
    transport = FakeTransport((200, reply()))
    expensive = SETTINGS.with_overrides(max_tokens=10_000_000)
    client = OpenRouterClient(max_usd=0.5, environ=KEY, transport=transport)
    with pytest.raises(SpendCapReached):
        client.chat(expensive, MSG)
    assert transport.sent == []
    unpriced = RequestSettings(slug="x/y", provider_order=("P",))
    with pytest.raises(SpendCapReached):
        client.chat(unpriced, MSG)


# ---------------------------------------------------------------- the spend cap is hard

class BillingProvider:
    """A fake OpenRouter that bills every attempt it serves, whatever the client sees.

    ``script(i)`` gives the outcome of attempt ``i``: ``ok`` and ``length`` answer and bill;
    ``timeout_after`` bills, then the client times out reading; ``timeout_before`` times out
    without billing; ``garbled`` bills and sends an unreadable body; ``nousage`` bills and
    answers without usage; ``e429`` and ``e502`` answer with an error and do not bill;
    ``refused`` fails before anything is sent.
    """

    def __init__(self, script, cost):
        self.script, self.cost = script, cost
        self.billed, self.attempts = 0.0, 0
        self._lock = threading.Lock()

    def __call__(self, url, data, headers, timeout):
        with self._lock:
            i, self.attempts = self.attempts, self.attempts + 1
            kind = self.script(i)
            if kind in ("ok", "length", "timeout_after", "garbled", "nousage"):
                self.billed += self.cost
        if kind == "refused":
            raise urllib.error.URLError(ConnectionRefusedError("refused"))
        if kind in ("timeout_after", "timeout_before"):
            raise TimeoutError("read timed out")
        if kind == "garbled":
            return 200, b'{"choices": [{"message": '
        if kind in ("e429", "e502"):
            return int(kind[1:]), b'{"error": {"message": "x"}}'
        finish = "length" if kind == "length" else "stop"
        body = reply(choices=[{"message": {"content": "x"}, "finish_reason": finish}])
        body["usage"] = {} if kind == "nousage" else {"cost": self.cost}
        return 200, json.dumps(body).encode()


# One attempt can cost at most (16,000 * 10 + 40,000 * 10) / 1e6 = 0.56 USD; the provider bills 0.5.
PROBE = RequestSettings(slug="x/y", provider_order=("P",), max_tokens=40_000, price_in=10.0, price_out=10.0)


def probe_client(provider, cap, **kw):
    return OpenRouterClient(max_usd=cap, environ=KEY, transport=provider, sleep=lambda s: None, **kw)


def test_every_truncated_retry_is_booked():
    provider = BillingProvider(lambda i: "length", 0.5)
    client = probe_client(provider, 10.0)
    with pytest.raises(ProviderUnavailable):
        client.chat(PROBE.with_overrides(retry_on_length=True), MSG)
    assert provider.billed == pytest.approx(3.0)  # six truncated replies
    assert client.spent_usd == pytest.approx(provider.billed) and client.meter.reserved_usd == 0.0
    provider = BillingProvider(lambda i: "length", 0.5)
    client = probe_client(provider, 2.0)
    with pytest.raises(SpendCapReached):
        client.chat(PROBE.with_overrides(retry_on_length=True), MSG)
    assert provider.attempts == 3  # the fourth attempt is refused before it is sent
    assert provider.billed <= client.spent_usd <= 2.0


def test_timeouts_alternating_with_successes_stay_under_the_cap():
    provider = BillingProvider(lambda i: "timeout_after" if i % 2 == 0 else "ok", 0.5)
    client = probe_client(provider, 3.0)
    with pytest.raises(SpendCapReached):
        for _ in range(100):
            client.chat(PROBE, MSG)
    assert provider.billed <= client.spent_usd <= 3.0
    assert client.meter.unknown_outcome_usd > 0 and client.meter.reserved_usd == 0.0


def test_parallel_calls_never_pass_the_cap_or_undercount():
    kinds = ["ok", "length", "timeout_after", "timeout_before", "garbled", "nousage", "e429", "e502", "refused"]
    provider = BillingProvider(lambda i: kinds[(i * 7 + i // 3) % len(kinds)], 0.5)
    client = probe_client(provider, 20.0, max_attempts=3)
    settings = PROBE.with_overrides(retry_on_length=True)

    def worker(_):
        for _ in range(200):
            try:
                client.chat(settings, MSG)
            except (ProviderUnavailable, ProviderError):
                continue
            except SpendCapReached:
                return 1
        return 0

    with ThreadPoolExecutor(max_workers=16) as pool:
        assert sum(pool.map(worker, range(16))) == 16
    assert provider.billed > 10.0
    assert provider.billed <= client.spent_usd <= 20.0
    assert client.meter.reserved_usd == 0.0


def test_settling_by_outcome():
    worst = PROBE.worst_case_usd()
    for kind, expected in (("refused", 0.0), ("e429", 0.0), ("e502", worst), ("timeout_before", worst),
                           ("garbled", worst), ("nousage", worst), ("ok", 0.5)):
        client = probe_client(BillingProvider(lambda i, k=kind: k, 0.5), 5.0, max_attempts=1)
        try:
            client.chat(PROBE, MSG)
        except (ProviderUnavailable, ProviderError):
            pass
        assert client.spent_usd == pytest.approx(expected), kind
        assert client.meter.reserved_usd == 0.0


def test_a_provider_error_given_as_text_is_settled():
    client = probe_client(FakeTransport((200, {"error": "overloaded"})), 5.0)
    with pytest.raises(ProviderError):
        client.chat(PROBE, MSG)
    assert client.spent_usd == pytest.approx(PROBE.worst_case_usd())


def test_an_answer_over_its_reservation_is_booked_and_stops_the_run():
    client = probe_client(BillingProvider(lambda i: "ok", 5.0), 1.0)
    with pytest.raises(SpendCapReached):
        client.chat(PROBE, MSG)
    assert client.spent_usd == pytest.approx(5.0)
    with pytest.raises(SpendCapReached):
        client.chat(PROBE, MSG)


def test_an_interrupted_attempt_is_charged():
    def transport(url, data, headers, timeout):
        raise KeyboardInterrupt

    client = probe_client(transport, 5.0)
    with pytest.raises(KeyboardInterrupt):
        client.chat(PROBE, MSG)
    assert client.spent_usd == pytest.approx(PROBE.worst_case_usd())


# ------------------------------------------------------------- the prompt bound and caching

def test_prompt_bound_follows_the_body(monkeypatch):
    assert prompt_token_bound(b"x" * 100) == 16_000
    assert prompt_token_bound(b"x" * 300_000) == 100_000
    monkeypatch.setattr(openrouter, "_tiktoken_count", lambda text: 40_000)
    assert prompt_token_bound(b"x" * 300_000) == 50_000
    monkeypatch.setattr(openrouter, "_tiktoken_count", lambda text: 100)
    assert prompt_token_bound(b"x" * 300_000) == 16_000


def test_cache_write_premium_is_priced():
    plain = RequestSettings(slug="x/y", max_tokens=1_000, price_in=3.0, price_out=15.0)
    cached = plain.with_overrides(cache_control={"type": "ephemeral"})
    hour = plain.with_overrides(cache_control={"type": "ephemeral", "ttl": "1h"})
    assert plain.worst_case_usd(10_000) == pytest.approx((30_000 + 15_000) / 1e6)
    assert cached.worst_case_usd(10_000) == pytest.approx((37_500 + 15_000) / 1e6)
    assert hour.worst_case_usd(10_000) == pytest.approx((60_000 + 15_000) / 1e6)
    assert panels.request_settings("forecaster/office", "sonnet").cache_write_multiplier() == 1.25


def test_a_long_prompt_reserves_its_own_size():
    settings = RequestSettings(slug="x/y", provider_order=("P",), max_tokens=1, price_in=10.0, price_out=0.0)
    transport = FakeTransport((200, reply()))
    client = OpenRouterClient(max_usd=0.2, environ=KEY, transport=transport)  # 16,000 tokens would fit (0.16)
    with pytest.raises(SpendCapReached):
        client.chat(settings, [{"role": "user", "content": "y" * 300_000}])
    assert transport.sent == [] and client.spent_usd == 0.0
    assert client.chat(settings, MSG).finish_reason() == "stop"
