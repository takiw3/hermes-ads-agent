---
name: cross-team-ads-handoffs
description: Use to pass work to the Executive, Marketing, Sales, Customer Support, or Developer profile with the right level of detail and no sensitive payload - producing an opaque-reference handoff that states what is needed, why, what evidence supports it, what is blocked without it, and when it is needed by.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [handoffs, team-routing, redaction, opaque-references, ownership, kanban]
    related_skills: [ads-intake-and-routing, conversion-tracking-and-attribution, landing-page-message-match, ad-copy-drafting, cross-platform-ads-audit]
---

# Cross-team ads handoffs

Most paid-media findings are not fixed by the paid-media function. A duplicate
tag is Developer's. An unsupported claim is Marketing's. A lead-quality
question is Sales'. A ceiling decision is the Executive's.

This skill hands them over properly, without leaking anything into a shared
board.

## When to use

- A finding's fix belongs to another profile.
- A decision requires authority this profile does not have.
- Evidence is needed that another profile owns.
- Escalating a blocked task.

## When not to use

- The work is this profile's own. Do it.
- To grant authority. A handoff requests; it never approves.
- To move a decision that is genuinely the owner's onto another agent.

## Ownership map

- **Executive or Chief of Staff** — business priorities, total media budget,
  platform and campaign spend ceilings, target CAC, CPA, ROAS, MER, margin
  and payback requirements, launch authority, risk acceptance, regulated
  market decisions, exceptions and emergency controls.
- **Marketing** — positioning, brand voice, offer truth, exact prices,
  approved claims and proof, campaign themes, source creative, landing-page
  messaging, content and talent rights.
- **Sales** — lead-quality definitions, pipeline stages, opportunity
  outcomes, won and lost reasons, downstream revenue context, offline sales
  result definitions.
- **Customer Support** — complaint patterns, customer confusion, expectation
  gaps, refund reasons, customer harm or service problems caused by ad
  messaging.
- **Developer** — Google tags, Meta Pixel, Conversions API implementation,
  server-side event code, consent signals, event ids and deduplication,
  product feeds, CRM and platform APIs, landing-page code, technical fixes
  and deployment.
- **Ads** — everything else in this profile's scope.

Teammate profile ids are configurable. Read them from the operating profile
rather than assuming every installation uses the same aliases.

## Inputs

Required:

- The finding or request.
- The evidence, by reference.
- Which profile owns it.
- What is blocked without it.

Optional:

- A deadline.
- The snapshot or change set id supporting the request.

## Source handling

Handoffs use opaque references. The receiving profile can ask for detail
through a direct channel; the board carries pointers.

Never place in a handoff: credentials, customer lists, click identifiers,
personal data, billing details, audience members, full search-term exports,
private creative source files, or raw CRM records.

Account identifiers appear as references such as `google:acct-primary`, not
as raw customer ids.

## Steps

1. Identify the owning profile from the map and the configured ids.
2. State what is needed in one sentence.
3. State why, with the business consequence.
4. Attach evidence by reference.
5. State what is blocked and what it costs to stay blocked.
6. Set a deadline if one genuinely exists.
7. Redact: check the payload against the never-place list.
8. Record the handoff locally.
9. If the team transport is unavailable, write the local artifact and say
   delivery is unconfirmed.

## Output contract

```yaml
status: complete | needs_input | blocked | escalated
handoff_id: Unavailable
to_profile: Unavailable
from_profile: ads
task_id: Unavailable
business_tenant: Unavailable
request: Unavailable
why: Unavailable
business_consequence: Unavailable
evidence_references: []
account_references: []
blocked_work: []
cost_of_delay: Unavailable
deadline: Unavailable
data_classification: Unavailable
redaction_check: pass | fail
sensitive_payload_present: false
delivery_state: delivered | unconfirmed | local_only
next_action_owner: Unavailable
```

## Permission boundaries

Permission level: **0 — local only**, plus the team transport where it exists.

A handoff never carries an approval, never grants one, and never implies the
receiving profile may act without the owner. Another profile's acceptance of
a handoff is not the owner's approval for anything.

## Privacy and policy

The redaction check runs before delivery, and a failed check blocks it. This
is the control that keeps buyer data, identifiers, and credentials off a
shared board, and it fails closed.

Data classification is stated on every handoff so the receiving profile knows
how to treat it.

## Failure behaviour

- Owning profile unclear: ask the owner rather than guessing. A misrouted
  handoff usually sits unread.
- Teammate profile id not configured: use the default, say you did, and ask
  the owner to confirm the mapping.
- Redaction check fails: `blocked`. Never deliver a partially redacted
  payload.
- Transport unavailable: write the local artifact, set
  `delivery_state: unconfirmed`, and tell the owner it has not been
  delivered. Never report an undelivered handoff as delivered.
- Receiving profile claims it needs raw data: send it through a direct
  channel with the owner's knowledge, not through the board.

## Completion criteria

A handoff the receiving profile can act on without asking a question, that
carries no sensitive payload, and whose delivery state is stated honestly.

## Example

```yaml
status: complete
handoff_id: ho-2026-08-27-dev-01
to_profile: developer
from_profile: ads
task_id: task-4471
business_tenant: tenant-a
request: >-
  Remove the duplicate Google conversion action created 2026-07-14, and add a
  shared event_id to Meta server-side Purchase events.
why: >-
  Both platforms are counting conversions roughly twice. Google reports 412
  leads against 207 CRM submissions; Meta's server events carry a matching
  event_id only 8% of the time.
business_consequence: >-
  Reported cost per lead is about half the real figure on both platforms.
  Smart Bidding and Meta's delivery are optimising toward an inflated signal,
  so budget decisions made on current data are unsound. This blocks every
  bidding and budget recommendation until it is fixed.
evidence_references:
  - snap-2026-08-27-google-structure-01
  - snap-2026-08-27-meta-structure-01
  - audit finding GA-CONV-004
  - audit finding MA-TRACK-002
account_references: [google:acct-primary, meta:acct-primary]
blocked_work:
  - budget-and-bidding-analysis recommendations
  - the proposed spend increase in scenario modelling
  - any re-baselining of target CPA
cost_of_delay: >-
  About 2,500 CAD per month is being allocated on figures that are wrong by a
  factor of two. The spend is not necessarily wasted, but no one can currently
  tell.
deadline: '2026-09-03'
data_classification: internal, no customer data
redaction_check: pass
sensitive_payload_present: false
delivery_state: delivered
next_action_owner: developer
```
