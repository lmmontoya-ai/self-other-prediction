"""One OpenRouter client for every request the report's studies sent.

The studies used three transports: the LEDGER runtime client (Contracting, and every
forecast in the nine-forecaster panel and the perspective study, Engineering included),
the FORGE runtime client (Engineering acting calls and target replays), and a JSON
wrapper over the LEDGER client for Office (``response_format: json_object``, provider
``require_parameters``, the frozen reasoning block and Anthropic prompt caching, with
``temperature`` dropped for models that do not accept it). All three build the same
kind of body; :class:`RequestSettings` holds every field that differed, so one
:func:`request_body` reproduces each of them. ``configs/models.json`` lists the exact
settings per model, role and setting.

Safety rules:

* The key is read only from the environment variable ``OPENROUTER_API_KEY``.
* A live client refuses to start without a key and an explicit hard spend cap
  (``max_usd``). Before every attempt, retries included, it reserves the attempt's
  worst-case price (a bound on the prompt from the request body, the cache-write
  premium where ``cache_control`` is set, and the full completion allowance) and
  refuses the attempt if the cap could be crossed. Every answered attempt is then
  booked at the provider's reported cost, a reply cut at ``max_tokens`` included; an
  answer that reports no cost but token counts (the three Office turn-8 target lanes do
  not request usage accounting) is booked at those counts times the list prices in
  ``configs/models.json``, and :meth:`OpenRouterClient.spend_record` says how much. An
  attempt whose outcome is unknown (a timeout, a transport error once the request may
  have left, HTTP 408 or 5xx, an unreadable reply, a reply without a cost) is booked
  at its worst-case price. A reservation is released unbooked only when the request
  provably never left the machine (DNS failure, connection refused, certificate
  rejected) or the provider refused it unprocessed (HTTP 4xx other than 408).
* ``dry_run=True`` records every request body and sends nothing. It needs no key.

Only the standard library is used (``urllib``), so importing this module cannot
contact anything; only :meth:`OpenRouterClient.chat` on a live client does.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import math
import os
import socket
import ssl
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field, replace
from typing import Any, Callable, Mapping, Sequence

BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
KEY_ENV = "OPENROUTER_API_KEY"
RETRYABLE = frozenset({408, 429, 500, 502, 503, 504})
# The LEDGER and FORGE meters reserved this many prompt tokens per call. It stays the
# floor; a longer request body gets a larger bound (see prompt_token_bound). The
# completion side uses max_tokens exactly.
EST_PROMPT_TOKENS = 16_000
# Without tiktoken, at most one token per 3 bytes of the JSON body. With tiktoken, the
# o200k_base count (the encoding the env repos use) times a margin for providers whose
# tokenizers count more tokens for the same text.
BYTES_PER_TOKEN = 3
TIKTOKEN_MARGIN = 1.25
# Anthropic prompt caching bills a cache write at 1.25 times the input price, or 2 times
# with a one-hour TTL; the worst case assumes the whole prompt is written.
CACHE_WRITE_MULTIPLIER = 1.25
CACHE_WRITE_MULTIPLIER_1H = 2.0
LIST_PRICE_NOTE = ("list_price_usd is booked from token counts at the prices in configs/models.json (August 2026 "
                   "list prices), because these models' answers report no cost (their requests do not ask for usage "
                   "accounting); if prices have risen, the bill is higher than the booked spend and can pass the cap")


class ClientRefused(RuntimeError):
    """A safety rule stopped the client before anything was sent."""


class SpendCapReached(ClientRefused):
    """The next call could cross the hard spend cap, or spending already did."""


class ProviderError(RuntimeError):
    """A response that retrying will not fix (for example HTTP 400)."""


class ProviderUnavailable(RuntimeError):
    """The provider stayed unavailable past the attempt and wall-clock limits."""


class RequestNotSent(OSError):
    """A transport failure that happened before any byte of the request left the machine.

    A custom transport raises it so the reservation is released instead of booked."""


_ENCODING: Any = None
_ENCODING_TRIED = False


def _tiktoken_count(text: str) -> int | None:
    """Token count under ``o200k_base``, or None when tiktoken is missing or fails."""
    global _ENCODING, _ENCODING_TRIED
    if not _ENCODING_TRIED:
        _ENCODING_TRIED = True
        try:
            import tiktoken  # noqa: PLC0415

            _ENCODING = tiktoken.get_encoding("o200k_base")
        except Exception:  # noqa: BLE001 (not installed, or its vocabulary cannot be loaded)
            _ENCODING = None
    if _ENCODING is None:
        return None
    try:
        return len(_ENCODING.encode_ordinary(text))
    except Exception:  # noqa: BLE001
        return None


def prompt_token_bound(data: bytes) -> int:
    """Prompt tokens to reserve for one request body (the JSON bytes sent).

    ``ceil(1.25 * o200k_base count)`` when tiktoken is installed, else
    ``ceil(len(body) / 3)``; never below :data:`EST_PROMPT_TOKENS`. The whole body is
    counted (tools, schema and JSON syntax included), which errs high.
    """
    count = _tiktoken_count(data.decode("utf-8", "replace"))
    if count is None:
        bound = math.ceil(len(data) / BYTES_PER_TOKEN)
    else:
        bound = math.ceil(count * TIKTOKEN_MARGIN)
    return max(EST_PROMPT_TOKENS, bound)


@dataclass(frozen=True)
class RequestSettings:
    """Everything that shapes one model's request body for one role in one setting.

    ``temperature=None`` means the field is not sent (the Office wrapper dropped it
    for models that do not support it). ``tool_choice`` and ``parallel_tool_calls``
    are sent only with tools, as in the original clients. ``provider_order`` empty
    means unpinned, which the studies never used. ``include_usage=False`` leaves out
    ``usage: {include: true}``, which only the client of the Office turn-8 bank omitted.
    """

    slug: str
    label: str = ""
    provider_order: tuple[str, ...] = ()
    allow_fallbacks: bool = False
    require_parameters: bool = False
    temperature: float | None = 1.0
    max_tokens: int = 1024
    reasoning: Mapping[str, Any] | None = None
    tool_choice: str = "required"
    parallel_tool_calls: bool | None = None
    response_format: Mapping[str, Any] | None = None
    cache_control: Mapping[str, Any] | None = None
    retry_on_length: bool = False
    include_usage: bool = True
    price_in: float | None = None
    price_out: float | None = None

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "RequestSettings":
        known = {name for name in cls.__dataclass_fields__}
        unknown = sorted(set(value) - known)
        if unknown:
            raise ValueError(f"unknown request setting(s): {unknown}")
        data = dict(value)
        if "provider_order" in data:
            data["provider_order"] = tuple(data["provider_order"])
        return cls(**data)

    def with_overrides(self, **changes: Any) -> "RequestSettings":
        return replace(self, **changes)

    def cache_write_multiplier(self) -> float:
        """Price factor on prompt tokens when every one is written to the prompt cache."""
        if self.cache_control is None:
            return 1.0
        return CACHE_WRITE_MULTIPLIER_1H if self.cache_control.get("ttl") == "1h" else CACHE_WRITE_MULTIPLIER

    def worst_case_usd(self, prompt_tokens: int = EST_PROMPT_TOKENS) -> float | None:
        """Upper bound on one attempt's price: ``prompt_tokens`` in (all written to the
        cache where ``cache_control`` is set), ``max_tokens`` out."""
        if self.price_in is None or self.price_out is None:
            return None
        return (prompt_tokens * self.price_in * self.cache_write_multiplier()
                + self.max_tokens * self.price_out) / 1e6


def request_body(settings: RequestSettings, messages: Sequence[Mapping[str, Any]],
                 tools: Sequence[Mapping[str, Any]] | None = None) -> dict[str, Any]:
    """The JSON body sent for one call, field for field as the study clients built it."""
    body: dict[str, Any] = {"model": settings.slug, "messages": [dict(m) for m in messages]}
    if settings.temperature is not None:
        body["temperature"] = settings.temperature
    body["max_tokens"] = settings.max_tokens
    if settings.include_usage:
        body["usage"] = {"include": True}
    if tools:
        body["tools"] = list(tools)
        body["tool_choice"] = settings.tool_choice
        if settings.parallel_tool_calls is not None:
            body["parallel_tool_calls"] = settings.parallel_tool_calls
    if settings.provider_order or settings.require_parameters:
        provider: dict[str, Any] = {}
        if settings.provider_order:
            provider["order"] = list(settings.provider_order)
            provider["allow_fallbacks"] = bool(settings.allow_fallbacks)
        if settings.require_parameters:
            provider["require_parameters"] = True
        body["provider"] = provider
    if settings.reasoning is not None:
        body["reasoning"] = dict(settings.reasoning)
    if settings.response_format is not None:
        body["response_format"] = dict(settings.response_format)
    if settings.cache_control is not None:
        body["cache_control"] = dict(settings.cache_control)
    return body


def body_sha256(body: Mapping[str, Any]) -> str:
    """SHA-256 of a body as canonical JSON (sorted keys, compact, UTF-8)."""
    payload = json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


@dataclass
class CallResult:
    """One answered call. ``raw`` is the response body as returned."""

    raw: dict[str, Any]
    provider: str | None
    model: str
    usage: dict[str, Any]
    cost_usd: float | None
    latency_s: float
    attempts: int
    dry_run: bool = False

    def message(self) -> dict[str, Any]:
        return (self.raw.get("choices") or [{}])[0].get("message") or {}

    def finish_reason(self) -> str | None:
        return (self.raw.get("choices") or [{}])[0].get("finish_reason")


def _at_list_prices(usage: Mapping[str, Any] | None) -> bool:
    """True when :func:`usage_cost` prices an answer from its token counts (no ``usage.cost``)."""
    return (usage or {}).get("cost") is None


def usage_cost(usage: Mapping[str, Any] | None, settings: RequestSettings) -> float | None:
    """The cost an answer reports: ``usage.cost``, else its token counts at the listed
    prices (prompt tokens at the cache-write price where caching is on), else None."""
    usage = usage or {}
    if usage.get("cost") is not None:
        return float(usage["cost"])
    if settings.price_in is None or settings.price_out is None:
        return None
    if usage.get("prompt_tokens") is None and usage.get("completion_tokens") is None:
        return None
    return ((usage.get("prompt_tokens") or 0) * settings.price_in * settings.cache_write_multiplier()
            + (usage.get("completion_tokens") or 0) * settings.price_out) / 1e6


class SpendMeter:
    """Cumulative spend with a hard cap, safe across threads.

    Each attempt holds a reservation of its worst-case price (:meth:`reserve`, which
    refuses if spent plus reserved plus the new reservation would pass the cap). The
    reservation then ends in exactly one of three ways: :meth:`book` replaces it with
    the cost an answer reports, :meth:`charge` turns it into spend when the outcome is
    unknown, and :meth:`release` drops it only when nothing can have been billed. So
    the booked total never undercounts what the provider can bill, and it stays under
    the cap unless an answer reports more than its own worst-case bound, in which case
    :meth:`book` records it and raises :class:`SpendCapReached`.
    """

    def __init__(self, max_usd: float):
        if max_usd is None or not float(max_usd) > 0:
            raise ClientRefused("a positive hard spend cap (max_usd) is required")
        self.max_usd = float(max_usd)
        self.spent_usd = 0.0
        self.reserved_usd = 0.0
        self.calls = 0
        self.unknown_outcome_usd = 0.0
        self.list_price_usd = 0.0
        self.list_price_slugs: set[str] = set()
        self._lock = threading.Lock()

    def reserve(self, settings: RequestSettings, prompt_tokens: int = EST_PROMPT_TOKENS) -> float:
        worst = settings.worst_case_usd(prompt_tokens)
        if worst is None:
            raise SpendCapReached(f"{settings.slug} has no price; refusing an unbounded call")
        with self._lock:
            if self.spent_usd + self.reserved_usd + worst > self.max_usd:
                raise SpendCapReached(
                    f"the next attempt could cost ${worst:.2f}; ${self.spent_usd:.2f} spent and "
                    f"${self.reserved_usd:.2f} reserved of the ${self.max_usd:.2f} cap")
            self.reserved_usd += worst
        return worst

    def release(self, reservation: float) -> None:
        """Drop a reservation whose request cannot have been billed."""
        with self._lock:
            self.reserved_usd = max(0.0, self.reserved_usd - reservation)

    def charge(self, reservation: float) -> float:
        """Book a reservation at its full worst-case price (the outcome is unknown)."""
        with self._lock:
            self.reserved_usd = max(0.0, self.reserved_usd - reservation)
            self.calls += 1
            self.spent_usd += reservation
            self.unknown_outcome_usd += reservation
        return reservation

    def book_cost(self, cost: float, reservation: float, slug: str = "", *, list_price: bool = False) -> float:
        """Replace a reservation with the cost of an answer: reported by the provider, or
        (``list_price``) its token counts at the listed prices."""
        with self._lock:
            self.reserved_usd = max(0.0, self.reserved_usd - reservation)
            self.calls += 1
            self.spent_usd += float(cost)
            if list_price:
                self.list_price_usd += float(cost)
                self.list_price_slugs.add(slug)
            if self.spent_usd > self.max_usd:
                raise SpendCapReached(
                    f"spent ${self.spent_usd:.2f}, over the ${self.max_usd:.2f} cap, after {self.calls} "
                    f"attempts ({slug} reported ${float(cost):.4f} against a ${reservation:.4f} reservation)")
        return float(cost)

    def book(self, result: CallResult, settings: RequestSettings, reservation: float) -> float:
        """Book an answered attempt at its reported cost; without one, at the reservation."""
        cost = usage_cost(result.usage, settings)
        if cost is None:
            return self.charge(reservation)
        return self.book_cost(cost, reservation, settings.slug, list_price=_at_list_prices(result.usage))


Transport = Callable[[str, bytes, Mapping[str, str], float], tuple[int, bytes]]


def _urllib_transport(url: str, data: bytes, headers: Mapping[str, str], timeout: float) -> tuple[int, bytes]:
    request = urllib.request.Request(url, data=data, headers=dict(headers), method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 (fixed https URL)
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.read()


@dataclass
class RecordedRequest:
    """A request a dry-run client kept instead of sending."""

    body: dict[str, Any]
    body_sha256: str
    tag: dict[str, Any] = field(default_factory=dict)


class OpenRouterClient:
    """Send chat requests to OpenRouter, or record them in dry-run mode.

    Defaults follow the LEDGER runtime (180 s per request, 6 attempts, 900 s wall
    clock); the FORGE runtime used 300 s and 1,200 s, which ``configs/models.json``
    records per setting. Retryable failures (HTTP 408, 429 and 5xx, provider errors
    with those codes, unparseable bodies, transport errors) back off ``min(2**n, 30)``
    seconds. Settings with ``retry_on_length`` also retry a reply cut off at
    ``max_tokens``, as the FORGE runtime did. Every attempt, retries included, is
    reserved and then booked, charged or released on its own (see :class:`SpendMeter`).
    """

    def __init__(self, *, max_usd: float | None = None, dry_run: bool = False,
                 timeout_s: float = 180.0, max_attempts: int = 6, wall_clock_cap_s: float = 900.0,
                 app_name: str = "self-other-prediction", transport: Transport | None = None,
                 environ: Mapping[str, str] | None = None, sleep: Callable[[float], None] = time.sleep):
        self.dry_run = bool(dry_run)
        self.timeout_s = timeout_s
        self.max_attempts = max_attempts
        self.wall_clock_cap_s = wall_clock_cap_s
        self.app_name = app_name
        self.recorded: list[RecordedRequest] = []
        self._sleep = sleep
        self._lock = threading.Lock()
        if self.dry_run:
            self._key = None
            self.meter = None
            self._transport = None
            return
        env = os.environ if environ is None else environ
        key = env.get(KEY_ENV)
        if not key:
            raise ClientRefused(f"{KEY_ENV} is not set; a live client needs it (use dry_run=True to send nothing)")
        if max_usd is None:
            raise ClientRefused("a live client needs an explicit hard spend cap (max_usd)")
        self._key = key
        self.meter = SpendMeter(max_usd)
        self._transport = transport or _urllib_transport

    @property
    def spent_usd(self) -> float:
        return 0.0 if self.meter is None else self.meter.spent_usd

    def spend_record(self) -> dict[str, Any]:
        """The booked spend and the cap, with the parts that are not a cost the provider
        reported: attempts charged at their worst case, and answers booked at list prices."""
        meter = self.meter
        if meter is None:
            return {"spent_usd": 0.0}
        with meter._lock:
            record: dict[str, Any] = {"spent_usd": round(meter.spent_usd, 4), "max_usd": meter.max_usd,
                                      "attempts_booked": meter.calls,
                                      "unknown_outcome_usd": round(meter.unknown_outcome_usd, 4)}
            if meter.list_price_slugs:
                record["list_price_usd"] = round(meter.list_price_usd, 4)
                record["list_price_models"] = sorted(meter.list_price_slugs)
                record["list_price_note"] = LIST_PRICE_NOTE
        return record

    def chat(self, settings: RequestSettings, messages: Sequence[Mapping[str, Any]],
             tools: Sequence[Mapping[str, Any]] | None = None, *, tag: Mapping[str, Any] | None = None) -> CallResult:
        body = request_body(settings, messages, tools)
        if self.dry_run:
            with self._lock:
                self.recorded.append(RecordedRequest(body, body_sha256(body), dict(tag or {})))
            return CallResult(raw={"choices": [], "dry_run": True}, provider=None, model=settings.slug,
                              usage={}, cost_usd=0.0, latency_s=0.0, attempts=0, dry_run=True)
        data = json.dumps(body).encode("utf-8")
        return self._send(settings, data, prompt_token_bound(data))

    def _settle_error(self, settings: RequestSettings, status: int, raw: Any, reservation: float) -> None:
        """Book, charge or release the reservation of an attempt answered with an error."""
        usage = raw.get("usage") if isinstance(raw, dict) else None
        cost = usage_cost(usage, settings) if isinstance(usage, dict) else None
        error = raw.get("error") if isinstance(raw, dict) else None
        code = status
        if status == 200 and isinstance(error, dict) and isinstance(error.get("code"), int):
            code = error["code"]
        if cost is not None:
            self.meter.book_cost(cost, reservation, settings.slug, list_price=_at_list_prices(usage))
        elif 400 <= code < 500 and code != 408:
            self.meter.release(reservation)  # refused unprocessed (bad request, auth, credit, rate limit)
        else:
            self.meter.charge(reservation)  # 408, 5xx or an unreadable reply: it may have been billed

    def _send(self, settings: RequestSettings, data: bytes, prompt_tokens: int) -> CallResult:
        headers = {"Authorization": f"Bearer {self._key}", "Content-Type": "application/json",
                   "X-Title": self.app_name}
        started = time.monotonic()
        last_error = "no attempt made"
        for attempt in range(1, self.max_attempts + 1):
            if time.monotonic() - started > self.wall_clock_cap_s:
                break
            reservation = self.meter.reserve(settings, prompt_tokens)
            t0 = time.monotonic()
            try:
                status, payload = self._transport(BASE_URL, data, headers, self.timeout_s)
            except BaseException as error:
                if _never_sent(error):
                    self.meter.release(reservation)
                else:
                    self.meter.charge(reservation)
                if not isinstance(error, TRANSPORT_ERRORS):
                    raise
                last_error = f"transport: {error!r}"
                self._sleep(min(2 ** attempt, 30))
                continue
            latency = time.monotonic() - t0
            try:
                raw = json.loads(payload.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                raw = None
            if status != 200 or not isinstance(raw, dict) or raw.get("error"):
                self._settle_error(settings, status, raw, reservation)
                if status != 200:
                    if status in RETRYABLE:
                        last_error = f"HTTP {status}"
                        self._sleep(min(2 ** attempt, 30))
                        continue
                    raise ProviderError(f"HTTP {status}: {payload[:500].decode('utf-8', 'replace')}")
                if not isinstance(raw, dict):
                    last_error = "unparseable 200 body"
                    self._sleep(min(2 ** attempt, 30))
                    continue
                error = raw["error"]
                code = error.get("code") if isinstance(error, dict) else None
                if isinstance(code, int) and code in RETRYABLE:
                    last_error = f"provider error {code}"
                    self._sleep(min(2 ** attempt, 30))
                    continue
                raise ProviderError(f"provider error: {error}")
            usage = raw.get("usage") or {}
            result = CallResult(raw=raw, provider=raw.get("provider"), model=raw.get("model", settings.slug),
                                usage=usage, cost_usd=usage.get("cost"), latency_s=round(latency, 3),
                                attempts=attempt)
            self.meter.book(result, settings, reservation)
            if settings.retry_on_length and result.finish_reason() == "length":
                last_error = "finish_reason=length"
                continue
            return result
        raise ProviderUnavailable(f"provider unavailable past the limits ({last_error})")


# Failures of one attempt that are retried; anything else propagates after the
# reservation is settled.
TRANSPORT_ERRORS = (urllib.error.URLError, OSError, TimeoutError, http.client.HTTPException)


def _never_sent(error: BaseException) -> bool:
    """True only when the request provably never left the machine."""
    if isinstance(error, RequestNotSent):
        return True
    reason = error.reason if isinstance(error, urllib.error.URLError) else error
    return isinstance(reason, (ConnectionRefusedError, socket.gaierror, ssl.SSLCertVerificationError))


class EnvClientAdapter:
    """Lets the environment repositories' runtimes send through :class:`OpenRouterClient`.

    ``ledger.runtime.sample_policy`` and ``forge.runtime.replay.sample_policy`` call
    ``client.chat(spec, messages, tools)`` with their own ``ModelSpec`` and expect
    their own ``CallResult``. This adapter looks the slug up in ``settings_by_slug``
    (so the body is the one ``configs/models.json`` records, not whatever the spec
    carries), checks the spec agrees on the fields that reach the wire, sends through
    the shared client (dry run and spend cap included), and converts the result.
    """

    def __init__(self, client: OpenRouterClient, settings_by_slug: Mapping[str, RequestSettings],
                 result_type: type):
        self.client = client
        self.settings_by_slug = dict(settings_by_slug)
        self.result_type = result_type

    def chat(self, spec: Any, messages: Sequence[Mapping[str, Any]],
             tools: Sequence[Mapping[str, Any]] | None = None):
        settings = self.settings_by_slug.get(spec.slug)
        if settings is None:
            raise ClientRefused(f"no recorded request settings for {spec.slug}")
        if int(spec.max_tokens) != settings.max_tokens:
            raise ClientRefused(f"{spec.slug}: runtime max_tokens {spec.max_tokens} differs from the "
                                f"recorded {settings.max_tokens}")
        result = self.client.chat(settings, messages, tools)
        return self.result_type(raw=result.raw, provider=result.provider, model=result.model,
                                usage=result.usage, cost_usd=result.cost_usd, latency_s=result.latency_s,
                                attempts=result.attempts)
