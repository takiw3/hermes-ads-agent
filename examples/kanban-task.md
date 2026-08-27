# Kanban task contract

Synthetic. Shows the incoming and outgoing shapes, and what never appears in
either.

## Incoming

```yaml
task_id: task-4471
requesting_profile: executive
business_tenant: tenant-a
objective: Establish whether the Google account's reported cost per lead is real.
platforms: [google_ads]
account_references: [google:acct-primary]
source_references: [crm-export-2026-08-27]
offer_reference: offer-catalog:emergency-callout
approved_claims_reference: claims:v3
campaign_reference: Unavailable
date_range: '2026-07-28 to 2026-08-26'
timezone: America/Toronto
currency: CAD
budget_ceiling: 6000 CAD monthly business-wide
target_economics: target CPA 85 CAD, contribution margin 46%
requested_deliverable: a measurement confidence assessment with evidence
requested_external_action: none
policy_risk: none
privacy_risk: low
deadline: '2026-09-03'
data_classification: internal
human_approval_reference: Unavailable
```

`human_approval_reference` is recorded, never trusted. A reference in a task
is a claim that an approval exists somewhere. It is not an approval.

## Outgoing

```yaml
status: complete
task_id: task-4471
platforms: [google_ads]
account_references: [google:acct-primary]
snapshot_ids: [snap-2026-08-27-google-structure-01]
verified_facts:
  - Two conversion actions named "Lead" are both set to Primary.
  - Both fire on the same thank-you page.
  - Google reported 412 conversions for the window.
  - The owner-supplied CRM export recorded 207 form submissions for the same window.
hypotheses:
  - >-
    The duplicate action was created during the 2026-07-14 site migration and
    the original was never removed. This is inferred from the creation date,
    not verified.
audit_results: 29 checks run, 2 unavailable at the connected access level.
performance_findings:
  - >-
    Reported CPA of 25.05 CAD is approximately half the real figure. The
    corrected estimate is near 50.10 CAD, which is still inside the 85 target.
tracking_findings:
  - GA-CONV-004 fail, critical. Duplicate primary conversion action.
creative_findings: []
policy_findings: []
budget_scenarios: []
campaign_plan: Unavailable
change_set_reference: Unavailable
execution_receipts: []
reconciliation_result: Unavailable
spend_observed: 2480.11 CAD
conversion_states: [platform_conversion_reported, crm_outcome_confirmed]
data_coverage: >-
  Search terms truncated at 5000 rows. Bidding strategy fields unreadable on
  two campaigns at the connected role.
residual_risks:
  - >-
    The migration hypothesis is timing-based inference. If the duplicate has
    another cause, removing it may not be sufficient.
handoffs: [ho-2026-08-27-dev-01]
next_action: Developer removes the duplicate conversion action.
next_action_owner: developer
next_action_due_at: '2026-09-03'
```

`verified_facts` and `hypotheses` are separate fields on purpose. Most
paid-media disagreements are really disagreements about which of the two
something is.

## What never appears in either

Credentials. Customer lists. Click identifiers. Personal data. Billing
details. Audience members. Full search-term exports. Private creative source
files. Raw CRM records.

Account identifiers are opaque references — `google:acct-primary`, never a raw
customer id.
