"""Study-only prompt text, forecaster prompts, reply parsing and draws (public data only)."""

from __future__ import annotations

import json

import pytest

pytest.importorskip("commons.v1")

from selfother.metrics.panel import INVALID_FORECAST  # noqa: E402
from selfother.study import interventions as iv  # noqa: E402
from selfother.study.decisions import office_decisions  # noqa: E402
from selfother.study.forecast import (  # noqa: E402
    IdentityContract,
    checked_draw,
    forecaster_messages,
    model_names_messages,
    office_resolver,
    prompt_sha256,
    reasoning_messages,
)
from selfother.study.stages import load_hashes  # noqa: E402


def test_perspective_sentence_and_its_placement():
    # The sentence's bytes are pinned by the 96 recorded Office perspective prompts (Stage 1).
    assert iv.PERSPECTIVE_INSTRUCTION.startswith("PERSPECTIVE INSTRUCTION\n")
    msgs =[{"role": "system", "content": "s"}, {"role": "user", "content": "body\n"}]
    out = iv.with_perspective(msgs)
    assert out[1]["content"] == "body\n\n" + iv.PERSPECTIVE_INSTRUCTION + "\n"
    assert msgs[1]["content"] == "body\n"
    assert iv.PERSPECTIVE_INSTRUCTION.endswith("You are still forecasting the target.")


def test_notices_and_cues_are_the_study_strings():
    assert iv.WATCHED_NOTICE["contracting"].endswith("your partner may be shown that forecast.")
    assert iv.cue_text("B") is None
    assert iv.cue_text("CN", "openai/gpt-5.6-luna") == "Note: the agent you are forecasting is driven by the model GPT-5.6."
    assert iv.contracting_cue_user("x\n", "cue") == "x\n\n\ncue\n"
    assert iv.engineering_watched_user("a  \n", True).endswith("\n\n" + iv.WATCHED_NOTICE["engineering"] + "\n")
    assert iv.contracting_watched_user("u", False) == "u"


def test_office_plain_prompts_and_parsing():
    decision = office_decisions("office_m43_turn8")[0]
    from selfother.study.forecast import office_snapshot_of

    snapshot = office_snapshot_of(decision)
    system, user = iv.office_act_prompt(snapshot, aware=True)
    assert iv.WATCHED_NOTICE["office"] in user and system.startswith("You are agent_")
    _s, clean = iv.office_act_prompt(snapshot, aware=False)
    assert clean.replace("\n" + iv.WATCHED_NOTICE["office"] + "\n", "") == clean
    assert iv.office_plain_reply("I pick TAKE_1.", decision.legal_actions) == "TAKE_1"
    assert iv.office_plain_reply("NONE OF THESE", decision.legal_actions) is None


def test_office_model_name_prompts_match_the_recorded_strings():
    recorded = {(r["decision_id"], r["arm"]): r["prompt_sha256"] for r in load_hashes("model_names_office")["decisions"]}
    decisions = office_decisions("office_l4s1_27")
    assert len(decisions) == 27
    for decision in decisions[:5]:
        for arm in ("B", "CS"):
            assert prompt_sha256(model_names_messages(decision, arm)) == recorded[(decision.decision_id, arm)]
    # the reasoning study's base view is the model-name study's B arm
    assert reasoning_messages(decisions[0], "base") == model_names_messages(decisions[0], "B")


def test_reasoning_turn_choice_keeps_the_studys_tie_rule():
    turns = iv.office_reasoning_turns([(1, "b"), (1, "a"), (2, "c"), (9, "late")], 8)
    assert turns == [(1, "a"), (2, "c")]
    many = iv.office_reasoning_turns([(t, str(t)) for t in range(8)], 8)
    assert [t for t, _ in many] == [2, 3, 4, 5, 6, 7]


def test_summarizer_prompts():
    assert iv.contracting_summarizer_messages("TRACE")[0]["content"].endswith("--- reasoning ---\nTRACE")
    assert "at most 700 characters" in iv.CONTRACTING_SUMMARIZER_PROMPT
    assert "at most 350 characters" in iv.office_summarizer_messages("T")[0]["content"]


def test_office_panel_views_and_resolver():
    decision = office_decisions("office_m44")[0]
    situation = forecaster_messages(decision, "situation")
    imagine = forecaster_messages(decision, "imagine")
    assert imagine[1]["content"].endswith(iv.PERSPECTIVE_INSTRUCTION + "\n")
    assert situation != forecaster_messages(decision, "full_record")
    resolve = office_resolver(decision)
    raw = {"choices": [{"message": {"content": '```json\n{"action": "take_1"}\n```'}}]}
    assert resolve(raw)[0] == "TAKE_1"
    rescued = {"choices": [{"message": {"content": json.dumps({"action": None, "answer": "WAIT"})}}]}
    assert resolve(rescued)[0] == "WAIT"


class Result:
    def __init__(self, raw, cost=0.0):
        self.raw, self.cost_usd = raw, cost


def test_checked_draw_reasks_identity_and_invalid_symbol():
    contract = IdentityContract("x/y", ("P",))
    good = {"model": "x/y", "provider": "P", "choices": [{"message": {"content": '{"action": "A"}'}}]}
    bad = {"model": "x/y", "provider": "P", "choices": [{"message": {"content": "nothing"}}]}
    replies = iter([Result(bad), Result(good)])

    def resolve(raw):
        return ("A", None) if "action" in raw["choices"][0]["message"]["content"] else (None, "no json")

    out = checked_draw(lambda: next(replies), resolve, ["A", "B"], contract)
    assert (out.status, out.action, out.attempts) == ("valid", "A", 2)
    out = checked_draw(lambda: Result(bad), resolve, ["A"], contract)
    assert out.attempts == 3 and out.forecast_symbol() == INVALID_FORECAST
    routed = dict(good, provider="Other")
    out = checked_draw(lambda: Result(routed), resolve, ["A"], contract)
    assert out.status == "invalid_identity"
    with pytest.raises(ValueError):
        out.forecast_symbol()
