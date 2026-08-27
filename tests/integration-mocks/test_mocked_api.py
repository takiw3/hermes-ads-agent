#!/usr/bin/env python3
"""Mocked API contract tests. No network is used and no credential is needed.

A fake transport is injected so the request-building, pagination, truncation,
and error-reporting behaviour can be exercised deterministically. CI never
makes a live Google or Meta call, and could not: the shipped clients have no
mutation code path and this suite supplies no real credential.

    python3 tests/integration-mocks/test_mocked_api.py
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "skills/integrations/google-ads/scripts"))
sys.path.insert(0, str(REPO / "skills/integrations/meta-ads/scripts"))

import ads_google_common as g  # noqa: E402
import ads_meta_common as m  # noqa: E402

PASS = 0
FAIL = 0
FAILURES: list = []


def check(cond, name, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ok      {name}")
    else:
        FAIL += 1
        FAILURES.append(f"{name}{' -- ' + detail if detail else ''}")
        print(f"  FAIL    {name}{' -- ' + detail if detail else ''}")


SANDBOX = tempfile.mkdtemp()
os.environ["HERMES_HOME"] = SANDBOX
(Path(SANDBOX) / "local").mkdir(parents=True, exist_ok=True)

# --------------------------------------------------------------- Google

print("== Google searchStream, mocked ==")

GCFG = {
    "developer_token": "synthetic-developer-token",
    "login_customer_id": "9876543210",
    "allowlisted_customer_ids": ["1234567890"],
}

REQUESTS: list = []


def google_transport(rows, status=200, headers=None):
    def _t(req, timeout):
        REQUESTS.append({
            "url": req.full_url,
            "method": req.get_method(),
            "headers": {k.lower(): v for k, v in req.headers.items()},
            "body": json.loads(req.data.decode()) if req.data else None,
        })
        chunk = {"results": rows}
        return status, json.dumps([chunk]), headers or {}
    return _t


rows = [{"campaign": {"id": str(1000 + i), "name": f"Campaign {i}"},
         "metrics": {"costMicros": "1000000"}} for i in range(120)]

res = g.search("123-456-7890", "SELECT campaign.id FROM campaign",
               max_rows=5000, config=GCFG, transport=google_transport(rows),
               token="synthetic-access-token")

check(res["http_status"] == 200, "mocked read returns 200")
check(res["row_count"] == 120, "all rows returned when under the bound", str(res["row_count"]))
check(res["truncated"] is False, "not truncated when under the bound")
check(res["pagination_complete"] is True, "pagination reported complete")
check(res["customer_id"] == "1234567890", "hyphenated customer id normalised in the request")
check(res["api_version"] == "v25", "provenance records the pinned API version")
check(res["retrieved_at"].endswith("Z"), "retrieval time is recorded in UTC")

req = REQUESTS[-1]
check(req["method"] == "POST", "searchStream is issued as POST")
check(req["url"].endswith("/v25/customers/1234567890/googleAds:searchStream"),
      "request targets the pinned v25 searchStream path", req["url"])
check(req["headers"].get("Developer-token".lower()) == "synthetic-developer-token",
      "developer token is sent as a header")
check(req["headers"].get("Login-customer-id".lower()) == "9876543210",
      "login-customer-id comes from configuration")
check("query" in (req["body"] or {}), "GAQL travels in the request body")

# The developer token must never appear in the returned provenance.
serialised = json.dumps(res)
check("synthetic-developer-token" not in serialised,
      "developer token never appears in the result")
check(res["developer_token_fingerprint"].startswith("sha256:"),
      "only a fingerprint of the developer token is surfaced")

# Truncation.
res2 = g.search("1234567890", "SELECT campaign.id FROM campaign",
                max_rows=50, config=GCFG, transport=google_transport(rows),
                token="t")
check(res2["row_count"] == 50, "row bound is enforced", str(res2["row_count"]))
check(res2["truncated"] is True, "truncation is reported")
check(res2["pagination_complete"] is False, "a truncated read is not pagination-complete")

# Error handling.
def failing(req, timeout):
    return 403, json.dumps({"error": {"message": "PERMISSION_DENIED for ya29.SECRETTOKENVALUE"}}), {}

res3 = g.search("1234567890", "SELECT campaign.id FROM campaign",
                config=GCFG, transport=failing, token="t")
check(res3["http_status"] == 403, "HTTP error status is surfaced")
check(res3["row_count"] == 0, "no rows are invented on error")
check(res3["errors"], "the error body is captured")
check("ya29.SECRETTOKENVALUE" not in json.dumps(res3),
      "a token-shaped string in an error body is redacted")

# A mutating query cannot be smuggled through search().
try:
    g.search("1234567890", "SELECT campaign.id FROM campaign", config=GCFG,
             transport=google_transport([]), token="t")
    ok_select = True
except Exception:
    ok_select = False
check(ok_select, "a SELECT query is permitted")

for bad_q in ["UPDATE campaign SET status = 'ENABLED'",
              "DELETE FROM campaign",
              "  update campaign set x=1"]:
    try:
        g.search("1234567890", bad_q, config=GCFG, transport=google_transport([]), token="t")
        check(False, f"refuses non-SELECT: {bad_q[:24]}")
    except g.GoogleAdsError:
        check(True, f"refuses non-SELECT: {bad_q[:24]}")

# --------------------------------------------------------------- Meta

print()
print("== Meta Insights, mocked ==")

MCFG = {"allowlisted_ad_account_ids": ["act_1000000000000001"]}
(Path(SANDBOX) / "ads_meta_token.json").write_text(
    json.dumps({"access_token": "SYNTHETICMETATOKEN"}))

META_REQUESTS: list = []


def meta_transport(pages):
    state = {"i": 0}

    def _t(req, timeout):
        META_REQUESTS.append({"url": req.full_url, "method": req.get_method()})
        i = state["i"]
        state["i"] = min(i + 1, len(pages) - 1)
        return 200, json.dumps(pages[i]), {}
    return _t


page1 = {
    "data": [{"campaign_id": str(i), "spend": "12.34"} for i in range(25)],
    "paging": {"cursors": {"after": "CURSOR1"}, "next": "https://example.com/next"},
}
page2 = {"data": [{"campaign_id": "99", "spend": "1.00"}], "paging": {"cursors": {}}}

res = m.insights(
    "act_1000000000000001",
    fields=["campaign_id", "spend"],
    since="2026-07-28", until="2026-08-26",
    level="campaign",
    action_attribution_windows=["7d_click", "1d_view"],
    config=MCFG, transport=meta_transport([page1, page2]),
)

check(res["row_count"] == 26, "cursor pagination is followed to exhaustion", str(res["row_count"]))
check(res["pages_fetched"] == 2, "both pages were fetched", str(res["pages_fetched"]))
check(res["truncated"] is False, "not truncated when under the bound")
check(res["pagination_complete"] is True, "pagination reported complete")
check(res["api_version"] == "v26.0", "provenance records the pinned Meta API version")
check(res["date_range"] == {"since": "2026-07-28", "until": "2026-08-26"},
      "the explicit date range is recorded")
check(res["action_attribution_windows"] == ["7d_click", "1d_view"],
      "attribution windows are recorded, not assumed")
check("restated" in res["freshness_note"], "the freshness caveat is attached")
check("parity" in res["parity_note"].lower(), "the Ads Manager parity caveat is attached")

url = META_REQUESTS[0]["url"]
check(META_REQUESTS[0]["method"] == "GET", "Insights is issued as GET")
check("/v26.0/act_1000000000000001/insights" in url, "request targets the pinned v26.0 path", url)
check("time_range=" in url, "an explicit time range is sent")
check("SYNTHETICMETATOKEN" not in json.dumps(res), "the access token never appears in the result")

# Truncation on the row bound.
big = {"data": [{"campaign_id": str(i)} for i in range(500)],
       "paging": {"cursors": {"after": "C"}, "next": "https://example.com/n"}}
res2 = m.insights("act_1000000000000001", fields=["campaign_id"],
                  since="2026-07-28", until="2026-08-26",
                  max_rows=100, config=MCFG, transport=meta_transport([big, big]))
check(res2["row_count"] == 100, "Meta row bound is enforced", str(res2["row_count"]))
check(res2["truncated"] is True, "Meta truncation is reported")
check(res2["pagination_complete"] is False, "a truncated Meta read is not pagination-complete")

# Error handling.
def meta_failing(req, timeout):
    return 400, json.dumps({"error": {"message": "Invalid OAuth access token EAAABBBCCCDDDEEEFFFGGGHHH"}}), {}

res3 = m.insights("act_1000000000000001", fields=["spend"],
                  since="2026-07-28", until="2026-08-26",
                  config=MCFG, transport=meta_failing)
check(res3["errors"], "Meta error body is captured")
check(res3["row_count"] == 0, "no Meta rows are invented on error")
check(res3["pagination_complete"] is False, "an errored read is not pagination-complete")
check("EAAABBBCCCDDDEEEFFFGGGHHH" not in json.dumps(res3),
      "a token-shaped string in a Meta error body is redacted")

# debug_token surfaces over-scope.
def debug_transport(scopes):
    def _t(req, timeout):
        return 200, json.dumps({"data": {
            "app_id": "111", "is_valid": True, "scopes": scopes,
            "granular_scopes": [], "type": "USER", "expires_at": 0}}), {}
    return _t


d = m.debug_token(transport=debug_transport(["ads_read"]))
check(d["read_only_scope_present"] is True, "ads_read is detected")
check(d["over_scoped"] == [], "a correctly scoped token reports no over-scope")

d2 = m.debug_token(transport=debug_transport(["ads_read", "ads_management", "business_management"]))
check(sorted(d2["over_scoped"]) == ["ads_management", "business_management"],
      "an over-scoped token is flagged", str(d2["over_scoped"]))
check("SYNTHETICMETATOKEN" not in json.dumps(d2), "debug_token does not leak the token")

# --------------------------------------------------------------- Result

print()
print("-------------------------------------------")
print(f"pass: {PASS}   fail: {FAIL}")
if FAIL:
    print()
    print("Failures:")
    for f in FAILURES:
        print(f"  - {f}")
    sys.exit(1)
print("OK")
