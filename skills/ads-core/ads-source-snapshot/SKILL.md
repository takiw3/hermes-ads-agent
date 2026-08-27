---
name: ads-source-snapshot
description: Use to capture a dated, bounded, reproducible extract of platform data before any analysis, recording the query, fields, date range, timezone, currency, attribution setting, pagination coverage, and everything that was inaccessible - so a later finding can be traced back to exactly what was read.
version: 1.1.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [snapshot, provenance, evidence, extract, reproducibility]
    related_skills: [google-ads, meta-ads, ads-account-registry, paid-media-reporting, mutation-reconciliation]
---

# Ads source snapshot

Analysis without a snapshot is opinion with numbers attached.

This skill takes the extract, stamps it with everything needed to reproduce
it, and records what could not be read. Every audit, diagnosis, and report in
this profile cites a snapshot id.

## When to use

- Before any audit, diagnosis, budget analysis, or report.
- Before building a change set, so the change has a known starting state.
- After the owner applies a change by hand, to establish the new state.
- When two analyses disagree and the question is whether the data moved.

## When not to use

- When a fresh snapshot exists for the same account, query, and window, and
  nothing suggests the data moved. Cite the existing one.
- For a purely local task — writing copy from an approved brief needs no
  platform read.
- To collect everything "in case it is useful". Snapshots are bounded on
  purpose; an unbounded extract is a data-retention problem.

## Inputs

Required:

- Platform and an allowlisted account reference.
- The question the snapshot is meant to answer. This determines the fields,
  and an extract without a question tends to grab everything.
- Date range and the timezone it is expressed in.

Optional:

- Attribution setting, when the query touches conversions.
- Breakdowns, segments, and filters.
- Row bounds.

## Source handling

Reads go through `google-ads` or `meta-ads`. Nothing else.

Both integrations return `truncated` and `pagination_complete`. A snapshot
that hit its bound is recorded as truncated, and every finding drawn from it
inherits that caveat.

Data that could not be read — a field the role cannot see, a resource the
token cannot reach, a report that timed out — is recorded in
`inaccessible_data`. It is never treated as absent-therefore-zero.

## Steps

1. State the question the snapshot answers.
2. Resolve the account through `ads-account-registry`; refuse if unverified.
3. Read the account's currency and timezone. Express the date range in the
   account timezone and say so.
4. Choose the minimum field set that answers the question.
5. Set explicit row and page bounds.
6. Execute the read through the integration skill.
7. Record pagination coverage and truncation.
8. Record every field or resource that returned an error or empty due to
   permission.
9. Write the snapshot record with a stable `snapshot_id`.
10. Never store audience members, customer-list contents, raw click
    identifiers, or personal data in a snapshot.

## Output contract

```yaml
status: complete | partial | blocked
snapshot_id: Unavailable
question: Unavailable
platform: Unavailable
business_tenant: Unavailable
account_reference: Unavailable
account_id: Unavailable
api_version: Unavailable
retrieved_at: Unavailable
date_range: Unavailable
timezone: Unavailable
currency: Unavailable
attribution_setting: Unavailable
reporting_lag_note: Unavailable
requested_fields: []
row_count: 0
pagination_complete: true | false
truncated: true | false
inaccessible_data: []
data_coverage: Unavailable
freshness_caveat: Unavailable
storage_path: Unavailable
```

## Permission boundaries

Permission level: **1 — bounded reads**.

A snapshot is a read. It changes nothing. It is also the only artifact in
this profile that may be cited as evidence of platform state, and it expires:
a snapshot older than the reporting lag is stale for conversion questions
even if it is fine for structural ones.

## Privacy and policy

- No audience members. No customer-list contents. No raw identifiers.
- Search-term data stays local. Findings quote individual terms as evidence;
  the full export is not attached to a report or a task card.
- Snapshots live under `local/` and are owner-controlled. They survive
  updates and are never pushed anywhere.
- Data minimisation is the rule: if a field does not serve the stated
  question, do not request it.

## Failure behaviour

- Account unverified: `blocked`. Registry first.
- Read truncated: `partial`, `truncated: true`, and the caveat propagates to
  every downstream finding.
- Report timed out or an async report expired: `partial`, and record what was
  and was not retrieved. Do not silently retry into a different window.
- Some fields inaccessible due to role: complete the snapshot, list the
  fields in `inaccessible_data`, and mark affected findings as unprovable
  rather than negative.
- Currency or timezone unavailable: `blocked` for any monetary or daily
  figure. Those two facts are what make the numbers mean anything.

## Completion criteria

A snapshot another skill can analyse without re-reading the platform, and a
provenance block complete enough that someone could reproduce the same
extract in six months and explain any difference.

## Example

```yaml
status: partial
snapshot_id: snap-2026-08-27-google-search-terms-01
question: >-
  Which search terms consumed spend without producing a conversion in the
  last 30 days?
platform: google_ads
business_tenant: tenant-a
account_reference: google:acct-primary
account_id: '1234567890'
api_version: v25
retrieved_at: '2026-08-27T14:12:44Z'
date_range: '2026-07-28 to 2026-08-26'
timezone: America/Toronto
currency: CAD
attribution_setting: data-driven, 30-day click window
reporting_lag_note: >-
  Conversions from the last 7 days are incomplete. Terms in that window may
  show cost without conversions that will still arrive.
requested_fields:
  - search_term_view.search_term
  - segments.keyword.info.match_type
  - metrics.cost_micros
  - metrics.conversions
  - metrics.clicks
row_count: 5000
pagination_complete: false
truncated: true
inaccessible_data:
  - >-
    campaign.bidding_strategy returned a permission error for two campaigns;
    the connected user is Read-only at the account level but those campaigns
    sit under a manager subtree the user cannot see.
data_coverage: >-
  5000 of an unknown larger number of search terms, ordered by cost
  descending. Sufficient for waste analysis, insufficient for a claim about
  total term count.
freshness_caveat: >-
  Recent conversions are still landing. Do not conclude a term is wasteful on
  the last 7 days alone.
storage_path: local/snapshots/snap-2026-08-27-google-search-terms-01.yaml
```

**Note attached:** this snapshot hit its row bound. Any finding of the form
"there are N wasteful terms" is unsupportable from it. Findings of the form
"these specific terms consumed X with zero conversions" are supportable,
because those rows were read.
