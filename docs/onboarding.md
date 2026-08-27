# Onboarding

What happens the first time you talk to the Ads profile.

## Installation does not start this

Installing the profile copies files. It does not connect an account, ask a
question, or save anything. The profile sits in `not_configured` until you
open a conversation with it.

## The first conversation

Open it:

```bash
hermes -p ads chat
```

The profile will tell you in two sentences what it can do with no setup at
all, then ask **one question**. Not a form, not a numbered list of twenty
things. One question, then it waits.

It asks in the order that unblocks the most work:

1. Business and offers, with exact prices.
2. Economics: margin, lifetime value, refund profile.
3. Goals and targets.
4. Spend ceilings.
5. Accounts.
6. Conversion definitions.
7. Approvals and reporting cadence.

Full coverage is listed in the `ads-operating-onboarding` skill.

## What it will not ask twice

Anything the Executive profile or a verified business profile already
established. If another profile knows your timezone, this one does not ask for
it.

If a delegated task already carries enough verified context to do the work,
the profile does the work rather than forcing an interview to satisfy a
checklist.

## Exact prices, not ranges

The profile will push back on a price range. A range cannot go in an ad,
breaks landing-page message match, and makes every margin calculation a guess.
If you genuinely have variable pricing, say so and it will record the
structure rather than a fake single number.

## What it saves, and when

Nothing until you have read a plain-language summary and confirmed it.

Then it writes one file: `local/ads-operating-profile.yaml`. That file is
yours. It survives `hermes profile update`, and the distribution never
overwrites it.

Every saved fact records its source (`owner_stated`, `platform_read`, or
`inferred`), the date it was confirmed, and who confirmed it. Facts you
estimated rather than measured are marked as estimates, and the profile says
so every time it uses one.

## What it will never store

Credentials. Customer records. Audience files. Raw click identifiers. Billing
information.

If you offer a customer list, it will decline and explain that it never holds
one.

## Partial onboarding is fine

You can stop halfway. The profile will do what it can with what it has, and
name the specific decisions that will stay generic until the gaps are filled.
It will not pretend a generic answer is a specific one.

## After onboarding

Connecting an advertising account is a separate, later step:

- [google-ads-setup.md](google-ads-setup.md)
- [meta-ads-setup.md](meta-ads-setup.md)

Until then the profile can still write copy, build briefs, design campaign
structures, model scenarios on numbers you supply, and check landing pages.
It just cannot see your accounts.
