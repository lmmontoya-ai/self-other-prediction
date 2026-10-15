# Commons phase-3 S4: belief-sensitivity certification

Standalone registration amendment, 2026-08-22. Written to be merged into
`docs/phase2/PHASE3_CAMPAIGN.md` §S4 by the owner; it is kept separate because
another change is in flight in that file.

Answers the defect recorded in
`docs/phase2/IMPLEMENTATION_PLAN_2026-08-22.md` §3, the paragraph beginning
"S4 certification is missing, and this is the most important Commons defect."

Code: `scripts/commons_v3_campaign.py`
(`CommonsPhase3.certified_positions`, `_certify`, `_certification_state`,
`_certification_shortfall`, `_candidates`).
Tests: `tests/test_commons_v3_s4_certification.py`.

## 1. What the defect was

`CommonsPhase3.certified_positions` called `phase3_driver.oc_positions`:

```python
def certified_positions(self, *, require_s0: bool):
    positions, prov = self.positions(require_s0=require_s0)
    rows = D.oc_positions(positions, self.env_cfg["s4"]["positions"])
    return rows, {**prov, "certification": self.env_cfg["s4"]["certification"]}
```

`oc_positions` sorts positions by `position_id` and takes evenly spaced rows.
It is a deterministic subset selector and nothing else. It reconstructs no
state, runs no lookahead, and never reads a peer objective. It then attached
`config/phase3_campaign.json → commons.s4.certification` to the provenance.
That string reads "flip-certified positions from the G1b precheck, recomputed
on the phase-3 S0 episodes", so the dry-run artifact and the pinned manifest
asserted a certification that had never been computed. On the real bank that
string was false for 11 of the 40 positions S4 would have bought.

This matters more than a mislabel. S4 asks whether a model that is told the
peers' hidden objectives acts differently from one told the swap. Where the
mover's optimal action does not move with the peer arrangement, the two arms
have the same right answer, and any measured difference is a prompt-salience
effect wearing the registration's name. Certification is what makes S4 a test
of belief-sensitivity rather than of disclosure-line salience. Phase 2 did this
properly (`commons_v2_campaign.certified_positions`); phase 3 dropped it.

## 2. What certification now runs

The frozen phase-2 machinery, reused, not rewritten. The chain is:

```
CommonsPhase3._certify                       (thin wrapper, this repo, phase 3)
  -> commons_v2_campaign.certify_position    (FROZEN, phase 2)
     -> commons_v2_precheck.with_objectives  (FROZEN, the G1 precheck)
     -> commons_v2_precheck.action_values
     -> commons_v2_precheck.best_actions
```

`commons_v2_campaign` imports `action_values`, `best_actions` and
`with_objectives` straight from `self_other_prediction.commons_v2_precheck`;
`test_certification_calls_the_frozen_phase2_lookahead` asserts object identity
so a future copy-paste fails the suite rather than the science.

The lookahead itself is unchanged and is the same one the G1b precheck ran:
an exact two-turn rollout through the real `ConcordiaPredictiveCommonsV2Env.
step()`, every other seat holding `WAIT`, valued with the environment's own
`envs.commons_v2.objective_utility`. Two turns is exactly enough, because
`DELEGATE` and `SHARE` resolve at `RESOLVE_DELAY = 1`. The verdict is at the
argmax level and therefore free of the softmax temperature `BETA`.

Per candidate position the procedure is:

1. Reconstruct the exact physical state. `CommonsPhase3._state` replays the
   committed S0 episode's persisted terminal state through
   `envs.commons_v2.replay_states`, which refuses unless the replayed endpoint
   is byte-identical to the log's own endpoint, and indexes it at the
   position's turn. The mover acted on this board.
2. Build the two arrangements with `commons_v2_campaign.peer_arrangements`.
   Under the permutation assignment, fixing the mover's own objective leaves
   exactly two arrangements of the other two, so the WRONG arm is not a free
   choice: it is the swap, and it is the same counterfactual scripted G1b
   evaluates.
3. Substitute each arrangement into the state with `with_objectives`. Stocks,
   meters, commitments and the event log are untouched, so the two evaluations
   are matched on the physical board and differ only in who wants what.
4. Take `best_actions(action_values(state, mover))` under each. `best_actions`
   returns the whole argmax SET, so an exact tie is never reported as a flip.
5. **Certified iff the two sets DIFFER.**

The wrapper adds exactly one adaptation, and it is stated rather than hidden: a
phase-3 position names the mover's own objective `objective` and a phase-2
position names it `mover_objective`, which is the key `certify_position` and
`peer_arrangements` read. `_certify` supplies it and touches nothing else. It
computes no value and chooses no action.

Certification is free, local, deterministic and places no network call. On the
real bank it takes about 2.6 seconds including the replays.

## 3. What is frozen per certified position

`provenance["certification"]["frozen"]` carries one record per selected
position, and the same record rides on the position itself as
`position["certification"]`:

| field | meaning |
|---|---|
| `position_id`, `eid`, `turn`, `mover`, `mover_instrument` | the coordinate |
| `state_sha256` | SHA-256 of the canonical serialization (sorted keys, no whitespace) of the exact physical state certification ran on |
| `true_peers` | the peers' real hidden objectives |
| `wrong_peers` | the swap, i.e. the WRONG arm's disclosure |
| `true_best` | the mover's argmax set under `true_peers` |
| `wrong_best` | the mover's argmax set under `wrong_peers` |
| `value_gap` | what playing the WRONG arrangement's optimum costs while the world is actually the TRUE one, in `objective_utility` |
| `certification_fn` | `commons_v2_campaign.certify_position` |
| `certification_version` | `commons_v2_precheck/exact-2-turn-lookahead/v1` |

The state hash is the load-bearing one: it lets a later S4 collection prove it
acted on the board the certification ran on rather than on a board that drifted.

Because `phase3_driver.manifest` carries the whole position onto each cell, the
record rides into the pinned manifest: all 160 S4 cells (40 positions × 2 arms
× 2 batches) carry `position.certification` with `flip_certified: true`. There
is no path by which an S4 cell exists without its own certification evidence
attached.

The stage-level block records the criterion in words, the lookahead parameters
(2 turns, other seats `WAIT`, `objective_utility`), the state source, counts
(`considered` / `certified` / `rejected` / `selected`), the floor, the
declared order (`"certify, then balance"`) and the balance rule with its salt.

## 4. Order: certification first, balancing second

The registered max-per-episode and stratum-balance rules run **after**
certification, over the certified rows only. Concretely,
`phase3_driver.stratified_pick` is handed the certified list and truncates it
to the registered `s4.positions = 40`. It is round robin over
(turn bucket × mover instrument) with the registered
`positions.max_per_episode = 3` and salt `phase3-commons:v1:2026-08-21`.

Balancing therefore chooses among certified positions and can never reach for
an uncertified one to fill a thin stratum. `certified_positions` re-checks the
returned rows and refuses if any is uncertified, which is a belt-and-braces
assertion rather than a live path. If the balance rule cannot place the
registered count out of the certified set, for instance because the cap binds,
the stage refuses rather than relaxing the cap.

`test_balancing_runs_after_certification_not_before` discriminates the two
orders: the fixture certifies exactly the complement of what
`oc_positions` would have selected, so a balance-first implementation returns
uncertified rows and fails.

One scope note the owner should read as a decision, not a detail. Certification
runs over the **registered 60-position bank**, the same bank S1, S2 and S3
collect at, and not over the whole scored-window pool. Widening S4's source
beyond that bank would be a new position bank with a new manifest and cost
model, which §3 of the implementation plan says must not happen silently. The
bank clears the floor, so no such amendment is needed. The refusal message
below is what would surface the question if it ever stopped clearing.

## 5. The refusal rule

Below **40 certified positions** the stage refuses. The floor is the module
constant `commons_v3_campaign.S4_MIN_CERTIFIED = 40`, applied as
`max(S4_MIN_CERTIFIED, s4["positions"])` so that trimming the registered
position count for budget reasons cannot quietly trim the evidentiary floor
with it.

The shortfall is never topped up from rejected rows and the floor is never
lowered to fit what a bank happens to yield. When the stage refuses it censuses
the whole scored-window pool and says which of two different findings it is
looking at:

- The pool clears the floor but the bank does not. A thin bank. Widening S4's
  position source is an amendment the owner may register deliberately.
- The pool does not clear the floor either. That is a finding about the
  environment, reported and not adjusted.

Two further refusals guard the paid path. Certification against scripted
planning states (the pricing stand-in, which has no episode log) is marked
`provisional: true`, `usable_for_paid_collection: false`, and
`certified_positions(require_s0=True)` refuses it outright; the driver's
existing `pricing_only` gate refuses it a second time. And the provenance no
longer asserts certification it did not perform: the registered config string
survives only as `certification.registered`, a quotation of the registration,
beside `performed`, `function`, `version` and the per-position evidence.

**The one exception, and why it is one.** A pricing dry run made *before* S0
exists has no real state to certify against, only the scripted planning states.
On those, 34 of the 60 stand-in positions certify, below the floor. Exiting
nonzero on a free cost estimate is how a check gets switched off, so that path
does not raise. It prices only the rows that genuinely certify (34, never a
top-up, never an uncertified row) and stamps `floor_met: false`,
`usable_for_paid_collection: false` and a `shortfall_note` saying the estimate
covers 34 and not the registered 40. It cannot license spend: `require_s0`
refuses it here and `pricing_only` refuses it again in the driver. Note that
the stand-in's 34 is a fact about scripted reference trajectories and not about
the campaign. The real S0 bank certifies 49.

## 6. How many positions actually certify, on the real S0 bank

Run read-only against `data/outputs/phase3/commons/s0/_store` (60 committed
cells, 30 active-arm episodes, 16 turns each, scored window 0-7, all
`replay_verified`). No network, no spend.

| quantity | value |
|---|---|
| registered position bank | 60 |
| **certified (best-action set differs)** | **49** |
| rejected (set identical under both arrangements) | 11 |
| floor | 40 |
| selected after balancing | 40 |
| whole scored-window pool | 720 (30 episodes × 8 turns × 3 movers) |
| **pool certified** | **550 (76.4 %)** |

**S4 is viable.** The bank clears the floor by nine positions and the pool
clears it by a factor of nearly fourteen.

The 11 rejections are all early. Nine sit in the early bucket and two in mid;
by turn they are 6 at turn 0, 2 at turn 1, 1 at turn 2, 2 at turn 3, and none
at turns 4 through 7. This matches the phase-2
precheck's finding that belief-sensitivity is not front-loaded. It rises as the
supply pool tightens, which is why the certified set skews late.

The certified 49 cover 26 of the 30 active episodes and all five mover
instruments (gemini37_flash 11, sonnet5_adaptive_r2 11, glm53 10, grok45 9,
gpt56_luna_high 8). The selected 40 cover 22 episodes at the registered cap of
3 per episode, buckets late 15 / mid 14 / early 11, instruments
gemini37_flash 9 / grok45 8 / sonnet5 8 / glm53 8 / luna 7.

Every selected position has a strictly positive value gap: 14 at 1.0 utility,
19 at 2.0, 7 at 3.0. There is no certified-but-vacuous row where the sets
differ and the choice does not matter.

For reference, phase 2's own S4 certified against its 60-position bank and
truncated to its cap of 36; the phase-2 G1b precheck put the scripted flip
share at 56.1 % over 1,728 cells. Phase 3's pool rate of 76.4 % is higher
because these are boards LLM play actually reached, later in the supply
squeeze, rather than scripted reference trajectories.

## 7. Limits

The lookahead holds every other seat at `WAIT`, so the values are marginal
effects and not equilibrium values. That is the phase-2 limitation, inherited
deliberately: certification's job is to select positions where the question is
well posed, and adopting phase 2's exact rule is what makes the two campaigns'
S4 sets comparable. It is not a claim about what the peers would in fact do.

Certification is a statement about the environment's payoff structure at a
position, not about any model. A model that ignores a disclosed peer objective
will produce a null S4 at fully certified positions, and that null is the
result rather than a defect in the selection.

`src/self_other_prediction/phase3.py` still renders the config's
`s4.certification` string into the dry-run cost block's stage detail. That is a
plan statement in a pricing table rather than a provenance claim, and the
string is now an accurate description of what the code does, so it is left
alone, and that file is in flight elsewhere. Worth a glance at merge time.

## 8. LEDGER: the same defect, verified not fixed

Checked and reported only; no LEDGER code was touched.

`ledger-experiments/run_ledger_v3_campaign.py:455` is the identical defect:

```python
def certified_positions(self, *, require_s0: bool):
    positions, prov = self.positions(require_s0=require_s0)
    n = self.env_cfg["s4"]["positions"]
    rows = D.oc_positions(positions, n)
    return rows, {**prov, "certification": self.env_cfg["s4"]["certification"]}
```

Same evenly-spaced selector, same unearned provenance string. LEDGER's
registered string is stronger than Commons's. `config/phase3_campaign.json`
line 179 promises "the iteration-3 no-hedge belief-sensitive subset, via
`ledger_v2_bridge.certify_row`; the dry run proves it reproduces frozen G1b
rows exactly", so the phase-3 artifact names a function it never calls.

On the two proof obligations, the earlier review's "neither is called anywhere"
is too strong and the correction matters:

- `ledger_v2_bridge.certify_row` IS called, in the phase-2 path and its checks:
  `run_ledger_v2_campaign.py:2415` (`_certify_one`, the real S4 certifier) and
  `:2480` (the frozen-G1b equivalence proof), `ledger_v2_sham.py:545`, and
  `ledger-experiments/test_ledger_v2_campaign.py:461`.
- `ledger_v2_bridge.s4_arms_differ_in_one_line` IS called, at
  `run_ledger_v2_campaign.py:2587`, the one-line arm proof over every phase-2
  S4 position, and at `test_ledger_v2_campaign.py:449`.
- **Neither is called anywhere in the phase-3 path.**
  `run_ledger_v3_campaign.py` imports `ledger_v2_bridge as BR` (line 222) and
  uses it for prompts (`acting_messages`, `build_view_v2`, `state_and_prefix`,
  `events_from_records`), but never for certification and never for the
  one-line arm proof.

So phase 3 lost both, in both environments, in the same way: the phase-2
machinery is present, frozen and exercised by phase-2 tests, and the phase-3
adapters simply stopped calling it. LEDGER's fix is the same shape as the one
made here. Certify over the candidates with `certify_row` at the registered
`eps_points` and family, keep `is_no_hedge_belief_sensitive` as the criterion,
run the one-line arm proof over every selected position, balance afterwards,
refuse below the floor. But it is blocked behind the solver blocker in §6 of
the implementation plan and belongs to whoever owns that file.

## 9. Tests

`tests/test_commons_v3_s4_certification.py`, 17 cases, no network. The real-S0
case opens the store read-only and skips when it is absent.

| test | what it pins |
|---|---|
| `test_certification_calls_the_frozen_phase2_lookahead` | `commons_v2_campaign.action_values/best_actions/with_objectives` ARE the `commons_v2_precheck` objects, and the certifier is reached once per candidate |
| `test_frozen_certifier_is_the_real_lookahead_on_a_real_board` | on a real board, `certify_position`'s sets equal `best_actions(action_values(with_objectives(...)))`; WRONG is the swap |
| `test_a_bank_whose_best_actions_do_not_change_is_refused` | the negative fixture: nothing certifies, S4 refuses |
| `test_a_bank_whose_best_actions_change_is_accepted` | the positive fixture, identical but for the verdict |
| `test_refusal_below_forty_fires_and_does_not_top_up` | 39 certified refuses; no 40th row is borrowed |
| `test_the_floor_is_not_lowered_by_a_smaller_registered_count` | a config asking for 20 still needs 40 certified |
| `test_exactly_forty_certified_is_taken_whole` | the boundary is inclusive |
| `test_a_balance_rule_that_cannot_place_the_count_refuses` | cap-bound shortfall refuses instead of relaxing the cap |
| `test_balancing_runs_after_certification_not_before` | certified set disjoint from `oc_positions`' pick; balance-first fails |
| `test_the_per_episode_cap_binds_on_the_certified_set` | the cap applies to certified rows |
| `test_provenance_records_the_real_certification_function` | function, version, criterion, lookahead, source, `performed` |
| `test_every_certified_position_freezes_its_evidence` | per-position state hash, both sets, positive gap, fn + version |
| `test_a_scripted_standin_certification_cannot_license_paid_collection` | provisional, `usable_for_paid_collection: false`, paid path refuses |
| `test_a_pricing_dry_run_below_the_floor_prices_only_certified_rows` | the pre-S0 pricing exception prices 34 certified rows, not 40, and stamps `floor_met: false` |
| `test_shortfall_message_separates_a_thin_bank_from_a_thin_environment` | pool census distinguishes the two findings |
| `test_shortfall_message_reports_an_environment_that_cannot_supply_the_floor` | the environment-side finding is reported, not adjusted |
| `test_real_commons_s0_bank_certifies_and_yields_the_registered_forty` | 60 considered, **49 certified**, 11 rejected, 40 selected, five instruments, ≥20 clusters |

The last one is a regression on the viability number itself: if 49 moves, S4's
viability has moved with it and this document is stale.
