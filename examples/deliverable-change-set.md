# Deliverable: a change set and its validation

Synthetic. The validator is deliberately a different skill from the builder,
because the errors that matter most are the ones an author reads past.

## The change set

```yaml
change_set_id: cs-2026-08-27-google-budget-02
platform: google_ads
api_version: v25
account_id: '1234567890'
account_currency: CAD
account_timezone: America/Toronto
snapshot_id: snap-2026-08-27-google-structure-01
snapshot_retrieved_at: '2026-08-27T14:12:44Z'
dry_run: true
operations:
  - operation_id: op-01
    object_type: campaign_budget
    object_id: '55667788'
    field: amount
    before: 82.00 CAD
    after: 120.00 CAD
    before_api_units: 82000000
    after_api_units: 1200000000
    reason: Corrected CPA leaves headroom against the 85 target.
    evidence: snap-2026-08-27-google-structure-01
    projected_spend_effect: About 1,140 CAD additional per month.
    reversible: true
    rollback_operation: Restore amount_micros to 82000000.
    dependencies: []
approval_required: true
application_method: manual, by a human in the platform interface
```

It reads correctly. A human scanning it sees 82 going to 120, which is a
sensible increase given the account's performance.

## The validation

```yaml
status: fail
change_set_id: cs-2026-08-27-google-budget-02
schema_valid: true
drift_detected: false
unit_consistency: fail
unit_errors:
  - >-
    op-01 sets budget to "120.00 CAD" with amount_micros 1200000000. 120.00 CAD
    is 120000000 micros. The API value is ten times the human-readable one, so
    applying this set would set a daily budget of 1,200 CAD rather than 120.
decimal_shift_suspected: true
shared_budget_blast_radius:
  - >-
    Budget 55667788 is explicitly shared across 4 campaigns, not the 1 implied
    by this change set. Raising it moves spend on all four.
ceiling_breaches:
  - >-
    At the API value, monthly spend on this budget alone would reach about
    36,480 CAD against a business-wide ceiling of 6,000 CAD. Breach factor
    about 6x.
forbidden_operations: []
rollback_complete: true
blocking_issues:
  - Ten-times decimal error between the stated and API budget values.
  - Shared budget affects four campaigns, not one.
```

## What happened next

The change set was not shown to the owner. It was returned to the builder,
rebuilt from the same snapshot with `after_api_units: 120000000`, and the
shared-budget membership was added to the projected spend effect.

Two independent errors compounded here. Either alone would have been
expensive; together they would have set a 1,200 CAD daily budget across four
campaigns against a 6,000 CAD monthly ceiling.

## What the owner eventually saw

The corrected set, plus a note that the budget is shared and the increase
affects four campaigns rather than one — which changed the decision, because
the owner had assumed it was isolated to the search campaign.
