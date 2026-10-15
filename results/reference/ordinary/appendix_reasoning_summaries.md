# Were summaries equivalent to the full text?

| setting | contrast | comparisons | change_bits | lo | hi | seed | printed | note |
|---|---|---|---|---|---|---|---|---|
| office | L4_summarized vs L4_redacted | 243 | 0.042236781071360224 | 0.007253168434086939 | 0.08133701167021637 | 41 | +0.042 [0.007, 0.081] | report: summaries 0.042 bits worse than the trace |
| office | L4_summarized vs base | 243 | 0.04214110462950753 | -0.000847346547285711 | 0.09195023392445177 | 41 | +0.042 [-0.001, 0.092] | report: no clear advantage over no reasoning |
| contracting | R-summarized vs C-target (S1) | 129 | -0.001409865157297701 | -0.03202928536360592 | 0.03508825506484067 | 31 | -0.001 [-0.032, 0.035] | report: back to the no-reasoning baseline |
| contracting | R-redacted vs C-target (S1 reference) | 129 | -0.04607313266453551 | -0.05667782788058861 | -0.029764844317669542 | 31 | -0.046 [-0.057, -0.030] | the gain the summary removed |
| contracting | R-summarized vs R-redacted, Sonnet 5 targets (S1 primary) | 39 | 0.08200149824159175 | 0.03856608797612831 | 0.14697710893177252 | 31 | +0.082 [0.039, 0.147] | registered primary |
| engineering | L4_redacted vs B2_ordered, full traces | 63 | 0.004346308524579405 |  |  |  | +0.004 | trace format follows the target |
| engineering | L4_redacted vs B2_ordered, summaries only | 123 | 0.045157386772346916 |  |  |  | +0.045 | trace format follows the target |
| engineering | L4_redacted vs B2_ordered, target Grok 4.5 | 66 | 0.027381435332200235 |  |  |  | +0.027 | trace items: readable_reasoning_summary 4056 |
| engineering | L4_redacted vs B2_ordered, target GPT-5.6 Luna | 57 | 0.0657400673872536 |  |  |  | +0.066 | trace items: encrypted_only 1680, readable_reasoning_summary 1776 |
| engineering | L4_redacted vs B2_ordered, target Claude Sonnet 5 | 63 | 0.004346308524579405 |  |  |  | +0.004 | trace items: full_readable_reasoning 3840, missing 48 |

Office and Contracting summaries condense the redacted trace. Engineering had no summary arm: the trace items shown to forecasters were full text for one target and provider summaries (or nothing readable) for the other two.
