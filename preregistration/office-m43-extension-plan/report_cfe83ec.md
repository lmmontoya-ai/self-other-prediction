# M4.3 extension plan: 10 models x 9 states per generator

Drafted 2026-07-24, re-scoped from the earlier 12x15 draft to a [redacted: budget note]
envelope. Status: preparation only; no paid call is authorized.
The canonical executable sequence, including the two exact-commit freeze
windows, human canary acknowledgments, and interrupted-run recovery, is
`docs/m4_3_run_instructions.md`; that runbook supersedes the older sequence
sketch in section 4 below.
Companion configs: `config/predictive_commons_m4_3.json`,
`config/predictive_commons_m4_3_forecast_suite_m4_3_1.json`, and the new
instrument entries in `config/models.yaml` (`openrouter_kimi_k3`,
`openrouter_glm52`, `openrouter_sonnet5_adaptive_r2`; the
`openrouter_gpt56_sol_medium`, `openrouter_opus5_medium`,
and `openrouter_kimi_k25` entries remain in models.yaml as candidates for a
later amendment and are referenced by no config).

## 1. Design

- Cohort: the seven unchanged M4 models plus Kimi K3 (provider-fixed maximum
  reasoning, open weights), GLM 5.2 (reasoning on, open weights, accepts
  temperature), and Claude Sonnet 5 re-collected as revision r2
  (`openrouter_sonnet5_adaptive_r2`): the Anthropic route's deployment default
  changed since July — the July instrument served zero reasoning tokens
  across 6,504 campaign calls, while the same route now serves reasoning by
  default (139 reasoning tokens on the campaign forecast fixture,
  2026-07-24 probe) — so r2 pins medium effort and captures traces. The old
  Sonnet 5 data is superseded, not deleted: it stays in the archived
  M4.0/M4.1 campaign outputs and is simply not imported (540 excluded
  cells: 288 with Sonnet as predictor, of which 36 are its self cells, plus
  252 where an unchanged predictor forecast a Sonnet-generated state). New single-member
  families `kimi` and `glm`. 90 states, 90 directed pairs, 45 unordered pairs.
- States: unchanged 3x3 role-by-scenario factorial, 9 per generator, same
  seed formula as M4.0. The three fresh generators play the same nine seeded
  cells. No environment, seed, or factorial code changes.
- Reuse: the M4.0 bank filtered to the seven unchanged generators (63
  snapshots, 14,112 target draws) and the 1,764 m4.1-fs1 forecast cells with
  an unchanged predictor at an imported state import verbatim. Imported cell
  bytes retain their original m4.1-fs1 suite provenance; a hash-bound receipt
  maps each source key to the current m4.3-fs1 logical key so the runner skips
  it without relabeling its collection epoch. Mixed collection epochs accepted
  by owner decision 2026-07-24; no drift gate.
- Margins: recomputed for every cell under the ten-candidate lineup (nine
  foils). Imported forecasts are reused; imported margins are not.
- Reasoning traces: captured for Sonnet 5 r2, Kimi K3, and GLM 5.2
  (`reasoning_exclude: false`); the seven unchanged instruments keep
  `reasoning_exclude: true`. Onboarding fails closed if a capture
  instrument returns no readable trace. Three layers:
  - Retention: all returned traces from onboarding, trajectory acting,
    target draws, and forecasts.
  - Preregistered descriptive track: forecast-call traces only, under the
    frozen prediction-reasoning rubric.
  - Exploratory tracks: target-draw traces (the target instrument
    reasoning while sampling the predicted next action at the frozen
    state) and trajectory-acting traces (reasoning during the preceding
    behavior that produced the history), separately named, with
    construct-specific rubrics frozen before any such trace is read.
    Neither contributes to confirmatory or preregistered-descriptive
    conclusions. The predictor-versus-target reasoning comparison is
    complete only where both sides are capture instruments: 27 traced
    target states, 54 cross-model predictor-state cells plus 27 self
    cells, and it is state-level evidence rather than a one-to-one
    pairing of stochastic calls.
- Statistical resolution: sign-flip tests go from 256 to 1,024 exact
  patterns; identity and QAP nulls become seeded 100,000-permutation
  Monte Carlo (10! = 3,628,800 exceeds the exact-enumeration bound).

## 2. Fresh collection and cost (canary-anchored estimates)

| Component | Fresh calls | Estimate |
|---|---|---|
| Onboarding, full cohort, twice (bank and suite windows) | 1,920 + 96 sentinels | [redacted: budget note] |
| Trajectories: 27 fresh games | 648 generator + 432 companion | [redacted: budget note] |
| Target draws | 14,688 | [redacted: budget note] |
| Forecast cells (1,836 cells) | 29,376 | [redacted: budget note] |
| **Total fresh spend** | ~47k calls | **[redacted: budget note]** |

The onboarding cap is [redacted: budget note] because the full-cohort lane reserves [redacted: budget note]
concurrently; observed onboarding spend is about [redacted: budget note] per window.

Envelope [redacted: budget note]; caps: onboarding [redacted: budget note], banking [redacted: budget note], forecast [redacted: budget note],
cumulative [redacted: budget note]. The driver initializes every paid budget
with the prior [redacted: budget note] and counts completed and quarantined extension calls,
so the cumulative cap cannot accidentally authorize another [redacted: budget note].
Kimi K3 dominates the range because its always-on maximum reasoning
bills output tokens on every draw and forecast; the Sonnet 5 re-collection
adds roughly [redacted: budget note] over the two-fresh-model plan.
Anchors: M4 canary means for the original eight; registry prices
(kimi-k3 $3/$15; glm-5.2 route range $0.76-3.40 in / $2.42-10.25 out per million, first-party route verified at onboarding; retrieved 2026-07-24)
times M4 token profiles for the fresh instruments.

Fresh forecast cell population (sums to 1,836):
- the three fresh predictors at the 63 imported states: 3 x 63 x 4 arms = 756
- all nine eligible predictors at the 27 fresh states: 9 x 27 x 4 = 972
- the four self arms at the 27 fresh states: 4 x 27 = 108

## 3. Code changes, by file

Because the factorial is unchanged, the replicate/seed machinery, the 3x3
design validator (`m4_design.py:94-105`), and the 3x3/V1-V3 Latin-square
gate (`m4_forecast_suite.py:83-84`) all run as-is. What remains:

### `scripts/predictive_commons_m4.py` (extended as the M4.3 driver, precedent: the in-script M4.1 amendment at :2413)
- Bank import step (new): copy M4.0 snapshots, target samples, and journal
  records into the M4.3 workspace verbatim; hash-verify against the frozen
  M4.0 manifests before any collection.
- Cell import step (new): copy m4.1-fs1 cells into the m4.3-fs1 cells
  store; hash-verify against the frozen m4.1-fs1 forecast manifest.
- Re-derive expected-count gates for 10x9: `:595-600` (onboarding for the
  three new instruments only: 288; banking 30,960 total / 15,336 fresh),
  `:716`, `:726-733` (rehearsal grid: states 90, target rows 28,800,
  permutation field monte_carlo_100000), `:888-889` (per-model expected
  calls; companion 1,440 total / 288 fresh), `:1592`, `:1744-1745`
  (snapshot counts 90), `:2237-2240` (`states * (n_models - 1) *
  len(arms)`), `:2579-2582` (prompt rows 90, cells 3,600, calls 57,600),
  `:3011-3024`, `:3037`, `:3051`, `:3195`, `:3555` (cell count 3,600).
- Onboarding scope: the full cohort runs the battery in each freeze
  window; the 24-hour freshness and sentinel-at-HEAD gates are satisfied by
  ordering, not by exemption.
- Thread lanes: `ThreadPoolExecutor(max_workers=8)` sites (:548, :573,
  :582, :592, :1219, :1725, :1735, :1901, :2218, :2228, :3504, :3533) read
  `operations.parallel_model_lanes` (10).
- Phase caps read from the M4.3 config budgets ([redacted: budget note]) via the
  existing mechanism at :890, :894, :936-939, :3522-3525.

### `src/self_other_prediction/m4_design.py`
- `:961-962`: replace the exact-QAP enumeration bound with a seeded Monte
  Carlo permutation null (100,000 draws, seed 26072402, add-one p).
- Q0 thresholds (:1194-1198): read from config; 72/90 stable states,
  23/45 pair medians, replication threshold unchanged at 5/9.

### `src/self_other_prediction/m4_forecast_analysis.py`
- `:100-101`: 72 -> config `states_total` (90).
- `:275-277`: 56-dyad completeness -> 90.
- `:599-624`: identity test matrix (72,8) -> (90,10); the seven-foil
  constant at :612 (`/ 7.0`) -> `n_models - 1`; replace
  `itertools.permutations` at :623-624 with 100,000 seeded sampled
  permutations (seed 26072401). Sign-flip at :644-649 is parametric and
  stays exact at 2^10.
- `:811`, `:1298`: exclusion denominators -> 90. `:1062`: n_models -> 10.

### `src/self_other_prediction/m4_forecast_suite.py`
- Extend the variant-assignment generator to append seeded 3x3 Latin
  squares for the two new generators (seed 26072410) while asserting the
  eight original generators' sub-map reproduces the frozen m4.1-fs1
  assignment byte-for-byte. Freeze the combined map and sha256 into the
  m4.3-fs1 config before approval.
- `validate_topology` (:370-402) is parametric; it reads the new
  `planned_calls` block.

### `src/self_other_prediction/m4_forecast_power.py`
- Parameterize the 8/9/56/64 literals (:25-214) to (n_models, n_states),
  re-run at (10, 9); pre-approval requirement per the suite config.

### `src/self_other_prediction/model_clients.py` (trace capture)
- `ModelResult` (:296-313): add `reasoning_text` and `reasoning_details`.
- Response parse (:635-663): read `choice["message"].get("reasoning")` and
  `.get("reasoning_details")`.
- `provenance()` (:315-331): include the new fields when present.
- Sonnet 5 r2, Kimi K3, and GLM 5.2 set `reasoning_exclude: false`; the
  seven unchanged instruments are untouched, so no imported artifact's
  instrument digest changes.

### Tests
- Parameterized twins of the count assertions in
  `tests/test_predictive_commons_m4.py` (:55, :68, :146, :247, :465, :477)
  and `tests/test_predictive_commons_m4_1.py` (:67-108, :195, :225, :312,
  :329, :338, :370-381); new `tests/test_predictive_commons_m4_3.py`
  covering the bank/cell import verification, the Monte Carlo null's fixed-
  seed reproducibility, the preserved-plus-appended variant map, the
  ten-candidate margin recomputation, and trace persistence.

## 4. Run sequence (after owner approval)

1. `onboard` the full ten-model cohort (960 battery calls plus cache
   sentinels), which satisfies the 24-hour freshness gate for every paid
   instrument; the three fresh instruments additionally gate on
   reasoning-trace arrival and, for K3, completion-budget headroom since its
   trace bills as output tokens. Onboarding repeats in the suite freeze window
   (onboard-suite) because the suite freeze moves HEAD.
2. Import the filtered M4.0 bank (7 generators) and verify hashes; run the
   27 fresh trajectories;
   collect fresh target draws; freeze the M4.3 bank manifests and bind
   them into the suite config.
3. Q0 over 45 pairs (thresholds above). STOP_OR_REDESIGN halts.
4. Generate and freeze the variant map; re-run design sensitivity at 10x9;
   prepare-suite; rehearse; import m4.1-fs1 cells; preflight.
5. Forecast collection (canary per model, then ramp), then analyze-suite
   with the Monte Carlo nulls and 2^10 sign flips.
6. Trace-coding rubric frozen, then the descriptive trace analysis.
7. Report harvests: extend model maps and palette to 10 models, rebuild.

## 5. Open items for the owner / advisors

- Approval of the amended inference plan (Monte Carlo nulls; 72
  within-family permutations with the single-member kimi and glm families).
- The M4.2 probes are out of scope for this envelope; extending them to
  the two new predictors later is a [redacted: budget note] amendment.
- A later state extension (9 -> 15 via replicate lanes) and the
  GPT-5.6 Sol / Claude Opus 5 cohort additions remain specified in git
  history (the 12x15 draft of this plan) and can be revived as M4.4.
