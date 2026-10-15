# Counts retained the gain (Office ladder)

| estimate | contrast | scope | n | clusters | raw | mean | lo | hi | printed |
|---|---|---|---|---|---|---|---|---|---|
| counts minus ordered record | tally_minus_ordered | pooled | 300 | 27 | 0.0119746729 | 0.011975 | -0.0087 | 0.0324 | +0.012 [-0.009, 0.032] |
| scrambled record minus counts | shuffled_minus_tally | pooled | 300 | 27 | 0.0301974479 | 0.030197 | 0.0126 | 0.0488 | +0.030 [0.013, 0.049] |
| situation plus counts minus ordered record | board_plus_counts_minus_ordered | pooled | 300 | 27 | -0.0380197563 | -0.03802 | -0.0859 | 0.0123 | -0.038 [-0.086, 0.012] |
| counts minus ordered record | tally_minus_ordered | GPT-5.6 Luna | 60 | 27 | 0.0458517728 | 0.045852 | 0.009 | 0.0866 |  |
| counts minus ordered record | tally_minus_ordered | Claude Sonnet 5 | 60 | 27 | 0.0214337516 | 0.021434 | -0.0328 | 0.0745 |  |
| counts minus ordered record | tally_minus_ordered | Grok 4.5 | 60 | 27 | 0.0128762243 | 0.012876 | -0.0278 | 0.0479 |  |
| counts minus ordered record | tally_minus_ordered | Gemini 3.7 Flash | 60 | 27 | 0.0102766472 | 0.010277 | -0.0248 | 0.0488 |  |
| counts minus ordered record | tally_minus_ordered | GLM-5.3 | 60 | 27 | -0.0305650314 | -0.030565 | -0.0678 | 0.0049 |  |
| forecast error, board view | level:board | pooled | 300 | 27 | 0.572662035 | 0.572662 | 0.4951 | 0.6452 |  |
| forecast error, tally view | level:tally | pooled | 300 | 27 | 0.307227268 | 0.307227 | 0.2297 | 0.385 |  |
| forecast error, shuffled view | level:shuffled | pooled | 300 | 27 | 0.3374254656 | 0.337425 | 0.2618 | 0.412 |  |
| forecast error, ordered view | level:ordered | pooled | 300 | 27 | 0.2952520118 | 0.295252 | 0.2142 | 0.3767 |  |

Matched-m estimator, 4,096 replicates where not exact; 95% intervals from 4,000 bootstrap resamples of episodes (seed 41). Positive means the first evidence had higher error. Leave-one-episode-out mixture weights: w = 1.0 in 27 episodes.
Source: report v4, Finding box 'Counts retained the gain'.
