#!/usr/bin/env python3
"""Meta Ads connection status and verification for the Hermes `ads` profile.

This script never starts an OAuth flow on its own and never runs at install
time. It reports what is configured, and — when the owner asks — performs the
token debug plus bounded verification read that together are the only thing
entitling anyone to say "connected".

    python3 ads_meta_setup.py --status  [--format json]
    python3 ads_meta_setup.py --contract
    python3 ads_meta_setup.py --verify          # debug_token + one bounded read
    python3 ads_meta_setup.py --revoke-help

Exit codes: 0 success, 1 not configured or verification failed, 2 usage error.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ads_meta_common as m  # noqa: E402


VERIFICATION_STEPS = [
    "token_debugged",
    "app_identity_confirmed",
    "scopes_and_granular_grants_verified",
    "business_and_ad_account_matched",
    "page_and_instagram_identity_matched",
    "pixel_or_dataset_matched",
    "bounded_insights_read_completed",
]


def status() -> dict:
    cfg = m.load_config()
    tok = m.load_token()
    killed = m.kill_switch_engaged()

    reasons = []
    if killed:
        reasons.append("kill switch engaged; all platform capability is disabled")
    if not tok or not tok.get("access_token"):
        reasons.append("no stored access token")
    if not cfg:
        reasons.append("no account configuration")
    elif not m.allowlisted_account_ids(cfg):
        reasons.append("no allowlisted ad account id")

    state = "not_configured"
    if not reasons:
        verified = bool((cfg.get("verification") or {}).get("bounded_read_completed"))
        state = "bounded_read_completed" if verified else "platform_authenticated"

    return {
        "platform": "meta_ads",
        "status": state,
        "kill_switch_engaged": killed,
        "blocking_reasons": reasons,
        "allowlisted_ad_account_ids": m.allowlisted_account_ids(cfg) if cfg else [],
        "business_id": (cfg or {}).get("business_id"),
        "page_id": (cfg or {}).get("page_id"),
        "instagram_actor_id": (cfg or {}).get("instagram_actor_id"),
        "pixel_or_dataset_id": (cfg or {}).get("pixel_or_dataset_id"),
        "token_fingerprint": m.fingerprint((tok or {}).get("access_token") or ""),
        "verification_steps_required": VERIFICATION_STEPS,
        "verification_recorded": (cfg or {}).get("verification") or {},
        "mutation_capability": "none",
        "note": (
            "Credentials present is not the same as connected. This profile reports "
            "Meta as connected only after the token has been debugged and a bounded "
            "Insights read has returned."
        ),
    }


def verify(transport=None) -> dict:
    st = status()
    if st["blocking_reasons"]:
        st["verified"] = False
        st["error"] = "cannot verify while configuration is incomplete"
        return st

    cfg = m.load_config() or {}
    try:
        dbg = m.debug_token(transport=transport)
    except m.MetaAdsError as exc:
        st["verified"] = False
        st["error"] = m.redact(str(exc))
        return st

    st["token_debug"] = dbg
    problems = []
    if not dbg.get("is_valid"):
        problems.append("token is not valid")
    if not dbg.get("read_only_scope_present"):
        problems.append(f"token does not carry the {m.READ_SCOPE} scope")
    if dbg.get("over_scoped"):
        problems.append(
            "token carries scopes this profile must never hold: "
            + ", ".join(dbg["over_scoped"])
        )
    expected_app = cfg.get("app_id")
    if expected_app and str(dbg.get("app_id")) != str(expected_app):
        problems.append(
            f"token belongs to app {dbg.get('app_id')} but configuration expects {expected_app}"
        )

    acct = m.allowlisted_account_ids(cfg)[0]
    try:
        read = m.insights(
            acct,
            fields=["account_id", "account_name", "spend", "impressions"],
            since=cfg.get("verification_since") or "2026-01-01",
            until=cfg.get("verification_until") or "2026-01-01",
            level="account",
            max_rows=1,
            limit=1,
            config=cfg,
            transport=transport,
        )
    except m.MetaAdsError as exc:
        st["verified"] = False
        st["error"] = m.redact(str(exc))
        st["problems"] = problems
        return st

    if read.get("errors"):
        problems.append("bounded Insights read returned an error")

    st.update({
        "verified": not problems,
        "problems": problems,
        "bounded_read": {
            "account_id": read.get("account_id"),
            "row_count": read.get("row_count"),
            "retrieved_at": read.get("retrieved_at"),
            "pagination_complete": read.get("pagination_complete"),
            "errors": read.get("errors"),
        },
        "identity_note": (
            "Page, Instagram actor, Pixel or dataset, and catalog references are "
            "matched against owner configuration, not discovered. This profile does "
            "not enumerate a business's assets."
        ),
    })
    if st["verified"]:
        st["status"] = "bounded_read_completed"
    return st


REVOKE_HELP = """\
Revoking Meta access for this profile

1. Remove the stored credentials from the profile directory:
     rm -f "$HERMES_HOME/ads_meta_token.json" \\
           "$HERMES_HOME/ads_meta_account.json"

2. Remove the app's access at the Meta account level:
     https://www.facebook.com/settings?tab=business_tools

3. Remove the asset assignment in Business Settings:
     Business Settings > Users (or System Users) > remove the ad-account and
     Page assignments granted to this integration.

Step 1 alone stops this profile from reading. Steps 2 and 3 are what actually
withdraw the access grant. A token described as non-expiring remains usable
until it is revoked this way.
"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Meta Ads connection status")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--contract", action="store_true")
    ap.add_argument("--verify", action="store_true",
                    help="debug the token and perform the bounded verification read")
    ap.add_argument("--revoke-help", action="store_true")
    ap.add_argument("--format", choices=["json", "text"], default="text")
    args = ap.parse_args()

    if args.revoke_help:
        print(REVOKE_HELP)
        return 0
    if args.contract:
        print(json.dumps(m.describe_contract(), indent=2))
        return 0
    if args.verify:
        out = verify()
        print(json.dumps(out, indent=2) if args.format == "json"
              else f"verified: {out.get('verified')}  status: {out.get('status')}")
        return 0 if out.get("verified") else 1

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
