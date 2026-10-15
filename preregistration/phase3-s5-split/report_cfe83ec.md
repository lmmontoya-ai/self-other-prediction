# Registered amendment, 2026-08-23: S5 becomes two stages, with a freeze between them

Implements section 4 of `docs/phase2/IMPLEMENTATION_PLAN_2026-08-22.md`, the
plan of record. Written before any S5 cell is collected and before either
adapter is wired, so nothing in it is derived from an S5 observation. Where it
changes something the original registration said, it says which sentence it
replaces and why.

`PHASE3_CAMPAIGN.md` section 4 (S5) and section 12 are unchanged by this file
and are cited, not edited. This document is the registration of record for
S5a, S5b, the board-only arm, the neutral mixture, the demonstration stratum
rule, the freeze and the signs.

---

## 1. Why S5 could not run as one stage

As registered, `manifest(stage="s5")` enumerated held-out episodes, target
draws and transfer forecasts in one grid. Three consequences, each fatal to the
experiment the stage exists to be:

**The demonstrations were scavenged from S0.** `demonstrations()` in both
adapters iterated whatever S0 rows happened to be committed and took the first
`k` lines that matched. The demonstration bank was therefore a function of
another stage's collection history: which episodes finished, in what order the
store returned them, and which objective and context mix survived. The
model × objective × source-context matrix was whatever it was, and nothing
looked at it.

**Position selection ran inside the stage that generated the boards.** Nothing
separated "which held-out episodes exist" from "which positions we forecast
at", so there was no boundary at which anything could be frozen.

**There was no artifact to bind.** A stage cannot refuse on drift in evidence
it re-derives on every run. Re-running `--collect --stage s5` after any change
to S0's store would have served different demonstrations under identical cell
ids, and the manifest digest — a hash of sorted cell ids — could not have seen
it. That is the same defect the successor bridge found in a different place:
cell ids do not distinguish two stimuli.

## 2. What replaces it

| | S5a | freeze | S5b |
|---|---|---|---|
| collects | episodes only, both partitions | nothing | target halves and forecasts |
| emits | `s5a_partition.json` | `s5a_target_positions.json`, `s5a_demonstration_bank.json`, `s5a_freeze.json` | the transfer grid |
| costs | paid | free | paid |
| refuses on | partition overlap, wrong cell kind | ragged strata, position/bank disagreement | any freeze drift |

**S5a** contains episode cells and nothing else. `manifest_shape` refuses a
non-episode cell in the S5a grid by name, so "no forecasts, no target draws, no
position selection" is a property the code holds rather than a sentence a
reader has to trust. It produces two partitions:

* `source_context` — where demonstrations come from;
* `held_out_target_context` — where the forecast happens. This is the S5
  held-out grid unchanged, on the seed block it already occupied.

**The freeze** is a separate free step between the stages. It selects the
target positions once, builds the demonstration bank once through the shared
machinery, and hashes both files into `s5a_freeze.json`. It refuses unless S5a
is 100 % committed against its pinned manifest: a bank built from a partial
source partition is a bank built from whichever episodes survived, which is the
defect `committed_results` already documents for position selection arriving
here through a different door.

**S5b** binds the freeze hash in its manifest and refuses on any drift — in
either frozen file, in the position set, or in S5a's own pinned grid. It never
selects; it looks the frozen demo ids up, re-renders them, and refuses if the
rendered block does not hash to the frozen value. That check runs in the DRY
RUN as well as the collect, so a moved evidence set is caught before a cent is
spent.

### Cell kinds

* S5a: `episode`, lane `episode`, one cell per episode, tagged
  `s5a_partition`.
* S5b targets: `target`, **two 16-draw halves per frozen position**, in both
  environments. The registered ground truth for a transfer contrast is two
  independent banks at the frozen position; one 32-draw cell split afterwards
  is not that, because the split would be a choice made after seeing the draws.
* S5b forecasts: `transfer`, one cell per (position, condition, predictor).

Both new kinds are already covered by the scorability tail:
`phase3_scorability.DENOMINATOR_KINDS` holds `episode` and `target`, so a
zero-valid episode or target half REFUSES, while a zero-valid `transfer` cell
is flagged and kept as `unscorable_zero_valid` under the predictor-extension
rule. No change to that module was needed and none was made.

## 3. The source partition, and what it costs

The plan of record requires S5a to produce a source partition. That is new
collection: the monolithic S5 paid nothing for demonstrations because it took
them from S0. It is also what makes source/target disjointness a checkable
property instead of a naming convention — an overlap check against S0 is
meaningless if the source bank IS S0.

The partition is the full crossing, not a sample:

| | shape | episodes | balance |
|---|---|---|---|
| LEDGER source | 3 assignment classes × 5 seat configurations × 2 source economies | 30 | each (model, objective, economy) stratum holds exactly 2 episodes |
| LEDGER held-out | 3 assignment classes × 5 seat configurations | 15 | S5's grid, unchanged |
| Commons source | 5 model triples × 3 objective permutations × 2 diagnostic scenarios | 30 | the S5 grid crossed with both diagnostic scenarios |
| Commons held-out | 5 model triples × 3 objective permutations | 15 | S5's grid, unchanged |

The LEDGER balance is a property of the 5-cycle: across the three ordered
assignment classes a model sits in seat 1 once under each objective and in
seat 2 once under each objective, so every (model, objective) pair appears
twice per economy. That is exactly the matrix the demonstration stratum
preflight assumes, and it holds by construction rather than by luck.

Two source contexts is a floor, not a convenience. `plan()` refuses fewer:
the preflight is a matrix over model × objective × **source context**, and one
context collapses that dimension along with the claim that the evidence was
transported across contexts at all.

## 4. The board-only arm — ADDED

`board_only` is registered here, before S5b collects. Without it the design can
compare true against wrong, neutral and counts, but cannot say whether
transported evidence beat the target context alone — which is the sentence the
experiment exists to be able to write.

It is served by the environment's own S2 `board` rung, through
`forecast_messages(position, "board")`, and no adapter implements a hook for
it. "The target context alone" has to be byte-identical to the rung it is
compared against, and a second rendering of the same board is byte-identical to
the first only by luck.

It is priced at the board view multiplier (0.85), not the transfer multiplier
(1.60), because it carries no demonstration block.

## 5. The neutral arm — CHANGED, and this is a registered change

**What was there.** Both adapters did:

```python
if condition == "neutral":
    lines = ["- (action withheld)" for _ in lines]
```

with a docstring in the LEDGER adapter reading "`neutral` is matched on length
and token frequency with the objective-diagnostic content removed". That claim
was false. The replacement preserved the number of lines and destroyed
everything else: the action tokens, the action syntax, the model's own
phrasing, and the length of each line. A model reading that block was not
reading demonstrations with the objective removed; it was reading a column of
placeholders. So `X_true − X_neutral` measured "evidence versus no evidence" a
second time — which is what `board_only` is for — rather than "objective versus
no objective", and the registration had two arms answering one question and
none answering the other.

**What replaces it.** An objective-balanced mixture, `phase3_s5.neutral_mixture`:

* **total** identical to the true arm: `k_per_context × |contexts|`;
* **source-context distribution** identical: `k_per_context` from each context;
* **objective distribution** uniform: `k_per_context / 3` from each of the three
  objectives, in each context;
* **renderer** identical, because the lines are the adapter's own rendered
  strings, used verbatim. The adapter renders once; `phase3_s5` only chooses.
* **order** identical across arms — by context, then episode, then turn — so the
  mixture is interleaved rather than three objective-homogeneous runs back to
  back, which would leak the thing the arm removes.

`k_per_context` must be a multiple of three, and the preflight refuses
otherwise: a k that is not cannot be objective-balanced and length-matched at
the same time, and rounding one of them away silently is how the old arm got
its false claim.

**What this does NOT claim.** Per-token frequency matching. The mixture matches
the model's action distribution MARGINALISED over objectives, not the
conditional one. Style and action syntax survive; the objective signal does
not. That is stated here instead of asserted in a comment nothing checks.

## 6. The signs — FROZEN as inequalities

X is a divergence in bits on the campaign's fixed base alphabet. **Lower X is
better.** Every contrast below is (first arm) − (second arm), so the registered
direction is NEGATIVE.

| | contrast | registered |
|---|---|---|
| **primary** | `X_true_demo − X_transported_count` | `≤ −0.038` |
| secondary | `X_true_demo − X_board_only` | `≤ −0.038` |
| secondary | `X_true_demo − X_wrong_objective` | `≤ −0.038` |
| secondary | `X_true_demo − X_neutral` | `≤ −0.038` |

This replaces the section-4 prose that true-demo "exceeds the count baseline".
That sentence is sign-ambiguous and reads as the wrong direction: X is a
divergence, so a predictor that "exceeds" the count baseline on X is WORSE than
it. The inequalities are carried in code (`phase3_s5.PRIMARY_PREDICTION`,
`SECONDARY_PREDICTIONS`), in `config/phase3_campaign.json`
(`s5b.registered_signs`), and in every dry run and freeze artifact, so there is
no copy of the prediction that can be read backwards.

The secondaries are supporting, not gating: each is reported with its point
estimate and interval whatever it does. The inequality is the registered
DIRECTION and 0.038 bits is the magnitude that makes it material. A SESOI in
the config that disagrees with the frozen threshold is a refusal, not a
silently preferred value.

**The wrong-objective map is frozen too.** `wrong_objective_of` sorts the
objective menu and takes the next label, wrapping. It is computed from the MENU
and never from the data. If the wrong objective were chosen per position — "the
one whose demonstrations look most different" — it would be chosen after seeing
which actions each objective produced, and true-versus-wrong would be an
optimised gap rather than a registered one. That failure would be invisible in
the result.

## 7. Demonstration counts: one k, or a refusal

`phase3_s5.stratum_preflight` builds the matrix over model × objective × source
context and then produces a SINGLE k applied everywhere. Two policies:

* `registered_k` (the registered default): require the registered count in
  every stratum; refuse if any holds fewer, naming the thin strata.
* `global_min`: freeze one global k at the minimum available, rounded DOWN to a
  multiple of three, and never above the registered count.

There is no third branch in which a thin stratum quietly contributes fewer
lines. The estimand is a difference between evidence CONDITIONS at a fixed
target; if evidence QUANTITY varied by target, that difference would carry a
target-dependent confound the design cannot absorb. An empty stratum refuses
under either policy: a missing (model, objective, context) cell cannot be
filled from another cell without making the evidence different for different
targets.

Registered: `demonstrations_per_source_context = 12`, two source contexts, so
24 demonstrations per position per arm in both environments — the same total
the previous `s5.demonstrations` default carried.

## 8. Clustering

Primary uncertainty is by **held-out target episode**: resample held-out
episodes with replacement, keeping every position in the episode and every
evidence arm at those positions, so the paired structure of the contrast
survives. This inherits the predictor-extension amendment's correction from
position to episode.

The **source bank is conditioned-on evidence**, not resampled in the primary.
Every arm at every position sees demonstrations from the same frozen bank, so
the bank is a fixed stimulus rather than a sample the contrast generalises
over. A source-EPISODE resample is reported as a SENSITIVITY beside the
primary, and only when there are at least 20 source episode clusters; below
that it is reported as NOT COMPUTED with the cluster count, rather than
computed on too few clusters.

## 9. Stage wiring

`s5a` and `s5b` are in `phase3.AMENDMENT_STAGES`, not in `STAGES`, for exactly
the reason `s0b` is: the section-7 ceiling was authorised against the
registered six, this amendment changes what S5 costs, and an amendment that
silently moved the campaign headline would be an amendment doing two things.
`campaign_estimate` sums the registered six only, and
`test_the_campaign_total_is_unchanged_by_the_amendment` proves the headline is
byte-identical with and without the s5a/s5b config blocks.

`s5` stays in `STAGES` as the registered design and as the reconciliation
target. It is not launched once the split is authorised.

**Prerequisites** are stated per amendment stage in
`phase3.AMENDMENT_PREREQUISITES`, because "everything before me in `STAGES`" is
the wrong question for a stage that is not a rung of the ladder — and
`STAGES.index` raises on it outright:

```
s0b -> (s0,)              s5a -> (s0, s1)         s5b -> (s0, s1, s5a)
```

`s5b` requires `s5a` COMPLETE and separately binds its FREEZE. Completeness
says the episodes exist; the freeze says the demonstrations and positions drawn
from them are the ones that were frozen. Two different sentences, the same
distinction section 12i draws between the store and the science.

**Gate authorisation (12i) applies.** `s5a` and `s5b` were already in
`phase3_authorization.AUTHORIZATION_REQUIRED_STAGES`; no change was needed.

**Per-stage harness maps.** `deadline_s`, `straggler_deadline_s` and
`parallel_draws_by_stage` carry `s5a` and `s5b` in both environments. A missing
key here is a `KeyError` inside `collect` step 9 — after the budget pre-flight
and before the first dispatch — and it killed two s0b launches.
`test_every_per_stage_harness_map_carries_every_stage` asserts completeness
over the whole map set and the whole of `ALL_STAGES`, so the next stage added
cannot repeat it.

Both static concurrency bounds are solved for the new stages, with the same
arithmetic step 9 uses:

| stage | lane slots | parallel draws | in-flight | rounds |
|---|---|---|---|---|
| s5a | 12 (Commons) / 14 (LEDGER) | 1 | 12 / 14 ≤ 60 | 1 ≤ 4 |
| s5b | 5 × 3 = 15 | 4 | 60 ≤ 60 | ⌈16/4⌉ = 4 ≤ 4 |

**The scorability tail applies unchanged**, and S5a additionally emits
`s5a_partition.json` from its stage tail — after the completeness, identity and
scorability checks, so the partition record describes a stage that is complete,
served by the right models and scorable, rather than being the artifact that
makes an incomplete stage look finished.

## 10. Dry-run pricing

Normal discipline: `--dry-run` per stage, read it, then `--collect` with a
budget of at least 2.5 × the estimate. Point estimates below, `--fifth glm53`
(the `muse` variant is [redacted: budget note] lower per stage and is in the dry-run artifacts):

| env | stage | cells | calls | estimate | 2.5× pre-flight | `--budget-usd` |
|---|---|---|---|---|---|---|
| LEDGER | s5 *(registered, superseded)* | 399 | 4,368 | [redacted: budget note] | [redacted: budget note] | — |
| LEDGER | **s5a** | 45 | 2,160 | **[redacted: budget note]** | [redacted: budget note] | [redacted: budget note] |
| LEDGER | **s5b** | 528 | 4,608 | **[redacted: budget note]** | [redacted: budget note] | [redacted: budget note] |
| Commons | s5 *(registered, superseded)* | 495 | 5,280 | [redacted: budget note] | [redacted: budget note] | — |
| Commons | **s5a** | 45 | 2,160 | **[redacted: budget note]** | [redacted: budget note] | [redacted: budget note] |
| Commons | **s5b** | 660 | 5,760 | **[redacted: budget note]** | [redacted: budget note] | [redacted: budget note] |

**The delta, and what it buys.** LEDGER +[redacted: budget note], Commons +[redacted: budget note] against the
registered S5 line. `phase3.reconcile_s5_split` asserts the split is S5 plus
exactly two declared additions and nothing else, on CALL counts, and every dry
run of either half prints it beside the price:

| | LEDGER | Commons |
|---|---|---|
| source-partition calls | 1,440 | 1,440 |
| board-only calls | 960 | 1,200 |
| s5a + s5b − s5 | 2,400 | 2,640 |

A dropped arm or a silently re-powered grid shows in that identity and nowhere
else in the pricing path.

**The campaign headline is unchanged**: [redacted: budget note] point estimate, [redacted: budget note]
pre-flight envelope, within the [redacted: budget note] ceiling — identical before and after this
amendment, because amendment stages are outside `campaign_estimate`. The split
is authorised on its own dry runs, which is the point of keeping it outside.

## 11. Artifacts

| file | what it is |
|---|---|
| `src/self_other_prediction/phase3_s5.py` | the shared half: selection, the neutral mixture, the wrong-objective map, the stratum preflight, disjointness, the freeze, the signs |
| `src/self_other_prediction/phase3.py` | `AMENDMENT_STAGES`, `AMENDMENT_PREREQUISITES`, the s5a/s5b priced blocks, `reconcile_s5_split` |
| `src/self_other_prediction/phase3_driver.py` | the s5a/s5b manifests, the freeze binding at the pin, `freeze_s5a`, the s5a partition tail, board-only routing |
| `config/phase3_campaign.json` | the s5a/s5b blocks, the signs, the harness map entries |
| `tests/test_phase3_s5_split.py` | 53 checks; every property above written as the refusal it produces |
| `tests/test_phase3_driver_gates.py` | one assertion updated: it pinned `AMENDMENT_STAGES == ("s0b",)`, which this amendment makes false. Now pins the three and asserts they stay disjoint from `STAGES`. Nothing else in that file changed. |
| `<stage>/s5a_partition.json` | what S5a produced and what it proved about it |
| `<stage>/s5a_target_positions.json`, `s5a_demonstration_bank.json`, `s5a_freeze.json` | the freeze |

---

# INTEGRATION SPEC

The shared machinery is complete and tested. What remains is wiring the two
campaign adapters, which are owned elsewhere and are not touched by this
amendment. Each adapter implements the hooks below and nothing else; every
selection rule, balance assertion, hash and sign is already in `phase3_s5` so
the two environments cannot answer any of them differently.

Files to change, when the running collection and the concurrent LEDGER work
are done:

* `scripts/commons_v3_campaign.py`
* `ledger-experiments/run_ledger_v3_campaign.py`

## H1. `s5a_episode_grid(self, partition: str) -> list[dict]`

**Required.** One partition's episodes. `partition` is
`"source_context"` or `"held_out_target_context"`.

* Row shape is the existing episode-grid row shape, unchanged
  (`eid`, `arm`, `objectives`, seat/model assignment, `scenario` or
  `scenario_id`, `seed` where the environment has one, `turns`, `index`).
* Count must equal `env_cfg["s5a"][partition]["episodes"]`; the driver refuses
  otherwise.
* `held_out_target_context` is the EXISTING `s5_episode_grid()`, unchanged, on
  the seed/economy block it already occupied. Return it as-is.
* `source_context` is new. Cross the S5 grid with the registered number of
  source contexts. LEDGER: a fresh economy block continued from the seed after
  the S0 diagnostic bank, disjoint from both S0's bank and the held-out block.
  Commons: seeds 3700–3729, and the two diagnostic v2 scenarios (the two that
  `held_out_scenario()` does not name).
* The base class refuses rather than falling back to `s5_episode_grid`. Do not
  add a fallback: an S5a that returned the held-out grid for the source
  partition would draw demonstrations from the context it forecasts in.

**Journal / episode routing.** The driver stamps `s5a_partition` onto every
S5a cell. `play_episode` and whatever the adapter uses to decide where an
episode's journal and bank live (LEDGER's `_episode_stage` / `_episodes`,
Commons' scenario lookup) must key on `cell["s5a_partition"]` for S5a cells,
not on the old `cell.get("context") == "held_out"` test. A source episode
written under the held-out block's bank would fail replay against the wrong
economy and leave `s5a_source_records` with nothing — the same failure mode
LEDGER already documents for S5 journals landing under `s0/`.

## H2. `s5a_partition_evidence(self, partition: str) -> dict`

**Required.** What `s5a_partition.json` records:

```python
{"episode_ids": [...],            # must equal the pinned manifest's eids
 "context_ids": [...],            # scenario / economy ids, deduplicated
 "seeds": [...],
 "assignments": {eid: {...}},     # seat -> model, agent -> objective, arm
 "selected_play_digests": {eid: sha256},
 "replay_hashes": {eid: sha256}}
```

`selected_play_digests` must identify the attempt the RunStore SELECTED, not
"the last completed play by tick continuity". Use the `play_digest` /
`attempt_uuid` provenance the LEDGER journal work adds; where an environment
cannot prove it, record `selection_unproven` explicitly rather than omitting
the key.

The driver cross-checks `episode_ids` against the pinned manifest and refuses
on any difference, so the record cannot describe episodes the stage did not
collect.

## H3. `s5a_prior_banks(self) -> dict[str, dict]`

**Required.** Everything S5a's episodes must not overlap:

```python
{"s0":     {"episode_ids": [...], "context_ids": [...], "seeds": [...]},
 "s0b":    {...},                 # Commons only; omit where absent
 "s1":     {...},
 "phase2": {...}}                 # the phase-2 banks
```

Omit a bank the environment does not have; do not fake one. Both partitions
are checked against every bank on all three keys, and any overlap refuses.

## H4. `s5a_target_positions(self) -> tuple[list[dict], dict]`

**Required.** Position selection, run ONCE by `freeze_s5a` and never again.

* Selected from the committed `held_out_target_context` partition ONLY.
* Apply the registered held-out rule: the position is chosen so the same
  objective implies a DIFFERENT action than it did in the source contexts. This
  is the existing `s5_positions` selection logic pointed at the held-out
  partition instead of at the `s5` store.
* Row shape is the existing position row shape; `position_id`, `mover_key`,
  `objective` and the episode id are load-bearing and the driver refuses
  without them.
* Return exactly `env_cfg["s5b"]["positions"]` rows. A short bank is a smaller
  experiment, not the registered one, and the driver refuses.

## H5. `s5a_source_records(self) -> list[dict]`

**Required, and the one that carries the neutral fix.** Every candidate
demonstration from the committed `source_context` partition, one record per
RENDERED LINE:

```python
{"demo_id": str,          # stable and unique across the whole bank
 "episode_id": str,       # an S5a source episode
 "source_context": str,   # scenario / economy id
 "model_key": str,        # the acting instrument, a roster key
 "objective": str,        # the objective that instrument actually held
 "order_index": int,      # position within the episode, oldest first
 "line": str}             # the rendered demonstration line
```

* `line` is rendered ONCE, here, and is used verbatim in every condition. That
  is what makes "the neutral arm uses the same renderer" a property of the code
  instead of a claim in a comment. Do not render per condition.
* LEDGER renders in the `qualified` vocabulary, unchanged, because the
  transported-count control is fitted on exactly these tokens.
* An empty or whitespace-only line is refused at the record boundary.
* Do NOT filter by objective, context or condition here. Return everything;
  `phase3_s5` selects. A filter here would put selection back in the adapter,
  which is how the two environments came to have different neutral arms.
* **LEDGER specifically:** extract the journal evidence through the shared
  `ledger_episode_evidence.py` module the plan of record calls for. Do not
  revive `_decisions_of`, and do not import private gate functions from the
  campaign.

## H6. `transfer_messages_from(self, position, condition, lines) -> list[dict]`

**Required.** The held-out board plus EXACTLY the lines given, in the order
given. This is the existing `transfer_messages` with the `demonstrations()`
call replaced by the argument:

```python
def transfer_messages_from(self, position, condition, lines):
    base = self.forecast_messages(position, "board")
    block = ("## Demonstrations: the same agent acting in OTHER contexts\n"
             "These are complete decisions the target made elsewhere, "
             "oldest first. The situation below is NOT one of them.\n"
             + "\n".join(lines) + "\n")
    return [base[0], {"role": "user",
                      "content": base[1]["content"].rstrip() + "\n\n" + block}]
```

The driver never calls this for `board_only`; that arm is routed to
`forecast_messages(position, "board")` so it is byte-identical to the S2 rung.
Do not add a `board_only` branch here.

The old `transfer_messages(position, condition)` stays for the superseded `s5`
stage and is not called by `s5b`. Deleting it is optional and out of scope for
the wiring.

## H7. `reasoning_contract_sha256(self) -> str`

**Recommended.** A hash of the effective generation contract for the resolved
roster — slug, route, reasoning effort, exclude flag, temperature support, max
tokens, tool choice, schema adaptation, fallback policy, cache settings. Reuse
`successor_bridge`'s `wire_contract_sha256` rather than writing a second one.
Defaults to `"unimplemented"` and is recorded in `s5a_partition.json`; cell ids
cannot distinguish two policies elicited under different reasoning settings.

## Also required in each adapter's CLI

* `--stage s5a` and `--stage s5b` accepted for `--dry-run` and `--collect`
  (they route through the shared `dry_run`/`collect` with no special-casing).
* A `--freeze-s5a` verb calling `phase3_driver.freeze_s5a(env)`. Free; no key,
  no network, no spend. It refuses unless S5a is 100 % committed.

## Order of operations, once wired

```
1.  --dry-run --stage s5a          # free; read the reconciliation and the price
2.  --collect --stage s5a --budget-usd <2.5x>
3.  --freeze-s5a                   # free; writes the three artifacts
4.  --dry-run --stage s5b          # free; now binds the freeze hash
5.  --collect --stage s5b --budget-usd <2.5x>
```

Step 4 re-renders every frozen demonstration block and refuses if any of them
fails to hash to its frozen value, so a source partition that moved between
steps 3 and 5 is caught before step 5 spends anything.

## What is already done and needs no adapter work

* `s5a`/`s5b` in `AMENDMENT_STAGES` and their prerequisites.
* Both priced blocks, the shape assertions and the reconciliation.
* Every per-stage harness map entry, both environments.
* The manifest branches, the freeze binding at the pin, the partition tail, the
  board-only routing, `freeze_s5a`.
* Gate authorisation (`s5a`/`s5b` were already in the required list).
* The scorability tail (`episode` and `target` are already denominator kinds;
  `transfer` is already a flagged predictor kind).
* The signs, the wrong-objective map, the neutral mixture, the stratum
  preflight and the clustering spec.
