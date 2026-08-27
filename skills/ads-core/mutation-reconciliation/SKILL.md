---
name: mutation-reconciliation
description: Use after a change was applied by hand to verify what actually happened - re-reading destination state, comparing every field against the approved change set, checking policy and review status and delivery separately, and reporting partial, drifted, or ambiguous outcomes rather than assuming the change landed as intended.
version: 1.1.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [reconciliation, read-back, drift, partial-failure, verification, post-change]
    related_skills: [ads-change-set-builder, ads-change-set-validator, ads-source-snapshot, ads-incident-response, guarded-platform-execution]
---

# Mutation reconciliation

Somebody changed something. This finds out what actually changed.

A change applied by hand in a platform interface is not self-verifying. Fields
get missed, a value gets typed into the wrong row, an object gets edited in a
different account, and the person who applied it believes it went in
correctly because they saw a confirmation.

## When to use

- The owner applied a change set by hand and says it is done.
- After any manual account change, whether or not it came from a change set.
- When results moved and a change is the suspected cause.
- Periodically on high-value objects, to detect changes nobody reported.

## When not to use

- Before a change was applied. Use a snapshot.
- To apply or correct a change. This version applies nothing, including
  corrections.
- For general auditing. Use the platform audit skills.

## Inputs

Required:

- The change set that was supposed to be applied, or a description of the
  intended change.
- The account reference.
- A pre-change snapshot, where one exists.

Optional:

- The time the change was applied.
- Change history for the window.

## Source handling

Destination state is read fresh. The reconciliation never trusts what the
change set said would happen, and never trusts a report that the change was
made.

Three things are read separately and never conflated:

- **Configured state.** What the object's fields now say.
- **Policy and review state.** Whether it is approved, limited, or
  disapproved.
- **Delivery state.** Whether it is actually serving and spending.

A campaign can be correctly configured, policy-approved, and not delivering.
Each is a separate question with a separate answer.

## Steps

1. Read the current state of every object the change set referenced.
2. Compare every approved field against its `after` value.
3. Record matches, mismatches, and fields that were not changed at all.
4. Look for changes outside the change set: fields that moved which nobody
   approved.
5. Read change history for the window and identify who or what made each
   change.
6. Query policy and review status separately.
7. Query delivery and spend evidence separately.
8. Classify the outcome.
9. For anything ambiguous, say it is ambiguous and name what would resolve
   it.

## Outcome classification

- `confirmed` — every approved field matches, nothing else moved.
- `partial` — some operations landed, others did not.
- `drifted` — fields changed that were not in the change set.
- `wrong_target` — a change landed on an object or account that was not
  approved. Highest severity.
- `not_applied` — nothing changed.
- `ambiguous` — state cannot be read well enough to say.

## Output contract

```yaml
status: complete | partial | blocked
change_set_id: Unavailable
account_reference: Unavailable
read_back_at: Unavailable
outcome: confirmed | partial | drifted | wrong_target | not_applied | ambiguous
operations_checked: 0
operations_confirmed: 0
operations_not_applied: []
field_mismatches: []
unapproved_changes_detected: []
change_history_findings: []
configured_state: Unavailable
policy_review_state: Unavailable
delivery_state: delivery_unconfirmed | serving_confirmed | not_serving
spend_observed: Unavailable
ambiguities: []
recommended_next_step: Unavailable
```

## Permission boundaries

Permission level: **1 — bounded reads**.

Reconciliation reads. It does not correct, revert, or retry. If a change
landed wrongly, the correction is a new change set and a human applies it.

Never retry an ambiguous spend-affecting action. Read first, decide second,
and let a human act.

## Privacy and policy

Reconciliation reads object configuration and delivery metrics. It does not
read audience membership, customer lists, or billing records, and it never
reports an identifier.

## Failure behaviour

- Object not found: `ambiguous`, not `not_applied`. It may have been renamed,
  moved, or removed.
- Wrong account touched: `wrong_target`, highest severity, and route to
  `ads-incident-response` immediately.
- Some fields match and others do not: `partial`, listing both sets
  explicitly. Never round a partial to a success.
- State unreadable at the connected role: `ambiguous`, naming the field.
- Delivery cannot be confirmed: `delivery_unconfirmed`. Enabled is not
  serving, and configured is not spending.
- Unapproved changes found: report them with the change-history evidence.
  Somebody else is working in this account.

## Completion criteria

An honest statement of what is now true in the account, with configured,
policy, and delivery state answered separately, and every ambiguity named.

## Example

```yaml
status: complete
change_set_id: cs-2026-08-27-google-negatives-01
account_reference: google:acct-primary
read_back_at: '2026-08-28T09:40:12Z'
outcome: partial
operations_checked: 2
operations_confirmed: 1
operations_not_applied:
  - >-
    op-02: the exact-match negative "plumber salary toronto" is not present on
    campaign 2233445566. Nothing matching it exists at any level.
field_mismatches:
  - >-
    op-01 was applied, but at ad-group level on 'Emergency — Burst Pipe'
    rather than at campaign level as approved. The keyword text and match type
    are correct. The scope is narrower than intended, so the other two ad
    groups are still spending on "salary" queries.
unapproved_changes_detected:
  - >-
    The campaign daily budget changed from 82.00 to 95.00 CAD at
    2026-08-27T18:22:00Z. This was not in any change set.
change_history_findings:
  - >-
    The budget change was made by a user account that is not the connected
    read-only credential. Someone with write access edited this account
    yesterday evening.
configured_state: >-
  One of two approved negatives present, at the wrong level. Budget 95.00 CAD.
policy_review_state: No policy issues on any campaign in this account.
delivery_state: serving_confirmed
spend_observed: 91.40 CAD on 2026-08-27, consistent with the raised budget.
ambiguities: []
recommended_next_step: >-
  Two separate things. Move the "salary" negative to campaign level and add
  the missing exact negative — that is a small new change set. Separately, ask
  who raised the budget to 95 CAD last night, because a second person with
  write access is working in this account and no reconciliation is meaningful
  if changes arrive from outside it.
```

**Note to the owner:** the interesting finding here is not the negative
keyword. It is that your budget went up 13 CAD a day and nobody told me.
