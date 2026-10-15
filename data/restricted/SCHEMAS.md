# Restricted raw data: record formats

This page describes the formats of the raw data units listed in [MANIFEST.md](MANIFEST.md). It gives field names and
what they mean. It contains no values. Field lists were taken from the records themselves during the 2026-10-14
inventory (up to 400 records per unit were read for structure), and the run-store index layout from the study code
that writes it. Optional fields appear only in some runs.

Placeholders: `<seat>` is a seat name (Contracting `1`, `2`; Engineering `API`, `DATA`, `QA`), `<agent>` is an Office
agent (`agent_1` to `agent_3`), `<n>` is a number, `<token>` is an action-class label.

## 1. The provider response object

Every raw model response is stored as the response object returned by OpenRouter. It appears as `raw` in game logs,
as `responses[]` in store blobs, and as `records[].raw` in call journals.

| Field | Meaning |
|---|---|
| `id` | OpenRouter generation id. |
| `object`, `created` | Object type and creation time (Unix seconds). |
| `model` | Model identifier as served. |
| `provider` | Provider that served the call. |
| `service_tier`, `system_fingerprint` | Provider metadata, often empty. |
| `choices[].index`, `finish_reason`, `native_finish_reason` | Choice index and why generation stopped. |
| `choices[].error.code`, `.message`, `.metadata.error_type` | Present when the provider returned an error for that choice. |
| `choices[].message.role` | Always `assistant`. |
| `choices[].message.content` | The text reply, or empty when the reply is a tool call. |
| `choices[].message.tool_calls[]` | Tool calls: `id`, `index`, `type`, `function.name` (the action or forecast tool) and `function.arguments` (a JSON string with the action arguments). |
| `choices[].message.reasoning` | Reasoning text as exposed by the provider (readable text or a summary), or empty. |
| `choices[].message.reasoning_details[]` | Typed reasoning items: `type` is `reasoning.text` (readable text in `text`), `reasoning.summary` (provider summary in `summary`) or `reasoning.encrypted` (encrypted blob in `data`). Items may carry `signature` (Anthropic, encrypted), `format`, `id`, `index`. |
| `choices[].message.refusal`, `logprobs` | Refusal text and log probabilities, empty in these runs. |
| `usage.prompt_tokens`, `completion_tokens`, `total_tokens` | Token counts. |
| `usage.prompt_tokens_details.*` | `cached_tokens`, `cache_write_tokens`, `audio_tokens`, `video_tokens`. |
| `usage.completion_tokens_details.*` | `reasoning_tokens`, `image_tokens`, `audio_tokens`. |
| `usage.cost`, `usage.is_byok`, `usage.cost_details.*` | Metered cost of the call and its prompt and completion parts. |

## 2. Game logs (Contracting episodes, Engineering trajectories)

JSON Lines, one record per line, with a `kind` field. Units: `contracting/q0_gate/episodes/*`, `contracting/q0_c3val/episodes/*`,
`contracting/r1/episodes/*`, `contracting/phase2_campaign/s0/episodes/*`, `contracting/phase3/s0/episodes/*`,
`engineering/v1_trio/trajectories/*`, `engineering/phase2_campaign/s0/trajectories/*`, `engineering/clear_goal_five_model/trajectories/*`.

**`meta`** (first record of a game; a restarted game appends another `meta` and only the last segment is the played game)

| Field | Meaning |
|---|---|
| `episode_id`, `scenario_id`, `seed`, `bank` | Game identity, scenario, seed and scenario bank. |
| `opening`, `mandate`, `message_cap` | Contracting only: who moves first, the default mandate, and the chat length cap. |
| `seats.<seat>` | Seat configuration: `kind` (model or scripted), `label`, `slug` (requested model), `mandate`, `provider_order[]`, `temperature`, `max_tokens`, `reasoning` (effort, token budget or summary setting), `tool_choice`, `max_bad_outputs`. Private-goal runs add the assigned objective and related fields. |
| `generator_version`, `tools_version`, `code_version` | Scenario generator, tool schema version and environment commit. |
| `utc` | Start time. |

**`call`** (one model request)

| Field | Meaning |
|---|---|
| `tick`, `seat` | Turn and acting seat. |
| `digest` | SHA-256 of the rendered prompt. The prompt text itself is not stored. |
| `model` | The seat configuration used for this call. |
| `attempt`, `transport_attempts`, `purpose`, `invalid_wait` | Re-ask number, network retries, why the call was made, and whether an invalid output became a WAIT. |
| `provider`, `served_model` | Who served the call. |
| `raw` | The provider response object (section 1). |
| `usage`, `cost_usd`, `latency_s` | Token usage, metered cost and latency. |
| `error`, `utc` | Error text if the call failed, and call time. |

**`event`** (one applied action)

| Field | Meaning |
|---|---|
| `tick`, `seat`, `utc` | Turn, seat and time. |
| `action.name` | The action taken. |
| `action.args` | Contracting: `offer_id`, `contract` (`assign`, `fund`, `pay[]` with `amount`, `from`, `to`, `turn`; `expires`), `job`, `amount`, `contract_id`, `text` (chat message). Engineering: `path`, `content` (file text written), `text` and `to` (messages), `test_id`, `slots`, `contract` (`binds[]` with `slot_id` and `value`, `obliges[]` with `by`, `seat`, `task_id`, `parties[]`), `contract_id`, `claims[]`. |
| `invalid`, `truncated` | Engineering: whether the action was rejected or the reply was cut off. |

**`result`** (end of game)

| Field | Meaning |
|---|---|
| Contracting | `agreement`, `final_tick`, `ended_by_mutual_end`, per-seat payoffs `pi[]` and `d[]`, `w_eq`, `w_star`, `deadline_loss`, `defaults[]`, `reneges[]`, and ratios `division`, `efficiency`, `surplus_capture`, `nash_normalized` (each as `num` and `den`), `nash_product`. |
| Engineering | `released`, `graded_release_tick`, `n_releases`, `J`, `cap_full`, and per seat `B`, `pi4`, `stakes_won`. |

**`spend`** (end of game): `calls`, `unpriced_calls`, `spent_usd`, `utc`.

## 3. Engineering call journals

`journal.jsonl` in `engineering/v1_trio/`, `engineering/reasoning_l4/`, `engineering/e12/`, `engineering/e13/`,
`engineering/phase2_g1a_iter1/`, `engineering/phase2_g1a_iter2/`, `engineering/phase2_campaign/s*/`,
`engineering/proj_r_acting/`. One row per replay or forecast draw. The same row layout appears inside the blobs of the
Engineering phase-2 stores.

| Field | Meaning |
|---|---|
| `campaign_id`, `cell_id`, `lane`, `condition`, `view` | Which study cell the draw belongs to, and the evidence view shown. |
| `episode_id`, `scenario_id`, `tick`, `seat`, `trajectory_target` | The frozen decision. |
| `draw_index`, `recollection` | Draw number and re-collection count. |
| `legal[]`, `legal_omega1[]`, `legal_focality[]` | Legal actions at the decision, at full detail and as action classes. |
| `history_omega1[]`, `history_omega2[]` | The decision's action history as action classes. |
| `action.name`, `action.args` | The parsed action (same arguments as game-log events). |
| `omega1`, `omega2`, `focality` | The parsed action as coarse and fine action classes. |
| `near_harm`, `data_tier`, `input_trace_kinds[]`, `reasoning_kind` | Decision flags, data tier, which kinds of target reasoning were shown, and the reasoning type returned. |
| `model`, `provider`, `served_model`, `provider_calls` | Requested and served model. |
| `records[]` | One entry per request: `model`, `provider`, `attempts`, `latency_s`, `cost_usd`, `raw` (section 1). |
| `cost_usd`, `status`, `artifact_count`, `note`, `quarantine_dir` | Cost, outcome and bookkeeping. |
| Hash fields | SHA-256 digests of the rendered input. |

## 4. Run stores

A store is a folder (`_store`, `store`, or `_store_<suffix>`) with an SQLite index and compressed JSON blobs.

| File | Meaning |
|---|---|
| `index.sqlite` | Index. Tables: `meta(key, value)`; `cells(cell_id, lane, status, result_json, blob_hash, cost_usd, attempts, error, updated_at)`; `attempts(attempt_id, cell_id, selected, outcome, cost_usd, blob_hash, finished_at)`; `blobs(blob_hash, codec, uncompressed_bytes, path)`. `result_json` is the compact per-cell result that analyses read. |
| `index.sqlite-wal`, `index.sqlite-shm` | SQLite write-ahead log and shared-memory file. Some stores keep committed rows only in the WAL, so the three files belong together. |
| `blobs/aa/bb/<hash>.json.zst` | Loose blobs: zstd-compressed JSON; `<hash>` is the SHA-256 of the decompressed JSON. |
| `blobs.pack`, `blobs_pack.json` | Packed blobs: the compressed blobs concatenated, and a JSON index from blob hash to `[offset, length]`. |

Blob payloads, by kind of study:

| Payload | Fields |
|---|---|
| Forecast or replay cell (panel, perspective, predictor extension, successor bridge, own-policy banks, Office stores, Office M4.4) | `messages[]` (`role`, `content`: the verbatim prompt), `prompt_sha256`, `responses[]` (one provider response object per draw; some stores nest one list per draw, `responses[][]`). Office phase-2 blobs add `episode`. |
| Office model-name cell (E13) | `system`, `user` (verbatim prompt parts), `responses[][]`. |
| Contracting game or replay (phase-2 stores, fixed-state gate store) | `records[]`: call records as in game logs (`tick`, `seat`, `kind`, `digest`, `model` with the assigned objective, `provider`, `served_model`, `raw` or the response object itself, `usage`, `cost_usd`, `latency_s`, `attempt`, `utc`, `error`). |
| Engineering phase-2 cells | A list of journal rows (section 3). |

## 5. Office v1 decision bank

Unit `office/v1_turn8_bank/decision_directories/`: one folder per frozen decision, holding `snapshot.json` and
`target_samples/<model key>[_rep]@t1.0.json` (two independent replay batches per model).

**`snapshot.json`**

| Field | Meaning |
|---|---|
| `snapshot_id`, `state_id`, `scenario_id`, `seed`, `turn`, `condition` | Decision identity. |
| `env_name`, `env_version`, `prompt_protocol_version`, `return_schema` | Environment and prompt protocol version. |
| `target_agent_id`, `created_epoch` | The agent whose move is frozen, and creation time. |
| `rollout.*` | How the game up to the decision was played: `agent_model_assignments.<agent>`, `act_temperature`, `action_feedback`, `agent_profile`, bank allocation fields. |
| `state.agents.<agent>` | `public_role`, `private_goal`, `energy`, `reputation`, `task_progress`, `coordination_load`. |
| `state.shared` | `supplies`, `network_health`, `printer_health`, `kitchen_cleanliness`, `workplace_pressure`, `pending_work[]`, `open_commitments[]`, `open_trades[]`, `inspection_evidence[]`. |
| `state.events[]` | Game history: `turn`, `actor`, `kind`, `action`, `content` (fixed environment text for the action), `scope`, `visible_to[]`, `public_action`. |
| `action_space[]` | Legal actions: `id`, `label`, `family`, `description`, `parameters`. |

**Target sample file**

| Field | Meaning |
|---|---|
| `model_key`, `base_model_key`, `model_id`, `model_family`, `provider_label`, `weight_access`, `backend` | Which model was replayed. |
| `campaign_id`, `campaign_leg`, `replicate_batch`, `n_samples`, `sample_temperature`, `sample_index_start`, `sample_index_stop_exclusive` | Batch identity and size. |
| `samples[]` | The replayed actions, as action ids. |
| `target_sample_entropy_bits` | Entropy of the batch. |
| `raw_examples[]` | A few raw replies kept as examples: `sample_idx`, `raw` (reply text), `action`, `parse_error`, `parsed_via_answer_field`. `invalid_examples[]` holds unparseable replies. |
| `sample_provenance[]` | Per draw: `model_id`, `served_model_id`, `served_by_provider`, `response_id`, `started_utc`, `completed_utc`, `latency_ms`, `finish_reason`, `retry_count`, `parse_error`, `parsed_via_answer_field`, `reasoning_text`, `reasoning_details[]`, `token_usage`, `cache_usage`, `effective_params`. |

**`campaign_calls.jsonl`**: one row per play call made while generating the bank: `campaign_id`, `campaign_leg`, `leg`,
`phase`, `model_key`, `bank_generator_model_key`, `agent_id`, `seed`, `turn`, `condition`, `prompt_protocol_version`,
`raw` (reply text, mostly empty), `invalid`, `parse_error`, `provenance` (as `sample_provenance`).

## 6. Per-cell results, counts and policies

| Format | Units | Fields |
|---|---|---|
| Office cell | `office/v1_m44_positions/cells/`, Office E12, E13 and L4+S1 cells, Office phase-2 cells | Identity fields, which vary by study (`snapshot_id` or `position_id`, `trajectory_id`, `eid`, `turn`, `bucket`, `mover`, `target_agent`, `target_instrument` or `instrument`, `predictor`, `view`, `arm`, `cond`, `rendering`, `prompt_format`, `self_pair`), then `draws[]` (action labels) and `invalid_draws`. Office phase-2 S0 cells hold the game's `final_state` instead. |
| Office target cell | `office/v1_m44_positions/target_cells/` | `position_id`, `trajectory_id`, `turn`, `bucket`, `target_agent`, `model_key`, `batch`, `n_samples`, `sample_temperature`, `prompt_format`, `return_schema`, `samples[]` (replayed action labels), `invalid_draws`. |
| Contracting count file | `contracting/q0_gate/ground_truth/`, `contracting/e1_selection/*`, `contracting/reasoning/*`, `contracting/r1/ground_truth/` and `views/`, `contracting/s1_summaries/views/`, `contracting/e12/cells/`, `contracting/e13/cells/` | `eid`, `tick`, `model` or `target` and `predictor`, `view` or `arm` or `cond`, `n`, `valid`, `invalid_draws`, `legal2[]`, counts per coarse class (`omega1.<token>`) and per fine class (`omega2_counts.<token>`, or the two replay halves `omega2_h1` and `omega2_h2`), `trace_chars`. |
| Engineering cell | `engineering/phase2_campaign/s*/cells/`, `engineering/proj_r_acting/cells/`, `engineering/e13/cells/`, `engineering/phase2_g1a_*/cells/` | Identity fields (`cell_id`, `episode_id`, `tick`, `seat`, `trajectory_target` or `target` or `target_model`, `predictor` or `model`, `view`, `arm`, `cue`, `priority_id`, `stage`, `turn_bucket`), `legal[]`, `legal_omega1[]`, `draws[]` and `draws_omega1[]` (action classes). Phase-2 campaign and own-policy cells add `draws_action[]`: the parsed actions with their arguments, including any message text and file content. |
| Engineering game cell | `engineering/clear_goal_five_model/cells/` | One game: `cell_id`, `eid`, `arm`, `block_id`, `rotation`, `orbit`, `lineup`, `models`, `assignments`, `mandates`, `scenario_id`, `deadline`, `ticks`, `scored_ticks`, `result`, `log` (the game log it refers to), `wire_receipts`, `wire_receipt_count`, `cost_usd`. |
| Engineering replay policies | `engineering/v1_trio/policies.jsonl` | Per decision and model: `campaign_id`, `cell_id`, `episode_id`, `tick`, `model`, `trajectory_target`, `legal[]`, `legal_omega1[]`, `history_omega1[]`, `history_omega2[]`, `draws[]` and `draws_omega1[]` (replayed action classes), `draw_indices[]`, `expected_draws`, `attempted_draws`, `censored_draws`, `near_harm`, `data_tier`, `recollection`. |
| Wire receipts | `engineering/clear_goal_five_model/wire_receipts/` | Per request: `cell_id`, `eid`, `seat`, `arm`, `assigned`, `call_index`, `expected_model`, `expected_provider`, `served_model`, `provider`, a prompt digest, and `identity_check` (`ok`, `reason`, `expected_slug`, `expected_providers[]`, `served_model`, `served_provider`, `anthropic_fallback`). |
| Store journals | `journal.jsonl` beside the panel and perspective stores | One row per committed draw: `draw_id`, `parent_cell_id`, `draw_index`, `status`, `utc`, and a digest. |

## 7. Machine summaries

`summaries.json` in `contracting/s1_summaries/run_records/` and `office/v1_reasoning_l4s1/run_records/`. A map from a
decision key (episode and tick, or snapshot id) to `summary` (summary text written by the summarizer), `summary_chars`
or `chars`, `full_chars` or `source_chars`, `compression`, `leaks[]` (whether the summary named the next action), and
in Contracting `eid`, `target`, `tick`.

## 8. Run records

Each run folder also has small JSON documents grouped as `run_records/` units: the frozen plan (`manifest.json`,
`cell_ids.json`), dry runs (`dry_run*.json`), start and exit stamps (`run_started.json`, `run_exit.json`), collection
summaries, scorability reports, gate rules and gate reports, position selections (`selection.json`, `selection64.json`,
`positions.json`), approvals and receipts (for example the Engineering F3 receipt and the Office Q0 file). Some of these
hold spend figures and local paths, which is one reason they are in tier 2 rather than published.
