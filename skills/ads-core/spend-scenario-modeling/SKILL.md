---
name: spend-scenario-modeling
description: Use to model several spending futures side by side with their assumptions made explicit - base, upside and downside cases, the data each depends on, sample-size and conversion-lag requirements, seasonality, confidence, maximum authorized loss, stop conditions and rollback - presenting scenarios as scenarios rather than as forecasts or promises.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [scenarios, modelling, forecasting-limits, assumptions, downside, stop-conditions]
    related_skills: [budget-and-bidding-analysis, campaign-strategy-and-planning, experiment-design-and-readout, paid-media-reporting]
---

# Spend scenario modeling

What happens if the owner spends more, less, or differently — with every
assumption written down where it can be argued with.

A scenario is not a forecast. Nothing here is a promise, and any output that
reads like one is wrong.

## When to use

- The owner is deciding whether to increase or decrease spend.
- Budget is being reallocated between platforms or campaigns.
- Planning a seasonal push or a launch.
- Deciding whether a target is reachable at all at a given budget.

## When not to use

- To report what happened. Use `paid-media-reporting`.
- To evaluate the current allocation. Use `budget-and-bidding-analysis`.
- When conversion data is unreliable. A model built on a doubled signal
  produces confident nonsense.

## Inputs

Required:

- Current spend, results, and cost per result, with the window.
- Owner economics: margin, target CAC or ROAS, payback expectation.
- The ceiling that constrains the scenarios.

Optional:

- Impression share or reach headroom, which limits how far spend can scale
  before efficiency falls.
- Seasonality from prior years.
- Conversion lag distribution.
- Capacity constraints — a business that can serve 30 jobs a month should not
  model 60.

## Source handling

Every scenario names the assumptions it rests on and marks each as measured,
estimated, or assumed. A scenario whose assumptions are all assumed is
labelled as an illustration, not an analysis.

Efficiency is not assumed constant as spend rises. Scaling usually costs
more per result, and a model that ignores that is optimistic by construction.

Decimal arithmetic throughout. No floating-point money.

## Steps

1. State the current position with its window and confidence.
2. Identify the binding constraint: budget, impression share, audience size,
   creative volume, or fulfilment capacity.
3. Build the base case: current efficiency, current constraint.
4. Build the upside case, stating why efficiency might hold.
5. Build the downside case, stating what makes it plausible. The downside is
   the case that matters.
6. For each scenario, state the assumptions and their status.
7. State the sample size and runtime needed before the scenario could be
   judged.
8. Account for conversion lag in that runtime.
9. State the maximum authorized loss and the stop conditions.
10. State the rollback: how spend returns to current if it goes badly.
11. Label the whole output as scenarios.

## Output contract

```yaml
status: complete | partial | needs_input
account_reference: Unavailable
currency: Unavailable
current_position: Unavailable
binding_constraint: Unavailable
scenarios:
  - name: base | upside | downside
    monthly_spend: Unavailable
    expected_results: Unavailable
    expected_cost_per_result: Unavailable
    assumptions:
      - assumption: Unavailable
        status: measured | estimated | assumed
    risks: []
    confidence: low | medium | high
sample_size_required: Unavailable
minimum_runtime: Unavailable
conversion_lag_allowance: Unavailable
seasonality_note: Unavailable
maximum_authorized_loss: Unavailable
stop_conditions: []
rollback_plan: Unavailable
is_forecast: false
approval_required: true
```

## Permission boundaries

Permission level: **2 — local plans and previews**. Modelling changes
nothing. Choosing a scenario is the owner's decision; applying it is a human
action.

## Privacy and policy

Scenarios contain commercial figures and stay between this profile and the
owner or Executive profile. They do not go into a task-card body.

## Failure behaviour

- Conversion data unreliable: `blocked`. Say that any model would inherit the
  error and be more confident than the data supports.
- No margin available: model results but refuse profitability claims.
- Fewer than 30 conversions in the base window: state that the base case
  itself is uncertain, and widen the ranges accordingly.
- Capacity constraint unknown: ask. A scenario that generates more demand
  than the business can serve is a plan to waste money and damage a
  reputation.
- Owner asks for a guarantee: decline plainly and explain what the scenario
  can and cannot tell them.

## Completion criteria

Scenarios an owner can compare, each with its assumptions visible, a real
downside case, and a stop condition that would actually trigger.

## Example

```yaml
status: complete
account_reference: google:acct-primary
currency: CAD
current_position: >-
  2,480 CAD spent, 99 reported conversions, corrected to about 50 real
  conversions after the duplicate-tag adjustment. Corrected CPA about 50 CAD.
binding_constraint: >-
  Impression share. The account currently captures about 34% of available
  search impressions, so there is headroom, but the cheapest inventory is
  already being won.
scenarios:
  - name: base
    monthly_spend: 2,500 CAD
    expected_results: about 50 booked jobs
    expected_cost_per_result: about 50 CAD
    assumptions:
      - assumption: Corrected conversion count is accurate after the tag fix
        status: estimated
      - assumption: Cost per click stays near 4.20 CAD
        status: measured
    risks: [none beyond the tracking correction being wrong]
    confidence: medium
  - name: upside
    monthly_spend: 4,000 CAD
    expected_results: about 70 booked jobs
    expected_cost_per_result: about 57 CAD
    assumptions:
      - assumption: Efficiency degrades about 15% as impression share rises to 55%
        status: assumed
      - assumption: Fulfilment can absorb 70 jobs a month
        status: assumed
    risks:
      - >-
        The efficiency degradation figure is an assumption with nothing behind
        it in this account. It could be 5% or 40%.
      - >-
        70 jobs may exceed what the business can actually deliver, which turns
        a marketing win into a service problem.
    confidence: low
  - name: downside
    monthly_spend: 4,000 CAD
    expected_results: about 48 booked jobs
    expected_cost_per_result: about 83 CAD
    assumptions:
      - assumption: The additional spend buys mostly lower-intent queries
        status: assumed
      - assumption: Competition responds to the increased presence
        status: assumed
    risks:
      - >-
        At 83 CAD the account is still inside the 85 target and well inside
        the 156 break-even, so even this case does not lose money. It simply
        buys the extra 1,500 CAD of spend at close to no gain.
    confidence: low
sample_size_required: >-
  At least 50 conversions in the new spend level before the comparison means
  anything, which is about one month at the base rate.
minimum_runtime: 6 weeks, being 4 weeks of spend plus the lag allowance.
conversion_lag_allowance: >-
  About 18% of conversions arrive after the click day, so the final 7 days of
  any window will understate results.
seasonality_note: >-
  No prior-year data is available in this account, so seasonality is unmodelled
  and the scenarios may all be wrong in the same direction.
maximum_authorized_loss: >-
  Not set. The owner should set one before increasing spend. On the downside
  case the wasted amount is about 1,500 CAD per month.
stop_conditions:
  - Corrected CPA exceeds 120 CAD over any 14-day window.
  - Booked jobs exceed fulfilment capacity for two consecutive weeks.
  - Monthly business-wide spend reaches the 6,000 CAD ceiling.
rollback_plan: >-
  Return the daily budget to 82 CAD. Expect about 7 days of adjustment. No
  learning state is lost by a budget change alone.
is_forecast: false
```

**Note to the owner:** these are scenarios, not predictions. The upside case
rests on two assumptions I have no evidence for in your account. The most
useful number here is the downside: even if the extra spend performs badly,
you would still be inside your target. That is what makes this a reasonable
risk rather than a good bet.
