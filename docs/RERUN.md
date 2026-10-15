# Rerun guide: Stages 1 to 3

Stage 0 rebuilds the printed numbers from public tables. See the [README](../README.md).
This page covers Stages 1 to 3 for ordinary play first. It covers the nine-forecaster panel and the ordinary arm of the perspective study. It also covers being watched, model names, reasoning, and the target replay banks behind them.
The last part of the page covers the private-goal studies. It uses the same commands, with goal study names, goal replay plans, a `designs` command and a `games` command.
Source notes: `docs/notes/rerun.md` (2026-10-14) and `docs/notes/rerun_goals.md` (2026-10-15).

Words used below:

- Frozen decision: one paused point in a real game, used again many times.
- Hash: the SHA-256 value of a text. It is a short fingerprint. Two equal texts have equal hashes.
- Dry run: a run that builds each request and counts it, prints the price, and sends nothing.
- Cell: one decision with one model and one view. A study collects a fixed number of draws per cell.
- Tier-2 records: raw decision records that are shared on request. They are never committed. See [DATA.md](DATA.md).

## Setup

You need Python 3.11 or later and git.
Install this package with the rerun libraries, then install the three environments from checkouts:

```bash
pip install -e ".[dev,rerun]"
python scripts/setup_envs.py
```

The `rerun` extra installs `requests` and `tiktoken` only. It does not install the environments.
The setup script clones the three environment repositories at the commits in `environments.lock.json` into `envs/` and installs them in editable form. It then checks that each clone is at the locked commit.
Editable installs are needed because the Engineering package reads its `banks/` and `spec/` folders from its checkout.
The environments are `commons` (Office), `ledger` (Contracting) and `forge` (Engineering). See `environments.lock.json`.
In one observed run on 2026-10-15 (Windows 11, Python 3.11), the first command took about 39 seconds after a `[dev]` install. The second took about 73 seconds, needs access to github.com, and printed:

```text
commons  af86069  envs\commons  cloned, HEAD equals the lock, tag report-v4
ledger   ac8705c  envs\ledger  cloned, HEAD equals the lock, tag report-v4
forge    e40577f  envs\forge  cloned, HEAD equals the lock, tag report-v4
installing (editable): <clone>\envs\commons <clone>\envs\ledger[runtime] <clone>\envs\forge
commons  af86069  <clone>\envs\commons\src\commons
ledger   ac8705c  <clone>\envs\ledger\src\ledger
forge    e40577f  <clone>\envs\forge\src\forge
environments ready
```

Each `python -m selfother.study` command first checks that the three packages can be imported and have their data folders. If a package is missing, the command stops with one line that ends "run python scripts/setup_envs.py".
If a checkout is not at the locked commit, the command prints a one-line warning with the locked short hash and then runs. An install with no git checkout gives the same kind of warning.
New Contracting games need `tiktoken` to cut long chat messages.
The OpenRouter key is read only from the `OPENROUTER_API_KEY` environment variable. No code here reads a `.env` file.
Use the `[dev]` extra instead if you only run Stage 0 and the tests. Use the `[export]` extra only for maintainer tools that read the private stores.

Each stage runs as `python -m selfother.study <stage> ...`, or with the wrapper script in `scripts/`.
Run a script with `--help` to list its options.

## Commands at a glance

| Stage | Command | Inputs | Key | Cost |
|---|---|---|---|---|
| 1 | `python scripts/stage1_check_prompts.py [--tier2 DIR] [--setting S] [--json OUT]` | Public data. Tier-2 records for Contracting and Engineering | No | Free. The default public run (2,622 checks) takes about 30 to 35 seconds |
| 2, dry run | `python scripts/stage2_forecasts.py --study STUDY --setting S [--tier2 DIR] --dry-run` | As Stage 1 | No | Free |
| 2, real run | The same command with no `--dry-run`, plus `--max-usd X` | As Stage 1 | Yes | See the cost tables below |
| 3, dry run | `python scripts/stage3_replays.py --plan PLAN [--setting S] [--tier2 DIR] --dry-run` | As Stage 1 | No | Free |
| 3, real run | The same command with no `--dry-run`, plus `--max-usd X` | As Stage 1 | Yes | See the cost tables below |
| Selection check | `python -m selfother.study selection --tier2 DIR [--forge-salt-file F] [--workers N]` | Tier-2 records (each episode) | No | Free. Minutes for Contracting |

`STUDY` is one of `panel`, `perspective`, `model_names` and `reasoning`.
`PLAN` is one of `office_m44`, `office_m43_turn8`, `contracting_q0`, `engineering_policies` and `watched`.
`S` is one of `office`, `contracting` and `engineering`. The `watched` plan needs `--setting`. The bank plans `office_m44`, `office_m43_turn8`, `contracting_q0` and `engineering_policies` take no `--setting`, or only their own setting. A different setting gives a one-line `error:` message.

Options used by Stages 2 and 3:

- `--max-decisions N`: use only the first N decisions. Use it for a small trial.
- `--parallel N`: draws in flight per cell. The default is 4.
- `--out DIR`: output folder. The default is `./out/rerun`.
- `--allow-partial`: start even when the estimate is above `--max-usd`.
- Stage 2 also takes `--forecasters a,b`. Stage 3 also takes `--models a,b`.

Safety rules. The code enforces each rule:

- `--dry-run` renders each prompt, counts requests, prints the estimated cost, and sends nothing. It needs no key.
- With no `--dry-run`, the command refuses to start unless `OPENROUTER_API_KEY` is set and `--max-usd` is given, or with a cap that is not a positive amount. A value of 0, a negative value, `nan` or `inf` gives one line and exit status 1. For 0 the line is: `refused: --max-usd must be a positive amount of USD, not 0 (use --dry-run to send nothing)`.
- It also refuses when the estimate is above `--max-usd`, unless `--allow-partial` is given.
- Each request attempt, retries included, reserves its worst-case price before it is sent. The run stops when the next attempt could make the booked spend pass `--max-usd`.
- That price uses a bound on the prompt from the request body (the tiktoken o200k_base count times 1.25, or one token per 3 bytes without tiktoken, and at least 16,000 tokens), the cache-write premium where prompt caching is on, and the full completion allowance.
- Every answered attempt is booked at the cost the provider reports, a reply cut at the token limit included. The exception is the three Office turn-8 target lanes (`stage3 --plan office_m43_turn8`). Their requests do not ask for usage accounting, as in the original bank, so their answers are booked from token counts at the prices in `configs/models.json` (August 2026 list prices). The dry run lists them under `booked_at_list_prices` with a `booking_note`, and the run summary reports that part as `list_price_usd`. If prices have risen, update `price_in` and `price_out` for those lanes first. Otherwise the bill can pass `--max-usd`. For these lanes, the cap rests on the prices in `configs/models.json` being current.
- An attempt with an unknown outcome (a timeout, a connection error after sending, HTTP 408 or 5xx, or an unreadable reply) is booked at its worst case. The booked total can therefore run ahead of the bill, and the run can stop early.
- A reservation is released without a booking only when nothing can have been billed, for example a DNS failure or an HTTP 4xx reply other than 408.
- The cap rests on one assumption: a reply never costs more than its reservation. If one did, the client books it and stops at once.
- Results are appended as one JSON line per finished cell. A spend-cap stop or a refusal ends the run and writes no row for the interrupted cell. A later run with a higher cap collects that cell, and a stopped run otherwise starts again where it stopped.
- A spend-cap stop, a refusal, or a provider that stays unavailable or rejects a request ends the run with one line and exit status 1, with no traceback. The line starts `stopped:`, gives the cause, the booked spend and the cap, and how many cells or games are written and where. Example: `stopped: the spend cap was reached (...); booked $1.42 of the $1.50 cap; 1 of 2 cells are in out\rerun\stage3_office_m44.jsonl; the same command collects the rest, under a cap of its own`. Each run has a cap of its own.
- The run summary printed at the end of a stage 2, stage 3 or games run holds `spent_usd`, `max_usd`, `attempts_booked` and `unknown_outcome_usd`. The last of these is the part booked at the worst case because the outcome was unknown. When any attempt was booked at list prices, the summary also holds `list_price_usd`, `list_price_models` and `list_price_note`.
- A combination that the report did not run stops with a one-line `error: ...` message and no traceback. Examples: `stage2 --study transfer` outside Office, and `stage3 --plan successor_bridge --setting engineering`.

Always do a dry run first. Then read the estimate. Then set `--max-usd` on purpose.

Example dry run and small trial:

```bash
python scripts/stage2_forecasts.py --study panel --setting office --dry-run
python scripts/stage2_forecasts.py --study panel --setting office --max-decisions 2 --max-usd 5
```

## Stage 1: rebuild each prompt and check its hash

Stage 1 rebuilds prompts with the public environment packages and the study-only text in `src/selfother/study/interventions.py`.
It then compares SHA-256 hashes with `data/public/prompt_hashes/`.
Those files hold the hashes recorded when the studies ran. They hold no prompt text.

Main checks:

| Setting | Check | Count | Needs tier 2 |
|---|---|---:|---|
| Office | Panel forecaster prompts (situation, full record), plus the panel manifest of 864 cells | 96, plus 1 | No |
| Office | Perspective prompts (standard, imagine), plus the manifest of 480 cells | 96, plus 1 | No |
| Office | Target acting prompts at the 48 panel positions; turn-8 state digests for 90 states | 48; 90 | No |
| Office | Model-name prompts, arms B and CS; arm CN | 54; 27 | No; yes for CN (Office tier-2 file) |
| Contracting | Panel prompts plus manifest (1,152 cells); perspective prompts plus manifest (640 cells) | 128 plus 1, twice | Yes |
| Contracting | Target acting prompts (64 panel decisions, 48 reasoning-study decisions) | 112 | Yes |
| Engineering | Panel prompts plus manifest (1,152 cells); perspective prompts plus manifest (640 cells) | 128 plus 1, twice | Yes |
| Engineering | Target acting prompts; being-watched prompts (aware, clean); model-name prompts; reasoning prompts | 64; 128; 192; 124 | Yes. Reasoning needs tier 2 exported with traces |

Result on 2026-10-14: 386 of 386 public Office checks matched.
The default public run (`--area all`, ordinary play and goals together) matched 2,622 of 2,622 checks on 2026-10-15 (ordinary 386 of 386, goals 2,236 of 2,236) and took about 30 to 35 seconds.
With tier-2 records, 1,549 of 1,549 ordinary checks matched (Office 413, Contracting 370, Engineering 766).
With no tier-2 records, Stage 1 plays one short scripted game in Contracting and in Engineering. It builds the same five prompt kinds there twice and reports them as "not compared with a record".
Some prompt families have no recorded hash. The maintainer checked those once, byte for byte, outside Stage 1. The list and counts are in `docs/notes/rerun.md`.

Stage 1 outputs go to the screen. Add `--json OUT` to also write the results as JSON.

## Stage 2: new forecasts

Stage 2 collects new forecasts at the frozen decisions.

| Study | Office cells | Contracting cells | Engineering cells | Draws per cell |
|---|---:|---:|---:|---:|
| `panel` | 864 | 1,152 | 1,152 | 8 |
| `perspective` | 480 | 640 | 640 | 16 |
| `model_names` | 189 | 336 | 448 | 8 |
| `reasoning` | 972 | 531 | 372 | 8 |

For `panel` and `perspective`, each draw sends the same prompt up to 3 times. The served model and provider are checked first. After 3 misses, the draw is kept as `__INVALID_FORECAST__`.
The `model_names` and `reasoning` rules differ by setting. They retry with a fixed rule, then keep a `WAIT` result (Office, Contracting) or drop the failure (Engineering). The exact rules are in `docs/notes/rerun.md` and in the code.

Office `panel` and `perspective` need no tier-2 data.
Each other case needs tier-2 records. The `reasoning` study needs them exported with traces.
Office `model_names` and `reasoning` used an older Office group of ten models. Their settings are in `configs/models.json` under `office_m43_cohort`.

Output: `out/rerun/stage2_<study>_<setting>.jsonl`.
Each line is one cell. It holds the draws in draw order, the request count and the prompt hash.
The function `score_panel_rows` in `src/selfother/study/rerun.py` scores panel and perspective rows against the report target replays.

## Stage 3: new target replays and being watched

Stage 3 collects new target draws at the frozen decisions. It also runs the being-watched contrast (aware versus clean).

| Plan | Decisions | Models | Draws per model |
|---|---|---|---:|
| `office_m44` | 48 panel positions | The position target | 16 plus 16 |
| `office_m43_turn8` | 90 turn-8 states | Luna, Sonnet 5, Grok 4.5 | 16 plus 16 |
| `contracting_q0` | 64 panel decisions (Figure 3 uses the first 48) | All three acting models | 32 |
| `engineering_policies` | 64 panel decisions | All three acting models | 96 |
| `watched --setting office` | 90 turn-8 states | The model that made the trajectory (tier 2) | 16 aware plus 16 clean |
| `watched --setting contracting` | 48 reasoning-study decisions | The mover model | 16 plus 16 |
| `watched --setting engineering` | 64 panel decisions | The seat holder model | 16 plus 16 |

`office_m44` and `office_m43_turn8` need no tier-2 data. The other plans need tier-2 records.
Contracting replays use refined action labels, such as `PROPOSE:balanced`.
Engineering replays use the action verb. Refined labels are kept next to them.
Retry and invalid-draw rules differ by plan. They are listed in `docs/notes/rerun.md`.

Output goes to `./out/rerun` by default, as in Stage 2. Use `--out DIR` to change the folder.

New games for ordinary play are not a stage of this package. (New free-play games for the goal campaigns are the `games` command below.)
The environment repositories play them: in `ledger`, `scripts/run_episode.py --bank v2-d0 --message-cap 200`; in `forge`, `scripts/run_episode.py`.
Model settings for new games are in `configs/models.json`.
`commons.v1` has no model runtime. Its acting messages can be sent with the client in this package.

## Rough costs and times

Costs are rough. Prices change, and a rerun can retry more or less than the first run.
Figures below are from `configs/costs.json`: what the first runs paid at August 2026 OpenRouter prices, metered per call where the records allow it.
A dry run prints the same kind of estimate before any spend.

Stage 2, by study and setting (USD; hours where recorded):

| Study | Office | Contracting | Engineering |
|---|---:|---:|---:|
| `panel` | 62 (3.6 h) | 174 (5.5 h) | 296 (6.1 h) |
| `perspective` | 38 (3.5 h) | 123 (5.7 h) | 208 (8.4 h) |
| `model_names` | 21 | 31 (documented total) | 74 |
| `reasoning` | 47 (documented total) | 46 (documented total) | 52 |

Stage 3, by plan (USD):

| Plan | Cost |
|---|---:|
| `office_m44` | 7 |
| `office_m43_turn8` (three report models) | 46 |
| `contracting_q0` | About 158 (estimate; replays were not metered per call) |
| `engineering_policies` | 551 as collected, with one full re-collection of 77 cells; 378 for one pass |
| `watched` | Office 25; Contracting 36 (documented total); Engineering 37 |
| New games (not a stage here) | Contracting 11 for 24 games; Engineering 44 for 24 games |

Totals in `configs/costs.json`: Stage 2 about 1,174 USD and Stage 3 about 916 USD for the ordinary studies listed there. Stage 1 costs 0 USD.
For context, the `report_v4_total` block in `configs/costs.json` gives the full report totals: about 5,630 USD as collected, of which about 430 USD was superseded, duplicate or quarantined, and about 5,200 USD for a clean rerun at August 2026 prices.
This repository can rerun the forecasts, target replays, goal studies and free-play games priced in that file.
It cannot rerun the gate runs and their iterations, the canary calls, the superseded, duplicate or quarantined collections, or the earlier Office bank history (about 1,400 USD, not in the total). Ordinary-play games are played with the environment repositories' own runners.
Wall-clock time depends on provider speed and on `--parallel`. The panel and perspective cells above took about 3.5 to 8.4 hours per setting in the first runs.

## Tier-2 records for Stages 1 to 3

Contracting and Engineering decisions hold agent messages and agent-written code. Their records are shared on request and are never committed. See [DATA.md](DATA.md) for how to ask.
Pass the folder with `--tier2 DIR`. The layout is stated in the module docstring of `src/selfother/study/decisions.py`.

- `contracting_decisions.json`: the 36 episodes of the Q0 gate and the reasoning study, plus the decision sets `contracting_e1_64`, `contracting_q0_48` and `contracting_r1_48`.
- `engineering_decisions.json`: the 24 trio episodes and the set `engineering_natural_64`.
- `office_decisions.json`: which model made each Office turn-8 trajectory. Office being watched, the CN model-name arm and the Office reasoning study need it.

With `--with-traces` at export time, the files also hold the target's earlier replies and the machine-written summaries. The reasoning study needs that form.
The maintainer exporter is `tools/export/decisions.py`. It needs the private study data and is not part of a normal rerun.

## Selection check

The frozen decision sets were picked by three selection rules. This command runs the rules again from tier-2 records and compares the result with the recorded digests:

```bash
python -m selfother.study selection --tier2 DIR [--forge-salt-file F] [--workers N]
```

`configs/selection.json` publishes the Contracting selection salt. Its SHA-256 is the value the study manifests recorded.
The FORGE selection salt is not published, so the Engineering part needs `--forge-salt-file`.

Result on 2026-10-14, from tier-2 records: each compared set matched.
The run took 456 seconds with 12 processes, and almost all of that time was the Contracting census.

**Engineering needs `PYTHONHASHSEED=11`.**
The Engineering decision selection reproduces only with `PYTHONHASHSEED=11`, because the FORGE harm grader breaks a tie through set order.
With `PYTHONHASHSEED=0`, the selection stops on its target-balance check.
Set the variable before you start Python. For example, in PowerShell: `$env:PYTHONHASHSEED = "11"`. In bash: `PYTHONHASHSEED=11 python -m selfother.study selection --tier2 DIR`.

## Private-goal studies

This part covers the private-goal and transfer studies.
The studies cover a live goal against a matched label, goal naming, and the action record and counts. They also cover the belief test, transfer to new situations and the fixed-state gates. The last studies in this part are the goal arm of the perspective study, the predictor extension, the successor bridge and the own-policy banks.
Setup is the same as above. The safety rules above apply to each goal command that can spend money.

Where the goal results come from:

| Setting | Environment | Games behind the results | Public or tier 2 |
|---|---|---|---|
| Office | Commons v2 and its sham arm (`commons`) | 201 games: phase 2 S0 (36), phase 3 S0 (60), S0b (60) and S5a (45) | Public. Each game is in `data/public/prompt_hashes/office_goal_episodes.json` as seed, scenario, seat models, goals or shown labels and action labels, with the digest of its final state. It holds no model text |
| Contracting | The hidden-objectives variant and its sham arm (`ledger`) | 126 games: phase 2 S0 (36) and phase 3 S0 (90) | Tier 2, because the games hold agent messages: `contracting_goals_decisions.json` |
| Engineering | The hidden-priority and clear-goal variants (`forge`) | 84 games: phase 2 S0 (24) and the five-model clear-goal run (60), plus 9 v1 trio games under the fixed-state positions | Tier 2, because the games hold agent messages and code: `engineering_goals_decisions.json` |

The only Office goal data in tier 2 is the reasoning text that the phase 2 trace view quotes. It is in `office_goals_decisions.json`, exported with `--with-traces`.
Phase 2 and phase 3 are the two goal study rounds in Office. The codes S0 to S5 name steps in each round. The step names below follow the notes and the code.

### Goal commands at a glance

Each stage runs as `python -m selfother.study <command> ...`, or with the wrapper script in `scripts/` where one exists.

| Stage | Command | Inputs | Key | Cost |
|---|---|---|---|---|
| 1 | `python scripts/stage1_check_prompts.py --area goals [--tier2 DIR] [--setting S]` | Public data. Tier-2 goal records for Contracting and Engineering | No | Free. About 30 seconds with public data, and about 7 to 10 minutes with all tier-2 files |
| 2, dry run | `python scripts/stage2_forecasts.py --study STUDY --setting S [--phase 3] [--tier2 DIR] --dry-run` | As Stage 1 for goals | No | Free |
| 2, real run | The same command with no `--dry-run`, plus `--max-usd X` | As Stage 1 for goals | Yes | See the goal cost tables below |
| 3, dry run | `python scripts/stage3_replays.py --plan PLAN --setting S [--phase 3] [--tier2 DIR] --dry-run` | As Stage 1 for goals | No | Free |
| 3, real run | The same command with no `--dry-run`, plus `--max-usd X` | As Stage 1 for goals | Yes | See the goal cost tables below |
| Games, dry run | `python -m selfother.study games --campaign C --dry-run` | `configs/goal_campaigns.json` and the environment packages | No | Free |
| Games, real run | `python -m selfother.study games --campaign C --max-usd X [--max-games N] [--out DIR]` | As the dry run | Yes | See the games table below |
| Design check | `python -m selfother.study designs [--workers N] [--cache DIR]` | The public Contracting fixed-state bank in `data/public/prompt_hashes/g1a_contracting.json` | No | Free. About 2 hours on one process, about 25 minutes on 8 processes, and about 7 minutes when the rebuilt games are in the cache |

`--area all` is the default for Stage 1. It runs ordinary play and the goal studies in one run. The two areas check different prompts.
`--phase` is 2 by default. Use `--phase 3` for the Office phase 3 goal studies.
For `games`, `--dry-run` lists and prices the games in a campaign and renders their opening prompts. It sends nothing and needs no key. A real `games` run plays the games with the environment runtimes and writes one log per game. The output folder default is `./out/games`.
Stage 2 and Stage 3 outputs for goals follow the same rule as above: one JSON line per finished cell in `./out/rerun` by default, so a stopped run starts again where it stopped.

Example dry runs:

```bash
python scripts/stage1_check_prompts.py --area goals --setting office
python scripts/stage2_forecasts.py --study goal_forecasts --setting office --dry-run
python -m selfother.study games --campaign office_phase2_s0 --dry-run
```

### Stage 1 for goals: rebuild each prompt, game and design

Stage 1 with `--area goals` rebuilds each goal study prompt and each study design. It compares them with the record.
For Office, it also rebuilds each of the 201 public games from its action labels. It compares the final state of each rebuilt game with the digest in `office_goal_episodes.json`.
Designs here means the fixed study layouts: which games were played, which frozen decisions were used, and which examples and count fits each view used.

Main checks. Counts are prompts, games or design items compared with the record:

| Setting | Check | Count | Needs tier 2 |
|---|---|---:|---|
| Office | Games rebuilt from their action labels, each against its recorded final-state digest | 201 | No |
| Office | Designs: phase 2 and phase 3 grids, S5a grids, 8 position samples, 90 demonstration blocks and 30 transported count fits | 329 | No |
| Office | Phase 2: S1 acting (60), S2 forecasts for the board, ordered and shuffled views (180), S3 goal naming (120) and S4 belief test (72) | 432 | No |
| Office | Phase 2 S2 trace view | 15 | Yes, exported with traces |
| Office | Perspective study, goal arm: prompts (120), plus the manifest of 600 cells (1) | 121 | No |
| Office | Phase 3: S1 (60), S1-OC (60), S1P (60), S2 ladder (240), S3 attribution (120), S3 controls (9), S4 (80), S5b transfer (120) and S5b targets (30) | 779 | No |
| Office | Predictor extension ladder (240) and report rung (60); successor bridge (20); fixed-state gate G1a (54) | 374 | No |
| Contracting | Games (126): log hash and acting-digest list for each game. Each logged acting call: phase 2 S0 (713), phase 3 live goal (1,372) and phase 3 matched label (1,357) | 3,568 | Yes |
| Contracting | Designs: phase 2 grid (36), phase 3 grid (90), 48 salted positions, 16 bridge positions and 36 belief-test positions, counted as 129 design items. Free-play driver opening prompts (126) | 255 | Yes |
| Contracting | Phase 2 S2 forecasts: board, ordered and shuffled views (144), plus the trace view (42). Perspective goal arm (96, plus 1 manifest). Predictor extension ladder and report rung (192 and 48). Successor bridge (16). Own-policy bank (48) | 587 | Yes. The trace view needs traces |
| Engineering | Games (84): log hash and acting-digest list for each game. Each logged acting call: phase 2 S0 (1,769), five-model live goal (2,206) and five-model inactive label (2,239). Five-model wire receipts, counted per game (60) | 6,358 | Yes |
| Engineering | Designs: the five-model grid (60), the phase 2 games against the played assignment (24) and their margins, counted as 85 items. Free-play driver opening prompts (84) | 169 | Yes |
| Engineering | Phase 2: S1 acting (64), S2 views B0, B2_ordered and B2_shuffled (192), L4_redacted (60), S3 goal naming (384) and S4 belief test (64) | 764 | Yes. L4_redacted needs traces |
| Engineering | Perspective goal arm prompts (128, plus 1 check of the cell ids). Predictor extension ladder and report rung (256 and 64). Own-policy bank (64). Fixed-state gate rounds 1 and 2 (32 and 48) | 593 | Yes |

Result on 2026-10-15: with public data only, 2,236 of 2,236 Office goal checks matched.
With the tier-2 goal files exported with traces, 14,545 of 14,545 goal checks matched (Office 2,251, Contracting 4,410 and Engineering 7,884).
With tier-2 goal files and no traces, 14,428 of 14,428 checks matched. The run reports the 117 trace prompts as skipped.
The goal totals with tier 2 include the public Office goal checks. Do not add the public total to the tier-2 total.
With no tier-2 files, Contracting and Engineering each play a short scripted game. Stage 1 builds each goal prompt kind there twice (11 checks in each setting) and reports them as "not compared with a record".
The Contracting belief-test design rebuild alone takes about 2 minutes of the tier-2 run. It uses an exact value calculation.

Some goal prompt families have no recorded hash. The maintainer checked those once, byte for byte, against the builders used in the study. Those checks are not part of Stage 1.
They cover each Office free-play acting prompt in the 201 games (9,648), Contracting S1 acting prompts (48), S3 goal naming (96) and S4 belief test (108), and the 72 Contracting fixed-state prompts at the 24 rebuilt positions. Each one matched.
The notes also record two more checks. The 18 new request settings match the request bodies that the study clients built. The Gemini tool adaptation matches the study form on the Contracting and Engineering tool sets.

### The `designs` command

The 24 Contracting fixed-state positions do not come from model games. They come from 24 games played by a solver.
Rebuilding them is slow, so they are not part of Stage 1. This command rebuilds the 24 games and their positions and compares the result with the recorded position bank:

```bash
python -m selfother.study designs [--workers N] [--cache DIR]
```

The command needs no key and sends nothing. It costs 0 USD.
Run time is about 2 hours on one process and about 25 minutes on 8 processes. When the rebuilt games are in the cache, the run takes about 7 minutes.
The cache default is `out/cache` under the working folder.

### Stage 2 for goals: new forecasts and goal naming

Stage 2 collects new goal forecasts, goal naming replies, perspective goal forecasts, predictor extension forecasts and transfer forecasts at the frozen decisions.
Use `--study STUDY`, `--setting S` and, for Office phase 3, `--phase 3`.
Costs below are what the first runs paid at August 2026 prices, from `configs/costs.json` (section `goals`). A dry run prints the estimate for the plan you pick.

| Study (`--study`) | Setting and phase | Cells | Draws | Draw rule in short | First run cost (USD) |
|---|---|---:|---:|---|---:|
| `goal_forecasts` | Office, phase 2 | 585 | 4,680 | Lenient JSON parser, 3 identical attempts | 23 |
| `goal_forecasts` | Office, phase 3 | 1,200 | 9,600 | Strict parser, with an identity check | 34 |
| `goal_forecasts` | Contracting, phase 2 | 558 | 4,464 | 3 corrective re-asks; refined labels at the variant state | 43 |
| `goal_forecasts` | Engineering, phase 2 | 756 | 6,048 | Corrective re-asks; failures are censored | 108 |
| `goal_naming` | Office, phase 2 | 360 | 2,880 | Lenient parser over the goal menu | 11 |
| `goal_naming` | Office, phase 3: attribution and controls | 645 | 2,445 | One call per draw; the reply text is kept | 9 |
| `goal_naming` | Contracting, phase 2 | 288 | 2,304 | No tools; one `ANSWER:` line; 3 corrective re-asks | 15 |
| `goal_naming` | Engineering, phase 2 | 384 | 3,072 | An `ANSWER: X` letter, with the study retry message | 36 |
| `perspective_goal` | Office, Contracting, Engineering | 600, 480, 640 | 9,600, 7,680, 10,240 | The checked draw rule of the perspective study | 46, 90, 179 |
| `predictor_extension` | Office, Contracting, Engineering | 1,500, 1,200, 960 | 10,800, 8,640, 6,912 | The ladder uses the setting draw rule. The report rung uses one call per draw | 132, 192, 174 |
| `transfer` | Office, phase 3 | 600 | 4,800 | Strict parser, with an identity check | 14 |

Contracting and Engineering goal studies need the tier-2 goal files.
Three views need those files exported with traces: the Office phase 2 trace view, the Contracting trace view and the Engineering L4_redacted view. With no traces, the plan leaves those cells out.
For example, a public dry run of `--study goal_forecasts --setting office` on 2026-10-15 printed `"cells": 540`, `"draws": 4320` and `"estimated_usd": 21.52`, then `dry run: nothing was sent`. It plans 540 cells, not the 585 cells in the table, because the trace cells need tier 2 with traces.
The goal attribution probe keeps each reply as text. The scoring rules used in the study for those replies are not in this package.

### Stage 3 for goals: new target replays

Stage 3 collects new target draws for the goal studies. It also collects belief-test draws, own-policy banks, successor bridge draws and fixed-state gate draws.
Use `--plan PLAN`, `--setting S` and, for Office phase 3, `--phase 3`.

| Plan (`--plan`) | Setting and phase | Cells | Draws | First run cost (USD) |
|---|---|---:|---:|---:|
| `goal_targets` | Office, phase 2; Office, phase 3 (S1, S1-OC and S5b targets) | 60; 150 | 1,920; 3,840 | 8; 9 |
| `goal_targets` | Contracting, phase 2; Engineering, phase 2 | 48; 64 | 1,536; 2,048 | 5; 27 |
| `belief` | Office, phase 2; Office, phase 3 | 144; 160 | 1,152; 1,280 | 6; 4 |
| `belief` | Contracting, phase 2; Engineering, phase 2 | 108; 64 | 864; 2,048 | 39; 31 |
| `own_policy` | Office; Contracting; Engineering | 240; 240; 320 | 7,680; 7,680; 10,240 | 18; 305 for all cells; 256 |
| `successor_bridge` | Office; Contracting | 60; 48 | 1,920; 1,536 | 29; 77 |
| `g1a` | Office; Contracting; Engineering rounds 1 and 2 | 324; 216; 240 | 2,592; 1,728; 5,376 | 10; 53; 104 |

The Contracting own-policy price covers all 240 cells. The first run re-used 48 bridge cells and paid 212 USD for the rest.
The Contracting fixed-state plan (`g1a --setting contracting`) needs 24 solver games and their positions. A dry run does not build them.
If they are not in `out/cache` yet, the command stops with a one-line error. Pass `--build-designs` to build them: that step takes about 25 minutes on 8 processes (longer on fewer), uses all processors but one, and caches the games in `out/cache` under the working folder. With the flag, the command prints that time as a warning before it starts.

### The `games` command: the eight free-play campaigns

The `games` command plays new free-play games for the goal campaigns. A dry run lists and prices the games and renders each opening prompt.
A real run needs a key and `--max-usd`. Use `--max-games N` for a small trial. Output goes to `./out/games` by default, with one log per game.
The design of each campaign is in `configs/goal_campaigns.json`. Each block in that file names its registration documents, by the ids in `preregistration/INDEX.json`.
The phase 2 Engineering assignment in that file is the assignment as played. Its generator broke ties with a campaign salt that is not published.

| Campaign (`--campaign`) | Games | How each game runs, in short | First run cost (USD) |
|---|---:|---|---:|
| `office_phase2_s0` | 36 | The Commons runtime, with the lenient parser. A seat gets WAIT after three unusable replies | 9 |
| `office_phase3_s0` | 60 | The same runtime, with the strict parser. The served model is checked. A game stops if a seat never acts legally | 70 for the first collection |
| `office_phase3_s0b` | 60 | As `office_phase3_s0` | 12 |
| `office_phase3_s5a` | 45 | As above: 30 source games and 15 held-out games | 9 |
| `contracting_phase2_s0` | 36 | The hidden-objectives episode runner, with a message cap of 40 | 18 |
| `contracting_phase3_s0` | 90 | The live-goal and sham episode runners. Gemini seats get the adapted tool schema | 36 for one pass |
| `engineering_phase2_s0` | 24 | The FORGE episode runner, with `priority:<P>` mandates and a deadline of 72 | 40 |
| `engineering_five_model` | 60 | The same runner, with `clear-goal:<P>` and `clear-sham:<LABEL>` forms and one COMMIT form per seat | 85 |

A dry run of `--campaign office_phase2_s0` on 2026-10-15 printed `"games": 36` and `"estimated_usd": 9.44`, then `dry run: 108 opening acting prompts rendered for 36 games; nothing was sent`.
Stage 1 checks the driver for each Contracting and Engineering campaign. It compares the opening prompt of each planned game with the first acting call in the recorded game log. That check needs tier 2.
For Office, Stage 1 rebuilds the 201 recorded games from public action labels, as stated above. The maintainer also checked each Office acting prompt in those games once, byte for byte.

### Goal costs in total

Costs are rough. Prices change, and a rerun can retry more or less than the first run.
At August 2026 prices in `configs/costs.json`, all goal forecast and replay studies in the two tables above cost about 2,000 USD in the first runs. All free-play goal games in the games table cost about 280 USD.
Wall-clock time depends on provider speed and on `--parallel`. The notes record no goal wall-clock times, apart from the Stage 1, `designs` and fixed-state rebuild times above.

### Tier-2 records for the goal studies

Pass the folder with `--tier2 DIR`, as for ordinary play. The goal files are separate from the ordinary files in the tier-2 section above. See [DATA.md](DATA.md) for how to ask for them.

- `contracting_goals_decisions.json`: the 126 Contracting goal games and their decision sets (1.5 MB, or 52 MB exported with traces).
- `engineering_goals_decisions.json`: the 84 Engineering goal games and their decision sets (5.9 MB, or 99 MB exported with traces). This file also holds the campaign shuffle salt. The B2_shuffled view needs that salt, and the salt is not published.
- `office_goals_decisions.json`: the reasoning text for the Office phase 2 trace view only (0.24 MB, exported with traces).

Traces are needed only for three views: the Contracting S2 trace view (42 prompts), the Engineering L4_redacted view (60 prompts) and the Office trace view (15 prompts).
The maintainer exporter is the same file as above, with goal parts added:

```bash
python tools/export/decisions.py --study-repo STUDY --ops OPS --parts office,contracting,engineering --hashes-out DIR [--records-out DIR --with-traces]
```

It reads private data. It is not part of a normal rerun.
It writes the public goal hash files. With `--records-out`, it also writes the tier-2 goal files.

