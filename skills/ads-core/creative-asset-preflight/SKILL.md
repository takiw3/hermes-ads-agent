---
name: creative-asset-preflight
description: Use before any asset is considered ready, to check dimensions, duration, aspect ratio, safe zones, subtitles, accessibility, file specifications, licensing and talent releases, testimonial permissions, AI generation provenance, claim support, destination URL, and platform policy risk - and to record the manifest entry that tracks the asset from draft to approved.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [preflight, specifications, safe-zones, rights, licensing, provenance, manifest]
    related_skills: [ad-creative-strategy-and-briefs, ad-copy-drafting, policy-and-privacy-preflight, landing-page-message-match]
---

# Creative asset preflight

The check between "we made something" and "this can run".

An asset that fails preflight after it is live costs a disapproval, a
relearning period, and sometimes a policy strike. Preflight is cheap by
comparison.

## When to use

- An asset is proposed for a campaign.
- Adapting an approved asset to a new placement or platform.
- An asset was disapproved and the cause needs identifying.
- Auditing an existing account's live creative.

## When not to use

- To decide whether the concept is good. That is creative strategy.
- To judge whether a running asset is tired. That is
  `creative-fatigue-analysis`.
- To upload anything. This version uploads nothing.

## Inputs

Required:

- The asset, or its full specification.
- Target platform and placements.
- The final URL it will point at.
- Its licensing and rights position.

Optional:

- The claim references the asset relies on.
- Generation provenance for AI-produced material.

## Source handling

Specifications come from the platform's current published requirements,
recorded in `references/platform-policy-registry.yaml` with retrieval dates.
Specifications change; a check against a remembered figure is not a check.

Rights are documented facts, not assumptions. "We shot it ourselves" is not a
talent release, and a stock licence for social use is not necessarily a
licence for paid advertising.

## Steps

1. Read the target placements and their current specifications.
2. Check dimensions, aspect ratio, duration, file size, and format.
3. Check safe zones for each placement. A crop that cuts the on-screen price
   is a spec failure, not a design opinion.
4. Check subtitles and captions. Most feed viewing is silent.
5. Check accessibility: contrast, legibility at small size, text that does not
   depend on colour alone.
6. Verify the claim support for every claim visible or spoken in the asset.
7. Verify rights: licence, permitted uses, talent release, testimonial
   approval, music, likeness, trademark.
8. Record AI generation provenance where applicable.
9. Check the destination URL resolves, matches the message, and carries the
   expected parameters.
10. Run the policy risk check.
11. Write the manifest entry with a checksum.

## Output contract

```yaml
status: pass | fail | needs_input | human_review_required
asset_id: Unavailable
checksum: Unavailable
source: Unavailable
creator: Unavailable
license: Unavailable
permitted_uses: Unavailable
talent_release: Unavailable
testimonial_approval: Unavailable
claim_references: []
ai_generation_provenance: Unavailable
platform: Unavailable
placement: Unavailable
dimensions: Unavailable
duration: Unavailable
safe_zone_result: pass | fail | Unavailable
subtitle_result: pass | fail | Unavailable
accessibility_result: pass | fail | Unavailable
final_url: Unavailable
message_match_result: pass | fail | Unavailable
policy_risk: none | possible | likely | human_review_required
approval_state: local_draft
blocking_issues: []
```

## Permission boundaries

Permission level: **2 — local plans and previews**.

`approval_state` starts and stays at `local_draft`. A generated or checked
asset is a local file. Its existence proves nothing about ownership,
licensing, upload, platform approval, publication, delivery, or performance,
and no output of this skill may imply otherwise.

## Privacy and policy

- An asset showing a real person requires a release before it is cleared, not
  after it runs.
- A testimonial requires written permission from the person quoted and
  substantiation for what they claim.
- AI-generated people or brand marks require explicit owner approval and are
  recorded with their provenance, because platforms increasingly require
  disclosure and because the owner carries the risk.
- Music requires a licence covering paid advertising specifically.
- Before-and-after imagery is checked against the current platform rule for
  the category, and blocked for human review where the category is regulated.

## Failure behaviour

- Rights unclear: `fail`, and name the specific missing right. Never clear an
  asset on an assumption about rights.
- Spec mismatch: `fail`, with the exact required and actual values.
- Safe zone violation: `fail`. Report what gets cut in which placement.
- Claim unsupported: `fail`, and route to Marketing.
- Regulated category or unclear policy position:
  `human_review_required`. Do not guess a classification.
- URL unreachable or redirecting unexpectedly: `fail`. Report the redirect
  chain.

## Completion criteria

A manifest entry that records what the asset is, what may be done with it,
what it claims, and every reason it is not yet cleared.

## Example

```yaml
status: fail
asset_id: asset-C01-reels-v2
checksum: 'sha256:4b1d0c9a77e2f38c'
source: Shot in-house 2026-08-20
creator: Owner's technician, filmed by the owner
license: owned
permitted_uses: paid social, organic social
talent_release: MISSING
testimonial_approval: not applicable
claim_references: [claims:arrival-time-38min, claims:flat-callout-149]
ai_generation_provenance: none, live footage
platform: meta_ads
placement: reels
dimensions: 1080x1920
duration: 20s
safe_zone_result: fail
subtitle_result: fail
accessibility_result: pass
final_url: https://example.com/emergency-plumbing
message_match_result: pass
policy_risk: none
approval_state: local_draft
blocking_issues:
  - >-
    No talent release on file for the technician who appears on camera. This
    is the blocking issue: the business does not currently hold the right to
    use this person's likeness in paid advertising, regardless of employment.
  - >-
    Safe zone failure. The "149 flat" text sits 84px from the bottom edge and
    is covered by the Reels interface overlay. It is legible in the file and
    invisible in the placement, which is the worst combination because it
    looks fine in review.
  - >-
    No subtitles. The technician speaks for 6 seconds of a 20-second ad and
    most Reels viewing is silent, so that portion is lost.
```

**Note to the owner:** two of these are quick edits. The talent release is
not — get it signed before this runs, even though he works for you.
