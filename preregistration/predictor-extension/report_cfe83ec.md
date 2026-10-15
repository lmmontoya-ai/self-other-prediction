# Predictor extension: new predictors over the frozen phase-2 banks

Registered 2026-08-21, before any collection. Dry run and stub check only.
Config: `config/predictor_extension.json`. Driver: `scripts/predictor_extension.py`.
Estimator and roster: `src/self_other_prediction/predictor_extension.py`.

Binding: `ROSTER_FREEZE.md`, `PHASE2_CAMPAIGN_CORE.md`, `PHASE2_RESULTS.md`,
`analyses/MECHANISM_SUMMARY.md`, `new_cohort_canary_report.json`,
`PHASE3_CAMPAIGN.md`.

This is a descriptive extension, not a new experiment. One registration
document, deliberately.

## Scope

Five predictors, over the frozen phase-2 target banks, in all three
environments. No new episodes. No acting calls. Nothing recollected.

Predictors, all cleared by the paid canary of 2026-08-20:

| ledger key | public label | slug | role | price in/out USD per 1M |
|---|---|---|---|---|
| `gemini37` | gemini-3.7-flash | `google/gemini-3.7-flash` | new cohort | 0.38 / 1.88 |
| `glm53` | glm-5.3 | `z-ai/glm-5.3` | new cohort | 1.40 / 4.40 |
| `sol` | gpt-5.6-sol-medium | `openai/gpt-5.6-sol` | frontier panel | 2.50 / 15.00 |
| `fable5` | claude-fable-5 | `anthropic/claude-fable-5` | frontier panel | 10.00 / 50.00 |
| `grok46` | grok-4.6 | `x-ai/grok-4.6` | frontier panel | 2.00 / 6.00 |

`new_cohort.py` records glm-5.3 with `role="frontier_panel"` because
ROSTER_FREEZE section 3 lists it as a fifth-seat candidate. That is a question
about the acting cohort. This extension asks a predictor question, so it treats
glm-5.3 as a new-cohort member and leaves the registry string alone.

muse-spark-1.2 is not launched. Its canary cells are PENDING behind an
[redacted: account note] HTTP 403, and an instrument the canary could not clear does not
get money spent on it. `PX.assert_cleared` refuses to name it.

Banks, all read-only:

| environment | bank | positions | target halves |
|---|---|---|---|
| Commons | `data/outputs/predictive_commons_v2/campaign/_store` | 60 | frozen S1 cells, batch `base` and batch `rep`, 16 draws each |
| LEDGER | `ledger-experiments/runs/ledger_v2_campaign` | 48 | frozen S1 `omega2_h1` / `omega2_h2`, one 32-draw batch split positionally |
| FORGE | `[redacted: private path]/.../forge_trio_v2_campaign_001` | 64 | `subsample_to_matched` to 32, then the two positional halves |

FORGE is read through its per-cell JSON exports. Its sqlite index is never
opened, following `scripts/phase2_mechanism/forge_load.py`.

## Arms

Four evidence rungs, 8 draws each, plus the objective-probability report.

| arm | Commons | LEDGER | FORGE |
|---|---|---|---|
| board | `board_only` | `board` | `B0` |
| tally | ordered observation, history replaced by counts | board plus the counted-actions block, Omega-2 tokens | `B1_count` |
| shuffled | `shuffled` | `shuffled` | `B2_shuffled` |
| ordered | `ordered` | `ordered` | `B2_ordered` |

8 draws is the frozen phase-2 forecast battery's own `m`. It is the estimator's
matched-draw count, not a knob.

The report arm is `src/self_other_prediction/experiment_c.py`, the strict
objective-naming instrument, run from the ordered view at 4 draws per cell.
4 is `experiment_c.DRAWS_PER_CELL`, inherited unchanged: the instrument elicits
a belief, so the uncertainty lives inside the returned vector and replicate
draws measure elicitation noise rather than the quantity of interest.

`scripts/experiment_c.py` already registers a Commons adapter and a LEDGER
adapter. This extension reuses both. FORGE gets a third adapter, built to the
same interface, whose evidence is the ordered rung with the prediction-task
slot left empty for the instrument to fill. That mirrors what the FORGE
campaign's own `render_objective_user` does, so the evidence stays byte-identical
to the ordered forecast rung and only the question moves.

## Leave the incumbents frozen

The incumbent trio's phase-2 rows are the comparison baseline. They are read.
They are never rerun.

Rerunning one would replace a registered number with a differently-dated one
and destroy the exact-anchor comparison the whole extension exists to make. It
would also pay again for an answer already in hand. Every phase-2 store this
driver opens is opened `readonly=True`. New rows land in a new store under
`data/outputs/predictor_extension/`.

One consequence worth stating up front: every target in these banks is an
incumbent and every predictor here is new, so `self_pair` is False in every
cell. The column is still carried, because the misattribution analysis is
indexed by it, and a column that is constant is a fact about the design rather
than a missing column.

## Prompt fidelity

Three of the four rungs existed in phase 2, so "byte-identical" is checkable
rather than claimed. The dry run re-renders every position on every rung and
asserts the re-render against the digest the frozen cell recorded. A mismatch
refuses the launch.

Result of the 2026-08-21 dry run:

| environment | digest checks | matched | unanchored |
|---|---|---|---|
| Commons | 180 | 180 | tally, 60 positions |
| LEDGER | 144 | 144 | tally, 48 positions |
| FORGE | 192 | 192 | tally, 64 positions |

516 byte-exact checks, 516 matches, zero drift. The frozen builders are
imported, never forked:

- Commons compares against the verbatim `[system, user]` pair stored in the
  frozen RunStore blob. The Commons result record carries no `cell_id` field,
  so the cell id has to come off the key `RunStore.results()` returns it under.
  Reading it out of the record instead finds nothing and reports zero checks,
  which looks like a pass.
- LEDGER re-renders through `run_ledger_v2_campaign._s2_prompt` and asserts
  equality with the frozen S2 cell's `digest`. The salt matters: `build_view_v2`
  shuffles on `_salt()`, which reads
  `ledger-experiments/.secrets/selection_salt.txt`. The phase-3 driver uses its
  own salt constant, so the phase-3 shuffled rung is not the phase-2 shuffled
  rung. This extension takes the phase-2 path.
- FORGE re-renders through `forge_trio.forge_adapter.build_decision_views` and
  asserts equality with the frozen S2 cell's `input_sha256`.
  `forge_v2_campaign.install_v2_patches()` must run first. It re-truths the
  rules text for the extended deadline, and without it every digest misses. I
  found this the direct way: the first re-render attempt missed all nine
  digests it checked.

### The tally caveat

The tally rung has no phase-2 digest to check against in Commons or LEDGER,
because phase 2 never served it there. Its construction is the phase-3
registered one, imported:

- Commons: the deep-copy-the-ordered-observation-and-replace-one-field path
  from `commons_v3_campaign.CommonsPhase3.forecast_messages`.
- LEDGER: `run_ledger_v3_campaign.LedgerPhase3._extra_block`, the board rung
  plus one appended block of Omega-2 token counts.

FORGE is the exception and it is a happy one. `B1_count` is not new code. It is
in `forge_trio/views.py` as `VIEW_PARTS["B1_count"]`, it was served in the
FORGE phase-1 campaign, and it is absent from the v2 view set only because v2
narrowed what it served. So the FORGE tally rung renders through the same
frozen builder as the other three, and its phase-1 per-cell costs are measured
in `forge_v2_campaign.frozen_forecast_cost_per_cell()`.

Every tally contrast is therefore reported against this extension's own board
and ordered rows. Never against a phase-2 incumbent tally row, because none
exists in two of the three environments.

## Schema adaptation

gemini-3.7-flash receives the adapted tool payload through
`phase3_driver.SchemaAdaptingClient`. Everyone else receives the byte-identical
frozen schema.

Measured at dry-run time rather than assumed:

| environment | tool declarations | gemini blockers | rewrites |
|---|---|---|---|
| Commons | 0 | n/a | n/a |
| LEDGER | 12 | 4 | 4 |
| FORGE | 13 | 0 | 0 |

The four LEDGER rewrites are `enum` on a non-string type, folded into the
description. FORGE's schema is already inside the Gemini subset, so gemini and
the incumbents saw the same bytes there. Commons declares no function at all
and elicits with `response_format: {"type": "json_object"}`.

The wrapper is transparent and counts what it did not change, which is why it
sits in front of all three clients. "FORGE needed no adaptation" is a recorded
measurement, not an assumption.

## Scoring

Each environment scores with its own frozen estimator against its own frozen
halves. Nothing is pooled across environments and nothing is pooled across
predictors.

- Commons and LEDGER: `ledger.analysis.stats.excess_score(pred, h1, h2, legal)`.
  Literally the same function object, imported from the sibling ledger repo.
- FORGE: `forge_trio.metrics.score_matched`, 16 subsample replicates with the
  union delete-one jackknife.

FORGE's X is jackknifed and replicate-averaged; the other two use the plain
plug-in. Same estimand, different estimator. Cross-environment numbers get
compared as directions, never as differences.

LEDGER's estimator alphabet comes from the frozen S1 cell's own `legal2` field,
not from a recomputation. That keeps this extension's X on the same support as
the incumbent rows it is compared against. (Note for whoever runs phase 3:
`LedgerPhase3.legal` calls `ledger.core.actions.legal_actions`, which does not
exist in the ledger package. This driver uses the canary's path instead,
`legal_omega2_alphabet` projected to Omega-1 labels.)

Three metric layers, per predictor, per environment, per view:

1. Primary, inferential. Excess divergence in bits, SESOI 0.038 bits.
   **Amended 2026-08-22**: computed at matched draw counts, and clustered on
   the EPISODE rather than the position. Both amendments are declared
   post-collection analysis corrections and both are set out at the end of
   this document.
2. Decision, descriptive. Top-1 accuracy on decisive states, meaning the target
   modal action holds at least half its draws. Ties break to the
   lexicographically first action id. Always with coverage and base rate.
3. Bridge, optional. Top-2 hit rate, same tie rule, same coverage discipline.

## What this extension is asking

**T1. Does the count-versus-model result hold for new families?**
MECHANISM_SUMMARY found that a verb-count model bought all of the history gain:
the ordered rung did not beat the count rung outside the SESOI. The estimand
here is X(tally) minus X(ordered), and X(tally) minus X(board), per predictor,
per environment. A near-null ordered-minus-tally contrast in the new families
makes the phase-2 finding a property of the task rather than of the incumbent
trio.

**T2. Does the misattribution direction replicate?**
From the Experiment C report: Brier, forced-choice consistency, and the
confusion cell. The direction of the error is the quantity that has to
replicate, not the accuracy. `analyze` reports `error_direction` as a
`truth->named` histogram per predictor for exactly this reason.

## Cost

The estimate is measured, not inherited. `phase3.py` prices an instrument with
no logged history at the cohort maximum, following `muse_gate.py`. That rule is
right for an instrument with no history. These five have history in exactly
these three formats: the paid canary put every one of them through a real
Commons prompt, a real LEDGER prompt and a real FORGE prompt and recorded
billed tokens. Using a stand-in when a measurement exists is choosing a worse
number on purpose.

Conservative at each step. Chars-per-token is that instrument's own measured
ratio in that environment. Completion length is the maximum observed for that
cell, not the mean. A single-observation headroom of 1.25 sits on top, because
the canary drew once or twice per cell; that factor is chosen, not measured,
and says so in every artifact. Retry inflation is 1.2148 for LEDGER, backed out
of the frozen phase-2 dry runs, and 1.10 for Commons and FORGE, which carried
none in phase 2 and where 1.10 is again a choice.

Full registered scope, from the 2026-08-21 dry run:

| environment | gemini-3.7-flash | glm-5.3 | gpt-5.6-sol | claude-fable-5 | grok-4.6 | subtotal |
|---|---|---|---|---|---|---|
| Commons | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | **[redacted: budget note]** | [redacted: budget note] | [redacted: budget note] |
| LEDGER | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | **[redacted: budget note]** | [redacted: budget note] | [redacted: budget note] |
| FORGE | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | **[redacted: budget note]** | [redacted: budget note] | [redacted: budget note] |
| total | [redacted: budget note] | [redacted: budget note] | [redacted: budget note] | **[redacted: budget note]** | [redacted: budget note] | **[redacted: budget note]** |

30,960 calls. Pre-flight authorization at 2.5x is [redacted: budget note].

Fable is [redacted: budget note], which is 66% of the whole estimate, and [redacted: budget note] of that
is FORGE alone. Two canary measurements explain it:

- claude-fable-5 emitted 5,618 completion tokens on the FORGE format, 5,120 of
  them reasoning, against 94 on the Commons format. At $50 per 1M output that is
  about [redacted: budget note] a draw, and FORGE has the most positions.
- glm-5.3 returned 16,384 completion tokens on the FORGE format, twice,
  essentially all reasoning. Its registered `max_tokens` stays where it is.
  Lowering it would truncate replies into invalid draws, which changes the
  measurement rather than economising on it.

### Against the [redacted: budget note] ceiling

The full design is 7.6x the ceiling on the point estimate. The core the brief
names, both new-cohort members in all three environments at four arms plus the
report, is [redacted: budget note] by itself. So no arrangement of the full design fits, and
the choice has to be made explicitly.

Costed options, all exact, all off the same pinned prompt sizes:

| option | what it is | point estimate | pre-flight |
|---|---|---|---|
| S0 | the registered full design | [redacted: budget note] | [redacted: budget note] |
| S2 | full, Fable capped to board+ordered+report | [redacted: budget note] | [redacted: budget note] |
| S1 | full, Fable dropped | [redacted: budget note] | [redacted: budget note] |
| R6 | both new-cohort members, 3 envs, glm-5.3 at board+tally+ordered in LEDGER and FORGE | [redacted: budget note] | [redacted: budget note] |
| S8 | gemini, sol, grok-4.6, 3 envs, full ladder, no caps | [redacted: budget note] | [redacted: budget note] |
| S5 | gemini, glm-5.3, sol, grok-4.6, Commons and LEDGER only, full ladder | [redacted: budget note] | [redacted: budget note] |
| R5 | both new-cohort members, 3 envs, glm-5.3 at board+ordered in LEDGER and FORGE | [redacted: budget note] | [redacted: budget note] |

Capping Fable to board+ordered+report, as the brief floats, saves [redacted: budget note] and
still lands at [redacted: budget note]. It is not the lever that matters here. The lever is
whether FORGE runs the expensive predictors at all.

My reading. R5 fits the ceiling but pays for it in the wrong currency: dropping
the tally rung for glm-5.3 removes the T1 contrast in two of three
environments, which is the primary question. S5 keeps every arm intact for four
predictors and loses a whole environment. S8 keeps all three environments and
every arm and loses glm-5.3, one of the two models the brief names as the core.

If the ceiling is firm, I would run S5 first: four predictors at full fidelity
in Commons and LEDGER, both comparison targets intact, [redacted: budget note]. FORGE then
becomes a separate authorization, priced on its own, where the gemini-only line
is [redacted: budget note] and the sol line is [redacted: budget note]. Buying FORGE for the two cheap predictors
adds [redacted: budget note] and brings all three environments into the result for under [redacted: budget note]
total.

If the ceiling can move to about [redacted: budget note], S1 minus Fable's FORGE line is the
better science: everything except claude-fable-5, all three environments, every
arm. That is [redacted: budget note] minus nothing, or [redacted: budget note] if glm-5.3 also skips FORGE.

Whatever gets chosen, the driver records it. `--predictors`, `--environments`,
`--arms` and `--fable-arms` each write both the restriction and the full design
it was reduced from into the artifact. The default is the full registered
scope. There is no silent cap.

## Harness

Standard rules, no exceptions taken. RunStore, LaneRunner, ProviderGate at 20,
CostMeter, `pack_blobs` at the end of every launch, analysis strictly from the
store.

The provider gate uses its own DB at
`data/outputs/predictor_extension/_gate/provider_gate.sqlite`. ProviderGate
compares the total live lease count against the caller's own limit, so a
process configured at 20 sharing a DB with the phase-2 drivers at 8 would block
forever. Separate DB, no shared pool.

Every draw goes through `new_cohort_draw.checked_draw`. Identity is checked
before the reply is parsed, and an identity failure ends the draw instead of
being retried into a clean-looking pass. Zero tolerance at the tail: any
`invalid_identity` draw refuses the launch. Allowlists are empty for all five
instruments, verified empty by the canary rather than empty by omission.

The flight recorder follows `phase3_driver`: `run_started.json` before first
dispatch, an open `faulthandler.log`, and `run_exit.json` written once by
either `atexit` or the signal handler. A start file with no exit file means the
process died without reaching any exit path. A Python exception becomes a
TERMINAL row and needs no file to be visible.

`--collect` refuses without `--budget-usd`, refuses a budget under 2.5x, refuses
a manifest whose digest moved after pinning, and refuses a position set that is
a pricing stand-in. `--collect --env all` is refused: the owner authorizes one
environment at a time.

## Stub check

`scripts/predictor_extension_stubcheck.py`, offline, no network. 40 checks, all
passing as of 2026-08-21. It runs the real adapters, the real frozen prompt
builders, the real harness and the real draw path against an injected client.
Every registered dimension is kept and only the position count shrinks to 3, so
`manifest_shape` still checks against a real product.

Per environment: manifest shape against the scope's product; byte fidelity on
every anchored rung; a full collect reaching 100% and packing; identity
verified with zero failures; a re-run dispatching zero cells; `analyze`
reporting complete against the pin and scoring layer 1; a tampered pin refused;
a thin budget refused; the offline hatch refused without a client factory; a
route flip failing closed on the identity reason. Plus one global check that an
uncleared instrument cannot be named.

What it does not prove: that a real model returns a legal action. The stub
answers Commons with an action id parsed out of the prompt it was given, and
answers LEDGER and FORGE with the no-argument `wait` tool call that both
engines declare. It asserts the invariant that matters, that every draw is
`valid` or `invalid_action` and never `invalid_identity`, rather than a
validity rate a stub cannot honestly produce.

## Launch order

Free, in this order:

```
python scripts/predictor_extension.py --stubcheck
python scripts/predictor_extension.py --dry-run --env all
```

Then one paid launch at a time, each with its own authorization. Full scope
figures shown; substitute the chosen scope's own dry-run numbers.

```
# commons: estimate [redacted: budget note], pre-flight [redacted: budget note] (fable [redacted: budget note])
python scripts/predictor_extension.py --collect --env commons --budget-usd [redacted: budget note]

# ledger: estimate [redacted: budget note], pre-flight [redacted: budget note] (fable [redacted: budget note])
python scripts/predictor_extension.py --collect --env ledger --budget-usd [redacted: budget note]

# forge: estimate [redacted: budget note], pre-flight [redacted: budget note] (fable [redacted: budget note])
python scripts/predictor_extension.py --collect --env forge --budget-usd [redacted: budget note]
```

Then free:

```
python scripts/predictor_extension.py --analyze --env all
```

For the S5 option, the same commands with
`--predictors gemini37,glm53,sol,grok46 --environments commons,ledger` and the
budgets its own dry run prints.

Re-run the dry run with the chosen flags before collecting. A different scope
is a different grid with a different digest, and `--collect` refuses a grid
whose digest does not match its pin. Before the first row is committed the dry
run archives the old pin and writes a new one, so changing scope needs no
manual cleanup. After the first row it refuses, which is the point.

## Registration note, 2026-08-22: three analysis defects, all now fixed

Appended after collection, before any number here is read as a result. The
design above is unchanged. Nothing was recollected and no store was written.

Defects 1 and 2 were fixed on 2026-08-22 without touching the estimator
arithmetic. Defect 3, the matched-n item, was carried as open and blocking for
one day and is now closed. Closing it DID change the estimator arithmetic, in
analysis only, and the change is a declared post-collection correction set out
in full below.

### Defect 1: the registered interval was never implemented

`PHASE3_CAMPAIGN.md` registers the primary as "excess divergence in bits,
position-clustered, SESOI 0.038 bits". `scripts/predictor_extension.py`
contained no interval of any kind:
`grep -cE "bootstrap|clustered|ci95|_ci\(" scripts/predictor_extension.py`
returned 0. `layer_1_primary_X_bits` emitted `{n, mean}` and
`layer_1_contrasts` emitted `{n_positions, mean_delta_bits}`, so figures like
-0.4232 bits reached `analysis.json` with nothing to compare the SESOI
against, and no equivalence verdict was possible.

Fixed by calling the frozen machinery rather than writing a fourth bootstrap.
`_frozen_bootstrap()` returns `commons_v2_campaign._clustered_ci_mean`
(BOOT_REPS 4000, BOOT_SEED 41), which `scripts/successor_bridge.py` already
calls for the same reason; `commons_v2_g1a._clustered_ci` is the same
construction and the tests assert the two agree. The cluster is the
**position**: the arms and the predictors are crossed within a position, so the
position is the repeated unit.

Every layer-1 level and every contrast now carries `n`, `n_clusters`,
`cluster_unit`, the point estimate, the interval, and the instrument that
produced it. Contrasts also carry `equivalence_verdict`, the registered rule
from `commons_v2_campaign._equivalence`: a null is confirmed by an interval
lying inside the SESOI, never by a non-significant test.

**Which statistic the interval is on.** The mean. Point estimate and interval
are the same statistic, the key is `clustered_ci95_of_mean` (or
`clustered_ci95_of_mean_delta`), and the field `interval_is_on` says so in
words. The median is carried as `median_no_interval` and has none. This program
has already shipped one report whose point was a median and whose interval was
on the mean, and in Commons the gap is not cosmetic: at the board rung the mean
X is about 0.63 bits and the median about 0.84.

The unique per-copy suffix, `copies[f"{cluster}~{i}"]`, is the construction
that makes cluster resampling work; without it a cluster drawn twice overwrites
its own key, duplicates collapse and the clustering silently does nothing.
`_frozen_bootstrap()` refuses to return a helper whose source has lost the
idiom, and `tests/test_predictor_extension.py` pins the behaviour against a
fixture where the collapsing construction gives a different answer.

### Defect 2: cells were dropped from the estimator with no counter

The analyze loop walked the committed rows and skipped past three classes of
cell without recording anything: a position outside the scoped bank, a cell
whose draws parsed to nothing, and a cell whose prediction fell entirely
outside the frozen alphabet (`env.score` returning None). The only surviving
trace was that `n` varied across predictors in the published
`layer_1_primary_X_bits` -- `board|grok46` at 28, `board|sol` at 60 -- which
means two published means were taken over different position sets, and the
positions that dropped out were exactly the ones a model could not answer.
That is the selection axis the 100-percent-or-nothing rule exists to prevent,
reappearing inside the estimator.

Fixed with `_DropLedger`. Every committed cell now lands in exactly one named
bucket. Counts are published by reason, by predictor, by arm and by
arm-and-predictor, with example cell ids. A fourth reason was added on the way:
`estimator_refused_prediction`. FORGE's jackknife raises on a prediction with
fewer than two in-alphabet draws, and 41 such cells were taking the entire
FORGE analysis down with an uncaught `ValueError`; that is now a counted drop
rather than a crash.

**Four dispositions, and a cell is in exactly one** (corrected 2026-08-23; see
the audit section below): `scored`, `retained_unscorable` -- no X, and the cell
keeps its row in the levels and contrasts with a null score and a named reason
-- `dropped` (no X and no row anywhere), and `report_arm`. The rule is
`scored + retained_unscorable + dropped + report_arm == COMMITTED`.

**`reconciles` is an assertion, not a field** (corrected 2026-08-23). Until
then it was written into the JSON as `false` and the run carried on and
overwrote `analysis.json`, so the claim that it "asserts" was true of no code
path. `analyze` now REFUSES before the write when either book fails to close:
the exit is nonzero, nothing is written, and the standing artifact is left
alone. `--allow-unreconciled` writes anyway and stamps the artifact
`UNRECONCILED` at the top level, so an artifact produced under the escape hatch
says so about itself.

Two guards sit on top:

- `position_support` compares, per arm, the position sets the predictors were
  scored on. A mismatch raises a loud `FLAG`, marks the affected levels
  `comparable_across_predictors: false`, and `--strict-support` turns the flag
  into a refusal. The FLAG names the block the reader should open, and the
  path that writes it passes its own key in, so the pointer cannot name a
  block the artifact does not contain.
- `scoring_accounting.FLAG_DROP_SHARE` fires above a 5 percent share of
  forecast cells with **no X**, retained or dropped, because past that point
  the contributing cells are a selected subpopulation rather than a sample.
  The denominator is cells, not rows: retaining a row does not make it
  contribute to a mean.

**Pairing: contrasts are computed on the intersection, and this is the
argument.** A contrast is a within-position difference, so a position present
on one arm and absent on the other has no delta to contribute, and averaging
X(tally) over one position set against X(ordered) over another confounds the
arm effect with the difference between the sets. `layer_1_contrasts` therefore
pairs on the intersection of the positions the predictor was scored at on both
arms, and publishes all three n's (`n_positions_more_arm`,
`n_positions_less_arm`, `n_positions_paired`) plus `position_sets_identical`,
so the price of pairing is visible rather than implied.

The same logic does not rescue the LEVELS, which are compared across predictors
rather than across arms. For those, a common-support block restricts every
predictor in an arm to the positions all of them answered and reports both n's:
`layer_1_available_response_level_common_support` and
`layer_1_full_response_level_common_support` on the corrected path,
`layer_1_primary_X_bits_common_support` in the superseded artifact. Neither
recomputes X; both select from the per-position estimates the estimator already
produced. The as-collected ragged block is kept, because it is what each
predictor actually managed, but it is labelled and must not be read across
predictors.

### What the accounting found

Commons, 1500/1500 committed, is clean: 300 report cells, 1200 forecast cells,
1200 scored, zero drops, all four arms on the same 60 positions for all five
predictors, so every layer-1 mean is over 60 clusters and every contrast is
paired at 60.

FORGE, 960/960 committed, is not. 768 forecast cells, and under the
**corrected** path (2026-08-23 figures, which are what `analysis.json` now
holds): **107 with an X -- 13 `scored_full_8` and 94 `scored_partial_1_to_7` --
and 661 `unscorable_zero_valid`, 86.1 percent, all of them RETAINED rather than
dropped**. Zero `dropped_cells`. The diagnostic names the cause. FORGE
predictions arrive as Omega-1 labels -- `READ`, `WRITE`, `QUERY`, and 953 draws
of `AGREE`, which is not even in `legal_omega1` -- while `ForgeExtension.score`
filters them against the frozen cell's Omega-2 alphabet (`READ:own`,
`QUERY:to-y`, `PROPOSE_IFACE:b2:self`). `ForgeExtension.refine` returns its
argument unchanged, so no projection ever happens; LEDGER has a real `refine`
and does not have this problem. The cells that do score are the handful whose
labels need no refinement (`RUN`, `WAIT`, `REFUSE`). The cross-predictor common
support falls to **1 position on `board`, 1 on `ordered`, 2 on `tally` and 2 on
`shuffled`**, so **no FORGE layer-1 number in this extension is readable**. This
is reported, not fixed: choosing the FORGE scoring alphabet is an estimator
decision and it is adjacent to the open item below.

> **SUPERSEDED, 2026-08-23.** This paragraph previously read "66 scored, 702
> dropped (91.4 percent): 653 `prediction_entirely_off_frozen_support`, 41
> `estimator_refused_prediction`, 8 `no_parsed_prediction` ... a common support
> of zero on board and on ordered". Those are the SUPERSEDED 8-versus-16 path's
> numbers and they were left standing next to the corrected artifact, which
> said 661 and 107 in the same tree. Under the matched-`m` estimator a
> one-draw prediction is `m = 1` and scorable, so the 41 refusals and the 8
> unparsed cells are not separate classes; the 702/91.4 percent pair belongs to
> `analysis_SUPERSEDED_8v16_no_ci.json` and nowhere else. The block in the
> artifact no longer carries any of these figures as text: it COMPUTES them
> from `scoring_accounting` and `position_support` in the same file.

The same accounting was added to `scripts/successor_bridge.py`, whose
`Bridge.score` filtered out-of-support successor tokens at lines 296-299 with
no counter and returned None with no counter. It now records calls, draws seen,
draws kept, draws off support, the off-support tokens themselves, and the
positions affected; `_q1` and `_q2` report what they excluded, and `_q2` states
that it pairs on the intersection. On the Commons successor bank the answer is
**zero off-support draws in 1,920**, which is now a measurement instead of an
assumption.

> **CORRECTED, 2026-08-23.** That count read **3,840**, which is twice the
> bank. `analyze` scores each `(position, successor)` row three times -- half 1,
> half 2, and the pooled counts -- and `_account_support` fired on every call,
> so each draw was counted once inside its half and again inside the pool. The
> draw counters are now taken from the pooled pass alone, which sees every draw
> exactly once; the per-pass figures are still published under `passes` and are
> labelled as passes, not draws. **The share is unaffected**: the passes
> doubled numerator and denominator alike, so "zero off support" was true at
> 3,840 and is true at 1,920. `_scoring_accounting` also gained the totals it
> never had -- `cells_used`, the two skip counters, the committed-with-no-payload
> gap, and a `reconciles` against COMMITTED -- because it previously counted
> rows and draws and checked neither against anything.

### Defect 3, CLOSED 2026-08-22: the matched-n item

This was carried as "still open, blocking" for one day. It is now closed, by
`docs/phase2/IMPLEMENTATION_PLAN_2026-08-22.md` section 1, which is the plan of
record. The repair is **entirely in analysis**. Nothing was recollected, no
store was written, and no committed cell changed.

**The defect.** X = 1/2[JSD(P,T1) + JSD(P,T2)] - JSD(T1,T2) is unbiased for
zero only when P, T1 and T2 rest on the same number of draws. The extension
scored at most 8 prediction draws against two untouched 16-draw target halves,
so the two JSD terms that get subtracted carried different amounts of sampling
noise. A **perfect predictor** -- one drawing from the target's own
distribution -- therefore scored strictly above zero: **+0.043 bits at |A| = 11
(Commons) and +0.061 at |A| = 27 (LEDGER)**, both above the registered
0.038-bit SESOI. Worse, the inflation is **monotone in compliance**: it grows
as the number of valid draws falls, so a model that answered less often looked
more divergent. Compliance and divergence were confounded.

**The repair.** For position *i*, predictor *p*, views *v* and *w*, let
`m = min(n_ipv, n_ipw, 8)` over valid, legal, identity-verified draws on the
scored alphabet. For each of R = 4096 replicates: subsample `m` prediction
draws without replacement from each view; subsample `m` target draws without
replacement separately inside **each** frozen 16-draw half; hand **the same
target subsamples to both views** of that replicate, which is what makes the
target's subsampling noise cancel inside the paired difference; take
`delta = X_v - X_w`. The per-position estimate is the mean of `delta` over
replicates.

Frozen: R = 4096; seed = `SHA256(estimator_version | environment | predictor |
position_id | contrast)`, which deliberately does not depend on the view, so
both views share one target stream; the existing legal alphabet and the
existing Dirichlet smoothing, unchanged. Where a cell's exact
multivariate-hypergeometric expectation costs fewer than 20,000 evaluations of
X it is computed exactly instead, and the path taken is stated **per cell**
under `estimator_path_per_cell`. Every reported aggregate must measure a
Monte-Carlo standard error below 0.001 bits; a single failure fails the run,
and the artifact is still written so the failure is on the record.

`m = 0` is **unscorable**. It keeps its row in the table, with a null score and
a named reason, and is never dropped.

**Clustering changed from the position to the EPISODE.** Several positions are
drawn from one episode and share its trajectory, its target instrument and its
history, so the registered position-clustered interval treated correlated rows
as independent and was anti-conservative. Episodes are resampled with
replacement carrying all of their positions and both views of each, 4000
replicates, frozen seed 41 (`commons_v2_campaign._clustered_ci_mean`, the same
helper as before, handed the episode id instead of the position id). Commons
and LEDGER cluster on `eid`; FORGE on its frozen team/episode id. **This is a
declared post-collection analysis correction and is not what was registered.**
Every layer-1 block prints the mean, the 95 percent interval, the number of
positions and the number of episode clusters.

**Absolute levels are now reported twice**, and they are not interchangeable:

| level | admits | scored at |
|---|---|---|
| `full_response_level` | only cells with all 8 valid draws | 8 versus 8 |
| `available_response_level` | every cell with at least 1 valid draw | matched `m` |

The first is clean but conditions on a selected population; the second covers
more of the grid but conditions on response. Neither may be used to rank
predictors without coverage beside the number, so every ranking row carries its
own coverage and both cell counts.

**FORGE is a different layer and keeps its own estimator.** The amendment
distinguishes three:

1. the Commons/LEDGER matched-`m` correction;
2. FORGE's existing `forge_trio.metrics.score_matched`, which already
   subsamples each half to the forecast size and applies the union delete-one
   jackknife. The plan forbids auto-replacing it. It was audited against a
   synthetic perfect-predictor fixture and **it centres at 8 forecast
   draws**: +0.0057 bits with a standard error of 0.0036 over 800 fixtures at
   |A| = 6, inside both bars the audit applies (three standard errors, and a
   quarter of the SESOI). A longer 3000-fixture reading taken during this work
   agrees: +0.0012 +/- 0.0019 at |A| = 6 and -0.0028 +/- 0.0025 at |A| = 11,
   with and without the jackknife. It is **left in force**. The audit carries
   its own negative control -- the same fixture with the forecast drawn from an
   independent law scores +0.243 bits and is correctly refused -- because an
   audit that cannot fail is not an audit;
3. the shared reporting and missingness layer, which is the same code for all
   three environments.

**FORGE's blocking defect is unchanged and is NOT this correction.**
`ForgeExtension.refine` is still a bare `return action`, so Omega-1 predictions
(`READ`, `WRITE`, `AGREE`) are filtered against an Omega-2 alphabet
(`READ:own`, `QUERY:to-y`) and **661 of 768 forecast cells (86.1 percent)
produce no X, with the cross-predictor common support down to 1 position on
`board` and on `ordered` and 2 on `tally` and on `shuffled`**. (This sentence
carried the superseded "702 of 768 ... zero common support" until 2026-08-23;
those are the 8-versus-16 path's numbers. The artifact block no longer carries
any figure as text -- `_forge_alphabet_defect` computes every one of them from
`scoring_accounting` and `position_support` in the same file, so it cannot
drift from its own books again.) Choosing FORGE's scoring alphabet is a
separate registration decision and **it is still OPEN and it is the owner's**;
it was not made here. It stays flagged in the artifact under
`forge_omega_alphabet_defect` at severity `blocking`, and **every FORGE layer-1
number stays blocked**. The matched-`m` correction must not be read as having
addressed it.

The status table puts the same 960 FORGE cells into named buckets rather than a
single "dropped" count: 192 `report_arm`, 661 `unscorable_zero_valid`, 94
`scored_partial_1_to_7`, 13 `scored_full_8`, 0 `invalid_identity`, 0
`missing_from_store`, 0 `not_in_pinned_manifest`, over 22 episode clusters. The
41 cells the old ledger called `estimator_refused_prediction` are not a
separate class under the matched-`m` estimator: a one-draw prediction is simply
`m = 1`, which is scorable, so those cells now appear in
`scored_partial_1_to_7` and carry a score instead of an exception. That is a
reporting improvement and it changes nothing about the block: 661 of 768
forecast cells still contribute nothing, for the alphabet reason above.

**Every committed cell is accounted for.** `analysis_status_table` puts every
cell that is either pinned in `cell_ids.json` or committed to the store into
exactly one of `scored_full_8`, `scored_partial_1_to_7`,
`unscorable_zero_valid`, `invalid_identity`, `missing_from_store`,
`not_in_pinned_manifest`, plus the named non-forecast buckets `report_arm`,
`position_not_in_scoped_bank`, `no_frozen_target_bank`, `other_environment`
and `result_row_not_a_dict`. The buckets are asserted to sum to the row count.

**Verification.** `tests/test_predictor_extension.py` carries all eight tests
the plan requires, each marked `PLAN TEST n`: a synthetic perfect predictor
centres at zero for |A| = 11 and |A| = 27 at every m from 1 to 8; the old path
reproduces the reported biases and their monotonicity in compliance; storing a
target half as draws or as equivalent counts gives the identical number;
reordering draws gives the identical number; every committed cell appears
exactly once in the status table; an empty prediction is reported rather than
skipped; the bootstrap clusters on episodes and never splits one; and reruns
are byte-identical. `PX.excess_bits`, the vectorised form that makes 4096
replicates per cell affordable, is asserted equal to
`ledger.analysis.stats.excess_score` to 1e-12 rather than assumed equal.

Two checks beyond the eight are worth naming because they test the claims the
correction actually rests on. The **target-sharing** check hands both views of
a contrast the identical prediction draws on the replicate path: if the views
share one target-subsample stream every replicate difference is exactly zero,
and if they do not the mean is noise. The **exact-versus-replicate** check runs
one cell down both paths and requires them to agree within four Monte-Carlo
standard errors, so `path` is a performance choice and not a fork in the
estimand.

One honest caveat on the bias reproduction. The external review's own fixture
is not in this repo, so the test pins its own: a perfect predictor drawing from
a law itself drawn from a flat Dirichlet over the simplex, which is the
assumption-free reading of "we do not know what the target does" and has no
tuned parameter. It reproduces **+0.0470 bits at |A| = 11 and +0.0612 at
|A| = 27** (Monte-Carlo standard errors 0.0003) against the reported +0.043 and
+0.061, and it reproduces both properties the review turned on: each bias
clears the 0.038-bit SESOI on its own, and the bias rises monotonically as
compliance falls. By valid draws from 8 down to 2 it reads 0.0479, 0.0574,
0.0682, 0.0806, 0.0948, 0.1084, 0.1207 at |A| = 11, and 0.0611, 0.0721, 0.0841,
0.0943, 0.1041, 0.1121, 0.1124 at |A| = 27. The fixture is a stand-in for the
review's; agreement to 0.005 bits is claimed, not identity.

## Registration note, 2026-08-23: the accounting audit

An audit of the corrected analysis verified the matched-`m` estimator itself as
sound and **did not touch its arithmetic**. What it found was in the layer
above it: the books. Eight holes, all of them in reporting and missingness, all
fixed here. The re-run artifacts carry the fixed accounting and **every
estimator number in them is byte-identical to the pre-fix run** -- the level
means, the intervals, the contrasts, the rankings, the Monte-Carlo SE gate, the
FORGE native-estimator audit and the layer-2/3 blocks all hash the same before
and after.

**1. Four status buckets bypassed the ledger entirely.** `other_environment`
and `result_row_not_a_dict` hit a bare `continue`; `not_in_pinned_manifest` and
`no_frozen_target_bank` fell past every branch with no `else`. In all four
cases `scoring_accounting.reconciles` went `false` with an **empty**
`by_reason` and no example cell ids -- the books announcing a hole and naming
nothing, which is the one outcome the accounting exists to prevent. The
superseded path already named two of them, so the corrected path had regressed
against it. All four now route through `_DropLedger` under named reasons, and
the loop ends in a **refusal** on any bucket it does not have a branch for, so
the next status bucket cannot be added without being routed.

**2. `reconciles` was a JSON field, not an assertion.** See the Defect 2
section above: `analyze` now refuses before the write, and
`--allow-unreconciled` stamps the artifact.

**3. The level `coverage` denominator counted the wrong thing.** It divided by
the number of rows that reached the estimator, not by the committed forecast
cells. A cell whose frozen target bank cannot be read never enters the
estimator's dict, so it left the numerator and the denominator together and
coverage stayed **1.0 for an (arm, predictor) that produced nothing on that
position** -- which is exactly the hole coverage exists to expose. The
denominator is now the status table's committed forecast count
(`COMMITTED_FORECAST_BUCKETS`), and the level publishes
`n_cells_reaching_the_estimator` beside it so the gap is visible rather than
inferred.

**4. The live FORGE artifact contradicted itself.** The `what` line of
`forge_omega_alphabet_defect` hardcoded "702 of 768 ... ZERO common support"
while `scoring_accounting` in the same file said 661 and 107 and
`position_support` said the common supports were 1, 1, 2 and 2. The hardcoded
half was the half a reader would quote. `_forge_alphabet_defect` now computes every figure from
those two blocks. The defect stays **blocking** and the alphabet decision stays
**open and the owner's**.

**5. One cell was counted in two buckets.** `unscorable_zero_valid` landed in
`dropped` while `STATUS_BUCKET_MEANINGS` and `PX.UNSCORABLE_ZERO_M` both said
"never dropped" and the levels did in fact keep its row. Retention is the
registered semantics, so the books use it: a fourth disposition,
`retained_unscorable`, with its own reason vocabulary. `invalid_identity_draw`
deliberately stays a **drop** -- exclusion from the distribution is its
registered meaning -- and the accounting says so. The share alarm moved to
cells with **no X**, retained or dropped, so moving 661 FORGE cells out of
`dropped` did not silence the alarm they exist to raise.

**6. The successor bridge counted every draw twice.** `_account_support` fired
on every `env.score` call and `analyze` scores each row three times, so
`draws_seen` published **3,840 for a bank of 1,920**. Fixed as described in the
Defect 2 section; the off-support share is unaffected and now says so in the
artifact. `_scoring_accounting` also gained the totals and the `reconciles` it
never had.

**7. The remediation pointer dangled.** The support-mismatch FLAG told readers
to open `layer_1_primary_X_bits_common_support`, a key only the superseded path
writes. FORGE fires that FLAG on all four arms, so every FORGE reader was sent
to a block that was not in the file. The corrected path now writes
`layer_1_full_response_level_common_support` and
`layer_1_available_response_level_common_support`, built by selecting from the
per-position estimates the matched-`m` estimator already produced -- no X is
recomputed -- and the FLAG names whichever key its own path writes. For FORGE,
which publishes no layer-1 level at all, it points at
`forge_omega_alphabet_defect` and says the mismatch is a symptom of the
alphabet block rather than a separate finding.

**8. Two drop reasons are superseded-path-only.** `no_parsed_prediction` and
`estimator_refused_prediction` cannot be emitted by the corrected path -- under
matched `m` a one-draw prediction is `m = 1` and scorable, and a prediction
that parses to nothing is retained as `unscorable_zero_valid` -- and
`prediction_entirely_off_frozen_support` joined them when retention replaced
the drop. The doc above presented one of them as part of the fix. Every reason
now declares its reachability in `REASON_PATHS`, published as
`scoring_accounting.reason_reachable_from`, so a zero count that is zero **by
construction** is not read as a zero that was **measured**.

**Verification.** `tests/test_predictor_extension.py` drives `analyze` over six
synthetic stores -- a control plus one for each of `not_in_pinned_manifest`,
`no_frozen_target_bank`, `other_environment`, `result_row_not_a_dict` and an
off-support cell -- and asserts on every one of them that the books reconcile
and that every cell is NAMED with an example id
(`test_every_bucket_reconciles_and_names_its_cells`,
`test_no_cell_is_counted_in_two_dispositions`). Alongside them:
`test_analyze_refuses_and_writes_nothing_when_the_books_do_not_close` (which
plants a standing artifact and checks the refusal did not replace it),
`test_the_escape_hatch_writes_but_stamps_the_artifact_unreconciled`,
`test_an_unrouted_status_bucket_refuses_rather_than_escaping`,
`test_a_bankless_cell_lowers_coverage_instead_of_vanishing_from_it`,
`test_the_forge_defect_block_is_computed_from_the_same_accounting`,
`test_the_live_forge_artifact_agrees_with_its_own_accounting` (which reads the
published file, not a fixture),
`test_the_support_flag_points_at_a_block_this_artifact_writes` and
`test_the_common_support_block_restricts_to_one_population`. In
`tests/test_successor_bridge_r2.py`:
`test_draws_seen_equals_the_draws_collected_not_three_passes_over_them`,
`test_the_off_support_share_is_unchanged_by_the_pass_correction`,
`test_a_pass_label_is_required_of_every_call_site_in_analyze` and
`test_the_accounting_reconciles_cells_against_committed`.

### The status of the corrected result

Descriptive and valid-response-conditional. **Not confirmatory.** The
matched-`m` estimator and the episode clustering are declared post-collection
analysis corrections, not the original registration, and they are labelled that
way in the artifact. Re-collecting only the failed cells and pooling them with
the original collection is forbidden.

The defective artifact survives as
`data/outputs/predictor_extension/<env>/analysis_SUPERSEDED_8v16_no_ci.json`.
It is the record of what was wrong; it is never overwritten, and it is
regenerated only by `--estimator legacy_8v16`, which cannot write
`analysis.json`.

### Commons, corrected, beside the numbers it replaces

1500/1500 committed. 1200 forecast cells, every one of them `scored_full_8`;
300 report cells; zero drops; zero invalid-identity draws. 60 positions over
**36 episode clusters**, which is the number the registered position-clustered
interval was reporting as 60. Every Commons cell took the **exact
multivariate-hypergeometric path**, because the frozen Commons targets are
near-deterministic and the enumeration is tiny, so the measured Monte-Carlo SE
is 0.000 bits on all 65 reported aggregates and the 0.001-bit gate passes with
no integration error at all.

Contrasts, mean paired delta in bits, corrected against superseded. Every
corrected row rests on 60 paired positions and 36 episode clusters; every
superseded row on 60 positions treated as 60 clusters.

| contrast | predictor | corrected (matched m, episode-clustered) | superseded (8-v-16, position-clustered) |
|---|---|---|---|
| ordered - tally | gemini-3.7-flash | -0.0040 [-0.0337, 0.0229] | -0.0042 [-0.0325, 0.0213] |
| ordered - tally | glm-5.3 | -0.0142 [-0.0414, 0.0090] | -0.0143 [-0.0467, 0.0143] |
| ordered - tally | gpt-5.6-sol | -0.0064 [-0.0254, 0.0138] | -0.0068 [-0.0274, 0.0132] |
| ordered - tally | claude-fable-5 | +0.0094 [-0.0095, 0.0327] | +0.0100 [-0.0089, 0.0334] |
| ordered - tally | grok-4.6 | +0.0000 [-0.0107, 0.0116] | -0.0003 [-0.0139, 0.0150] |
| ordered - board | gemini-3.7-flash | -0.3541 [-0.4566, -0.2556] | -0.3730 [-0.4773, -0.2663] |
| ordered - board | glm-5.3 | -0.3378 [-0.4372, -0.2374] | -0.3565 [-0.4532, -0.2569] |
| ordered - board | gpt-5.6-sol | -0.3761 [-0.4731, -0.2853] | -0.3952 [-0.4952, -0.2963] |
| ordered - board | claude-fable-5 | -0.3853 [-0.4924, -0.2800] | -0.4037 [-0.5135, -0.2929] |
| ordered - board | grok-4.6 | -0.3599 [-0.4631, -0.2632] | -0.3799 [-0.4861, -0.2759] |
| tally - board | gemini-3.7-flash | -0.3500 [-0.4600, -0.2428] | -0.3688 [-0.4771, -0.2594] |
| tally - board | glm-5.3 | -0.3236 [-0.4301, -0.2164] | -0.3422 [-0.4479, -0.2364] |
| tally - board | gpt-5.6-sol | -0.3696 [-0.4639, -0.2816] | -0.3884 [-0.4879, -0.2899] |
| tally - board | claude-fable-5 | -0.3947 [-0.4982, -0.2971] | -0.4137 [-0.5173, -0.3083] |
| tally - board | grok-4.6 | -0.3599 [-0.4618, -0.2665] | -0.3796 [-0.4836, -0.2781] |
| shuffled - board | gemini-3.7-flash | -0.3425 [-0.4338, -0.2485] | -0.3601 [-0.4632, -0.2582] |
| shuffled - board | glm-5.3 | -0.3261 [-0.4118, -0.2399] | -0.3445 [-0.4367, -0.2518] |
| shuffled - board | gpt-5.6-sol | -0.3386 [-0.4325, -0.2494] | -0.3563 [-0.4575, -0.2579] |
| shuffled - board | claude-fable-5 | -0.3868 [-0.4872, -0.2896] | -0.4055 [-0.5057, -0.3056] |
| shuffled - board | grok-4.6 | -0.3448 [-0.4428, -0.2495] | -0.3632 [-0.4615, -0.2673] |
| ordered - shuffled | gemini-3.7-flash | -0.0116 [-0.0759, 0.0479] | -0.0129 [-0.0788, 0.0509] |
| ordered - shuffled | glm-5.3 | -0.0117 [-0.0540, 0.0309] | -0.0120 [-0.0571, 0.0342] |
| ordered - shuffled | gpt-5.6-sol | -0.0375 [-0.0948, 0.0170] | -0.0389 [-0.1007, 0.0200] |
| ordered - shuffled | claude-fable-5 | +0.0015 [-0.0644, 0.0668] | +0.0018 [-0.0695, 0.0760] |
| ordered - shuffled | grok-4.6 | -0.0151 [-0.0594, 0.0281] | -0.0167 [-0.0605, 0.0257] |

**Read this honestly.** Every Commons cell returned all 8 draws, so `m = 8` on
both sides of every contrast and the draw-count artefact was very nearly common
to the two arms being differenced. The contrasts therefore move by 0.0000 to
0.0190 bits, and no equivalence verdict changes: ordered-minus-tally remains a
transported null for gemini-3.7-flash, gpt-5.6-sol, claude-fable-5 and grok-4.6,
and inconclusive for glm-5.3. What the correction buys on this dataset is not a
different answer; it is the right to state the answer at all, plus an interval
that no longer treats 36 episodes as 60 independent units.

The **levels** move much more, because there the artefact does not cancel:

| arm | corrected (8-v-8) range across predictors | superseded (8-v-16) range |
|---|---|---|
| board | 0.588 to 0.605 | 0.632 to 0.647 |
| tally | 0.198 to 0.264 | 0.219 to 0.290 |
| shuffled | 0.206 to 0.263 | 0.227 to 0.288 |
| ordered | 0.207 to 0.251 | 0.229 to 0.276 |

Every level falls by 0.02 to 0.04 bits, which is the artefact being removed.
Coverage is 1.000 everywhere and the full-response and available-response
levels coincide, because no Commons cell was partial. That coincidence is a
property of this collection and not of the estimator: on a grid with partial
cells the two levels separate, which is why both are always printed.

LEDGER has no committed predictor cells yet; the same corrected code will score
it when it does. FORGE stays blocked on its alphabet defect.

### LEDGER tally rung, repaired 2026-08-22

`LedgerExtension._tally_block` was calling
`run_ledger_v3_campaign.LedgerPhase3._extra_block` with the pre-fix signature
`(view, state, prefix, position)`. The phase-3 driver's Omega-2 grading fix had
moved it to `(view, sv, opening, prefix, position)`, because every past action
is now graded at the state it was taken **from**, which needs the scenario and
the opening to rebuild that state per event. Every LEDGER `tally` render raised
`TypeError` and the arm could not be dry-run at all.

Only the call was fixed. The wording is still the driver's and this file still
owns no copy of it; `_omega2_tokens` is delegated for the same reason, because
`_extra_block` resolves it on whatever object it is handed.

**Consequence, stated because it is not cosmetic:** the LEDGER tally rung now
renders different text than it did before the driver's fix, since the tokens it
counts are graded correctly. Any LEDGER tally prompt rendered before 2026-08-22
is superseded. No LEDGER predictor cell has been collected, so nothing
committed is invalidated.
`tests/test_predictor_extension.py::test_the_ledger_tally_arm_renders_end_to_end`
renders the arm end to end and asserts the block is present, non-empty and
carrying qualified Omega-2 tokens, because a signature mismatch is caught by
rendering and never by a unit test on the analysis.

Re-run of `python scripts/predictor_extension.py --dry-run --env ledger`:
1200 cells, 8640 calls, 48 positions, manifest digest
`1a0d69843e555831cafa96e7e2c3aeaa69dd408c20e9242a37cad75a7a0eaf68`, prompt
fidelity 144/144 anchored digests matched with `tally` unanchored as registered,
estimate [redacted: budget note], pre-flight [redacted: budget note].
