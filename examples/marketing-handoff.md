# Marketing handoff: an unsupported claim

Synthetic.

```yaml
handoff_id: ho-2026-08-27-mkt-01
to_profile: marketing
from_profile: ads
task_id: task-4488
business_tenant: tenant-a
request: >-
  Either substantiate "Toronto's fastest plumber" or confirm it is withdrawn,
  and confirm whether the 38-minute average arrival figure is still current.
why: >-
  The superiority claim was proposed for search ad copy and has no
  substantiation on file. The 38-minute figure has substantiation dated
  2026-07-31 and expires 2026-11-01.
business_consequence: >-
  A superiority claim without substantiation draws both a platform policy
  review and, in a competitive local market, a competitor complaint. The
  38-minute claim is currently the strongest differentiator in the ad set; if
  it lapses, the copy loses its best line and needs rewriting rather than
  editing.
evidence_references:
  - claims:v3
  - copy-rsa-emergency-v3
account_references: [google:acct-primary]
blocked_work:
  - the second headline variant set for the emergency callout campaign
cost_of_delay: >-
  None immediate. The current copy runs without the claim. This becomes urgent
  on 2026-11-01 when the arrival-time substantiation expires.
deadline: '2026-10-15'
data_classification: internal
redaction_check: pass
sensitive_payload_present: false
delivery_state: delivered
next_action_owner: marketing
```

## Why this is Marketing's and not Ads'

Marketing owns offer truth, exact prices, approved claims, and proof. The Ads
profile can tell you that a line will not survive a policy review, and can
write around it. It cannot decide that a claim is true.

The rejected line was recorded rather than quietly softened. "One of the
fastest" would have passed a naive check and would still be an unsubstantiated
superiority claim.
