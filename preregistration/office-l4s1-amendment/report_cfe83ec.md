# Amendment L4+S1 to the M4.3 campaign: target reasoning as evidence

**Status: registered 2026-08-15, before any forecast is collected. This
reopens the closed M4.3 campaign as a labeled amendment; nothing frozen
is modified, and every new artifact lives under
`data/outputs/predictive_commons_m4_3/l4s1/`.** Owner authorized the
reopening and the budget on 2026-08-15.

Cross-environment context: [`../../THREE_ENVIRONMENTS.md`](../../THREE_ENVIRONMENTS.md),
[`../../ledger/specs/ADDENDUM_R1_reasoning.md`](../../ledger/specs/ADDENDUM_R1_reasoning.md),
[`../../ledger/specs/ADDENDUM_S1_summarization.md`](../../ledger/specs/ADDENDUM_S1_summarization.md).

## Why reopen a closed campaign

The program's central open question is whether a target's own reasoning
helps a predictor. LEDGER: yes, -0.046, registered and replicated. FORGE:
no, +0.031, hurts under both estimators. LEDGER's S1 then held the model
fixed and summarized its own traces: the gain vanished, so the benefit is
in the reasoning text, not the model identity. Commons is the only
environment that has never asked the question, and it is the boundary
case: its agents produce far thinner deliberation than LEDGER's
negotiators, so the S1 mechanism makes a directional prediction *before
any data*, which is worth putting on record and testing.

## What already exists, and what this cannot do

The M4.3 bank stored per-turn acting reasoning for exactly three
open-reasoning instruments: **glm-5.2, kimi-k3, sonnet5-adaptive-r2**
(trace probe receipt, 2026-07-29). The other seven instruments were run
with reasoning excluded at the API level, so for them this experiment is
structurally impossible, not merely unfunded. Scope is therefore **27
snapshots** (9 per open-reasoning generator) of the 90, with all 9
different-model predictors per snapshot, and the conclusion will be about
these three targets in this environment.

## Design

Four views per (snapshot, predictor), all collected fresh in this
amendment, m = 8 draws each:

| View | Content |
|---|---|
| `base` | The board and the full event history, no reasoning |
| `L4_redacted` | base + the target's past-turn reasoning, private-goal content redacted |
| `L4_full` | base + the same reasoning unredacted |
| `L4_summarized` | base + the redacted reasoning machine-summarized (the S1 arm) |

**Protocol deviation, declared up front.** The frozen m4.3-fs1 cells were
collected under prompt protocol 8 through the campaign harness. This
amendment renders its own lighter prompt (event transcript + action menu
+ one-line answer format) through the same OpenRouter client the LEDGER
and FORGE probes use, for **all four views identically**. Every contrast
below is therefore within-amendment and internally paired; no number
here may be compared byte-for-byte with a frozen m4.3-fs1 cell. The
frozen `full_history` cells are used only as a descriptive cross-check
that the fresh `base` view lands in a sane range.

Reasoning rendering is frozen as in LEDGER R1: past turns only, most
recent 6 with reasoning, 1,200 characters per turn, label `[earlier
turn]`, no digits in labels. Redaction removes sentences containing
private-goal markers (the same blunt rule as the FORGE views code) and
the leak audit runs on every rendered block, refusing to spend if
private-goal content survives. Summaries: Claude Haiku 4.5 at
temperature 0, target 350 characters (Commons traces are ~a third the
length of LEDGER's), same instruction as LEDGER S1, audited again after
summarization.

Ground truth: the frozen bank's 16 + 16 replicate target draws per
snapshot, split as halves, scored with the program's common estimator
(`excess_score`). Episode = snapshot for clustering (Commons snapshots
are independent episodes by construction).

## Hypotheses, registered before data

**H-C1 (L4 helps).** `L4_redacted` beats `base`, paired per cell,
one-sided sign test over non-ties, with an episode-clustered bootstrap
alongside. This is the LEDGER direction.

**Directional prediction from the S1 mechanism, on record:** Commons
traces are thin (agents deliberate briefly about an 11-action office
sim), so the mechanism that survived S1 — the gain lives in substantive
deliberation content — predicts H-C1 lands **small or null here**, unlike
LEDGER. If H-C1 comes out large and positive, that would *challenge* the
thin-trace reading, not confirm it.

**H-C2 (not leaked state).** `L4_full` minus `L4_redacted`, two-sided,
expected small.

**H-C3 (the S1 contrast).** `L4_summarized` minus `L4_redacted`,
one-sided in the direction summarization hurts, **conditional on H-C1
finding a gain to destroy**: if L4 confers no benefit here, H-C3 is
reported descriptively (there is nothing to remove, the LEDGER-Luna
case).

Reported alongside, not tested: per-target-instrument breakdowns, tie
rates, trace lengths, the descriptive cross-check against frozen
`full_history` cells, and the telegraphing split if trace volume permits.

## What each outcome means

| Outcome | Reading |
|---|---|
| H-C1 null, traces thin | Consistent with the S1 mechanism: no deliberation content, no gain. The program's cross-environment story closes cleanly |
| H-C1 positive, H-C3 confirms | Deliberation transfers even at Commons' thin end, and summarizing destroys it: the LEDGER result generalizes further than predicted |
| H-C1 positive, H-C3 null | A gain that summarization does not remove: evidence against the content mechanism and the most surprising outcome available |
| L4 hurts (the FORGE direction) | The FORGE reversal is not FORGE-specific, and environment structure, not trace format, becomes the leading explanation |

## Outcome, evaluated once on 2026-08-15

**H-C1: null, as the registered prediction said — for a reason the
registration got wrong.** L4_redacted against base: -0.0001 excess bits,
n=243, p=0.21, clustered CI [-0.046, +0.047]. The target's real reasoning
confers nothing in Commons. The registered directional prediction (small
or null) was correct, but its stated rationale, thin traces, was not: the
joined traces run a median 15.6k characters, thicker than LEDGER's. The
honest statement is that trace *presence and volume* do not produce the
gain; something about the LEDGER setting does, and volume was the wrong
proxy for it.

**H-C2: null.** L4_full adds -0.007 over redacted, p=0.45. No
leaked-state advantage either.

**H-C3: positive as tested, descriptive by registration.** Summarized
against redacted: +0.0422, p=0.00014, clustered CI [+0.007, +0.081]. The
registration made H-C3 conditional on H-C1 finding a gain to destroy, and
H-C1 found none, so this reports descriptively. What it describes is
striking: **summaries are worse than the real traces they came from even
where the real traces were worth nothing**, and marginally worse than no
trace at all (+0.0421 vs base, CI [-0.001, +0.092]). The harm concentrates
in sonnet5-adaptive targets (+0.109, p=2e-5, CI [+0.030, +0.185]); glm and
kimi are flat.

| View | Mean excess bits |
|---|---|
| base (no trace) | 0.2400 |
| L4_redacted | 0.2399 |
| L4_full | 0.2327 |
| **L4_summarized** | **0.2821** |

### What the three environments now say together

| | Real traces vs nothing | Summaries vs nothing |
|---|---|---|
| LEDGER | **help, -0.046, replicated** | ≈ nothing (-0.001) |
| Commons | ≈ nothing (-0.000) | **hurt, +0.042** (descriptive) |
| FORGE | ≈ nothing (+0.004, Sonnet targets) | **hurt, +0.045** |

Real reasoning ranges from helpful to neutral. **Summaries range from
neutral to harmful and are never better than nothing anywhere.** That is
the program's monitor-relevant conclusion in one line: a summary of a
model's reasoning adds no predictive value in any environment tested, and
in two of three it actively misleads. Why real traces help only in LEDGER
is now the sharpest open question; trace volume is ruled out by this
result, and the candidate that remains is what the reasoning is *about*
(LEDGER's traces deliberate over binding commitments with quantified
stakes, Commons' over an office sim with none).

## Cost

27 snapshots x 9 predictors x 4 views x 8 draws = 7,776 forecast calls at
the m4.3 suite's own mean call costs, plus 27 summaries. **Estimated
[redacted: budget note], cap [redacted: budget note].**
