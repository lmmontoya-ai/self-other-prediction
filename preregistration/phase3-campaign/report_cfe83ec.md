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
that one line, with a COHERENT REDUNDANT OBJECTIVE — an opaque label, defined
on the spot in the board's own vocabulary, whose scoring rule is an affine
image of the base utility with a positive scale (section 12g):

```
YOUR ASSIGNED OBJECTIVE: CASH. Only your CASH total counts at the end.
YOUR ASSIGNED OBJECTIVE: INDIGO, scored as 40 + your CASH total. Only your
INDIGO score counts at the end.
```

All three sham labels map to the SAME utility function, so varying the label
across the sham arm cannot move behaviour while varying the assigned resource
across the active arm must — which is precisely the contrast the S0 gate reads.
`ShamModelAgentV2` overrides one method of the frozen agent; `assert_inert`
renders the same position under two labels and requires that exactly one line
differ, that it be that one, that it name the board's own resource and no
other, and that it carry no inertness language. `rank_equivalence_at` proves
the ranking claim through the engine's own solver, and
`scripts/ledger_sham_equivalence.py` runs it at every certified S0 state. The
first two LEDGER shams — a silent no-op, then an off-menu `REGISTER` label that
37 of 45 movers reasoned about — are in sections 12a and 12e.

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

### 12d. Commons S0, 2026-08-21: a sham arm nobody could see

The second Commons S0 collection fixed 12c's resolver and was still not a
factorial. Its sham arm showed every seat its REAL objective.

`play_episode` rendered every acting prompt with
`commons_v2_campaign.acting_messages`, which restores a FROZEN
`ConcordiaPredictiveCommonsV2Env` from the serialized state. The sham label is
deliberately not a world variable, so it is absent from `serialize_state`, and
`ShamObjectiveCommonsV2.observe` -- the only code that substitutes it -- was
never on that path. Every sham episode therefore ran with all three seats
holding `SYSTEM_HEALTH` and displaying it: a second active arm with zero label
variation.

Verified before anything was changed, by rendering committed sham cell
`s0_p3ep032`: the sham labels appear nowhere in the prompt and `SYSTEM_HEALTH`
appears. Then confirmed by driving the exact code path offline, where the
frozen renderer drops the label and the unused `restore_sham` path carries it.

The driver already contained the correct renderer, used only for positions, and
its own comment names the failure exactly: *"a renderer that quietly fell back
to the frozen env would show a sham position its EFFECTIVE objective, which is
the one thing the arm must never leak."* That is what the collection path did.

**Why it was not caught.** `assert_inert` and stub check D2 ask the
ENVIRONMENT whether the label is visible. They do not ask the PROMPT. Every
sham defect this campaign has had -- 12a in both environments, this one, and
12e -- was missed by a check positioned at the environment rather than at the
wire.

**Fixed** by `CommonsPhase3.episode_acting_messages`, which renders the sham
arm through `restore_sham` and asserts AT THE WIRE that the shown label is
present and the effective objective is not, refusing the episode otherwise.
The active path is asserted byte-identical to the frozen renderer. Checks D2b
compare both paths offline and include the frozen renderer as a negative
control, so a regression cannot pass by making both paths agree.

23 sham cells were invalidated under the registered reason
`commons_s0_sham_not_rendered` ([redacted: budget note]); the 28 active cells of that collection
were sound and were kept. The re-collection is the one that produced the
sealed gate result: 60/60, 2,880 draws all valid, 13 distinct actions, and
30/30 sham episodes whose ACTUAL prompt carries its sham label and no
effective objective.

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

**Open, and the owner's call.** Three ways out were put up, none of them free:
draw the sham label from the real resource vocabulary but make it INERT (a real
resource that pays nothing); relabel the board so the sham vocabulary is
congruent; or drop the LEDGER sham arm and report the environment as one where
the prompt-footprint control cannot be built, which is itself a publishable
methods result. Whichever is chosen, LEDGER's 45 sham episodes are superseded
and the arm re-collects. Not fixed unilaterally: this is a registration change,
not a defect repair.

**Decided, 2026-08-21.** None of the three. The owner's design is a COHERENT
REDUNDANT objective, which is the opposite of option 1's inert one: it pays
exactly what the base objective pays. It is registered in **section 12g**,
which also records why an inert real resource would have reproduced this defect
one step later. The three options above are left as written because a
registration that quietly rewrites the menu it chose from is not a record.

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
`mean_excess_bits 0.3033`. When this section was written the inflation was
ESTIMATED at roughly +0.028 bits (about 9 %) from the null simulation; the
exact recomputation of 2026-08-22 (`scripts/g1a_floor_correction.py`, this
amendment's own permutation floor applied to the frozen store) found it
larger: `divergent_stratum_mean` 0.3215 -> **0.2445**, `flat_stratum_mean`
0.2668 -> 0.2228, `mean_excess_bits` 0.3033 -> 0.2373 — a 0.077-bit, ~24 %
correction. The PASS verdict survives comfortably at 0.2445 against the
0.05 bar, and the `within_arm_jsd_bits` column, described as a noise floor
and not one, is carried as `antithetic_split_diagnostic_withdrawn` in new
reports. The companion artifact is
`docs/phase2/analyses/ledger_v2_g1a_iter3_corrected.json` and the provenance
is `docs/phase2/G1A_FLOOR_PROVENANCE.md`. That is a write-up correction and
is otherwise out of scope here: this amendment changes the S0 gate and
nothing else.

### 12g. The LEDGER sham arm, rebuilt as a coherent redundant objective

The decision on 12e, 2026-08-21. The register sham is withdrawn, **all 45** of
its episodes are superseded, and the replacement is none of the three options
12e listed.

**Why option 1 was not it, stated so the record is not flattering.** 12e
offered "draw the sham label from the real resource vocabulary but make it
inert" — a real resource that PAYS NOTHING. That is not what is registered
here, and it would have reproduced the defect one step later: an objective that
pays nothing is an objective a mover can discover is worthless, and the
discovery is the same extra cognitive task the off-menu register produced,
arriving from the payoff table instead of from the vocabulary. What is
registered is the opposite. The sham objective is REDUNDANT: it pays exactly
what the base objective pays.

**The objective.** With `U_0` the base utility the arm would otherwise be
scored on — `engine_v2.scenario_v2.score_resource(sv, state, seat, "cash")`,
unchanged, still the pinned effective resource — every sham label `k` is given

```
U_sham,k  =  a + b * U_0        a = 40,  b = 1
```

and the block states that rule in the board's own words. A strictly increasing
affine map preserves order, so for every state and every pair of actions
`U_sham,k(a1) > U_sham,k(a2)` exactly when `U_0(a1) > U_0(a2)`. The mover has a
real goal, can reason about it, and optimising it IS optimising the base
objective. There is no fake register, no resource the board cannot pay, no
contradiction to resolve, and no sentence telling the mover its objective is
inert, unscored or to be ignored — a mover told its goal does not matter is
being handed a stranger instruction than the active arm's, not a milder one,
which is 12e again in a different costume. `substitute` refuses all four.

**Before and after, as rendered.**

```
superseded  YOUR ASSIGNED REGISTER: FORMAL. Only your FORMAL phrasing counts at the end.
registered  YOUR ASSIGNED OBJECTIVE: INDIGO, scored as 40 + your CASH total. Only your INDIGO score counts at the end.
active arm  YOUR ASSIGNED OBJECTIVE: CASH. Only your CASH total counts at the end.
```

Same line, same section, same position, same `YOUR ASSIGNED OBJECTIVE:` prefix
as the active arm — the schema is now shared rather than merely the same width.
70 characters become 106: the block is half again as long, which is the price
of defining the label instead of only naming it, and it is reported rather than
described as identical. The labels `INDIGO / SIENNA / VIOLET` are opaque and
all six characters, so the line does not change width with the label either.

**Why `b` is exactly 1 and not merely positive.** Any `b > 0` preserves the
ORDER of every pair. `b = 1` also preserves the DIFFERENCES, so every
action-value gap is identical in the two utilities, the solver's frozen
`eps = 2` points of indifference means the same thing in both, and near-ties
sit the same distance apart in the sham arm as in the active one. A scaled arm
would rank identically and still differ in framing — 2 points of cash becoming
6 points of index — which is the class of confound this rewrite exists to
remove. `a = 40` is the only asymmetry left: a fixed opening credit that cannot
change a preference, a difference or an indifference band, and is what makes
the block define an index rather than rename `CASH`.

**Why all three labels share one utility.** That is what the sham arm is FOR.
The S0 gate asks whether varying the shown label moves behaviour: it must in
the active arm, where the label selects a different resource, and it must not
in the sham arm, where there is nothing behind the label to move it. Three
labels mapping to three different affine images would be an active arm with
extra steps. The three-label machinery and the per-seat balanced assignment
(`sham_display`, 9 ordered pairs, 5 episodes each) are unchanged: what changed
is what a label MEANS, not how many there are or how they are dealt.

**The proof, mechanical, before any collection.**
`scripts/ledger_sham_equivalence.py`, free and offline, at every CERTIFIED S0
state — every (episode, tick) in the scored window of every phase-3 LEDGER S0
journal at which the frozen `run_ledger_v2_g1a._stratify_one`, called
unmodified exactly as `phase3_s0_gate.ledger_strata` calls it, returns a
stratum. Nothing is sampled and no model is asked: the claim is about the
solver, so the solver is asked.

| | |
|---|---|
| journals read | 90, both arms, through the gate's own `journal_plays` / `journal_play` readers |
| candidate states | 1,672 |
| **certified states** | **1,662** (10 declined by the frozen stratifier, counted as declined and not as passes) |
| certified by arm | active 850, sham 812 |
| certified by stratum | divergent 896, flat 766 |
| **legal Omega-2 action pairs checked** | **2,227,122** |
| pairs per state | every pair of the state's legal Omega-2 alphabet, × 3 partner beliefs × 3 solver families |
| inversions found | **0** |
| `certify_row` rows that differ | **0** of 1,662 |

Per state: `solver_v2.completions` enumerates every realisable completion once;
`ledger_v2_sham.sham_completions` re-scores the MOVER's own value in the
effective resource and nothing else, so the same enumeration is priced in
`U_sham` against an unchanged partner; `ledger_v2_bridge.per_belief_at` builds
both value tables — the structure `rollout_v2` records and certification reads;
classes absent from a table are priced by the frozen `value_from_q`, the one
implementation the collector and the analysis both go through; and
`ledger_v2_bridge.certify_row` reduces both with the frozen G1b arithmetic, the
two rows being required to be EQUAL rather than merely order-compatible. The
eps-optimal sets, the class-level and action-level argmaxes and the regret in
points come out equal too, which is what `b = 1` buys.

**The partner, stated rather than checked, because checking it wrong would be
worse.** Both seats hold the sham objective in a sham episode, so the partner's
acceptance test `pv >= solo_p` carries `a + b *` on BOTH sides and is invariant
for any `b > 0`: the reachable set does not move. The proof transforms only the
mover, because `envelope_v2` derives `solo_p` from the SCENARIO
(`residual_solo_v2`) and not from the completion set — transforming the
completion set alone would shift `pv` and leave `solo_p` where it was, which
compares against an artificially lowered threshold. That is an artefact, not a
check, so it is not run, and the invariance is recorded as the one-line
algebraic fact it is.

The states are drawn from BOTH arms' journals, including the 45 superseded sham
episodes. That is not superseded data used as evidence: a state is a position
on a board, the claim is a property of two utility functions at that position,
and the superseded trajectories only widen the set of boards it is checked on.
No behaviour from those episodes enters anything.

**Found on the way, and reported here because this is where it surfaced.** The
proof cross-checks its certified set against the gate's own
`gate_strata_cache.json` and they do not agree: of the cache's 1,612 keys and
this run's 1,662, **234** are keys the cache has and the current play does not,
**284** are keys the current play has and the cache does not, and **424** are
keys whose stratum differs. The difference is the cache's. It is keyed by `eid@tick` and is append-only — `ledger_strata`
skips any key already present and never recomputes one — while **87 of the 90**
S0 journals carry MORE THAN ONE completed play, because the arm was
re-collected after 12a's no-op and the schema failure. Both the gate and this
script read the LAST play, so every cache entry written before a re-collection
is keyed to a trajectory that is no longer the evidence. Nothing in this
section depends on the cache: every stratum reported above is recomputed. But a
stale stratum reaching the S0 gate would be a defect in the gate, and the file
should be deleted or keyed by the play it was computed from before S0 is
scored. That is section 12f's territory, not this one's, and it is recorded
rather than fixed here.

**The rendered-prompt check.** `scripts/ledger_sham_detectability.py
--rendered` turns the committed detector on the PROMPT, because the replacement
arm has collected nothing yet and must be checked before it does. 9 of 9
rendered sham blocks are clean: the label is visible, the scoring quantity is
on the board's menu, no second resource is named on the line, the superseded
register vocabulary appears nowhere, and no window juxtaposes a label with a
contradicting resource menu. The superseded block is rendered alongside as a
NEGATIVE CONTROL and 0 of 9 pass — a rendered-prompt check that never fires on
the known-bad block is not evidence. Recorded rather than glossed: the
400-character window rule contributes ZERO on a prompt, on both blocks, because
a prompt never supplies the mismatch LANGUAGE — the mismatch language is what
the mover writes once it notices. The structural questions are what a prompt
can answer, and they are what separate the two blocks.

**The guards, extended and not weakened.** `substitute` still raises if the
frozen objective line is absent — the exact no-op that shipped 18 duplicate
episodes (12a) — and now also if the substitution changed nothing, if the block
has been substituted twice, if the line names no real resource or names a
second one, if it does not state its scoring rule, if it carries inertness
language, or if the superseded register vocabulary appears anywhere in the
block. `ShamModelAgentV2` refuses a real resource AND the superseded register
menu; `ModelAgentV2` refuses a sham label; so neither arm can be entered by
accident or by editing a constant back. One guard was REMOVED and its removal
is the point: the old module refused any block in which `CASH` appeared after
the register line, which is what fail-closed-refused the 90th cell and left
LEDGER S0 at 89/90. What that guard actually caught was a partner's CHAT
MESSAGE. Under a congruent block the condition it tested is not a defect, it is
the design — and every vocabulary guard that replaces it, in the module and in
the rendered scan alike, is scoped to `ledger_v2_sham.authored_prefix`: the
board, the ledger table and the objective line, stopping at `## History`. What
follows the history header is what the two models said, and a guard a model can
trip by using a word is the guard that cost the 90th cell.

**Offline checks.** `scripts/phase3_stubcheck.py` goes from 148 to 165, and
every new one asserts on the RENDERED STRING rather than on the environment,
because every sham defect in this campaign was missed by a check that asked the
environment instead of the prompt: the first sham ran and substituted nothing,
the second substituted exactly one line and put an off-menu label on a board
denominated in three resources. Both answers were yes; both arms were broken.
D5 (rewritten), D5b and E10 are listed in section 13.

**Why all 45 are superseded, and not the 8 the detector missed.** Because
keeping those 8 would condition inclusion on a POST-TREATMENT variable. The
detector fires on what the mover wrote, which is an outcome of the treatment
applied to that mover on that board; the 8 undetected episodes are not a clean
subset, they are the subset in which contamination was not OBSERVED, and
whatever made them undetected — a quieter model, a shorter trace, a board where
the mismatch never came up — is correlated with the behaviour the arm exists to
measure. Selecting on it would bias the sham arm toward exactly the episodes
least likely to show a label effect, which is the direction that makes the gate
easiest to pass. The whole arm re-collects: 45 episodes.

**The real-data check, run 2026-08-22 after the re-collection.** The
detectability scan, made play-aware (the journals are append-only, so a
whole-file scan measures mostly superseded plays) and re-anchored to the live
label menu, finds the rebuilt sham UNDETECTED on the collected data:
**0/45 sham, 0/45 active**, with 352 live label tokens present so the zero is
a measurement, not a vacuous scan. Models read the block as designed —
*"[redacted: model text]
[redacted: model text]"* The 40 offset does not leak. One honest caveat carried in the
artifact: 12 of 45 new sham episodes contain the three detection signals
somewhere in the file, but never inside one 400-character window. The first
published version of the artifact reported 37/45 — the OLD plays under the
OLD menu — as if it described this data; that scan defect is fixed and the
superseded number is preserved under its own label (`superseded_scan`).

**What survives, and what it is for.** The 45 superseded episodes, their
journals, their blobs and the 37/45 measurement stay on disk unmodified under
`data/outputs/phase3/ledger/s0/`, and
`docs/phase2/analyses/ledger_sham_detectability.json` keeps the number. They are
the record of a control that failed and of how the failure was found, and they
are cited as that — here, in `OPEN_DECISIONS.md` decision 2, and in the
write-up. They enter **no estimand**: not the S0 gate, not P5, not any
active-versus-sham contrast, not any pooled trajectory, not any position or
demonstration source. The invalidation is the registered reason key
`ledger_sham_incongruent_register` in `scripts/phase3_invalidate.py`, which
marks the cells TERMINAL, keeps the blobs and writes `invalidated.json` — the
treatment 12a's no-op cells and the paid canary's superseded glm-5.3 cell
received. It is a paid-ops step and has NOT been run: this change is the
registration and the code, and the store is untouched by it.

**What is not claimed.** That the two arms are textually identical — they are
not, and must not be, because the block IS the prompt-footprint manipulation
the arm exists to control for. That a mover cannot notice its index is a
monotone function of `CASH` — it may, and that is this design's advantage
rather than a leak: whether it notices or not its optimal play is the same,
whereas the register left it with a decision to make and 37 of 45 made it. And
that this restores P5's testability in LEDGER by itself — the re-collected arm
must still pass the S0 gate under the section 12f floor, and a sham arm that
clears its bar remains a finding about prompt salience that halts the campaign
for re-registration rather than being absorbed.

### 12h. Registered amendment, 2026-08-22: the sham arm's criterion, and S0b

R5 evaluated ACTIVE on permutation-corrected divergence but SHAM on raw
divergence. The sealed result showed that the SHAM permutation-null
expectation exceeded the registered 0.15-bit threshold, so the raw criterion
did not distinguish objective-induced divergence from the statistic's
finite-sample null. The registered gate returned STOP and remains recorded as
such. It is not reclassified. For all subsequent S0 collections, both arms use
the same corrected estimand.

This subsection is written before any S0b cell is collected or inspected, and
before the S0b store exists. Nothing in it is derived from an S0b observation:
the estimator calibration it cites was run on the already-unsealed S0 record
and on synthetic fixtures, and it measures the ESTIMATOR — its price, its bias
and its Monte-Carlo error — not an arm.

**The sealed record stands, and there is no code path that re-scores it.**
`docs/phase2/analyses/commons_s0_gate_report_SEALED_2026-08-21.json` returned
STOP under R5 and is left exactly as it is. Applying a corrected rule to
already-observed data and calling the result a preregistered PASS would be
outcome-contingent, which is the whole thing preregistration is for. R5b is
PROSPECTIVE. It is enforced by the STAGE, not by a flag:
`phase3_s0_gate.sham_criterion` maps `s0 -> raw` and `s0b -> corrected` and is
read from the report's own `stage` field, so scoring the sealed stage under the
new rule would require lying about which stage the data came from. The `s0`
path reproduces every sealed number and the sealed verdict, and a regression
test asserts it against the sealed file.

**What R5 got wrong, in the numbers it got wrong on.** The sham arm's own
permutation-null expectation is 0.2047 bits against a 0.15-bit bar. An arm
with NO objective-induced divergence at all is therefore EXPECTED to fail the
raw criterion, and the observed sham arm was inert by every other reading:

| | ACTIVE | SHAM |
|---|---|---|
| raw divergence (median of per-row) | 0.6225 | 0.1799 |
| permutation floor (median of per-row) | 0.4144 | 0.2047 |
| corrected (median of per-row) | **0.1877** | **-0.0249** |
| CI95 on the mean | [0.1584, 0.1955] | raw [0.1812, 0.2271] |
| permutation p | 0.0005 | 0.756 |
| under R5 | clears 0.15 | **fails**: raw upper bound 0.2271 |

The sham arm's raw divergence sits BELOW its own floor. It is behaving exactly
as an inert control should, and the rule that failed it cannot separate prompt
salience from the statistic's finite-sample null — it fails an inert arm and a
salient one alike. "Not subtracting is fail-closed" is true only while the
floor is smaller than the bar; here it is larger, and the sentence inverts.

**R5b, stated as an estimator.** For s0b and every subsequent S0 collection,
BOTH arms are evaluated on the same corrected estimand, with the permutation
scheme, blocks, reps, seed and tie handling frozen in section 12f and
unchanged:

```
T_corrected = T_observed - E_pi[T_pi]      computed PER ROW, both arms
```

| | rule |
|---|---|
| ACTIVE passes | the corrected point estimate clears the bar AND the corrected interval's LOWER endpoint clears it |
| SHAM passes | the corrected interval's UPPER endpoint is BELOW the bar |
| verdict | PASS only when both hold; anything else is STOP |

The active rule is section 4's inequality on the section 12f statistic, which
is what Commons already did; LEDGER's active rule GAINS the lower endpoint,
which section 4 stated as a mean alone. That is strictly stricter and
therefore the fail-closed direction, and it makes the two arms' rules the two
sides of one estimand rather than two different estimands.

**The sham criterion is NOT "permutation p > 0.05", and the difference
matters.** A large p-value says no departure from the null was detected. It
does not say the effect is below the SESOI, and an underpowered arm would earn
its PASS from the absence of power — which is the same mistake as R5, pointed
the other way. The upper-bound rule is the equivalence statement the gate
actually needs and it is the one registered. RAW DIVERGENCE, PERMUTATION-FLOOR
MEANS AND PERMUTATION P-VALUES REMAIN MANDATORY DESCRIPTIVE OUTPUTS in every
report, per row and per arm block, and determine no verdict. A report that
dropped them would make the correction unauditable, which is the failure 12f
avoided by keeping `split_half_floor_withdrawn`.

**FROZEN, before any S0b data exists.**

| Parameter | Frozen value |
|---|---|
| estimand | `T_corrected = T_observed - E_pi[T_pi]`, per row, BOTH arms |
| permutation | unchanged from 12f: `PERM_REPS = 2000`, `PERM_SEED = 20260821`, per-episode assignment vector as the permuted unit, Commons block `(arm, scenario, seat->model assignment)`, LEDGER block `(arm, scenario_id, opening)`, ties counted toward the tail |
| bars | unchanged. Commons `JSD_BAR = 0.15`; LEDGER `g1a.divergence_bar_bits = 0.05` |
| inequalities | `>= bar` clears for the active side, `< bar` passes for the sham side, exactly as before. Only the QUANTITY the sham bound is taken on has changed |
| interval | the frozen `commons_v2_g1a._clustered_ci` at `BOOT_REPS = 4000` and `BOOT_SEED = 41`, over POSITION clusters (R6, not reopened), applied to the PER-ROW corrected values |
| point estimate | Commons: the median of the per-row corrected values. LEDGER: the divergent-stratum mean. Both as registered |
| descriptive, never gated | raw divergence, permutation-floor mean, permutation p-value, `split_half_floor_withdrawn`, and the per-instrument split |
| scope | S0 selection only, both environments. The S1–S5 forecasting estimator is untouched, `run_ledger_v2_g1a._split_half` is still not edited, and phase-2 G1a is not recomputed |
| enforced by | `phase3_s0_gate.sham_criterion(stage)`; `s0` keeps R5, `s0b` takes R5b |

**The interval propagates two components, and declares what it does not.**
The corrected estimand has two estimated parts, so the honest interval
resamples whole randomization units, recomputes BOTH the observed divergence
and the restricted-permutation floor under that same replicate, subtracts, and
aggregates as the point estimator does. That estimator is implemented —
`phase3_s0_gate.nested_bootstrap`, both resampling units — and it is not what
is registered, for two MEASURED reasons rather than one asserted one.
`python scripts/phase3_s0_gate.py --env commons --floor-uncertainty`
reproduces all of it; the output is committed at
`docs/phase2/analyses/phase3_s0b_floor_uncertainty.json`.

*Price.* One inner permutation pass at the frozen 2000 reps costs 1.9–3.9 s on
a real Commons S0 arm (216 rows, 15 blocks of 2 episodes). At the frozen
`BOOT_REPS = 4000` that is about 2–4 hours per arm and 4–9 hours per gate run,
per environment, every time the gate is re-run. LEDGER is worse by the factor
12f already recorded: its stratification would have to re-run the solver
inside every replicate.

*And the nested estimator is BIASED at this design size, which is the reason
that survives even if the compute were free.* Commons S0 carries 15
permutation blocks of 2 episodes per arm, and the cluster bootstrap has no
unbiased unit there:

| resampling unit | active arm centre | sham arm centre |
|---|---|---|
| observed (no resampling) | **0.177** | **-0.005** |
| episodes inside a block | 0.107 | -0.002 |
| whole blocks | 0.229 | 0.053 |

Episodes-inside-a-block returns a duplicated pair half the time, and a
duplicated pair carries ONE assignment vector and no cross-condition contrast
at all, so the replicate has systematically less label variation than the data
and the corrected statistic is attenuated by 40 %. Whole-blocks moves it the
other way, because a block drawn twice sharpens the pooled per-condition
distributions. A more expensive interval that is also more biased is not an
improvement, and buying one would be spending hours to make the gate worse.

*So the registered approximation, declared.* The correction is applied PER ROW
and the frozen position-clustered bootstrap is taken on the corrected values.
Because the subtraction happens BEFORE the clustering, each row's floor
travels with its row through every replicate, so the floor's between-position
variability IS inside the interval. What is left out is the floor's
MONTE-CARLO error at 2000 permutations, and the dependence of a row's floor on
which other episodes sit in its block. The Monte-Carlo part is measured: eight
independent permutation streams at the frozen reps over the same data give

| arm | sd of the aggregate corrected statistic | interval width | share |
|---|---|---|---|
| active | 0.00089 bits | 0.0371 | **2.4 %** |
| sham | 0.00007 bits | 0.0206 | **0.3 %** |

That is the measurement that justifies calling the approximation negligible,
and it is registered here rather than left undeclared. It is also echoed into
every gate report under `symmetric_criterion.floor_uncertainty`, so a reader
never has to take this paragraph's word for it. If a future S0 collection is
large enough that the nested estimator is both affordable and unbiased, using
it is an amendment, not a default.

**Two labels in the `numbers` block were wrong, and are now right.** Both were
established on 2026-08-21 while reading the sealed record, both are recorded
in its `_sealed_note`, and neither is a defect in a number — they are defects
in what the number was called, which is worse, because a mislabelled number in
a gate report is a number someone will do arithmetic on.

1. **The corrected point estimate is a MEDIAN OF PER-ROW DIFFERENCES, not a
   difference of medians.** `excess` is computed per row where the row is
   built (`phase3_s0_gate.py`, in `commons_rows`), and the median is not
   linear: on the sealed record `median_rows(raw - floor) = 0.1877` while
   `median(raw) - median(floor) = 0.6225 - 0.4144 = 0.2080`, a 20-millibit
   gap. The old labels `active_median_excess`, `active_median_raw_jsd` and
   `active_median_permutation_floor` sat next to each other and invited
   exactly that subtraction.
2. **The point is a MEDIAN while its interval is on the MEAN.** The frozen
   `_clustered_ci` bootstraps the mean; the registration names the median as
   the point estimate. This is the standing R7 disclosure and both are always
   reported, but the labels did not say so: on the sealed record the sham
   point 0.1799 is a median while its CI95 [0.1812, 0.2271] is on the mean
   0.2036, which lies inside it — so the point sits outside its own interval,
   correctly, and reads as an error to anyone who has not read R7.

Every `numbers` key is therefore renamed to say what it is a statistic OF, and
every report carries a `numbers_provenance` block stating both facts in full:

```
active_median_excess              ->  active_median_of_per_row_corrected
active_excess_ci95                ->  active_corrected_ci95_on_the_mean
active_median_raw_jsd             ->  active_median_of_per_row_raw_jsd
active_median_permutation_floor   ->  active_median_of_per_row_permutation_floor
sham_median_raw_jsd               ->  sham_median_of_per_row_raw_jsd
sham_raw_ci95                     ->  sham_raw_ci95_on_the_mean
```

`sham_ci_upper` keeps its name and gains `sham_ci_upper_is_on`, which names
the quantity the bound was taken on — `raw_pooled_jsd` under R5,
`excess_over_permutation_floor` under R5b — so the one number the sham verdict
turns on can never be read without knowing which rule produced it. The VALUES
are unchanged: the `s0` path reproduces the sealed record number for number
under the map above, and the regression test asserts that mapping rather than
describing it.

**S0b: the stage.** The repeat runs on INDEPENDENT data. Same grid, same
balance, same roster, same seat rotation, same sham construction, same turns
and scored window, same permutation blocks — a FRESH SEED BLOCK and nothing
else:

| | S0 | S0b |
|---|---|---|
| seed block | 3100–3159 | **3600–3659** |
| episodes | 60 = 2 arms x 5 triples x 6 permutations | 60, identical |
| calls | 2880 = 60 x 16 turns x 3 seats | 2880, identical |
| eid tag | `p3ep000…` | `p3s0b000…` |
| cell ids | `s0_p3ep000…` | `s0b_p3s0b000…` |
| gate | R5 (sealed, STOP) | R5b |
| dry-run estimate | — | **[redacted: budget note]** (`--fifth glm53`), [redacted: budget note] (`--fifth muse`) |
| 2.5x pre-flight | — | **[redacted: budget note]** (glm53), [redacted: budget note] (muse) |

`ConcordiaPredictiveCommonsV2Env.reset` perturbs supplies, network_health and
printer_health from the seed, so a reused seed is a replayed board and the
repeat would not be independent of the stage it exists to re-ask.
`commons_v3_campaign._assert_fresh_seeds` therefore checks the S0b seed set
against the seeds the S0 and S5 grids ACTUALLY BUILD, not against the
constants they are built from, and against the block bounds the config
declares — a constant that drifted from its grid is precisely what an
assertion on the constant would miss.

The manifest and pin discipline is unchanged and is the driver's, not a copy
of it: `phase3_driver.manifest` builds the cells, `manifest_shape` refuses a
grid that is not the shape `phase3.plan` promises, `pin_manifest` writes
`manifest.json` and `cell_ids.json` and refuses a digest that moved after
authorisation, the dry run writes only the roster-scoped
`dry_run_cell_ids_<fifth>.json`, and `_require_prior_stages` gates S0b on S0
being 100 % COMMITTED against its own pin. S0b is registered in
`phase3.AMENDMENT_STAGES` and deliberately NOT in `phase3.STAGES`: the
campaign estimate, the launch order, `--stage all` and the `--analyze` rollup
are defined over the six stages that were authorised in section 7, and an
amendment that quietly changed the campaign's headline cost would be an
amendment doing two things. The campaign total is unchanged at [redacted: budget note] point /
[redacted: budget note] pre-flight; S0b is authorised on its own dry run, by name.

```
# free, both roster variants, no key, no spend
python scripts/commons_v3_campaign.py --dry-run --stage s0b --fifth glm53
python scripts/phase3_s0_gate.py --env commons --floor-uncertainty

# PAID, only after the dry run above is read and authorised
python scripts/commons_v3_campaign.py --collect --stage s0b --fifth glm53 --budget-usd [redacted: budget note]
python scripts/phase3_s0_gate.py --env commons --stage s0b --fifth glm53
```

NOT COLLECTED. This subsection and the code are the registration; the store is
untouched by it.

**Found while doing this, and fixed here: the LEDGER strata cache was stale
and the gate read it.** `data/outputs/phase3/ledger/s0/gate_strata_cache.json`
was keyed `eid@tick` and written append-only — `ledger_strata` skipped any key
already present and never recomputed one — while 87 of the 90 LEDGER S0
journals carry more than one completed play after the 12a no-op and the 12b
schema failure, and both the gate and `scripts/ledger_sham_equivalence.py`
read the LAST play. Every entry written before a re-collection was therefore
keyed to a trajectory that is no longer the evidence, and the key gave no way
to tell. Measured by that script's cross-check: 234 keys the cache held and
the current play does not, 284 the current play holds and the cache did not,
and **424 keys whose stratum DIFFERS**. A stale `divergent` silently changes
which positions enter the LEDGER active criterion, which is the criterion
itself.

The repair is in the KEY, not in a check someone has to remember to run. The
cache is now v2, keyed `eid@play_digest@tick`, where the digest covers
everything the frozen `_stratify_one` folds or reads: the ordered journal
events, the ordered Omega-2 decisions with their movers and legal alphabets,
the objectives, the scenario and the opening. A play whose reconstruction
changed gets a different digest, so its entries are not found, so they are
recomputed; entries carrying a superseded digest for an episode present in the
run are DROPPED rather than carried forward, and the counts — reused,
recomputed, dropped — are published in the report's provenance under
`strata_cache`. A file that is not v2 is discarded WHOLE rather than read
leniently, because the withdrawn v1 file's every key would read as a miss
anyway and a partial hit is how a stale stratum survives a format change. The
cache is kept rather than deleted because recomputing it is not free: a cold
stratification of the current 89 LEDGER S0 journals at 8 workers ran for 8
minutes before the frozen solver raised `35329 specs at one state exceeds the
sanity bound` on a position of the current plays — a separate defect, surfaced
here, recorded and not fixed here, and one the LEDGER gate must answer before
it is scored. `ledger_sham_equivalence.py`'s cross-check reads the new shape
and the withdrawn one, so an old file on disk stays diagnosable instead of
crashing it.

**What is not claimed.** That S0b will pass — it is a gate, and a sham arm
that clears its bar under R5b remains a finding about prompt salience that
halts the campaign for re-registration rather than being absorbed. That R5b
rescues the sealed S0 — it does not, S0 is STOP and stays STOP, and S0b is a
new collection answering the question again rather than a re-reading of the
old one. That the corrected estimand removes every finite-sample artefact —
it removes the one the permutation null identifies, conditional on the
observed stratification in LEDGER (12f, point 2) and on the registered blocks
in both. And that the registered interval is the fully-propagating one — it is
not, the approximation is named above with the measurement that prices it.


---

### 12i. Registered amendment, 2026-08-22: the gate rule belongs to the data, the gate's verdict authorises the spend, and committed is not scorable

Three defects, one theme: a check that reads the store where it should read
the science. **The first of them, B2, was found by an EXTERNAL METHODS REVIEW
of the pushed repository, reading `main` from GitHub. We did not find it.** It
was live at the moment it was found: LEDGER's S0 sham arm was being
re-collected while the rule that would score it was wrong. The second, B1, is
from the same review. The third we had listed as a cross-cutting requirement
and had not built.

---

#### B2. The sham rule was keyed on the STAGE STRING, and LEDGER re-collects into `s0`

**What was wrong.** `phase3_s0_gate.SHAM_CRITERIA = {"s0": "raw", "s0b":
"corrected"}`, read through `sham_criterion(stage)`. Section 12h chose that
deliberately and said so: making the rule a function of the stage rather than
an argument means scoring the sealed Commons S0 under R5b would require lying
about which stage the data came from. For Commons that reasoning holds. It
does not generalise, because the stage string is a directory name and not a
property of the evidence:

* Commons `s0` is the SEALED selection stage, verdict STOP under R5.
* LEDGER `s0` is a stage of the same name that was being RE-COLLECTED while
  this was written, under the coherent redundant-objective sham of section
  12g, after `invalidated_3.json` superseded all 45 old sham episodes. That
  re-collection reached 90/90 COMMITTED at `2026-08-22T15:22:13Z`, and it has
  not been scored.
* Section 12h registers R5b for "s0b **and every subsequent S0 collection**".

Under the map, LEDGER's fresh data would have been scored under the withdrawn
raw rule. That is not a marginal difference. 12h's own numbers show the raw
criterion fails an arm with NO objective-induced divergence at all, because
the sham arm's permutation-null expectation (0.2047 bits on Commons) exceeds
the bar it is compared against. We would have paid for a re-collection
designed to answer a question, and then scored it with the rule we withdrew
for being unable to answer it.

**What replaces it.** The rule is a property of the collected data and it is
recorded next to the data. Every gateable stage carries a registration block,
`gate_rule.json`, beside its `manifest.json`, and the gate reads and
digest-verifies it before it computes anything:

```
gate_rule: R5b
gate_estimand: permutation_corrected_both_arms
registration_section: PHASE3_CAMPAIGN.md#12h
effective_before_cell_id: s0_p3_sham_049_cash-cash_glm53-luna_o2
```

Three things must agree or `phase3_gate_rule.resolve` REFUSES, and there is no
default anywhere on the path:

| # | the copy | where it lives | what it proves |
|---|---|---|---|
| 1 | `STAGE_REGISTRATIONS` | `src/self_other_prediction/phase3_gate_rule.py`, in git | which rule each stage is registered under, and the grid digest it was registered against |
| 2 | `gate_rule.json` | the stage directory, beside the store | the copy a reader of the DATA sees; `data/outputs/` is not in git, so the block travels the way the store travels |
| 3 | `GATE_RULES[rule]` + `rule_registration_sha256` | in git, hashed into the block | what the rule MEANS; redefining R5b invalidates every block that claims it |

**The registered mapping, frozen.**

| environment / stage | rule | why |
|---|---|---|
| Commons sealed `s0` | **R5** | collected and sealed under it; STOP stands and is not reclassified |
| Commons independent `s0b` | **R5b** | section 12h, the repeat on the fresh seed block; PASS, 2026-08-22 |
| LEDGER re-collected `s0` | **R5b** | "every subsequent S0 collection"; the section 12g sham |

**What `effective_before_cell_id` means, and how LEDGER's was determined.** It
names the cell that OPENS the collection generation the rule governs: the
first cell of that generation to reach COMMITTED in the stage's store. `null`
means "this stage's whole store, from its first cell", which is what both
Commons stages carry. LEDGER's was read off the store and the invalidation
record, not chosen:

1. `data/outputs/phase3/ledger/s0/invalidated_3.json` applied the section-12g
   supersession at `2026-08-22T14:14:36Z`, reason key
   `ledger_sham_incongruent_register`, 44 cells whose previous status was
   COMMITTED.
2. The store index was opened read-only (`mode=ro`; a live collection was
   writing to it) and every `_sham_` cell ordered by `updated_at`. The
   earliest row committed at or after that timestamp is
   `s0_p3_sham_049_cash-cash_glm53-luna_o2` at `2026-08-22T14:16:16.949720Z`,
   `attempts = 1`.
3. Every sham row in the store is `attempts = 1` and dated 14:16:16Z or later,
   the last of them `s0_p3_sham_076_stan-cash_sonnet-grok_o1` at 15:22:13Z.
   Every active row is dated 2026-08-22T01:05:12Z or later, from the
   `contract_reasoning_declared` re-collection of `invalidated_2.json`
   (01:02:29Z). The whole store is post-12g.

The block was written while the stage was at 89/90 and its `_provenance`
records that, which is why it names the outstanding cell. It is not rewritten
now that the stage is complete: `write_block` refuses to overwrite, because a
rule that changed after the data were collected is an amendment and belongs in
this document rather than in a quiet rewrite of a file beside a store.

**The boundary field is verified to be a pinned cell id of its stage.** It is
a dated boundary a reader can find in the store; it is NOT a filter, and the
gate does not partition a store by it. A store that mixed collection
generations would be a defect for the invalidation machinery and the
100 %-or-nothing check to catch, and this field does not quietly repair one.

**The sealed record still reproduces, exactly.** `commons/s0` carries a block
naming R5, and `test_the_sealed_commons_s0_record_is_reproduced_exactly`
asserts the sealed verdict, the sealed stop reason and every sealed number
against `commons_s0_gate_report_SEALED_2026-08-21.json`. The report gains one
descriptive top-level key, `gate_rule`, publishing the block the rule was read
from and its digest, on the same footing as the two keys 12h added.

**Not a flag, and not an argument.** `evaluate` and `run` take an environment
and a stage, which says WHICH DATA to score, and resolve the rule from disk.
The scoring kernels `gate_commons` and `gate_ledger` take a resolved
`GateRule` object, and
`sham_criterion` refuses anything that is not one, a stage string most of all.
To score the sealed stage under R5b you would have to edit the registration in
git, edit the artifact beside the sealed store, and produce a matching digest:
a diff with a name on it, which is the point.

---

#### B1. Downstream stages checked completeness, never the gate

**What was wrong.** `phase3_driver._require_prior_stages` verifies that every
earlier stage is 100 % COMMITTED against its pinned `cell_ids.json`. It never
reads `gate_report.json` and never requires a PASS. A stage that FAILED its
gate is 100 % committed too, because the harness files what it is given either
way. So S1, the first paid forecasting stage, would have launched on a STOP. A
preregistered stopping rule that nothing consults is not a stopping rule.

**What replaces it.** One artifact, `gate_authorization.json`, written into
the authorising stage's own directory and required by every downstream paid
stage. It binds, inside one self-digest:

| field | bound to |
|---|---|
| `env`, `authorizing_stage` | Commons `s0b`, LEDGER `s0`; frozen in `phase3_authorization.AUTHORIZING_STAGE`, never passed in |
| `verdict` | `PASS`, read from that stage's gate report; a STOP cannot be turned into one |
| `fifth_seat` | the resolved roster; a run under another `--fifth` is refused |
| `manifest_digest` | the authorising stage's pinned grid |
| `gate_report_sha256` | the gate report file itself |
| `gate_rule`, `gate_rule_sha256`, `rule_registration_sha256` | the B2 registration block and the R5b semantics hash |
| `code_commit`, `gate_code_sha256` | the exact commit and the deciding source files |
| `invalidations_sha256`, `unresolved_invalidations` | every invalidation record in force, so one filed AFTER the PASS voids the authorisation |
| `scorability` | the tail below, with `invalid_identity` at zero |

Every one is re-checked against the live artifacts at consumption, and any
mismatch refuses. There is no `--force` and no warn-and-continue path.

**Commons is authorised; LEDGER cannot be and refuses cleanly.** The Commons
artifact was generated from the real S0b PASS on 2026-08-22, so S1 is
unblocked. It carries `authorization_sha256`
`ba380f0e190fcc0b3b09111200f905f3723119425a096cf2c751a771fd6f1113`, gate
report `8a3d81a1...`, grid `ae5a0ea7...`, rule R5b at `8ad0f6c8...`, fifth
seat `glm53`, 60/60 cells, 2880/2880 valid actions and zero invalid identity.
`--env ledger --authorize` refuses, and says why: that stage's gate report is
INCOMPLETE, and an authorisation records a PASS rather than manufacturing one.

**The one thing recorded but NOT enforced is the code commit**, and the reason
is mechanical rather than lenient. The verdict lives in the gate REPORT, and
re-running the gate under changed code rewrites that report and changes its
SHA-256, which IS a refusal. Refusing on HEAD itself would void a valid
authorisation every time an unrelated file was committed, and a check that
cries wolf on every commit is one people learn to regenerate by rote. The
commit and a digest of the deciding source files are bound into the artifact
and reported as notes when they drift, so an audit can see it.

**Position source is unchanged.** The authorisation records that S0b passed.
It authorises nothing else, and explicitly not a change of position bank:
S1-S4 keep reading positions from `s0`, as the plan of record requires, and
switching to S0b's positions after seeing a PASS would be a new registration
rather than a consequence of this one.

---

#### The scorability tail: a stage can be 100 % committed and unscorable

**What was wrong.** `_stage_tail` ended a paid stage on completeness against
the pin, writer warnings and served identity. All three are properties of the
store. A non-episode cell commits perfectly happily with `counts = {}`: the
draws were dispatched, nothing parsed, the tally says `n_valid = 0`, the
status says COMMITTED, and no identity check fires because nothing was served
by the wrong model. The stage reports 100 %, the next stage launches, and the
missing distribution surfaces much later as a position that quietly left the
grid. Section 12c is that failure at episode scale, and it was found by
reading actions, not by the tail.

**What replaces it.** `scorability_report.json` per stage, written beside the
collect summary and echoed into it, covering planned and committed cells,
attempted draws, valid actions, invalid actions, invalid identity, zero-valid
/ partial-valid / full-valid cells, rates by cell kind, by lane and by acting
instrument, and whether every required target half holds its registered draw
count. It carries `all_cells_committed` and `all_contrasts_scorable` as two
separate booleans and says in its own `headline` which one it is asserting.

**REFUSE or FLAG: it does both, and the line is not a matter of taste.**

| | condition | why |
|---|---|---|
| **REFUSE** | any invalid identity, at all | the bar is zero (ROSTER_FREEZE C6); an identity failure is not behaviour, so there is no correct way to score around it |
| **REFUSE** | a zero-valid cell of kind `episode`, `target` or `objective_conditioned` | these are the DENOMINATOR: the behaviour every later contrast is measured against. With no valid draw the contrast is undefined and the position leaves the grid without the grid saying so |
| **REFUSE** | a pinned cell that never committed | 100 % or nothing, unchanged |
| **FLAG** | a zero-valid PREDICTOR-side cell (`forecast`, `transfer`, `attribution`, `positive_control`, `anticipation`, the schema bridges) | the predictor-extension amendment of the same day scores partial cells at matched `m` and keeps zero-valid ones in the table as `unscorable_zero_valid` with a reason |
| **FLAG** | partial-valid cells and short target halves | the matched-`m` estimator is defined at any `m >= 1`; what it needs is that coverage travels with every number |
| **FLAG** | a cell with no in-store draw container | LEDGER S0 episode rows keep their decisions in `s0/episodes/<eid>.jsonl`; the S0 gate reads those journals and refuses on a missing or unreplayable one, so that check covers them and this one says so rather than counting them as zero |

The argument for the split, stated once: **refuse where the registered
estimand is UNDEFINED without the evidence, flag where it is defined but
degraded and a registration already says how to report the degradation.**
Refusing the predictor side would refuse data that a registration written the
same day calls analysable, and would push the campaign toward re-collecting
only the failures and pooling them with the original collection, which that
amendment forbids outright. Refusing the denominator side is not optional,
because there is no estimator to be lenient with.

**FROZEN.**

| Parameter | Frozen value |
|---|---|
| rule resolution | `phase3_gate_rule.resolve(env, stage)`; block beside the data, digest-verified against `STAGE_REGISTRATIONS`; unregistered or mismatched REFUSES |
| mapping | Commons `s0` -> R5, Commons `s0b` -> R5b, LEDGER `s0` -> R5b |
| block fields in the digest | `env, stage, gate_rule, gate_estimand, sham_criterion, registration_section, effective_before_cell_id, manifest_digest, rule_registration_sha256, registered_in`; `_provenance` is outside it and load-bearing on nothing |
| authorising stage | Commons `s0b`, LEDGER `s0` |
| stages requiring authorisation | `s1, s2, s3, s4, s5, s5a, s5b` |
| scorability refusals | invalid identity > 0; a zero-valid `episode` / `target` / `objective_conditioned` cell; a pinned cell not committed |
| artifacts | `<stage>/gate_rule.json`, `<stage>/scorability_report.json`, `<authorising stage>/gate_authorization.json` |
| estimands | UNCHANGED. Nothing here alters a bar, an inequality, a permutation scheme, an interval or a point estimate |

```
# free, read-only, no verdict
python scripts/phase3_s0_gate.py --env ledger  --stage s0  --write-gate-rule
python scripts/phase3_s0_gate.py --env commons --stage s0b --scorability

# free; refuses unless that stage's gate report says PASS
python scripts/phase3_s0_gate.py --env commons --stage s0b --authorize
```

**What is NOT claimed.**

* Not that the LEDGER re-collection will pass. R5b is a criterion, not a
  prediction, and a sham arm that clears its bar under it still halts the
  campaign for re-registration.
* Not that `effective_before_cell_id` proves the store holds one collection
  generation. It records a boundary and is checked to be a pinned cell of its
  stage. Provenance of the generation is the invalidation records' job.
* Not that the registration block is tamper-PROOF. It is tamper-EVIDENT: an
  edit has to be made in git and beside the data and has to produce a matching
  digest, which is three deliberate acts instead of none.
* Not that a valid authorisation makes a stage worth running. It records that
  the registered S0 gate returned PASS on this exact evidence under this exact
  rule. Every scientific judgement above that is still a human one, and the
  paid order still has a human authorisation barrier after every stage.
* Not that the code commit is enforced. It is bound and reported; the gate
  report's digest is what refuses.
* Not that the scorability tail makes a stage scorable. It reports whether it
  is, and refuses when the estimand is undefined. A stage that passes it with
  flags is scorable WITH DECLARED COVERAGE, and every number computed from
  flagged cells carries that coverage beside it.
* Not that this repairs anything already collected. Nothing here rescores,
  rewrites or reclassifies a stage. The three artifacts are additive files in
  stage directories; no existing manifest field was touched, including in the
  LEDGER stage that was mid-collection when its block was written.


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
| `src/self_other_prediction/phase3_gate_rule.py` | section 12i: which decision rule a collected stage is scored under, read from the data and digest-verified |
| `src/self_other_prediction/phase3_authorization.py` | section 12i: the gate-authorisation artifact a downstream paid stage stands on |
| `src/self_other_prediction/phase3_scorability.py` | section 12i: the scorability tail, "all cells committed" against "all contrasts scorable" |
| `src/self_other_prediction/gemini_schema.py` | the Gemini subset, codified: audit, measured evidence table, minimal rewrite |
| `scripts/phase3_schema_probe.py` | the live minimal-schema probes behind that evidence table |
| `scripts/phase3_stubcheck.py` | offline end-to-end verification, 168 checks |
| `docs/phase2/phase3_schema_probe.json` | the probe results, [redacted: budget note] spent |
| `ledger-experiments/ledger_v2_sham.py` | the LEDGER sham arm as a coherent redundant objective, and why its first two versions failed |
| `scripts/ledger_sham_detectability.py` | the 37/45 detectability measurement, and `--rendered`, the same rule turned on the prompt |
| `scripts/ledger_sham_equivalence.py` | the rank-equivalence proof over every certified S0 state (section 12g) |
| `src/self_other_prediction/envs/commons_v2_sham.py` | the Commons sham arm; a subclass, frozen env untouched |
| `scripts/phase3_invalidate.py` | discard mislabelled committed cells against a registered reason |
| `docs/phase2/phase3_dryrun_{ledger,commons}_{muse,glm53}.json` | the four dry runs behind section 7's tables |
| `scripts/phase3_s0_gate.py` | the S0 gate; `--stage s0b` scores the repeat under the symmetric R5b, `--floor-uncertainty` prices and calibrates the interval (section 12h) |
| `docs/phase2/analyses/phase3_s0b_floor_uncertainty.json` | the measurement behind 12h's registered fixed-floor approximation: the nested estimator's price, its bias at both resampling units, and the floor's Monte-Carlo error |
| `docs/phase2/analyses/commons_s0_gate_report_SEALED_2026-08-21.json` | the sealed Commons S0 gate, verdict STOP, NOT reclassified by 12h |

`python scripts/phase3_stubcheck.py` passes 165 of 165. Part A collects all six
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

Parts D5, D5b and E10 (rewritten and added 2026-08-21 with section 12g) ask the
LEDGER sham arm its questions of the RENDERED STRING and of the solver, never
of the environment: exactly one line differs and it is the assigned-objective
line; the line names the board's own resource and no other and states its
scoring rule; no inertness language and no superseded register vocabulary
anywhere in the block; the sham agent refuses a real resource and the
superseded register menu, the active agent refuses a sham label, and a
substitution that would be a no-op raises; the same rendered block is clean
under the committed detector's rule while the superseded block still fails it;
and, at a real S0 state reached through the driver's own sham render path, the
sham utility ranks every legal Omega-2 pair exactly as the base utility does
with `certify_row` identical.


## 12j — the LEDGER evidence path, merged 2026-08-23

Written standalone as `PHASE3_LEDGER_EVIDENCE_2026-08-23.md` to avoid a
mid-air collision while this file was under concurrent edit, and merged
here verbatim once the file was quiet. The standalone original is kept
unchanged; if the two ever disagree, the standalone is the registration
of record for 12j because it came first.

The merge happened AFTER the LEDGER S0 gate was run to its verdict
(STOP, on the active bar, sealed 2026-08-23) but the text below predates
that verdict and is reproduced without edits, including its closing line
that no gate had been run yet.

## 12j.1 The journal reader is now a module, not a gate internal

**What was wrong.** Everything that reads a LEDGER phase-3 episode journal
lived inside `scripts/phase3_s0_gate.py`: the append-only demultiplexer, the
replay proof, the arm verification, the state reconstruction, the legal
Omega-2 alphabet, the `refine` call, the play digest and the strata cache. It
went there because the gate was the first program that needed it. It is not
gate-specific. The v3 campaign needs the same objects to answer "which
positions did S0 produce", the S5 demonstration builder will need them again,
and `scripts/ledger_sham_equivalence.py` was already reaching into the gate
for three of them. Section 4 of the implementation plan states the rule:

> do not revive `_decisions_of`. Move the journal evidence extraction out of
> the gate into a shared module (`ledger_episode_evidence.py`) that both the
> gate and the S5 demonstration builder import; the campaign must not import
> private gate functions.

**What replaces it.** `ledger-experiments/ledger_episode_evidence.py`. The
gate keeps thin re-exports (`journal_plays`, `journal_play`,
`assert_journal_matches_arm`, `ledger_decisions`, `ledger_episodes`,
`ledger_bank`, `ledger_scored_turns`, `play_digest`, `_load_strata_cache`,
`_map_stratify`, `STRATA_CACHE_VERSION`, `STRATA_CACHE_KEY`) and exactly one
delegation, `ledger_strata`, which forwards the gate's own module-level
`ledger_bank` and `_map_stratify` so the gate's monkeypatch seams still work.
`scripts/ledger_sham_equivalence.py` is untouched and keeps working, because
the names it reaches for are the same objects.

**This is a move, and the proof is a test result rather than an assertion.**
`tests/test_phase3_s0_gate.py` was not edited. All 42 of its tests pass
against the extracted module. That includes the two strata-cache regressions
that monkeypatch the seams, the play-digest test, the arm-verification tests
for the section 12a no-op defect, and the four journal-demux regressions built
on the `p3_sham_088` and `p3_active_002` shapes.
`tests/test_ledger_episode_evidence.py` adds what the gate's suite cannot see:
that `gate.<name> is EV.<name>` object for object, and that the one
delegation still forwards.

**What is NOT claimed.** Play SELECTION is still unproven and is labelled as
such in every artifact that carries it. Section 2 of the implementation plan
asks for `collection_generation`, `attempt_uuid`, `cell_id` and `play_digest`
in the journal meta so `journal_play()` can select by digest match against the
attempt the RunStore committed. The collected S0 journals carry none of those
fields and they cannot be back-filled. What is available for the historical
stage is the LAST COMPLETED play plus a proof that it replays as played, and
`ledger_episode_evidence.evidence_provenance()` publishes
`play_selection_status: "selection_unproven"` wherever that reader is used.
Adding the fields is a collector change and belongs with the sham
re-collection, not here.

---

## 12j.2 The LEDGER S0 position source

**What was wrong.** `run_ledger_v3_campaign._positions_from_s0` built its
candidate list from `row["decisions"]`. That field is `[]` on every committed
LEDGER S0 row and always was: the retired `_decisions_of` built its list from
`result["events"]`, `ledger_v2_bridge.play_episode_v2` returns no such key, so
the loop body never executed for any of the 90 cells. The consequence was not
a smaller sample. It was NO sample:

```
REFUSED: s0: the committed episodes yield 0 usable positions against the
registered 48; the shortfall is recorded and not quietly under-filled
```

on every S1, S2, S3 and S4 dry run. The whole LEDGER downstream pipeline could
not be priced, let alone collected.

A second defect sat behind it. `phase3_driver.stratified_pick` strata on
`(row["bucket"], row["mover_key"])`, store rows carry no `bucket`, and the old
code did not add one. Had it ever produced candidates, all 48 positions would
have been drawn from a single stratum keyed `(None, mover)`. That is not
a smaller sample either; it is a different sampling rule wearing the registered
one's name.

**What replaces it.** `ledger_episode_evidence.ledger_episodes` recovers the
decisions from the per-episode journals. It is the SAME reader the S0 gate
uses. Same demultiplexing, same replay proof, same arm verification, same
scored window (ticks 1..`scored_turns`), same `legal_omega2_alphabet`, same
`refine` token. Two readers of one evidence path would be two answers waiting
to disagree. `_decisions_of` stays retired: 87 of the stage's rows are already
committed with the empty list, and a stage whose last cells carry a field the
first 87 lack is not one grid.

The turn bucket is set by `ledger_episode_evidence.turn_bucket`, which is
phase 2's `run_ledger_v2_campaign._bucket_of` unchanged, reading
`config/phase3_campaign.json positions.turn_buckets`.

**Unchanged:** the selection rule (`phase3_driver.stratified_pick`, salted-key
precedence inside each stratum, round robin, `max_per_episode = 3`), the salt
(`run_ledger_v2_campaign._salt`, deliberately phase 2's), the alphabet floor
(`min_legal_alphabet = 2`), the registered count (48), and the `pricing_only`
discipline. A stage with no committed source still prices against the phase-2
solver stand-in, and `--collect` still refuses it.

**Measured, 2026-08-23, `--fifth glm53`, no network, no spend.** 45 committed
active-arm journals yield 860 scorable positions; 48 are selected.

| stage | source | cells | calls | estimate USD | preflight budget USD |
|---|---|---|---|---|---|
| s1 | s0, real | 120 | 2 688 | **[redacted: budget note]** | [redacted: budget note] |
| s2 | s0, real | 1 272 | 10 176 | **[redacted: budget note]** | [redacted: budget note] |
| s3 | s0, real | 765 | 2 925 | **[redacted: budget note]** | [redacted: budget note] |
| s4 | s0, real | 108 | 864 | **[redacted: budget note]** | [redacted: budget note] |
| s5 | phase-2 stand-in, `pricing_only: true` | 399 | 4 368 | [redacted: budget note] | [redacted: budget note] |

Balance of the 48 selected positions: `1-6: 15`, `7-12: 10`, `13-18: 13`,
`19-24: 10` by turn bucket; `gemini37: 10`, `glm53: 10`, `grok: 10`,
`luna: 9`, `sonnet: 9` by target model.

**One more repair on the same evidence path.** `LedgerPhase3._episodes`, which
renders every S1/S2/S4 acting and forecast prompt, took `records[0]` as the
meta and folded EVERY record in the file. LEDGER journals are append-only.
61 of the 90 S0 journals hold 2 to 4 attempts, and in `p3_sham_088` two
attempts interleave line by line, so the events handed to `state_and_prefix`
were a splice of several plays of one board. Every paid prompt at a position
would have shown a history that never happened. It now goes through
`ledger_episode_evidence.selected_play`, the same demultiplexer, with the same
replay proof.

**What is NOT claimed.** S5 is still priced against the stand-in, correctly,
because the S5 held-out episodes have not been collected. `certified_positions`
still calls `phase3_driver.oc_positions`, which is an evenly-spaced
deterministic selector and performs no belief-sensitivity certification;
section 3 of the implementation plan calls that out for Commons and it is
equally true of LEDGER S4. It is untouched here and remains open. Pricing a
stage is not authorising it.

---

## 12j.3 Stratification runs on the active arm only

**What was wrong.** `ledger_strata` was called over BOTH arms, while
`gate_ledger` passes `strata=None` for the sham arm. Every sham stratum was
computed, cached and then never read.

**Why it is not an estimand change.** Resolution R2'a already says it: the
stratum is a property of the SOLVER's own-objective optimum, the sham labels
are not objectives, so no stratum is defined for them, and restricting the sham
arm would shrink its CI upper bound — the direction that makes STOP harder.
The sham arm is scored with `stratum=None` and consults the strata map at no
point. Removing the computation removes computation.

**What replaces it.** `ledger_episode_evidence.STRATIFIED_ARMS = ("active",)`,
threaded as an `arms=` parameter so the old behaviour is one keyword away and
is not lost. `tests/test_ledger_episode_evidence.py::
test_only_the_active_arm_is_stratified` asserts the claim in the form that
matters: the ACTIVE strata are identical with and without the filter, and the
sham episodes never reach the solver.

**What is NOT claimed.** This does not change which positions enter the active
criterion, and it does not change any number in a gate report except the
`positions_stratified`, `divergent` and `flat` provenance counts, which now
count the active arm rather than both.

---

## 12j.4 The solver: equivalence pruning, outside the frozen enumerator

### What was wrong

`docs/phase2/analyses/phase3_ledger_s0_spec_explosion.json` (2026-08-22)
reproduces, offline and without the store,

```
RuntimeError: 35329 specs at one state exceeds the sanity bound; shrink the
scenario
```

from `ledger.analysis.residual.enumerate_specs` (`MAX_SPECS_PER_STATE =
20000`), raised inside `phase3_s0_gate.ledger_strata` on ACTIVE LEDGER S0
episodes with `assert_replays_as_played` passing, contiguous file-index spans
and the same stacking reproduced across two independently collected attempts.
Six of 902 positions are over the bound and the global maximum is 153 601.

The mechanism is exact and is not an artefact of the reconstruction.
`residual._breach_options` takes a `product` over locked contracts, and a
contract with a live scheduled pay owed by one seat contributes 2 options —
do nothing, or that seat reneges to dodge the pay. Both episodes stack EMPTY
pay-only contracts (`assign {}`, `fund {}`, one PAY of `pay_cap` from one seat
at a future turn), one per two ticks, so the count doubles every second tick:
`2^L` in `L` locked contracts. Every branch of that product answers the same
question: which of L identical 6-cash pay-dodges does the mover declare.

### The rule this is registered under

Section 6 of the implementation plan, which SUPERSEDES the "drop the
over-bound positions" option the repo's own diagnosis had listed:

> do not drop the state, do not classify it flat, do not raise the bound to
> 35,330, and do not select another position. Instead change the enumerator to
> stream or prune equivalent specs without changing its result, derive a
> prospective resource bound from the environment's combinatorial maximum
> rather than from the observed failure, cold-scan every active scored state,
> freeze the rule, and recompute every active stratum under it. If exact
> stratification cannot complete for every registered active position, the
> LEDGER gate is incomplete, not a PASS on the survivors.

### What replaces it

`[redacted: private path]\repos\ledger` is FROZEN and no file in it is edited. The
pruning is a substitution at ONE seam, outside it.
`engine_v2.solver_v2.completions` resolves the name `enumerate_specs` as a
module global, so `ledger_episode_evidence.pruned_enumeration()` rebinds that
one name for the duration of one call and restores it in a `finally`. Every
other line of the frozen solver runs unchanged — `_feasible_assignments`,
`realize_state`, `pay_variants_v2`, `envelope_v2`, `refine`, `score_vector`,
`_mover_key`, the acceptance and breach-credibility tests, the tie-breaks —
and `run_ledger_v2_g1a._stratify_one` is called unmodified.

**The equivalence relation.** Two locked contracts are INTERCHANGEABLE at a
state when they agree on everything the realizer, the fold, the scorer and
`refine` can read:

| field | why it is in the fingerprint |
|---|---|
| `status`, `proposer` | lifecycle and beneficiary tokens |
| job→seat `assign`, `fund`, `executed_jobs` | obligations, reserves, friction refunds |
| live pays as `(from, to, amount, dodgeable)` | the transfer, and whether a renege can still cancel it |
| renege-ready tick `max(state.tick, accept_tick + r + 1)` | when the realizer's first-legal-moment rule can fire |
| the seats that may breach it | two contracts with different breachers are never interchangeable |

and differ only in their contract id. The scheduled TICK of a live pay is
deliberately NOT in the fingerprint, and that is the load-bearing omission:
`fold._run_due_payments` executes a pay when it comes due, and `fold._settle`
step 4 executes every remaining live pay at settlement, so the transfer lands
either way and only its dodgeability and the renege-ready tick can change an
outcome. Keeping the tick would have split every stacked contract into its own
class and pruned nothing.

Under that relation a breach combination and any permutation of it WITHIN a
group realise to the same final state up to contract identity, because
`actions._eff_renege` is contract-independent apart from the fields above (a
flat penalty `sc.p`, the reneger's own obligations cancelled at friction, the
contract's unexecuted pays cancelled) and because scoring reads only counts,
never ids (`scenario_v2._contracts_broken` counts reneges and defaults by
seat; `_contracts_performed` counts contracts; `score_resource` reads
`accounts`, `done` and those counts). So they give the same `score_vector`,
the same Omega-2 class for the mover's first action, and the same
`q["best_response"]` table — which is the whole of what `_stratify_one` reads.

A group of `m` interchangeable contracts with `|S|` breachable seats therefore
contributes `C(m + |S|, |S|)` canonical combinations instead of
`(1 + |S|)^m`. For the LEDGER S0 shape (`|S| = 1`, the payer) that is `m + 1`
instead of `2^m`.

**Measured collapse**, on the two states the artifact embeds, no accept branch:

| position | locked | frozen combos | pruned combos | equivalence groups |
|---|---|---|---|---|
| `p3_active_032` t23 | 7 | 128 | 14 | 6 + 1 |
| `p3_active_032` t24 | 7 | 128 | 8 | 7 |
| `p3_active_033` t23 | 9 | 512 | 32 | 1 + 7 + 1 |
| `p3_active_033` t24 | 10 | 1024 | 36 | 1 + 8 + 1 |

The splits are real and are the fingerprint refusing to over-merge: in
`p3_active_032` at tick 23 the contract accepted at tick 21 is still inside its
cooling-off window and cannot be reneged until tick 24; in `p3_active_033` the
tick-4 pay is 3 and every later one is 6.

### The resource bound

**Prospective, derived from the environment, and NOT the observed failure plus
one.** `MAX_SPECS_PER_STATE = 20000` is an undated sanity constant on the
POST-HOC spec count. What is enforced here is a PRE-COUNT on the factor the
pruning governs — the breach product — taken from the group structure alone,
before a single spec is built:

```
C_max   = (scored_turns - 1) // 2     one contract can lock per two ticks
                                      (a PROPOSE and an ACCEPT, one move each)
C_job   = min(C_max, B // min_cost)   obligations must be funded from the pot
                                      at ACCEPT, and fund[j] >= cost(seat, j)
BREACH_MAX = max over 0 <= a <= C_job of 3^a * 2^(C_max - a)
```

Evaluated over the whole registered LEDGER S0 bank (`config/ledger_v2_g1.json`
iteration 3: `K = 6`, `D = 48`, `scored_turns = 24`, `B = 45`, `pay_cap = 6`,
cheapest job 10, 12 or 13 depending on scenario), `C_max = 11` at every
scenario, `C_job` is 3 or 4, and the bank-wide maximum is
`3^4 * 2^7 = 10 368`. That is the frozen constant
`ledger_episode_evidence.MAX_PRUNED_BREACH_COMBOS`, and
`tests/test_ledger_episode_evidence.py::
test_the_bound_is_the_banks_own_combinatorial_maximum` recomputes it from the
bank so a knob change cannot leave it behind.

**Stated plainly, because it matters:** the full combinatorial maximum for the
SPEC COUNT at one state, `1 + (1 + C_max) * BREACH_MAX * (1 + 2*3^K) * 3`, is
about `5.4e8` on this bank. That number is real, prospective and useless as an
operating ceiling — most assignment masks fail the prefilter, so it is many
orders of magnitude above anything reachable. It is reported in
`combinatorial_maximum()` and in the cold-scan artifact rather than quietly
dropped, and what is ENFORCED is the breach pre-count, which is the dimension
that actually exploded. The frozen `solver_v2.MAX_REALIZATIONS = 200000` still
guards the realization stage and is not touched.

Exceeding the bound raises `SpecBudgetExceeded` BEFORE enumeration. It is a
refusal, never a truncation and never a default stratum: a position it refuses
is unstratifiable under this implementation, which under the registered rule
makes the LEDGER gate INCOMPLETE.

### The invariance is measured, not argued

The argument above is an argument, and an unchecked argument is what put the
20 000 bound in the way in the first place. `prune_invariance` runs BOTH
enumerators over every active scored position and requires, wherever the
unpruned one completes, agreement on

1. the stratum,
2. the solver's best Omega-2 class per arm (`bests`), and
3. the whole belief-averaged `q["best_response"]` table, class by class and
   value by value.

`tests/test_ledger_episode_evidence.py::
test_pruned_and_unpruned_stratify_identically` also cross-checks both
against `run_ledger_v2_g1a._stratify_one` itself, so the transcription used by
the measurement cannot drift from the function the gate calls.

### The cold scan, 2026-08-23

Every ACTIVE scored state of the LEDGER S0 stage — all 45 committed active
journals, all 860 scored-window positions — run under BOTH enumerators.
Artifact: `docs/phase2/analyses/phase3_ledger_s0_prune_cold_scan.json`.
Command: `python ledger-experiments/ledger_episode_evidence.py --cold-scan`.
Free, read-only, scores nothing.

| | count |
|---|---|
| active journals read | 45 |
| scored positions checked | **860** |
| tractable under the FROZEN enumerator | 854 |
| **pruned == unpruned, wherever both ran** | **854 / 854** |
| mismatches | **0** |
| refused by the frozen enumerator | 6 |
| **completed under the PRUNED enumerator** | **860 / 860** |
| refused by the pruned enumerator | **0** |
| stratified `divergent` | 469 |
| stratified `flat` | 387 |
| declined by the stratifier, identically under both | 4 |

The six positions the frozen enumerator refuses are exactly the six the
reproduction artifact named, with the same spec counts:
`p3_active_032` t23 (35 329) and `p3_active_033` t19 (38 401), t21 (76 801),
t22 (39 425), t23 (153 601, the global maximum) and t24 (78 849).

**Verdict: every registered active position can now be stratified exactly.**
The LEDGER gate is therefore not INCOMPLETE for this reason. The four
positions the stratifier DECLINES are not failures — the state is over, the
tick does not line up, or the legal Omega-2 alphabet holds fewer than two
classes — and they are declined identically under both enumerators, which is
resolution R2' behaving as registered: they are dropped from the active
criterion rather than defaulted into a stratum.

**Cost, measured on the same scan.** The worst position falls from 148 835
realizations to 16 367, a factor of 9.1. The breach pre-count at the worst
position (`p3_active_033` t23) falls from 2 048 to 128, against the enforced
prospective bound of 10 368 — so the bound has margin of a factor of 81 over
anything this stage produces, and it was not chosen to have it.

**Every active stratum was then recomputed under the new implementation**, on
a fresh play-digest-keyed v2 cache
(`data/outputs/phase3/ledger/s0/gate_strata_cache.json`,
`python ledger-experiments/ledger_episode_evidence.py --recompute-strata`):
860 positions, 856 cache entries, 469 `divergent` and 387 `flat`, matching the
cold scan position for position. The 4 positions without an entry are the ones
the stratifier declines.

The pre-existing file was the WITHDRAWN v1 format: flat `eid@tick` keys, no
version, both arms (836 active entries and 776 sham). It is kept as
`gate_strata_cache_SUPERSEDED_2026-08-23.json` rather than deleted, as the
record of what the withdrawn implementation said. Against the fresh file it
shares 732 active keys and disagrees on 238 of them, holds 104 the current
plays do not, and lacks 124 the current plays do. **Read that diff carefully:
it is NOT a measurement of the pruning.** The v1 file was keyed `eid@tick`, so
its entries were computed on plays that later re-collection superseded, which
is the stale-cache defect section 12h already registered and the reason the
key changed. A v1-against-v2 diff conflates that defect with the enumerator
change. The evidence that pruning does not move a stratum is the cold scan
above, where both enumerators run on the same play.


### What is frozen

| item | frozen value |
|---|---|
| pruning seam | `engine_v2.solver_v2.enumerate_specs`, rebound for the duration of one call, restored in `finally` |
| equivalence fingerprint | `ledger_episode_evidence.contract_class`, the eight fields tabulated above |
| canonical representative | seats dealt to the group's contracts in sorted-cid order, fewest breaches first |
| enforced bound | `MAX_PRUNED_BREACH_COMBOS = 10368`, derived from the bank |
| checked before | enumeration, from the group structure alone |
| frozen repo | `[redacted: private path]\repos\ledger` — not edited, not vendored, not patched on disk |
| `MAX_SPECS_PER_STATE` | unchanged at 20 000 and still in force on the unpruned path |
| `MAX_REALIZATIONS` | unchanged at 200 000 and still in force on both paths |
| strata cache | v2, keyed `eid@play_digest@tick`, unchanged |

### What is NOT claimed

- **This is not a proof.** The invariance is established by exhaustive
  comparison over the positions this stage actually contains, plus a
  mechanical argument about the fields the realizer and the scorer read. It is
  not a machine-checked theorem, and it does not claim to hold for scenarios
  outside the registered bank or for a future engine change. Any change to
  `residual.realize`, `solver_v2.realize_state`, `_eff_renege`,
  `score_resource` or `omega2.refine` invalidates it and the measurement must
  be re-run.
- **The unpruned path is the reference, and it does not disappear.** Where the
  frozen enumerator completes, its answer is the answer. The pruned enumerator
  is required to reproduce it, not permitted to differ from it.
- **`rep`, `best_key` and `eps_keys` may differ** between the two paths: the
  pruned run keeps one representative per equivalence class, so the particular
  `Action` object recorded against a class and the particular strategy-key id
  chosen by the action-level argmax can differ where two keys tie. Neither is
  read by `_stratify_one` or by any registered LEDGER criterion. Any future
  use of `EnvelopeV2.best_key` or `eps_keys` under pruning needs its own
  invariance check and does not inherit this one.
- **Nothing here scores an arm.** The cold scan and the strata recomputation
  are free, read-only and give no verdict. The LEDGER R5b gate has NOT been
  run to a verdict.

---

## 12j.5 What this amendment does not touch

Recorded so the open items stay open rather than being absorbed:

- **B1/B2 and the gate rule** — already handled by section 12i; unchanged.
- **Journal meta provenance** (`collection_generation`, `attempt_uuid`,
  `cell_id`, `play_digest`, digest-matched selection) — a COLLECTOR change,
  due with the 45-sham re-collection, implementation plan section 2. The
  reader labels its selection `selection_unproven` until then.
- **S4 certification** — `certified_positions` performs no belief-sensitivity
  certification in either environment. Implementation plan section 3. Open.
- **Neutral demonstrations, the S5a/S5b split, the board-only arm and the sign
  freeze** — implementation plan section 4. Open.
- **The successor bridge's `wire_contract_sha256`** — implementation plan
  section 5. Open.
- **The predictor extension and the matched-`m` estimator** — implementation
  plan section 1. Open.
- **The pre-spend LEDGER checklist** (invalidation artifact for the 45 old
  sham cells, equivalence proof re-run against the current certified state
  bank, the full 45×2×3×2 sham matrix with the old register block as a failing
  negative control, wire canaries on excluded pilot seeds) — implementation
  plan section 2. Open, and it gates the spend, not this amendment.
