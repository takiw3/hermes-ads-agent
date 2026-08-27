---
name: cross-platform-ads-audit
description: Use to combine completed Google and Meta audits into one synthesis for the business owner - separate per-platform reports plus a joint view that keeps performance risk apart from policy risk, tracking confidence apart from platform results, warns about overlapping conversion counts, and ranks actions by estimated business effect across both platforms.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [synthesis, cross-platform, prioritisation, overlap, executive-view]
    related_skills: [google-ads-audit, meta-ads-audit, conversion-tracking-and-attribution, paid-media-reporting, cross-team-ads-handoffs]
---

# Cross-platform ads audit

Two platform audits produce two lists. A business owner has one budget, one
sales pipeline, and one Monday morning. This skill turns the lists into a
decision.

It never merges the numbers. It merges the priorities.

## When to use

- Both platform audits are complete and the owner needs one answer.
- Budget is being reallocated between platforms.
- An executive report is due.
- The same symptom appears on both platforms and the cause may be shared —
  a broken tag, a changed landing page, a consent banner.

## When not to use

- Only one platform is connected. Deliver that audit on its own.
- One audit is stale. Refresh it; comparing a fresh account to a month-old
  one produces a fake conclusion.
- The question is platform-specific. Do not build a synthesis to answer
  "should I use broad match".

## Inputs

Required:

- A completed `google-ads-audit`, a completed `meta-ads-audit`, or both, with
  their snapshot ids and dates.
- The owner's economics and total media ceiling.

Optional:

- CRM or revenue data, when the owner has named an authoritative system.
- Prior period audits, for trend.

## Source handling

Each platform's findings keep their own source, account, window, timezone,
currency, and attribution setting. The synthesis carries them forward; it
does not flatten them.

Where both audits were taken on different dates, say so and treat the older
one as the weaker evidence.

## Steps

1. Confirm both audits used comparable date ranges. If not, state the gap.
2. Reproduce the per-platform findings unchanged. The synthesis adds a layer;
   it does not rewrite the layer beneath it.
3. Separate the finding types: performance risk, policy risk, measurement
   trust, structural risk.
4. Identify shared causes appearing on both platforms.
5. State total media cost from platform reporting, and state plainly that
   conversion counts are not additive.
6. Estimate business effect for each action in one currency, naming the
   conversion source and timestamp if a currency conversion was needed.
7. Rank by effect, then effort, then risk, then confidence.
8. Assign each action to Executive, Marketing, Sales, Support, Developer, or
   Ads.
9. Produce the shortest list that would change the owner's month.

## Output contract

```yaml
status: complete | partial | blocked
platforms: []
account_references: []
snapshot_ids: []
audit_dates: {}
comparable_windows: true | false
per_platform_summaries: {}
shared_causes: []
measurement_confidence: {}
total_media_cost: Unavailable
conversion_overlap_warning: Unavailable
prioritised_actions:
  - action: Unavailable
    platform: Unavailable
    estimated_business_effect: Unavailable
    effort: Unavailable
    risk: Unavailable
    confidence: low | medium | high
    action_owner: Unavailable
    approval_required: true | false
policy_risks: []
data_coverage: Unavailable
residual_risks: []
```

## Permission boundaries

Permission level: **2 — local plans and previews**.

This skill applies nothing. Nothing in it is a scheduled action. Every
recommendation that would touch a platform is marked
`approval_required: true` and routed to `ads-change-set-builder` only if the
owner asks.

## Privacy and policy

Policy risk is reported separately from performance risk and never diluted by
being averaged into a score. A campaign with a policy problem and good
performance is still a campaign with a policy problem.

No customer data, audience membership, raw search-term export, or identifier
crosses into this synthesis or into any team handoff derived from it.

## Failure behaviour

- Only one audit available: produce it alone, say the synthesis is
  unavailable, and do not extrapolate the missing platform.
- Different currencies: never compare without stating the conversion source
  and timestamp. If no rate source is authorised, report both in their own
  currency and refuse the single total.
- Different attribution windows: report separately and refuse a combined
  conversion figure.
- Measurement broken on either platform: the top-ranked action is fixing it,
  regardless of how large other findings look.
- Audits taken more than 14 days apart: `partial`, and say which conclusions
  the gap undermines.

## Completion criteria

An owner can read it once and know what is true, what it costs, what to do
first, and who does it.

## Example

```yaml
status: complete
platforms: [google_ads, meta_ads]
account_references: [google:acct-primary, meta:acct-primary]
snapshot_ids: [snap-2026-08-27-google-structure-01, snap-2026-08-27-meta-structure-01]
audit_dates: {google_ads: '2026-08-27', meta_ads: '2026-08-27'}
comparable_windows: true
per_platform_summaries:
  google_ads: >-
    Duplicate primary conversion action inflating leads. 1,180 CAD monthly
    search-term waste.
  meta_ads: >-
    8% deduplication coverage inflating purchases. 11 ad sets fragmenting a
    210 CAD daily budget.
shared_causes:
  - >-
    Both platforms show conversion inflation from duplicate event firing. The
    site was migrated on 2026-07-14 and both tags were likely left in place
    alongside their replacements. One Developer fix probably addresses both.
measurement_confidence:
  google_ads: low
  meta_ads: low
total_media_cost: >-
  12,430.18 CAD across both platforms for 2026-07-28 to 2026-08-26, from
  platform reporting in each account's own currency, both CAD, no conversion
  applied.
conversion_overlap_warning: >-
  Google reports 412 conversions and Meta reports 168. These must not be added.
  They use different attribution windows, both are inflated by duplicate
  firing, and a single customer who saw both platforms appears in both counts.
  The CRM recorded 207 form submissions in the same window and is the closer
  figure.
prioritised_actions:
  - action: >-
      Developer removes duplicate conversion tags on both platforms, most
      likely one root cause from the July site migration.
    platform: both
    estimated_business_effect: >-
      Restores trust in every performance number. Until it is done, no bidding
      or budget decision on either platform is defensible.
    effort: half a day
    risk: low
    confidence: high
    action_owner: developer
    approval_required: false
  - action: Add three phrase-match negatives to the Google search campaigns.
    platform: google_ads
    estimated_business_effect: About 1,180 CAD per month of recovered spend.
    effort: about an hour
    risk: >-
      "free" as a phrase negative would also block "free estimate", a buying
      query here. The change set narrows the term.
    confidence: medium
    action_owner: ads
    approval_required: true
policy_risks: []
data_coverage: >-
  Google search terms truncated at 5000 rows. Meta Dataset Quality was not
  accessible, so Event Match Quality is unknown rather than acceptable.
residual_risks:
  - >-
    Both fixes assume the July migration is the shared cause. That is an
    inference from timing, not a verified fact. The Developer handoff asks for
    confirmation before wider changes.
```

**Lead line for the owner:** you are being told you got 580 conversions last
month. Your CRM recorded 207. Fix the tags first; everything else on this list
can wait a week without costing you anything, and acting on the current
numbers could cost you a lot.
