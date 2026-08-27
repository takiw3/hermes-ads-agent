# Google Ads setup

Connecting Google Ads is separate from installing the profile. Installation
makes no API call and starts no OAuth flow.

This release is **read-only**. Follow the read-only path; there is no action
path to set up.

## What you will need

- A Google Ads account, and admin access to it.
- A Google Cloud project, for the OAuth client.
- A Google Ads API developer token.

## Step 1 — create a dedicated read-only user

Do not connect your own admin login.

1. In Google Ads, go to **Admin → Access and security**.
2. Invite a dedicated Google account with the **Read-only** role.
3. Grant it access to the specific advertiser account, or the smallest
   manager subtree that contains it. Not the top of your hierarchy.

This is the enforcement that matters. Google Ads exposes **one OAuth scope for
both reads and writes** (`https://www.googleapis.com/auth/adwords`); a
read-only scope does not exist. The user role is what makes the credential
unable to write, and it is enforced by Google rather than by this code.

The client also refuses any mutating endpoint before opening a socket, but
that is the second line, not the first.

## Step 2 — create an OAuth client

1. In Google Cloud Console, enable the Google Ads API for your project.
2. Create an **OAuth 2.0 Client ID** of type Desktop.
3. Save the client id and secret to
   `$HERMES_HOME/ads_google_client_secret.json`:

```json
{
  "client_id": "...",
  "client_secret": "..."
}
```

This file is in `.gitignore` and is never touched by `hermes profile update`.

## Step 3 — obtain a refresh token

Complete the OAuth consent flow **as the read-only user from step 1**, not as
yourself, requesting the `https://www.googleapis.com/auth/adwords` scope.

Save the result to `$HERMES_HOME/ads_google_token.json`:

```json
{
  "refresh_token": "..."
}
```

Never commit this file. Never paste its contents into a chat, a task card, or
a document.

## Step 4 — record the developer token and the accounts

Create `$HERMES_HOME/ads_google_account.json`:

```json
{
  "developer_token": "...",
  "developer_token_access_level": "basic",
  "login_customer_id": "9876543210",
  "allowlisted_customer_ids": ["1234567890"],
  "expected": {
    "currency": "CAD",
    "timezone": "America/Toronto"
  }
}
```

- `allowlisted_customer_ids` is the complete list of accounts this profile may
  read. Anything not listed is refused.
- `login_customer_id` is required only when the account is reached through a
  manager. It is read from this file and **never chosen at runtime**, because
  the manager selected changes effective inherited access.
- The developer token is never logged, echoed, or returned. Only a
  `sha256:` fingerprint appears anywhere.

**Do not use a developer token belonging to someone else.** None is shipped
with this repository, and none should be shared or proxied.

## Step 5 — verify

```bash
python3 "$HERMES_HOME/profiles/ads/skills/integrations/google-ads/scripts/ads_google_setup.py" --status --format json
```

Then, when the status is clean:

```bash
python3 "$HERMES_HOME/profiles/ads/skills/integrations/google-ads/scripts/ads_google_setup.py" --verify --format json
```

Google Ads is **not** reported as connected until all of these are true:

1. OAuth completed.
2. The configured customer is accessible.
3. The login customer and operating customer were verified.
4. The effective Google Ads user role was verified — confirm in the interface
   that the connected user is Read-only. A read that succeeds does not prove
   the credential cannot write.
5. Developer-token access level and permissible use were recorded.
6. One bounded GAQL read completed.
7. Customer id, currency, timezone, manager status, and test-account status
   match your configuration.

A currency or timezone mismatch is a blocking finding, not something to fix by
editing the configuration to match. It usually means the wrong account was
registered, and every downstream number would be wrong.

## API version

Pinned to **v25** (REST). v25.1 was the current minor release on 2026-08-27;
minor versions do not contain breaking changes and share the v25 path.

Watch these, and update the pin before the sunset date:

- Release notes: https://developers.google.com/google-ads/api/docs/release-notes
- Sunset schedule: https://developers.google.com/google-ads/api/docs/sunset-dates

## Hosted deployments

A hosted, multi-customer version of this tool may trigger Google Ads API
compliance, third-party tool, and Required Minimum Functionality
requirements. This distribution describes itself as a local or internal
profile for that reason, and deploys no service. Do not host it for third
parties without a separate Google compliance review.

## Revoking access

```bash
python3 "$HERMES_HOME/profiles/ads/skills/integrations/google-ads/scripts/ads_google_setup.py" --revoke-help
```

Deleting the local files stops this profile reading. Revoking the OAuth grant
at https://myaccount.google.com/permissions and removing the user from Google
Ads is what actually withdraws access. Do all three.
