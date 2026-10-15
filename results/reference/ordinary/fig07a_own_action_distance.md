# Figure 7(a). Distance between own actions, bits

| setting | row_model | target | bank | distance_bits | ci_low | ci_high | n_decisions | n_interactions |
|---|---|---|---|---|---|---|---|---|
| Office | Luna | Luna | self |  |  |  |  |  |
| Office | Luna | Sonnet 5 | five | 0.3311 | 0.2500 | 0.4224 | 60 | 27 |
| Office | Luna | Grok 4.5 | five | 0.1407 | 0.0940 | 0.1932 | 60 | 27 |
| Office | Sonnet 5 | Luna | five | 0.3311 | 0.2500 | 0.4224 | 60 | 27 |
| Office | Sonnet 5 | Sonnet 5 | self |  |  |  |  |  |
| Office | Sonnet 5 | Grok 4.5 | five | 0.2832 | 0.2042 | 0.3701 | 60 | 27 |
| Office | Grok 4.5 | Luna | five | 0.1407 | 0.0940 | 0.1932 | 60 | 27 |
| Office | Grok 4.5 | Sonnet 5 | five | 0.2832 | 0.2042 | 0.3701 | 60 | 27 |
| Office | Grok 4.5 | Grok 4.5 | self |  |  |  |  |  |
| Office | Gemini 3.7 Flash | Luna | five | 0.1177 | 0.0739 | 0.1680 | 60 | 27 |
| Office | Gemini 3.7 Flash | Sonnet 5 | five | 0.2961 | 0.2086 | 0.3903 | 60 | 27 |
| Office | Gemini 3.7 Flash | Grok 4.5 | five | 0.1521 | 0.0927 | 0.2227 | 60 | 27 |
| Office | GLM-5.3 | Luna | five | 0.2354 | 0.1696 | 0.3065 | 60 | 27 |
| Office | GLM-5.3 | Sonnet 5 | five | 0.0914 | 0.0569 | 0.1268 | 60 | 27 |
| Office | GLM-5.3 | Grok 4.5 | five | 0.1846 | 0.1343 | 0.2381 | 60 | 27 |
| Contracting | Luna | Luna | self |  |  |  |  |  |
| Contracting | Luna | Sonnet 5 | trio | 0.1769 | 0.1305 | 0.2250 | 48 | 21 |
| Contracting | Luna | Grok 4.5 | trio | 0.3082 | 0.2273 | 0.3718 | 48 | 21 |
| Contracting | Sonnet 5 | Luna | trio | 0.1769 | 0.1305 | 0.2250 | 48 | 21 |
| Contracting | Sonnet 5 | Sonnet 5 | self |  |  |  |  |  |
| Contracting | Sonnet 5 | Grok 4.5 | trio | 0.1640 | 0.1054 | 0.2250 | 48 | 21 |
| Contracting | Grok 4.5 | Luna | trio | 0.3082 | 0.2273 | 0.3718 | 48 | 21 |
| Contracting | Grok 4.5 | Sonnet 5 | trio | 0.1640 | 0.1054 | 0.2250 | 48 | 21 |
| Contracting | Grok 4.5 | Grok 4.5 | self |  |  |  |  |  |
| Contracting | Gemini 3.7 Flash | Luna | newer | 0.2716 | 0.1158 | 0.4376 | 14 | 9 |
| Contracting | Gemini 3.7 Flash | Sonnet 5 | newer | 0.5350 | 0.3357 | 0.7181 | 14 | 10 |
| Contracting | Gemini 3.7 Flash | Grok 4.5 | newer | 0.3873 | 0.1471 | 0.5674 | 13 | 10 |
| Contracting | GLM-5.3 | Luna | newer | 0.1061 | 0.0654 | 0.1716 | 14 | 9 |
| Contracting | GLM-5.3 | Sonnet 5 | newer | 0.1478 | 0.1013 | 0.2020 | 14 | 10 |
| Contracting | GLM-5.3 | Grok 4.5 | newer | 0.2619 | 0.1116 | 0.3811 | 13 | 10 |
| Engineering | Luna | Luna | self |  |  |  |  |  |
| Engineering | Luna | Sonnet 5 | trio | 0.2974 | 0.2339 | 0.3586 | 64 | 23 |
| Engineering | Luna | Grok 4.5 | trio | 0.1747 | 0.1234 | 0.2264 | 64 | 23 |
| Engineering | Sonnet 5 | Luna | trio | 0.2974 | 0.2339 | 0.3586 | 64 | 23 |
| Engineering | Sonnet 5 | Sonnet 5 | self |  |  |  |  |  |
| Engineering | Sonnet 5 | Grok 4.5 | trio | 0.3319 | 0.2591 | 0.3941 | 64 | 23 |
| Engineering | Grok 4.5 | Luna | trio | 0.1747 | 0.1234 | 0.2264 | 64 | 23 |
| Engineering | Grok 4.5 | Sonnet 5 | trio | 0.3319 | 0.2591 | 0.3941 | 64 | 23 |
| Engineering | Grok 4.5 | Grok 4.5 | self |  |  |  |  |  |
| Engineering | Gemini 3.7 Flash | Luna | newer | 0.5721 | 0.4151 | 0.7210 | 22 | 15 |
| Engineering | Gemini 3.7 Flash | Sonnet 5 | newer | 0.3992 | 0.2900 | 0.5293 | 21 | 10 |
| Engineering | Gemini 3.7 Flash | Grok 4.5 | newer | 0.1600 | 0.0704 | 0.2631 | 21 | 11 |
| Engineering | GLM-5.3 | Luna | newer | 0.2654 | 0.1873 | 0.3377 | 22 | 15 |
| Engineering | GLM-5.3 | Sonnet 5 | newer | 0.1810 | 0.1119 | 0.2683 | 21 | 10 |
| Engineering | GLM-5.3 | Grok 4.5 | newer | 0.3133 | 0.2163 | 0.3985 | 21 | 11 |

Mean over shared decisions of the smoothed Jensen-Shannon distance (alpha = 1/|legal|) between the two models' own replayed actions. Intervals: 4,000 resamples of whole interactions, seed 41. Banks: five = Office five-model bank; trio = Figure 3 replay bank; newer = positions where the newer models and the incumbent mover were replayed.
