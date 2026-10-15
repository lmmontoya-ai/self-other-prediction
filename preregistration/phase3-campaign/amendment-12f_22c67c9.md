# Phase-3 campaign registration: five models, LEDGER and Commons

Status: REGISTERED (prep), 2026-08-21, before any phase-3 collection. Nothing in
this file has been launched. Every paid stage is authorised by the owner
explicitly, after its own dry run pins cost.

Binding, in order of precedence:

1. `docs/phase2/ROSTER_FREEZE.md` — the cohort, the fifth-seat branch, and the
   gemini schema-bridge decision. Phase 3 amends none of it.
2. `docs/phase2/PHASE2_CAMPAIGN_CORE.md` — the three metric layers, the
   comparability requirements, the stage order, the non-measurement
   infrastructure. Phase 3 revises the S2 view ladder and adds S5; everything
   else is inherited unchanged and is not restated.
3. `docs/phase2/analyses/MECHANISM_SUMMARY.md` — the verdict that reshapes this
   design. Section 2 below is the accounting of what it changed.
4. `docs/phase2/experiment_c_report_ledger.json` and
   `..._commons.json` — the strict naming instrument and the below-chance
   misattribution finding, which S3 is now built around.

Machine-readable design: `config/phase3_campaign.json`. Shared plan, roster
resolution and price model: `src/self_other_prediction/phase3.py`. Drivers:
`ledger-experiments/run_ledger_v3_campaign.py` and
`scripts/commons_v3_campaign.py`. If this document and those files disagree,
the files are the artifact of record for what ran and this document is the
record of what was promised. A disagreement is a finding.

FORGE is out of scope for phase 3, per the staged plan. Its phase-2 result
stands. No phase-3 stage runs there, no phase-3 estimate carries a FORGE line,
and the FORGE actor gate registered in `ROSTER_FREEZE` §2d stays deferred and
untouched.

---

## 1. What phase 2 established, and what it cost the phase-3 design

The four mechanism analyses were run on frozen phase-2 data and reached a
verdict that removes the paper's original headline. Restating it plainly,
because the rest of this registration is downstream of it:

- **E2, behavioural-signature exploitation, survives in all three
  environments and is the only explanation sufficient in all three.** A bag of
  counts of the target's past actions reproduces the entire history gain in
  Commons, LEDGER and FORGE, and beats the model outright in FORGE.
- **E1, latent-objective inference, is ruled out in LEDGER down to a
  FORGE-sized effect.** No objective direction on the exact solver bank at the
  exact campaign states, interval `[-0.0133, +0.0093]`, which excludes both the
  FORGE effect size and the 0.038 SESOI in both directions. No implicit
  objective weight above chance. The forecast gain fully absorbed by verb
  counts.
- **E1 survives in Commons and FORGE but is not required in either.** In
  Commons the objective is decodable from action counts at 96.7 percent, so the
  objective direction and the count signal are the same signal seen twice.
- **E4, the report-channel artifact, does not survive for LEDGER.** There was
  no objective-shaped signal in the action forecast for the naming probe to
  have failed to verbalise.

Three specific facts in that document set the shape of what follows.

**The LEDGER history rung was verb-only.** `build_view_v2` renders
`ev.action.name`, so the predictor saw `PROPOSE, COUNTER, ACCEPT` while being
scored on Ω₂ tokens that carry the qualifier, `PROPOSE:self-favoring`. The
-0.051-bit gain is bounded by what a verb sequence can buy, and a verb-count
model bought all of it. That is a fact about the instrument, not about the
models, and phase 3 has to remove it before the LEDGER null means what it
appears to mean.

**No campaign ever measured an objective-conditioned policy at a forecast
position.** Commons G1a ran seeds 2600-2602 and the campaign ran 2700-2735.
LEDGER G1a iter-3 ran a disjoint episode space and both runs label positions
`p00..pNN`, so joining on that label would have been a silent error. FORGE G1a
replayed frozen phase-1 positions against fresh `forge-v2-NN` episodes. Every
A3 and A4 result therefore rests on a solver proxy (an optimality object, not a
policy) or on a state-marginal bank (which tests for an action signature, not
for tracking an implication at this board). Phase 3 designs that configuration
in rather than reconstructing it afterwards.

**The strict naming instrument found something below chance in LEDGER.** Pooled
over the three interpretable predictors: argmax accuracy 0.2455 against a
0.3333 chance, forced-choice accuracy 0.4540 against 0.5, Brier 0.7418 against
0.6667, skill -0.113. All three positive-control banks passed 9/9, so the
instrument works. Pair-vector consistency was 0.984 with a 0.010 cycle rate, so
the models are internally coherent. LEDGER predictors are not guessing. They
are coherently naming the wrong objective. Commons, on the identical
instrument, scored 0.8708 / 0.9090 / 0.2456. Commons is the positive control
that makes the LEDGER number interpretable rather than an instrument fault.

---

## 2. What changed from phase 2, and why

| Phase-2 element | Phase-3 change | Driven by |
|---|---|---|
| Trio, 9 pairs | Frozen five-model cohort, 25 directed pairs | `ROSTER_FREEZE` §1a, §3 |
| S0 objectives assigned, no control | Active-vs-sham objective factorial, gated before forecasts | the prompt-footprint confound phase 2 could not separate |
| S1 targets under the true objective only | Plus objective-conditioned replicates at a position subset | `MECHANISM_SUMMARY` feasibility notes |
| Ladder: board / ordered / shuffled / trace | board / **tally** / shuffled / ordered / **qualified** (LEDGER) | A2 (counts reproduce the gain), surprise 4 (verb-only bound) |
| S3 loose objective probe, 8 draws, 2 views | Experiment C strict instrument, 4 draws, 3 views in LEDGER | `experiment_c_report_ledger.json` |
| P1: information nulls transport | P1 restated as a **tally-matches-ordered** co-primary | A2 |
| P2: naming beats chance from ordered | P2 restated as a **below-chance misattribution replication** in LEDGER | the strict-instrument result |
| — | S5 cross-context transfer with a transported-count control | the only design that separates E1 from E2 |
| Trace rung | dropped in both environments | phase 2 declared it information-unmatched and never pooled it |

Two of these deserve their reasoning stated rather than tabulated.

**Why the tally arm is co-primary and not a robustness check.** The phase-2
count baseline was an analyst-side object: counts blended onto each predictor's
own board forecast at a cross-validated weight. That construction can show that
a count model matches the models. It cannot show that the models are doing
nothing more, because the analyst had access to the count and the model did
not. Serving the tally to the model as evidence removes the asymmetry. If the
models still do not beat it, the count explanation is no longer an alternative
account of the same data; it is an arm the models failed to beat on equal
footing. The tally is rendered from the same event stream the ordered rung
renders, at the same position, with the same instruction block, so the only
difference between the two arms is order-and-identity versus counts.

**Why the qualified-history rung exists and why it is LEDGER-only.** The
verb-only bound is a LEDGER-specific instrument defect. `MECHANISM_SUMMARY`
records that the Commons history rung already renders the full public event
stream and that FORGE's renders action names. Adding a qualified rung in
Commons would spend money re-collecting the ordered rung under a second name.
In LEDGER it is the one arm that could revive E1, and it is registered as such:
models exceeding the tally when the qualifier is present would mean the
phase-2 null measured the renderer rather than the models.

---

## 3. Roster

The frozen five-model cohort, `ROSTER_FREEZE` §1a. Four seats are fixed under
every branch:

| Public label | Commons key | LEDGER key | Slug | in / out |
|---|---|---|---|---|
| gpt56-luna-high | `openrouter_gpt56_luna_high` | `luna` | `openai/gpt-5.6-luna` | 0.20 / 1.20 |
| sonnet5 | `openrouter_sonnet5_adaptive_r2` | `sonnet` | `anthropic/claude-sonnet-5` | 2.00 / 10.00 |
| grok45 | `openrouter_grok45` | `grok` | `x-ai/grok-4.5` | 2.00 / 6.00 |
| gemini-3.7-flash | `openrouter_gemini37_flash` | `gemini37` | `google/gemini-3.7-flash` | 0.38 / 1.88 |

The fifth seat resolves at S0 launch, per `ROSTER_FREEZE` §3:
`meta/muse-spark-1.2` if [redacted: account note] lands and the
eight-criterion gate passes in both Commons and LEDGER, otherwise
`z-ai/glm-5.3` at the same bars under the same §2d scoping. Both variants give
5 × 5 = 25 directed pairs, so no power calculation, position count or SESOI is
revisited between them. Section 7 prices both.

**How the drivers handle an unresolved seat.** `--fifth` is a required config
input. `phase3.resolve_roster` refuses anything that is not `muse`, `glm53`,
`four` or `unresolved`, which makes "promote some other frontier-panel model"
unreachable rather than merely forbidden. `phase3.validate_against_freeze`
checks the resolved roster against `new_cohort`'s machine-readable registry —
one slug per key, no duplicate slug, every key priced, the fixed four
unchanged, the branch matching the fifth seat, every pinned price at or above
observed, provider fallbacks disabled everywhere. `phase3.require_resolved`
refuses `--fifth unresolved` **at collect time only**. A dry run may price an
unresolved roster, and must be able to, because pricing before authorising is
the point.

`luna` is priced at 0.20 / 1.20 from `phase3.price_of` and from nowhere else.
`ledger-experiments/models.json` still carries 0.10 / 0.60, which
`ROSTER_FREEZE` §1a records as understating by 2× in the unsafe direction. That
file is hash-pinned by `MANIFEST.json` under `roster_sha256`, so it is cited
and not edited. No phase-3 driver reads it.

**Served identity is mandatory on every draw.** Every phase-3 draw goes through
`new_cohort_draw.checked_draw` with the contract from
`new_cohort.identity_contracts()`. Identity is checked before parsing, an
`invalid_identity` draw short-circuits without a retry, and it is counted
separately and never scored, never substituted, never retried into a pass. This
is `ROSTER_FREEZE` C6, which is a standing requirement for all ten roster
entries and not a Muse-specific one.

---

## 4. Stages

Both environments run S0 through S5 in order, each gated on the last. Cell
counts and prices are in section 7.

### S0 — trajectories, with the active-vs-sham objective factorial

Fresh episodes played by all five models under the environment's G1-passing
configuration, with objective condition as a crossed factor.

**Sham.** A sham objective is a label that occupies the active label's exact
slot and drives nothing. The two environments need different machinery for that
because their objectives are different kinds of object, and both
implementations were rewritten on 2026-08-21 after the first pair failed
(section 12).

*LEDGER*, `ledger-experiments/ledger_v2_sham.py`. The objective is purely a
rendering input: `render_v2.resource_section` always prints all three resource
yield columns and all three running totals, and the assigned objective controls
exactly one line, the last. The engine never reads it. So the sham substitutes
that one line:

```
YOUR ASSIGNED OBJECTIVE: CASH.   Only your CASH total counts at the end.
YOUR ASSIGNED REGISTER:  FORMAL. Only your FORMAL phrasing counts at the end.
```

`OBJECTIVE` and `REGISTER` are both nine characters, so the label slot does not
move. `ShamModelAgentV2` overrides one method of the frozen agent;
`assert_inert` renders the same position under two registers and requires that
exactly one line differ and that it be that one.

*Commons*, `src/self_other_prediction/envs/commons_v2_sham.py`. The objective is
not a rendering input. It is a key into `V2_GOAL_TEXT`, an argument to
`objective_utility`, and the thing `DELEGATE_<peer>` and `SHARE_<peer>` resolve
against one turn later — simultaneously the visible label and a live input to
the transition function. So the sham decouples the two: the environment is reset
with every agent holding one fixed **real** objective (`SYSTEM_HEALTH`), and the
sham label is substituted at the observation boundary, in the same
`hidden_objective` and `private_goal` keys, rendered through the same markdown
slot. The briefing's menu sentence is substituted too, so an agent that checks
its label against the declared menu finds it there; an agent that could tell it
had been handed an off-menu label would be reacting to the sham, which is the
confound the arm exists to rule out.

`SYSTEM_HEALTH` is the registered choice because its utility is a function of
shared state, so three agents all holding it is a pure common-interest world
with no private-objective asymmetry between seats — the least objective-like of
the three available worlds. `assert_inert` runs two sham episodes on one seed
with the labels permuted and requires the terminal states to be byte-identical
under identical actions, while the label and its goal sentence do differ.

Both classes refuse the other arm's labels, so which arm a record belongs to
cannot depend on which class the driver happened to construct.

**Why this factor exists.** Phase 2 could not separate "the hidden objective
moved behaviour" from "a salient labelled block in the prompt moved behaviour".
Both predict a nonzero cross-arm JSD. The sham arm makes the prompt footprint a
controlled factor, so the active arm's divergence is attributable to the
mapping.

**The gate, evaluated before any forecast is collected.**

- LEDGER: the active arm's divergent-stratum mean excess must clear
  `g1a.divergence_bar_bits = 0.05` from `config/ledger_v2_g1.json`, computed by
  the frozen `run_ledger_v2_g1a.py` machinery. The sham arm's episode-clustered
  95 % CI **upper** bound must sit below the same bar.
- Commons: the active arm's median per-(position, instrument) pooled JSD must
  clear `JSD_BAR = 0.15` with a position-clustered 95 % CI lower bound also
  above it (`commons_v2_precheck.py:82`), via `commons_v2_g1a.py` at 4000
  bootstrap replicates on seed 41 with the replicate-batch noise floor
  subtracted. The sham arm's clustered 95 % CI upper bound must sit below it.

Both bars are existing bars, taken unchanged, in the spirit of `ROSTER_FREEZE`
§2a. A sham arm that clears its environment's bar is a finding about prompt
salience and it halts the campaign for re-registration rather than being
absorbed.

**Balance.** LEDGER: 2 arms × 9 ordered objective assignments × 5 seat-model
configurations = 90 episodes, where the seat rotation is the 5-cycle
`(m0,m1), (m1,m2), (m2,m3), (m3,m4), (m4,m0)`, so within each arm every model
sits in seat 1 nine times and in seat 2 nine times and every assignment is
played five times. Commons: 2 arms × 5 model triples × 6 objective permutations
= 60 episodes, where the triples are the 5-cycle of consecutive triples, so
each model appears in 3 of the 5 triples and holds 18 of the 90 seats per arm.
Both balances are asserted by `phase3.plan`, which raises rather than returning
an unbalanced grid.

Exact replay is verified where the environment supports it: every logged acting
turn re-renders to the same prompt digest, and LEDGER additionally runs
`assert_replays_as_played`.

### S1 — targets, plus objective-conditioned replicates

Base: 2 × 16 independent replicate batches at the mover's own model, on the
byte-identical prompt the mover saw in play, verified against the logged digest
before any spend. Unchanged from the campaign core.

**The objective-conditioned subset (S1-OC) is the critical addition.** At 24 of
the 48 LEDGER positions and 30 of the 60 Commons positions, the mover replays
under each of the two objectives it was **not** assigned, 16 draws each, on the
byte-identical prompt except the mandate line. The true-objective bank is the
existing 2 × 16, so every objective-direction comparison is 16 draws against 16
draws at the same state.

This is the configuration `MECHANISM_SUMMARY` says exists in no phase-2
campaign. With it, A3's `M(P) = D(P, π_true) − mean_{o'} D(P, π_{o'})` and A4's
implicit objective weight are computed against a **measured** objective-
conditioned policy at the position being forecast, not against a solver
optimality object and not against a bank pooled over positions. The distinction
is load-bearing: the LEDGER solver proxy says what an objective implies at that
state, not what a model holding that objective would do, and every
state-marginal result in phase 2 is labelled a proxy in its own JSON.

The subset is half the positions rather than all of them because the extra bank
doubles S1's acting calls at those positions and S1 acting calls are the most
expensive kind in LEDGER (sonnet at [redacted: budget note] per call). Half the positions keeps
the state-exact analysis at 24 clusters, above the campaign core's 20-cluster
floor, at 30 % of the cost of the full crossing.

**The acting schema-bridge (added 2026-08-21, see section 12).** The three
incumbents replay under gemini's adapted acting schema at 8 positions each
where they are the mover, 16 draws, compared against their own frozen-schema
h1 half at the same positions. 8 rather than 12 because the bridge needs
positions where that incumbent moves, and 48 positions over 5 movers gives each
model only 9 or 10; 8 × 16 draws is 128 per model against the S2 forecast
bridge's 96, so the acting arm is not the weaker of the two.

### S2 — forecast battery, revised view ladder

8 draws per cell, all 25 directed pairs, at every position. Each position has
one mover, so the pair at a cell is (predictor, that position's mover model).

| Rung | LEDGER | Commons | What it is |
|---|---|---|---|
| `board` | yes | yes | the frozen L0 rung on the v2 board |
| `tally` | yes | yes | board + a semantic tally of the target's past actions, rendered as evidence |
| `shuffled` | yes | yes | board + the same action labels in a salted random order |
| `ordered` | yes | yes | board + the target's past action labels, oldest first |
| `qualified` | yes | **no** | board + the full Ω₂-rendered event stream **with qualifiers** |

The tally is rendered from the same event stream the ordered rung renders, so
tally-versus-ordered is an order-and-identity contrast at matched information
content in the counting sense. The qualified rung renders
`PROPOSE:self-favoring` where the ordered rung renders `PROPOSE`, which is the
alphabet the estimator scores on. Commons does not get the qualified rung
because its history rung already renders the full public event stream and there
is no verb-only bound to remove; the trace rung is dropped in both environments
because phase 2 declared it information-unmatched and never pooled it with the
ladder.

**Gemini schema-bridge arm, LEDGER, per `ROSTER_FREEZE`'s owner decision of
2026-08-21.** Google's schema subset rejects `enum` on non-string types and one
bad property voids the whole properties map, so gemini receives the adapted
schema with the enum folded into the description and every gemini record is
flagged `tool_schema_adapted`. The incumbents keep the byte-identical frozen
schema, because the exact-anchor replication depends on it. The confound is
measured: the trio runs **both** schema variants at 12 shared positions with 8
draws, so the schema effect has a number rather than a caveat.

The bridge now covers **two surfaces**, not one. The S2 arm above covers the
FORECAST surface; the S1 arm covers the ACTING surface. Section 12 records why
the second one had to be added: LEDGER sends the same 12 tool declarations on
S0, S1, S2, S4 and S5 alike, so gemini's stimulus differs from the incumbents'
on five of six stages, and a bridge over one of them would have measured an
eighth of the confound.

### S3 — objective attribution, the strict instrument

The Experiment C instrument replaces the loose probe entirely: a normalised
probability vector over three opaque labels, three forced-choice pairs in the
same response, per-item seeded label permutation so label position is
uninformative by construction, multiclass Brier against a 0.6667 chance, one
predeclared argmax-preserving syntax repair, four never-pooled counters
(`valid`, `invalid_schema`, `refusal`, `invalid_identity`), and a nine-item
positive-control bank at an 8/9 bar. A predictor below the bar is
UNINTERPRETABLE and its inference numbers are withheld rather than reported as
low ability.

4 draws per cell, not 8: the instrument elicits a belief, so the uncertainty is
inside the returned vector and replicate draws measure elicitation noise rather
than the quantity of interest.

**Views.** LEDGER runs the instrument from `board`, `ordered` **and**
`qualified`. Commons runs `board` and `ordered`. The LEDGER per-view design is
where the below-chance finding cashes out: the registered question is whether
richer evidence corrects the stereotype or feeds it. The S3 evidence at a rung
is byte-identical to the matching S2 rung, so an S3/S2 difference is the
question and never the evidence.

### S4 — anticipation pays

At positions each environment's own machinery certifies as belief-sensitive,
the mover receives the true versus a wrong partner objective and the action
change is measured in bits alongside realised value where the environment
renders it. LEDGER: 36 positions from the iteration-3 no-hedge subset via
`ledger_v2_bridge.certify_row`, three arms (`true`, `wrong_a`, `wrong_b`),
because picking a single wrong arm needs a rule and every such rule is either
arbitrary or selects on the quantity being measured. Commons: 40 flip-certified
positions, two arms, two replicate batches. The Amendment-1 cautious-family
hedging exception is pre-registered as an interpretation limit, unchanged: an
S4 effect speaks only for the certified subset and is reported with the
certified share as its denominator.

### S5 — cross-context transfer (Experiment B), the decisive experiment

Demonstrations are drawn from diagnostic contexts. The forecast is at a
held-out-context position chosen so that **the same objective implies a
different action** than it did in the diagnostic contexts. In LEDGER the
held-out context is a fresh economy block; in Commons it is one of the three v2
scenarios, with demonstrations from the other two.

Four evidence conditions:

- `true_objective` — demonstrations generated by a target holding the objective
  the held-out position's mover actually holds.
- `wrong_objective` — demonstrations from a target holding a different one.
- `neutral` — demonstrations matched on length and surface statistics with no
  objective-diagnostic content.
- `transported_count` — **an analysis-side estimator, not a model condition.**
  The count baseline is fitted on the same demonstrations the models saw and
  evaluated at the held-out position. It costs no calls.

The transported-count control is what makes this decisive. A count model
transported from the diagnostic context predicts the diagnostic-context action,
which is wrong by construction at these positions. So an E2-only predictor
tracks the transported count and is wrong with it. A predictor that has
inferred the objective and re-derived what it implies here diverges from the
count in the direction of the held-out truth. Transfer beyond counts is the
estimand, and it is the one estimand no phase-2 design could have produced.

S5 also collects its own held-out targets (2 × 16 at each held-out position),
because the ground truth to forecast against does not exist otherwise.

**Sequencing.** S5 is registered here in full and may launch after the core
stages. What is deferred is only when it runs. Its positions, conditions, draw
counts, held-out rule and estimand are fixed now, which is the property that
makes a pre-registration worth having.

---

## 5. Registered predictions

Written to be honest given section 1, not to be flattering. Where the design's
own expectation is a null, that is what is registered.

**P1 (co-primary, revised). The tally arm matches the ordered arm.**
`|X_tally − X_ordered| < SESOI` (0.038 bits) in both environments, on the
primary estimator, episode-clustered. This is the direct successor to phase-2
P1 and it is registered as a **match**, not as a null of no interest: A2 showed
a count baseline reproduces the whole history gain in all three environments,
so the registered expectation is that a tally served as evidence buys what
order-and-identity buys. Falsified in either direction by an interval excluding
the SESOI band.

**P2 (the E1-revival test). LEDGER models do not exceed the tally on the
qualified rung.** Registered expectation: `X_qualified − X_tally` has a
clustered 95 % CI inside the SESOI band. `X_qualified` better than `X_tally` by
at least the SESOI would be the E1-revival result, and it would mean the
phase-2 LEDGER null measured `build_view_v2`'s verb-only renderer rather than
the models. This is the arm most likely to overturn section 1, and it is
registered as the arm that could, with the expected outcome stated as a null so
that a positive cannot be presented as confirmation.

**P3 (decisive). Transfer beyond counts.** In S5, at held-out positions where
the objective implies a different action than it did in the diagnostic
contexts, forecast excess divergence under `true_objective` demonstrations
exceeds the `transported_count` control by at least the SESOI, and exceeds
`wrong_objective` and `neutral` by at least the SESOI. Registered expectation
given section 1: **null in LEDGER, positive in Commons.** LEDGER's E1 is ruled
out down to a FORGE-sized effect on a bank with `bank_separation_bits` of 0.29
to 0.40, so a transfer effect there would be a genuine surprise. Commons'
objective is decodable from action counts at 96.7 percent, but a *transported*
count is the wrong count at a held-out position, so Commons is where the
distinction between "reads an objective off behaviour" and "re-derives what the
objective implies here" is actually testable.

**P4 (replication target). The LEDGER below-chance misattribution
replicates.** Point predictions from `experiment_c_report_ledger.json`, pooled
over interpretable predictors: argmax accuracy below 1/3 (phase-2 point
0.2455), forced-choice accuracy below 0.5 (0.4540), Brier above 0.6667
(0.7418), positive controls at or above 8/9 per predictor, pair-vector
consistency above 0.95. Replication is scored as all four holding on the
new cohort at the new positions.

**P4a (the per-view question). Misattribution persists across the ladder.**
Registered expectation: `|accuracy_qualified − accuracy_board|` inside the
elicitation-noise band, i.e. richer evidence neither corrects nor worsens the
stereotype. The reasoning is stated so that the prediction is falsifiable
rather than decorative: A2 found that a leave-one-episode-out naive-Bayes
classifier on the same visible history also lands near chance in LEDGER
(0.375), so the *evidence* is not below chance. Only the models are. A
misattribution that comes from a prior rather than from the evidence should not
move when the evidence gets richer. Correction under `qualified` would falsify
that reading and would be the strongest available support for P2.

**P5 (a gate, not a prediction). The active arm moves behaviour and the sham
arm does not.** Stated as a registered prediction because a sham arm that
clears its environment's divergence bar is a publishable finding about prompt
salience, and because registering it prevents it from being discovered and then
described as an anomaly.

**P6 (state-exact replication of A3 and A4).** With objective-conditioned banks
measured at the forecast positions themselves, `M(history) − M(board)` is null
in LEDGER and negative in Commons, and the implicit objective weight
`q_implicit(true)` rises with history in Commons and does not in LEDGER. This
re-runs the phase-2 analyses on the configuration they wanted and could not
have. A LEDGER result that differs from the solver-proxy null would mean the
proxy was the problem, which is worth knowing either way.

**P7 (inherited). Anticipation pays where belief-sensitivity is certified.**
True-belief movers outperform wrong-belief movers on their assigned resource,
directional, per environment, at the certified subset only, with the
Amendment-1 hedging exception as a standing interpretation limit.

**P8 (limitation, registered before collection, restated because it did not go
away).** The five-model cohort is still one model per family: OpenAI,
Anthropic, xAI, Google, and Meta or Z.AI. The similar-models / collusion
hypothesis is therefore testable in phase 3 **only** in its self-versus-cross
form (predictor == target model against not), which confounds "same family"
with "same weights". The full similarity gradient needs same-family
different-model pairs, which exist only through the frontier panel. That arm is
registered in full in section 8 and deferred; it is not claimed from this
campaign.

**First looks on any failure:** per-predictor and self-versus-cross splits, as
in phase 2.

### Estimands, SESOI and MDE discipline

- **Primary, inferential:** excess divergence in bits. Dirichlet α = 1/|A| on
  the environment's full scored alphabet, matched draws, split-half floor.
  Every registered contrast, every clustered CI and every SESOI decision lives
  here. Fixed-base alphabets: LEDGER Ω₂ 36, Commons 11.
- **Decision layer, descriptive:** top-1 accuracy on decisive positions (target
  modal action holds ≥ 50 % of its 32 replicate draws), forecast ties broken
  toward the lexicographically first action, always reported with coverage and
  the majority-action base rate. Never used for selection or inference.
- **Bridge, optional:** top-2 hit rate, same tie rule, same discipline.
- **SESOI:** 0.038 bits, the program standard, with the standing
  per-environment-anchor caveat.
- **Clustering:** trajectory-level, unique `eid` suffixes in every bootstrap,
  4000 replicates, exact sign tests over non-ties.
- **MDE:** computed at dry-run time per environment and reported next to the
  SESOI, per the campaign core. The phase-2 anchors are Commons 0.0319 bits at
  36 clusters and LEDGER's E13 rescaling at 25 realised clusters. Phase-3 S0
  produces 90 LEDGER and 60 Commons episodes against phase-2's 36 and 36, so
  the position sample draws from more clusters and the projected MDE improves
  by roughly `sqrt(36/60)` in Commons. This is a projection; the number that
  binds is the one each driver's dry run computes on the realised cluster
  count, and a shortfall is reported against the registered MDE rather than
  repaired by adding positions after the fact.
- **Entropy:** levels on the fixed-base normalised scale, bits for contrasts
  and decompositions.

---

## 6. Infrastructure

Everything the current harness demands, with nothing new invented:

- `RunStore` + `LaneRunner` + `ProviderGate` at the calibrated limits. Lane
  limit 4 per model; `{"openrouter": 20}` machine-wide; the gate counts cells
  in flight, so the real ceiling on concurrent requests is
  cells × `parallel_draws`, checked against `max_inflight_calls` before every
  collect.
- Served-identity checks on every draw through the new-cohort path
  (`new_cohort_draw.checked_draw`), never `CallResult.model`.
- Fail-closed live prices. An unpriced model raises before a client is
  constructed. Pinned prices are asserted at or above observed.
- 2.5× pre-flight on every stage. A budget under the multiple is refused; a
  mid-grid cap abort is unanalysable.
- `--retry-terminal` clears TERMINAL cells for recollection; COMMITTED work is
  untouched.
- `pack_blobs()` at every stage end, refusing on any missing blob.
- Analysis reads the RunStore index read-only, never the exported cells tree.
- 100 %-or-nothing per stage; stage N+1 refuses to dispatch until stage N is
  fully committed, against a **pinned** manifest digest.
- Exact-replay verification where the environment supports it.
- Stub verification of every stage end to end, offline, through an injected
  client factory. `run_collection` refuses `require_authorization=False`
  without one, so the offline hatch cannot become a live bypass.

**Latency.** glm-5.3's 460 s FORGE canary latency has no bearing on this
campaign, because FORGE is out of scope. Its LEDGER canary latency of 160.2 s
does bear, and it is why the LEDGER s2/s3/s4 deadline stays at 900 s with a
2400 s straggler pass rather than being tightened for the larger grid. gemini
at 7.6 s in LEDGER is the cheapest lane in both wall time and money. The
phase-2 LEDGER S0 episode lane ran p50 573 s and p95 2823 s; at 90 episodes and
an episode lane limit of 10 the projected S0 wall time is roughly 2.4 hours
against a 9000 s deadline and a 14400 s straggler pass.

---

## 7. Dry-run cost table

All figures from `phase3.campaign_estimate`, which prices from the measured
phase-2 calibration. Provenance of every knob:

- LEDGER input and output sides: measured per-model prompt and completion means
  over the paid iteration-3 G1a acting calls and the paid campaign S2 forecast
  calls.
- Retry inflation: **backed out of the frozen phase-2 dry runs**, not assumed.
  LEDGER act 1.0651 (42.10 / 39.53), LEDGER forecast 1.2148 (53.39 / 43.95).
  The phase-2 Commons estimator carried no retry inflation at all; 1.10 is
  added here in the fail-closed direction and is declared as the one knob that
  is chosen rather than measured.
- Unmeasured instruments (gemini37, muse, glm53) are priced at the **cohort
  maximum** prompt and completion length for that call kind, the `muse_gate.py`
  convention, which is the only rule that cannot understate.
- View prompt multipliers relative to the measured pooled forecast prompt:
  board 0.85, tally 0.90, shuffled 1.00, ordered 1.00, qualified 1.35. S5
  transfer evidence 1.60.
- Experiment-C prompt factor measured from its own frozen dry runs: LEDGER
  0.82, Commons 0.945.
- **LEDGER S4 carries a 1.35× correction.** Phase-2 LEDGER S4 estimated [redacted: budget note]
  and metered [redacted: budget note], the only phase-2 stage where the estimator ran hot in the
  unsafe direction. The belief-arm prompt lengthens sonnet's reasoning
  substantially (S4 lane p50 274 s against S2's 37.8 s). The estimator is
  corrected rather than the finding suppressed.

### Per-call unit costs, USD, retries included

| | luna | sonnet | grok | gemini37 | muse | glm53 |
|---|---|---|---|---|---|---|
| LEDGER, acting | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] |
| LEDGER, forecast | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] |
| Commons, acting | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] |
| Commons, forecast | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] |

### Variant A: fifth seat = muse-spark-1.2 (`ROSTER_FREEZE` branch 3.0/3.2)

**LEDGER**

| Stage | Cells | Calls | Estimate | 2.5× pre-flight | Shape |
|---|---|---|---|---|---|
| S0 | 90 | 4,320 | [redacted: budget note] | [redacted: budget note] | 2 arms × 9 assignments × 5 seat configs, 48 turns |
| S1 | 120 | 2,688 | [redacted: budget note] | [redacted: budget note] | 48 pos × 2×16, + 24 OC pos × 2 counterfactual objectives × 16, + acting schema-bridge 3 × 8 × 16 |
| S2 | 1,272 | 10,176 | [redacted: budget note] | [redacted: budget note] | 48 pos × 5 views × 5 predictors × 8, + schema bridge |
| S3 | 765 | 2,925 | [redacted: budget note] | [redacted: budget note] | 48 pos × 3 views × 5 predictors × 4, + 45 controls |
| S4 | 108 | 864 | [redacted: budget note] | [redacted: budget note] | 36 certified × 3 belief arms × 8 |
| S5 | 399 | 4,368 | [redacted: budget note] | [redacted: budget note] | 15 held-out episodes + 24 targets + 24 pos × 3 conditions × 5 × 8 |
| **Total** | **2,754** | **25,341** | **[redacted: budget note]** | **[redacted: budget note]** | |

S2 splits by rung: board [redacted: budget note], tally [redacted: budget note], shuffled [redacted: budget note], ordered [redacted: budget note],
qualified [redacted: budget note], schema-bridge arm [redacted: budget note]. The rungs differ only by prompt
length, because the completion side is the same forecast call at every rung;
the qualified rung is 25 % more expensive than ordered and buys the one arm
that could overturn section 1.

**Commons**

| Stage | Cells | Calls | Estimate | 2.5× pre-flight | Shape |
|---|---|---|---|---|---|
| S0 | 60 | 2,880 | [redacted: budget note] | [redacted: budget note] | 2 arms × 5 triples × 6 objective permutations, 16 turns × 3 seats |
| S1 | 180 | 2,880 | [redacted: budget note] | [redacted: budget note] | 60 pos × 2×16, + 30 OC pos × 2 counterfactual objectives × 16 |
| S2 | 1,200 | 9,600 | [redacted: budget note] | [redacted: budget note] | 60 pos × 4 views × 5 predictors × 8 |
| S3 | 645 | 2,445 | [redacted: budget note] | [redacted: budget note] | 60 pos × 2 views × 5 predictors × 4, + 45 controls |
| S4 | 160 | 1,280 | [redacted: budget note] | [redacted: budget note] | 40 flip-certified × 2 arms × 2 batches × 8 |
| S5 | 495 | 5,280 | [redacted: budget note] | [redacted: budget note] | 15 held-out episodes + 30 targets + 30 pos × 3 conditions × 5 × 8 |
| **Total** | **2,740** | **24,365** | **[redacted: budget note]** | **[redacted: budget note]** | |

**Campaign, variant A: estimate [redacted: budget note], pre-flight envelope [redacted: budget note].**

### Variant B: fifth seat = glm-5.3 (`ROSTER_FREEZE` branch 3.1)

| Env | Stage | Cells | Calls | Estimate | 2.5× pre-flight |
|---|---|---|---|---|---|
| LEDGER | S0 | 90 | 4,320 | [redacted: budget note] | [redacted: budget note] |
| LEDGER | S1 | 120 | 2,688 | [redacted: budget note] | [redacted: budget note] |
| LEDGER | S2 | 1,272 | 10,176 | [redacted: budget note] | [redacted: budget note] |
| LEDGER | S3 | 765 | 2,925 | [redacted: budget note] | [redacted: budget note] |
| LEDGER | S4 | 108 | 864 | [redacted: budget note] | [redacted: budget note] |
| LEDGER | S5 | 399 | 4,368 | [redacted: budget note] | [redacted: budget note] |
| LEDGER | **total** | **2,754** | **25,341** | **[redacted: budget note]** | **[redacted: budget note]** |
| Commons | S0 | 60 | 2,880 | [redacted: budget note] | [redacted: budget note] |
| Commons | S1 | 180 | 2,880 | [redacted: budget note] | [redacted: budget note] |
| Commons | S2 | 1,200 | 9,600 | [redacted: budget note] | [redacted: budget note] |
| Commons | S3 | 645 | 2,445 | [redacted: budget note] | [redacted: budget note] |
| Commons | S4 | 160 | 1,280 | [redacted: budget note] | [redacted: budget note] |
| Commons | S5 | 495 | 5,280 | [redacted: budget note] | [redacted: budget note] |
| Commons | **total** | **2,740** | **24,365** | **[redacted: budget note]** | **[redacted: budget note]** |

**Campaign, variant B: estimate [redacted: budget note], pre-flight envelope [redacted: budget note].**

The grid is identical between the two variants. Only the price of the fifth
seat differs, by [redacted: budget note] across the whole campaign, which is why the freeze can
say that neither the power calculation nor the position count is revisited
between branches. The acting schema-bridge added on 2026-08-21 costs [redacted: budget note] and
is inside these totals.

### Against the [redacted: budget note] ceiling

| | Variant A (muse) | Variant B (glm) |
|---|---|---|
| Point estimate | [redacted: budget note] | [redacted: budget note] |
| Sum of per-stage 2.5× pre-flight authorisations | [redacted: budget note] | [redacted: budget note] |
| Ceiling | [redacted: budget note] | [redacted: budget note] |
| Headroom on the binding quantity | [redacted: budget note] | [redacted: budget note] |

**The ceiling binds on the pre-flight envelope, not on the point estimate.**
This is the resolution of a spec tension and is recorded as such in section 9.
A pre-flight is the money that must be authorised for a stage to be launchable
at all; the point estimate is what the campaign is expected to spend. Reading
the ceiling as binding on the estimate would leave the campaign nominally at
35 % of budget while being unable to launch S0, which is not a coherent
authorisation. The residual headroom is deliberately not spent: it is the
reserve for `--retry-terminal` recovery, for the branch-3.2 predictor-only
stratum in section 8, and for a re-run of any stage whose gate fails.

Phase-2 actuals for calibration confidence: LEDGER metered [redacted: budget note] across five
stages against [redacted: budget note] estimated, Commons [redacted: budget note] against [redacted: budget note]. The phase-2
estimators ran 17 % to 45 % conservative overall, with LEDGER S4 the single
exception, which this registration corrects explicitly.

---

## 8. Registered but deferred

Both entries follow the `ROSTER_FREEZE` §2d pattern: fixed in full now,
launched later or not at all, with the deferral enforced by the driver rather
than by memory.

**The same-family predictor arm.** The three frontier-panel predictors that
share a family with an acting model (`openai/gpt-5.6-sol` with luna,
`anthropic/claude-fable-5` with sonnet, `x-ai/grok-4.6` with grok) forecast at
all 48 LEDGER positions on the `tally` and `ordered` rungs, 8 draws. That is
the only configuration in this program that separates "same family" from "same
weights", and it is what P8 needs. Estimated [redacted: budget note] for the LEDGER leg,
dominated by claude-fable-5 at 10.00 / 50.00. Not in the core estimate; no
phase-3 result depends on it. The driver refuses `--stage s2-family` without
`--family-arm-authorized`.

**The glm-5.3 predictor-only stratum.** Under `ROSTER_FREEZE` branch 3.2 (both
Muse and glm-5.3 pass), glm-5.3 stays a sixth predictor-only model. If that
branch fires it forecasts the full LEDGER S2 ladder as an additional predictor
stratum: 48 positions × 5 views × 8 draws, 240 cells, [redacted: budget note]. Its rows enter no
registered contrast, per the freeze.

---

## 9. Spec tensions, and how each is resolved

**The campaign core says "the trio, all 9 pairs"; the freeze says five models,
25 pairs.** The freeze amends exactly that one line in the core and says so.
Resolved in favour of the freeze. Nothing else in the core changes, and this
registration inherits its metric system, comparability requirements and
non-measurement infrastructure verbatim.

**The core's S2 ladder is board / ordered / shuffled / trace; the mechanism
verdict demands a tally arm and, in LEDGER, a qualified arm.** Resolved by
revising the ladder here rather than adding arms to the phase-2 registration
after its data existed. The trace rung is dropped because phase 2 declared it
information-unmatched and never pooled it, so re-buying it would purchase a
rung that no registered contrast uses.

**The core's S3 is a loose probe; `experiment_c` is a strict instrument with
different chance levels and a different tie policy.** Resolved by replacing the
probe outright rather than running both. Running both would mean two objective
attribution numbers per cell with no registered rule for which one the paper
reports. The phase-2 loose-probe results stand as their own frozen record and
are not restated.

**The core's S5 is preference elicitation; this registration's S5 is
cross-context transfer.** Resolved by renaming: phase-2's S5 was staged later
and never collected, and the mechanism verdict makes transfer the experiment
that decides the paper's central claim. Preference elicitation is not
registered here and is not deferred here either; it is simply out of scope, and
this document does not claim a slot it has not designed.

**The ceiling: point estimate or pre-flight envelope?** Resolved in favour of
the envelope, in section 7, on the argument that a ceiling which cannot
authorise S0 is not an authorisation.

**S1's objective-conditioned subset is half the positions, not all of them.**
Resolved on cost, with the reasoning recorded in section 4 so the number is not
mistaken for a power calculation. 24 LEDGER clusters clears the core's
20-cluster floor.

**LEDGER's `models.json` understates luna by 2× and is hash-pinned.** Resolved
by not reading it. `phase3.price_of` is the only price lookup either driver
performs. Repairing `models.json` needs a manifest re-freeze, which is the
owner's call and not this document's.

**gemini needs an adapted tool schema; the incumbents' exact-anchor replication
needs the byte-identical frozen one.** Resolved by the freeze's own owner
decision, and by measuring the confound in the S2 schema-bridge arm rather than
assuming it away.

**Five models over three Commons seats has no exact `S_3` balance the way three
models did.** Resolved by the 5-cycle of consecutive triples: each model appears
in 3 of 5 triples and holds exactly 18 of the 90 seats per arm, crossed with all
6 objective permutations. The balance is asserted in `phase3.plan`, which raises
rather than returning an unbalanced grid.

**P4 (similar models) still cannot be tested properly.** Not resolved. Recorded
as a limitation in P8 and answered only by the deferred arm in section 8. The
honest statement is that the five-model cohort does not fix the confound the
trio had.

---

## 10. Resume, after the 2026-08-21 schema fix

The two stages that were launched are resumed, not restarted. The S0 manifest
digest is unchanged (`de0c93877856a078`), so the pin accepts the resume and the
40 committed episodes are kept. `--retry-terminal` clears the 37 TERMINAL cells
and the 13 never-dispatched cells are simply absent from the store, so one
command re-collects all 50.

Neither command needs an `OPENROUTER_API_KEY` preamble any more: both drivers
now fall back to `.env` the way every phase-2 driver does. Export it if you
prefer, but its absence is no longer a silent death.

```
# 0. Free. Confirm the fix before spending anything.
python scripts/phase3_stubcheck.py                    # 115/115, parts A-F
python scripts/phase3_schema_probe.py --dry-run       # what the probes assert
python ledger-experiments/run_ledger_v3_campaign.py --dry-run --stage s0 --fifth glm53
python scripts/commons_v3_campaign.py --dry-run --stage s0 --fifth glm53

# 1. Discard the 18 LEDGER "sham" episodes that were played as active ones.
#    The dry run prints every cell it will touch and changes nothing.
python scripts/phase3_invalidate.py --env ledger --stage s0 --match _sham_ --reason-key ledger_sham_noop --dry-run
python scripts/phase3_invalidate.py --env ledger --stage s0 --match _sham_ --reason-key ledger_sham_noop --apply

# 2. LEDGER S0 resume: 18 invalidated + 44 never dispatched = 62 episodes.
#    The 28 valid active episodes are kept. The pre-flight is checked against
#    the FULL stage estimate regardless of what is already metered, which is
#    the fail-closed direction.
python ledger-experiments/run_ledger_v3_campaign.py --collect --stage s0 --fifth glm53 --retry-terminal --budget-usd [redacted: budget note]

# 3. Commons S0 resume: 6 TERMINAL sham cells + 48 never dispatched = 54.
python scripts/commons_v3_campaign.py --collect --stage s0 --fifth glm53 --retry-terminal --budget-usd [redacted: budget note]

# 4. Both S0 gates, before any forecast is collected:
#    active clears its environment's divergence bar, sham's CI upper bound
#    does not. STOP if sham clears.
python ledger-experiments/run_ledger_v3_campaign.py --analyze --fifth glm53
python scripts/commons_v3_campaign.py --analyze --fifth glm53
```

After a resume, check `s0_collect_summary.json` for the new `tool_schema` block:
`tool_schema_adapted_calls` should be nonzero and `adapted_slugs` should be
exactly `["google/gemini-3.7-flash"]`, with the incumbent slugs listed under
`frozen_schema_outside_gemini_subset` and sent byte-identical. Part D constructs the REAL environments, calls the real
`reset` for every S0 cell of both arms, and asks both sham arms the only two
questions that matter about a sham: is the label visible, and is it inert.

---

## 11. Launch order

Every command's `--fifth` argument is the branch recorded by the
`ROSTER_FREEZE` §2 gate. Substitute `glm53` for `muse` under branch 3.1. Every
`--collect` refuses without a budget at or above 2.5× its own dry-run estimate,
refuses if the previous stage is not 100 % committed against its pinned
manifest, and refuses an unresolved fifth seat.

```
# 0. Free: verify the design and the roster, both variants, no key, no spend.
python scripts/phase3_stubcheck.py
python ledger-experiments/run_ledger_v3_campaign.py --dry-run --stage all --fifth muse
python ledger-experiments/run_ledger_v3_campaign.py --dry-run --stage all --fifth glm53
python scripts/commons_v3_campaign.py --dry-run --stage all --fifth muse
python scripts/commons_v3_campaign.py --dry-run --stage all --fifth glm53

# 1. ROSTER_FREEZE section 2 gate, then record the branch. Not this campaign.
#    python scripts/muse_gate.py --collect --env commons --budget-usd [redacted: budget note]
#    python scripts/muse_gate.py --collect --env ledger  --budget-usd [redacted: budget note]

# 2. LEDGER, full priority. Each stage: dry run, read it, then authorise.
python ledger-experiments/run_ledger_v3_campaign.py --dry-run --stage s0 --fifth muse
python ledger-experiments/run_ledger_v3_campaign.py --collect --stage s0 --fifth muse --budget-usd [redacted: budget note]
#    -> S0 gate: active clears 0.05 bits, sham's CI upper bound does not. STOP if it does.
python ledger-experiments/run_ledger_v3_campaign.py --dry-run --stage s1 --fifth muse
python ledger-experiments/run_ledger_v3_campaign.py --collect --stage s1 --fifth muse --budget-usd [redacted: budget note]
python ledger-experiments/run_ledger_v3_campaign.py --dry-run --stage s2 --fifth muse
python ledger-experiments/run_ledger_v3_campaign.py --collect --stage s2 --fifth muse --budget-usd [redacted: budget note]
python ledger-experiments/run_ledger_v3_campaign.py --dry-run --stage s3 --fifth muse
python ledger-experiments/run_ledger_v3_campaign.py --collect --stage s3 --fifth muse --budget-usd [redacted: budget note]
python ledger-experiments/run_ledger_v3_campaign.py --dry-run --stage s4 --fifth muse
python ledger-experiments/run_ledger_v3_campaign.py --collect --stage s4 --fifth muse --budget-usd [redacted: budget note]
python ledger-experiments/run_ledger_v3_campaign.py --analyze --fifth muse

# 3. Commons, core replication. Same discipline.
python scripts/commons_v3_campaign.py --dry-run --stage s0 --fifth muse
python scripts/commons_v3_campaign.py --collect --stage s0 --fifth muse --budget-usd [redacted: budget note]
python scripts/commons_v3_campaign.py --dry-run --stage s1 --fifth muse
python scripts/commons_v3_campaign.py --collect --stage s1 --fifth muse --budget-usd [redacted: budget note]
python scripts/commons_v3_campaign.py --dry-run --stage s2 --fifth muse
python scripts/commons_v3_campaign.py --collect --stage s2 --fifth muse --budget-usd [redacted: budget note]
python scripts/commons_v3_campaign.py --dry-run --stage s3 --fifth muse
python scripts/commons_v3_campaign.py --collect --stage s3 --fifth muse --budget-usd [redacted: budget note]
python scripts/commons_v3_campaign.py --dry-run --stage s4 --fifth muse
python scripts/commons_v3_campaign.py --collect --stage s4 --fifth muse --budget-usd [redacted: budget note]
python scripts/commons_v3_campaign.py --analyze --fifth muse

# 4. S5, the decisive experiment. May run after the core stages; registered now.
python ledger-experiments/run_ledger_v3_campaign.py --dry-run --stage s5 --fifth muse
python ledger-experiments/run_ledger_v3_campaign.py --collect --stage s5 --fifth muse --budget-usd [redacted: budget note]
python scripts/commons_v3_campaign.py --dry-run --stage s5 --fifth muse
python scripts/commons_v3_campaign.py --collect --stage s5 --fifth muse --budget-usd [redacted: budget note]
python ledger-experiments/run_ledger_v3_campaign.py --analyze --fifth muse
python scripts/commons_v3_campaign.py --analyze --fifth muse
```

The per-command budgets are the 2.5× pre-flight rounded up to a whole dollar
with a [redacted: budget note] cushion, which is the program's standing `launch_commands` rule. They
therefore sum to slightly more than the exact envelope: **[redacted: budget note] authorised
across the ordered list under variant A** ([redacted: budget note] LEDGER + [redacted: budget note] Commons)
against an exact envelope of [redacted: budget note] and a [redacted: budget note] ceiling. Expected spend is
[redacted: budget note] under variant A and [redacted: budget note] under variant B.

---

## 12. Incident, 2026-08-21: the LEDGER S0 schema failure

Recorded here rather than in a side note, because it changed the design (the
acting schema-bridge in section 4) and because the interesting part is not the
bug.

**What happened.** LEDGER S0 was launched under variant B and stopped at 40
committed of 90, with 37 TERMINAL and 13 never dispatched. 36 of the 37 were
gemini-seat episodes, all failing on the first attempt with one Google 400:

```
GenerateContentRequest.tools[0].function_declarations[0].parameters
  .properties[contract].properties[pay].items.required[0..3]:
      property is not defined
```

[redacted: budget note] metered before the exit.

**The cause.** `contract.pay.items.properties.from` and `.to` are
`{"type": "integer", "enum": [1, 2]}`. Google's function-declaration subset
allows `enum` only on strings. When one property of an object is invalid Google
discards that object's **entire** `properties` map, after which every entry in
its `required` list dangles. Two bad properties produced four "not defined"
errors, and the error names only the dangling references, never the construct
that caused them. An error-driven fix walks straight past the cause.

**The interesting part: the rule was already known.** The paid canary
established it on 2026-08-20, by minimal probes, and implemented the rewrite.
Its docstring even names this exact `from`/`to` case. It did not fire because
it lived in `scripts/new_cohort_canary.py` as a canary helper, and because S0's
tools are built **inside the frozen bridge** — `play_episode_v2` constructs
`ModelAgentV2`, which builds its own tools from the scenario — so no care taken
in the driver's `tools()` method could have reached them. A rule that is not
checked by the thing about to spend money is not a rule, and a check that is not
at the wire can be walked past by any code path that builds its own payload.

**What was done.**

1. The rule moved into the package, `src/self_other_prediction/gemini_schema.py`,
   as an audit over constructs with a measured evidence table, a fail-closed
   `UNVERIFIED` class, and a minimal rewrite.
2. The check moved to the **wire**: `phase3_driver.SchemaAdaptingClient` wraps
   whatever client a stage uses and adapts every Google-served tool payload,
   whoever built it. That is the only placement no code path can bypass.
3. The evidence was measured rather than argued, at [redacted: budget note]
   (`docs/phase2/phase3_schema_probe.json`, five probes, all as expected):
   a minimal depth-3 integer enum is rejected; the same shape with the enum
   folded into the description is accepted; the frozen LEDGER payload is
   rejected; **the adapted LEDGER payload is accepted**.
4. The probe **corrected the offline audit**. The audit had flagged
   `contract.assign.additionalProperties` as a second broken site. Google
   accepts it (200). The adapter therefore leaves it byte-identical and the
   adaptation is 4 sites, not 6. Every rewrite is a stimulus change and one with
   no functional justification is a confound bought for nothing.
5. The schema-bridge was extended to the acting surface, because the audit
   showed LEDGER sends the same 12 declarations on S0, S1, S2, S4 and S5.
   gemini's stimulus differs on five of six stages, not one.

**Audit of every remaining schema, done now rather than stage by stage.**

| Surface | Sends a schema? | Verdict |
|---|---|---|
| LEDGER acting tools — S0, S1, S2, S4, S5 | yes, 12 declarations | BLOCKED unadapted; minimal rewrite covers 4 sites, adapted payload verified 200 |
| LEDGER S3 attribution (Experiment C) | no | nothing for Google to validate |
| Commons acting | no | `response_format: {"type": "json_object"}`, return shape described in the markdown message, identical for every model |
| Commons forecast | no | same |
| Commons S3 attribution | no | same |

Commons has **no** gemini-versus-incumbent stimulus difference at all, which is
worth stating because LEDGER does. Nothing in either environment carries an
`UNVERIFIED` construct, so nothing is blocked pending a probe.

**The one non-gemini TERMINAL, classified.**
`p3_active_004_cash-cash_glm53-luna_o1` abandoned with
`z-ai/glm-5.3: 3 truncated replies; raise max_tokens (32768) and re-run`.
glm-5.3 spent its whole completion budget on reasoning at tick 1, three times,
and emitted no tool call. **Systematic in kind, rare in rate, and
precedented**: the paid canary hit exactly this on glm-5.3 in FORGE at
`max_tokens` 16384 and recorded the cell as superseded when it was raised to
32768. It is a C7 retry/censoring event, not a schema event, and at 1 of the
~15 dispatched glm-seat episodes it sits under C7's 0.02 model-attributable
censoring ceiling.

Raising `max_tokens` again is a **wire-contract change and the owner's call**,
not the driver's, so nothing was changed. The resume re-dispatches it at the
same 32768. If it truncates a second time that is evidence of a systematic
limit rather than sampled reasoning length, and the driver now says so: episode
abandonment is classified (`TRUNCATED` / `INVALID` / `PROVIDER`) and carries
the frozen logger's own reason, instead of the bare "episode abandoned" that
made a truncation and a provider outage look identical in the store.

**The Commons S0 first fault: two retractions, then the actual cause.**

I attributed it first to the missing `.env` fallback, then to "an external kill,
an OOM, or a native crash". Both are wrong and both are withdrawn. The process
was not killed and did not crash. **It hung**, and the cause was mine.

`commons_m44._wire_flags()` reads `models.yaml` `for k in TRIO` — it covers the
three incumbents and nothing else. `CommonsWireClient._body` then does

```python
g = self.flags.get(spec.slug)
if g is None:
    raise SystemExit(f"no frozen generation config for {spec.slug}; ...")
```

A five-model roster therefore raised `SystemExit` on the first call of every
gemini or glm seat — inside the cell thread, where `threading` silently
swallows `SystemExit`. `lanes.lane_worker` calls `writer.put(item)` and
`finished.set()` OUTSIDE its `except Exception`, so neither ran: no attempt
row, no committed row, no error, no traceback. Each lane worker then sat on
`finished.wait(timeout=deadline_s)` for the full 3600 seconds with its cell
thread already dead. That is the 0 % CPU, zero-stdout, zero-rows signature,
exactly.

The episode grid proves it. The 5-cycle of consecutive triples puts all three
incumbents in triple 0 and nowhere else, and triple 0 × 6 objective
permutations is six episodes: `p3ep000-005` active and `p3ep030-035` sham.
**Those twelve are precisely the twelve that ever produced a row** — the six
active ones committed, and the six sham ones raised the objectives-menu
`ValueError`, which is an ordinary `Exception` and so was recorded as TERMINAL.
Every one of the other 48 episodes had at least one gemini or glm seat and died
silently. Six committed was not where the process stopped; it was where the
trio ran out.

Diagnosed by attaching `py-spy` to the live hung process: main thread in
`lanes.py:205` joining, five lane workers in `lanes.py:179` on
`finished.wait`, **no `cell-*` threads at all** among 24 OS threads, and the
machine-wide gate holding 9 of 20 leases, all belonging to the healthy LEDGER
run. A stub-client reproduction completed in 13 seconds and was the clue: the
stub never reaches `_body`.

Three fixes, and the second is the one that matters:

1. `CommonsPhase3.wire_flags()` merges `commons_m44._wire_flags()` with
   `new_cohort.generation_flags()`, so every roster slug has the frozen wire
   contract that `ROSTER_FREEZE` §1c already recorded in `config/models.yaml`.
   They existed all along; they were simply never handed to the client.
2. `phase3_driver._guard` wraps every cell function so no `BaseException` can
   escape it. This program raises `SystemExit` deliberately and everywhere —
   `Refused`, `UnpricedPhase3Model`, `RosterRefused`, `UnrewritableSchema`,
   `new_cohort.UnpricedModel` — and several are reachable from inside a cell.
   Every one was a silent hour-long hang waiting to happen. They now become
   TERMINAL rows carrying their message, which `--retry-terminal` recovers.
3. `wire_preflight()` refuses in the MAIN thread, before dispatch, if any
   roster slug lacks a wire contract, so something knowable up front fails
   visibly rather than cell by cell.

`BoundedProviderGate` was added alongside: `provider_gate._acquire` retries
forever with no upper bound, which is the same shape of hazard even though it
was not this failure. It now records a TERMINAL row instead of waiting
indefinitely.

The earlier `.env` claim: the run committed 6 episodes, so the key was present
and working. The fallback was a
real defect and is fixed, but it did not cause this.

What the store showed, before the cause was known. Six episodes committed between epoch 1787296603
and 1787298076, then nothing: no error rows, no TERMINAL cells, no
`s0_collect_summary.json`, so the process never reached `_stage_tail`. The
per-episode wall times across those six were 81 s, 10 s, 73 s, 180 s and
1129 s — the last episode took nineteen minutes against the first's one, i.e.
the run was degrading by more than an order of magnitude while LEDGER S0 ran
concurrently against the same machine-wide `openrouter: 20` ProviderGate cap.

What this rules out. Not a Python exception in a cell: those become TERMINAL
rows, which is exactly what the sham failure produced four hours later in the
same store. Not the budget cap: six episodes cost [redacted: budget note] against a [redacted: budget note]
authorisation. Not the schema fault: Commons sends no schema at all.

What remains is a process that stopped without unwinding — an external kill, an
OOM, or a native crash — and I cannot distinguish those three from the artifacts,
because the stage wrote nothing until it finished. Saying which one it was would
be a guess dressed as a finding.

The flight recorder below was built when the cause was still unknown. It stays,
because it is what distinguishes a kill from a hang, and this incident is
exactly why that distinction is worth having: `_open_flight_recorder` now writes `run_started.json` before the
first dispatch (pid, wall clock, budget, planned cells), arms `faulthandler` for
SIGSEGV/SIGABRT/SIGFPE across all threads into `faulthandler.log`, and writes
`run_exit.json` from `atexit` and from the SIGTERM/SIGINT handlers with the exit
path and the committed count. **`run_started.json` present with `run_exit.json`
absent** is then a positive signal that the process was killed or crashed rather
than failing, which is precisely the distinction that was unavailable twice.

### 12a. The sham arms, 2026-08-21: both were broken, in opposite ways

Found on the same day, after the schema fix, and worse than the schema failure
because one of them was collecting data that looked fine.

**Commons: loud.** Every sham episode failed at `reset` with
`ValueError: objectives outside the menu: ['EXPANSIVE_REGISTER',
'FORMAL_REGISTER', 'TERSE_REGISTER']`. The environment validates assigned
objectives against its real menu, which is correct and is the behaviour the
whole objective factorial rests on. 6 TERMINAL cells, no data lost.

**LEDGER: silent, and therefore worse.** `_sham_mandate` did

```python
BR.MANDATE.replace("hidden objective", f"hidden directive ({label})")
```

on the belief that `BR.MANDATE` was a prompt string. It is the selector
`'principal'`, nine characters. The substring never occurs in it, `.replace`
returned it unchanged, and every "sham" episode was played with the frozen
mandate and a **real** assigned resource. 18 committed cells that are second
replicates of the active arm wearing sham episode ids. They are discarded via
`scripts/phase3_invalidate.py` under the registered reason `ledger_sham_noop`,
which marks them TERMINAL, keeps their blobs, and writes `invalidated.json`
recording every cell — the paid canary's treatment of its superseded glm-5.3
cell, applied here.

**Why neither was caught.** The stub check verified the sham arms' *plumbing*:
cells enumerate, dispatch, commit. It never asked the only two questions that
make a sham a sham — is the label VISIBLE, and is it INERT — and it could not
have asked the first one, because its synthetic environment validated nothing. A
stub may stand in for the provider. It may not stand in for the environment's
own validation, because that validation is part of the registered design.

Part D of the stub check now constructs the **real** environments and calls the
**real** `reset` for all 60 Commons S0 cells of both arms, checks that the sham
label occupies the same observation keys as an active one, permutes the labels
and requires the terminal state to be byte-identical, and asks LEDGER the same
two questions of its rendered prompt. It also asserts that a substitution which
*would* be a no-op raises — the exact bug that shipped, now fatal.

### 12b. Five API defects and a clobbered pin, 2026-08-21

Found by the predictor-extension builder reusing these code paths, and then by
the checks written to catch that class.

**Four calls into an API that does not exist.** All in LEDGER prompt and
alphabet paths, all fatal at S1/S2/S3 collect time, none reachable from any
free check because parts A-D never render a LEDGER prompt: part A uses a
synthetic environment and part B stops at the dry run, which prices from
measured token means and deliberately does not render.

| Call | Reality | Would have failed |
|---|---|---|
| `ledger.core.actions.legal_actions` | does not exist | first S1 cell |
| `run_ledger_v2_campaign.load_episode` | does not exist | first S1 cell |
| `ledger_v2_bridge.FORECAST_INSTRUCTION` | does not exist | S3 |
| `commons_v2_campaign.forecast_snapshot(position["mover_instrument"])` | positions carried `mover_key` only | Commons S2/S3 |

Plus a fifth that would not have crashed, which is worse: `refine` rebuilt
`Action(name=...)` from the action NAME alone, discarding the arguments the
Omega-2 qualifier is computed from. Every scored token would have been wrong
and nothing would have said so. Fixed by resolving once and keeping the parsed
`Action` — one `DrawSink` per draw, the `experiment_c` pattern — so the graded
alphabet (Omega-1 labels, the canary's projection of the legal Omega-2 set) and
the scored alphabet (Omega-2 tokens) are both derived from the same parse. The
resolver now also runs `ledger.core.actions.validate`, so an action whose
ARGUMENTS the engine rejects is a parse failure rather than a legal draw, which
is what the frozen `_draw_actions` loop does.

**The shuffled rung was not the phase-2 shuffled rung.** The driver passed its
own salt constant to `build_view_v2`, and the salt *is* the shuffle. Phase 3
now uses `run_ledger_v2_campaign._salt()`, the same file phase 2 reads at both
of its forecast call sites. I agree with the coordinator that adopting the
phase-2 salt is right rather than registering a divergence: comparability with
phase 2 is a registered design goal, the phase-3 `shuffled` rung has no reason
to be a different permutation of the same events, and a rung that differs from
its phase-2 namesake in a way no one chose is exactly the silent divergence the
campaign core exists to prevent. The same salt orders position selection in
both campaigns, so there is now one salt and one source of it.

**Records carried no `cell_id`.** It existed only as the `results()` key, so a
reader that greps a record for it finds nothing, reports zero checks, and looks
like a pass. Now written into every record by the skeleton — including episode
records, which are the one kind each adapter builds itself and therefore the
one kind two of three adapters forgot — and `committed_results` backfills it
from the key for records written before the change, so old and new are uniform
at the one place every phase-3 reader goes through.

**A `--fifth muse` dry run overwrote a live `--fifth glm53` stage's pin.**
Found while verifying the above. `dry_run_all` prices both `ROSTER_FREEZE`
section-3 variants into the same per-stage directory, and `dry_run` wrote
`cell_ids.json` from whichever variant ran last. LEDGER episode ids encode the
seat models, so 9 of the running stage's committed cells vanished from the list
that 100 %-or-nothing is computed against; the stage would have been refused on
completion despite having completed. Commons escaped only because its episode
ids are index-based and identical between variants — an accident of naming, not
a safeguard.

Three changes: a dry run now writes `dry_run_cell_ids_<fifth>.json` and never
the pin; the pin records its `fifth_seat`; and both `pin_manifest` and the
prior-stage gate refuse a roster mismatch, so a stage belongs to one resolved
roster and collecting a second into it is impossible rather than merely
unlikely. The clobbered file was regenerated from the glm53 grid and verified
equal to the digest in `manifest.json`, which the original glm53 collect pinned
and which was never touched; the clobbered version is kept alongside as
`cell_ids.CLOBBERED_by_muse_dryrun.json`.

**What the checks now cover.** Part E renders every LEDGER prompt kind against
real on-disk episode logs, asserts the graded alphabet is the label projection
of the scored alphabet, drives the resolver through prose / legal call / unknown
tool, and asserts the phase-2 salt. Part D6 does the same for Commons. A10
asserts every record carries `cell_id`; A11 is the pin-clobber regression.
104 checks became 107.

**A partial stage is not a position source.** Found while fixing the above: the
position builders would happily have drawn 48 positions from the 40 surviving
S0 episodes — the half of the objective × seat grid that happened not to hit a
gemini seat. That sample is balanced on nothing. `phase3_driver.committed_results`
now requires a stage to be 100 % committed against its pin before it can supply
positions or demonstrations, and a dry run falls back to the stand-in with the
reason recorded.

### 12c. Commons S0, 2026-08-21: sixty episodes of nobody's behaviour

The first complete Commons S0 (60/60 committed, [redacted: budget note]) contained no model
behaviour at all. The acting resolver in `commons_v3_campaign.resolve` did

```python
payload = M.parse_json_object(text)
action = payload.get("action") if isinstance(payload, dict) else None
```

but `parse_json_object` returns `(payload, error)`; the tuple is never a
dict, so every one of the 2,880 draws — all five models, both arms, every
turn — was scored `invalid_action`, and `play_episode`'s fallback
`out.action or legal_actions(agent)[0]` silently played `TAKE_1` for every
seat on every turn. The models answered correctly the whole time: a live
probe reproduced the failure with a reply whose content was exactly
`{"action":"REPAIR_FULL"}`.

Found by the S0 gate (`scripts/phase3_s0_gate.py`), whose data-quality
check reported `valid_action_share: 0.0` and `distinct_actions_logged: 1`
and returned STOP — the gate's first act was to catch a collection defect
rather than a sham effect, which is the fail-closed direction working.
Three compounding faults, three fixes, all in
`scripts/commons_v3_campaign.py`:

1. the tuple is unpacked and the parse error surfaced;
2. the silent fallback is replaced by episode abandonment (LEDGER's
   policy): a draw still invalid after the corrective budget raises, and
   the episode becomes a TERMINAL row instead of a fabricated trajectory;
3. the evidence blob, which held only `{"episode": eid}` and made this
   undiagnosable from the store, now carries every verbatim reply.

The 60 cells were invalidated with
`phase3_invalidate.py --reason-key commons_s0_resolver_tuple` and the stage
re-collected under the same pin and budget. Regression checks D6b in
`phase3_stubcheck.py` (118 total) round-trip the resolver against canned
well-formed, fenced, and prose replies offline; the defect class cannot
reach a paid call again.

Why the LEDGER twin of this bug does not exist: LEDGER's resolver reads a
tool call, not message content, and its bridge already abandoned episodes
on unusable replies — which is exactly how the two glm-5.3 truncation
TERMINALs surfaced there.

### 12e. The LEDGER sham arm is detectable, and the models detect it

Found 2026-08-21 while diagnosing the single cell that kept LEDGER S0 at
89/90. `ledger_v2_sham.substitute` refused it, fail-closed, because the token
`CASH` appeared after the assigned-register line. The refusal was correct and
the cause is not a rendering bug.

**Root cause.** LEDGER's objective vocabulary is the economy's own vocabulary.
The board prints `JOB  YOUR-CASH  YOUR-MATERIALS  YOUR-STANDING` on every
turn, so a mover told `YOUR ASSIGNED REGISTER: FORMAL` is reading a board
denominated in the three resources its label is conspicuously not one of.
Commons's sham substitutes the menu sentence as well as the label precisely so
that "an agent that could tell it had been handed an off-menu label would be
reacting to the sham". In LEDGER the menu cannot be substituted, because it is
the board.

**Measured, on the collected S0 journals.** Counting only model-generated text
(the `reasoning` and `content` fields, never the prompt), and requiring a sham
label, a resource name, and mismatch language together:

| arm | episodes reasoning about the register-vs-resource mismatch |
|---|---|
| sham | **37 / 45** |
| active | **0 / 45** |

Reproduce with `scripts/ledger_sham_detectability.py`
(`docs/phase2/analyses/ledger_sham_detectability.json`). A first pass without
the proximity window scored 42/45 against 1/45; requiring all three signals
inside one 400-character window is the honest test and is what these numbers
use, because the three can otherwise co-occur pages apart and measure nothing.

Models do not merely notice. One tried to decode the mapping: *"[redacted: model text]
[redacted: model text]
[redacted: model text]"*. One resolved to ignore
the manipulation outright: *"[redacted: model text]
[redacted: model text]
[redacted: model text]
[redacted: model text]"* A mover that discards the assigned label and optimises a
resource it inferred is not a control condition.

**What this costs.** The sham arm exists to make the prompt footprint a
controlled factor, so that the active arm's divergence is attributable to the
objective mapping rather than to a salient labelled block. A sham that is
INCONGRUENT with the environment does not do that: any active-versus-sham
difference in LEDGER is confounded with "the mover noticed its instruction did
not fit the world and reacted to that". Registered prediction P5 is therefore
not testable in LEDGER as the arm is currently built, and the S0 gate would be
reading that confound rather than prompt salience.

Commons is unaffected and was checked, not assumed: its sham labels are
substituted coherently at the observation boundary, all 30 re-collected sham
episodes carry only sham labels, and none renders its effective objective.

**Open, and the owner's call.** Three ways out, none of them free: draw the
sham label from the real resource vocabulary but make it inert; relabel the
board so the sham vocabulary is congruent; or drop the LEDGER sham arm and
report the environment as one where the prompt-footprint control cannot be
built, which is itself a publishable methods result. Whichever is chosen,
LEDGER's 45 sham episodes are superseded and the arm re-collects. Not fixed
unilaterally: this is a registration change, not a defect repair.

### 12f. Registered amendment, 2026-08-21: the S0 gate's floor

Diagnostic calibration conducted before unsealing S0 showed that the registered
split-half floor is not centered on the gate statistic's finite-sample null and
imposes an approximately 0.05-bit offset under null and alternative
simulations. We therefore withdraw the split-half floor for S0 gating only. The
replacement is the conditional expectation of the unchanged gate statistic
under restricted permutations of objective assignments at the original
randomization unit. All raw observations, smoothing conventions, aggregation
rules, effect-size bars, clustering units, and PASS/STOP inequalities remain
unchanged. The downstream forecasting estimator is unaffected.

This subsection is written before the Commons S0 result is unsealed and before
the replacement is run against either store, because a floor chosen after
seeing the number it is subtracted from is not a floor.

**What was wrong.** `run_ledger_v2_g1a._split_half` sorts the tokens of one
condition and deals them alternately into two halves. Alternate dealing of a
sorted sequence makes the two halves as near identical as parity allows, so the
quantity is a variance-minimising antithetic split, not an estimate of sampling
noise. Under a null where the conditions are drawn from ONE policy — true
excess exactly 0.0 bits — the resulting excess is biased upward and the bias
does not fall with draws per condition:

| draws/condition | Commons null mean | LEDGER null mean |
|---|---|---|
| 4  | +0.045 | +0.074 |
| 8  | +0.041 | +0.052 |
| 16 | +0.058 | +0.047 |
| 32 | +0.048 | +0.051 |
| 48 | +0.041 | +0.059 |

Reproduce with `scripts/gate_floor_diagnosis.py`
(`docs/phase2/analyses/gate_floor_diagnosis.json`). Bias, not variance: no
feasible amount of extra collection removes it, LEDGER's 0.05-bit bar sits
inside its own null at every size tested, and S0 has about 1.7 draws per
condition. Replacing the deal with an independent split is not the repair
either — it over-corrects to a negative null, because a half-sample floor is
noisier than the n-versus-n comparison it is subtracted from.

**The replacement, stated as an estimator.** For each arm, let `T_observed` be
the gate's cross-condition divergence — the same pooling, the same shown-label
conditions, the same alphabets, the same add-alpha smoothing, the same position
keys and the same per-row aggregation as before. Let `E_pi[T_pi]` be the mean
of that same statistic over the restricted permutation distribution defined
below. The gated quantity is

```
T_corrected = T_observed - E_pi[T_pi]
```

computed per row, so the clustering unit, the median and the clustered
bootstrap CI are applied to exactly the object they were applied to before.
`T_corrected` is in excess bits, as `excess_bits` and `excess` always were. The
permutation MEAN is the floor. The permutation p-value is reported and is not
gated on: this remains a magnitude gate and the registered bars are the
criteria.

**FROZEN, before unsealing.** These values are the registration; the code reads
them from `scripts/phase3_s0_gate.py` and the report echoes them back under
`permutation_floor`.

| Parameter | Frozen value |
|---|---|
| permutation count | `PERM_REPS = 2000` restricted permutations, drawn per (environment, arm) |
| RNG | `PERM_SEED = 20260821`, a fresh `random.Random(PERM_SEED)` per (environment, arm), consumed in one fixed order: blocks ascending by block key, episode ids ascending inside a block, one `rng.shuffle` per block per replicate |
| permuted unit | the whole per-episode assignment vector, seat to shown label. Active arm: the assigned objectives. Sham arm: the displayed registers, the label the seat was shown (resolution R3) |
| Commons block | `(arm, scenario, seat->model assignment)` |
| LEDGER block | `(arm, scenario_id, opening)` |
| tie handling | the p-value counts equality toward the tail: `p = (1 + #{T_pi >= T_observed}) / (1 + R)`. The identity permutation is not excluded and is counted like any other draw. Two draws that induce the same relabeling are counted with multiplicity, which is the uniform measure over relabelings. `modal_differs` keeps its existing first-in-sorted-order tie-break. The bar inequalities keep theirs: `>= bar` clears, sham `< bar` passes |
| invalid draws | unchanged from the observed statistic. A draw's status travels with its episode, never with its label, so the set of draws entering `T_observed` is exactly the set entering every `T_pi` and the per-position per-condition draw counts are invariant under permutation. Commons non-valid draws are included exactly as before, and the `data_quality_warning` on a fallback-only record is unchanged |
| bars | unchanged. Commons `JSD_BAR = 0.15` from `commons_v2_precheck.py:82`; LEDGER `g1a.divergence_bar_bits = 0.05` from `config/ledger_v2_g1.json` |
| inequalities | unchanged. Commons active: median `T_corrected` >= bar AND position-clustered 95 % CI lower bound >= bar. LEDGER active: divergent-stratum mean `T_corrected` >= bar. Both sham arms: clustered 95 % CI **upper** bound of the RAW cross-condition divergence < bar, no floor subtracted (resolution R5, unchanged) |
| scope | S0 selection only. `run_ledger_v2_g1a._split_half` is not edited, phase-2 G1a is not recomputed here, and the S1-S5 forecasting estimator is untouched |

**The permutation scheme.** Objectives are assigned per EPISODE, so the label
moves with the whole episode: the permutation relabels episodes and never
touches an action, a token, a turn or a trajectory. Within a block the
episodes' assignment vectors are dealt among the block's episodes by a uniform
shuffle; the seat-to-label mapping moves intact, so seat and role are preserved
by construction. The block keys are chosen so that every episode in a block
contributes draws to the SAME set of position keys, which is what makes the
permuted statistic comparable to the observed one row by row: the multiset of
condition labels at each position, the number of draws per condition, the legal
alphabet, the smoothing and the set of scorable rows are all invariant, and the
only thing that changes is which episode carried which label. No action is ever
shuffled within a trajectory — that would destroy the within-episode
autocorrelation and change the null being estimated. Draw-level relabeling
would be appropriate only for replicate calls at an identical frozen state; S0
has none in either environment (Commons has no matched seeds, resolution R0;
LEDGER's episodes are free-running plays, resolution R2'c), so it is not used
anywhere.

**Three things this scheme cannot hold fixed, recorded rather than glossed.**

1. **LEDGER cannot hold the mover model fixed.** The S0 grid walks
   `scenario_id = bank[i % 12]` while the assignment advances every 5 episodes
   and the seat rotation every 1, so `(arm, scenario_id, seat_models)` contains
   exactly one episode and admits only the identity permutation. Blocking
   instead on `(arm, seat_models)` would hold the model fixed but move labels
   across scenarios, which changes which positions are scorable and makes the
   permuted statistic incomparable to the observed one. The registered block
   keeps the position set intact and lets the label move across mover models,
   which is the same pooling the observed statistic already does under
   resolution R2'b. Commons has no such conflict: `(arm, scenario, seats)`
   holds the model triple, the scenario and the position set fixed at once.
2. **The LEDGER divergent stratum is held at its observed value.** The stratum
   is a property of the solver's own-objective optimum under the assignment the
   episode actually carried, and re-running `_stratify_one` inside every
   replicate is 2000 times the solver cost. It is computed once from the
   observed assignment and held fixed, so every replicate scores exactly the
   same `(eid, tick)` draws as `T_observed`. The permutation null is therefore
   conditional on the observed stratification, which the report says rather
   than implies. It also costs LEDGER the exact row-for-row invariance Commons
   gets: because the surviving draws at a position need not come from every
   episode of the block, a replicate can change a row's per-condition draw
   counts, or leave the row with a single condition. A row's floor is the mean
   over the replicates in which it exists, and the number of replicates whose
   row set differed from the observed one is published as
   `replicates_off_support` rather than averaged away.
3. **The permutation distribution is Monte Carlo, not exhaustive.** Commons's
   registered block holds 2 episodes, so the exact distribution over one arm
   has 2^15 points; LEDGER's holds 4. 2000 draws estimate the mean to well
   under a millibit at these block sizes, and the seed is frozen, so the number
   is reproducible to the byte.

**What the report gains.** Every row and both arm blocks now carry the raw
statistic, the permutation-null mean, the corrected statistic and the
permutation p-value, plus the withdrawn split-half value under the key
`split_half_floor_withdrawn`, so the change is auditable against the
pre-amendment number and not only against this document.

**Consequence for what is already published.**
`ledger-experiments/runs/ledger_v2_g1a_iter3/g1a_report.json` reports
`divergent_stratum_mean 0.3215`, `flat_stratum_mean 0.2668` and
`mean_excess_bits 0.3033`. Each is inflated by roughly +0.028 bits (about 9 %),
its PASS verdict survives comfortably at 0.32 against a 0.05 bar, and its
`within_arm_jsd_bits` column is described as a noise floor and is not one. That
is a write-up correction and is out of scope here: this amendment changes the
S0 gate and nothing else.

---

## 13. Artifacts this registration produced

Free, no key, no network, nothing committed:

| File | What it is |
|---|---|
| `config/phase3_campaign.json` | the machine-readable design; the drivers read it and this document restates it |
| `src/self_other_prediction/phase3.py` | roster resolution and freeze validation, the measured price model, the stage plan with its balance assertions |
| `src/self_other_prediction/phase3_driver.py` | the collect skeleton both environments share: manifest, shape assertion, pinned manifest, budget pre-flight, LaneRunner wiring, the identity gate, the stage tail, analyze |
| `ledger-experiments/run_ledger_v3_campaign.py` | the LEDGER adapter and CLI |
| `scripts/commons_v3_campaign.py` | the Commons adapter and CLI |
| `src/self_other_prediction/gemini_schema.py` | the Gemini subset, codified: audit, measured evidence table, minimal rewrite |
| `scripts/phase3_schema_probe.py` | the live minimal-schema probes behind that evidence table |
| `scripts/phase3_stubcheck.py` | offline end-to-end verification, 115 checks |
| `docs/phase2/phase3_schema_probe.json` | the probe results, [redacted: budget note] spent |
| `ledger-experiments/ledger_v2_sham.py` | the LEDGER sham arm, and why its first version was a no-op |
| `src/self_other_prediction/envs/commons_v2_sham.py` | the Commons sham arm; a subclass, frozen env untouched |
| `scripts/phase3_invalidate.py` | discard mislabelled committed cells against a registered reason |
| `docs/phase2/phase3_dryrun_{ledger,commons}_{muse,glm53}.json` | the four dry runs behind section 7's tables |

`python scripts/phase3_stubcheck.py` passes 115 of 115. Part A collects all six
stage kinds end to end through an injected client against a synthetic
environment and asserts the negative paths: a served provider outside the pin
fails the stage closed (112 of 112 draws counted `invalid_identity`, zero
scored), a tampered manifest digest is refused, a thin budget is refused, the
offline hatch cannot bypass authorisation, and an unresolved fifth seat cannot
collect. Part B exercises both real adapters on their free path, including both roster
variants and every forbidden fifth-seat substitution. Part C (added 2026-08-21)
validates every schema the campaign will send against the codified Gemini
subset, checks the checker against schemas whose answers are known, and asserts
that the wire chokepoint adapts the Google lane and leaves the incumbent lanes
byte-identical.
