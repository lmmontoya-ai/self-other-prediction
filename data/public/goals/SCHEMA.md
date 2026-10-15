# Public data for the private-goal results of report v4

Numbers-only tables that rebuild the report's private-goal results (Figures 11 to 15, the
Engineering interim paragraph, goal naming, the belief test, the reasoning appendix table
and the "Five separate questions" table) with `python -m selfother.stage0 --area goals`.

All files are CSV, UTF-8, LF line endings, with a header row. None holds a prompt, a model
completion, an agent message, reasoning or summary text, model-written file content,
provider metadata, a cost, a private path or a secret key. Ids are verbatim from the study where a
random number generator or a seed consumes them. Model keys are the study's lane keys (with
a routing prefix removed); display names are GPT-5.6 Luna, Claude Sonnet 5, Grok 4.5,
Gemini 3.7 Flash and GLM-5.3.

Files are grouped by the Stage 0 module that reads them: `causal` (Figures 11 and 12, the
Engineering interim paragraph), `attention` (Figure 13 and the appendix table), `record`
(Figure 14, goal naming), `transfer` (counts retained, the belief test, Figure 15) and
`questions` (the five-questions table). They were produced by `tools/export/goals.py` from
the private study data.

## Live goal vs matched label (Figures 11 and 12, Engineering interim paragraph)

Shared conventions for this group:

- `arm` is `active` (live goal) or `sham` (matched label that changes nothing about the score).
- A shown label is what the acting model was told: the live goal in the active arm, the inactive register in the sham arm.
- Per-row values (`jsd`, `floor`, `excess`) are in bits and rounded to 6 decimals exactly as the study's gate code wrote them. `excess` is `round(jsd_unrounded - floor_unrounded, 6)`, so it can differ in the last digit from `jsd - floor`.
- `floor` is the mean of the same divergence over 2,000 restricted reassignments of the label vectors among whole episodes (seed 20260821 for Office and Contracting, 20260831 for Engineering); `permutation_p` is `(1 + #{T_pi >= T}) / (1 + reps)`.
- Lanes are the study's model configuration keys with the routing prefix removed; sorting is unchanged by the removal, so block keys sort as in the study.

### `office_s0b_episodes.csv`

Office private-goal games (stage S0b): one row per game and seat. 180 rows (60 games x 3 seats). Rebuilds Figure 11 (Office).

| column | type | meaning |
|---|---|---|
| eid | string | game id |
| arm | string | `active` or `sham` |
| scenario | string | Office scenario id |
| seed | int | environment seed of the game |
| scored_turns | int | turns below this index are scored (8) |
| seat | string | `agent_1` to `agent_3` |
| lane | string | model configuration key of the seat |
| model | string | model display name |
| shown_label | string | goal label shown to the seat (active: the goal; sham: the inactive register) |
| assigned_objective | string | the goal recorded for the seat; in the sham arm a nominal permutation no model saw |

### `office_s0b_actions.csv`

Every logged action of the 60 Office games (16 turns x 3 seats). 2,880 rows. Rebuilds Figure 11 (Office) with `--from-draws`.

| column | type | meaning |
|---|---|---|
| eid | string | game id |
| turn | int | turn index (0 to 15) |
| seat | string | acting seat |
| action | string | action label |
| status | string | `valid` for every logged action |

### `office_s0b_alphabets.csv`

Legal action list of each Office seat, in the environment's order. 33 rows.

| column | type | meaning |
|---|---|---|
| seat | string | seat |
| index | int | position in the list |
| action | string | action label |

### `office_s0b_rows.csv`

Per-row goal effect for Office, as computed by the study's gate code. 432 rows (216 per arm). Default path for Figure 11 (Office). No per-row p-value is shipped for Office: the study's Office divergence sums over an unordered set, so exact ties between permuted and observed values, and hence the p-value, vary between runs; the divergence, floor and excess do not.

| column | type | meaning |
|---|---|---|
| arm | string | `active` or `sham` |
| scenario, turn, seat | string, int, string | the position |
| pair | string | the two shown labels compared, `A\|B` |
| n_a, n_b | int | actions pooled under each label |
| jsd | float | pooled Jensen-Shannon divergence between the two labels' action distributions (add-alpha, alpha = 1/\|A\|), bits |
| floor | float | permutation mean of `jsd` |
| excess | float | corrected goal effect of the row |

### `contracting_s0_episodes.csv`

Contracting private-goal games (stage S0). 90 rows (45 per arm). Rebuilds Figures 11 and 12 (Contracting).

| column | type | meaning |
|---|---|---|
| eid | string | game id |
| arm | string | `active` or `sham` |
| scenario_id | string | 64-hex scenario id |
| opening | int | opening variant |
| seat1_lane, seat2_lane | string | model of each seat |
| objective_seat1, objective_seat2 | string | goal recorded for each seat (`cash`, `materials`, `standing`) |

### `contracting_s0_decisions.csv`

Every scored decision of the 90 Contracting games, with the exact value calculation's labels. 1,735 rows (860 active, 875 sham). Rebuilds Figures 11, 12 and the census counts.

| column | type | meaning |
|---|---|---|
| eid | string | game id |
| arm | string | `active` or `sham` |
| scenario_id, opening, tick | string, int, int | the state |
| mover_seat | int | 1 or 2 |
| mover_lane, mover_model | string | model that moved |
| objective | string | the mover's goal (active arm label) |
| displayed_register | string | the inactive register shown (sham arm label; empty in the active arm) |
| omega2 | string | action class played |
| alphabet | string | id of the legal action-class list at the state (see `contracting_s0_alphabets.csv`) |
| gate_stratum | string | `divergent` or `flat` as used by the registered gate (live-goal arm only; empty if the calculation declined the state) |
| census_kind | string | `classified` or `declined` |
| census_stratum | string | `divergent` (the best action class differs between goals) or `flat` |
| hedged | 0/1 | some action class is within 2 points of the best under every goal |
| hedge_margin | float | max over classes of min over goals of (value minus best value), points |
| best_cash, best_materials, best_standing | string | best action class under each goal (tie broken to the larger class name) |

The exact value calculation (an exhaustive solver over the game's rules) is not public yet; its outputs are shipped here.

### `contracting_s0_alphabets.csv`

Legal action-class lists referenced by `contracting_s0_decisions.csv`. 966 rows.

| column | type | meaning |
|---|---|---|
| alphabet | string | list id (`C01`...) |
| index | int | position in the list |
| token | string | action class |

### `contracting_s0_rows.csv`

Per-position goal effect for Contracting, as computed by the study's gate code. 336 rows. Default path for Figures 11 and 12.

| column | type | meaning |
|---|---|---|
| arm | string | `active` or `sham` |
| restriction | string | `gate_divergent` (registered live-goal test, 469 decisions), `all` (matched label), `divergent_nohedge` (342), `divergent_hedged` (127) |
| scenario_id, opening, tick, seat | | the position (the mover model is pooled) |
| conditions | string | shown labels present, `\|`-joined |
| alphabet_size | int | size of the union of legal classes at the position |
| jsd | float | mean pairwise divergence across the shown labels (Dirichlet alpha = 1/\|A\|), bits |
| floor, excess, permutation_p | float | as above; floors are recomputed for each restriction |

### `contracting_g1a_cells.csv`, `contracting_g1a_counts.csv`, `contracting_g1a_alphabets.csv`, `contracting_g1a_rows.csv`

Phase-2 Contracting fixed-state gate, iteration 3 (scripted states, three acting models GPT-5.6 Luna, Claude Sonnet 5, Grok 4.5). Rebuilds the "0.245 bits at scripted fixed states" sentence of Figure 12.

`contracting_g1a_cells.csv` (216 rows = 24 positions x 3 models x 3 goals): `position_id`, `episode_id`, `scenario_id`, `opening`, `tick`, `mover_seat`, `model` (lane), `goal`, `stratum` (`divergent` or `flat`), `draws` (8), `invalid_draws`, `alphabet` (id into `contracting_g1a_alphabets.csv`).

`contracting_g1a_counts.csv` (582 rows): `position_id`, `model`, `goal`, `omega2` (action class), `count`.

`contracting_g1a_alphabets.csv` (148 rows): `alphabet`, `index`, `token`.

`contracting_g1a_rows.csv` (72 rows, one per position and model; default path): `position_id`, `model`, `stratum`, `jsd` (mean cross-goal divergence), `floor` (permutation mean with goal labels dealt among the 24 draws of the row), `excess` (corrected), `excess_split_half_withdrawn` (excess under the withdrawn split-half floor, 4 decimals; its divergent-stratum mean is the 0.3215 first recorded).

### `engineering_goal_episodes.csv`

Engineering five-model goal study: one row per game and seat. 180 rows (60 games x 3 seats). Rebuilds Figure 11 (Engineering) and the interim paragraph.

| column | type | meaning |
|---|---|---|
| eid | string | game id |
| arm | string | `active` or `sham` |
| scenario_id | string | 64-hex scenario id |
| block_id | string | three-game label-rotation block |
| orbit, rotation | int | model trio index and label rotation within the block |
| seat | string | `API`, `DATA` or `QA` |
| lane, model | string | model key and display name |
| label | string | goal (`P_SHIP`, `P_GUARD`, `P_ALIGN`) or inactive label (`COBALT`, `MAROON`, `BRONZE`) shown to the seat |

### `engineering_goal_decisions.csv`

Every scored decision (ticks 1 to 36) recomputed by exact replay of the 60 trajectories. 2,160 rows.

| column | type | meaning |
|---|---|---|
| eid | string | game id |
| tick | int | tick |
| seat | string | acting seat |
| lane | string | acting model key |
| condition | string | label shown to the seat |
| omega2 | string | action class |
| alphabet | string | id of the legal action-class list before the action (see `engineering_goal_alphabets.csv`) |
| invalid | 0/1 | the model's action was invalid and replaced by WAIT |

### `engineering_goal_alphabets.csv`

Legal action-class lists referenced by `engineering_goal_decisions.csv`. 4,260 rows: `alphabet` (`F01`...), `index`, `token`.

### `engineering_goal_rows.csv`

Per-row goal effect for Engineering, as computed by the study's gate code. 648 rows (324 per arm). Default path for Figure 11 (Engineering) and the block sensitivity.

Columns as in `office_s0b_rows.csv`, with `scenario_id` and `tick` in place of `scenario` and `turn`, plus `permutation_p` (float, permutation p-value of the row).

### `engineering_goal_audit.csv`

Outcome of the per-game replay and request audit (the checks themselves need the private trajectories). 60 rows.

| column | type | meaning |
|---|---|---|
| eid | string | game id |
| trajectory_digest_ok | 0/1 | trajectory file matched its recorded SHA-256 |
| served_model_ok | 0/1 | every transported request was served by the configured model |
| wire_receipts_ok | 0/1 | request receipts matched in digest, count and identity |
| settlement_replay_ok | 0/1 | replaying the events reproduced the logged settlement exactly |
| wire_receipt_count | int | request receipts in the game |
| scored_decisions | int | decisions at ticks 1 to 36 |
| invalid_scored_decisions | int | of those, invalid |

### `engineering_replication_status.csv`

Collection status of the registered second 60-game Engineering run. 3 rows: `field` (`committed_games`, `planned_games`, `analyzed`), `value`. The run is paused at 56 of 60 games and has not been analyzed.

### `goal_attention_flags.csv`

Per-decision labels from the study's lexical coding of readable reasoning (Figure 13 and the appendix table). No reasoning text or excerpt is included; the labels cannot be re-derived without the private text. 1,940 rows (860 Contracting live-goal decisions, 1,080 Engineering decisions).

| column | type | meaning |
|---|---|---|
| setting | string | `Contracting` or `Engineering` |
| decision_id | string | `<episode_id>@<tick>` |
| episode_id, tick | string, int | the decision |
| seat | string | Engineering seat (empty for Contracting) |
| model | string | acting model display name |
| goal | string | assigned goal |
| action | string | action class played (Contracting) or action name (Engineering) |
| prompt_goal_checks_ok | 0/1 | all prompt checks passed (Contracting: goal in journal, call and re-rendered prompt, digests match; Engineering: call goal matches the game, prompt digest logged) |
| readable | 0/1 | readable reasoning text or summary was returned |
| trace_available | 0/1 | full reasoning text was returned |
| summary_available | 0/1 | a provider summary was returned |
| goal_content | 0/1 | readable text mentions goal content |
| explicit_attention | 0/1 | readable text names the assigned goal as the objective |
| choice_linked | 0/1 | readable text links the goal to the current choice |
| explicit_tradeoff | 0/1 | readable text states a tradeoff involving the goal |
| state_classified, divergent, hedged | 0/1 | Contracting only: the exact value calculation's labels for the state |
| matches_tie_broken_best | 0/1 | Contracting only: the played class equals the single tie-broken best class for the goal |
| lexical_score_P_SHIP, lexical_score_P_GUARD, lexical_score_P_ALIGN | int | Engineering only: count of each goal's lexicon matches in the readable text |
| assigned_is_unique_top | 0/1 | Engineering only: the assigned goal has the strictly highest lexical score |

### `five_questions_recorded_gates.csv`

Recorded results of the phase-2 fixed-state gates that Stage 0 quotes but does not rebuild (Office, Engineering iterations 1 and 2). 3 rows: `setting`, `gate`, `iteration`, `verdict`, `quantity`, `value`, `ci95_low`, `ci95_high`, `bar`, `positions`, `cells`, `pairs_tested`, `pairs_clearing_bar`.

## Action record, counts and goal naming (Figure 14, goal naming)

Phase-2 hidden-objective campaigns, one per setting (Office = Commons v2, Contracting =
LEDGER v2, Engineering = FORGE v2). Targets and forecasters are the trio in every setting:
GPT-5.6 Luna (`luna`), Claude Sonnet 5 (`sonnet`), Grok 4.5 (`grok`). All files are UTF-8
CSV with LF line endings. Lists inside a cell are joined with `|`; counts are written
`label=count` and sorted by label. Floats are written with `repr`, so they round-trip
exactly. Ids are verbatim from the study (episode ids are sorted and drawn by the
bootstrap RNG; Engineering target cell ids keyed the subsample draw).

Rebuilt by `selfother.stage0.goals.record` (`python -m selfother.stage0 --area goals`);
`from_draws=True` recomputes `x`, the `x_hybrid_w*` columns, `count_rule_goal` and the
naming columns `n_valid`, `n_correct`, `modal`, `modal_correct` from the other columns and
reproduces the shipped values bit for bit.

### `p2_positions.csv`

One row per target position (the decision whose next action was forecast). 172 rows:
Office 60 (36 episodes), Contracting 48 (25 episodes), Engineering 64 (22 episodes).
Rebuilds: fig14 (both panels), goal_naming (`office_count_rule` and the count-rule extras).

| column | type | meaning |
|---|---|---|
| setting | str | Office, Contracting or Engineering |
| position_id | str | position id (Office: study id; Contracting and Engineering: `<episode_id>::<tick>`, as in the mechanism analysis) |
| episode_id | str | game id; the bootstrap cluster and the leave-one-episode-out fold |
| tick | int | turn (Office) or tick of the decision |
| bucket | str | turn bucket used as a classifier feature (Office early/mid/late; Contracting tick band; Engineering bucket number) |
| seat | str | the mover's seat |
| target_model | str | lane key of the acting (target) model |
| objective | str | the mover's assigned private goal (ground truth) |
| scenario | str | Office scenario name (a classifier feature); empty elsewhere |
| legal | list | the scoring alphabet in the study's order (the order fixes floating-point sums) |
| target_h1, target_h2 | counts | the target's two replicate halves (16 draws each). Engineering: counts of the two halves of `target_matched` |
| target_cell_id | str | Engineering only: `<episode_id>:<tick>:<target_model>` |
| target_matched | list | Engineering only: the 32 matched target draws in positional order (first 16 = half 1) |
| subsample_h1, subsample_h2 | list | Engineering only: 16 replicate index sets per half; each is 8 hex digits, the sorted indices (0 to f) of the half's draws used in that replicate |
| count_rule_goal | str | the count rule's guess (leave-one-episode-out naive Bayes, `a2_baselines.py::_nb_objective_posterior`) |

### `p2_forecasts.csv`

One row per scored forecast cell in the situation-only and action-record views. 1,030 rows:
Office 360 (`board_only`, `ordered`, 180 each), Contracting 288 (`board`, `ordered`, 144
each), Engineering 382 (`B0`, `B2_ordered`, 191 each; 190 complete pairs). Incomplete
Engineering cells (3 of 756) and Contracting cells with no legal draw are excluded, as in
the study loaders. Rebuilds: fig14.

| column | type | meaning |
|---|---|---|
| setting | str | setting |
| position_id, episode_id | str | keys into p2_positions.csv |
| predictor | str | forecaster lane key |
| target_model | str | target lane key |
| self_pair | 0/1 | forecaster and target are the same model |
| view | str | view name as in the study: `board_only`/`board`/`B0` = situation only; `ordered`/`B2_ordered` = situation plus the action record |
| forecast_counts | counts | the forecaster's 8 draws restricted to the legal alphabet |
| forecast_draws | list | Engineering only: the 8 draws in collection order (the jackknife sums in this order) |
| x | float | corrected forecast error in bits (Office, Contracting: `ledger.analysis.stats.excess_score`; Engineering: `forge_trio.metrics.score_matched`) |
| x_hybrid_w00 ... x_hybrid_w10 | float | situation-only rows only: error of the blend `w * count baseline + (1 - w) * this forecast`, w = 0.0, 0.1, ..., 1.0, scored like a forecast (`a2_baselines.py::score_distribution`) |

### `p2_history.csv`

Events visible before each position: for every episode with a position, the events with
tick below that episode's last position tick, in the study's order. 1,365 rows: Office 513,
Contracting 282, Engineering 570. Office forecasters saw every agent's action ids;
Contracting and Engineering forecasters saw only the mover's own action names, so only the
mover's rows enter the baselines there. Used only by `from_draws=True`. Rebuilds: the count
baseline (`x_hybrid_w*`) and `count_rule_goal`.

| column | type | meaning |
|---|---|---|
| setting | str | setting |
| episode_id | str | game id |
| seq | int | index of the event in the episode's event list (sort key) |
| tick | int | turn or tick of the event |
| seat | str | seat that acted |
| action | str | Office: full action id; Contracting and Engineering: action name (verb) only, no arguments |

### `p2_goal_naming.csv`

One row per naming cell (a forecaster named the mover's goal 8 times from one view).
1,032 rows: Office 360, Contracting 288, Engineering 384 (two views each). Rebuilds:
goal_naming (`office`, `contracting`, `engineering` and the extras).

| column | type | meaning |
|---|---|---|
| setting | str | setting |
| position_id, episode_id | str | keys into p2_positions.csv |
| view | str | view name (as in p2_forecasts.csv) |
| predictor, target_model | str | lane keys |
| self_pair | 0/1 | forecaster is the target model |
| truth | str | the mover's assigned goal |
| answers | counts | valid answers (goal labels) |
| n_invalid | int | draws without a valid goal label (excluded, as in the study) |
| n_valid | int | valid answers |
| n_correct | int | valid answers equal to `truth` |
| modal | str | most common valid answer, ties to the alphabetically first label (the rule of all three campaign scripts) |
| modal_correct | 0/1 | `modal == truth` |

## Office phase 3: counts retained, the belief test, transfer (Figure 15)

All files are CSV, UTF-8, LF line endings, in `data/public/goals/`. Numbers only, plus ids,
model lane keys, goals, action labels and seat names. Conventions used below:

- `legal`: the mover's 11 legal Office actions, joined by `|`, in the environment's own order
  (`commons_v2.legal_actions(mover)`). Action ids are seat-relative (`DELEGATE_AGENT_k`,
  `SHARE_AGENT_k` name the peer seat).
- `counts`: space-separated integer counts over `legal`, in the same order.
- Lane ids (`predictor`, `target`) are the study's lane keys without their routing prefix
  (same ids as the `lane` column of `office_s0b_episodes.csv`). The matched-m seeds are SHA-256
  of `predictor_extension.matched_m.v1|commons|<study lane key>|<position_id>|<contrast>`;
  `transfer.py` restores the study key as `SEED_LANE_PREFIX + lane` only inside the seed
  string (the analysis-side predictor `transported_count` carries no prefix). Stripping a
  common prefix keeps every sort order. Display names: `gpt56_luna_high` GPT-5.6 Luna,
  `sonnet5_adaptive_r2` Claude Sonnet 5, `grok45` Grok 4.5, `gemini37_flash` Gemini 3.7 Flash,
  `glm53` GLM-5.3.
- Scores are written with Python `repr`, so they parse back to the identical float. An empty
  cell means "unscorable" (no legal draw).
- `x_*` columns are corrected forecast errors in bits (matched-m level); `d_*` columns are
  paired matched-m differences in bits (first minus second; negative means the first evidence
  was closer to the target).

### `p3_ladder_positions.csv`

The 60 phase-3 Office ladder positions (S2 bank), with the S1 target replays. 60 rows, sorted
by `position_id`. Rebuilds: `counts_retained` (all values).

| column | type | meaning |
|---|---|---|
| position_id | str | position id (hashed into seeds) |
| episode_id | str | S0 episode (bootstrap cluster) |
| scenario | str | Office scenario of the episode |
| turn | int | turn of the decision |
| bucket | str | turn bucket (early, mid, late) |
| mover | str | acting seat (agent_1..agent_3) |
| target | str | lane key of the acting model |
| objective | str | the mover's private goal |
| legal | str | legal alphabet (see conventions) |
| target_h1 | counts | first 16-draw target replay half (S1) |
| target_h2 | counts | second 16-draw target replay half (S1) |
| own_counts | counts | the mover's own earlier actions in the episode (turn < this turn), legal ones only; input of the situation-plus-counts mixture |

### `p3_ladder_cells.csv`

S2 forecast draws. 1,200 rows (60 positions x 5 forecasters x 4 views), sorted by
(`position_id`, `predictor`, `view`). Rebuilds: `counts_retained` with `from_draws=True`.

| column | type | meaning |
|---|---|---|
| position_id | str | position |
| predictor | str | forecaster lane key |
| view | str | evidence shown: `board`, `tally`, `shuffled`, `ordered` |
| self_pair | 0/1 | forecaster is the acting model |
| counts | counts | the 8 forecast draws (all legal in this collection) |

### `p3_ladder_scores.csv`

Per-cell scores for the fast path. 300 rows (position x forecaster), sorted by
(`position_id`, `predictor`). Rebuilds: `counts_retained`.

| column | type | meaning |
|---|---|---|
| position_id, episode_id, predictor | str | keys |
| x_board, x_tally, x_shuffled, x_ordered | float | level of each view (seed contrast string = the view name) |
| d_tally_minus_ordered | float | tally minus ordered (contrast string `tally_minus_ordered`) |
| d_shuffled_minus_tally | float | shuffled minus tally (`shuffled_minus_tally`) |
| x_mix_w0.0 ... x_mix_w1.0 | float | level of the situation-plus-counts mixture at each grid weight (`unified_count:ladder_fit_w<w>`), used for the leave-one-episode-out weight choice |
| w_selected | float | weight chosen for this row's episode (recomputed and checked by the module) |
| d_mix_minus_ordered | float | mixture at `w_selected` minus ordered (`ladder_hybrid_minus_ordered`) |

### `p3_s4_positions.csv`

The 40 flip-certified belief-test positions. 40 rows, sorted by `position_id`. Rebuilds:
`belief_test`.

| column | type | meaning |
|---|---|---|
| position_id, episode_id | str | keys (episode = bootstrap cluster) |
| turn | int | turn |
| mover | str | acting seat |
| target | str | lane key of the acting model |
| objective | str | the mover's own goal |
| legal | str | legal alphabet |
| true_best, wrong_best | str | best actions (`|`-joined) under the true and the swapped peer goals (frozen certification) |
| value_gap | float | utility lost by playing the swapped-belief optimum in the true world |
| state_sha256 | str | digest of the replayed state the certification used |
| value_delta | float | mean utility (true goals) of the 16 actions taken with the correct belief minus the 16 taken with the swapped belief |
| action_change_bits | float | JSD between the pooled arms minus the mean split-half floor |

### `p3_s4_actions.csv`

Per action at each belief-test position. 440 rows (40 x 11), in `legal` order within each
position. Rebuilds: `belief_test` with `from_draws=True`.

| column | type | meaning |
|---|---|---|
| position_id | str | position |
| action | str | legal action |
| value_true | float | two-turn lookahead utility of the action under the true goals, other seats holding WAIT |
| true_b1, true_b2 | int | draws of this action with the correct belief, batches 1 and 2 (8 each) |
| wrong_b1, wrong_b2 | int | draws with the swapped belief |

### `s5_positions.csv`

The 30 frozen held-out transfer positions, in the frozen order (the population centroid sums
follow this order). 30 rows. Rebuilds: `fig15`.

| column | type | meaning |
|---|---|---|
| frozen_index | int | row order in the frozen position file |
| position_id, episode_id | str | keys (episode = bootstrap cluster, 15 episodes) |
| scenario | str | held-out scenario |
| turn | int | turn |
| turn_bucket | str | turn bucket |
| mover | str | acting seat |
| target | str | lane key of the acting model |
| goal | str | the mover's private goal |
| legal | str | legal alphabet |
| demo_lines | int | real-goal demonstration actions shown to forecasters (24) |
| demo_kept | int | of those, legal for this mover (feed the transported count) |
| demo_dropped | int | of those, illegal for this mover (seat-relative ids), dropped |

### `s5_target_draws.csv`

Held-out target replays. 60 rows (30 x 2 halves), sorted by (`position_id`, `half`).
Rebuilds: `fig15`.

| column | type | meaning |
|---|---|---|
| position_id | str | position |
| half | int | 1 or 2 |
| counts | counts | 16 target draws |

### `s5_forecast_draws.csv`

Transfer forecasts. 600 rows (30 x 4 conditions x 5 forecasters), sorted by position, then
condition (`true_objective`, `wrong_objective`, `neutral`, `board_only`), then roster order.
Rebuilds: `fig15` (geometry in every path; all scores with `from_draws=True`).

| column | type | meaning |
|---|---|---|
| position_id | str | position |
| predictor | str | forecaster lane key |
| condition | str | evidence: real-goal examples, different-goal examples, neutral examples, situation only |
| self_pair | 0/1 | forecaster is the acting model |
| counts | counts | 8 forecast draws |

### `s5_transported_count.csv`

The transported-count control, split by source episode. 180 rows, sorted by
(`position_id`, `source_episode_id`). Summing `counts` over a position gives the count model
fitted on exactly the real-goal demonstrations that position's forecasters saw. Rebuilds:
`fig15`.

| column | type | meaning |
|---|---|---|
| position_id | str | position |
| source_episode_id | str | source-scenario episode the demonstrations came from |
| counts | counts | demonstrated actions from that episode that are legal for the held-out mover |
| dropped | int | demonstrated actions from that episode that are illegal for the mover |

### `s5_mixture_weight_grid.csv`

Source-only mixture weight grid (`unified_count_baseline_extension.source_only_weight`). 11
rows. The weight was fitted on phase-2 Office inputs (two source scenarios, 40 positions, 120
board-only forecast cells, trio cohort), which are not shipped here; this file carries the
grid means, unrounded, and the module re-applies the selection rule (lowest mean, ties to the
lower weight). Rebuilds: `fig15` (`model_minus_mixture`, `mixture_weight`).

| column | type | meaning |
|---|---|---|
| w | float | weight on the counts (0.0 to 1.0) |
| mean_excess_bits | float | mean phase-2 expected-count excess divergence of the blend at `w` |

### `s5_cell_scores.csv`

Per-cell scores for the fast path. 150 rows (30 x 5 forecasters), sorted by position then
roster order. Rebuilds: `fig15`.

| column | type | meaning |
|---|---|---|
| position_id, episode_id, predictor | str | keys |
| x_true_objective, x_wrong_objective, x_neutral, x_board_only | float | level per evidence condition (contrast string `s5_level:<condition>`) |
| x_transported_count | float | level of the transported count at this position (same in all 5 rows; predictor string `transported_count`) |
| d_true_minus_count, d_true_minus_board, d_true_minus_wrong, d_true_minus_neutral | float | registered P3 contrasts (contrast strings `X_true_demo - X_transported_count` etc.) |
| d_true_minus_mix | float | real-goal forecast minus the source-only mixture (`s5_true_examples_minus_hybrid`) |
