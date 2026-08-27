---
name: ads-learning-ledger
description: Use to record what the account has actually proven, with the hypothesis, source, window, verified result, confidence, limitations, owner confirmation, approved reuse and expiry - so past results inform future decisions without becoming folklore, and so a learning is never invented from a result that was never measured.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [learning, ledger, verified-results, institutional-memory, expiry, folklore]
    related_skills: [experiment-design-and-readout, creative-fatigue-analysis, campaign-strategy-and-planning, weekly-ads-review]
---

# Ads learning ledger

What this account has actually proven, as opposed to what everyone remembers.

Advertising accounts accumulate folklore fast: "video doesn't work for us",
"Tuesdays are bad", "that audience is exhausted". Some of it is true. The
ledger is the difference between the two.

## When to use

- An experiment concluded.
- A change produced a measurable, attributable result.
- A belief about the account is being relied on and its basis is unclear.
- Planning, to check what has already been tried.
- Periodically, to expire learnings that have gone stale.

## When not to use

- To record an impression. A learning needs a measured result.
- To record a platform recommendation or an industry benchmark. Neither is a
  result from this account.
- To record something the owner has not confirmed.

## Inputs

Required:

- The hypothesis that was tested or the change that was made.
- The verified result, with its source and window.
- The account and campaign or experiment reference.

Optional:

- The experiment id, where one exists.
- Contradicting prior learnings.

## Source handling

A learning requires a verified result. Verified means measured from a
snapshot or an experiment readout, in a stated window, with a stated
confidence.

A result from an uncontrolled change is recorded as an observation, not a
learning, and its confidence is low by construction. Two things changed at
once is not a finding.

Learnings expire. A creative learning from a year ago may be worthless; a
structural one may still hold. Every entry carries an expiry, and the reason
for it.

## Steps

1. State the hypothesis or the change.
2. Record the source, account, campaign or experiment, and window.
3. Record the verified result with its numbers.
4. Assess confidence: was it controlled, was the sample adequate, did one
   thing change?
5. Record the limitations explicitly, including what it does not
   generalise to.
6. Check against existing learnings for contradiction.
7. Ask the owner to confirm before saving.
8. Set the expiry and the reason.
9. Record whether reuse is approved and in what scope.
10. Save to the owner-controlled ledger.

## Output contract

```yaml
status: recorded | pending_confirmation | rejected
learning_id: Unavailable
business_tenant: Unavailable
hypothesis: Unavailable
source: Unavailable
account: Unavailable
campaign_or_experiment: Unavailable
date_range: Unavailable
verified_result: Unavailable
result_type: experiment | controlled_change | observation
confidence: low | medium | high
limitations: []
contradicts: []
owner_confirmation: true | false
approved_reuse: Unavailable
expires_at: Unavailable
expiry_reason: Unavailable
```

## Permission boundaries

Permission level: **0 — local only**.

The ledger writes to `local/`, which is owner-controlled and survives
updates. Nothing is recorded without owner confirmation, and no learning
changes an account setting or authorizes anything.

A learning is evidence for a future recommendation. It is never a standing
instruction.

## Privacy and policy

Learnings record patterns, not people. No audience membership, identifier, or
customer record enters the ledger. A learning about an audience describes the
audience's definition and behaviour in aggregate.

## Failure behaviour

- No verified result: `rejected`. Do not record a belief.
- More than one variable changed: record as `observation` with low
  confidence, and state that causation is not established.
- Contradicts an existing learning: record both, flag the contradiction, and
  do not silently supersede. The contradiction is itself informative.
- Owner declines to confirm: do not save. An unconfirmed learning is a
  private opinion.
- Sample too small: record with the sample size visible and confidence low,
  or reject if the sample cannot support any inference.
- Learning expired: mark it expired rather than deleting it. Knowing that
  something used to be true is useful.

## Completion criteria

An entry a future planner can rely on, whose confidence is honest and whose
limitations are stated, confirmed by the owner.

## Example

```yaml
status: recorded
learning_id: learn-2026-08-15-retargeting-frequency
business_tenant: tenant-a
hypothesis: >-
  The retargeting ad set's declining performance was creative fatigue and new
  creative would restore it.
source: creative-fatigue-analysis dated 2026-08-27, snapshot snap-2026-08-27-meta-insights-01
account: meta:acct-primary
campaign_or_experiment: 'Retargeting — Site Visitors 30d'
date_range: '2026-06-15 to 2026-08-26'
verified_result: >-
  The hypothesis was wrong. The same four creatives held a flat 1.1%
  click-through rate on the prospecting ad set across the entire window while
  falling from 2.4% to 0.9% on retargeting. Retargeting had reached 71% of a
  roughly 4,000-person audience at frequency 6.2. The cause was audience
  saturation, not creative decay.
result_type: observation
confidence: medium
limitations:
  - >-
    This was not a controlled experiment. The prospecting comparison is strong
    evidence but the two ad sets differ in more than audience.
  - >-
    It says nothing about whether the creative would fatigue eventually. It
    says the creative had not fatigued by 2026-08-26.
  - >-
    Specific to an audience of about 4,000. It does not establish a general
    frequency threshold for this account.
contradicts:
  - >-
    Informal belief recorded 2026-05-02 that "our creative burns out in six
    weeks". That belief was never measured and is now contradicted for
    prospecting audiences.
owner_confirmation: true
approved_reuse: >-
  May be cited when deciding between a creative refresh and an audience
  change on Meta retargeting. Must not be generalised to Google, to
  prospecting, or to larger retargeting audiences.
expires_at: '2027-02-27'
expiry_reason: >-
  Six months. Audience size and composition change as the site's traffic
  changes, and the 4,000-person figure is the load-bearing number here.
```

**Note:** the most useful part of this entry is that the original hypothesis
was wrong. Recording the refuted version stops the same creative refresh being
proposed again in three months.
