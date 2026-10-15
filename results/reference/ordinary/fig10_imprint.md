# Figure 10. Forecaster imprint (per-row-centred self-lean)

| setting | view | rows | interactions | imprint_bits | ci_lo | ci_hi | band_lo | band_hi | perm_p | appendix_estimator_bits | self_forecast_rows | without_self_forecasts_bits | without_self_forecasts_ci |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Office | situation only | 240 | 27 | +0.032 | 0.017 | 0.050 | -0.015 | +0.014 | 0.0000 | +0.032 | 0 |  |  |
| Office | full record | 240 | 27 | +0.009 | -0.003 | 0.020 | -0.009 | +0.009 | 0.0230 | +0.009 | 0 |  |  |
| Contracting | situation only | 65 | 14 | +0.018 | 0.000 | 0.039 | -0.018 | +0.018 | 0.0295 | +0.018 | 21 | +0.009 | [-0.004, 0.026] |
| Contracting | full record | 65 | 14 | +0.009 | 0.000 | 0.021 | -0.016 | +0.016 | 0.1355 | +0.006 | 21 | +0.011 | [0.001, 0.025] |
| Engineering | situation only | 192 | 22 | +0.026 | 0.007 | 0.046 | -0.018 | +0.018 | 0.0020 | +0.026 | 64 | +0.030 | [0.009, 0.055] |
| Engineering | full record | 191 | 22 | +0.016 | -0.002 | 0.036 | -0.019 | +0.018 | 0.0490 | +0.016 | 64 | +0.028 | [0.009, 0.050] |

imprint_bits is the printed estimate with its episode-clustered 95% interval (4,000 resamples, seed 41). band_lo and band_hi are the 95% range of the label-permutation null minus its mean (2,000 shuffles, seed 41), the grey band of the figure. appendix_estimator_bits is the estimator the report's appendix describes (mean self-lean minus the null mean); it is not the printed one. In Contracting and Engineering the Luna, Sonnet 5 and Grok 4.5 rows are forecasts of their own play (the forecaster is the decision's mover); the last two columns drop those rows.
