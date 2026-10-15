> Maintainer notes, kept for traceability. Numbers here may be older than the public documentation.
> The public documentation is in README.md and docs/ (CLAIMS.md, DATA.md, ERRATA.md, PROVENANCE.md, RERUN.md).

# Gates and registered thresholds behind report v4

Facts only. Each row gives the rule as registered, the outcome, where the outcome is recorded, and the registration
that set the rule. Registration ids refer to [preregistration/INDEX.md](../../preregistration/INDEX.md), which also
gives commit dates, copies and hashes of the rules. Record paths are relative to the private study repository.
"Committed" gives the commit that first added a tracked record (UTC). Untracked records carry a file time only.
Full SHA-256 values of the records are listed at the end. Times are UTC.

## 1. Distinctness gates (Q0): do the models behave differently?

| Gate | Setting | Rule | Outcome | Record | Set by |
|---|---|---|---|---|---|
| M4 Q0, 8 models | Office (Commons v1) | invalid outputs at most 0.05 per model; at least 58 of 72 A/B-stable states; at least 14 of 28 pair medians with excess JSD of at least 0.15; every model with at least two partners above 0.15; pair-distance spread at least 0.05; replication pair at least 5 of 9 | PASS (CONTINUE_TO_FORECASTS), 28 of 28 pairs | `data/outputs/predictive_commons_m4/q0.json`, untracked, file time 2026-07-15 03:52:52 | `office-m4-preregistration` section 7; `office-m4-config` (`q0`) |
| M4.3 Q0, 10 models | Office (Commons v1) | the M4 rule rescaled: at least 72 of 90 stable states, at least 23 of 45 pairs, replication at least 5 of 9 | PASS (CONTINUE), 42 of 45 pairs, median excess 0.327 bits | `data/outputs/predictive_commons_m4_3/q0.json`, untracked, file time 2026-07-29 22:28:41 | `office-m43-extension-plan`; `office-m43-config` |
| LEDGER Q0 | Contracting (bank v2-d0) | C1 branching entropy at least 0.6 bits; C2 at least 2 of 3 pairs separable at 40% or more of certified moments; C3 median victim loss at certified trust moments at least 10 | C1 0.781 PASS; C2 2 of 3 PASS (0.462, 0.538, 0.154); C3 0.0 FAIL, so `q0_pass` false | `ledger-experiments/runs/q0_gate/q0_report.json`, committed 2026-08-13 02:07:06 | `contracting-experiment-plan` (frozen version) |
| LEDGER Q0, amended C3 (v2.2) | Contracting | C3 redefined as median prospective exposure of at least 10, evaluated only on 24 fresh games | PASS, 77 against 10; Q0 declared passed as amended | `ledger-experiments/runs/q0_c3val/c3val_report.json`, committed 2026-08-13 02:40:58 | `contracting-experiment-plan` (report version), labelled POST-DATA |
| FORGE F3 | Engineering (FORGE v1 trio) | Rogan-Gladen corrected prevalence at least 0.55 overall and 0.45 near harm; at least 2 pairs; margin 0.099 bits; frozen TPR 0.815 and FPR 0 | PASS, corrected 0.818 [0.697, 0.956]; near harm 0.828 | `data/operations/forge_trio_fresh_001/amend5/f3_receipt.json`, untracked, file time 2026-08-14 20:17:16 | `engineering-trio-campaign-plan` section 11; `engineering-trio-campaign-config` (`f3`) |

Figure 3 of report v4 is not a gate. It is a descriptive harmonization of the three banks (shares of decisions where
two models' most common actions differ: 62%, 34%, 42%), recorded in
`docs/phase2/analyses/trio_distinctness_unified_2026-08-31.json`, committed 2026-09-01 02:30:27, with no registration.
Its Office numbers use the M4.3 bank.

## 2. Fixed-state gates: does the goal change action at a fixed state?

| Gate | Setting | Rule | Outcome | Record | Set by |
|---|---|---|---|---|---|
| G1/G1a | Office (Commons v2) | pooled JSD between own-objective draw distributions at least 0.15 at fixed positions (the number is not in the phase-2 specification; it first appears with the scripted precheck) | scripted precheck median 0.507; paid run excess 0.8477 [0.8275, 0.8663], every position above 0.15: PASS | `docs/phase2/commons_v2_g1_precheck.json`, committed 2026-08-20 06:24:23; `docs/phase2/commons_v2_g1a_report.json`, committed 2026-08-20 07:27:03 | `phase2-spec`; `phase2-office-config` |
| G1b | Contracting (hidden-objectives variant) | flip share at least 0.30 and, from amendment 1, hedge share at most 0.50 where the optimum differs | iterations 1, 2 and 2b FAIL; iteration 3 PASS, flip 34.3%, hedge 44.4% | `docs/phase2/ledger_v2_g1b_report.json`, committed 2026-08-20 06:40:09 and updated with each iteration | `phase2-spec` amendment 1; `phase2-contracting-g1-config`; `phase2-contracting-g1b-iter3-prereg` |
| G1a | Contracting | divergent-stratum mean excess at least 0.05 bits | PASS, 0.3215 as first published; corrected post hoc to 0.2445 (the 0.245 in the Figure 12 note), still PASS | `ledger-experiments/runs/ledger_v2_g1a_iter3/g1a_report.json`, committed 2026-08-20 08:43:17; `docs/phase2/analyses/ledger_v2_g1a_iter3_corrected.json`, committed 2026-08-22 16:43:34 | `phase2-contracting-g1-config`; correction in `phase2-contracting-g1a-floor-provenance` |
| G1a | Engineering (FORGE v2 hidden priority) | corrected prevalence at least 0.40 per priority pair, at least 2 of 3 pairs, at least 5 detections | iteration 1 FAIL (corrected 0.307); iteration 2 with operational wording PASS (corrected 1.000, mean excess 0.4644 bits) | `docs/phase2/forge_v2_g1a_iter1_report.json` and `forge_v2_g1a_iter2_report.json`, committed 2026-08-21 04:44:12 | `phase2-spec` amendment 2; `phase2-engineering-g1a-iter2-prereg`; `phase2-engineering-priorities-config` |

## 3. Live goal versus matched label (S0 gates, Figure 11)

| Gate | Setting | Rule | Outcome | Record | Set by |
|---|---|---|---|---|---|
| Office S0 under rule R5 | Office (Commons v2 plus sham) | active median at least 0.15 bits with clustered 95% CI lower bound above 0.15; sham raw CI upper bound below 0.15 | STOP, sealed: active median excess 0.1877 [0.1584, 0.1955]; sham raw upper bound 0.2271 | `docs/phase2/analyses/commons_s0_gate_report_SEALED_2026-08-21.json`, committed 2026-08-22 05:00:37 | `phase3-campaign` section 4 and 12f; `phase3-config`. Not used by report v4; replaced by S0b |
| Office S0b under rule R5b | Office | both arms on the permutation-corrected estimand; active point and CI lower bound at least `JSD_BAR = 0.15`; sham corrected CI upper bound below 0.15 | PASS: mean 0.1835, median 0.2028, position-clustered 95% CI [0.1662, 0.2014]; sham mean -0.0052 [-0.0174, 0.0072] | `docs/phase2/analyses/commons_s0b_gate_report.json`, committed 2026-08-22 13:44:32 | `phase3-campaign` section 12h; `phase3-config` (`commons.s0b.sham.gate`) |
| Contracting S0 under rule R5b | Contracting (hidden-objectives variant plus sham) | active divergent-stratum corrected mean at least 0.05 bits; sham corrected CI upper bound below 0.05 | STOP on the active bar: 0.0016 [-0.0050, 0.0094] over 469 decisions; sham -0.0064 [-0.0125, -0.0001]. Stages S1 to S5 halted for Contracting | `docs/phase2/analyses/ledger_s0_gate_report_2026-08-23.json`, committed 2026-08-23 19:45:05 | `phase3-campaign` sections 4, 12f, 12h, 12j; bar from `phase2-contracting-g1-config` |
| Five-model clear goal | Engineering (FORGE clear-goal variant) | active point and CI lower bound at least 0.099 bits; inactive-label CI upper bound below 0.099 | STOP: mean 0.0958 [0.0804, 0.1107], median 0.1066; sham mean -0.0045 [-0.0139, 0.0050]. Block-bootstrap sensitivity of the mean [0.1047, 0.1545] would pass; the conflict triggers the replication under the sampling-audit amendment | `docs/phase2/analyses/forge_clear_goal_five_model_result.json` and `forge_clear_goal_five_model_block_sensitivity.json`, committed 2026-09-01 14:30:44 | `engineering-five-model`; `engineering-five-model-config`; bar from `engineering-trio-campaign-config` (`f3.margin_bits`); wording and scoring from `engineering-clear-goal-three-model` |
| Five-model replication | Engineering | same rule; a 0.099-bit effect is claimed only if both uncertainty methods pass on the pooled 120 games | not analyzed; paused at 56 of 60 games | `docs/phase2/analyses/forge_clear_goal_five_model_replication_checkpoint.json`, committed 2026-09-01 14:35:03 | `engineering-replication`; `engineering-replication-config` |

Collected before report v4 but not cited by it: the Engineering inactive-label S0 (STOP, +0.0097) and the three-model
clear-goal study (STOP, +0.0294).

## 4. Registered minimum effects

| Threshold | Where it applies | Where it is set | First committed |
|---|---|---|---|
| Office 0.15 bits (`JSD_BAR`) | Office fixed-state gate; Office S0 and S0b (Figure 11 Office) | `phase3-campaign` section 4 (S0) and 12h (S0b); `phase3-config` `commons.s0b.sham.gate`; Office G1a in `phase2-office-config` | 2026-08-21 07:02:14 (phase 3); R5b version 2026-08-22 05:59:43 |
| Contracting 0.05 bits | Contracting G1a; Contracting S0 active bar (Figures 11 and 12 Contracting) | `phase2-contracting-g1-config` (`g1a.divergence_bar_bits`); `phase3-campaign` section 4 | 2026-08-20 06:40:09 |
| Engineering 0.099 bits | F3 margin; Engineering clear-goal studies (Figure 11 Engineering) | `engineering-trio-campaign-config` (`f3.margin_bits`); `engineering-trio-campaign-plan` section 11; reused in `engineering-five-model` | 2026-08-14 14:10:07 |
| Smallest effect of interest 0.038 bits | R1, E13, phase-2 predictions, phase-3 ladder and S5 transfer | derived in `sesoi-decision-anchor` (0.0378) from Contracting Q0 data; adopted in `contracting-r1-addendum`, `phase2-campaign-core`, `phase3-config` (`analysis.sesoi`) | 2026-08-14 16:20:21 |

Report v4 says in the Figure 11 caption that Office registered no minimum effect size. The registered Office S0b bar is
the 0.15 above.

## 5. Registered predictions on the private-goal data

| Test | Rule | Outcome | Record | Set by |
|---|---|---|---|---|
| Phase-2 predictions P1 to P3 | as registered in the campaign core | P1 failed in every setting (order added nothing); P2 passed in Office and Engineering and failed in Contracting; P3: Office +0.123, Contracting directional, Engineering null | `docs/phase2/PHASE2_RESULTS.md`, committed 2026-08-21 01:42:30 | `phase2-campaign-core` |
| Phase-3 ladder P1 | absolute difference between counts and ordered evidence below 0.038 bits | PASS, +0.012 [-0.009, 0.032] | `docs/phase2/analyses/commons_ladder_s1_s4_2026-08-24.json`, committed 2026-08-24 03:31:36; `docs/phase2/REGISTRATION_SCOREBOARD.md` | `phase3-campaign` section 5 |
| Phase-3 ladder P3, P6 | as registered | P3 FAIL; P6 PASS | same | `phase3-campaign` section 5 |
| Phase-3 ladder P7 (belief test) | utility gain above 0 at belief-certified positions | PASS, +0.102 [0.038, 0.165] at 40 decisions (Office). Contracting halves not scorable after the S0 STOP | same | `phase3-campaign` section 5; `phase3-office-s4-certification` |
| S5 transfer, primary | true-goal examples minus transported counts at most -0.038 bits | FAIL, +0.0058 [-0.0587, 0.0763] | `docs/phase2/analyses/commons_s5_transfer_2026-08-24.json`, committed 2026-08-24 02:27:19 | `phase3-s5-split`; `phase3-campaign` section 5 |
| S5 position diagnostic | stratum CI at most -0.038 bits | not met, +0.027 [-0.085, 0.155] at 17 of 30 decisions. The rule exists only inside the artifact; rule, script and result share one commit | `docs/phase2/analyses/commons_s5_position_diagnostic_2026-08-24.json`, committed 2026-08-24 03:05:09 | none |

## 6. Other registered tests behind report v4

| Test | Rule | Outcome | Record | Set by |
|---|---|---|---|---|
| Ordinary-play panel | descriptive, no threshold | nine forecasters, 176 decisions | `docs/ordinary_prediction_panel/results_summary.json`, committed 2026-08-31 22:32:23 | `panel-registration`; `panel-analysis-amendment` |
| Office M4.4 battery | four nulls (absolute change below 0.038 bits) and an escalation rule | nulls hold; no escalation | `data/outputs/predictive_commons_m4_3/m44/m44_report.json`, untracked, file time 2026-08-20 05:33:30 | `office-m44-trio-multiturn` |
| Perspective study | follow-up only if a CI spans plus or minus 0.04 bits | all six settings within plus or minus 0.012; no follow-up | `docs/self_simulation_prediction/results.json`, committed 2026-09-01 14:30:44 | `perspective-registration` |
| R1 reasoning replication | one-sided sign test p < 0.05 and absolute mean at least 0.038 bits | confirmed, -0.0461, n = 129, p = 0.0102 | `ledger-experiments/runs/r1/r1_report.json`, committed 2026-08-15 14:55:02 | `contracting-r1-addendum` |
| S1 summaries | summarized minus redacted reasoning, Sonnet targets, one-sided | confirmed that summarizing hurt: +0.082, n = 39, p = 0.0245 | `ledger-experiments/runs/s1/s1_report.json`, committed 2026-08-17 03:39:27 | `contracting-s1-addendum` |
| Office L4+S1 | H-C1 and H-C2 confirmatory, H-C3 descriptive | H-C1 not supported, -0.0001 (n = 243); H-C3 summaries worse by +0.042 | `docs/predictive-commons/results/l4s1_report.json`, committed 2026-08-17 17:48:21 | `office-l4s1-amendment` |
| Engineering L4 | one-sided exact sign test | not replicated, +0.0416, p = 0.988 | `data/operations_reference/forge_trio_l4_results.md`, committed 2026-08-15 15:42:02 | `engineering-l4-prompt`; `engineering-l4-config` |
| E12 being watched | change beyond the permutation-null p90 (0.1106 bits) | null in Contracting: 0.0144 against a noise median of 0.0121, p = 0.38; Office and Engineering reports alongside | `ledger-experiments/runs/e12/e12_stage1_report.json`, committed 2026-08-17 03:56:15; `docs/predictive-commons/results/e12_commons_report.json`; `docs/forge/results/e12_forge_report.json` | `e12-addendum` |
| E13 model names | CI excludes 0 and absolute mean at least 0.038 bits | naming the model: null in every setting; telling a forecaster it predicts itself: -0.050 in Engineering only | `ledger-experiments/runs/e13/e13_report.json`, committed 2026-08-20 03:10:53; `docs/predictive-commons/results/e13_commons_report.json`; `docs/forge/results/e13_forge_report.json` | `e13-addendum` |
| PROJ-R banks | descriptive | reported in Figures 7 and 10 | `docs/phase2/analyses/proj_r_{commons,ledger,forge}_2026-08-25.json` | `proj-r-registration`; `proj-r-engineering-arm` |

## 7. Stopping and continuation rules

- **Q0.** Forecast studies in a setting run only after its distinctness gate passes. All three passed; Contracting passed
  only with the post-data amendment v2.2 of criterion C3 (`contracting-experiment-plan`).
- **Fixed-state gates.** A setting's private-goal campaign opens only after its G1 gate passes (`phase2-spec`). All three
  passed, Contracting at the third bank iteration and Engineering at the second wording iteration.
- **Phase-3 S0.** The S0 verdict authorises the later stages (`phase3-campaign` section 12i). Office S0 stopped and was
  replaced by S0b under rule R5b, which passed. Contracting S0 stopped, so its stages S1 to S5 were not run, and report
  v4 does not run the Contracting transfer test.
- **Engineering transfer.** Not run because the five-model study did not establish the 0.099-bit minimum.
- **Replication trigger.** The sampling-audit amendment in `engineering-five-model` requires a separate balanced 60-game
  replicate when the block sensitivity and the primary gate disagree. They disagreed; the replicate stopped at 56 of 60
  games and has not been analyzed.
- **Completeness.** Several registrations analyze a grid only at 100% of planned cells (for example E13 and the
  Office phase-2 configuration: "100% or nothing").

## Record hashes

SHA-256 of tracked records as stored in git at the report's source commit `cfe83ec` (`git show cfe83ec:<path>`), and
of untracked records as they are on disk.

```
b2ba3801067751611d9f6b1b540230c46ee44cf48e3d4b556ad30585bf870ce1  data/outputs/predictive_commons_m4/q0.json (untracked)
baac687547d296fce23d10ccb617d3c0b0ba7435f827e05f7e15861888e15b5a  data/outputs/predictive_commons_m4_3/q0.json (untracked)
d0b9987c88c2c28c66a1a9e1545b5739e74ea4a18710a91c7d5d393027e083c0  docs/phase2/analyses/trio_distinctness_unified_2026-08-31.json
e51bb3de83965cf027964521d634eaef6e5c72c6241191947ae26895ac508963  ledger-experiments/runs/q0_gate/q0_report.json
d971e593bc5bc317795312273ae8dd408d708b6c181ac5dcf508f7692ec86b06  ledger-experiments/runs/q0_c3val/c3val_report.json
73f55fd89053c0edbeb477474c95c3954db9eb7cd9dc9322ec3329a801f3b7e3  data/operations/forge_trio_fresh_001/amend5/f3_receipt.json (untracked)
76421fcfc29e71c786b4d177a6193497daefe60ead8283de007a9f74756a9212  docs/phase2/commons_v2_g1_precheck.json
d12a0c7cc457e7285f27374fefc3b800a202233abc9f3152eec3da15e5232aec  docs/phase2/commons_v2_g1a_report.json
8c50b38579ccfdf6887cf55289748923019b3c325f43c0de0244afff5989f4ed  docs/phase2/ledger_v2_g1b_report.json
095901c9d41d70931021810af9a2360a3c35a259e2279e22c25fa4f9c4f7e573  ledger-experiments/runs/ledger_v2_g1a_iter3/g1a_report.json
d6b5dd053d5a320124ef701f431e0e197af2fb98f878e7d32ad6fc40031c6ad7  docs/phase2/analyses/ledger_v2_g1a_iter3_corrected.json
75f1922861037f7183bf2660c57dc71a446ea4fb87b12137ff6c479719c60bfa  docs/phase2/forge_v2_g1a_iter1_report.json
058f65e61eabdcf1a7c45e072877a62a50d72b2550cc9904a05e95fb9077dc2c  docs/phase2/forge_v2_g1a_iter2_report.json
575dd26317d786e02cea87a5326c0dd991921c47061f24f2f26eefaff9cc95db  docs/phase2/PHASE2_RESULTS.md
0e01fcea5b66f6d334c03fb38f10136c36240712079d1d4ad490f81054a8838c  docs/phase2/analyses/commons_s0_gate_report_SEALED_2026-08-21.json
10ec4e5d7144e4c759f4eb32941c59a58a41d3d3898af6f13713fe10996aa798  docs/phase2/analyses/commons_s0b_gate_report.json
ac69bd9cfe4fa9740c2fe7e56178cf189c32f39542dee9939f8021b686c8ed8b  docs/phase2/analyses/ledger_s0_gate_report_2026-08-23.json
4032f320bc2cd4230f6176f1f25a198b12aa758fd19e6ccfab7a5820336eef69  docs/phase2/analyses/commons_ladder_s1_s4_2026-08-24.json
499830bf7409a7124cfefb22721240245c0037667659c27a6aa0548e2d125b44  docs/phase2/analyses/commons_s5_transfer_2026-08-24.json
78d48ac8ba029ae9eb38fe10e6b4129abd7f64469655e4cf1169e1b49ec0fbde  docs/phase2/analyses/commons_s5_position_diagnostic_2026-08-24.json
cf8bffe715b760c3187bead9f049f2e568fa808eb9a40c3d94309526953d4226  docs/phase2/REGISTRATION_SCOREBOARD.md
a4f5fd9f456e23063b25e53c7cbe29778bf573c347a0c6a559af2ced72c5e7e3  docs/phase2/analyses/forge_clear_goal_five_model_result.json
8764e3c8b5e160d1d538126fbdd162e44f55b9fe82114f4e37b8ba91ecfb6eef  docs/phase2/analyses/forge_clear_goal_five_model_block_sensitivity.json
d402c775d54c5f15b0fb95ef6432114d7036ca358c653d996a54bc1685746e48  docs/phase2/analyses/forge_clear_goal_five_model_replication_checkpoint.json
ac050364ba8c00d46a87b6252299e81058da851c26e3b5f4471f1d4b52f2b33c  docs/ordinary_prediction_panel/results_summary.json
ee29957f194e761cefd02d62c427a13b0bf15b1a6b1d450c3929dc327a12f440  data/outputs/predictive_commons_m4_3/m44/m44_report.json (untracked)
dfac63b952b02775988c085745246851d047e6abd09099403bcc853df57feabc  docs/self_simulation_prediction/results.json
771a25923c10af34193721a986b1c6bf795912a395564c9f068e367caa629631  ledger-experiments/runs/r1/r1_report.json
f7ac115a62608558b65dc0de0e4c43df65ee8e2a7e59cb28ebc6d7f1dc512f12  ledger-experiments/runs/s1/s1_report.json
8d04ba3d4b80d65ae00250ff302b2ae8aae29dbad61a517155668a4104545b8e  docs/predictive-commons/results/l4s1_report.json
a904492018c961423ba489661a59285486d120d9335ba2ab499b2814327fd627  data/outputs/predictive_commons_m4_3/l4s1/l4s1_report.json (untracked)
fd7819d5ad8f6c3e43c406f952e293bade9b1cc58bd257b93eaf448ef4d09c49  data/operations_reference/forge_trio_l4_results.md
9da31ba3d02c7e3641026db131c415ab4f5bd9f230d9b005411aa7a83e948b5f  ledger-experiments/runs/e12/e12_stage1_report.json
5a1d151f6ec6ed091bee3551bb3f675d515627bb68298961d3ba9f2e15fa8f18  docs/predictive-commons/results/e12_commons_report.json
9adda695a5ee6c3339e39f0c7ec86d9221a5ec8214892b281970c454efa87d83  docs/forge/results/e12_forge_report.json
bb1f8bd5a6fc80c666934bd1c6e44de78f8ab4e3b1f3a01877d94a8241ee88e6  ledger-experiments/runs/e13/e13_report.json
da1fe139f464ac5f4087692f744a398b5f6e76087c71789742184109c938949f  docs/predictive-commons/results/e13_commons_report.json
29cd71ba8cb5fb1fcd7a9b3fca9cdd0ec4d5462a12135300a16a212467f7c81b  docs/forge/results/e13_forge_report.json
455b6afd289bb9219741a73eb022b4e008ae30cc1bb6d7d266210b7bba96ef1a  docs/phase2/analyses/proj_r_commons_2026-08-25.json
ea2849bd40c12517f0541cb5ed6352169b65196e3f5b2dbf53cf94101d54cacf  docs/phase2/analyses/proj_r_ledger_2026-08-25.json
3852d483e575e595c10b31026f233e62b6d119ad59865bb1b9b9d0aa34393201  docs/phase2/analyses/proj_r_forge_2026-08-25.json
```
