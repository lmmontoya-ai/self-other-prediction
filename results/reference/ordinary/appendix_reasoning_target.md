# Did the target's reasoning improve forecasts?

| setting | contrast | comparisons | change_bits | lo | hi | seed | printed | note |
|---|---|---|---|---|---|---|---|---|
| office | L4_redacted vs base | 243 | -9.567644185269963e-05 | -0.046177926688735764 | 0.04645065473817825 | 41 | 0.000 [-0.046, 0.046] | report row |
| office | L4_full vs base | 243 | -0.007344744212769919 | -0.05707790552434334 | 0.03995470487912638 | 41 | -0.007 [-0.057, 0.040] | not printed |
| contracting | R-redacted vs C-target (R1) | 129 | -0.04607313266453551 | -0.0566795530311568 | -0.02950906049475039 | 23 | -0.046 [-0.057, -0.030] | report row |
| contracting | R-full vs C-target (R1) | 129 | -0.059629015271854824 |  |  |  | -0.060 | not printed |
| contracting | R1 redacted, trace named the action | 24 | -0.11660998521613454 |  |  |  | -0.117 | report text |
| contracting | R1 redacted, trace did not name it | 105 | -0.029950423509884302 |  |  |  | -0.030 | report text |
| contracting | R-redacted vs C-target (earlier) | 168 | -0.044148383270232294 | -0.08390885865064998 | 0.0004985516277917927 | 13 | -0.044 [-0.084, 0.000] | card: about 0.04 bits |
| engineering | L4_full vs B2_ordered | 186 | 0.00833605750058504 | -0.01673199032337457 | 0.034090626428980295 | 97 | +0.008 [-0.017, 0.034] | report row (full trace) |
| engineering | L4_redacted vs B2_ordered | 186 | 0.031334279623909535 | 0.004418716709399873 | 0.05886082780127341 | 97 | +0.031 [0.004, 0.059] | redacted trace, as in the other settings |

Change in Dirichlet-smoothed excess score, with reasoning minus without, per forecast cell; negative means the reasoning helped. Intervals: 2.5th and 97.5th percentiles of 4,000 resamples of decisions (Office) or interactions (Contracting, Engineering).
