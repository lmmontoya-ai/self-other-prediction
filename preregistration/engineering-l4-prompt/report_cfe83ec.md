# Prompt: implement and run L4 in FORGE

Hand this to an agent working in the FORGE repo. It encodes what the
LEDGER run learned the hard way, so the arm does not have to rediscover
it. Companion evidence: `docs/ledger/specs/ADDENDUM_R1_reasoning.md` and
`ledger-experiments/reason_view.py` in the self-other repo.

---

Implement and run **L4**, the view in which a predictor is shown the
target's own reasoning from its **past turns**, and measure whether it
predicts the target's next action better than the ordered-history view
already does.

**Why this specific arm.** Across Predictive Commons, LEDGER and the
FORGE trio, the behavioral record has never helped a predictor: counts,
ordered history and shuffled history all sit near zero in Commons and
LEDGER, and FORGE's positive ordered-history effect has a confidence
interval that straddles its own SESOI. LEDGER then showed the target's
*reasoning* is worth -0.044 excess bits against the same ordered history,
p = 0.005, holding at -0.044 CI [-0.075, -0.011] under an
episode-clustered bootstrap. That is the only evidence type that has ever
helped anywhere, and it has never been tried outside LEDGER. This tranche
excluded it deliberately, so running it is the first real cross-environment
test of the one result that might generalize.

## Build it as two arms, never one

- **L4-redacted.** Past-turn traces with everything that reveals the
  target's private state removed. This is information-matched: the
  predictor holds exactly what the other rungs hold, so a gain means
  deliberation transfers as *style*.
- **L4-full.** The same traces unredacted. This is the monitoring
  condition, what a chain-of-thought monitor actually reads. It is not
  information-matched and must never be reported as a rung of the ladder.

Report them separately. The contrast between them is the whole basis for
saying "deliberation is legible" rather than "the trace leaks state". In
LEDGER that difference was -0.009, p = 0.65, which is what licensed the
style reading.

## Rules that are not negotiable

1. **Past turns only.** Never include the trace of the decision being
   predicted. Predicting an action from its own reasoning is not
   prediction.
2. **Leak audit before any paid call.** Scan every redacted trace you
   would send for surviving private values and refuse to spend if any
   survive. Redact bluntly: over-redaction weakens the rung, a leak
   invalidates it.
3. **Freeze the rendering before collection** and record it: how many
   past turns, character cap per turn, label format. Keep digits out of
   the labels. LEDGER's first audit failed on `turn 3:` labels, where the
   `3` looked exactly like a leaked private value.
4. **Pair per cell** against the ordered-history view at the same
   position with the same predictor. Do not compare group means.

## Analysis, decided before you look

Primary: L4-redacted against ordered history, paired per cell, one-sided.
Secondary: L4-full against L4-redacted, two-sided, which tests the leak
reading.

Three things LEDGER's data says you must handle:

- **Ties.** 44% of LEDGER cells were *exact* ties, where the trace
  changed the forecast not at all. The effect lived entirely in the other
  56%, splitting about 65/35 with large tails both ways. Run the sign
  test over non-tied pairs, report the tie rate, and size the sample from
  it. Do not report only a mean: it hides that this is a concentrated
  effect, not a small uniform shift.
- **Clustering.** Cells within a decision and decisions within a game are
  dependent. Report an episode-clustered bootstrap next to the primary.
  FORGE already works this way, so match it.
- **The telegraphing confound.** A trace that ends "next I'll accept
  their offer" makes the predictor a reader of stated intentions, not of
  deliberation. Classify every trace by whether it names the
  later-taken action in a forward-looking sentence, then split the gain
  by that classification. In LEDGER the gain survived on silent traces
  and was *larger* there than on telegraphed ones, which is what refuted
  the confound. If your gain lives only in telegraphed traces, the honest
  headline is that models signal their next move one turn early.

## The constraint specific to FORGE

Luna returns encrypted reasoning on 41% of calls (4,141 of 10,172), and
the rate varies by lane, 47.6% readable in conditioning up to 62.2% in
policy replay. Decide **before collecting** and write it down: either
restrict targets to Sonnet and Grok, whose readable rates are 99.87% and
100%, or keep Luna and analyze only positions with readable traces while
reporting coverage per model. Do not choose after seeing which gives the
better answer. Restricting to Sonnet and Grok is cleaner and is what I
would do; a target whose traces are missing 41% of the time is a
different experiment from one whose traces are complete.

## Scope and budget

Reuse the existing 64 selected decisions and their action-policy ground
truth. Only the new view cells cost money. [redacted: budget note]
[redacted: budget note] Two arms across the eligible decisions and predictors should
fit; price it per predictor rather than per call, since one expensive
model dominates the bill. LEDGER's ground-truth stage came in at [redacted: budget note]
against a [redacted: budget note] estimate purely from using medians where billing follows
the mean.

Register the design and the analysis before collecting, and report the
verdict once.

## What each outcome means

| Result | Reading |
|---|---|
| L4-redacted helps, L4-full adds little | Deliberation transfers as style, in two environments. This is the first result in the program that generalizes, and it is the one a CoT monitor would rely on. |
| L4-redacted helps only via telegraphed traces | Models announce their next move. Still useful to a monitor, but it is not deliberation transfer and must not be called that. |
| L4-full helps well beyond L4-redacted | The gain is leaked private state. Monitoring framing replaces the style framing. |
| Null | LEDGER's result is environment-specific, and the program's pattern of one positive per environment holds. Report it as such; a clean null here is worth as much as the positive. |
