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

1. Primary, inferential. Excess divergence in bits, position-clustered, SESOI
   0.038 bits.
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
