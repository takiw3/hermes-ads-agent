# Architecture

How this profile is put together, and why the shape is what it is.

## What it is

A Hermes profile distribution: a git repository that installs as a named
profile with one command. It ships instructions, skills, schemas, templates,
and reference registries. It ships no service, no daemon, no scheduled job,
and no credential.

Verified against Hermes Agent 0.20.6, tag `v2026.8.27`, commit
`5fc308a70719a83cccdbba4c0e39c23f5a8239d5`, by reading
`hermes_cli/profile_distribution.py`, `hermes_cli/profiles.py`, and
`hermes_cli/subcommands/profile.py` from the installed source tree rather than
from documentation. The findings are recorded in
[source-provenance.yaml](../references/source-provenance.yaml).

## Layers

**Identity** — `SOUL.md` states how the profile behaves and what it refuses.
It is the layer that survives every other layer being wrong.

**Routing** — `profile.yaml` carries the description the Hermes Kanban
orchestrator routes on. It states ownership and limits, because a routing
description that only advertises capability sends the wrong tasks here.

**Configuration** — `config.yaml` is provider-neutral. It names no model, no
provider, no credential, no account, and no business fact. Memory and skill
writes are staged for review; the LLM consolidation pass is off so nothing
silently rewrites an audit procedure or a spend safeguard.

**Skills** — 32 in `skills/ads-core/` and 2 in `skills/integrations/`. Each
one declares when to use it, when not to, its inputs, how it treats sources,
its deterministic steps, its output contract, its permission level, its
privacy and policy rules, its failure behaviour, and a worked example on
synthetic data.

**Schemas** — 11 JSON Schema files in `schemas/`. They are the machine-checked
version of the promises the skills make. Two of them exist mainly to make a
lie fail validation: `execution-receipt.schema.json` pins
`execution_capability` to `none` and `spend_caused` to `0`, and
`change-set.schema.json` pins `dry_run` to `true`.

**Templates** — 21 starting artifacts in `templates/`. The owner-controlled
ones are copied to `local/` and survive updates.

**References** — versioned registries in `references/`: the audit checks, the
platform policy rules with retrieval dates, the benchmark registry, and the
source provenance record.

## The read-only decision

This distribution performs no platform mutation. That is a deliberate
architectural choice, not an unfinished feature.

Spending someone's money safely requires that the approval mechanism and the
write credential sit outside the model's control. In a Hermes profile the
agent has shell access to its own environment, so an action broker shipped
inside the profile could be reached directly by the same process it exists to
constrain. It would look like a control and would not be one.

What replaces it is enforcement that is real:

- Neither integration client contains a mutation code path. Not disabled, not
  feature-flagged — absent.
- The Google client refuses any path containing a mutation marker before a
  socket opens, and permits POST only to the two GAQL read endpoints.
- The Meta client can issue only GET, against an allowlist of path shapes, so
  arbitrary Graph browsing is impossible.
- Read-only is additionally enforced by the platforms: the Google Ads
  `Read-only` user role, and Meta's `ads_read` scope with the `ANALYZE` task.
  Those are the dependable half, because the platforms enforce them.

The preconditions a future release would have to meet before this changes are
listed in [mutation-and-rollback.md](mutation-and-rollback.md).

## Data flow

```
owner request
  → ads-intake-and-routing            (classify, resolve accounts, decide route)
  → ads-account-registry              (is this account allowlisted and verified?)
  → google-ads / meta-ads             (the only network egress in the profile)
  → ads-source-snapshot               (dated, bounded, reproducible extract)
  → analysis skills                   (audit, diagnose, plan, model, draft)
  → ads-change-set-builder            (exact before and after, rollback)
  → ads-change-set-validator          (independent check, by something that did not write it)
  → owner                             (applies it themselves, in the platform)
  → mutation-reconciliation           (read back what actually happened)
  → ads-learning-ledger               (record only what was verified)
```

Every arrow into the platform is a read. The only thing that writes to Google
or Meta in this design is a human.

## Distribution ownership

`distribution.yaml` declares a narrow `distribution_owned` allowlist. Only
those paths are copied on install and replaced on update.

Distribution-owned, replaced on update: `distribution.yaml`, `profile.yaml`,
`SOUL.md`, `config.yaml`, `templates/`, `schemas/`, `references/`,
`skills/ads-core/`, `skills/integrations/`.

Owner-controlled, never touched: everything in `local/`, plus `.env`,
`auth.json`, `memories/`, `sessions/`, `logs/`, every `ads_google_*.json` and
`ads_meta_*.json` credential file, and any skill namespace the owner creates
outside the two shipped ones.

`config.yaml` is distribution-owned but preserved on update unless
`--force-config` is passed, so local overrides survive.

Hermes' own `USER_OWNED_EXCLUDE` protects the standard user directories but
does not list the advertising credential filenames. The narrow allowlist is
what keeps them safe, and `tests/update/` proves it with sentinel files.

## What never reaches an installed profile

`README.md`, `docs/`, `tests/`, `evals/`, `examples/`, `scripts/`,
`.github/`, `vendor/`, and the contributor files. They are repository
administration and stay in the repository.

## Network egress

Two hosts, both read-only:

- `googleads.googleapis.com` — GAQL reads, plus `oauth2.googleapis.com` for
  token refresh.
- `graph.facebook.com` — GET only, against an allowlist of path shapes.

No other endpoint is reachable from the shipped code. There is no generic
HTTP helper, because a generic HTTP helper is how an injected instruction
becomes an exfiltration path.

## Dependencies

The Python standard library. Both API clients use `urllib`, which is why
installing this profile installs nothing. PyYAML is required only by the
repository's own validation and eval scripts, which never ship.
