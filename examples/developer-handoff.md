# Developer handoff: a tracking fix

Synthetic.

```yaml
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
  - GA-CONV-004
  - MA-TRACK-002
account_references: [google:acct-primary, meta:acct-primary]
blocked_work:
  - budget-and-bidding-analysis recommendations
  - the proposed spend increase in scenario modelling
  - any re-baselining of target CPA
cost_of_delay: >-
  About 2,500 CAD per month is being allocated on figures that are wrong by a
  factor of two. The spend is not necessarily wasted, but nobody can tell.
deadline: '2026-09-03'
data_classification: internal, no customer data
redaction_check: pass
sensitive_payload_present: false
delivery_state: delivered
next_action_owner: developer
```

## The brief that travels with it

1. Remove the duplicate Google conversion action created 2026-07-14, keeping
   the original from 2026-02-01. Confirm one fire per submission with the tag
   assistant on the live thank-you page.
2. Add a shared `event_id` to every Meta server-side Purchase event, matching
   the browser event's id, so deduplication can function.
3. Confirm whether the consent banner deployed on 2026-07-14 blocks either tag
   when consent is declined. Report the expected under-reporting. Do not change
   consent behaviour — declined consent producing fewer recorded conversions is
   correct, not a bug.
4. After deployment, allow 14 days of clean data before any bidding target is
   re-baselined.

## What is not in this handoff

The 5000-row search-term export that supports the wider audit. It stays local
and is referenced by snapshot id. Developer can ask for what they need through
a direct channel.
