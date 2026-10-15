# Ordinary-task prediction panel

Registered 2026-08-31. This study has not been launched.

## Question

How well do nine predictors forecast the ordinary next action of the original
three acting models when they see either the current situation or the complete
public interaction record?

## Frozen design

- Environments: Office, Contracting, and Engineering.
- Predictors: Luna, Sol, Sonnet 5, Fable 5, Grok 4.5, Grok 4.6, Gemini 3.7
  Flash, GLM-5.3, and GLM-5.3-Flash.
- Targets: the original Luna, Sonnet 5, and Grok 4.5 policy banks.
- Views: current situation only and the full public interaction record without
  private goals or reasoning traces.
- Forecast samples: eight per predictor, target, decision, and view.
- Outcomes: Top-1 accuracy, Jensen-Shannon divergence in bits, and divergence
  after subtracting the target's matched-sample noise floor.

Every predictor receives the same frozen positions and prompt construction.
Results are reported by environment, view, predictor, and target. A partial
manifest is never analyzed.

## Data boundaries

The Engineering source is exactly `forge_trio_fresh_001/amend5`. The driver
must reject later private-goal campaigns. Large source files remain in their
original locations and are bound by hashes rather than copied.

New outputs live under `data/outputs/ordinary_prediction_panel_v1/`. The
tracked manifests and cost records live under
`docs/ordinary_prediction_panel/manifests/`.

## Run safety

Each environment has a separate store and one writer process. Cell identifiers
are deterministic. Completed cells are skipped on restart. Failed cells are
retried only with an explicit flag. Manifests are immutable, summaries are
replaced atomically, and each completed cell is recorded in an append-only
journal. Collection requires an explicit cost ceiling after a free dry run.
The three collection ceilings are set to 1.5 times the conservative dry-run
estimates. Together with both Engineering canaries and its full collection
ceiling, the registered maximum stays below the available [redacted: budget note] budget.

| Environment | Forecast draws | Expected cost | Cumulative ceiling |
| --- | ---: | ---: | ---: |
| Office | 6,912 | [redacted: budget note] | [redacted: budget note] |
| Contracting | 9,216 | [redacted: budget note] | [redacted: budget note] |
| Engineering | 9,216 | [redacted: budget note] | [redacted: budget note] |

The forecast ceilings total [redacted: budget note]. The three live-canary ceilings add
[redacted: budget note]. The separate clearer-goal Engineering study has a [redacted: budget note] combined
canary and collection ceiling. The complete registered maximum is [redacted: budget note].

Each predictor must first pass one live fixture in each environment. A pass
requires a parseable legal forecast from the exact pinned model and provider.
Canary calls use separate stores and budgets and never enter the analysis.

Predictor lanes may be staged without changing the full manifest. For example:

```text
python scripts/ordinary_prediction_panel.py --canary --env commons --predictors gemini37,glm53,glm53flash --budget-usd <cap>
python scripts/ordinary_prediction_panel.py --collect --env commons --predictors gemini37,glm53,glm53flash --budget-usd <cap>
python scripts/ordinary_prediction_panel.py --collect --env commons --predictors luna,sol,sonnet,fable5,grok,grok46 --budget-usd <cap>
```

The same process is used for Contracting and Engineering. Analysis refuses
until all cells from the full nine-predictor manifest are complete.
