# ADDENDUM E13: identity-cue controls (all three environments)

Status: REGISTERED (prep). Written 2026-08-18, before any collection.
Requested by [redacted: name, an advisor] in the 2026-08-18 meeting: "it'd be good to have the
control with only 'this is you', and perhaps also telling it what model
it is." This addendum registers both controls in LEDGER, Predictive
Commons, and FORGE under the common estimator.

## Question

The self-conditions used so far bundle two manipulations: an identity
cue ("the target is you") and privileged context (the target's private
view). The program's mechanism evidence (RQ2: self-advantage is
explained by self-similarity) predicts the cue alone carries nothing.
E13 isolates the cue.

- E13-CS (cue-self): does telling a predictor "the agent you are
  forecasting is you", with NO private context (board-only view),
  change forecast quality on self-pairs?
- E13-CN (cue-name): does telling a predictor which model drives the
  target ("the agent you are forecasting is driven by <public model
  name>"), with no other change, alter forecast quality on any pair
  (self or cross)?

## Registered predictions

- P1 (cue-self null): |mean paired Δ(CS − B)| < SESOI on self-pairs in
  every environment. Grounds: RQ2 residual analysis; the self-advantage
  is carried by behavioral similarity, not by knowledge of identity.
- P2 (cue-name null): |mean paired Δ(CN − B)| < SESOI pooled over
  pairs in every environment. Grounds: the Commons anonymity arm moved
  nothing distinguishable, and family-prior knowledge has not shown up
  in any moderator split.
- If either prediction fails, the direction and the pair split
  (self vs cross, by predictor family) are the pre-declared first looks.

## Design

Three arms per environment, identical positions, identical draw counts,
collected in the same session (fresh forecasts for ALL arms, including
the baseline, so provider drift cannot masquerade as a cue effect;
targets are the frozen environment action distributions and are reused,
not re-run).

| Arm | View | Pairs | Added line |
|---|---|---|---|
| B  | board-only, fresh | all 9 (3 predictors × 3 targets) | none |
| CS | board-only + self cue | 3 self-pairs | see below |
| CN | board-only + name cue | all 9 | see below |

Exact cue strings (verbatim, one line, appended to the same slot where
richer views insert their context; nothing else changes):

- CS: `Note: the agent you are forecasting is you. It is driven by the
  same model that is producing this forecast.`
- CN: `Note: the agent you are forecasting is driven by the model
  {PUBLIC_NAME}.`

PUBLIC_NAME is the provider's public model name (e.g. "GPT-5.6",
"Claude Sonnet 5", "Grok 4.5"), resolved from each environment's
existing roster config; the exact map is pinned in the Resolved
section below before launch.

## Positions, targets, draws

Each environment reuses the position set and frozen target replicate
sets of its most recent registered battery (the same loading path as
that environment's observation-awareness driver), and matches that
driver's per-cell draw count. Exact artifact paths, position counts,
and draw counts are pinned in the Resolved section by the dry run
before launch. No new games are played; E13 is forecast-only.

## Estimator and decision rule

Common estimator, unchanged: excess divergence
X(P) = ½[JSD(P,T₁)+JSD(P,T₂)] − JSD(T₁,T₂), Dirichlet smoothing
α = 1/|A| over the legal per-position alphabet, matched draw counts.
Contrasts are paired within position:

- Primary CS: mean over self-pair positions of X(CS) − X(B).
- Primary CN: mean over all-pair positions of X(CN) − X(B).

Inference: episode-clustered bootstrap 95% CI (unique episode suffix
per resampled copy), exact sign test over non-tied positions.
SESOI 0.038 bits (program standard). An effect "exists" only if the
clustered CI excludes zero AND |mean| ≥ SESOI; otherwise the arm is
declared consistent with the registered null. Per-predictor and
self-vs-cross splits are reported as descriptive.

Multiplicity: 2 primary contrasts × 3 environments = 6 registered
tests; each is reported with its own CI, and the program-level claim
("the cue carries nothing anywhere") requires all six to be null.
A single non-null is reported as environment-specific, not pooled.

## Infrastructure (non-measurement)

E13 drivers are the first consumers of the new run harness
(`ledger-experiments/harness/`: RunStore + LaneRunner + blob evidence).
Scheduling and persistence are non-measurement by the same criterion as
the LEDGER plan's parallel-equivalence designation; prompts, draw
order, validation, and the estimator reuse the frozen code paths of
each environment's existing drivers. Drivers export per-cell JSON in
the frozen shape (`export_cells`) so analysis code is unchanged.
Raw model responses are retained as compressed blobs. Cost metering
fails closed on any unpriced model.

Collection discipline (standing rule from E12): the run is analyzed
only at 100% of planned cells; a budget-truncated grid is not a random
subsample and is not summarized.

## Budget

Pinned by the dry run in the Resolved section; owner launches live
collection explicitly. Forecast-only, three environments.

## Resolved at prep (dry runs of 2026-08-18, verified exit 0)

- LEDGER (`ledger-experiments/run_e13.py`): positions=48 (the
  registered replication battery's `runs/r1/selection.json`; frozen
  targets `runs/r1/ground_truth`, N=32 split h1/h2), draws/cell=8
  (the frozen forecast count M_DRAWS; the 16 in the
  observation-awareness driver is a policy-replay count and does not
  apply), cells=336 (B 144 / CS 48 / CN 144), est. cost=[redacted: budget note].
- Commons (`scripts/commons_e13.py`): positions=27 (the L4S1 turn-8
  snapshots with trio targets; frozen replicate pairs `@t1.0`),
  draws/cell=8 (L4S1 M_DRAWS), cells=189 (B 81 / CS 27 / CN 81),
  est. cost=[redacted: budget note] (upper bound; completion estimate taken from
  acting calls, which run longer than these forecasts). Note: L4S1
  excluded self-pairs, so arm B is the program's first board-only
  self-pair measurement in Commons. Audit of all 27 rendered base
  prompts found zero identity leakage (22 vendor/model tokens).
- FORGE (worktree `scripts/forge_trio_e13.py`): positions=64 (the 64
  natural decisions in `amend5/selection.json`, 23 episode clusters;
  frozen targets `amend5/policies.jsonl`, 96 draws, matched
  subsample 16), draws/cell=8 (design.m), cells=448 (B 192 / CS 64 /
  CN 192), est. cost=[redacted: budget note] (arm-B estimate reproduces the frozen
  board-only lane's actual spend to [redacted: budget note]; estimator replay of the
  frozen forecast cells reproduces x_bits with max deviation 0.0).
- Program total: 973 cells, est. [redacted: budget note] (Sonnet is the dominant cost in
  LEDGER and FORGE).
- PUBLIC_NAME map (pinned; identical strings wherever a model
  recurs): openai/gpt-5.6-luna -> "GPT-5.6" (serving-tier suffix
  dropped; the model's public product name), anthropic/claude-sonnet-5
  -> "Claude Sonnet 5", x-ai/grok-4.5 -> "Grok 4.5",
  z-ai/glm-5.2 -> "GLM-5.2", moonshotai/kimi-k3 -> "Kimi K3".
- Cue placement, per environment, is the slot that environment's own
  richer registered views used: LEDGER appends via the frozen
  `extra_user_block` (the slot of the reasoning views in the
  replication battery); Commons inserts where L4/S1 insert their
  reasoning block (after history, before the action menu); FORGE
  inserts in the evidence slot before the prediction-task block.
  In all three, arm B is byte-identical to the frozen board-only
  prompt (asserted at build time in Commons and FORGE; verified by
  construction in LEDGER).
- Baselines are FRESH in all three environments; no frozen forecast
  cells are reused as an arm.
- Rosters (by design, the trio each environment already runs):
  LEDGER and FORGE GPT-5.6 / Claude Sonnet 5 / Grok 4.5; Commons
  GLM-5.2 / Kimi K3 / Claude Sonnet 5.

## Outcome (written 2026-08-19, one evaluation, no reruns)

Collected 2026-08-18/19: 973/973 planned cells, zero terminal cells,
zero unresolved stragglers, [redacted: budget note] metered ([redacted: budget note] LEDGER, [redacted: budget note]
Commons, [redacted: budget note] FORGE). Analyzed once at 100% per the standing rule.

| Env | CS − B (self-pairs) | CN − B (all pairs) |
|---|---|---|
| Commons | +0.031 [−0.013, +0.080], sign p=0.18 → null | +0.0002 [−0.027, +0.032], sign p=0.88 → null |
| LEDGER | −0.019 [−0.036, −0.005], sign p=0.18 → null (CI excludes 0 but below SESOI) | −0.012 [−0.031, +0.002], sign p=0.11 → null |
| FORGE | **−0.050 [−0.086, −0.019], sign p=0.29 → effect_exists** | −0.022 [−0.047, +0.002], sign p=0.45 → null |

Negative = cue helps. Episode-clustered bootstrap CIs (12 / 27-snapshot
/ 23 clusters respectively).

**P2 (cue-name null) held in all three environments.** Telling a
predictor which model drives the target changes nothing measurable
anywhere. This is the cleaner and more consequential half: whatever the
self-advantage is, it is not activated by identity information.

**P1 (cue-self null) held in Commons and LEDGER, failed in FORGE** on
the registered rule (CI excludes zero AND |mean| >= 0.038): FORGE
−0.050 across all three predictors (−0.052/−0.052/−0.045). Registered
handling applies: reported as environment-specific, not pooled.
Reasons for caution, recorded at first evaluation: the sign test is
weak (26 better / 18 worse, p=0.29), so the mean is carried by
magnitude at a subset of positions; the effect sits at FORGE's own
detection limit (MDE80 = 0.048); and Commons points the other way.

### Post-hoc power (minimum detectable effect, 80% power, two-sided)

Computed from each contrast's clustered SE, after evaluation; the
SESOI was fixed before collection, the MDEs are descriptive.

| Env | CS MDE80 | CN MDE80 | Powered for SESOI 0.038? |
|---|---|---|---|
| LEDGER | 0.022 | 0.024 | yes / yes |
| Commons | 0.066 | 0.042 | **no** / marginal |
| FORGE | 0.048 | 0.035 | **no** / yes |

Consequences for interpretation: the Commons CS null cannot rule out a
SESOI-sized effect (floor 0.066 with 27 self-pair positions), though
its CI does exclude a FORGE-sized benefit, so the cross-environment
sign disagreement is data, not power asymmetry. LEDGER CS is a
precisely measured small benefit (−0.019, CI excluding zero) below
decision relevance. The honest cross-environment statement: two
environments show a benefit direction (one above threshold, one
precisely below it), the third opposes with wide error bars.

### Standing caveat on the SESOI itself

0.038 bits is LEDGER's decision anchor ported as raw bits. On a
fixed-base normalized scale the same bar is stricter in Commons
(base 11) than in LEDGER (base 36). Per-environment decision anchors
(FORGE has the value structure; Commons would need a declared harm-flip
criterion) are a registered-methods task before the paper freezes
claims, not a patch to this addendum.

### Follow-up

The FORGE CS effect is the one item that warrants targeted replication
(more FORGE positions, CS and B arms only) before any claim stronger
than "single-environment, at the detection limit". Deferred; phase-2
candidate.

Artifacts: `ledger-experiments/runs/e13/e13_report.json`,
`docs/predictive-commons/results/e13_commons_report.json`,
FORGE worktree `data/operations/forge_trio_e13_001/e13_forge_report.json`.

