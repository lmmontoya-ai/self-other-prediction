# Did a correct belief help an agent act? (Office)

| estimate | units | n | clusters | raw | mean | lo | hi | positive | negative | ties | sign_p | printed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| utility, correct minus swapped partner goals | utility | 40 | 22 | 0.101875 | 0.101875 | 0.0384 | 0.165 | 11 | 2 | 27 | 0.02246 | 0.102 [0.038, 0.165] at 40 |
| action change beyond replicate floor | bits | 40 | 22 | 0.0498473556 | 0.049847 | 0.0107 | 0.0897 |  |  |  |  |  |

40 flip-certified decisions (bank 60, certified 49, selected 40); utility is the two-turn lookahead value under the true goals, other seats holding WAIT. 95% intervals: 4,000 episode resamples, seed 41.
