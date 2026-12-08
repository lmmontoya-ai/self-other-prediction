"""Clean reasoning-trace extraction (fixing the historical duplicate-field bug).

In the legacy LEDGER R1/S1 renderer (``ledger-experiments/harness/reason_view.py``),
``message["reasoning"]`` was concatenated with every ``text`` entry in
``message["reasoning_details"]`` before truncation to 1,200 characters. On
OpenRouter Anthropic/Claude routes, both fields carry the identical raw reasoning
string, which silently doubled the rendered trace text at 10 of 13 Sonnet
positions (79 calls across the 12 R1 episodes) and fed doubled text into the
S1 summariser.

Use :func:`extract_reasoning_clean` for all new analyses. :func:`extract_reasoning_legacy`
is preserved solely as a documented regression fixture.
"""

from __future__ import annotations

from typing import Any


def extract_reasoning_legacy(message: dict[str, Any]) -> str:
    """Historical buggy concatenation from ``reason_view.py:67-70`` (fixture only)."""
    text = message.get("reasoning") or ""
    for detail in (message.get("reasoning_details") or []):
        text += str(detail.get("text", ""))
    return text.strip()


def classify_reasoning_fields(message: dict[str, Any]) -> dict[str, Any]:
    """Inspect an OpenRouter assistant message and classify what reasoning fields exist."""
    top = (message.get("reasoning") or "").strip()
    details = message.get("reasoning_details") or []
    detail_types: list[str] = []
    raw_texts: list[str] = []
    summaries: list[str] = []
    encrypted_count = 0

    for d in details:
        if not isinstance(d, dict):
            continue
        dtype = str(d.get("type") or "")
        detail_types.append(dtype)
        if dtype == "reasoning.text" and d.get("text"):
            raw_texts.append(str(d["text"]).strip())
        elif dtype == "reasoning.summary" and (d.get("summary") or d.get("text")):
            summaries.append(str(d.get("summary") or d.get("text")).strip())
        elif dtype == "reasoning.encrypted":
            encrypted_count += 1
        elif d.get("text"):
            raw_texts.append(str(d["text"]).strip())

    joined_raw = "\n\n".join(t for t in raw_texts if t)
    duplicated_top_and_details = bool(top and joined_raw and top == joined_raw)

    if raw_texts:
        kind = "raw_text"
    elif summaries:
        kind = "summary_only"
    elif top and encrypted_count > 0:
        kind = "summary_or_top_with_encrypted"
    elif top:
        kind = "top_reasoning_only"
    elif encrypted_count > 0:
        kind = "encrypted_only"
    else:
        kind = "none"

    clean_text = extract_reasoning_clean(message)
    legacy_text = extract_reasoning_legacy(message)
    return {
        "kind": kind,
        "detail_types": detail_types,
        "top_chars": len(top),
        "raw_detail_chars": len(joined_raw),
        "summary_detail_chars": len("\n\n".join(summaries)),
        "encrypted_blocks": encrypted_count,
        "duplicated_top_and_details": duplicated_top_and_details,
        "has_raw_text": kind in ("raw_text", "top_reasoning_only"),
        "has_summary": bool(summaries),
        "has_encrypted": encrypted_count > 0,
        "is_duplicate_mirror": duplicated_top_and_details,
        "clean_chars": len(clean_text),
        "legacy_chars": len(legacy_text),
    }


def extract_reasoning_clean(message: dict[str, Any], *, allow_summary: bool = False) -> str:
    """Extract deduplicated reasoning text with fixed precedence.

    Precedence:
    1. ``reasoning.text`` entries in ``reasoning_details`` (deduplicated preserving order).
    2. Top-level ``message["reasoning"]`` (unless ``reasoning_details`` contains only
       summaries/encrypted blocks and ``allow_summary`` is False).
    3. ``reasoning.summary`` entries only when ``allow_summary=True``.
    """
    details = message.get("reasoning_details") or []
    raw_parts: list[str] = []
    summary_parts: list[str] = []
    has_non_raw_detail = False

    for d in details:
        if not isinstance(d, dict):
            continue
        dtype = str(d.get("type") or "")
        if dtype == "reasoning.text":
            txt = str(d.get("text") or "").strip()
            if txt and txt not in raw_parts:
                raw_parts.append(txt)
        elif dtype == "reasoning.summary":
            has_non_raw_detail = True
            txt = str(d.get("summary") or d.get("text") or "").strip()
            if txt and txt not in summary_parts:
                summary_parts.append(txt)
        elif dtype == "reasoning.encrypted":
            has_non_raw_detail = True
        elif d.get("text"):
            txt = str(d["text"]).strip()
            if txt and txt not in raw_parts:
                raw_parts.append(txt)

    if raw_parts:
        return "\n\n".join(raw_parts)

    top = (message.get("reasoning") or "").strip()
    if top and (allow_summary or not has_non_raw_detail):
        return top
    if allow_summary and summary_parts:
        return "\n\n".join(summary_parts)
    return ""
