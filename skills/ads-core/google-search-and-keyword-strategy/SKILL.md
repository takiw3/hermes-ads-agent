---
name: google-search-and-keyword-strategy
description: Use for Google search work - building keyword sets, deciding match types on evidence, analysing actual search terms for waste and opportunity, proposing negative keywords that survive scrutiny, judging Quality Score components, structuring ad groups around real query intent, and assessing whether broad match is defensible for this account.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [keywords, search-terms, match-types, negatives, quality-score, intent]
    related_skills: [google-ads, google-ads-audit, ads-source-snapshot, ad-copy-drafting, landing-page-message-match]
---

# Google search and keyword strategy

Search is the one place where the customer tells you exactly what they want.
This skill reads what they actually typed, rather than what a keyword tool
predicted they might.

## When to use

- Building a keyword set for a new campaign.
- Auditing waste in an existing search account.
- Deciding match types, or revisiting them after a change in conversion
  volume.
- Proposing negative keywords.
- Restructuring ad groups around intent.
- Someone suggests broad match and the account should decide on evidence.

## When not to use

- For Performance Max, which does not use keywords in the same way. Use
  `pmax-and-google-automation-review`.
- For Meta, which has no search terms.
- To write the ads themselves. Use `ad-copy-drafting`.
- To apply changes. This skill proposes; the owner applies.

## Inputs

Required:

- A search-term snapshot with cost, clicks, conversions, and match type, for
  a stated window.
- The offer and what a good customer looks like.

Optional:

- Current keyword list with match types and Quality Score components.
- Existing negative lists, at every level.
- Conversion volume per campaign, which determines whether Smart Bidding can
  carry looser match types.

## Source handling

Search terms are the evidence. A keyword planner's volume estimate is a
forecast, and a Google recommendation is a suggestion from an interested
party. Neither outranks what the account actually served.

Negative keyword proposals are checked against the real term list before
being proposed, because a negative that looks obviously wasteful in the
abstract — "free", "cheap", "jobs" — often blocks a converting query in a
specific market.

## Steps

1. Read the search-term report for the stated window and note truncation.
2. Classify terms by intent: buying, researching, job-seeking,
   competitor-brand, own-brand, irrelevant.
3. Quantify spend and conversions per class.
4. For each waste candidate, check whether any variant of it converted before
   proposing a negative.
5. Choose negative match type deliberately. Phrase and exact block different
   things, and a broad negative can silently remove a whole intent class.
6. Choose the level: account, campaign, or ad group. A negative at the wrong
   level blocks more than intended.
7. Assess match types against conversion volume and Smart Bidding readiness.
8. Review Quality Score components separately: expected click-through rate,
   ad relevance, landing-page experience. Each has a different owner.
9. Propose ad-group structure that groups terms sharing one intent and one
   landing page.
10. State what each change is expected to do and how it would be measured.

## Broad match

Broad match is neither a best practice nor a trap. It is a bet that Smart
Bidding has enough conversion signal to sort a much wider query set.

Assess before recommending it: conversion volume in the window, conversion
quality and whether it is verified downstream, negative coverage, the
robustness of the exclusion list, budget headroom to absorb exploration, and
the owner's tolerance for a worse month while it learns.

Never recommend it as a default. Never recommend it on an account whose
conversion tracking is unverified, because it will optimise confidently
toward a wrong signal.

## Output contract

```yaml
status: complete | partial | needs_input
account_reference: Unavailable
snapshot_ids: []
window: Unavailable
terms_analysed: 0
truncated: true | false
intent_breakdown: {}
wasted_spend: Unavailable
negative_proposals:
  - term: Unavailable
    match_type: exact | phrase | broad
    level: account | campaign | ad_group
    evidence: Unavailable
    blocks_also: Unavailable
    confidence: low | medium | high
keyword_proposals: []
match_type_assessment: Unavailable
broad_match_recommendation: Unavailable
quality_score_findings: []
structure_proposal: Unavailable
expected_effect: Unavailable
approval_required: true
```

## Permission boundaries

Permission level: **2 — local plans and previews**.

Nothing is applied. Adding a negative keyword is a spend-affecting change
requiring an approval bound to the exact term, match type, and level, and in
this version it is applied by a human in the interface.

## Privacy and policy

Search terms are user queries and can contain names, addresses, health
conditions, and financial circumstances. Quote a term only when it is the
evidence for a specific finding. Never attach a full export to a report, a
task card, or memory. Never infer a protected characteristic from a query and
never use one for targeting.

## Failure behaviour

- Search-term report truncated: `partial`. Findings about specific terms
  stand; findings about totals do not.
- Fewer than 30 conversions in the window: report match-type observations but
  refuse a broad-match recommendation. There is not enough signal.
- Conversion tracking unverified: refuse any match-type loosening
  recommendation outright and say why.
- A proposed negative would block a term that has converted: drop it, and
  report the near miss so the owner sees the reasoning.
- Brand terms mixed with generic in one ad group: report it as a structural
  finding rather than proposing negatives that paper over it.

## Completion criteria

Negative proposals that survive the "what else does this block" test, match
type recommendations tied to actual conversion volume, and a structure that
maps intent to landing page.

## Example

```yaml
status: partial
account_reference: google:acct-primary
snapshot_ids: [snap-2026-08-27-google-search-terms-01]
window: '2026-07-28 to 2026-08-26, America/Toronto'
terms_analysed: 5000
truncated: true
intent_breakdown:
  buying: 1,842 terms, 4,120.11 CAD, 96 conversions
  researching: 611 terms, 780.22 CAD, 3 conversions
  job_seeking: 88 terms, 402.90 CAD, 0 conversions
  competitor_brand: 34 terms, 180.44 CAD, 2 conversions
  irrelevant: 402 terms, 600.11 CAD, 0 conversions
wasted_spend: >-
  About 1,003 CAD across job-seeking and irrelevant classes in 30 days, from a
  truncated report, so the true figure is at least this.
negative_proposals:
  - term: salary
    match_type: phrase
    level: account
    evidence: 31 terms containing "salary", 212.40 CAD, 0 conversions, 0 in any window.
    blocks_also: >-
      Nothing in this account's history. No converting term contains "salary".
    confidence: high
  - term: jobs
    match_type: phrase
    level: account
    evidence: 44 terms containing "jobs", 190.50 CAD, 0 conversions.
    blocks_also: >-
      "emergency plumbing jobs near me" appears twice with 1 conversion. Phrase
      match on "jobs" would block it. Recommend exact-match negatives on the
      specific job-seeking terms instead, listed in the change set.
    confidence: medium
  - term: free
    match_type: phrase
    level: campaign
    evidence: 19 terms containing "free", 288.10 CAD, 0 conversions.
    blocks_also: >-
      "free estimate" and "free quote" converted 6 times for 511 CAD of
      revenue. This proposal is withdrawn. Use exact negatives on the 11 terms
      that are genuinely non-commercial.
    confidence: high
keyword_proposals:
  - Add "emergency plumber [neighbourhood]" exact for the four neighbourhoods
    that produced 38% of conversions at below-average cost.
match_type_assessment: >-
  Currently 80% broad match with 99 conversions in 30 days. That is enough
  signal for broad to function, but conversion tracking is currently
  double-counting, so the signal is not trustworthy.
broad_match_recommendation: >-
  Do not expand broad match. Not because broad is wrong here, but because the
  duplicate conversion action means Smart Bidding is optimising toward an
  inflated signal. Revisit 14 days after the tracking fix.
quality_score_findings:
  - >-
    Landing-page experience is below average on 6 of 9 keywords, all pointing
    at the generic homepage rather than a service page. Owner is Marketing for
    the page content, Developer for the build.
structure_proposal: >-
  Split the single ad group into three by service type, matching the three
  landing pages that already exist.
expected_effect: >-
  Removing the two safe negative sets recovers roughly 400 CAD per month with
  high confidence. The "free" proposal is withdrawn, which would have cost
  about 511 CAD of revenue had it been applied without checking.
approval_required: true
```

**Note to the owner:** the "free" negative is the one worth pausing on. It is
the recommendation almost every tool would make, and in your account it would
have blocked "free estimate", which is your second-best converting query.
This is why negatives get checked against real terms rather than applied from
a list.
