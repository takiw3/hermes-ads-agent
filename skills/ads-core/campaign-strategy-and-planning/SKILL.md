---
name: campaign-strategy-and-planning
description: Use to turn a business goal and owner economics into a complete media plan - objective, campaign architecture, primary conversion, audience hypothesis, exclusions, creative requirements, landing page, tracking prerequisites, budget period and ceiling, bid strategy, target economics, test plan, launch prerequisites, and the policy and privacy checks that must pass before anything is built.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [strategy, media-plan, campaign-architecture, objectives, launch-prerequisites]
    related_skills: [ads-operating-onboarding, budget-and-bidding-analysis, meta-campaign-and-audience-strategy, google-search-and-keyword-strategy, conversion-tracking-and-attribution, campaign-build-preview]
---

# Campaign strategy and planning

The plan that comes before any campaign exists. It states what is being
bought, for whom, at what price, measured how, and what has to be true before
a single dollar moves.

A plan is not a campaign. Nothing here creates, launches, or spends.

## When to use

- A new offer, market, or platform is being considered.
- An account is being rebuilt after an audit.
- The owner wants to know what a budget would buy before committing it.
- An existing structure cannot support the goal and needs redesign.

## When not to use

- The account is running and the question is optimisation. That is an audit
  and diagnostics.
- Tracking is broken. Fix measurement first; a plan measured badly fails
  invisibly.
- The offer is undefined or the price is a range. Send it back to the owner
  or Marketing.

## Inputs

Required:

- Business goal and the offer, with its exact price.
- Contribution margin, target CAC or ROAS, and payback expectation.
- Budget period and ceiling.
- Markets, languages, and currency.

Optional:

- Historical performance from an audit.
- Prior experiments and their verified results.
- Seasonality and promotion calendar.
- Competitor positioning from research.

## Source handling

Economics come from the owner's confirmed operating profile, never from an
industry benchmark. Benchmarks are used only to sanity-check a plan, cited
from `references/benchmark-registry.yaml` with their publication and
expiration dates, and never presented as what this business will achieve.

Automation features — Performance Max, Advantage+, broad match, automated
creative, audience expansion, automated bidding — are assessed on evidence.
They are options, not defaults, and not things to avoid on principle either.

## Steps

1. Restate the business goal in money: how many customers, at what cost, by
   when, within what ceiling.
2. Check feasibility against the economics before designing anything. If the
   target CAC is below what the market plausibly costs, say so now.
3. Choose the objective and the primary conversion event. One primary event.
4. Name secondary events as observational only.
5. Design the campaign architecture: campaigns, ad groups or ad sets, and why
   the split exists. Every split must earn itself by control or by budget.
6. State the audience hypothesis and the exclusions.
7. State creative requirements: formats, volume, and refresh cadence.
8. State the landing page and what must be true about it.
9. State the tracking prerequisites. A plan that cannot be measured is not a
   plan.
10. Set the budget period, ceiling, and bid strategy, with the learning
    requirement stated.
11. Define the test plan and the stop conditions.
12. List launch prerequisites as a checklist that must be complete before
    anything is built.
13. Run the policy and privacy checks.

## Output contract

```yaml
status: complete | needs_input | blocked
business_goal: Unavailable
offer_reference: Unavailable
platform: Unavailable
account_reference: Unavailable
markets: []
objective: Unavailable
primary_conversion: Unavailable
secondary_observational_events: []
audience_hypothesis: Unavailable
exclusions: []
campaign_structure: Unavailable
creative_requirements: Unavailable
landing_page: Unavailable
tracking_requirements: []
budget_period: Unavailable
budget_ceiling: Unavailable
bid_strategy: Unavailable
target_economics: Unavailable
test_plan: Unavailable
launch_prerequisites: []
policy_checks: []
privacy_checks: []
feasibility_assessment: Unavailable
approval_required: true
```

## Permission boundaries

Permission level: **2 — local plans and previews**.

A plan is a local artifact. It creates nothing. Building it into platform
objects requires `campaign-build-preview`, an approval bound to the exact
payload, and a human applying it. In this version, applying is always a human
action.

## Privacy and policy

Targeting proposals are checked against prohibited targeting before they are
written down, not after. Protected characteristics and their close proxies
are never used as targeting criteria.

If the offer falls in a regulated or restricted category — financial,
housing, employment, health, gambling, political, social issues — the plan is
marked `human_review_required` and no structure is proposed until the owner
confirms the category and the disclosures.

## Failure behaviour

- Margin or target unavailable: `needs_input`. A plan without economics is a
  guess with formatting.
- Target CAC implausible for the market: produce the plan, but lead with the
  feasibility problem and state what would have to change — price, margin,
  offer, or expectation.
- Budget below the minimum that could produce a readable result: say so,
  state the minimum and why, and let the owner decide.
- Tracking prerequisites unmet: `blocked` for launch, with the Developer
  handoff attached. The plan can still be written.
- Regulated category: `human_review_required` before any structure.

## Completion criteria

A plan an owner could hand to anyone competent, who would build the same
thing, measure it the same way, and know when to stop.

## Example

```yaml
status: complete
business_goal: 25 new booked jobs per month at or below 85 CAD acquisition cost
offer_reference: offer-catalog:emergency-callout
platform: google_ads
account_reference: google:acct-primary
markets: [CA-ON-Toronto]
objective: lead generation, phone calls and form submissions
primary_conversion: booked_job_form_submission
secondary_observational_events: [phone_call_60s, quote_request]
audience_hypothesis: >-
  High-intent local search at time of need. Intent is expressed in the query,
  so audience layering adds little and narrows reach.
exclusions: [existing customers list is not used; no customer data is uploaded]
campaign_structure: >-
  One search campaign, three ad groups split by service type because the ad
  copy and landing page differ per service. No further split; a fourth ad
  group would divide 40 clicks a day into unreadable segments.
creative_requirements: >-
  Three responsive search ads per ad group, 12 headlines and 4 descriptions
  each, service-specific. Refresh on measured fatigue, not on a calendar.
landing_page: >-
  Per-service page with the exact price shown, a visible phone number, and a
  form above the fold on mobile.
tracking_requirements:
  - booked_job_form_submission defined as primary, deduplicated, value set
  - phone call conversions configured with a 60-second threshold
  - conversion currency CAD matching the account
budget_period: monthly
budget_ceiling: 2500 CAD per month, 82 CAD per day
bid_strategy: >-
  Maximize conversions with no target CPA for the first 30 days. The account
  has no reliable conversion history, so a target set now would be a guess
  imposed on the algorithm.
target_economics: >-
  85 CAD target CPA. Contribution margin 46% on an average 340 CAD job, so
  break-even acquisition cost is about 156 CAD. Target leaves real headroom.
test_plan: >-
  One variable at a time after the first 30 days. First test is landing page
  with price shown versus price on request.
launch_prerequisites:
  - conversion action verified firing once per submission
  - landing pages live and passing mobile check
  - negative keyword list applied
  - exact price confirmed by Marketing and matching the landing page
policy_checks: [no restricted category; no personal-attribute language in copy]
privacy_checks: [no customer list used; no audience upload; consent unaffected]
feasibility_assessment: >-
  Plausible. At 82 CAD daily and an expected 3.50 to 5.00 CAD cost per click,
  roughly 16 to 23 clicks a day. At a 12% conversion rate that is about 2 to 3
  leads a day, which reaches 25 booked jobs a month if roughly a third of
  leads book. Every number here is an assumption, and the first 30 days
  replace them with measurements.
approval_required: true
```

**Note to the owner:** the feasibility figures above are assumptions, not
forecasts. The plan is built so that the first month replaces each of them
with a real number. If cost per click comes in above 7 CAD, the whole plan
needs revisiting rather than more budget.
