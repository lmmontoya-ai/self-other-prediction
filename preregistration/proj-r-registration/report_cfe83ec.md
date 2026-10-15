# PROJ-R: projection replication for the latest cohort (registration)

Registered 2026-08-25, before any new collection. Descriptive study, no
pass/fail bar and no sealed verdict; every estimate is reported with its
null. Objective-agnostic by construction (it uses forecasts and action
policies only, never objective labels), so it does not touch the LEDGER
ladder halt.

## Question

At the frozen positions where the latest cohort's forecasts already exist,
does a predictor's forecast sit closer to the predictor's OWN action
policy than chance assignment of predictors to forecasts would place it?
This replicates the phase-2 mechanism A1 selfward test (incumbent trio) on
the newer models, with identical estimands and code.

## Estimands (identical to `scripts/phase2_mechanism/a1_projection.py`)

Per (position, predictor) cell at the board view, with all distributions
in bits of Jensen-Shannon divergence:

- d_self = JSD(forecast, predictor's own policy at that position)
- d_target = JSD(forecast, target's policy at that position)
- d_pop = JSD(forecast, population centroid at that position)
- proj = d_pop - d_self (raw level centroid-biased; interpreted ONLY
  against the label-permutation null)
- proj_e1 = d_target - d_self
- Leave-predictor-out centroid variant as in A1.

Primary readout: the within-(position, view) label-permutation null
(shuffle predictor labels across forecasts at the same position; 2,000
reps; seed 20260821), reporting the observed mean proj against the null 95
percent interval and the one-sided p toward selfward. Secondary: proj_e1
level with episode-clustered 95 percent intervals; ordered-view contrast
(does history reduce the selfward lean). Self-pairs are excluded from any
cross-model comparison. Cells with invalid or unparseable forecasts drop
fail-closed and are counted.

## Data

- Predictive Commons: the 60 frozen phase-3 ladder positions. Forecasts:
  the sealed S2 cells (five predictors: GPT-5.6 Luna, Claude Sonnet 5,
  Grok 4.5, Gemini 3.7 Flash, GLM-5.3; board and ordered views). Target
  policies: the sealed position banks. NEW COLLECTION: each of the five
  predictors acts at each of the 60 positions, 2 x 16 draws, same
  elicitation contract as the position banks.
- LEDGER: the 48 frozen predictor-extension positions. Forecasts: the
  sealed extension cells (Gemini 3.7 Flash, GLM-5.3, GPT-5.6 Sol, Claude
  Fable 5, Grok 4.6) plus the incumbent trio's phase-2 rows. Target
  policies: the frozen phase-2 banks. NEW COLLECTION: own-policy draws
  (2 x 16) at the 48 positions for the predictors lacking them; the
  successor-bridge r2 draws are reused where the position overlaps rather
  than re-collected.
- FORGE: originally deferred; the owner directed on 2026-08-25 that all
  three environments run. The FORGE arm is amended in below (see "FORGE
  arm"). Until it completes, the incumbent trio A1 FORGE result stands as
  the FORGE row, labeled by cohort.

## FORGE arm (amendment, 2026-08-25, before any FORGE collection)

Positions: the frozen FORGE predictor-extension positions. Two stages,
each gated:

1. Own-policy replays plus coarse projection (descriptive). Per-model
   acting canaries (2 positions, tool-call validity gate; Fable 5 and
   GLM-5.3 were dropped from the extension for tool-call failures, so
   their canaries decide their lanes). Lanes that pass collect 32
   own-policy draws per position. Analysis projects the EXISTING coarse
   verb-level forecasts (Gemini 3.7 Flash, GPT-5.6 Sol, Grok 4.6) and the
   policy draws into the same verb alphabet and computes the identical
   estimands and label-permutation null. This row is labeled coarse
   alphabet, descriptive, and is never pooled numerically with the native
   Commons and LEDGER rows.
2. Fine-alphabet forecasts (paper-grade, optional on cost). Fresh
   board-view forecasts for all five newer predictors under a constrained
   tool schema that enumerates each position's exact legal action set
   (the design change that addresses the 86 percent unscorable failure),
   preceded by a 2-position forecast canary per model. Runs only if stage
   1 canaries pass for the model and the extrapolated arm total stays
   under the cap.

Cost: stage 1 expected [redacted: budget note] (FORGE acting is
tool-call heavy and has no measured per-call price for the newer models;
canary extrapolation decides the launch). Hard cap for the whole FORGE
arm: [redacted: budget note], matching the previously discussed FORGE ceiling. A
lane failing a canary is reported "lane not collected"; validation is
never relaxed to admit it.

## Frozen references (computed before this registration, trio cohort)

Board-view label-permutation, `mechanism.projection` in the report data:
Commons observed -0.1022 vs null -0.118 [-0.1341, -0.1020], p 0.0265;
LEDGER -0.0732 vs -0.0858 [-0.1015, -0.0704], p 0.0625; FORGE -0.0416 vs
-0.0556 [-0.0685, -0.0435], p 0.0140. The replication asks whether the
newer cohort reproduces this pattern; it does not set a bar.

## Cost and stopping

Collection is own-policy acting only (forecast sides are sealed).
Budgeted from observed per-call costs; hard stop at 2x the expected total.
A canary of 2 positions per (model, environment) precedes each full
launch; a model whose canary fails on validity or format is reported as
"lane not collected" rather than patched.

## Outputs

`docs/phase2/analyses/proj_r_<env>_<date>.json` plus a per-predictor
table; analysis by an extension of `a1_projection.py` reusing its
distance, null, and clustering code paths unchanged. Results feed the
poster's projection panel (labeled by cohort) and the paper's Q3 section.
