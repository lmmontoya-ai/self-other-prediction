# self-other-prediction

This repository holds the study layer, compact results and reproduction scripts behind one research report.
The report is "When can language models predict each other? Forecasting another agent's next action in three interactive settings" by Luis M. Montoya, Pivotal Research Fellowship, final report version 4, 3 September 2026: <https://luismmontoya.dev/r/self-other-prediction-sep26/v4/>.
A reader can rebuild every printed number from public tables, with no model calls and no API key.

## The question

Suppose one language model watches another model act.
Can it forecast the other model's next action?
If the forecast improves, what did the work?

A good forecast can come from several places.
The current situation may make one move obvious.
The forecaster may expect the target to act as it would itself act.
Or the target's past actions may show a stable pattern, such as a private goal.
The report separates these cases in three settings: an office simulation (Office), a contracting game (Contracting) and an engineering workspace (Engineering).

Words used below:

- Target: the model whose next action is forecast.
- Forecaster: the model that makes the forecast.
- Frozen decision: one paused point in a real game, used again many times.
- Replay: ask the target for its action again at the same frozen decision. Many replays show what the target tends to do.
- Top-1 accuracy: the share of clear decisions where the forecast's most common action equals the target's most common action. A decision is clear when the target chose one action in at least half of its replays.
- Jensen-Shannon distance in bits: 0 means the two action distributions are the same, 1 means they never overlap. Lower is closer.
- Corrected error: the distance above, minus the target's own replay noise. Zero means the forecast is as close as another replay of the target.
- Count baseline: a simple method with no model. It uses the current situation and counts of the target's past actions.

## The headline result (and December 2026 correction)

Report version 4 (3 September 2026) originally concluded that simple count-hybrid baselines matched or beat LLM forecasts wherever tested. **Under fair, unbiased matched 8-draw scoring (holding report v4's blend weights fixed), the count hybrid no longer beats the LLM in any setting: Contracting favors the LLM (`+0.0397 [+0.0104, +0.0716]`, 95% CI > 0 across all three variants and clearing the 0.038-bit SESOI on the primary and Sept 9 scorers), Engineering's published count-hybrid win flips sign to positive and becomes unresolved, and Office stays unresolved.**

In Figure 14's bottom panel, the v4 pipeline compared a fractional expected-count vector (Office, Contracting) or deterministic integerised expected counts (Engineering) against 8 noisy LLM draws. That introduced two distinct distortions: (a) at `w = 0` (situation-only), v4 applied `_smoothed` on top of `_dirichlet(board_counts)`, giving double-smoothing shrinkage of `−0.0354` bits in Office and `−0.0198` bits in Contracting; and (b) for `w > 0` (including pure counts `w = 1` in Office and `w = 0.5` in Engineering), scoring the count/blend component without matching 8-draw sampling variance favored the deterministic baseline.

Re-scoring both forecasters on the exact unbiased single-sampled matched 8-draw mixture (`k ~ Binomial(m, w)` draws from counts plus `m − k` draws without replacement from the observed board draws — zero double-sampling, zero double-smoothing, satisfying `hybrid(w = 0) − model_board == 0.0000` identically) via `python -m selfother.stage0 --check-reversal` (offline, ~35 s, `hybrid_fitted − model_history`, **positive favors the LLM**):

| Setting | Published v4 (asymmetric) | Unbiased single-sampled matched-draw (primary) | Primary reading | Symmetric smooth-draw sensitivity | Sept 9 smooth-draw sensitivity |
|---|---:|---:|---|---:|---:|
| Office | −0.0327 [−0.0942, +0.0318] | −0.0043 [−0.0620, +0.0560] | Unresolved | −0.0211 [−0.0730, +0.0340] | −0.0052 [−0.0631, +0.0551] |
| Contracting | +0.0078 [−0.0269, +0.0441] | **+0.0397 [+0.0104, +0.0716]** | **Favors LLM** | +0.0349 [+0.0069, +0.0649] | +0.0483 [+0.0171, +0.0819] |
| Engineering | −0.0778 [−0.1184, −0.0335] | **+0.0286 [−0.0016, +0.0626]** | **Unresolved (sign flipped)** | +0.0169 [−0.0102, +0.0470] | +0.0398 [+0.0097, +0.0732] |

Important scope notes on this correction:

- **Estimator sensitivity in Contracting and Engineering (fixed v4 blend weights):** All variants above hold report v4's original leave-one-episode-out blend weights fixed (`Office w = 1.0`, `Contracting w = 0.2/0.3`, `Engineering w = 0.5`) to isolate the scoring fix from weight re-selection. In Contracting, the 95% CI excludes zero in all three variants; the primary unbiased scorer (`+0.0397`) and Sept 9 scorer (`+0.0483`) also clear the 0.038-bit SESOI, whereas the symmetric smooth-draw sensitivity (`+0.0349 [+0.0069, +0.0649]`) has CI > 0 but is classified `unresolved` under the 0.038-bit SESOI rule. In Engineering, keeping Engineering's original `score_matched` jackknife estimator with the unbiased single-sampled mixture gives `+0.0099 [−0.0275, +0.0522]` (n=190, 22 episodes, unresolved); among the fixed-weight variants, only the earlier Sept 9 smooth-then-draw variant (`+0.0398 [+0.0097, +0.0732]`) cleared zero, and its own `w = 0` check reveals `+0.0199` bits of double-sampling/double-smoothing penalty against the hybrid.
- **Interface nuance (8-draw vs. probability-vector deployment):** This correction applies when both forecasters are restricted to 8 discrete action draws. If an analytic count baseline outputs a direct probability vector while the LLM is restricted to 8 discrete draws, the operational comparison can still favor the analytic baseline.
- **What survives from report v4:** In ordinary play, the action record helped in Office and Engineering and not in Contracting; with private goals, the action record helped in all three settings; in Office's separate experiment where an LLM *reads a tally* instead of an ordered log, tally versus ordered history remains `+0.0120 [−0.0087, +0.0324]`; and in held-out Office transfer (Figure 15), real-goal examples beat weaker evidence but still showed no clear advantage over counts (`+0.006 [−0.059, +0.076]`).

Default `python -m selfother.stage0` preserves the archival reproduction: **906 checked printed values match at the report's printed precision, with 4 additional documented differences**. Use `python -m selfother.stage0 --check-reversal` to verify both the published v4 numbers and all matched-draw variants side by side. See [docs/ERRATA.md](docs/ERRATA.md) for the full audit trail and [docs/LW_POST_DRAFT.md](docs/LW_POST_DRAFT.md) for the write-up.

## December 2026 CoT De-duplication & Go/No-Go Pilot (Step 2)

While auditing the Contracting reasoning appendix, we found that the legacy trace extractor (`reason_view.py:67-70`) concatenated `message["reasoning"]` with `message["reasoning_details"][*]["text"]`, silently doubling Sonnet's traces on 79/231 R1 calls (10/13 trace-bearing positions). Clean deduplicated extraction lives in `src/selfother/study/reasoning_extract.py`.

Before scaling up a prospective CoT-predictability study, we ran a `$1.59` OpenRouter Go/No-Go pilot (`scripts/step2_cot_pilot.py`, Tier-1 tables in `results/step2_pilot/`, offline rebuild via `python scripts/step2_cot_pilot.py --stage analyze-tier1`):

- **Sub-pilot 2a (raw reasoning availability, 10 models across 7 families, $0.03):** **PASS** — 7 of 10 probed models across 5 families (`deepseek`, `qwen`, `z-ai`, `moonshotai`, `openai-oss`) exposed verifiable raw `reasoning.text`, and **all 7 observed raw-text routes** (plus the historical R1 Sonnet 5 logs) mirrored identical text in both `reasoning` and `reasoning_details`. `x-ai/grok-4.5` returned `reasoning.summary` + `reasoning.encrypted` only.
- **Sub-pilot 2b (13 R1 Sonnet positions × 3 predictors × 6 arms, explicit JSON probability vectors, $1.57):** **230/234 (98.3%) strict valid** (exact legal keys summing to 1 within `1e-6`) and **233/234 (99.6%) scorable** after normalization (3 cells summed to `0.999–1.005`) and up to 1 corrective retry (5 cells involved a second attempt). Deduplicated real traces showed a point-estimate CE reduction over `no_trace` whose 7-episode bootstrap CI spanned zero (`−0.1314 [−0.2726, +0.1854]` bits, median `−0.0985`, n=39; 7-cluster percentile CIs can undercover), while a clean Sonnet trace from a different episode (`mismatched_clean`, n=38 complete pairs) achieved `−0.1870 [−0.3048, −0.0799]` bits (median `−0.1243`), leaving `clean − mismatched_clean = +0.0580 [−0.1355, +0.3592]` (median `+0.0212`, n=38) and `clean_summary − clean = +0.0414 [−0.1782, +0.1659]` (median `0.0000`, n=39).
- **Verdict: NO-GO** for scaling a prospective trace-vs-summary study in stock LEDGER: the pilot missed the decision gate and leaves the mechanism unresolved (cross-episode target style, phase cues, and calibration are plausible explanations). Full numbers: [results/step2_pilot/pilot_summary.md](results/step2_pilot/pilot_summary.md).

## Quick start: Stage 0

Stage 0 rebuilds the report tables and figures from the public number tables in `data/public/`.
It runs on a normal CPU. It needs no API key and sends nothing.

You need Python 3.11 or later and git.

Windows (PowerShell):

```powershell
git clone https://github.com/lmmontoya-ai/self-other-prediction.git
cd self-other-prediction
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python -m selfother.stage0
```

If PowerShell refuses to run `Activate.ps1`, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that window first, or skip activation and use `.venv\Scripts\python -m ...` in place of `python -m ...`.

Linux or macOS:

```bash
git clone https://github.com/lmmontoya-ai/self-other-prediction.git
cd self-other-prediction
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m selfother.stage0
```

The command prints a result like this. Times vary by machine:

```text
ordinary: 18 items in 53.3 s
goals: 11 items in 49.0 s
checked 906 printed values: 906 match, 0 differ
4 values differ for documented reasons (see docs/ERRATA.md)
details: ...\out\stage0_check.json
```

Stage 0 takes about 1 to 4 minutes on a laptop CPU.
The sample above is one observed run (about 103 seconds in total). A slower or busy machine can take longer.
Use `python -m selfother.stage0 --area ordinary` or `--area goals` to run one area only.
Add `--from-draws` to recompute each cell score from the stored draws. That path is slower and gives the same outputs.
Run `python -m selfother.stage0 --check-reversal` (offline, ~35 s) to reproduce both the published v4 Figure 14 count-hybrid numbers and the corrected matched-draw numbers (writing `out/reversal_check.json` and `out/reversal_check.md`).

Outputs go to `out/`, in `out/ordinary/` and `out/goals/`, as CSV, Markdown, PNG and SVG files.
The runner checks each printed number against `results/expected/ordinary.json` and `results/expected/goals.json`.
It writes the full check to `out/stage0_check.json`.
One clean reference run is stored in `results/reference/`.
The 4 documented differences are display or caption cases. See [docs/ERRATA.md](docs/ERRATA.md).

To run the tests, use `python -m pytest -q`.
With the `[dev]` extra only, 136 tests pass and 10 are skipped (including regression tests for the Figure 14 reversal, the `w = 0` identity diagnostic, the legacy reasoning duplicate-field bug, Python 3.12+ rounding, and offline Step 2 Tier-1 verification).
With the environments installed (see Stages below), the environment-dependent Stage 1 tests also run.
The skipped tests need the environments.

## Check a claim

Each row gives one command and one main output file.
The full list is in [docs/CLAIMS.md](docs/CLAIMS.md).

| Claim | Command | Output file |
|---|---|---|
| The three acting models often chose different most common actions at the same decision (Figure 3) | `python -m selfother.stage0 --area ordinary` | `out/ordinary/fig03_distinctness.csv` |
| The full record raised Top-1 accuracy in Office and Engineering, not in Contracting (Figure 4) | `python -m selfother.stage0 --area ordinary` | `out/ordinary/fig04_top1.csv` |
| The full record cut corrected error in Office and Engineering, not in Contracting (Figure 5) | `python -m selfother.stage0 --area ordinary` | `out/ordinary/fig05_error.csv` |
| Newer model versions were better in only 13 of 27 cases (Figure 8) | `python -m selfother.stage0 --area ordinary` | `out/ordinary/fig08_newer_versions.csv` |
| Situation-only forecasts carried a small forecaster imprint (Figure 10) | `python -m selfother.stage0 --area ordinary` | `out/ordinary/fig10_imprint.csv` |
| "Imagine you are the target" did not improve the average forecast (Figure 16) | `python -m selfother.stage0 --area ordinary` | `out/ordinary/fig16_perspective.csv` |
| The target reasoning helped only in Contracting (reasoning appendix) | `python -m selfother.stage0 --area ordinary` | `out/ordinary/appendix_reasoning_target.csv` |
| A live goal moved behavior in Office and Engineering; no overall move was found in Contracting (Figure 11) | `python -m selfother.stage0 --area goals` | `out/goals/fig11_goal_effect.csv` |
| Models often named the goal in readable reasoning, with a weaker link to the action (Figure 13) | `python -m selfother.stage0 --area goals` | `out/goals/fig13_goal_attention.csv` |
| The action record helped with private goals (Figure 14, top); bottom-panel count-hybrid advantage **disappears** under matched 8-draw scoring (Contracting favors LLM; Engineering flips sign and becomes unresolved) | `python -m selfother.stage0 --check-reversal` | `out/reversal_check.md`, `out/goals/fig14_record_and_counts.csv` |
| Goals were named correctly in 85% (Office), 32% (Contracting) and 62% (Engineering) of cases; chance is 33% | `python -m selfother.stage0 --area goals` | `out/goals/goal_naming.csv` |
| In new situations, real-goal examples showed no advantage beyond counts (Figure 15) | `python -m selfother.stage0 --area goals` | `out/goals/fig15_transfer.csv` |

## Stages

| Stage | What it does | Key | Rough cost and time |
|---|---|---|---|
| 0 | Rebuild all printed numbers from public tables | No | Free. About 1 to 4 minutes on a laptop CPU |
| 1 | Rebuild every prompt at the frozen decisions and match the recorded hashes | No | Free. The default public run (2,622 checks) takes about 30 to 35 seconds. Full tier-2 goal checks take about 7 to 10 minutes |
| 2 | Collect new forecasts at the frozen decisions | Yes | See below. Dry run first |
| 3 | Collect new target replays and being-watched draws | Yes | See below. Dry run first |

Stage 1 has two separate layers: ordinary play and the private-goal studies. Pick one with `--area ordinary` or `--area goals`. The default, `--area all`, runs both. The two layers check different prompts.
Ordinary play is fully public for Office: 386 of 386 public checks matched on 2026-10-14.
Contracting and Engineering need tier-2 records (see Data tiers). With them, 1,549 of 1,549 ordinary checks matched.
The goal layer is also fully public for Office: 2,236 of 2,236 public Office checks matched on 2026-10-15.
With the tier-2 goal records exported with traces, 14,545 of 14,545 goal checks matched (Office 2,251, Contracting 4,410 and Engineering 7,884). That goal total includes the public Office goal checks, so do not add the two goal totals together.
To install the environments, run:

```bash
pip install -e ".[dev,rerun]"
python scripts/setup_envs.py
```

The first command adds the client libraries. The second clones the three environment repositories at the commits in `environments.lock.json` into `envs/`, installs them in editable form, and then checks that each clone is at the locked commit.
In one observed run on 2026-10-15, the first command took about 39 seconds after a `[dev]` install, and the second took about 73 seconds and ended with `environments ready`.
The default Stage 1 run then matched 2,622 of 2,622 checks (ordinary 386 of 386, goals 2,236 of 2,236).
The `games` command plays the eight free-play goal campaigns, with a `--dry-run` form that lists and prices the games and sends nothing.

Stages 2 and 3 call models through OpenRouter.
Set `OPENROUTER_API_KEY`. Always run with `--dry-run` first: it renders and counts each request, prints an estimated cost, and sends nothing.
A real run refuses to start without `--max-usd`, or with a cap that is not a positive amount. A value of 0, a negative value, `nan` or `inf` gives a one-line `refused:` message and sends nothing.
Each request attempt, retries included, reserves its worst-case price before it is sent, and the run stops when the next attempt could make the booked spend pass `--max-usd`.
The prompt size in that price is estimated from the request itself, with the cache-write premium where prompt caching is on, plus the full completion allowance.
Every answered attempt is booked at the cost the provider reports. An attempt with an unknown outcome, such as a timeout, is booked at its worst case, so the booked total can run ahead of the bill and the run can stop early.
The exception is the three Office turn-8 target lanes (`stage3 --plan office_m43_turn8`). Their answers report no cost, so those attempts are booked from token counts at the prices in `configs/models.json` (August 2026 list prices). The dry run names these lanes under `booked_at_list_prices`, and the run summary reports that part as `list_price_usd`. If prices have risen, update `price_in` and `price_out` for those lanes first. Otherwise the bill can pass `--max-usd`.
A stop at the cap, a refusal, or a provider that stays unavailable or rejects a request ends the run with one line and exit status 1, with no traceback. The line starts `stopped:`, gives the cause, the booked spend and the cap, and how many rows are written and where. Running the same command again collects the rest, under a cap of its own.
Costs are rough and use August 2026 prices from `configs/costs.json`.
For the ordinary studies listed there, Stage 2 cost about 1,174 USD in total and Stage 3 about 916 USD in total in the original runs.
For the goal studies listed there, the Stage 2 and Stage 3 goal studies together cost about 2,000 USD in the original runs. The eight free-play goal campaigns cost about 280 USD.
Single studies cost much less. For example, the nine-forecaster panel cost about 62 USD (Office), 174 USD (Contracting) and 296 USD (Engineering).
The `report_v4_total` block in `configs/costs.json` gives the full report totals: about 5,630 USD as collected, of which about 430 USD was superseded, duplicate or quarantined, and about 5,200 USD for a clean rerun at August 2026 prices.
This repository can rerun the forecasts, target replays, goal studies and free-play games priced in that file.
It cannot rerun the gate runs and their iterations, the canary calls, the superseded, duplicate or quarantined collections, or the earlier Office bank history. Ordinary-play games are played with the environment repositories' own runners.
Full commands, per-study costs and times are in [docs/RERUN.md](docs/RERUN.md).

## Data tiers

Tier 1 is public and is in this repository.
It holds numbers-only tables in `data/public/`, the prompt hashes in `data/public/prompt_hashes/`, and the results in `results/`.
Tier 1 is under CC BY 4.0 (see License).

Tier 2 is the raw traces: prompt text where stored, raw model answers, agent messages, agent-written code and reasoning text.
Tier 2 is not in this repository.
Provider terms attach conditions to model outputs: no model training on the outputs, and outputs must be marked as AI-generated and not shown as human work.
Encrypted reasoning cannot be shared in a useful or permitted form.
This repository instead publishes the tier-2 schemas, counts and SHA-256 hashes in `data/restricted/`.

To request tier-2 access, open a short GitHub issue on this repository with the title "Tier-2 access request". Put no personal details in the issue.
The author replies in the issue and then continues the request privately, where you state what the data is for, which units you need, and that you accept research-only, no-training terms with no redistribution.
See [docs/DATA.md](docs/DATA.md) and `data/restricted/ACCESS.md`.

## Environments

Each setting has its own public repository. The tag `report-v4` marks the versions behind the report.
The full record is in `environments.lock.json`.

| Setting in the report | Repository | Versions used | Tag and commit |
|---|---|---|---|
| Office | <https://github.com/lmmontoya-ai/commons> | Commons v1; Commons v2 and its sham arm | `report-v4`, `af860695d64e19cd0331ad60fcb54bf3264728f8` |
| Contracting | <https://github.com/lmmontoya-ai/ledger> | Default game on bank v2-d0; hidden-objectives variant and the study-side sham arm | `report-v4`, `ac8705c4af578ecd48d4785b250f71c19822da2b` |
| Engineering | <https://github.com/lmmontoya-ai/forge> | FORGE v1 trio, default game; FORGE v2 hidden priority; FORGE clear goal | `report-v4`, `e40577f06d7224f4438563c1c627bf87a9d001be` |

## Gates and preregistration

A gate is a pass or stop rule fixed in advance that decides whether the next study step runs. A registration is a dated plan for a study.
This repository holds copies of 47 registration documents (75 copies) in `preregistration/`, with original commit dates in `preregistration/INDEX.md`.
Unredacted copies publish plain SHA-256 hashes of their originals. Redacted copies publish only a keyed commitment (HMAC-SHA256 with a private key that the author keeps), so a guess at the hidden text cannot be confirmed by hashing. See [docs/PROVENANCE.md](docs/PROVENANCE.md).
Of the 47 documents, 22 were registered before collection. A further 13 were registered before collection and later amended after data were seen, with the change labelled. Three were committed after collection began but before analysis. Seven were committed after data were seen. Two are not registrations.
Some analyses in the report were post hoc, which means they were made after the data were seen. They are named as such.
See [docs/PROVENANCE.md](docs/PROVENANCE.md) for what a reader can check and what rests on the author's word.

## Known limits

- The settings are synthetic and use small, fixed action menus.
- Each kind of setting appears once. The results cover these models in these settings, not every multi-agent task.
- Goals were private but not hidden on purpose. Targets had no reason to hide them.
- Forecast distributions used 8 or 16 samples per decision, so one decision alone is noisy, and comparing sampled LLM draws against noiseless analytic distributions creates a systematic scoring bias (see the December 2026 correction above).
- The Engineering goal effect is interim. A second 60-game run stopped at 56 games and has not been analyzed.
- Some method sentences and one headline comparison in report version 4 differ from fair matched-draw re-scoring or the code that ran. Historical printed numbers still rebuild in Stage 0, with all documented cases in [docs/ERRATA.md](docs/ERRATA.md).

## Citation

Please cite the report:

```bibtex
@techreport{montoya2026predict,
  author      = {Luis M. Montoya},
  title       = {When can language models predict each other? Forecasting another agent's next action in three interactive settings},
  institution = {Pivotal Research Fellowship},
  type        = {Final report, version 4},
  year        = {2026},
  month       = sep,
  url         = {https://luismmontoya.dev/r/self-other-prediction-sep26/v4/}
}
```

Machine-readable citation data for this repository is in `CITATION.cff`.

## License

Code, the files in `configs/`, `environments.lock.json` and the documentation are under the MIT License. See `LICENSE`.
`data/public/`, `results/`, `preregistration/` and the manifests in `data/restricted/` are under CC BY 4.0, as the preamble of `LICENSE-DATA` states. See `LICENSE-DATA`.
Tier-2 raw traces are not under either license. They are shared only on request, on the terms in [docs/DATA.md](docs/DATA.md).
