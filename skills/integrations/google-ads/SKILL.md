---
name: google-ads
description: Use to check Google Ads connection state, run one bounded read-only GAQL query against an owner-allowlisted customer id, and record the provenance every downstream analysis needs. Handles OAuth status, developer-token access level, login-customer-id verification, role limits, pagination coverage, and truncation reporting. This is the only path to Google Ads data in this profile.
version: 1.1.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [google-ads, gaql, connection, bounded-read, provenance, integration]
    related_skills: [ads-account-registry, ads-source-snapshot, google-ads-audit, policy-and-privacy-preflight]
---

# Google Ads integration

The single door to Google Ads data. Nothing else in this profile opens a
socket to `googleads.googleapis.com`.

It does two things: report honestly whether Google Ads is connected, and run
one bounded read that carries its own provenance. It writes nothing, to
Google or anywhere else.

## When to use

- Before any Google analysis, to establish whether there is a connection at
  all.
- To run a specific GAQL query for an audit, diagnostic, or report.
- To re-read a resource for reconciliation after the owner applied a change
  by hand.
- To record the API version, developer-token access level, and account
  identity in a snapshot.

## When not to use

- To decide *what* to query. That belongs to the analysis skill, which passes
  a query here.
- To change anything. This integration has no mutation path; see
  `docs/mutation-and-rollback.md` for why version 1 ships read-only.
- To connect an account for the first time. Connection is an owner action
  documented in `docs/google-ads-setup.md`; this skill only reports and reads.
- For Meta data. Use the `meta-ads` integration.

## Inputs

Required for a read:

- A customer id that appears in the owner's allowlist.
- A GAQL `SELECT` query with an explicit field list.
- A date range, when the query touches a reporting resource.

Optional:

- `max_rows` and `page_size` bounds. Defaults are 5000 and 1000.
- A login customer id, when the account is reached through a manager. Read
  from owner configuration, never chosen at runtime.

## Source handling

`scripts/ads_google_common.py` is the only client. It enforces four things in
code, before a connection is opened:

1. The kill switch. If `local/kill-switch` exists, every call refuses.
2. The account allowlist. A customer id the owner has not listed is refused.
3. The endpoint allowlist. The only permitted POST targets are the GAQL read
   endpoints; anything containing `:mutate`, `:create`, `:update`, `:remove`,
   `:apply`, or `:upload` is refused by name.
4. Redaction. The developer token and OAuth tokens never enter a return
   value, an error string, or a log line. Only a `sha256:` fingerprint does.

Google Ads exposes one OAuth scope for reads and writes
(`https://www.googleapis.com/auth/adwords`); a read-only scope does not
exist. Read-only is therefore enforced twice: by the connected user holding
the Google Ads **Read-only** role, and by the endpoint allowlist above.
Neither is sufficient alone, and the report says so.

## Steps

1. Run `ads_google_setup.py --status --format json`. Stop if the status is
   `not_configured` and report the blocking reasons verbatim.
2. Confirm the target customer id is allowlisted.
3. Build the GAQL query with an explicit field list and date range.
4. Call `search()` with explicit `max_rows` and `page_size`.
5. Read `truncated` and `pagination_complete` from the result. If truncated,
   say so in the finding; never present a partial read as a complete one.
6. Record the provenance block: API version, customer id, login customer id,
   query, retrieval time, HTTP status, row count, and errors.
7. Return rows plus provenance. Do not interpret here.

## Output contract

```yaml
status: complete | needs_input | blocked | partial
platform: google_ads
api_version: v25
customer_id: Unavailable
login_customer_id: Unavailable
query: Unavailable
retrieved_at: Unavailable
http_status: Unavailable
row_count: 0
truncated: true | false
pagination_complete: true | false
developer_token_fingerprint: Unavailable
errors: []
rows: []
```

## Permission boundaries

Permission level: **1 — bounded reads**.

This integration cannot create, update, remove, enable, pause, upload, apply
a recommendation, or submit an appeal. Those code paths do not exist, which
is a stronger statement than a policy saying it must not.

A successful read proves the credential can read. It does not prove the
credential cannot write — that depends on the Google Ads user role, which the
report tells the owner to confirm in the interface.

## Privacy and policy

- Never retrieve customer-list contents or audience members.
- Never place a raw click identifier, GCLID, user identifier, or email in a
  report, a task card, or memory.
- Full search-term exports stay local; findings quote individual terms only
  where the term is the evidence.
- The developer token is never shipped, shared, proxied, or committed. A
  maintainer token is not distributed with this repository.
- A hosted, multi-customer deployment may trigger Google Ads API compliance
  and Required Minimum Functionality obligations. This distribution describes
  itself as a local or internal profile for that reason.

## Failure behaviour

- Not configured: return `blocked` with the exact blocking reasons. Never
  guess an account.
- Customer id not allowlisted: `blocked`. Do not offer to add it; that is an
  owner action.
- HTTP error: return `blocked` with the redacted error body and the HTTP
  status. Do not retry a read more than once.
- Truncated read: return `partial`, with `truncated: true` and the row count
  actually retrieved.
- Kill switch engaged: `blocked`, and say the kill switch is the reason.

## Completion criteria

Rows an analysis skill can use, attached to provenance complete enough that
the same query could be re-run a month later and the difference explained.

## Example

**Task:** the audit skill needs 30 days of campaign cost and conversions.

```yaml
status: complete
platform: google_ads
api_version: v25
customer_id: '1234567890'
login_customer_id: '9876543210'
query: >-
  SELECT campaign.id, campaign.name, campaign.status, metrics.cost_micros,
  metrics.conversions FROM campaign
  WHERE segments.date DURING LAST_30_DAYS
retrieved_at: '2026-08-27T14:05:11Z'
http_status: 200
row_count: 34
truncated: false
pagination_complete: true
developer_token_fingerprint: 'sha256:9f2c41ab77de'
errors: []
```

**Note returned with it:** cost is in micros in the account currency. Convert
before display, using decimal arithmetic, and state the currency. The 30-day
window ends today, so the last few days are still subject to conversion lag.
