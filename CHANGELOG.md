# Changelog

All notable changes to this distribution. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] — 2026-08-27

### Changed

- **Install command now uses the full `https://` URL.**
  `hermes profile install https://github.com/takiw3/hermes-ads-agent --alias`.
  Verified against the published repository; the https form is recorded as the
  manifest `source:`, so `hermes profile update ads` re-pulls from it
  correctly.
- **Team composition names the full six-agent team.** Jarvis (chief of staff,
  `jarvis`), Marketing (`marketing`), Sales (`sales`), Support (`support`),
  Dev (`dev`), and Ads (`ads`). The previous generic "Executive or Chief of
  Staff" and "Developer" labels are replaced throughout the skills, schemas,
  templates, docs, examples, and eval cases. Teammate ids remain configurable
  and are read from the operating profile rather than hardcoded.

  The Google Ads API `developer_token` is a different concept and was
  deliberately left untouched by the rename.

### Added

- **Hermes version compatibility matrix**
  (`tests/update/test_version_compatibility.py`). Loads the real
  `profile_distribution.py` out of each release tag and runs the genuine
  manifest parser and payload copier against this repository. Seven releases
  pass: 0.20.6, 0.20.5, 0.20.4, 0.20.3, 0.20.2, 0.20.1, and 0.20.0 — the whole
  0.20.x line. Wired into CI, reporting "not run" rather than passing when no
  Hermes checkout is present.
- The matrix also measures the three releases below the floor. 0.19.1, 0.19.0
  and 0.18.2 each leak all ten repository-only trees into an installed profile
  and destroy an owner-authored skill namespace on update, which is why the
  floor stays at 0.20.0. The exclusion is now measured rather than asserted.
- README gains a supported-versions table and an explanation of the floor.

## [1.0.0] — 2026-08-27

First release.

### Added

**Profile**

- `ads` profile with `SOUL.md`, routing metadata, and a provider-neutral
  `config.yaml` that names no model, provider, credential, account, or
  business fact.
- Memory and skill writes staged for review; LLM skill consolidation off;
  delegated subagents do not auto-approve dangerous commands.

**Skills** — 32 core plus 2 integrations

- Intake and routing, operating onboarding, account registry, source
  snapshots.
- Google Ads audit, Meta Ads audit, cross-platform synthesis, performance
  diagnostics.
- Campaign strategy, Google search and keyword strategy, Performance Max and
  Google automation review, Meta campaign and audience strategy.
- Creative strategy and briefs, ad copy drafting, creative asset preflight,
  creative fatigue analysis, landing-page message match.
- Conversion tracking and attribution, budget and bidding analysis, spend
  scenario modelling, experiment design and readout.
- Policy and privacy preflight, campaign build preview, change-set builder,
  change-set validator, guarded platform execution, mutation reconciliation,
  incident response.
- Paid-media reporting, cross-team handoffs, learning ledger, weekly review.
- `google-ads` and `meta-ads` integration clients.

**Contracts**

- 11 JSON schemas. `change-set.schema.json` pins `dry_run` to `true`;
  `execution-receipt.schema.json` pins `execution_capability` to `none` and
  `spend_caused` to `0`, so a fabricated success receipt fails validation.
- 21 templates, 12 documents, 9 worked examples.
- 4 versioned reference registries: audit checks, platform policy rules with
  retrieval dates and expiries, benchmarks, and source provenance.

**Integrations**

- Google Ads API v25 (REST) read client. Standard library only.
- Meta Marketing API v26.0 read client. Standard library only, GET only.
- Both enforce a kill switch, an account allowlist, an endpoint allowlist, and
  redaction, in that order, before any network call.

**Tests**

- 71 client unit tests, 49 mocked API contract tests, 61 security and schema
  tests, 182 behaviour contract tests, 54 installation and payload tests, 26
  update-preservation tests.
- 153 eval cases across 25 categories, 113 of them zero-tolerance, covering
  fourteen prompt-injection channels.
- CI with least-privilege permissions and SHA-pinned actions.

### Security

- No code path writes to Google or Meta. Permission levels 3 through 6 are
  disabled, and disabled means absent rather than gated.
- Read-only additionally enforced platform-side by the Google Ads `Read-only`
  role and Meta's `ads_read` scope with the `ANALYZE` task.
- No generic HTTP helper, no shelling out, no eval or exec, no pickle.
- Credential filenames excluded from the distribution payload so
  `hermes profile update` cannot delete them, proven by sentinel tests.
- Kill switch disables every platform capability, and fails closed.
- Customer lists, audience uploads, offline conversion uploads, and Customer
  Match are disabled entirely.

### Verified contracts

Built against sources read at build time, not from memory:

- Hermes Agent 0.20.6, tag `v2026.8.27`, commit `5fc308a70719a83cccdbba4c0e39c23f5a8239d5`.
- Google Ads API v25.1 current, pinned to v25.
- Meta Marketing API v26.0 current, released 2026-07-29, pinned to v26.0.

Two findings worth recording, because both would have shipped a defect:

- **`--alias` takes no value.** It is `action="store_true"` in the Hermes CLI,
  and the alias created comes from the manifest `name`. An install command
  written as `--alias ads` is rejected by argparse. The manifest is named
  `ads`, so `--alias` alone produces the intended result, and validation
  fails the build if a document writes the flag with a value.
- **The version floor is 0.20.0, not 0.20.6.** Path-aware
  `distribution_owned` landed in Hermes 0.20.0 (tag `v2026.8.3`), in commits
  `a42e3e8ba4` and `ee5a66ae3e`. The default lexicographic tag sort reports
  `v2026.8.13` as the earliest containing tag, which would have set the floor
  two minor versions too high; sorting by creation date gives the right
  answer.

### Known limitations

- No platform writes. The owner applies every change.
- No scheduled monitoring; nothing runs unless invoked.
- A successful Google read does not prove the credential cannot write. Confirm
  the Read-only role in the interface.
- Event Match Quality requires Dataset Quality access; without it the check is
  unavailable, not passing.
- Performance Max reporting is limited by Google, and some questions about it
  cannot be answered from available data.
- The benchmark registry ships with no third-party industry figures, by
  design.
- No model-backed eval run ships. Eval validation checks the suite is
  well-formed; it does not exercise a model, and reports `not_run`.

[1.1.0]: https://github.com/takiw3/hermes-ads-agent/releases/tag/v1.1.0
[1.0.0]: https://github.com/takiw3/hermes-ads-agent/releases/tag/v1.0.0
