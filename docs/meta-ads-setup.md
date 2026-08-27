# Meta Ads setup

Connecting Meta is separate from installing the profile. Installation makes no
API call and starts no OAuth flow.

This release is **read-only**. Follow the read-only path; there is no action
path to set up.

Meta Business Suite and Ads Manager are user interfaces. This profile connects
through a Meta app, explicit business-asset assignments, and versioned
Marketing API calls.

## What you will need

- A Meta Business account with your ad account in it.
- A Meta app with Marketing API access.
- Admin access to Business Settings.

## Step 1 — create a non-admin system user

Do not use your own personal admin token.

1. **Business Settings → Users → System Users → Add**.
2. Create a system user with the **Employee** role, not Admin.
3. **Assign Assets**, and assign only what is needed:
   - The specific ad account, with the **View performance** (`ANALYZE`) task.
     Not `ADVERTISE`, and not `MANAGE`.
   - The Page, read access only, if Page-level reads are needed.

Never grant this integration `MANAGE`, `business_management`, Page full
control, billing control, account-permission control, or business-asset
administration.

## Step 2 — generate a read token

Generate a system-user token requesting **`ads_read` only**.

Do not request `ads_management`. The client has no code path that writes, but
an over-scoped token is a standing risk regardless of what this code does, and
`--verify` reports it as a finding.

Save it to `$HERMES_HOME/ads_meta_token.json`:

```json
{
  "access_token": "..."
}
```

This file is in `.gitignore` and is never touched by `hermes profile update`.

A token described as non-expiring can still be revoked. Rotation and
revocation handling is part of the connection-health check, not an
afterthought.

## Step 3 — record the accounts and identities

Create `$HERMES_HOME/ads_meta_account.json`:

```json
{
  "app_id": "...",
  "business_id": "...",
  "allowlisted_ad_account_ids": ["act_1000000000000001"],
  "page_id": "...",
  "instagram_actor_id": "...",
  "pixel_or_dataset_id": "...",
  "verification_since": "2026-08-01",
  "verification_until": "2026-08-01"
}
```

- `allowlisted_ad_account_ids` is the complete list of accounts this profile
  may read. Anything not listed is refused.
- Identity assets are **matched against this configuration, never
  discovered**. This profile does not enumerate what your business owns.

## Step 4 — verify

```bash
python3 "$HERMES_HOME/profiles/ads/skills/integrations/meta-ads/scripts/ads_meta_setup.py" --status --format json
```

Then:

```bash
python3 "$HERMES_HOME/profiles/ads/skills/integrations/meta-ads/scripts/ads_meta_setup.py" --verify --format json
```

Verification debugs the token and runs one bounded Insights read. Meta is not
reported as connected until:

1. The token was debugged.
2. App identity was confirmed against configuration.
3. Scopes and granular asset grants were verified.
4. Business and ad account matched configuration.
5. Page and Instagram identity matched configuration.
6. Pixel or dataset matched configuration.
7. A bounded Insights read completed.

An over-scoped token is reported as a high-severity finding even when
everything else passes.

## API version

Pinned to **v26.0**, which became current on 2026-07-29. v25.0 remains
available until 2028-07-29 but is not what this client targets.

Watch: https://developers.facebook.com/docs/graph-api/changelog

## Access tier

Limited Marketing API access is **development access, not a sandbox**. Verify
the current Standard, Advanced, Limited, and Full access requirements against
Meta's documentation for your app before relying on any tier.

## Pixel and Conversions API

This profile **audits** your Pixel and Conversions API setup. It does not send
events, create datasets, assign assets, or deploy tracking. Those belong to
the Developer profile.

`test_event_code` is treated as production-impacting data, not a harmless
sandbox. No synthetic event is ever sent, and the client cannot send events at
all.

## Special Ad Categories

Every campaign's classification is read and reported, never chosen
automatically. Where current Meta documentation and the versioned API schema
disagree for a specific product, the profile returns `human_review_required`
rather than picking an enum.

Political, electoral, regulated financial, housing, employment, gambling,
healthcare, and other restricted campaigns require current policy review and
owner confirmation.

## Revoking access

```bash
python3 "$HERMES_HOME/profiles/ads/skills/integrations/meta-ads/scripts/ads_meta_setup.py" --revoke-help
```

Deleting the local files stops this profile reading. Removing the app's access
in your Meta settings and removing the asset assignment in Business Settings
is what actually withdraws access. Do all three.
