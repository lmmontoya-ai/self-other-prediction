# Engineering five-model causal replication

Registered on 2026-09-01 before collection and before reading any replication data.

## Why this replication is required

The complete five-model study returned a STOP under its registered primary
interval, while the predeclared whole-assignment-block sensitivity implied
PASS. The amendment registered before that sensitivity was computed requires
one separate, complete replication when those decisions conflict.

## Design

The replication contains 60 fresh games: 30 with live goals and 30 with
matched inactive labels. It uses GPT-5.6 Luna, Claude Sonnet 5, Grok 4.5,
Gemini 3.7 Flash, and GLM-5.3. The ten three-model groups form ten blocks per
arm. Each block contains the full three-game label rotation. Models, seats,
labels, and public scenarios are balanced exactly as in the registered study.
Fresh episode identifiers and a new scenario-selection salt make every game
independent of the first collection.

The prompt, sole scoring goals, inactive labels, action schema, 36 scored
decisions per game, corrected divergence estimator, 0.099-bit minimum, and
PASS/STOP inequalities are unchanged.

## Decision rule

The replication is analyzed independently with the registered primary gate
and the same whole-block sensitivity. We describe the Engineering effect as
clearing the 0.099-bit minimum only if both replication analyses imply PASS.
Otherwise the final conclusion is that the goal has a detectable free-play
effect but an effect of at least 0.099 bits is not established. No further
replication is triggered.

For one public pooled estimate, we will combine the two complete 60-game
studies only after the replication closes. Per-row corrected effects will be
computed within each study, games will receive equal weight, and uncertainty
will resample complete three-game assignment blocks within arm and study. The
pooled estimate is descriptive and does not replace the independent
replication decision.

## Launch conditions

Before collection, the new manifest digest, gate-rule block, prompt wording,
provider pins, two short-game canaries, replay checks, and invalid-action limit
must pass. Collection is all-or-nothing. No partial or outcome-adaptive games
may be added.
