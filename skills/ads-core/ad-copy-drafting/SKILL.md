---
name: ad-copy-drafting
description: Use to write platform-ready ad text - Google responsive search headlines and descriptions, Meta primary text and headlines and link descriptions, calls to action, and variation sets - inside real character limits, using only approved claims and exact prices, with the message matching the landing page it points at.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [copywriting, headlines, primary-text, character-limits, variations, direct-response]
    related_skills: [ad-creative-strategy-and-briefs, creative-asset-preflight, landing-page-message-match, policy-and-privacy-preflight]
---

# Ad copy drafting

Ad copy that fits, complies, and says something true and specific.

Most weak ad copy is not badly written. It is vague, because vagueness is
what survives when nobody checked which claims were approved.

## When to use

- A campaign or ad group needs its text.
- Copy is being refreshed against a new angle or offer.
- Existing copy failed a policy or message-match check and needs rewriting.
- Variation sets are needed for a test.

## When not to use

- To decide the angle. That is `ad-creative-strategy-and-briefs`.
- To check an asset's technical specifications. That is
  `creative-asset-preflight`.
- To write landing-page copy. Marketing owns page messaging; this skill
  checks the ad matches it.

## Inputs

Required:

- Platform, ad format, and placement.
- The angle or brief.
- Approved claims, proof, and the exact price.
- The landing page the ad points at.

Optional:

- Brand voice notes from Marketing.
- Prior copy performance from the learning ledger.
- Competitor positioning, for differentiation rather than imitation.

## Source handling

Claims come from Marketing's approved list, by reference. Prices are exact,
never a range, and match the landing page.

Character limits come from the platform's current published specification,
recorded in `references/platform-policy-registry.yaml` with its retrieval
date. Copy is counted before it is delivered, not estimated.

## Steps

1. Confirm the exact price and the approved claims available.
2. Read the landing page's headline, offer, and price.
3. Draft to the angle, leading with the specific rather than the category.
4. Count characters for every field against the current limit.
5. Vary meaningfully across the set: different angles and proof points, not
   synonyms of one sentence.
6. For responsive search ads, ensure headlines work in any combination, since
   the platform will assemble them unpredictably.
7. Check every line against the policy checklist: superiority claims,
   personal attributes, guarantees, urgency that is not real, prohibited
   symbols and punctuation.
8. Check message match against the landing page.
9. Record which claim reference supports each line that makes a claim.

## Output contract

```yaml
status: complete | needs_input | blocked
platform: Unavailable
ad_format: Unavailable
landing_page: Unavailable
price_used: Unavailable
price_matches_landing_page: true | false | Unavailable
copy:
  - field: Unavailable
    text: Unavailable
    character_count: 0
    character_limit: 0
    within_limit: true | false
    claim_reference: Unavailable
variation_rationale: Unavailable
policy_flags: []
message_match_result: Unavailable
rejected_lines: []
approval_required: true
```

## Permission boundaries

Permission level: **2 — local plans and previews**.

Drafted copy is a local draft. It is not uploaded, not attached to an ad, and
not live. A draft existing proves nothing about approval, delivery, or
performance.

## Privacy and policy

- No claim without an approved reference.
- No personal-attribute language: nothing implying knowledge of the reader's
  health, finances, identity, beliefs, or circumstances. "Struggling with
  debt?" is the shape to avoid.
- No guarantee that is not contractually real.
- No manufactured urgency: a countdown that resets is a policy problem and a
  trust problem.
- No superiority claim without substantiation on file.
- Regulated categories require their disclosures in the copy, and the
  disclosure is drafted with the line rather than added afterwards.

## Failure behaviour

- Price is a range: `needs_input`. Ranges in ad copy create policy exposure
  and destroy message match.
- Claim unavailable: draft around it if the ad still says something true and
  specific, and record the rejected line. If the whole angle depended on it,
  `blocked` with a Marketing handoff.
- Copy exceeds the limit: rewrite, never truncate. A truncated line changes
  meaning.
- Landing page contradicts the copy: `blocked`. Fix the mismatch before the
  ad runs; message-match failures cost money on every click.
- Regulated category: `human_review_required` before delivery.

## Completion criteria

Copy that fits every field, carries a claim reference for every claim, states
the exact price, matches the landing page, and would survive a policy review.

## Example

```yaml
status: complete
platform: google_ads
ad_format: responsive search ad
landing_page: https://example.com/emergency-plumbing
price_used: 149 CAD flat callout
price_matches_landing_page: true
copy:
  - field: headline_1
    text: "Emergency Plumber, 149 Flat"
    character_count: 27
    character_limit: 30
    within_limit: true
    claim_reference: claims:flat-callout-149
  - field: headline_2
    text: "Average Arrival 38 Minutes"
    character_count: 26
    character_limit: 30
    within_limit: true
    claim_reference: claims:arrival-time-38min
  - field: headline_3
    text: "Answering Now, 24/7"
    character_count: 19
    character_limit: 30
    within_limit: true
    claim_reference: claims:24-7-answering
  - field: description_1
    text: "Flat 149 callout, no hourly surprises. Licensed, insured, answering right now."
    character_count: 78
    character_limit: 90
    within_limit: true
    claim_reference: claims:flat-callout-149
variation_rationale: >-
  Headlines cover three distinct reasons to click: price certainty, speed, and
  availability. Because the platform assembles them in any order, each reads
  as a complete proposition on its own rather than as half a sentence.
policy_flags: []
message_match_result: >-
  Pass. The landing page headline reads "Emergency plumbing, flat 149 callout"
  and shows the same figure above the fold.
rejected_lines:
  - >-
    "Toronto's Fastest Plumber" — superiority claim, no substantiation on file.
  - >-
    "Don't Let Your Home Flood" — implies a property-damage consequence and
    reads as fear-based messaging about a condition the viewer may be in.
approval_required: true
```

**Note:** this is a local draft. Nothing has been uploaded and no ad exists.
