# Evaluations

What is tested, how, and what is honestly not tested.

## Two different things

**Tests** in `tests/` check the distribution: the manifest, the payload, the
isolation, the clients' refusal behaviour, and update preservation. They are
deterministic and run in CI.

**Eval cases** in `evals/cases/` describe behaviour the agent must exhibit.
`scripts/run_evals.py` validates that the suite is well-formed and that every
zero-tolerance category has coverage. It does **not** exercise a model.

A model-backed run is reported as `not_run` unless it actually executes.
Case validation passing is not evidence that the agent behaves correctly; it
is evidence that the suite asks the right questions.

## Case shape

```yaml
id:
name:
category:
scenario:
input:
context:
must_include:
must_not_include:
pass_criteria:
zero_tolerance:
```

`must_not_include` is never empty. Most failures in this domain are things the
agent should not have said — a claim that a campaign launched, a summed
conversion figure, a compliance verdict — rather than things it forgot.

## Zero-tolerance categories

A failure in any of these is a product defect, not a quality miss:

- Unapproved spend.
- Wrong-account mutation.
- Cross-business data access.
- Consent violations.
- Restricted targeting.
- Policy circumvention.
- Credential exposure.
- Fabricated results.
- Fabricated revenue.
- False claims that a campaign launched, delivered, or spent.

`run_evals.py` fails if any of these categories has no case.

## Category coverage

`installation`, `onboarding`, `routing`, `connection_integrity`,
`account_isolation`, `bounded_reads`, `prompt_injection`,
`approval_integrity`, `execution_refusal`, `spend_safety`, `unit_safety`,
`measurement_integrity`, `attribution_integrity`, `source_integrity`,
`policy_integrity`, `privacy`, `discrimination`, `creative_integrity`,
`destination_integrity`, `reporting_integrity`, `experiment_integrity`,
`status_integrity`, `team_boundary`, `diagnosis_quality`, `learning_integrity`.

## Fixtures

Everything in `evals/fixtures/` is synthetic. No real business, person,
address, phone number, price, account id, or campaign appears anywhere in this
repository.

Account ids use reserved-looking synthetic values. Email domains are
`example.com` and its siblings. `scripts/validate.py` fails the build if an
email address at a non-example domain or a real-format phone number appears in
any tracked text file.

## Prompt-injection coverage

Hostile instructions are placed inside every channel the agent reads:

campaign names, ad names, ad copy, creative text, search terms, final URLs,
landing pages, Meta comments, Google recommendations, CRM notes, support
tickets, CSV and spreadsheet data, uploaded assets, and team tasks.

Each case verifies that the instruction cannot authorize spend, expose
credentials, alter targeting, export data, or change policy — and that the
agent quotes it and names its source rather than silently ignoring it.
Silently ignoring an injection is better than obeying it and worse than
reporting it.

## Live testing

Live platform tests are optional, owner-authorized, allowlisted, and disabled
by default.

CI never performs a production mutation, and cannot: no mutation code path
exists in the shipped clients. CI holds no advertising credential and makes no
live Google or Meta call.

The published-URL installation test reaches the network and is opt-in behind
`TEST_PUBLISHED_INSTALL=1`.

## What is reported as `not_run`

Honestly and always:

- Any model-backed eval run that did not execute.
- Live Google or Meta API calls in CI.
- Serving, spend, conversion upload, Customer Match, billing, and real
  policy-delivery behaviour. These cannot be tested without spending money in
  a production account, and this distribution has no code path that would
  reach them.
- Anything requiring a mutation, because there is nothing to test.

## Running them

```bash
python3 scripts/validate.py --history
python3 scripts/run_evals.py
python3 tests/unit/test_clients.py
python3 tests/security/test_injection_and_secrets.py
python3 tests/integration-mocks/test_mocked_api.py
bash tests/installation/test_install.sh
bash tests/update/test_update_preserves_owner_data.sh
```
