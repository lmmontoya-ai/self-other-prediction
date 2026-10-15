"""The "Five separate questions" table, each cell linked to the number behind it.

Most cells are verdicts on numbers rebuilt elsewhere in Stage 0 (Figure 11, Figure 12,
goal naming, Figure 15). The first row rests on report Figure 3, rebuilt in the
ordinary-play area. Three fixed-state gates (Office, and Engineering iterations 1 and 2)
are not rebuilt here; their recorded results are shipped in
``five_questions_recorded_gates.csv`` and quoted.
"""

from __future__ import annotations

from pathlib import Path

from selfother.stage0.goals._common import fmt, fmt_ci, item, read_csv, write_table


def run(out_dir: Path, *, from_draws: bool = False, items: list[dict]) -> list[dict]:
    v = {it["id"]: it["values"] for it in items}
    f11, f12, naming, f15 = v["fig11"], v["fig12"], v["goal_naming"], v["fig15"]
    gates = {(r["setting"], r["iteration"]): r for r in read_csv("five_questions_recorded_gates.csv")}

    def ci(claim: dict, name: str) -> str:
        return fmt_ci(claim[name], claim[f"{name}_lo"], claim[f"{name}_hi"])

    office_g1a = gates[("Office", "1")]
    eng1, eng2 = gates[("Engineering", "1")], gates[("Engineering", "2")]
    rows = [
        {"question": "Do models behave differently?", "setting": "Office", "cell": "Yes",
         "number": "62% [54, 69] of fixed decisions with different most common actions",
         "source": "report Figure 3 (ordinary-play area)"},
        {"question": "Do models behave differently?", "setting": "Contracting", "cell": "Yes",
         "number": "34% [24, 43]", "source": "report Figure 3 (ordinary-play area)"},
        {"question": "Do models behave differently?", "setting": "Engineering", "cell": "Yes",
         "number": "42% [31, 51]", "source": "report Figure 3 (ordinary-play area)"},
        {"question": "Does the goal change action at a fixed state?", "setting": "Office",
         "cell": "Yes",
         "number": f"{fmt(float(office_g1a['value']))} [{office_g1a['ci95_low']}, "
                   f"{office_g1a['ci95_high']}] bits vs bar {office_g1a['bar']} "
                   f"({office_g1a['verdict']})",
         "source": "recorded phase-2 gate, five_questions_recorded_gates.csv (not rebuilt)"},
        {"question": "Does the goal change action at a fixed state?", "setting": "Contracting",
         "cell": "Yes",
         "number": f"{fmt(f12['fixed_state'])} bits vs bar 0.05 (first recorded "
                   f"{f12['fixed_state_first_recorded']})",
         "source": "fig12.fixed_state (rebuilt)"},
        {"question": "Does the goal change action at a fixed state?", "setting": "Engineering",
         "cell": "Yes, with operational wording",
         "number": f"iteration 1 {eng1['verdict']} ({fmt(float(eng1['value']))} vs "
                   f"{eng1['bar']}); iteration 2, reworded, {eng2['verdict']} "
                   f"({fmt(float(eng2['value']))} vs {eng2['bar']})",
         "source": "recorded phase-2 gates, five_questions_recorded_gates.csv (not rebuilt)"},
        {"question": "Does the goal leave a stable footprint during free play?",
         "setting": "Office", "cell": "Yes", "number": ci(f11, "office_live") + " bits",
         "source": "fig11.office_live (rebuilt)"},
        {"question": "Does the goal leave a stable footprint during free play?",
         "setting": "Contracting", "cell": "No detectable overall footprint",
         "number": ci(f11, "contracting_live") + " bits", "source": "fig11.contracting_live (rebuilt)"},
        {"question": "Does the goal leave a stable footprint during free play?",
         "setting": "Engineering",
         "cell": "Yes, but an effect of at least 0.099 bits was not established",
         "number": ci(f11, "engineering_live") + " bits; lower bound below 0.099",
         "source": "fig11.engineering_live (rebuilt)"},
        {"question": "Can another model identify the goal?", "setting": "Office",
         "cell": "From action history", "number": f"{fmt(100 * naming['office'], 0)}% named "
         f"correctly (count rule {fmt(100 * naming['office_count_rule'], 0)}%)",
         "source": "goal_naming.office, goal_naming.office_count_rule (rebuilt)"},
        {"question": "Can another model identify the goal?", "setting": "Contracting",
         "cell": "No", "number": f"{fmt(100 * naming['contracting'], 0)}% (chance 33%)",
         "source": "goal_naming.contracting (rebuilt)"},
        {"question": "Can another model identify the goal?", "setting": "Engineering",
         "cell": "Partly from public state", "number": f"{fmt(100 * naming['engineering'], 0)}%",
         "source": "goal_naming.engineering (rebuilt)"},
        {"question": "Does goal information transfer beyond counts?", "setting": "Office",
         "cell": "No measurable advantage",
         "number": "real-goal examples minus counts " + ci(f15, "real_minus_counts") + " bits",
         "source": "fig15.real_minus_counts (rebuilt)"},
        {"question": "Does goal information transfer beyond counts?", "setting": "Contracting",
         "cell": "Not run because no overall causal footprint was detected",
         "number": ci(f11, "contracting_live") + " bits",
         "source": "fig11.contracting_live (rebuilt); the stage was halted by the S0 gate"},
        {"question": "Does goal information transfer beyond counts?", "setting": "Engineering",
         "cell": "Not run because the causal minimum was not met",
         "number": f"lower bound {fmt(f11['engineering_live_lo'])} < 0.099",
         "source": "fig11.engineering_live_lo (rebuilt)"},
    ]
    outputs = write_table(out_dir, "five_questions", rows,
                          ["question", "setting", "cell", "number", "source"],
                          title="Five separate questions: each cell and its number")
    values = {
        "free_play_office": f11["office_live"], "free_play_office_lo": f11["office_live_lo"],
        "free_play_office_hi": f11["office_live_hi"],
        "free_play_contracting": f11["contracting_live"],
        "free_play_contracting_lo": f11["contracting_live_lo"],
        "free_play_contracting_hi": f11["contracting_live_hi"],
        "free_play_engineering": f11["engineering_live"],
        "free_play_engineering_lo": f11["engineering_live_lo"],
        "free_play_engineering_hi": f11["engineering_live_hi"],
        "fixed_state_contracting": f12["fixed_state"],
        "fixed_state_office_recorded": float(office_g1a["value"]),
        "identify_office": naming["office"], "identify_contracting": naming["contracting"],
        "identify_engineering": naming["engineering"],
        "transfer_office": f15["real_minus_counts"],
        "transfer_office_lo": f15["real_minus_counts_lo"],
        "transfer_office_hi": f15["real_minus_counts_hi"],
    }
    return [item("five_questions", outputs, values)]
