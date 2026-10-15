# Figure 15 and the transfer paragraphs (Office, held-out scenario)

| estimate | kind | key | n | clusters | positions | raw | mean | lo | hi | passes_bar |
|---|---|---|---|---|---|---|---|---|---|---|
| Examples from a different goal | level | wrong_objective | 150 | 15 |  | 0.7521320909 | 0.752132 | 0.7189 | 0.7755 |  |
| The current situation only | level | board_only | 150 | 15 |  | 0.4894237563 | 0.489424 | 0.3807 | 0.596 |  |
| Neutral examples | level | neutral | 150 | 15 |  | 0.3827199484 | 0.38272 | 0.2535 | 0.5138 |  |
| Examples of the real goal | level | true_objective | 150 | 15 |  | 0.1599091558 | 0.159909 | 0.0749 | 0.2398 |  |
| Just counts from those examples | level | transported_count | 30 | 15 |  | 0.1541357771 | 0.154136 | 0.0934 | 0.2133 |  |
| X_true_demo - X_transported_count | registered contrast (P3) | X_true_demo - X_transported_count | 150 | 15 |  | 0.0057647571 | 0.005765 | -0.0587 | 0.0763 | 0 |
| X_true_demo - X_board_only | registered contrast (P3) | X_true_demo - X_board_only | 150 | 15 |  | -0.3295146005 | -0.329515 | -0.4502 | -0.2166 | 1 |
| X_true_demo - X_wrong_objective | registered contrast (P3) | X_true_demo - X_wrong_objective | 150 | 15 |  | -0.5922229351 | -0.592223 | -0.6847 | -0.502 | 1 |
| X_true_demo - X_neutral | registered contrast (P3) | X_true_demo - X_neutral | 150 | 15 |  | -0.2228107926 | -0.222811 | -0.3472 | -0.1151 | 1 |
| closer to target than to population centroid | geometry (post hoc) | target_minus_population_centroid_bits | 150 | 15 |  | -0.2793431319 | -0.279343 | -0.368 | -0.1962 |  |
| closer to target than to transported counts | geometry (post hoc) | target_minus_transported_count_bits | 150 | 15 |  | 0.0595989642 | 0.059599 | -0.009 | 0.1263 |  |
| model minus situation-plus-counts mixture (w = 1.0) | mixture (post hoc) | true_examples_minus_board_plus_counts | 150 | 15 |  | 0.0116661878 | 0.011666 | -0.0566 | 0.0854 |  |
| real goal minus counts, count wrong decisions | diagnostic (post hoc) | count_wrong | 85 | 11 | 17 | 0.0267482144 | 0.026748 | -0.0847 | 0.1552 |  |
| real goal minus counts, count adequate decisions | diagnostic (post hoc) | count_adequate | 65 | 11 | 13 | -0.0216751486 | -0.021675 | -0.0302 | -0.0128 |  |

Levels and contrasts: matched-m corrected error, 95% intervals from 4,000 resamples of the 15 held-out episodes (seed 41). Registered bar for P3 contrasts: upper bound <= -0.038.
Geometry: raw Jensen-Shannon divergence, real-goal arm only. Mixture weight fitted on phase-2 Office source situations.
