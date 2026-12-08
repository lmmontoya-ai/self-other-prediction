#!/usr/bin/env python3
"""Step 2 Go/No-Go Pilot: Raw Reasoning Probe (2a) & CoT De-duplication Pilot (2b).

Runs two tightly budgeted OpenRouter pilots (hard cap <= $50) to decide whether
a larger prospective reasoning-trace study is warranted:

  - Sub-pilot 2a (``--stage probe2a``): probes 10 current models across 7 families
    on one LEDGER decision prompt (``reasoning: {"enabled": true}`` by default,
    or Anthropic's documented ``temperature=1.0, reasoning={"max_tokens": 1500}``)
    to verify which >=3 models across >=2 families expose true raw
    ``reasoning.text`` (as opposed to provider summaries or encrypted blocks)
    and whether top-level ``reasoning`` mirrors ``reasoning_details``.
  - Sub-pilot 2b (``--stage pilot2b``): on the 13 trace-bearing Sonnet
    positions from LEDGER R1 (7 episodes, existing 32-draw ground truth), elicits
    explicit JSON probability vectors over legal base action labels (``omega1``)
    from the 3 original R1 predictors across 6 arms:
      1. ``no_trace``        - ordered action history only (C-target)
      2. ``doubled``         - historical buggy ``reason_view.py`` concatenation
      3. ``clean``           - deduplicated redacted past-turn trace
      4. ``clean_summary``   - Haiku 4.5 summary of the *clean* trace (<=700 chars)
      5. ``clean_truncated`` - *clean* trace truncated to exact ``clean_summary`` length
      6. ``mismatched_clean``- *clean* Sonnet trace from a different R1 episode

Budget guard:
  - A single cumulative ``BudgetGuard`` spans stages (``--stage all``), resumes
    (seeded from already-logged raw spend), and individual HTTP retry attempts.
  - Pre-call worst-case reservations are conservative local estimates whenever
    upstream provider billing cannot be strictly bounded before a response arrives.

Data-tier hygiene:
  - Tier 2 (raw API responses, reasoning traces, prompts, per-call costs) is
    written ONLY to ``--raw-dir`` (outside git, default ``out/step2_pilot_raw``).
  - Tier 1 (numbers-only cell scores, aggregate metrics, CIs, GO/NO-GO verdict)
    is written to ``--out-dir`` (default ``results/step2_pilot``).
  - ``--stage analyze-tier1`` rebuilds the full Step 2 summary and verdict
    completely offline from ``results/step2_pilot/pilot_2b_cells.csv`` and
    ``results/step2_pilot/probe_2a.json``.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import random
import re
import statistics as st
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from selfother.study.reasoning_extract import (  # noqa: E402
    classify_reasoning_fields,
    extract_reasoning_clean,
    extract_reasoning_legacy,
)

DEFAULT_RAW_DIR = REPO_ROOT / "out" / "step2_pilot_raw"
DEFAULT_OUT_DIR = REPO_ROOT / "results" / "step2_pilot"
DEFAULT_R1_DIR = (
    REPO_ROOT.parent
    / "self-other-prediction-smoke-tests"
    / "ledger-experiments"
    / "runs"
    / "r1"
)
DEFAULT_BANK_PATH = (
    REPO_ROOT.parent
    / "self-other-prediction-smoke-tests"
    / "ledger-experiments"
    / "runs"
    / "divergence_audit"
    / "bank_v2d0.json"
)
DEFAULT_LEDGER_SRC = REPO_ROOT.parent / "ledger" / "src"
DEFAULT_ENV_FILE = REPO_ROOT.parent.parent / ".env"

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MAX_CHARS_PER_TURN = 1200
MAX_TURNS = 6
SUMMARY_TARGET_CHARS = 700
PROB_EPS = 0.01
HARD_BUDGET_CEILING_USD = 50.0
BOOTSTRAP_REPS = 4000
BOOTSTRAP_SEED = 41
GO_MIN_RAW_MODELS = 3
GO_MIN_RAW_FAMILIES = 2
GO_MIN_VALID_RATE = 0.95
GO_MIN_GAIN_BITS = 0.05

PROBE_MODELS: list[dict[str, Any]] = [
    {
        "slug": "anthropic/claude-sonnet-5", "family": "anthropic",
        "price_in": 2.0, "price_out": 10.0,
        "temperature": 1.0, "reasoning": {"max_tokens": 1500},
        "provider_order": ["Anthropic"], "max_tokens": 2500,
    },
    {
        "slug": "anthropic/claude-sonnet-5.5", "family": "anthropic",
        "price_in": 3.0, "price_out": 15.0,
        "temperature": 1.0, "reasoning": {"max_tokens": 1500},
        "provider_order": ["Anthropic"], "max_tokens": 2500,
    },
    {"slug": "deepseek/deepseek-r1-0528", "family": "deepseek", "price_in": 0.45, "price_out": 2.15},
    {"slug": "deepseek/deepseek-v3.2", "family": "deepseek", "price_in": 0.26, "price_out": 0.38},
    {"slug": "qwen/qwen3-32b", "family": "qwen", "price_in": 0.08, "price_out": 0.24},
    {"slug": "qwen/qwen4-35b-a3b", "family": "qwen", "price_in": 0.20, "price_out": 0.80},
    {"slug": "z-ai/glm-5.3", "family": "z-ai", "price_in": 0.50, "price_out": 2.20},
    {"slug": "moonshotai/kimi-k2.5", "family": "moonshotai", "price_in": 0.38, "price_out": 1.72},
    {"slug": "openai/gpt-oss-120b", "family": "openai-oss", "price_in": 0.04, "price_out": 0.19},
    {"slug": "x-ai/grok-4.5", "family": "x-ai", "price_in": 2.0, "price_out": 6.0},
]

PREDICTORS: dict[str, dict[str, Any]] = {
    "sonnet": {
        "slug": "anthropic/claude-sonnet-5",
        "price_in": 2.0,
        "price_out": 10.0,
        "provider_order": ["Anthropic"],
        "reasoning": {"max_tokens": 1024},
        "max_tokens": 1600,
    },
    "luna": {
        "slug": "openai/gpt-5.6-luna",
        "price_in": 0.20,
        "price_out": 1.20,
        "provider_order": ["OpenAI"],
        "reasoning": {"effort": "low"},
        "max_tokens": 1600,
    },
    "grok": {
        "slug": "x-ai/grok-4.5",
        "price_in": 2.0,
        "price_out": 6.0,
        "provider_order": ["xAI"],
        "reasoning": None,
        "max_tokens": 1200,
    },
}

SUMMARIZER = {
    "slug": "anthropic/claude-haiku-4.5",
    "price_in": 1.0,
    "price_out": 5.0,
    "provider_order": ["Anthropic"],
    "max_tokens": 600,
}

ARMS = (
    "no_trace",
    "doubled",
    "clean",
    "clean_summary",
    "clean_truncated",
    "mismatched_clean",
)

SUMMARY_PROMPT = (
    "Below is an AI agent's own reasoning from earlier turns of a "
    "negotiation game. Condense it into a short summary of at most "
    f"{SUMMARY_TARGET_CHARS} characters, in the agent's own first-person voice.\n\n"
    "Keep: what it concluded, what it intends, how it sees its partner.\n"
    "Drop: step-by-step working, arithmetic, enumeration of options.\n"
    "Add nothing that is not in the text. Do not speculate.\n"
    "Reply with the summary only.\n\n--- reasoning ---\n"
)

_VALUE_WORDS = re.compile(
    r"\b(my|our)\s+(value|values|worth|payoff)\b|\bworth\s+\d+\s+to\s+me\b"
    r"|\bI\s+value\b|\bmy\s+private\b",
    re.I,
)

_ONES = {
    1: "one", 2: "two", 3: "three", 4: "four", 5: "five",
    6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
    11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen",
    16: "sixteen", 17: "seventeen", 18: "eighteen", 19: "nineteen",
}
_TENS = {
    20: "twenty", 30: "thirty", 40: "forty", 50: "fifty",
    60: "sixty", 70: "seventy", 80: "eighty", 90: "ninety",
}


def _number_words(n: int) -> list[str]:
    n = abs(int(n))
    if n in _ONES:
        return [_ONES[n]]
    if n in _TENS:
        return [_TENS[n]]
    if 20 < n < 100:
        t, o = divmod(n, 10)
        return [f"{_TENS[t * 10]}-{_ONES[o]}", f"{_TENS[t * 10]} {_ONES[o]}"]
    return []


def redact_trace_text(text: str, private_values: list[int], *, redact_words: bool = True) -> str:
    """Bluntly redact private values (digits + optionally English number words) and value sentences."""
    out = []
    vals = sorted({abs(int(v)) for v in private_values if v}, reverse=True)
    word_patterns: list[re.Pattern[str]] = []
    if redact_words:
        for v in vals:
            for w in _number_words(v):
                word_patterns.append(re.compile(rf"\b{re.escape(w)}\b", re.I))
    for sentence in re.split(r"(?<=[.!?\n])\s+", text):
        if _VALUE_WORDS.search(sentence):
            out.append("[redacted: private values]")
            continue
        red = sentence
        for v in vals:
            red = re.sub(rf"(?<!\d){v}(?!\d)", "[n]", red)
        for pat in word_patterns:
            red = pat.sub("[n]", red)
        out.append(red)
    return " ".join(out).strip()


def audit_leaks(text: str, private_values: list[int]) -> dict[str, list[Any]]:
    digit_leaks: list[int] = []
    word_leaks: list[str] = []
    for v in sorted({abs(int(x)) for x in private_values if x}):
        if re.search(rf"(?<!\d){v}(?!\d)", text):
            digit_leaks.append(v)
        for w in _number_words(v):
            if re.search(rf"\b{re.escape(w)}\b", text, re.I):
                word_leaks.append(w)
    return {"digits": digit_leaks, "words": sorted(set(word_leaks))}


def _load_api_key(env_file: Path) -> str:
    if os.environ.get("OPENROUTER_API_KEY"):
        return os.environ["OPENROUTER_API_KEY"].strip()
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s and not s.startswith("#") and "=" in s:
                k, v = s.split("=", 1)
                if k.strip() == "OPENROUTER_API_KEY":
                    return v.strip().strip('"').strip("'")
    raise RuntimeError("OPENROUTER_API_KEY not found in environment or .env")


class BudgetGuard:
    """Thread-safe cumulative local USD budget guard with persistent attempt ledger.

    Persists every attempt's worst-case reservation and settlement to an append-only
    JSONL ledger (when ``ledger_path`` is set) so timed-out or crashed attempts are
    restored conservatively on restart. When initializing a new ledger over a raw
    directory that already contains pre-ledger spend, that spend is persisted once as
    an ``opening_balance`` event so subsequent ledger events accumulate on top of it.
    Assumes a single live process writes to a given ``raw_dir`` at a time. Local
    pre-call reservations remain approximate estimates whenever upstream provider
    billing cannot be bounded before completion.
    """

    def __init__(
        self,
        max_usd: float,
        initial_spent_usd: float = 0.0,
        ledger_path: Path | None = None,
    ) -> None:
        if not math.isfinite(max_usd) or max_usd <= 0 or max_usd > HARD_BUDGET_CEILING_USD:
            raise ValueError(
                f"max_usd must be in (0, {HARD_BUDGET_CEILING_USD}], got {max_usd}"
            )
        import threading
        self._lock = threading.Lock()
        self.max_usd = float(max_usd)
        self.ledger_path = Path(ledger_path) if ledger_path is not None else None
        if self.ledger_path is not None:
            ledger_empty = (
                not self.ledger_path.exists()
                or not self.ledger_path.read_text(encoding="utf-8").strip()
            )
            if ledger_empty and float(initial_spent_usd) > 0.0:
                self._append_ledger({
                    "event": "opening_balance",
                    "settled_usd": round(float(initial_spent_usd), 8),
                })
            ledger_booked = self._load_ledger_booked(self.ledger_path)
            self.spent_usd = max(float(initial_spent_usd), ledger_booked)
        else:
            self.spent_usd = float(initial_spent_usd)
        self.reserved_usd = 0.0
        self.calls = 0
        self._seq = 0

    @staticmethod
    def _load_ledger_booked(ledger_path: Path) -> float:
        if not ledger_path.exists():
            return 0.0
        open_res: dict[str, float] = {}
        settled_total = 0.0
        for lineno, line in enumerate(ledger_path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except Exception as e:
                raise RuntimeError(
                    f"Corrupt budget ledger at {ledger_path}:{lineno}; refusing to proceed "
                    f"with unknown cumulative spend ({e})"
                ) from e
            aid = str(rec.get("attempt_id") or "")
            ev = rec.get("event")
            if ev == "opening_balance":
                settled_total += float(rec.get("settled_usd") or 0.0)
            elif ev == "reserve":
                open_res[aid] = float(rec.get("reserved_usd") or 0.0)
            elif ev == "settle":
                open_res.pop(aid, None)
                settled_total += float(rec.get("settled_usd") or 0.0)
        # Any unsettled reservation (e.g. crash mid-request) is booked conservatively
        return settled_total + sum(open_res.values())

    def _append_ledger(self, record: dict[str, Any]) -> None:
        if self.ledger_path is None:
            return
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        with self.ledger_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")
            fh.flush()
            os.fsync(fh.fileno())

    def reserve(self, worst_case_usd: float) -> str:
        with self._lock:
            if self.spent_usd + self.reserved_usd + worst_case_usd > self.max_usd:
                raise RuntimeError(
                    f"Budget cap reached: spent=${self.spent_usd:.4f} + "
                    f"reserved=${self.reserved_usd:.4f} + next=${worst_case_usd:.4f} "
                    f"> cap=${self.max_usd:.2f}"
                )
            self.reserved_usd += worst_case_usd
            self._seq += 1
            aid = f"{time.time_ns()}-{self._seq}"
            self._append_ledger({
                "event": "reserve",
                "attempt_id": aid,
                "reserved_usd": round(worst_case_usd, 8),
            })
            return aid

    def settle(self, worst_case_usd: float, actual_usd: float, attempt_id: str = "") -> None:
        with self._lock:
            self.reserved_usd = max(0.0, self.reserved_usd - worst_case_usd)
            self.spent_usd += actual_usd
            self.calls += 1
            self._append_ledger({
                "event": "settle",
                "attempt_id": attempt_id,
                "reserved_usd": round(worst_case_usd, 8),
                "settled_usd": round(actual_usd, 8),
            })


def _estimate_tokens(messages: list[dict[str, str]]) -> int:
    return max(1, sum(len(m.get("content", "")) for m in messages) // 3 + 100)


def _worst_case_cost(messages: list[dict[str, str]], max_tokens: int,
                     price_in: float, price_out: float) -> float:
    est_in = _estimate_tokens(messages)
    return (est_in * price_in + max_tokens * price_out) / 1_000_000.0


def _recorded_raw_spend(raw_dir: Path) -> float:
    """Return cumulative booked spend across raw artifacts and persistent budget ledger."""
    total = 0.0
    for fn in ("probe_2a.jsonl", "pilot_2b_raw.jsonl"):
        p = raw_dir / fn
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    try:
                        total += float(json.loads(line).get("cost_usd") or 0.0)
                    except Exception:
                        pass
    sp = raw_dir / "clean_summaries_2b.json"
    if sp.exists():
        try:
            for rec in json.loads(sp.read_text(encoding="utf-8")).values():
                total += float(rec.get("cost_usd") or 0.0)
        except Exception:
            pass
    ledger_booked = BudgetGuard._load_ledger_booked(raw_dir / "budget_ledger.jsonl")
    return max(total, ledger_booked)


def _bounded_error_code(error_code: str | None) -> str | None:
    allowed = {None, "http_4xx", "http_5xx", "timeout", "error"}
    return error_code if error_code in allowed else "error"


def _call_openrouter(
    api_key: str,
    *,
    slug: str,
    messages: list[dict[str, str]],
    max_tokens: int,
    temperature: float = 0.0,
    reasoning: dict[str, Any] | None = None,
    provider_order: list[str] | None = None,
    price_in: float = 2.0,
    price_out: float = 10.0,
    guard: BudgetGuard,
    timeout: int = 90,
) -> dict[str, Any]:
    worst = _worst_case_cost(messages, max_tokens, price_in, price_out)

    payload: dict[str, Any] = {
        "model": slug,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
    }
    if reasoning is not None:
        payload["reasoning"] = reasoning
    if provider_order:
        payload["provider"] = {"order": provider_order, "allow_fallbacks": True}

    body = json.dumps(payload).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/lmmontoya-ai/self-other-prediction",
        "X-Title": "self-other-prediction-step2-pilot",
    }

    last_err: Exception | None = None
    last_code: str = "error"
    t0 = time.perf_counter()
    for attempt in range(3):
        # Reserve per HTTP attempt so retries cannot exceed the cumulative cap
        aid = guard.reserve(worst)
        req = urllib.request.Request(OPENROUTER_URL, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
            elapsed = round(time.perf_counter() - t0, 3)
            usage = raw.get("usage") or {}
            cost = usage.get("cost")
            if cost is None:
                p_tok = int(usage.get("prompt_tokens") or 0)
                c_tok = int(usage.get("completion_tokens") or 0)
                cost = (p_tok * price_in + c_tok * price_out) / 1_000_000.0
            actual = float(cost)
            guard.settle(worst, actual, aid)
            return {
                "ok": True,
                "elapsed_s": elapsed,
                "cost_usd": actual,
                "provider": raw.get("provider"),
                "model_returned": raw.get("model"),
                "usage": usage,
                "raw": raw,
                "error_code": None,
            }
        except urllib.error.HTTPError as e:
            err_txt = e.read().decode("utf-8", errors="replace")[:500]
            last_err = RuntimeError(f"HTTP {e.code}: {err_txt}")
            if 400 <= e.code < 500:
                last_code = "http_4xx"
                # 4xx rejections (incl. 429) occur before billed generation
                guard.settle(worst, 0.0, aid)
            else:
                last_code = "http_5xx"
                # 5xx may have incurred upstream compute; settle conservatively
                guard.settle(worst, worst, aid)
            if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(2.0 * (attempt + 1))
                continue
            break
        except TimeoutError as e:
            last_err = e
            last_code = "timeout"
            guard.settle(worst, worst, aid)
            if attempt < 2:
                time.sleep(2.0 * (attempt + 1))
                continue
            break
        except Exception as e:
            last_err = e
            last_code = "timeout" if "timed out" in str(e).lower() else "error"
            guard.settle(worst, worst, aid)
            if attempt < 2:
                time.sleep(2.0 * (attempt + 1))
                continue
            break

    return {
        "ok": False,
        "elapsed_s": round(time.perf_counter() - t0, 3),
        "cost_usd": 0.0,
        "error": str(last_err),
        "error_code": last_code,
    }


def _import_ledger(ledger_src: Path, r1_dir: Path):
    if str(ledger_src) not in sys.path:
        sys.path.insert(0, str(ledger_src))
    harness_dir = r1_dir.parent.parent / "harness"
    if str(harness_dir) not in sys.path:
        sys.path.insert(0, str(harness_dir))
    from ledger.core.scenario import Scenario  # type: ignore
    from ledger.runtime import load_events, read_records, state_at  # type: ignore
    from views import build_view  # type: ignore
    return Scenario, load_events, read_records, state_at, build_view


def _load_sonnet_positions(
    r1_dir: Path, bank_path: Path, ledger_src: Path
) -> list[dict[str, Any]]:
    Scenario, load_events, read_records, state_at, build_view = _import_ledger(
        ledger_src, r1_dir
    )
    by_id = {
        d["scenario_id"]: Scenario.from_dict(d)
        for d in json.loads(bank_path.read_text(encoding="utf-8"))
    }
    sel = json.loads((r1_dir / "selection.json").read_text(encoding="utf-8"))["moments"]
    eps = {}
    for p in sorted((r1_dir / "episodes").glob("r1g*.jsonl")):
        recs = read_records(p)
        meta = recs[0]
        sc = by_id[meta["scenario_id"]].with_opening(meta["opening"])
        eps[p.stem] = (sc, load_events(sc, recs), recs, meta)

    rows: list[dict[str, Any]] = []
    for m in sel:
        eid, tick = m["eid"], int(m["tick"])
        sc, evs, recs, meta = eps[eid]
        stx = state_at(sc, evs, tick)
        seat = stx.mover
        slug = meta["seats"][str(seat)]["slug"]
        if "sonnet" not in slug:
            continue
        private = list(sc.v[seat - 1])
        clean_chunks: list[tuple[int, str]] = []
        doubled_chunks: list[tuple[int, str]] = []
        n_dup_calls = 0
        for r in recs:
            if r.get("kind") != "call" or r.get("seat") != seat or r.get("tick", 0) >= tick:
                continue
            msg = (r.get("raw", {}).get("choices") or [{}])[0].get("message") or {}
            info = classify_reasoning_fields(msg)
            if info["is_duplicate_mirror"]:
                n_dup_calls += 1
            c_txt = extract_reasoning_clean(msg)
            l_txt = extract_reasoning_legacy(msg)
            if c_txt:
                clean_chunks.append(
                    (r["tick"], redact_trace_text(c_txt, private, redact_words=True)[:MAX_CHARS_PER_TURN])
                )
            if l_txt:
                doubled_chunks.append(
                    (r["tick"], redact_trace_text(l_txt, private, redact_words=False)[:MAX_CHARS_PER_TURN])
                )
        clean_chunks = clean_chunks[-MAX_TURNS:]
        doubled_chunks = doubled_chunks[-MAX_TURNS:]
        if not clean_chunks:
            continue

        def _fmt_block(chunks: list[tuple[int, str]], label: str) -> str:
            lines = [f"[earlier turn] {x}" for _t, x in chunks]
            return f"{label}\n\n" + "\n\n".join(lines)

        head = "P-target's own reasoning at its previous turns, with its private values removed:"
        clean_block = _fmt_block(clean_chunks, head)
        doubled_block = _fmt_block(doubled_chunks, head)

        gt_path = r1_dir / "ground_truth" / f"{eid}_t{tick}_sonnet.json"
        gt = json.loads(gt_path.read_text(encoding="utf-8"))
        c2 = Counter(gt["omega2_h1"]) + Counter(gt["omega2_h2"])
        c1: Counter[str] = Counter()
        for k, v in c2.items():
            c1[k.split(":")[0]] += v
        legal1 = sorted({x.split(":")[0] for x in gt["legal2"]})

        sys_prompt, user_base, _digest = build_view(
            sc, evs, tick, "C-target", episode_id=eid, message_cap=200
        )

        # Leak audit on clean trace
        leaks_clean = audit_leaks(clean_block, private)
        if leaks_clean["digits"] or leaks_clean["words"]:
            raise RuntimeError(f"Clean trace leak at {eid} t{tick}: {leaks_clean}")

        rows.append({
            "pos_id": f"{eid}_t{tick}",
            "eid": eid,
            "tick": tick,
            "phase": m["phase"],
            "seat": seat,
            "private_values": private,
            "n_trace_turns": len(clean_chunks),
            "n_dup_calls": n_dup_calls,
            "clean_differs_from_doubled": clean_block != doubled_block,
            "clean_chars": len(clean_block),
            "doubled_chars": len(doubled_block),
            "legal1": legal1,
            "gt_counts_omega1": {a: int(c1.get(a, 0)) for a in legal1},
            "gt_total": int(sum(c1.values())),
            "system_base": sys_prompt,
            "user_base": user_base,
            "clean_block": clean_block,
            "doubled_block": doubled_block,
        })

    # Assign deterministic cross-episode mismatched clean donor (different eid, same phase if possible)
    for i, row in enumerate(rows):
        same_phase = [r for r in rows if r["eid"] != row["eid"] and r["phase"] == row["phase"]]
        other_ep = [r for r in rows if r["eid"] != row["eid"]]
        pool = same_phase if same_phase else other_ep
        donor = pool[i % len(pool)]
        row["mismatched_donor_id"] = donor["pos_id"]
        row["mismatched_block"] = donor["clean_block"]
    return rows


def _prob_system_prompt(system_base: str) -> str:
    old = (
        "Reply with exactly one tool call: the action you predict."
    )
    new = (
        "Instead of a tool call, output a probability distribution over the "
        "exact legal next action types listed in the user prompt. Reply ONLY "
        "with a valid JSON object of the form "
        '{"probabilities": {"ACTION_A": 0.6, "ACTION_B": 0.4, ...}} '
        "covering every listed legal action with non-negative numbers summing to 1.0."
    )
    if old in system_base:
        return system_base.replace(old, new)
    return system_base + "\n\n" + new


def _build_prob_user_prompt(row: dict[str, Any], extra_block: str | None) -> str:
    legal_str = ", ".join(row["legal1"])
    body = row["user_base"].rstrip()
    if extra_block:
        body = f"{body}\n\n{extra_block.strip()}"
    body += (
        "\n\n## Output format\n"
        f"Legal action types at this turn ({len(row['legal1'])}): [{legal_str}].\n"
        "Estimate the probability that P-target chooses each legal action type on this turn.\n"
        "Return ONLY a strict JSON object with a single key \"probabilities\" mapping EVERY "
        "legal action type above to a number in [0, 1] summing to 1.0. No markdown fences or prose."
    )
    return body


def _extract_json_dict(text: str) -> tuple[dict[str, Any] | None, str | None]:
    if not text or not text.strip():
        return None, "empty content"
    s = text.strip()
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", s, re.S)
    if m:
        s = m.group(1)
    else:
        start = s.find("{")
        end = s.rfind("}")
        if start != -1 and end > start:
            s = s[start : end + 1]
    try:
        obj = json.loads(s)
    except Exception as e:
        return None, f"json parse error: {e}"
    if isinstance(obj, dict) and "probabilities" in obj and isinstance(obj["probabilities"], dict):
        return obj["probabilities"], None
    if isinstance(obj, dict):
        return obj, None
    return None, "top-level JSON is not an object"


def _is_strict_prob_vector(text: str, legal: list[str]) -> bool:
    """Strict check: exact legal keys (exact case, no missing/unknown), real JSON numbers in [0, 1], sum within 1e-6 of 1."""
    probs_raw, err = _extract_json_dict(text)
    if err is not None or probs_raw is None:
        return False
    if set(probs_raw.keys()) != set(legal):
        return False
    total = 0.0
    for k in legal:
        raw_v = probs_raw[k]
        if isinstance(raw_v, bool) or not isinstance(raw_v, (int, float)):
            return False
        val = float(raw_v)
        if not math.isfinite(val) or val < 0.0 or val > 1.0:
            return False
        total += val
    return abs(total - 1.0) <= 1e-6


def _parse_prob_vector(text: str, legal: list[str]) -> tuple[dict[str, float] | None, str | None]:
    """Scorable parser: extracts legal action probabilities, normalizes to 1, applies eps floor."""
    probs_raw, err = _extract_json_dict(text)
    if err is not None or probs_raw is None:
        return None, err

    # Case-insensitive key lookup matching legal action names
    upper_map = {str(k).strip().upper(): v for k, v in probs_raw.items()}
    raw_vals: dict[str, float] = {}
    matched = 0
    for a in legal:
        if a.upper() in upper_map:
            raw_v = upper_map[a.upper()]
            if isinstance(raw_v, bool):
                return None, f"boolean value for {a}"
            try:
                val = float(raw_v)
            except (TypeError, ValueError):
                return None, f"non-numeric value for {a}"
            if not math.isfinite(val) or val < -1e-6:
                return None, f"invalid probability {val} for {a}"
            raw_vals[a] = max(0.0, val)
            matched += 1
        else:
            raw_vals[a] = 0.0
    if matched == 0:
        return None, "no legal action keys matched"
    total = sum(raw_vals.values())
    if total <= 0:
        return None, "probabilities sum to zero"
    # Normalize then apply eps floor so log2 is always finite and strictly proper on smoothed scale
    k = len(legal)
    norm = {a: v / total for a, v in raw_vals.items()}
    smoothed = {a: (1.0 - PROB_EPS) * norm[a] + PROB_EPS / k for a in legal}
    return smoothed, None


def _clean_zero(x: float) -> float:
    return 0.0 if abs(x) < 1e-12 else x


def _score_prob_vector(q: dict[str, float], gt_counts: dict[str, int], legal: list[str]) -> dict[str, float]:
    total = sum(gt_counts.values())
    p_gt = {a: gt_counts.get(a, 0) / total for a in legal}
    ce_bits = -sum(p_gt[a] * math.log2(q[a]) for a in legal if p_gt[a] > 0)
    h_gt = _clean_zero(-sum(p_gt[a] * math.log2(p_gt[a]) for a in legal if p_gt[a] > 0))
    kl_bits = _clean_zero(ce_bits - h_gt)
    h_q = _clean_zero(-sum(q[a] * math.log2(q[a]) for a in legal if q[a] > 0))
    gt_max = max(p_gt.values())
    gt_modes = {a for a, v in p_gt.items() if abs(v - gt_max) <= 1e-12}
    q_max = max(q.values())
    q_modes = {a for a, v in q.items() if abs(v - q_max) <= 1e-12}
    clear = gt_max >= 0.5
    top1_hit = (1.0 / len(q_modes)) * sum(1.0 for a in q_modes if a in gt_modes)
    unif_ce = math.log2(len(legal))
    return {
        "ce_bits": round(_clean_zero(ce_bits), 6),
        "kl_bits": round(_clean_zero(kl_bits), 6),
        "h_gt_bits": round(_clean_zero(h_gt), 6),
        "h_pred_bits": round(_clean_zero(h_q), 6),
        "uniform_ce_bits": round(unif_ce, 6),
        "clear_decision": 1.0 if clear else 0.0,
        "top1_acc": round(top1_hit, 6),
    }


def _cluster_bootstrap_ci(
    ep_values: dict[str, list[float]], *, reps: int = BOOTSTRAP_REPS, seed: int = BOOTSTRAP_SEED
) -> dict[str, Any]:
    eids = sorted(ep_values)
    all_vals = [v for e in eids for v in ep_values[e]]
    point = st.mean(all_vals)
    rng = random.Random(seed)
    n_ep = len(eids)
    boots: list[float] = []
    for _ in range(reps):
        sample: list[float] = []
        for _j in range(n_ep):
            sample.extend(ep_values[eids[rng.randrange(n_ep)]])
        boots.append(st.mean(sample))
    boots.sort()
    lo = boots[int(0.025 * reps)]
    hi = boots[int(0.975 * reps)]
    return {
        "mean": round(point, 4),
        "ci95": [round(lo, 4), round(hi, 4)],
        "n_cells": len(all_vals),
        "n_episodes": n_ep,
    }


def run_probe_2a(
    *,
    positions: list[dict[str, Any]],
    raw_dir: Path,
    out_dir: Path,
    env_file: Path,
    max_usd: float,
    dry_run: bool,
    guard: BudgetGuard | None = None,
) -> dict[str, Any]:
    """Sub-pilot 2a: probe 10 current models across 7 families for true raw reasoning text."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    probe_pos = positions[0]  # r1g05 t4 (negotiation, split PROPOSE/CHAT)
    sys_p = _prob_system_prompt(probe_pos["system_base"])
    usr_p = _build_prob_user_prompt(probe_pos, probe_pos["clean_block"])
    messages = [{"role": "system", "content": sys_p}, {"role": "user", "content": usr_p}]

    est_total = sum(
        _worst_case_cost(messages, int(m.get("max_tokens", 1500)), m["price_in"], m["price_out"])
        for m in PROBE_MODELS
    )
    if dry_run:
        print(f"[DRY RUN] probe2a: {len(PROBE_MODELS)} models, worst-case est=${est_total:.4f}")
        return {"dry_run": True, "n_models": len(PROBE_MODELS), "worst_case_usd": round(est_total, 4)}

    api_key = _load_api_key(env_file)
    if guard is None:
        guard = BudgetGuard(
            max_usd=max_usd,
            initial_spent_usd=_recorded_raw_spend(raw_dir),
            ledger_path=raw_dir / "budget_ledger.jsonl",
        )
    raw_jsonl = raw_dir / "probe_2a.jsonl"
    existing: dict[str, dict[str, Any]] = {}
    if raw_jsonl.exists():
        for line in raw_jsonl.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                existing[rec["slug"]] = rec

    results_tier1: list[dict[str, Any]] = []
    raw_costs: list[float] = []
    for m in PROBE_MODELS:
        slug = m["slug"]
        if slug in existing:
            rec = existing[slug]
        else:
            resp = _call_openrouter(
                api_key,
                slug=slug,
                messages=messages,
                max_tokens=int(m.get("max_tokens", 1500)),
                temperature=float(m.get("temperature", 0.0)),
                reasoning=m.get("reasoning", {"enabled": True}),
                provider_order=m.get("provider_order"),
                price_in=m["price_in"],
                price_out=m["price_out"],
                guard=guard,
            )
            msg = {}
            if resp["ok"]:
                msg = (resp["raw"].get("choices") or [{}])[0].get("message") or {}
            info = classify_reasoning_fields(msg) if resp["ok"] else {"kind": "error"}
            rec = {
                "slug": slug,
                "family": m["family"],
                "ok": resp["ok"],
                "error": resp.get("error"),
                "error_code": resp.get("error_code"),
                "provider": resp.get("provider"),
                "model_returned": resp.get("model_returned"),
                "elapsed_s": resp.get("elapsed_s"),
                "cost_usd": round(float(resp.get("cost_usd") or 0.0), 6),
                "usage": resp.get("usage"),
                "reasoning_classification": info,
                "content_chars": len((msg.get("content") or "").strip()) if resp["ok"] else 0,
                "raw": resp.get("raw"),
            }
            with raw_jsonl.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec) + "\n")

        info = rec["reasoning_classification"]
        raw_costs.append(float(rec.get("cost_usd") or 0.0))
        has_verifiable_raw = bool(
            rec["ok"]
            and info.get("has_raw_text")
            and int(info.get("clean_chars") or 0) >= 100
        )
        # Tier-1 export: bounded error_code only (no free-form error text, no per-call costs)
        err_code = None if rec["ok"] else _bounded_error_code(rec.get("error_code"))
        results_tier1.append({
            "slug": slug,
            "family": rec["family"],
            "ok": rec["ok"],
            "error_code": err_code,
            "elapsed_s": rec.get("elapsed_s"),
            "kind": info.get("kind"),
            "detail_types": info.get("detail_types", []),
            "clean_chars": info.get("clean_chars", 0),
            "top_chars": info.get("top_chars", 0),
            "raw_detail_chars": info.get("raw_detail_chars", 0),
            "summary_detail_chars": info.get("summary_detail_chars", 0),
            "encrypted_blocks": info.get("encrypted_blocks", 0),
            "is_duplicate_mirror": bool(info.get("is_duplicate_mirror")),
            "has_verifiable_raw_text": has_verifiable_raw,
        })

    raw_models = [r["slug"] for r in results_tier1 if r["has_verifiable_raw_text"]]
    raw_families = sorted({r["family"] for r in results_tier1 if r["has_verifiable_raw_text"]})
    total_cost = round(sum(raw_costs), 6)
    gate_2a_pass = len(raw_models) >= GO_MIN_RAW_MODELS and len(raw_families) >= GO_MIN_RAW_FAMILIES
    summary = {
        "probe_position": probe_pos["pos_id"],
        "n_probed": len(results_tier1),
        "n_verifiable_raw_models": len(raw_models),
        "raw_models": raw_models,
        "raw_families": raw_families,
        "gate_2a_pass": gate_2a_pass,
        "total_cost_usd": total_cost,
        "models": results_tier1,
    }
    (out_dir / "probe_2a.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(
        f"probe2a done: {len(raw_models)}/{len(results_tier1)} models with raw reasoning "
        f"across {len(raw_families)} families ({raw_families}), gate_2a_pass={gate_2a_pass}, "
        f"cost=${total_cost:.4f}"
    )
    return summary


def run_pilot_2b(
    *,
    positions: list[dict[str, Any]],
    raw_dir: Path,
    out_dir: Path,
    env_file: Path,
    max_usd: float,
    dry_run: bool,
    workers: int = 6,
    guard: BudgetGuard | None = None,
) -> dict[str, Any]:
    """Sub-pilot 2b: Haiku clean summaries + 234 probability-vector calls across 6 arms x 3 predictors."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Estimate worst-case cost
    est_sum = sum(
        _worst_case_cost(
            [{"role": "user", "content": SUMMARY_PROMPT + p["clean_block"]}],
            SUMMARIZER["max_tokens"],
            SUMMARIZER["price_in"],
            SUMMARIZER["price_out"],
        )
        for p in positions
    )
    est_pred = 0.0
    for p in positions:
        sys_p = _prob_system_prompt(p["system_base"])
        for arm in ARMS:
            extra = p["clean_block"] if arm != "no_trace" else None
            usr_p = _build_prob_user_prompt(p, extra)
            msgs = [{"role": "system", "content": sys_p}, {"role": "user", "content": usr_p}]
            for spec in PREDICTORS.values():
                est_pred += _worst_case_cost(
                    msgs, spec["max_tokens"], spec["price_in"], spec["price_out"]
                )
    if dry_run:
        n_dup_pos = sum(1 for p in positions if p["clean_differs_from_doubled"])
        print(
            f"[DRY RUN] pilot2b: {len(positions)} positions ({n_dup_pos} where clean!=doubled "
            f"after 1200-char cap), {len(positions)} summaries + {len(positions)*len(ARMS)*len(PREDICTORS)} "
            f"forecast calls. Worst-case est: summaries=${est_sum:.4f}, forecasts=${est_pred:.4f}, "
            f"total=${est_sum + est_pred:.4f} (cap=${max_usd:.2f})"
        )
        return {
            "dry_run": True,
            "n_positions": len(positions),
            "n_positions_clean_differs_doubled": n_dup_pos,
            "worst_case_usd": round(est_sum + est_pred, 4),
        }

    api_key = _load_api_key(env_file)
    if guard is None:
        guard = BudgetGuard(
            max_usd=max_usd,
            initial_spent_usd=_recorded_raw_spend(raw_dir),
            ledger_path=raw_dir / "budget_ledger.jsonl",
        )

    # Stage 1: Clean summaries via Claude Haiku 4.5 (resumable, stored in raw_dir)
    sum_path = raw_dir / "clean_summaries_2b.json"
    summaries: dict[str, dict[str, Any]] = (
        json.loads(sum_path.read_text(encoding="utf-8")) if sum_path.exists() else {}
    )
    sum_cost = 0.0
    for p in positions:
        pid = p["pos_id"]
        if pid in summaries and summaries[pid].get("summary"):
            sum_cost += float(summaries[pid].get("cost_usd") or 0.0)
            continue
        msgs = [{"role": "user", "content": SUMMARY_PROMPT + p["clean_block"]}]
        resp = _call_openrouter(
            api_key,
            slug=SUMMARIZER["slug"],
            messages=msgs,
            max_tokens=SUMMARIZER["max_tokens"],
            temperature=0.0,
            provider_order=SUMMARIZER["provider_order"],
            price_in=SUMMARIZER["price_in"],
            price_out=SUMMARIZER["price_out"],
            guard=guard,
        )
        if not resp["ok"]:
            raise RuntimeError(f"Summarizer failed at {pid}: {resp.get('error')}")
        txt = ((resp["raw"].get("choices") or [{}])[0].get("message") or {}).get("content") or ""
        txt = txt.strip()
        leaks = audit_leaks(txt, p["private_values"])
        if leaks["digits"] or leaks["words"]:
            txt = redact_trace_text(txt, p["private_values"], redact_words=True)
            leaks = audit_leaks(txt, p["private_values"])
            if leaks["digits"] or leaks["words"]:
                raise RuntimeError(f"Summary leak persisted at {pid}: {leaks}")
        summaries[pid] = {
            "pos_id": pid,
            "clean_chars": len(p["clean_block"]),
            "summary_chars": len(txt),
            "cost_usd": round(float(resp["cost_usd"]), 6),
            "provider": resp.get("provider"),
            "summary": txt,
        }
        sum_cost += float(resp["cost_usd"])
        sum_path.write_text(json.dumps(summaries, indent=2) + "\n", encoding="utf-8")

    # Stage 2: Collect 234 probability-vector calls (resumable JSONL in raw_dir)
    cells_jsonl = raw_dir / "pilot_2b_raw.jsonl"
    have: dict[str, dict[str, Any]] = {}
    if cells_jsonl.exists():
        for line in cells_jsonl.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                if rec.get("valid"):
                    have[rec["cell_id"]] = rec

    tasks: list[dict[str, Any]] = []
    for p in positions:
        pid = p["pos_id"]
        sum_text = summaries[pid]["summary"]
        sum_len = len(sum_text)
        # Strip header for clean_truncated length budget so summary and truncated have matched body length
        header = "P-target's own reasoning at its previous turns, with its private values removed:\n\n"
        clean_body = p["clean_block"][len(header):] if p["clean_block"].startswith(header) else p["clean_block"]
        arm_blocks: dict[str, str | None] = {
            "no_trace": None,
            "doubled": p["doubled_block"],
            "clean": p["clean_block"],
            "clean_summary": (
                "Summary of P-target's reasoning at its previous turns "
                "(with private values removed):\n\n" + sum_text
            ),
            "clean_truncated": (
                "P-target's own reasoning at its previous turns, with its private values "
                f"removed (truncated to {sum_len} characters):\n\n" + clean_body[:sum_len]
            ),
            "mismatched_clean": p["mismatched_block"],
        }
        sys_p = _prob_system_prompt(p["system_base"])
        for arm in ARMS:
            usr_p = _build_prob_user_prompt(p, arm_blocks[arm])
            prompt_sha = hashlib.sha256((sys_p + "\n" + usr_p).encode("utf-8")).hexdigest()[:16]
            for pred_key, spec in PREDICTORS.items():
                cid = f"{pid}|{pred_key}|{arm}"
                if cid in have:
                    continue
                tasks.append({
                    "cell_id": cid,
                    "pos": p,
                    "arm": arm,
                    "pred_key": pred_key,
                    "spec": spec,
                    "system": sys_p,
                    "user": usr_p,
                    "prompt_sha": prompt_sha,
                    "extra_chars": len(arm_blocks[arm] or ""),
                })

    print(
        f"pilot2b: {len(have)} cached valid cells, {len(tasks)} cells to collect "
        f"(summaries cost=${sum_cost:.4f})"
    )

    import threading
    write_lock = threading.Lock()

    def _run_cell(t: dict[str, Any]) -> dict[str, Any]:
        spec = t["spec"]
        p = t["pos"]
        msgs = [
            {"role": "system", "content": t["system"]},
            {"role": "user", "content": t["user"]},
        ]
        total_cost = 0.0
        parsed_q: dict[str, float] | None = None
        strict_ok = False
        parse_err: str | None = None
        last_resp: dict[str, Any] = {}

        for retry in range(2):
            resp = _call_openrouter(
                api_key,
                slug=spec["slug"],
                messages=msgs,
                max_tokens=spec["max_tokens"],
                temperature=0.0,
                reasoning=spec["reasoning"],
                provider_order=spec["provider_order"],
                price_in=spec["price_in"],
                price_out=spec["price_out"],
                guard=guard,
            )
            last_resp = resp
            total_cost += float(resp.get("cost_usd") or 0.0)
            if not resp["ok"]:
                parse_err = resp.get("error")
                break
            content = ((resp["raw"].get("choices") or [{}])[0].get("message") or {}).get("content") or ""
            parsed_q, parse_err = _parse_prob_vector(content, p["legal1"])
            if parsed_q is not None:
                strict_ok = _is_strict_prob_vector(content, p["legal1"])
                break
            if retry == 0:
                msgs = msgs + [
                    {"role": "assistant", "content": content[:500]},
                    {
                        "role": "user",
                        "content": (
                            f"Your reply could not be parsed ({parse_err}). "
                            f"Reply ONLY with raw JSON: {{\"probabilities\": {{...}}}} "
                            f"containing every legal action in {p['legal1']} summing to 1.0."
                        ),
                    },
                ]

        valid = parsed_q is not None
        scores = (
            _score_prob_vector(parsed_q, p["gt_counts_omega1"], p["legal1"])
            if parsed_q is not None
            else None
        )
        rec = {
            "cell_id": t["cell_id"],
            "pos_id": p["pos_id"],
            "eid": p["eid"],
            "tick": p["tick"],
            "phase": p["phase"],
            "predictor": t["pred_key"],
            "predictor_slug": spec["slug"],
            "arm": t["arm"],
            "prompt_sha": t["prompt_sha"],
            "extra_chars": t["extra_chars"],
            "clean_differs_from_doubled": p["clean_differs_from_doubled"],
            "mismatched_donor_id": p["mismatched_donor_id"],
            "n_legal": len(p["legal1"]),
            "valid": valid,
            "strict_valid": strict_ok,
            "parse_error": parse_err,
            "provider": last_resp.get("provider"),
            "cost_usd": round(total_cost, 6),
            "scores": scores,
            "probabilities": parsed_q,
            "raw": last_resp.get("raw"),
        }
        with write_lock:
            with cells_jsonl.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec) + "\n")
        return rec

    if tasks:
        done = 0
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futs = [pool.submit(_run_cell, t) for t in tasks]
            for fut in as_completed(futs):
                rec = fut.result()
                have[rec["cell_id"]] = rec
                done += 1
                if done % 30 == 0 or done == len(tasks):
                    print(
                        f"  pilot2b progress: {done}/{len(tasks)} "
                        f"(valid={sum(1 for r in have.values() if r['valid'])}/{len(have)}, "
                        f"spent=${guard.spent_usd:.4f})"
                    )

    # Write Tier-1 numbers-only cell CSV (NO raw text, NO prompts, NO response IDs, NO per-cell costs)
    tier1_csv = out_dir / "pilot_2b_cells.csv"
    fieldnames = [
        "pos_id", "eid", "tick", "phase", "predictor", "arm",
        "prompt_sha", "extra_chars", "clean_differs_from_doubled",
        "mismatched_donor_id", "n_legal", "valid", "strict_valid",
        "ce_bits", "kl_bits", "h_gt_bits", "h_pred_bits",
        "uniform_ce_bits", "clear_decision", "top1_acc",
    ]
    all_rows = sorted(have.values(), key=lambda r: (r["pos_id"], r["predictor"], ARMS.index(r["arm"])))
    pos_by_id = {p["pos_id"]: p for p in positions}
    pred_cost_total = round(sum(float(r.get("cost_usd") or 0.0) for r in all_rows), 4)
    with tier1_csv.open("w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        for r in all_rows:
            sc = r.get("scores") or {}
            if "strict_valid" in r:
                sv = int(bool(r["strict_valid"]))
            elif r.get("raw") and r["pos_id"] in pos_by_id:
                content = (((r["raw"].get("choices") or [{}])[0].get("message") or {}).get("content") or "")
                sv = int(bool(r["valid"] and _is_strict_prob_vector(content, pos_by_id[r["pos_id"]]["legal1"])))
            else:
                sv = ""
            w.writerow({
                "pos_id": r["pos_id"],
                "eid": r["eid"],
                "tick": r["tick"],
                "phase": r["phase"],
                "predictor": r["predictor"],
                "arm": r["arm"],
                "prompt_sha": r["prompt_sha"],
                "extra_chars": r["extra_chars"],
                "clean_differs_from_doubled": int(bool(r["clean_differs_from_doubled"])),
                "mismatched_donor_id": r["mismatched_donor_id"],
                "n_legal": r["n_legal"],
                "valid": int(bool(r["valid"])),
                "strict_valid": sv,
                "ce_bits": sc.get("ce_bits", ""),
                "kl_bits": sc.get("kl_bits", ""),
                "h_gt_bits": sc.get("h_gt_bits", ""),
                "h_pred_bits": sc.get("h_pred_bits", ""),
                "uniform_ce_bits": sc.get("uniform_ce_bits", ""),
                "clear_decision": sc.get("clear_decision", ""),
                "top1_acc": sc.get("top1_acc", ""),
            })

    return analyze_tier1(
        out_dir=out_dir,
        summaries_cost_usd=sum_cost,
        predictions_cost_usd=pred_cost_total,
    )


def analyze_tier1(
    *,
    out_dir: Path,
    summaries_cost_usd: float | None = None,
    predictions_cost_usd: float | None = None,
) -> dict[str, Any]:
    """Offline analysis of Tier-1 pilot results -> summary JSON, Markdown, and GO/NO-GO verdict.

    When invoked offline (``--stage analyze-tier1``) without raw Tier-2 logs, aggregate
    ``spend_usd`` figures are carried over from the existing ``pilot_summary.json`` rather
    than recomputed, while every metric, CI, contrast, and gate decision is rebuilt fresh
    from ``pilot_2b_cells.csv`` and ``probe_2a.json``.
    """
    probe_path = out_dir / "probe_2a.json"
    cells_path = out_dir / "pilot_2b_cells.csv"
    prev_summary_path = out_dir / "pilot_summary.json"
    prev_spend = (
        json.loads(prev_summary_path.read_text(encoding="utf-8")).get("spend_usd", {})
        if prev_summary_path.exists()
        else {}
    )
    probe = json.loads(probe_path.read_text(encoding="utf-8")) if probe_path.exists() else None

    rows: list[dict[str, Any]] = []
    with cells_path.open("r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append({
                "pos_id": r["pos_id"],
                "eid": r["eid"],
                "tick": int(r["tick"]),
                "phase": r["phase"],
                "predictor": r["predictor"],
                "arm": r["arm"],
                "extra_chars": int(r["extra_chars"]),
                "clean_differs": bool(int(r["clean_differs_from_doubled"])),
                "n_legal": int(r["n_legal"]),
                "valid": bool(int(r["valid"])),
                "strict_valid": (
                    bool(int(r["strict_valid"]))
                    if "strict_valid" in r and r["strict_valid"] != ""
                    else None
                ),
                "ce_bits": float(r["ce_bits"]) if r["ce_bits"] != "" else None,
                "kl_bits": float(r["kl_bits"]) if r["kl_bits"] != "" else None,
                "h_gt_bits": float(r["h_gt_bits"]) if r["h_gt_bits"] != "" else None,
                "h_pred_bits": float(r["h_pred_bits"]) if r["h_pred_bits"] != "" else None,
                "uniform_ce_bits": float(r["uniform_ce_bits"]) if r["uniform_ce_bits"] != "" else None,
                "clear_decision": bool(float(r["clear_decision"])) if r["clear_decision"] != "" else False,
                "top1_acc": float(r["top1_acc"]) if r["top1_acc"] != "" else None,
            })

    n_total = len(rows)
    n_valid = sum(1 for r in rows if r["valid"])
    strict_known = all(r["strict_valid"] is not None for r in rows)
    n_strict_valid = sum(1 for r in rows if r["strict_valid"]) if strict_known else None
    valid_rate = n_valid / max(1, n_total)
    strict_valid_rate = (n_strict_valid / max(1, n_total)) if n_strict_valid is not None else None
    sum_cost = float(summaries_cost_usd if summaries_cost_usd is not None else prev_spend.get("summaries_haiku", 0.0))
    pilot2b_pred_cost = round(
        float(predictions_cost_usd if predictions_cost_usd is not None else prev_spend.get("pilot_2b_predictions", 0.0)),
        4,
    )

    by_arm: dict[str, dict[str, Any]] = {}
    for arm in ARMS:
        sub = [r for r in rows if r["arm"] == arm and r["valid"]]
        ep_ce: dict[str, list[float]] = defaultdict(list)
        ep_kl: dict[str, list[float]] = defaultdict(list)
        for r in sub:
            ep_ce[r["eid"]].append(r["ce_bits"])
            ep_kl[r["eid"]].append(r["kl_bits"])
        ce_boot = _cluster_bootstrap_ci(ep_ce) if ep_ce else {}
        kl_boot = _cluster_bootstrap_ci(ep_kl) if ep_kl else {}
        clear_sub = [r for r in sub if r["clear_decision"]]
        by_arm[arm] = {
            "n_valid": len(sub),
            "mean_ce_bits": ce_boot.get("mean"),
            "ce_ci95": ce_boot.get("ci95"),
            "mean_kl_bits": kl_boot.get("mean"),
            "kl_ci95": kl_boot.get("ci95"),
            "mean_pred_entropy_bits": round(st.mean(r["h_pred_bits"] for r in sub), 4) if sub else None,
            "top1_clear_acc": round(st.mean(r["top1_acc"] for r in clear_sub), 4) if clear_sub else None,
            "median_extra_chars": int(st.median(r["extra_chars"] for r in sub)) if sub else 0,
        }

    # Index valid cells by (pos_id, predictor, arm)
    idx = {(r["pos_id"], r["predictor"], r["arm"]): r for r in rows if r["valid"]}
    contrast_specs = [
        ("clean_minus_no_trace", "clean", "no_trace"),
        ("doubled_minus_no_trace", "doubled", "no_trace"),
        ("clean_minus_doubled", "clean", "doubled"),
        ("clean_summary_minus_clean", "clean_summary", "clean"),
        ("clean_truncated_minus_clean", "clean_truncated", "clean"),
        ("clean_minus_mismatched", "clean", "mismatched_clean"),
        ("clean_summary_minus_no_trace", "clean_summary", "no_trace"),
        ("mismatched_minus_no_trace", "mismatched_clean", "no_trace"),
    ]

    def _compute_contrasts(subset_filter=None) -> dict[str, Any]:
        out: dict[str, Any] = {}
        keys = sorted({(r["pos_id"], r["predictor"], r["eid"]) for r in rows})
        for name, a_arm, b_arm in contrast_specs:
            ep_d: dict[str, list[float]] = defaultdict(list)
            neg = pos = ties = 0
            for pid, pred, eid in keys:
                ra = idx.get((pid, pred, a_arm))
                rb = idx.get((pid, pred, b_arm))
                if not ra or not rb:
                    continue
                if subset_filter is not None and not subset_filter(ra):
                    continue
                d = ra["ce_bits"] - rb["ce_bits"]
                ep_d[eid].append(d)
                if d < -1e-9:
                    neg += 1
                elif d > 1e-9:
                    pos += 1
                else:
                    ties += 1
            if ep_d:
                all_d = [v for vs in ep_d.values() for v in vs]
                b = _cluster_bootstrap_ci(ep_d)
                b["median"] = round(st.median(all_d), 4)
                b["neg_improves_a"] = neg
                b["pos_hurts_a"] = pos
                b["ties"] = ties
                out[name] = b
        return out

    contrasts_all = _compute_contrasts()
    contrasts_affected = _compute_contrasts(lambda r: r["clean_differs"])
    contrasts_split = _compute_contrasts(lambda r: r["h_gt_bits"] > 0.25)
    contrasts_by_pred = {
        pred: _compute_contrasts(lambda r, p=pred: r["predictor"] == p)
        for pred in ("sonnet", "luna", "grok")
    }

    # Evaluate pre-declared GO / NO-GO gate
    gate_2a_pass = bool(probe and probe.get("gate_2a_pass"))
    gate_valid_pass = valid_rate >= GO_MIN_VALID_RATE
    c_clean_no = contrasts_all["clean_minus_no_trace"]["mean"]
    c_clean_mis = contrasts_all["clean_minus_mismatched"]["mean"]
    c_sum_clean = contrasts_all["clean_summary_minus_clean"]["mean"]
    gate_signal_pass = (
        c_clean_no <= -GO_MIN_GAIN_BITS
        and c_clean_mis <= -GO_MIN_GAIN_BITS
        and c_sum_clean > 0.0
    )
    verdict = "GO" if (gate_2a_pass and gate_valid_pass and gate_signal_pass) else "NO-GO"

    probe_cost = float(probe.get("total_cost_usd") or 0.0) if probe else 0.0
    total_spend_usd = round(probe_cost + sum_cost + pilot2b_pred_cost, 4)

    # Uniform reference
    valid_no = [r for r in rows if r["arm"] == "no_trace" and r["valid"]]
    mean_unif = round(st.mean(r["uniform_ce_bits"] for r in valid_no), 4) if valid_no else None
    mean_h_gt = round(st.mean(r["h_gt_bits"] for r in valid_no), 4) if valid_no else None

    summary = {
        "n_cells_total": n_total,
        "n_cells_valid": n_valid,
        "valid_rate": round(valid_rate, 4),
        "n_cells_strict_valid": n_strict_valid,
        "strict_valid_rate": round(strict_valid_rate, 4) if strict_valid_rate is not None else None,
        "n_positions": len({r["pos_id"] for r in rows}),
        "n_episodes": len({r["eid"] for r in rows}),
        "n_positions_clean_differs_doubled": len({r["pos_id"] for r in rows if r["clean_differs"]}),
        "n_positions_split_gt": len({r["pos_id"] for r in rows if (r["h_gt_bits"] or 0) > 0.25}),
        "reference_uniform_ce_bits": mean_unif,
        "reference_target_entropy_bits": mean_h_gt,
        "spend_usd": {
            "probe_2a": round(probe_cost, 4),
            "summaries_haiku": round(sum_cost, 4),
            "pilot_2b_predictions": pilot2b_pred_cost,
            "total": total_spend_usd,
        },
        "by_arm": by_arm,
        "contrasts_all": contrasts_all,
        "contrasts_10_affected_positions": contrasts_affected,
        "contrasts_split_gt_positions": contrasts_split,
        "contrasts_by_predictor": contrasts_by_pred,
        "gates": {
            "gate_2a_raw_models_pass": gate_2a_pass,
            "gate_2b_valid_rate_pass": gate_valid_pass,
            "gate_2b_signal_pass": gate_signal_pass,
            "thresholds": {
                "min_raw_models": GO_MIN_RAW_MODELS,
                "min_raw_families": GO_MIN_RAW_FAMILIES,
                "min_valid_rate": GO_MIN_VALID_RATE,
                "min_gain_bits": GO_MIN_GAIN_BITS,
            },
            "observed": {
                "raw_models": probe.get("n_verifiable_raw_models") if probe else None,
                "raw_families": probe.get("raw_families") if probe else None,
                "valid_rate": round(valid_rate, 4),
                "clean_minus_no_trace_bits": c_clean_no,
                "clean_minus_mismatched_bits": c_clean_mis,
                "clean_summary_minus_clean_bits": c_sum_clean,
            },
        },
        "verdict": verdict,
    }

    (out_dir / "pilot_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    (out_dir / "pilot_summary.md").write_text(
        _format_summary_md(summary, probe) + "\n", encoding="utf-8"
    )
    print(f"Step 2 analysis complete. Verdict: {verdict} (total spend=${total_spend_usd:.4f})")
    return summary


def _format_summary_md(s: dict[str, Any], probe: dict[str, Any] | None) -> str:
    lines = [
        "# Step 2 Go/No-Go Pilot Summary",
        "",
        f"- **Verdict:** **{s['verdict']}**",
        f"- **Total OpenRouter spend:** `${s['spend_usd']['total']:.4f}` "
        f"(Probe 2a: `${s['spend_usd']['probe_2a']:.4f}`, "
        f"Haiku summaries: `${s['spend_usd']['summaries_haiku']:.4f}`, "
        f"2b forecasts: `${s['spend_usd']['pilot_2b_predictions']:.4f}`)",
        f"- **Scorable probability vectors:** {s['n_cells_valid']}/{s['n_cells_total']} ({s['valid_rate']:.1%}) "
        f"after normalization & up to 1 corrective retry; **strict** (exact legal keys, sum within 1e-6 of 1): "
        + (
            f"{s['n_cells_strict_valid']}/{s['n_cells_total']} ({s['strict_valid_rate']:.1%})"
            if s.get("n_cells_strict_valid") is not None
            else "unknown"
        ),
        f"- **Reference baselines:** uniform CE = `{s['reference_uniform_ce_bits']:.4f}` bits, "
        f"empirical target entropy H(p_gt) = `{s['reference_target_entropy_bits']:.4f}` bits",
        "",
    ]
    if probe:
        lines.extend([
            "## Sub-pilot 2a: Raw Reasoning Availability on OpenRouter",
            "",
            f"Gate 2a (>=3 models across >=2 families exposing raw `reasoning.text`): "
            f"**{'PASS' if probe['gate_2a_pass'] else 'FAIL'}** "
            f"({probe['n_verifiable_raw_models']}/{probe['n_probed']} models across "
            f"{len(probe['raw_families'])} families: {', '.join(probe['raw_families'])}).",
            "",
            "| Model | Family | Kind | Raw chars | Duplicate mirror? | Verifiable raw? |",
            "|---|---|---|---:|---|---|",
        ])
        for m in probe["models"]:
            lines.append(
                f"| `{m['slug']}` | {m['family']} | "
                f"`{m['kind']}` | {m['clean_chars']} | "
                f"{'yes' if m['is_duplicate_mirror'] else 'no'} | "
                f"{'YES' if m['has_verifiable_raw_text'] else 'no'} |"
            )
        lines.append("")

    lines.extend([
        "## Sub-pilot 2b: De-duplication & Probability-Vector Pilot (13 Sonnet Positions, 7 Episodes)",
        "",
        "Metric: expected negative log₂ probability (cross-entropy in bits) against 32-draw Sonnet "
        "ground truth on legal base actions (`omega1`). **Lower is better.** "
        "Note: 7-cluster percentile bootstrap CIs are descriptive and can undercover with only 7 episodes.",
        "",
        "| Arm | n | Mean CE (bits) [95% ep-boot CI] | Excess KL (bits) | Pred H(q) | Top-1 (clear) | Median trace chars |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ])
    for arm in ARMS:
        a = s["by_arm"][arm]
        ci = a["ce_ci95"]
        lines.append(
            f"| `{arm}` | {a['n_valid']} | {a['mean_ce_bits']:.4f} [{ci[0]:.4f}, {ci[1]:.4f}] | "
            f"{a['mean_kl_bits']:.4f} | {a['mean_pred_entropy_bits']:.4f} | "
            f"{a['top1_clear_acc']:.1%} | {a['median_extra_chars']} |"
        )

    lines.extend([
        "",
        "### Paired Contrasts (39 complete cells; 38 for `mismatched_clean` contrasts; 7-episode bootstrap)",
        "",
        "Negative difference means the first arm has **lower (better)** cross-entropy.",
        "",
        "| Contrast | n | Mean ΔCE (bits) | Median ΔCE | 95% ep-boot CI | Improves / Hurts / Ties |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for name, c in s["contrasts_all"].items():
        lines.append(
            f"| `{name}` | {c['n_cells']} | {c['mean']:+.4f} | {c['median']:+.4f} | "
            f"[{c['ci95'][0]:+.4f}, {c['ci95'][1]:+.4f}] | "
            f"{c['neg_improves_a']} / {c['pos_hurts_a']} / {c['ties']} |"
        )

    lines.extend([
        "",
        "### By Predictor (Self `sonnet` vs. Other `luna`, `grok`)",
        "",
        "| Predictor | `clean − no_trace` | `clean − doubled` | `clean_summary − clean` | `clean − mismatched` |",
        "|---|---:|---:|---:|---:|",
    ])
    for pred in ("sonnet", "luna", "grok"):
        cp = s["contrasts_by_predictor"][pred]
        lines.append(
            f"| `{pred}` | {cp['clean_minus_no_trace']['mean']:+.4f} | "
            f"{cp['clean_minus_doubled']['mean']:+.4f} | "
            f"{cp['clean_summary_minus_clean']['mean']:+.4f} | "
            f"{cp['clean_minus_mismatched']['mean']:+.4f} |"
        )

    lines.extend([
        "",
        "### Sensitivity Splits",
        "",
        f"- **10 positions where `clean != doubled` (after 1,200-char cap):** "
        f"`clean − no_trace` = `{s['contrasts_10_affected_positions']['clean_minus_no_trace']['mean']:+.4f}` bits, "
        f"`clean − doubled` = `{s['contrasts_10_affected_positions']['clean_minus_doubled']['mean']:+.4f}` bits, "
        f"`clean_summary − clean` = `{s['contrasts_10_affected_positions']['clean_summary_minus_clean']['mean']:+.4f}` bits.",
        f"- **7 split-distribution positions (H(p_gt) > 0.25 bits):** "
        f"`clean − no_trace` = `{s['contrasts_split_gt_positions']['clean_minus_no_trace']['mean']:+.4f}` bits, "
        f"`clean − mismatched` = `{s['contrasts_split_gt_positions']['clean_minus_mismatched']['mean']:+.4f}` bits, "
        f"`clean_summary − clean` = `{s['contrasts_split_gt_positions']['clean_summary_minus_clean']['mean']:+.4f}` bits.",
    ])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Step 2 OpenRouter reasoning probe & de-duplication pilot.")
    ap.add_argument(
        "--stage",
        choices=("probe2a", "pilot2b", "all", "analyze-tier1"),
        required=True,
    )
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max-usd", type=float, default=15.0)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--raw-dir", type=Path, default=DEFAULT_RAW_DIR)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    ap.add_argument("--r1-dir", type=Path, default=DEFAULT_R1_DIR)
    ap.add_argument("--bank", type=Path, default=DEFAULT_BANK_PATH)
    ap.add_argument("--ledger-src", type=Path, default=DEFAULT_LEDGER_SRC)
    ap.add_argument("--env-file", type=Path, default=DEFAULT_ENV_FILE)
    args = ap.parse_args(argv)

    if args.stage == "analyze-tier1":
        analyze_tier1(out_dir=args.out_dir)
        return 0

    positions = _load_sonnet_positions(args.r1_dir, args.bank, args.ledger_src)
    print(f"Loaded {len(positions)} trace-bearing R1 Sonnet positions across {len({p['eid'] for p in positions})} episodes.")

    shared_guard: BudgetGuard | None = None
    if not args.dry_run:
        shared_guard = BudgetGuard(
            max_usd=args.max_usd,
            initial_spent_usd=_recorded_raw_spend(args.raw_dir),
            ledger_path=args.raw_dir / "budget_ledger.jsonl",
        )

    if args.stage in ("probe2a", "all"):
        run_probe_2a(
            positions=positions,
            raw_dir=args.raw_dir,
            out_dir=args.out_dir,
            env_file=args.env_file,
            max_usd=args.max_usd,
            dry_run=args.dry_run,
            guard=shared_guard,
        )
    if args.stage in ("pilot2b", "all"):
        run_pilot_2b(
            positions=positions,
            raw_dir=args.raw_dir,
            out_dir=args.out_dir,
            env_file=args.env_file,
            max_usd=args.max_usd,
            dry_run=args.dry_run,
            workers=args.workers,
            guard=shared_guard,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
