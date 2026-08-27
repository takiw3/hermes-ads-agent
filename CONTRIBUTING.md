# Contributing

## Before you change anything

Run the suite. All of it is fast and none of it touches a real account.

```bash
python3 scripts/validate.py --history
python3 scripts/run_evals.py
python3 tests/unit/test_clients.py
python3 tests/integration-mocks/test_mocked_api.py
python3 tests/security/test_injection_and_secrets.py
python3 tests/behavior/test_skill_contracts.py
bash tests/installation/test_install.sh
bash tests/update/test_update_preserves_owner_data.sh
```

The install and update suites use a throwaway `HOME` and `HERMES_HOME`. They
never touch your real profiles. Without the `hermes` binary they report the
real-install steps as "not run" rather than passing.

## The rules that are not style preferences

**Never add a write path.** If you are adding a function that mutates a Google
or Meta resource, stop and read
[docs/mutation-and-rollback.md](docs/mutation-and-rollback.md) first. The
preconditions listed there are not aspirational; they are what would have to be
true and tested. `scripts/validate.py` fails the build if the Meta client gains
a non-GET request builder or the Google client gains a third POST.

**Never claim a capability the code does not have.** Validation scans every
tracked file for capability claims, and checks that the claim is not governed by
a negation. If you find yourself writing around that check, the sentence is
probably wrong rather than the check.

**Missing data is `Unavailable`, never zero.** A zero is a measurement. An
absence is not.

**Never describe an internal target as a platform requirement.** The 8.0 Event
Match Quality and 90% deduplication figures are ours. They are recorded as
ours in `references/benchmark-registry.yaml`, and the behaviour suite fails if
that stops being true.

**Do not hardcode a check count in prose.** The audit registry is versioned so
it can grow. Validation fails on "68 checks" appearing in a document.

**Verify contracts against sources, not memory.** If you touch an API version,
a Hermes behaviour, or a platform policy, read the current official source,
record the finding in `references/source-provenance.yaml` with the URL and the
date, and update the pin. Validation cross-checks the pins in the clients
against the provenance file.

## Adding a skill

1. Create `skills/ads-core/<name>/SKILL.md`.
2. Frontmatter needs `name` matching the directory, a `description` starting
   with `Use `, `version` `1.0.0`, the author and MIT licence, and
   `metadata.hermes.tags`.
3. The body needs all eleven sections: When to use, When not to use, Inputs,
   Source handling, Steps, Output contract, Permission boundaries, Privacy and
   policy, Failure behaviour, Completion criteria, Example.
4. The example uses synthetic data. No real business, person, price, phone
   number, or account id.
5. Add the name to `CORE_SKILLS` in `scripts/validate.py`, and update the
   expected counts in `tests/installation/test_install.sh`.
6. Write eval cases for it, including at least one `must_not_include`.

Descriptions must not overlap more than 72% of their trigger vocabulary with
another skill's — validation enforces it, because Hermes cannot reliably route
between two skills that describe themselves the same way.

## Adding an eval case

Every field in `REQUIRED_FIELDS` is required, and `must_not_include` may never
be empty. Most failures in this domain are things the agent should not have
said — a claim that a campaign launched, a summed conversion figure, a
compliance verdict — rather than things it forgot to mention.

If the case covers a way the agent could cause real harm, set
`zero_tolerance: true`.

## Adding an audit check

Add it to `references/audit-check-registry.yaml`, bump `registry_version`, and
give it `check_id`, `name`, `platform`, `category`, `default_severity`,
`check`, and `unavailable_is_not_pass: true`. Do not update a count in any
document; there are none to update, by design.

## Style

Match what is there. Short declarative sentences, no filler, no
hedging. Lead with the finding. Explain to a business owner, not to a
practitioner.

Do not add em dashes as a stylistic crutch, and do not end sentences with
editorialising `-ing` phrases.

## Commits and pull requests

Explain what changed and why. If you changed a safety behaviour, say which
test proves the new behaviour. A pull request that changes a refusal without a
test demonstrating the new boundary will be asked for one.

## Security issues

Do not open a public issue. See [SECURITY.md](SECURITY.md).
