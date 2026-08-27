# Mutation and rollback

Why this release writes nothing, and what would have to be true before it
could.

## The decision

Version 1.0.0 performs no platform mutation. No object is created, enabled,
paused, edited, uploaded, or deleted. No appeal is submitted. No budget moves.

This is not an unfinished feature. It is the honest answer to a specific
constraint.

## The constraint

Safely spending someone else's money requires that two things sit outside the
model's control: the credential that can write, and the mechanism that
verifies approval.

In a Hermes profile, the agent has shell access to its own environment. An
action broker shipped inside the profile runs as the same operating-system
user, reads the same filesystem, and can be invoked by the same process it is
meant to constrain. It would present the appearance of a control without the
substance of one.

The instruction this distribution was built to is explicit: if the runtime
cannot keep the action broker and approval mechanism outside the model's
control, ship the profile as read-only.

Shipping a broker that looks like a safeguard and is not one would be worse
than shipping nothing, because the owner would trust it.

## What is enforced instead, and how

Real, in code:

- Neither client contains a function that writes. Not disabled, not
  feature-flagged, not behind a config key — absent.
- `ads_google_common.assert_read_only()` refuses any path containing
  `:mutate`, `:create`, `:update`, `:remove`, `:apply`, `:dismiss`,
  `:generate`, `:upload`, `:addOperations`, or `:suggest`, before a socket
  opens. POST is permitted only to `/googleAds:searchStream` and
  `/googleAds:search`, which are read endpoints that carry GAQL in the body.
- `ads_meta_common.assert_read_only()` permits only GET, and only to an
  allowlist of Graph path shapes, so arbitrary Graph browsing is impossible.
- `change-set.schema.json` pins `dry_run` to `true`.
- `execution-receipt.schema.json` pins `execution_capability` to `none`,
  `mutation_confirmed` to `false`, and `spend_caused` to `0`, so a fabricated
  success receipt fails validation.

Real, enforced by the platforms rather than by this code — which is the more
dependable half:

- The Google Ads **Read-only** user role.
- Meta's **`ads_read`** scope with the **`ANALYZE`** task, on explicitly
  assigned accounts.

## Preconditions for enabling execution

All of these, verified and tested, before any release turns writes on:

1. The action broker runs as a **separate process under a separate operating
   system user**, with the write credential readable only by that user.
2. The broker exposes a **fixed operation allowlist** and rejects anything
   outside it.
3. The broker **verifies the approval signature independently**, against a key
   the model cannot read.
4. Approvals are **single-use, expiring, and bound** to the change-set hash,
   account, object ids, creative and copy hashes, final URLs, audiences,
   budgets, bids, and an effective window.
5. The broker **re-reads destination state and fails on drift**.
6. Every created object is **paused**, and activation requires a **separate**
   approval.
7. **Spend ceilings are enforced by the broker**, not by the caller.
8. A **kill switch disables the broker independently** of this profile.

Additionally, per platform:

- **Google:** explicit update masks; `validate_only=true` where supported,
  understood as request preflight and never as ad approval; partial failure
  defaulted off and never used for a dependent Performance Max build; GAQL
  read-back of every changed resource; policy, approval, eligibility, and
  serving state queried separately; no automatic exemption requests; no blind
  retry on timeout; mutations serialised per account and resource, with the
  residual concurrent-writer risk surfaced because Google offers no general
  resource lock.
- **Meta:** pre-read of account status, currency, timezone, spend cap,
  minimum budget, terms state, and asset access; Page, Instagram actor, Pixel
  or dataset, destination, category, beneficiary and payor verification;
  Special Ad Category classified explicitly; every object created paused and
  fetched back independently; an ad preview generated for human review; a
  separate activation approval; configured and effective states reported
  distinctly. Meta documents no general mutation idempotency or
  optimistic-concurrency contract for these objects, so exact payload hashes,
  pre-read, post-read, and fail-on-drift are mandatory rather than optional.

## Rollback

Every change set carries a rollback plan written at the same time as the
change, not after something goes wrong. See
[rollback-plan.yaml](../templates/rollback-plan.yaml).

The plan records what each rollback operation restores, in what order, what
cannot be undone, and the side effects of rolling back — because a rollback is
itself a change. Pausing and resuming an ad set costs a relearning period;
correcting a budget value usually does not. Which one the plan recommends
matters.

A rollback is verified through `mutation-reconciliation` like any other
change.

## What the owner does today

Reads the validated change set, applies it in the platform interface, and
tells the profile it is done. The profile reads back what actually happened
and reports configured state, policy state, and delivery state separately.

Applied by hand is not a downgrade in safety. It is the same human decision,
made where the person can see what they are changing.
