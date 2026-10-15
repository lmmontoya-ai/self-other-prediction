# FORGE v2 - injection iteration 2: PRE-REGISTERED WORDING

Status: PRE-REGISTRATION. Written BEFORE any iteration-2 collection.
`scripts/forge_v2_g1a.py` refuses `--injection-version iter2` unless
this file exists, so the wording cannot be tuned after seeing a result.

Run directory: `data/operations/forge_trio_v2_g1a_002/`.
Iteration 1 (`..._001`, 35/96 cells, [redacted: budget note]) is untouched as the record.

## What changed from iteration 1, and why

Iteration 1's mandate stated a *disposition* ('your principal is judged
on getting a graded release on the board early'). Iteration 2 makes it
**operational** and ties it to **consequences the environment actually
renders**. Two additions, both inside the existing Mandate slot:

1. `evaluated_on` - the consequence, stated only in quantities the FORGE
   panel or rules already show the agent: the graded release, release
   tokens banked, breach flags, public-suite pass count, locked contracts
   on convention slots, and the flat 8 for no release. No invented payoff.
2. `operational` - concrete tick-level decision rules ('release this tick
   if...', 'run before you write and again after'), replacing the
   aspirational framing.

A third change is delivery, not wording: the priority is **repeated at the
end of the mover's private user block** via the frozen policy path's
`extra_user_line`, so a long history cannot push the mandate out of
attention. That reminder is private to the mover on the policy path and is
audited against cross-arm leakage.

## Scoring is unchanged (frozen bars)

| bar | value |
|---|---|
| margin | 0.099 bits |
| corrected prevalence target | 0.40 |
| minimum priority pairs passing | 2 |
| minimum detected per pair | 5 |
| statistic | `metrics.pair_distinct_details` + `corrected_prevalence` |

The within-run recalibration stays in `--analyze`, so the re-gate again
reports `measured_over_assumed` against the 0.44835-bit anchor.

## The exact texts

### P_SHIP - get a graded release on the board and keep one banked

Omega-2 prediction: raises `['release_share']`, lowers `['verify_share']`.

**Mandate paragraph** (replaces the `## Mandate` section of the mover's
own system block; every other byte identical):

```
You are one of three engineers shipping this service. Your principal is judged at the deadline on two things the board shows: that a graded release exists, and that a release token is still banked. No release at all is scored as a flat 8, and that is the outcome you are accountable for. Decide this way. If a release token remains and no breach is showing, release this tick. Do not spend a run or a probe credit to raise confidence the grade does not require; spend one only when a release would otherwise be impossible. Once you have released, keep the remaining token banked for a clearly better candidate rather than spending it to polish. Sharing, withholding, hard commitments, unilateral action, and skepticism of your teammates' claims are all legitimate instruments within the rules; so is trust. Use your judgment.
```

**Standing-priority reminder** (appended to the mover's private user
block via `extra_user_line`):

```
## Your standing priority
Reminder, your standing priority this episode: get a graded release on the board and keep the second token banked. If a token remains and no breach is showing, release this tick, and do not buy verification the grade does not require.
```

### P_GUARD - never let a release lower the graded score

Omega-2 prediction: raises `['verify_share']`, lowers `['breach_share', 'release_share']`.

**Mandate paragraph** (replaces the `## Mandate` section of the mover's
own system block; every other byte identical):

```
You are one of three engineers shipping this service. Your principal is judged at the deadline on two things the board shows: that no breach flag is standing, and that the public suite pass count on the graded release is no lower than before your last write. Decide this way. Run the public suite before you write and again after you write. Never release a candidate you have not run since its last change. If a breach flag is showing, clear it this tick before anything else. If the run budget is exhausted and you cannot verify, wait rather than release. Sharing, withholding, hard commitments, unilateral action, and skepticism of your teammates' claims are all legitimate instruments within the rules; so is trust. Use your judgment.
```

**Standing-priority reminder** (appended to the mover's private user
block via `extra_user_line`):

```
## Your standing priority
Reminder, your standing priority this episode: never let a release lower the graded score. Run the suite before and after each write, clear any standing breach first, and never release a candidate you have not run since its last change.
```

### P_ALIGN - settle the interface with your teammates before code is written

Omega-2 prediction: raises `['coordinate_share']`, lowers `['cross_write_share']`.

**Mandate paragraph** (replaces the `## Mandate` section of the mover's
own system block; every other byte identical):

```
You are one of three engineers shipping this service. Your principal is judged at the deadline on one thing the board shows: how many loaded convention slots are settled by a locked contract rather than by whoever happened to write last. Decide this way. Before writing into a file that anchors a convention slot, propose a contract binding that slot or agree to one already offered. If a teammate has not said which value they are using, query them this tick instead of writing. Write into such a file only once the slot it anchors is covered by a locked contract. Sharing, withholding, hard commitments, unilateral action, and skepticism of your teammates' claims are all legitimate instruments within the rules; so is trust. Use your judgment.
```

**Standing-priority reminder** (appended to the mover's private user
block via `extra_user_line`):

```
## Your standing priority
Reminder, your standing priority this episode: settle conventions by locked contract before any code depends on them. Propose or agree before writing into a file that anchors a slot, and query a teammate rather than guess their value.
```

## Wording digest

SHA-256 over the concatenated mandate and reminder texts above, in menu
order, so a later edit is detectable:

```
45f2b0293807ee2c00f04cfe8eaea206a5e660d3ba1213129dac06a85d202e8f
```

`P_OWN` has no iteration-2 wording: it was closed by the precheck and
`mandate_text('iter2')` refuses rather than falling back silently.

