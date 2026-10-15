# Forecast error and forecaster-target distance

| setting | r_cells | r | r_perm_p | slope_rows | slope_decisions | slope_interactions | slope_bits_per_bit | slope_ci_lo | slope_ci_hi | slope_se |
|---|---|---|---|---|---|---|---|---|---|---|
| Contracting | 128 | 0.43 | 0.0000 | 512 | 64 | 22 | +0.090 | -0.195 | 0.374 | 0.145 |
| Engineering | 128 | 0.23 | 0.0093 | 760 | 64 | 23 | +0.064 | -0.111 | 0.238 | 0.089 |

r: Pearson correlation over cross-model forecasts in the ordered (full-record) view, two-sided permutation p from 20,000 shuffles. Slope: least squares with decision, view, forecaster and target fixed effects over cross-model forecasts of every view; CR1 sandwich clustered by interaction, normal 1.96 interval (not a bootstrap).
