# Addendum R1 to EXPERIMENT_PLAN v2.2: does deliberation transfer?

**Status: registered 2026-08-14, before the replication data exists.** The
exploratory result that motivates it is stated in full below, including
its effect size, so this is a replication with a named prediction rather
than a fresh look. Parent plan: [`EXPERIMENT_PLAN.md`](EXPERIMENT_PLAN.md).

## Why

The parent study found that showing a predictor a target's past *actions*
does not help predict it: ordered history against board only, -0.005
excess bits, p = 0.74, against a registered threshold of 0.05. Reasoning
traces were captured throughout but never shown to predictors, and the
plan named that as the obvious next experiment.

An exploratory run on the 64 frozen positions of the parent study now
suggests the record was the wrong evidence rather than evidence being
useless. Paired per cell against the ordered-history view:

| contrast | effect | 95% CI (bootstrap) | p |
|---|---|---|---|
| past-turn traces, private values redacted | -0.044 | [-0.081, -0.009] | 0.005 |
| the same, against board only | -0.055 | | 0.001 |
| unredacted traces against redacted | -0.009 | | 0.65 |

Two checks were run on that result before registering this. A leak audit
confirmed no private value survives redaction at any position. And a
confound check classified each trace by whether it names the action later
taken in a forward-looking sentence: the gain survives on traces that
never do (redacted -0.041, p = 0.043; unredacted -0.062, p = 0.001) and
is not significant on the ones that do, so the effect is not the target
announcing its next move.

**The shape of the effect matters for the design.** Of 168 cells, 74 are
exact ties, where adding the trace changed the forecast distribution not
at all. The effect lives entirely in the other 94: 61 improve, 33 worsen,
and both tails are large (mean -0.25 when it helps, +0.24 when it hurts).
So this is not a small uniform shift. It is a coin that lands the right
way about 65% of the time when it lands at all.

## The hypotheses

**H-R1, deliberation transfers.** Showing a predictor the target's
reasoning from *past* turns, with private values removed, lowers
prediction error relative to the ordered-history view. Directional,
one-sided. The exploratory estimate is 0.044 excess bits. The smallest
effect this addendum treats as decision-relevant is **0.038 bits**, the
median belief error that changes a player's best action in this economy
(parent plan, decision anchor).

Note what that leaves: 0.044 is barely above 0.038. This is deliberately
a demanding test, and it can fail in an informative way, so the verdict
below is three-way rather than pass or fail.

**H-R2, the gain is not leaked state.** The difference between
unredacted and redacted traces is smaller in magnitude than H-R1's
effect. Exploratory estimate: -0.009, p = 0.65. This is the contrast that
separates "deliberation is legible" from "the trace leaks what the model
knows", and it is why the two arms are collected separately rather than
pooled.

## Design

Fresh play, fresh positions, fresh traces. The bank is frozen, so the
twelve scenarios are necessarily the same ones; what is new is the games,
the transcripts, the positions drawn from them and the reasoning those
transcripts contain. Scenario-level variance is therefore shared with the
parent study and this is not an independent replication at that level.

- **Collection.** 12 new games on frozen bank v2-d0, three model pairs by
  two openings, principal mandate, the frozen runtime configuration.
- **Selection.** 48 positions by the same salted keyed rule and the same
  registered precedence as the parent study: certificate quotas first
  (12 trade-off, 6 trust), then phases toward 24/12/12.
- **Ground truth.** 32 draws of the mover's model at each position. Only
  the mover's model is collected: every row at a position is scored
  against that one distribution, so the other two would never be read.
- **Views.** Three per position and predictor: ordered history (which
  re-establishes the parent baseline on this collection), redacted
  traces, unredacted traces. 8 draws each, as in the parent battery.

Trace rendering is frozen as in the exploratory run: past turns only,
most recent 6, 1200 characters per turn, no turn numbers in labels. The
leak audit runs before any paid call of the view stage and refuses to
spend if a private value survives redaction anywhere.

**Sample size.** 48 positions by 3 predictors is 144 cells. At the
exploratory tie rate of 44%, that leaves about 81 non-tied pairs, and at
the exploratory 65% success rate among non-ties the one-sided sign test
has about 85% power at alpha 0.05. Positions whose target produced no
usable trace are skipped, which is why the count is 48 and not the 42 the
power calculation strictly requires.

## Analysis, fixed now

Primary: paired per cell, redacted traces against ordered history, sign
test over non-tied pairs, one-sided in the direction that traces help.
Verdict is three-way and is read off without discretion:

| Outcome | Condition |
|---|---|
| **Confirmed, decision-relevant** | effect negative, p < 0.05, magnitude >= 0.038 |
| **Confirmed, below the anchor** | effect negative, p < 0.05, magnitude < 0.038 |
| **Not replicated** | anything else |

Secondary: unredacted against redacted, two-sided. **H-R2 is confirmed if
its magnitude is smaller than the primary effect's.** There is one
secondary, so no multiplicity correction is applied.

Reported alongside, not tested: the same split by telegraphed and silent
traces, the self-advantage under each view, per-predictor breakdowns, and
the tie rate as a check that the exploratory 44% was not particular to
those positions.

## What would falsify

| Observation | Reading |
|---|---|
| Not replicated | The exploratory result does not hold; deliberation transfers no better than deeds and the parent null stands as the general claim |
| Confirmed but below the anchor | Real but smaller than the belief error that changes a decision in this economy: a measurable effect without a behavioural consequence |
| Confirmed and H-R2 fails (unredacted much better) | The gain is leaked private state, and the monitoring framing replaces the style framing |
| Confirmed, H-R2 holds | Deliberation transfers where behaviour does not, and not because of what the trace reveals about private information |

## Cost and authorization

Priced from logged per-call costs in the parent run ([redacted: budget note] luna,
[redacted: budget note] grok, [redacted: budget note] sonnet at the median): 12 games about [redacted: budget note], ground
truth 1536 calls about [redacted: budget note], views 3456 calls about [redacted: budget note]. **Estimated [redacted: budget note],
cap [redacted: budget note].** This is above the [redacted: budget note] first sketched for it, because that
sketch assumed reusing the parent's games, which is the thing this
addendum exists to avoid. Owner launches, as with every paid stage.

## Scope

Three models, one economy, one bank. The claim if confirmed is about
these models in this environment, with the trace format frozen above.
Whether it holds for models whose providers return only summarized
reasoning, or in an environment without an enumerator, is not addressed.
