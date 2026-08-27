---
name: ads-change-set-builder
description: Use to express any proposed platform modification as a structured change set with before and after values, the evidence and reason for each operation, projected spend effect, reversibility, an explicit rollback operation, dependencies, snapshot and watermark references, spend ceilings, and the approval that would be required to apply it.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [change-set, before-after, rollback, operations, spend-effect, dependencies]
    related_skills: [ads-change-set-validator, campaign-build-preview, budget-and-bidding-analysis, guarded-platform-execution, mutation-reconciliation]
---

# Ads change set builder

Every proposed modification becomes a document before it becomes a decision.

The document exists so the owner can see exactly what would change, from
what, to what, why, what it might cost, and how to undo it. A recommendation
without those five things is an opinion.

## When to use

- An audit or analysis produced a recommendation that would touch a platform.
- The owner asks what a change would look like.
- Preparing work for a human to apply in the interface.
- Recording what was changed manually, so reconciliation has a reference.

## When not to use

- To create new campaign structure from a plan. Use
  `campaign-build-preview`.
- To validate the change set. That is `ads-change-set-validator`, deliberately
  a separate skill so the check is not performed by the author.
- To apply anything. Nothing here applies.

## Inputs

Required:

- The recommendation and the evidence behind it.
- A current snapshot of every object that would change.
- The account reference, currency, and timezone.
- The spend ceilings that constrain it.

Optional:

- The change history watermark, to detect drift since the snapshot.
- Prior related change sets.

## Source handling

Before values come from a snapshot, not from memory or from what a previous
change set said. The snapshot id and its retrieval time are recorded, because
a change set built on stale state is a change set that would overwrite
someone else's work.

Every operation records the evidence that justifies it. An operation whose
reason is "best practice" is not admissible.

Decimal arithmetic for all money. Values appear in both human-readable
currency and API units.

## Steps

1. Read the current state of every object that would change.
2. Record the snapshot id, retrieval time, and change-history watermark.
3. Express each modification as one operation with a single field change
   where possible.
4. Record before and after for every field, in both unit forms.
5. Record the reason and the specific evidence.
6. Project the spend effect of each operation, and of the set as a whole.
7. Mark each operation reversible or not, and write the rollback operation
   for every reversible one.
8. Record dependencies and the order operations must be applied in.
9. Run the policy, privacy, tracking, and destination checks.
10. Record the stale-state check.
11. State the maximum total and daily spend the set could cause.
12. State that approval is required and what it would have to bind.

## Output contract

```yaml
change_set_id: Unavailable
business_tenant: Unavailable
platform: Unavailable
api_version: Unavailable
manager_or_business_id: Unavailable
account_id: Unavailable
account_currency: Unavailable
account_timezone: Unavailable
snapshot_id: Unavailable
snapshot_retrieved_at: Unavailable
change_history_watermark: Unavailable
dry_run: true
operations:
  - operation_id: Unavailable
    object_type: Unavailable
    object_id: Unavailable
    field: Unavailable
    before: Unavailable
    after: Unavailable
    before_api_units: Unavailable
    after_api_units: Unavailable
    reason: Unavailable
    evidence: Unavailable
    projected_spend_effect: Unavailable
    reversible: true | false
    rollback_operation: Unavailable
    dependencies: []
policy_checks: []
privacy_checks: []
tracking_checks: []
destination_checks: []
stale_state_check: Unavailable
maximum_total_spend: Unavailable
maximum_daily_spend: Unavailable
approval_required: true
application_method: manual, by a human in the platform interface
```

## Permission boundaries

Permission level: **2 — local plans and previews**.

`dry_run` is always true. This distribution has no execution path. The change
set is a document the owner reads and applies themselves, or a payload a
future release with a verified action broker could execute under an approval
bound to its hash.

## Privacy and policy

No operation may include a customer list, an audience upload, an offline
conversion feed, a billing change, an access change, or a deletion. Those are
outside this version entirely and a change set proposing one is rejected by
the validator.

Change sets contain account identifiers and spend figures. They stay local
and are referenced by id in any team handoff, never pasted into one.

## Failure behaviour

- No current snapshot: `blocked`. A change set without a before is a guess.
- Snapshot older than the change-history watermark suggests: rebuild it.
- An operation cannot be expressed as a single field change: split it, or
  record explicitly why it cannot be split and what that means for rollback.
- An operation is irreversible: mark it, state what cannot be undone, and
  raise the approval bar in the output.
- Projected spend effect unknown: say `Unavailable`, never zero. Unknown
  spend effect is itself a reason to hesitate.
- Set would breach a ceiling: `blocked`, naming the ceiling and the amount.

## Completion criteria

A set an owner could apply by hand without ambiguity, and undo the same way,
with every operation justified by evidence and its spend effect stated.

## Example

```yaml
change_set_id: cs-2026-08-27-google-negatives-01
business_tenant: tenant-a
platform: google_ads
api_version: v25
manager_or_business_id: '9876543210'
account_id: '1234567890'
account_currency: CAD
account_timezone: America/Toronto
snapshot_id: snap-2026-08-27-google-search-terms-01
snapshot_retrieved_at: '2026-08-27T14:12:44Z'
change_history_watermark: '2026-08-27T13:58:00Z'
dry_run: true
operations:
  - operation_id: op-01
    object_type: campaign_criterion
    object_id: 'campaigns/2233445566 (new negative keyword)'
    field: negative_keyword
    before: absent
    after: 'phrase match: salary'
    before_api_units: none
    after_api_units: "{keyword: {text: 'salary', match_type: PHRASE}, negative: true}"
    reason: Job-seeking queries consume budget and never convert.
    evidence: >-
      31 terms containing "salary" in the last 30 days, 212.40 CAD, zero
      conversions in any window examined.
    projected_spend_effect: Saves approximately 212 CAD per 30 days.
    reversible: true
    rollback_operation: Remove the negative keyword criterion from campaign 2233445566.
    dependencies: []
  - operation_id: op-02
    object_type: campaign_criterion
    object_id: 'campaigns/2233445566 (new negative keyword)'
    field: negative_keyword
    before: absent
    after: 'exact match: plumber salary toronto'
    before_api_units: none
    after_api_units: "{keyword: {text: 'plumber salary toronto', match_type: EXACT}, negative: true}"
    reason: >-
      Specific job-seeking query. Added as exact rather than folding into a
      broader phrase negative that would catch converting terms.
    evidence: 14 clicks, 61.20 CAD, zero conversions.
    projected_spend_effect: Saves approximately 61 CAD per 30 days.
    reversible: true
    rollback_operation: Remove the negative keyword criterion.
    dependencies: []
policy_checks: [no policy implication; negative keywords restrict, they do not claim]
privacy_checks: [no customer data; search terms not exported into this document]
tracking_checks: [none affected]
destination_checks: [none affected]
stale_state_check: >-
  Change history shows no modification to campaign 2233445566 since
  2026-08-27T13:58:00Z, which precedes the snapshot. State is current as of
  build time and must be re-checked immediately before application.
maximum_total_spend: >-
  Zero additional. This set can only reduce spend; it adds no budget and
  raises no bid.
maximum_daily_spend: Unchanged at 82.00 CAD.
approval_required: true
application_method: manual, by a human in the platform interface
```

**Note to the owner:** the `phrase: free` negative that appeared in the audit
is deliberately not in this set. It would have blocked "free estimate", which
converted six times. That is why change sets get built from search-term
evidence rather than from the recommendation list.
