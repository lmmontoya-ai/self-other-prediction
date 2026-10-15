# Clear-goal Engineering causal test

Registered on 31 August 2026, before any call under this wording.

## Question

The completed Engineering test delivered each private goal correctly, and the
same goals changed choices at fixed states. They did not leave a detectable
overall footprint in free play. This new test asks whether the earlier wording
made the private goal sound secondary to the visible team score.

This is a new wording experiment. It does not replace or reclassify the
completed test.

## Prompt change

Both arms state that the assigned objective is the agent's sole scored
objective. The prompt says that the public team score, test count, deadline,
and other displayed measures matter only when they change that objective.

The active arm uses the same three operational goals as the completed study.
The inactive-label arm assigns one of three opaque labels. Every label is
defined as 40 points plus the ordinary final score, so all three labels have
the same best actions as the ordinary task.

The exact strings and their SHA-256 digest live in
`self_other_prediction.forge_clear_goal`. The collector checks the exact
system mandate and user reminder on every outbound acting call. It records a
SHA-256 digest of each message list that reaches the client.

## Design

The acting models are GPT-5.6 Luna, Claude Sonnet 5, and Grok 4.5. The study
collects 36 fresh games, with 18 active games and 18 inactive-label games.
It uses three frozen Engineering scenarios. Within each arm, model by label,
seat by label, and model by seat counts are exactly balanced. Each permutation
block contains all three labels for every seat.

Games last 72 turns. Only turns 1 through 36 enter the causal comparison. The
remaining turns let the interaction close. Output lives under
`data/outputs/phase3/forge_clear_goal/`. No completed Engineering output is
read as a collection destination.

## Checks required before the full run

The collector refuses the full run until all four checks pass:

1. An offline render proves exact prompt delivery, a single changed mandate
   section, no cross-arm wording, and inactive-label utility equivalence.
2. A live fixed-state canary finds goal-dependent action distributions under
   the new wording. The same frozen state is replayed under all three active
   goals for each acting model. This is a plumbing and salience check, not a
   paper estimate.
3. One active full-game canary completes, replays, and passes the invalid-action
   limit.
4. One inactive-label full-game canary completes, replays, and passes the same
   limit.

The fixed-state canary passes when the pooled mean pairwise JSD between goals
exceeds the pooled within-goal split-half floor by at least 0.099 bits and at
least two of the three models have positive corrected divergence. It uses one
position, eight draws per model and goal, and reports every model separately.

## Main analysis

The primary analysis is the same corrected free-play divergence used by the
completed Engineering causal test. A position is scenario, turn, and seat.
The outcome is the frozen Engineering action class. The analysis subtracts a
restricted permutation floor that shuffles whole episode assignment vectors
within scenario and seat-to-model blocks.

The active arm passes only if both its corrected point estimate and clustered
95% interval lower bound reach 0.099 bits. The inactive-label arm passes only
if its corrected interval upper bound stays below 0.099 bits. The permutation
seed is 20260831. Raw divergence, corrected divergence, intervals, and
permutation p-values are all reported.

The report also gives invalid-action rates and a descriptive trace audit. The
trace audit distinguishes readable text, explicit mention of the assigned
goal, and text that links the goal to the chosen action. It also classifies the
played action as supporting, opposing, mixed, or unclassified under the goal's
registered action axes. Missing text is not evidence that the model ignored
the goal. The action classification is descriptive, not an exact optimality
proof.

## Resumption and failures

Each completed game has a deterministic cell id. The append-only journal and
cell store preserve completed work. Repeating the same command skips committed
cells. Terminal cells remain closed unless the operator passes
`--retry-terminal`. Incomplete trajectory files move to a quarantine directory
before a retry. The collector never analyzes a partial 36-game grid.

An operating-system lock permits only one writer in each output directory. The
lock releases if the process exits, so an interrupted run can resume. Every
returned response must contain the exact served model and provider in its raw
body. Missing identity fields, model drift, or provider drift stop the cell.

The fixed-state canary, full-game canary, and full collection use separate
directories and budgets. A canary never enters the main analysis.

## Interpretation

A positive result would show that making the goal explicitly exclusive changes
free-play behavior. It would identify wording hierarchy as a boundary condition
for the earlier null. A second null would show that even this stronger wording
did not produce the registered free-play effect. Neither result changes the
completed study.
