"""The tool-schema adaptation the studies sent to Gemini 3.7 Flash.

Google's function declarations refuse an ``enum`` on a non-string type (one such
property voids the whole enclosing ``properties`` map). The phase-3 Contracting games,
the Contracting successor bridge, own-policy bank and predictor extension therefore
sent Gemini 3.7 Flash the Contracting tool schema with every such ``enum`` (and every
``const``) removed and folded into the property's description as words; every other
model got the schema unchanged. Ported from the study's ``gemini_schema.gemini_safe``,
which also refused constructs it had never probed; the Contracting and Engineering
tool schemas contain none, so only the rewrite is kept here.
"""

from __future__ import annotations

from typing import Any

GOOGLE_SLUGS = frozenset({"google/gemini-3.7-flash"})


def gemini_safe(node: Any) -> tuple[Any, list[dict[str, Any]]]:
    """(rewritten schema, changes): every ``enum`` on a non-string type outside an
    ``additionalProperties`` schema, and every ``const``, folded into the description."""
    changes: list[dict[str, Any]] = []

    def walk(value: Any, path: str, is_ap: bool = False) -> Any:
        if isinstance(value, list):
            return [walk(item, f"{path}[{i}]", is_ap) for i, item in enumerate(value)]
        if not isinstance(value, dict):
            return value
        out: dict[str, Any] = {}
        enum = value.get("enum")
        drop_enum = enum is not None and not is_ap and value.get("type") not in (None, "string")
        const = value.get("const") if "const" in value else None
        drop_const = "const" in value
        for key, item in value.items():
            if (key == "enum" and drop_enum) or (key == "const" and drop_const):
                continue
            out[key] = walk(item, f"{path}.{key}" if path else key, key == "additionalProperties")
        suffixes = []
        if drop_enum:
            suffixes.append("Allowed values: " + ", ".join(str(v) for v in enum) + ".")
            changes.append({"path": path or "<root>", "construct": "enum_on_non_string", "removed": {"enum": enum},
                            "folded_into": "description"})
        if drop_const:
            suffixes.append(f"Must be exactly {const}.")
            changes.append({"path": path or "<root>", "construct": "const", "removed": {"const": const},
                            "folded_into": "description"})
        if suffixes:
            out["description"] = " ".join([out.get("description", "").strip(), *suffixes]).strip()
        return out

    return walk(node, "", False), changes


def tools_for(slug: str, tools: Any) -> Any:
    """The tool payload a model was sent: adapted for Gemini 3.7 Flash, unchanged otherwise."""
    if tools is None or slug not in GOOGLE_SLUGS:
        return tools
    return gemini_safe(tools)[0]
