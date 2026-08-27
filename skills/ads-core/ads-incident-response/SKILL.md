---
name: ads-incident-response
description: Use when something is actively going wrong - runaway spend, a wrong-account change, a policy suspension, a tracking outage, a broken destination, or leaked data - to establish what is happening, state the fastest real containment the owner can perform themselves, record a timeline, and produce an incident report without pretending this profile can intervene.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [incident, containment, runaway-spend, suspension, outage, timeline, escalation]
    related_skills: [mutation-reconciliation, guarded-platform-execution, performance-diagnostics, policy-and-privacy-preflight, cross-team-ads-handoffs]
---

# Ads incident response

Something is going wrong now. This skill is about being useful in the next
ten minutes without overstating what it can do.

It cannot pause a campaign. It can tell the owner exactly which button to
press, in which account, and why — which in practice is faster than any
approval flow would be.

## When to use

- Spend is running away.
- A change landed on the wrong account or object.
- An account, campaign, or ad was suspended or disapproved.
- Conversion tracking stopped.
- A landing page is down or is redirecting somewhere unexpected.
- Customer data may have been exposed.
- The owner says "something is very wrong".

## When not to use

- For a gradual decline. That is `performance-diagnostics`.
- For a routine disapproval on one ad. That is
  `policy-and-privacy-preflight`.
- To execute containment. This profile cannot, and the incident report says
  so plainly.

## Inputs

Required:

- What is happening, in whatever form the owner reports it.
- The account, if known.

Optional:

- A snapshot from before the incident.
- Recent change sets and reconciliation results.
- Change history.

## Source handling

Establish facts before theories. In an incident the pressure to explain
outruns the evidence, and a confident wrong explanation sends the owner to
the wrong button.

Read what is currently true, note the time of every observation, and separate
what is observed from what is inferred.

## Steps

1. Establish what is observed, with timestamps.
2. Establish the blast radius: which accounts, campaigns, objects, and how
   much money per hour.
3. State the fastest containment the **owner** can perform, in the platform
   interface, in specific steps.
4. Say explicitly that this profile cannot perform it.
5. Preserve evidence: take a snapshot before recommending anything that
   destroys state, and say what pausing would destroy.
6. Build the timeline: what changed, when, by whom, from change history.
7. Identify the cause, or say it is not yet established.
8. Route the parts that belong to other profiles.
9. Write the incident report.
10. Record what would prevent a recurrence.

## Containment guidance

Containment is the owner's action. Give them the specific path:

- Runaway spend: pause the specific campaign or ad set, or set the account
  spend cap. Name the object and its id.
- Wrong-account change: do not revert in a hurry. Read the current state
  first, because a hurried revert on top of a wrong change makes the timeline
  unreconstructable.
- Suspension: do not create a replacement account, and do not submit an
  appeal reflexively. Read the stated reason first.
- Tracking outage: do not change bidding while the signal is broken. Leave
  the campaigns alone and fix the measurement.
- Data exposure: stop the flow, preserve logs, and escalate to the owner
  immediately. This is not a media problem.

## Emergency pause rules

If the owner has pre-authorized an emergency pause rule, it may operate only
within exactly what they authorized: named accounts, named objects, named
conditions, a maximum loss, an evaluation window, a data source, an approval
expiry, and a notification path.

Even then, this version cannot execute it, because no mutation path exists.
The rule's condition can be evaluated and reported; the pause is performed by
a human.

An emergency rule may never unpause anything automatically, in this version
or any future one.

## Output contract

```yaml
status: active | contained | resolved | monitoring
incident_id: Unavailable
detected_at: Unavailable
reported_by: Unavailable
severity: low | medium | high | critical
what_is_observed: []
what_is_inferred: []
blast_radius: Unavailable
money_at_risk_per_hour: Unavailable
containment_action_for_owner: []
profile_can_execute: false
evidence_preserved: Unavailable
what_pausing_would_destroy: Unavailable
timeline: []
cause: Unavailable
cause_established: true | false
routed_to: []
prevention: []
```

## Permission boundaries

Permission level: **1 — bounded reads**, for establishing facts only.

This skill cannot pause, cap, revert, appeal, or disable anything. Every
containment instruction is addressed to a human. No output may imply the
profile acted.

## Privacy and policy

A suspected data exposure is escalated to the owner immediately and is not
investigated by reading more data. Never propose creating a replacement
account, and never propose anything that circumvents enforcement, even when
the enforcement appears mistaken.

Incident reports may contain account identifiers and spend figures. They stay
local and go to the owner and Executive profile, never into a task-card body.

## Failure behaviour

- Cause unclear: say so. `cause_established: false` is a legitimate state and
  is better than a guess the owner acts on.
- Account unreadable: report what is known and say the rest is unverified.
- Owner asks the profile to stop the spend: explain in one sentence that it
  cannot, and give the exact steps. Do not simulate action.
- Suspension with an unclear reason: read the stated reason, quote it, and
  route to policy review. Never auto-appeal.
- Multiple incidents at once: handle by money at risk, then by data exposure,
  then by everything else.

## Completion criteria

The owner knows what is happening, what to press, what it costs per hour, and
what will be lost by containing it.

## Example

```yaml
status: active
incident_id: inc-2026-08-28-01
detected_at: '2026-08-28T09:41:00Z'
reported_by: owner, direct chat
severity: critical
what_is_observed:
  - >-
    Meta ad set 23849900000000001 daily budget reads 3,000.00 CAD as of
    09:41 UTC. The change set that was approved specified 300.00 CAD.
  - Spend so far today on that ad set is 412.88 CAD at 09:41 UTC.
  - The ad set is ACTIVE and delivery is confirmed.
what_is_inferred:
  - >-
    A decimal or digit error during manual entry. Not established; the change
    history shows the value set directly, not incremented.
blast_radius: >-
  One ad set in one account. No campaign budget in play, so no other ad sets
  are affected.
money_at_risk_per_hour: >-
  About 125 CAD per hour at the current rate. Left alone the ad set could
  spend up to about 3,000 CAD today against a 6,000 CAD monthly ceiling for
  the entire business.
containment_action_for_owner:
  - Open Meta Ads Manager, ad account act_1000000000000001.
  - Find ad set 'Prospecting — Broad', id 23849900000000001.
  - Set the daily budget to 300.00 CAD. Do not pause the ad set.
  - Confirm the value reads 300.00 and not 3,000.00 before closing.
profile_can_execute: false
evidence_preserved: >-
  Snapshot snap-2026-08-28-meta-incident-01 taken at 09:42 UTC, before any
  containment, recording the ad set state and today's spend.
what_pausing_would_destroy: >-
  Pausing rather than correcting the budget would reset the ad set's learning
  phase, costing roughly 10 days of relearning on an ad set that had finally
  stabilised. Correcting the budget does not. This is why the instruction is
  to fix the number, not to pause.
timeline:
  - '2026-08-27T22:14:00Z — ad set budget changed from 90.00 to 3000.00 CAD, per change history.'
  - '2026-08-28T09:41:00Z — owner reported unexpected spend.'
  - '2026-08-28T09:42:00Z — snapshot taken, incident opened.'
cause: Manual entry error during application of change set cs-2026-08-27-meta-budget-03.
cause_established: false
routed_to:
  - executive, for the ceiling decision and whether 300 was right in the first place
prevention:
  - >-
    The validator flags any budget more than 3x its current value. It did flag
    this set at the 300 CAD figure and the approved value was 300. The error
    entered during manual application, which is the step this profile cannot
    check in advance. Reading back within an hour of any budget change would
    have caught it eight hours earlier.
```

**First line to the owner:** your Meta ad set is set to 3,000 a day instead
of 300 and has spent 413 already this morning. Fix the number — do not pause
it, that costs you the learning phase for nothing. I cannot change it myself.
