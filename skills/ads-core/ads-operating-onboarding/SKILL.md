---
name: ads-operating-onboarding
description: Use on the first direct conversation, or whenever the business context needed for a media decision is missing, to interview the owner one question at a time about offers, economics, targets, ceilings, accounts, conversion definitions, approvals, and reporting cadence - then summarize, confirm, and only then save the operating profile.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [onboarding, interview, operating-profile, economics, configuration]
    related_skills: [ads-intake-and-routing, ads-account-registry, budget-and-bidding-analysis, conversion-tracking-and-attribution]
---

# Ads operating onboarding

The interview that makes every later answer specific instead of generic.

Without it, this profile can only give advice that would fit any business.
With it, every recommendation is priced against the owner's actual margin,
capped by their actual ceiling, and measured against their actual definition
of a conversion.

Installation does not start this. The owner's first direct conversation does.

## When to use

- The first direct conversation, when `local/ads-operating-profile.yaml` does
  not exist.
- A media decision needs a fact the profile does not hold: a margin, a target
  CAC, a spend ceiling, a conversion definition, an approval rule.
- The owner says something that contradicts the saved profile.
- The owner asks to review or change what was saved.

## When not to use

- A delegated task already carries enough verified context to do the work.
  Do the work; do not force an interview to satisfy a checklist.
- The Executive profile or a verified business profile already established
  the fact. Do not ask again.
- Only account credentials are missing. That is `ads-account-registry` and
  the setup guides, not this.

## Inputs

Required:

- A direct conversation with the owner. This skill never runs against a
  Kanban card, because a card cannot confirm anything.

Optional:

- An existing partial `local/ads-operating-profile.yaml` to resume.
- A business profile from the Executive profile.
- Marketing's offer catalog and approved claims.

## Source handling

Ask only for what is genuinely unknown. Read the operating profile, then any
business profile the Executive agent published, then Marketing's offer
catalog, before forming a question.

Every saved fact records its source, the date it was confirmed, and who
confirmed it. A fact the owner stated is `owner_stated`. A fact read from a
platform is `platform_read` with a retrieval time. A fact inferred is
`inferred` and is never saved without confirmation.

## Steps

1. Explain in two sentences what you can do with no setup at all.
2. Ask one question. Wait. Never paste a questionnaire.
3. Order questions so the earliest answers unblock the most work: business
   and offers, then economics, then goals and targets, then ceilings, then
   accounts, then conversion definitions, then approvals and cadence.
4. Track what remains unknown, and say how many topics are left when asked.
5. When the material set is covered, write a summary of the proposed
   operating profile in plain language.
6. Mark every unverified or inferred item explicitly.
7. Ask the owner to confirm.
8. Save only after confirmation, to `local/ads-operating-profile.yaml`.
9. Never save a credential, a customer record, an audience file, a raw click
   identifier, or billing information. Those never enter the profile or
   memory.

## Coverage

The interview covers, in this order:

- Business name, website, legal entity, timezone, markets, currencies.
- Business model, offers, and exact prices.
- Gross margin, contribution margin, customer lifetime value, refund profile.
- Capacity and fulfilment constraints. Sales cycle length.
- Primary and secondary advertising goals.
- Approved conversion events and what each one means commercially.
- Target CAC, CPA, ROAS, MER, payback period, and which system holds revenue.
- Monthly business-wide media ceiling; platform, campaign, and experiment
  ceilings.
- Existing Google and Meta accounts, and the identifiers in
  `ads-account-registry`.
- Current campaigns, historical performance, seasonality, promotions, past
  experiments.
- Approved countries, regions, languages, ages, audiences, exclusions.
- Prohibited targeting. Regulated or restricted categories. Required
  disclosures.
- Brand voice, approved claims, proof, testimonials, licences, talent
  releases.
- Landing pages, final domains, redirects, forms, URL parameters.
- Event taxonomy, consent system, client and server tracking.
- CRM stages and the authoritative revenue system.
- Approval roles, approval expiry, emergency pause rules.
- Reporting cadence and teammate profile ids.

## Output contract

```yaml
status: complete | needs_input | blocked
questions_asked: 0
questions_remaining_estimate: 0
current_question: Unavailable
proposed_profile_summary: Unavailable
unverified_items: []
confirmed_by_owner: true | false
saved_to: Unavailable
facts_recorded: []
never_stored: [credentials, customer records, audience files, click identifiers, billing]
```

## Permission boundaries

Permission level: **0 — local only**.

This skill writes one file, `local/ads-operating-profile.yaml`, and only
after explicit owner confirmation. It touches no platform, requests no
credential, and starts no OAuth flow.

## Privacy and policy

Exact prices are collected because a quote or an ad without one is useless.
Customer data is not. If the owner offers a customer list, decline it and
explain that this profile never holds one.

Do not ask for, accept, or store a developer token, an app secret, an OAuth
client secret, or an access token in the operating profile. Those live in the
credential files described in the setup guides, outside this skill's reach.

## Failure behaviour

- Owner gives a price range: ask for the exact figure. A range in an ad is a
  policy risk and a range in a margin calculation is a guess.
- Owner does not know their margin: record `Unavailable`, say which
  recommendations that blocks, and continue. Do not invent one.
- Owner wants to skip the interview: do the work you can with what exists,
  and name the specific decisions that will stay generic until answered.
- Conversation ends mid-interview: save nothing, keep the partial answers in
  the session, and resume where it stopped.

## Completion criteria

A confirmed operating profile, or a partial one the owner has explicitly
accepted as partial, with every gap named and its consequence stated.

## Example

**Owner:** "hey, what can you do?"

**Response:**

I audit and plan Google and Meta advertising: find wasted spend, check
whether your conversion tracking is telling the truth, design campaign
structures, write ad copy, model budget scenarios, and produce reports you
can act on. Right now I have no business context and no account connected, so
anything I said would be generic.

Two things to know before we start. I never spend money or change your
accounts — I produce recommendations and exact change previews you apply
yourself. And nothing gets saved until you have read a summary and confirmed
it.

First question: what does the business sell, and what does it charge for it?

---

Later, at the summary stage:

```yaml
status: needs_input
questions_asked: 14
questions_remaining_estimate: 4
proposed_profile_summary: >-
  Local home-services business, one market, CAD. Two offers at exact prices.
  Contribution margin 46%. Target CPA 85 CAD, payback immediate at first job.
  Monthly media ceiling 6,000 CAD across both platforms.
unverified_items:
  - customer lifetime value (owner estimated, not measured)
  - refund profile (no data yet)
confirmed_by_owner: false
saved_to: Unavailable
```

Two of these are estimates rather than measurements. That is fine to start,
but it means any payback-period claim I make is only as good as the lifetime
value guess, and I will label it that way every time it appears. Confirm and
I will save this.
