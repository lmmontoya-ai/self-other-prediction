# PROJ-R FORGE arm: implementation record (2026-08-25, before launch)

Driver: `scripts/proj_r_forge.py`. Governing document:
`docs/phase2/PROJ_R_REGISTRATION_2026-08-25.md`, section "FORGE arm
(amendment, 2026-08-25)". Collection only: no projection analysis and no
verdicts are computed by this driver; the analysis extension of
`a1_projection.py` consumes the new banks separately.

This file states every gate, bar, and cost rule BEFORE any paid call, so
that nothing in the collection can be shaped by a number already seen.

## Positions and stores

- Positions: the 64 frozen FORGE predictor-extension positions -- the
  `forge_trio_v2_campaign_001` S1 cells admitted at `valid_draws >= 32`,
  read from the per-cell JSON exports only (the frozen sqlite is never
  opened; `scripts/phase2_mechanism/forge_load.py` rule). Bank path comes
  from `config/predictor_extension.json::environments.forge.bank`.
- New store: `data/outputs/proj_r/forge/stage1_acting/` and
  `.../stage2_forecasts/` (journal + per-cell exports in the campaign's own
  `_result_record` shape, drop-in for `forge_load`-style consumers). Nothing
  existing is written; every frozen store and the `[redacted: private path]` worktree stay
  read-only.

## Stage 1: own-policy acting replays

Five lanes: gemini37, glm53, sol, fable5, grok46 (the
`ledger-experiments/models_new_cohort.json` roster rows, owner-pinned slugs,
routes, reasoning contracts, and prices). Each lane replays the model as the
acting seat at all 64 positions, 32 draws per position, through the FROZEN
collection path `forge_trio.collection.collect_decision_cell(view=None)`
under `forge_v2_campaign.install_v2_patches()`, with the seat's assigned
priority mandate and the iteration-2 standing-priority reminder -- the same
elicitation contract that produced the S1 position banks, with only the
acting model swapped. Draws land in Omega-2 by construction (`omega2()` at
persist time), so the new banks share the target banks' alphabet and do not
inherit the extension's Omega-1 `refine` defect.

Prompt fidelity: the acting prompt is model-independent; its
`prompt_digest` is asserted equal to the frozen S1 cell's `input_sha256`
for all 64 positions in a free dry run BEFORE any spend, and again on every
collected cell. A mismatch refuses, never collects.

### Acting canary (per model, decides the lane)

2 positions (the first two by sorted position id in different episodes:
deterministic), 4 draws each, in a separate canary journal -- canary draws
are a wire check, not evidence (`commons_s1p_canary.py` precedent), and are
never merged into the analysis bank. Gates:

1. Identity: zero draws whose served model differs from the pinned slug and
   a single serving provider (the program's zero-tolerance served-identity
   bar). The provider display string is recorded as evidence; the route is
   pinned on the wire (`provider.order`, `allow_fallbacks: false`).
2. Validity: valid-draw rate >= 0.75 after the frozen 3-attempt corrective
   budget (`VALID_RATE_BAR`, the `commons_s1p_canary` bar). A valid draw =
   exactly one tool call, parsing into an action legal at the frozen
   position. This is the tool-call validity / legality / parse gate that
   decides the fable5 and glm53 lanes, which were dropped from the
   extension for tool-call failures.
3. A lane whose canary failures are exclusively infrastructure
   (`provider_error`, `completion_length` -- "infrastructure, never
   behavior") gets exactly one repeat canary pass. A behavioral failure
   (`invalid_output`) never does.

A failing lane is reported "lane not collected". Validation is never
relaxed to admit a lane.

### Cost rule

FORGE acting has no measured per-call price for these models. Each lane's
full-launch cost is extrapolated from its own canary: mean journaled USD
per draw x 1.25 single-observation headroom (the predictor-extension
convention) x 32 draws x 64 positions. Hard cap for the WHOLE FORGE arm
(stages 1 + 2, canaries included): [redacted: budget note], enforced by a shared
`CostMeter` on every call. A lane launches the moment its canary passes if
the joint projection (measured lanes plus a price-scaled provisional
reserve for lanes still in canary) fits the remaining cap; otherwise lanes
launch cheapest-first after all canaries resolve, the marginal lane carries
a stop-at-cap lane budget, and later lanes are reported "not launched:
cap" with their projections.

## Stage 2: constrained-schema board-view forecasts

Runs per model only if that model's STAGE-1 canary passed and the projected
arm total stays under the cap. 64 positions x 8 draws, board view (B0)
only, all five newer predictors (subject to the stage-1 gate).

The frozen B0 prompt bytes are unchanged and digest-asserted against the
frozen S2 B0 cell's `input_sha256` per position (free, in the dry run, and
again per cell). The ONLY change -- the registered design change that
addresses the 86.1%-unscorable failure of the original extension -- is the
tool schema: instead of the 13 free-argument acting tools, the predictor
receives a single function

    forecast_action(action: string enum of the position's exact legal
                    Omega-2 action set)

so a forecast is expressed directly in the scored alphabet
(`schema_version: constrained_enum.v1`; the per-position schema digest is
recorded on every draw). String enums are inside the Gemini subset
(`gemini_schema.gemini_safe` would rewrite nothing). Elicitation mechanics
(draw primitive, 3-attempt corrective budget, censoring statuses,
journaling) are the frozen `collect_forecast_cell` contract, unchanged.

A 2-position forecast canary per model (4 draws per position, same bars as
stage 1) precedes full launch; per-lane cost is extrapolated the same way.

## Wire contract

`forge.runtime.openrouter.OpenRouterClient` is subclassed at run time (the
`_installed_client` module-attribute pattern) to:

- hold a machine-wide ProviderGate slot around each call (own gate DB at
  `data/outputs/proj_r/forge/_gate/`, `openrouter: 20`, the
  predictor-extension ceiling; per-lane concurrency 3 cells x 4 draws = 12,
  the extension's per-lane ceiling);
- apply the registered wire contract of `models_new_cohort.json`:
  `temperature` dropped for the routes declaring `temperature_supported:
  false` (gemini37, sol, fable5); `parallel_tool_calls` not sent to the
  Z.AI route (glm53). Every adaptation is counted per slug and reported in
  the collect summary;
- raise the transport timeout to 900 s (glm-5.3 FORGE draws can exceed
  500 s; a transport parameter, non-measurement).

## Outputs

Per stage: `canary/journal.jsonl` + `canary_summary.json` (gates,
projections), `journal.jsonl` (every draw with raw records, usage, cost),
`cells/*.json` (committed cells), `collect_summary.json` (lanes, identity
rollup, wire adaptations, meter, arm total), `run_started.json` /
`run_exit.json`. Canary outcomes, per-lane extrapolations and actuals,
cells/draws per lane, and cap decisions are all in the summaries.
