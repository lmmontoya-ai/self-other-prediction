# Restricted raw data: access

This page states what is withheld from this repository, why, what can be shared on request, and how to ask. The data
units themselves are listed in [MANIFEST.md](MANIFEST.md) and their formats in [SCHEMAS.md](SCHEMAS.md).

## What this repository publishes and what it withholds

- **Published here:** compact tables of numbers and labels behind the figures of report v4 (`data/public/`), copies of
  the registration documents (`preregistration/`), and this manifest (names, sizes, counts and SHA-256 hashes).
- **Withheld (tier 2):** the raw data, about 4.3 GiB (4,436 MiB) in 93,351 files. It holds verbatim prompts, raw model responses,
  agent-to-agent messages, code written by agents, readable reasoning, provider reasoning summaries, encrypted
  reasoning, machine-written summaries, per-call metadata (OpenRouter generation ids, served model, provider, token
  counts, metered cost) and run records.

## Why the raw data is withheld

- **Provider terms.** All calls went through OpenRouter, whose terms defer to each model provider's terms for outputs.
  A reading of the current public terms on 2026-10-14 found no clause that forbids publishing outputs for research,
  but every provider attaches conditions: outputs must not be presented as written by a person, some providers ask
  that they be marked as AI-generated, and none allows outputs to be used to train, fine-tune or distill competing
  models. Two clauses reach third parties: xAI's customer terms say the customer will not permit any third party to
  train on output, and Anthropic's terms bar supporting any third party's attempt to build competing models. An
  unrestricted public release would pass the data on without those conditions. This reading is not legal advice.
- **Encrypted reasoning.** Several providers return hidden reasoning only as encrypted blobs (OpenAI
  `encrypted_content`, Anthropic `signature`, Google thought signatures, xAI `encrypted_content`). They can be read
  only by the provider, they are of no use for checking the report, and releasing them invites extraction attempts
  that the providers' terms forbid.
- **Run records.** Some run records hold spend figures and local file paths.

## What can be shared on request

For research use, under the conditions below, the author can share copies of the units listed in MANIFEST.json with:

- prompts, where they were stored verbatim (forecast studies and Office stores). Contracting and Engineering game logs
  store only a SHA-256 of each prompt; those prompts can be regenerated from the public environment code;
- final outputs: actions, negotiation messages, agent-written code, forecasts and raw response text;
- readable reasoning text and provider reasoning summaries;
- the machine-written summaries used in the reasoning studies;
- labels, counts and run records.

Conditions attached to every copy:

1. research use only;
2. no use to train, fine-tune or distill AI models, and no passing the data to anyone for that purpose;
3. the content is AI-generated and must be labelled as such, with the model that produced it; it must not be
   presented as human-written;
4. no redistribution; anyone else who needs the data asks through the same process.

## What is not shared

- **Encrypted reasoning blobs and Anthropic signatures.** In shared copies each one is replaced by its SHA-256, its
  length in bytes, the provider and the item type.

## Facts relevant to a request

- Every unit that records a serving provider shows a first-party host: OpenAI, Anthropic, xAI, Google, Z.AI or
  Moonshot AI. No call in the inventoried units was served by a third-party host.
- Some units also hold outputs of models outside the report's nine models (for example the Office distinctness bank,
  which replayed ten models, and the Office model-name study). MANIFEST.md lists those units and models.
- What reasoning was returned differs by provider and model: readable text, a provider summary, an encrypted blob, or
  nothing. The `text_kinds` field of each unit says which kinds are present in that unit.

## How to ask

Open a short issue on this repository's GitHub issue tracker with the title "Tier-2 access request". Put no
personal details in the issue. The author replies in the issue and then continues the request privately. In that
private step, say what the data is for, which units you need (the `id` values in MANIFEST.json), and that you
accept the conditions above.

Delivered files keep the layout of the logical ids. Place them under `data/restricted/files/` (ignored by git) and run
`tools/provenance/verify_restricted.py` to check every file against MANIFEST.json and FILES.tsv.gz.
