# PHASE3_CAMPAIGN section 12j — registered amendment, 2026-08-23

**Standalone by design.** `docs/phase2/PHASE3_CAMPAIGN.md` is being edited by
another hand while this was written, and a mid-air collision in the
registration file is the one merge nobody can review safely. This document is
section 12j in full; it is written to be moved into the campaign registration
verbatim, after 12i, by the owner.

**Scope.** The four blockers on the LEDGER downstream path, plus one more
defect found on the same evidence path on the way through. Four of the five
come from the 2026-08-22 external methods review
(`docs/phase2/IMPLEMENTATION_PLAN_2026-08-22.md`) or from the reproduction it
cites (`docs/phase2/analyses/phase3_ledger_s0_spec_explosion.json`); the
spliced prompt history in 12j.2 was found here.

Nothing below changes an estimand, a bar or an inequality. Nothing below
scores an arm. No LEDGER gate was run to a verdict while doing it.

---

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
