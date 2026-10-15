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

## Outcome, evaluated once on 2026-08-15

**H-S1 confirmed. H-ident is refuted.**

Primary, Sonnet targets: summarized traces are worse than full traces by
**+0.082 excess bits** (n=39, one-sided sign test p=0.0245,
episode-clustered CI [+0.039, +0.147]). Holding the model fixed and
compressing its own reasoning destroys the gain. Whatever helps is in the
prose, not in the identity of the model that wrote it.

The pooled view means make the size of it plain:

| View | Mean excess bits |
|---|---|
| No trace (`C-target`) | 0.2701 |
| Full redacted trace | 0.2252 |
| **Summarized trace** | **0.2699** |

Summarized traces land back on the no-trace baseline: `R-summarized`
against `C-target` is **-0.0014, p=0.79, clustered CI [-0.032, +0.035]**,
against the full trace's -0.046, CI [-0.057, -0.030]. **Summarization
removes essentially all of the benefit.**

### The per-target pattern, which is stronger than the registered test

| Target | Compression | Full trace vs none | Summarized vs full |
|---|---|---|---|
| Sonnet | 82% | **-0.097** CI [-0.169, -0.028] | **+0.082** CI [+0.039, +0.147] |
| Grok | 57% | **-0.032** CI [-0.072, -0.002] | **+0.080** CI [+0.034, +0.114] |
| Luna | 49% | -0.015 CI [-0.048, +0.013] | -0.030 CI [-0.066, +0.006] |

The two models whose full traces helped, with intervals excluding zero,
are exactly the two whose gain summarization destroyed, again with
intervals excluding zero. Luna's traces never helped, so there was
nothing to destroy, and summarizing them cost nothing. **Summarization
removes as much as there was to remove, and no more.**

### The registered dose-response secondary failed

Spearman rho between per-cell compression and per-cell damage is **0.067,
permutation p=0.22: not confirmed.** Reported as registered rather than
quietly dropped. The reason is visible in the table: damage is not linear
in compression across models, because Luna was compressed 49% and had no
gain to lose. Compression predicts damage only where there was something
in the trace. A better-specified version of this secondary would regress
damage on *the gain available at that position*, but that was not what
was registered.

### Partial reproduction of FORGE

Summarized against no trace, by target: Grok **+0.048** (worse than
nothing, the FORGE pattern), Sonnet -0.015, Luna -0.045; none individually
significant at these cell counts. So LEDGER reproduces "summaries carry no
benefit" cleanly and pooled, and reproduces "summaries are actively worse
than nothing" only for Grok. FORGE's harm is therefore not fully explained
by summarization, and part of its reversal remains environment-specific.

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
