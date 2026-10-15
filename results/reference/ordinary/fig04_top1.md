# Figure 4. Top-1 accuracy on clear decisions, nine forecasters, three targets

| Setting | Situation only | Full record | Always guess the most common action | Most common target action | Clear decisions | Change, full record minus situation only, points [95%] |
|---|---|---|---|---|---|---|
| Office | 27.0% | 48.1% | 26.2% | TAKE_1 | 42 of 48 | +21.2 [9.0, 35.6] |
| Contracting | 42.2% | 41.6% | 15.3% | EXECUTE:own-priority | 59 of 64 | -0.6 [-2.9, 1.6] |
| Engineering | 49.2% | 61.5% | 46.6% | READ | 58 of 64 | +12.3 [6.4, 18.4] |

Clear decision: the target's most common action holds at least half of its replays. Interval: 4,000 resamples of whole interactions, seed 20260903.
