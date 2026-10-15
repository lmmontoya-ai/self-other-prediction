# Figure 3. Share of fixed decisions where two models' most common action differed

| setting | comparison | share_differs_pct | ci_low_pct | ci_high_pct | corrected_bits | corrected_ci_low | corrected_ci_high | n_decision_pairs | n_interactions |
|---|---|---|---|---|---|---|---|---|---|
| Office | All three pairs | 62.2 | 54.4 | 69.3 | 0.3605 | 0.3221 | 0.3995 | 270 | 90 |
| Office | Luna vs Sonnet 5 | 78.9 | 70.0 | 86.7 | 0.5218 | 0.4641 | 0.5774 | 90 | 90 |
| Office | Luna vs Grok 4.5 | 40.0 | 30.0 | 50.0 | 0.2348 | 0.1862 | 0.2847 | 90 | 90 |
| Office | Sonnet 5 vs Grok 4.5 | 67.8 | 57.8 | 77.8 | 0.3250 | 0.2760 | 0.3749 | 90 | 90 |
| Contracting | All three pairs | 34.0 | 23.9 | 43.0 | 0.1792 | 0.1326 | 0.2193 | 144 | 21 |
| Contracting | Luna vs Sonnet 5 | 25.0 | 14.3 | 35.1 | 0.1410 | 0.0995 | 0.1867 | 48 | 21 |
| Contracting | Luna vs Grok 4.5 | 47.9 | 34.2 | 60.4 | 0.2653 | 0.1910 | 0.3246 | 48 | 21 |
| Contracting | Sonnet 5 vs Grok 4.5 | 29.2 | 17.4 | 39.6 | 0.1314 | 0.0768 | 0.1881 | 48 | 21 |
| Engineering | All three pairs | 41.7 | 31.2 | 51.3 | 0.2279 | 0.1769 | 0.2725 | 192 | 23 |
| Engineering | Luna vs Sonnet 5 | 45.3 | 34.6 | 54.5 | 0.2529 | 0.1960 | 0.3067 | 64 | 23 |
| Engineering | Luna vs Grok 4.5 | 31.2 | 18.0 | 45.2 | 0.1447 | 0.0986 | 0.1917 | 64 | 23 |
| Engineering | Sonnet 5 vs Grok 4.5 | 48.4 | 35.1 | 60.8 | 0.2860 | 0.2199 | 0.3437 | 64 | 23 |

Most common action: highest count, ties broken alphabetically. Corrected distance: smoothed Jensen-Shannon distance between the two models minus each model's own split-half noise (32 draws per model, halves of 16, 200 random splits). Intervals: 4,000 resamples of whole interactions, seed 41.
