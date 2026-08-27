---
name: creative-fatigue-analysis
description: Use to determine whether running creative has decayed, separating genuine fatigue from audience saturation, seasonality, competition, and measurement change - reading frequency, reach against addressable audience, click-through and conversion-rate trend by asset age, and first-versus-repeat exposure where available.
version: 1.1.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [fatigue, frequency, saturation, decay, refresh-timing, creative-lifecycle]
    related_skills: [meta-ads-audit, ad-creative-strategy-and-briefs, performance-diagnostics, meta-campaign-and-audience-strategy]
---

# Creative fatigue analysis

"Refresh the creative" is the most commonly given and least commonly
justified recommendation in paid media. This skill decides whether it is
actually true here.

Fatigue and saturation look identical in a summary and need opposite
responses: fatigue needs new creative, saturation needs a new audience.

## When to use

- Results decayed while spend held steady.
- Frequency is rising.
- Deciding whether to refresh creative or expand audience.
- Setting a refresh cadence based on measurement.
- An audit flagged creative concerns.

## When not to use

- Creative is new. Decay needs a run long enough to have a shape.
- The decline is sudden. A cliff is a break, not fatigue; use
  `performance-diagnostics`.
- Tracking is broken. Decay in reporting is not decay in results.

## Inputs

Required:

- Performance by asset over time: impressions, reach, frequency, click-through
  rate, conversion rate, cost per result.
- Asset launch dates.
- Spend trend over the same window.

Optional:

- Addressable audience size, which distinguishes saturation from fatigue.
- First-time versus repeat impression split where the platform exposes it.
- Competitive pressure signals, such as rising cost per click across the
  account.

## Source handling

Fatigue is a shape over time, so the window must be long enough to show one
and stable enough that spend changes do not explain it.

If spend rose over the window, frequency rises mechanically and results per
impression usually fall. That is not fatigue; that is arithmetic. Separate
the two before concluding anything.

## Steps

1. Establish the window and confirm spend was stable, or account for it.
2. Plot click-through rate and conversion rate by asset, by week since launch.
3. Read frequency and reach against addressable audience.
4. Distinguish the patterns:
   - Click-through rate falling, conversion rate steady, frequency rising
     against a saturated audience: audience saturation.
   - Click-through rate falling, conversion rate steady, audience far from
     saturated: creative fatigue.
   - Click-through rate steady, conversion rate falling: not a creative
     problem. Look at landing page, offer, or lead quality.
   - Both falling suddenly: a break, not decay.
5. Check for measurement changes in the window.
6. Check seasonality against the same period in prior years where available.
7. State the verdict, the confidence, and what would confirm it.
8. Recommend a response matched to the actual pattern.

## Output contract

```yaml
status: complete | partial | needs_input
account_reference: Unavailable
window: Unavailable
spend_stable: true | false
assets_analysed: 0
per_asset_trend: []
frequency: Unavailable
reach_vs_addressable: Unavailable
ctr_trend: Unavailable
conversion_rate_trend: Unavailable
pattern: fatigue | saturation | funnel_problem | break | none | indeterminate
confidence: low | medium | high
alternative_explanations: []
recommended_response: Unavailable
refresh_timing: Unavailable
approval_required: true
```

## Permission boundaries

Permission level: **2 — local plans and previews**. Nothing is paused,
rotated, or replaced.

## Privacy and policy

No individual is tracked across exposures. Frequency and reach are aggregate
platform metrics and are used as such; this skill never builds or requests a
per-person exposure record.

## Failure behaviour

- Spend changed materially in the window: `partial`, and say the trend is
  confounded.
- Addressable audience size unknown: fatigue and saturation cannot be
  separated. Report `indeterminate` and name the one number that would settle
  it.
- Fewer than two weeks of data: refuse a verdict.
- Conversion tracking changed in the window: stop. The trend measures the
  instrument, not the creative.
- Only one asset running: report that no comparison is possible and that
  single-asset accounts cannot distinguish creative decay from everything
  else.

## Completion criteria

A verdict naming which of the four patterns is present, with the evidence
that rules out the other three, and a response matched to it.

## Example

```yaml
status: complete
account_reference: meta:acct-primary
window: '2026-06-15 to 2026-08-26'
spend_stable: true
assets_analysed: 4
frequency: Rose from 1.8 to 6.2 on the retargeting ad set; flat at 2.1 on prospecting.
reach_vs_addressable: >-
  Retargeting reached 71% of a roughly 4,000-person audience. Prospecting
  reached under 3% of its addressable pool.
ctr_trend: >-
  Retargeting CTR fell from 2.4% to 0.9%. Prospecting CTR flat at 1.1%.
conversion_rate_trend: Steady at about 4.8% on both, click to purchase.
pattern: saturation
confidence: high
alternative_explanations:
  - >-
    Creative fatigue would predict decay on prospecting too, since both ad
    sets run the same four assets. Prospecting is flat, which rules it out.
  - >-
    A funnel problem would show conversion rate falling. It is steady.
recommended_response: >-
  Do not refresh the creative. The same assets are performing normally on
  prospecting, which is the evidence that they are not tired. The retargeting
  audience is exhausted: 71% reached at frequency 6.2 against 4,000 people.
  Reduce retargeting budget from 18 to 8 CAD per day and let the audience
  refill from prospecting traffic.
refresh_timing: >-
  No refresh indicated now. Re-check prospecting CTR in 4 weeks; at its
  current reach it has months of runway before fatigue is plausible.
approval_required: true
```

**Note to the owner:** the obvious call here was "the ads are tired, make new
ones". That would have cost a production cycle and fixed nothing. The same ads
are working fine on cold audiences — you have simply shown them to everyone
who visited your site, six times each.
