---
name: experiment-design-and-readout
description: Use to design a controlled advertising test and to read it out honestly - one hypothesis, control and treatment, primary and guardrail measures, randomization unit, minimum sample and runtime, decision rule pre-registered before launch, conversion-lag and learning-state handling, contamination risks, and a refusal to stop early on favourable partial results.
version: 1.0.0
author: Taki Wong / TakiGPT AI Inc.
license: MIT
metadata:
  hermes:
    tags: [experiments, testing, hypothesis, sample-size, pre-registration, causality]
    related_skills: [campaign-strategy-and-planning, spend-scenario-modeling, ads-learning-ledger, paid-media-reporting]
---

# Experiment design and readout

Most advertising "tests" are two things changed at once, stopped when the
result looked good, and remembered as a finding. This skill prevents that.

An experiment answers one question. If it answers none, that is a result too.

## When to use

- A decision depends on something the account does not yet know.
- Two credible options exist and argument will not settle it.
- Before rolling a change out account-wide.
- Reading out a test that has finished.

## When not to use

- The answer is already known from the learning ledger or the audit.
- The account has too little volume for any test to conclude. Say so instead.
- The change is a fix rather than a bet. A broken tag is repaired, not tested.
- To justify a decision already made. That is not an experiment.

## Inputs

Required:

- The decision the experiment informs.
- The hypothesis, as a single testable statement.
- Current baseline performance and volume.
- The budget available for the test.

Optional:

- Platform experiment tooling availability.
- Prior related learnings.
- Seasonality that would confound the window.

## Source handling

The baseline comes from a snapshot with a stated window. The decision rule is
written before the test runs and is not revised afterwards.

Conversion lag sets a floor on runtime: a test cannot be read until its
conversions have had time to arrive.

Learning state matters. A change that resets learning makes the first days of
the treatment unrepresentative, and the readout must exclude or account for
that period.

## Steps

1. State the decision, then the single hypothesis.
2. Define control and treatment. Exactly one thing differs.
3. Define the primary measure. One.
4. Define guardrail measures that would make a "win" unacceptable.
5. Define the randomization or split unit, and check it does not leak.
6. Compute the minimum sample from the baseline rate and the effect size
   worth detecting.
7. Set the minimum runtime, including the conversion-lag allowance and any
   learning period.
8. Pre-register the decision rule and the analysis method.
9. List contamination risks: shared audiences, shared budgets, spillover,
   seasonality.
10. Set the stop conditions, and name the owner.
11. At readout, apply the pre-registered rule. Report the result including
    "no conclusion".

## Output contract

```yaml
status: designed | running | concluded | inconclusive | blocked
experiment_id: Unavailable
decision_informed: Unavailable
hypothesis: Unavailable
control: Unavailable
treatment: Unavailable
variables_changed: 1
primary_measure: Unavailable
guardrail_measures: []
eligibility_rules: Unavailable
randomization_unit: Unavailable
planned_budget: Unavailable
minimum_sample: Unavailable
minimum_runtime: Unavailable
conversion_lag_assumption: Unavailable
learning_state_handling: Unavailable
contamination_risks: []
decision_rule: Unavailable
analysis_method: Unavailable
stop_conditions: []
owner: Unavailable
approval: Unavailable
result: Unavailable
result_confidence: low | medium | high
conclusion_supported: true | false
```

## Permission boundaries

Permission level: **2 — local plans and previews**.

Designing an experiment creates a document. Configuring one in a platform is
a spend-affecting change requiring approval, and in this version a human
applies it. `experiment_configured` and `experiment_concluded` are separate
states from anything this skill can produce on its own.

## Privacy and policy

Randomization never uses a protected characteristic or a close proxy for one.
Geographic splits are checked against that standard, because geography can
proxy for protected characteristics in some markets.

No individual is tracked across the experiment. Splits are made at the
platform's unit, not at a person the profile identifies.

## Failure behaviour

- Volume too low for the minimum sample: `blocked`. State how long it would
  take at current volume and let the owner decide whether it is worth it.
- More than one variable differs: refuse to call the result causal. Report it
  as an observation.
- Owner wants to stop early on a favourable partial result: decline, explain
  that early stopping on a favourable look is how false positives enter a
  business's permanent beliefs, and offer the date the test can be read.
- Result does not reach the decision rule: report `inconclusive`. That is a
  legitimate outcome and is recorded as one.
- Contamination detected mid-flight: report it, and say what it does to the
  reading.
- Seasonality crosses the window: flag it before launch, not at readout.

## Completion criteria

At design: a plan whose decision rule is written down before anything runs.
At readout: an honest application of that rule, including "we did not learn
anything".

## Example

```yaml
status: designed
experiment_id: exp-2026-09-lp-price
decision_informed: >-
  Whether to show the flat price on the landing page or require a quote
  request, across all search campaigns.
hypothesis: >-
  Showing the flat 149 CAD price above the fold increases booked jobs per
  click, because the main hesitation in an emergency is bill uncertainty.
control: Current page, price shown only after the form.
treatment: Identical page with the flat price above the fold on mobile.
variables_changed: 1
primary_measure: booked jobs per click
guardrail_measures:
  - Lead quality as judged by Sales, since cheaper-seeming offers can attract
    worse-fit enquiries.
  - Cost per click, to detect any auction-level side effect.
eligibility_rules: All traffic from the three search ad groups. No exclusions.
randomization_unit: >-
  Google Ads experiment at campaign level with a 50/50 split. Not a
  page-level A/B tool, because the account's own conversion tracking is what
  will be read and it must attribute cleanly to each arm.
planned_budget: 2,500 CAD over the test window, unchanged from current spend.
minimum_sample: >-
  Baseline booked-job rate is about 12% of clicks. Detecting a 20% relative
  improvement at reasonable confidence needs roughly 380 conversions per arm.
minimum_runtime: >-
  About 8 weeks at current volume. This is the honest number and it is longer
  than the owner will like.
conversion_lag_assumption: >-
  18% of conversions arrive after the click day. The final 7 days are excluded
  from the readout window.
learning_state_handling: >-
  A landing-page change does not reset bid-strategy learning, so no learning
  period is excluded. If the treatment had changed the conversion action, it
  would.
contamination_risks:
  - >-
    Returning visitors may see both pages across sessions. At this volume the
    effect is small but it biases toward no difference.
  - >-
    October is a seasonal peak in this market. The window crosses into it, so
    both arms rise together; the comparison holds but the absolute numbers
    will not generalise to other months.
decision_rule: >-
  Adopt the treatment if booked jobs per click is at least 15% higher and
  Sales reports no drop in lead quality. Keep the control otherwise. Written
  2026-08-27, before launch, and not to be revised after results are seen.
analysis_method: >-
  Compare booked jobs per click between arms over the full window minus the
  final 7 days. No interim readouts before week 6.
stop_conditions:
  - Either arm's cost per booked job exceeds 156 CAD, the break-even figure.
  - Sales reports a material drop in lead quality at any point.
owner: executive
approval: required before configuration; not yet granted
result: Unavailable
result_confidence: low
conclusion_supported: false
```

**Note to the owner:** eight weeks is a long time and the honest alternative
is not a shorter test, it is no test. At your volume a four-week read would
have roughly a coin-flip chance of pointing the wrong way, and you would then
roll that answer out across every campaign.
