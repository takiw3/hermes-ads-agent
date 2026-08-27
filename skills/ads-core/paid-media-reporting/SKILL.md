---
name: paid-media-reporting
description: Use to produce daily, weekly, monthly, campaign, and executive reports where every measure carries its definition, source, account, window, timezone, currency, attribution setting, reporting lag, numerator and denominator, and confidence - and where platform conversions, analytics conversions, qualified leads, opportunities, closed revenue, and collected payments are kept as six separate things.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [reporting, measures, definitions, executive-summary, cost-separation, confidence]
    related_skills: [ads-source-snapshot, conversion-tracking-and-attribution, cross-platform-ads-audit, budget-and-bidding-analysis, weekly-ads-review]
---

# Paid media reporting

A report whose numbers cannot be traced is a newsletter.

Every measure here states what it counts, where it came from, and how much to
trust it. Nothing is rounded into a story.

## When to use

- The owner's reporting cadence comes due.
- An executive summary is needed.
- Reporting on a specific campaign, experiment, or period.
- Someone needs to compare two periods.

## When not to use

- To diagnose a problem. Reporting shows what happened; diagnostics explain
  it.
- To forecast. Use `spend-scenario-modeling`, clearly labelled as scenarios.
- When measurement is known broken, unless the report leads with that.

## Inputs

Required:

- Snapshots covering the reporting window.
- The owner's targets, for context.
- The reporting cadence and audience.

Optional:

- CRM and revenue figures, where the owner named authoritative systems.
- Production, agency, and software costs, for a true total cost picture.
- The prior period, for comparison.

## Source handling

Every measure carries its full definition block. A measure without a
denominator is not a rate, and a rate on a small denominator is reported with
the denominator visible.

Six things stay separate and are never summed or substituted for one another:

1. Platform-attributed conversions.
2. Analytics conversions.
3. CRM-qualified leads.
4. Sales opportunities.
5. Closed revenue.
6. Collected payments.

Costs are also separated: media cost, production cost, agency cost, software
cost. A cost per acquisition that includes only media is labelled as such.

Benchmarks, if used at all, come from `references/benchmark-registry.yaml`
with publication and expiration dates, and are never presented as a target.

## Steps

1. Confirm the window, timezone, and currency for every account.
2. Confirm measurement confidence before reporting any performance figure.
3. Build each measure with its full definition block.
4. Keep platform figures per platform. Never sum conversions across
   platforms.
5. Report costs by type.
6. Compare to the prior period only where the windows are comparable.
7. Mark modeled figures as modeled, and observed as observed.
8. Report data coverage and anything unavailable.
9. Write the summary last, from the measures, not the other way round.
10. State the decision each measure supports.

## Output contract

```yaml
status: complete | partial | blocked
report_type: daily | weekly | monthly | campaign | executive
window: Unavailable
timezone: Unavailable
measurement_confidence: low | medium | high
measurement_caveat: Unavailable
measures:
  - definition: Unavailable
    source: Unavailable
    account: Unavailable
    date_range: Unavailable
    timezone: Unavailable
    currency: Unavailable
    attribution_setting: Unavailable
    reporting_lag: Unavailable
    numerator: Unavailable
    denominator: Unavailable
    filters: []
    observed_or_modeled: observed | modeled
    data_coverage: Unavailable
    current_value: Unavailable
    prior_value: Unavailable
    change: Unavailable
    confidence: low | medium | high
    decision: Unavailable
cost_breakdown:
  media_cost: Unavailable
  production_cost: Unavailable
  agency_cost: Unavailable
  software_cost: Unavailable
outcome_layers:
  platform_attributed_conversions: Unavailable
  analytics_conversions: Unavailable
  crm_qualified_leads: Unavailable
  sales_opportunities: Unavailable
  closed_revenue: Unavailable
  collected_payments: Unavailable
cross_platform_sum_refused: true
summary: Unavailable
unavailable_data: []
```

## Permission boundaries

Permission level: **1 — bounded reads** for the data, **2** for the artifact.

Reporting changes nothing and recommends nothing on its own. Where a measure
implies an action, it names the skill that would produce it.

## Privacy and policy

Reports contain spend and performance figures and go to the owner and
Executive profile. They never contain customer records, audience membership,
identifiers, or a full search-term export.

A report sent outside the business would be an external action and is not
something this version performs.

## Failure behaviour

- Measurement unreliable: the report leads with it and every performance
  measure is `confidence: low`. Do not bury it in a footnote.
- Missing data: `Unavailable`, never zero. A zero is a measurement; an absence
  is not.
- Small denominator: report the denominator alongside the rate. A 100%
  conversion rate on two clicks is not a finding.
- Windows not comparable: refuse the comparison and say why.
- Currencies differ: report separately, or convert with a named source and
  timestamp.
- Attribution settings differ: never sum. State both.
- A screenshot or export offered as current truth: treat it as a dated
  snapshot with its date, not as live state.

## Completion criteria

An owner can act on it, an accountant could trace every figure, and nothing
in it implies a certainty the data does not support.

## Example

```yaml
status: complete
report_type: monthly
window: '2026-07-28 to 2026-08-26'
timezone: America/Toronto
measurement_confidence: low
measurement_caveat: >-
  Both platforms are currently double-counting conversions. Google has a
  duplicate primary conversion action; Meta has 8% deduplication coverage.
  Every conversion and cost-per-conversion figure below is inflated and
  deflated respectively. The figures are reported as the platforms state them,
  with the corrected estimate alongside where one can be made.
measures:
  - definition: Media cost charged by Google Ads
    source: google_ads_api searchStream
    account: google:acct-primary
    date_range: '2026-07-28 to 2026-08-26'
    timezone: America/Toronto
    currency: CAD
    attribution_setting: not applicable to cost
    reporting_lag: none material for cost
    numerator: 2480.11
    denominator: not applicable
    filters: [all campaigns]
    observed_or_modeled: observed
    data_coverage: complete
    current_value: 2,480.11 CAD
    prior_value: 2,401.88 CAD
    change: up 3.3%
    confidence: high
    decision: Spend is stable and within the daily budget. No action.
  - definition: >-
      Conversions as reported by Google Ads for the primary conversion actions
    source: google_ads_api searchStream
    account: google:acct-primary
    date_range: '2026-07-28 to 2026-08-26'
    timezone: America/Toronto
    currency: CAD
    attribution_setting: data-driven, 30-day click
    reporting_lag: about 18% arrive after click day; final 7 days incomplete
    numerator: 412
    denominator: 6,102 clicks
    filters: [all campaigns]
    observed_or_modeled: observed, but inflated by a duplicate action
    data_coverage: complete for the query
    current_value: 412 reported, estimated 207 real
    prior_value: 388 reported
    change: up 6.2% as reported; the real change is unknown because the duplicate began mid-July
    confidence: low
    decision: >-
      Do not act on this number. Fix the duplicate action, then re-baseline.
cost_breakdown:
  media_cost: 12,430.18 CAD across both platforms
  production_cost: Unavailable, not tracked by the owner
  agency_cost: 0
  software_cost: Unavailable, not tracked by the owner
outcome_layers:
  platform_attributed_conversions: >-
    Google 412, Meta 168. Reported separately and deliberately not summed.
  analytics_conversions: Unavailable, no analytics source connected
  crm_qualified_leads: 207 form submissions, owner-supplied export dated 2026-08-27
  sales_opportunities: Unavailable
  closed_revenue: Unavailable
  collected_payments: Unavailable, no payment system named as authoritative
cross_platform_sum_refused: true
summary: >-
  Spend was stable at 12,430 CAD across both platforms. Both platforms are
  currently over-reporting conversions, so the headline performance figures
  are better than reality by roughly a factor of two. The one number that can
  be trusted this month is the CRM's 207 form submissions, which against
  12,430 CAD of media gives about 60 CAD per lead. That is inside the 85 CAD
  target. The business is doing better than the corrected figures suggest and
  worse than the platform figures suggest, and both are worth knowing.
unavailable_data:
  - production, agency, and software costs
  - analytics conversions
  - opportunity, revenue, and payment layers
```

**Note to the owner:** four of the six outcome layers are unavailable because
nothing has been named as the authoritative source for them. Until a payment
system is named, no report from me can tell you what you actually collected —
only what the platforms think they caused.
