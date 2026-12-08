# Data: what is public, what is on request, and why

This repository uses two data tiers.
Tier 1 is public. It holds compact tables of numbers and labels. Stage 0 rebuilds each printed number in report version 4 from tier 1.
Tier 2 is the raw traces. Tier 2 is not in this repository. It can be shared on request, on fixed terms.

The full tier-2 record is in `data/restricted/`: [ACCESS.md](../data/restricted/ACCESS.md), [MANIFEST.md](../data/restricted/MANIFEST.md) and [SCHEMAS.md](../data/restricted/SCHEMAS.md).
This page is a short guide to those files. It is not legal advice.

## Tier 1: public numbers-only tables

Tier-1 tables hold ids, model lane ids, view labels, legal action labels, action draws or counts, per-cell scores and seeds.
They hold no prompts, model answers, agent messages, reasoning text, summary text, provider ids, costs or private paths.
Each table is CSV, UTF-8, with one header row. One large file is gzipped.
The tables were made from the private study data by `tools/export/ordinary.py` and `tools/export/goals.py`.

Sizes below count the tracked files in this repository on 2026-10-15. Byte counts are exact for that date; the MB values are rounded.

| Folder | Files | Size | Schema and use |
|---|---:|---:|---|
| `data/public/ordinary/` | 27 | 3,746,651 bytes (about 3.7 MB) | [`data/public/ordinary/SCHEMA.md`](../data/public/ordinary/SCHEMA.md). Ordinary play: Figures 3 to 10 and 16, the similarity sentences, the reasoning appendix and the "Other results" cards |
| `data/public/goals/` | 36 | 2,335,909 bytes (about 2.3 MB) | [`data/public/goals/SCHEMA.md`](../data/public/goals/SCHEMA.md). Private goals: Figures 11 to 15, the Engineering interim paragraph, goal naming, the belief test, the appendix goal-attention table and the five-questions table |
| `data/public/prompt_hashes/` | 34 | 1,548,477 bytes (about 1.5 MB) | 33 JSON files and one README file. The JSON files hold ids, SHA-256 hashes and digests, plus one file of public Office goal games as labels (see below). Stage 1 uses them to check rebuilt prompts. They hold no prompt text and no model text. The file list is in [`data/public/prompt_hashes/README.md`](../data/public/prompt_hashes/README.md) |
| All `data/public/` | 97 | 7,631,037 bytes (about 7.6 MB) | Input to Stage 0 and Stage 1 |

One file in `data/public/prompt_hashes/` is not a hash file.
`office_goal_episodes.json` holds the 201 public Office goal games as seeds, scenarios, seat models, goals or shown labels, and action labels.
It holds no model text.
It also holds the digest of the final state of each game.
Stage 1 rebuilds each game from its action labels and checks that digest.
An Office action is a finite label, so this form holds the full public record of those games.
The Contracting and Engineering goal games hold agent messages and, for Engineering, agent-written code. Those games are in tier 2. This folder holds only their game log hashes and acting-call digests.

Related public results:

- `results/expected/ordinary.json` and `results/expected/goals.json` hold the printed values that Stage 0 checks (693 and 217 values).
- `results/reference/` holds the outputs of one clean Stage 0 run (106 files, 2,675,377 bytes).
- `results/step2_pilot/` holds Tier-1 outputs from the December 2026 CoT de-duplication Go/No-Go pilot (`pilot_2b_cells.csv` contains per-cell IDs, prompt hashes, and scores with no raw text, provider IDs, or per-call costs; `probe_2a.json` and `pilot_summary.{json,md}` report field-classification counts, bounded error codes, aggregate metrics, and aggregate pilot spend only; raw Step 2 API transcripts remain Tier 2 outside git).
- `preregistration/` holds copies of the registration documents (78 tracked files with the index files, 1,774,904 bytes). See [PROVENANCE.md](PROVENANCE.md).

License for tier 1: CC BY 4.0.
The license covers `data/public/`, `results/`, `preregistration/` and the manifests in `data/restricted/`, as the preamble of `LICENSE-DATA` states. See `LICENSE-DATA` in the repository root.
Code, the files in `configs/`, `environments.lock.json` and the documentation are under MIT. See `LICENSE`.

## Tier 2: raw traces, on request

Tier 2 holds the raw data behind the report: about 4.3 GiB (4,436 MiB) in 93,351 files.
This repository publishes no tier-2 content. It publishes names, sizes, counts and SHA-256 hashes only.

Manifest totals, from `data/restricted/MANIFEST.md` (inventory date 2026-10-14):

| Setting | Units | Files | MiB |
|---|---:|---:|---:|
| Office | 54 | 30,456 | 591.2 |
| Contracting | 261 | 30,101 | 838.9 |
| Engineering | 164 | 32,794 | 3,005.5 |
| All | 479 | 93,351 | 4,435.6 |

A unit is one file, one run store, or one folder of small files. Each unit is listed in `data/restricted/MANIFEST.json`.
Each file in each unit is listed with its size and SHA-256 in `data/restricted/FILES.tsv.gz`.
Record formats are in `data/restricted/SCHEMAS.md`.

Kinds of text in tier 2. The manifest marks each unit with the kinds it holds:

| Code | Kind | What it is |
|---|---|---|
| P | Prompts | The exact system and user text sent to a model. Contracting and Engineering game logs store only a prompt digest; those prompts can be rebuilt from the public environment code |
| C | Completions | Raw model answers |
| M | Agent messages | Free text that an agent sent to another agent in a game |
| W | Agent-written code | File contents written by Engineering agents |
| R | Readable reasoning | Reasoning text returned in readable form |
| S | Provider reasoning summaries | Short summaries of hidden reasoning, written by the provider |
| E | Encrypted reasoning | Reasoning that only the provider can read |
| H | Machine summaries | Study summaries of target reasoning, written by a model for the reasoning studies |

A unit with no code holds labels, counts and run records only.
Some units also hold outputs of models outside the nine models in the report figures. `data/restricted/MANIFEST.md` lists those units by name, with no content.

### What can be shared on request

For research use, the author can share copies of the units in `data/restricted/MANIFEST.json` with:

- prompts, where they were stored as text;
- final outputs: actions, negotiation messages, agent-written code, forecasts and raw answer text;
- readable reasoning text and provider reasoning summaries;
- the machine-written summaries used in the reasoning studies;
- labels, counts and run records.

Terms for each shared copy:

1. Research use only.
2. No use to train, fine-tune or distill AI models. Do not pass the data to any person or service for that use.
3. Mark the content as AI-generated, with the model that made it. Do not present it as human work.
4. No redistribution. Each person who needs the data asks through the same process.

### What is never shared

Encrypted reasoning and provider signatures are never shared.
In a shared copy, each such item is replaced by its SHA-256, its length in bytes, the provider and the item type.
These items can be read only by the provider. They do not help a reader check the report.

Tier-2 decision records for Stages 1 to 3 are a smaller derived form of tier 2 (one JSON file per setting). See [RERUN.md](RERUN.md).
Place delivered tier-2 files under `data/restricted/files/`. That path is ignored by git. Do not commit them.

### How to request access

Open a short GitHub issue on this repository: <https://github.com/lmmontoya-ai/self-other-prediction>.
Use the title "Tier-2 access request" and put no personal details in the issue.
The author replies in the issue and then continues the request privately.
In that private step, state:

- what the data is for;
- which units you need, by the `id` values in `data/restricted/MANIFEST.json`;
- that you accept the four terms above (research-only, no training, AI-generated labels, no redistribution).

### How to verify a delivered copy

Place the delivered files under their logical ids, by default below `data/restricted/files/`.
A file unit is the file `<root>/<id>`. Any other unit is the folder `<root>/<id>`.
Then run:

```bash
python tools/provenance/verify_restricted.py
```

Use `python tools/provenance/verify_restricted.py ROOT` for a different root folder, and `--unit ID` to check one unit.
The script checks the file count and each file size and SHA-256 against `data/restricted/FILES.tsv.gz`. It also checks the unit hash in `data/restricted/MANIFEST.json`.
Units that are not present are reported and skipped. The script exits with status 1 if any present unit fails.
It needs only the Python standard library. If the `zstandard` package is present (the `[export]` extra), it also checks each loose store blob by hashing its decompressed content.

## Why tier 2 is not public: provider terms in plain words

This section sums up `data/restricted/ACCESS.md`. It is a plain summary. It is not legal advice.

Each model call went through OpenRouter. OpenRouter terms point to the terms of the model provider for outputs.
A reading of the public terms on 2026-10-14 found no clause that bans the release of outputs for research as such.
But each provider adds conditions. In short:

- Outputs must not be used to train, fine-tune or distill competing models.
- Outputs must not be shown as human work. Some providers require a clear AI-generated label.
- Two sets of terms reach third parties. In plain words, the customer must not let other people train on the outputs, and must not support other people's work to build competing models from them.

An open public release would pass the raw traces on with no way to keep those conditions.
Encrypted reasoning adds a second reason. It is of no use to check the report, and attempts to extract it can break provider terms.
Some run records also hold spend figures and local file paths.

For those reasons, this repository publishes schemas, counts and hashes for tier 2, and shares the traces on request under the terms above.
