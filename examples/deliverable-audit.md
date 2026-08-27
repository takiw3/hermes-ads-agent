# Deliverable: an audit finding

Synthetic. Shows the shape of a finding and the lead line that goes with it.

---

```yaml
check_id: GA-WASTE-001
registry_version: '1.0.0'
platform: google_ads
status: fail
severity: high
evidence: >-
  41 search terms with 3 or more clicks and zero conversions consumed 1,183.44
  CAD in the 30 days to 2026-08-26. 22 of them contain "free", "diy", or
  "salary".
source: snap-2026-08-27-google-search-terms-01
business_effect: >-
  Roughly 1,180 CAD of 30-day spend, about 19% of the account, on queries that
  do not describe a buyer.
confidence: medium
recommended_action: >-
  Add "salary" as a phrase-match negative at account level. Review the
  remaining terms individually; several are ambiguous and one proposed
  negative has been withdrawn.
action_owner: ads
estimated_effort: about an hour
approval_required: true
policy_reference: Unavailable
checked_at: '2026-08-27T14:15:00Z'
expires_at: '2026-09-26T14:15:00Z'
```

## The withdrawn proposal

The audit initially proposed `free` as a phrase-match negative. 19 terms
containing "free" consumed 288.10 CAD with zero conversions, which reads as an
obvious win.

Checking against the actual term list withdrew it. "free estimate" and "free
quote" converted 8 times between them, for about 511 CAD of attributed
revenue. A phrase negative on "free" would have blocked both.

The replacement is exact-match negatives on the 11 terms that are genuinely
non-commercial, which recovers less and costs nothing.

This is the reason negative keywords are checked against real search terms
rather than applied from a recommendation list. The obvious call would have
cost more than it saved.

## Measurement caveat that travels with it

```yaml
measurement_confidence: >-
  Low until GA-CONV-004 is fixed. Every cost-per-conversion figure in this
  audit is approximately double-counted, including the ones used to judge
  which terms are wasteful.
```

A term with zero conversions is still zero after the correction, so the waste
finding survives. A term with two conversions might really have one, which is
why the ambiguous cases are left to human judgement rather than batched.

## Lead line for the owner

Fix the duplicate conversion tag before touching anything else. Every
performance number in this account is currently telling you leads cost half
what they actually cost, and the bidding is acting on it.

Then the negatives, which are worth about 400 CAD a month with the "free"
proposal removed.
