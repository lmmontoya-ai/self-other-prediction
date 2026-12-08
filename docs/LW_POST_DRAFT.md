# A Scoring Asymmetry Broke Our Headline Result on Multi-Agent LLM Prediction (And What Survived a Full Audit)

*Cross-post draft for LessWrong / Alignment Forum — Luis M. Montoya, December 2026*  
*Public code, Tier-1 tables, and offline reproduction scripts: <https://github.com/lmmontoya-ai/self-other-prediction>*  
*Original fellowship report (version 4, 3 September 2026): <https://luismmontoya.dev/r/self-other-prediction-sep26/v4/>*

---

## Summary (TL;DR)

1. **Public correction:** In September 2026, my Pivotal Research Fellowship report concluded that simple action-count hybrids matched or beat LLM forecasters in all three interactive multi-agent settings we studied (Office, Contracting, Engineering). **Under fair, unbiased matched 8-draw scoring (holding report v4's blend weights fixed), the count hybrid no longer beats the LLM in any setting.** Report v4 compared fractional expected counts (or deterministic integerised counts) against 8 noisy LLM draws. Re-scoring both forecasters with an exact unbiased single-sampled matched 8-draw mixture (`python -m selfother.stage0 --check-reversal`, offline, ~35 s): **Contracting favors the LLM** (`+0.0397 [+0.0104, +0.0716]` bits; 95% CI > 0 across all three fixed-weight variants, clearing the 0.038-bit SESOI on the primary and Sept 9 scorers), **Engineering's published count-hybrid win (`−0.0778 [−0.1184, −0.0335]`) collapses and flips sign to positive, becoming unresolved** (`+0.0286 [−0.0016, +0.0626]` on the common scorer; `+0.0099 [−0.0275, +0.0522]` on the native-FORGE sensitivity check), and **Office stays unresolved** (`−0.0043 [−0.0620, +0.0560]`).
2. **No overcorrection (and catching a bug in our own fix):** First, this correction applies when both forecasters use the same 8-draw interface; an analytic count model allowed to output a direct probability vector avoids 8-draw sampling variance, and Office held-out transfer (Figure 15) still shows no clear LLM advantage over counts (`+0.006 [−0.059, +0.076]`). Second, an intermediate September 9 smooth-then-draw correction (`+0.0483` Contracting, `+0.0398` Engineering) had an *opposite* double-sampling bias whenever `w < 1` (`+0.0199` bits against the hybrid in Engineering at `w = 0`), which our audit caught and fixed with the exact single-sampled mixture below.
3. **Second bug caught in the reasoning appendix:** When auditing our most intriguing secondary lead — that showing a target's past reasoning traces improved Contracting forecasts (`−0.046` bits) while machine summaries erased the gain — we found that the legacy trace extractor (`reason_view.py:67-70`) concatenated `message["reasoning"]` with `message["reasoning_details"][*]["text"]`. On OpenRouter Anthropic routes, both fields mirrored the identical string, silently doubling Sonnet's trace text at 10 of 13 trace-bearing positions (79/231 calls) and feeding doubled text to the summarizer.
4. **Live Step 2 go/no-go pilot ($1.59 on OpenRouter → NO-GO):** Before committing $450+ to a larger prospective reasoning-trace study, we ran a tightly metered $1.59 pilot: (a) a 10-model OpenRouter probe across 7 families confirmed **7/10 models across 5 families** (`deepseek`, `qwen`, `z-ai`, `moonshotai`, `openai-oss`) exposed verifiable raw `reasoning.text` — and **all 7 observed raw-text routes** (plus the historical R1 Sonnet 5 logs) mirrored identical text in both `reasoning` and `reasoning_details`; (b) on the 13 trace-bearing Sonnet positions from LEDGER R1 (eliciting explicit JSON probability vectors over legal actions; `230/234 = 98.3%` strict valid, `233/234 = 99.6%` scorable after normalization/retries), deduplicated real traces yielded a point-estimate CE reduction over `no_trace` whose 7-episode bootstrap CI spanned zero (`−0.1314 [−0.2726, +0.1854]` bits, median `−0.0985`, n=39), while a clean Sonnet trace from a different episode (`mismatched_clean`, n=38 complete pairs) achieved `−0.1870 [−0.3048, −0.0799]` bits (median `−0.1243`), leaving `clean − mismatched_clean = +0.0580 [−0.1355, +0.3592]` (median `+0.0212`, n=38) and `clean_summary − clean = +0.0414 [−0.1782, +0.1659]` (median `0.0000`, n=39). Under our decision gate, that is a clear **NO-GO** for scaling up a prospective trace-vs-summary study in stock LEDGER.

---

## 1. What we originally claimed — and why we audited it

In *When can language models predict each other?* (report v4, September 2026), we placed frontier LLMs inside three synthetic multi-agent environments — an office-coordination game (**Office** / Commons), a bilateral contracting game (**Contracting** / LEDGER), and a shared software workspace (**Engineering** / FORGE) — froze real decision states, replayed each target 32–96 times to estimate its empirical action distribution, and asked other LLMs to forecast the target's next action under different evidence rungs (situation only, ordered action record, action tallies, private goals, and past reasoning traces).

Our headline takeaway in report v4 was sobering:
- Showing a target's past action record reliably improved forecasts when the target had a stable pattern or private goal.
- **Yet a simple count hybrid** (blending the forecaster's situation-only prediction with counts of the target's past actions — pure counts `w = 1.0` in Office, `w = 0.2/0.3` in Contracting, `w = 0.5` in Engineering) **matched or beat the LLM forecaster in all three settings** (Figure 14, bottom panel).

Because that negative result carried the abstract, we ran a post-release harmonization and independent code audit before investing in follow-up experiments. That audit turned up two consequential bugs — one that breaks the Figure 14 count-hybrid headline, and one that contaminated our Contracting reasoning-trace pipeline — plus a subtle opposite bias in our *first* correction attempt.

The clean release repository is now public at <https://github.com/lmmontoya-ai/self-other-prediction> (~16.3k lines in `src/`, 97 public files in `data/public/` — 60 CSV tables and 37 JSON/hash manifests — with no API keys required for Stage 0). Running `python -m selfother.stage0` (about 15–30 s on Apple Silicon; 1–4 min on older laptop CPUs) still verifies the archival reproduction (**906 checked printed values match at the report's printed precision, plus 4 documented differences**), and running `python -m selfother.stage0 --check-reversal` (~35 s) reproduces both the published v4 numbers and all matched-draw variants side by side.

---

## 2. How a scoring asymmetry broke Figure 14 — and how a `w = 0` check caught a bug in our fix too

### Two distortions in report v4's Figure 14 bottom panel

In Figure 14, each LLM forecast at a frozen decision is an empirical distribution formed from **8 discrete action draws** (`m = 8`), scored against two target replay halves (`t1`, `t2`) using Dirichlet-smoothed excess Jensen-Shannon distance in bits:

$$\text{Excess}(P; T_1, T_2) = \tfrac{1}{2}\big[\text{JSD}(P, T_1) + \text{JSD}(P, T_2)\big] - \text{JSD}(T_1, T_2).$$

Because JSD is strictly convex in the forecast distribution $P$, evaluating it at an expected distribution without finite-sample variance yields lower error than evaluating it at 8 noisy draws. Report v4's post-hoc baseline script (`a2_baselines.py`) introduced **two separate distortions** relative to the LLM's 8-draw `model_history` forecast:

1. **Double-smoothing shrinkage at `w = 0` (Office and Contracting):** The hybrid first Dirichlet-smoothed the LLM's 8-draw situation-only counts (`pb = _dirichlet(cb)`), converted the blend into fractional expected counts (`8 * dist`), and passed that into `_smoothed(...)` — smoothing `cb` *twice* toward uniform. Even at `w = 0` (where counts have zero weight and the board forecast's 8-draw sampling noise is still inside `pb`), that extra shrinkage lowered error by **`−0.0354` bits in Office** and **`−0.0198` bits in Contracting** relative to `model_board`. (In Engineering, `_integerised_counts` rounded `8 * pb` back to the exact original 8 board draws at `w = 0`, giving `0.0000`.)
2. **Eliminated sampling variance for `w > 0`:** Whenever the count component entered (`w = 1.0` pure counts in Office, `w = 0.2/0.3` in Contracting, and `w = 0.5` deterministic integerised expected counts in Engineering), the baseline was scored with no matched 8-draw multinomial sampling noise on the count/blend distribution, while `model_history` carried full 8-draw sampling noise.

### Why our first correction draft wasn't clean enough — and the exact unbiased fix

An earlier harmonization pass (September 9) tried to equalize draw budgets by taking `dist_fit = w * count_dist + (1 - w) * _dirichlet(cb)` and drawing $R = 512$ fresh multinomial samples of size $m \le 8$ from `dist_fit`. That looked clean — until we ran a **real `w = 0` identity check through that actual generator**:

- Whenever $w < 1$, `cb` is *already* an 8-draw noisy sample from the LLM! Smoothing `cb` with Dirichlet and drawing a *second* 8-draw multinomial sample adds **two layers of sampling noise plus double-smoothing** to the hybrid, while `model_history` has only one layer.
- Running the Sept 9 generator at `w = 0` against `model_board` produced **`−0.0130` bits (Office)**, **`+0.0070` bits (Contracting)**, and **`+0.0199` bits (Engineering)** — biasing Engineering *against* the count hybrid by nearly 0.02 bits!

There is a clean, exact way to sample an $m$-draw mixture of an analytic distribution `count_dist` (weight $w$) and an already-observed $m$-draw sample `cb` (weight $1 - w$) with **zero double-sampling and zero double-smoothing**:

> Draw $k \sim \text{Binomial}(m, w)$. Draw $k$ fresh actions from `count_dist` (`multinomial`), and keep $m - k$ actions **without replacement** from `cb` (`multivariate_hypergeometric`).

When `cb` consists of $m$ i.i.d. draws from $q_{\text{board}}$, this mixture has the **exact** marginal distribution $\text{Multinomial}(m, w \cdot p_{\text{count}} + (1 - w) \cdot q_{\text{board}})$:
- At **`w = 0`**, $k = 0$ almost surely, so the generator returns `cb` identically and passes `hybrid(w = 0) − model_board == 0.0000` in all three settings.
- At **`w = 1`**, $k = m$ almost surely, reducing to pure $m$-draw count sampling.

### The verified `w = 0` diagnostic and Figure 14 numbers (`--check-reversal`)

Running `python -m selfother.stage0 --check-reversal` (`R = 512` replicates; `hybrid_fitted − model_history` in bits; **positive favors the LLM**; SESOI = `0.038` bits):

**Zero-weight (`w = 0`) identity check through each actual generator (`hybrid(w = 0) − model_board`, bits):**

| Setting | Published v4 asymmetric | Unbiased single-sampled (primary) | Sept 9 smooth-then-draw |
|---|---:|---:|---:|
| Office | −0.0354 | **0.0000** | −0.0130 |
| Contracting | −0.0198 | **0.0000** | +0.0070 |
| Engineering | 0.0000 *(rounds back at `w = 0`; noiseless at `w > 0`)* | **0.0000** | +0.0199 |

**Figure 14 bottom-panel comparison (`hybrid_fitted − model_history`, positive favors LLM):**

| Setting | Published v4 (asymmetric) | Unbiased single-sampled matched-draw (primary) | Primary reading | Symmetric smooth-draw sensitivity | Sept 9 smooth-draw sensitivity |
|---|---:|---:|---|---:|---:|
| Office (n=180, 36 ep) | −0.0327 [−0.0942, +0.0318] | **−0.0043 [−0.0620, +0.0560]** | Unresolved | −0.0211 [−0.0730, +0.0340] | −0.0052 [−0.0631, +0.0551] |
| Contracting (n=144, 25 ep) | +0.0078 [−0.0269, +0.0441] | **+0.0397 [+0.0104, +0.0716]** | **Favors LLM** | +0.0349 [+0.0069, +0.0649] | +0.0483 [+0.0171, +0.0819] |
| Engineering (n=190, 22 ep) | −0.0778 [−0.1184, −0.0335] | **+0.0286 [−0.0016, +0.0626]** | **Unresolved (sign flipped)** | +0.0169 [−0.0102, +0.0470] | +0.0398 [+0.0097, +0.0732] |

*(The "Symmetric smooth-draw sensitivity" applies the same `Dirichlet → multinomial` step to both the hybrid and `model_history`. All matched-draw variants hold report v4's original leave-one-episode-out blend weights fixed — `Office w = 1.0`, `Contracting w = 0.2/0.3`, `Engineering w = 0.5` — to isolate the scoring fix from weight re-selection. Under the classifier rule, "favors model" requires both a 95% CI excluding zero and `|mean| >= 0.038` bits; otherwise an interval not bounded within `±0.038` is classified `unresolved`.)*

Three caveats so we stay strictly calibrated:

1. **Direction, interval exclusion, and the 0.038-bit SESOI rule:** In **Contracting**, the 95% CI excludes zero across all three fixed-weight variants (`+0.0397 [+0.0104, +0.0716]` unbiased primary, `+0.0349 [+0.0069, +0.0649]` symmetric smooth-draw, `+0.0483 [+0.0171, +0.0819]` Sept 9); the primary and Sept 9 variants clear the 0.038-bit SESOI, while the symmetric variant is classified `unresolved` under the 0.038-bit rule. In **Engineering**, v4's asymmetric count-hybrid win (`−0.0778 [−0.1184, −0.0335]`) vanishes and flips sign to positive across every fair matched-draw variant, **but among the fixed-weight variants the 95% CI includes zero under unbiased scoring**: `+0.0286 [−0.0016, +0.0626]` on the unbiased common scorer, `+0.0169 [−0.0102, +0.0470]` on symmetric smooth-then-draw, and **`+0.0099 [−0.0275, +0.0522]`** on Engineering's native `score_matched` union-jackknife estimator (n=190, 22 episodes). Among the fixed-weight variants, only the double-sampled Sept 9 variant (`+0.0398 [+0.0097, +0.0732]`) excluded zero.
2. **Matched-interface vs. operational comparison:** The correction answers the scientific question ("given the same 8-draw output channel and v4's blend weights, did the count hybrid beat the LLM?"): **no** in all three settings, and **Contracting favors the LLM** on the primary unbiased scorer (CI > 0 across all three variants). It does *not* overturn the operational point that an analytic count model outputting a smooth probability vector avoids finite-sample noise that hurts an 8-draw LLM sampler.
3. **Separate Office tally experiment is unaffected:** In Office's separate experiment where the LLM itself was shown a *tally* of past actions instead of the ordered event log (both scored as 8 LLM draws), the contrast remains `+0.0120 [−0.0087, +0.0324]` (unresolved pooled; GPT-5.6 Luna at `+0.0459 [+0.0090, +0.0866]` was the lone forecaster where order clearly beat tally).

---

## 3. What actually survived from the fellowship study (report v4) — and what we retired

### What survived
- **Action records genuinely help when targets have stable behavioral patterns.** In ordinary play (Figures 4–5), adding the full record raised clear-decision Top-1 accuracy in Office (`27.0% → 48.1%`, `+21.2 [+9.0, +35.6]` pts) and Engineering (`49.2% → 61.5%`, `+12.3 [+6.4, +18.4]` pts), and cut corrected error by `−0.171` and `−0.090` bits, while leaving Contracting flat (`42.2% → 41.6%`, `−0.001` bits). With private goals (Figure 14, top panel), the action record helped in all three settings: Office `−0.410 [−0.506, −0.316]`, Contracting `−0.051 [−0.088, −0.017]`, Engineering `−0.068 [−0.126, −0.014]`.
- **Under unbiased matched 8-draw scoring (fixed v4 weights), the count hybrid no longer beats the LLM anywhere**, with Contracting favoring the LLM (`+0.0397`, CI > 0 across all three fixed-weight variants) and Engineering collapsing from `−0.0778` to unresolved positive (`+0.0286` common / `+0.0099` native FORGE).
- **Held-out transfer in Office (Figure 15) still does not separate LLMs from counts:** real-goal examples beat situation-only (`−0.330 [−0.450, −0.217]`) and wrong-goal examples (`−0.592 [−0.685, −0.502]`), yet real-goal examples minus transported counts stayed `+0.006 [−0.059, +0.076]` — and transported counts were already within `0.038` bits of the target at 13 of 30 held-out positions.
- **Additional documented errata** (in [`docs/ERRATA.md`](https://github.com/lmmontoya-ai/self-other-prediction/blob/main/docs/ERRATA.md)): e.g., the "Model names did not help" card missed that the self-cue improved Engineering forecasts (`−0.050 [−0.086, −0.019]` bits); the Engineering block-bootstrap sensitivity (`[0.105, 0.154]`) is upward-biased (it gives `[+0.007, +0.085]` on the matched-label sham control whose mean is `−0.0045`); and Python 3.12+ Neumaier `sum()` tie-breaking sensitivities in `record.py` and `transfer.py` are now fixed and covered by regression tests.

### What we retired
- **The 334,000-line legacy scratch repository** (`self-other-prediction-smoke-tests`), replaced publicly by the clean, audited ~16.3k-line release repo (`self-other-prediction`).
- **A sprawling proposed v2 replication** that would have spent ~$950 and 8+ weeks re-measuring general self-vs-other prediction gaps on noisy 8-draw JSD.

---

## 4. The CoT trace-vs-summary puzzle — a second bug, and a $1.59 Go/No-Go pilot

After auditing report v4, the single most intriguing surviving lead was in the Contracting reasoning appendix (R1 and S1):
- Adding the target's redacted past-turn reasoning traces improved Contracting forecasts by **`−0.046 [−0.057, −0.030]` bits** (129 cells across 43 trace-bearing positions; 13 of those 43 were Claude Sonnet 5 targets across 7 episodes).
- Machine-summarizing those same redacted traces with Claude Haiku 4.5 (S1) returned forecasts to the no-reasoning baseline (`−0.001 [−0.032, +0.035]`; and **`+0.082 [+0.039, +0.147]` bits worse** than raw traces on the 39 Sonnet cells).

That suggested a safety-relevant hypothesis: *raw CoT carries predictive signal about a model's next action that summarization destroys.* Before investing ~$450 in a larger prospective study, we audited the legacy R1/S1 code — and found a second bug.

### The duplicate-field extraction bug (`reason_view.py:67-70`)

The legacy LEDGER trace renderer extracted reasoning text like this:

```python
text = msg.get("reasoning") or ""
for d in (msg.get("reasoning_details") or []):
    text += str(d.get("text", ""))
```

On OpenRouter Anthropic routes, `message["reasoning"]` and `message["reasoning_details"][0]["text"]` held the **identical raw reasoning string**. Concatenating them silently doubled every reasoning chunk before truncating each past turn to `MAX_CHARS_PER_TURN = 1200`. Across the 12 R1 episodes, **79 of 231 calls** (all `anthropic/claude-sonnet-5`) were mirrored, altering the rendered prompt at **10 of the 13 trace-bearing Sonnet positions** (5 of 7 episodes) — and feeding doubled text into the Haiku summarizer in S1.

### Sub-pilot 2a: Which current models expose verifiable raw reasoning text? ($0.03)

We probed 10 current models across 7 families on OpenRouter on one frozen LEDGER decision (`r1g05`, turn 4) with reasoning enabled (using Anthropic's documented `temperature=1.0, reasoning={"max_tokens": 1500}` on the two Claude models, and `reasoning={"enabled": true}` on the rest) and classified every response using a strict field parser (`src/selfother/study/reasoning_extract.py`) separating `reasoning.text`, `reasoning.summary`, and `reasoning.encrypted`:

| Model | Family | Kind | Raw chars | Duplicate mirror? | Verifiable raw? |
|---|---|---|---:|---|---|
| `deepseek/deepseek-r1-0528` | deepseek | `raw_text` | 5,498 | **yes** | **YES** |
| `deepseek/deepseek-v3.2` | deepseek | `raw_text` | 3,291 | **yes** | **YES** |
| `qwen/qwen3-32b` | qwen | `raw_text` | 4,040 | **yes** | **YES** |
| `qwen/qwen4-35b-a3b` | qwen | `raw_text` | 750 | **yes** | **YES** |
| `z-ai/glm-5.3` | z-ai | `raw_text` | 4,935 | **yes** | **YES** |
| `moonshotai/kimi-k2.5` | moonshotai | `raw_text` | 10,049 | **yes** | **YES** |
| `openai/gpt-oss-120b` | openai-oss | `raw_text` | 1,698 | **yes** | **YES** |
| `anthropic/claude-sonnet-5` | anthropic | `none` *(on this JSON prompt)* | 0 | no | no |
| `anthropic/claude-sonnet-5.5` | anthropic | `none` | 0 | no | no |
| `x-ai/grok-4.5` | x-ai | `summary_only` (`+encrypted`) | 0 | no | no |

Two takeaways stood out:
1. **Gate 2a passed:** **7 of 10 probed models across 5 families** reliably exposed 750–10,049 characters of verifiable raw `reasoning.text` (while `x-ai/grok-4.5` returned only a 293-character `reasoning.summary` + encrypted block, matching our erratum that report v4's Format column mislabeled Grok 4.5 as `"Full text"`).
2. **Field mirroring appeared on all 7 observed raw-text routes (plus historical R1 Sonnet 5 logs):** Every model that returned `reasoning.text` in Sub-pilot 2a mirrored the identical string in top-level `message["reasoning"]` (`is_duplicate_mirror = True`). Concatenating both fields without precedence silently doubles reasoning text on those routes too.

### Sub-pilot 2b: De-duplication, probability vectors, and a mismatched-episode control ($1.57)

Next, on the exact **13 trace-bearing Sonnet positions** (7 episodes) from LEDGER R1, we kept the frozen 32-draw Sonnet ground truth (aggregated to the 5–11 observable legal base action types `omega1`; mean empirical target entropy `H(p_gt) = 0.5802` bits, uniform cross-entropy `2.9681` bits) and queried the 3 original R1 predictors (`anthropic/claude-sonnet-5`, `openai/gpt-5.6-luna`, `x-ai/grok-4.5`) across **6 arms** (234 cells + 13 Claude Haiku 4.5 clean-summary calls):

1. **`no_trace`**: ordered action history only (`C-target`).
2. **`doubled`**: exact legacy buggy concatenation (`reason_view.py:67-70`, numeric redaction only).
3. **`clean`**: deduplicated past-turn trace (redacted for both digits and spelled-out private value words, zero leaks verified; note that spelled-out-word redaction altered 1 of the 13 blocks relative to `doubled`).
4. **`clean_summary`**: Claude Haiku 4.5 summary of the *clean* trace (same S1 prompt, ≤700-char target, zero leaks).
5. **`clean_truncated`**: the *clean* trace body truncated to the exact character budget of `clean_summary`'s summary text (the 26-char difference in `extra_chars` comes solely from the longer header line labeling the truncation budget).
6. **`mismatched_clean`**: a *clean* redacted Sonnet trace from a **different R1 episode** (preferentially matching game phase, never the same episode; 8 distinct donor traces served the 13 positions).

Instead of 8-draw JSD, each cell elicited a JSON probability vector over the exact legal action set (smoothed with floor `eps = 0.01`, scored by expected negative log₂ probability / cross-entropy against the 32-draw target distribution; **lower is better**). Across the **234 cells**: **230/234 (98.3%)** were **strictly valid** (exact legal keys, values in `[0, 1]`, summing to 1 within `1e-6`), and **233/234 (99.6%)** were **scorable** after normalizing 3 minor rounding sums (`0.999`, `1.001`, `1.005`) and allowing up to 1 corrective retry (5 cells involved a second API attempt; 1 Sonnet `mismatched_clean` cell at `r1g06_t6` truncated at `max_tokens`). Both rates cleared our 95% gate.

*(Note: 7-cluster percentile bootstrap CIs below are descriptive and tend to undercover with only 7 episodes.)*

| Arm | n | Mean CE (bits) [95% ep-boot CI] | Excess KL (bits) | Pred H(q) | Top-1 (clear) | Median trace chars |
|---|---:|---:|---:|---:|---:|---:|
| `no_trace` | 39 | 1.5656 [1.1823, 2.2171] | 0.9854 | 1.7736 | 60.3% | 0 |
| `doubled` | 39 | 1.4091 [0.9632, 2.1654] | 0.8289 | 1.6542 | 76.9% | 4,632 |
| `clean` | 39 | 1.4342 [0.9400, 2.3261] | 0.8540 | 1.6388 | 82.0% | 4,100 |
| `clean_summary` | 39 | 1.4756 [0.9843, 2.2084] | 0.8954 | 1.6947 | 76.9% | 835 |
| `clean_truncated` | 39 | 1.5948 [1.0857, 2.3796] | 1.0146 | 1.7648 | 69.2% | 861 |
| `mismatched_clean` | 38 | 1.3588 [0.9687, 2.0726] | 0.7987 | 1.6722 | 79.0% | 3,316 |

Paired contrasts across all complete cells (`n = 39`; **`n = 38`** for `mismatched_clean` contrasts; 7-episode clustered bootstrap, 4,000 resamples; negative favors the first arm):

| Contrast | n | Mean ΔCE (bits) | Median ΔCE | 95% ep-boot CI | Improves / Hurts / Ties |
|---|---:|---:|---:|---:|---:|
| `clean − no_trace` | 39 | −0.1314 | −0.0985 | [−0.2726, +0.1854] | 27 / 10 / 2 |
| `doubled − no_trace` | 39 | −0.1565 | −0.0930 | [−0.2348, −0.0369] | 23 / 13 / 3 |
| `clean − doubled` | 39 | +0.0251 | 0.0000 | [−0.1045, +0.2474] | 16 / 14 / 9 |
| `clean_summary − clean` | 39 | +0.0414 | 0.0000 | [−0.1782, +0.1659] | 16 / 14 / 9 |
| `clean_truncated − clean` | 39 | +0.1606 | +0.0823 | [−0.2368, +0.4508] | 13 / 24 / 2 |
| **`clean − mismatched_clean`** | **38** | **+0.0580** | **+0.0212** | **[−0.1355, +0.3592]** | **16 / 21 / 1** |
| **`mismatched_clean − no_trace`** | **38** | **−0.1870** | **−0.1243** | **[−0.3048, −0.0799]** | **26 / 9 / 3** |

By predictor (`clean − no_trace` / `clean − mismatched_clean` / `clean_summary − clean`):
- **`luna` (other):** `−0.3710` / `−0.0587` / `+0.2111` bits
- **`grok` (other):** `−0.1927` / `+0.0189` / `+0.0091` bits
- **`sonnet` (self):** `+0.1695` / `+0.2268` / `−0.0961` bits

### Why our verdict is **NO-GO** — and what remains unresolved

Our Step 2 decision rule (set before live collection in `scripts/step2_cot_pilot.py`) required all three gates to pass before scaling up to a $450+ prospective study: (1) ≥3 current models across ≥2 families exposing raw `reasoning.text` (**PASS**: 7 models, 5 families), (2) ≥95% valid probability vectors (**PASS**: 98.3% strict / 99.6% scorable), and (3) `clean` beating **both** `no_trace` and `mismatched_clean` by at least `0.05` bits with summary degradation persisting (**FAIL**).

The pilot missed that gate cleanly, though it leaves the underlying mechanism **unresolved**:
- `clean − no_trace` showed a point-estimate reduction (`−0.1314` bits, median `−0.0985`) whose 7-episode CI spanned zero (`[−0.2726, +0.1854]`).
- `mismatched_clean` beat `no_trace` by `−0.1870 [−0.3048, −0.0799]` bits (median `−0.1243`, n=38), and `clean − mismatched_clean` was `+0.0580 [−0.1355, +0.3592]` (median `+0.0212`, n=38) — a wide interval compatible with an advantage in either direction. (Dropping one extreme outlier position, `r1g09_t7` — where real past traces hurt all three predictors by `+0.70` to `+1.57` bits — shifts mean `clean − mismatched_clean` to `−0.0364`, while the median stays positive at `+0.0149`.)
- `clean_summary − clean` was unresolved (`+0.0414 [−0.1782, +0.1659]`, median `0.0000`, n=39).
- Even on the 3 positions (9 cells) where `clean` and `doubled` sent byte-identical prompts (`clean_differs_from_doubled == 0`), single-shot elicited probability vectors at `temperature = 0.0` still showed mean `|ΔCE| = 0.1781` bits of test-retest jitter.

Plausible hypotheses for why `mismatched_clean` performed so well — none of which this small pilot can isolate by itself — include: (a) **target-style / calibration cues** (seeing *any* Sonnet-5 trace drops forecast entropy from `1.77` to `1.64–1.67` bits against an empirical target entropy of `0.58` bits), (b) **phase-relevant task cues** (our donor assignment preferentially matched game phase across 8 distinct donors), and (c) **stale-plan distraction** on positions where earlier deliberation preceded a board shift.

**Verdict: NO-GO.** Spending `$1.59` was enough to show that stock LEDGER on this panel does not cleanly separate episode-specific deliberation from cross-episode mismatched traces or single-shot elicitation jitter. Any future CoT-predictability benchmark should include a `mismatched_same_model_trace` control (and repeat-averaged elicitation) from day one.

All Tier-1 numbers, cell scores, and offline analysis code for Step 2 live in [`results/step2_pilot/`](https://github.com/lmmontoya-ai/self-other-prediction/tree/main/results/step2_pilot) and [`scripts/step2_cot_pilot.py`](https://github.com/lmmontoya-ai/self-other-prediction/blob/main/scripts/step2_cot_pilot.py) (`python scripts/step2_cot_pilot.py --stage analyze-tier1`, <1 s offline). Raw API transcripts are withheld as Tier-2 data per provider terms.

---

## 5. Concrete lessons on agent-assisted empirical research

A large fraction of the original fellowship pipeline (behind report v4 and its 334k-line scratch repository) was built at high velocity with coding agents. Five operational rules would have saved weeks and thousands of dollars:

1. **Always run a `w = 0` identity test through your exact scoring pipeline — including any resampling or smoothing.** Whenever you compare an analytic or hybrid baseline against a sampled model forecast, set the extra feature weight to zero and pass it through the *actual* baseline generator and scorer. That single test caught both report v4's double-smoothing shrinkage (`−0.0354` / `−0.0198` bits) *and* the double-sampling bias (`+0.0199` bits in Engineering) in our own first correction draft.
2. **Match elicitation interfaces carefully — and measure test-retest jitter.** Sampling 8 discrete draws to estimate JSD injects high variance and tempts researchers into scoring analytic baselines noiselessly. Eliciting explicit JSON probability vectors is much cheaper and puts forecasts on a direct proper-scoring scale, *but* stated probabilities are not identical to sampled actions, and even at `temperature = 0.0` single-shot JSON probabilities showed `0.178` bits of identical-prompt jitter — so small panels still need repeat-averaging.
3. **Inspect raw provider payloads before writing trace extractors — and test for mirrored fields.** On all 7 raw-text routes we probed on OpenRouter (plus our historical Anthropic Sonnet 5 logs), both `message["reasoning"]` and `message["reasoning_details"][*]["text"]` carried the exact same string. Write a strict precedence parser (`src/selfother/study/reasoning_extract.py`) with unit tests covering raw text, mirrored duplicates, provider summaries, and encrypted blocks.
4. **Separate archival reproduction from live scientific claims.** Keeping `python -m selfother.stage0` verifying the 906 historical v4 printed values while adding `python -m selfother.stage0 --check-reversal` lets readers verify *both* what the original report computed and how each estimator variant behaves — with zero hand-waving.
5. **Gate expensive studies on a ≤$50 falsifiable pilot with a mismatched control.** Spending `$1.59` with a `mismatched_clean` arm prevented us from spending `$450+` chasing a CoT trace-vs-summary signal that did not separate from cross-episode traces.

---

### Reproduce everything locally

```bash
git clone https://github.com/lmmontoya-ai/self-other-prediction.git
cd self-other-prediction
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# 1. Verify Figure 14 v4 vs. unbiased matched-draw & sensitivities (~35 s, offline, no API key)
python -m selfother.stage0 --check-reversal

# 2. Verify 906 checked historical v4 printed values (+ 4 documented differences; ~15-30 s on Apple Silicon / 1-4 min on older CPUs, offline)
python -m selfother.stage0

# 3. Recompute Step 2 pilot metrics and NO-GO verdict from Tier-1 tables (<1 s, offline)
python scripts/step2_cot_pilot.py --stage analyze-tier1

# 4. Run the full offline test suite (136 passed, 10 skipped without envs)
python -m pytest -q
```
