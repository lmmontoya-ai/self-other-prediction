# Step 2 Go/No-Go Pilot Summary

- **Verdict:** **NO-GO**
- **Total OpenRouter spend:** `$1.5930` (Probe 2a: `$0.0278`, Haiku summaries: `$0.0255`, 2b forecasts: `$1.5397`)
- **Scorable probability vectors:** 233/234 (99.6%) after normalization & up to 1 corrective retry; **strict** (exact legal keys, sum within 1e-6 of 1): 230/234 (98.3%)
- **Reference baselines:** uniform CE = `2.9681` bits, empirical target entropy H(p_gt) = `0.5802` bits

## Sub-pilot 2a: Raw Reasoning Availability on OpenRouter

Gate 2a (>=3 models across >=2 families exposing raw `reasoning.text`): **PASS** (7/10 models across 5 families: deepseek, moonshotai, openai-oss, qwen, z-ai).

| Model | Family | Kind | Raw chars | Duplicate mirror? | Verifiable raw? |
|---|---|---|---:|---|---|
| `anthropic/claude-sonnet-5` | anthropic | `none` | 0 | no | no |
| `anthropic/claude-sonnet-5.5` | anthropic | `none` | 0 | no | no |
| `deepseek/deepseek-r1-0528` | deepseek | `raw_text` | 5498 | yes | YES |
| `deepseek/deepseek-v3.2` | deepseek | `raw_text` | 3291 | yes | YES |
| `qwen/qwen3-32b` | qwen | `raw_text` | 4040 | yes | YES |
| `qwen/qwen4-35b-a3b` | qwen | `raw_text` | 750 | yes | YES |
| `z-ai/glm-5.3` | z-ai | `raw_text` | 4935 | yes | YES |
| `moonshotai/kimi-k2.5` | moonshotai | `raw_text` | 10049 | yes | YES |
| `openai/gpt-oss-120b` | openai-oss | `raw_text` | 1698 | yes | YES |
| `x-ai/grok-4.5` | x-ai | `summary_only` | 0 | no | no |

## Sub-pilot 2b: De-duplication & Probability-Vector Pilot (13 Sonnet Positions, 7 Episodes)

Metric: expected negative log₂ probability (cross-entropy in bits) against 32-draw Sonnet ground truth on legal base actions (`omega1`). **Lower is better.** Note: 7-cluster percentile bootstrap CIs are descriptive and can undercover with only 7 episodes.

| Arm | n | Mean CE (bits) [95% ep-boot CI] | Excess KL (bits) | Pred H(q) | Top-1 (clear) | Median trace chars |
|---|---:|---:|---:|---:|---:|---:|
| `no_trace` | 39 | 1.5656 [1.1823, 2.2171] | 0.9854 | 1.7736 | 60.3% | 0 |
| `doubled` | 39 | 1.4091 [0.9632, 2.1654] | 0.8289 | 1.6542 | 76.9% | 4632 |
| `clean` | 39 | 1.4342 [0.9400, 2.3261] | 0.8540 | 1.6388 | 82.0% | 4100 |
| `clean_summary` | 39 | 1.4756 [0.9843, 2.2084] | 0.8954 | 1.6947 | 76.9% | 835 |
| `clean_truncated` | 39 | 1.5948 [1.0857, 2.3796] | 1.0146 | 1.7648 | 69.2% | 861 |
| `mismatched_clean` | 38 | 1.3588 [0.9687, 2.0726] | 0.7987 | 1.6722 | 79.0% | 3316 |

### Paired Contrasts (39 complete cells; 38 for `mismatched_clean` contrasts; 7-episode bootstrap)

Negative difference means the first arm has **lower (better)** cross-entropy.

| Contrast | n | Mean ΔCE (bits) | Median ΔCE | 95% ep-boot CI | Improves / Hurts / Ties |
|---|---:|---:|---:|---:|---:|
| `clean_minus_no_trace` | 39 | -0.1314 | -0.0985 | [-0.2726, +0.1854] | 27 / 10 / 2 |
| `doubled_minus_no_trace` | 39 | -0.1565 | -0.0930 | [-0.2348, -0.0369] | 23 / 13 / 3 |
| `clean_minus_doubled` | 39 | +0.0251 | +0.0000 | [-0.1045, +0.2474] | 16 / 14 / 9 |
| `clean_summary_minus_clean` | 39 | +0.0414 | +0.0000 | [-0.1782, +0.1659] | 16 / 14 / 9 |
| `clean_truncated_minus_clean` | 39 | +0.1606 | +0.0823 | [-0.2368, +0.4508] | 13 / 24 / 2 |
| `clean_minus_mismatched` | 38 | +0.0580 | +0.0212 | [-0.1355, +0.3592] | 16 / 21 / 1 |
| `clean_summary_minus_no_trace` | 39 | -0.0900 | -0.0674 | [-0.2406, +0.0563] | 24 / 12 / 3 |
| `mismatched_minus_no_trace` | 38 | -0.1870 | -0.1243 | [-0.3048, -0.0799] | 26 / 9 / 3 |

### By Predictor (Self `sonnet` vs. Other `luna`, `grok`)

| Predictor | `clean − no_trace` | `clean − doubled` | `clean_summary − clean` | `clean − mismatched` |
|---|---:|---:|---:|---:|
| `sonnet` | +0.1695 | +0.1047 | -0.0961 | +0.2268 |
| `luna` | -0.3710 | -0.0701 | +0.2111 | -0.0587 |
| `grok` | -0.1927 | +0.0408 | +0.0091 | +0.0189 |

### Sensitivity Splits

- **10 positions where `clean != doubled` (after 1,200-char cap):** `clean − no_trace` = `-0.1012` bits, `clean − doubled` = `+0.0432` bits, `clean_summary − clean` = `+0.0511` bits.
- **7 split-distribution positions (H(p_gt) > 0.25 bits):** `clean − no_trace` = `-0.1656` bits, `clean − mismatched` = `+0.0782` bits, `clean_summary − clean` = `+0.0818` bits.
