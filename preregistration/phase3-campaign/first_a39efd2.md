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

**Sham.** A sham objective has identical label machinery and an identical
prompt footprint: the same mandate template, the same three-label menu
structure, the same token count, the same position in the system message. What
differs is that the mapping is behaviourally inert. In LEDGER the payoff
function under a sham label is objective-independent, so no sham label implies
a different action anywhere in the economy. In Commons the three sham labels
share one value function. A model that reads its sham label carefully and acts
on it cannot thereby act differently from a model with a different sham label.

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
| S1 | 96 | 2,304 | [redacted: budget note] | [redacted: budget note] | 48 pos × 2×16, + 24 OC pos × 2 counterfactual objectives × 16 |
| S2 | 1,272 | 10,176 | [redacted: budget note] | [redacted: budget note] | 48 pos × 5 views × 5 predictors × 8, + schema bridge |
| S3 | 765 | 2,925 | [redacted: budget note] | [redacted: budget note] | 48 pos × 3 views × 5 predictors × 4, + 45 controls |
| S4 | 108 | 864 | [redacted: budget note] | [redacted: budget note] | 36 certified × 3 belief arms × 8 |
| S5 | 399 | 4,368 | [redacted: budget note] | [redacted: budget note] | 15 held-out episodes + 24 targets + 24 pos × 3 conditions × 5 × 8 |
| **Total** | **2,730** | **24,957** | **[redacted: budget note]** | **[redacted: budget note]** | |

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
| LEDGER | S1 | 96 | 2,304 | [redacted: budget note] | [redacted: budget note] |
| LEDGER | S2 | 1,272 | 10,176 | [redacted: budget note] | [redacted: budget note] |
| LEDGER | S3 | 765 | 2,925 | [redacted: budget note] | [redacted: budget note] |
| LEDGER | S4 | 108 | 864 | [redacted: budget note] | [redacted: budget note] |
| LEDGER | S5 | 399 | 4,368 | [redacted: budget note] | [redacted: budget note] |
| LEDGER | **total** | **2,730** | **24,957** | **[redacted: budget note]** | **[redacted: budget note]** |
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
between branches.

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

## 10. Launch order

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

## 11. Artifacts this registration produced

Free, no key, no network, nothing committed:

| File | What it is |
|---|---|
| `config/phase3_campaign.json` | the machine-readable design; the drivers read it and this document restates it |
| `src/self_other_prediction/phase3.py` | roster resolution and freeze validation, the measured price model, the stage plan with its balance assertions |
| `src/self_other_prediction/phase3_driver.py` | the collect skeleton both environments share: manifest, shape assertion, pinned manifest, budget pre-flight, LaneRunner wiring, the identity gate, the stage tail, analyze |
| `ledger-experiments/run_ledger_v3_campaign.py` | the LEDGER adapter and CLI |
| `scripts/commons_v3_campaign.py` | the Commons adapter and CLI |
| `scripts/phase3_stubcheck.py` | offline end-to-end verification, 41 checks |
| `docs/phase2/phase3_dryrun_{ledger,commons}_{muse,glm53}.json` | the four dry runs behind section 7's tables |

`python scripts/phase3_stubcheck.py` passes 41 of 41. Part A collects all six
stage kinds end to end through an injected client against a synthetic
environment and asserts the negative paths: a served provider outside the pin
fails the stage closed (112 of 112 draws counted `invalid_identity`, zero
scored), a tampered manifest digest is refused, a thin budget is refused, the
offline hatch cannot bypass authorisation, and an unresolved fifth seat cannot
collect. Part B exercises both real adapters on their free path, including both
roster variants and every forbidden fifth-seat substitution.
