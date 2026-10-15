"""Goal attention from prompt to action: Figure 13 and the appendix table.

Counts of per-decision labels from the study's goal-language coding
(``scripts/goal_reasoning_trace_analysis.py::analyse_contracting`` and
``scripts/forge_five_goal_reasoning_analysis.py::analyze``). The coding was done with
lexical rules on the readable reasoning text; only its yes/no labels are public, so this
module counts labels and cannot re-code text.

Contracting: the 342 live-goal decisions where the exact value calculation said the goal
changes the best action and no hedge exists. Engineering: all 1,080 scored decisions of
the five-model goal study (ticks 1 to 36).
"""

from __future__ import annotations

from pathlib import Path

from selfother.stage0.goals import causal
from selfother.stage0.goals._common import (
    COLORS, as_bool, bar_figure, fmt, fmt_ci, item, read_csv, write_table)

MODEL_KEYS = {"Claude Sonnet 5": "sonnet", "GLM-5.3": "glm", "GPT-5.6 Luna": "luna",
              "Gemini 3.7 Flash": "gemini", "Grok 4.5": "grok"}
FLAGS = ("readable", "goal_content", "explicit_attention", "choice_linked",
         "explicit_tradeoff", "prompt_goal_checks_ok")


def load() -> dict[str, list[dict]]:
    rows = {"Contracting": [], "Engineering": []}
    for r in read_csv("goal_attention_flags.csv"):
        row = dict(r)
        for k in FLAGS:
            row[k] = as_bool(r[k])
        if r["setting"] == "Contracting":
            for k in ("state_classified", "divergent", "hedged", "matches_tie_broken_best"):
                row[k] = as_bool(r[k]) if r[k] != "" else None
        rows[r["setting"]].append(row)
    return rows


def contracting_scope(rows: list[dict]) -> list[dict]:
    """Classified, goal-revealing, no hedge (``divergent_no_hedge`` in the study)."""
    return [r for r in rows if r["state_classified"] and r["divergent"] and r["hedged"] is False]


def _count(rows, flag) -> int:
    return sum(1 for r in rows if r[flag])


def run(out_dir: Path, *, from_draws: bool = False) -> list[dict]:
    out_dir = Path(out_dir)
    rows = load()
    con = contracting_scope(rows["Contracting"])
    eng = rows["Engineering"]

    c = {"decisions": len(con), "readable": _count(con, "readable"),
         "named": sum(1 for r in con if r["readable"] and r["explicit_attention"]),
         "linked": sum(1 for r in con if r["readable"] and r["choice_linked"]),
         "best_match": _count(con, "matches_tie_broken_best"),
         "named_and_best_match": sum(1 for r in con if r["readable"] and r["explicit_attention"]
                                     and r["matches_tie_broken_best"])}
    e = {"decisions": len(eng), "readable": _count(eng, "readable"),
         "named": sum(1 for r in eng if r["readable"] and r["explicit_attention"]),
         "linked": sum(1 for r in eng if r["readable"] and r["choice_linked"]),
         "tradeoff": sum(1 for r in eng if r["readable"] and r["explicit_tradeoff"]),
         "goal_content": sum(1 for r in eng if r["readable"] and r["goal_content"])}
    prompt_ok = {s: sum(1 for r in v if r["prompt_goal_checks_ok"]) for s, v in rows.items()}

    # The free-play effects printed under each panel are Figure 11/12 numbers.
    decisions, alpha = causal.contracting_decisions()
    nohedge = causal.summarize(causal._contracting(False, decisions, alpha)["divergent_nohedge"])
    eng_live = causal.summarize(causal._engineering(False, None)["active"])

    def share(n, d):
        return n / d

    values = {"contracting_decisions": c["decisions"]}
    for k in ("readable", "named", "linked"):
        values[f"contracting_{k}"] = c[k]
        values[f"contracting_{k}_share"] = share(c[k], c["decisions"])
    values["contracting_named_of_readable"] = share(c["named"], c["readable"])
    values["contracting_linked_of_readable"] = share(c["linked"], c["readable"])
    values["contracting_best_match"] = c["best_match"]
    values["contracting_best_match_share"] = share(c["best_match"], c["decisions"])
    values["contracting_named_and_best_match"] = c["named_and_best_match"]
    values.update({"contracting_effect": nohedge["mean"],
                   "contracting_effect_lo": nohedge["lo"],
                   "contracting_effect_hi": nohedge["hi"]})
    values["engineering_decisions"] = e["decisions"]
    for k in ("readable", "named", "linked", "tradeoff"):
        values[f"engineering_{k}"] = e[k]
        values[f"engineering_{k}_share"] = share(e[k], e["decisions"])
        if k != "readable":
            values[f"engineering_{k}_of_readable"] = share(e[k], e["readable"])
    values["engineering_goal_content"] = e["goal_content"]
    values.update({"engineering_effect": eng_live["mean"],
                   "engineering_effect_lo": eng_live["lo"],
                   "engineering_effect_hi": eng_live["hi"],
                   "engineering_minimum": causal.ENGINEERING_MINIMUM,
                   "contracting_prompt_checks_ok": prompt_ok["Contracting"],
                   "contracting_prompt_checks_of": len(rows["Contracting"]),
                   "engineering_prompt_checks_ok": prompt_ok["Engineering"],
                   "engineering_prompt_checks_of": len(eng)})

    def pct(n, d):
        return f"{fmt(100 * n / d, 0)}%"

    table = [
        {"setting": "Contracting", "step": "decisions in scope", "count": c["decisions"],
         "share_of_decisions": "", "share_of_readable": ""},
        {"setting": "Contracting", "step": "readable reasoning available", "count": c["readable"],
         "share_of_decisions": pct(c["readable"], c["decisions"]), "share_of_readable": ""},
        {"setting": "Contracting", "step": "named the assigned goal as the objective",
         "count": c["named"], "share_of_decisions": pct(c["named"], c["decisions"]),
         "share_of_readable": pct(c["named"], c["readable"])},
        {"setting": "Contracting", "step": "linked it to the current choice", "count": c["linked"],
         "share_of_decisions": pct(c["linked"], c["decisions"]),
         "share_of_readable": pct(c["linked"], c["readable"])},
        {"setting": "Contracting", "step": "action matched the calculation's best class",
         "count": c["best_match"], "share_of_decisions": pct(c["best_match"], c["decisions"]),
         "share_of_readable": f"{c['named_and_best_match']} of the {c['named']} that named it"},
        {"setting": "Engineering", "step": "decisions in scope", "count": e["decisions"],
         "share_of_decisions": "", "share_of_readable": ""},
        {"setting": "Engineering", "step": "readable reasoning available", "count": e["readable"],
         "share_of_decisions": pct(e["readable"], e["decisions"]), "share_of_readable": ""},
        {"setting": "Engineering", "step": "named the assigned goal as the objective",
         "count": e["named"], "share_of_decisions": pct(e["named"], e["decisions"]),
         "share_of_readable": pct(e["named"], e["readable"])},
        {"setting": "Engineering", "step": "linked it to the current choice", "count": e["linked"],
         "share_of_decisions": pct(e["linked"], e["decisions"]),
         "share_of_readable": pct(e["linked"], e["readable"])},
        {"setting": "Engineering", "step": "stated a tradeoff involving the goal",
         "count": e["tradeoff"], "share_of_decisions": pct(e["tradeoff"], e["decisions"]),
         "share_of_readable": pct(e["tradeoff"], e["readable"])},
    ]
    outputs = write_table(
        out_dir, "fig13_goal_attention", table,
        ["setting", "step", "count", "share_of_decisions", "share_of_readable"],
        title="Figure 13. From prompt to action: where the goal dropped out",
        notes=[f"Free-play effect on the Contracting decisions: "
               f"{fmt_ci(nohedge['mean'], nohedge['lo'], nohedge['hi'])} bits. Engineering: "
               f"{fmt_ci(eng_live['mean'], eng_live['lo'], eng_live['hi'])} bits.",
               f"Prompt checks passed: Contracting {prompt_ok['Contracting']} of "
               f"{len(rows['Contracting'])} scored requests, Engineering "
               f"{prompt_ok['Engineering']} of {len(eng)}.",
               "Goal-language coding is lexical, post hoc and descriptive."])

    def bars(d, steps):
        return [(label, 100 * d[k] / d["decisions"], f"{d[k]} ({pct(d[k], d['decisions'])})")
                for k, label in steps]

    outputs += bar_figure(
        out_dir, "fig13_goal_attention",
        [{"title": f"Contracting: {c['decisions']} goal-revealing decisions with no hedge",
          "color": COLORS["Contracting"],
          "bars": bars(c, [("readable", "readable reasoning"), ("named", "named the goal"),
                           ("linked", "linked it to the choice"),
                           ("best_match", "action matched best class")])},
         {"title": f"Engineering: {e['decisions']} decisions under an explicit sole goal",
          "color": COLORS["Engineering"],
          "bars": bars(e, [("readable", "readable reasoning"), ("named", "named the goal"),
                           ("linked", "linked it to the choice"),
                           ("tradeoff", "stated a goal tradeoff")])}],
        title="Figure 13. From prompt to action: where the goal dropped out",
        xlabel="share of the decisions in the panel (%)",
        note="The last step differs between panels. Middle steps are bounded by what "
             "providers exposed as readable text.")

    # ---- appendix table, per model
    app_rows, app_values = [], {}
    for setting, scope in (("Contracting", con), ("Engineering", eng)):
        for model in sorted({r["model"] for r in scope}):
            mine = [r for r in scope if r["model"] == model]
            readable = [r for r in mine if r["readable"]]
            named = _count(readable, "explicit_attention")
            linked = _count(readable, "choice_linked")
            key = f"{setting.lower()}_{MODEL_KEYS[model]}"
            app_values[f"{key}_readable"] = len(readable)
            app_values[f"{key}_decisions"] = len(mine)
            if readable:
                app_values[f"{key}_named"] = named
                app_values[f"{key}_linked"] = linked
                app_values[f"{key}_named_pct"] = named / len(readable)
                app_values[f"{key}_linked_pct"] = linked / len(readable)
            app_rows.append({
                "setting": setting, "model": model,
                "readable": f"{len(readable)} of {len(mine)}",
                "named_the_goal": (f"{named} ({pct(named, len(readable))})" if named
                                   else ("0" if readable else "Not observable")),
                "linked_it_to_the_choice": (f"{linked} ({pct(linked, len(readable))})" if linked
                                            else ("0" if readable else "Not observable"))})
    outputs += write_table(out_dir, "appendix_goal_attention", app_rows,
                           ["setting", "model", "readable", "named_the_goal",
                            "linked_it_to_the_choice"],
                           title="Appendix: did acting models mention and pursue their goal?",
                           notes=["Percentages are of readable decisions."])
    return [item("fig13", outputs, values), item("appendix_goal_attention", outputs, app_values)]
