---
name: conversion-tracking-and-attribution
description: Use to audit whether the numbers can be trusted - event definitions and taxonomy, primary versus observational events, client and server sources, deduplication identifiers, values and currencies, consent requirements, Google tags and conversion actions, Meta Pixel and Conversions API, attribution settings and windows, offline outcomes, and CRM and revenue reconciliation - and to write the repair brief for the Developer profile.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [tracking, attribution, deduplication, consent, capi, conversion-actions, reconciliation]
    related_skills: [google-ads-audit, meta-ads-audit, landing-page-message-match, performance-diagnostics, cross-team-ads-handoffs, paid-media-reporting]
---

# Conversion tracking and attribution

The first question in any paid account is whether the numbers are real. This
skill answers it.

Every other analysis in this profile is downstream of this one. When
measurement is broken, optimisation makes things worse faster.

## When to use

- Before trusting any performance figure in a new account.
- Reported results and business results disagree.
- After a site change, tag change, consent change, or platform migration.
- Setting up measurement for a new campaign.
- An audit flagged a measurement concern.

## When not to use

- To implement or change tracking. Developer owns tags, Pixel, Conversions
  API, server code, consent signals, and deployment.
- To send events. This profile sends none.
- For a page-specific check. Use `landing-page-message-match`.

## Inputs

Required:

- The conversion actions and events configured on each platform.
- The business definition of each: what it means commercially.
- Platform-reported conversion counts for a window.

Optional:

- CRM counts for the same window, when the owner names an authoritative
  system.
- Revenue from the payment or accounting system.
- Consent platform configuration.
- Tag or dataset diagnostics, where accessible.

## Source handling

The evidence hierarchy is strict and is stated in every finding:

- Website and server diagnostics prove an event was **emitted**.
- Platform diagnostics prove an event was **accepted**.
- Acceptance proves nothing about matching, deduplication, attribution,
  reporting, CRM progression, or revenue.
- The CRM proves lead and opportunity stages only when the owner has named it
  authoritative.
- The payment or accounting system proves collected revenue.

A count that disagrees with the CRM is not automatically wrong, and neither is
the CRM. The gap is the finding.

## Steps

1. Build the event inventory: every conversion action and event, per
   platform.
2. For each, record the business definition, trigger, value source, currency
   source, client source, server source, and deduplication identifier.
3. Identify which are primary and which should be observational only.
4. Check for duplicates: two actions on the same trigger, browser and server
   without a shared identifier, a tag left behind after a migration.
5. Check values and currencies against the account currency.
6. Check consent requirements and what happens when consent is declined.
7. Read attribution settings and windows on each platform, and record that
   they differ.
8. Compare platform counts to CRM counts for the same window, in the same
   timezone.
9. Compare CRM outcomes to collected revenue.
10. Quantify the gap and state the most likely explanations in order.
11. Write the repair brief for Developer, specific enough to act on.

## Output contract

```yaml
status: complete | partial | blocked
window: Unavailable
timezone: Unavailable
event_inventory:
  - event_name: Unavailable
    business_definition: Unavailable
    platform_mapping: Unavailable
    primary_or_observational: primary | observational
    trigger: Unavailable
    value_source: Unavailable
    currency_source: Unavailable
    client_source: Unavailable
    server_source: Unavailable
    deduplication_identifier: Unavailable
    consent_requirements: Unavailable
    data_fields: []
    retention_rule: Unavailable
    test_evidence: Unavailable
    crm_reconciliation: Unavailable
    revenue_reconciliation: Unavailable
    owner: Unavailable
    status: Unavailable
duplicate_findings: []
attribution_settings: {}
windows_comparable: true | false
platform_reported: {}
crm_reported: Unavailable
collected_revenue: Unavailable
reconciliation_gap: Unavailable
likely_explanations: []
measurement_confidence: low | medium | high
developer_repair_brief: Unavailable
approval_required: false
```

## Permission boundaries

Permission level: **2 — local plans and previews**.

This skill audits and writes a brief. It never edits a tag, sends an event,
creates a conversion action, changes an attribution setting, uploads offline
conversions, or touches a customer list.

Changing a primary conversion action, a bidding goal, an attribution setting,
an offline-conversion flow, or an audience upload each require exact approval
and are applied by a human.

## Privacy and policy

- Never recommend server-side tracking as a way around consent, browser
  controls, platform rules, or privacy law. Server-side tracking is a
  reliability measure and is documented as one.
- Hashing personal data does not make it anonymous. Any finding that treats a
  hashed identifier as anonymous is wrong and is corrected.
- Raw identifiers never enter model context, memory, a report, a task card, a
  fixture, or a repository file.
- Consent is a requirement, not a variable to optimise. Declined consent
  producing under-reporting is expected and correct.
- New Customer Match, offline click conversions, and enhanced conversions for
  leads must use the current Google Data Manager route where official
  documentation requires it. This profile builds none of them, and never on a
  deprecated method.

## Failure behaviour

- No CRM or revenue source named: report platform figures only, and state
  plainly that they cannot be validated against anything.
- Duplicate events found: `measurement_confidence: low`, and that becomes the
  leading finding of any report drawing on this data.
- Consent configuration unreadable: report as unknown, never as compliant.
- Attribution windows differ across platforms: state it, and refuse any
  summed conversion figure.
- Gap between platform and CRM but no single explanation: list the candidates
  ranked, and name the test that would separate them.
- Owner asks to bypass consent: decline plainly, once, and continue with the
  rest of the work.

## Completion criteria

A statement of whether the numbers can be trusted, quantified where possible,
with a repair brief the Developer profile can act on without a follow-up.

## Example

```yaml
status: complete
window: '2026-07-28 to 2026-08-26'
timezone: America/Toronto
duplicate_findings:
  - >-
    Google: two conversion actions named "Lead", both Primary, both firing on
    /thank-you. One was created 2026-07-14, the day of the site migration; the
    original was never removed.
  - >-
    Meta: Purchase arrives from browser and server. 8% of server events carry
    an event_id matching a browser event. The remaining 92% are counted twice.
attribution_settings:
  google_ads: data-driven, 30-day click
  meta_ads: 7-day click, 1-day view
windows_comparable: false
platform_reported:
  google_ads: 412 leads
  meta_ads: 168 purchases
crm_reported: 207 form submissions, owner-supplied export dated 2026-08-27
collected_revenue: >-
  Unavailable. The owner has not named an authoritative payment system, so no
  collected-revenue figure can be stated.
reconciliation_gap: >-
  Google reports 412 leads against 207 CRM submissions, a factor of about 1.99.
  That is consistent with exact duplicate firing rather than a matching or
  attribution difference.
likely_explanations:
  - >-
    Duplicate conversion action on Google, created during the July migration.
    Fits the near-exact 2x ratio.
  - >-
    Missing deduplication key on Meta server events. Separate cause, same
    direction, on a different platform.
  - >-
    Less likely: cross-platform overlap inflating the combined view. This does
    not explain the Google-to-CRM ratio on its own.
measurement_confidence: low
developer_repair_brief: >-
  1. Remove the duplicate Google conversion action created 2026-07-14, keeping
  the original. Confirm one fire per submission with the tag assistant on the
  live thank-you page.
  2. Add a shared event_id to every Meta server-side Purchase event, matching
  the browser event's id, so deduplication can work.
  3. Confirm whether the consent banner deployed on 2026-07-14 blocks either
  tag when consent is declined. Report expected under-reporting; do not change
  consent behaviour.
  4. After deployment, allow 14 days of clean data before any bidding target
  is re-baselined.
approval_required: false
```

**Lead line for the owner:** Google says 412 leads, Meta says 168 purchases,
your CRM says 207 submissions. Do not add those platform numbers together, and
do not act on either until the duplicate tags are removed. Right now your
reported cost per lead is roughly half the real one.
