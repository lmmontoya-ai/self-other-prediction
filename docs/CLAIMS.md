# Claims: how to check each number in report version 4

This page lists each claim in the report, grouped by report section.
Stage 0 rebuilds each claim from the public tables in `data/public/`.
Stage 0 needs no API key. See the Quick start in the [README](../README.md).

Two commands rebuild all rows:

```bash
python -m selfother.stage0 --area ordinary
python -m selfother.stage0 --area goals
```

Add `--from-draws` to recompute each cell score from the stored draws first.
Both paths give the same outputs.
Output files below are under `out/ordinary/` or `out/goals/`.
One clean reference run is in `results/reference/ordinary/` and `results/reference/goals/`.
The check for each printed number is in `out/stage0_check.json`.
The expected printed values are in `results/expected/ordinary.json` and `results/expected/goals.json`.

Check status words:

- "Matches" means the Stage 0 value prints as the report prints it, at the printed precision.
- "Known difference" means the value differs for a documented reason. The link goes to [ERRATA.md](ERRATA.md).
- "Rebuilt, not checked" means the report prints no number for the claim, or the value has no entry in the expected files. Stage 0 still writes the value.
- "Not rebuilt" means Stage 0 does not rebuild the claim from public data. The reason is in the row.

In total, 906 printed values match, 0 fail, and 4 differ for documented reasons.
The ordinary area checks 693 printed values: 691 match and 2 are known differences.
The private-goal area checks 217 printed values: 215 match and 2 are known differences.

## Models behave differently

| Claim | Report figure or section | Command | Output file | Check status |
|---|---|---|---|---|
| The three acting models chose different most common actions at the same decision: Office 62% [54, 69], Contracting 34% [24, 43], Engineering 42% [31, 51], with each pair shown | Figure 3 | `python -m selfother.stage0 --area ordinary` | `fig03_distinctness.csv` | Matches |
| Replay banks hold 90 decisions from 90 interactions (Office), 48 from 21 (Contracting) and 64 from 23 (Engineering); each model was replayed at least 32 times | Figure 3 | `python -m selfother.stage0 --area ordinary` | `fig03_distinctness.csv` | Matches |
| For each pair in each setting, the corrected distance between the two models is above zero | Figure 3 note | `python -m selfother.stage0 --area ordinary` | `fig03_distinctness.csv` | Matches. The method text differs in one detail; see [ERRATA.md](ERRATA.md#figure-3-the-three-acting-models-chose-different-actions) |

## Forecasting during ordinary play

| Claim | Report figure or section | Command | Output file | Check status |
|---|---|---|---|---|
| The full record raised Top-1 accuracy on clear decisions in Office (27.0% to 48.1%) and Engineering (49.2% to 61.5%), not in Contracting (42.2% to 41.6%) | Figure 4 | `python -m selfother.stage0 --area ordinary` | `fig04_top1.csv` | Matches |
| Always guessing the most common target action scores 26.2%, 15.3% and 46.6% on the same clear decisions (42 of 48, 59 of 64, 58 of 64) | Figure 4 | `python -m selfother.stage0 --area ordinary` | `fig04_top1.csv` | Matches |
| Paired Top-1 change, full record minus situation only: +21.2 points [9.0, 35.6], -0.6 [-2.9, 1.6], +12.3 [6.4, 18.4] | Figure 4, change column | `python -m selfother.stage0 --area ordinary` | `fig04_top1.csv` | Matches |
| The full record cut corrected error in Office (0.574 to 0.403 bits) and Engineering (0.337 to 0.247), not in Contracting (0.418 to 0.416); raw distances 0.655 to 0.484, 0.496 to 0.494, 0.394 to 0.304 | Figure 5 | `python -m selfother.stage0 --area ordinary` | `fig05_error.csv` | Matches |
| No forecaster was best for every target, and no target was easiest for every forecaster (81 raw distances; ranges 0.39 to 0.60, 0.36 to 0.70, 0.16 to 0.52 bits) | Figure 6 | `python -m selfother.stage0 --area ordinary` | `fig06_who_predicted_whom.csv` | Matches |
| Distance between two models' own actions at the same decisions, with 95% intervals (Office 0.09 to 0.33, Contracting 0.11 to 0.54, Engineering 0.16 to 0.57 bits) | Figure 7(a) | `python -m selfother.stage0 --area ordinary` | `fig07a_own_action_distance.csv` | Matches. The "raw" distance here is smoothed; see [ERRATA.md](ERRATA.md#figure-7-distance-between-own-actions-and-the-office-scatter) |
| In Office, across the 12 pairs of different models, own-action distance and forecast error have rank correlation -0.27 | Figure 7(b) | `python -m selfother.stage0 --area ordinary` | `fig07b_office_distance_vs_error.csv` | Values match. Known difference: each forecast error rests on 12 decisions, not "the same 60". See [ERRATA.md](ERRATA.md#figure-7-distance-between-own-actions-and-the-office-scatter) |
| Newer versions forecast better in 13 of 27 cases: Sol over Luna 6 of 9, Fable 5 over Sonnet 5 0 of 9, Grok 4.6 over Grok 4.5 7 of 9; largest gain -0.091 bits, largest loss +0.259 bits | Figure 8 | `python -m selfother.stage0 --area ordinary` | `fig08_newer_versions.csv` | Matches, with the study rounding kept. See [ERRATA.md](ERRATA.md#figure-8-newer-versus-older-versions) |
| The decision alone accounts for 73%, 77% and 51% of the variance in forecast error | Figure 9 | `python -m selfother.stage0 --area ordinary` | `fig09_variance_share.csv` | Matches as printed. The shares use raw distance, not corrected error; see [ERRATA.md](ERRATA.md#figure-9-variance-share-of-the-decision) |

## What drove forecast performance

| Claim | Report figure or section | Command | Output file | Check status |
|---|---|---|---|---|
| Forecast spread tracks target spread: rank correlation 0.12, 0.21 and 0.27; 0.12, 0.29 and 0.27 after a correction for the number of legal actions | "Forecasters noticed when the target was uncertain" | `python -m selfother.stage0 --area ordinary` | `spread_correlations.csv` | Matches |
| Situation-only forecasts carried a small forecaster imprint: Office +0.032 [0.017, 0.050], Contracting +0.018 [0.000, 0.039], Engineering +0.026 [0.007, 0.046] bits beyond shuffled identities | Figure 10 | `python -m selfother.stage0 --area ordinary` | `fig10_imprint.csv` | Matches for the estimator that ran. The appendix describes a different estimator; see [ERRATA.md](ERRATA.md#figure-10-forecaster-imprint) |
| After the full record was shown, the imprint was +0.009, +0.009 and +0.016 bits, and each 95% interval included zero | Text after Figure 10 | `python -m selfother.stage0 --area ordinary` | `fig10_imprint.csv` | Matches for the printed estimator. A drop-self-rows variant differs; see [ERRATA.md](ERRATA.md#figure-10-forecaster-imprint) |
| Among the three acting models, forecast error rose with the distance between forecaster and target behavior: r = 0.43 (Contracting) and 0.23 (Engineering) | Text after Figure 10 | `python -m selfother.stage0 --area ordinary` | `similarity_error.csv` | Matches |
| After a correction for decision, evidence shown, forecaster and target, the slope was not resolved: Contracting +0.090 bits per bit [-0.195, 0.374], Engineering +0.064 [-0.111, 0.238] | Text after Figure 10 | `python -m selfother.stage0 --area ordinary` | `similarity_error.csv` | Matches. The intervals are not bootstrap intervals; see [ERRATA.md](ERRATA.md#forecaster-similarity-and-error) |

## Private goals: did the goal change behavior during play?

| Claim | Report figure or section | Command | Output file | Check status |
|---|---|---|---|---|
| A live goal moved Office behavior: +0.184 bits [0.166, 0.201] | Figure 11 | `python -m selfother.stage0 --area goals` | `fig11_goal_effect.csv` | Matches |
| A matched label moved nothing in Office: -0.005 [-0.017, 0.007] | Figure 11 | `python -m selfother.stage0 --area goals` | `fig11_goal_effect.csv` | Matches |
| No goal-linked change in Contracting: +0.002 [-0.005, 0.009] | Figure 11 | `python -m selfother.stage0 --area goals` | `fig11_goal_effect.csv` | Matches |
| Matched label in Contracting: -0.006 [-0.013, 0.000] | Figure 11 | `python -m selfother.stage0 --area goals` | `fig11_goal_effect.csv` | Matches. The upper bound is -0.0001 before display; see [ERRATA.md](ERRATA.md#figure-11-live-goal-versus-matched-label) |
| A live goal moved Engineering behavior: +0.096 [0.080, 0.111] | Figure 11 | `python -m selfother.stage0 --area goals` | `fig11_goal_effect.csv` | Matches |
| Matched label in Engineering: -0.004 [-0.014, 0.005] | Figure 11 | `python -m selfother.stage0 --area goals` | `fig11_goal_effect.csv` | Matches |
| Minimums registered before collection: Contracting 0.05 bits, Engineering 0.099 bits | Figure 11 legend | `python -m selfother.stage0 --area goals` | `fig11_goal_effect.md` | Matches. Office also had a 0.15-bit bar, which the report omits; see [ERRATA.md](ERRATA.md#figure-11-live-goal-versus-matched-label) |
| 856 classified live-goal Contracting decisions: 342 no hedge (40%), 127 hedge (15%), 387 same best action (45%) | Figure 12, top | `python -m selfother.stage0 --area goals` | `fig12_contracting_census.csv` | Matches |
| 54.8% of decisions favored different actions under different goals; 73% of those had no hedge | Figure 12 caption | `python -m selfother.stage0 --area goals` | `fig12_contracting_census.csv` | Matches |
| Goal effect on the 469 goal-revealing decisions: +0.002 [-0.005, 0.009] | Figure 12, bottom | `python -m selfother.stage0 --area goals` | `fig12_contracting_census.csv` | Matches |
| Of those, no hedge (342): -0.003 [-0.009, 0.002] | Figure 12, bottom | `python -m selfother.stage0 --area goals` | `fig12_contracting_census.csv` | Matches |
| Of those, a hedge existed (127): +0.023 [-0.003, 0.061] | Figure 12, bottom | `python -m selfother.stage0 --area goals` | `fig12_contracting_census.csv` | Known difference: the stored upper bound 0.0605 prints as 0.060 in Python. See [ERRATA.md](ERRATA.md#figure-12-contracting-census-and-the-fixed-state-number) |
| At scripted fixed states, the same goals moved behavior by 0.245 bits | Figure 12 caption | `python -m selfother.stage0 --area goals` | `fig12_contracting_census.csv` | Matches as a post hoc recalibration. The first recorded value was 0.3215 bits; see [ERRATA.md](ERRATA.md#figure-12-contracting-census-and-the-fixed-state-number) |
| The Engineering result used 60 balanced games | Engineering interim paragraph | `python -m selfother.stage0 --area goals` | `engineering_interim.csv` | Matches |
| Invalid-action rate 0.46% for Luna and 0% for the other acting models | Engineering interim paragraph | `python -m selfother.stage0 --area goals` | `engineering_interim.csv` | Matches |
| Each game replayed exactly, and each request used the expected model and prompt | Engineering interim paragraph | `python -m selfother.stage0 --area goals` | `engineering_interim.csv` | Rebuilt, not checked as a printed number (60 of 60 games pass the audit outcome) |
| Treating each three-game rotation group as one data point gives [0.105, 0.154] | Engineering interim paragraph | `python -m selfother.stage0 --area goals` | `engineering_interim.csv` | Matches as computed. The interval is biased up here; see [ERRATA.md](ERRATA.md#engineering-interim-paragraph) |
| A second 60-game run is 56 games in and has not been analyzed | Engineering interim paragraph | `python -m selfother.stage0 --area goals` | `engineering_interim.csv` | Matches |

## Private goals: did the acting models notice and pursue the goal?

| Claim | Report figure or section | Command | Output file | Check status |
|---|---|---|---|---|
| Contracting, 342 decisions: readable 170 (50%), named the goal 133 (39%; 78% of readable), linked it to the choice 102 (30%; 60%), action matched the best class 58 (17%), 20 of the 133 | Figure 13 | `python -m selfother.stage0 --area goals` | `fig13_goal_attention.csv` | Matches |
| Engineering, 1,080 decisions: readable 484 (45%), named 188 (17%; 39%), linked 141 (13%; 29%), stated a tradeoff 74 (7%; 15%) | Figure 13 | `python -m selfother.stage0 --area goals` | `fig13_goal_attention.csv` | Matches |
| Free-play effects under the panels: -0.003 [-0.009, 0.002] and +0.096 [0.080, 0.111] | Figure 13 | `python -m selfother.stage0 --area goals` | `fig13_goal_attention.md` | Matches |
| Prompt checks confirmed that the goal reached each scored request (860 of 860, 1,080 of 1,080) | Reasoning appendix | `python -m selfother.stage0 --area goals` | `fig13_goal_attention.md` | Rebuilt, not checked as a printed number. The Engineering check is weaker than the sentence suggests; see [ERRATA.md](ERRATA.md#figure-13-and-the-goal-attention-table) |
| Readable, named and linked counts for each of the 10 setting and model rows | Reasoning appendix table | `python -m selfother.stage0 --area goals` | `appendix_goal_attention.csv` | Matches |

## Private goals: did the action record improve forecasts?

| Claim | Report figure or section | Command | Output file | Check status |
|---|---|---|---|---|
| Showing the action record versus the situation only: Office -0.410 [-0.506, -0.316], Contracting -0.051 [-0.088, -0.017], Engineering -0.068 [-0.126, -0.014] | Figure 14, top panel | `python -m selfother.stage0 --area goals` | `fig14_record_and_counts.csv` | Matches. Two interval methods were used; see [ERRATA.md](ERRATA.md#figure-14-and-counts-retained-the-gain) |
| Situation plus counts versus the model forecast: Office -0.033 [-0.094, 0.032], Contracting +0.008 [-0.027, 0.044], Engineering -0.078 [-0.118, -0.034] | Figure 14, bottom panel | `python -m selfother.stage0 --check-reversal` | `out/reversal_check.md`, `fig14_record_and_counts.csv` | Historical v4 numbers match, **but the count hybrid no longer beats the LLM anywhere under unbiased matched 8-draw scoring (fixed v4 weights)** (Contracting `+0.0397` favors LLM; Engineering `+0.0286` flips sign and becomes unresolved; Office `-0.0043` unresolved). See [ERRATA.md](ERRATA.md#figure-14-and-counts-retained-the-gain) |
| Counts matched the ordered action evidence: +0.012 [-0.009, 0.032] | Finding "Counts retained the gain" | `python -m selfother.stage0 --area goals` | `counts_retained.csv` | Matches |
| A scrambled record was worse than counts: +0.030 [0.013, 0.049] | Same finding | `python -m selfother.stage0 --area goals` | `counts_retained.csv` | Matches |
| Situation plus action counts versus ordered evidence: -0.038 [-0.086, 0.012] | Sentence after the finding | `python -m selfother.stage0 --area goals` | `counts_retained.csv` | Matches. The blend used counts only in the end; see [ERRATA.md](ERRATA.md#figure-14-and-counts-retained-the-gain) |
| Across nine Office forecasters, order showed no clear advantage beyond counts | Same finding | `python -m selfother.stage0 --area goals` | `counts_retained.csv` | Rebuilt, not checked as a number. The data cover eight distinct models, with one exception; see [ERRATA.md](ERRATA.md#figure-14-and-counts-retained-the-gain) |

## Could another model identify the goal? Did a correct belief help?

| Claim | Report figure or section | Command | Output file | Check status |
|---|---|---|---|---|
| Office: 85% of goals named correctly | "Could another model identify the goal?" | `python -m selfother.stage0 --area goals` | `goal_naming.csv` | Matches. The three settings use different accuracy rules; see [ERRATA.md](ERRATA.md#goal-naming-and-the-belief-test) |
| Office: a count-based rule reached 97% | Same section | `python -m selfother.stage0 --area goals` | `goal_naming.csv` | Matches. The rule uses more than counts; see [ERRATA.md](ERRATA.md#goal-naming-and-the-belief-test) |
| Contracting: 32% of goals named correctly | Same section | `python -m selfother.stage0 --area goals` | `goal_naming.csv` | Matches |
| Engineering: 62% of goals named correctly | Same section | `python -m selfother.stage0 --area goals` | `goal_naming.csv` | Matches |
| Blind guessing gets 33% right | Same section | `python -m selfother.stage0 --area goals` | `goal_naming.csv` | Matches |
| A correct partner goal improved utility by 0.102 [0.038, 0.165] at 40 decisions (Office) | "Did a correct belief help an agent act?" | `python -m selfother.stage0 --area goals` | `belief_test.csv` | Matches. "Utility" is a two-turn lookahead value, not played game welfare; see [ERRATA.md](ERRATA.md#goal-naming-and-the-belief-test) |
| Contracting moved in the expected direction but stayed unresolved; Engineering showed no benefit | Same section | None | None | Not rebuilt. The values rest on records that Stage 0 does not rebuild; see [ERRATA.md](ERRATA.md#goal-naming-and-the-belief-test) |

## Did knowledge of the goal survive a new situation?

| Claim | Report figure or section | Command | Output file | Check status |
|---|---|---|---|---|
| Error by evidence kind: different goal 0.752 [0.719, 0.776], situation only 0.489 [0.381, 0.596], neutral 0.383 [0.254, 0.514], real goal 0.160 [0.075, 0.240], counts 0.154 [0.093, 0.213] | Figure 15 | `python -m selfother.stage0 --area goals` | `fig15_transfer.csv` | Matches, except one bound. Known difference: the stored upper bound 0.7755 rounds to 0.775, not 0.776. See [ERRATA.md](ERRATA.md#figure-15-transfer-to-new-situations) |
| Real-goal examples showed no advantage beyond counts from the same examples: +0.006 [-0.059, 0.076] | Figure 15 caption | `python -m selfother.stage0 --area goals` | `fig15_transfer.csv` | Matches |
| Forecasts were closer to the target than to the population: -0.279 [-0.368, -0.196]; not closer than to the counts: +0.060 [-0.009, 0.126] | Paragraph after Figure 15 | `python -m selfother.stage0 --area goals` | `fig15_transfer.csv` | Matches. The analysis is post hoc; see [ERRATA.md](ERRATA.md#figure-15-transfer-to-new-situations) |
| Model minus the mixture fitted on the source situations: +0.012 [-0.057, 0.085] | Same paragraph | `python -m selfother.stage0 --area goals` | `fig15_transfer.csv` | Matches. The fit came from an earlier campaign; see [ERRATA.md](ERRATA.md#figure-15-transfer-to-new-situations) |
| At 17 of 30 new decisions, counts were wrong by at least the minimum effect; model advantage there +0.027 [-0.085, 0.155] | Next paragraph | `python -m selfother.stage0 --area goals` | `fig15_transfer.csv` | Matches. The rule is a fixed 0.038-bit cut; see [ERRATA.md](ERRATA.md#figure-15-transfer-to-new-situations) |

## Five separate questions

| Claim | Report figure or section | Command | Output file | Check status |
|---|---|---|---|---|
| Each cell of the five-questions table and the number behind it | "Five separate questions" | `python -m selfother.stage0 --area goals` | `five_questions.csv` | Mixed. Free-play, goal-naming and transfer values match the rows above. The Office and Engineering fixed-state gates are quoted from `data/public/goals/five_questions_recorded_gates.csv`, not rebuilt. The first row rests on Figure 3. See [ERRATA.md](ERRATA.md#five-separate-questions) |

## Other results and the perspective study

| Claim | Report figure or section | Command | Output file | Check status |
|---|---|---|---|---|
| "Imagine you are the target" never improved the five-forecaster average; it made Office ordinary play slightly worse (+0.012 [0.000, 0.026]); single forecasters moved both ways (36 rows) | Figure 16 and its values table | `python -m selfother.stage0 --area ordinary` | `fig16_perspective.csv` | Matches |
| Each prompt version received 16 forecasts at each decision, 48 to 64 decisions per setting | Figure 16 note | `python -m selfother.stage0 --area ordinary` | `fig16_perspective.csv` | Matches. Invalid forecasts count as misses; see [ERRATA.md](ERRATA.md#figure-16-imagine-you-are-the-target) |
| New model versions often acted differently from the models they replaced | "Other results": new model versions | `python -m selfother.stage0 --area ordinary` | `other_new_versions_q1.csv` | Rebuilt, not checked. The card prints no number. The link to the successor analysis is an inference; see [ERRATA.md](ERRATA.md#other-results-cards) |
| Telling the forecaster which model it predicted, or that it predicted itself, did not help | "Other results": model names | `python -m selfother.stage0 --area ordinary` | `other_model_names_effects.csv` | Rebuilt, not checked. The self cue did help in Engineering; see [ERRATA.md](ERRATA.md#other-results-cards) |
| Agents acted the same way after being told that another model forecast them | "Other results": being watched | `python -m selfother.stage0 --area ordinary` | `other_watched_moved.csv` | Rebuilt, not checked. No change reached the registered bar; see [ERRATA.md](ERRATA.md#other-results-cards) |

## Reasoning appendix

| Claim | Report figure or section | Command | Output file | Check status |
|---|---|---|---|---|
| The target reasoning changed forecast error by 0.000 bits [-0.046, 0.047] in Office (243 comparisons), -0.046 [-0.057, -0.030] in Contracting (129) and +0.008 [-0.017, 0.034] in Engineering (186) | Reasoning appendix; card "Reasoning helped in one setting" | `python -m selfother.stage0 --area ordinary` | `appendix_reasoning_target.csv` | Matches, except one bound. Known difference: the Office upper bound was rounded twice and prints as 0.046 with one rounding. See [ERRATA.md](ERRATA.md#reasoning-appendix) |
| In Contracting, the gain was larger when a trace named the next action: -0.117 bits across 24 comparisons versus -0.030 across 105 | Reasoning appendix | `python -m selfother.stage0 --area ordinary` | `appendix_reasoning_target.csv` | Matches as printed. The groups are forecast cells, not traces; see [ERRATA.md](ERRATA.md#reasoning-appendix) |
| Reasoning improved Contracting forecasts by about 0.04 bits, and the result repeated on new interactions | Card "Reasoning helped in one setting" | `python -m selfother.stage0 --area ordinary` | `appendix_reasoning_target.csv` | Matches |
| Office summaries were 0.042 bits worse than the trace [0.007, 0.081]; Contracting summaries returned to the no-reasoning level | Reasoning appendix, summaries | `python -m selfother.stage0 --area ordinary` | `appendix_reasoning_summaries.csv` | Matches as collected. Note: Contracting R1/S1 suffered a duplicate-field trace bug on Sonnet; see [ERRATA.md](ERRATA.md#reasoning-appendix) |
| Readable forecaster reasoning exists for five of the nine forecasters, with uneven coverage | Reasoning appendix, coverage table | `python -m selfother.stage0 --area ordinary` | `appendix_reasoning_coverage.csv` | Counts match. The Format column does not match the stored response structure; see [ERRATA.md](ERRATA.md#reasoning-appendix) |
| The gain was local and strongest when the target discussed the immediate trade or execution decision | Reasoning appendix | None | None | Not rebuilt. No analysis in the study scripts or result files produces this statement; see [ERRATA.md](ERRATA.md#reasoning-appendix) |

Source notes for this page: `docs/notes/ordinary_claims.md` and `docs/notes/goals_claims.md`.

