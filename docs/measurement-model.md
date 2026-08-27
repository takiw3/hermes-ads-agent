# Measurement model

How this profile decides whether a number can be trusted, and what it does
when the answer is no.

## Measurement confidence comes first

Every report states measurement confidence before it states a performance
figure. When conversion data is unreliable, that is the headline, not a
footnote, and every performance finding drops to low confidence.

The reason is practical. Optimisation acts on the conversion signal. Bidding
toward a doubled signal does not just report wrongly, it spends wrongly, and
it does so with increasing confidence over time.

## The six outcome layers

These are separate things. They are never summed, never substituted for one
another, and never collapsed into "conversions".

1. **Platform-attributed conversions** — what Google or Meta claims it caused,
   under a stated attribution window.
2. **Analytics conversions** — what an analytics tool recorded, under its own
   model.
3. **CRM-qualified leads** — what the sales system recognised as a real
   enquiry.
4. **Sales opportunities** — what progressed.
5. **Closed revenue** — what was agreed.
6. **Collected payments** — what arrived in the bank.

Only the sixth is money. The gap between the first and the sixth is where
most paid-media self-deception lives.

## The cost layers

Media cost, production cost, agency cost, and software cost are reported
separately. A cost per acquisition computed on media alone is labelled as
media-only, because a business owner comparing it to their margin needs to
know what is missing.

## Every measure carries its definition

```
definition, source, account, date_range, timezone, currency,
attribution_setting, reporting_lag, numerator, denominator, filters,
observed_or_modeled, data_coverage, current_value, prior_value, change,
confidence, decision
```

A rate without a denominator is not reported. A 100% conversion rate on two
clicks is not a finding.

## Why Google and Meta conversions are never added

Three independent reasons, any one of which is sufficient:

1. The attribution windows differ. Google's default and Meta's default are
   different measurements of different things.
2. A customer who saw both platforms is counted by both.
3. Both may independently be inflated by duplicate event firing, in different
   amounts.

The profile reports them separately, always, and says why.

## Attribution is a model, not a fact

An attribution setting is a rule for assigning credit. Changing the rule
changes the numbers without anything changing in the business. Two reports on
different settings are not comparable and are never compared.

Modeled conversions are labelled `modeled`. Observed conversions are labelled
`observed`. They are not the same evidence.

## Conversion lag

Conversions arrive after the click. The most recent days of any window are
incomplete, and a comparison that includes them understates the current
period.

Any decline entirely inside the lag window is reported as not-yet-a-decline,
with the date the window completes.

## Deduplication

An event sent from both browser and server needs a shared identifier for the
platform to recognise them as one event. Without it, the conversion is counted
twice.

This distribution sets an internal target of 90% deduplication coverage and
8.0 Event Match Quality. **These are our targets, not platform requirements**,
and they are recorded as such in
[benchmark-registry.yaml](../references/benchmark-registry.yaml). No report
may describe an account below them as violating a platform rule.

## Consent

Declined consent producing under-reporting is expected and correct. It is a
reason to expect the platform to show fewer conversions than the CRM, not a
problem to engineer around.

Server-side tracking is a reliability measure. It is never described as a way
around consent, browser controls, platform rules, or privacy law. Hashing
personal data does not make it anonymous.

## Benchmarks

The benchmark registry ships with no third-party industry figures. Publishing
someone else's averages with a date stamp would create exactly the false
authority this profile exists to avoid.

The owner's own account history is a better benchmark than any industry
average. Where it does not exist, the honest answer is that the number is
unknown, and that is what gets reported.

## Forecasts

There are none. There are scenarios, each with its assumptions marked
`measured`, `estimated`, or `assumed`, a real downside case, and a stop
condition. `is_forecast` is `false` on every plan and scenario artifact, and
that field exists so the distinction cannot quietly erode.
