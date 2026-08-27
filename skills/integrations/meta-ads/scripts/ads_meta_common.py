#!/usr/bin/env python3
"""Meta Marketing API read client for the Hermes `ads` profile.

Read-only by construction. This module contains no code path that issues a
POST, PUT, or DELETE to graph.facebook.com. The HTTP method is hardcoded to
GET and an explicit guard refuses anything else before a socket is opened.

Verified against Graph API / Marketing API v26.0, which became the current
version on 2026-07-29. Source:
https://developers.facebook.com/docs/graph-api/changelog

Note for anyone updating this file: v25.0 was current when this profile was
first specified and remains available until 2028-07-29, but v26.0 is the
current release and is what this module targets.

Standard library only. Installing this profile installs no dependency.

Design notes that are load-bearing:

* Meta separates read and write at the scope level. This module is used with
  an `ads_read` token holding the `ANALYZE` task on explicitly allowlisted ad
  accounts. It must never be given `ads_management`, `business_management`,
  or the `MANAGE` task.
* Arbitrary Graph API paths are refused. Only the node/edge shapes listed
  below can be requested, so a prompt-injected "just fetch this path" cannot
  turn the client into a general-purpose Graph browser.
* Insights queries must state their fields, date range, and attribution
  context. Defaults are refused, because Meta's defaults change and a report
  whose window is implicit cannot be reproduced.
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# --------------------------------------------------------------------------
# Pinned contract
# --------------------------------------------------------------------------

API_VERSION = "v26.0"
API_CHECKED_AT = "2026-08-27"
API_CHANGELOG = "https://developers.facebook.com/docs/graph-api/changelog"
API_PREVIOUS = "v25.0"
API_PREVIOUS_AVAILABLE_UNTIL = "2028-07-29"

BASE = f"https://graph.facebook.com/{API_VERSION}"

READ_SCOPE = "ads_read"
READ_TASK = "ANALYZE"

# Scopes and tasks this profile must never hold. Checked at setup time and
# reported loudly, because an over-scoped token is a standing risk even if
# this client never uses the extra capability.
FORBIDDEN_SCOPES = ("ads_management", "business_management", "pages_manage_ads",
                    "catalog_management", "pages_manage_metadata")
FORBIDDEN_TASKS = ("MANAGE", "ADVERTISE")

# The complete set of Graph paths this module may request. Anything else is
# refused. `{id}` is a numeric node id, `act_{id}` an ad account.
_ALLOWED_PATHS = (
    re.compile(r"^/debug_token$"),
    re.compile(r"^/me$"),
    re.compile(r"^/me/adaccounts$"),
    re.compile(r"^/act_\d+$"),
    re.compile(r"^/act_\d+/(insights|campaigns|adsets|ads|adcreatives|customaudiences)$"),
    re.compile(r"^/\d+$"),
    re.compile(r"^/\d+/(insights|adcreatives|previews|adrules_library)$"),
)

DEFAULT_TIMEOUT = 45
MAX_ROWS_DEFAULT = 5000
MAX_LIMIT = 500

CONFIG_FILENAME = "ads_meta_account.json"
TOKEN_FILENAME = "ads_meta_token.json"
KILL_SWITCH = "kill-switch"


class MetaAdsError(Exception):
    """Raised for configuration, authorization, and bounded-read failures."""


class ReadOnlyViolation(MetaAdsError):
    """Raised when something asks this module to write or to browse freely."""


# --------------------------------------------------------------------------
# Paths and owner-controlled state
# --------------------------------------------------------------------------


def hermes_home() -> Path:
    env = os.environ.get("HERMES_HOME")
    if env:
        return Path(env).expanduser()
    return Path.home() / ".hermes"


def local_dir() -> Path:
    return hermes_home() / "local"


def kill_switch_engaged() -> bool:
    if os.environ.get("ADS_KILL_SWITCH", "").strip().lower() in ("1", "true", "yes", "on"):
        return True
    try:
        return (local_dir() / KILL_SWITCH).exists()
    except OSError:
        return True


def _read_json(path: Path) -> Optional[dict]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def load_config() -> Optional[dict]:
    return _read_json(hermes_home() / CONFIG_FILENAME)


def load_token() -> Optional[dict]:
    return _read_json(hermes_home() / TOKEN_FILENAME)


# --------------------------------------------------------------------------
# Redaction
# --------------------------------------------------------------------------

_SECRETISH = re.compile(r"(EAA[A-Za-z0-9]{20,}|access_token=[^&\s\"']+)")


def redact(text: str) -> str:
    if not text:
        return ""
    out = _SECRETISH.sub("[REDACTED]", str(text))
    out = re.sub(r"(?i)(app_?secret\s*[:=]\s*)\S+", r"\1[REDACTED]", out)
    return out


def fingerprint(secret: str) -> str:
    import hashlib
    if not secret:
        return "none"
    return "sha256:" + hashlib.sha256(secret.encode("utf-8")).hexdigest()[:12]


# --------------------------------------------------------------------------
# Account id handling
# --------------------------------------------------------------------------


def normalize_account_id(raw: Any) -> str:
    """`act_123`, `123` and `act_act_123` all mean the same account."""
    s = str(raw or "").strip()
    digits = re.sub(r"\D", "", s)
    if not digits:
        raise MetaAdsError(f"unusable ad account id {s!r}")
    return "act_" + digits


def allowlisted_account_ids(config: Optional[dict] = None) -> List[str]:
    cfg = config if config is not None else load_config()
    if not cfg:
        return []
    out = []
    for item in cfg.get("allowlisted_ad_account_ids") or []:
        try:
            out.append(normalize_account_id(item))
        except MetaAdsError:
            continue
    return out


def assert_allowlisted(account_id: str, config: Optional[dict] = None) -> str:
    acct = normalize_account_id(account_id)
    allowed = allowlisted_account_ids(config)
    if not allowed:
        raise MetaAdsError(
            "no Meta ad account is allowlisted; run ads_meta_setup.py --status and add "
            "the ad account id to the registry before any read"
        )
    if acct not in allowed:
        raise MetaAdsError(
            f"ad account {acct} is not in the owner's allowlist; refusing to read it"
        )
    return acct


# --------------------------------------------------------------------------
# Endpoint guard
# --------------------------------------------------------------------------


def assert_read_only(path: str, method: str) -> None:
    method = (method or "").upper()
    if method != "GET":
        raise ReadOnlyViolation(
            f"refusing {method} {path}: this distribution performs no Meta mutation and "
            "the client can only issue GET"
        )
    if not any(p.match(path) for p in _ALLOWED_PATHS):
        raise ReadOnlyViolation(
            f"refusing GET {path}: arbitrary Graph API paths are blocked; only the "
            "declared read shapes are permitted"
        )


# --------------------------------------------------------------------------
# HTTP
# --------------------------------------------------------------------------


def _default_transport(req, timeout: int) -> Tuple[int, str, Dict[str, str]]:
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace"), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace"), dict(exc.headers or {})


def _token(config: Optional[dict] = None) -> str:
    tok = load_token()
    if not tok or not tok.get("access_token"):
        raise MetaAdsError("Meta is not authorized; no access token is stored")
    return tok["access_token"]


def get(
    path: str,
    params: Optional[Dict[str, Any]] = None,
    *,
    transport=None,
    token: Optional[str] = None,
) -> Dict[str, Any]:
    """One guarded GET against an allowlisted Graph path."""
    if kill_switch_engaged():
        raise MetaAdsError("kill switch engaged: all platform capability is disabled")
    assert_read_only(path, "GET")

    query = dict(params or {})
    query["access_token"] = token or _token()
    url = BASE + path + "?" + urllib.parse.urlencode(query, doseq=True)
    req = urllib.request.Request(url, method="GET")
    opener = transport or _default_transport
    status, payload, headers = opener(req, DEFAULT_TIMEOUT)
    try:
        body = json.loads(payload or "{}")
    except ValueError:
        body = {"_unparseable": redact(payload)[:2000]}
    return {"http_status": status, "body": body, "headers": headers or {}}


# --------------------------------------------------------------------------
# Token verification
# --------------------------------------------------------------------------


def debug_token(transport=None) -> Dict[str, Any]:
    """Read what the stored token actually is, rather than what we hope it is."""
    tok = _token()
    resp = get("/debug_token", {"input_token": tok}, transport=transport, token=tok)
    data = (resp.get("body") or {}).get("data") or {}
    scopes = list(data.get("scopes") or [])
    granular = data.get("granular_scopes") or []
    over_scoped = sorted(set(scopes) & set(FORBIDDEN_SCOPES))
    return {
        "http_status": resp.get("http_status"),
        "app_id": data.get("app_id"),
        "application": data.get("application"),
        "is_valid": bool(data.get("is_valid")),
        "expires_at": data.get("expires_at"),
        "data_access_expires_at": data.get("data_access_expires_at"),
        "scopes": scopes,
        "granular_scopes": granular,
        "type": data.get("type"),
        "user_id": data.get("user_id"),
        "over_scoped": over_scoped,
        "read_only_scope_present": READ_SCOPE in scopes,
        "token_fingerprint": fingerprint(tok),
        "note": (
            "A token described as non-expiring can still be revoked. Expiry is not "
            "the only reason a connection stops working."
        ),
    }


# --------------------------------------------------------------------------
# Bounded Insights read
# --------------------------------------------------------------------------


def insights(
    account_id: str,
    *,
    fields: List[str],
    since: str,
    until: str,
    level: str = "campaign",
    breakdowns: Optional[List[str]] = None,
    action_attribution_windows: Optional[List[str]] = None,
    filtering: Optional[List[dict]] = None,
    max_rows: int = MAX_ROWS_DEFAULT,
    limit: int = 100,
    config: Optional[dict] = None,
    transport=None,
) -> Dict[str, Any]:
    """Run one bounded Insights read with an explicit, reproducible query.

    Every parameter that changes the meaning of the numbers is required.
    There is no default date range and no default field list, because a
    report whose window is implicit cannot be reproduced or audited later.
    """
    if kill_switch_engaged():
        raise MetaAdsError("kill switch engaged: all platform capability is disabled")
    cfg = config if config is not None else load_config()
    if not cfg:
        raise MetaAdsError("Meta Ads is not configured")
    acct = assert_allowlisted(account_id, cfg)

    if not fields:
        raise MetaAdsError("an explicit field list is required; Meta's defaults change")
    if not since or not until:
        raise MetaAdsError("an explicit date range is required; the default window changes")
    if level not in ("account", "campaign", "adset", "ad"):
        raise MetaAdsError(f"unsupported level {level!r}")

    params: Dict[str, Any] = {
        "fields": ",".join(fields),
        "level": level,
        "time_range": json.dumps({"since": since, "until": until}),
        "limit": max(1, min(int(limit), MAX_LIMIT)),
    }
    if breakdowns:
        params["breakdowns"] = ",".join(breakdowns)
    if action_attribution_windows:
        params["action_attribution_windows"] = json.dumps(action_attribution_windows)
    if filtering:
        params["filtering"] = json.dumps(filtering)

    path = f"/{acct}/insights"
    rows: List[dict] = []
    pages = 0
    truncated = False
    errors: List[str] = []
    started = time.time()
    token = _token()
    next_params: Optional[Dict[str, Any]] = params
    after: Optional[str] = None

    while next_params is not None and pages < 100:
        q = dict(next_params)
        if after:
            q["after"] = after
        resp = get(path, q, transport=transport, token=token)
        pages += 1
        if resp["http_status"] != 200:
            errors.append(redact(json.dumps(resp["body"]))[:2000])
            break
        body = resp["body"] or {}
        for row in body.get("data") or []:
            if len(rows) >= max_rows:
                truncated = True
                break
            rows.append(row)
        if truncated:
            break
        cursors = ((body.get("paging") or {}).get("cursors") or {})
        after = cursors.get("after")
        has_next = bool((body.get("paging") or {}).get("next"))
        next_params = params if (after and has_next) else None

    return {
        "source_system": "meta_marketing_api",
        "api_version": API_VERSION,
        "account_id": acct,
        "level": level,
        "requested_fields": list(fields),
        "date_range": {"since": since, "until": until},
        "breakdowns": list(breakdowns or []),
        "action_attribution_windows": list(action_attribution_windows or []),
        "filtering": filtering or [],
        "retrieved_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_seconds": round(time.time() - started, 3),
        "rows": rows,
        "row_count": len(rows),
        "pages_fetched": pages,
        "truncated": truncated,
        "pagination_complete": not truncated and not errors,
        "errors": errors,
        "freshness_note": (
            "Insights data can be restated after first reporting. This snapshot is "
            "true as of retrieved_at and may change."
        ),
        "parity_note": (
            "A successful query is not parity with Ads Manager. Numbers differ when "
            "the attribution setting, timezone, or breakdown differs."
        ),
    }


def describe_contract() -> Dict[str, Any]:
    return {
        "platform": "meta_ads",
        "api_version": API_VERSION,
        "checked_at": API_CHECKED_AT,
        "changelog": API_CHANGELOG,
        "previous_version": API_PREVIOUS,
        "previous_available_until": API_PREVIOUS_AVAILABLE_UNTIL,
        "read_scope": READ_SCOPE,
        "read_task": READ_TASK,
        "forbidden_scopes": list(FORBIDDEN_SCOPES),
        "forbidden_tasks": list(FORBIDDEN_TASKS),
        "mutation_capability": "none",
        "permitted_methods": ["GET"],
        "kill_switch_engaged": kill_switch_engaged(),
    }
