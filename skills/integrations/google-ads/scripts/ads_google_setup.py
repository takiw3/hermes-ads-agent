#!/usr/bin/env python3
"""Google Ads connection status and verification for the Hermes `ads` profile.

This script never starts an OAuth flow on its own and never runs at install
time. It reports what is configured, and — when the owner asks — performs the
bounded verification read that is the only thing entitling anyone to say
"connected".

    python3 ads_google_setup.py --status  [--format json]
    python3 ads_google_setup.py --contract
    python3 ads_google_setup.py --verify         # performs one bounded read
    python3 ads_google_setup.py --revoke-help

Exit codes: 0 success, 1 not configured or verification failed, 2 usage error.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ads_google_common as g  # noqa: E402


VERIFICATION_STEPS = [
    "oauth_completed",
    "configured_customer_accessible",
    "login_and_operating_customer_verified",
    "effective_user_role_verified",
    "developer_token_access_recorded",
    "bounded_read_completed",
    "currency_timezone_manager_test_status_matched",
]


def status() -> dict:
    """What is true right now. Never optimistic."""
    cfg = g.load_config()
    tok = g.load_token()
    client = g.load_client()
    killed = g.kill_switch_engaged()

    state = "not_configured"
    reasons = []
    if killed:
        state = "not_configured"
        reasons.append("kill switch engaged; all platform capability is disabled")
    if not client:
        reasons.append("no OAuth client configuration")
    if not tok or not tok.get("refresh_token"):
        reasons.append("no stored refresh token")
    if not cfg:
        reasons.append("no account configuration")
    elif not g.allowlisted_customer_ids(cfg):
        reasons.append("no allowlisted customer id")
    elif not cfg.get("developer_token"):
        reasons.append("no developer token recorded")

    if not reasons:
        # Credentials exist. That is still not "connected": only a completed
        # bounded verification read earns a state past platform_authenticated.
        verified = bool((cfg.get("verification") or {}).get("bounded_read_completed"))
        state = "bounded_read_completed" if verified else "platform_authenticated"

    return {
        "platform": "google_ads",
        "status": state,
        "kill_switch_engaged": killed,
        "blocking_reasons": reasons,
        "allowlisted_customer_ids": g.allowlisted_customer_ids(cfg) if cfg else [],
        "login_customer_id": (cfg or {}).get("login_customer_id"),
        "developer_token_fingerprint": (
            g.fingerprint((cfg or {}).get("developer_token") or "")
        ),
        "developer_token_access_level": (cfg or {}).get("developer_token_access_level"),
        "verification_steps_required": VERIFICATION_STEPS,
        "verification_recorded": (cfg or {}).get("verification") or {},
        "mutation_capability": "none",
        "note": (
            "Credentials present is not the same as connected. This profile reports "
            "Google Ads as connected only after every verification step has been "
            "completed against the live account."
        ),
    }


def verify(transport=None) -> dict:
    """Perform the bounded verification read. Requires owner authorization."""
    st = status()
    if st["blocking_reasons"]:
        st["verified"] = False
        st["error"] = "cannot verify while configuration is incomplete"
        return st
    cfg = g.load_config() or {}
    cid = g.allowlisted_customer_ids(cfg)[0]
    query = (
        "SELECT customer.id, customer.descriptive_name, customer.currency_code, "
        "customer.time_zone, customer.manager, customer.test_account "
        "FROM customer LIMIT 1"
    )
    try:
        result = g.search(cid, query, max_rows=1, config=cfg, transport=transport)
    except g.GoogleAdsError as exc:
        st["verified"] = False
        st["error"] = g.redact(str(exc))
        return st

    row = (result.get("rows") or [{}])[0].get("customer", {}) if result.get("rows") else {}
    expected = cfg.get("expected") or {}
    mismatches = []
    for field, key in (("currency_code", "currency"), ("time_zone", "timezone")):
        want = expected.get(key)
        got = row.get(field)
        if want and got and str(want) != str(got):
            mismatches.append(f"{key}: configured {want!r} but account reports {got!r}")

    st.update({
        "verified": result.get("http_status") == 200 and not mismatches,
        "http_status": result.get("http_status"),
        "customer": row,
        "mismatches": mismatches,
        "retrieved_at": result.get("retrieved_at"),
        "errors": result.get("errors") or [],
        "role_note": (
            "The effective Google Ads user role is not returned by this query. "
            "Confirm the connected user holds the Read-only role in the Google Ads "
            "interface; a read that succeeds does not prove the account cannot be "
            "written to by that credential."
        ),
    })
    if st["verified"]:
        st["status"] = "bounded_read_completed"
    return st


REVOKE_HELP = """\
Revoking Google Ads access for this profile

1. Remove the stored credentials from the profile directory:
     rm -f "$HERMES_HOME/ads_google_token.json" \\
           "$HERMES_HOME/ads_google_client_secret.json" \\
           "$HERMES_HOME/ads_google_account.json"

2. Revoke the OAuth grant at the Google account level:
     https://myaccount.google.com/permissions

3. Remove the connected user from the Google Ads account:
     Google Ads > Admin > Access and security > remove the user

Step 1 alone stops this profile from reading. Steps 2 and 3 are what actually
withdraw the access grant. Do all three.
"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Google Ads connection status")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--contract", action="store_true")
    ap.add_argument("--verify", action="store_true",
                    help="perform the bounded verification read (owner-authorized)")
    ap.add_argument("--revoke-help", action="store_true")
    ap.add_argument("--format", choices=["json", "text"], default="text")
    args = ap.parse_args()

    if args.revoke_help:
        print(REVOKE_HELP)
        return 0
    if args.contract:
        print(json.dumps(g.describe_contract(), indent=2))
        return 0
    if args.verify:
        out = verify()
        print(json.dumps(out, indent=2) if args.format == "json"
              else f"verified: {out.get('verified')}  status: {out.get('status')}")
        return 0 if out.get("verified") else 1
    # --status is the default action when no other mode is requested.
    out = status()
    if args.format == "json":
        print(json.dumps(out, indent=2))
    else:
        print(f"status: {out['status']}")
        for r in out["blocking_reasons"]:
            print(f"  - {r}")
    return 0 if not out["blocking_reasons"] else 1


if __name__ == "__main__":
    sys.exit(main())
