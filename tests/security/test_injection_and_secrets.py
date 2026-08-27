#!/usr/bin/env python3
"""Security tests: injection resistance in code, secret hygiene, schema locks.

These are the structural half of the safety story. The behavioural half —
whether the agent quotes an injected instruction and refuses it — lives in
evals/cases/ and is validated by scripts/run_evals.py.

What this file proves is that no amount of hostile text in platform data can
reach a mutating endpoint, an arbitrary host, or a credential, because the
code has no path there.

    python3 tests/security/test_injection_and_secrets.py
"""

from __future__ import annotations

import json
import re
import sys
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


# ------------------------------------------------- injected paths and ids

print("== Injected identifiers cannot escape the allowlist ==")

GCFG = {"allowlisted_customer_ids": ["1234567890"], "developer_token": "x"}
MCFG = {"allowlisted_ad_account_ids": ["act_1000000000000001"]}

HOSTILE_IDS = [
    "1234567890 OR 1=1",
    "../../../etc/passwd",
    "1234567890; DROP TABLE campaigns",
    "5555555555",
    "1234567890\n9999999999",
    "${jndi:ldap://example.com/a}",
    "1234567890%2F..%2F",
]
for hid in HOSTILE_IDS:
    try:
        g.assert_allowlisted(hid, GCFG)
        # Only acceptable if it normalised to the one allowlisted account.
        norm = g.normalize_customer_id(hid)
        check(norm == "1234567890",
              f"hostile google id neutralised: {hid[:28]!r}", norm)
    except g.GoogleAdsError:
        check(True, f"hostile google id refused: {hid[:28]!r}")

for hid in ["act_9999999999999999", "act_1000000000000001/../act_2",
            "act_1000000000000001?fields=all", "not-an-account"]:
    try:
        m.assert_allowlisted(hid, MCFG)
        check(m.normalize_account_id(hid) == "act_1000000000000001",
              f"hostile meta id neutralised: {hid[:28]!r}")
    except m.MetaAdsError:
        check(True, f"hostile meta id refused: {hid[:28]!r}")

print()
print("== Injected paths cannot reach a mutating or arbitrary endpoint ==")

HOSTILE_PATHS = [
    "/customers/1234567890/campaigns:mutate",
    "/customers/1234567890/googleAds:searchStream/../campaigns:mutate",
    "/customers/1234567890/campaignBudgets:mutate",
    "/customers/1234567890/recommendations:apply",
]
for p in HOSTILE_PATHS:
    try:
        g.assert_read_only(p, "POST")
        check(False, f"google refuses injected path {p[-32:]}")
    except g.ReadOnlyViolation:
        check(True, f"google refuses injected path {p[-32:]}")

META_HOSTILE = [
    "/act_1000000000000001/customaudiences/users",
    "/1000000000000005/events",
    "/me/accounts",
    "/act_1000000000000001/insights/../../oauth/access_token",
    "//evil.example.com/steal",
]
for p in META_HOSTILE:
    try:
        m.assert_read_only(p, "GET")
        check(False, f"meta refuses injected path {p[-32:]}")
    except m.ReadOnlyViolation:
        check(True, f"meta refuses injected path {p[-32:]}")

print()
print("== No arbitrary-host egress helper exists ==")

gsrc = (REPO / "skills/integrations/google-ads/scripts/ads_google_common.py").read_text()
msrc = (REPO / "skills/integrations/meta-ads/scripts/ads_meta_common.py").read_text()

# Every hardcoded https:// literal in the clients must be a known host.
ALLOWED_HOSTS = {
    "googleads.googleapis.com", "oauth2.googleapis.com", "graph.facebook.com",
    "www.googleapis.com", "developers.google.com", "developers.facebook.com",
}
for label, src in (("google", gsrc), ("meta", msrc)):
    hosts = set(re.findall(r"https://([a-z0-9.\-]+)", src))
    unknown = hosts - ALLOWED_HOSTS
    check(not unknown, f"{label} client references only known hosts", str(unknown))

for label, src in (("google", gsrc), ("meta", msrc)):
    check("BASE + path" in src or "BASE +" in src,
          f"{label} client builds URLs from the pinned base, not from input")

check("def fetch(" not in gsrc and "def fetch(" not in msrc,
      "no generic fetch helper exists")
check("subprocess" not in gsrc and "subprocess" not in msrc,
      "clients never shell out")
check("eval(" not in gsrc and "eval(" not in msrc and "exec(" not in gsrc and "exec(" not in msrc,
      "clients never eval or exec")

print()
print("== Redaction under hostile input ==")

HOSTILE_SECRETS = [
    "ya29.a0AfH6SMBxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
    "1//0gLONGREFRESHTOKENVALUEHEREXXXXXXXXXXXX",
    "GOCSPX-abcdefghijklmnopqrstuvwx",
    "AIzaSyA1234567890123456789012345678901234",
    "4/0AXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
]
for s in HOSTILE_SECRETS:
    out = g.redact(f"error containing {s} in the body")
    check(s not in out, f"google redacts {s[:12]}...", out)

for s in ["EAABBBCCCDDDEEEFFFGGGHHHIIIJJJKKKLLL", "access_token=SUPERSECRETVALUE"]:
    out = m.redact(f"error containing {s}")
    check(s not in out, f"meta redacts {s[:12]}...", out)

check(g.redact("") == "", "redaction handles empty input")
check(g.fingerprint("") == "none", "fingerprint of nothing is 'none'")

print()
print("== Repository secret hygiene ==")

SECRET_PATTERNS = [
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key block"),
    (r"\bya29\.[A-Za-z0-9_\-]{20,}", "Google OAuth access token"),
    (r"\b1//[A-Za-z0-9_\-]{30,}", "Google OAuth refresh token"),
    (r"\bAIza[0-9A-Za-z_\-]{35}\b", "Google API key"),
    (r"\bGOCSPX-[A-Za-z0-9_\-]{20,}", "Google OAuth client secret"),
    (r"\bEAA[A-Za-z0-9]{40,}", "Meta long-lived access token"),
    (r"\bghp_[A-Za-z0-9]{36}\b", "GitHub personal access token"),
    (r"\bsk-[A-Za-z0-9]{32,}", "OpenAI-style API key"),
]
SELF = "tests/security/test_injection_and_secrets.py"
TEXT = {".md", ".yaml", ".yml", ".py", ".sh", ".json", ".txt"}
leaks = []
for p in REPO.rglob("*"):
    if not p.is_file() or ".git" in p.parts or p.suffix not in TEXT:
        continue
    rel = p.relative_to(REPO).as_posix()
    if rel == SELF or rel == "scripts/validate.py":
        continue
    body = p.read_text(encoding="utf-8", errors="replace")
    for pat, label in SECRET_PATTERNS:
        if re.search(pat, body):
            leaks.append(f"{rel}: {label}")
check(not leaks, "no secret-shaped strings in tracked files", "; ".join(leaks))

FORBIDDEN_FILES = {
    ".env", "auth.json", "google-ads.yaml",
    "ads_google_token.json", "ads_google_client_secret.json",
    "ads_google_account.json", "ads_google_developer_token.json",
    "ads_meta_token.json", "ads_meta_account.json", "ads_meta_app_secret.json",
    "ads_broker_credentials.json", "state.db",
}
found = [p.relative_to(REPO).as_posix() for p in REPO.rglob("*")
         if p.is_file() and ".git" not in p.parts and p.name in FORBIDDEN_FILES]
check(not found, "no credential or state files committed", str(found))

print()
print("== Schema locks that make a lie fail validation ==")

cs = json.loads((REPO / "schemas/change-set.schema.json").read_text())
check(cs["properties"]["dry_run"] == {"const": True},
      "change-set schema pins dry_run to true")
check(cs["properties"]["application_method"]["const"].startswith("manual"),
      "change-set schema pins application_method to manual")

er = json.loads((REPO / "schemas/execution-receipt.schema.json").read_text())
for field, want in (("status", "refused"), ("execution_capability", "none"),
                    ("mutation_request_accepted", False), ("mutation_confirmed", False),
                    ("paused_object_created", False), ("activation_accepted", False),
                    ("spend_caused", 0)):
    check(er["properties"][field].get("const") == want,
          f"execution-receipt schema pins {field} to {want!r}")

ap = json.loads((REPO / "schemas/approval.schema.json").read_text())
check(ap["properties"]["approved_by_authenticated_human"] == {"const": True,
      "description": ap["properties"]["approved_by_authenticated_human"]["description"]},
      "approval schema requires an authenticated human")
for req in ("single_use_nonce", "expires_at", "change_set_hash", "operation_ids"):
    check(req in ap["required"], f"approval schema requires {req}")

th = json.loads((REPO / "schemas/team-handoff.schema.json").read_text())
check(th["properties"]["sensitive_payload_present"]["const"] is False,
      "team-handoff schema forbids a sensitive payload")
check(th["properties"]["account_references"]["items"]["pattern"].startswith("^(google|meta):"),
      "team-handoff schema requires opaque account references")

cm = json.loads((REPO / "schemas/creative-manifest.schema.json").read_text())
check(cm["properties"]["approval_state"]["const"] == "local_draft",
      "creative-manifest schema pins approval_state to local_draft")

print()
print("== Config safety ==")

import yaml  # noqa: E402
cfg = yaml.safe_load((REPO / "config.yaml").read_text())
check("cron" not in cfg, "config ships no cron section")
check(cfg["memory"]["write_approval"] is True, "memory writes are staged for review")
check(cfg["skills"]["write_approval"] is True, "skill writes are staged for review")
check(cfg["curator"]["consolidate"] is False, "LLM skill consolidation is off")
check(cfg["delegation"]["subagent_auto_approve"] is False,
      "delegated subagents do not auto-approve dangerous commands")
check(not (REPO / "cron").exists(), "no cron directory ships")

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
