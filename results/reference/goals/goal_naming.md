# Could another model identify the goal? Share of goals named correctly

| setting | view | shows | reported_metric | reported | printed | modal_accuracy | draw_accuracy | draw_accuracy_definition | n_cells | n_draws | count_rule_accuracy | n_positions | chance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Office | board_only | situation only |  |  |  | 0.3555555556 | 0.3534722222 | mean over cells of the correct share of valid draws | 180 | 1440 | 0.9666666667 | 60 | 0.3333333333 |
| Office | ordered | action record | modal | 0.85 | 85% | 0.85 | 0.8458333333 | mean over cells of the correct share of valid draws | 180 | 1440 | 0.9666666667 | 60 | 0.3333333333 |
| Contracting | board | situation only |  |  |  | 0.2777777778 | 0.3258536585 | pooled: correct draws / valid draws | 144 | 1025 | 0.375 | 48 | 0.3333333333 |
| Contracting | ordered | action record | per_draw | 0.3228699552 | 32% | 0.3055555556 | 0.3228699552 | pooled: correct draws / valid draws | 144 | 1115 | 0.375 | 48 | 0.3333333333 |
| Engineering | B0 | situation only | modal | 0.625 | 62% | 0.625 | 0.609375 | mean over cells of the correct share of valid draws | 192 | 1536 | 0.6875 | 64 | 0.3333333333 |
| Engineering | B2_ordered | action record |  |  |  | 0.609375 | 0.60546875 | mean over cells of the correct share of valid draws | 192 | 1536 | 0.6875 | 64 | 0.3333333333 |

Office and Engineering print modal accuracy (the cell's most common answer; ties to the alphabetically first goal); Contracting prints pooled per-draw accuracy. The count rule is a post hoc leave-one-episode-out naive Bayes classifier on the visible history.
Targets and forecasters in every setting: GPT-5.6 Luna (luna), Claude Sonnet 5 (sonnet), Grok 4.5 (grok).
