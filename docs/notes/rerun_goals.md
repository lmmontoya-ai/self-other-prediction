> Maintainer notes, kept for traceability. Numbers here may be older than the public documentation.
> The public documentation is in README.md and docs/ (CLAIMS.md, DATA.md, ERRATA.md, PROVENANCE.md, RERUN.md).

# Rerun stages for the private-goal studies: facts for the docs writer

Date: 2026-10-15. Scope: the private-goal and transfer studies of report v4 (live goal versus matched label, goal naming, the action record and counts, the belief test, transfer to new situations, the fixed-state gates, the perspective study's goal arm, the predictor extension, the successor bridge and the own-policy banks). The ordinary-play reruns are in `docs/notes/rerun.md`; setup, the client and the safety rules are the same.

## What runs where

| Setting | Environment | Games behind the results | Public or tier 2 |
|---|---|---|---|
| Office | `commons` (Commons v2 and its sham arm) | 201 games: phase 2 S0 (36), phase 3 S0 (60), S0b (60), S5a (45) | public: a Commons v2 action is a finite label, so each game is published as seed, scenario, seat models, goals or shown labels and action labels (`data/public/prompt_hashes/office_goal_episodes.json`, 275 KB), with the digest of its final state |
| Contracting | `ledger.variants.hidden_objectives` and its sham arm | 126 games: phase 2 S0 (36), phase 3 S0 (90) | tier 2 (agent messages): `contracting_goals_decisions.json` |
| Engineering | `forge.variants` hidden priority and clear goal | 84 games: phase 2 S0 (24), five-model clear goal (60); plus the 9 v1 trio games under the fixed-state positions | tier 2 (agent messages and code): `engineering_goals_decisions.json` |

The only Office goal data that is tier 2 is the reasoning text the phase-2 trace view quotes (`office_goals_decisions.json`, 0.24 MB, exported with `--with-traces`).

Tier-2 sizes: Contracting 1.5 MB (52 MB with traces), Engineering 5.9 MB (99 MB with traces). Traces are needed only for the Contracting S2 trace view (42 prompts), the Engineering L4_redacted view (60) and the Office trace view (15). The Engineering file also holds the campaign's shuffle salt, which the B2_shuffled view needs and which is not published.

## Commands

Every stage is `python -m selfother.study <command> ...` (or the wrappers in `scripts/`).

| Command | What it does | Needs a key | Cost |
|---|---|---|---|
| `python scripts/stage1_check_prompts.py --area goals [--tier2 DIR] [--setting S]` | rebuilds every goal-study prompt and design and compares them with the record | no | free; about 30 s public, about 7 to 10 min with all tier-2 files |
| `python scripts/stage2_forecasts.py --study S --setting X [--phase 3] [--tier2 DIR] --dry-run` | plans the forecasts, renders every prompt, prices them | no | free |
| same without `--dry-run`, plus `--max-usd X` | collects the forecasts | yes | see the tables |
| `python scripts/stage3_replays.py --plan P --setting X [--phase 3] [--tier2 DIR] --dry-run` | plans the target replays | no | free |
| same without `--dry-run`, plus `--max-usd X` | collects them | yes | see the tables |
| `python -m selfother.study games --campaign C --dry-run` | lists and prices a campaign's free-play games and renders their opening prompts | no | free |
| `python -m selfother.study games --campaign C --max-usd X [--max-games N] [--out DIR]` | plays the games with the environment runtimes | yes | see the games table |
| `python -m selfother.study designs [--workers N] [--cache DIR]` | rebuilds the 24 Contracting fixed-state positions from 24 solver-played games and compares them with the recorded bank | no | free; about 2 hours on one process, about 25 minutes on 8 (about 7 minutes once the games are cached) |

`--area all` (the default) runs ordinary play and the goal studies together. The safety rules of `docs/notes/rerun.md` apply unchanged to Stage 2, Stage 3 and `games`: `--dry-run` sends nothing and needs no key; otherwise the command refuses without `OPENROUTER_API_KEY` and `--max-usd`, refuses an estimate above the cap unless `--allow-partial`, and stops before the spend could pass the cap. Results append one JSON line per finished cell (one log per game for `games`), so an interrupted run resumes.

## Stage 1: what it checks (2026-10-15)

| Setting | Check | Compared with | Count | Needs tier 2 |
|---|---|---|---|---|
| Office | games rebuilt from their action labels | each game's recorded final-state digest | 201 | no |
| Office | designs: phase 2 and phase 3 grids, S5a grids, 8 position samples (phase 2 positions and belief test, phase 3 positions, goal-conditioned, belief test, transfer, successor bridge, fixed-state gate), 90 demonstration blocks, 30 transported count fits | the games played, the positions the recorded prompts were built at, the block digests the frozen bank recorded, the count fits in `data/public/goals/s5_transported_count.csv` | 329 | no |
| Office | phase 2: S1 acting, S2 forecasts (board, ordered, shuffled), S3 goal naming, S4 belief test | the messages each run-store cell kept | 60, 180, 120, 72 | no |
| Office | phase 2 S2 trace view | the same | 15 | yes, with traces |
| Office | perspective study, goal arm: prompts and manifest | the pinned manifest (600 cells) | 120 + 1 | no |
| Office | phase 3: S1, S1-OC, S1P, S2 ladder, S3 attribution, S3 controls, S4, S5b transfer, S5b targets | the messages each run-store cell kept | 60, 60, 60, 240, 120, 9, 80, 120, 30 | no |
| Office | predictor extension: ladder, report rung | the digest each row recorded; the messages report cells kept | 240, 60 | no |
| Office | successor bridge; fixed-state gate G1a | row digests; stored messages | 20; 54 | no |
| Contracting | 126 games: log hash and acting-digest list | the public per-game record | 126 | yes |
| Contracting | every logged acting call: phase 2 S0, phase 3 S0 live goal, phase 3 S0 matched label | the digest each game log recorded | 713, 1,372, 1,357 | yes |
| Contracting | designs: phase 2 grid (36), phase 3 grid (90), the 48 salted positions, the 16 bridge positions, the 36 belief-test positions (exact value calculation, about 2 min) | the games played and the recorded position sets | 129 | yes |
| Contracting | free-play drivers: each planned game's opening prompt | the first acting call each game logged | 126 | yes |
| Contracting | phase 2 S2 forecasts (board, ordered, shuffled; trace) | the digest each cell recorded | 144; 42 with traces | yes |
| Contracting | perspective goal arm; predictor extension ladder and report; successor bridge; own-policy bank | manifest; row digests; stored messages | 96 + 1; 192 + 48; 16; 48 | yes |
| Engineering | 84 games: log hash and acting-digest list | the public per-game record | 84 | yes |
| Engineering | every logged acting call: phase 2 S0; five-model live goal; five-model inactive label | the digest each log recorded | 1,769; 2,206; 2,239 | yes |
| Engineering | five-model wire receipts: every outbound message list, re-prompts included (4,442) | the receipts, per game | 60 | yes |
| Engineering | designs: the five-model grid (60), the phase 2 games against the played assignment (24) and their margins | the games played | 85 | yes |
| Engineering | free-play drivers: each planned game's opening prompt | the first logged call | 84 | yes |
| Engineering | phase 2: S1 acting, S2 (B0, B2_ordered, B2_shuffled; L4_redacted), S3 goal naming, S4 belief test | input digests of the journal rows | 64, 192 + 60 with traces, 384, 64 | yes |
| Engineering | perspective goal arm (prompts; cell ids, because the manifest header names a private folder and is withheld) | the manifest | 128 + 1 | yes |
| Engineering | predictor extension ladder and report; own-policy bank; fixed-state gate iterations 1 and 2 | row digests; stored messages | 256 + 64; 64; 32 + 48 | yes |

Result on 2026-10-15: public 2,236 of 2,236 (Office). With the tier-2 goal files exported with traces: 14,545 of 14,545 (Office 2,251, Contracting 4,410, Engineering 7,884); without traces 14,428 of 14,428, the 117 trace prompts reported as skipped. Without tier-2 files, Contracting and Engineering each play a short scripted game and build every goal-study prompt kind there twice (11 each, labelled "not compared with a record").

Checked once by the maintainer, byte for byte against the study's own builders (no hash was recorded; not part of Stage 1): every Office free-play acting prompt of the 201 games (9,648, live-goal and sham arms), Contracting S1 acting prompts (48), S3 goal naming (96) and S4 belief test (108), and the 72 Contracting fixed-state prompts at the 24 rebuilt positions (which equal the recorded position bank, `designs`). The 18 new request settings equal the bodies the study clients built (Office wire contract, LEDGER client, FORGE client); the Gemini tool adaptation equals the study's on the Contracting and Engineering tool schemas.

## Stage 2: forecasts

| `--study` | Setting (phase) | Cells | Draws | Procedure | Original cost |
|---|---|---|---|---|---|
| `goal_forecasts` | Office (2) | 585 | 4,680 | lenient JSON parser, 3 identical attempts | $23 |
| `goal_forecasts` | Office (3) | 1,200 | 9,600 | strict parser, identity check | $34 |
| `goal_forecasts` | Contracting (2) | 558 | 4,464 | 3 corrective re-asks, refined labels at the variant's state | $43 |
| `goal_forecasts` | Engineering (2) | 756 | 6,048 | corrective re-asks, failures censored | $108 |
| `goal_naming` | Office (2) | 360 | 2,880 | lenient parser over the goal menu | $11 |
| `goal_naming` | Office (3): attribution and controls | 645 | 2,445 | one call per draw, reply kept | $9 |
| `goal_naming` | Contracting (2) | 288 | 2,304 | no tools, one `ANSWER:` line, 3 corrective re-asks | $15 |
| `goal_naming` | Engineering (2) | 384 | 3,072 | `ANSWER: X` letter, the study's retry message | $36 |
| `perspective_goal` | Office / Contracting / Engineering | 600 / 480 / 640 | 9,600 / 7,680 / 10,240 | the perspective study's checked procedure | $46 / $90 / $179 |
| `predictor_extension` | Office / Contracting / Engineering | 1,500 / 1,200 / 960 | 10,800 / 8,640 / 6,912 | ladder as the setting's procedure; report rung one call per draw | $132 / $192 / $174 |
| `transfer` | Office (3) | 600 | 4,800 | strict parser, identity check | $14 |

Contracting and Engineering need the tier-2 goal files; the Office phase-2 trace view and the Contracting trace and Engineering L4_redacted views need them exported with traces (without them those cells are left out of the plan). The attribution probe's replies are kept as text: the study scored them with its own rules (a probability vector and three forced pairwise choices), which are not ported.

## Stage 3: target replays

| `--plan` | Setting (phase) | Cells | Draws | Original cost |
|---|---|---|---|---|
| `goal_targets` | Office (2) / Office (3: S1, S1-OC, S5b targets) | 60 / 150 | 1,920 / 3,840 | $8 / $9 |
| `goal_targets` | Contracting / Engineering (2) | 48 / 64 | 1,536 / 2,048 | $5 / $27 |
| `belief` | Office (2) / Office (3) | 144 / 160 | 1,152 / 1,280 | $6 / $4 |
| `belief` | Contracting / Engineering (2) | 108 / 64 | 864 / 2,048 | $39 / $31 |
| `own_policy` | Office / Contracting / Engineering | 240 / 240 / 320 | 7,680 / 7,680 / 10,240 | $18 / $305 / $256 |
| `successor_bridge` | Office / Contracting | 60 / 48 | 1,920 / 1,536 | $29 / $77 |
| `g1a` | Office / Contracting / Engineering (iterations 1 and 2) | 324 / 216 / 240 | 2,592 / 1,728 / 5,376 | $10 / $53 / $104 |

The Contracting own-policy estimate prices all 240 cells; the original run reused 48 bridge cells and paid $212. The Contracting fixed-state plan rebuilds the 24 solver-played games and their positions on first use (about 25 minutes on 8 processors; it uses all but one) and caches both in `out/cache` under the working folder.

## Free-play games

| `--campaign` | Games | Runner | Original cost |
|---|---|---|---|
| `office_phase2_s0` | 36 | `commons.runtime.run_episode`, lenient parser, WAIT after three unusable replies | $9 |
| `office_phase3_s0` / `office_phase3_s0b` | 60 / 60 | the same, strict parser, served model checked, a game abandoned if a seat never acts legally | $70 (first collection) / $12 |
| `office_phase3_s5a` | 45 | the same (30 source and 15 held-out games) | $9 |
| `contracting_phase2_s0` | 36 | `hidden_objectives.play_episode`, message cap 40 | $18 |
| `contracting_phase3_s0` | 90 | `play_episode` and `sham.play_sham_episode`; Gemini seats get the adapted tool schema | $36 (one pass) |
| `engineering_phase2_s0` | 24 | `forge.runtime.episode.run_episode`, `priority:<P>` mandates, deadline 72 | $40 |
| `engineering_five_model` | 60 | the same, `clear-goal:<P>` and `clear-sham:<LABEL>`, per-seat COMMIT forms | $85 |

The designs behind the games are in `configs/goal_campaigns.json`, each block naming its registration documents (ids from `preregistration/INDEX.json`). The phase-2 Engineering assignment is listed as played: its generator broke ties with a campaign salt that is not published.

Totals at August 2026 prices (`configs/costs.json`, section `goals`): about $2.0k for every goal forecast and replay study, $0.28k for every free-play game.

## Maintainer export

`python tools/export/decisions.py --study-repo STUDY --ops OPS --parts office,contracting,engineering --hashes-out DIR [--records-out DIR --with-traces]` writes the public goal files (`office_goal_episodes.json`, `goal_*`, `perspective_goal_*`, `predictor_extension_*`, `successor_bridge_*`, `own_policy_*`, `g1a_*`) and the tier-2 goal files. It reads private data, copies run-store indexes (with their write-ahead logs) before opening them, and writes nothing in the study repository.
