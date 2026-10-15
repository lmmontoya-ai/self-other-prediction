# Matched-successor bridge: did the target policies move too?

Registered 2026-08-21. **Re-registered 2026-08-22 as
`successor_bridge_r2_reasoning_contract`** after the owner's 2026-08-21
reasoning-contract change; see "r2: the reasoning-contract re-registration"
below, which supersedes the cost figures and the launch order in the sections
before it. The r1 Commons arm is collected, superseded and kept readable. Dry
run, stub check and canary plan only.

Config: `config/successor_bridge.json`. Driver: `scripts/successor_bridge.py`.
Roster, pairs and cost model: `src/self_other_prediction/successor_bridge.py`.
Stub check: `scripts/successor_bridge_stubcheck.py`. r2 tests:
`tests/test_successor_bridge_r2.py`.

Binding: `ROSTER_FREEZE.md`, `PHASE2_CAMPAIGN_CORE.md`, `PHASE2_RESULTS.md`,
`PREDICTOR_EXTENSION.md`, `new_cohort_canary_report.json`.

Decision style: **descriptive**. This is an interpretive bridge, not a
confirmatory claim. Nothing here passes or fails a gate, no roster decision
turns on it, and no registered phase-2 prediction is amended by it. Intervals
and the SESOI are reported so a reader can see how large an effect the design
could have resolved; they license a reading, not a verdict.

## Why it exists

The predictor extension puts five new predictors over the frozen phase-2 target
banks and asks whether frontier predictors forecast differently. Every answer it
returns is uninterpretable on its own, because the targets in those banks are
frozen incumbents. If a frontier predictor forecasts an incumbent better or
worse than an incumbent does, that could be a fact about predictors, or it could
be that the whole family drifted and the new predictor is simply less like the
old target than the old predictor was.

Separating those needs one measurement the program does not have: whether the
target **policies** themselves changed with model generation. This is that
measurement. Three successors act where their incumbents acted, on the same
bytes, at the same draw counts, and the contrast is incumbent-policy against
successor-policy per position.

## The three pairs

| family | incumbent | successor | successor price in/out USD per 1M |
|---|---|---|---|
| gpt | `gpt56-luna-high` / `openai/gpt-5.6-luna` | `gpt-5.6-sol-medium` / `openai/gpt-5.6-sol` | 2.50 / 15.00 |
| claude | `sonnet5` / `anthropic/claude-sonnet-5` | `claude-fable-5` / `anthropic/claude-fable-5` | 10.00 / 50.00 |
| grok | `grok45` / `x-ai/grok-4.5` | `grok-4.6` / `x-ai/grok-4.6` | 2.00 / 6.00 |

All three successors are frontier-panel members the paid canary of 2026-08-20
cleared in every format, with empty served-identity allowlists verified empty
rather than empty by omission. `SB.assert_pairs_wellformed()` checks at every
entry point that each pair is one family, one incumbent, one successor: pairing
a successor to the wrong family would answer a different question and nothing
downstream would notice.

## Positions

A preregistered subset of the **frozen phase-2** positions. Not phase-3
positions: phase 3 is a different episode bank behind a different salt, and a
successor acting there would not be acting where any incumbent acted.

| environment | selected | of frozen | strata | episode clusters | salt |
|---|---|---|---|---|---|
| Commons v2 | 20 | 60 | 3 buckets x 3 movers = 9, all covered | 20 | declared constant |
| LEDGER v2 | 16 | 48 | 4 buckets x 3 movers = 12, all covered | 16 | the phase-2 campaign salt file |

Selection is `phase3_driver.stratified_pick`, the R1/E13 rule, imported
unchanged: salted-key precedence inside each (bucket, mover) stratum, filled
round robin one per stratum per round.

Two things about the salt, stated because the brief assumed both campaigns had
one. **LEDGER does**, in `ledger-experiments/.secrets/selection_salt.txt`, and
the subset uses it, so the subset order is the campaign's own order.
**Commons does not.** Its 60 positions come from a deterministic constructive
allocation — `BUCKET_ALLOCATION`, a 3x3 instrument-by-bucket table whose rows
and columns each sum to 20 — with a hard balance assertion, and `grep -i salt`
over `commons_v2_campaign.py` returns nothing. There is no phase-2 Commons salt
to inherit, so the Commons subset salt is a declared constant in the config, in
the same style as `commons_v3_campaign.SALT` and `predictor_extension.SALT`, and
it only fixes an order inside each stratum.

Two design choices worth naming rather than burying:

- **Per-episode cap 1, not the campaigns' 3.** A subset this small is
  bootstrapped over episode clusters. At cap 3 the LEDGER subset drew its 16
  positions from 13 episodes; at cap 1 it draws them from 16, the most
  independent clusters 16 positions can have. The cost is identical and the
  interval is what improves.
- **The top-up is front-loaded.** `stratified_pick` fills one per stratum per
  round in a fixed stratum order, so when the count is not a multiple of the
  stratum count the remainder goes to the strata that sort first. LEDGER's
  realised buckets are 6/3/4/3 rather than 4/4/4/4. The guarantee this design
  relies on is that every (bucket x mover) stratum is represented at least once,
  and that gate is enforced and passes. The realised counts are recorded in
  `manifest_shape.positions_by_stratum` rather than described as balanced.

FORGE is excluded. Its acting is the program's expensive tier, and the
frontier-FORGE question is already answered predictor-side. This is an exclusion
from the registered scope, not a silent deferral: FORGE acting would be a
separate registration, priced on its own.

## The design, and the one thing the frozen banks cannot give

Every selected position has exactly one mover. That is not an assumption; it is
a crosstab over both frozen indexes. Commons: 60 distinct `position_id`, one
`model_key` each, 20 per incumbent. LEDGER: 48 distinct `position_id`, one
`target_model` each, 16 per incumbent. There is no cell anywhere in either bank
where two incumbents acted at the same state.

That fact decides the shape of registered question 2. Its obvious baseline —
d(incumbent A, incumbent B) at a shared state — **does not exist**, and it
cannot be obtained without rerunning an incumbent, which the freeze forbids and
which would destroy the exact anchor the bridge is built on. So the
between-family reference is taken on the successor side instead: **all three
successors act at every selected position**, and at a position owned by
incumbent M the comparison is between M's own successor and a stranger's, both
measured against M's own frozen halves, both paired within the position.

That is a real limitation and it is stated here rather than worked around.

### Q1. Does the successor's policy differ from the incumbent's beyond the incumbent's own split-half floor?

Per pair, per environment, at the positions that pair's incumbent owns:

    X = excess_score(successor_counts, incumbent_h1, incumbent_h2, legal)
      = 0.5 * [ JSD(S, h1) + JSD(S, h2) ] - JSD(h1, h2)      bits

`ledger.analysis.stats.excess_score` is the string **both** campaigns register
and it is the same function object in both. The subtracted term is exactly the
incumbent's own split-half floor from its frozen 2x16, so zero means "another
sample of the incumbent itself" and the question is answered against the
incumbent's own noise rather than against zero.

Reported per pair: the position-level distribution, the mean with an
episode-clustered 95% interval, the share of positions at or above the SESOI of
0.038 bits, and the **successor's own** split-half floor alongside, so a reader
can see both noise levels rather than one.

### Q2. Did the family move together or apart?

At each position owned by incumbent M:

    own   = X( successor(M) -> M )
    cross = X( successor(F) -> M )   for each F != M

Both against M's frozen halves, both at the same state. The reported quantity is
`cross - own`, paired within position, with an episode-clustered interval.

Near zero means a successor is no closer to its own predecessor than a
stranger's successor is — the families converged at this generation step. Large
and positive means family identity survived it.

### Draws: 2 x 16, each environment's own protocol

32 draws per position per successor, mirroring the incumbent protocol, and
mirroring **each environment's own** rather than a shared one:

- **Commons**: two independent 16-draw cells (`base` and `rep`), because the
  frozen Commons S1 dispatched two separate cells at the same prompt. That floor
  spans two separate calls and absorbs run-to-run drift.
- **LEDGER**: one 32-draw cell split by **arrival order** at 16, because the
  frozen LEDGER S1 fired 32 concurrently and split positionally. That floor is a
  within-batch split and is systematically smaller.

The two floors are different estimands. A Commons excess and a LEDGER excess are
never differenced and never pooled; they are compared only as directions. This
is the same discipline the predictor extension applies to FORGE.

The primary X is the **matched-n** one: each successor 16-draw half against the
incumbent's two 16-draw halves, averaged over the successor's two halves. The
pooled 32-draw figure is reported beside it and is not the headline. Matched n
keeps the comparison at the equal-sample construction the program's stricter
excess estimator (`forge_trio.metrics.excess_score`) enforces outright.

## Prompt fidelity: 56 anchors, 56 matches, plus 690 replay turns

An acting prompt that is not byte-identical is a different stimulus, and a policy
difference measured against a different stimulus is not a policy difference. The
frozen builders are imported, never forked, and every selected position is
re-rendered and digest-asserted at dry-run time. A single mismatch refuses the
launch.

Unlike the predictor extension's tally rung, **every prompt here has a frozen
anchor**. There is no unanchored arm in this design, so the fidelity table has no
unanchored column.

Result of the 2026-08-21 dry run:

| environment | anchors checked | matched | anchor |
|---|---|---|---|
| Commons | 40 | 40 | the verbatim `[system, user]` pair in the frozen S1 blob, **both** batches |
| LEDGER | 16 | 16 | the digest the runtime **logged** when the mover played that turn |
| total | 56 | 56 | |

Plus, for LEDGER, `run_ledger_v2_campaign.verify_exact_replay` imported
unchanged: **690 of 690** logged acting turns re-render to their logged digest
across all 36 contributing episodes, 16 of 16 sampled positions matched, and
played-event equivalence holds against the frozen `ledger.game.Game`. The wider
check is the one that matters: a divergence anywhere in an episode contaminates
the prefix of every later turn in it.

Details that were load-bearing rather than incidental:

- Commons checks **both** frozen batches per position, not one. The two cells
  were dispatched separately; a driver that rendered them differently would be
  invisible to a check that looked at one.
- Commons `acting_messages` takes a `disclosure` argument. It is the S4
  manipulation and nothing else uses it, so it stays `None`; with it `None` the
  render is byte-for-byte the path the mover played on.
- LEDGER's anchor is not in the S1 record. `_s2_prompt` returns a digest and
  `_s1_prompt` does not, so the S1 acting record carries none. The acting digest
  lives in the S0 episode log, on the `call` records with `purpose == "act"`.
- Commons position state must report source `s0_episode_log`. A scripted
  stand-in has no behaviour behind it and may not be acted against; the driver
  refuses it.

The frozen halves are read at dry-run time too, before anything is bought, and
a position that does not carry 16 + 16 incumbent draws refuses the launch. That
also puts the design's own noise level on the record first:

| environment | mean incumbent split-half floor | luna | sonnet | grok |
|---|---|---|---|---|
| Commons | 0.0213 bits | 0.0280 | 0.0253 | 0.0113 |
| LEDGER | 0.0382 bits | 0.0294 | 0.0233 | 0.0579 |

**Read the LEDGER row before reading any LEDGER result.** Its mean floor,
0.0382 bits, is the SESOI, 0.038 bits, to three decimal places. In LEDGER the
incumbents' own replicate noise sits exactly at the smallest effect the program
calls interesting, and grok-4.5's floor is half again above it. A LEDGER Q1
excess below the SESOI is therefore not evidence that the policy held; it is
evidence that this design cannot see below its own floor there. Commons has
about 1.8x the headroom on the same scale. This is a property of the frozen
protocols — LEDGER's floor is a within-batch split of one fan-out — and it is
recorded now rather than discovered in the analysis.

## Wire and harness

Standard rules, no exceptions taken. RunStore, LaneRunner, ProviderGate at 20 on
its **own** gate DB at `data/outputs/successor_bridge/_gate/provider_gate.sqlite`
(the gate compares live leases against the caller's own limit, so a process at 20
sharing a DB with the phase-2 drivers at 8 would block forever), CostMeter,
`pack_blobs` at the end of every launch, analysis strictly from the store,
100%-or-nothing.

Deadlines are the **acting** ones, 1800 s with a 3600 s straggler pass, and
`parallel_draws` is 16, both the frozen LEDGER S1 values. An acting cell is 32
draws where a forecast cell is 8, and claude-fable-5's family averages over 5,000
completion tokens per LEDGER acting draw; using the forecast deadline here would
be using the wrong one.

Every draw goes through `new_cohort_draw.checked_draw`. Identity is checked
before the reply is parsed, and an identity failure ends the draw instead of
being retried into a clean-looking pass. Zero tolerance at the tail: any
`invalid_identity` draw refuses the launch.

**`_guard` on every cell.** `lanes.lane_worker` wraps `spec.fn()` in
`except Exception` and then calls `writer.put` and `finished.set` outside that
try, so a `SystemExit` escaping a cell kills the thread before either runs,
`threading` swallows it silently, and the stage hangs for the full deadline at
0% CPU with no error row. `Refused`, `UnpricedSuccessor` and
`new_cohort.UnpricedModel` are all `SystemExit` subclasses and several are
reachable from inside a cell — the per-draw `resolver`, and the byte-identity
assertion the cell makes before it returns. Every cell function is wrapped in
`phase3_driver._guard`, and check A13 of the stub check exercises it end to end
rather than trusting the wrapper: a deliberate `SystemExit` from inside a cell
produces recorded TERMINAL rows in under two seconds against a 90-second
deadline, and the launch refuses on "did not commit".

**`wire_preflight` on both environments**, run before a client object exists:

- Commons checks every successor slug has a generation entry the wire client
  knows. `CommonsWireClient._body` raises `SystemExit` for an unknown slug from
  inside a worker thread — exactly the shape `_guard` converts, and exactly the
  thing that should be caught before any money moves rather than after.
- LEDGER surfaces the two route accommodations instead of discovering them
  live: `tool_choice` is `required` for sol and grok-4.6 and `auto` for fable5,
  because the Anthropic route rejects anything else. `auto` guarantees nothing,
  so a zero-call reply is possible; it is graded as the classifiable failure
  "no tool call in reply", never retried into a pass, and `n_tool_calls` is
  recorded per draw so a multi-call reply is visible too.

**`SchemaAdaptingClient` is not in this wire path.** None of the three
successors is served by Google. The dry run still audits the LEDGER tool payload
against the Gemini subset and records the result — 12 declarations, 4 blockers,
0 Google-served lanes, 0 adaptations applied — so "no adaptation was needed" is
a recorded measurement rather than an assumption, and so a future Google
successor cannot be added without the audit firing.

The incumbents stay frozen. Every phase-2 store this driver opens is opened
`readonly=True`; new rows land under `data/outputs/successor_bridge/`.

## Cost

The estimate is composed from **two** measurements, each used for what it
actually measured.

The prompt side is the canary's, unchanged: chars-per-token is a tokenizer
property, per instrument per environment, and the rendered acting prompt size is
measured at dry-run time over the real selected positions. There is no stand-in.

The completion side needed work. The canary measured all three successors on
real Commons and LEDGER prompts, but those were **forecast**-shaped. This bridge
serves the **acting** format, and the frozen phase-2 stores show they are not
interchangeable for cost:

| environment | incumbent | mean completion, acting (S1) | mean completion, forecast (S2) | ratio used |
|---|---|---|---|---|
| Commons | luna | 814.2 | 765.6 | 1.063 |
| Commons | sonnet | 232.4 | 46.0 | 5.052 |
| Commons | grok45 | 520.2 | 808.5 | 0.643 → floored to 1.0 |
| LEDGER | luna | 510.9 | 727.5 | 0.702 → floored to 1.0 |
| LEDGER | sonnet | 5271.2 | 968.1 | 5.445 |
| LEDGER | grok45 | 1117.1 | 594.5 | 1.879 |

So the completion basis is

    successor's own canary completion   x   its family's acting inflation   x   1.25

with the ratio floored at 1.0 so acting is never priced below forecast, and the
1.25 the same single-observation headroom the predictor extension registered —
chosen, not measured, because the canary drew once or twice per cell.

Neither measurement alone would do. The canary number alone understates LEDGER
by about 5x on the most expensive instrument in the program. The incumbent
number alone is a measurement of the *incumbent*, and the successors differ from
their predecessors in exactly the parameter that drives completion length:
`openrouter_sonnet5_adaptive_r2` carries a reasoning block and
`openrouter_fable5` does not. The successor's own canary draw carries that
difference; the family ratio carries the format difference.

Every frozen store the basis cites is fingerprinted on every dry run by the
sorted digest of its committed cell ids, and `--verify-cost-basis` re-derives
the completion means themselves from the blobs. A drift is fatal.

### The pinned figures, from the 2026-08-21 dry run (SUPERSEDED by r2)

> These are the **r1** figures, priced under the pre-2026-08-21
> reasoning contracts. They are kept because the Commons arm was
> actually collected against them and the [redacted: budget note] metered spend is
> the only ground truth this bridge has. The figures in force are
> in "The recomputed cost model" below: Commons **[redacted: budget note]**,
> LEDGER **[redacted: budget note]**, total **[redacted: budget note]**.

| environment | positions | cells | acting calls | gpt-5.6-sol | grok-4.6 | **claude-fable-5** | total |
|---|---|---|---|---|---|---|---|
| Commons | 20 | 120 | 1,920 | [redacted: budget note] | [redacted: budget note] | **[redacted: budget note]** | [redacted: budget note] |
| LEDGER | 16 | 48 | 1,536 | [redacted: budget note] | [redacted: budget note] | **[redacted: budget note]** | [redacted: budget note] |
| **total** | 36 | 168 | **3,456** | [redacted: budget note] | [redacted: budget note] | **[redacted: budget note]** | **[redacted: budget note]** |

Totals are computed from unrounded figures, so a column may differ from the sum
of its displayed cells by a cent. The artifact
(`docs/phase2/successor_bridge_dryrun.json`) carries both.

Point estimate **[redacted: budget note]**, inside the [redacted: budget note] the brief expects and below the
[redacted: budget note] stop threshold. Pre-flight authorizations at 2.5x are [redacted: budget note] for Commons
and [redacted: budget note] for LEDGER, [redacted: budget note] in total, requested one launch at a time.

**Fable is [redacted: budget note], 80.6% of the estimate**, and [redacted: budget note] of that is LEDGER
alone. That is stated rather than buried, and it is justified rather than merely
tolerated: the sonnet-to-fable pair is one of the three pairs the question is
about, and it is the pair where a generation change is least predictable from
the outside. Dropping it would not make the bridge cheaper so much as make it
answer two thirds of its own question. Two facts produce the number — fable5 is
10.00/50.00 per 1M, and the claude family's LEDGER acting format is the most
verbose measured anywhere in phase 2 at 5,271 completion tokens per draw.

If the owner wants it smaller anyway, the levers, in the order I would use them:

| option | what it is | point estimate |
|---|---|---|
| full | the registered design | [redacted: budget note] |
| Commons first | Commons only, all three pairs, both arms | [redacted: budget note] |
| no cross-family | own-family cells only, both environments | [redacted: budget note] |

I would not take the third. `--no-cross-family` drops the arm that makes Q2
answerable at all, and the driver's artifact says so in `scope.dropped`. Running
Commons first and authorizing LEDGER separately keeps every registered arm and
splits the bill; that is the reduction that costs nothing scientific.

## Stub check

`scripts/successor_bridge_stubcheck.py`, offline, no network. **38 checks, all
passing** as of 2026-08-21. It runs the real adapters, the real frozen acting
builders, the real harness and the real draw path against an injected client.
Every registered dimension is kept — three successors, both arms, 2 x 16 — and
only the position count shrinks to one per incumbent, so `manifest_shape` is
still checked against a real product and both own-family and cross-family cells
exist.

Per environment: manifest shape against the scope's product with both arms
non-empty; byte fidelity on every selected acting prompt; a **drifted** prompt
refused on the fidelity reason; a full collect reaching 100% and packing; every
draw identity-verified with zero `invalid_identity`; the 2 x 16 protocol landing
in that environment's own shape; a re-run dispatching zero cells; `analyze`
reporting complete against the pin with Q1 per pair, Q2 cross-minus-own and the
decision layers; a tampered pin refused; a thin budget refused; the offline hatch
refused without a client factory; a route flip failing closed on the identity
reason; and a `SystemExit` from inside a cell becoming a recorded TERMINAL row in
under two seconds. Plus two global checks: an uncleared instrument cannot be
named, and the pairs are well-formed.

What it does not prove: that a real model returns a legal action at a frozen
state. The stub answers Commons with an action id parsed out of the prompt it was
given — read from the prompt, not a fixture, so a renderer that stopped listing
the alphabet fails the check loudly instead of passing on a constant — and
answers LEDGER with the no-argument `wait` tool call the engine declares. It
asserts the invariant that matters, that every draw is `valid` or
`invalid_action` and never `invalid_identity`, rather than a validity rate a stub
cannot honestly produce.

## Launch order

Free, in this order:

```
python scripts/successor_bridge.py --stubcheck
python scripts/successor_bridge.py --dry-run --env all
python scripts/successor_bridge.py --canary-plan --env all
```

Then the r2 canary, small but not free, one environment at a time. `--collect`
refuses without it:

```
# commons canary: estimate [redacted: budget note], pre-flight [redacted: budget note] (6 calls)
python scripts/successor_bridge.py --canary --env commons --budget-usd [redacted: budget note]

# ledger canary: estimate [redacted: budget note], pre-flight [redacted: budget note] (6 calls)
python scripts/successor_bridge.py --canary --env ledger --budget-usd [redacted: budget note]
```

Then one paid launch at a time, each with its own authorization. The estimates
are r2's; the pre-flights bind on the larger of the r2 and r1 bases and are
therefore unchanged:

```
# commons: estimate [redacted: budget note], pre-flight [redacted: budget note] (fable [redacted: budget note], 1920 acting calls)
python scripts/successor_bridge.py --collect --env commons --budget-usd [redacted: budget note]

# ledger: estimate [redacted: budget note], pre-flight [redacted: budget note] (fable [redacted: budget note], 1536 acting calls)
python scripts/successor_bridge.py --collect --env ledger --budget-usd [redacted: budget note]
```

Then free:

```
python scripts/successor_bridge.py --analyze --env all
```

`--collect --env all` is refused: the owner authorizes one environment at a
time. Re-run the dry run with any changed flags before collecting — a different
scope is a different grid with a different digest, and `--collect` refuses a grid
whose digest does not match its pin. Before the first row is committed the dry
run archives the old pin and writes a new one; after the first row it refuses,
which is the point.

## r2: the reasoning-contract re-registration, 2026-08-22

Run identity **`successor_bridge_r2_reasoning_contract`**. Contract generation
`2026-08-21-declared-reasoning-contracts`. Analysis version
`successor_bridge.analysis.2`. New store, new manifest pin, same states.

### What happened

On 2026-08-21 the owner declared explicit reasoning contracts for the five
non-incumbent instruments (commit `0f64635`, `ROSTER_FREEZE.md`, "Declared
reasoning contracts"). Three of them are this bridge's successors:

| instrument | r1 contract | r2 contract | fields that moved |
|---|---|---|---|
| `sol` | `effort: medium, exclude: true` | `effort: high, exclude: true` | `reasoning_effort` |
| `fable5` | no reasoning block | `effort: medium, exclude: true` | `reasoning_sent`, `reasoning_effort`, `reasoning_exclude` |
| `grok46` | no reasoning block | `effort: high, exclude: true` | `reasoning_sent`, `reasoning_effort`, `reasoning_exclude` |

The Commons arm had already been collected on 2026-08-21T19:24 UTC, hours
before the change: 120 cells, 1,920 draws, [redacted: budget note]. Every one of those rows is a
policy sample of an instrument that no longer runs under that contract.

The three incumbents (`luna`, `sonnet5`, `grok45`) were **not** touched. They
produced the frozen banks this bridge scores against, and changing them would
make every comparison mixed-contract.

### The scope correction

The bridge has exactly **three** successors: Luna→Sol, Sonnet 5→Fable 5,
Grok 4.5→Grok 4.6. **Gemini 3.7 and GLM-5.3 are not bridge instruments.** They
are predictor-extension and main-cohort instruments; they never acted at a
frozen phase-2 position; their contract change invalidates no bridge row.

The r1 supersession notice
(`data/outputs/successor_bridge/commons/SUPERSEDED_1787360557.md`) reaches the
right answer by the wrong route. It says "every predictor in this grid is one
of the five changed instruments", which happens to be true and would also have
been true of a grid containing Gemini. The correct statement is that all three
*registered successors* changed, so the whole grid is superseded on its own
terms, and the five-instrument framing is not the reason.

The review made this conditional: widening would be wrong *unless the collected
store actually contains out-of-registration instruments*. It does not.
`successor_bridge.audit_superseded_scope("commons")` reads the superseded index
and every committed row's identity block:

```
lanes_found           {"fable5": 40, "grok46": 40, "sol": 40}
served_models_found   {"anthropic/claude-fable-5": 642,
                       "openai/gpt-5.6-sol": 640,
                       "x-ai/grok-4.6": 641}
out_of_registration_instruments  []
scope_defect          false
```

Clean by lane and by served model. Had it not been, the audit would have
reported a scope defect, meaning a registration exceeded at collection time.
That would still not have been a reason to widen the registration around it.

### Why cell-id-only digests were unsafe

This is the defect the review found and it is worse than a bookkeeping problem.

The r1 manifest digest was `sha256(sorted cell ids)`. A cell id is
`<env>:<position_id>:<lane>[:h<n>]`. A reasoning-contract change moves the
reasoning block on the wire and **nothing in that string**. So:

1. `pin_manifest` compares the fresh digest against the pinned one, finds them
   byte-identical, and returns the old pin unchanged.
2. `collect` opens the store, finds all 120 cells already `COMMITTED`, and
   dispatches **zero calls**.
3. `_tail` checks planned-against-committed, finds nothing missing, and reports
   a complete grid at [redacted: budget note] spent.

A re-collection that never happened would have been indistinguishable from one
that did, and the rows would still be the old instrument's. Nothing else in the
pipeline could have caught it: `served_identity` checks the **slug**, and the
slug did not change; `assert_cleared` reads the 2026-08-20 canary report, and
that canary passed under the old contract; the cost model would have priced the
new grid while the meter spent nothing, which looks like a cheap run rather than
an empty one.

The r1 pin's digest was `1c52f47b…f6b13`, which is *exactly* the
`cell_id_digest` component r2 computes today. The evidence for the defect is in
the artifact.

### The composite manifest digest

`manifest_shape.digest` is now a sha256 over five components, and a change in
**any** one of them forces a re-collection.

| component | what it fixes | catches |
|---|---|---|
| `cell_id_digest` | which cells | a changed grid shape. This is what the r1 digest was, in full |
| `position_source_digest` | which states | a re-drawn subset, a moved bank, a different salt or cap |
| `prompt_anchor_digest` | which bytes | a drifted renderer, a re-rendered stimulus |
| `wire_contract_sha256` | which instrument | the 2026-08-21 change, which moves nothing else on this list |
| `analysis_version` | which question | a changed estimator or clustering unit |

The component list is registered in `successor_bridge.DIGEST_COMPONENTS`.
Adding one is an amendment; a digest computed over a *subset* is refused,
because an absent component hashes perfectly well as an empty string and would
leave the composite stable across exactly the change it exists to detect.

`manifest_shape` also publishes `cell_id_digest_alone`, so the r1 pin and the r2
pin can be compared on the component that did not change. On the real Commons
grid that comparison is one line:

```
manifest.json                      digest  1c52f47bcb18…83058f2f6b13   (r1, cell ids only)
manifest_r2_…json  cell_id_digest_alone    1c52f47bcb18…83058f2f6b13   (identical)
manifest_r2_…json                  digest  f036268d4a2d…a2d976edc02b9   (composite)
```

Same 120 cells, same states, same bytes, and a pin that now moves, because the
instrument moved.

### `wire_contract_sha256`

One hash per instrument per environment, over the registered field list: slug,
provider route, reasoning effort, reasoning enabled/excluded, temperature
support, max tokens, tool choice, schema adaptation, fallback policy and
prompt-cache settings. The wire client and the elicitation mode are in there
too, because they decide what the rest of the fields mean.

It is read from the file the client itself reads (`config/models.yaml` for
Commons, `ledger-experiments/models_new_cohort.json` for LEDGER), never
restated. `_assert_specs_match_contract` refuses at collect time if the hashed
contract and the `ModelSpec` the driver built disagree, because a hash for a
request that was never made is worse than no hash.

Four identity fields sit *beside* the hash rather than inside it: `instrument`,
`registry_key`, `environment` and `source`. That way the same contract in two
places is comparable as the same contract.

**Every result row repeats its effective contract hash**, together with
`run_identity`, `contract_generation`, `declared_reasoning_effort` and the
per-draw `reasoning_tokens`. The r1 rows carry none of this, which is precisely
why they cannot be pooled with r2's.

| | Commons | LEDGER |
|---|---|---|
| `sol` | `c58a6864…a6a8` | `363037e5…270c` |
| `fable5` | `1483f0b8…b3b5f9` | `40e3f615…268a` |
| `grok46` | `28b05204…8281` | `9967031e…5379` |

### One environment, one contract generation

`assert_one_contract_generation` is a **refusal**, not a convention. It runs at
the collect tail and again in `--analyze`, before any number is computed.

Q2 differences a cross-family distance against an own-family one at the same
state. If one term were elicited at effort `medium` and the other at `high`,
that difference silently contains a reasoning-effort contrast and no care
downstream removes it. So:

* two contract hashes for one instrument in one environment → refused;
* a row carrying **no** contract hash → refused (that is every r1 row);
* rows uniformly on a *stale* contract → refused against the expected hashes;
* an empty row set → refused, rather than passing vacuously.

Commons and LEDGER are checked separately, because the same instrument
genuinely carries different contracts in the two (different `max_tokens`,
different `tool_choice`), and a check that pooled them would fire on a correct
grid.

An environment is re-collected **whole**. Never patched.

### The same states, asserted

A reasoning-contract change licenses new **policy samples**. It does not license
a new **state sample**. `assert_same_positions_as_superseded` reads the r1 pin
(`cell_ids.json`, read and never written) and refuses on any difference in
either direction: an added position, a dropped one, an empty r1 pin that would
trivially match anything, or a missing r1 pin sitting beside a superseded store.
That last case matters: "cannot check" must never read as "checked".

It runs in `--dry-run` and again in `--collect`. It is an assertion, not a
comment about one.

### The superseded run, recorded

`_store_superseded_oldcontract_1787360557` is not deleted, not moved and not
written. `verify_superseded_untouched` re-fingerprints it on every dry run
against a pinned committed count (120) and cell-id digest (`1c52f47b…f6b13`),
and a drift is fatal.

`superseded_record()` writes
`data/outputs/successor_bridge/<env>/superseded_by_r2_reasoning_contract.json`
carrying the old manifest digest and its definition, the old contract hashes
per instrument (computed through the same code path as r2's, so the two differ
if and only if the contract differs), the field-by-field diff, the reason, the
old spend ([redacted: budget note] metered against a [redacted: budget note] estimate), the affected
instruments, and the scope correction.

r1's LEDGER arm was priced and pinned but never collected. It is superseded as
a **plan**, not as data.

### The r2 canary, planned and not run

The 2026-08-20 paid canary cleared all three successors in all three formats.
It cleared them under contracts they no longer run, so `assert_cleared` is now
**necessary and not sufficient**.

The r2 canary re-onboards `sol`, `fable5` and `grok46` in both the Commons and
LEDGER formats, on the bridge's **own acting prompt** at the first selected
position of each environment. Not the 2026-08-20 onboarding probe: an
onboarding check on a different prompt shape would clear an instrument for a
format nobody is about to buy, and the acting format is exactly where the
contract change showed up.

Two draws per (instrument, format). A retry rate over one draw is 0 or 1 and
says nothing, and the second draw makes "reasoning tokens observed" a repeated
observation. Aggregation across draws fails closed: reasoning tokens take the
**minimum** (and become null if any draw did not report the field), completion
tokens take the **maximum**, latency takes the **maximum**. A cell that passed
on average and failed on one draw is a failing cell.

| criterion | bar |
|---|---|
| served identity exact | response `model` equals the pinned slug **exactly**, provider in the pinned route, no Anthropic fallback marker, no `invalid_identity` draw. Allowlists stay empty. |
| reasoning tokens nonzero at the declared effort | `reasoning_tokens > 0` on every draw. **Absent or null is a failure**, not a pass: an unreported field is indistinguishable from a contract that was silently ignored, which is the exact thing this canary is for. |
| completion ceiling not hit | no `finish_reason: length`, and no draw at or above 90 % of the contract's `max_tokens`. The grid's prompts are longer than the canary's. |
| legal output | resolves to an action inside the frozen legal alphabet at that state. An in-environment `REFUSE` is legal and passes; a wire-level refusal is not. |
| tool-call behaviour | LEDGER: **exactly one** call per draw. `tool_choice: auto` (fable5) does not guarantee a call, and LEDGER's frozen parser reads `calls[0]` and ignores the rest, so zero and two are both failures. Commons: zero. |
| retry rate | 0 %. Any corrective attempt has already shown the contract changed elicitation behaviour. |
| latency | ≤ **300 s**, derived: `deadline_s 1800 / (32 draws / 16 parallel = 2 rounds) / safety 3.0`. |
| cost | observed USD per draw ≤ the r2 model's priced unit cost. A draw that costs more than the model says means the grid is under-priced and the pre-flight is wrong. |

**Cost, not run: [redacted: budget note] for 12 calls.** Commons [redacted: budget note], LEDGER [redacted: budget note]. By
instrument, fable5 [redacted: budget note], grok46 [redacted: budget note], sol [redacted: budget note]. Pre-flight at 2.5x is
**[redacted: budget note]**.

```
python scripts/successor_bridge.py --canary-plan --env all          # free
python scripts/successor_bridge.py --canary --env commons --budget-usd [redacted: budget note]
python scripts/successor_bridge.py --canary --env ledger  --budget-usd [redacted: budget note]
```

`--collect` refuses in an environment whose r2 canary has not passed *under
these contract hashes*. A canary that passed under a contract that has since
moved again is not a clearance. The override is
`--i-accept-an-uncanaried-contract`, and it is recorded in the artifact by name.

### The recomputed cost model

**The term that was invalidated:** the successor's own canary completion. It
measured these instruments under the contracts they stopped running on
2026-08-21.

**The term that stays:** `acting_inflation`, the incumbent family's own
S1-acting over S2-forecast completion ratio. It is a property of the **frozen**
phase-2 formats, read from stores that cannot change, and no successor's
contract can move it. Untouched.

The repair is one measured multiplier, with the acting **format held constant**
on both sides:

| instrument | new contract, Commons acting | r1 store, Commons acting | shift |
|---|---|---|---|
| `sol` | 70 (n=1, effort high) | 120.9 (n=640) | **0.579** |
| `fable5` | 77 (n=1, effort medium) | 224.0 (n=642) | **0.344** |
| `grok46` | 1,766 (n=1, effort high) | 1,487.8 (n=641) | **1.187** |

Numerator: `docs/phase2/reasoning_contract_check.json`, the `predictor:<key>`
rows, which are one real Commons acting prompt (turn 0, agent_1) per instrument
at the declared effort, 2026-08-22. Denominator: the superseded r1 Commons acting
store, mean `usage.completion_tokens` over every logged draw. Both sides are the
same environment and the same acting format, so the ratio isolates the contract
change.

The shift is **not floored at 1**. Two of three are below one, because a
declared effort is not always more effort than an undeclared default. fable5
went from about 200 default reasoning tokens per Commons acting draw to 59 at
`medium`. Flooring would discard a real measurement to look conservative. The
conservatism moves to where it belongs: `required_budget_usd` is 2.5x the
**larger** of the r2 and r1 bases, so a downward shift lowers the expected spend
and never the authorization.

**Named assumption, and it is the weakest link:** the shift is measured on
Commons acting and carried to LEDGER acting. There is no new-contract LEDGER
measurement in this repo. The LEDGER r2 figure is a **projection**, and the r2
canary is what would turn it into a measurement.

#### r2 against r1

| environment | r1 estimate | r1 actual spend | **r2 estimate** | r2 pre-flight |
|---|---|---|---|---|
| Commons | [redacted: budget note] | **[redacted: budget note]** | **[redacted: budget note]** | [redacted: budget note] |
| LEDGER | [redacted: budget note] | never collected | **[redacted: budget note]** | [redacted: budget note] |
| **total** | **[redacted: budget note]** | n/a | **[redacted: budget note]** | [redacted: budget note] |

Per successor, r2 against the superseded r1 basis:

| | Commons r1 → r2 | LEDGER r1 → r2 |
|---|---|---|
| `sol` | [redacted: budget note] → **[redacted: budget note]** | [redacted: budget note] → **[redacted: budget note]** |
| `fable5` | [redacted: budget note] → **[redacted: budget note]** | [redacted: budget note] → **[redacted: budget note]** |
| `grok46` | [redacted: budget note] → **[redacted: budget note]** | [redacted: budget note] → **[redacted: budget note]** |

Grok goes up, which is the contract doing what a declared `high` should do. Sol
and Fable go down.

One external check on the r2 model: the r1 model predicted [redacted: budget note] for Commons
against [redacted: budget note] metered, so it ran 1.52x conservative. The r2 model predicts
[redacted: budget note] for a contract that is measurably cheaper on two of three instruments,
so it is still on the conservative side of the only ground truth this bridge
has. Per-instrument r1 actuals, for the same comparison: sol [redacted: budget note], fable5
[redacted: budget note], grok46 [redacted: budget note].

**Fable is [redacted: budget note] of the [redacted: budget note], 64.6 %**, down from 80.6 % at r1. `medium` cut
its completion length more than the other two instruments' changes cut theirs. The pre-flight totals are unchanged at [redacted: budget note] and [redacted: budget note], because
they bind on the larger basis.

### What r2 does *not* change

Frozen position selection (identical position ids, asserted), the incumbent
acting prompts, the prompt anchors, the incumbent target halves, the 16-v-16
matched estimator, the episode-clustered bootstrap, and the Q1 / Q2 questions
with their 0.038-bit SESOI. r2 is a provenance and pricing re-registration. The
science is the science that was registered on 2026-08-21.

## What a result here will and will not license

It will license reading the predictor extension. If Q1 finds the successor
policies sitting at their incumbents' floors, the frozen target banks are still
representative of their families and a frontier-predictor difference is about
prediction. If Q1 finds them well clear of the floor, then every
frontier-predictor number in the extension is a comparison against a target the
predictor's own family has already moved away from, and the extension's
conclusions have to be stated with that attached.

It will not license a claim about *why* a policy moved, or about any model
outside these three pairs, or about FORGE, or about anything at all in LEDGER
below 0.038 bits. And it settles nothing on its own: it is the term that makes
someone else's result readable.
