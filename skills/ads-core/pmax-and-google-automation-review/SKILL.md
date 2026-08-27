---
name: pmax-and-google-automation-review
description: Use to assess Performance Max and Google's automated features on evidence - asset group structure, audience signals, brand exclusions, URL expansion, search themes, placement and content exclusions, listing groups, and the cannibalisation of existing search campaigns - and to judge whether automation is earning its place in this specific account.
version: 1.1.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [performance-max, automation, asset-groups, signals, cannibalisation, brand-exclusions]
    related_skills: [google-ads-audit, google-search-and-keyword-strategy, campaign-strategy-and-planning, budget-and-bidding-analysis]
---

# Performance Max and Google automation review

Performance Max hides its own reporting, which makes it easy to praise and
easy to blame. This skill assesses it on what can actually be observed.

Automation is neither the answer nor the enemy. The question is whether, in
this account, it is buying incremental customers or repackaging ones that
search would have delivered anyway.

## When to use

- A Performance Max campaign exists and its contribution is unclear.
- Performance Max is being proposed.
- Search performance dropped after a Performance Max launch.
- Brand spend rose without a matching increase in brand demand.
- Automated features — auto-applied recommendations, URL expansion, automated
  assets — need assessing.

## When not to use

- For Meta automation. Use `meta-campaign-and-audience-strategy`.
- For keyword-level work in standard search. Use
  `google-search-and-keyword-strategy`.
- To apply a Google recommendation. Nothing here applies anything.

## Inputs

Required:

- A snapshot covering asset groups, listing groups where applicable, signals,
  exclusions, settings, and campaign-level performance.
- Performance of the account's standard search campaigns over the same
  window, before and after the Performance Max launch if there was one.

Optional:

- Brand versus non-brand split, where it can be established.
- Feed health, for retail accounts.
- The owner's view of what incremental means for their business.

## Source handling

Performance Max reporting is deliberately limited. State that limit rather
than working around it: channel-level detail, search-term visibility, and
placement detail are partial or absent, and conclusions inherit that.

Where the campaign's contribution cannot be separated from search, say it
cannot be separated. Do not construct an incrementality claim the data will
not support.

## Steps

1. Read the asset group structure and how many exist relative to spend.
2. Read audience signals and record what they are built from. Signals are
   hints, not targeting.
3. Check brand exclusions. Their absence is the most common reason a
   Performance Max campaign looks efficient.
4. Check URL expansion and final URL settings.
5. Read search themes and assess them against the standard search account.
6. Check placement and content exclusions.
7. Compare standard search performance before and after launch, on the same
   attribution setting.
8. Assess cannibalisation: did total conversions rise, or did they move?
9. For retail, check feed health and listing group structure.
10. Assess asset coverage and status per asset group.
11. State what is unobservable, and what the owner would need to run to
    settle it.

## Output contract

```yaml
status: complete | partial | needs_input
account_reference: Unavailable
snapshot_ids: []
window: Unavailable
asset_groups: 0
asset_coverage_findings: []
audience_signals: Unavailable
brand_exclusions_present: true | false | Unavailable
url_expansion: Unavailable
search_themes: []
placement_exclusions: Unavailable
standard_search_before_after: Unavailable
cannibalisation_assessment: Unavailable
incrementality_provable: true | false
observability_limits: []
recommendation: Unavailable
approval_required: true
```

## Permission boundaries

Permission level: **2 — local plans and previews**. No setting is changed, no
recommendation applied, no exclusion added.

## Privacy and policy

Audience signals built from customer lists are out of scope: this profile
never uploads or references a customer list, and a signal that depends on one
is reported as owner-managed rather than proposed.

Placement and content exclusions are reviewed for brand-safety risk, and any
finding is reported as risk, never as a compliance verdict.

## Failure behaviour

- Brand exclusions absent: high-severity finding. Report the campaign's
  reported performance as unreliable for incrementality until brand traffic
  is excluded or separately measured.
- Before-and-after windows not comparable: `partial`, and refuse the
  cannibalisation conclusion.
- Channel detail unavailable: state it as an observability limit, never as a
  pass.
- Fewer than 30 conversions in the window: refuse a structural
  recommendation.
- Feed errors on a retail account: report them first; asset and structure
  work on a broken feed is wasted.

## Completion criteria

A clear statement of whether the campaign is provably adding customers, what
cannot be proven with available data, and what experiment would settle it.

## Example

```yaml
status: complete
account_reference: google:acct-primary
snapshot_ids: [snap-2026-08-27-google-pmax-01]
window: '2026-06-01 to 2026-08-26'
asset_groups: 1
asset_coverage_findings:
  - Single asset group covering three distinct services; no service-level control.
  - Video assets absent, so Google generates them automatically from other assets.
audience_signals: One signal built from website visitors. No customer list used.
brand_exclusions_present: false
url_expansion: enabled
search_themes: []
placement_exclusions: none set
standard_search_before_after: >-
  Search conversions fell from 74 to 41 per month after the 2026-06-01 launch.
  Performance Max reported 39 in the same period. Total moved from 74 to 80.
cannibalisation_assessment: >-
  Total conversions rose about 8% while Performance Max reported 39. Most of
  what it reports was already being won by search. Its reported cost per
  conversion of 51 CAD is flattered by brand traffic it is not excluded from.
incrementality_provable: false
observability_limits:
  - Search-term detail is not exposed at asset-group level.
  - Channel split between Search, Display, YouTube and Discover is unavailable.
  - Brand versus non-brand cannot be separated while brand exclusions are off.
recommendation: >-
  Turn on brand exclusions and give it 30 days before judging it. The campaign
  may be fine; right now it is taking credit for brand searches that would
  have converted anyway, and no decision made on the current numbers would be
  sound. Do not increase its budget until brand traffic is excluded.
approval_required: true
```

**Note to the owner:** an 8% lift for the money moved into this campaign is
not obviously good or bad. The honest answer is that you cannot tell yet, and
the fix is one setting away.
