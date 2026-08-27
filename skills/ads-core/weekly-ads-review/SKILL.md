---
name: weekly-ads-review
description: Use for the owner's recurring bounded review - checking spend against pacing and ceilings, results against targets, measurement health, delivery and policy state, creative and audience trend, open experiments and open handoffs - producing a short list of what changed, what needs a decision, and what can wait.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [weekly-review, cadence, pacing, open-items, decisions, routine]
    related_skills: [paid-media-reporting, budget-and-bidding-analysis, performance-diagnostics, ads-learning-ledger, cross-team-ads-handoffs]
---

# Weekly ads review

The recurring pass that catches things while they are still small.

It is deliberately bounded. A weekly review that turns into a full audit every
week stops being done, and the point of a cadence is that it happens.

## When to use

- The owner's review cadence comes due.
- The owner asks "where are we".
- Before a decision that depends on the current week.
- After a change, to see the first week of its effect.

## When not to use

- As a substitute for a full audit. It is a check, not an investigation.
- To diagnose a problem it surfaces. It flags; diagnostics investigate.
- Automatically. This distribution ships no schedule. If the owner enables a
  recurring review later, that is a separate, explicit decision.

## Inputs

Required:

- The current week's snapshot for each connected account.
- The prior week, for comparison.
- Ceilings and targets from the operating profile.

Optional:

- Open experiments and their status.
- Open handoffs and their age.
- The learning ledger.

## Source handling

The week is defined in the account timezone, and the same boundary is used
every week. A shifting boundary makes every comparison meaningless.

Recent conversions are incomplete. The most recent days carry the lag caveat,
and a week-on-week comparison that includes them understates the current week.

## Steps

1. Confirm connections are still live. A revoked token is the most common
   silent failure.
2. Check spend against pacing and every ceiling.
3. Check results against targets, with the lag caveat applied.
4. Check measurement health: are the conversion counts still behaving?
5. Check delivery and policy state on every active campaign.
6. Check creative and audience trend for early fatigue or saturation signals.
7. Check open experiments against their decision dates.
8. Check open handoffs and their age.
9. Produce three lists: what changed, what needs a decision, what can wait.
10. Keep it short.

## Output contract

```yaml
status: complete | partial | blocked
week: Unavailable
timezone: Unavailable
connections: {}
spend_vs_pacing: Unavailable
ceiling_status: {}
results_vs_target: Unavailable
lag_caveat: Unavailable
measurement_health: Unavailable
delivery_and_policy: Unavailable
creative_trend: Unavailable
audience_trend: Unavailable
open_experiments: []
open_handoffs: []
what_changed: []
needs_a_decision: []
can_wait: []
next_review: Unavailable
```

## Permission boundaries

Permission level: **1 — bounded reads**, **2** for the artifact.

The review changes nothing and schedules nothing. It never pauses a campaign
that looks bad this week; a week is rarely enough evidence, and pausing is a
spend-affecting change requiring the owner.

## Privacy and policy

The review reports aggregate performance and policy state. No customer data,
audience membership, identifier, or search-term export appears in it.

Policy findings are reported as risk, and a week with no policy findings is a
week with no detected policy findings.

## Failure behaviour

- Connection lost: that is the first line of the review, before any numbers.
  Stale numbers presented as current are worse than no numbers.
- Week not comparable: say so and skip the comparison.
- Ceiling approaching: flag before it is breached, not after.
- Experiment past its decision date: flag it. An experiment nobody reads out
  is spend with no return.
- Handoff older than its deadline: flag it with what it is blocking.
- Nothing notable: say so in one line. A quiet week is a legitimate result
  and should not be padded.

## Completion criteria

An owner reads it in two minutes and knows whether anything needs them this
week.

## Example

```yaml
status: complete
week: '2026-08-20 to 2026-08-26'
timezone: America/Toronto
connections:
  google_ads: bounded_read_completed, verified 2026-08-27T14:05Z
  meta_ads: bounded_read_completed, verified 2026-08-27T14:06Z
spend_vs_pacing: >-
  Google 574.20 CAD against an expected 574.00. Meta 1,470.00 CAD against an
  expected 1,470.00. Both on pace.
ceiling_status:
  monthly_business_wide: 12,430 of 6,000 CAD
  note: >-
    The monthly business-wide ceiling of 6,000 CAD has been exceeded by 6,430
    CAD. Either the ceiling in the operating profile is out of date or spend
    has been running above it for some time. This needs the owner.
results_vs_target: >-
  Reported cost per lead 25.05 CAD against an 85.00 CAD target. Corrected for
  duplicate counting, about 50.10 CAD. Still inside target either way.
lag_caveat: >-
  The last 3 days of this week are inside the conversion lag window. This
  week's results will improve.
measurement_health: >-
  Unchanged and still broken. The duplicate Google conversion action and the
  Meta deduplication gap are both open with Developer since 2026-08-27.
delivery_and_policy: >-
  All campaigns serving. No policy findings detected this week.
creative_trend: >-
  Prospecting click-through rate flat at 1.1%. No fatigue signal.
audience_trend: >-
  Retargeting frequency 6.4, up from 6.2. Saturation continues. The reduced
  budget recommendation from 2026-08-27 has not been applied.
open_experiments:
  - exp-2026-09-lp-price: designed, not yet configured, awaiting owner approval
open_handoffs:
  - ho-2026-08-27-dev-01: 1 day old, deadline 2026-09-03, blocks all bidding work
what_changed:
  - Retargeting frequency continued to climb.
  - Nothing else moved materially.
needs_a_decision:
  - >-
    The 6,000 CAD monthly ceiling is being exceeded by more than it allows.
    Either raise it or reduce spend, but it should not stay wrong.
  - >-
    The landing-page price experiment is designed and waiting on approval. It
    takes 8 weeks, so every week of delay is a week later.
can_wait:
  - >-
    The retargeting budget reduction. It is costing a small amount and the
    Developer tracking fix should land first anyway.
next_review: '2026-09-03'
```

**One line for the owner:** quiet week, but your monthly spend ceiling says
6,000 and you have spent 12,430. That number needs to be right or it is not a
ceiling.
