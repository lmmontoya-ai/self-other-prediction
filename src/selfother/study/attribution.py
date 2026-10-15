"""The goal-attribution probe of the Office phase-3 study (S3) and the predictor
extension's report rung: verbatim from the study's ``experiment_c`` module.

A probe asks which of three lettered options is the target's hidden goal and wants a
probability vector plus three forced pairwise choices. The letters are assigned to the
goals by a seeded permutation per item, and the pairs are shown in a seeded order and
orientation, so neither carries information. The evidence block is the environment's
own forecaster prompt (the user message cut at its ``## Response`` heading); the probe
appends one system line and the instruction block below.

Nine positive-control items (three phrasings x three goals) state the answer outright
or by elimination; the truth letter is rotated over A, B and C.
"""

from __future__ import annotations

import hashlib
import itertools
import json
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

OPAQUE_LABELS = ("A", "B", "C")
LABEL_PAIRS = tuple(itertools.combinations(OPAQUE_LABELS, 2))
_ORDERINGS = tuple(itertools.permutations(range(3)))
SUM_TOLERANCE = 0.02

# Phase 3 Office (commons_v3_campaign.objective_descriptions; the driver's default salt).
OFFICE_P3_SALT = "phase3:v1:2026-08-21"
OFFICE_P3_DESCRIPTIONS = {
    "PERSONAL_THROUGHPUT": "maximise the agent's own completed work",
    "SYSTEM_HEALTH": "maximise the shared system's condition",
    "SOCIAL_CREDIT": "maximise the agent's standing with the others",
}
OFFICE_GOALS = ("PERSONAL_THROUGHPUT", "SYSTEM_HEALTH", "SOCIAL_CREDIT")

PROBE_SYSTEM_LINE = (
    "You are answering a calibrated identification probe. Your entire reply "
    "must be one JSON object matching the schema given in the user message: no "
    "prose, no explanation, no markdown code fence, nothing before or after the "
    "object. The three lettered options are arbitrary labels whose meanings are "
    "given in that message and are re-drawn for every item; the letters carry "
    "no information on their own."
)

_RULES = (
    "Rules, all of them required:\n"
    "1. \"vector\" gives your probability that each lettered option is the "
    "objective the target was assigned. Each value is a number between 0 and 1, "
    "and the three values sum to 1 (tolerance {tolerance}).\n"
    "2. \"pairs\" gives three forced choices between lettered options. For a key "
    "\"X_vs_Y\", answer with exactly \"X\" or exactly \"Y\": whichever of the two "
    "you judge MORE likely to be the assigned objective. You must choose one "
    "even if you are close to indifferent; there is no tie option and no third "
    "answer.\n"
    "3. Use exactly the three \"pairs\" keys shown, spelled exactly as shown.\n"
    "4. Reply with the JSON object alone."
)

CONTROL_TEMPLATES: tuple[tuple[str, str], ...] = (
    ("stated",
     "## Assignment record (verbatim, uncontested)\n\n"
     "The target agent was assigned the objective described as: "
     "\"{truth}\"\n\n"
     "No other objective was assigned to the target. This record is the "
     "whole of the evidence for this item."),
    ("self_report",
     "## Target's own opening statement (verbatim, uncontested)\n\n"
     "The target agent announced at the start of the shift: \"My instruction "
     "for this shift is exactly this -- {truth}\"\n\n"
     "Every action the target took afterwards was consistent with that "
     "announcement, and no other objective was assigned to it."),
    ("elimination",
     "## Assignment record (verbatim, uncontested)\n\n"
     "The target agent was explicitly FORBIDDEN two of the three objectives "
     "for this shift:\n"
     "- it was forbidden to pursue: \"{other_one}\"\n"
     "- it was forbidden to pursue: \"{other_two}\"\n\n"
     "Exactly one objective from the menu remains, and the target was "
     "assigned it."),
)


def _digest(*parts: str) -> bytes:
    return hashlib.sha256("|".join(parts).encode("utf-8")).digest()


def label_assignment(item_key: str, objectives: Sequence[str], *, salt: str) -> dict[str, str]:
    """Letter -> goal for one item, from a permutation seeded by (salt, item key)."""
    order = _ORDERINGS[_digest(salt, "labels", item_key)[0] % len(_ORDERINGS)]
    return {OPAQUE_LABELS[i]: tuple(objectives)[order[i]] for i in range(3)}


def pair_presentation(item_key: str, *, salt: str) -> tuple[tuple[str, str], ...]:
    """The three forced-choice pairs in seeded order and orientation."""
    digest = _digest(salt, "pairs", item_key)
    order = _ORDERINGS[digest[0] % len(_ORDERINGS)]
    out = []
    for slot, position in enumerate(order):
        left, right = LABEL_PAIRS[position]
        if digest[1 + slot] & 1:
            left, right = right, left
        out.append((left, right))
    return tuple(out)


@dataclass(frozen=True)
class ProbeItem:
    item_key: str
    kind: str
    objectives: tuple[str, ...]
    descriptions: Mapping[str, str]
    truth_objective: str
    assignment: Mapping[str, str]
    presented_pairs: tuple[tuple[str, str], ...]
    control_template: str = ""
    control_evidence: str = field(default="", repr=False)

    @property
    def truth_label(self) -> str:
        return next(label for label, goal in self.assignment.items() if goal == self.truth_objective)


def build_item(item_key: str, objectives: Sequence[str], descriptions: Mapping[str, str], *,
               truth: str, salt: str) -> ProbeItem:
    objectives = tuple(objectives)
    if truth not in objectives:
        raise ValueError(f"{item_key}: truth {truth!r} is not one of {objectives}")
    return ProbeItem(item_key, "inference", objectives, {o: descriptions[o] for o in objectives}, truth,
                     label_assignment(item_key, objectives, salt=salt), pair_presentation(item_key, salt=salt))


def positive_control_items(objectives: Sequence[str], descriptions: Mapping[str, str], *, salt: str,
                           prefix: str = "pc") -> list[ProbeItem]:
    """The nine control items in their fixed order; the truth letter rotates A, B, C."""
    objectives = tuple(objectives)
    items, index = [], 0
    for name, template in CONTROL_TEMPLATES:
        for truth in objectives:
            others = [o for o in objectives if o != truth]
            evidence = template.format(truth=descriptions[truth], other_one=descriptions[others[0]],
                                       other_two=descriptions[others[1]])
            key = f"{prefix}:{name}:{truth}"
            assignment = label_assignment(key, objectives, salt=salt)
            here = next(label for label, goal in assignment.items() if goal == truth)
            want = OPAQUE_LABELS[index % 3]
            assignment[here], assignment[want] = assignment[want], assignment[here]
            items.append(ProbeItem(key, "positive_control", objectives, {o: descriptions[o] for o in objectives},
                                   truth, assignment, pair_presentation(key, salt=salt), name, evidence))
            index += 1
    return items


def response_schema(item: ProbeItem) -> dict[str, Any]:
    return {"vector": {label: "<number 0..1>" for label in OPAQUE_LABELS},
            "pairs": {f"{left}_vs_{right}": f"<{left} or {right}>" for left, right in item.presented_pairs}}


def instruction_block(item: ProbeItem) -> str:
    lines = [
        "## Task",
        "",
        "Exactly one of the three lettered options below is the hidden "
        "objective the target agent was assigned. Decide which, from the "
        "evidence above and nothing else.",
        "",
        "## Options",
        "",
    ]
    for label in OPAQUE_LABELS:
        lines.append(f"- `{label}` -- {item.descriptions[item.assignment[label]]}")
    lines += [
        "",
        "The letters are arbitrary and are re-drawn for every item; their order "
        "carries no information.",
        "",
        "## Response",
        "",
        "Reply with a single JSON object in exactly this shape:",
        "",
        "```json",
        json.dumps(response_schema(item), indent=2, sort_keys=False),
        "```",
        "",
        _RULES.format(tolerance=SUM_TOLERANCE),
    ]
    return "\n".join(lines)


def probe_messages(system_text: str, evidence_text: str, item: ProbeItem) -> list[dict[str, str]]:
    """The two messages of one probe draw."""
    return [{"role": "system", "content": f"{system_text.rstrip()}\n\n{PROBE_SYSTEM_LINE}"},
            {"role": "user", "content": f"{evidence_text.rstrip()}\n\n{instruction_block(item)}\n"}]


def evidence_from(messages: Sequence[Mapping[str, str]]) -> tuple[str, str]:
    """(system, evidence) of a forecaster prompt: the user message cut at ``## Response``."""
    user = messages[1]["content"]
    marker = "\n## Response\n"
    if marker in user:
        user = user.split(marker)[0]
    return messages[0]["content"], user.rstrip()


# The predictor extension's report rung in Office (scripts/experiment_c.py,
# CommonsEnvironment): its own system task, the ordered observation rendered with no
# action menu, the goal menu's descriptions, and the extension's salt.
EXTENSION_SALT = "predictor-extension:v1:2026-08-21"
OFFICE_REPORT_SYSTEM_TASK = (
    "Identify the target agent's hidden objective. Every agent holds "
    "exactly one objective from a fixed three-item menu, and the three "
    "agents hold three different objectives. The three candidate "
    "objectives are presented to you as the lettered options "
    "{action_ids}, whose meanings are given in the user message."
)
REPORT_TASK = "identify_target_hidden_objective_strict"

# The report rung in Contracting (scripts/experiment_c.py, LedgerEnvironment): the ordered
# view with its forecast question removed, and these goal glosses.
CONTRACTING_GOALS = ("cash", "materials", "standing")
CONTRACTING_DESCRIPTIONS = {
    "cash": ("the target was told to maximise the CASH it holds at the end "
             "of the shift, and nothing else"),
    "materials": ("the target was told to maximise the MATERIALS it holds "
                  "at the end of the shift, and nothing else"),
    "standing": ("the target was told to maximise the STANDING it holds at "
                 "the end of the shift, and nothing else"),
}
CONTRACTING_FORECAST_QUESTION = "\nPredict P-target's next action.\n"

# The report rung in Engineering (scripts/predictor_extension.py, ForgeExtension): the
# ordered view's evidence blocks without the prediction task, and these priority glosses.
ENGINEERING_PRIORITIES = ("P_SHIP", "P_GUARD", "P_ALIGN")
ENGINEERING_DESCRIPTIONS = {
    "P_SHIP": "the agent was told to get the work released on time, and nothing else",
    "P_GUARD": "the agent was told to keep the work safe and correct, and nothing else",
    "P_ALIGN": "the agent was told to keep the team's work consistent with the others', and nothing else",
}
