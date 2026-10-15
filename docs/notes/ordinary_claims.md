> Maintainer notes, kept for traceability. Numbers here may be older than the public documentation.
> The public documentation is in README.md and docs/ (CLAIMS.md, DATA.md, ERRATA.md, PROVENANCE.md, RERUN.md).

# Ordinary play: report v4 claims and where Stage 0 rebuilds them

One row per claim in the ordinary-play part of report v4 (Figures 3 to 10, 16, the forecaster-similarity sentences, the reasoning appendix and the "Other results" cards). Every row is rebuilt by the same command, which also checks each printed number against `results/expected/ordinary.json`:

```
python -m selfother.stage0 --area ordinary
```

Output files are relative to the output folder (default `out/ordinary/`). Add `--from-draws` to recompute every per-cell score from the draw lists instead of reading the shipped score columns. Reference outputs of one clean run are in `results/reference/ordinary/`.

The check covers 693 numbers that report v4 prints in this area (typed or parsed from the report text). 691 match at the printed precision; 2 differ for documented reasons (the Figure 7(b) caption's decision count and the Office reasoning upper bound; see `ordinary_errata.md`). The "Other results" cards print no number; their values are rebuilt but not checked.

| Claim | Report | Output file |
|---|---|---|
| The three acting models chose different most common actions at the same decision: Office 62% [54, 69], Contracting 34% [24, 43], Engineering 42% [31, 51] of decisions, with each pair shown | Figure 3 | `fig03_distinctness.csv` |
| Same-state replay banks: 90 decisions from 90 interactions (Office), 48 from 21 (Contracting), 64 from 23 (Engineering); each model replayed at least 32 times | Figure 3 | `fig03_distinctness.csv` |
| For every pair in every setting the corrected distance between the two models is above zero | Figure 3 note | `fig03_distinctness.csv` |
| The full record raised Top-1 accuracy on clear decisions in Office (27.0% to 48.1%) and Engineering (49.2% to 61.5%), not in Contracting (42.2% to 41.6%) | Figure 4 | `fig04_top1.csv` |
| Always guessing the most common target action scores 26.2%, 15.3% and 46.6% on the same clear decisions (42 of 48, 59 of 64, 58 of 64) | Figure 4 | `fig04_top1.csv` |
| Paired Top-1 change, full record minus situation only: +21.2 points [9.0, 35.6], -0.6 [-2.9, 1.6], +12.3 [6.4, 18.4] | Figure 4, change column | `fig04_top1.csv` |
| The full record cut corrected error in Office (0.574 to 0.403 bits) and Engineering (0.337 to 0.247), not in Contracting (0.418 to 0.416); raw distances 0.655 to 0.484, 0.496 to 0.494, 0.394 to 0.304 | Figure 5 | `fig05_error.csv` |
| No forecaster was best for every target, and no target was easiest for every forecaster (81 raw distances; ranges 0.39 to 0.60, 0.36 to 0.70, 0.16 to 0.52 bits) | Figure 6 | `fig06_who_predicted_whom.csv` |
| Distance between two models' own actions at the same decisions, 5 x 3 matrices with 95% intervals (Office 0.09 to 0.33, Contracting 0.11 to 0.54, Engineering 0.16 to 0.57 bits) | Figure 7(a) | `fig07a_own_action_distance.csv` |
| In Office, across the 12 pairs of different models, own-action distance and forecast error have rank correlation -0.27 (15-row values table) | Figure 7(b) | `fig07b_office_distance_vs_error.csv` |
| Newer versions forecast better in 13 of 27 comparisons: Sol over Luna 6 of 9, Fable 5 over Sonnet 5 0 of 9, Grok 4.6 over Grok 4.5 7 of 9; largest improvement -0.091 bits, largest worsening +0.259 bits (54 errors with intervals) | Figure 8 | `fig08_newer_versions.csv` |
| The decision alone accounts for 73%, 77% and 51% of the variance in forecast error | Figure 9 | `fig09_variance_share.csv` |
| Forecast spread tracks target spread: rank correlation 0.12, 0.21 and 0.27; 0.12, 0.29 and 0.27 after accounting for the number of legal actions | "Forecasters noticed when the target was uncertain" | `spread_correlations.csv` |
| Situation-only forecasts carried a small forecaster imprint: Office +0.032 [0.017, 0.050], Contracting +0.018 [0.000, 0.039], Engineering +0.026 [0.007, 0.046] bits beyond shuffled identities | Figure 10 | `fig10_imprint.csv` |
| After the full record was shown the imprint was +0.009, +0.009 and +0.016 bits, and every 95% interval included zero | Text after Figure 10 | `fig10_imprint.csv` |
| Among the three acting models, forecast error rose with the distance between forecaster and target behavior: r = 0.43 (Contracting) and 0.23 (Engineering) | Text after Figure 10 | `similarity_error.csv` |
| After accounting for decision, evidence shown, forecaster and target, the slope was unresolved: Contracting +0.090 bits per bit [-0.195, 0.374], Engineering +0.064 [-0.111, 0.238] | Text after Figure 10 | `similarity_error.csv` |
| "Imagine you are the target" never improved the five-forecaster average; it made Office ordinary play slightly worse (+0.012 [0.000, 0.026]); individual forecasters moved both ways (36 rows) | Figure 16 and its values table | `fig16_perspective.csv` |
| Each prompt version received 16 forecasts at every decision, 48 to 64 decisions per setting | Figure 16 note | `fig16_perspective.csv` |
| The target's own reasoning changed forecast error by 0.000 bits [-0.046, 0.047] in Office (243 comparisons), -0.046 [-0.057, -0.030] in Contracting (129) and +0.008 [-0.017, 0.034] in Engineering (186) | Reasoning appendix, "Did the target's reasoning improve forecasts?"; card "Reasoning helped in one setting" | `appendix_reasoning_target.csv` |
| In Contracting the gain was larger when a trace named the next action: -0.117 bits across 24 comparisons versus -0.030 across 105 | Reasoning appendix | `appendix_reasoning_target.csv` |
| Reasoning improved Contracting forecasts by about 0.04 bits, and the result repeated on new interactions | Card "Reasoning helped in one setting" | `appendix_reasoning_target.csv` |
| Office summaries were 0.042 bits worse than the trace [0.007, 0.081]; Contracting summaries returned to the no-reasoning baseline | Reasoning appendix, "Were summaries equivalent to the full text?" | `appendix_reasoning_summaries.csv` |
| Readable forecaster reasoning exists for five of the nine forecasters, with uneven coverage (qualitative table; counts rebuilt) | Reasoning appendix, "Can we compare all nine forecasters from their reasoning?" | `appendix_reasoning_coverage.csv` |
| New model versions often acted differently from the models they replaced (no printed number; the successor comparison behind it is rebuilt) | "Other results": new model versions | `other_new_versions_q1.csv` |
| Telling the forecaster which model it was predicting, or that it was predicting itself, did not help (no printed number; the identity-cue effects are rebuilt) | "Other results": model names | `other_model_names_effects.csv` |
| Agents acted the same way after being told another model was forecasting them (no printed number; the observation test is rebuilt) | "Other results": being watched | `other_watched_moved.csv` |
