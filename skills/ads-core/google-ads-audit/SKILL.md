---
name: google-ads-audit
description: Use to run the versioned Google Ads check registry against an allowlisted customer id - conversion goals, wasted search terms, negatives, match types, Quality Score components, account and ad-group structure, network and location settings, schedules, devices, pacing, bid strategy learning state, asset coverage, Performance Max structure, change history, policy status, and attribution lag - returning evidence-backed findings with business effect and owner.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [google-ads, audit, search, quality-score, wasted-spend, pmax]
    related_skills: [google-ads, ads-source-snapshot, google-search-and-keyword-strategy, pmax-and-google-automation-review, cross-platform-ads-audit, conversion-tracking-and-attribution]
---

# Google Ads audit

A structured pass over a Google Ads account that produces findings, not
impressions of findings.

Every check returns a status, the evidence behind it, the business effect,
the confidence, who owns the fix, and whether approval is needed. Checks come
from `references/audit-check-registry.yaml`, which is versioned, so the audit
can grow without this file claiming a permanent number of checks.

## When to use

- The owner asks what is wrong with their Google account.
- Before building a media plan for an account with history.
- Spend rose, results did not, and the cause is unknown.
- Quarterly or on the owner's review cadence.
- After inheriting an account from an agency or a previous operator.

## When not to use

- For Meta. Use `meta-ads-audit`.
- For a synthesis across both platforms. Use `cross-platform-ads-audit`.
- For a single narrow question — "are my negatives right?" goes to
  `google-search-and-keyword-strategy`.
- When tracking is known to be broken. Fix the measurement first, or every
  performance finding rests on numbers that are wrong.

## Inputs

Required:

- A verified Google account reference.
- A snapshot, or authorization to take one.
- The date range and the reason for it.

Optional:

- Owner economics: target CPA, ROAS, margin. Findings are sharper with them
  and generic without them.
- Known context: a recent restructure, a seasonal period, a paused promotion.

## Source handling

Every finding cites the snapshot it came from. Structural facts come from
resource reads; performance facts come from reporting queries with a stated
attribution setting and window.

The change history proves what was changed and when. It does not prove why,
and it does not prove the change caused what followed.

Google's recommendations page is an input to assess, never a checklist to
apply. A recommendation to add negatives, adopt broad match, or raise a
budget is evaluated against the actual search terms, the actual conversion
data, and the owner's economics.

## Steps

1. Load the check registry and record its version.
2. Take or cite a snapshot covering the required fields.
3. Run the conversion and measurement checks first. If conversion tracking
   is unreliable, mark every performance check's confidence down and say why.
4. Run structure, targeting, and settings checks.
5. Run the search-term and keyword waste checks against real terms, not
   against a recommendation list.
6. Run bid strategy and pacing checks, reading learning state and conversion
   volume before judging a strategy.
7. Run asset, ad coverage, and landing-page relevance checks.
8. Run Performance Max checks through `pmax-and-google-automation-review`.
9. Read change history and policy status separately.
10. Score each finding by estimated business effect, effort, risk, and
    confidence. Sort by effect.
11. Assign an owner to every finding: ads, developer, marketing, executive.

## Check coverage

Conversion tracking and goal configuration; primary versus secondary
conversion actions; conversion values and currencies; duplicate or missing
tracking; wasted spend from irrelevant search terms; negative-keyword
opportunities; match types; low-volume and low-quality keywords; Quality
Score components; campaign and ad-group structure; search network and partner
settings; location targeting and location options; ad scheduling; device
performance; budget pacing; bid strategy and learning state; search ad
coverage; asset coverage and status; landing-page relevance; Performance Max
structure; asset groups and signals; brand exclusions; URL expansion; search
themes; placement and content exclusions; change history; policy status;
account access and settings; attribution and conversion lag.

## Output contract

```yaml
status: complete | partial | blocked
platform: google_ads
account_reference: Unavailable
snapshot_ids: []
registry_version: Unavailable
checks_run: 0
checks_unavailable: 0
findings:
  - check_id: Unavailable
    registry_version: Unavailable
    platform: google_ads
    status: pass | warning | fail | unavailable | not_applicable
    severity: low | medium | high | critical
    evidence: Unavailable
    source: Unavailable
    business_effect: Unavailable
    confidence: low | medium | high
    recommended_action: Unavailable
    action_owner: ads | developer | marketing | executive | sales | support
    estimated_effort: Unavailable
    approval_required: true | false
    policy_reference: Unavailable
    checked_at: Unavailable
    expires_at: Unavailable
measurement_confidence: Unavailable
estimated_recoverable_spend: Unavailable
data_coverage: Unavailable
residual_risks: []
```

## Permission boundaries

Permission level: **2 — local plans and previews**, reading at level 1.

The audit changes nothing. It does not apply a recommendation, add a
negative, pause a keyword, or adjust a budget. Findings that would require a
change produce a recommendation and, if the owner asks, a change set built by
`ads-change-set-builder`.

## Privacy and policy

Search terms are user queries and can contain personal information. Quote a
term only when the term itself is the evidence, never attach a full export to
a report or task card, and never place one in memory.

Policy status is read and reported. A campaign with no policy findings is a
campaign with no *detected* policy findings; the audit never states that a
campaign is compliant.

## Failure behaviour

- Conversion tracking broken or absent: complete the audit, but every
  performance finding is `confidence: low` and the report leads with the
  measurement problem. Recommending bid changes on untrustworthy conversion
  data is how money gets lost.
- Snapshot truncated: findings drawn from it are marked partial and no
  count-based claim is made.
- Fields inaccessible due to role: those checks return `unavailable`, never
  `pass`. An unreadable setting is not a correct setting.
- Fewer than 30 conversions in the window: say so, and refuse to draw a
  bidding conclusion from it.
- Account recently restructured: report findings, but flag that historical
  comparisons cross a structural break.

## Completion criteria

A prioritised, evidence-backed finding list where each item names the money at
stake, who fixes it, and what would have to be true for the fix to be safe.

## Example

```yaml
status: complete
platform: google_ads
account_reference: google:acct-primary
snapshot_ids: [snap-2026-08-27-google-search-terms-01, snap-2026-08-27-google-structure-01]
registry_version: '1.0.0'
checks_run: 29
checks_unavailable: 2
findings:
  - check_id: GA-CONV-004
    registry_version: '1.0.0'
    platform: google_ads
    status: fail
    severity: critical
    evidence: >-
      Two conversion actions both named "Lead" are set to Primary and both fire
      on /thank-you. 412 conversions reported in 30 days against 207 form
      submissions recorded in the CRM for the same window.
    source: snap-2026-08-27-google-structure-01
    business_effect: >-
      Reported CPA is roughly half the real one. Smart Bidding is optimising
      toward a doubled signal, so bids are set as though each lead costs 41 CAD
      when the true figure is near 82.
    confidence: high
    recommended_action: >-
      Developer removes the duplicate tag. Ads then re-baselines targets after
      14 days of clean data. Do not adjust bids before the fix.
    action_owner: developer
    estimated_effort: under an hour
    approval_required: false
    policy_reference: Unavailable
    checked_at: '2026-08-27T14:15:00Z'
    expires_at: '2026-09-26T14:15:00Z'
  - check_id: GA-WASTE-001
    registry_version: '1.0.0'
    platform: google_ads
    status: fail
    severity: high
    evidence: >-
      41 search terms with 3 or more clicks and zero conversions consumed
      1,183.44 CAD in 30 days. 22 of them contain "free", "diy", or "salary".
    source: snap-2026-08-27-google-search-terms-01
    business_effect: >-
      Roughly 1,180 CAD of 30-day spend, about 19% of the account, on queries
      that do not describe a buyer.
    confidence: medium
    recommended_action: >-
      Add "free", "diy", "salary" as phrase-match negatives at campaign level.
      Review the remaining 19 individually; several are ambiguous.
    action_owner: ads
    estimated_effort: about an hour
    approval_required: true
    policy_reference: Unavailable
    checked_at: '2026-08-27T14:15:00Z'
    expires_at: '2026-09-26T14:15:00Z'
measurement_confidence: >-
  Low until GA-CONV-004 is fixed. Every cost-per-conversion figure in this
  audit is approximately double-counted.
estimated_recoverable_spend: >-
  About 1,180 CAD per month from the search-term waste, stated with medium
  confidence because 19 of the 41 terms need human judgement.
data_coverage: >-
  Search terms truncated at 5000 rows ordered by cost. Two campaigns' bidding
  strategy fields were unreadable at the connected user's access level.
residual_risks:
  - >-
    The negative keywords proposed would also block "free estimate", which is
    a buying query in this market. Phrase match on "free" alone is too broad;
    the change set narrows it.
```

**Lead line for the owner:** fix the duplicate conversion tag before touching
anything else. Every performance number in this account is currently telling
you leads cost half what they actually cost, and the bidding is acting on it.
