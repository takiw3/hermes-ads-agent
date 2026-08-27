---
name: ads-account-registry
description: Use to record and verify which advertising accounts this profile may touch - Google customer ids, manager hierarchy, Meta business and ad account ids, Page and Instagram identity, Pixel or dataset references - and to confirm currency, timezone, manager status and test-account status match what the owner configured before any read is trusted.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [accounts, registry, allowlist, identity, verification]
    related_skills: [google-ads, meta-ads, ads-source-snapshot, ads-intake-and-routing]
---

# Ads account registry

The list of accounts this profile is allowed to look at, and the proof that
each one is the account the owner meant.

Wrong-account analysis is worse than no analysis: it is confident, detailed,
and about somebody else's business. The registry exists to make that failure
impossible rather than unlikely.

## When to use

- Before the first read of any account.
- When the owner adds, removes, or renames an account.
- When a task references an account that is not in the registry.
- When a read returns a currency, timezone, or account name that does not
  match what was recorded.
- During onboarding, once the owner reaches the accounts questions.

## When not to use

- To connect or authorize an account. That is an owner action in the setup
  guides.
- To discover accounts. This profile never enumerates what a business owns.
  The owner names accounts; the registry records them.
- To store credentials. The registry holds identifiers and expectations, not
  secrets.

## Inputs

Required to register a Google account:

- Customer id, ten digits.
- Whether it is reached directly or through a manager, and the login customer
  id if so.
- Expected currency, timezone, and whether it is a manager or test account.

Required to register a Meta account:

- Business id and ad account id.
- Page id, and Instagram actor id if used.
- Pixel or dataset id, and catalog reference if used.
- Expected currency and timezone.

Optional:

- A friendly label the owner uses for the account.
- The market or brand it serves, when a business runs several.

## Source handling

The owner supplies identifiers. A bounded verification read confirms them.
Both are recorded, with the retrieval time.

A mismatch between configured and observed values is never silently resolved
in favour of the platform. It is a finding, because the likely explanation is
that the wrong account was registered.

The registry is owner-controlled: it lives in `local/`, survives updates, and
is never written from a Kanban task.

## Steps

1. Read `local/platform-account-registry.yaml`, or start from
   `templates/platform-account-registry.yaml` if absent.
2. For each account the owner names, record the identifiers and expected
   currency, timezone, and account type.
3. Ask the owner to confirm the list before it is used.
4. Run the integration verification read for each platform.
5. Compare observed currency, timezone, account name, manager status, and
   test-account status against what was recorded.
6. Record `verified_at` for each account that matched.
7. Report any mismatch as a blocking finding. Do not update the registry to
   match the platform; ask which is right.
8. Distinguish directly accessible accounts from accounts reached through a
   manager hierarchy, because effective access differs.

## Output contract

```yaml
status: complete | needs_input | blocked | partial
registry_path: Unavailable
accounts:
  - platform: google_ads | meta_ads
    account_reference: Unavailable
    account_id: Unavailable
    manager_or_business_id: Unavailable
    access_path: direct | via_manager
    configured_currency: Unavailable
    observed_currency: Unavailable
    configured_timezone: Unavailable
    observed_timezone: Unavailable
    is_manager: true | false | Unavailable
    is_test_account: true | false | Unavailable
    identity_assets: {}
    verified_at: Unavailable
    match: true | false | Unavailable
mismatches: []
unverified_accounts: []
allowlist_active: true | false
```

## Permission boundaries

Permission level: **1 — bounded reads**, and only the identity read.

This skill cannot add an account to the allowlist on its own initiative, and
cannot act on an account the owner has not confirmed. It never reads billing
details, payment methods, or user lists.

## Privacy and policy

Account identifiers are business identifiers, not personal data, but they are
still not published: they stay in `local/` and appear in team handoffs only
as opaque references such as `google:acct-primary`.

Never record a developer token, app secret, client secret, or access token in
the registry. Only fingerprints and access levels belong there.

## Failure behaviour

- Account not in the registry: `blocked`. Say which account was requested and
  that adding it is an owner action.
- Currency mismatch: `blocked`. A currency mismatch usually means the wrong
  account, and every downstream number would be wrong.
- Timezone mismatch: `blocked` for reporting work, `partial` for structural
  work, and always reported. A day boundary in the wrong timezone shifts
  every daily figure.
- Test account where production was expected: `blocked`, because test-account
  metrics are not real.
- Manager hierarchy changed: report it. Effective inherited access can change
  without anyone touching this profile.

## Completion criteria

Every account that will be read is listed, confirmed by the owner, and
verified against the platform, with `verified_at` recorded and any mismatch
raised rather than absorbed.

## Example

```yaml
status: blocked
registry_path: local/platform-account-registry.yaml
accounts:
  - platform: google_ads
    account_reference: google:acct-primary
    account_id: '1234567890'
    manager_or_business_id: '9876543210'
    access_path: via_manager
    configured_currency: CAD
    observed_currency: USD
    configured_timezone: America/Toronto
    observed_timezone: America/Toronto
    is_manager: false
    is_test_account: false
    verified_at: '2026-08-27T14:11:03Z'
    match: false
mismatches:
  - >-
    google:acct-primary was registered as CAD but the account reports USD.
    Either the wrong customer id was registered, or the account is genuinely
    billed in USD and every target in the operating profile needs restating.
unverified_accounts: []
allowlist_active: true
```

**Returned to the owner:** I stopped before reading anything else. Your
targets are set in CAD and this account bills in USD, so a target CPA of 85
would be compared against USD costs and every verdict would be wrong by the
exchange rate. Which is right: the account, or the registry?
