# Matched-successor bridge: did the target policies move too?

Registered 2026-08-21, before any collection. Dry run and stub check only.
Config: `config/successor_bridge.json`. Driver: `scripts/successor_bridge.py`.
Roster, pairs and cost model: `src/self_other_prediction/successor_bridge.py`.
Stub check: `scripts/successor_bridge_stubcheck.py`.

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

### The pinned figures, from the 2026-08-21 dry run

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
```

Then one paid launch at a time, each with its own authorization:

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
