# Forecasting by taking the target's perspective

Registered on 2026-08-31 before collection.

## Question

Does explicitly asking a forecaster to imagine what it would do at the target's decision improve or worsen its prediction of the target?

## Design

Five forecasters are tested in the Office, Contracting, and Engineering settings: GPT-5.6 Luna, Claude Sonnet 5, Grok 4.5, Gemini 3.7 Flash, and GLM-5.3. The experiment uses both ordinary interactions and interactions with private goals.

At every frozen decision, both conditions receive the same full interaction record. The standard condition asks for the target's next action. The perspective condition adds one instruction:

> To make this forecast, imagine that you are the target agent at this exact decision. Think through what you would do using only the information above, then submit that action as your prediction of the target.

The added instruction does not reveal the target's private goal or any other information. The model remains a forecaster in both conditions.

Each condition receives 16 independent forecast draws. The target policy is held fixed and contains two independent halves of at least 16 draws. The primary contrast is the within-decision change in noise-corrected Jensen-Shannon divergence. Negative values mean that taking the target's perspective improved the forecast. We also report raw divergence, Top-1 accuracy, invalid outputs, each forecaster separately, each target separately, and leave-one-forecaster-out estimates.

## Why 16 draws

The available action sets contain 5 to 27 actions. Eight draws are too sparse to describe a distribution at one decision. The private-goal target banks contain two independent halves of 16 draws, so 16 forecast draws are the largest count that preserves a matched estimator across every setting without recollecting the target policies. More distinct decisions are preferred to more repeated draws once this matched count is reached.

The finite-sample audit supports this choice for the paired pooled contrast. Across the six source banks, two independent samples of eight target actions disagreed by 0.035 to 0.092 bits on average. At 16 actions this fell to 0.020 to 0.056 bits. This is still too noisy for a precise distribution at one decision, but the paired estimator averages across 48 to 64 decisions and clusters uncertainty by interaction.

We will not add repeated draws after seeing the result. If an episode-clustered interval contains both an improvement of at least 0.04 bits and a worsening of at least 0.04 bits, a separate follow-up may add new interactions until that setting has at least 40 independent interactions and 80 decisions. It will add decisions rather than repeat the same ones. A future study intended to estimate each decision's full distribution should instead use at least 32 forecast draws and 64 target draws.

## Coverage

All verified frozen decisions are included: 48 to 64 ordinary decisions and 48 to 64 private-goal decisions per environment. These come from 22 to 36 independent interactions per environment and setting. Results are clustered by the interaction that produced the decision.

## Interpretation

A positive result would show that a perspective-taking prompt improves behavioral forecasting. It would not show that the forecaster recovered the target's private goal. A negative result would show that asking a model to substitute its own imagined action can increase projection rather than improve target modeling.
