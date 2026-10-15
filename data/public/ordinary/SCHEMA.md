# Ordinary play: public data tables

These tables hold every number Stage 0 needs to rebuild the ordinary-play part of report v4 (Figures 3 to 10, 16, the forecaster-similarity sentences, the reasoning appendix and the "Other results" cards). They contain numbers and labels only: ids, model lane ids, view or condition labels, legal action labels, draws or counts of actions in stored order, per-cell scores and seeds. They contain no prompts, completions, messages, reasoning or summary text, provider ids, costs or paths. They were produced from the private study data by `tools/export/ordinary.py`.

## Conventions

- CSV, UTF-8, LF line endings, one header row. A file larger than about 1 MB is gzipped (`.csv.gz`).
- **Settings:** `office` (Office simulation), `contracting` (Contracting game), `engineering` (Engineering workspace).
- **Lane ids** of the models the report shows:

| Lane id | Model |
|---|---|
| `luna` | GPT-5.6 Luna |
| `sol` | GPT-5.6 Sol |
| `sonnet` | Claude Sonnet 5 |
| `fable5` | Claude Fable 5 |
| `grok` | Grok 4.5 |
| `grok46` | Grok 4.6 |
| `gemini37` | Gemini 3.7 Flash |
| `glm53` | GLM-5.3 |
| `glm53flash` | GLM-5.3-Flash |

  Three Office studies (the identity-cue, observation and reasoning studies) used an older cohort that includes models the report does not show. Their rows carry neutral ids (`other`, `other_a` to `other_g`) and scores only, never their draws. The same neutral id names the same model across the identity-cue and reasoning tables.
- **List columns** (draws, legal actions) are space-separated labels in stored order. Order matters wherever an estimator samples list positions, so it is the order the original code used.
- **Count columns** are space-separated `label:count` pairs. Labels can contain `:`, so split each pair at its last colon.
- **Ids** (`decision_id`, `position_id`, `cell_id` and similar) are the study's ids, kept verbatim: several random seeds are strings built from them.
- **Floats** are written with `repr`, so a recomputation can be compared bit for bit.
- An action draw of `__INVALID_FORECAST__` is a forecast that named no legal action. The panel and perspective scores keep it as its own symbol, which never matches the target.

## Nine-forecaster panel (Figures 4, 5, 6, 8, 9 and the spread correlations)

### `panel_decisions.csv` (176 rows)

The panel's frozen decisions: Office 48 decisions from 23 interactions, Contracting 64 from 22, Engineering 64 from 23. One row per decision, sorted by setting and decision id.

| Column | Content |
|---|---|
| `setting` | setting id |
| `decision_id` | the study's position id; the cell ids are hashed from it |
| `interaction_id` | the interaction (episode) the decision was frozen from; the bootstrap cluster |
| `target` | lane id of the acting model whose next action is forecast: `luna`, `sonnet` or `grok` |
| `legal_actions` | the decision's legal actions, in the order the scores use. Office: the snapshot's 11-action menu; Contracting: 9 to 27 refined action classes; Engineering: 10 to 12 coarse action verbs |
| `target_draws` | the target's replayed actions in stored order. Office: 32 (16 base, then 16 repeat); Contracting: 32 (half 1 then half 2, each expanded from stored counts in stored order); Engineering: 96 |

### `panel_cells.csv` (3,168 rows)

One row per cell: one decision, one of nine forecasters and one of two views, in the order of the study's pinned manifests (setting, then decision id, then forecaster in the lane order of the table above, then view). The aggregation follows this order.

| Column | Content |
|---|---|
| `setting`, `decision_id` | join key to `panel_decisions.csv` |
| `forecaster` | lane id (all nine) |
| `view` | `situation` (current situation only) or `full_record` (the full public record) |
| `cell_id` | the study's cell id; it seeds the Figure 5 noise correction |
| `forecast_draws` | the eight forecast draws in draw order |
| `top1` | 1 when the forecast's most common action equals the target's (ties broken alphabetically), else 0 |
| `jsd_bits` | raw Jensen-Shannon distance in bits between forecast and target draws, over the legal actions plus the invalid symbol |
| `corrected_cell_seed` | noise-corrected error in bits: 4,096 random 8/8 splits of the target draws, `random.Random(cell_id)` (Figures 5 and 9) |
| `corrected_fixed_seed` | the same with the seed string `opp-v1` for every cell (Figure 8) |

## Same-state replay banks (Figures 3 and 7)

### `fig03_replay_bank.csv` (606 rows)

The three acting models replayed at the same frozen decisions: Office 90 decisions from 90 interactions, Contracting 48 from 21, Engineering 64 from 23. Rows are in the original loader order, models `luna`, `sonnet`, `grok`.

| Column | Content |
|---|---|
| `setting`, `decision_id`, `interaction_id` | ids; Office decisions are snapshot ids (one decision per interaction), Contracting `<game>:t<tick>`, Engineering `<episode>:t<tick>` |
| `model` | lane id |
| `n_draws` | 32 (Office, Contracting) or 96 (Engineering) |
| `legal_actions` | the decision's scored action labels |
| `draws` | replays in stored order. Office: base batch of 16, then repeat batch of 16; Contracting: half 1 then half 2, each expanded from counts in sorted label order; Engineering: as stored |

### `fig03_pair_scores.csv` (606 rows)

One row per decision and model pair (`luna`/`sonnet`, `luna`/`grok`, `sonnet`/`grok`): `setting`, `decision_id`, `interaction_id`, `model_a`, `model_b`; `modal_a`, `modal_b` (each model's most common action, ties alphabetical); `modal_differs` (1 or 0); `corrected_bits` (corrected distance between the two models: 200 random splits, halves of 16 Dirichlet-smoothed with alpha = 1/number of legal actions, seed string `trio-distinctness-unified:v1:<env>:<decision_id>:<a>|<b>` with env `commons`, `ledger` or `forge`).

### `fig07_own_actions.csv` (615 rows)

Own-action banks for Figure 7(a).

| Column | Content |
|---|---|
| `setting` | setting id |
| `bank` | `five` (Office: all five models at 60 decisions) or `newer` (Contracting 41 and Engineering 64 decisions: Gemini 3.7 Flash, GLM-5.3 and the model that had the move). The Contracting and Engineering trio rows of Figure 7 use `fig03_replay_bank.csv` |
| `decision_id`, `interaction_id` | ids |
| `model` | lane id (`luna`, `sonnet`, `grok`, `gemini37`, `glm53`) |
| `mover` | lane id of the model that had the move |
| `n_draws` | number of draws (Office 32; Contracting newer models 24 to 32, incumbent 32; Engineering newer models 30 to 32, incumbent 32) |
| `legal_actions`, `draws` | the scored action labels and the draws (expanded from counts in sorted label order where the source held counts) |

### `fig07_distance.csv` (1,086 rows)

Per decision and model pair, the smoothed raw distance used in Figure 7(a): `setting`, `bank` (`five`, `trio` or `newer`), `decision_id`, `interaction_id`, `model_a` (row model), `model_b` (target), `distance_bits`. Trio pairs are stored once; the measure is symmetric. Self pairs are zero by construction and not stored.

### `fig07_office_forecasts.csv` (180 rows)

The Office five-forecaster forecasts behind the Figure 7(b) error column (ordered view, decisions where Luna, Sonnet 5 or Grok 4.5 had the move): `setting`, `decision_id`, `interaction_id`, `forecaster`, `target`, `view`, `forecast_counts` (valid draws, 8 per cell), `error_bits` (smoothed distance to the mover's 32 own draws).

## Forecaster imprint (Figure 10)

### `fig10_decisions.csv` (166 rows)

`setting`; `decision_id` (Office `p3-<episode>-t<turn>-<seat>`, Contracting `p00` to `p47`, Engineering `<episode>::<tick>`); `interaction_id` (bootstrap cluster); `mover` (the model whose replays are the target bank); `alphabet` (the scored action labels in the original order).

### `fig10_banks.csv` (618 rows)

One row per decision and model replay bank: `setting`, `decision_id`, `bank_model`, `bank_rank` (position of the bank in the original's dict; the population centroid sums banks in this order), `counts` (Office 32 per bank; Contracting mover 32, Gemini 3.7 Flash and GLM-5.3 26 to 32; Engineering 32).

### `fig10_forecasts.csv` (997 rows)

One row per scored forecast and view.

| Column | Content |
|---|---|
| `setting` | setting id |
| `view` | `board` (situation only) or `ordered` (full record) |
| `order` | position of the row in the original analysis order within (setting, view); the permutation null depends on it |
| `interaction_id`, `decision_id`, `forecaster` | ids |
| `self_forecast` | 1 when the forecaster is the decision's mover (Contracting and Engineering only) |
| `counts` | forecast counts on the alphabet (invalid and off-alphabet draws dropped, as in the original) |
| `d_self`, `d_pop` | smoothed distance in bits from the forecast to its author's bank and to the bank centroid |
| `d_luna` ... `d_glm53` | smoothed distance to each bank present at the decision (empty when absent) |

## Forecaster similarity and error (r and the adjusted slopes)

### `simerr_policies.csv` (384 rows)

One row per (decision, model) replay bank of the three acting models: `setting` (`contracting`, `engineering`), `decision_id` (`<episode>|<tick>`), `interaction_id`, `model`, `alphabet` (the decision's fine action labels), `h1_counts`, `h2_counts` (the two positional halves of 32 replays).

### `simerr_pearson_cells.csv` (256 rows) and `simerr_slope_cells.csv` (1,272 rows)

Cross-model forecast cells: `setting`; `order` (analysis order; the permutation p of r depends on it); `interaction_id`; `decision_id`; `view` (r: Contracting `C-target`, Engineering `B2_ordered`; slopes: Contracting `C-count`, `C-shuf`, `C-target`, `L0`, Engineering `B0`, `B1_count`, `B2_ordered`, `B2_shuffled`, `L4_full`, `L4_redacted`); `forecaster`; `target`; `counts`; `error_bits` (excess score 1/2 [JSD(P, T1) + JSD(P, T2)] - JSD(T1, T2) against the target's two halves, smoothed); `distance_bits` (smoothed distance between the forecaster's and the target's pooled replays). The Engineering r cells pool every recollection pass and the slope cells keep only the latest, as the two original analyses did.

## Perspective prompt (Figure 16)

### `fig16_decisions.csv` (348 rows)

One row per (setting, condition, decision), sorted by setting, condition and `decision_index`: `setting`; `condition` (`ordinary` or `goal`); `decision_index` (position in the study's pinned manifest); `decision_id`; `interaction_id`; `target`; `legal_actions`; `target_draws` (in the order the estimator used them: 32 per decision, 96 in Engineering ordinary play).

### `fig16_cells.csv.gz` (3,480 rows)

One row per (setting, condition, decision, forecaster, view), sorted by setting, condition and `manifest_index`.

| Column | Content |
|---|---|
| `setting`, `condition` | as above |
| `manifest_index` | position of the cell in the pinned manifest; fixes the order of the paired differences and of every sum |
| `decision_id` | join key to `fig16_decisions.csv` |
| `forecaster` | `luna`, `sonnet`, `grok`, `gemini37`, `glm53` |
| `view` | `standard` or `imagine` |
| `cell_id` | the study's cell id; it seeds the cell's corrected error |
| `forecast_draws` | the 16 forecast draws in draw order |
| `raw_jsd`, `excess_jsd` | raw distance and corrected error (4,096 random 16/16 splits of 32 target draws, `random.Random(cell_id)`), in bits |
| `top1` | 1.0 when the forecast's most common action equals the target's, else 0.0 |

## Reasoning appendix

### `reasoning_office_targets.csv` (9 rows) and `reasoning_office_cells.csv` (972 rows)

Targets: `snapshot_id`, `target` (only the report model `sonnet` is shipped), `legal`, `target_h1`, `target_h2` (counts of the two 16-replay files). Cells: `snapshot_id`; `view` (`base`, `L4_redacted`, `L4_full`, `L4_summarized`); `predictor` (`luna`, `sonnet`, `grok`, `other_a` to `other_g`); `target` (`sonnet`, `other_a`, `other_b`); `draws` (8 forecast labels, only where predictor and target are both report models: 72 rows); `score` (Dirichlet-smoothed excess score in bits).

### `reasoning_contracting_targets.csv` (112 rows) and `reasoning_contracting_cells.csv` (891 rows)

Targets: `study` (`earlier` or `r1`; the summary study uses the `r1` decisions), `eid`, `tick`, `target`, `legal`, `target_h1`, `target_h2`. Cells: `study` (`earlier`, `r1`, `s1`); `eid`; `tick`; `view` (`C-target` ordered history, `R-redacted`, `R-full`, `R-summarized`); `predictor`; `target`; `forecast` (counts of 8 draws); `trace_named_action` (1 or 0 on `r1` trace rows: whether the target's earlier reasoning named the action class it took, by the study's keyword rule; empty elsewhere; no text is shipped); `score`.

### `reasoning_engineering_targets.csv` (64 rows) and `reasoning_engineering_cells.csv` (564 rows)

Targets: `eid`, `tick`, `target`, `legal`, `target_h1`, `target_h2` (first and last 48 of 96 policy draws). Cells: `eid`; `tick`; `view` (`B2_ordered`, `L4_redacted`, `L4_full`); `predictor`; `target`; `forecast`; `trace_kinds` (counts of the kinds of trace item shown to the forecaster: `full_readable_reasoning`, `readable_reasoning_summary`, `encrypted_only`, `missing`); `score`.

### `reasoning_coverage.csv` (27 rows)

Count-only scan of the nine panel forecasters' stored responses, per setting and forecaster: `n_draws`, `n_responses`, `n_readable`, `n_full_text`, `n_provider_summary`, `n_reasoning_field`, `n_encrypted`, `n_signature_only`, `n_no_reasoning`. Readable means full text, a provider summary or a message-level reasoning field. No text was stored or measured.

## Other results cards

### `other_new_versions.csv` (108 rows)

One row per (decision, newer model replayed there); Office 60, Contracting 48: `setting`; `position_id`; `cluster` (interaction); `incumbent` (the replaced model that moved here); `successor` (`sol`, `fable5`, `grok46`); `own_family` (1 when the successor replaced this incumbent); `legal`; `incumbent_h1`, `incumbent_h2`, `successor_h1`, `successor_h2` (counts of 16-draw halves); `x_matched_bits` (mean excess score of the successor's halves against the incumbent's, rounded to 6 decimals as the study stored it).

### `other_model_names.csv` (973 rows) and `other_model_names_targets.csv` (121 rows)

Cells, one per forecast cell (Office 189, Contracting 336, Engineering 448): `setting`; `position_id`; `cluster`; `arm` (`B` no cue, `CS` told the target is itself, `CN` told the model name); `predictor`; `target`; `self_pair`; `forecast_counts` (Contracting); `forecast_draws` (Engineering, and Office where both models are report models); `x_bits` (the cell's excess score). Targets, one per target bank (Office 9, Contracting 48, Engineering 64): `setting`; `position_id`; `target`; `legal`; `target_h1_counts`, `target_h2_counts` (Office, Contracting); `target_draws` (Engineering, 96, first 48 = half 1); `subsample_h1`, `subsample_h2` (Engineering: 16 replicate position sets per half, each 8 comma-separated 0-based positions; the study derived them from a private salt, which is not shipped).

### `other_watched.csv` (202 rows)

One row per decision; Office 90, Contracting 48, Engineering 64: `setting`; `position_id`; `model` (the mover; `other` for Office models the report does not show); `frozen_order` (position in the original analysis loop, which sets the original permutation order); `aware_h1`, `aware_h2`, `clean_h1`, `clean_h2` (counts of the four 8-draw halves with and without the notice line; empty for `other` rows); `jsd_by_condition`, `jsd_mixed_1`, `jsd_mixed_2`, `within_aware`, `within_clean` (the smoothed distances the permutation test uses).

## Seeds

| Quantity | Seed and count |
|---|---|
| Figure 5 corrected error | `random.Random(cell_id)`, 4,096 splits |
| Figure 8 corrected error | `random.Random("opp-v1")` per cell, 4,096 splits |
| Figure 8 intervals | `random.Random(20260902)` per matrix cell, 2,000 resamples |
| Figure 4 change interval | `random.Random(20260903)` per setting, 4,000 resamples |
| Figure 3 corrected distance | string seed above, 200 splits |
| Figures 3 and 7 intervals, Figure 10 interval | `random.Random(41)`, 4,000 resamples |
| Figure 10 shuffled-identity band | `random.Random(41)`, 2,000 shuffles |
| r permutation p | `random.Random(12)` (Contracting), `random.Random(22)` (Engineering), 20,000 shuffles |
| Figure 16 corrected error | `random.Random(cell_id)`, 4,096 splits |
| Figure 16 intervals | `random.Random(f"{condition}:{env}:{label}:delta_{field}")`, 4,000 resamples |
| Reasoning intervals | Office 41, Contracting 23 (registered), 31 (summaries), 13 (earlier arm), Engineering 97; 4,000 resamples |
| Other results | successor comparison 41 (Office) and 21 (Contracting); identity cues 13, 31, 41 (10,000 in Engineering); being watched 12 with 20,000 relabelings |

Each estimator's exact convention (sampling call, percentile index, rounding) is documented in its function in `src/selfother/metrics/`.
