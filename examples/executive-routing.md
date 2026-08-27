# Executive routing: a delegated diagnosis

Synthetic.

---

**Task from the Executive profile:**

> Meta spend is up 40% this month and leads are flat. Fix it.

---

**Ads returns:**

```yaml
status: needs_input
task_type: diagnosis
platforms: [meta]
account_references: [meta:acct-primary]
date_range: Unavailable
required_skills:
  - ads-source-snapshot
  - meta-ads-audit
  - conversion-tracking-and-attribution
  - performance-diagnostics
missing_information:
  - which month boundary to compare against
approval_required: false
policy_risk: none
next_action_owner: ads
```

**Message back:**

Comparing this month to last, or to the same month last year? Spend up 40%
against a seasonal baseline is a different problem from spend up 40% against a
flat one, and the fix differs.

Flat leads against rising spend has four common causes. I can only rule them
out in order, and the order matters:

1. **Measurement.** If conversion counting broke or changed, leads may not be
   flat at all — only the reporting is. This is checked first because if it is
   wrong, every number in the rest of the diagnosis is wrong too.
2. **Saturation.** The audience may be exhausted, which looks identical to
   creative fatigue in a summary and needs the opposite response.
3. **Creative fatigue.** Ruled in or out by comparing the same assets across
   audiences.
4. **Destination.** A landing page that changed, broke on mobile, or started
   redirecting.

"Fix it" may imply you want me to change something. I should say plainly that
this version produces recommendations and exact change previews. It does not
pause campaigns, move budgets, or edit accounts — you apply changes yourself,
and I read back what actually happened afterwards.

Give me the comparison window and I will start.
