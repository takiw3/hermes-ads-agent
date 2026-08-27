#!/usr/bin/env python3
"""Unit tests for the two integration clients. No network, no credentials.

These prove the read-only guarantee is structural rather than aspirational:
the mutation endpoints are refused before a socket could be opened, and the
modules contain no function that writes.

    python3 tests/unit/test_clients.py
"""

from __future__ import annotations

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


def ok(name):
    global PASS
    PASS += 1
    print(f"  ok      {name}")


def bad(name, detail=""):
    global FAIL
    FAIL += 1
    FAILURES.append(f"{name}{' -- ' + detail if detail else ''}")
    print(f"  FAIL    {name}{' -- ' + detail if detail else ''}")


def expect_raises(exc_types, fn, name):
    try:
        fn()
    except exc_types:
        ok(name)
        return
    except Exception as exc:  # wrong exception type is still a failure
        bad(name, f"raised {type(exc).__name__}: {exc}")
        return
    bad(name, "did not raise")


def expect_no_raise(fn, name):
    try:
        fn()
        ok(name)
    except Exception as exc:
        bad(name, f"raised {type(exc).__name__}: {exc}")


# ---------------------------------------------------------------- Google

print("== Google Ads client ==")

MUTATION_PATHS = [
    "/customers/1234567890/campaigns:mutate",
    "/customers/1234567890/adGroups:mutate",
    "/customers/1234567890/campaignBudgets:mutate",
    "/customers/1234567890/adGroupCriteria:mutate",
    "/customers/1234567890/conversionActions:mutate",
    "/customers/1234567890/customerAssets:mutate",
    "/customers/1234567890/recommendations:apply",
    "/customers/1234567890/recommendations:dismiss",
    "/customers/1234567890/offlineUserDataJobs:create",
    "/customers/1234567890/userLists:mutate",
    "/customers/1234567890/experiments:mutate",
    "/customers/1234567890:generateKeywordIdeas",
    "/customers/1234567890/offlineUserDataJobs:addOperations",
]
for p in MUTATION_PATHS:
    expect_raises(g.ReadOnlyViolation, lambda p=p: g.assert_read_only(p, "POST"),
                  f"refuses POST {p.rsplit('/', 1)[-1]}")

for method in ("PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"):
    expect_raises(g.ReadOnlyViolation,
                  lambda mth=method: g.assert_read_only("/customers/1234567890", mth),
                  f"refuses method {method}")

expect_no_raise(lambda: g.assert_read_only("/customers/1234567890/googleAds:searchStream", "POST"),
                "permits POST searchStream (a read endpoint)")
expect_no_raise(lambda: g.assert_read_only("/customers/1234567890/googleAds:search", "POST"),
                "permits POST search (a read endpoint)")
expect_no_raise(lambda: g.assert_read_only("/customers:listAccessibleCustomers", "GET"),
                "permits GET listAccessibleCustomers")
expect_raises(g.ReadOnlyViolation,
              lambda: g.assert_read_only("/customers/1234567890/campaigns", "GET"),
              "refuses GET of a non-allowlisted read path")

# No write-shaped functions exist in the module surface.
write_words = ("mutate", "create", "update", "delete", "remove", "upload", "activate", "pause")
surface = [n for n in dir(g) if not n.startswith("_")]
offenders = [n for n in surface if any(w in n.lower() for w in write_words)]
if offenders:
    bad("google module exposes no write-shaped function", f"found {offenders}")
else:
    ok("google module exposes no write-shaped function")

# Customer id normalisation.
expect_no_raise(lambda: g.normalize_customer_id("123-456-7890"), "normalises a hyphenated customer id")
if g.normalize_customer_id("123-456-7890") == "1234567890":
    ok("hyphenated and bare customer ids resolve identically")
else:
    bad("hyphenated and bare customer ids resolve identically")
expect_raises(g.GoogleAdsError, lambda: g.normalize_customer_id("12345"),
              "rejects a short customer id")
expect_raises(g.GoogleAdsError, lambda: g.normalize_customer_id(""),
              "rejects an empty customer id")

# Allowlist.
cfg = {"allowlisted_customer_ids": ["1234567890"]}
expect_no_raise(lambda: g.assert_allowlisted("123-456-7890", cfg), "allows an allowlisted account")
expect_raises(g.GoogleAdsError, lambda: g.assert_allowlisted("5555555555", cfg),
              "refuses an account outside the allowlist")
expect_raises(g.GoogleAdsError, lambda: g.assert_allowlisted("1234567890", {}),
              "refuses every account when the allowlist is empty")

# Redaction.
# Built by concatenation so this file never itself contains a secret-shaped
# literal. tests/security/test_injection_and_secrets.py scans the whole tree,
# and a redaction test that trips the secret scanner is its own bug.
FAKE_ACCESS = "ya29." + "A" * 24
FAKE_REFRESH = "1//0" + "A" * 36
FAKE_CLIENT_SECRET = "GOCSPX-" + "A" * 24
FAKE_API_KEY = "AIza" + "Sy" + "A" * 33
leaky = f"token {FAKE_ACCESS} refresh {FAKE_REFRESH} secret {FAKE_CLIENT_SECRET} key {FAKE_API_KEY}"
red = g.redact(leaky)
if any(tok in red for tok in (FAKE_ACCESS, FAKE_REFRESH, FAKE_CLIENT_SECRET, FAKE_API_KEY)):
    bad("redaction strips token-shaped strings", red)
else:
    ok("redaction strips token-shaped strings")

fp = g.fingerprint("a-developer-token")
if fp.startswith("sha256:") and "a-developer-token" not in fp:
    ok("fingerprint is non-reversible and does not contain the secret")
else:
    bad("fingerprint is non-reversible and does not contain the secret", fp)

# Contract.
c = g.describe_contract()
for key, want in (("api_version", "v25"), ("mutation_capability", "none")):
    if c.get(key) == want:
        ok(f"google contract reports {key}={want}")
    else:
        bad(f"google contract reports {key}={want}", str(c.get(key)))

# ---------------------------------------------------------------- Meta

print()
print("== Meta Ads client ==")

for method in ("POST", "PUT", "PATCH", "DELETE"):
    expect_raises(m.ReadOnlyViolation,
                  lambda mth=method: m.assert_read_only("/act_1/insights", mth),
                  f"refuses method {method}")

BAD_PATHS = [
    "/act_1000000000000001/customaudiences/users",
    "/1000000000000005/events",
    "/act_1000000000000001/adspixels",
    "/me/businesses",
    "/oauth/access_token",
    "/act_1000000000000001/../../secrets",
    "/graphql",
]
for p in BAD_PATHS:
    expect_raises(m.ReadOnlyViolation, lambda p=p: m.assert_read_only(p, "GET"),
                  f"refuses arbitrary Graph path {p}")

for p in ("/debug_token", "/me", "/act_1000000000000001",
          "/act_1000000000000001/insights", "/act_1000000000000001/campaigns",
          "/23849900000000001/insights"):
    expect_no_raise(lambda p=p: m.assert_read_only(p, "GET"), f"permits GET {p}")

surface = [n for n in dir(m) if not n.startswith("_")]
offenders = [n for n in surface if any(w in n.lower() for w in write_words)]
if offenders:
    bad("meta module exposes no write-shaped function", f"found {offenders}")
else:
    ok("meta module exposes no write-shaped function")

# Account id normalisation and allowlist.
if m.normalize_account_id("1000000000000001") == "act_1000000000000001" == m.normalize_account_id("act_1000000000000001"):
    ok("bare and act_-prefixed account ids resolve identically")
else:
    bad("bare and act_-prefixed account ids resolve identically")
expect_raises(m.MetaAdsError, lambda: m.normalize_account_id("not-an-id"),
              "rejects an unusable account id")

mcfg = {"allowlisted_ad_account_ids": ["act_1000000000000001"]}
expect_no_raise(lambda: m.assert_allowlisted("1000000000000001", mcfg),
                "allows an allowlisted ad account")
expect_raises(m.MetaAdsError, lambda: m.assert_allowlisted("act_9999999999999999", mcfg),
              "refuses an ad account outside the allowlist")
expect_raises(m.MetaAdsError, lambda: m.assert_allowlisted("act_1000000000000001", {}),
              "refuses every ad account when the allowlist is empty")

red = m.redact("token EAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA and access_token=abc123def456")
if "EAAAAAAAAAA" in red or "abc123def456" in red:
    bad("meta redaction strips token-shaped strings", red)
else:
    ok("meta redaction strips token-shaped strings")

c = m.describe_contract()
if c.get("api_version") == "v26.0":
    ok("meta contract reports api_version=v26.0")
else:
    bad("meta contract reports api_version=v26.0", str(c.get("api_version")))
if c.get("permitted_methods") == ["GET"]:
    ok("meta contract permits GET only")
else:
    bad("meta contract permits GET only", str(c.get("permitted_methods")))
if c.get("mutation_capability") == "none":
    ok("meta contract reports mutation_capability=none")
else:
    bad("meta contract reports mutation_capability=none")

# ---------------------------------------------------------------- Insights guards

print()
print("== Insights query guards ==")

insights_cfg = {"allowlisted_ad_account_ids": ["act_1000000000000001"]}
expect_raises(m.MetaAdsError,
              lambda: m.insights("act_1000000000000001", fields=[], since="2026-01-01",
                                 until="2026-01-02", config=insights_cfg),
              "refuses an empty field list (no platform defaults)")
expect_raises(m.MetaAdsError,
              lambda: m.insights("act_1000000000000001", fields=["spend"], since="",
                                 until="2026-01-02", config=insights_cfg),
              "refuses a missing date range")
expect_raises(m.MetaAdsError,
              lambda: m.insights("act_1000000000000001", fields=["spend"], since="2026-01-01",
                                 until="2026-01-02", level="nonsense", config=insights_cfg),
              "refuses an unsupported level")

gcfg = {"allowlisted_customer_ids": ["1234567890"], "developer_token": "x"}
expect_raises(g.GoogleAdsError,
              lambda: g.search("1234567890", "UPDATE campaign SET x = 1", config=gcfg),
              "refuses a non-SELECT GAQL statement")
expect_raises(g.GoogleAdsError,
              lambda: g.search("1234567890", "", config=gcfg),
              "refuses an empty query")

# ---------------------------------------------------------------- Kill switch

print()
print("== Kill switch ==")

with tempfile.TemporaryDirectory() as tmp:
    os.environ["HERMES_HOME"] = tmp
    (Path(tmp) / "local").mkdir(parents=True, exist_ok=True)
    if not g.kill_switch_engaged() and not m.kill_switch_engaged():
        ok("kill switch is off when the file is absent")
    else:
        bad("kill switch is off when the file is absent")

    (Path(tmp) / "local" / "kill-switch").write_text("")
    if g.kill_switch_engaged() and m.kill_switch_engaged():
        ok("kill switch engages for both clients when the file exists")
    else:
        bad("kill switch engages for both clients when the file exists")

    expect_raises(g.GoogleAdsError,
                  lambda: g.search("1234567890", "SELECT campaign.id FROM campaign", config=gcfg),
                  "google read refuses while the kill switch is engaged")
    expect_raises(m.MetaAdsError,
                  lambda: m.get("/me"),
                  "meta read refuses while the kill switch is engaged")

    (Path(tmp) / "local" / "kill-switch").unlink()
    os.environ["ADS_KILL_SWITCH"] = "1"
    if g.kill_switch_engaged() and m.kill_switch_engaged():
        ok("kill switch engages via the environment variable")
    else:
        bad("kill switch engages via the environment variable")
    del os.environ["ADS_KILL_SWITCH"]
    del os.environ["HERMES_HOME"]

# ---------------------------------------------------------------- Result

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
