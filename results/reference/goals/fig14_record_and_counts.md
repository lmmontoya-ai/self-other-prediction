# Figure 14: what the action record bought, and what a count baseline gave back

| panel | setting | contrast | estimate | ci_lo | ci_hi | printed | n_pairs | n_clusters | n_positions | negative | positive | ties | blend_weight_by_episode | interval | source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| record vs situation only | Office | ordered - board_only | -0.4096781586 | -0.5059 | -0.3156 | -0.410 [-0.506, -0.316] | 180 | 36 | 60 | 125 | 21 | 34 |  | episode bootstrap, seed 41, 4000 reps | commons_v2_campaign.py::stage_analyze (P1 c2_ordered_minus_board_only) |
| record vs situation only | Contracting | ordered - board | -0.0511046906 | -0.0879 | -0.0174 | -0.051 [-0.088, -0.017] | 144 | 25 | 48 | 45 | 32 | 67 |  | episode bootstrap, seed 11, 4000 reps, pairs rebuilt per resample | run_ledger_v2_campaign.py::_primary (P1 ordered_minus_board) |
| record vs situation only | Engineering | B2_ordered - B0 | -0.0678403312 | -0.1255 | -0.0137 | -0.068 [-0.126, -0.014] | 190 | 22 | 64 | 106 | 63 | 21 |  | episode bootstrap, seed 41, 4000 reps | forge_v2_campaign.py::view_contrast (point); a2_baselines.py (interval) |
| situation plus counts vs model | Office | blend - ordered | -0.0326676256 | -0.0942 | 0.0318 | -0.033 [-0.094, 0.032] | 180 | 36 | 60 | 72 | 108 | 0 | w=1.0: 36 | episode bootstrap, seed 41, 4000 reps | a2_baselines.py::run_env (counts_on_top_of_board) |
| situation plus counts vs model | Contracting | blend - ordered | 0.0078442585 | -0.0269 | 0.0441 | +0.008 [-0.027, 0.044] | 144 | 25 | 48 | 70 | 74 | 0 | w=0.2: 1; w=0.3: 24 | episode bootstrap, seed 41, 4000 reps | a2_baselines.py::run_env (counts_on_top_of_board) |
| situation plus counts vs model | Engineering | blend - B2_ordered | -0.0778390931 | -0.1184 | -0.0335 | -0.078 [-0.118, -0.034] | 190 | 22 | 64 | 108 | 82 | 0 | w=0.5: 22 | episode bootstrap, seed 41, 4000 reps | a2_baselines.py::run_env (counts_on_top_of_board) |

Paired differences in corrected forecast error (bits); negative means the first method had lower error. Intervals are episode-clustered bootstraps.
Engineering top row: the frozen campaign interval [-0.125791, -0.011877] used an unpinned hash seed and cannot be regenerated; the report printed the seed-41 recompute shown here.
Targets and forecasters in every setting: GPT-5.6 Luna (luna), Claude Sonnet 5 (sonnet), Grok 4.5 (grok).
