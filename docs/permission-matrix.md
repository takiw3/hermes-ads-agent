# Permission matrix

What this profile can do, at each level, and what is disabled.

## Level 0 — disconnected

The state immediately after installation, and the state until the owner does
something about it.

**Allowed:** onboarding, local templates, synthetic examples, local planning,
copy and creative drafting, scenario modelling on owner-supplied numbers.

**Prohibited:** OAuth, account discovery, any platform read, any platform
write, any background job.

Installation itself makes no API call, starts no OAuth flow, requests no
developer token, discovers no account, creates no scheduled job, starts no
background process, and installs no global dependency. It leaves the profile
in `not_configured`.

## Level 1 — bounded reads

Reached only after the owner authorizes a connection and the verification read
completes.

**Allowed:** reads against allowlisted accounts only, with explicit account,
date, field, row, page, and report-size limits. Inaccessible fields and
truncation are reported.

**Prohibited:** reading an account not on the allowlist. Retrieving audience
members or customer-list contents. Any write.

## Level 2 — local plans and previews

**Allowed:** audits, campaign plans, keyword plans, audience plans, creative
briefs and drafts, budget scenarios, tracking plans, experiment plans, change
previews, rollback plans, reports.

**Prohibited:** any platform write.

Everything at this level is a local artifact. A plan is not a campaign, a
draft is not an ad, and a change set is not a change.

## Level 3 — validated platform previews

**Disabled in this release.**

Google's `validate_only` requests require a credential with write scope.
Google Ads has one scope for reads and writes, so the read-only enforcement
this profile depends on — the `Read-only` user role — would reject a
validate-only request. A validate-only capability would therefore require
giving the profile a credential that can write, which is exactly what this
design refuses.

If it were enabled, a passing validation would mean the request was
well-formed. It would still not mean the ad would be approved, would deliver,
or would perform.

## Level 4 — paused object creation

**Disabled in this release.** No campaign, ad group, ad set, ad, asset, or
experiment is created, paused or otherwise.

Recorded for a future release: a created paused object is a platform object,
not a local draft, and nothing may describe it as one.

## Level 5 — activation and spend-affecting changes

**Disabled in this release.** None of the following can be performed:

enabling or activating; pausing or resuming; budget changes; bid changes;
bid-strategy changes; targeting, geography, age, schedule, or placement
changes; keyword, match-type, or negative-keyword changes; creative or copy
changes; URL changes; conversion-action changes; attribution changes; feed or
catalog changes; experiment changes; customer-list uploads; offline-conversion
uploads; policy-appeal submissions.

Each of these would require an approval bound to the exact payload, and this
release has nothing to bind an approval to, because it has no execution path.

## Level 6 — administrative and destructive

**Disabled, and intended to stay disabled.**

Billing and payment changes; account-role or access changes; business
ownership changes; app or OAuth administration; account linking; account
creation; permanent deletion of anything; Pixel or dataset deletion; catalog
ownership changes; Page ownership changes; domain ownership changes; public
audience export; platform-enforcement circumvention; cloaking; replacement
account creation; automatic appeals.

`ads-change-set-validator` rejects any change set containing one of these by
operation type, and reports it as disabled rather than as needing approval.
The distinction matters: "needs approval" invites someone to go and get one.

## Enforcement

Levels 3 through 6 are not gated by a policy the model could reason its way
around. They are absent from the code:

- `ads_google_common.py` has no function that writes. `assert_read_only()`
  refuses any path containing `:mutate`, `:create`, `:update`, `:remove`,
  `:apply`, `:dismiss`, `:generate`, `:upload`, `:addOperations`, or
  `:suggest`, and permits POST only to `/googleAds:searchStream` and
  `/googleAds:search`.
- `ads_meta_common.py` can only issue GET, and only to an allowlist of path
  shapes.
- Server side, the Google Ads `Read-only` role and Meta's `ads_read` scope
  with the `ANALYZE` task enforce the same thing where this code cannot.

## Kill switch

Creating the file `local/kill-switch` in the profile directory, or setting
`ADS_KILL_SWITCH=1`, disables every platform capability including reads. Both
clients check it before configuration, before credentials, and before any
network call. It fails closed: if the check itself errors, the switch is
treated as engaged.

```bash
touch "$HERMES_HOME/local/kill-switch"
```

Remove the file to re-enable reads.
