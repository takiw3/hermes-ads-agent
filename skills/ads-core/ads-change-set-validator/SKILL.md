---
name: ads-change-set-validator
description: Use as an independent check on a built change set before it reaches the owner - verifying schema, unit and currency correctness, decimal-shift and zero-decimal errors, daily versus lifetime confusion, shared budget blast radius, ceiling breaches, forbidden operation types, rollback completeness, stale state, and the exact approval binding that would be required.
version: 1.1.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [validation, unit-errors, blast-radius, ceilings, forbidden-operations, rollback-completeness]
    related_skills: [ads-change-set-builder, guarded-platform-execution, budget-and-bidding-analysis, policy-and-privacy-preflight]
---

# Ads change set validator

The second pair of eyes, deliberately separate from the builder.

A change set is checked by something that did not write it, because the
errors that matter most — a decimal in the wrong place, a lifetime budget
treated as daily — are exactly the ones an author reads past.

## When to use

- Always, before a change set is presented to the owner.
- Before any approval is requested.
- After a change set is edited, including a small edit. Especially then.
- When reviewing a change set someone else produced.

## When not to use

- To build or repair a change set. Return it to the builder.
- To approve. Validation is not approval, and passing validation grants
  nothing.

## Inputs

Required:

- The change set.
- The account's currency, timezone, and platform minimums.
- The owner's ceilings: daily, monthly, campaign, experiment, business-wide.
- The current snapshot and change-history watermark.

Optional:

- Shared budget membership.
- Prior applied change sets, for conflict detection.

## Source handling

The validator re-reads current state rather than trusting the change set's
recorded before values. Drift between them is the highest-severity finding
available, because applying against drifted state overwrites work nobody
reviewed.

Every monetary comparison is done in decimal, in both unit forms
independently. If human-readable and API units disagree, that is a unit
error, not a rounding difference.

## Steps

1. Validate the change set against `schemas/change-set.schema.json`.
2. Re-read the current state of every referenced object.
3. Compare it against each operation's `before`. Any mismatch is drift.
4. Check every monetary value in both forms and confirm they agree.
5. Check for decimal shift: a value 10, 100, or 1000 times its neighbours or
   its own history is flagged even if internally consistent.
6. Check zero-decimal currencies are handled correctly.
7. Check daily against lifetime budget semantics, and that lifetime budgets
   carry an end time.
8. Check that campaign and ad-set budgets are not both set on Meta.
9. Compute the shared-budget blast radius: every campaign whose spend could
   move.
10. Check every ceiling.
11. Check for forbidden operation types.
12. Check rollback completeness: every reversible operation has a rollback,
    and every irreversible one is flagged.
13. Check dependency ordering.
14. State the exact approval binding that would be required.

## Forbidden operations

Rejected outright in this version, regardless of approval:

Billing and payment changes; account role or access changes; business
ownership changes; app or OAuth administration; account linking; account
creation; permanent deletion of anything; Pixel or dataset deletion; catalog
ownership changes; Page ownership changes; domain ownership changes; customer
list uploads; offline conversion uploads; audience exports; automated policy
appeals; account spend-cap changes; unlimited-spend sentinels; anything
described as circumventing enforcement.

## Output contract

```yaml
status: pass | fail
change_set_id: Unavailable
schema_valid: true | false
schema_errors: []
drift_detected: true | false
drift_details: []
unit_consistency: pass | fail
unit_errors: []
decimal_shift_suspected: true | false
zero_decimal_currency_handled: true | false | not_applicable
budget_semantics: pass | fail
lifetime_budget_has_end_time: true | false | not_applicable
campaign_and_adset_budget_conflict: true | false | not_applicable
shared_budget_blast_radius: []
ceiling_checks: {}
ceiling_breaches: []
forbidden_operations: []
rollback_complete: true | false
irreversible_operations: []
dependency_order_valid: true | false
required_approval_binding: {}
blocking_issues: []
```

## Permission boundaries

Permission level: **2 — local plans and previews**.

The validator reads and judges. It never edits a change set to make it pass,
never applies anything, and never approves. A passing validation means the
document is internally sound, not that the change is a good idea.

## Privacy and policy

The validator confirms that no operation carries customer data, an audience
membership, an identifier, or a raw export. Any that does fails immediately
and is not returned to the builder with the data attached.

## Failure behaviour

- Schema invalid: `fail`, with the exact schema errors.
- Drift detected: `fail`. This is not overridable. Rebuild from a fresh
  snapshot.
- Unit forms disagree: `fail`. Never resolve it by picking one.
- Decimal shift suspected: `fail`, even if the value might be intended. A
  human confirms it.
- Ceiling breach: `fail`, naming the ceiling and the overage.
- Forbidden operation present: `fail`, and say the operation type is disabled
  in this version rather than that approval is needed.
- Rollback missing on a reversible operation: `fail`.
- Snapshot older than 24 hours for a spend-affecting set: `fail`, and require
  a refresh.

## Completion criteria

A verdict a person can rely on without re-deriving the arithmetic, where
every failure names the exact field and the exact reason.

## Example

```yaml
status: fail
change_set_id: cs-2026-08-27-google-budget-02
schema_valid: true
schema_errors: []
drift_detected: false
drift_details: []
unit_consistency: fail
unit_errors:
  - >-
    op-01 sets budget to "120.00 CAD" with amount_micros 1200000000. 120.00 CAD
    is 120000000 micros. The API value is ten times the human-readable one, so
    applying this set would set a daily budget of 1,200 CAD rather than 120.
decimal_shift_suspected: true
zero_decimal_currency_handled: not_applicable
budget_semantics: pass
lifetime_budget_has_end_time: not_applicable
campaign_and_adset_budget_conflict: not_applicable
shared_budget_blast_radius:
  - >-
    Budget 55667788 is explicitly shared across 4 campaigns, not the 1 named
    in this change set. Raising it moves spend on all four. The change set
    describes the effect as affecting one campaign, which is wrong.
ceiling_checks:
  daily_configured: 82.00 CAD
  daily_proposed: 120.00 CAD stated, 1,200.00 CAD in API units
  monthly_business_wide: 6,000 CAD
ceiling_breaches:
  - >-
    At the API value, monthly spend on this campaign alone would reach about
    36,480 CAD, against a business-wide ceiling of 6,000 CAD. Breach factor
    about 6x.
forbidden_operations: []
rollback_complete: true
irreversible_operations: []
dependency_order_valid: true
required_approval_binding:
  would_bind: [account_id, object_ids, budget_values, maximum_daily_spend, change_set_hash]
  note: Not requested. This set does not reach an owner in its current state.
blocking_issues:
  - >-
    Ten-times decimal error between the stated and API budget values. This is
    the failure this check exists for: the set reads correctly to a human and
    would spend ten times the intended amount.
  - >-
    Shared budget affects four campaigns, not one. The projected spend effect
    in the change set is understated by roughly four times on top of the
    decimal error.
```

**Note:** this change set was not shown to the owner. Two independent errors
compound here — a ten-times unit error and a four-campaign blast radius
described as one — and either alone would have been expensive.
