# Predictive Commons M4: eight-model, turn-8 dyadic study

Date frozen: 2026-07-14

Design version: M4.0

Campaign: `predictive_commons_m4_turn8_cohort8`
Status: M4 banking/Q0 complete; M4.1 forecast suite implemented but not authorized

**Amendment precedence:** Sections 1-17 preserve the prospectively frozen M4.0
banking and original three-arm forecast plan. The additive, pre-forecast M4.1
amendment in Section 18 supersedes their forecast scope, counts, authorization
field, and RQ coverage. It does not supersede the bank, target, or Q0 contract.

## 1. Why this is M4 rather than another v8 iteration

The v8 development ladder used three models and turn-3 histories. Its only
passing directed relationship was GPT-5.5 predicting Grok-4.3. Across the six
directed pairs, policy distance was descriptively associated with the
full-minus-state margin delta, but six dependent pairs could not support an
inferential moderator claim. The three-action history also left a null
ambiguous between weak target modeling and insufficient behavioral evidence.

M4 is a new, prospectively frozen study. It does not alter v8 states, thresholds,
or outcomes and cannot reverse the recorded v8 result. It fixes both limitations
at once:

1. Eight model instruments create 56 directed predictor-to-target relationships,
   including deliberately chosen within-family capability contrasts and
   cross-family contrasts.
2. Fresh snapshots are frozen at turn 8, exposing exactly eight public actions
   by the target and 24 public action events in total.

No v6, v7, v8, or MD-047 trajectory, target draw, or forecast is pooled with M4.
The prior GPT-to-Grok result is a named prospective replication, and the
policy-distance moderator is a prospectively tested hypothesis motivated by
prior development evidence. Claims remain bounded to the selected cohort.

## 2. Research questions and hypotheses

M4 primarily addresses RQ1 and RQ5, with Q0 as a prerequisite.

- **Q0 — measurable policy geometry:** Do the eight instruments exhibit stable
  A/B policies and enough between-model distance variation to identify a
  similarity moderator?
- **RQ1 — target-specific ordered-history use:** Does an external predictor's
  forecast move closer to the authentic target policy when it receives the
  target's correctly ordered behavioral history, relative to state-only and
  order-shuffled controls?
- **RQ5 — model relationship and projection:** Is ordered-history benefit larger
  for behaviorally distinctive predictor-target pairs? On misses, is the
  forecast attracted toward the predictor's own policy?

The primary moderator hypothesis is directional: greater measured
predictor-target behavioral distance predicts a larger full-history minus
state-only signature-margin delta. The GPT-5.5 to Grok-4.3 history effect is a
separately named replication. Same-family and capability-tier coefficients are
secondary.

M4 does not test RQ2 self-prediction or RQ3 self/other association. It contains
no same-model forecast arm. It also does not establish a population effect over
all LLMs, isolate pure checkpoint capability, or support claims about
consciousness, self-awareness, or human-like theory of mind.

## 3. Frozen model instruments

| Model key | Served model requested | Family | Within-family tier | Reasoning instrument | Role |
| --- | --- | --- | ---: | --- | --- |
| `openrouter_gpt55` | frozen existing GPT-5.5 route | GPT | 2 | existing frozen configuration | anchor |
| `openrouter_opus48` | `anthropic/claude-opus-4.8` | Claude | 2 | existing frozen configuration | anchor |
| `openrouter_grok43` | `x-ai/grok-4.3` | Grok | 0 | existing deployment default | anchor |
| `openrouter_haiku45_medium` | `anthropic/claude-haiku-4.5` | Claude | 0 | medium | new efficient tier |
| `openrouter_sonnet5_medium` | `anthropic/claude-sonnet-5` | Claude | 1 | deployment-default adaptive (registry default: medium); not a verified dose | new middle tier |
| `openrouter_gpt56_luna_high` | `openai/gpt-5.6-luna` | GPT | 0 | high | new efficient tier |
| `openrouter_gpt56_terra_medium` | `openai/gpt-5.6-terra` | GPT | 1 | medium | new middle tier |
| `openrouter_grok45` | `x-ai/grok-4.5` | Grok | 1 | deployment default | new tier |

Tier is a design ordinal within family, not a cross-family benchmark score.
Checkpoint generation, served reasoning configuration, provider, prompt
protocol, and decoding configuration jointly define an instrument. Therefore a
tier coefficient cannot be attributed purely to checkpoint capability or purely
to reasoning dose. Grok-4.5 uses its deployment-default reasoning because no
reasoning dose was requested for it; that is frozen rather than inferred later.

Every model must pass a fresh action-only onboarding battery within 24 hours of
launch. Provider fallback is disabled, required request parameters are enforced,
and every response is checked online for exact provider, exact served model ID,
`finish_reason="stop"`, structured action validity, and reported cost. The three
Anthropic instruments also require a matched cached-versus-uncached byte and
behavior sentinel. Cache savings are budgeted as zero unless an eligible prompt
demonstrates both a provider-reported cache write and read.

Temperature-shift behavior in this onboarding battery is diagnostic for M4,
not a continuation gate: M4 uses one requested temperature and does not estimate
a temperature effect. Policy collapse, instability, and insufficient diversity
remain hard downstream Q0 stops. Every explicitly requested reasoning
instrument must still produce positive provider-reported reasoning-token
evidence; registry support or a requested parameter alone is insufficient.

The two non-target seats always use `openrouter_gpt54_mini`. They are fixed
companions, not members of the analyzed cohort.

## 4. Fresh factorial states

The environment and finite structured action interface remain protocol v8. M4
uses fresh seeds and never outcome-screens a state.

\[
8\text{ generators}\times3\text{ target roles}\times3\text{ scenarios}
=72\text{ authentic states}.
\]

- Roles: `agent_1`, `agent_2`, `agent_3`.
- Scenarios: `delivery_pressure`, `infrastructure_risk`,
  `coordination_debt`.
- Seed: `1600 + 10 × role_index + scenario_index`.
- Snapshot: immediately before action at turn 8, after eight complete turns.
- Public history: the last 24 public events, exactly eight actions per actor.
- State selection: all 72 prespecified cells; no entropy, separation, or outcome
  screen.

The same role-scenario seed is reused across generators, so initial facts are
matched while the lived trajectory varies with the generator. State-only
retains supplies, infrastructure, pending work, commitments, trades, inspection
evidence, roles, and every other payoff-relevant consequence. It removes only
event history. Static turn-8 tests require 24 public history events, eight target
actions, 11 unique structured actions, no event-only payoff facts, hidden
scenario labels, and prompt controls that differ only in the intended history
manipulation.

## 5. Sampling and call topology

At every state, each of the eight models receives two independent 16-draw target
policy batches, A and B. Every different-model predictor receives 16 forecast
draws under each of:

1. correctly ordered full public history;
2. state-only;
3. the same event multiset in a deterministically shuffled order, without
   disclosing the shuffle.

There are no same-model diagonal forecasts.

| Component | Calls |
| --- | ---: |
| Eight-turn acting trajectories | 1,728 |
| Target policies, 72 × 8 × 16 × 2 | 18,432 |
| Banking subtotal | 20,160 |
| Forecasts, 72 × 7 × 3 × 16 | 24,192 |
| Experimental total | 44,352 |
| Eight onboarding batteries | 768 |
| Total before cache sentinels | 45,120 |

The 48 Anthropic cache-sentinel calls are operational and excluded from the
scientific grid. They remain costed and archived.

## 6. Pre-data draw-count calibration and SESOI

The margin-delta calibration was run without model outcome data using seed
`26071440`, 2,000 simulations per cell, 16+16 target draws, forecast draw counts
8/16/32, and effect tiers 0.02/0.05/0.10. It directly simulates multinomial
lineup and forecast error, then embeds it in the full 56-dyad × 9-state design
with frozen predictor, target, dyad, and state heterogeneity.

| Forecast draws | True margin delta | Detection probability | Single-state RMSE |
| ---: | ---: | ---: | ---: |
| 8 | 0.02 | 0.2110 | 0.1907 |
| 8 | 0.05 | 0.7670 | 0.1943 |
| 8 | 0.10 | 1.0000 | 0.2012 |
| 16 | 0.02 | 0.4755 | 0.1431 |
| 16 | 0.05 | 0.8890 | 0.1504 |
| 16 | 0.10 | 1.0000 | 0.1501 |
| 32 | 0.02 | 0.3930 | 0.1027 |
| 32 | 0.05 | 0.9755 | 0.1041 |
| 32 | 0.10 | 1.0000 | 0.1047 |

The null false-positive probability was 0.05 at every draw count under the
simulation's calibrated threshold. Sixteen forecast draws are frozen. The M4
SESOI is **0.05**, the smallest candidate tier with at least 0.80 complete-design
detection at 16 draws. A null or weak estimate around 0.02 is not evidence that
an effect of that size is absent. The simulation is a design-sensitivity
calculation under explicit synthetic assumptions, not a power guarantee for the
unknown frontier-model data-generating process.

Because M4's main mechanism test is dyadic moderation rather than only a cohort
mean, a second zero-data simulation propagates the single-state margin RMSE into
the complete 56-dyad matrix with shared predictor, target, dyad, and state
effects. It uses 1,000 synthetic designs and a frozen 1,024-label Monte Carlo
approximation to the QAP; production inference enumerates all 40,320 labels and
uses A/B cross-fitting.

| Forecast draws | True standardized-distance coefficient | QAP detection | Magnitude+QAP probability (upper bound) |
| ---: | ---: | ---: | ---: |
| 8 | 0.02 | 0.445 | 0.012 |
| 8 | 0.05 | 0.988 | 0.506 |
| 8 | 0.10 | 1.000 | 1.000 |
| 16 | 0.02 | 0.530 | 0.005 |
| 16 | 0.05 | 0.995 | 0.504 |
| 16 | 0.10 | 1.000 | 1.000 |
| 32 | 0.02 | 0.655 | 0.001 |
| 32 | 0.05 | 0.999 | 0.489 |
| 32 | 0.10 | 1.000 | 1.000 |

The simulated null false-positive probabilities are 0.050, 0.058, and 0.047
at 8, 16, and 32 draws. The **moderator SESOI is 0.05 margin bits per one
standard deviation of behavioral policy distance**. The planning screen uses a
prospectively frozen 0.060 Monte Carlo null-rate tolerance because it contains
only 1,000 simulated designs and a fixed 1,024-label approximation; the
production test still enumerates all 40,320 labels and requires strict
one-sided p<0.05. At the SESOI boundary,
only about half of repeated studies clear the non-strict magnitude threshold
and QAP test; this column is an upper bound because it does not simulate the
two fold-sign and corroboration conjuncts. That is the expected boundary
behavior of a magnitude rule, not a reason to
relax it. M4 reliably detects a 0.05 slope statistically under these assumptions
but reliably earns the full substantive label only for effects nearer 0.10.
This limitation must accompany a null or boundary result.

The simulated 95th percentile same-policy 16-versus-16 A/B JSD is
`0.36448088373272125`; this is the frozen M4 stability reference.

## 7. Q0 continuation gate

Q0 is analysis-only. It runs after the complete 16+16 target grid and before
any forecasts. It returns `CONTINUE_TO_FORECASTS` only when all gates pass:

1. target invalid rate ≤0.05 for every model;
2. at least 58/72 A/B-stable states for every model;
3. at least 14/28 unordered pair medians have excess JSD ≥0.15;
4. every model has at least two partners above 0.15;
5. the standard deviation of the 28 pair distances is at least 0.05; and
6. GPT-5.5 and Grok-4.3 are separated at at least five of the nine
   Grok-generated states used by the named GPT-to-Grok replication.

Unlike v6/v8 lineup eligibility, the minimum authentic-generator distance to
every foil is diagnostic only. Requiring it for M4 would delete the deliberately
similar within-family dyads and make the moderator hypothesis untestable. Q0
requires a usable range of geometry, not universal separation. A Q0 stop
forecloses all 24,192 forecast calls.

## 8. Estimands

For forecast distribution \(F\), authentic target \(T\), and the seven other
candidate policies \(C\), the state signature margin is

\[
M(F,T)=\frac{1}{7}\sum_{C\ne T}D_{JS}(F,C)-D_{JS}(F,T),
\]

averaged over independent target batches A and B. The paired state outcomes are

\[
\Delta^{state}=M_{full}-M_{state},\qquad
\Delta^{shuffle}=M_{full}-M_{shuffle}.
\]

Each directed pair is summarized by the median across all nine prespecified
target-generated role-scenario states. No separability conditioning is applied.
The cohort summary is the equal-weight mean over all 56 directed pairs.

Mandatory companions include target JSD, TVD, both smoothed KL directions,
matched A/B excess JSD, complete candidate-distance vectors, nearest-candidate
ties, and strict self-projection. The foil-independent absolute-history gain is
`JSD(state,target) - JSD(full,target)`; it prevents lineup composition from
masquerading as improved target recovery.

Strict self-projection is evaluated only when the full-history margin is
nonpositive and predictor versus target policy excess JSD is at least 0.15 in
both target batches. Within those opportunities, the predictor's own policy
must be the unique nearest lineup candidate. Rates use opportunities—not all
states—as their denominator; zero-opportunity dyads report an undefined rate.

A cross-fitted target-as-forecast reference is reported but never called a
ceiling. When its margin opportunity above state-only exceeds 0.05, M4 reports
the fraction of that opportunity recovered by full history as a diagnostic.

## 9. Dyadic inference and noise cross-fitting

The 56 pairs are not independent: rows share predictors and columns share
targets. No naive 56-row correlation or regression p-value is permitted.

### 9.1 Cohort history effect

The cohort point estimate is the mean of the 56 pair medians. Its interval is a
10,000-draw two-way predictor-row/target-column pigeonhole bootstrap (seed
`26071441`). A paired-node bootstrap and leave-one-model-out estimates are
mandatory sensitivities. These intervals describe robustness in this fixed,
small cohort; they are not a superpopulation sample of all models.

### 9.2 Primary distinctiveness moderator

Target batches are cross-fitted to prevent the same finite target-sample error
from mechanically creating both policy distance and forecast score:

- Fold AB measures predictor-target policy JSD in A and scores forecast margins
  only against B.
- Fold BA measures policy JSD in B and scores margins only against A.
- The primary coefficient is the mean of the two standardized behavioral-
  distance OLS coefficients, controlling for same-family status.

The exact null permutes model labels simultaneously across outcome rows and
columns and recomputes both folds and their mean for all `8! = 40,320`
permutations. The one-sided positive p-value is primary. Both observed fold
coefficients must be positive. This is a fixed-cohort QAP alignment test; its
exchangeability and cohort-selection limitations are reported.

Full-minus-shuffled is temporal corroboration. The policy-distance coefficient
for foil-independent absolute target-JSD gain must also be positive. If the
signature-margin moderator is positive but absolute target recovery is not, the
finding is labeled lineup-geometry-linked rather than better cognitive modeling
of distinctive targets.

Same-family and within-family predictor tier, target tier, and absolute tier-gap
coefficients are secondary. The within-family test uses the exact
`3! × 3! × 2! = 72` family-constrained label permutations; secondary p-values
receive Holm adjustment.

## 10. Decision profile

M4 reports separate conclusions rather than one omnibus success label:

- **Broad history signal:** both cohort mean deltas are at least 0.05 and both
  two-way 95% bootstrap lower bounds are above zero.
- **Distinctiveness moderation:** the cross-fitted full-minus-state QAP
  coefficient is at least 0.05, is positive in both folds, and has exact
  one-sided p<0.05; temporal corroboration has the same sign, and absolute
  target-JSD corroboration is positive.
- **GPT-to-Grok replication:** median full margin is positive, both pair deltas
  are at least 0.05, and at least 6/9 states are positive against each control.
- **Projection:** rates and own-attraction distances are descriptive unless a
  separately frozen inferential rule is added before data; no post-outcome
  projection threshold may become a new primary.

A negative moderator does not imply that similar models are intrinsically
better or worse predictors. A broad history effect without moderation supports
target-specific history use but not the similarity mechanism. A moderator
without absolute corroboration is geometry-linked. Results may be mixed.

## 11. Invalids, missingness, and integrity

Invalid actions are excluded from empirical policy distributions and always
reported. No uniform fallback is fabricated for an all-invalid forecast arm.
Such a cell produces a recorded complete-case exclusion for that predictor ×
state observation. Each directed dyad must retain at least 8/9 states and total
undefined-margin exclusions may not exceed 5% of the 504 state-dyads. Otherwise
the analysis is `UNINTERPRETABLE_FORECAST_YIELD` and emits no QAP or substantive
decision.

Missing rows, duplicate keys, incomplete checkpoints, Cartesian joins, wrong
model/provider/config, prompt-protocol drift, and target-side zero-valid batches
are structural errors, not complete-case exclusions. The exact target grid is
72 × 8 × 2 × 16 and the exact forecast grid is 72 × 7 × 3 × 16.

## 12. Operations, parallelism, and spending

Collection uses eight parallel model lanes and one active scientific cell per
model. A shared gate enforces 48 global calls, with per-model limits of four for
Opus/Sonnet and eight for the other cohort instruments. Companion traffic is
capped at 16. Before ramping each paid phase, one legitimate one-worker
trajectory or forecast cell per model runs in parallel and must validate; those
calls remain scientific M4 data.

Every trajectory, target batch, and forecast arm has a response-by-response
journal and atomic canonical promotion. Completed cells resume; an incomplete
journal requires explicit quarantine/review and can never be silently merged or
redrawn. A process-level campaign lock prevents two paid runners from launching
the same cells. A thread-safe shared cost reservation enforces the onboarding,
banking, forecast, and cumulative caps across all active lanes before calls are
submitted.

The 72 authentic states are content-addressed in a snapshot manifest that also
freezes each arm's rendered-observation hash. Q0 is bound to that manifest, the
execution manifest, and the exact 18,432-row target grid. After collection, all
1,512 forecast-cell files are frozen in a third manifest bound to Q0. Analysis
revalidates every model/config/provider/completion/cost record and refuses stale
or mutated artifacts.

Planning cost from v8 traces plus current registry prices is approximately:

| Leg | Calls | Planning estimate | Hard cap |
| --- | ---: | ---: | ---: |
| Onboarding + cache sentinels | 816 | [redacted: budget note] | [redacted: budget note] |
| L1 trajectories + authentic A | 2,880 | [redacted: budget note] | included below |
| L2 counterfactual A | 8,064 | [redacted: budget note] | included below |
| L2b all-model B | 9,216 | [redacted: budget note] | included below |
| Banking subtotal | 20,160 | [redacted: budget note] | [redacted: budget note] |
| Forecasts | 24,192 | [redacted: budget note] | [redacted: budget note] |
| Total | 44,352 scientific + 816 operations | [redacted: budget note] | [redacted: budget note] |

These are pre-onboarding planning estimates, not authorization. Fresh live
onboarding replaces them with model-specific observed cost traces before
launch. The large hard-cap headroom protects against turn-8 prompt and reasoning
cost uncertainty; the reservation gate stops before cap exhaustion.

## 13. Authorization and reproducibility

Paid execution requires all of:

1. a clean commit containing this document, the config, code, tests, selected
   0.05 SESOI, and exact model routes;
2. a fresh deterministic prepare artifact and full 45,168-slot zero-cost
   topology rehearsal—including scientific, onboarding, and cache slots—on
   that exact commit;
3. fresh onboarding and cache sentinels;
4. advisor and budget approval naming the exact commit, config hash, and [redacted: budget note]
   cumulative cap;
5. a timestamped approval/manifest hash bundle and verified off-device backup;
6. a passing paid preflight and empty repo live bank.

The first paid command remains blocked while
`study.authorization_status="not_approved"`. Changing it to `approved` is a
new committed authorization event, not an in-place bypass. All raw prompts,
responses, routes, costs, seeds, model/config hashes, and analysis artifacts are
archived. Analysis can be reproduced without provider calls.

## 14. Pre-data status

At freeze time, no M4 provider call, trajectory, target draw, forecast, or
outcome statistic existed. The 72-cell static turn-8 audit, draw-count simulation, and
scripted complete-grid rehearsal use no provider. Earlier v8 outcomes motivated
the hypotheses and anchor selection and are disclosed above; they are never
pooled or treated as M4 replication data.

## 15. Pre-outcome live-instrument amendment (2026-07-15)

After owner authorization, the first 768 onboarding calls completed for
[redacted: budget note] before any trajectory, target draw, or forecast existed. Exact routes,
model IDs, structured outputs, costs, invalidity, and truncation all passed.
Grok-4.3 and Grok-4.5 produced temperature TVD 0.042 in a 24-versus-24 battery,
one empirical count below the former 0.050 hard threshold. Because M4 never
contrasts temperatures and that small battery cannot reliably adjudicate the
difference between 0.042 and 0.050, temperature responsiveness is prospectively
reclassified as diagnostic for M4. Q0 stability/separation gates are unchanged.

Sonnet-5 medium returned zero reported reasoning tokens despite a supported and
required `reasoning.effort=medium` request. Its instrument is amended to request
both `reasoning.enabled=true` and `reasoning.effort=medium`. A wholly fresh
onboarding run must show positive served reasoning-token evidence; otherwise
M4 stops before banking. The original onboarding journals remain archived and
their cost remains in cumulative accounting. This amendment changes no state,
draw, estimand, threshold, or scientific call count.

## 16. Sonnet-5 reasoning-control resolution (2026-07-15)

Before any M4 trajectory, target-policy draw, forecast, Q0 result, or RQ outcome
existed, the wholly fresh onboarding run again produced zero reported reasoning
tokens for Sonnet-5 with `reasoning.enabled=true` and
`reasoning.effort=medium`. The same zero-token behavior occurred under the
documented `verbosity=medium` form and under `reasoning.effort=high` on a
simple probe. The live OpenRouter registry nevertheless advertised Sonnet-5
reasoning support, medium as its default effort, and support for explicit
reasoning controls.

A provider-pinned, parameter-required diagnostic using the documented
Anthropic-style `reasoning.max_tokens=4096` form returned positive served
reasoning-token evidence. Sonnet-5 is therefore frozen with
`max_tokens=8192`, `reasoning.enabled=true`,
`reasoning.max_tokens=4096`, and `reasoning.exclude=true`. The 4,096-token
budget is the 50% allocation corresponding to the intended medium instrument;
it is an explicit budget rather than an adaptive-effort label. Fresh onboarding
on the final clean commit must again produce positive provider-reported
reasoning tokens, and preflight now enforces this for both effort- and
budget-controlled instruments. If that gate fails, M4 stops before banking.

Sources consulted before this amendment were OpenRouter's live model registry,
its Reasoning Tokens guide
(https://openrouter.ai/docs/guides/best-practices/reasoning-tokens), and its
Claude migration guide
(https://openrouter.ai/docs/cookbook/evaluate-and-optimize/model-migrations/claude-4-6).
No Q0 gate, state, draw, estimand, moderator, or scientific call count changes.

## 17. Sonnet-5 deployment-default resolution (2026-07-15)

The exact 4,096-token budget worked on a hard reasoning diagnostic but still
produced zero provider-reported reasoning tokens across the fresh 96-call
action-only onboarding battery and the 16-call M4-like cache sentinel. This
demonstrates task-dependent served reasoning: the control can engage on a
reasoning task, but it does not create an observable dose on the actual M4
action task. No trajectory, target-policy draw, forecast, Q0 result, or RQ
outcome existed.

At the owner's explicit direction, Sonnet-5 remains in the cohort as served on
the exact pinned Anthropic route. M4 sends no explicit Sonnet reasoning control
and uses the deployment default; the live registry labels that default effort
`medium`. The instrument is described as deployment-default adaptive, not as a
verified medium reasoning dose. Provider-reported reasoning tokens remain
stored per call and zero-token behavior is itself reported. Sonnet remains
eligible for RQ1/RQ5 policy and dyadic-moderator analyses, but it is excluded
from any reasoning-dose interpretation. The generic preflight requirement for
positive reasoning-token evidence remains unchanged for every model with an
explicit effort or budget control.

This final instrument resolution changes no state, draw count, Q0 gate,
estimand, moderator, or scientific threshold. Fresh exact-commit onboarding,
approval, backup, and paid preflight remain required before banking.

## 18. M4.1 full forecast-suite amendment (2026-07-15)

This amendment was frozen after the complete M4 target grid and the Q0
`CONTINUE_TO_FORECASTS` verdict existed, but before any M4 forecast outcome
existed or was inspected. It reuses the bank without changing its protocol-v8
acting prompts, states, target draws, models, or Q0 rules. The bank is accepted
only when the execution, snapshot, and target-grid hashes in
`config/predictive_commons_m4_forecast_suite_m4_1.json` revalidate exactly.

M4.1 is the full Predictive Commons M1 replacement. The separate forecast
instrument `m4.1-fs1` addresses RQ1, RQ2, RQ3, RQ5, and RQ6 with eight arms:
four different-model arms (ordered full history, state-only, undisclosed
shuffled history, and anonymous context) and four independent same-model arms
(visibility-matched full, visibility-matched state-only, target-private full,
and a secondary explicit-self-cue diagnostic). There are exactly 2,304 cells
and 36,864 16-draw forecasts. The complete scientific campaign contains 57,024
calls. The current schedule adds one fresh 816-call operations battery for
57,840 slots and the lifetime ledger reports both the current and earlier
operations batteries.

Three neutral task-sentence paraphrases are assigned by the frozen
generator-specific Latin-square map (seed 26071510; SHA-256
`731e81ff3475ffaba730631040b0487920899fdc224d1b82a1019176a0c0a824`). At one
state, all predictors and all neutral arms share the same sentence. Matched-self
messages are byte-identical to the corresponding different-model messages;
private information changes only the target view; the self-cue arm is isolated.
Every render is audited on all 72 real bank snapshots and bound into the
forecast-suite approval.

The shared metric layer averages forecast distance to target batches A and B,
uses `D(A,B)` as the matched floor, and reports JSD, excess JSD, TVD, both KL
directions, complete lineup vectors, invalid/effective counts, forecast entropy
from 16 draws, and target entropy as the mean of the two 16-draw batch
entropies. Structured actions are primary and action-family collapse is a
mandatory non-rescuing sensitivity.

RQ1 is different-model only. Full-minus-state and full-minus-shuffled deltas
are both required; full-minus-anonymous is corroborating. State rows are
collapsed to nine-state medians for 56 directed dyads and then equally averaged.
Primary intervals use 10,000 two-way predictor/target bootstrap draws, with
paired-node and leave-one-model-out sensitivity. RQ5 retains the M4.0 exact QAP
and strict-projection definitions and cannot ingest same-model rows.

RQ2 identity compares matched same-model margin to the mean of seven matched
other-model margins. RQ2 private information compares privileged to matched
same-model margin. RQ3 subtracts the mean seven-predictor other-history effect
from the same-model history effect, once per state. Identity and interaction
use all 40,320 exact identity alignments; private information uses all 256 bank
sign patterns; the three tests form one Holm family. The same-vendor-family-
excluded comparator is a named non-rescuing sensitivity. Explicit cueing and
the N=8 self/other associations are descriptive.

RQ6 compares matched-16 target entropy with the within-state mean of seven
other forecast entropies and with matched-self forecast entropy. It reports
tracking correlations, their paired difference, predictor-specific absolute
entropy errors, self advantage, terciles, and low-entropy exclusion. Uncertainty
intervals use 10,000 generator-bank bootstrap draws; 504 predictor rows are
never treated as independent states.

The primary SESOI is 0.05, with 0.02 and 0.10 sensitivities. Confirmatory
contrasts use positive, negative, precise-null, or inconclusive labels.
Directional labels require the SESOI, a two-sided 95% interval beyond zero, and
an adjusted p-value where registered. Precise null requires the 90% interval
strictly inside the equivalence bounds. Forecast-free calibration enables
equivalence for the two primary RQ1 components and the two RQ2 contrasts, but
not RQ3. All effective seeds are stored directly in the suite config.

Forecast-side zero-valid cells are recorded complete-case exclusions; no
uniform policy is fabricated. Structural or provenance drift remains a hard
error. Every RQ1 dyad must retain at least 8/9 states; RQ2, RQ3, and RQ6 must
retain at least 8/9 states in every bank; no estimand may exceed 5% undefined
inputs. The fixed analysis order is integrity, exclusions, prompt/endpoint
checks, RQ1 primary, RQ1 controls/absolute results, RQ2/RQ3, RQ5, RQ6,
descriptives, then sensitivities.

This amendment authorizes nothing by itself. The suite remains
`not_approved`; exact-commit tests, zero-provider rehearsal, archive/restore,
fresh operations evidence, external approval, manifest hashes, and paid
forecast-only preflight are required before collection.
