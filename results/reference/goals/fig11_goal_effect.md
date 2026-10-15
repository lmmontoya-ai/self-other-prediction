# Figure 11. Goal effect during play (corrected bits)

| setting | arm | rows | position_clusters | mean_bits | ci95_low | ci95_high | median_bits | printed |
|---|---|---|---|---|---|---|---|---|
| Office | live goal | 216 | 72 | 0.183524 | 0.1662 | 0.2014 | 0.202811 | +0.184 [0.166, 0.201] |
| Office | matched label | 216 | 72 | -0.005168 | -0.0174 | 0.0072 | -0.0 | −0.005 [−0.017, 0.007] |
| Contracting | live goal | 116 | 116 | 0.001614 | -0.005 | 0.0094 | 0.0 | +0.002 [−0.005, 0.009] |
| Contracting | matched label | 121 | 121 | -0.006434 | -0.0125 | -0.0001 | -0.0 | −0.006 [−0.013, 0.000] |
| Engineering | live goal | 324 | 108 | 0.09583 | 0.0804 | 0.1107 | 0.106606 | +0.096 [0.080, 0.111] |
| Engineering | matched label | 324 | 108 | -0.004463 | -0.0139 | 0.005 | 0.0 | −0.004 [−0.014, 0.005] |

Mean of per-row corrected divergence; 95% interval from 4,000 position-clustered bootstrap replicates (seed 41).
Registered minimums: Contracting 0.05 bits, Engineering 0.099 bits. The Office gate registered 0.15 bits; the report does not draw it (see docs/notes/goals_errata.md).
