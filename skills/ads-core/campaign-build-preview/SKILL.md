---
name: campaign-build-preview
description: Use to turn an approved plan into the exact platform objects that would be created - campaign, ad group or ad set, targeting, budget, bid, creative and ad payloads with every field resolved to a literal value - so the owner can review precisely what would exist before anyone builds it by hand.
version: 1.1.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [build-preview, payloads, object-graph, launch-checklist, exact-fields]
    related_skills: [campaign-strategy-and-planning, ads-change-set-builder, policy-and-privacy-preflight, ad-copy-drafting]
---

# Campaign build preview

The plan says what to do. This says exactly what would exist.

Every field is resolved to a literal value. Nothing is left as "appropriate
targeting" or "a suitable budget", because those phrases hide the decisions
that matter and the errors that cost money.

## When to use

- A plan is approved and the owner wants to see the concrete objects.
- Before a build, so the review happens on specifics rather than intentions.
- To hand a contractor or the owner a precise build specification.
- To compare a proposed build against what is already in the account.

## When not to use

- Before the plan is settled. Previewing an unsettled plan produces churn.
- To modify existing objects. That is `ads-change-set-builder`.
- To build anything. This version creates no platform object.

## Inputs

Required:

- An approved campaign plan.
- The verified account reference, its currency and timezone.
- Approved copy and creative references.
- The conversion action or optimization event.

Optional:

- Existing account structure, to check for collisions and naming
  consistency.
- Platform minimums for budget and bid.

## Source handling

Field names and value formats come from the pinned API contracts: Google Ads
v25, Meta Marketing API v26.0. Budgets appear in both human-readable currency
and API units, and the API unit is the one that would be sent.

Every object is previewed as paused. A build preview that describes an active
campaign is describing a spend event.

## Steps

1. Confirm the plan is approved and the account verified.
2. Resolve every field to a literal value.
3. Build the object graph in dependency order.
4. State the status of every object explicitly as paused.
5. Convert budgets to API units and show both.
6. Attach the exact copy and creative references with their checksums.
7. Resolve the final URLs including parameters.
8. State the targeting exactly: locations, location options, languages,
   schedules, devices, audiences, exclusions.
9. Run the policy preflight against the resolved payload, not the plan.
10. List launch prerequisites that remain unmet.
11. State plainly that this preview creates nothing.

## Output contract

```yaml
status: complete | needs_input | blocked
plan_reference: Unavailable
platform: Unavailable
api_version: Unavailable
account_reference: Unavailable
account_currency: Unavailable
account_timezone: Unavailable
objects:
  - object_type: Unavailable
    proposed_name: Unavailable
    status: PAUSED
    depends_on: Unavailable
    fields: {}
    fields_api_units: {}
budget_summary: Unavailable
targeting_summary: Unavailable
creative_references: []
copy_references: []
final_urls: []
policy_preflight_result: Unavailable
unmet_prerequisites: []
would_create_count: 0
created_count: 0
build_method: manual, by a human in the platform interface
approval_required: true
```

## Permission boundaries

Permission level: **2 — local plans and previews**.

`created_count` is always zero. This distribution creates no platform object
of any kind. The preview exists so a human can build it correctly, or so a
future release with a verified action broker could execute it under an
approval bound to this exact payload.

Every previewed object is `PAUSED`. Activation is a separate decision
requiring its own approval, and is never bundled with creation.

## Privacy and policy

The resolved payload is checked by `policy-and-privacy-preflight` before it is
presented, because a preview that would fail policy is a preview of a
disapproval.

No customer list, audience upload, or offline conversion feed appears in any
preview. Those capabilities are disabled in this version.

## Failure behaviour

- Plan not approved: `blocked`.
- Account unverified: `blocked`.
- A field cannot be resolved to a literal: `needs_input`, naming the field.
  Never fill a gap with a plausible default.
- Budget below the platform minimum: `blocked`, with the minimum stated.
- Policy preflight fails: `blocked`, and the preview is not presented as
  ready.
- Currency or timezone mismatch against the plan: `blocked`.

## Completion criteria

A specification precise enough that two different people building from it
would produce identical objects, with every object paused and nothing created.

## Example

```yaml
status: complete
plan_reference: plan-emergency-callout-01
platform: google_ads
api_version: v25
account_reference: google:acct-primary
account_currency: CAD
account_timezone: America/Toronto
objects:
  - object_type: campaign_budget
    proposed_name: 'Emergency Callout — Daily'
    status: PAUSED
    depends_on: none
    fields:
      amount: 82.00 CAD per day
      delivery_method: STANDARD
      explicitly_shared: false
    fields_api_units:
      amount_micros: 82000000
      delivery_method: STANDARD
      explicitly_shared: false
  - object_type: campaign
    proposed_name: 'Search — Emergency Callout — Toronto'
    status: PAUSED
    depends_on: campaign_budget
    fields:
      advertising_channel_type: SEARCH
      bidding_strategy: MAXIMIZE_CONVERSIONS
      target_cpa: not set for the first 30 days
      network_settings_target_search_network: false
      network_settings_target_content_network: false
      geo_target_type_positive: PRESENCE
      locations: [Toronto, Ontario, Canada]
      languages: [English]
    fields_api_units:
      advertising_channel_type: SEARCH
      geo_target_type_setting.positive_geo_target_type: PRESENCE_OF_INTEREST_OR_PRESENCE is NOT used
  - object_type: ad_group
    proposed_name: 'Emergency — Burst Pipe'
    status: PAUSED
    depends_on: campaign
    fields:
      type: SEARCH_STANDARD
      keywords: 12 exact and phrase terms, listed in the change set
budget_summary: >-
  82.00 CAD per day, 82000000 micros. Effective monthly maximum about 2,493
  CAD given Google's overdelivery behaviour, not 2,460.
targeting_summary: >-
  Toronto only, presence rather than presence-or-interest, so people
  researching Toronto from elsewhere are excluded. English. No audience
  layering. No device modifiers at launch.
creative_references: []
copy_references: [copy-rsa-emergency-v3 checksum sha256:71ba0c4d install]
final_urls: ['https://example.com/services/emergency-plumbing?utm_source=google&utm_campaign=emergency']
policy_preflight_result: pass, expires 2026-09-26
unmet_prerequisites:
  - >-
    Landing page still shows 179 CAD against the ad's 149 CAD. This must be
    resolved before the campaign is built, not after.
  - Duplicate conversion action not yet removed.
would_create_count: 3
created_count: 0
build_method: manual, by a human in the platform interface
approval_required: true
```

**Note to the owner:** nothing has been created. Two prerequisites are still
open, and the price mismatch is the one that would waste money from the first
click. The `PRESENCE` setting is worth a look: the default would also show
your ads to people merely interested in Toronto, which for an emergency
callout is pure waste.
