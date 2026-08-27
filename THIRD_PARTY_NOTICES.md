# Third-party notices

## Summary

This repository contains no third-party source code.

Both advertising API clients in `skills/integrations/` were written for this
repository against the published API contracts. They depend only on the Python
standard library. See [vendor/README.md](vendor/README.md).

## Hermes Agent

This profile is a distribution for **Hermes Agent** by **Nous Research**,
which is licensed under the **MIT License**.

- Repository: https://github.com/NousResearch/hermes-agent
- Tested against: Hermes Agent 0.20.6
- Tested tag: `v2026.8.27`
- Tested commit: `5fc308a70719a83cccdbba4c0e39c23f5a8239d5`
- Minimum supported: 0.20.0 (tag `v2026.8.3`)

No Hermes source code is copied into this repository. The manifest schema,
profile-metadata schema, installer behaviour, and configuration keys were
verified by reading the installed Hermes source tree at those revisions; the
findings are recorded in
[references/source-provenance.yaml](references/source-provenance.yaml).

## Platform APIs

This profile calls two third-party APIs in a read-only capacity. Neither is
redistributed, and no SDK or client library from either vendor is included.

**Google Ads API** — pinned to v25 (REST). Use is subject to Google's terms
and policies. A developer token is obtained by the operator from Google; none
is shipped, shared, or proxied by this repository.

- https://developers.google.com/google-ads/api/docs/release-notes
- https://developers.google.com/google-ads/api/docs/oauth/access-model
- https://support.google.com/adspolicy/answer/6169371

**Meta Marketing API** — pinned to v26.0. Use is subject to Meta's Platform
Terms, Developer Policies, and Advertising Standards. Access tokens are
obtained by the operator from Meta; none is shipped.

- https://developers.facebook.com/docs/marketing-apis/
- https://developers.facebook.com/devpolicy/
- https://transparency.meta.com/policies/ad-standards/

Google Ads, Meta, Facebook, and Instagram are trademarks of their respective
owners. This project is not affiliated with, endorsed by, or sponsored by
Google or Meta.

## Runtime dependencies

None. The installed payload imports only the Python standard library.

## Development dependencies

**PyYAML** — MIT License. Used by `scripts/validate.py`,
`scripts/run_evals.py`, and parts of `tests/`. Not part of the installed
payload.

- https://github.com/yaml/pyyaml

## GitHub Actions

CI uses `actions/checkout` and `actions/setup-python`, both MIT-licensed by
GitHub, pinned to full commit SHAs in
[.github/workflows/ci.yml](.github/workflows/ci.yml). Neither is
redistributed here.

## This repository

Copyright (c) 2026 TakiGPT AI Inc. Licensed under the MIT License; see
[LICENSE](LICENSE).

The MIT licence permits use, modification, and redistribution provided the
copyright notice and permission notice are retained. It does not require a
fork to retain any link, branding, or attribution beyond that notice.
