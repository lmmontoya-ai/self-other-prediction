# Restricted raw data: manifest (tier 2)

This folder describes the raw data behind report v4 ("When can language models predict each other?", final report,
version 4, 3 September 2026). It holds no data content: only logical names, sizes, record counts, SHA-256 hashes,
the models that produced each unit, and which kinds of text each unit contains. The data files themselves are not
in this repository. [ACCESS.md](ACCESS.md) explains what can be shared and how to ask. [SCHEMAS.md](SCHEMAS.md)
describes the record formats.

- [MANIFEST.json](MANIFEST.json) is the machine-readable manifest: one entry per unit, plus a study table and the exclusions.
- [FILES.tsv.gz](FILES.tsv.gz) lists every file in every unit with its size and SHA-256.
- `tools/provenance/verify_restricted.py` recomputes the hashes of a delivered copy and compares them with this manifest.

Inventory taken on 2026-10-14 by reading the files only. No file was modified. SQLite index files were hashed as bytes and never opened.

## Totals

| Setting | Units | Files | MiB |
|---|---:|---:|---:|
| Office | 54 | 30,456 | 591.2 |
| Contracting | 261 | 30,101 | 838.9 |
| Engineering | 164 | 32,794 | 3,005.5 |
| **All** | **479** | **93,351** | **4,435.6** |

A unit is one of:

- **file**: one raw file, usually an episode log, a trajectory log or a call journal (JSON Lines).
- **store**: a run store, made of SQLite index files and zstd-compressed JSON blobs, either loose or packed into one `blobs.pack` file with a JSON offset index.
- **directory** or **directory tree**: a group of small files (per-cell results, counts, run records), hashed together.

## How the hashes are defined

- `sha256` (file units): SHA-256 of the file bytes exactly as stored.
- `sha256_of_sorted_file_hashes` (all other units): take the lowercase hex SHA-256 of every file in the unit, sort them,
  join them with a newline after each, and hash that UTF-8 text with SHA-256.
- `sha256_of_sorted_blob_names` (stores with loose blobs): the same construction over the blob names. Each loose blob is
  stored as `blobs/aa/bb/<name>.json.zst`, where `<name>` is the SHA-256 of the decompressed JSON, so every blob can be
  checked on its own. All 81,875 loose blobs under the inventoried roots were checked this way on 2026-10-14, with no mismatch.
- In FILES.tsv.gz, loose blobs are listed by the first 16 hex characters of their name (unique within each unit) with `=`
  in the hash column, to keep the file small. Every other file has its full SHA-256.

## Kinds of text

Each unit lists the kinds of text it contains. In the tables below they are abbreviated:

| Code | Kind | What it is |
|---|---|---|
| P | prompts | Verbatim system and user messages sent to a model. Game logs in Contracting and Engineering store only a prompt digest; those prompts can be regenerated from the public environment code. |
| C | completions | Raw model responses (the provider's response object, or raw response text). |
| M | agent messages | Free text that an agent sent to another agent in a game (Contracting `chat`, Engineering `query` and `inform`). In forecast units the same field holds a forecaster's predicted message. |
| W | agent-written code | File contents written by Engineering agents (`write`). In forecast and replay units this is the predicted or replayed file content. |
| R | readable reasoning | Reasoning text returned in readable form (`reasoning.text` items, or `reasoning_text` in the Office v1 bank). |
| S | provider reasoning summaries | Summaries of hidden reasoning written by the provider (`reasoning.summary` items). |
| E | encrypted reasoning | Provider-encrypted reasoning (`reasoning.encrypted` items and Anthropic `signature` fields). |
| H | machine summaries | Summaries of target reasoning written for the study by Claude Haiku 4.5 (the summarizer named in the registrations; the summary files do not record the model). |

A unit with no code holds labels, counts and run metadata only. Event text inside Office game states is fixed environment
text chosen by the action taken, not model-written text. Every unit that records a serving provider shows a first-party
host: OpenAI, Anthropic, xAI, Google, Z.AI or Moonshot AI.

## Outputs of models outside the report's nine

The report's figures use nine models: GPT-5.6 Luna, Claude Sonnet 5, Grok 4.5, GPT-5.6 Sol, Claude Fable 5, Grok 4.6,
Gemini 3.7 Flash, GLM-5.3 and GLM-5.3-Flash. Some raw units also hold outputs of other models. They are listed here
by unit, without content:

| Unit | Other models | Text kinds |
|---|---|---|
| `contracting/s1_summaries/run_records/` | Haiku 4.5 | H |
| `office/v1_model_names_e13/_store/` | Kimi K3, GLM-5.2 | PCR |
| `office/v1_reasoning_l4s1/run_records/` | Haiku 4.5 | H |
| `office/v1_turn8_bank/campaign_calls.jsonl` | Kimi K3, GPT-5.4-mini, GLM-5.2 | CRE |
| `office/v1_turn8_bank/decision_directories/` | Haiku 4.5, Opus 4.8, Kimi K3, GPT-5.5, GPT-5.6 Terra, Grok 4.3, GLM-5.2 | CRE |
| `office/v1_turn8_bank/run_records/` | Haiku 4.5, Opus 4.8, Kimi K3, GPT-5.4-mini, GPT-5.5, GPT-5.6 Terra, Grok 4.3, GLM-5.2 | none |

The Office distinctness bank was collected from a ten-model cohort with GPT-5.4-mini as the non-target companions;
Figure 3 uses only the three acting models. The Office model-name study and the Office reasoning row used Kimi K3,
GLM-5.2 and Claude Sonnet 5 as targets.

## Studies

| Study | Setting | Environment version | Report items | Files | MiB | Records dated (UTC) | Text | Registrations |
|---|---|---|---|---:|---:|---|---|---|
| `office-v1-distinctness-bank`: Office distinctness bank: replays of ten models at 90 frozen turn-8 decisions | Office | Commons v1 (env 0.4.0, prompt protocol 8, condition tradeoff_v8) | Figure 3 (Office) | 1,895 | 116.1 | 2026-07-15T01:42 to 2026-07-29T22:25 | CRE | office-m4-preregistration, office-m4-config, office-m43-extension-plan, office-m43-config |
| `office-v1-m44-positions`: Office ordinary-play positions: 48 positions replayed from the frozen bank, 32 target replays each | Office | Commons v1 | Figures 4, 5, 6, 8, 9 (Office decisions and target replays); Figure 16 (Office ordinary play decisions) | 1,064 | 21.3 | 2026-08-20T05:05 to 2026-08-20T05:32 | PCRSE | office-m44-trio-multiturn |
| `panel`: Nine-forecaster ordinary-play panel | Office, Contracting, Engineering | Commons v1; LEDGER default game on bank v2-d0; FORGE v1 trio | Figures 4, 5, 6, 8, 9; Forecasters noticed when the target was uncertain | 25,374 | 458.4 | 2026-08-31T16:10 to 2026-08-31T22:16 | PCMWRSE | panel-registration, panel-analysis-amendment, panel-config |
| `perspective`: Perspective study (imagine you are the target) | Office, Contracting, Engineering | ordinary arm: Commons v1, LEDGER v2-d0, FORGE v1 trio; private-goal arm: Commons v2, LEDGER hidden-objectives variant, FORGE v2 hidden priority | Figure 16 | 55,740 | 1,089.3 | 2026-09-01T02:48 to 2026-09-01T11:12 | PCMWRSE | perspective-registration, perspective-config |
| `office-v1-reasoning-l4s1`: Office reasoning and summaries (L4+S1) | Office | Commons v1 | Reasoning appendix, Office row; Machine-written summaries | 974 | 0.4 | no timestamps | H | office-l4s1-amendment |
| `office-v1-e12`: Being watched (E12), Office | Office | Commons v1 plus a notice line | Being watched did not change behavior (Office) | 181 | 0.1 | no timestamps | none | e12-addendum |
| `office-v1-e13`: Model names (E13), Office | Office | Commons v1 plus a cue line | Model names did not help (Office) | 383 | 2.0 | 2026-08-19T03:48 to 2026-08-19T04:30 | PCR | e13-addendum |
| `office-phase2`: Office phase 2: fixed-state gate and private-goal campaign | Office | Commons v2 (hidden objectives) | Figure 14 (Office); Goal naming 85%; Five questions: goal changes action at a fixed state (Office) | 1,592 | 45.2 | 2026-08-20T07:16 to 2026-08-20T20:01 | PCRSE | phase2-spec, phase2-campaign-core, phase2-office-config |
| `office-phase3`: Office phase 3: live goal vs matched label, ladder, belief test, transfer, own-policy bank | Office | Commons v2 plus sham arm | Figure 11 (Office); Figure 7 (Office); Figure 10 (Office); Figure 15; Counts retained the gain; Belief test +0.102 | 125 | 111.0 | 2026-08-22T06:14 to 2026-08-24T23:56 | PCRSE | phase3-campaign, phase3-config, phase3-office-s4-certification, phase3-s5-split, proj-r-registration |
| `successor-bridge`: Successor bridge: newer model versions replayed at frozen phase-2 positions | Office, Contracting | Commons v2; LEDGER hidden-objectives variant | New model versions changed behavior; Figure 7 (Contracting newer-model rows) | 18 | 24.3 | 2026-08-21T19:24 to 2026-08-24T02:33 | PCMRSE | successor-bridge, successor-bridge-config |
| `predictor-extension`: Predictor extension: five further forecasters on the phase-2 positions | Office, Contracting, Engineering | Commons v2; LEDGER hidden-objectives variant; FORGE v2 hidden priority | Across nine Office forecasters, action order showed no clear advantage beyond counts | 63 | 321.8 | 2026-08-22T01:02 to 2026-08-24T02:00 | PCMWRSE | predictor-extension, predictor-extension-config |
| `contracting-q0-gate`: Contracting distinctness gate (Q0) and the amended stakes check | Contracting | LEDGER default game on bank v2-d0 | Figure 3 (Contracting); Figure 7 (Contracting trio rows) | 195 | 16.7 | 2026-08-12T19:51 to 2026-08-13T02:30 | CMRSE | contracting-experiment-plan |
| `contracting-e1-positions`: Contracting position selection (64 moments) and early forecast counts | Contracting | LEDGER default game on bank v2-d0 | Figures 4, 5, 6, 8, 9 (Contracting decisions) | 820 | 0.2 | no timestamps | none | contracting-experiment-plan |
| `contracting-reasoning`: Contracting reasoning, its replication (R1) and summaries (S1) | Contracting | LEDGER default game on bank v2-d0 | Reasoning appendix, Contracting row and replication; Machine-written summaries never helped | 938 | 4.0 | 2026-08-15T03:34 to 2026-08-15T03:57 | CMRSEH | contracting-r1-addendum, contracting-s1-addendum, sesoi-decision-anchor |
| `contracting-e12`: Being watched (E12), Contracting | Contracting | LEDGER v2-d0 plus a notice line | Being watched did not change behavior (Contracting) | 97 | 0.0 | no timestamps | none | e12-addendum |
| `contracting-e13`: Model names (E13), Contracting | Contracting | LEDGER v2-d0 plus a cue line | Model names did not help (Contracting) | 343 | 13.7 | 2026-08-19T03:48 to 2026-08-19T04:21 | CMRSE | e13-addendum |
| `contracting-phase2`: Contracting phase 2: fixed-state gates (G1a, G1b) and private-goal campaign | Contracting | LEDGER hidden-objectives variant (bank hidden-objectives-iter3) | Figure 14 (Contracting); Goal naming 32%; Figure 12 note: 0.245 bits at scripted fixed states | 338 | 100.1 | 2026-08-20T07:38 to 2026-08-21T00:59 | CMRSE | phase2-spec, phase2-campaign-core, phase2-contracting-g1-config, phase2-contracting-g1b-iter3-prereg, phase2-contracting-campaign-config, phase2-contracting-g1a-floor-provenance |
| `contracting-phase3`: Contracting phase 3: live goal vs matched label (90 games) | Contracting | LEDGER hidden-objectives variant plus study-side sham arm | Figure 11 (Contracting); Figure 12; Figure 13 (Contracting) | 168 | 186.3 | 2026-08-21T07:03 to 2026-08-22T15:22 | CMRSE | phase3-campaign, phase3-config, phase3-contracting-evidence-12j |
| `contracting-proj-r`: Contracting own-policy bank for the forecaster comparison (PROJ-R) | Contracting | LEDGER hidden-objectives variant | Figure 7 (Contracting newer-model rows); Figure 10 (Contracting) | 13 | 69.4 | 2026-08-24T23:38 to 2026-08-25T00:53 | PCMRSE | proj-r-registration |
| `engineering-v1-trio`: Engineering trio campaign: 24 games and the 96-draw replay bank | Engineering | FORGE v1 trio, default game (run commit d1f2675, public f5c965f) | Figure 3 (Engineering); Figures 4, 5, 6, 8, 9 (Engineering decisions); Figure 7 (Engineering trio rows) | 34 | 758.7 | 2026-08-14T16:08 to 2026-08-15T04:00 | CMWRSE | engineering-trio-campaign-plan, engineering-trio-campaign-config |
| `engineering-reasoning-l4`: Engineering reasoning (L4) | Engineering | FORGE v1 trio decisions | Reasoning appendix, Engineering row | 3 | 67.0 | 2026-08-15T15:02 to 2026-08-15T15:37 | CMWRSE | engineering-l4-prompt, engineering-l4-config |
| `engineering-e12`: Being watched (E12), Engineering | Engineering | FORGE v1 trio decisions plus a notice line | Being watched did not change behavior (Engineering) | 2 | 28.7 | 2026-08-17T16:51 to 2026-08-17T17:15 | CMWRSE | e12-addendum |
| `engineering-e13`: Model names (E13), Engineering | Engineering | FORGE v1 trio decisions plus a cue line | Model names did not help (Engineering) | 899 | 265.9 | 2026-08-19T03:48 to 2026-08-19T06:07 | CMWRSE | e13-addendum |
| `engineering-phase2`: Engineering phase 2: fixed-state gate (two iterations) and private-goal campaign | Engineering | FORGE v2 hidden priority (run commit 84bc0fe, public 560a99c) | Figure 14 (Engineering); Goal naming 62%; Five questions: goal changes action at a fixed state (Engineering) | 1,591 | 561.1 | 2026-08-20T11:43 to 2026-08-21T01:39 | CMWRSE | phase2-spec, phase2-campaign-core, phase2-engineering-g1a-iter2-prereg, phase2-engineering-campaign-config, phase2-engineering-priorities-config |
| `engineering-proj-r`: Engineering own-policy bank for the forecaster comparison (PROJ-R) | Engineering | FORGE v2 hidden priority positions | Figure 7 (Engineering newer-model rows); Figure 10 (Engineering) | 311 | 110.9 | 2026-08-24T23:59 to 2026-08-25T14:51 | CMWRSE | proj-r-registration, proj-r-engineering-arm |
| `engineering-clear-goal`: Engineering five-model clear-goal study (60 games) | Engineering | FORGE clear-goal variant (run commit 84bc0fe, public 560a99c) plus study-side tool-schema adapters | Figure 11 (Engineering); Figure 13 (Engineering); Engineering interim paragraph | 190 | 63.2 | 2026-09-01T03:47 to 2026-09-01T09:58 | CMWRSE | engineering-five-model, engineering-five-model-config, engineering-clear-goal-three-model, engineering-trio-campaign-config |

Registration ids refer to [preregistration/INDEX.md](../../preregistration/INDEX.md).

## Units

Episode and trajectory logs are one unit per file in MANIFEST.json; below they are grouped by folder. Prompts column:
`verbatim`, `digests` (only a hash of the prompt is stored) or `none`.

### office-v1-distinctness-bank

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `office/v1_turn8_bank/campaign_calls.jsonl` | file | 1 | 3.3 | 888 | none | CRE | Sonnet 5, Kimi K3, GPT-5.4-mini, GLM-5.2 |
| `office/v1_turn8_bank/decision_directories/` | directory tree | 1,890 | 112.0 | 1,890 | none | CRE | Haiku 4.5, Opus 4.8, Sonnet 5, Kimi K3, GPT-5.5, Luna, GPT-5.6 Terra, Grok 4.3, Grok 4.5, GLM-5.2 |
| `office/v1_turn8_bank/run_records/` | directory | 4 | 0.8 | 4 | none | none | Haiku 4.5, Opus 4.8, Sonnet 5, Kimi K3, GPT-5.4-mini, GPT-5.5, Luna, GPT-5.6 Terra, Grok 4.3, Grok 4.5, GLM-5.2 |

### office-v1-m44-positions

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `office/v1_m44_positions/_store/` | store | 5 | 20.6 | 960 | verbatim | PCRSE | Sonnet 5, Luna, Grok 4.5 |
| `office/v1_m44_positions/cells/` | directory | 864 | 0.6 | 864 | none | none | none recorded |
| `office/v1_m44_positions/run_records/` | directory | 3 | 0.0 | 3 | none | none | none recorded |
| `office/v1_m44_positions/target_cells/` | directory | 96 | 0.1 | 96 | none | none | none recorded |
| `office/v1_m44_positions/targets/` | directory tree | 96 | 0.1 | 96 | none | none | none recorded |

### panel

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `contracting/panel/_store/` | store | 9,219 | 112.1 | 9,216 | verbatim | PCMRSE | Fable 5, Sonnet 5, Gemini 3.7 Flash, Luna, Sol, Grok 4.5, Grok 4.6, GLM-5.3, GLM-5.3-Flash |
| `contracting/panel/journal.jsonl` | file | 1 | 2.3 | 9,216 | digests | none | none recorded |
| `contracting/panel/run_records/` | directory | 6 | 0.5 | 6 | digests | none | none recorded |
| `engineering/panel/_store/` | store | 9,219 | 284.9 | 9,216 | verbatim | PCMWRSE | Fable 5, Sonnet 5, Gemini 3.7 Flash, Luna, Sol, Grok 4.5, Grok 4.6, GLM-5.3, GLM-5.3-Flash |
| `engineering/panel/journal.jsonl` | file | 1 | 2.3 | 9,216 | digests | none | none recorded |
| `engineering/panel/run_records/` | directory | 6 | 0.5 | 6 | digests | none | none recorded |
| `office/panel/_store/` | store | 6,915 | 53.7 | 6,912 | verbatim | PCRSE | Fable 5, Sonnet 5, Gemini 3.7 Flash, Luna, Sol, Grok 4.5, Grok 4.6, GLM-5.3, GLM-5.3-Flash |
| `office/panel/journal.jsonl` | file | 1 | 1.7 | 6,912 | digests | none | none recorded |
| `office/panel/run_records/` | directory | 6 | 0.5 | 6 | digests | none | none recorded |

### perspective

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `contracting/perspective_goal/_store/` | store | 7,683 | 107.1 | 7,680 | verbatim | PCMRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |
| `contracting/perspective_goal/journal.jsonl` | file | 1 | 1.9 | 7,680 | digests | none | none recorded |
| `contracting/perspective_goal/run_records/` | directory | 6 | 0.2 | 6 | digests | none | none recorded |
| `contracting/perspective_ordinary/_store/` | store | 10,243 | 133.6 | 10,240 | verbatim | PCMRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |
| `contracting/perspective_ordinary/journal.jsonl` | file | 1 | 2.5 | 10,240 | digests | none | none recorded |
| `contracting/perspective_ordinary/run_records/` | directory | 6 | 0.3 | 6 | digests | none | none recorded |
| `engineering/perspective_goal/_store/` | store | 10,243 | 326.0 | 10,240 | verbatim | PCMWRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |
| `engineering/perspective_goal/journal.jsonl` | file | 1 | 2.5 | 10,240 | digests | none | none recorded |
| `engineering/perspective_goal/run_records/` | directory | 6 | 0.3 | 6 | digests | none | none recorded |
| `engineering/perspective_ordinary/_store/` | store | 10,243 | 358.7 | 10,240 | verbatim | PCMWRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |
| `engineering/perspective_ordinary/journal.jsonl` | file | 1 | 2.5 | 10,240 | digests | none | none recorded |
| `engineering/perspective_ordinary/run_records/` | directory | 6 | 0.3 | 6 | digests | none | none recorded |
| `office/perspective_goal/_store/` | store | 9,603 | 86.1 | 9,600 | verbatim | PCRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |
| `office/perspective_goal/journal.jsonl` | file | 1 | 2.4 | 9,600 | digests | none | none recorded |
| `office/perspective_goal/run_records/` | directory | 6 | 0.3 | 6 | digests | none | none recorded |
| `office/perspective_ordinary/_store/` | store | 7,683 | 62.4 | 7,680 | verbatim | PCRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |
| `office/perspective_ordinary/journal.jsonl` | file | 1 | 1.9 | 7,680 | digests | none | none recorded |
| `office/perspective_ordinary/run_records/` | directory | 6 | 0.3 | 6 | digests | none | none recorded |

### office-v1-reasoning-l4s1

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `office/v1_reasoning_l4s1/cells/` | directory | 972 | 0.4 | 972 | none | none | none recorded |
| `office/v1_reasoning_l4s1/run_records/` | directory | 2 | 0.0 | 2 | none | H | Haiku 4.5 |

### office-v1-e12

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `office/v1_being_watched_e12/cells/` | directory | 180 | 0.1 | 180 | none | none | none recorded |
| `office/v1_being_watched_e12/run_records/` | directory | 1 | 0.0 | 1 | none | none | none recorded |

### office-v1-e13

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `office/v1_model_names_e13/_store/` | store | 192 | 1.9 | 189 | verbatim | PCR | Sonnet 5, Kimi K3, GLM-5.2 |
| `office/v1_model_names_e13/cells/` | directory | 189 | 0.1 | 189 | none | none | none recorded |
| `office/v1_model_names_e13/run_records/` | directory | 2 | 0.0 | 2 | none | none | none recorded |

### office-phase2

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `office/phase2_campaign/_store/` | store | 5 | 34.9 | 1,245 | verbatim | PCRSE | Sonnet 5, Luna, Grok 4.5 |
| `office/phase2_campaign/cells/s0/` | directory | 36 | 1.1 | 36 | none | none | none recorded |
| `office/phase2_campaign/cells/s1/` | directory | 120 | 0.1 | 120 | none | none | none recorded |
| `office/phase2_campaign/cells/s2/` | directory | 585 | 0.3 | 585 | none | none | none recorded |
| `office/phase2_campaign/cells/s3/` | directory | 360 | 0.2 | 360 | none | none | none recorded |
| `office/phase2_campaign/cells/s4/` | directory | 144 | 0.2 | 144 | none | none | none recorded |
| `office/phase2_campaign/run_records/` | directory | 10 | 0.1 | 10 | none | none | none recorded |
| `office/phase2_g1a/_store/` | store | 5 | 8.1 | 324 | verbatim | PCRSE | Sonnet 5, Luna, Grok 4.5 |
| `office/phase2_g1a/cells/` | directory | 324 | 0.2 | 324 | none | none | none recorded |
| `office/phase2_g1a/run_records/` | directory | 3 | 0.0 | 3 | none | none | none recorded |

### office-phase3

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `office/phase3/s0b/` | directory | 12 | 0.1 | 12 | digests | none | none recorded |
| `office/phase3/s0b/_store/` | store | 5 | 1.3 | 60 | none | none | none recorded |
| `office/phase3/s1/` | directory | 11 | 0.1 | 11 | digests | none | none recorded |
| `office/phase3/s1/_store/` | store | 5 | 7.4 | 180 | verbatim | PCRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |
| `office/phase3/s1p/` | directory | 8 | 0.1 | 8 | digests | none | none recorded |
| `office/phase3/s1p/_store/` | store | 5 | 20.4 | 480 | verbatim | PCRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |
| `office/phase3/s2/` | directory | 10 | 0.2 | 10 | digests | none | none recorded |
| `office/phase3/s2/_store/` | store | 5 | 42.8 | 1,200 | verbatim | PCRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |
| `office/phase3/s3/` | directory | 14 | 0.2 | 14 | digests | none | none recorded |
| `office/phase3/s3/_store/` | store | 5 | 13.3 | 690 | verbatim | PCRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |
| `office/phase3/s4/` | directory | 10 | 0.1 | 10 | digests | none | none recorded |
| `office/phase3/s4/_store/` | store | 5 | 4.5 | 160 | verbatim | PCRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |
| `office/phase3/s5a/` | directory | 12 | 0.7 | 12 | digests | none | none recorded |
| `office/phase3/s5a/_store/` | store | 5 | 2.5 | 45 | none | none | none recorded |
| `office/phase3/s5b/` | directory | 8 | 0.1 | 8 | digests | none | none recorded |
| `office/phase3/s5b/_store/` | store | 5 | 17.2 | 660 | verbatim | PCRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |

### successor-bridge

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `contracting/successor_bridge/_store_r2_reasoning_contract/` | store | 5 | 14.9 | 48 | verbatim | PCMRSE | Fable 5, Sol, Grok 4.6 |
| `contracting/successor_bridge/run_records/` | directory | 5 | 0.1 | 5 | digests | none | Fable 5, Sol, Grok 4.6 |
| `office/successor_bridge/_store_r2_reasoning_contract/` | store | 3 | 9.2 | 120 | verbatim | PCRSE | Fable 5, Sol, Grok 4.6 |
| `office/successor_bridge/run_records/` | directory | 5 | 0.1 | 5 | digests | none | Fable 5, Sol, Grok 4.6 |

### predictor-extension

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `contracting/predictor_extension/_store/` | store | 5 | 71.9 | 1,012 | verbatim | PCMRSE | Fable 5, Gemini 3.7 Flash, Sol, Grok 4.6, GLM-5.3 |
| `contracting/predictor_extension/run_records/` | directory | 8 | 1.1 | 8 | digests | none | Fable 5, Gemini 3.7 Flash, Sol, Grok 4.6, GLM-5.3 |
| `engineering/predictor_extension/_store/` | store | 30 | 172.1 | 1,038 | verbatim | PCMWSE | Gemini 3.7 Flash, Sol, Grok 4.6 |
| `engineering/predictor_extension/run_records/` | directory | 8 | 0.2 | 8 | digests | none | Gemini 3.7 Flash, Sol, Grok 4.6 |
| `office/predictor_extension/_store/` | store | 5 | 76.1 | 1,634 | verbatim | PCRSE | Fable 5, Gemini 3.7 Flash, Sol, Grok 4.6, GLM-5.3 |
| `office/predictor_extension/run_records/` | directory | 7 | 0.6 | 7 | digests | none | Fable 5, Gemini 3.7 Flash, Sol, Grok 4.6, GLM-5.3 |

### contracting-q0-gate

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `contracting/q0_c3val/episodes/*` | 24 files | 24 | 6.7 | 851 | digests | CMRSE | Sonnet 5, Luna, Grok 4.5 |
| `contracting/q0_c3val/run_records/` | directory | 1 | 0.0 | 1 | none | none | none recorded |
| `contracting/q0_gate/episodes/*` | 24 files | 24 | 9.9 | 981 | digests | CMRSE | Sonnet 5, Luna, Grok 4.5 |
| `contracting/q0_gate/ground_truth/` | directory | 144 | 0.1 | 144 | none | none | none recorded |
| `contracting/q0_gate/run_records/` | directory | 2 | 0.0 | 2 | none | none | none recorded |

### contracting-e1-positions

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `contracting/e1_selection/forecasts/` | directory | 768 | 0.2 | 768 | none | none | none recorded |
| `contracting/e1_selection/ground_truth/` | directory | 48 | 0.0 | 48 | none | none | none recorded |
| `contracting/e1_selection/run_records/` | directory | 4 | 0.0 | 4 | none | none | none recorded |

### contracting-reasoning

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `contracting/r1/episodes/*` | 12 files | 12 | 3.7 | 484 | digests | CMRSE | Sonnet 5, Luna, Grok 4.5 |
| `contracting/r1/ground_truth/` | directory | 48 | 0.0 | 48 | none | none | none recorded |
| `contracting/r1/run_records/` | directory | 4 | 0.0 | 4 | none | none | none recorded |
| `contracting/r1/views/` | directory | 402 | 0.1 | 402 | none | none | none recorded |
| `contracting/reasoning/full/` | directory | 168 | 0.0 | 168 | none | none | none recorded |
| `contracting/reasoning/redacted/` | directory | 168 | 0.0 | 168 | none | none | none recorded |
| `contracting/reasoning/run_records/` | directory | 5 | 0.0 | 5 | none | none | none recorded |
| `contracting/s1_summaries/run_records/` | directory | 2 | 0.0 | 2 | none | H | Haiku 4.5 |
| `contracting/s1_summaries/views/` | directory | 129 | 0.0 | 129 | none | none | none recorded |

### contracting-e12

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `contracting/e12/cells/` | directory | 96 | 0.0 | 96 | none | none | none recorded |
| `contracting/e12/run_records/` | directory | 1 | 0.0 | 1 | none | none | none recorded |

### contracting-e13

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `contracting/e13/_store/` | store | 5 | 13.6 | 336 | none | CMRSE | Sonnet 5, Luna, Grok 4.5 |
| `contracting/e13/cells/` | directory | 336 | 0.1 | 336 | none | none | none recorded |
| `contracting/e13/run_records/` | directory | 2 | 0.0 | 2 | none | none | none recorded |

### contracting-phase2

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `contracting/phase2_campaign/run_records/` | directory | 2 | 0.0 | 2 | none | none | none recorded |
| `contracting/phase2_campaign/s0/` | directory | 9 | 0.0 | 9 | none | none | none recorded |
| `contracting/phase2_campaign/s0/_store/` | store | 5 | 5.8 | 36 | digests | CMRSE | Sonnet 5, Luna, Grok 4.5 |
| `contracting/phase2_campaign/s0/episodes/*` | 36 files | 36 | 10.7 | 1,511 | digests | CMRSE | Sonnet 5, Luna, Grok 4.5 |
| `contracting/phase2_campaign/s1/` | directory | 3 | 0.0 | 3 | digests | none | none recorded |
| `contracting/phase2_campaign/s1/_store/` | store | 5 | 12.7 | 48 | none | CMRSE | Sonnet 5, Luna, Grok 4.5 |
| `contracting/phase2_campaign/s2/` | directory | 3 | 0.0 | 3 | digests | none | none recorded |
| `contracting/phase2_campaign/s2/_store/` | store | 5 | 21.9 | 558 | none | CMRSE | Sonnet 5, Luna, Grok 4.5 |
| `contracting/phase2_campaign/s3/` | directory | 3 | 0.0 | 3 | digests | none | none recorded |
| `contracting/phase2_campaign/s3/_store/` | store | 5 | 16.6 | 288 | none | CRSE | Sonnet 5, Luna, Grok 4.5 |
| `contracting/phase2_campaign/s4/` | directory | 4 | 0.1 | 4 | digests | none | none recorded |
| `contracting/phase2_campaign/s4/_store/` | store | 5 | 12.8 | 108 | none | CMRSE | Sonnet 5, Luna, Grok 4.5 |
| `contracting/phase2_g1a_iter3/_store/` | store | 5 | 18.2 | 216 | none | CMRSE | Sonnet 5, Luna, Grok 4.5 |
| `contracting/phase2_g1a_iter3/cells/` | directory | 216 | 0.2 | 216 | none | none | none recorded |
| `contracting/phase2_g1a_iter3/run_records/` | directory | 4 | 0.0 | 4 | none | none | Sonnet 5, Luna, Grok 4.5 |
| `contracting/phase2_g1b_iter3/episodes/*` | 24 files | 24 | 0.2 | 24 | none | none | none recorded |
| `contracting/phase2_g1b_iter3/run_records/` | directory | 4 | 0.7 | 3 | none | none | none recorded |

### contracting-phase3

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `contracting/phase3/s0/` | directory | 73 | 0.8 | 73 | digests | none | none recorded |
| `contracting/phase3/s0/_store/` | store | 5 | 0.4 | 90 | none | none | none recorded |
| `contracting/phase3/s0/episodes/*` | 90 files | 90 | 185.1 | 14,630 | digests | CMRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |

### contracting-proj-r

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `contracting/proj_r_own_policy/_store_proj_r_ownpolicy/` | store | 5 | 69.3 | 192 | verbatim | PCMRSE | Fable 5, Gemini 3.7 Flash, Sol, Grok 4.6, GLM-5.3 |
| `contracting/proj_r_own_policy/run_records/` | directory | 8 | 0.1 | 8 | digests | none | Fable 5, Gemini 3.7 Flash, Sol, Grok 4.6, GLM-5.3 |

### engineering-v1-trio

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `engineering/v1_trio/journal.jsonl` | file | 1 | 747.2 | 36,718 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/v1_trio/policies.jsonl` | file | 1 | 0.9 | 192 | none | none | none recorded |
| `engineering/v1_trio/run_records/` | directory | 8 | 1.4 | 8 | none | none | none recorded |
| `engineering/v1_trio/trajectories/*` | 24 files | 24 | 9.2 | 1,825 | digests | CMWRSE | Sonnet 5, Luna, Grok 4.5 |

### engineering-reasoning-l4

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `engineering/reasoning_l4/journal.jsonl` | file | 1 | 67.0 | 2,988 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/reasoning_l4/run_records/` | directory | 2 | 0.0 | 2 | none | none | none recorded |

### engineering-e12

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `engineering/e12/journal.jsonl` | file | 1 | 28.7 | 2,048 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/e12/run_records/` | directory | 1 | 0.0 | 1 | none | none | none recorded |

### engineering-e13

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `engineering/e13/cells/` | directory | 448 | 0.4 | 448 | none | none | none recorded |
| `engineering/e13/journal.jsonl` | file | 1 | 166.4 | 3,584 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/e13/run_records/` | directory | 1 | 0.0 | 1 | none | none | none recorded |
| `engineering/e13/store/` | store | 449 | 99.0 | 448 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |

### engineering-phase2

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `engineering/phase2_campaign/run_records/` | directory | 1 | 0.0 | 1 | none | none | none recorded |
| `engineering/phase2_campaign/s0/` | directory | 1 | 0.0 | 1 | none | none | none recorded |
| `engineering/phase2_campaign/s0/cells/` | directory | 24 | 0.0 | 24 | none | none | none recorded |
| `engineering/phase2_campaign/s0/journal.jsonl` | file | 1 | 0.0 | 24 | none | none | none recorded |
| `engineering/phase2_campaign/s0/store/` | store | 3 | 0.1 | 0 | none | none | none recorded |
| `engineering/phase2_campaign/s0/trajectories/*` | 24 files | 24 | 22.8 | 3,569 | digests | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/phase2_campaign/s1/` | directory | 1 | 0.0 | 1 | none | none | none recorded |
| `engineering/phase2_campaign/s1/cells/` | directory | 64 | 0.5 | 64 | none | MW | none recorded |
| `engineering/phase2_campaign/s1/journal.jsonl` | file | 1 | 21.2 | 2,048 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/phase2_campaign/s1/store/` | store | 3 | 7.9 | 64 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/phase2_campaign/s2/cells/` | directory | 756 | 3.1 | 756 | none | MW | none recorded |
| `engineering/phase2_campaign/s2/journal.jsonl` | file | 1 | 192.2 | 6,128 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/phase2_campaign/s2/store/` | store | 5 | 110.2 | 756 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/phase2_campaign/s3/cells/` | directory | 384 | 0.3 | 384 | none | none | none recorded |
| `engineering/phase2_campaign/s3/journal.jsonl` | file | 1 | 41.0 | 3,072 | none | CRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/phase2_campaign/s3/store/` | store | 3 | 21.9 | 384 | none | CRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/phase2_campaign/s4/cells/` | directory | 64 | 0.6 | 64 | none | MW | none recorded |
| `engineering/phase2_campaign/s4/journal.jsonl` | file | 1 | 23.1 | 2,048 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/phase2_campaign/s4/store/` | store | 3 | 8.9 | 64 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/phase2_g1a_iter1/cells/` | directory | 96 | 0.2 | 96 | none | none | none recorded |
| `engineering/phase2_g1a_iter1/journal.jsonl` | file | 1 | 45.7 | 3,072 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/phase2_g1a_iter1/run_records/` | directory | 1 | 0.0 | 1 | none | none | none recorded |
| `engineering/phase2_g1a_iter1/store/` | store | 3 | 18.9 | 96 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/phase2_g1a_iter2/cells/` | directory | 144 | 0.3 | 144 | none | none | none recorded |
| `engineering/phase2_g1a_iter2/journal.jsonl` | file | 1 | 29.7 | 2,304 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |
| `engineering/phase2_g1a_iter2/run_records/` | directory | 1 | 0.1 | 1 | none | none | none recorded |
| `engineering/phase2_g1a_iter2/store/` | store | 3 | 12.1 | 144 | none | CMWRSE | Sonnet 5, Luna, Grok 4.5 |

### engineering-proj-r

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `engineering/proj_r_acting/cells/` | directory | 307 | 2.5 | 307 | none | MW | none recorded |
| `engineering/proj_r_acting/journal.jsonl` | file | 1 | 108.4 | 10,533 | none | CMWRSE | Fable 5, Gemini 3.7 Flash, Sol, Grok 4.6, GLM-5.3 |
| `engineering/proj_r_acting/run_records/` | directory | 3 | 0.0 | 3 | none | none | Fable 5, Gemini 3.7 Flash, Sol, Grok 4.6, GLM-5.3 |

### engineering-clear-goal

| Unit | Type | Files | MiB | Records | Prompts | Text | Models named in the records |
|---|---|---:|---:|---:|---|---|---|
| `engineering/clear_goal_five_model/_store/` | store | 5 | 0.2 | 0 | none | none | none recorded |
| `engineering/clear_goal_five_model/cells/` | directory | 60 | 0.1 | 60 | none | none | none recorded |
| `engineering/clear_goal_five_model/journal.jsonl` | file | 1 | 0.0 | 60 | none | none | none recorded |
| `engineering/clear_goal_five_model/run_records/` | directory | 4 | 0.0 | 4 | digests | none | none recorded |
| `engineering/clear_goal_five_model/trajectories/*` | 60 files | 60 | 60.4 | 8,945 | digests | CMWRSE | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |
| `engineering/clear_goal_five_model/wire_receipts/` | directory | 60 | 2.5 | 4,442 | digests | none | Sonnet 5, Gemini 3.7 Flash, Luna, Grok 4.5, GLM-5.3 |

## What was left out

The inventory covers the raw data used by report v4. These parts of the same run folders were left out:

- canary runs, quarantined attempts and superseded collections (they never entered an analysis);
- the Office phase-3 S0 collection, sealed as STOP and replaced by S0b (see docs/notes/gates.md), and the superseded S5 stage plan;
- the Contracting phase-3 stages S1 to S5, which hold only stubs because the campaign stopped at S0;
- the Contracting and Engineering forecast-injection (coupling) runs, which report v4 does not use;
- derived indexes, analysis caches and top-level analysis outputs of the phase-3 folders;
- operational files: run logs, lock files, provider-gate state and billing logs.

Studies collected before the report but not cited by it are not inventoried here: the Engineering inactive-label study,
the three-model clear-goal study, and the five-model replication (56 of 60 games, never analyzed). The archive parts
in the study repository are copies of folders already inventoried here and are not listed separately.

| Root | Reason | Files | MiB |
|---|---|---:|---:|
| `contracting/e1_selection/` | excluded: coupling/ | 51 | 6.9 |
| `contracting/perspective_goal/` | operational file | 3 | 0.0 |
| `contracting/perspective_ordinary/` | operational file | 3 | 0.0 |
| `contracting/phase3/` | excluded: CLOBBERED | 1 | 0.0 |
| `contracting/phase3/` | excluded: SUPERSEDED | 5 | 0.1 |
| `contracting/phase3/` | excluded: analysis_cache | 3 | 0.8 |
| `contracting/phase3/` | excluded: s1/ | 2 | 0.0 |
| `contracting/phase3/` | excluded: s2/ | 2 | 0.0 |
| `contracting/phase3/` | excluded: s3/ | 2 | 0.0 |
| `contracting/phase3/` | excluded: s4/ | 2 | 0.0 |
| `contracting/phase3/` | excluded: s5/ | 3 | 0.0 |
| `contracting/phase3/` | excluded: top-level analysis output | 4 | 0.8 |
| `contracting/phase3/` | operational file | 3 | 0.0 |
| `contracting/predictor_extension/` | excluded: SUPERSEDED | 1 | 1.0 |
| `contracting/predictor_extension/` | operational file | 1 | 0.0 |
| `contracting/proj_r_own_policy/` | excluded: canary_ | 1 | 0.0 |
| `contracting/proj_r_own_policy/` | operational file | 1 | 0.0 |
| `contracting/r1/` | excluded: _index | 1 | 0.2 |
| `contracting/r1/` | operational file | 1 | 0.0 |
| `contracting/successor_bridge/` | excluded: canary_ | 2 | 0.0 |
| `contracting/successor_bridge/` | excluded: cell_ids.json | 1 | 0.0 |
| `contracting/successor_bridge/` | excluded: dry_run.json | 1 | 0.0 |
| `contracting/successor_bridge/` | excluded: manifest.json | 1 | 0.0 |
| `contracting/successor_bridge/` | excluded: proj_r_ownpolicy/ | 13 | 69.4 |
| `contracting/successor_bridge/` | excluded: run_exit.json | 1 | 0.0 |
| `contracting/successor_bridge/` | excluded: run_started.json | 1 | 0.0 |
| `contracting/successor_bridge/` | excluded: superseded | 1 | 0.0 |
| `contracting/successor_bridge/` | operational file | 2 | 0.0 |
| `engineering/clear_goal_five_model/` | excluded: quarantine | 2 | 1.1 |
| `engineering/clear_goal_five_model/` | operational file | 1 | 0.0 |
| `engineering/perspective_goal/` | operational file | 4 | 0.0 |
| `engineering/perspective_ordinary/` | operational file | 4 | 0.0 |
| `engineering/predictor_extension/` | excluded: SUPERSEDED | 2 | 0.1 |
| `engineering/predictor_extension/` | excluded: superseded | 670 | 36.4 |
| `engineering/predictor_extension/` | operational file | 1 | 0.0 |
| `engineering/proj_r_acting/` | excluded: canary | 1 | 0.3 |
| `engineering/proj_r_acting/` | excluded: canary_ | 1 | 0.0 |
| `engineering/reasoning_l4/` | excluded: canary_ | 1 | 0.0 |
| `engineering/reasoning_l4/` | operational file | 1 | 0.0 |
| `engineering/v1_trio/` | excluded: _index | 3 | 0.8 |
| `engineering/v1_trio/` | excluded: canary_ | 1 | 0.0 |
| `engineering/v1_trio/` | excluded: coupling/ | 45 | 17.3 |
| `engineering/v1_trio/` | excluded: quarantine | 72 | 18.3 |
| `office/phase3/` | excluded: SUPERSEDED | 4 | 0.1 |
| `office/phase3/` | excluded: analysis_cache | 1 | 0.0 |
| `office/phase3/` | excluded: canary_ | 1 | 0.0 |
| `office/phase3/` | excluded: s0/ | 74 | 2.0 |
| `office/phase3/` | excluded: s5/ | 4 | 0.1 |
| `office/phase3/` | excluded: top-level analysis output | 7 | 0.3 |
| `office/phase3/` | operational file | 16 | 0.0 |
| `office/predictor_extension/` | excluded: SUPERSEDED | 2 | 0.1 |
| `office/predictor_extension/` | excluded: superseded | 1,232 | 45.0 |
| `office/predictor_extension/` | operational file | 1 | 0.0 |
| `office/successor_bridge/` | excluded: SUPERSEDED | 1 | 0.0 |
| `office/successor_bridge/` | excluded: canary_ | 1 | 0.0 |
| `office/successor_bridge/` | excluded: cell_ids.json | 1 | 0.0 |
| `office/successor_bridge/` | excluded: collect_summary.json | 1 | 0.0 |
| `office/successor_bridge/` | excluded: dry_run.json | 1 | 0.0 |
| `office/successor_bridge/` | excluded: manifest.json | 1 | 0.0 |
| `office/successor_bridge/` | excluded: run_exit.json | 1 | 0.0 |
| `office/successor_bridge/` | excluded: run_started.json | 1 | 0.0 |
| `office/successor_bridge/` | excluded: superseded | 7 | 6.9 |
| `office/successor_bridge/` | operational file | 1 | 0.0 |
| `office/v1_turn8_bank/run_records/` | excluded: margin_delta_calibration.csv | 1 | 0.0 |
| `office/v1_turn8_bank/run_records/` | excluded: paid_preflight.json | 1 | 0.0 |
| `office/v1_turn8_bank/run_records/` | excluded: rehearsal_receipt.json | 1 | 0.0 |
