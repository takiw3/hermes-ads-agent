---
name: ad-creative-strategy-and-briefs
description: Use to develop campaign angles, ad concepts, hooks, static and carousel directions, short-form video scripts, user-generated-content briefs, founder-led and demo and testimonial briefs, placement adaptations, testing matrices, and refresh plans - grounded in Marketing's approved claims and the owner's real offer rather than invented benefits.
version: 1.1.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [creative, concepts, briefs, video-scripts, ugc, testing-matrix, angles]
    related_skills: [ad-copy-drafting, creative-asset-preflight, creative-fatigue-analysis, meta-campaign-and-audience-strategy, cross-team-ads-handoffs]
---

# Ad creative strategy and briefs

Creative is usually the largest lever in a paid account and the one most
often treated as decoration. This skill produces briefs specific enough that
someone could shoot or design from them without asking a follow-up question.

It does not invent what the business does or what it may claim. Marketing
owns brand voice, offer truth, exact prices, and approved claims.

## When to use

- A campaign needs concepts before anything can be produced.
- Creative fatigue analysis says the account needs new angles, not new
  colours.
- A test matrix is needed to learn which angle works rather than which
  execution.
- Adapting an approved concept across placements and formats.
- Briefing a creator, an editor, or a designer.

## When not to use

- To write the ad text itself. Use `ad-copy-drafting`.
- To check an existing asset's specs, rights, or policy risk. Use
  `creative-asset-preflight`.
- To decide whether existing creative is fatigued. Use
  `creative-fatigue-analysis`.
- To invent a claim. If it is not in Marketing's approved list, it does not
  go in a brief.

## Inputs

Required:

- The offer, exact price, and the audience the campaign targets.
- Marketing's approved claims, proof points, and brand voice.
- Platform and placements the creative must serve.

Optional:

- What has worked and failed before, from the learning ledger.
- Competitor positioning from lawful public research.
- Available assets: footage, product, founder availability, testimonials.

## Source handling

Every claim in a brief traces to an approved claim reference. A brief with an
unsupported claim is a policy incident waiting to be produced at expense.

Competitor research identifies positioning, themes, offers, formats, and
market patterns from lawful public sources. It never copies a competitor's
ad, script, or creative execution.

Angles are hypotheses about why someone buys. They are labelled as such, and
the test matrix exists to find out which is true.

## Steps

1. State the audience and the moment the ad interrupts.
2. Generate distinct angles, each a different reason to buy, not a different
   wording of one reason.
3. For each angle, name the proof that supports it and its approved claim
   reference.
4. Write concepts per angle, specifying format, placement, and duration.
5. Write the brief: hook, structure, beats, visual direction, on-screen text,
   call to action, and what must not appear.
6. For video, write the script with timing and the first three seconds
   specified precisely.
7. Build the testing matrix: what varies, what is held constant, how many
   variants, and what would count as a result.
8. Set the refresh plan against measured fatigue rather than a calendar.
9. Flag every rights requirement: talent release, music licence, testimonial
   permission, likeness, trademark.

## Output contract

```yaml
status: complete | needs_input | blocked
campaign_reference: Unavailable
audience: Unavailable
angles:
  - angle: Unavailable
    hypothesis: Unavailable
    proof: Unavailable
    approved_claim_reference: Unavailable
concepts:
  - concept_id: Unavailable
    angle: Unavailable
    format: Unavailable
    placements: []
    hook: Unavailable
    structure: Unavailable
    visual_direction: Unavailable
    on_screen_text: Unavailable
    call_to_action: Unavailable
    must_not_appear: []
    rights_required: []
    production_effort: Unavailable
testing_matrix: Unavailable
refresh_plan: Unavailable
unsupported_claims_rejected: []
approval_required: true
```

## Permission boundaries

Permission level: **2 — local plans and previews**.

A brief is a local document. Producing the asset is the owner's or a
creator's work, and uploading it to a platform is not something this version
does at all.

## Privacy and policy

- No claim without an approved reference. If Marketing has not approved it,
  the brief records it as rejected rather than softening it.
- No before-and-after direction for regulated categories, and none anywhere
  without checking the platform's current rule.
- No personal-attribute framing that implies knowledge of the viewer's
  condition, identity, or circumstances.
- Every use of a person, voice, likeness, logo, or track requires a recorded
  right before production, not after.
- AI-generated people or brand marks require explicit owner approval and are
  recorded with their generation provenance.

## Failure behaviour

- No approved claims available: `blocked`, with a handoff to Marketing. Do
  not write around it.
- Price unknown or a range: `needs_input`. An offer brief without an exact
  price produces ads that cannot legally or usefully state one.
- Rights unclear: produce the brief, mark it `blocked` for production, and
  name exactly which right is missing.
- Regulated category: `human_review_required` before concepts are written.
- Owner asks to copy a competitor's ad: decline, explain, and offer the
  positioning analysis instead.

## Completion criteria

Briefs a competent producer could execute without a follow-up question, each
tied to an approved claim and a testable hypothesis.

## Example

```yaml
status: complete
campaign_reference: plan-emergency-callout-01
audience: Homeowners with an urgent plumbing failure, mobile, high stress, night and weekend.
angles:
  - angle: Speed under pressure
    hypothesis: >-
      At 2am the buyer is not comparing prices, they are looking for someone
      who will actually answer. Response time beats cost.
    proof: Average 38-minute arrival time, measured over 12 months.
    approved_claim_reference: claims:arrival-time-38min
  - angle: Price certainty
    hypothesis: >-
      The second fear after the leak is the bill. A fixed callout price
      removes the fear of an open-ended invoice.
    proof: Flat 149 CAD callout, published.
    approved_claim_reference: claims:flat-callout-149
concepts:
  - concept_id: C-01
    angle: Speed under pressure
    format: 9:16 vertical video, 20 seconds
    placements: [meta_reels, meta_stories, youtube_shorts]
    hook: >-
      Open mid-crisis on a phone screen showing 2:14am and a call connecting.
      No logo, no music intro. The first frame is the problem, not the brand.
    structure: >-
      0-3s the 2am call connecting. 3-8s van pulling up, timestamp overlay
      2:52am. 8-15s the fix, hands and pipe, no face needed. 15-20s flat price
      on screen and the number.
    visual_direction: >-
      Handheld, available light, no polish. Polish reads as an ad and this
      angle depends on reading as real.
    on_screen_text: "38 minutes. 149 flat."
    call_to_action: Call now
    must_not_appear:
      - Any implication of a guaranteed arrival time
      - Water damage imagery that implies a health or safety claim
    rights_required:
      - Talent release for the technician appearing on camera
      - Confirmation that the 38-minute figure remains current
    production_effort: Half a day with an existing technician and a phone.
testing_matrix: >-
  Two angles, two hooks each, one production style held constant. Four
  variants. The variable under test is angle, not execution, so the styling
  stays identical across all four. Read at 50 conversions per angle or 21
  days, whichever comes first.
refresh_plan: >-
  Refresh on measured fatigue from creative-fatigue-analysis, not on a
  schedule. Expected first fatigue signal around 4 to 6 weeks at current
  spend, but that is a prediction to check rather than a plan to follow.
unsupported_claims_rejected:
  - >-
    "Fastest plumber in Toronto" was proposed and rejected. It is a superiority
    claim with no substantiation on file, and it is the kind of statement that
    draws both a policy review and a competitor complaint.
approval_required: true
```
