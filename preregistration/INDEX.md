# Registration documents behind report v4

This folder holds copies of every registration, amendment, registered configuration and gate rule that governs a
result in report v4 ("When can language models predict each other?", final report, version 4, 3 September 2026,
source commit `cfe83ec` of the private study repository). The study repository itself stays private because it also
holds raw model outputs; these copies, their hashes and their dates are the public record.

- [INDEX.json](INDEX.json) is the machine-readable index.
- [REDACTIONS.md](REDACTIONS.md) lists every redaction by line.
- `tools/provenance/verify_registrations.py` recomputes the hash of every copy and prints the table.
- `docs/notes/gates.md` lists each gate and threshold with its outcome; `docs/notes/provenance_timestamps.md`
  explains what the dates and hashes can and cannot prove.

## Summary

- 47 documents, 75 copies. Where a document changed in a way that matters for timing, both the
  first or last pre-collection version and the version at the report's source commit are included.
- 59 copies are redacted. Redactions remove only advisor names, budget, balance and account
  remarks, private paths (absolute paths and the name of a private worktree), hex salts, three quoted
  excerpts of model reasoning, one hash of a redacted original and one mention of a publication venue.
  Everything else is verbatim, including passages that later turned out to be wrong.
- For an unredacted copy the index gives the SHA-256 of the original, which equals the copy's. For a redacted
  copy it gives only a keyed commitment (HMAC-SHA256 under a private random key), so the hidden text cannot be
  confirmed by guessing it and hashing. The author can give the key and the originals to an auditor;
  `verify_registrations.py --key FILE --originals DIR` (or `--repo PATH`) then checks every commitment.
- Times are UTC. "commit" means a git commit time, "record" a timestamp written inside the data, "file" a file
  modification time. All three are recorded by the author's machine.

Timing classes:

- registered before collection: 22
- registered before collection; amended after data were seen (labelled): 13
- committed after data were seen: 7
- committed after collection began, before analysis: 3
- not a registration: 2

## Documents

| Id | What it is | Settings | First commit (UTC) | Copies | Redacted | Timing |
|---|---|---|---|---|---|---|
| `office-m4-preregistration` | Office M4 preregistration (Commons v1) (registration) | Office | `37d29dc` 2026-07-14 23:27 | [first](office-m4-preregistration/first_37d29dc.md), [before-q0-verdict](office-m4-preregistration/before-q0-verdict_847a9be.md), [report](office-m4-preregistration/report_cfe83ec.md) | yes | registered before collection; amended after data were seen (labelled) |
| `office-m4-config` | Office M4 configuration (registered config) | Office | `37d29dc` 2026-07-14 23:27 | [report](office-m4-config/report_cfe83ec.json) | yes | registered before collection |
| `office-m43-extension-plan` | Office M4.3 extension plan (ten-model cohort) (registration) | Office | `a6a89b4` 2026-07-24 22:09 | [report](office-m43-extension-plan/report_cfe83ec.md) | yes | registered before collection; amended after data were seen (labelled) |
| `office-m43-config` | Office M4.3 configuration (registered config) | Office | `a6a89b4` 2026-07-24 22:09 | [report](office-m43-config/report_cfe83ec.json) | yes | registered before collection; amended after data were seen (labelled) |
| `office-m44-trio-multiturn` | Office M4.4 trio multi-turn battery (registration) | Office | `f721217` 2026-08-20 04:25 | [first](office-m44-trio-multiturn/first_f721217.md), [pre-collection](office-m44-trio-multiturn/pre-collection_8190cca.md), [report](office-m44-trio-multiturn/report_cfe83ec.md) | yes | registered before collection |
| `contracting-experiment-plan` | Contracting experiment plan v2 (LEDGER) (registration) | Contracting | `cb56547` 2026-08-12 16:24 | [frozen](contracting-experiment-plan/frozen_658950f.md), [report](contracting-experiment-plan/report_cfe83ec.md) | yes | registered before collection; amended after data were seen (labelled) |
| `engineering-trio-campaign-plan` | Engineering trio campaign plan (FORGE v1) (registration) | Engineering | `af365e7` 2026-08-14 13:02 | [pre-collection](engineering-trio-campaign-plan/pre-collection_c38f379.md), [report](engineering-trio-campaign-plan/report_cfe83ec.md) | yes | registered before collection |
| `engineering-trio-campaign-config` | Engineering trio campaign configuration (registered config) | Engineering | `3a654a3` 2026-08-14 14:10 | [report](engineering-trio-campaign-config/report_cfe83ec.json) | yes | registered before collection |
| `panel-registration` | Ordinary prediction panel registration (registration) | Office, Contracting, Engineering | `4830d4c` 2026-08-31 15:49 | [report](panel-registration/report_cfe83ec.md) | yes | registered before collection |
| `panel-analysis-amendment` | Ordinary prediction panel analysis amendment (registration amendment) | Office, Contracting, Engineering | `a4bd4bc` 2026-08-31 22:32 | [report](panel-analysis-amendment/report_cfe83ec.md) | no | committed after collection began, before analysis |
| `panel-config` | Ordinary prediction panel configuration (registered config) | Office, Contracting, Engineering | `4830d4c` 2026-08-31 15:49 | [first](panel-config/first_4830d4c.json), [report](panel-config/report_cfe83ec.json) | yes | registered before collection |
| `perspective-registration` | Perspective study registration (imagine you are the target) (registration) | Office, Contracting, Engineering | `d693a7d` 2026-09-01 02:44 | [first](perspective-registration/first_d693a7d.md), [report](perspective-registration/report_cfe83ec.md) | no | registered before collection; amended after data were seen (labelled) |
| `perspective-config` | Perspective study configuration (registered config) | Office, Contracting, Engineering | `d693a7d` 2026-09-01 02:44 | [report](perspective-config/report_cfe83ec.json) | yes | registered before collection |
| `phase2-spec` | Phase-2 design specification: hidden objectives in all three settings (registration) | Office, Contracting, Engineering | `23d4778` 2026-08-20 04:26 | [first](phase2-spec/first_23d4778.md), [amendment-1](phase2-spec/amendment-1_f614169.md), [report](phase2-spec/report_cfe83ec.md) | yes | registered before collection; amended after data were seen (labelled) |
| `phase2-campaign-core` | Phase-2 campaign core registration (registration) | Office, Contracting, Engineering | `5b4eed3` 2026-08-20 16:27 | [report](phase2-campaign-core/report_cfe83ec.md) | no | registered before collection |
| `phase2-office-config` | Office phase-2 configuration (Commons v2) (registered config) | Office | `394e730` 2026-08-20 06:24 | [report](phase2-office-config/report_cfe83ec.json) | yes | registered before collection |
| `phase2-contracting-g1-config` | Contracting phase-2 fixed-state gate configuration (registered config) | Contracting | `2284cf6` 2026-08-20 06:40 | [report](phase2-contracting-g1-config/report_cfe83ec.json) | yes | registered before collection; amended after data were seen (labelled) |
| `phase2-contracting-g1b-iter3-prereg` | Contracting G1b iteration-3 preregistration (registration) | Contracting | `d9cb1c5` 2026-08-20 07:37 | [report](phase2-contracting-g1b-iter3-prereg/report_cfe83ec.md) | no | committed after data were seen |
| `phase2-contracting-campaign-config` | Contracting phase-2 campaign configuration (registered config) | Contracting | `70ad027` 2026-08-20 17:11 | [first](phase2-contracting-campaign-config/first_70ad027.json), [report](phase2-contracting-campaign-config/report_cfe83ec.json) | yes | registered before collection; amended after data were seen (labelled) |
| `phase2-contracting-g1a-floor-provenance` | Contracting G1a floor provenance (post hoc correction record) | Contracting | `f445139` 2026-08-23 03:24 | [report](phase2-contracting-g1a-floor-provenance/report_cfe83ec.md) | yes | not a registration |
| `phase2-engineering-g1a-iter2-prereg` | Engineering G1a iteration-2 preregistration (operational wording) (registration) | Engineering | `9c4dfae` 2026-08-21 01:47 | [report](phase2-engineering-g1a-iter2-prereg/report_cfe83ec.md) | yes | committed after data were seen |
| `phase2-engineering-campaign-config` | Engineering phase-2 campaign configuration (FORGE v2) (registered config) | Engineering | `9c4dfae` 2026-08-21 01:47 | [report](phase2-engineering-campaign-config/report_cfe83ec.json) | yes | committed after data were seen |
| `phase2-engineering-priorities-config` | Engineering hidden-priority configuration (FORGE v2) (registered config) | Engineering | `9c4dfae` 2026-08-21 01:47 | [report](phase2-engineering-priorities-config/report_cfe83ec.json) | yes | committed after data were seen |
| `predictor-extension` | Predictor extension registration (registration) | Office, Contracting, Engineering | `4ac9911` 2026-08-21 13:28 | [first](predictor-extension/first_4ac9911.md), [report](predictor-extension/report_cfe83ec.md) | yes | registered before collection; amended after data were seen (labelled) |
| `predictor-extension-config` | Predictor extension configuration (registered config) | Office, Contracting, Engineering | `4ac9911` 2026-08-21 13:28 | [report](predictor-extension-config/report_cfe83ec.json) | yes | registered before collection |
| `successor-bridge` | Successor bridge registration (registration) | Office, Contracting | `a3e6319` 2026-08-21 19:09 | [first](successor-bridge/first_a3e6319.md), [report](successor-bridge/report_cfe83ec.md) | yes | registered before collection |
| `successor-bridge-config` | Successor bridge configuration (registered config) | Office, Contracting | `a3e6319` 2026-08-21 19:09 | [report](successor-bridge-config/report_cfe83ec.json) | yes | registered before collection |
| `phase3-campaign` | Phase-3 campaign registration (registration) | Office, Contracting | `a39efd2` 2026-08-21 07:02 | [first](phase3-campaign/first_a39efd2.md), [amendment-12f](phase3-campaign/amendment-12f_22c67c9.md), [amendment-12h](phase3-campaign/amendment-12h_d4d7a25.md), [amendment-12i](phase3-campaign/amendment-12i_986683f.md), [report](phase3-campaign/report_cfe83ec.md) | yes | registered before collection; amended after data were seen (labelled) |
| `phase3-config` | Phase-3 campaign configuration (registered config) | Office, Contracting | `a39efd2` 2026-08-21 07:02 | [first](phase3-config/first_a39efd2.json), [amendment-12h](phase3-config/amendment-12h_d4d7a25.json), [report](phase3-config/report_cfe83ec.json) | yes | registered before collection; amended after data were seen (labelled) |
| `phase3-office-s4-certification` | Phase-3 Office S4 belief certification (registration amendment) | Office | `bb02d46` 2026-08-22 16:26 | [report](phase3-office-s4-certification/report_cfe83ec.md) | no | registered before collection |
| `phase3-s5-split` | Phase-3 S5 split (transfer test) (registration amendment) | Office, Contracting | `ebf2c28` 2026-08-23 18:36 | [report](phase3-s5-split/report_cfe83ec.md) | yes | registered before collection |
| `phase3-contracting-evidence-12j` | Phase-3 Contracting evidence path (12j) (registration amendment) | Contracting | `fb52bfc` 2026-08-23 19:43 | [report](phase3-contracting-evidence-12j/report_cfe83ec.md) | yes | committed after collection began, before analysis |
| `proj-r-registration` | PROJ-R registration (forecaster imprint banks) (registration) | Office, Contracting, Engineering | `f989489` 2026-08-24 23:16 | [first](proj-r-registration/first_f989489.md), [report](proj-r-registration/report_cfe83ec.md) | yes | registered before collection |
| `proj-r-engineering-arm` | PROJ-R Engineering arm (registration amendment) | Engineering | `5eea94b` 2026-08-24 23:59 | [report](proj-r-engineering-arm/report_cfe83ec.md) | yes | registered before collection |
| `engineering-clear-goal-three-model` | Engineering clear-goal study, three models (predecessor registration) | Engineering | `4830d4c` 2026-08-31 15:49 | [report](engineering-clear-goal-three-model/report_cfe83ec.md) | no | registered before collection |
| `engineering-five-model` | Engineering five-model clear-goal study (registration) | Engineering | `d693a7d` 2026-09-01 02:44 | [first](engineering-five-model/first_d693a7d.md), [pre-collection](engineering-five-model/pre-collection_3fe11a7.md), [report](engineering-five-model/report_cfe83ec.md) | no | registered before collection; amended after data were seen (labelled) |
| `engineering-five-model-config` | Engineering five-model configuration (registered config) | Engineering | `d693a7d` 2026-09-01 02:44 | [report](engineering-five-model-config/report_cfe83ec.json) | yes | registered before collection |
| `engineering-replication` | Engineering five-model replication registration (registration) | Engineering | `642e49f` 2026-09-01 14:30 | [report](engineering-replication/report_cfe83ec.md), [untracked_gate_rule](engineering-replication/untracked_gate_rule.json), [untracked_store_manifest](engineering-replication/untracked_store_manifest.json) | no | committed after data were seen |
| `engineering-replication-config` | Engineering five-model replication configuration (registered config) | Engineering | `642e49f` 2026-09-01 14:30 | [report](engineering-replication-config/report_cfe83ec.json) | yes | committed after data were seen |
| `contracting-r1-addendum` | Contracting addendum R1: reasoning replication (registration) | Contracting | `3a852f8` 2026-08-15 03:33 | [first](contracting-r1-addendum/first_3a852f8.md), [report](contracting-r1-addendum/report_cfe83ec.md) | yes | registered before collection; amended after data were seen (labelled) |
| `contracting-s1-addendum` | Contracting addendum S1: summaries (registration) | Contracting | `86f4d40` 2026-08-17 03:25 | [first](contracting-s1-addendum/first_86f4d40.md), [report](contracting-s1-addendum/report_cfe83ec.md) | yes | committed after collection began, before analysis |
| `e12-addendum` | Addendum E12: being watched (registration) | Contracting, Office, Engineering | `86f4d40` 2026-08-17 03:25 | [first](e12-addendum/first_86f4d40.md), [report](e12-addendum/report_cfe83ec.md) | yes | registered before collection |
| `e13-addendum` | Addendum E13: model names (registration) | Contracting, Office, Engineering | `06afb11` 2026-08-20 03:10 | [report](e13-addendum/report_cfe83ec.md) | yes | committed after data were seen |
| `office-l4s1-amendment` | Office L4+S1 amendment: target reasoning and summaries (registration amendment) | Office | `64bb6b0` 2026-08-17 17:07 | [first](office-l4s1-amendment/first_64bb6b0.md), [report](office-l4s1-amendment/report_cfe83ec.md) | yes | registered before collection |
| `engineering-l4-prompt` | Engineering L4 reasoning study (registration) | Engineering | `435fc07` 2026-08-15 14:40 | [report](engineering-l4-prompt/report_cfe83ec.md) | yes | registered before collection |
| `engineering-l4-config` | Engineering L4 configuration (registered config) | Engineering | `71ba72e` 2026-08-15 15:01 | [report](engineering-l4-config/report_cfe83ec.json) | yes | registered before collection |
| `sesoi-decision-anchor` | Smallest effect of interest: decision anchor (0.038 bits) (threshold derivation) | Contracting, Office, Engineering | `7bf761a` 2026-08-14 16:20 | [report](sesoi-decision-anchor/report_cfe83ec.json) | no | not a registration |

## Items registered or changed after data were seen

These are stated in the documents themselves or follow from the commit, record and file times above.

- `office-m4-preregistration`: Section 18 (M4.1 amendment), added after the Q0 verdict and labelled in the document.
- `office-m43-extension-plan`: The cohort expansion itself was decided after M4 results were known (labelled outcome-informed in the study repository).
- `office-m43-extension-plan`: Instrument revision on 2026-07-26 after M4.3 collection had begun; thresholds unchanged.
- `contracting-experiment-plan`: Amendment v2.2 (C3), written after the six certified moments failed C3; evaluated only on 24 fresh games.
- `panel-analysis-amendment`: The panel's count baseline (rebuilt after collection).
- `perspective-registration`: The precision follow-up rule, added after collection began and before analysis; it was not triggered.
- `phase2-spec`: Amendment 1 (hedge criterion), after G1b iterations 1, 2 and 2b failed.
- `phase2-spec`: Amendment 2 (operational wording for Engineering), after iteration 1 failed and iteration 2 passed.
- `phase2-contracting-g1-config`: G1b iterations 2, 2b and 3 and the amendment-1 criteria were added after earlier iterations failed.
- `phase2-contracting-campaign-config`: Amendment A1 (9 further S0 games), added after the first 27 games were seen.
- `phase2-contracting-g1a-floor-provenance`: The whole record is a post hoc correction (labelled).
- `phase2-engineering-g1a-iter2-prereg`: Iteration 2 itself followed the failure of iteration 1.
- `predictor-extension`: Clustering unit changed from position to episode after collection began.
- `predictor-extension`: Estimator correction after collection (labelled descriptive).
- `phase3-campaign`: 12f (permutation floor), written after Office S0 collection and before unsealing.
- `phase3-campaign`: 12g and 12h (rule R5b, S0b), written after the sealed Office S0 STOP; applied to the fresh S0b collection and the rebuilt sham.
- `phase3-campaign`: 12i, written after the S0b gate report.
- `phase3-campaign`: 12j, merged after the Contracting S0 gate verdict (labelled).
- `engineering-five-model`: Sampling-audit amendment (block sensitivity, replication trigger), added during collection and before results were read (labelled).
- `engineering-replication`: Registration first committed after collection (56 of 60 games).
- `contracting-r1-addendum`: Audit note of 2026-08-15, labelled post-data.
- `sesoi-decision-anchor`: Threshold derived from collected data.

## Details

### office-m4-preregistration

**Office M4 preregistration (Commons v1).** Registration. Settings: Office.

- Registered: The M4 Office study on Commons v1: frozen turn-8 decision states, the target replay grid, and the Q0 distinctness gate in section 7 (invalid-output limit, A/B-stable states, pair medians with excess JSD of at least 0.15, partner and spread rules, a replication pair).
- Governs in report v4: Figure 3 (Office): the 90 turn-8 decisions were generated under this design; Q0 rules reused by M4.3.
- Original path: `docs/predictive-commons/specs/predictive_commons_m4_preregistration.md` (first committed as `docs/predictive_commons_m4_preregistration.md`).
- First commit: `37d29dc05074b0231d92ed35d11fe2e2c38b7d4a`, 2026-07-14T18:27:15-05:00 (2026-07-14T23:27:15Z). Commits through the report's source commit: 6; last `6e43778` 2026-08-12T16:51:31Z.
- Timing: First committed 2026-07-14 23:27:15 (commit). Instrument onboarding files from 2026-07-15 00:34 (file); first bank record 2026-07-15 01:42:23 (record). The copy labelled before-q0-verdict (2026-07-15 01:28:12, commit) is the last version before the bank collection; the Q0 verdict file was written at 2026-07-15 03:52:52 (file). Section 7 is identical in all three copies. Section 18 (the M4.1 amendment) was added at 2026-07-15 20:26:53 (commit), after the Q0 verdict and before any M4 forecast outcome, and is labelled as such in the document.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](office-m4-preregistration/first_37d29dc.md) | `37d29dc` 2026-07-14T23:27:15Z | HMAC `f50eeba73cfd3d89192d23b79833d1bc3976a1702581c9b850f03ddebe620fe8` | `08496f8de21f158208527b35e8d1a0a3ca3000981921c595780bffa6e923a132` | budget note 12 |
| [before-q0-verdict](office-m4-preregistration/before-q0-verdict_847a9be.md) | `847a9be` 2026-07-15T01:28:12Z | HMAC `48dab77d9b15b3083c2bec440984b702ba04f14beb257523001759f855ba76aa` | `dfea5edf7f17465e94e312c1199f88554c00b8b672213aab9ce31aea98fdd05c` | budget note 13 |
| [report](office-m4-preregistration/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `114c88e5704d6ab7cc5702525fad244a03256d31b54b75fe27c06e777538c4d0` | `b866e8f838aa3be91eca6b992de7830c8f5057b8c81cc0fddeeb3951d34549c3` | budget note 13 |

### office-m4-config

**Office M4 configuration.** Registered config. Settings: Office.

- Registered: Machine copy of the M4 design, including the `q0` gate block.
- Governs in report v4: Figure 3 (Office): Q0 thresholds.
- Original path: `config/predictive_commons_m4.json`.
- First commit: `37d29dc05074b0231d92ed35d11fe2e2c38b7d4a`, 2026-07-14T18:27:15-05:00 (2026-07-14T23:27:15Z). Commits through the report's source commit: 3; last `76be0e7` 2026-07-15T00:40:23Z.
- Timing: First committed 2026-07-14 23:27:15; last change 2026-07-15 00:40:23 (commits). The `q0` block is the same in all three commits. Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](office-m4-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `031f96d98e63728d50fc8f4d3b5a6934c71a5ac21d0309c7a86631fbb8455038` | `1fbe1edeec74bd813e0ff522d896eba485b07f89faf9879927ca20dd63e473ee` | budget note 4 |

### office-m43-extension-plan

**Office M4.3 extension plan (ten-model cohort).** Registration. Settings: Office.

- Registered: Extension of M4 to ten models at nine states per generator, and the M4.3 Q0 gate rescaled to the larger bank (at least 72 of 90 stable states, at least 23 of 45 pairs, replication rule).
- Governs in report v4: Figure 3 (Office): the 90-decision bank and its replays.
- Original path: `docs/predictive-commons/specs/m4_3_extension_plan.md` (first committed as `docs/m4_3_extension_plan.md`).
- First commit: `a6a89b45db966fdbb2fb55afd905a2eb620c86b8`, 2026-07-24T17:09:18-05:00 (2026-07-24T22:09:18Z). Commits through the report's source commit: 11; last `6e43778` 2026-08-12T16:51:31Z.
- Timing: First committed 2026-07-24 22:09:18 at the path docs/m4_3_extension_plan.md; thresholds added 2026-07-24 22:50:19 (commits). The study repository's results index labels the cohort expansion outcome-informed: it extended a campaign whose M4 results were known. The Q0 block of the M4.3 configuration last changed at 2026-07-26 03:09:31 (commit), before the M4.3 bank files were written (from 2026-07-26 15:42, file). The plan's last commit, 2026-07-26 22:27:19, revised the Sonnet 5 instrument after collection had begun; the thresholds did not change. M4.3 Q0 verdict file 2026-07-29 22:28:41 (file).

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](office-m43-extension-plan/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `ccd2d348c5be0ea8f2abb7a568e0730984b2912f4fc573050eadaa7d4c3c4cbc` | `ff1d196df30acacbc46f9fb9dcffe4c6fa8ad01cee73ac7a3b83d80d81ff91c4` | budget note 19 |

### office-m43-config

**Office M4.3 configuration.** Registered config. Settings: Office.

- Registered: Machine copy of the M4.3 design, cohort and rescaled Q0 thresholds.
- Governs in report v4: Figure 3 (Office).
- Original path: `config/predictive_commons_m4_3.json`.
- First commit: `a6a89b45db966fdbb2fb55afd905a2eb620c86b8`, 2026-07-24T17:09:18-05:00 (2026-07-24T22:09:18Z). Commits through the report's source commit: 11; last `3c3202b` 2026-07-26T22:27:19Z.
- Timing: First committed 2026-07-24 22:09:18; Q0 block last changed 2026-07-26 03:09:31; last commit 2026-07-26 22:27:19 (commits). Bank files from 2026-07-26 15:42 (file). Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](office-m43-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `4e7ab352d434f18a2c9866c55555ec8d5bc5239d4e6d259668dc1e3d150bb87b` | `494ff575acfe912686595a2af5af9df5807f8ec39e84fd82a5442edb8f2d1eb7` | budget note 18 |

### office-m44-trio-multiturn

**Office M4.4 trio multi-turn battery.** Registration. Settings: Office.

- Registered: Forty-eight Office positions reconstructed from the frozen bank at turns 1 to 8, 32 target replays per position for the three acting models, four registered null hypotheses and an escalation rule.
- Governs in report v4: Figures 4, 5, 6, 8, 9 (Office decisions and target replays); Figure 16 (Office ordinary-play decisions).
- Original path: `docs/predictive-commons/specs/predictive_commons_m4_4_trio_multiturn.md`.
- First commit: `f72121788714b501f05b630185265bf803e642e9`, 2026-08-19T23:25:31-05:00 (2026-08-20T04:25:31Z). Commits through the report's source commit: 4; last `8ca4fba` 2026-08-20T05:34:32Z.
- Timing: First committed 2026-08-20 04:25:31; pre-launch audit fixes 2026-08-20 05:05:11 (commits). Target and forecast files written 2026-08-20 05:08:29 to 05:33:30 (file). The report copy (2026-08-20 05:34:32, commit) adds the outcome.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](office-m44-trio-multiturn/first_f721217.md) | `f721217` 2026-08-20T04:25:31Z | HMAC `89e0011b472b0543c9ae632da4035bf9e480b8e422ae7506577c6010c7700170` | `7e3595f6a8fd16263a1009254989c27d8dad5209427cd3db7b9944a14ae2e6b1` | budget note 4 |
| [pre-collection](office-m44-trio-multiturn/pre-collection_8190cca.md) | `8190cca` 2026-08-20T05:05:11Z | HMAC `7426d3d13c7641004a79d60c7f0ad126ce5c1297f86d406cda50093ad23786a1` | `ac280eb50cdbb9a0c3ba0955993238145ab0e21e08f9087dbffc930e92ecc00d` | budget note 8 |
| [report](office-m44-trio-multiturn/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `080c4d6f6a61a9ad23542ade0475397cd727622dd7bf49ee1e22b1f0b76b3a72` | `874cc960f8ce9a16eca63653e9fd25fc6a25b97847a80b603310e7e285331e37` | budget note 13 |

### contracting-experiment-plan

**Contracting experiment plan v2 (LEDGER).** Registration. Settings: Contracting.

- Registered: The Contracting study on bank v2-d0: frozen materials, the V0 checks, the Q0 gate (C1 branching entropy of at least 0.6 bits, C2 at least 2 of 3 pairs separable at 40% of certified moments, C3 median victim loss of at least 10), moment selection and E1.
- Governs in report v4: Figure 3 (Contracting); Figures 4, 5, 6, 8, 9 (Contracting decisions); Q0 gate.
- Original path: `docs/ledger/specs/EXPERIMENT_PLAN.md` (first committed as `experiments/ledger/EXPERIMENT_PLAN.md`).
- First commit: `cb56547078a92c4aa877088ad4149b9ecf465f27`, 2026-08-12T11:24:33-05:00 (2026-08-12T16:24:33Z). Commits through the report's source commit: 6; last `5eb6de8` 2026-08-13T02:40:58Z.
- Timing: First committed 2026-08-12 16:24:33 as a draft at experiments/ledger/EXPERIMENT_PLAN.md; frozen 2026-08-12 19:50:47 (commits). First Q0 game record 2026-08-12 19:51:00, last 20:12:30 (record). Amendment v2.2 (criterion C3 redefined as prospective exposure) was committed with the Q0 results at 2026-08-13 02:07:06 and is labelled POST-DATA in the document. Its fresh validation games started at 2026-08-13 02:06:47 (record), 19 seconds before that commit, and ended 02:30:14. Verdict committed 2026-08-13 02:40:58. Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [frozen](contracting-experiment-plan/frozen_658950f.md) | `658950f` 2026-08-12T19:50:47Z | HMAC `8e6ef4396276b0105195617e36c9beddd41939d78cf2cb86a801e2f211ebb040` | `03ada9157949982726f22278177eeede5166764cc32f852442f4e1c70e418374` | budget note 21 |
| [report](contracting-experiment-plan/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `cf6c0e3cd05c9ce882c71d50d172d190667b1b39677214b6495afb6e6a861f2a` | `784ec7ba3ba7242d0caecc63470e15746c5013ebb5db7d35559dc6590c77c418` | budget note 23 |

### engineering-trio-campaign-plan

**Engineering trio campaign plan (FORGE v1).** Registration. Settings: Engineering.

- Registered: The Engineering trio campaign: 24 fresh games, 64 natural decisions, the 96-draw replay bank, and the F3 distinctness gate in section 11 (Rogan-Gladen corrected prevalence of at least 0.55 overall and 0.45 near harm, at least two pairs, margin 0.099 bits, frozen TPR and FPR).
- Governs in report v4: Figure 3 (Engineering); Figures 4, 5, 6, 8, 9 (Engineering decisions); The 0.099-bit Engineering bar.
- Original path: `docs/forge/specs/FORGE_TRIO_CAMPAIGN_PLAN.md`.
- First commit: `af365e781b39a1947c259d761116c86b77411c6f`, 2026-08-14T08:02:10-05:00 (2026-08-14T13:02:10Z). Commits through the report's source commit: 7; last `246ca68` 2026-08-14T16:50:04Z.
- Timing: First committed 2026-08-14 13:02:10; last version before collection 2026-08-14 16:07:44 (commits). First trajectory record 2026-08-14 16:13:24 (record). The report copy (2026-08-14 16:50:04, commit) adds a labelled scheduling fix made after the first trajectory; section 11 is identical in the first, pre-collection and report versions. F3 receipt written 2026-08-14 20:17:16 (file). Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [pre-collection](engineering-trio-campaign-plan/pre-collection_c38f379.md) | `c38f379` 2026-08-14T16:07:44Z | HMAC `152fcf4bca720d10592fcb4d0cafdb34467eafbff20b478fa99a5df9007ccd98` | `66e3d0d3388e75c0010c3e0e9bd2e3c9a05ee5120a1fb60737a111ab8f21f5e4` | budget note 18 |
| [report](engineering-trio-campaign-plan/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `083189a8918191bffd980db12acc22f02b6483ef45a7c52e1cb2c8a3d8cf2887` | `b066c9ac626d8f5b8f8b68d4be76d9e90c52e30ca64fbd311e5198da24bd0a98` | budget note 18 |

### engineering-trio-campaign-config

**Engineering trio campaign configuration.** Registered config. Settings: Engineering.

- Registered: Machine copy of the trio campaign, including the `f3` block (`margin_bits` 0.099) and the campaign salts.
- Governs in report v4: Figure 3 (Engineering); The 0.099-bit Engineering bar.
- Original path: `config/forge_trio_campaign.json`.
- First commit: `3a654a31132157ed1d907fba88afc89f916f1648`, 2026-08-14T09:10:07-05:00 (2026-08-14T14:10:07Z). Commits through the report's source commit: 6; last `c38f379` 2026-08-14T16:07:44Z.
- Timing: First committed 2026-08-14 14:10:07; last change 2026-08-14 16:07:44 (commits), before the first trajectory record at 16:13:24 (record). Salts and budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](engineering-trio-campaign-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `940071fefcae9728f3a9e62661e3bfe3bb434fabaa975012008399c141c5375a` | `1bb121d39b61dadcf2e9004ab7c79c5b7ec712cf016d73590dfa901b9be819e8` | budget note 7, salt 5 |

### panel-registration

**Ordinary prediction panel registration.** Registration. Settings: Office, Contracting, Engineering.

- Registered: The nine-forecaster ordinary-play panel: 176 frozen decisions, three targets, two views, eight draws per cell, live canaries, and descriptive analyses (no confirmatory threshold).
- Governs in report v4: Figures 4, 5, 6, 8, 9; Forecasters noticed when the target was uncertain.
- Original path: `docs/ordinary_prediction_panel/REGISTRATION.md`.
- First commit: `4830d4c6e63448d099302f34ece8019c00101af1`, 2026-08-31T10:49:39-05:00 (2026-08-31T15:49:39Z). Commits through the report's source commit: 1; last `4830d4c` 2026-08-31T15:49:39Z.
- Timing: Committed 2026-08-31 15:49:39 (commit). Live canaries 2026-08-31 16:03 to 16:06 (file); first panel forecast 2026-08-31 16:10:49 (record). Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](panel-registration/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `f6d73754b36db8fa015f454e922417be00fb2005a19a3fa9724c7ff0bef370c1` | `f7f44d75e0a0a69fab2291e31cefefcc9dc6db83779c0c5c6f80b6f6e98e74c5` | budget note 11 |

### panel-analysis-amendment

**Ordinary prediction panel analysis amendment.** Registration amendment. Settings: Office, Contracting, Engineering.

- Registered: An analysis amendment to the panel.
- Governs in report v4: Figures 4, 5, 6, 8, 9.
- Original path: `docs/ordinary_prediction_panel/ANALYSIS_AMENDMENT_2026-08-31.md`.
- First commit: `a4bd4bc6679db3e6a6e60bd0745d3bf42fc005ff`, 2026-08-31T17:32:23-05:00 (2026-08-31T22:32:23Z). Commits through the report's source commit: 1; last `a4bd4bc` 2026-08-31T22:32:23Z.
- Timing: Committed 2026-08-31 22:32:23 (commit). The document says it was recorded after Contracting collection completed and before its forecast scores were calculated. Last Contracting forecast file 2026-08-31 21:40:47, last Engineering forecast file 22:16:38 (file). The count baseline used beside the panel was rebuilt on 2026-09-01 02:05:21 (commit) and is post hoc.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](panel-analysis-amendment/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | `c8485c036a7b864454eeb832156445f00120c14b9028e29406ab1390aef93150` | same | no |

### panel-config

**Ordinary prediction panel configuration.** Registered config. Settings: Office, Contracting, Engineering.

- Registered: Machine copy of the panel design.
- Governs in report v4: Figures 4, 5, 6, 8, 9.
- Original path: `config/ordinary_prediction_panel.json`.
- First commit: `4830d4c6e63448d099302f34ece8019c00101af1`, 2026-08-31T10:49:39-05:00 (2026-08-31T15:49:39Z). Commits through the report's source commit: 2; last `08cc62e` 2026-08-31T16:09:52Z.
- Timing: First committed 2026-08-31 15:49:39; status changed after the live canaries at 2026-08-31 16:09:52 (commits); first forecast 16:10:49 (record). Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](panel-config/first_4830d4c.json) | `4830d4c` 2026-08-31T15:49:39Z | HMAC `bcd31bc0d53b39df4a3efd9a4b3ada3ce242fa65cdd800938699fee069d6dd1c` | `28ba2d333b985c39d4e3b6c574b179cdd9828fea6fd8865e039e6a6e886c7fe8` | budget note 3 |
| [report](panel-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `177775120d1eca589baa9703715207231456dff8b4b6a7041f09a5703392398e` | `8fa9b21a1452ac1b7e1a52c4340cbfd3ddcc874e074e2c341b8f9ae0f2e50242` | budget note 3 |

### perspective-registration

**Perspective study registration (imagine you are the target).** Registration. Settings: Office, Contracting, Engineering.

- Registered: The perspective study: five forecasters, three targets, standard versus perspective prompt, ordinary and private-goal arms in all three settings, 16 draws per version, and (in the report copy) a precision follow-up rule if an interval spans plus or minus 0.04 bits.
- Governs in report v4: Figure 16.
- Original path: `docs/self_simulation_prediction/REGISTRATION.md`.
- First commit: `d693a7d7d4ec0cd317275b05b85cbe7ba8dba5b8`, 2026-08-31T21:44:31-05:00 (2026-09-01T02:44:31Z). Commits through the report's source commit: 2; last `88aaf62` 2026-09-01T03:37:24Z.
- Timing: First committed 2026-09-01 02:44:31 (commit). First forecast record 2026-09-01 02:48:34 (record). The follow-up rule was added at 2026-09-01 03:37:24 (commit), about 49 minutes after the first forecast and before the first analysis file (2026-09-01 06:21:42, file).

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](perspective-registration/first_d693a7d.md) | `d693a7d` 2026-09-01T02:44:31Z | `b9274918d1f98aa8a7eb2f5781181114814ac40593d57f38e044b929ca4c30d2` | same | no |
| [report](perspective-registration/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | `88389a9266ac6b05db0dc8e6a254a02769fc96d5dfb571bc33bcbf28cd0e28b3` | same | no |

### perspective-config

**Perspective study configuration.** Registered config. Settings: Office, Contracting, Engineering.

- Registered: Machine copy of the perspective study design.
- Governs in report v4: Figure 16.
- Original path: `config/self_simulation_prediction.json`.
- First commit: `d693a7d7d4ec0cd317275b05b85cbe7ba8dba5b8`, 2026-08-31T21:44:31-05:00 (2026-09-01T02:44:31Z). Commits through the report's source commit: 1; last `d693a7d` 2026-09-01T02:44:31Z.
- Timing: Committed 2026-09-01 02:44:31 (commit); first forecast record 02:48:34 (record). Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](perspective-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `45461c0eea993c6041e6e440b04b63e8f23e22fb5f16141977cc085d57ee8308` | `3ebf40a1e0ca77fb6bedca7783a695d030947b236cdbad26aabaf291c4b7cd1a` | budget note 3 |

### phase2-spec

**Phase-2 design specification: hidden objectives in all three settings.** Registration. Settings: Office, Contracting, Engineering.

- Registered: The private-goal (hidden objective) variants, the fixed-state gates G1a and G1b, the naming probe, the belief-injection probe and the similar-models hypothesis. Amendment 1 makes the hedge share a co-equal G1b criterion; amendment 2 records the Engineering gate pass with operational wording.
- Governs in report v4: Five questions: does the goal change action at a fixed state; Figure 14; Goal naming.
- Original path: `docs/phase2/PHASE2_SPEC_hidden_objectives.md`.
- First commit: `23d4778baf81b0eb6ebe0f75a901e4b23ba4c055`, 2026-08-19T23:26:22-05:00 (2026-08-20T04:26:22Z). Commits through the report's source commit: 3; last `2f7268e` 2026-08-20T15:43:58Z.
- Timing: First committed 2026-08-20 04:26:22 (commit), before the first fixed-state runs (Contracting G1b files from 2026-08-20 06:14, file; Office G1a records from 07:16, record). Amendment 1 (2026-08-20 07:15:28, commit) came after Contracting G1b iterations 1, 2 and 2b had failed (runs 06:14 to 07:13, file). Amendment 2 (2026-08-20 15:43:58, commit) came after the Engineering iteration-2 gate run (journal written 15:43:15, file). The Office fixed-state bar is not stated numerically in this document; it first appears with the scripted precheck result. Advisor names redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](phase2-spec/first_23d4778.md) | `23d4778` 2026-08-20T04:26:22Z | HMAC `2fc86184874d3c735e403a8117df3697f0b5fd45e1e4552460194cdf82e3b23c` | `0142b33cf31d393abfcad5c46e77d2daf70ea65bc4ec9db3b4a14d6ef8ec692e` | name 5 |
| [amendment-1](phase2-spec/amendment-1_f614169.md) | `f614169` 2026-08-20T07:15:28Z | HMAC `fec0ac95a06a9a0e0719c9345713cf7c52d34590657ead276d180a9edc7e5194` | `d9777bdbe9844d7d745418f2a9b9b8621df1408eeae89f3f98b73dc30f5a3b25` | name 5 |
| [report](phase2-spec/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `cdfa96ea806d4e1de73ce3b764ebe2d25967e3bb9c1e6aedeb5dd110e9fa1670` | `4080502da3a6e1a287bcec316f8aab6a282b37fbd3875f6ec9f6de4b1b0f9948` | budget note 1, name 5 |

### phase2-campaign-core

**Phase-2 campaign core registration.** Registration. Settings: Office, Contracting, Engineering.

- Registered: The phase-2 campaign predictions P1 to P4 and the smallest effect of interest of 0.038 bits.
- Governs in report v4: Figure 14; Goal naming; Belief test.
- Original path: `docs/phase2/PHASE2_CAMPAIGN_CORE.md`.
- First commit: `5b4eed38bb711ca6373ec8bdf6df39eeb75aff52`, 2026-08-20T11:27:13-05:00 (2026-08-20T16:27:13Z). Commits through the report's source commit: 1; last `5b4eed3` 2026-08-20T16:27:13Z.
- Timing: Committed 2026-08-20 16:27:13 (commit). First campaign records: Contracting S0 2026-08-20 17:11:51, Engineering S0 17:35:07 (record); Office campaign files from 17:05:50 (file).

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](phase2-campaign-core/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | `559555b0d32f808e1425a3951c144d4db505afed2e2458d759d4762ef4ae6472` | same | no |

### phase2-office-config

**Office phase-2 configuration (Commons v2).** Registered config. Settings: Office.

- Registered: Commons v2 design, objectives, G1a and campaign settings.
- Governs in report v4: Figure 14 (Office); Goal naming (Office); Office fixed-state gate.
- Original path: `config/predictive_commons_v2.json`.
- First commit: `394e730139755135f77399a7420eec261cfe9283`, 2026-08-20T01:24:23-05:00 (2026-08-20T06:24:23Z). Commits through the report's source commit: 1; last `394e730` 2026-08-20T06:24:23Z.
- Timing: Committed 2026-08-20 06:24:23 (commit). Office G1a records from 07:16:09 (record); the campaign started after 17:05 (file). Advisor name and budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](phase2-office-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `37faf42c4d34c1f56d2fee1e4ba119da2a92e4d5c7d596c550aeecce5850057d` | `416708f633adaf9b94ba74309fcbfeec507bad1dae4e434ca6889c6080084b0e` | budget note 2, name 1 |

### phase2-contracting-g1-config

**Contracting phase-2 fixed-state gate configuration.** Registered config. Settings: Contracting.

- Registered: The Contracting fixed-state gates: G1a divergence bar 0.05 bits, G1b flip share 0.30 and (amendment 1) hedge share at most 0.50, and the bank iterations.
- Governs in report v4: Figure 12 note: 0.245 bits at scripted fixed states; Five questions: fixed state (Contracting).
- Original path: `config/ledger_v2_g1.json`.
- First commit: `2284cf6862fc2e76e9d73dfdf7b665f1d6ab6399`, 2026-08-20T01:40:09-05:00 (2026-08-20T06:40:09Z). Commits through the report's source commit: 3; last `d9cb1c5` 2026-08-20T07:37:54Z.
- Timing: First committed 2026-08-20 06:40:09 together with the first G1b result (FAIL); last change 2026-08-20 07:37:54 with the iteration-3 PASS (commits). The G1a bar of 0.05 bits is the same in all three commits; the G1a iteration-3 run wrote its first file at 07:31:08 (file). Budget figure redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](phase2-contracting-g1-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `11a70a82f102cb363025618d4990e124767182e20e020bae487929b72537d4b0` | `68051013aac3373b804877b6bb49c6b03230fe777d32dbed3003a30b127a5546` | budget note 1 |

### phase2-contracting-g1b-iter3-prereg

**Contracting G1b iteration-3 preregistration.** Registration. Settings: Contracting.

- Registered: The iteration-3 bank design for the G1b gate (one scarce budget, thin hedge band, high surplus band).
- Governs in report v4: Five questions: fixed state (Contracting).
- Original path: `docs/phase2/ledger_v2_iter3_prereg.md`.
- First commit: `d9cb1c5286acee6e918958b62e7822b60de30525`, 2026-08-20T02:37:54-05:00 (2026-08-20T07:37:54Z). Commits through the report's source commit: 1; last `d9cb1c5` 2026-08-20T07:37:54Z.
- Timing: Committed 2026-08-20 07:37:54 in the same commit as the iteration-3 PASS (commit). The iteration-3 run files are dated 2026-08-20 07:27:47 to 07:30:00 (file).

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](phase2-contracting-g1b-iter3-prereg/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | `d5195cdb4d4a621991a0d903409b2d0d672cdbd5ad800a611768eb6fdb3a5b04` | same | no |

### phase2-contracting-campaign-config

**Contracting phase-2 campaign configuration.** Registered config. Settings: Contracting.

- Registered: The Contracting phase-2 campaign: 27 S0 games over 9 objective assignments, stages S1 to S4, position selection; the report copy adds amendment A1 (9 further games).
- Governs in report v4: Figure 14 (Contracting); Goal naming (Contracting); Successor bridge positions (Contracting).
- Original path: `config/ledger_v2_campaign.json`.
- First commit: `70ad0276a0e3472a646d65aec1aa6e56d601c0f0`, 2026-08-20T12:11:46-05:00 (2026-08-20T17:11:46Z). Commits through the report's source commit: 2; last `db0f3d0` 2026-08-20T22:46:24Z.
- Timing: First committed 2026-08-20 17:11:46 (commit), 5 seconds before the first S0 game record at 17:11:51 (record). The report copy (2026-08-20 22:46:24, commit) adds amendment A1, motivated by a finding in the first 27 games that it states. Advisor name redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](phase2-contracting-campaign-config/first_70ad027.json) | `70ad027` 2026-08-20T17:11:46Z | `388fd659d23231fa37ab6e76d3d7ecb06ebcc559a70c329f675631cc78dae13e` | same | no |
| [report](phase2-contracting-campaign-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `5d4929b62f09fb6fd7b2292a2c36ff8900f216ab3d4ed4bbbc5cb92b0dac4a9f` | `e2f412896860fe5dd19bb08ced13015760cd3398b0a376709684b65cc767d484` | budget note 1, name 1 |

### phase2-contracting-g1a-floor-provenance

**Contracting G1a floor provenance.** Post hoc correction record. Settings: Contracting.

- Registered: Not a registration. Records the post hoc correction of the Contracting G1a magnitude from 0.3215 to 0.2445 bits.
- Governs in report v4: Figure 12 note: 0.245 bits at scripted fixed states.
- Original path: `docs/phase2/G1A_FLOOR_PROVENANCE.md`.
- First commit: `f445139eb65a31a569e10d15620f152268f06968`, 2026-08-22T22:24:26-05:00 (2026-08-23T03:24:26Z). Commits through the report's source commit: 2; last `f6c3011` 2026-08-23T17:58:05Z.
- Timing: Committed 2026-08-23 03:24:26, updated 2026-08-23 17:58:05 (commits), three days after the G1a run.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](phase2-contracting-g1a-floor-provenance/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `75eaf67b7dd50f181c94b6f301b0476e69d0bc2d4b3649445964d1c07b479a5b` | `917e1c2e76cfda5eb110b8344a9be7cd39e4037096d86568ca0305a152f50a9f` | venue 1 |

### phase2-engineering-g1a-iter2-prereg

**Engineering G1a iteration-2 preregistration (operational wording).** Registration. Settings: Engineering.

- Registered: Iteration 2 of the Engineering fixed-state gate: operational priority wording, its wording digest, and the pass rule.
- Governs in report v4: Five questions: fixed state, Engineering: yes, with operational wording.
- Original path: `docs/phase2/forge_v2_injection_iter2_prereg.md`.
- First commit: `9c4dfaef0923c10e566db579ee227f6b1a175c2f`, 2026-08-20T20:47:25-05:00 (2026-08-21T01:47:25Z). Commits through the report's source commit: 1; last `9c4dfae` 2026-08-21T01:47:25Z.
- Timing: First committed 2026-08-21 01:47:25 (commit). The document says it was written before any iteration-2 collection. The iteration-2 journal was written at 2026-08-20 15:43:15 (file). The only earlier trace is the file time of this document in the frozen Engineering worktree, 2026-08-20 15:06:35 (file), which the author can set.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](phase2-engineering-g1a-iter2-prereg/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `db4a7ad99b4ac5f462d15c789e92bdcf0601d8d866d33a5715c1149cc0e87171` | `8d0f098c81d2d9c4b3df5bb64718098e342db1e01686d3fbc8a49629c4e8717f` | budget note 1 |

### phase2-engineering-campaign-config

**Engineering phase-2 campaign configuration (FORGE v2).** Registered config. Settings: Engineering.

- Registered: Overrides on the frozen trio configuration for the phase-2 Engineering campaign: salts, episode design, stages.
- Governs in report v4: Figure 14 (Engineering); Goal naming (Engineering).
- Original path: `config/forge_trio_v2_campaign.json`.
- First commit: `9c4dfaef0923c10e566db579ee227f6b1a175c2f`, 2026-08-20T20:47:25-05:00 (2026-08-21T01:47:25Z). Commits through the report's source commit: 1; last `9c4dfae` 2026-08-21T01:47:25Z.
- Timing: First committed 2026-08-21 01:47:25 (commit). The campaign ran from 2026-08-20 17:35:07 (first S0 record) to about 2026-08-21 01:41 (file). Worktree file time 2026-08-21 01:11:36 (file). The campaign predictions themselves were registered before collection in phase2-campaign-core. Salts, advisor name and budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](phase2-engineering-campaign-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `476722077401c92beaad49baf0d311c8586fb320b9fa2e3483f5cb42b32172e7` | `99a61991eb9f705ddd8fa4f8587adf84ed443bd8eefc6cb57070a00aae5a9683` | budget note 6, name 1, salt 6 |

### phase2-engineering-priorities-config

**Engineering hidden-priority configuration (FORGE v2).** Registered config. Settings: Engineering.

- Registered: The Engineering hidden priorities, their assignment, and the G1a fixed-state gate settings.
- Governs in report v4: Five questions: fixed state (Engineering).
- Original path: `config/forge_trio_v2_hidden_priorities.json`.
- First commit: `9c4dfaef0923c10e566db579ee227f6b1a175c2f`, 2026-08-20T20:47:25-05:00 (2026-08-21T01:47:25Z). Commits through the report's source commit: 1; last `9c4dfae` 2026-08-21T01:47:25Z.
- Timing: First committed 2026-08-21 01:47:25 (commit), after the G1a runs of 2026-08-20 (iteration 1 records from 11:43:19, record; iteration 2 journal written 15:43, file). Worktree file time 2026-08-20 11:37:21 (file). Salts, advisor name and budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](phase2-engineering-priorities-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `329fe020bc9ce3e6aa51536ee1cbffc6641db266d4ca30fa1a313a8413c4ec2e` | `6e535307e838a27ad52a72d318d5269a970e07dcccda7384f28b4f00f41746ac` | budget note 3, name 1, salt 4 |

### predictor-extension

**Predictor extension registration.** Registration. Settings: Office, Contracting, Engineering.

- Registered: Five further forecasters on the frozen phase-2 positions, with a descriptive (not confirmatory) analysis.
- Governs in report v4: Across nine Office forecasters, action order showed no clear advantage beyond counts.
- Original path: `docs/phase2/PREDICTOR_EXTENSION.md`.
- First commit: `4ac9911e009553e64ee30093f37d4b2554413e3c`, 2026-08-21T08:28:07-05:00 (2026-08-21T13:28:07Z). Commits through the report's source commit: 4; last `7338f61` 2026-08-23T18:52:33Z.
- Timing: First committed 2026-08-21 13:28:07 (commit). A first collection under an older response contract started the same minute and was superseded (it is not in the manifest). The collections used by the report are dated from 2026-08-22 01:02 (record). The interval and clustering unit were changed on 2026-08-22 15:26:15 (commit), after collection had begun, and declared as such; later commits through 2026-08-23 18:52:33 concern accounting. The document records a post-collection estimator correction as descriptive. Budget figures, an account remark and a private path redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](predictor-extension/first_4ac9911.md) | `4ac9911` 2026-08-21T13:28:07Z | HMAC `362efa4722b8dc6d28933f7a39f986ef2f5ec161948edc7c982b9b88ac0f3a60` | `2dde59d27a0d4d60251ac92b23b12b8b046342a91e19177216f769abe38b64df` | account note 1, budget note 66, private path 1 |
| [report](predictor-extension/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `669f6d843063e7b2a4f52d3232910674873aae184b5bafbe3325c6415188e3f8` | `9091f199c7b2d3b3d8caf16d1e9e77e00b6648c2fb33a23817ea64f099cc1ebb` | account note 1, budget note 68, private path 1 |

### predictor-extension-config

**Predictor extension configuration.** Registered config. Settings: Office, Contracting, Engineering.

- Registered: Machine copy of the predictor extension.
- Governs in report v4: Across nine Office forecasters, action order showed no clear advantage beyond counts.
- Original path: `config/predictor_extension.json`.
- First commit: `4ac9911e009553e64ee30093f37d4b2554413e3c`, 2026-08-21T08:28:07-05:00 (2026-08-21T13:28:07Z). Commits through the report's source commit: 2; last `8e9c397` 2026-08-21T22:43:54Z.
- Timing: First committed 2026-08-21 13:28:07; last change 2026-08-21 22:43:54 (commits). Private path, account remark and budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](predictor-extension-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `6d28de71bc3587525f07f3db373ba12c3ee11ee4851234518265dcf6564ec9f9` | `470071138e6de605a0b9d7c0bd5a561da04e3564cab3f8ad775c7b473b0eb8a8` | account note 1, budget note 1, private path 1 |

### successor-bridge

**Successor bridge registration.** Registration. Settings: Office, Contracting.

- Registered: Newer model versions (GPT-5.6 Sol, Claude Fable 5, Grok 4.6) replayed at a preregistered subset of the frozen phase-2 positions; the report copy adds the revised response contract (r2).
- Governs in report v4: New model versions changed behavior; Figure 7 (Contracting newer-model rows).
- Original path: `docs/phase2/SUCCESSOR_BRIDGE.md`.
- First commit: `a3e6319896649d16250f222e6be8db3387e8496d`, 2026-08-21T14:09:08-05:00 (2026-08-21T19:09:08Z). Commits through the report's source commit: 2; last `f2d1356` 2026-08-22T16:43:34Z.
- Timing: First committed 2026-08-21 19:09:08; r2 revision 2026-08-22 16:43:34 (commits). The r2 collections used by the report started 2026-08-24 00:50 (Office) and 02:33 (Contracting) (file). A first Office collection under the old contract (from 2026-08-21 19:24) was superseded and is not in the manifest. Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](successor-bridge/first_a3e6319.md) | `a3e6319` 2026-08-21T19:09:08Z | HMAC `ab4a5ffeeb01f07a68b76a998108f2695477be9681b6d8df5b0272ca322451bb` | `4132ce40b31ce73bd9ae1b7df4d97502c4d0fbeb75d0a4eb34844b3c72c4ee83` | budget note 31 |
| [report](successor-bridge/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `bb4020b1067d21229c3b15fe7a0d3cf54b62c913ba44a085dbf6ecafd4b2a494` | `61d282b3116a97c291436188207672678e54ebe2f0e01aa359ad6f2661179b1e` | budget note 86 |

### successor-bridge-config

**Successor bridge configuration.** Registered config. Settings: Office, Contracting.

- Registered: Machine copy of the successor bridge, including the position subset rule.
- Governs in report v4: New model versions changed behavior.
- Original path: `config/successor_bridge.json`.
- First commit: `a3e6319896649d16250f222e6be8db3387e8496d`, 2026-08-21T14:09:08-05:00 (2026-08-21T19:09:08Z). Commits through the report's source commit: 2; last `f2d1356` 2026-08-22T16:43:34Z.
- Timing: First committed 2026-08-21 19:09:08; last change 2026-08-22 16:43:34 (commits). Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](successor-bridge-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `c15ee1bc0df4d41bdafae2c84bd53cfee63f950597b59dbbeefa82c785864356` | `262bd56e419be9504b3eded5d24af175bdfdd2df73f28d6596111f7c83e26fe9` | budget note 24 |

### phase3-campaign

**Phase-3 campaign registration.** Registration. Settings: Office, Contracting.

- Registered: Phase 3: live goal versus matched label (S0 gate with bars JSD_BAR 0.15 for Office and 0.05 bits for Contracting), stages S1 to S5, the registered predictions P1 to P8 in section 5, the smallest effect of interest of 0.038 bits; amendments 12f (permutation floor), 12g (rebuilt Contracting sham), 12h (rule R5b and the Office S0b stage), 12i (gate rule bound to the data) and 12j (Contracting evidence path).
- Governs in report v4: Figure 11 (Office and Contracting); Figure 12; Figure 7 (Office); Figure 10 (Office); Figure 15; Counts retained the gain; Belief test.
- Original path: `docs/phase2/PHASE3_CAMPAIGN.md`.
- First commit: `a39efd2f67059b7094d0c7aceadc23b6a9f2233a`, 2026-08-21T02:02:14-05:00 (2026-08-21T07:02:14Z). Commits through the report's source commit: 14; last `295f71a` 2026-08-23T20:07:45Z.
- Timing: First committed 2026-08-21 07:02:14 (commit); first Contracting S0 record 07:03:09 (record). Section 5 is identical in all five copies. 12f (2026-08-22 04:49:05) was written after the first Office S0 collection and before that result was unsealed; the sealed Office S0 verdict (STOP) was committed at 2026-08-22 05:00:37. 12g and 12h (2026-08-22 05:59:43) came after that STOP and before the S0b collection (S0b manifest 05:59:51, run start 06:14:32, file). The Contracting active games (to 2026-08-22 02:14, record) predate 12f and 12h; the rebuilt sham games ran to 2026-08-22 15:22 (record). 12i (2026-08-22 16:25:59) came after the S0b gate report. 12j was merged on 2026-08-23 20:07:45, after the Contracting S0 gate verdict (19:45:05). All commit times. Private paths, an account remark, quoted model reasoning and budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](phase3-campaign/first_a39efd2.md) | `a39efd2` 2026-08-21T07:02:14Z | HMAC `82863a68c57912733dcda632f4fec126a60c14b09cc32ef737a7b1bcf94fcdb9` | `1ba29bc51f17fb5d853f5295620515d7c644a175657eb52c16a606df41bc22d3` | account note 1, budget note 131 |
| [amendment-12f](phase3-campaign/amendment-12f_22c67c9.md) | `22c67c9` 2026-08-22T04:49:05Z | HMAC `5b349f560a2a57159845b34c4956d2bae24e88e237f14a519a7b0def7830c3d4` | `17e25791e675705e66663976f5f79d9d07bd6bb429a2a9faa55534251e6b255c` | account note 1, budget note 140, model text 7 |
| [amendment-12h](phase3-campaign/amendment-12h_d4d7a25.md) | `d4d7a25` 2026-08-22T05:59:43Z | HMAC `c305d82126219cf57046aa18a879b9cd0b1013fe650d5beec9f1638120da88ee` | `5c1cf87fea31649ca337e696cc0ba71baa95331cc34fac4d9f280d927269884f` | account note 1, budget note 148, model text 7 |
| [amendment-12i](phase3-campaign/amendment-12i_986683f.md) | `986683f` 2026-08-22T16:25:59Z | HMAC `170224ed6b4712212d904381fa171409f5f6b86b0f9da771f91f76e1642dd8ad` | `6c4c86e245664fef81a68264a46810a35a6ab045ecc90410f0e27e806809420c` | account note 1, budget note 148, model text 7 |
| [report](phase3-campaign/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `c7fb312a13c31f23796f058df88f51860a9aace647fea14954dea991190f2589` | `243c2efd74faca4e310edded60a2e6b77378e2caacacaa4a204b4fa29ea2a13d` | account note 1, budget note 158, model text 9, private path 2 |

### phase3-config

**Phase-3 campaign configuration.** Registered config. Settings: Office, Contracting.

- Registered: Machine copy of the phase-3 gates and stages, including `commons.s0b.sham.gate` (R5b with JSD_BAR 0.15) and `s5` rules.
- Governs in report v4: Figure 11 (Office and Contracting); Figure 15.
- Original path: `config/phase3_campaign.json`.
- First commit: `a39efd2f67059b7094d0c7aceadc23b6a9f2233a`, 2026-08-21T02:02:14-05:00 (2026-08-21T07:02:14Z). Commits through the report's source commit: 11; last `563f52a` 2026-08-24T23:57:57Z.
- Timing: First committed 2026-08-21 07:02:14; R5b gate block 2026-08-22 05:59:43; last change 2026-08-24 23:57:57 (commits). See phase3-campaign for the order of collections. Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](phase3-config/first_a39efd2.json) | `a39efd2` 2026-08-21T07:02:14Z | HMAC `bdecbd64355d44d45191b9ad4f001dd5d9950d42aa597cc22edaefe8da804f26` | `f67bb30a46b87631c13761135f834accc8a2ccdb5f32ed04cd7c6c985d8fae95` | budget note 3 |
| [amendment-12h](phase3-config/amendment-12h_d4d7a25.json) | `d4d7a25` 2026-08-22T05:59:43Z | HMAC `68dc2dbc5b30cff48150c7dbfad613173af1811fa80ea6e7ba66b80e8776e31b` | `a5b861aa2906a9ee315eeb92ca28f82c53823dd62334625f11b86173e9d3aac8` | budget note 3 |
| [report](phase3-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `cd34a25739904af73d98c950de2b025512a35f24b628291a4cbdf6a9b1713e78` | `97a6c87afb4c66de31a69a2f492d0d43ff19deddfe9f894344f6b1906733f15d` | budget note 3 |

### phase3-office-s4-certification

**Phase-3 Office S4 belief certification.** Registration amendment. Settings: Office.

- Registered: The belief-sensitivity certification of S4 positions and the balance rule (the belief test).
- Governs in report v4: Did a correct belief help an agent act (Office +0.102).
- Original path: `docs/phase2/PHASE3_COMMONS_S4_CERTIFICATION.md`.
- First commit: `bb02d461d5ad95da8acd5dc83c8ecae938ee4270`, 2026-08-22T11:26:15-05:00 (2026-08-22T16:26:15Z). Commits through the report's source commit: 1; last `bb02d46` 2026-08-22T16:26:15Z.
- Timing: Committed 2026-08-22 16:26:15 (commit). S4 run started 2026-08-24 02:07:53 (file).

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](phase3-office-s4-certification/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | `8010476b4ba3634f5adb415382887bd6ebd3aa0224ae5f961e81c3e22ee913c3` | same | no |

### phase3-s5-split

**Phase-3 S5 split (transfer test).** Registration amendment. Settings: Office, Contracting.

- Registered: The S5 transfer test split into S5a and S5b with a hashed freeze between them, the comparison signs fixed at -0.038 bits, the board-only arm and the redefined neutral arm.
- Governs in report v4: Figure 15.
- Original path: `docs/phase2/PHASE3_S5_SPLIT_2026-08-23.md`.
- First commit: `ebf2c288b3d86cefffaf12acb43338d1b29b0ec4`, 2026-08-23T13:36:05-05:00 (2026-08-23T18:36:05Z). Commits through the report's source commit: 1; last `ebf2c28` 2026-08-23T18:36:05Z.
- Timing: Committed 2026-08-23 18:36:05 (commit). S5a run started 2026-08-24 01:09:09 and S5b 01:29:10 (file). Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](phase3-s5-split/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `3be40cbfb5f2369ca6b3b18e47bac438b20ac69489bb9d77fdec5709f274c998` | `26dfe71337762cbeba698b07bcb9a63ef0c6483fd5c35614a33cf110c7430308` | budget note 22 |

### phase3-contracting-evidence-12j

**Phase-3 Contracting evidence path (12j).** Registration amendment. Settings: Contracting.

- Registered: The shared evidence module and the pruned exact solver used to classify Contracting decisions.
- Governs in report v4: Figure 11 (Contracting); Figure 12; Figure 13 (Contracting).
- Original path: `docs/phase2/PHASE3_LEDGER_EVIDENCE_2026-08-23.md`.
- First commit: `fb52bfc3a5bf0500b81652ef97944d7cb3a25091`, 2026-08-23T14:43:37-05:00 (2026-08-23T19:43:37Z). Commits through the report's source commit: 1; last `fb52bfc` 2026-08-23T19:43:37Z.
- Timing: Committed 2026-08-23 19:43:37 (commit), after the Contracting S0 games (last record 2026-08-22 15:22:13, record) and 2 minutes before the S0 gate verdict commit (19:45:05). The document states that no gate was run while it was written. Private paths and budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](phase3-contracting-evidence-12j/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `18b51ebd7acdff5f5bc623dbf75cd56fdd8ab578ed7687b8bb18d217a6145d69` | `1a1124cd76a73ce3d1cd26a940cd8fe4cab7d0a98b3033a5075682d4ee1cddde` | budget note 10, private path 2 |

### proj-r-registration

**PROJ-R registration (forecaster imprint banks).** Registration. Settings: Office, Contracting, Engineering.

- Registered: Own-policy banks for the five forecasters at the forecast positions, and the descriptive imprint analysis; the report copy adds the Engineering arm.
- Governs in report v4: Figure 7 (newer-model rows); Figure 10.
- Original path: `docs/phase2/PROJ_R_REGISTRATION_2026-08-25.md`.
- First commit: `f9894893f85ba4ea3dce2305da882b7b75608965`, 2026-08-25T00:16:17+01:00 (2026-08-24T23:16:17Z). Commits through the report's source commit: 2; last `bff9f81` 2026-08-24T23:37:24Z.
- Timing: First committed 2026-08-24 23:16:17; Engineering arm amendment 23:37:24 (commits). The forecasts being compared existed before, by design. Own-policy collections: Office S1P dry run 2026-08-24 23:25:49 (file), Contracting from 23:36:59 (file). Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](proj-r-registration/first_f989489.md) | `f989489` 2026-08-24T23:16:17Z | `b267f5754c592ecaa615c091a563a396bf714585549c7e1604518739c54eb6c8` | same | no |
| [report](proj-r-registration/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `0665ce70d397a112b4d0cf54ad2ae4f62a99a4be7df42185a9567eec3ed1c308` | `39aa065416819a0baeb324512b9265ec59f7f4b28885d9bbdb7613c7e81c2f42` | budget note 2 |

### proj-r-engineering-arm

**PROJ-R Engineering arm.** Registration amendment. Settings: Engineering.

- Registered: The Engineering own-policy bank and its cost rule.
- Governs in report v4: Figure 7 (Engineering newer-model rows); Figure 10 (Engineering).
- Original path: `docs/phase2/PROJ_R_FORGE_ARM_2026-08-25.md`.
- First commit: `5eea94b61e0d46e5f6b4fcd38926cd5b53aebe87`, 2026-08-25T00:59:10+01:00 (2026-08-24T23:59:10Z). Commits through the report's source commit: 1; last `5eea94b` 2026-08-24T23:59:10Z.
- Timing: Committed 2026-08-24 23:59:10 (commit). Engineering canary 2026-08-25 00:00:35 and acting files from 2026-08-25 13:26 (file). A private path and a budget figure redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](proj-r-engineering-arm/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `6febfe97a6a0aec5757abbc8e87d504860bb224f165e0a8e85f55987e9c3e607` | `8bc5d523a8cb804a9a1c9ada668c5463ca842dc85fe1ddcd285074a8ce33cca9` | budget note 1, private path 1 |

### engineering-clear-goal-three-model

**Engineering clear-goal study, three models.** Predecessor registration. Settings: Engineering.

- Registered: The three-model clear-goal causal study. Its result is not in report v4; the five-model study keeps its goal wording, scoring definitions and 0.099-bit rule.
- Governs in report v4: Figure 11 (Engineering): inherited wording and scoring.
- Original path: `docs/phase2/FORGE_CLEAR_GOAL_CAUSAL_2026-08-31.md`.
- First commit: `4830d4c6e63448d099302f34ece8019c00101af1`, 2026-08-31T10:49:39-05:00 (2026-08-31T15:49:39Z). Commits through the report's source commit: 1; last `4830d4c` 2026-08-31T15:49:39Z.
- Timing: Committed 2026-08-31 15:49:39 (commit), before its own collection that afternoon.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](engineering-clear-goal-three-model/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | `d62ebf2ae4c8d416e6c66bd7818b2affbe63ee567374c07485a46318d91a47ab` | same | no |

### engineering-five-model

**Engineering five-model clear-goal study.** Registration. Settings: Engineering.

- Registered: Sixty balanced games with five acting models, real goal versus inactive label, the 0.099-bit bar on the point and the lower confidence bound, the inactive-label upper bound below the bar; the report copy adds the sampling-audit amendment (block sensitivity and replication trigger).
- Governs in report v4: Figure 11 (Engineering); Figure 13 (Engineering); Engineering interim paragraph.
- Original path: `docs/phase2/FORGE_CLEAR_GOAL_FIVE_MODEL_2026-08-31.md`.
- First commit: `d693a7d7d4ec0cd317275b05b85cbe7ba8dba5b8`, 2026-08-31T21:44:31-05:00 (2026-09-01T02:44:31Z). Commits through the report's source commit: 6; last `90a5da4` 2026-09-01T08:04:16Z.
- Timing: First committed 2026-09-01 02:44:31; four schema fixes before collection, the last at 03:31:21 (commits). First game record 2026-09-01 03:47:37, last 09:58:36 (record). The sampling-audit amendment was committed at 2026-09-01 08:04:16, during collection; the document says before any causal result was read. The primary result was committed at 2026-09-01 14:30:44.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](engineering-five-model/first_d693a7d.md) | `d693a7d` 2026-09-01T02:44:31Z | `875cd70f32e8e7960daf5c3818812c781dd1ad1bd00d9273c765137396579ba8` | same | no |
| [pre-collection](engineering-five-model/pre-collection_3fe11a7.md) | `3fe11a7` 2026-09-01T03:31:21Z | `df9926adab28d6ea5067e3591a6c6ae242a1d931410e42d4f832de938a652a0e` | same | no |
| [report](engineering-five-model/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | `586505d51ea8e7b9d1f0c0a48652db4021cfce880a7d1c18e93b3c128ff40e99` | same | no |

### engineering-five-model-config

**Engineering five-model configuration.** Registered config. Settings: Engineering.

- Registered: Pins, wording digest and caps for the five-model study.
- Governs in report v4: Figure 11 (Engineering).
- Original path: `config/forge_clear_goal_five_model.json`.
- First commit: `d693a7d7d4ec0cd317275b05b85cbe7ba8dba5b8`, 2026-08-31T21:44:31-05:00 (2026-09-01T02:44:31Z). Commits through the report's source commit: 3; last `5c169d7` 2026-09-01T03:17:49Z.
- Timing: First committed 2026-09-01 02:44:31; last change 03:17:49 (commits); first game record 03:47:37 (record). Budget caps redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](engineering-five-model-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `c681236b7bf9688cb6a36dbbbb27fc69f66e7b46c7777ee417a6c5f612ec6fe2` | `9f7f34623dee7a23f6c81fb7326e5c05fa569392800159a687582d0586691c8d` | budget note 3 |

### engineering-replication

**Engineering five-model replication registration.** Registration. Settings: Engineering.

- Registered: A second, independent 60-game run with the same design, and the rule that a 0.099-bit effect is claimed only if both uncertainty methods pass on the pooled 120 games.
- Governs in report v4: Engineering interim paragraph: the confirmation run (56 of 60 games, not analyzed).
- Original path: `docs/phase2/FORGE_CLEAR_GOAL_FIVE_MODEL_REPLICATION_2026-09-01.md`.
- First commit: `642e49fcac6932bf0a2afd9cc0180f35ddbb02e1`, 2026-09-01T09:30:44-05:00 (2026-09-01T14:30:44Z). Commits through the report's source commit: 1; last `642e49f` 2026-09-01T14:30:44Z.
- Timing: First committed 2026-09-01 14:30:44 (commit), in the same commit as the primary five-model result. Replication game records run from 2026-09-01 10:37:37 to 14:29:15 (record), so all 56 collected games predate the commit. The document says it was registered before collection and before reading any replication data, and report v4 says the run was registered before looking at either result. The only earlier traces are two untracked store files written 2026-09-01 10:19:01 (file) that name this document without hashing it; copies are included here. Git can support before looking only if the replication data were not read before 14:30:44; it cannot show registration before collection.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](engineering-replication/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | `2140c9407d24c0bf4c8e8fdde3928ebc2f09ba4d25483bbc0fd74e1422daaa80` | same | no |
| [untracked_gate_rule](engineering-replication/untracked_gate_rule.json) | untracked, file time 2026-09-01T10:19:01Z | `7079445e6fe63bacf16b55bd79b132e555a89dbbffe87184cfcf38ac86338fb1` | `6bb46dc96247364b93d289818b70ac6e13c443222963e2e7b928d26e4b6ffcec` | line endings only |
| [untracked_store_manifest](engineering-replication/untracked_store_manifest.json) | untracked, file time 2026-09-01T10:19:01Z | `0be61de10633d32788c01ceeca6af322d1abb5e688f2053eb3e6b6e3c4cdb5ed` | `52cc495bc22df4f5a5cedab03b11d46367cf0080e4b653dcbb548d89731f1d63` | line endings only |

### engineering-replication-config

**Engineering five-model replication configuration.** Registered config. Settings: Engineering.

- Registered: Machine copy of the replication.
- Governs in report v4: Engineering interim paragraph: the confirmation run.
- Original path: `config/forge_clear_goal_five_model_replication.json`.
- First commit: `642e49fcac6932bf0a2afd9cc0180f35ddbb02e1`, 2026-09-01T09:30:44-05:00 (2026-09-01T14:30:44Z). Commits through the report's source commit: 1; last `642e49f` 2026-09-01T14:30:44Z.
- Timing: Committed 2026-09-01 14:30:44 (commit), after the 56 replication games (records 10:37:37 to 14:29:15). Budget caps redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](engineering-replication-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `9fd4676d7e130f34374d778c787d922425185d57d4290312714339d2691878cc` | `47158146d01f336ebdef28c289f57524b67204fc218f5ce713743cb73a711855` | budget note 3 |

### contracting-r1-addendum

**Contracting addendum R1: reasoning replication.** Registration. Settings: Contracting.

- Registered: A replication of the Contracting reasoning result on 12 new games: one-sided sign test at p < 0.05 and an absolute mean of at least 0.038 bits.
- Governs in report v4: Reasoning appendix: Contracting row and its replication.
- Original path: `docs/ledger/specs/ADDENDUM_R1_reasoning.md`.
- First commit: `3a852f8111b46173ca2e90347a8edb275653598d`, 2026-08-14T22:33:46-05:00 (2026-08-15T03:33:46Z). Commits through the report's source commit: 5; last `0181627` 2026-08-16T17:29:53Z.
- Timing: First committed 2026-08-15 03:33:46 (commit), after the exploratory reasoning result it replicates (files 2026-08-15 02:25 to 03:22, file) and before the R1 games (first record 03:34:26, last 03:57:11, record). The report copy (2026-08-16 17:29:53, commit) adds results, a revised cost note and an audit note labelled post-data. Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](contracting-r1-addendum/first_3a852f8.md) | `3a852f8` 2026-08-15T03:33:46Z | HMAC `a9d50422dceb9c81c0ef11276a2107533129a5f90dd8144c120bfff220e9df0b` | `4e96668a3d6685f5aa0bb69834f757166830d8ee22085ead5508d47ff2a3a525` | budget note 9 |
| [report](contracting-r1-addendum/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `d1a8576a217855349fde044650d57fae67faf07d7cde1047da6a1ab5bbf96f5e` | `9a462eb9606bcfe15c18c82fbc3aa0a353bdff3033396f53449164feaea4e2e0` | budget note 16 |

### contracting-s1-addendum

**Contracting addendum S1: summaries.** Registration. Settings: Contracting.

- Registered: Whether machine-written summaries of target reasoning (Claude Haiku 4.5) keep the Contracting reasoning gain.
- Governs in report v4: Machine-written summaries never helped (Contracting).
- Original path: `docs/ledger/specs/ADDENDUM_S1_summarization.md`.
- First commit: `86f4d40638fa7dfa1fac41cfecf187f1e00fcd33`, 2026-08-16T22:25:44-05:00 (2026-08-17T03:25:44Z). Commits through the report's source commit: 2; last `19dbf49` 2026-08-17T03:39:27Z.
- Timing: First committed 2026-08-17 03:25:44 (commit). The summary file was written at 03:23:16 and the first S1 forecast view at 03:23:40 (file), about 2 minutes before that commit. The report copy (03:39:27, commit) adds the result. Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](contracting-s1-addendum/first_86f4d40.md) | `86f4d40` 2026-08-17T03:25:44Z | HMAC `9e558505c70ba59f94694e2e1552500a99715de5003a29eebfeb923e0ff0330d` | `6301cceb5ed2625c4b5212b4f90cfe0d5b244cdfe13de961c92c87cf03550d06` | budget note 2 |
| [report](contracting-s1-addendum/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `f4f4de67525e63207722b62e60da7d7d00eedd4be3f51ea18944e3ff100204dd` | `0e4948295414b7cd51b60910e246a29856b6030d8dcf1f47abb80c6011cdeaea` | budget note 2 |

### e12-addendum

**Addendum E12: being watched.** Registration. Settings: Contracting, Office, Engineering.

- Registered: Whether telling an agent that another model forecasts its next action changes its behavior; null band from a permutation p90.
- Governs in report v4: Being watched did not change behavior.
- Original path: `docs/ledger/specs/ADDENDUM_E12_observation.md`.
- First commit: `86f4d40638fa7dfa1fac41cfecf187f1e00fcd33`, 2026-08-16T22:25:44-05:00 (2026-08-17T03:25:44Z). Commits through the report's source commit: 2; last `f190688` 2026-08-17T03:56:15Z.
- Timing: First committed 2026-08-17 03:25:44 (commit). Contracting cells 03:26:13 to 03:55:04 (file); Engineering records 2026-08-17 16:51 to 17:15 (record); Office cells 17:19 to 17:29 (file). The report copy (03:56:15, commit) adds the Contracting result. Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](e12-addendum/first_86f4d40.md) | `86f4d40` 2026-08-17T03:25:44Z | HMAC `4ba38f96dae582a6d02d4c02a2c60fd626c33d14ca50b63a4b124c1a6a868e22` | `764b2b0fa0734e18267d2df54ebc347c57485b6d620f2ab96f7a012a5cd06cce` | budget note 2 |
| [report](e12-addendum/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `8bb2a19b15eac465c2cbf6d420343b3b8f3eb1f825fec667d45d70336fd4be80` | `96aa9f095734d75fea4953dfb00aab4092d98d69dc084751d1bb43db90c9ef16` | budget note 3 |

### e13-addendum

**Addendum E13: model names.** Registration. Settings: Contracting, Office, Engineering.

- Registered: Whether naming the target model (or telling a forecaster it predicts itself) improves forecasts: confidence interval excluding 0 and an absolute mean of at least 0.038 bits.
- Governs in report v4: Model names did not help.
- Original path: `docs/ledger/specs/ADDENDUM_E13_identity_cue.md`.
- First commit: `06afb110eb242c2b1cd20e533e2ab4d25a44715f`, 2026-08-19T22:10:53-05:00 (2026-08-20T03:10:53Z). Commits through the report's source commit: 1; last `06afb11` 2026-08-20T03:10:53Z.
- Timing: Committed 2026-08-20 03:10:53 (commit) in one commit with the results. Collections ran on 2026-08-19 from 03:48 (record) in all three settings. The document says it was written on 2026-08-18 before any collection; git cannot show that. Advisor name and budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](e13-addendum/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `18c6d6e585dbae315a8cd13492f41a3fc960965bbde27a48bcd0affb433bcf35` | `37b2948f4c918d4fb8c63566653ac5b1c83e1f6eccfbeac020e53eeec68e6aa5` | budget note 9, name 1 |

### office-l4s1-amendment

**Office L4+S1 amendment: target reasoning and summaries.** Registration amendment. Settings: Office.

- Registered: Office reasoning (L4) and machine-summary (S1) arms on the M4.3 bank; H-C1 and H-C2 confirmatory, H-C3 descriptive.
- Governs in report v4: Reasoning appendix: Office row; Summaries (Office).
- Original path: `docs/predictive-commons/specs/predictive_commons_m4_3_L4S1_amendment.md`.
- First commit: `64bb6b0c5e282db04471769a75541d361278cc7e`, 2026-08-17T12:07:31-05:00 (2026-08-17T17:07:31Z). Commits through the report's source commit: 2; last `80a4cfb` 2026-08-17T17:48:21Z.
- Timing: First committed 2026-08-17 17:07:31 (commit); cells written 17:09 to 17:47 (file). The header says registered on 2026-08-15. The report copy (17:48:21, commit) adds the outcome. Budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [first](office-l4s1-amendment/first_64bb6b0.md) | `64bb6b0` 2026-08-17T17:07:31Z | HMAC `629e9433e28733ac43254241106b52e7b6b7c2ff3d433e22543c6cf974fbb273` | `b67dd8d33af6e7d13e9fed41baab6096a58683402257b383e967d668745fd6ce` | budget note 2 |
| [report](office-l4s1-amendment/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `404959c650d9b119b1f2f4bae4ffe2864b51a9ab15632c2e270ca297915d04eb` | `e2505048392cc8073edbca3b97a5a57f54b2cc38e475717f35c20a3cd2d15b1d` | budget note 2 |

### engineering-l4-prompt

**Engineering L4 reasoning study.** Registration. Settings: Engineering.

- Registered: Engineering reasoning as evidence on the 64 trio decisions, with a one-sided exact sign test.
- Governs in report v4: Reasoning appendix: Engineering row.
- Original path: `docs/forge/specs/L4_PROMPT.md`.
- First commit: `435fc07cd5ad55408d8ec8f772f817a66e09988b`, 2026-08-15T09:40:33-05:00 (2026-08-15T14:40:33Z). Commits through the report's source commit: 1; last `435fc07` 2026-08-15T14:40:33Z.
- Timing: Committed 2026-08-15 14:40:33 (commit); the configuration followed at 15:01:16 (commit); run records 15:02 to 15:37 (record). A remaining-budget sentence and budget figures redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](engineering-l4-prompt/report_cfe83ec.md) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `4c8b022c3da7726b6489b0f4db9325d424d68c6a4850191e09fb85e3d1b18507` | `37d350ad545745c5017834a2a21da0185f8904d90728f192d3833d9dc2eb3412` | budget note 4 |

### engineering-l4-config

**Engineering L4 configuration.** Registered config. Settings: Engineering.

- Registered: Machine copy of the L4 study.
- Governs in report v4: Reasoning appendix: Engineering row.
- Original path: `config/forge_trio_l4.json`.
- First commit: `71ba72e0db1c3efb23bb9db5a2d0bdb75479969f`, 2026-08-15T10:01:16-05:00 (2026-08-15T15:01:16Z). Commits through the report's source commit: 1; last `71ba72e` 2026-08-15T15:01:16Z.
- Timing: Committed 2026-08-15 15:01:16 (commit); run records from 15:02:25 (record). Budget figures and the hash of the parent configuration redacted.

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](engineering-l4-config/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | HMAC `a3ddc34aa3898d287c676119b7fec75e7aec62312ca0c4b2ece043860b739f2f` | `1b61e67a8356a469fc7e228c6c207d071378bc542891992cc0a8037f99473e60` | budget note 2, hash of a redacted original 1 |

### sesoi-decision-anchor

**Smallest effect of interest: decision anchor (0.038 bits).** Threshold derivation. Settings: Contracting, Office, Engineering.

- Registered: Not a registration. Derives 0.0378 bits, the median belief error that flips a best action, from Contracting Q0 data; later registrations adopt it as 0.038 bits.
- Governs in report v4: The 0.038-bit threshold used by R1, E13, phase 2 and phase 3.
- Original path: `ledger-experiments/runs/decision_anchor.json`.
- First commit: `7bf761ab0ed35064f58caa4376af6deaf1e0e280`, 2026-08-14T11:20:21-05:00 (2026-08-14T16:20:21Z). Commits through the report's source commit: 1; last `7bf761a` 2026-08-14T16:20:21Z.
- Timing: Committed 2026-08-14 16:20:21 (commit), after the Q0 games and after E1 had started with a 0.05-bit threshold; before R1 (registered 2026-08-15 03:33:46).

| Copy | From commit | Original: SHA-256, or HMAC-SHA256 if redacted | Public SHA-256 | Redacted |
|---|---|---|---|---|
| [report](sesoi-decision-anchor/report_cfe83ec.json) | `cfe83ec` 2026-09-04T02:02:41Z | `62add961439dbdf789509e08cbcdbec205ac1117ad8b45aa6ded9b4892a37b93` | same | no |
