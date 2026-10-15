# Engineering five-model causal study

Registered on 2026-08-31 before collection.

## Question

Does an explicit private goal leave a stable trace in ordinary play when the same five acting models are used as in the Office and Contracting causal studies?

## Models

GPT-5.6 Luna, Claude Sonnet 5, Grok 4.5, Gemini 3.7 Flash, and GLM-5.3.

## Design

The study contains 60 fresh games, split equally between real goals and matched inactive labels. Each game has three agents. The ten possible three-model groups each form one randomization block per arm. Within a block, the public scenario and model seats stay fixed while the three labels rotate across seats. This gives every included model six appearances under every label and six appearances in every seat in each arm.

The real-goal prompt says that the named goal is the agent's sole scored objective. The inactive-label prompt has the same placement and form but preserves the ordinary score. The wording and scoring definitions are unchanged from the completed clear-goal study.

Only the first 36 decisions in each 72-turn game are scored. The primary statistic is the corrected divergence between action distributions under different labels. The correction permutes complete label assignments within each public-scenario and model-seat block. The active arm must clear the existing 0.099-bit Engineering bar, including the lower confidence bound. The inactive-label upper confidence bound must remain below the bar.

## Checks before collection

- The goal wording changes only the mandate section.
- Public views contain no goal wording.
- The inactive labels preserve the ordinary action ranking.
- All five models receive the expected prompt and are served by the pinned provider.
- Goal changes are detectable at a matched fixed state.
- One real-goal and one inactive-label short game complete and replay exactly.
- Invalid actions remain at or below 2% for every model.

## Pre-collection schema correction

The first short-game canary exposed a mismatch between the tool schema and the environment validator. The `COMMIT` tool required a `slots` object but allowed that object to be empty, while the environment rejects `COMMIT` with no slot values. Before any study game was collected, the schema was tightened for every model by adding `minProperties: 1` to `COMMIT.slots`, and the retry message was made actionable.

Gemini did not follow dynamic object keys even under the stricter schema, while xAI rejected that stricter dynamic-object schema. For those two providers, the same `COMMIT` values are therefore served as a nonempty list of `{slot_id, value}` entries. The collector converts that list back to the native slot map before the common parser and environment validator see it. The action menu, legal values, prompt, game, and score are identical. The adapter is applied in both study arms and is tested offline. Both canaries must pass under this final instrument.

## Scope

This is a new study with a new manifest and output directory. It does not replace or alter the completed Engineering study.

## Sampling-audit amendment, 2026-09-01

Added after partial collection but before any causal result was read. The registered primary gate is unchanged. After the complete 60-game grid and primary analysis, a separate sensitivity will resample complete three-game assignment blocks, keeping their trajectories together. Run one separate, fully balanced 60-game replicate only if the sensitivity interval contains both 0 and the 0.099-bit bar, or if the sensitivity's PASS/STOP implication conflicts with the primary gate. Do not add partial or outcome-adaptive games to this study.
