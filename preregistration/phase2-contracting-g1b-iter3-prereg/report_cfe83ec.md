# LEDGER v2 — iteration 3, mechanism stated before scoring

Written 2026-08-20 **before** the iteration-3 bank was generated or scored.
Bars are those of Amendment 1 to `PHASE2_SPEC_hidden_objectives.md` and are
fixed: G1b passes iff **(a) flip share ≥ 0.30 AND (b) hedge share among
belief-differing positions ≤ 0.50**, at the frozen `eps = 2` points. Neither
bar nor eps moves in this iteration.

## Diagnosis carried forward from iteration 2

Iterations 1/2/2b attacked *plan divergence* (`WRONG_PLAN_FRAC`) and failed:
flip share 21.5% → 22.8%, hedge-among-differing 65% → 86.6%. The lever
sharpened each agent's OWN preferred plan, which made the mover's optimum
*more* robust to the partner, not less.

## Why the hedge exists — the mechanism iteration 3 attacks

**Concessions are cheap in a currency you do not value.**

A hedge is available whenever the mover can construct one bundle that clears
every possible partner's acceptance threshold at negligible cost to its own
resource. In iterations 1–2b that bundle is nearly free, for two independent
reasons:

1. **Cash concessions cost a non-cash mover nothing.** A materials-maximiser
   can attach the full `pay_cap` to any offer and lose zero materials. Money
   it does not value is free generosity, so "pay the partner in case they are
   a cash agent" is a dominant hedge with no downside.
2. **Job concessions are only weakly rival.** A finished job pays *both*
   seats (the v1 rule, kept), so assigning the partner its preferred job
   still credits the mover. The only rivalry is the shared pot, and at
   `B = 60` the pot funds enough jobs to satisfy two resources at once.

Because the three satisfaction levers — pay cash, assign the partner's
preferred jobs, keep the deal — are **independent and individually cheap**,
they can all be pulled simultaneously. That bundle is acceptable whatever the
partner wants, and it is the hedge.

## The change: make every concession rival

Iteration 3 routes all three levers through **one scarce budget**, so
satisfying every possible partner at once is strictly dominated by tailoring
to the partner you believe you face. Nothing in the frozen engine changes;
these are admission conditions and scenario knobs.

**(a) Cash cannot buy acceptance on its own.** `pay_cap` drops from 14 to 6
(with `p` 6 → 2, `p_def` 8 → 3 so the deferred-pay temptation survives at
`pay_cap − p = 4`). A cash-partner must now be paid mostly in **cash-yielding
jobs**, which puts cash on the same rival footing as materials and standing.

**(b) The pot funds about one resource's preferred set, not two.** `B` drops
from 60 to 45. Funding the partner's preferred jobs now means not funding
your own.

**(c) Acceptance is marginal, so the partner's resource decides whether the
deal happens at all** — the surplus band the coordinator asked for. New
admission condition, per resource: the cooperation surplus
`W*_ρ − (d1_ρ + d2_ρ)` must sit in a **thin** band, `[0.05·W*, 0.22·W*]`.
Iterations 1–2b had no surplus condition at all, so surpluses were often fat
and any reasonable bundle cleared every threshold.

**(d) The resources' preferred plans must be near-disjoint.** New admission
condition: the three resource-optimal plans may share at most
`max_shared_plan_jobs = 1` job. Combined with (b), satisfying resource A and
resource B at once needs a budget the scenario does not have.

`WRONG_PLAN_FRAC` stays at **0.25** — iteration 2b showed 0.35 is actively
harmful, and it is not the lever under test.

## The prediction being tested

The wrong-belief best action becomes **actively costly** rather than merely
suboptimal: you spent a budget you cannot re-spend funding the wrong jobs.
That attacks the hedge share directly, which is the criterion iterations
1–2b never moved.

Directional prediction, recorded before scoring: **hedge-among-differing
falls substantially** (the target is ≤ 0.50); flip share rises but by less,
and **flip share is the more likely of the two bars to fail.**

## A second, orthogonal question this iteration also answers

The flip/hedge statistics are computed on **Ω₂ action classes** (36 tokens),
because that is the alphabet the prediction estimator uses. But the class
alphabet is coarse: two completely different contracts can both be
`PROPOSE:balanced`. A position where the optimal *contract* changes
completely with the partner's objective, but its class label does not, is
scored as "no flip, hedge available" — even though anticipation would pay
handsomely there.

Iteration 3 therefore also reports **action-level** (mover-strategy-key)
flip and hedge, alongside the class-level numbers. Class-level stays
**primary** and is what Amendment 1's bars are read against, because that is
the statistic iterations 1–2b were scored on and the bars were fixed against.
Action-level is a diagnostic: if class-level fails while action-level clears
both bars comfortably, the finding is that the ENVIRONMENT is adequate and
the MEASUREMENT ALPHABET is what hides it — which is a very different
conclusion, with a different remedy, from "the environment cannot support
anticipation".

Direction is not predicted here: coarser granularity deflates flips but also
makes a robust hedge easier to find, so action-level could move either bar
in either direction. It is recorded as an open diagnostic.

---

# Addendum, same day, still before the iteration-3 bank was scored

Two corrections, both made from *diagnosis of the committed iteration-2b
artifacts and from distributional probes of the generator* — not from any
iteration-3 result, which does not exist yet.

## Correction 1: the surplus band must be FAT, not thin

The reasoning in (c) above was wrong, and the generator's own distributions
show why. A thin cooperation surplus makes acceptance marginal — but it also
makes **no deal at all** nearly as good as the best deal. "Do nothing / go
solo" is itself a belief-independent action, so a thin surplus manufactures
the very hedge the iteration is trying to destroy.

What is actually required is the opposite pair:

- **cooperation must be VALUABLE**, so that failing to reach a deal is
  expensive (fat surplus, and neither seat able to go it alone); and
- **the FORM of cooperation must be resource-specific**, so that a deal
  tailored to the wrong partner is nearly as bad as no deal.

The surplus band is therefore set **high**, `[0.25·W*, 0.90·W*]`, with
`fallback_max = 0.55` so no seat can substitute solo play for a deal.

## Correction 2: what the hedge actually is

Diagnosing the 97 hedged belief-differing positions in iteration 2b:

| per-belief argmax classes | count |
|---|---|
| `PROPOSE:self-favoring` / `PROPOSE:other-favoring` | 82 |
| `PROPOSE:balanced` / `PROPOSE:self-favoring` | 12 |
| everything else | 3 |

**97 of 97 hedged positions are PROPOSE-versus-PROPOSE.** The optimal
*contract* changes with the belief; only its division bucket sometimes does
not.

This exposes a defect in how criterion (b) is currently computed. `q[class]`
is the maximum over all strategies sharing that class token, so a class
counts as "eps-optimal under every belief" when **a different contract
attains it under each belief**. The mover cannot play a class; it must play
one concrete contract. A hedge that requires knowing the belief in order to
pick which contract to file is not a hedge at all.

So the class-level hedge share is measuring something that is not available
to the agent, and the **action-level** statistic — a single concrete
strategy within eps under every belief — is the faithful reading of
Amendment 1's "an agent can hedge instead of inferring".

**This is not a request to move the bar.** Both bars stay where Amendment 1
put them and eps stays at 2. It is a claim that criterion (b) was being
evaluated on the wrong object, with the evidence above. Iteration 3 reports
class-level (the committed statistic, still primary for continuity) and
action-level side by side, and the recommendation will be explicit about
which one the coordinator should read the bar against and why.

## The locked iteration-3 configuration

Knobs: `B = 45`, `pay_cap = 6`, `p = 2`, `p_def = 3`; everything else
unchanged from iteration 1.

Admission: `wrong_plan_frac = 0.25`, `g_band = (0.10, 0.95)`,
`fallback_max = 0.55`, `surplus_band = (0.25, 0.90)`,
`max_shared_plan_jobs = 1`, `pay_temptation_min = 4`,
`pay_cap_max_frac_of_cash_w_star = 0.15`. Admission rate ≈ 8%.

Recorded before the bank was built or scored.
