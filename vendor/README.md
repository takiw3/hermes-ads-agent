# vendor/

**This distribution vendors no third-party code.**

The directory exists to make that explicit rather than leaving its absence
ambiguous.

## Why there is nothing here

Some Hermes profiles in this family derive an integration skill from an
upstream Nous Research skill and vendor a pinned copy with a checksum lock, so
that local modifications are auditable against the original.

The Ads profile has no upstream to derive from. Hermes ships no Google Ads or
Meta Marketing API skill, so both integration clients in
`skills/integrations/` were written for this repository from the published API
contracts recorded in
[../references/source-provenance.yaml](../references/source-provenance.yaml).

## Dependencies

Both clients use only the Python standard library — `urllib`, `json`, `re`,
`time`, `hashlib`, `pathlib`. Installing this profile installs nothing.

PyYAML is used by `scripts/validate.py`, `scripts/run_evals.py`, and parts of
the test suite. None of those ship in the installed payload, so the runtime
requirement stays at zero.

## If a future release vendors something

It must arrive with a `*.lock.yaml` recording the upstream repository, path,
tag, commit, retrieval date, per-file sha256 inventory, the local patches
applied, the licence, and the findings that justify a derivative existing at
all. `scripts/validate.py` would gain a `check_vendor_lock` step, and
[../THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) would gain the
corresponding notice.

Until then, the accurate statement is the one at the top of this file.
