# Addendum S1: is it the reasoning, or the model whose reasoning it is?

**Status: registered 2026-08-15, before any summary is generated or any
forecast collected.** Parent: [`ADDENDUM_R1_reasoning.md`](ADDENDUM_R1_reasoning.md).
Cross-environment context: [`../../THREE_ENVIRONMENTS.md`](../../THREE_ENVIRONMENTS.md).

## The contradiction this resolves

Showing a predictor the target's prior reasoning **helped** in LEDGER
(-0.046 excess bits, registered and replicated) and **hurt** in FORGE
(+0.031 on the common estimator, episode-clustered CI [+0.005, +0.059]).
Same three models, opposite sign.

The observed pattern in FORGE is that the harm sits with targets whose
provider returns reasoning *summaries* while its one full-trace target is
unharmed. But in FORGE that split is **identical** to the target split:
every Sonnet target exposes full traces, every Luna and Grok target
exposes summaries. Within FORGE it is therefore zero evidence about
representation. Two hypotheses fit equally well:

- **H-repr**: a trace helps to the extent that it contains actual
  step-by-step reasoning. Summaries are lossy paraphrases and carry less.
- **H-ident**: Sonnet's deliberation is simply more legible to other
  models, whatever form it arrives in.

No amount of extra models separates these, because provider trace format
is a property of the model. Only a **within-model manipulation of
representation** can, which is what this addendum runs.

## Design

Hold the model fixed, vary the representation. LEDGER's R1 collection
already contains, at 43 positions, the target's full redacted trace and a
matched no-trace baseline, both scored against the same ground truth.
This adds one arm: **the same redacted trace, machine-summarized to the
length and style of a provider summary.**

- **Positions.** All 43 R1 positions carrying a trace, every predictor:
  129 paired cells. Perfectly paired with the existing `R-redacted` and
  `C-target` cells, same 8 draws, same ground truth, same metric.
- **Summarizer.** Claude Haiku 4.5, deliberately **not** one of the three
  predictors or targets, so no predictor gains from having authored the
  summaries it reads. Temperature 0.
- **Compression target.** 700 characters, which is the median trace
  length of the thinnest-trace model in this environment (Luna, 725) and
  in the range of provider summaries generally.
- **Input.** The already-redacted trace, never the raw one. Redaction
  happens first, summarization second, and the leak audit re-runs on the
  summaries before any forecast is collected.
- **Instruction.** Condense to the stated length preserving conclusions
  and stated intentions, dropping step-by-step working. Add nothing.

## Why this design is decisive

Compression is not uniform across targets, and that is the point. It
turns one contrast into a dose-response test **inside a single
experiment**:

| Target | Median trace | Compression to 700 chars | Registered prediction under H-repr |
|---|---|---|---|
| Sonnet | 4,632 chars | ~85% removed | gain largely destroyed |
| Grok | 1,468 chars | ~52% removed | gain partly reduced |
| Luna | 725 chars | ~0% removed | gain essentially unchanged |

H-ident makes no such prediction: under H-ident, Sonnet's traces should
keep helping after summarization, because what helps is Sonnet, not the
prose.

**Deviation, recorded 2026-08-15 after summaries were generated and
before any forecast was collected.** The summarizer compressed the short
traces more than predicted, so Luna is *not* the near-zero-compression
control the table above assumed. Achieved medians: Sonnet 4,632 to 712
chars (82% removed), Grok 1,468 to 589 (57%), Luna 725 to 385 (49%). The
per-target prediction row for Luna is therefore void. The dose-response
secondary is unaffected, because it regresses on **measured** compression
per cell rather than on target identity, and it remains the test that
separates the hypotheses. No leak survived summarization at any of the 43
positions.

## Hypotheses and the analysis, fixed now

**Primary, H-S1.** On **Sonnet targets** (13 positions, 39 cells),
summarized traces are worse than full traces: paired `R-summarized` minus
`R-redacted`, one-sided sign test over non-tied pairs, positive direction
(worse). **Confirmed if the effect is positive and p < 0.05.**

**Secondary 1, the dose-response.** Across all 129 cells, the per-cell
change `R-summarized - R-redacted` correlates positively with the
fraction of the trace removed by summarization. Spearman, permutation
p-value, one-sided. This is the test that most directly separates the two
hypotheses, because it uses compression as a continuous variable rather
than model identity as a categorical one.

**Secondary 2, does summarization reproduce FORGE?** Paired
`R-summarized` minus `C-target` on all 129 cells. If summarized traces
land at or above zero, LEDGER has reproduced FORGE's reversal **with
model identity held fixed**, which is the strongest available evidence
for H-repr.

Reported alongside, not tested: per-target breakdowns, tie rates, an
episode-clustered bootstrap of each contrast (the clustering standard
this program has now adopted), and summary lengths achieved.

## What each outcome means

| Result | Reading |
|---|---|
| Primary confirmed **and** dose-response positive | **H-repr.** Representation is the mechanism. FORGE's reversal is largely an artifact of what its providers return, not a fact about its environment, and the program's reasoning result survives with a stated condition: the trace must be real reasoning |
| Primary null, Sonnet's summaries still help | **H-ident.** The gain belongs to the model, not the prose. FORGE's reversal is then a genuine environment or model-mix effect and the LEDGER result should not be generalized |
| Primary confirmed but dose-response flat | Something is lost by summarizing that is not proportional to length. Worth a separate look at what the summarizer drops |
| Summarized ≈ full for every target | Summarization is not the FORGE difference; look at prompt position, trace recency, or environment structure instead |

A null here is as publishable as a positive, and it is registered as such.

## Cost and authorization

129 forecast cells at 8 draws is 1,032 calls, dominated by Sonnet as
predictor. Plus 43 summarization calls on a cheap model. **Estimated [redacted: budget note],
cap [redacted: budget note].** Owner authorized on 2026-08-15.

## Scope and limits

Three models, one environment, one summarizer, one compression target.
This tests whether *machine* summarization to provider length destroys
the gain. It is a proxy for provider summarization, not the thing itself:
a real provider summary is produced by the model's own stack, and could
retain more or less than Haiku does. If the primary confirms, the
follow-up worth running is the same contrast against a genuine provider
summary where one is exposed.
