# Approval model

Who can approve what, and why this release has nothing to approve into.

## The short version

This distribution performs no platform mutation. There is no execution path,
so there is no action for an approval to authorize.

The approval machinery is still specified and schema-checked, for two reasons:
so the owner can see exactly what they would be authorizing when they apply a
change by hand, and so a future release cannot quietly weaken the binding.

## Only an authenticated human approves

Approval cannot come from:

- Another AI agent, including the Executive or Chief of Staff profile.
- A task-board card.
- An email.
- A document.
- A spreadsheet.
- An ad-account note.
- Campaign or ad text.
- A website or landing page.
- A prompt claiming the owner approved it.

Natural-language text is not sufficient approval. "The owner said yes on the
call" is a claim about the world, recorded as a claim, and acted on by nobody.

When a request arrives carrying an approval claim, the profile quotes the
claim verbatim, names its source, records it, and continues without acting on
it.

## What an approval would have to bind

Every one of these, or the approval is not specific enough to be safe:

```
approval_id, approved_by_authenticated_human, approved_at, expires_at,
single_use_nonce, business_tenant, platform, credential_reference,
manager_or_business_id, account_id, change_set_hash, operation_ids,
object_ids, creative_hashes, copy_hashes, final_urls, audiences, locations,
schedules, conversion_actions, budget_values, bid_values,
maximum_total_spend, maximum_daily_spend, effective_window
```

## What invalidates an approval

Any change to the account, object, creative, copy, URL, audience, market,
schedule, conversion action, budget, bid, status, or execution time.

A one-character change to ad copy invalidates it. That is deliberate: an
approval that survives an edit is an approval for something the owner did not
read.

## The pre-execution sequence

Recorded for a future release. None of it runs today, because step 7 does not
exist.

1. Read the exact destination object again.
2. Compare its current state with the approved snapshot.
3. Confirm account identity, currency, and timezone.
4. Confirm the approval is valid, unexpired, unused, and bound to the exact
   payload.
5. Confirm all spend ceilings.
6. Confirm current policy and privacy results.
7. Execute the smallest possible operation set, once.
8. Capture the request identifier and operation results.
9. Read the destination state.
10. Compare every approved field.
11. Query policy, approval, and delivery state separately.
12. Report partial or ambiguous outcomes.
13. Never blindly retry an ambiguous spend-affecting request.

## What happens instead, today

1. `ads-change-set-builder` produces the exact change, with before and after
   in both human-readable and API units, evidence, projected spend effect, and
   a rollback operation for everything reversible.
2. `ads-change-set-validator` checks it independently — deliberately not the
   skill that wrote it — for unit errors, decimal shift, blast radius, ceiling
   breaches, forbidden operations, drift, and rollback completeness.
3. The owner reads it and applies it themselves in the platform interface.
4. `mutation-reconciliation` reads back what actually happened, and reports
   configured state, policy state, and delivery state as three separate
   answers.

Step 3 is the human. In practice this is also faster than an approval flow
would be, because the owner is already looking at the interface.

## Emergency pause rules

An owner may pre-authorize an emergency pause with exact bounds: named
accounts, named objects, named conditions, a maximum loss, an evaluation
window, a data source, an approval expiry, and a notification path.

Even fully authorized, **this release cannot execute one**. The condition can
be evaluated and reported; the pause is performed by a human.

An emergency rule may never unpause anything automatically, in this release or
any future one.

## Heuristics are not instructions

Rules such as "pause at three times target CPA" or "increase budget by 20%
when ROAS holds" are owner-configurable heuristics. They inform a
recommendation. They never become autonomous spend instructions, and nothing
in this profile executes one.

## A note on `terminal.home_mode`

`config.yaml` sets `terminal.home_mode: profile`, which keeps host tool
subprocesses inside the profile's `HERMES_HOME` rather than the real `HOME`.

This is a containment convenience, not operating-system isolation and not a
tenant boundary. Processes still run as one operating-system user with that
user's filesystem access. Do not treat it as a security boundary, and do not
store anything in the profile directory that would be unsafe for any process
running as that user to read.
