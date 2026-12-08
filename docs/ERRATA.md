# Errata for report version 4

This page lists each place where report version 4 differs from the code, data or registrations behind it.
Items are grouped by report section.
Each item states what the report says, what the code and data show, the effect on the numbers, and whether the headline result changes.
The headline result is the abstract claim. Forecasts improved when evidence showed stable patterns. Yet a baseline that uses the current situation and action counts matched or beat the model forecasts. Real-goal examples in new situations showed no measurable advantage beyond counts.

**One item below changes that headline result:** the Figure 14 bottom-panel scoring asymmetry invalidates the v4 claim that the count hybrid matched or beat the model. Under unbiased single-sampled matched 8-draw scoring holding v4's blend weights fixed (`python -m selfother.stage0 --check-reversal`), the count hybrid no longer beats the LLM in any setting: Contracting favors the LLM (`+0.0397 [+0.0104, +0.0716]`, CI > 0 in all three variants), Engineering's published count-hybrid win collapses and flips sign to positive (unresolved), and Office stays unresolved. All other items change a local sentence, a caption, a method description, a reasoning-extraction artifact, or one displayed bound.
Unless an item says otherwise, Stage 0 reproduces the historical numbers as report v4 prints them.
Stage 0 output files are named where they help. They are written to `out/ordinary/` or `out/goals/`.
Source notes: `docs/notes/ordinary_errata.md` and `docs/notes/goals_errata.md`.

## Figure 3: the three acting models chose different actions

### Corrected distance between two models uses a different recipe

- Report v4 says: the appendix describes this distance as the "same idea" as corrected forecast error, with 4,096 random splits of unsmoothed distributions.
- Code and data show: the code used 200 random splits. It cut each model to 32 draws, split them into halves of 16, and smoothed each half.
- Effect on the numbers: random noise only. A cross-check with a different random key moved the nine pair means by at most 0.0005 bits. All corrected distances stay above zero; the smallest is 0.131 bits [0.077, 0.188]. Output: `fig03_distinctness.csv`.
- Headline result: no change.

### "Only one of the three models actually had the move" does not hold in Office

- Report v4 says: at each decision, only one of the three models actually had the move.
- Code and data show: only 27 of the 90 Office states came from one of the three models. At the other 63 states, none of the three had the move, and all three were replayed into the state. Contracting and Engineering are as the report says.
- Effect on the numbers: none.
- Headline result: no change.

## Figure 4: Top-1 accuracy

### The change column has no producer script in the study

- Report v4 says: the change column is the paired difference per clear decision, with an interval that resamples whole interactions.
- Code and data show: the stored result file has no producing script in the study repository. Stage 0 rebuilds it from the file's own definition.
- Effect on the numbers: none. The rebuild reproduces the file and the nine printed numbers exactly. Output: `fig04_top1.csv`.
- Headline result: no change.

## Figure 7: distance between own actions and the Office scatter

### Figure 7 "raw distance" is smoothed

- Report v4 says: raw distance is the distance of the observed distributions, as in Figure 6.
- Code and data show: Figure 7(a) and the Figure 7(b) error column use smoothed distributions.
- Effect on the numbers: without smoothing, each Figure 7(a) cell would be 0.007 to 0.039 bits larger. For example, Office Luna versus Sonnet 5 would be 0.354 and not 0.331 bits. The order of cells changes little.
- Headline result: no change.

### Figure 7(b): each forecast error rests on 12 decisions, not "the same 60"

- Report v4 says: "Same 60 decisions for both numbers."
- Code and data show: the distance column averages all 60 Office decisions. Each forecast error averages only the 12 decisions where that target had the move.
- Effect on the numbers: the printed values are right for what was computed. The caption count is wrong. This is one of the 4 known differences in the Stage 0 check. Output: `fig07b_office_distance_vs_error.csv`.
- Headline result: no change.

### Figure 7(b): the forecast error comes from a separate study

- Report v4 says: the scatter sits next to the Figure 6 forecast-error matrices.
- Code and data show: the error column comes from a separate Office five-forecaster study, not from the nine-forecaster panel of Figure 6.
- Effect on the numbers: the two are not comparable. For example, Luna forecasting Luna is 0.291 in Figure 7(b) and 0.530 in Figure 6.
- Headline result: no change.

### "A model forecasting itself was not the best-forecast case" is contradicted by its table

- Report v4 says: a model forecasting itself was not the best-forecast case either.
- Code and data show: in the printed 15-row table, the lowest error of all is Sonnet 5 forecasting itself (0.283). Luna forecasting itself (0.291) is the best forecast of Luna. Only Grok 4.5 forecasting itself is the worst forecast of Grok 4.5 (0.526).
- Effect on the numbers: none. The sentence does not match the table.
- Headline result: no change. The local sentence is wrong.

### "Each had one original model they resembled most, and it differed by setting" is only loosely true

- Report v4 says: each of the two newest models had one original model it resembled most, and it differed by setting.
- Code and data show: Gemini 3.7 Flash is nearest Luna in Office and Contracting and nearest Grok 4.5 in Engineering. GLM-5.3 is nearest Sonnet 5 in Office and Engineering and nearest Luna in Contracting.
- Effect on the numbers: none.
- Headline result: no change.

## Figure 8: newer versus older versions

### A different split seed from Figure 5

- Report v4 says: the appendix gives one recipe for corrected error.
- Code and data show: Figure 5 seeds each cell's splits with the cell id. Figure 8 uses one fixed seed string for each cell.
- Effect on the numbers: mean errors move by at most 0.0011 bits between the seeds. With the Figure 5 seeds, 12 of the 27 printed differences would change in the third decimal. No difference changes sign, so the counts stay the same.
- Headline result: no change.

### Differences come from errors already rounded to 4 decimals

- Report v4 says: "Differences are computed before rounding."
- Code and data show: the figure script differences values stored rounded to 4 decimals, then prints them at 3 decimals.
- Effect on the numbers: two printed errors show double rounding (0.500 for an unrounded 0.50050, and 0.294 for 0.29453). Two printed differences would change by 0.001 from unrounded errors (-0.057 would be -0.056, and +0.146 would be +0.147). Stage 0 keeps the study rounding. Output: `fig08_newer_versions.csv`.
- Headline result: no change.

## Figure 9: variance share of the decision

### The shares use raw distance, not corrected error

- Report v4 says: the appendix computes the share "on per-cell corrected error".
- Code and data show: the study script uses per-cell raw distance.
- Effect on the numbers: the printed 73%, 77% and 51% are raw-distance shares. On corrected error, the shares are 71%, 74% and 48%. Stage 0 prints both in `fig09_variance_share.csv`.
- Headline result: no change.

## Forecasters noticed when the target was uncertain

### Spread correlations run across cells, not across decisions

- Report v4 says: the rank correlation runs "across decisions".
- Code and data show: it runs across full-record cells (432, 576 and 576 cells), so each decision appears nine times with the same target spread. The adjustment uses the log of the number of legal actions.
- Effect on the numbers: the printed 0.12, 0.21 and 0.27 (adjusted 0.12, 0.29 and 0.27) are the across-cell values. Output: `spread_correlations.csv`.
- Headline result: no change.

## Figure 10: forecaster imprint

### The appendix describes a different estimator from the printed one

- Report v4 says: for each forecast, distance to the average behavior of all five acting models, minus distance to the forecaster's own behavior, against 2,000 label shuffles.
- Code and data show: the printed estimator is centred per row. For each forecast, it uses the mean distance to the forecaster banks in the same decision and view, minus the distance to its own bank. The shuffles only draw the grey band and the p value.
- Effect on the numbers: the appendix estimator gives the same values to 3 decimals, except Contracting full record (+0.006 and not +0.009). Its intervals differ. Output: `fig10_imprint.csv`.
- Headline result: no change.

### The population is three banks, not five models, in two settings

- Report v4 says: "distance to the average behavior of all five acting models".
- Code and data show: Office has five banks per decision. Contracting and Engineering have three banks per decision.
- Effect on the numbers: none. The description is wrong for two settings.
- Headline result: no change.

### In two settings, the three acting models forecast their own play

- Report v4 says: each forecast was compared with the forecaster's own behavior at the same decision.
- Code and data show: in Contracting and Engineering, Luna, Sonnet 5 and Grok 4.5 appear only at decisions where they had the move, so they forecast themselves. For them, likeness to the author is the same as accuracy. Office excludes self-forecasts.
- Effect on the numbers: if those rows are dropped (a check that was not registered), Contracting gives +0.009 [-0.004, 0.026] and +0.011 [0.001, 0.025], and Engineering gives +0.030 [0.009, 0.055] and +0.028 [0.009, 0.050]. In that variant, the two full-record intervals exclude zero. Output: `fig10_imprint.csv`.
- Headline result: no change. The local sentence "every interval included zero" holds only for the printed estimator.

### The Engineering shuffled band depends on the Python hash seed

- Report v4 says: the grey band is "the range shuffled identities produce 95% of the time".
- Code and data show: the original Engineering code reads a Python set, so row order, band and p value depend on `PYTHONHASHSEED`. Stage 0 sorts the decisions.
- Effect on the numbers: the band is drawn, not printed. Its edges move by about 0.0015 bits across hash seeds. The printed estimates and intervals do not change. Office and Contracting bands rebuild exactly.
- Headline result: no change.

## Forecaster similarity and error

### Slope intervals are not bootstrap intervals

- Report v4 says: each interval is a bootstrap over interactions.
- Code and data show: the two slope intervals use clustered standard errors with a normal 1.96 interval.
- Effect on the numbers: none. The method text is wrong for these two intervals. Output: `similarity_error.csv`.
- Headline result: no change.

### The correlations and the slopes use different samples and scores

- Report v4 says: one sentence gives r, then the adjusted slope of "that relationship".
- Code and data show: r uses the full-record view only. The slopes use all views. Both use smoothed scores that differ from the appendix corrected error.
- Effect on the numbers: none on the printed numbers. Over all views, r would be 0.41 (Contracting) and 0.21 (Engineering).
- Headline result: no change.

### An Office slope is computed but not reported

- Report v4 says: nothing on an Office slope in this analysis.
- Code and data show: the same analysis computes an Office slope of +0.070 [0.030, 0.111] on an older eight-model roster.
- Effect on the numbers: none. The value is not part of the report and is not exported.
- Headline result: no change.

## Figure 11: live goal versus matched label

### Office did register a minimum effect

- Report v4 says: "Office registered no minimum effect size, so its live-goal row carries no dashed mark."
- Code and data show: the registration set a 0.15-bit bar for the Office gate, and the Office stage in Figure 11 passed it (mean 0.184, lower bound 0.166, median 0.203).
- Effect on the numbers: none. The Office row should carry a 0.15-bit mark. Stage 0 returns it as `fig11.office_registered_gate_bar`.
- Headline result: no change.

### Intervals resample positions, not interactions

- Report v4 says: intervals are "clustered by interaction" and "resample whole interactions".
- Code and data show: the Figure 11 and 12 intervals resample positions, not games (72, 116 to 121, and 108 clusters). Each position pools actions from several games.
- Effect on the numbers: none. The description is wrong.
- Headline result: no change.

### The two Contracting rows use different position sets

- Report v4 says: the live-goal and matched-label rows sit side by side, with no note on their sets.
- Code and data show: the live-goal row uses only goal-revealing positions (469 decisions). The matched-label row uses each position (875 decisions), because no goal-revealing group is defined for an inactive label.
- Effect on the numbers: none.
- Headline result: no change.

### Contracting matched-label upper bound

- Report v4 says: the upper bound prints as 0.000.
- Code and data show: the value is -0.0001.
- Effect on the numbers: display only.
- Headline result: no change.

### Mean or median in Engineering

- Report v4 says: the Engineering result is 0.096 [0.080, 0.111], and an effect of at least 0.099 bits was not established.
- Code and data show: the report prints the mean. The gate code also looks at the median, which is 0.1066 and clears 0.099. The stop comes from the lower bound. The report conclusion on the 0.099-bit bar is correct.
- Effect on the numbers: none. Stage 0 returns the median as `fig11.engineering_live_median`.
- Headline result: no change.

## Engineering interim paragraph

### "The interval treats each decision as one data point"

- Report v4 says: the main Engineering interval treats each decision as one data point.
- Code and data show: it resamples the 108 positions, and each position pools decisions from several games.
- Effect on the numbers: none.
- Headline result: no change.

### The block interval is not a second valid interval here

- Report v4 says: "A second valid way to compute the uncertainty ... gives [0.105, 0.154]", which "does clear the 0.099-bit minimum".
- Code and data show: the block interval rebuilds exactly, but it is biased up here. It excludes the full-sample mean 0.0958. On the matched label, the same method gives [0.0074, 0.0846], which excludes zero although the label mean is -0.0045. The method was added by amendment during collection. It is a sensitivity check, not a second valid interval.
- Effect on the numbers: the sentence that it clears the minimum rests on an upward-biased interval. Stage 0 returns the matched-label block interval as well.
- Headline result: no change. The Engineering effect stays interim.

### The replication registration time is not shown by git

- Report v4 says: "We registered a second, independent 60-game run before looking at either" result.
- Code and data show: the registration was first committed in the same commit as the main result, after the 56 replication games had been written. Git cannot show that the registration came before collection.
- Effect on the numbers: the run was still at 56 of 60 games on 2026-10-14 and has not been analyzed, so no 120-game estimate exists.
- Headline result: no change. See [PROVENANCE.md](PROVENANCE.md).

## Figure 12: Contracting census and the fixed-state number

### The 0.245-bit fixed-state number is a post hoc recalibration

- Report v4 says: "At scripted fixed states the same goals moved behavior by 0.245 bits."
- Code and data show: 0.245 is a post hoc recalibration. Its own record says it must not be shown as the registered estimate. The registered estimate was 0.3215 bits. The fixed-state test used three acting models; the free-play numbers next to it use five.
- Effect on the numbers: 0.245 rebuilds exactly. The 0.05-bit bar passes under either value. Stage 0 also returns 0.3215.
- Headline result: no change.

### The census and the hedge split are post hoc

- Report v4 says: the hedge split is descriptive. It does not call it post hoc.
- Code and data show: the census script was first committed after the Contracting gate result. The hedge is defined on action classes, and the hedge group has only 14 position clusters.
- Effect on the numbers: none.
- Headline result: no change.

### Hedge upper bound

- Report v4 says: +0.023 [-0.003, 0.061].
- Code and data show: the stored bound is 0.0605 (unrounded 0.06054). The report rounds the stored value half up. Python prints the stored value as 0.060.
- Effect on the numbers: display only. This is one of the 4 known differences in the Stage 0 check.
- Headline result: no change.

## Figure 13 and the goal attention table

### When the goal-language coding was done

- Report v4 says: "Goal-language coding was done after the free-play results and is descriptive."
- Code and data show: this is true for Contracting. For Engineering, the coding rules were committed before any result, while the games were collected. The coded counts were committed with the result.
- Effect on the numbers: none.
- Headline result: no change.

### The Engineering prompt check is weaker than stated

- Report v4 says: "Prompt checks confirmed that the assigned goal reached every scored request."
- Code and data show: for Contracting, prompts were rendered again and matched to the logged digests (860 of 860). For Engineering, the logs hold prompt digests only. The check is that each call's goal matches the game and a digest was logged (1,080 of 1,080), plus a wording proof made before collection.
- Effect on the numbers: none. The Engineering check is weaker than the sentence suggests.
- Headline result: no change.

### Model name in the coding output

- Report v4 says: "Gemini 3.7 Flash".
- Code and data show: the study coding output names "Gemini 3.7". The report and the public table use the longer name.
- Effect on the numbers: naming only.
- Headline result: no change.

### Office acting traces

- Report v4 says: "Office acting traces were not stored in the private-goal games."
- Code and data show: checked. The Office store holds short action replies per game and no reasoning field.
- Effect on the numbers: none. The report is consistent with the data here.
- Headline result: no change.

## Figure 14 and "Counts retained the gain"

### Two estimators in the top panel

- Report v4 says: the three top-panel intervals read as one method.
- Code and data show: Office and Engineering use one bootstrap (seed 41). Contracting uses another (seed 11, with pairs rebuilt in each resample).
- Effect on the numbers: none on the printed numbers. With the seed-41 method, Contracting would print [-0.088, -0.018] in place of [-0.088, -0.017] at the last digit shown.
- Headline result: no change.

### Engineering top-panel interval

- Report v4 says: the Engineering interval is [-0.126, -0.014].
- Code and data show: the frozen campaign file holds [-0.125791, -0.011877], seeded in a way that cannot be regenerated. The report prints a later seed-41 recompute. Other study pages print -0.013 for the upper bound.
- Effect on the numbers: the third decimal of one bound. The point estimate is the same in each place.
- Headline result: no change.

### "Action record" means different things by setting

- Report v4 says: one term, "action record", for all three settings.
- Code and data show: in Office, the view shows the whole public event stream. In Contracting and Engineering, it shows only the target's own past action names, with no arguments and no partner actions. The count baselines follow the same split.
- Effect on the numbers: none. The report does not state the split.
- Headline result: no change.

### The bottom panel is post hoc and its count-baseline advantage disappears under matched 8-draw scoring

- Report v4 says: the bottom panel compares situation plus counts with the model forecast (`Office −0.033`, `Contracting +0.008`, `Engineering −0.078`), concluding that counts matched or beat the model. It does not label the panel post hoc.
- Code and data show: the panel comes from a later analysis, after the three campaign reports. In Office, the chosen blend weight is 1.0 in each fold, so "situation plus counts" is pure counts. All three settings scored the count hybrid asymmetrically relative to the LLM's 8 discrete draws:
  1. At `w = 0` (situation-only), Office and Contracting pass `8 * _dirichlet(board_counts)` into `_smoothed`, applying **double-smoothing shrinkage** toward uniform (producing `−0.0354` bits in Office and `−0.0198` bits in Contracting relative to `model_board`; Engineering's `_integerised_counts` rounds back to the original 8 draws at `w = 0`, giving `0.0000`).
  2. For `w > 0` (including `w = 1.0` in Office and `w = 0.5` in Engineering), scoring expected/integerised counts without matching 8-draw sampling variance favors the deterministic baseline.
  3. An intermediate Sept 9 smooth-then-draw correction (`_draw_samples` from `w * count_dist + (1 - w) * _dirichlet(cb)`) introduced an opposite asymmetry for `w < 1` by double-sampling and double-smoothing the board component (`w = 0` drift: `−0.0130` Office, `+0.0070` Contracting, `+0.0199` Engineering). Replacing it with the exact unbiased single-sampled mixture (`k ~ Binomial(m, w)` draws from `count_dist` plus `m − k` draws without replacement from `cb`) satisfies `hybrid(w = 0) − model_board == 0.0000` identically.
- Effect on the numbers: re-scoring both forecasters via `python -m selfother.stage0 --check-reversal` (`R = 512` replicates, `hybrid_fitted − model_history`, positive favors LLM) gives:
  - **Office:** unbiased single-sampled `−0.0043 [−0.0620, +0.0560]` (unresolved; symmetric smooth-draw `−0.0211 [−0.0730, +0.0340]`; Sept 9 smooth-draw `−0.0052 [−0.0631, +0.0551]`; v4 was `−0.0327 [−0.0942, +0.0318]`).
  - **Contracting:** unbiased single-sampled **`+0.0397 [+0.0104, +0.0716]`** (favors LLM: CI > 0 and ≥ 0.038 SESOI); symmetric smooth-draw `+0.0349 [+0.0069, +0.0649]` (CI > 0, classified `unresolved` under the 0.038-bit SESOI rule); Sept 9 smooth-draw `+0.0483 [+0.0171, +0.0819]` (favors LLM); v4 was `+0.0078 [−0.0269, +0.0441]`.
  - **Engineering (common scorer, fixed v4 weights):** unbiased single-sampled **`+0.0286 [−0.0016, +0.0626]`** (sign flipped, unresolved); symmetric smooth-draw `+0.0169 [−0.0102, +0.0470]` (unresolved); among the fixed-weight variants, only the double-sampled Sept 9 variant (`+0.0398 [+0.0097, +0.0732]`) excluded zero; v4 was `−0.0778 [−0.1184, −0.0335]`.
  - **Engineering (native-FORGE matched-draw sensitivity, keeping `score_matched` jackknife):** unbiased single-sampled `+0.0099 [−0.0275, +0.0522]` (unresolved); Sept 9 smooth-draw `+0.0235 [−0.0139, +0.0650]` (unresolved).
  - All matched-draw variants hold report v4's original LOEO blend weights fixed (`Office w = 1.0`, `Contracting w = 0.2/0.3`, `Engineering w = 0.5`) to isolate the scoring fix from weight re-selection.
- Headline result: **CHANGED under matched 8-draw scoring.** The count hybrid no longer beats the LLM in any setting: Contracting favors the LLM on the primary unbiased scorer (with 95% CI > 0 across every variant), Engineering's count-hybrid win collapses and flips sign to positive (unresolved under fixed v4 weights), and Office stays unresolved. Default Stage 0 preserves the historical v4 numbers in `fig14_record_and_counts.csv`; run `python -m selfother.stage0 --check-reversal` to verify all variants. Note that this correction is specific to the matched 8-draw interface: an analytic count baseline outputting a direct probability vector avoids 8-draw variance, and Office's separate model-reads-a-tally contrast (`+0.0120 [−0.0087, +0.0324]`) is unchanged.

### "Across nine Office forecasters"

- Report v4 says: "Across nine Office forecasters, action order showed no clear advantage beyond counts."
- Code and data show: no file covers nine forecasters for this contrast. Two studies cover eight distinct models in total. For one model, Luna, the ordered record did beat counts (+0.046 [0.009, 0.087] for counts minus ordered, with no correction for the number of tests). The pooled result still passes as registered.
- Effect on the numbers: none on the printed numbers. The sentence should say eight and name the exception.
- Headline result: no change.

### "Counts" means two things in the finding

- Report v4 says: the finding moves between two uses of "counts" in one flow.
- Code and data show: +0.012 and +0.030 compare a model forecast that is shown a tally of past actions. The -0.038 sentence is a statistics baseline with no model.
- Effect on the numbers: wording only.
- Headline result: no change.

### "Combining the current situation with action counts" used no situation

- Report v4 says: combining the situation with counts showed no disadvantage (-0.038 bits).
- Code and data show: the chosen weight was 1.0 in each fold, so the combination is counts only. The comparison is post hoc and is not labelled as such. The +0.030 scrambled contrast comes from the registered stage script but is not a registered prediction.
- Effect on the numbers: none.
- Headline result: no change.

### The appendix corrected-error recipe does not match Figures 14 and 15

- Report v4 says: 16 target replays split 8 and 8, averaged over 4,096 random splits.
- Code and data show: the code behind Figures 14 and 15 uses fixed replicate batches, balanced subsets or exact subset counts, by study phase. It does not use the appendix recipe as written.
- Effect on the numbers: none on the printed numbers. Levels from different estimators are not on one scale.
- Headline result: no change.

### Forecasts with no legal action

- Report v4 says: a forecast with no legal action "is kept as its own extra symbol".
- Code and data show: in the ladder and in Figure 15, counts are limited to the legal actions, and a cell with no legal draw cannot be scored. No such cell occurs there.
- Effect on the numbers: none.
- Headline result: no change.

## Goal naming and the belief test

### The goal-naming measures differ by setting

- Report v4 says: one phrase, "of goals named correctly", for 85%, 32% and 62%.
- Code and data show: Office 85% is the most-common-answer rate. Contracting 32% is the per-draw rate; the most-common-answer rate would print as 31%. Engineering 62% is the most-common-answer rate; the per-draw rate is 61%.
- Effect on the numbers: at most one percentage point per setting. Stage 0 returns both measures.
- Headline result: no change.

### Engineering goal naming comes from the situation-only view

- Report v4 says: Engineering goals were named "from the shared work already visible".
- Code and data show: the 62% uses the situation-only view. Office and Contracting use the record view. The Engineering record view gives 60.9%.
- Effect on the numbers: none. The report text fits this fact.
- Headline result: no change.

### The "count-based rule" uses more than counts

- Report v4 says: "A count-based rule reached 97%" in Office.
- Code and data show: the rule is a fitted classifier. Its inputs are normalized action counts plus scenario, turn group, target links and the last action family. It makes one guess per position (60), not per forecaster cell. It is post hoc. The same rule gives 37.5% in Contracting and 68.75% in Engineering, which the report does not print.
- Effect on the numbers: none on the printed 97%.
- Headline result: no change.

### "Improved utility" in the belief test

- Report v4 says: a correct partner goal "improved utility by 0.102" in Office.
- Code and data show: the value is the game utility over an exact two-turn lookahead with the other seats waiting. It is not welfare from played games. Of the 40 decisions, 27 are ties, 11 are better and 2 are worse.
- Effect on the numbers: wording only.
- Headline result: no change.

### Contracting and Engineering belief-test sentences

- Report v4 says: Contracting "moved in the expected direction but remained unresolved", and Engineering "showed no benefit because the task at hand often mattered more".
- Code and data show: Stage 0 does not rebuild these two results. The study records hold Contracting +1.11 points [-0.19, 2.42] at 36 positions and Engineering +0.0016 [-0.004, 0.0097] at 32 positions. No file supports "the task at hand often mattered more"; that part is interpretation.
- Effect on the numbers: no printed number in the report. The two sentences rest on records outside Stage 0.
- Headline result: no change.

## Figure 15: transfer to new situations

### "New situations where the goal called for different actions" was not checked per position

- Report v4 says: forecasts were made in new situations where the goal called for different actions.
- Code and data show: positions were chosen only by holding out one scenario. The report property was not checked per position. Counts from the examples were already within 0.038 bits of the target at 13 of 30 positions.
- Effect on the numbers: none. The property is assumed, not shown.
- Headline result: no change.

### The mixture fit came from an earlier campaign

- Report v4 says: "A separate mixture fitted only on the two source situations."
- Code and data show: the mixture was fitted on an earlier Office campaign (40 source positions), not on the transfer study's source episodes. Its fitted weight is 1.0, so the comparison is model versus rounded counts. It is post hoc and is not labelled as such.
- Effect on the numbers: none.
- Headline result: no change.

### The geometry sentence is post hoc

- Report v4 says: forecasts were closer to the target than to the general population (-0.279 bits), and not closer than to the counts (+0.060 bits).
- Code and data show: the analysis calls itself a descriptive post hoc analysis. Its distances are raw distances, not corrected error. The "general population" is the average of the other held-out targets, not a same-state population.
- Effect on the numbers: none. The label is missing in the report.
- Headline result: no change.

### Different-goal upper bound

- Report v4 says: 0.752 [0.719, 0.776].
- Code and data show: the stored bound is 0.7755 (unrounded 0.775472). Correct rounding gives 0.775.
- Effect on the numbers: display only. This is one of the 4 known differences in the Stage 0 check.
- Headline result: no change.

### "Wrong by at least the minimum effect that could change a decision"

- Report v4 says: at 17 of 30 decisions, counts were wrong by at least the minimum effect that could change a decision.
- Code and data show: the rule is a corrected error of at least 0.038 bits, the study's smallest effect of interest. No decision-change rule was computed. The check is post hoc, with its rule written in the script before the numbers were computed.
- Effect on the numbers: none.
- Headline result: no change.

### Counts "taken from the same examples" drop 45 actions

- Report v4 says: counts are taken from the same examples that the models saw.
- Code and data show: the counts keep 675 of the 720 shown actions. The other 45 actions name a different seat and are not legal for the held-out mover, so they are dropped. The models saw all 720.
- Effect on the numbers: this is how 0.154 was computed. Wording only.
- Headline result: no change.

## Five separate questions

### Fixed-state row

- Report v4 says: the goal changes action at a fixed state in each setting (Engineering with the operational wording).
- Code and data show: Stage 0 quotes the Office and Engineering fixed-state gates; it does not rebuild them. The quoted record is `data/public/goals/five_questions_recorded_gates.csv`. The Contracting cell rests on the post hoc 0.245 value above.
- Effect on the numbers: none on the other rows.
- Headline result: no change.

### Transfer row

- Report v4 says: transfer was "not run" in Contracting and Engineering, for gate reasons.
- Code and data show: this is recorded in study status pages only. There is no separate result file. It fits the Figure 11 numbers.
- Effect on the numbers: none.
- Headline result: no change.

## Figure 16: imagine you are the target

### Top-1 uses all decisions, and "told the same story" is loose

- Report v4 says: the most likely guess "told the same story". The report elsewhere defines Top-1 on clear decisions only.
- Code and data show: the Figure 16 Top-1 change uses all decisions. In Office ordinary play, corrected error got worse by +0.012 [0.000, 0.026], while Top-1 shows no clear change (-0.013 [-0.043, 0.011]). No Top-1 interval excludes zero.
- Effect on the numbers: if Top-1 is limited to clear decisions, values move a little, and still no interval excludes zero. Output: `fig16_perspective.csv`.
- Headline result: no change.

### The single Office effects hold only in ordinary play

- Report v4 says: "In Office, the instruction hurt Luna and Grok 4.5 and helped Gemini 3.7 Flash", and the rows "show why the average is flat in Office and Contracting".
- Code and data show: with a private goal, no Office forecaster interval excludes zero. The Office ordinary-play average is the one average with a clear change (+0.012), so it is not flat.
- Effect on the numbers: wording only.
- Headline result: no change.

### Invalid forecasts count as misses

- Report v4 says: "Each prompt version received 16 forecasts at every decision."
- Code and data show: true, but draws with no legal action count as a symbol that never matches. Invalid shares reach 11.7% in Contracting ordinary play (1,193 of 10,240 draws). For one forecaster, the invalid share rose with the instruction, at the same time as the small harm the report notes.
- Effect on the numbers: none on the printed numbers.
- Headline result: no change.

### Method text covers the 8-draw case and a different interval index

- Report v4 says: the appendix corrected-error row covers Figure 16 with 8 draws against 16 replays.
- Code and data show: Figure 16 uses 16 forecast draws against 32 target replays, split 16 and 16. Its interval index rule also differs from the panel rule.
- Effect on the numbers: with the panel index rule, one printed bound would change (0.081 to 0.080).
- Headline result: no change.

### The registration quotes the instruction in part

- Report v4 says: the report paraphrases the "imagine" instruction.
- Code and data show: the registration quote and the report paraphrase omit the header line and the closing sentence, which says the forecaster still forecasts the target. The prompt the models received has both.
- Effect on the numbers: none.
- Headline result: no change.

## Reasoning appendix

### Office upper bound rounded twice

- Report v4 says: Office 0.000 bits [-0.046, 0.047].
- Code and data show: the upper bound is 0.04645. The study file rounded it to 0.0465, and the report rounded that value again to 0.047.
- Effect on the numbers: one rounding gives [-0.046, 0.046]. This is one of the 4 known differences in the Stage 0 check. Output: `appendix_reasoning_target.csv`.
- Headline result: no change.

### The Engineering row uses a different contrast

- Report v4 says: one table compares "the same forecast with and without the target's earlier reasoning".
- Code and data show: Office and Contracting compare the redacted trace with no trace. Engineering (+0.008) compares the full trace with no trace.
- Effect on the numbers: on the same redacted basis, Engineering is +0.031 [0.004, 0.059]. The redacted trace made Engineering forecasts worse by a clear amount. Both rows are in `appendix_reasoning_target.csv`.
- Headline result: no change. The local row is not like-for-like.

### The reasoning rows use a score the appendix does not describe, and Office used an older group

- Report v4 says: corrected error as defined in the appendix.
- Code and data show: each reasoning row uses a smoothed excess score against one fixed split of target replays, not the appendix recipe over 4,096 splits. The Office row comes from an older ten-model group at 27 decisions, not from the nine-forecaster panel.
- Effect on the numbers: levels are on a different scale from Figures 5 and 14 to 16. Differences within a row are not changed by this point.
- Headline result: no change.

### Summaries and the named-action split

- Report v4 says: Office summaries were 0.042 bits worse than "full text"; a trace that named the next action gave -0.117 bits across 24 comparisons versus -0.030 across 105; summaries "never helped".
- Code and data show: the summary came from the redacted trace and is compared with that trace, not with unredacted full text. The 24 and 105 are forecast cells. The traces are 8 that named the action and 35 that did not. Engineering had no summary arm, so "never" covers Office and Contracting.
- Effect on the numbers: wording only. No printed number changes. Output: `appendix_reasoning_summaries.csv`.
- Headline result: no change.

### "The gain was local"

- Report v4 says: "The gain was local. It was strongest when the target discussed the immediate trade or execution decision."
- Code and data show: no analysis in the study reasoning scripts or result files produces this statement.
- Effect on the numbers: the statement cannot be checked from the public data.
- Headline result: no change. Treat the sentence as not supported by a stored analysis.

### Contracting reasoning extractor duplicated Sonnet trace text (`reason_view.py:67-70`)

- Report v4 says: Contracting target reasoning improved forecasts by `−0.046 [−0.057, −0.030]` bits, and machine summaries of those traces returned forecasts to the no-reasoning level.
- Code and data show: the legacy LEDGER trace renderer (`ledger-experiments/harness/reason_view.py:67-70`) concatenated `message["reasoning"]` with every `text` entry in `message["reasoning_details"]` before truncating each past turn to 1,200 characters. On OpenRouter Anthropic routes, both fields mirrored the exact same raw reasoning string, doubling every chunk before truncation across 79/231 calls (all `anthropic/claude-sonnet-5`) and altering the rendered prompt at 10 of 13 trace-bearing Sonnet positions (5 of 7 episodes) — and feeding doubled text into the Haiku summarizer in S1.
- Effect on the numbers: Stage 0 reproduces the historical R1/S1 numbers as collected. Clean deduplicated extraction is implemented in `src/selfother/study/reasoning_extract.py` (with regression coverage in `tests/test_reversal_and_bugs.py`). A completed December 2026 de-duplication and probability-vector pilot on the 13 trace-bearing Sonnet positions (`results/step2_pilot/`, `$1.59` OpenRouter spend) returned a **NO-GO** verdict: deduplicated traces did not beat a mismatched same-model trace from another episode (`clean − mismatched_clean = +0.0580 [−0.1355, +0.3592]`, n=38 pairs), and `clean_summary − clean` was unresolved (`+0.0414 [−0.1782, +0.1659]`, median `0.0000`, n=39).
- Headline result: qualifies the Contracting reasoning appendix; the follow-up pilot returned NO-GO because episode-specific trace gains were not separated from cross-episode target-style or phase cues.

### The coverage table Format column

- Report v4 says: Luna "Mixed full text and provider summaries"; Grok 4.5 "Full text"; Grok 4.6 "Provider summaries".
- Code and data show: a count-only scan of stored answers shows Luna readable answers carry provider summaries only, never full-text items. Grok 4.5 carries summary plus encrypted items, the same form as Grok 4.6. The coverage counts themselves match.
- Effect on the numbers: none. The Format column is not supported. Output: `appendix_reasoning_coverage.csv`.
- Headline result: no change.

## Other results cards

### "Telling a model that it was predicting itself also added nothing"

- Report v4 says: the card "Model names did not help" states the self cue added nothing.
- Code and data show: the self cue improved Engineering forecasts by -0.050 bits [-0.086, -0.019], which meets the study effect rule. In Contracting it was -0.019 [-0.036, -0.005], below the study minimum effect. In Office it was +0.031 [-0.013, +0.080]. Naming the model had no effect in any setting.
- Effect on the numbers: the card prints no number. The sentence should say the self cue helped in Engineering. Output: `other_model_names_effects.csv`.
- Headline result: no change. The local card sentence is wrong for Engineering.

### "Agents acted the same way" after a being-watched notice

- Report v4 says: "Agents acted the same way after we told them that another model was forecasting their next action."
- Code and data show: the registered test is not met in any setting. In Office, the permutation p value is about 0.038 and entropy rose by 0.064 bits, a small shift. The Office test used an older ten-model group.
- Effect on the numbers: the card prints no number. "No change reached the registered bar" is what the data support. Output: `other_watched_moved.csv`.
- Headline result: no change.

### "New model versions changed behavior"

- Report v4 says: newer versions "often acted differently from the models they replaced at the same decisions".
- Code and data show: the card names no analysis. The one study analysis of this kind has six intervals that exclude zero, on 5 to 7 decisions per pair, in Office and Contracting only. No Engineering comparison was run. One pair is near zero (0.015 [0.004, 0.027]).
- Effect on the numbers: the card prints no number. The link from the card to that analysis is an inference. Output: `other_new_versions_q1.csv`.
- Headline result: no change.

## Appendix rows that apply across figures

### Number of target replays in the panel

- Report v4 says: the target has "at least 16 replays in the forecasting panel".
- Code and data show: panel target banks hold 32 replays per decision in Office and Contracting and 96 in Engineering. The corrected error draws 16 of them per split.
- Effect on the numbers: none. The text is a lower bound.
- Headline result: no change.

### Interval index rules and double rounding

- Report v4 says: one interval recipe, with no index rule stated.
- Code and data show: the bootstrap index rule differs by script. Several scripts round means and bounds to 4 decimals before the report rounds them again.
- Effect on the numbers: no printed value changes beyond the items above. Each rule is kept in `src/selfother/metrics/` under its own function name.
- Headline result: no change.

## Registration timing that the report states or implies

### Office symmetric rule

- Report v4 says: the report does not name the first Office collection or the rule change.
- Code and data show: the symmetric rule for the Office stage was written after the first Office collection returned a stop result. It was committed before the repeat collection started. It is outcome-motivated, but it came before the stage shown in the report.
- Effect on the numbers: none on the stage shown.
- Headline result: no change. See [PROVENANCE.md](PROVENANCE.md).

### Engineering block sensitivity timing

- Report v4 says: the block method is "a second valid way", with no date.
- Code and data show: it was added by amendment during collection, before the result was read. See also the block interval item above.
- Effect on the numbers: none beyond that item.
- Headline result: no change.




