# New model versions changed behavior (successor bridge, Q1)

| setting | replaced model to newer version | decisions | mean X (bits) | 95% interval | share of decisions with X >= 0.038 |
|---|---|---|---|---|---|
| Office | Luna to Sol | 7 | 0.136 | [0.034, 0.255] | 0.57 |
| Office | Sonnet 5 to Fable 5 | 6 | 0.180 | [0.015, 0.478] | 0.50 |
| Office | Grok 4.5 to Grok 4.6 | 7 | 0.015 | [0.004, 0.027] | 0.00 |
| Contracting | Luna to Sol | 5 | 0.062 | [0.030, 0.106] | 0.80 |
| Contracting | Sonnet 5 to Fable 5 | 5 | 0.157 | [0.047, 0.289] | 0.60 |
| Contracting | Grok 4.5 to Grok 4.6 | 6 | 0.141 | [0.013, 0.341] | 0.50 |

X: floor-corrected distance of the newer version's replays from the replaced model's own replays at the same decision (0 = indistinguishable). No Engineering bridge was run. The report card prints no number; linking it to this analysis is an inference.
