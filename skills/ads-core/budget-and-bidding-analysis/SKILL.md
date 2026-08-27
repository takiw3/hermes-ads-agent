---
name: budget-and-bidding-analysis
description: Use to assess how money is allocated and how bids are set - current versus proposed spend in both human-readable and API units, daily and monthly and campaign ceilings, shared budget effects, pacing and overdelivery, bid strategy fit against conversion volume and learning state, target economics, conversion lag, and the downside case with explicit stop conditions.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [budget, bidding, pacing, ceilings, micros, shared-budgets, learning-state]
    related_skills: [spend-scenario-modeling, google-ads-audit, meta-ads-audit, campaign-strategy-and-planning, ads-change-set-builder]
---

# Budget and bidding analysis

Where the money goes and what decides how fast it leaves.

Every figure here appears twice: in the currency the owner thinks in, and in
the unit the API uses. Most catastrophic budget errors are unit errors, and
showing both makes them visible before they are applied.

## When to use

- Reviewing whether spend is allocated sensibly.
- A budget change is being considered.
- Bid strategy is being chosen or questioned.
- Pacing is uneven, or budgets exhaust early.
- Before scaling, to check the structure survives more money.

## When not to use

- To model several futures. Use `spend-scenario-modeling`.
- To apply a change. Use `ads-change-set-builder`, and a human applies it.
- To diagnose a decline. Use `performance-diagnostics`.

## Inputs

Required:

- Current budgets, bid strategies, and spend for a stated window.
- Account currency and timezone.
- The owner's target CAC, CPA, ROAS, MER, margin, and payback expectation.
- The business-wide monthly media ceiling.

Optional:

- Shared budget membership and every campaign attached.
- Conversion volume per campaign, for learning-state assessment.
- Conversion lag distribution.

## Source handling

Owner-approved economics come first. Account history comes second. Generic
industry benchmarks come last, cited from the benchmark registry with their
publication and expiration dates, and never presented as a prediction for
this business.

All currency arithmetic uses decimal types. Binary floating point is never
used for money, because the rounding errors are silent and compound.

Google budgets are stated in micros and in account currency. Meta budgets are
stated in the account's minor unit and in account currency. Zero-decimal
currencies are handled explicitly rather than assumed away.

## Steps

1. Read account currency, timezone, and the minimum budget the platform
   enforces.
2. State current spend against configured budget. A configured budget is not
   spend, and the difference is often the finding.
3. Check pacing: even, front-loaded, or exhausting early.
4. Check platform overdelivery behaviour and what the real monthly maximum is
   rather than the nominal daily figure times thirty.
5. Identify shared budgets and every campaign attached to each.
6. Assess bid strategy against conversion volume in the window and the
   learning state.
7. Compare cost per result against the owner's targets, with conversion lag
   accounted for.
8. Check every ceiling: daily, monthly, campaign, experiment, and
   business-wide.
9. State the downside case and the stop conditions.

## Output contract

```yaml
status: complete | partial | needs_input
account_reference: Unavailable
currency: Unavailable
timezone: Unavailable
window: Unavailable
current_spend: Unavailable
configured_budget: Unavailable
budget_api_units: Unavailable
pacing: Unavailable
overdelivery_note: Unavailable
shared_budgets: []
campaigns_affected_by_shared_budget: []
bid_strategy: Unavailable
conversion_volume: Unavailable
learning_state: Unavailable
bid_strategy_fit: Unavailable
target_economics: Unavailable
actual_vs_target: Unavailable
conversion_lag_note: Unavailable
ceilings: {}
ceiling_breaches: []
downside_case: Unavailable
maximum_authorized_loss: Unavailable
stop_conditions: []
confidence: low | medium | high
approval_required: true
```

## Permission boundaries

Permission level: **2 — local plans and previews**.

No budget is changed, no bid is set, no strategy is switched. Every one of
those is a spend-affecting change requiring an approval bound to the exact
value, and in this version a human applies it in the platform interface.

Heuristics such as "pause at three times target CPA" or "increase budget by
20% when ROAS holds" are owner-configurable rules. They are never autonomous
spend instructions, and this skill never executes one.

## Privacy and policy

Budget and spend figures are commercially sensitive. They appear in reports
to the owner and in Executive handoffs, never in a Kanban card body, and
never in memory beyond what the operating profile records as a ceiling.

## Failure behaviour

- Currency or timezone unknown: `blocked`. Neither the money nor the day
  boundary means anything without them.
- Target economics unknown: report actuals and say no verdict is possible.
- Conversion tracking unreliable: refuse any bid strategy recommendation and
  say why. Bidding acts directly on the conversion signal.
- Fewer than 30 conversions in the window: report the figure, refuse the
  bidding conclusion.
- Shared budget membership unreadable: `partial`, and flag that a change to
  one campaign may move spend on campaigns not listed.
- Proposed change would breach a ceiling: `blocked`, naming the ceiling.

## Completion criteria

A clear picture of where money goes, whether the bid strategy suits the
account's actual conversion volume, and what the worst case costs.

## Example

```yaml
status: complete
account_reference: google:acct-primary
currency: CAD
timezone: America/Toronto
window: '2026-07-28 to 2026-08-26'
current_spend: 2,480.11 CAD
configured_budget: 82.00 CAD per day
budget_api_units: 82000000 micros
pacing: >-
  Even until the 20th, then exhausting by 3pm daily. Something raised
  competition or lowered efficiency mid-month.
overdelivery_note: >-
  Google may spend up to twice the daily budget on any given day, capped by
  the monthly equivalent of daily times 30.4. The real monthly maximum on 82
  CAD per day is about 2,493 CAD, not 2,460.
shared_budgets: []
campaigns_affected_by_shared_budget: []
bid_strategy: Maximize conversions, no target CPA
conversion_volume: 99 conversions in 30 days, but see the confidence note
learning_state: stable, not in learning
bid_strategy_fit: >-
  The strategy suits the volume. The problem is not the strategy, it is that
  the conversion signal feeding it is double-counted.
target_economics: Target CPA 85 CAD, contribution margin 46%, break-even about 156 CAD.
actual_vs_target: >-
  Reported CPA 25.05 CAD, which would be excellent. Corrected for the
  duplicate conversion action, the real figure is near 50.10 CAD, which is
  still comfortably inside target.
conversion_lag_note: >-
  About 18% of conversions arrive after the click day. The last 7 days of any
  window understate performance.
ceilings:
  daily: 82.00 CAD
  monthly_platform: 2,493 CAD effective
  monthly_business_wide: 6,000 CAD across both platforms
  campaign: not set
ceiling_breaches: []
downside_case: >-
  If the duplicate tag is removed and true CPA lands at 50 CAD, this account
  supports more spend. If the real figure turns out to be above 156 CAD, every
  additional dollar loses money. The gap between those two outcomes is why no
  budget increase is recommended before the tracking fix.
maximum_authorized_loss: >-
  Not set by the owner. Until it is, no scaling recommendation carries a
  documented loss limit and none is proposed.
stop_conditions:
  - Corrected CPA exceeds 120 CAD over any 14-day window.
  - Monthly business-wide spend reaches 6,000 CAD.
confidence: medium
approval_required: true
```

**Note to the owner:** your reported cost per lead of 25 CAD is not real, but
the corrected figure of about 50 is still well inside your 85 target. This
account probably deserves more money. I am not recommending it yet, because
"probably" on a doubled signal is not a good enough reason to spend more.
