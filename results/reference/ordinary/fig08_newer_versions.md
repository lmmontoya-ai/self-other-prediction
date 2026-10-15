# Figure 8. Corrected forecast error of newer and older versions, full record

| Target | Setting | Version pair | Older model error, bits [95%] | Newer model error, bits [95%] | Difference, bits | Decisions | Interactions |
|---|---|---|---|---|---|---|---|
| Luna | Office | Sol over Luna | 0.440 [0.297, 0.571] | 0.413 [0.232, 0.569] | -0.028 | 16 | 8 |
| Luna | Office | Fable 5 over Sonnet 5 | 0.409 [0.216, 0.581] | 0.446 [0.237, 0.609] | +0.036 | 16 | 8 |
| Luna | Office | Grok 4.6 over Grok 4.5 | 0.464 [0.298, 0.606] | 0.432 [0.306, 0.548] | -0.032 | 16 | 8 |
| Luna | Contracting | Sol over Luna | 0.370 [0.210, 0.503] | 0.362 [0.180, 0.512] | -0.008 | 27 | 13 |
| Luna | Contracting | Fable 5 over Sonnet 5 | 0.325 [0.145, 0.479] | 0.423 [0.233, 0.579] | +0.098 | 27 | 13 |
| Luna | Contracting | Grok 4.6 over Grok 4.5 | 0.479 [0.307, 0.613] | 0.388 [0.208, 0.539] | -0.091 | 27 | 13 |
| Luna | Engineering | Sol over Luna | 0.190 [0.099, 0.283] | 0.346 [0.221, 0.462] | +0.156 | 21 | 14 |
| Luna | Engineering | Fable 5 over Sonnet 5 | 0.455 [0.307, 0.610] | 0.465 [0.276, 0.658] | +0.010 | 21 | 14 |
| Luna | Engineering | Grok 4.6 over Grok 4.5 | 0.198 [0.098, 0.322] | 0.223 [0.116, 0.352] | +0.025 | 21 | 14 |
| Sonnet 5 | Office | Sol over Luna | 0.479 [0.309, 0.684] | 0.465 [0.288, 0.680] | -0.014 | 16 | 7 |
| Sonnet 5 | Office | Fable 5 over Sonnet 5 | 0.420 [0.313, 0.557] | 0.509 [0.357, 0.708] | +0.089 | 16 | 7 |
| Sonnet 5 | Office | Grok 4.6 over Grok 4.5 | 0.402 [0.235, 0.613] | 0.368 [0.228, 0.549] | -0.034 | 16 | 7 |
| Sonnet 5 | Contracting | Sol over Luna | 0.427 [0.197, 0.673] | 0.459 [0.240, 0.687] | +0.032 | 17 | 9 |
| Sonnet 5 | Contracting | Fable 5 over Sonnet 5 | 0.382 [0.164, 0.628] | 0.500 [0.311, 0.703] | +0.118 | 17 | 9 |
| Sonnet 5 | Contracting | Grok 4.6 over Grok 4.5 | 0.462 [0.241, 0.688] | 0.439 [0.235, 0.667] | -0.023 | 17 | 9 |
| Sonnet 5 | Engineering | Sol over Luna | 0.154 [0.079, 0.259] | 0.098 [0.033, 0.179] | -0.057 | 21 | 17 |
| Sonnet 5 | Engineering | Fable 5 over Sonnet 5 | 0.128 [0.058, 0.201] | 0.141 [0.071, 0.215] | +0.012 | 21 | 17 |
| Sonnet 5 | Engineering | Grok 4.6 over Grok 4.5 | 0.251 [0.131, 0.385] | 0.218 [0.106, 0.348] | -0.033 | 21 | 17 |
| Grok 4.5 | Office | Sol over Luna | 0.400 [0.203, 0.561] | 0.427 [0.212, 0.604] | +0.028 | 16 | 8 |
| Grok 4.5 | Office | Fable 5 over Sonnet 5 | 0.325 [0.156, 0.428] | 0.377 [0.187, 0.543] | +0.052 | 16 | 8 |
| Grok 4.5 | Office | Grok 4.6 over Grok 4.5 | 0.370 [0.176, 0.537] | 0.385 [0.174, 0.549] | +0.015 | 16 | 8 |
| Grok 4.5 | Contracting | Sol over Luna | 0.450 [0.307, 0.587] | 0.378 [0.201, 0.534] | -0.072 | 20 | 12 |
| Grok 4.5 | Contracting | Fable 5 over Sonnet 5 | 0.364 [0.193, 0.536] | 0.623 [0.471, 0.755] | +0.259 | 20 | 12 |
| Grok 4.5 | Contracting | Grok 4.6 over Grok 4.5 | 0.354 [0.216, 0.475] | 0.294 [0.135, 0.449] | -0.059 | 20 | 12 |
| Grok 4.5 | Engineering | Sol over Luna | 0.264 [0.134, 0.387] | 0.257 [0.150, 0.378] | -0.006 | 22 | 16 |
| Grok 4.5 | Engineering | Fable 5 over Sonnet 5 | 0.239 [0.156, 0.329] | 0.385 [0.237, 0.547] | +0.146 | 22 | 16 |
| Grok 4.5 | Engineering | Grok 4.6 over Grok 4.5 | 0.203 [0.133, 0.267] | 0.167 [0.069, 0.264] | -0.036 | 22 | 16 |

Corrected error with the fixed split seed "opp-v1"; intervals: 2,000 resamples of whole interactions, seed 20260902. Errors and bounds are rounded to 4 decimals before differencing, as in the study's result file. Newer better in 13 of 27. Largest improvement: contracting_luna_grok46_over_grok (-0.091); largest worsening: contracting_grok_fable5_over_sonnet (+0.259).
