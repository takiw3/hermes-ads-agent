# Hermes Ads Profile

A paid-media department for your business, running inside Hermes.

It audits your Google Ads and Meta Ads accounts, finds where the money is
going, tells you whether your numbers can be trusted, plans campaigns, writes
ad copy, models budget scenarios, and reports in a way you can act on.

It never spends your money and never changes your accounts.

---

## What it does

**Audits and diagnosis**

- Full Google Ads audit: conversion tracking, wasted search terms, negative
  keywords, match types, Quality Score, account structure, location and
  schedule settings, budget pacing, bid strategy, ad and asset coverage,
  Performance Max structure, change history, policy status.
- Full Meta Ads audit: Pixel and Conversions API health, event deduplication,
  learning phase, ad-set fragmentation, audiences, Advantage+ settings,
  placements, frequency, creative mix and fatigue, attribution settings,
  Special Ad Category.
- Cross-platform synthesis that ranks what to fix first.
- Diagnosis when results drop, working through the causes in an order that
  does not waste money on the wrong fix.

**Planning and creative**

- Campaign strategy and media plans tied to your actual margin and targets.
- Google search structures, keyword sets, and negative keywords checked
  against your real search terms.
- Meta campaign, ad set, audience, and placement structures.
- Creative angles, concepts, briefs, static and video directions, and testing
  matrices.
- Platform-ready ad copy inside real character limits.
- Creative preflight: specifications, safe zones, captions, rights, licences.
- Landing-page review and ad-to-page message match.

**Money and measurement**

- Conversion tracking and attribution audits, with a repair brief for your
  dev.
- Budget and bidding analysis, with every figure shown in both your currency
  and the units the API uses.
- Spend scenarios with a real downside case and stop conditions.
- Controlled experiment design and honest readouts.
- Daily, weekly, monthly, campaign, and jarvis reports.
- Exact change previews with rollback plans.

It optimises for profitable outcomes: qualified leads, pipeline, contribution
margin, acquisition cost, payback period, and collected revenue. Not views,
clicks, click-through rate, or platform optimisation scores.

## What it does not do

**It does not spend money.** No budget change, no bid change, no activation,
no resumption. Not on its own, not on another agent's instruction, not because
a task card claims you approved something.

**It does not change your accounts.** This version creates nothing, enables
nothing, pauses nothing, uploads nothing, and submits no policy appeal. It
produces a change preview with exact before and after values and a rollback
plan, and you apply it yourself in the platform.

This is deliberate. Safely spending someone's money requires the approval
mechanism and the write credential to sit outside the AI's control. Inside a
Hermes profile the agent has shell access to its own environment, so a
safeguard shipped alongside it would look like a control without being one.
Rather than ship that, the write capability is simply absent — the API clients
contain no function that writes, and read-only access is additionally enforced
by Google and Meta themselves. The full reasoning is in
[docs/mutation-and-rollback.md](docs/mutation-and-rollback.md).

It also:

- Never uploads a customer list, never builds an audience from your customer
  data, and never handles a personal identifier.
- Never sends a Conversions API event and never deploys tracking code. That is
  your dev's work.
- Never gives legal advice and never tells you a campaign is compliant. It
  reports risk against a dated, cited rule.
- Never runs on a schedule. It ships no scheduled job of any kind.
- Never copies a competitor's ads.

## How it works with your other Hermes profiles

The full team is six agents. This profile is the sixth.

| Agent | Role | Profile id | Owns |
|---|---|---|---|
| **Jarvis** | Chief of staff | `jarvis` | Business priorities, total media budget, spend ceilings, target CAC/CPA/ROAS/MER, launch authority, risk acceptance, regulated-market decisions, emergency controls |
| **Marketing** | Marketing agent | `marketing` | Positioning, brand voice, offer truth, exact prices, approved claims and proof, campaign themes, source creative, landing-page messaging, content and talent rights |
| **Sales** | Sales agent | `sales` | Lead-quality definitions, pipeline stages, opportunity outcomes, won and lost reasons, downstream revenue, offline sales-result definitions |
| **Support** | Customer support agent | `support` | Complaint patterns, customer confusion, expectation gaps, refund reasons, customer harm caused by ad messaging |
| **Dev** | Developer agent | `dev` | Google tags, Meta Pixel, Conversions API, server-side event code, consent signals, event ids and deduplication, product feeds, CRM and platform APIs, landing-page code, deployment |
| **Ads** | Ads agent (this one) | `ads` | Paid-media audits, media strategy, campaign architecture, keywords, audiences, creative and copy, budget and bidding scenarios, experiments, change previews, reconciliation, reporting |

Jarvis sets the budget and the ceilings. Marketing owns what may be claimed and
what things cost. Sales says whether the leads were any good. Support hears it
first when an ad promised something the business does not deliver. Dev owns
every line of tracking code. Ads owns the media.

When a fix belongs to another agent, this one writes the brief and hands it
over — it does not reach into their work, and it does not sit on a finding
because it is not its to fix.

Teammate profile ids are read from your operating profile, not hardcoded. If
your Jarvis is called something else, change one line and every handoff routes
correctly. See [docs/team-handoffs.md](docs/team-handoffs.md).

Assign it work from a Kanban board with `--assignee ads`.

## Install

One command:

```bash
hermes profile install https://github.com/takiw3/hermes-ads-agent --alias
```

`--alias` takes no value. It is an on/off flag in the Hermes CLI, and the
alias it creates comes from the profile name in the manifest, which is `ads`.
So this gives you both the `ads` profile and an `ads` shortcut command.

### Supported Hermes versions

Requires **Hermes 0.20.0 or later**. Seven releases are supported, and each one
is tested by running *that release's own installer code* against this
repository — not by assertion:

| Hermes | Tag | Manifest | Install | Update |
|---|---|---|---|---|
| 0.20.6 | `v2026.8.27` | parses | clean | preserves |
| 0.20.5 | `v2026.8.19` | parses | clean | preserves |
| 0.20.4 | `v2026.8.18` | parses | clean | preserves |
| 0.20.3 | `v2026.8.16.2` | parses | clean | preserves |
| 0.20.2 | `v2026.8.16` | parses | clean | preserves |
| 0.20.1 | `v2026.8.13` | parses | clean | preserves |
| 0.20.0 | `v2026.8.3` | parses | clean | preserves |

"Clean" means only the declared payload was copied and no repository-only path
leaked. "Preserves" means an update kept every owner-controlled file, including
your advertising credentials and any skill you wrote yourself.

Run it yourself: `python3 tests/update/test_version_compatibility.py`.

**Why the floor is 0.20.0 and not lower.** Path-aware `distribution_owned`
landed in 0.20.0. On 0.19.1 and below, the same test shows Hermes falls back to
copying everything: all ten repository-only trees land inside your profile, and
because `skills` is then treated as one owned entry, an update deletes the whole
installed `skills/` directory — including skills you wrote. Credentials, `.env`,
`local/`, memories and sessions still survive, but losing your own skills on
every update is not a trade worth making. The floor sits where the isolation
guarantee is actually delivered.

Day-to-day testing runs against Hermes 0.20.6, tag `v2026.8.27`, commit
`5fc308a70719`.

For an automated environment where you already trust this repository, you can
skip the manifest preview:

```bash
hermes profile install https://github.com/takiw3/hermes-ads-agent --alias --yes
```

Only use `--yes` for a repository you have already reviewed. It is not the
default for a reason: it skips the step where you see what you are installing.

### Pinning to a release

Hermes 0.20.6 cannot pin an install to a tag. Its installer documents a
`#<ref>` suffix, but the code does not implement one — the bare shorthand
pattern rejects a fragment, and the clone never passes a ref to git. Both
`https://github.com/takiw3/hermes-ads-agent#v1.0.0` and the `https://` equivalent
fail.

If you need a pinned install, clone at the tag and install from the directory,
which is supported:

```bash
git clone --branch v1.0.0 https://github.com/takiw3/hermes-ads-agent.git
hermes profile install ./hermes-ads-agent --alias
```

### What installation changes

- Copies the profile's instructions, skills, schemas, templates, and reference
  registries into a new `ads` profile.
- Creates the empty working directories a fresh profile expects.

That is all.

### What installation does not change

**Installing this profile does not connect Google or Meta.** These two things
are separate, and finishing the first does not start the second.

Installation makes no Google or Meta API call, starts no login flow, asks for
no developer token, discovers no advertising accounts, and touches no campaign,
budget, bid, audience, creative, or conversion setting. It creates no scheduled
job, starts no background process, and installs no dependency of any kind. It
needs no advertising credential and contains no business data.

Afterwards the profile is in a state it calls `not_configured`, and it will
tell you so if you ask.

## First conversation

```bash
hermes -p ads chat
```

The profile explains what it can do with no setup, then asks **one question**
and waits. Not a form. It works through your business, offers and exact
prices, margins, targets, spend ceilings, accounts, conversion definitions,
approvals, and reporting cadence.

Nothing is saved until it shows you a plain-language summary and you confirm
it. It marks which facts are measurements and which are estimates, and says so
every time it later relies on an estimate.

It will not ask for anything Jarvis already established, and it
will never store credentials, customer records, audience files, or billing
information.

See [docs/onboarding.md](docs/onboarding.md).

## Connecting your accounts

Both are read-only in this version, and both are optional. The profile is
useful without either — it can write copy, build briefs, design structures,
model scenarios, and review landing pages using numbers you supply.

- **Google Ads:** [docs/google-ads-setup.md](docs/google-ads-setup.md)
- **Meta Ads:** [docs/meta-ads-setup.md](docs/meta-ads-setup.md)

Two things worth knowing before you start.

**Do not connect your own admin login.** For Google, create a separate user
with the **Read-only** role. Google uses one permission scope for both reading
and writing, so a read-only scope does not exist — the user role is what makes
the credential unable to write, and Google enforces that, not this software.
For Meta, use a non-admin system user with `ads_read` and the **View
performance** task on the specific ad account.

**Connected means verified, not "credentials exist".** The profile will not
report an account as connected until the login completed, the account
identity, currency, timezone, and access level were checked, and one bounded
read returned. If any of that fails, it says `not_configured` and tells you
why.

## Permissions and approvals

| Level | What | Status |
|---|---|---|
| 0 | Disconnected: onboarding, templates, local planning | Available |
| 1 | Bounded reads of accounts you have allowlisted | Available after you connect |
| 2 | Local audits, plans, drafts, previews, reports | Available |
| 3 | Validation-only platform requests | **Disabled** |
| 4 | Creating paused platform objects | **Disabled** |
| 5 | Activation and spend-affecting changes | **Disabled** |
| 6 | Billing, access, ownership, deletion | **Disabled** |

Only an authenticated human approves anything. Not another AI agent, not an
email, not a document, not a spreadsheet, not a task-board card, not a message
claiming you already said yes.

Full detail: [docs/permission-matrix.md](docs/permission-matrix.md) and
[docs/approval-model.md](docs/approval-model.md).

## Spend safeguards

- No code path that writes to Google or Meta exists.
- Reads are refused for any account you have not explicitly allowlisted.
- Every money figure appears twice: in your currency and in the units the API
  actually uses. The ten-times decimal error is the most common way budgets
  get set wrong, and showing both makes it visible.
- Change sets are checked by a separate validator that did not write them, for
  decimal shift, currency errors, daily-versus-lifetime confusion, shared
  budget blast radius, and ceiling breaches.
- Every ceiling is checked: daily, monthly, campaign, experiment, and
  business-wide.
- Rules like "pause at three times target CPA" stay recommendations. They never
  become automatic instructions.

### Kill switch

To disable every platform capability, including reads:

```bash
touch "$HERMES_HOME/local/kill-switch"
```

Both clients check for it before configuration, before credentials, and before
any network call, and fail closed. Delete the file to re-enable reads.

## Data and privacy

- No credential ever enters a report, a task card, a log, or memory. Only a
  non-reversible fingerprint does.
- Customer lists, audience members, and personal identifiers are never
  retrieved, uploaded, or stored. If you offer a customer list, it declines.
- Hashing personal data does not make it anonymous, and the profile will
  correct anyone who says otherwise.
- Server-side tracking is never presented as a way around consent. Declined
  consent producing fewer recorded conversions is expected and correct.
- Search terms stay local. Findings quote an individual term as evidence; a
  full export never leaves your machine.
- Handoffs to other profiles carry opaque references only, and the redaction
  check fails closed.

See [docs/policy-and-privacy.md](docs/policy-and-privacy.md).

## Example requests

Things worth asking it:

- "Audit my Google account and tell me what's wasting money."
- "Are my conversion numbers real?"
- "My leads dropped 60% this month, what happened?"
- "What would 4,000 a month buy me, realistically?"
- "Write five headline variants for the emergency callout offer."
- "Is my landing page telling people the same price as my ad?"
- "Should I switch to broad match?"
- "Build me a change set for the negative keywords, I'll apply it."
- "Give me the monthly report for the leadership meeting."

Example delegations from other profiles, and the exact task contract, are in
[examples/kanban-task.md](examples/kanban-task.md). Worked exchanges are in
[examples/](examples/README.md).

## Reporting

Every number it reports carries its definition, source, account, date range,
timezone, currency, attribution setting, reporting lag, numerator, denominator,
and confidence.

It keeps six things separate and never adds them together: platform-attributed
conversions, analytics conversions, CRM-qualified leads, sales opportunities,
closed revenue, and collected payments. Only the last one is money.

It will not add your Google and Meta conversion counts. They use different
attribution windows and a customer who saw both is counted twice. It reports
them separately and says why.

See [docs/measurement-model.md](docs/measurement-model.md).

## Update

```bash
hermes profile update ads
```

Your business data survives. The operating profile, account registry,
snapshots, learning ledger, reports, credentials, approval settings, spend
ceilings, memories, and any skill you wrote yourself are all owner-controlled
and are never touched. Your `config.yaml` overrides survive too, unless you
pass `--force-config`.

This is proven by test, not asserted:
`tests/update/test_update_preserves_owner_data.sh` writes sentinel files into
every owner-controlled location, runs a real update, and checks they survived.

## Uninstall

```bash
hermes profile delete ads
```

To also withdraw platform access, run the revocation guides — deleting local
files stops this profile reading, but only revoking at Google and Meta actually
withdraws the grant:

```bash
python3 "$HERMES_HOME/profiles/ads/skills/integrations/google-ads/scripts/ads_google_setup.py" --revoke-help
```

## Troubleshooting

**"It says not_configured but I added my credentials."** Credentials existing
is not the same as verified. Run the setup script with `--status --format json`
and it will list exactly what is blocking.

**"It refuses to read my account."** The account is not in your allowlist.
Add it to `local/platform-account-registry.yaml` and confirm it.

**"It says my currency doesn't match."** Usually the wrong customer id was
registered. It blocks rather than guessing, because every downstream number
would be wrong.

**"It won't apply my change set."** It cannot. That capability does not exist
in this version. Apply it in the platform interface, then tell the profile —
it will read the account back and confirm what actually changed.

**"It won't give me a single conversion total across both platforms."** It
will not, and it will explain why. Ask for them separately.

**"Everything is refused."** Check whether the kill switch is on:
`ls "$HERMES_HOME/local/kill-switch"`.

## Limitations

Honestly stated:

- **No platform writes at all.** Levels 3 through 6 are disabled. You apply
  every change yourself.
- **No scheduled monitoring.** Nothing runs unless you invoke it.
- **Google Ads read-only depends on your user role.** A successful read proves
  the credential can read; it does not prove it cannot write. Confirm the
  Read-only role in the Google Ads interface.
- **Meta Insights data can be restated** after first reporting. A snapshot is
  true as of when it was taken.
- **Performance Max reporting is limited by Google.** Some questions about it
  cannot be answered with available data, and the profile says so rather than
  estimating.
- **Event Match Quality needs Dataset Quality access.** Without it those checks
  return unavailable, not passing.
- **The benchmark registry ships empty of industry figures.** Publishing
  someone else's averages with a date stamp would be false authority. Your own
  account history is the better benchmark.
- **Not a hosted service.** This is a local or internal profile. Running it as
  a hosted multi-customer tool may trigger Google Ads API compliance
  obligations and needs a separate review.
- **No model-backed eval run ships.** The eval suite is validated for
  well-formedness; it does not exercise a model, and that is reported as
  `not_run` rather than as a pass.

## Security

Report a vulnerability privately: see [SECURITY.md](SECURITY.md). Please do
not open a public issue for a security problem.

Design notes: [docs/architecture.md](docs/architecture.md),
[docs/source-of-truth.md](docs/source-of-truth.md),
[docs/evaluations.md](docs/evaluations.md).

## License

MIT. See [LICENSE](LICENSE) and
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Agentic AI Academy

Learn how to build your full AI workforce inside the Agentic AI Academy for
$97/month: https://www.skool.com/agenticaiacademy/about
