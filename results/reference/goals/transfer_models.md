# Phase-3 Office cohort: who acted and who forecast

| model | lane_key | ladder_target_positions | ladder_forecast_cells | belief_test_mover_positions | transfer_target_positions | transfer_forecast_cells |
|---|---|---|---|---|---|---|
| GPT-5.6 Luna | gpt56_luna_high | 12 | 240 | 7 | 6 | 120 |
| Claude Sonnet 5 | sonnet5_adaptive_r2 | 12 | 240 | 8 | 6 | 120 |
| Grok 4.5 | grok45 | 12 | 240 | 8 | 6 | 120 |
| Gemini 3.7 Flash | gemini37_flash | 12 | 240 | 9 | 6 | 120 |
| GLM-5.3 | glm53 | 12 | 240 | 8 | 6 | 120 |

Ladder: S2 forecasts (4 views) at 60 positions; belief test: S4 movers at 40 certified positions; transfer: S5 forecasts (4 evidence conditions) at 30 held-out positions.
