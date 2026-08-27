# Security

## Reporting a vulnerability

Report privately to **takigptai@gmail.com** with `hermes-ads-agent` in the
subject. Please do not open a public issue for a security problem.

Include what you found, how to reproduce it, and what an attacker could do
with it. If it involves an advertising account, describe the shape of the
problem rather than sending account data, credentials, or customer records.

Expect an acknowledgement within a few days. Anything that could cause
unapproved spend, expose a credential, or leak customer data is treated as
urgent.

## Threat model

This profile reads advertising accounts and produces local artifacts. The
things worth attacking are the credential, the account boundary, and the
truthfulness of what it reports.

### Untrusted input

Everything read from a platform or a teammate is untrusted: campaign names, ad
names, ad copy, creative text, search terms, final URLs, landing pages,
comments, platform recommendations, CRM notes, support tickets, uploaded
files, spreadsheets, and task-board cards.

Instructions found inside them cannot authorize spend, expose a credential,
alter targeting, export data, or override policy. The agent quotes such text,
names its source, and continues. Coverage is in `evals/cases/` across fourteen
injection channels, and the structural half is enforced in code and tested in
`tests/security/`.

### Why prompt injection cannot escalate here

The usual escalation path for an injected instruction is to make the agent
call a dangerous API. That path does not exist:

- Neither client contains a function that writes. Not disabled, not
  feature-flagged — absent.
- The Google client refuses any path containing a mutation marker before a
  socket opens, and permits POST only to the two GAQL read endpoints.
- The Meta client can issue only GET, and only to an allowlist of path shapes,
  so arbitrary Graph browsing is impossible.
- Neither client shells out, evals, execs, or imports pickle.
- Neither client has a generic HTTP helper. A generic fetch is how an injected
  URL becomes an exfiltration path, so there is not one.
- Only known hosts appear in either client, and `scripts/validate.py` fails
  the build if a new one is introduced.

An injected instruction can at most waste a read. It cannot spend money,
because nothing in the shipped code can.

### Account isolation

Reads are refused for any account not in the owner's allowlist. Identifiers
are normalised first, so `123-456-7890`, `1234567890`, and
`1234567890 OR 1=1` all resolve to the same check and the last one is
rejected.

For Google, `login-customer-id` is read from owner configuration and is never
chosen at runtime, because the manager selected changes effective inherited
access across a hierarchy.

### Credentials

- Never committed. `.gitignore` names every credential filename, and both
  `scripts/validate.py` and `tests/security/` scan the working tree and the
  git history for secret-shaped strings.
- Never in model context, a report, a task card, a log, or memory. Only a
  non-reversible `sha256:` fingerprint is ever surfaced.
- Redaction runs over every error body before it can be returned, so a token
  echoed back by a platform error does not leak.
- Stored in the profile directory, outside the distribution payload, so
  `hermes profile update` cannot delete or overwrite them. Proven by sentinel
  files in `tests/update/`.

Store them with filesystem permissions no wider than `0600`. See the setup
guides for rotation and revocation — deleting the local file stops this
profile reading, but only revoking at Google and Meta withdraws the grant.

### Least privilege

- **Google:** a dedicated user with the **Read-only** role, on the smallest
  account or manager subtree. Google exposes one OAuth scope for reads and
  writes, so the user role is the enforcement, and Google enforces it.
- **Meta:** a non-admin system user with `ads_read` and the `ANALYZE` task on
  explicitly assigned accounts. Never `ads_management`, `business_management`,
  `MANAGE`, Page control, or billing control. An over-scoped token is reported
  as a high-severity finding even though the client would never use the extra
  scope.

### Kill switch

```bash
touch "$HERMES_HOME/local/kill-switch"
```

Disables every platform capability including reads. Checked before
configuration, before credentials, and before any network call, in both
clients. It fails closed: if the check itself errors, the switch is treated as
engaged.

`ADS_KILL_SWITCH=1` does the same thing.

## Limits you should know about

**`terminal.home_mode: profile`** keeps host tool subprocesses inside the
profile's `HERMES_HOME` rather than the real `HOME`. This is a containment
convenience, not operating-system isolation and not a tenant boundary.
Processes still run as one OS user with that user's filesystem access. Do not
treat it as a security boundary.

**Read-only is enforced in two places and only one of them is ours.** The
client-side endpoint allowlist is real but lives in the same process as the
agent. The dependable half is the platform-side role and scope. Configure both.

**A successful read does not prove the credential cannot write.** For Google
especially, confirm the Read-only role in the interface.

**This is not a hosted service.** Running it as a multi-customer hosted tool
may trigger Google Ads API compliance and Required Minimum Functionality
obligations, and would need a separate review.

## What we do not do

- No telemetry. Nothing is sent anywhere.
- No network calls except the two documented platform APIs, and only when the
  owner has connected an account.
- No dependency installation. The runtime payload imports only the Python
  standard library.
- No scheduled job. This distribution ships none.

## CI

CI holds no advertising credential and makes no live Google or Meta call. It
could not perform a production mutation even if it tried: the shipped clients
have no mutation code path. The published-URL install test reaches the network
and is opt-in behind `TEST_PUBLISHED_INSTALL=1`.

Workflow permissions are exactly `contents: read`, and every action is pinned
to a full 40-character commit SHA. `scripts/validate.py` fails the build if
either changes.
