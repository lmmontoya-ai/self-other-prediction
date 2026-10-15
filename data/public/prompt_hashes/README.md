# Prompt hashes and public Office goal games

This folder holds 33 JSON files and this README file.
32 files hold the prompt hashes and digests recorded when the studies ran.
Each such file holds ids, SHA-256 digests and labels only, with the digest rule and the place where the digest was recorded.
They hold no prompt text and no model text.
One file is different: `office_goal_episodes.json`. See its row below.

Stage 1 uses these files. It rebuilds each prompt and compares its hash with the hash in this folder:

```bash
python scripts/stage1_check_prompts.py [--tier2 DIR] [--setting S] [--area ordinary|goals|all]
```

Use `--area ordinary` for ordinary play and `--area goals` for the private-goal studies. The default is `all`.
The `designs` command also uses `g1a_contracting.json`: `python -m selfother.study designs`.
See `docs/RERUN.md` in the repository root folder for the full commands.

## Ordinary play (13 files)

| File | What it holds |
|---|---|
| `panel_office.json`, `panel_contracting.json`, `panel_engineering.json` | Nine-forecaster panel prompt digests for each frozen decision in that setting, plus the manifest hash and manifest header for the panel cells |
| `perspective_office.json`, `perspective_contracting.json`, `perspective_engineering.json` | Perspective study prompt digests (standard and imagine views) for each frozen decision, plus the manifest hash and manifest header |
| `actor_office.json`, `actor_contracting.json`, `actor_engineering.json` | Target acting prompt digests at the frozen decisions in that setting |
| `model_names_office.json`, `model_names_engineering.json` | Model-name study prompt digests, by arm and decision |
| `reasoning_engineering.json` | Engineering reasoning study prompt digests, by arm and decision |
| `watched_engineering.json` | Engineering being-watched prompt digests (aware and clean arms), by decision |

## Private-goal studies (20 files)

| File | What it holds |
|---|---|
| `office_goal_episodes.json` | The 201 public Office goal games. Each game is held as seed, scenario, seat models, goals or shown labels and action labels, with the digest of its final state. It holds no model text. Stage 1 rebuilds each game from its action labels and checks the final-state digest |
| `goal_games_contracting.json`, `goal_games_engineering.json` | For each goal game in that setting (126 Contracting and 84 Engineering games), the game log hash and the list of acting-call digests |
| `goal_phase2_office.json`, `goal_phase2_engineering.json` | Phase 2 goal prompt digests by step: acting (S1), forecasts (S2), goal naming (S3) and the belief test (S4) |
| `goal_phase2_contracting.json` | Phase 2 Contracting forecast prompt digests (S2), by view: board, ordered, shuffled and trace |
| `goal_phase3_office.json` | Office phase 3 goal prompt digests by step (S1, S1-OC, S1P, S2, S3 and its controls, S4, and S5b transfer with its targets), plus the 30 transfer positions and 90 demonstration blocks |
| `perspective_goal_office.json`, `perspective_goal_contracting.json`, `perspective_goal_engineering.json` | Perspective study goal-arm prompt digests for each frozen decision, plus the manifest hash and manifest header. In the Engineering file, one manifest source line is withheld because it names a private folder |
| `predictor_extension_office.json`, `predictor_extension_contracting.json`, `predictor_extension_engineering.json` | Predictor extension prompt digests (ladder and report rung), by decision |
| `successor_bridge_office.json`, `successor_bridge_contracting.json` | Successor bridge prompt digests, by decision |
| `own_policy_contracting.json`, `own_policy_engineering.json` | Own-policy bank prompt digests, by decision |
| `g1a_office.json`, `g1a_contracting.json`, `g1a_engineering.json` | Fixed-state gate (G1a) position and prompt digests. The Contracting file holds the 24 recorded positions that the `designs` command checks |
