---
name: performance-diagnostics
description: Use when results fell or failed to appear and the cause is unknown, to work through the ordered list of candidate explanations - measurement, delivery, auction, audience, creative, offer, landing page, seasonality, competition, capacity - eliminating each against evidence rather than guessing at the most familiar one.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [diagnosis, troubleshooting, root-cause, decline, investigation]
    related_skills: [google-ads-audit, meta-ads-audit, conversion-tracking-and-attribution, creative-fatigue-analysis, landing-page-message-match, budget-and-bidding-analysis]
---

# Performance diagnostics

Something got worse. This skill finds out what, in an order that does not
waste the owner's money on the wrong fix.

Most paid-media declines are diagnosed backwards: someone adjusts bids
because bids are adjustable, when the real cause was a landing page that
started 404ing on mobile. The order below exists to prevent that.

## When to use

- Results dropped and the cause is not obvious.
- Spend rose without a matching result.
- A campaign that worked stopped working.
- Conversions vanished suddenly rather than gradually.
- The owner disagrees with what the platform is reporting.

## When not to use

- Nothing changed and the account has simply never worked. That is an audit
  and a strategy problem, not a diagnosis.
- The cause is already known and the question is what to do. Go to the
  relevant planning skill.
- The decline is within normal variance. Say so and stop; not every dip is a
  problem, and treating noise as signal causes real damage.

## Inputs

Required:

- What changed, in the owner's words.
- When it changed, or when it was noticed.
- The affected platform and account.
- A snapshot spanning before and after.

Optional:

- Change history from both platforms.
- Deployment history from the Developer profile.
- Known external events: a promotion ending, a competitor launch, a season.

## Source handling

A decline is only a decline against a baseline. State the baseline window and
the comparison window explicitly, in the account timezone.

Sudden and gradual declines have different candidate causes. A cliff usually
means something broke or was changed. A slope usually means fatigue,
saturation, competition, or seasonality. Establish which shape it is before
generating hypotheses.

Conversion lag makes a recent window look worse than it is. Never diagnose a
decline that is entirely inside the lag window.

## Steps

Work the list in order. Do not skip ahead because a later cause is more
interesting.

1. **Is it real?** Check the comparison window against conversion lag and
   normal variance. Many reported declines are neither.
2. **Measurement.** Did tracking break, change, or start double-counting? A
   tag change, a consent banner, a site migration, a Pixel edit.
3. **Delivery.** Is it serving at all? Check effective status, policy
   disapprovals, budget exhaustion, bid strategy learning resets, and
   account-level issues.
4. **Auction.** Did cost per click or impression share move? That points
   outward, to competition or a bid change.
5. **Audience.** Saturation, frequency, exclusion changes, audience size
   collapse.
6. **Creative.** Fatigue, a new creative that underperforms, a rotation
   change.
7. **Offer.** Price change, promotion ended, stock or capacity change.
8. **Landing page.** Speed, mobile failure, form breakage, redirect,
   consent-gate change, a changed message.
9. **Seasonality.** Compare to the same period last year where data exists.
10. **Capacity.** Sometimes leads arrived and nobody called them. Ask Sales.

For each, state whether it is ruled in, ruled out, or unprovable, and the
evidence.

## Output contract

```yaml
status: complete | partial | blocked | needs_input
symptom: Unavailable
decline_shape: sudden | gradual | within_variance | not_a_decline
baseline_window: Unavailable
comparison_window: Unavailable
timezone: Unavailable
conversion_lag_accounted: true | false
candidates:
  - cause: Unavailable
    verdict: ruled_in | ruled_out | unprovable
    evidence: Unavailable
    source: Unavailable
    confidence: low | medium | high
primary_hypothesis: Unavailable
alternative_hypotheses: []
recommended_next_step: Unavailable
next_action_owner: Unavailable
what_would_confirm_it: Unavailable
data_coverage: Unavailable
```

## Permission boundaries

Permission level: **2 — local plans and previews**.

Diagnosis never fixes. It never pauses a campaign to "stop the bleeding",
because pausing is a spend-affecting change requiring approval, and because a
paused campaign destroys the evidence needed to finish the diagnosis.

If the owner wants an emergency pause, that is their decision, taken through
`ads-incident-response`, with the loss of diagnostic evidence stated.

## Privacy and policy

Landing-page and consent checks look at behaviour, not at visitors. No user
is profiled, and no identifier is collected in the course of a diagnosis.

If the cause turns out to be a policy enforcement, report it and route to
`policy-and-privacy-preflight`. Never propose a workaround, a replacement
account, or anything that evades enforcement.

## Failure behaviour

- Decline is inside the conversion-lag window: report `not_a_decline` or
  `within_variance` and stop. Say when the window will be complete.
- No baseline exists: `needs_input`. A decline without a baseline is a
  feeling.
- Change history unavailable: mark delivery and configuration causes
  `unprovable`, never `ruled_out`.
- Several causes ruled in: report all of them ranked, and refuse to name a
  single cause. Multi-cause declines are common and picking one is how the
  wrong fix ships.
- Measurement broken: stop the diagnosis there. Everything downstream is
  measured with a broken instrument.

## Completion criteria

A ranked explanation with evidence for each verdict, one concrete next step,
and a statement of what would confirm or refute the leading hypothesis.

## Example

```yaml
status: complete
symptom: "Leads dropped roughly 60% starting around the 15th"
decline_shape: sudden
baseline_window: '2026-07-01 to 2026-07-14'
comparison_window: '2026-07-15 to 2026-08-26'
timezone: America/Toronto
conversion_lag_accounted: true
candidates:
  - cause: Measurement broke or changed
    verdict: ruled_in
    evidence: >-
      Form submissions in the CRM held steady at about 7 per day across both
      windows. Platform-reported conversions fell from 7.1 to 2.8 per day. The
      leads did not stop; the reporting did.
    source: snap-2026-08-27-google-structure-01 plus owner CRM export
    confidence: high
  - cause: Delivery stopped or was limited
    verdict: ruled_out
    evidence: Impressions and clicks are flat across both windows, within 4%.
    source: snap-2026-08-27-google-structure-01
    confidence: high
  - cause: Landing page broke
    verdict: ruled_out
    evidence: >-
      CRM submissions continued at the same rate, so the form kept working.
    source: owner CRM export
    confidence: medium
  - cause: Creative fatigue
    verdict: ruled_out
    evidence: Click-through rate is unchanged. Fatigue shows in CTR first.
    source: snap-2026-08-27-google-structure-01
    confidence: medium
primary_hypothesis: >-
  The conversion tag stopped firing on 2026-07-15, most likely as part of the
  site change deployed that day. Real lead volume never fell.
alternative_hypotheses:
  - >-
    A consent-banner change began blocking the tag for a majority of visitors,
    which would produce the same pattern.
recommended_next_step: >-
  Developer confirms whether the conversion tag fires on the current
  thank-you page, and whether the consent configuration changed on 2026-07-15.
next_action_owner: developer
what_would_confirm_it: >-
  A tag-firing test on the live thank-you page. If it fires for all visitors,
  the consent hypothesis moves ahead of the deployment one.
data_coverage: >-
  CRM figures are an owner-supplied export, not a system this profile read.
  They are treated as owner-stated, dated 2026-08-27.
```

**Lead line for the owner:** you did not lose 60% of your leads. You lost 60%
of your *reported* leads. Your CRM says volume never moved. Do not cut budget
on this — the campaign is working and the scoreboard is broken.
