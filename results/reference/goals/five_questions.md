# Five separate questions: each cell and its number

| question | setting | cell | number | source |
|---|---|---|---|---|
| Do models behave differently? | Office | Yes | 62% [54, 69] of fixed decisions with different most common actions | report Figure 3 (ordinary-play area) |
| Do models behave differently? | Contracting | Yes | 34% [24, 43] | report Figure 3 (ordinary-play area) |
| Do models behave differently? | Engineering | Yes | 42% [31, 51] | report Figure 3 (ordinary-play area) |
| Does the goal change action at a fixed state? | Office | Yes | 0.848 [0.8275, 0.8663] bits vs bar 0.15 (PASS) | recorded phase-2 gate, five_questions_recorded_gates.csv (not rebuilt) |
| Does the goal change action at a fixed state? | Contracting | Yes | 0.245 bits vs bar 0.05 (first recorded 0.3215) | fig12.fixed_state (rebuilt) |
| Does the goal change action at a fixed state? | Engineering | Yes, with operational wording | iteration 1 FAIL (0.307 vs 0.4); iteration 2, reworded, PASS (1.000 vs 0.4) | recorded phase-2 gates, five_questions_recorded_gates.csv (not rebuilt) |
| Does the goal leave a stable footprint during free play? | Office | Yes | +0.184 [0.166, 0.201] bits | fig11.office_live (rebuilt) |
| Does the goal leave a stable footprint during free play? | Contracting | No detectable overall footprint | +0.002 [−0.005, 0.009] bits | fig11.contracting_live (rebuilt) |
| Does the goal leave a stable footprint during free play? | Engineering | Yes, but an effect of at least 0.099 bits was not established | +0.096 [0.080, 0.111] bits; lower bound below 0.099 | fig11.engineering_live (rebuilt) |
| Can another model identify the goal? | Office | From action history | 85% named correctly (count rule 97%) | goal_naming.office, goal_naming.office_count_rule (rebuilt) |
| Can another model identify the goal? | Contracting | No | 32% (chance 33%) | goal_naming.contracting (rebuilt) |
| Can another model identify the goal? | Engineering | Partly from public state | 62% | goal_naming.engineering (rebuilt) |
| Does goal information transfer beyond counts? | Office | No measurable advantage | real-goal examples minus counts +0.006 [−0.059, 0.076] bits | fig15.real_minus_counts (rebuilt) |
| Does goal information transfer beyond counts? | Contracting | Not run because no overall causal footprint was detected | +0.002 [−0.005, 0.009] bits | fig11.contracting_live (rebuilt); the stage was halted by the S0 gate |
| Does goal information transfer beyond counts? | Engineering | Not run because the causal minimum was not met | lower bound 0.080 < 0.099 | fig11.engineering_live_lo (rebuilt) |
