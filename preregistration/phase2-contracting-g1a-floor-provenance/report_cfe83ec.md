# Provenance: the G1a floor correction

The audit-correction record for the published phase-2 LEDGER G1a effect
sizes. Written 2026-08-22. Five documents already cited this file before it
existed; it is the appendix the [redacted: venue] write-up should draw from.

## What is corrected, and what is not

| quantity | published | corrected | bar | decision |
|---|---|---|---|---|
| `divergent_stratum_mean` | 0.3215 | **0.2445** | 0.05 | **PASS under both** |
| `flat_stratum_mean` | 0.2668 | 0.2228 | — | descriptive |
| `mean_excess_bits` | 0.3033 | 0.2373 | — | descriptive |

A 0.077-bit, ~24 % magnitude correction. The original gate decision was
CONFIRMATORY under its registered rule and survives by a factor of five; the
recalibrated magnitude is a POST-HOC AUDIT CORRECTION. Do not describe 0.2445
as the originally preregistered estimate, and do not imply the environment
gate failed because a magnitude moved.

The interim estimate of "+0.028 bits (about 9 %)", which appears in earlier
documents and session records, came from the null simulation and is
superseded by this exact recomputation.

## Discovery

**2026-08-21**, during preparation of the phase-3 replication, by simulating
the S0 gate's registered statistic under an exact null (three conditions
drawn from ONE policy, true excess exactly 0.0 bits). The null mean did not
fall toward zero as draws grew — bias, not variance. Diagnosis script:
`scripts/gate_floor_diagnosis.py` →
`docs/phase2/analyses/gate_floor_diagnosis.json`.

## The exact code path, and why the split is antithetic

`ledger-experiments/run_ledger_v2_g1a.py`, function `_split_half`. It builds
the token sequence from `sorted(counts)` and deals alternately into two
halves. Because the sequence is sorted, each token's count is split
ceil/floor between the halves: the two halves are as near identical as
parity allows. That is a variance-MINIMISING antithetic split, not an
estimate of same-condition sampling noise. Since the published statistic is
`excess = cross − within`, an under-estimated subtrahend inflates the
result.

The column that carried it, `within_arm_jsd_bits`, was described as a noise
floor. It is not one. In new reports the quantity is carried as
`antithetic_split_diagnostic_withdrawn`; the frozen artifact keeps the old
key, with this file as the deprecation mapping.

Why not simply shuffle before splitting: an independent half-sample floor is
NOISIER than the n-vs-n comparison it is subtracted from and over-corrects
into negative territory (measured in the diagnosis artifact). The registered
replacement is the restricted permutation null of `PHASE3_CAMPAIGN.md`
section 12f: unbiased by construction, no extra collection.

## The correction, exactly

`python scripts/g1a_floor_correction.py` →
`docs/phase2/analyses/ledger_v2_g1a_iter3_corrected.json`

- Re-runs the frozen phase-2 store; 72/72 rows first REPRODUCE the published
  pipeline (0.3215 exactly), then are re-floored under the permutation null.
- It **imports the gate's own `phase3_s0_gate._permutation_null`** rather
  than reimplementing it, so the corrector and the phase-3 gate cannot
  drift apart.
- Frozen parameters: `PERM_REPS = 2000`, `PERM_SEED = 20260821` (section
  12f's). The permutation unit here is the DRAW, legitimately: G1a is
  replicate calls at a frozen state, unlike S0's free-running episodes where
  the unit is the episode's assignment vector.
- Independently re-verified 2026-08-22 by an adversarial audit: values
  reproduce; the correction script's invariant checks
  (`assert_invariants`, `cell_level_degeneracy`) pass.

## The frozen artifact is untouched

`ledger-experiments/runs/ledger_v2_g1a_iter3/g1a_report.json`:
sha256 `68a12d96…afe5`, one commit in its entire history (`72f9c17`),
`git diff` empty before and after the correction ran. The producing program
`run_ledger_v2_g1a.py` was modified in DOCSTRINGS ONLY — verified by AST
comparison over every function, twice, by independent auditors — so the
published number remains reproducible from the frozen code.

## Downstream carriers, and what happened to each

| location | state |
|---|---|
| `docs/PAPER_CLAIMS.json` | corrected values carried; regenerates byte-identically from `scripts/paper_claims.py` |
| `scripts/paper_report/{report.md,report.js,harvest.py}` | harvest reads the CORRECTED artifact; original + corrected shown side by side (`pt-l-g1a*`) |
| `docs/reports/preliminar_final_results.html` | `ledger_behavior` block retains the original values with a `ledger_behavior_corrected` sibling — original preserved, correction beside it |
| `docs/phase2/OPEN_DECISIONS.md` decision 1 | SETTLED block records the exact values |
| `docs/phase2/PHASE3_CAMPAIGN.md` §12f | consequence paragraph updated 2026-08-22 from the ~9 % estimate to the exact figures |
| `ledger-experiments/run_ledger_v2_campaign.py` lines ~3058-3068 | SECOND LIVE COPY, found 2026-08-23. See below. |
| the frozen `g1a_report.json` | byte-identical, deliberately |

### The second live copy: `run_ledger_v2_campaign._split_half`

The withdrawn logic exists twice. `run_ledger_v2_campaign._split_half` is
byte-identical to the G1a original apart from an `if tok in alpha` guard that
never fires on this store (0 out-of-alphabet tokens in all 108 S4 cells).

| | |
|---|---|
| statistic affected | `P3_anticipation_pays.action_change_bits` in the frozen LEDGER campaign report, built at `_analyze_s4` (`~3015`, `~3023`) as `mean_w JSD(true, wrong_w) − _split_half(true)` |
| published | +0.0212 bits (median 0.0210), episode-clustered 95 % CI [−0.0228, +0.0552], p = 0.31 |
| corrected | +0.0044 bits (median −0.0045), CI [−0.0222, +0.0260], p = 0.68 |
| conclusion | UNCHANGED. The published CI already spanned zero, so nothing was ever asserted from this statistic's sign. What is corrected is the point estimate's provenance, not a claim. |
| correction | `python scripts/anticipation_floor_correction.py` → `docs/phase2/analyses/ledger_v2_campaign_p3_anticipation_corrected.json` |
| producing program | annotated in DOCSTRINGS ONLY, verified by AST comparison over all 107 functions against `HEAD`: module AST identical with docstrings stripped, zero changed executable bodies, one changed docstring (`_split_half`). The frozen `campaign_report.json` (sha256 `3f702454…6459`) does not appear in `git status`. |

The audit reproduced the published pipeline exactly before correcting
anything: 36/36 `per_position` rows and both headline moments, mean +0.0212.
It then showed the point estimate rests entirely on the subtrahend. Under a
shuffled same-condition split the same data flips sign to about −0.041. The
audit reported −0.0425; a 200-seed sweep gives mean −0.0414, range −0.0991 to
+0.0025.

That −0.041 is the OVER-CORRECTING BOUND, not the estimate. It is the repair
this document and §12f both reject, because an independent half-sample floor
is noisier than the n-versus-n comparison it is subtracted from, and it is
seed-dependent because no seed is registered for it. Read it only as a bound
on how much of +0.0212 the subtrahend was carrying: +0.0212 antithetic,
+0.0044 registered permutation floor, about −0.041 over-corrected.

The permutation unit is again the DRAW, and S4 admits it more cleanly than
G1a did. `stage_s4_dry` proves per position, via
`ledger_v2_bridge.s4_arms_differ_in_one_line`, that the three arms are one
board state whose rendered prompts differ in exactly one line; each arm is 8
independent draws at that frozen prompt. Blocking on `s4_id` gives 36 blocks
of 24 draws, 8 per arm in every one, so `replicates_off_support` is 0 and row
support is invariant by construction. The coarse cell-level permutation is
not degenerate here, unlike G1a's, because this statistic is asymmetric in
the arms. It agrees at +0.0049. It is reported as a secondary check and was
not used.

One incidental caution for grep-based audits: the HTML report contains a
COINCIDENTAL `0.3215` (a per-cell `bits` value in an unrelated flip record).
Not every occurrence of the number is the claim.

## What was unchanged, explicitly

The registered 0.05-bit bar; the raw model behaviour; the environment data;
every prompt; the stratification; the PASS verdict. Only the subtrahend of
the reported statistic changed, and with it the magnitude.
