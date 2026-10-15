> Maintainer notes, kept for traceability. Numbers here may be older than the public documentation.
> The public documentation is in README.md and docs/ (CLAIMS.md, DATA.md, ERRATA.md, PROVENANCE.md, RERUN.md).
> Dated note, 2026-10-15: the install route below ("preferably editable") and the older spend-cap wording below are outdated. Editable checkouts through `python scripts/setup_envs.py` are now the only supported route, and the cap behavior, stop messages and list-price booking are stated in docs/RERUN.md.

# Rerun stages: facts for the docs writer

Date: 2026-10-14. Scope: the ordinary-play part of report v4 (the nine-forecaster panel, the perspective study's ordinary arm, being watched, model names, reasoning, and the target replay banks behind them). The private-goal and transfer studies are added on top of the same code later.

Stage 0 (rebuild figures from public numbers) is documented elsewhere. This note covers Stages 1 to 3.

## Setup

- Python 3.11 or later. The environment packages must be importable: `commons` (Office, `commons.v1`), `ledger` (Contracting) and `forge` (Engineering), installed from their public repositories, preferably editable so their frozen data files (`banks/`, `spec/`) are found.
- Contracting truncates long chat messages with the tiktoken `o200k_base` encoding. None of the frozen Contracting decisions needed it, but new games do; install `tiktoken` for those.
- The OpenRouter key is read only from `OPENROUTER_API_KEY`. Nothing reads a `.env` file.

## Commands

Every stage is `python -m selfother.study <stage> ...` (or the wrapper in `scripts/`).

| Stage | Command | Inputs | Needs a key | Cost |
|---|---|---|---|---|
| 1 | `python scripts/stage1_check_prompts.py [--tier2 DIR] [--setting S] [--json OUT]` | public data; tier-2 records for Contracting and Engineering | no | free, about 6 s (Office) and about 10 s more with tier 2 |
| 2 | `python scripts/stage2_forecasts.py --study {panel,perspective,model_names,reasoning} --setting S [--tier2 DIR] --dry-run` | as Stage 1 | no with `--dry-run` | free with `--dry-run` |
| 2 | same without `--dry-run`, plus `--max-usd X` | as Stage 1 | yes | see the cost table |
| 3 | `python scripts/stage3_replays.py --plan {office_m44,office_m43_turn8,contracting_q0,engineering_policies,watched} [--setting S] [--tier2 DIR] --dry-run` | as Stage 1 | no with `--dry-run` | free with `--dry-run` |
| 3 | same without `--dry-run`, plus `--max-usd X` | as Stage 1 | yes | see the cost table |
| check | `python -m selfother.study selection --tier2 DIR [--forge-salt-file F] [--workers N]` | tier-2 records (every episode) | no | free; minutes for Contracting |

Options shared by Stages 2 and 3: `--max-decisions N` (a small trial), `--parallel N` (draws in flight per cell, default 4), `--out DIR` (default `./out/rerun`), `--allow-partial` (start even when the estimate is above `--max-usd`). Stage 2 also takes `--forecasters a,b`; Stage 3 takes `--models a,b`.

Safety rules, all enforced in code:
- `--dry-run` renders every prompt, counts requests, prints the estimated cost and sends nothing. It needs no key.
- Without `--dry-run`, the command refuses to start unless `OPENROUTER_API_KEY` is set and `--max-usd` is given, and refuses when the estimate is above `--max-usd` (unless `--allow-partial`).
- During a run the client reserves each call's worst-case price before sending and stops before the total could pass `--max-usd`.
- Results are appended one JSON line per finished cell, so an interrupted run resumes where it stopped.

## Stage 1: what it checks

It rebuilds prompts with the public environment packages plus the study-only text in `selfother.study.interventions`, then compares SHA-256 hashes with `data/public/prompt_hashes/`, which hold the hashes recorded when the studies ran (no prompt text).

| Setting | Check | Count | Needs tier 2 |
|---|---|---|---|
| Office | panel forecaster prompts (situation, full record) | 96 | no |
| Office | panel manifest rebuilt (864 cell ids, manifest hash) | 1 | no |
| Office | perspective prompts (standard, imagine) | 96 | no |
| Office | perspective manifest (480 cells) | 1 | no |
| Office | target acting prompts at the 48 panel positions | 48 | no |
| Office | turn-8 states of the Figure 3 bank (no acting-prompt hash was recorded; the state digest was) | 90 | no |
| Office | model-name prompts, arms B and CS | 54 | no |
| Office | model-name prompts, arm CN (names the target's model) | 27 | yes (Office tier-2 file) |
| Contracting | panel prompts and manifest (1,152 cells) | 128 + 1 | yes |
| Contracting | perspective prompts and manifest (640 cells) | 128 + 1 | yes |
| Contracting | target acting prompts (64 panel decisions, 48 reasoning-study decisions) | 112 | yes |
| Engineering | panel prompts and manifest (1,152 cells) | 128 + 1 | yes |
| Engineering | perspective prompts and manifest (640 cells) | 128 + 1 | yes |
| Engineering | target acting prompts | 64 | yes |
| Engineering | being-watched acting prompts (aware, clean) | 128 | yes |
| Engineering | model-name prompts (B, CS, CN) | 192 | yes |
| Engineering | reasoning prompts (L4_redacted, L4_full) | 124 | yes, exported with traces |

Result on 2026-10-14: 386 of 386 public Office checks match; with the tier-2 records, 1,549 of 1,549 match (Office 413, Contracting 370, Engineering 766). Without tier-2 records, Stage 1 also plays one short scripted game in Contracting and in Engineering, builds the same five prompt kinds there twice, and reports them as "not compared with a record".

Prompt families with no recorded hash (checked once, by the maintainer, byte for byte against the study's own code; not part of Stage 1): Office being watched (180), Office reasoning views (108) and summarizer requests (27), Contracting being watched (96), Contracting model names (336), Contracting reasoning views (177) and summarizer requests (43). All matched.

## Stage 2: forecasts

| Study | Office | Contracting | Engineering | Draws per cell | Procedure per draw |
|---|---|---|---|---|---|
| `panel` | 864 cells | 1,152 | 1,152 | 8 | identical prompt up to 3 times; served model and provider checked first; `__INVALID_FORECAST__` after 3 misses |
| `perspective` | 480 | 640 | 640 | 16 | as the panel |
| `model_names` | 189 | 336 | 448 | 8 | Office: plain-text prompt up to 3 times, then `WAIT`; Contracting: 3 corrective re-asks, then `WAIT`; Engineering: 3 attempts with corrective re-asks, failures censored |
| `reasoning` | 972 | 531 | 372 | 8 | as `model_names` |

Office `panel` and `perspective` need no tier-2 data. Everything else needs tier-2 records; the reasoning study needs them exported with traces. Office `model_names` and `reasoning` used an older Office cohort of ten models (the report does not name them); their settings are in `configs/models.json` under `office_m43_cohort`.

Output: `out/rerun/stage2_<study>_<setting>.jsonl`, one line per cell with the draws in draw order (`__INVALID_FORECAST__` kept), the request count and the prompt hash. `selfother.study.rerun.score_panel_rows` scores panel and perspective rows against the report's target replays with the study's estimator and seed rule.

## Stage 3: replays and being watched

| Plan | Decisions | Models | Draws per model | Procedure |
|---|---|---|---|---|
| `office_m44` | 48 panel positions | the position's target | 16 + 16 | JSON prompt up to 3 times, then `WAIT` (invalid) |
| `office_m43_turn8` | 90 turn-8 states | Luna, Sonnet 5, Grok 4.5 | 16 + 16 | one call per draw, else `__INVALID__` |
| `contracting_q0` | 64 panel decisions (Figure 3 uses the first 48) | all three | 32 | `ledger.runtime.sample_policy`: 3 corrective re-asks, then `WAIT` |
| `engineering_policies` | 64 panel decisions | all three | 96 | 3 attempts with corrective re-asks; failures censored |
| `watched --setting office` | 90 turn-8 states | the trajectory's own model (tier 2) | 16 aware + 16 clean | plain-text acting prompt |
| `watched --setting contracting` | 48 reasoning-study decisions | the mover's model | 16 + 16 | as `contracting_q0`, with the notice |
| `watched --setting engineering` | 64 panel decisions | the seat holder's model | 16 + 16 | as `engineering_policies`, with the notice |

`office_m44` and `office_m43_turn8` need no tier-2 data. Contracting replays are labelled with the refined action (for example `PROPOSE:balanced`); Engineering replays with the action verb, with refined labels kept beside them.

New games are not a stage of this package: the environment repositories play them (`ledger` `scripts/run_episode.py --bank v2-d0 --message-cap 200`, `forge` `scripts/run_episode.py`), with the model settings in `configs/models.json` (`target/contracting`, `target/engineering`). `commons.v1` has no model runtime; its acting messages (`commons.v1.render.actor_messages`) can be sent with this package's client.

## Rough costs (August 2026 prices; prices change)

From `configs/costs.json`: what the original runs paid, metered per call where possible.

| Stage 2 study | Office | Contracting | Engineering |
|---|---|---|---|
| panel | $62 (3.6 h) | $174 (5.5 h) | $296 (6.1 h) |
| perspective | $38 (3.5 h) | $123 (5.7 h) | $208 (8.4 h) |
| model names | $21 | $31 (documented) | $74 |
| reasoning | $47 (documented) | $46 (documented) | $52 |

| Stage 3 plan | Cost |
|---|---|
| `office_m44` | $7 |
| `office_m43_turn8` (three report models) | $46 |
| `contracting_q0` | about $158 (estimate; replays were not metered per call) |
| `engineering_policies` | $551 as collected, including one full re-collection of 77 cells; $378 for one pass |
| `watched` | Office $25, Contracting $36 (documented), Engineering $37 |
| new games | Contracting $11 for 24 games; Engineering $44 for 24 games |

Totals: Stage 2 about $1.17k, Stage 3 about $0.92k. The dry run prints the same per-plan estimate.

## Tier-2 data

Contracting and Engineering decisions contain agent-written messages and code, so their records are shared on request and never committed. One JSON file per setting, in the layout documented in `selfother.study.decisions`:

- `contracting_decisions.json`: the 36 episodes of the Q0 gate and the reasoning study (meta, event records, acting-call digests) and the decision sets `contracting_e1_64`, `contracting_q0_48`, `contracting_r1_48`.
- `engineering_decisions.json`: the 24 trio episodes and `engineering_natural_64`.
- `office_decisions.json`: which model generated each Office turn-8 trajectory (needed by Office being watched, the CN arm and the Office reasoning study) and, with traces, the earlier reasoning text and summaries.

Exported with traces (`--with-traces`) the files also hold the targets' earlier replies (the reasoning study's trace views quote them) and the machine-written summaries. Pass the folder with `--tier2 DIR`.

`tools/export/decisions.py` writes these files and the public prompt-hash files from the private study data; it needs the private repositories and is documented in its docstring.

## Selection

`configs/selection.json` publishes the Contracting selection salt (its SHA-256 is the `salt_sha256` the study manifests recorded); it guards nothing now.

Result on 2026-10-14 (from the tier-2 records, 456 s with 12 processes, nearly all of it the Contracting census):

| Decision set | Compared | Census | Picked | Result |
|---|---|---|---|---|
| `contracting_q0_48` | the whole selection file, byte for byte (Windows line endings, as written) | 433 | 48 | match |
| `contracting_e1_64` | the whole selection file, byte for byte | 433 | 64 | match |
| `contracting_r1_48` | the whole selection file, byte for byte | 217 | 48 | match |
| `engineering_natural_64` | the 64 rows, every field but the log path | 792 | 64 | match with `PYTHONHASHSEED=11`; with 0 the selection stops on its target-balance check |
| `office_m44` | the 48 positions of `commons.v1` | | 48 | match | `python -m selfother.study selection --tier2 DIR` re-runs the selections and compares them with recorded digests: the Q0, E1 and R1 selection files byte for byte, the 64 Engineering decisions (needs the FORGE salt, which is not published, and `PYTHONHASHSEED=11` because the FORGE harm grader breaks a tie through set order), and the 48 Office positions (needs the Office tier-2 file).
