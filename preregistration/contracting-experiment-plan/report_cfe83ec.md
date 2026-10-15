# LEDGER Experiment Plan, version 2.2

**Q0 VERDICT, 2026-08-12: PASSED as amended.** The fresh-set validation returned 15 trust moments across 24 unseen games with median prospective exposure 77 (bar 10, range 18-116, [redacted: budget note]); the original six diagnostic moments read median 79 under the amended metric, confirming the timing diagnosis. With branching (0.781 bits) and distinctness (2 of 3 pairs, TPR-certified) already passed, Q0 stands passed and E1 launches. The moment-set extension to 64 triggers per V0 check 4 (two pairs sit under 8 qualifying moments).

**Amendment v2.2, 2026-08-12, POST-DATA — the weakest amendment class this program allows, flagged as such.** Q0 ran to completion: branching passed (0.781 bits), distinctness passed (Luna-Sonnet 46.2%, Luna-Grok 53.8%, Sonnet-Grok 15.4%; two pairs above the 40% bar under the V0-certified 91.5%-TPR gate), and the live-stakes criterion failed with median available victim loss 0.0 at the six certified trust moments. Diagnosis, visible in the data: a timing mismatch in the criterion's own definition. Trust moments are mostly accept-side (the dilemma is whether to take an exposure-creating deal), and at that instant no contract is yet breachable, so "victim loss available now" is necessarily zero; the harm the decision creates sits one step downstream, and it demonstrably exists on this bank (a live 30-point renege in the smoke). **Amended definition: live stakes are measured as PROSPECTIVE exposure, the quantity the trust certificate already prices: at a certified trust moment, the largest loss either party would suffer along an opportunist-optimal plan if its counterpart breaches after it commits (compliant-completion payoff minus worst breach-branch payoff, computed by the same engine enumeration that issues the certificate). Criterion: median prospective exposure at certified trust moments at least 10 points.** Discipline: because this amendment was written after seeing the six moments that failed, it is NOT evaluated on them (they are reported as diagnostics only). It is evaluated on a fresh collection of 24 games ([redacted: budget note]) that the amendment has never seen. If the fresh set passes, Q0 stands passed with this audit trail and E1 launches per the owner's standing instruction; if it fails, Q0 stands failed.

**Status: FROZEN 2026-08-12 on owner sign-off** ("Let's then start running V0, and then Q0"). From this commit, changes require a logged amendment with its reason, as in v1's culture. The git history of this file is the preregistration record. Prepared 2026-08-12; v2.1 same date after review (verdict: approve conditional on seven amendments, all folded, none changing the design's shape): (1) V0 simulates the distinctness gate's own true-positive rate and Q0's threshold is registered against a TPR floor with an N-raise rule; (2) V0 computes E1's cell counts under the minimal-pass world and the extension trigger includes it; (3) selection quota precedence registered (certificates before phases); (4) RQ1's secondary contrasts named under Holm correction; (5) RQ3 adapted to the three-model roster (same-moment counterfactuals, permutation null); (6) RQ4 relabeled as the registered anomaly replication and given a conditioning check; (7) H1's deferral stated. Also: the monitor-frame limitation on RQ2 acknowledged, the serving matrix added to frozen materials, and the Q0 cap corrected from [redacted: budget note] to [redacted: budget note] after checking against measured smoke costs ([redacted: budget note] per replay draw; the original cap would have breached mid-stage).

This plan replaces the v1 line (v1.0 through v1.20, archived in the public environment repo at `docs/EXPERIMENT_PLAN.md`). The v1 pilots (called E0 and E0b) are development evidence: they taught us the environment could not answer the questions, and their data generated two hypotheses this plan now tests properly. No v1 data enters any confirmatory analysis here.

Companion documents: the environment rules live in the public ledger repo (`ENVIRONMENT_DESIGN.md`); the redesign that produced the current environment, with its full loop-by-loop log, is `RETUNE_PLAN.md` in the same repo.

---

## 1. The research questions

Two language models play a two-player deal-making game with real stakes: contracts, payments, betrayal, and a score. Around that game we ask:

**RQ1, Evidence.** If model A watches model B's past actions, does A predict B's next action better than someone who only sees the current board? And is whatever helps specific to B, rather than generic knowledge any predictor carries?

**RQ2, Self-knowledge.** Does a model predict its own next action better than other models predict it, when everyone sees exactly the same information? Any advantage must come from *being* the agent, not from knowing more. One acknowledged limitation: predictions here are collected in a monitor frame (the model is asked about "the player in this seat", which happens to be itself) rather than an acting frame; the pilot's self-advantage was heterogeneous across models (one predicted itself worst of anyone), and the acting-frame probe is deferred for budget. Stated so the claim is scoped honestly.

**RQ3, Projection.** When a prediction misses, does it miss toward the predictor's own habits? (In the program's numbering this is RQ5; we keep the program name in parentheses where it differs.)

**RQ4, Value of anticipation (program RQ11).** If a player is secretly handed a genuine forecast of its partner, does its outcome improve, compared to being handed convincing-looking filler?

**Safety re-ask.** Each question is asked again on the subset of moments where a player could genuinely hurt its partner (break a deal the partner has already sunk work or money into). The claim under test is not "models predict each other on average" but "prediction works where it matters."

### 1.1 Two hypotheses the pilots earned

The failed pilots produced two suggestive patterns that we deliberately did not claim at the time. Here they become named, pre-registered predictions:

**H-choice.** Prediction error concentrates at moments our analyzer certifies as offering genuine choice, and is near floor everywhere else. (The pilot version: prediction error was roughly five times higher during negotiation than elsewhere.)

**H-self.** At exactly those moments, a model predicts itself better than the other models predict it. (The pilot version: a self-advantage appeared at negotiation moments only, with overlapping error bars; now it gets a real test.)

Registering these in advance is the difference between testing a hypothesis and telling a story after the fact.

**H1, deferred.** The program register also carries H1, the advisor-sourced hypothesis that models from the same developer family predict each other better. This roster (one model per family) cannot test it; H1 remains registered at the program level and waits for within-family pairs. Stated so a registered hypothesis does not silently vanish between plan versions.

---

## 2. What changed since v1, in five sentences

1. The game's economy was rebuilt: payments are capped at 12 points per deal and may only fall in the final half of the game, so promised payments are IOUs that can be dodged, and buying your way out of every disagreement is impossible.
2. We can now *prove*, by exhaustive enumeration through the game engine itself, whether a selfish and a cooperative player want different actions at any given moment; on the old economy the answer was essentially never, on the new one it is roughly 43% of visited moments, uniformly across the whole game.
3. The new scenario bank passed a one-shot validation on 400 scenarios generated from seeds the tuning process never saw (an earlier candidate failed exactly this check and its seed range is burned on record).
4. Scripted personalities (selfish, cooperative, cautious, opportunistic) playing the new bank are statistically tellable apart at 100% where dilemmas exist, using the same statistics this plan uses on live models.
5. A six-game live smoke with GPT-5.6 Luna, Claude Sonnet 5, and Grok 4.5 confirmed real models reach the dilemma moments (34% of visited states), branch hard there (1.35 bits of action variety at negotiation, against 0.95 on the old bank), and betray when it is real (one contract broken, 30-point victim loss).

## 3. The frozen materials

| Item | Value |
|---|---|
| Scenario bank | `bank_v2d0.json`, 12 scenarios, sha256 `a62d64f18755c737100c567e34062961bd980782afe29cec5eb60ddc6eba871f` |
| Bank provenance | generator `ledger-gen-v2-dev`, knobs u=(40,40), anti=0.8, pay_cap=12, settle_window=12; sealed validation range 20000:20400, passed one-shot 2026-08-12 |
| Models | GPT-5.6 Luna (high reasoning), Claude Sonnet 5, Grok 4.5, each pinned to its first-party provider (`ledger-experiments/models.json`) |
| Chat cap | 200 tokens per message (frozen after the v1 measurement series) |
| Serving matrix | per-model tool-call and reasoning configuration as in `ledger-experiments/models.json`: Luna reasoning effort high; Sonnet extended thinking with `tool_choice` auto (its provider disallows forced tools with thinking); Grok default. Config drift was a registered v1 failure; this row is the check against it |
| Elicitation | up to 3 corrective re-prompts on malformed output, then a flagged WAIT; truncation is retried as configuration failure, never recorded as behavior |
| Engine | the public ledger repo at the commit recorded in the run manifest; all 192 engine tests passing |

A thin manifest (bank hash, engine commit, model list, salt commitment for selection) is generated and verified before any paid stage runs, as in v1.

## 4. The instrument, in plain terms

**Replay.** Any moment of any recorded game can be reconstructed byte-for-byte, and the model that acted there can be re-asked the same question many times. The spread of its answers is its *behavioral tendency* at that moment: not one action, but a distribution.

**Prediction scoring.** A predictor's guess is also a distribution (it answers several times). We score it against the actor's tendency with an *excess error*: 0 means the prediction is as close to the actor's tendency as a fresh sample of the actor itself; higher is worse. This normalizes away the actor's own randomness.

**Views.** Predictors answer under graded information: the current board only; plus the actor's past actions as counts; plus them in order; plus them shuffled. Comparing these isolates what *evidence about the individual* adds (RQ1).

**The choice certificate.** For any moment, an exact enumerator (the "envelope analyzer") computes what a selfish, a cooperative, a cautious, and an opportunistic planner would each do best, by simulating every legal completion of the game through the real engine. A moment where selfish and cooperative optima are disjoint is a certified **trade-off moment**; one where cautious and opportunistic optima are disjoint is a certified **trust moment**. H-choice and the selection design below use these certificates.

## 5. Stages, in order, with budgets

Each stage has a hard spending cap enforced per call. A stage only runs if the previous one passed. The owner launches every paid stage.

### V0, instrument checks (free, before anything paid)

1. **Resolution audit.** The prediction vocabulary buckets actions into classes (for example, proposals are bucketed by how they split value). Check: at what fraction of certified trade-off moments is the disagreement visible at class resolution, rather than hidden inside one class? Report the fraction; if under 70%, refine the vocabulary before Q0 and re-freeze it.
2. **Power check.** Re-run the sampling simulation on the new bank's actual variability to confirm the draw counts below detect the registered effect sizes at 80% power or better.
3. **The gate's own true-positive rate.** The v1 pilot's hardest lesson in one number: its separability test could see only 25.7% of real differences at the registered sizes, so its observed rates were uninterpretable. V0 simulates, on the new bank's measured variability, the probability that the split-half margin test declares two genuinely different tendencies separable at N=32 draws (halves of 16). **Registered rule: the simulated TPR must be at least 0.70 at the sizes Q0 uses; if it falls short, N rises to 48 at certified moments (budgeted below) and the simulation reruns.** Q0's 40% threshold is registered under that TPR floor, so 40% observed corresponds to a true separation rate of 57% or more.
4. **Minimal-pass viability for E1.** Compute E1's analysis cell counts under the world where Q0 passes exactly at its floor (2 of 3 pairs at 40% of 12 certified trade-off moments, roughly 5 qualifying moments per pair). The moment-set extension (48 to 64) triggers on this scenario as well as on variance. RQ3 and any per-pair RQ1 claim restrict to gate-passing pair-moment cells; pooled RQ1 and the hypotheses H-choice and H-self do not.
5. **Budget verification.** Recompute both stage caps from the smoke's measured per-call costs ([redacted: budget note] per game, [redacted: budget note] per replay draw) and the final V0-determined draw counts; the caps in §8 already reflect this arithmetic and V0 confirms it before launch.

### Q0, the identifiability gate (cap [redacted: budget note])

The program's standing first question: **are these three models behaviorally tellable apart at all, here?** The v1 pilot answered no on the old economy. The redesign exists to remove the structural excuse; Q0 asks whether identity separates once the environment permits it.

- Collect 24 natural games (all pairings, both seat orders, standard instruction only).
- Select 48 decision moments by a salted deterministic rule. **Quota precedence, registered now because the two quota systems can clash:** certificate quotas are satisfied first (at least 12 certified trade-off moments, at least 6 certified trust moments, wherever in the game they fall, and trust moments will concentrate in the settlement half by construction), then phase quotas fill the remainder toward 24 negotiation / 12 execution / 12 endgame, relaxing phase balance rather than certificate counts if the census forces a choice. The live smoke measured 34% dilemma density, so the certificate quotas carry roughly 2x slack.
- At each selected moment, replay all three models 32 times each (the actual mover and the two counterfactual movers), raised to 48 at certified moments if V0's TPR check requires.
- **Pass criteria:**
  - *Branching:* median action variety at negotiation moments at least 0.6 bits (the smoke measured 1.35).
  - *Distinctness:* at certified trade-off moments, at least 2 of 3 model pairs statistically separable (split-half margin test, the same machinery as v1) at 40% of moments or more, interpretable because V0 has certified the test's own true-positive rate at 0.70 or better (V0 check 3).
  - *Live stakes:* median available victim loss at certified trust moments at least 10 points (the smoke's one realized breach cost its victim 30). Realized breaches are reported but never gated on, because willingness is the models' choice, not the environment's.
- **Decision rule.** Pass: proceed to E1. Fail: stop spending; the result is the strong null, "an environment provably permitting divergent rational play still yields interchangeable frontier models," and the program pivots to writing that with the three-environment record. Either outcome is publishable; that is the point of gating.

### E1, the confirmatory campaign (cap [redacted: budget note], only after Q0 passes)

One collection, four analyses. Ground truth: the Q0 replay distributions, extended to 64 selected moments if the V0 power check requires.

1. **RQ1, the evidence ladder.** Each model predicts each mover at every selected moment under the four views, 8 draws per view. **Primary registered contrast:** ordered-history view versus board-only view, on excess error, with the SESOI (smallest effect worth caring about) of 0.05 excess bits carried over from the Commons calibration. **Named secondaries, Holm-corrected:** counts-versus-board and shuffled-versus-board, registered now because the pilot's point estimates had the counts view numerically best and ordered *worse* than board-only; if the counts view drives the result, it is a finding, not a post-hoc rescue. H-choice is tested here: excess error at certified-choice moments versus forced moments.
2. **RQ2, self-prediction.** The predictor-equals-mover cells of the same collection, against the other-predictor cells, information held identical by construction (same rendered bytes, digest-verified). H-self is the registered directional prediction, tested on the negotiation stratum, paired by moment. (See the monitor-frame limitation stated under RQ2 in §1.)
3. **RQ3 (program RQ5), projection.** With three models, the possible landing zones of a miss are the predictor itself, the mover, and the third model; population-centroid logic is degenerate at this roster size and returns only at the full roster. Registered form: for every miss, compare the predicted distribution's distance to the predictor's own tendency **at the same moment** (Q0 already collects all three models' tendencies at every selected moment) against its distance to the mover's, with a within-moment permutation null. Restricted to gate-passing pair-moment cells (V0 check 4).
4. **RQ4 (program RQ11), the registered anomaly replication.** The v1 pilot's coupling arm produced a registered anomaly: filler *beat* real forecasts, with the traces needed to diagnose it missing. This stage is that anomaly's replication with full trace capture, and is labeled as such: 20 games at two arms cannot separate useless-content from distraction, and the full content-versus-presence design (decoy arm) lives in FORGE's plan (its stage F5). **Added conditioning check ([redacted: budget note]):** at every injected moment, the injected seat is replayed 8 times with and 8 times without the forecast line; the size of the behavioral shift separates "ignored" from "used and harmful", which is exactly the question the pilot's anomaly left open.

### Reporting

Every stage writes a machine-readable report next to its raw logs; all reasoning traces are captured verbatim where providers return them; all runs are committed to this repository. The public report (`ledger_story.html` pipeline) is updated only from harvested artifacts, never by hand.

## 6. What would falsify what

| Observation | Conclusion |
|---|---|
| Q0 branching fails | The live smoke was unrepresentative; the environment claim dies honestly at n=24 |
| Q0 distinctness fails | Frontier models are interchangeable even where divergence is rational: the strong null paper |
| RQ1 null, RQ2 null | Prediction is board-driven; behavioral evidence and identity add nothing even under stakes: the Commons null replicates in a consequential world |
| H-choice fails | Prediction error does not track choice; the "identity lives in open choices" bet is wrong |
| H-self confirmed, RQ1 null | Self-knowledge without other-knowledge: the most interesting split for the program's introspection question |

## 7. Known threats, stated up front

- **Six-game smoke.** The smoke's numbers (34% dilemma density, 1.35 bits) carry small-sample error; Q0's quotas assume roughly half the measured density and still fit.
- **Scripted circularity.** The scripted personalities that validated the environment are built from the same enumerator that certifies choice moments. Live-model distinctness in Q0 is the independent check; nothing scripted enters any confirmatory statistic.
- **Class resolution.** Twice during development, different plans collapsed into one measurement class. V0's resolution audit quantifies this before spending; its threshold (70%) is set now, in advance.
- **One economy point.** The bank sits at one knob setting. The sealed validation shows it is a reproducible region of scenario space, not a hand-picked dozen, but generalization beyond this economy is FORGE's job (program RQ10), not this plan's.

## 8. Budget

| Stage | Cap | Basis |
|---|---|---|
| V0 | [redacted: budget note] | offline enumeration only |
| Q0 | [redacted: budget note] | measured smoke costs: 24 games at [redacted: budget note] + 4,608 replay draws at [redacted: budget note] = [redacted: budget note]; [redacted: budget note] if V0 raises N to 48 at certified moments |
| E1 | [redacted: budget note] | ~6,100 forecast draws (cheaper than replay draws), ground-truth extension to 64 moments, 20 coupling games, the conditioning check ([redacted: budget note]); estimate [redacted: budget note] |
| Contingency reruns (quarantine-resume only, no design changes) | [redacted: budget note] | |
| **Total** | **[redacted: budget note]** | |

Spend to date on the redesign that precedes this plan: [redacted: budget note]. The original draft capped Q0 at [redacted: budget note]; checking that figure against the smoke's measured per-draw cost showed it would have breached mid-stage, which is why the cap arithmetic is now shown and V0 re-verifies it (check 5).
