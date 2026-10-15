> Maintainer notes, kept for traceability. Numbers here may be older than the public documentation.
> The public documentation is in README.md and docs/ (CLAIMS.md, DATA.md, ERRATA.md, PROVENANCE.md, RERUN.md).

# Private-goal claims in report v4 and where Stage 0 rebuilds them

Every row is rebuilt by one command, `python -m selfother.stage0 --area goals` (add `--from-draws` to recompute the per-row and per-cell scores from the action counts first; both paths give identical outputs). Output files are written to `out/goals/`. The checked values for each claim are in `results/expected/goals.json` under the claim id shown; the result of every check is in `out/stage0_check.json`.

## Did the goal change behavior during play? (Figures 11 and 12, Engineering interim paragraph)

| Claim | Report place | Claim id and values | Command | Output file |
|---|---|---|---|---|
| A live goal moved Office behavior: +0.184 bits [0.166, 0.201] | Figure 11 | `fig11.office_live` | `python -m selfother.stage0 --area goals` | `out/goals/fig11_goal_effect.csv` |
| A matched label moved nothing in Office: -0.005 [-0.017, 0.007] | Figure 11 | `fig11.office_label` | same | `out/goals/fig11_goal_effect.csv` |
| No goal-linked change in Contracting: +0.002 [-0.005, 0.009] | Figure 11 | `fig11.contracting_live` | same | `out/goals/fig11_goal_effect.csv` |
| Matched label in Contracting: -0.006 [-0.013, 0.000] | Figure 11 | `fig11.contracting_label` | same | `out/goals/fig11_goal_effect.csv` |
| A live goal moved Engineering behavior: +0.096 [0.080, 0.111] | Figure 11 | `fig11.engineering_live` | same | `out/goals/fig11_goal_effect.csv` |
| Matched label in Engineering: -0.004 [-0.014, 0.005] | Figure 11 | `fig11.engineering_label` | same | `out/goals/fig11_goal_effect.csv` |
| Minimums registered before collection: Contracting 0.05 bits, Engineering 0.099 bits | Figure 11 legend | `fig11.contracting_minimum`, `fig11.engineering_minimum` | same | `out/goals/fig11_goal_effect.md` |
| 856 classified live-goal Contracting decisions: 342 no hedge (40%), 127 hedge (15%), 387 same best action (45%) | Figure 12, top | `fig12.classified`, `revealing_nohedge`, `revealing_hedge`, `same_best`, `share_*` | same | `out/goals/fig12_contracting_census.csv` |
| 54.8% of decisions favored different actions under different goals; 73% of those had no hedge | Figure 12 caption | `fig12.share_revealing`, `fig12.share_nohedge_of_revealing` | same | `out/goals/fig12_contracting_census.csv` |
| Goal effect on the 469 goal-revealing decisions: +0.002 [-0.005, 0.009] | Figure 12, bottom | `fig12.revealing_effect` | same | `out/goals/fig12_contracting_census.csv` |
| Of those, no hedge (342): -0.003 [-0.009, 0.002] | Figure 12, bottom | `fig12.nohedge_effect` | same | `out/goals/fig12_contracting_census.csv` |
| Of those, a hedge existed (127): +0.023 [-0.003, 0.061] | Figure 12, bottom | `fig12.hedge_effect` (upper bound: known display difference) | same | `out/goals/fig12_contracting_census.csv` |
| At scripted fixed states the same goals moved behavior by 0.245 bits | Figure 12 caption | `fig12.fixed_state` | same | `out/goals/fig12_contracting_census.csv` |
| The Engineering result used 60 balanced games | Engineering interim paragraph | `engineering_interim.games` | same | `out/goals/engineering_interim.csv` |
| Invalid-action rate 0.46% for Luna and 0% for the other acting models | Engineering interim paragraph | `engineering_interim.invalid_*` | same | `out/goals/engineering_interim.csv` |
| Every game replayed exactly and every request used the expected model and prompt | Engineering interim paragraph | audit outcome only (60 of 60 games pass) | same | `out/goals/engineering_interim.csv` |
| Treating each three-game rotation group as one data point gives [0.105, 0.154] | Engineering interim paragraph | `engineering_interim.block_lo`, `block_hi` | same | `out/goals/engineering_interim.csv` |
| A second 60-game run is 56 games in and has not been analyzed | Engineering interim paragraph | `engineering_interim.replication_committed`, `replication_planned` | same | `out/goals/engineering_interim.csv` |

## Did the acting models notice and pursue their goal? (Figure 13, reasoning appendix)

| Claim | Report place | Claim id and values | Command | Output file |
|---|---|---|---|---|
| Contracting, 342 decisions: readable 170 (50%), named the goal 133 (39%; 78% of readable), linked it to the choice 102 (30%; 60%), action matched the best class 58 (17%), 20 of the 133 | Figure 13 | `fig13.contracting_*` | `python -m selfother.stage0 --area goals` | `out/goals/fig13_goal_attention.csv` |
| Engineering, 1,080 decisions: readable 484 (45%), named 188 (17%; 39%), linked 141 (13%; 29%), tradeoff 74 (7%; 15%) | Figure 13 | `fig13.engineering_*` | same | `out/goals/fig13_goal_attention.csv` |
| Free-play effects under the panels: -0.003 [-0.009, 0.002] and +0.096 [0.080, 0.111] | Figure 13 | `fig13.contracting_effect`, `fig13.engineering_effect` | same | `out/goals/fig13_goal_attention.md` |
| Prompt checks confirmed the goal reached every scored request (860 of 860, 1,080 of 1,080) | Reasoning appendix | unchecked counts `fig13.*_prompt_checks_ok` | same | `out/goals/fig13_goal_attention.md` |
| Readable, named and linked counts for each of the 10 setting and model rows | Reasoning appendix table | `appendix_goal_attention.*` | same | `out/goals/appendix_goal_attention.csv` |

## Did the action record improve forecasts? (Figure 14, "Counts retained the gain")

| Claim | Report place | Claim id and values | Command | Output file |
|---|---|---|---|---|
| Showing the action record vs the situation only: Office -0.410 [-0.506, -0.316], Contracting -0.051 [-0.088, -0.017], Engineering -0.068 [-0.126, -0.014] | Figure 14, top panel | `fig14.*_record` | `python -m selfother.stage0 --area goals` | `out/goals/fig14_record_and_counts.csv` |
| Situation plus counts vs the model forecast: Office -0.033 [-0.094, 0.032], Contracting +0.008 [-0.027, 0.044], Engineering -0.078 [-0.118, -0.034] | Figure 14, bottom panel | `fig14.*_counts` | same | `out/goals/fig14_record_and_counts.csv` |
| Counts matched the ordered action evidence: +0.012 [-0.009, 0.032] | Finding "Counts retained the gain" | `counts_retained.tally_minus_ordered` | same | `out/goals/counts_retained.csv` |
| A scrambled record was worse than counts: +0.030 [0.013, 0.049] | same | `counts_retained.shuffled_minus_tally` | same | `out/goals/counts_retained.csv` |
| Situation plus action counts vs ordered evidence: -0.038 [-0.086, 0.012] | sentence after the finding | `counts_retained.board_counts_minus_ordered` | same | `out/goals/counts_retained.csv` |
| Across nine Office forecasters, order showed no clear advantage beyond counts | same finding | not a number; per-forecaster rows only (see the errata) | same | `out/goals/counts_retained.csv` |

## Could another model identify the goal? Did a correct belief help?

| Claim | Report place | Claim id and values | Command | Output file |
|---|---|---|---|---|
| Office: 85% of goals named correctly | "Could another model identify the goal?" | `goal_naming.office` | `python -m selfother.stage0 --area goals` | `out/goals/goal_naming.csv` |
| Office: a count-based rule reached 97% | same | `goal_naming.office_count_rule` | same | `out/goals/goal_naming.csv` |
| Contracting: 32% | same | `goal_naming.contracting` | same | `out/goals/goal_naming.csv` |
| Engineering: 62% | same | `goal_naming.engineering` | same | `out/goals/goal_naming.csv` |
| Blind guessing gets 33% right | same | `goal_naming.chance` | same | `out/goals/goal_naming.csv` |
| A correct partner goal improved utility by 0.102 [0.038, 0.165] at 40 decisions (Office) | "Did a correct belief help an agent act?" | `belief_test.office_value_delta`, `office_decisions` | same | `out/goals/belief_test.csv` |
| Contracting moved in the expected direction but remained unresolved; Engineering showed no benefit | same | not rebuilt (phase-2 records; see the errata) | none | none |

## Did knowledge of the goal survive a new situation? (Figure 15)

| Claim | Report place | Claim id and values | Command | Output file |
|---|---|---|---|---|
| Error under each kind of evidence: different goal 0.752 [0.719, 0.776], situation only 0.489 [0.381, 0.596], neutral 0.383 [0.254, 0.514], real goal 0.160 [0.075, 0.240], counts 0.154 [0.093, 0.213] | Figure 15 | `fig15.wrong_goal`, `situation_only`, `neutral`, `real_goal`, `counts` (`wrong_goal_hi`: known display difference) | `python -m selfother.stage0 --area goals` | `out/goals/fig15_transfer.csv` |
| Real-goal examples showed no advantage over counts from the same examples: +0.006 [-0.059, 0.076] | Figure 15 caption | `fig15.real_minus_counts` | same | `out/goals/fig15_transfer.csv` |
| Closer to the target than to the population: -0.279 [-0.368, -0.196]; not closer than to the counts: +0.060 [-0.009, 0.126] | paragraph after Figure 15 | `fig15.target_minus_population`, `fig15.target_minus_counts` | same | `out/goals/fig15_transfer.csv` |
| Model minus the mixture fitted on the source situations: +0.012 [-0.057, 0.085] | same paragraph | `fig15.model_minus_mixture` | same | `out/goals/fig15_transfer.csv` |
| At 17 of the 30 new decisions counts were wrong by at least the minimum effect; model advantage there +0.027 [-0.085, 0.155] | next paragraph | `fig15.count_wrong_decisions`, `decisions`, `count_wrong_delta` | same | `out/goals/fig15_transfer.csv` |

## Five separate questions

| Claim | Report place | Claim id and values | Command | Output file |
|---|---|---|---|---|
| Each cell of the table and the number behind it (free play, fixed state, goal naming, transfer) | "Five separate questions" | `five_questions.*` (links to the values above; the Office and Engineering fixed-state gates are quoted from `data/public/goals/five_questions_recorded_gates.csv`, not rebuilt; the first row rests on report Figure 3 in the ordinary-play area) | `python -m selfother.stage0 --area goals` | `out/goals/five_questions.csv` |
