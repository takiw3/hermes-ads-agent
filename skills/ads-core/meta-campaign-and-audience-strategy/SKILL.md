---
name: meta-campaign-and-audience-strategy
description: Use to design or review Meta structure - campaign objective and optimization event, budget placement, ad set count against conversion volume and the learning phase, audience construction and exclusions, saturation and frequency, placement selection, and whether Advantage+ features are justified by this account's evidence rather than adopted by default.
version: 1.1.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [meta-structure, audiences, learning-phase, advantage-plus, placements, frequency]
    related_skills: [meta-ads, meta-ads-audit, campaign-strategy-and-planning, creative-fatigue-analysis, budget-and-bidding-analysis]
---

# Meta campaign and audience strategy

Meta rewards giving the system enough signal to learn and punishes splitting
budget into segments too small to teach it anything. Most account problems on
this platform are structural arithmetic rather than targeting insight.

## When to use

- Designing a new Meta campaign structure.
- An audit found fragmentation, learning-phase problems, or audience overlap.
- Scaling budget and deciding whether structure survives it.
- Deciding whether to adopt Advantage+ features.
- Frequency is climbing or results are decaying.

## When not to use

- For Google. Use the Google strategy skills.
- For creative concepts. Use `ad-creative-strategy-and-briefs`.
- For measurement problems. Use `conversion-tracking-and-attribution`.

## Inputs

Required:

- Current structure and 30 days of performance at ad-set level.
- Conversion volume per ad set for the optimization event.
- Budget and how it is placed: campaign level or ad set level.
- The business goal and the owner's target economics.

Optional:

- Audience definitions and overlap where measurable.
- Frequency and reach by ad set.
- Creative inventory, since structure and creative volume constrain each
  other.

## Source handling

Learning-phase judgements are arithmetic against the optimization event's
volume, not impressions. An ad set optimising for purchases needs purchase
volume; impressions do not exit the learning phase.

Audience overlap is reported where it can be measured and stated as unknown
where it cannot. Overlap is often assumed and rarely checked.

Advantage+ settings are assessed against this account's results. Adopting
them because they are recommended, or refusing them because they reduce
control, are both decisions made without evidence.

## Steps

1. Read the objective and optimization event, and check they match the
   business goal. Optimising for a cheap upper-funnel event because it is
   plentiful is the most common structural error.
2. Count ad sets and divide the optimization events across them. State how
   many are below a workable weekly volume.
3. Check where budget sits and whether that placement serves control or just
   habit.
4. Assess audiences: how built, how large, how excluded, how overlapping.
5. Check saturation: reach against addressable audience, and frequency trend.
6. Assess placements. Manual placement restriction needs a reason.
7. Assess Advantage+ features one at a time on evidence.
8. Propose the simplest structure that gives each ad set enough signal.
9. State the relearning cost of any consolidation, honestly.

## Output contract

```yaml
status: complete | partial | needs_input
account_reference: Unavailable
snapshot_ids: []
window: Unavailable
objective: Unavailable
optimization_event: Unavailable
objective_matches_goal: true | false | Unavailable
ad_set_count: 0
ad_sets_below_learning_threshold: 0
budget_placement: Unavailable
audience_findings: []
overlap_measurable: true | false
saturation_assessment: Unavailable
frequency_trend: Unavailable
placement_findings: []
advantage_plus_assessment: []
proposed_structure: Unavailable
relearning_cost: Unavailable
approval_required: true
```

## Permission boundaries

Permission level: **2 — local plans and previews**. No ad set is created,
consolidated, paused, or rebudgeted here. Consolidation is a spend-affecting
change requiring approval, applied by a human.

## Privacy and policy

- No customer list is uploaded, referenced, or proposed as an audience source.
- Lookalike sources built from customer data are the owner's existing assets;
  this profile never creates one.
- Detailed targeting is checked against protected characteristics and their
  proxies before it is proposed.
- Special Ad Category status constrains targeting. Where the offer may fall
  in a restricted category, stop and return `human_review_required` rather
  than proposing age, gender, location, or interest targeting.

## Failure behaviour

- Conversion volume too low to judge: report it and refuse a confident
  structural verdict.
- Optimization event mismatched to the goal: that becomes the leading
  finding. Structure work on the wrong event optimises the wrong thing
  faster.
- Overlap unmeasurable: state it as unknown, not as absent.
- Account in a seasonal peak: state the relearning cost of consolidation in
  that context and let the owner decide the timing.
- Special Ad Category unclear: `human_review_required` before any targeting
  proposal.

## Completion criteria

A structure proposal whose ad-set count is justified by conversion arithmetic,
whose audiences are defensible, and whose relearning cost is stated rather
than glossed.

## Example

```yaml
status: complete
account_reference: meta:acct-primary
snapshot_ids: [snap-2026-08-27-meta-insights-01]
window: '2026-07-28 to 2026-08-26'
objective: Sales
optimization_event: Purchase
objective_matches_goal: true
ad_set_count: 11
ad_sets_below_learning_threshold: 9
budget_placement: ad set level, 11 separate daily budgets totalling 210 CAD
audience_findings:
  - Six interest-based ad sets with overlapping interests and no exclusions between them.
  - One retargeting ad set at 18 CAD per day against an audience of about 4,000.
overlap_measurable: false
saturation_assessment: >-
  The retargeting ad set reached 71% of its audience in 30 days at frequency
  6.2. That is saturation, and its cost per purchase doubled over the window.
frequency_trend: Rising across retargeting; flat across prospecting.
placement_findings:
  - Manual placements restrict to Feed only, excluding Reels and Stories, with
    no recorded reason. That removes a large share of available low-cost
    inventory.
advantage_plus_assessment:
  - >-
    Advantage+ placements: recommended. The manual restriction has no evidence
    behind it and the account has no placement-level performance data showing
    Feed outperforms.
  - >-
    Advantage+ audience: not yet. The account's conversion signal is currently
    inflated by duplicate events. Expanding audience selection on a corrupted
    signal makes the problem harder to see, not easier.
proposed_structure: >-
  Three ad sets on the same 210 CAD total: one broad prospecting, one interest
  cluster covering the two interests that actually produced purchases, one
  retargeting at a reduced 8 CAD per day given the saturation.
relearning_cost: >-
  Consolidation resets learning. Expect 10 to 14 days of noisy and probably
  worse results before the comparison means anything. On a 210 CAD daily
  budget that is roughly 2,000 to 3,000 CAD spent during a period when the
  numbers cannot be trusted. That cost is real and should be weighed against
  the current inefficiency rather than assumed away.
approval_required: true
```

**Note to the owner:** nine of your eleven ad sets never get enough purchases
to leave the learning phase, so Meta is guessing on most of your budget.
Consolidation fixes that, but it costs you two noisy weeks. If you are in
peak season, wait; if not, now is cheaper than later.
