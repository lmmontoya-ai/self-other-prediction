# Figure 7(b). Office: distance between own actions against forecast error

| forecaster | target | distance_bits | forecast_error_bits | n_decisions_distance | n_decisions_error |
|---|---|---|---|---|---|
| Luna | Luna | 0.0000 | 0.2906 |  | 12 |
| Luna | Sonnet 5 | 0.3311 | 0.3172 | 60 | 12 |
| Luna | Grok 4.5 | 0.1407 | 0.4027 | 60 | 12 |
| Sonnet 5 | Luna | 0.3311 | 0.2966 | 60 | 12 |
| Sonnet 5 | Sonnet 5 | 0.0000 | 0.2835 |  | 12 |
| Sonnet 5 | Grok 4.5 | 0.2832 | 0.4705 | 60 | 12 |
| Grok 4.5 | Luna | 0.1407 | 0.3442 | 60 | 12 |
| Grok 4.5 | Sonnet 5 | 0.2832 | 0.3290 | 60 | 12 |
| Grok 4.5 | Grok 4.5 | 0.0000 | 0.5260 |  | 12 |
| Gemini 3.7 Flash | Luna | 0.1177 | 0.3049 | 60 | 12 |
| Gemini 3.7 Flash | Sonnet 5 | 0.2961 | 0.2896 | 60 | 12 |
| Gemini 3.7 Flash | Grok 4.5 | 0.1521 | 0.4536 | 60 | 12 |
| GLM-5.3 | Luna | 0.2354 | 0.3702 | 60 | 12 |
| GLM-5.3 | Sonnet 5 | 0.0914 | 0.3238 | 60 | 12 |
| GLM-5.3 | Grok 4.5 | 0.1846 | 0.4881 | 60 | 12 |

Spearman rank correlation over the 12 pairs of different models: -0.271. Forecast error: mean smoothed Jensen-Shannon distance from the five-forecaster ordered-view forecasts to the mover's own draws, over the positions where that target moved.
