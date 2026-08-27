#!/usr/bin/env python3
"""Google Ads API read client for the Hermes `ads` profile.

Read-only by construction. This module contains no code path that issues a
mutate, create, update, or remove request. The only HTTP method it can send
to googleads.googleapis.com is GET, plus the single POST required by
`googleAds:searchStream` — which is a *read* endpoint that takes its GAQL
query in the request body. Every other POST target is refused by an explicit
endpoint allowlist before a socket is opened.

Verified against the Google Ads API REST interface, version v25 (v25.1 was
the current minor release on 2026-08-27; minor versions do not contain
breaking changes and share the v25 REST path). Source:
https://developers.google.com/google-ads/api/docs/release-notes

Standard library only. Installing this profile installs no dependency.

Design notes that are load-bearing, not decoration:

* Google Ads uses one OAuth scope for both reads and writes
  (https://www.googleapis.com/auth/adwords). A narrower read-only scope does
  not exist. Read-only access is therefore enforced *server side* by giving
  the connected Google user the Google Ads `Read-only` role, and *client
  side* by this module's endpoint allowlist. Neither alone is sufficient;
  both are documented in docs/google-ads-setup.md.
* `login-customer-id` is read from owner-written configuration and is never
  chosen dynamically, because the selected manager changes effective
  inherited access.
* The developer token is never logged, echoed, returned, or placed in an
  error string. Only a redacted fingerprint is ever surfaced.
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

API_VERSION = "v25"
API_MINOR_CHECKED = "v25.1"
API_CHECKED_AT = "2026-08-27"
API_RELEASE_NOTES = "https://developers.google.com/google-ads/api/docs/release-notes"
API_SUNSET_NOTES = "https://developers.google.com/google-ads/api/docs/sunset-dates"

BASE = f"https://googleads.googleapis.com/{API_VERSION}"
TOKEN_URL = "https://oauth2.googleapis.com/token"

# One scope, used for both reads and writes by Google's design. Documented
# here so nobody "tightens" it to a read-only variant that does not exist.
SCOPE = "https://www.googleapis.com/auth/adwords"

# The complete set of request shapes this module may send. Anything not
# matched here is refused before a connection is made. `searchStream` and
# `search` are POST because GAQL travels in the body; they are reads.
_ALLOWED_POST_SUFFIXES = (
    "/googleAds:searchStream",
    "/googleAds:search",
)
_ALLOWED_GET_PATTERNS = (
    re.compile(r"^/customers:listAccessibleCustomers$"),
    re.compile(r"^/customers/\d+$"),
)

# Any of these appearing in a request path is a mutation attempt.
_MUTATION_MARKERS = (
    ":mutate", ":create", ":update", ":remove", ":apply", ":dismiss",
    ":generate", ":upload", ":addOperations", ":suggest",
)

DEFAULT_TIMEOUT = 45
MAX_ROWS_DEFAULT = 5000
MAX_PAGE_SIZE = 10000

CONFIG_FILENAME = "ads_google_account.json"
TOKEN_FILENAME = "ads_google_token.json"
CLIENT_FILENAME = "ads_google_client_secret.json"
KILL_SWITCH = "kill-switch"


class GoogleAdsError(Exception):
    """Raised for configuration, authorization, and bounded-read failures."""


class ReadOnlyViolation(GoogleAdsError):
    """Raised when something asks this module to reach a mutating endpoint."""


# --------------------------------------------------------------------------
# Paths and owner-controlled state
# --------------------------------------------------------------------------


def hermes_home() -> Path:
    """The profile directory. Owner-controlled files live here, not in the repo."""
    env = os.environ.get("HERMES_HOME")
    if env:
        return Path(env).expanduser()
    return Path.home() / ".hermes"


def local_dir() -> Path:
    return hermes_home() / "local"


def kill_switch_engaged() -> bool:
    """A single file disables every platform capability in this profile.

    Checked before configuration, before credentials, and before any network
    call in both integration modules. `fail closed` means this returns True
    on any doubt.
    """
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
    """Owner-written account configuration. Never authored by the model."""
    return _read_json(hermes_home() / CONFIG_FILENAME)


def load_token() -> Optional[dict]:
    return _read_json(hermes_home() / TOKEN_FILENAME)


def load_client() -> Optional[dict]:
    return _read_json(hermes_home() / CLIENT_FILENAME)


# --------------------------------------------------------------------------
# Redaction
# --------------------------------------------------------------------------

_SECRETISH = re.compile(
    r"(ya29\.[A-Za-z0-9_\-]+|1//[A-Za-z0-9_\-]+|GOCSPX-[A-Za-z0-9_\-]+"
    r"|AIza[0-9A-Za-z_\-]{35}|4/0A[A-Za-z0-9_\-]+)"
)


def redact(text: str) -> str:
    """Strip anything token-shaped out of a string before it can be surfaced."""
    if not text:
        return ""
    out = _SECRETISH.sub("[REDACTED]", str(text))
    out = re.sub(r"(?i)(developer-token\s*[:=]\s*)\S+", r"\1[REDACTED]", out)
    out = re.sub(r"(?i)(authorization\s*[:=]\s*bearer\s+)\S+", r"\1[REDACTED]", out)
    return out


def fingerprint(secret: str) -> str:
    """A stable, non-reversible marker so logs can distinguish two credentials."""
    import hashlib
    if not secret:
        return "none"
    return "sha256:" + hashlib.sha256(secret.encode("utf-8")).hexdigest()[:12]


# --------------------------------------------------------------------------
# Customer id handling
# --------------------------------------------------------------------------


def normalize_customer_id(raw: Any) -> str:
    """`123-456-7890` and `1234567890` are the same account. Digits only."""
    digits = re.sub(r"\D", "", str(raw or ""))
    if len(digits) != 10:
        raise GoogleAdsError(
            f"customer id must be 10 digits, got {len(digits)} from {str(raw)!r}"
        )
    return digits


def allowlisted_customer_ids(config: Optional[dict] = None) -> List[str]:
    cfg = config if config is not None else load_config()
    if not cfg:
        return []
    raw = cfg.get("allowlisted_customer_ids") or []
    out = []
    for item in raw:
        try:
            out.append(normalize_customer_id(item))
        except GoogleAdsError:
            continue
    return out


def assert_allowlisted(customer_id: str, config: Optional[dict] = None) -> str:
    """No read touches an account the owner has not listed. No exceptions."""
    cid = normalize_customer_id(customer_id)
    allowed = allowlisted_customer_ids(config)
    if not allowed:
        raise GoogleAdsError(
            "no Google Ads account is allowlisted; run ads_google_setup.py --status "
            "and add the customer id to the registry before any read"
        )
    if cid not in allowed:
        raise GoogleAdsError(
            f"customer {cid} is not in the owner's allowlist; refusing to read it"
        )
    return cid


# --------------------------------------------------------------------------
# Endpoint guard
# --------------------------------------------------------------------------


def assert_read_only(path: str, method: str) -> None:
    """Refuse anything that is not one of the known read shapes.

    This runs before a socket is opened. It is the client-side half of the
    read-only guarantee; the server-side half is the Google Ads `Read-only`
    user role.
    """
    method = (method or "").upper()
    lowered = path.lower()
    for marker in _MUTATION_MARKERS:
        if marker.lower() in lowered:
            raise ReadOnlyViolation(
                f"refusing {method} {path}: '{marker}' is a mutating endpoint and this "
                "distribution performs no platform mutation"
            )
    if method == "GET":
        if any(p.match(path) for p in _ALLOWED_GET_PATTERNS):
            return
        raise ReadOnlyViolation(f"refusing GET {path}: not an allowlisted read endpoint")
    if method == "POST":
        if any(path.endswith(s) for s in _ALLOWED_POST_SUFFIXES):
            return
        raise ReadOnlyViolation(
            f"refusing POST {path}: the only permitted POST targets are the GAQL read "
            f"endpoints {_ALLOWED_POST_SUFFIXES}"
        )
    raise ReadOnlyViolation(f"refusing {method} {path}: method is not permitted")


# --------------------------------------------------------------------------
# OAuth
# --------------------------------------------------------------------------


def access_token(transport=None) -> str:
    """Exchange the stored refresh token for an access token.

    The refresh token never leaves this function's scope and never appears in
    a return value, an exception, or a log line.
    """
    if kill_switch_engaged():
        raise GoogleAdsError("kill switch engaged: all platform capability is disabled")
    tok = load_token()
    client = load_client()
    if not tok or not tok.get("refresh_token"):
        raise GoogleAdsError("Google Ads is not authorized; no refresh token is stored")
    if not client or not client.get("client_id") or not client.get("client_secret"):
        raise GoogleAdsError("Google OAuth client configuration is missing")

    cached = tok.get("access_token")
    expiry = tok.get("expires_at") or 0
    if cached and float(expiry) > time.time() + 120:
        return cached

    body = urllib.parse.urlencode({
        "client_id": client["client_id"],
        "client_secret": client["client_secret"],
        "refresh_token": tok["refresh_token"],
        "grant_type": "refresh_token",
    }).encode("utf-8")
    req = urllib.request.Request(
        TOKEN_URL, data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    opener = transport or _default_transport
    try:
        status, payload, _ = opener(req, DEFAULT_TIMEOUT)
    except Exception as exc:
        raise GoogleAdsError(f"token refresh failed: {redact(str(exc))}") from None
    if status != 200:
        raise GoogleAdsError(f"token refresh rejected with HTTP {status}")
    data = json.loads(payload or "{}")
    token = data.get("access_token")
    if not token:
        raise GoogleAdsError("token refresh returned no access token")
    return token


def _default_transport(req, timeout: int) -> Tuple[int, str, Dict[str, str]]:
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace"), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace"), dict(exc.headers or {})


# --------------------------------------------------------------------------
# Bounded read
# --------------------------------------------------------------------------


def search(
    customer_id: str,
    query: str,
    *,
    max_rows: int = MAX_ROWS_DEFAULT,
    page_size: int = 1000,
    config: Optional[dict] = None,
    transport=None,
    token: Optional[str] = None,
) -> Dict[str, Any]:
    """Run one bounded GAQL read and return rows plus full provenance.

    The return value always states what was asked for, what came back, and
    what did not — so a caller can never mistake a truncated read for a
    complete one.
    """
    if kill_switch_engaged():
        raise GoogleAdsError("kill switch engaged: all platform capability is disabled")

    cfg = config if config is not None else load_config()
    if not cfg:
        raise GoogleAdsError("Google Ads is not configured")
    cid = assert_allowlisted(customer_id, cfg)

    if not isinstance(query, str) or not query.strip():
        raise GoogleAdsError("a GAQL query is required")
    q = query.strip()
    if not q.upper().startswith("SELECT"):
        raise GoogleAdsError("only SELECT queries are permitted")
    page_size = max(1, min(int(page_size), MAX_PAGE_SIZE))
    max_rows = max(1, int(max_rows))

    login_cid = cfg.get("login_customer_id")
    dev_token = cfg.get("developer_token") or os.environ.get("GOOGLE_ADS_DEVELOPER_TOKEN")
    if not dev_token:
        raise GoogleAdsError("no developer token is configured")

    path = f"/customers/{cid}/googleAds:searchStream"
    assert_read_only(path, "POST")

    headers = {
        "Content-Type": "application/json",
        "developer-token": dev_token,
    }
    if login_cid:
        headers["login-customer-id"] = normalize_customer_id(login_cid)
    headers["Authorization"] = "Bearer " + (token or access_token(transport=transport))

    req = urllib.request.Request(
        BASE + path,
        data=json.dumps({"query": q}).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    opener = transport or _default_transport
    started = time.time()
    status, payload, resp_headers = opener(req, DEFAULT_TIMEOUT)

    result: Dict[str, Any] = {
        "source_system": "google_ads_api",
        "api_version": API_VERSION,
        "customer_id": cid,
        "login_customer_id": normalize_customer_id(login_cid) if login_cid else None,
        "query": q,
        "requested_max_rows": max_rows,
        "page_size": page_size,
        "retrieved_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_seconds": round(time.time() - started, 3),
        "http_status": status,
        "rows": [],
        "row_count": 0,
        "truncated": False,
        "pagination_complete": False,
        "developer_token_fingerprint": fingerprint(dev_token),
        "errors": [],
    }

    if status != 200:
        result["errors"].append(redact(payload)[:2000])
        return result

    try:
        parsed = json.loads(payload or "[]")
    except ValueError as exc:
        result["errors"].append(f"unparseable response: {exc}")
        return result

    # searchStream returns a JSON array of response chunks.
    chunks = parsed if isinstance(parsed, list) else [parsed]
    rows: List[dict] = []
    for chunk in chunks:
        if not isinstance(chunk, dict):
            continue
        for row in chunk.get("results") or []:
            if len(rows) >= max_rows:
                result["truncated"] = True
                break
            rows.append(row)
        if result["truncated"]:
            break

    result["rows"] = rows
    result["row_count"] = len(rows)
    result["pagination_complete"] = not result["truncated"]
    for header in ("x-request-id", "request-id"):
        if resp_headers and header in {k.lower() for k in resp_headers}:
            result["request_id_present"] = True
    return result


def describe_contract() -> Dict[str, Any]:
    """What this module is pinned to, for provenance in every report."""
    return {
        "platform": "google_ads",
        "api_version": API_VERSION,
        "minor_release_checked": API_MINOR_CHECKED,
        "checked_at": API_CHECKED_AT,
        "release_notes": API_RELEASE_NOTES,
        "sunset_schedule": API_SUNSET_NOTES,
        "oauth_scope": SCOPE,
        "scope_note": (
            "Google Ads exposes one scope for reads and writes. A read-only OAuth "
            "scope does not exist. Read-only access is enforced by the Google Ads "
            "user role plus this module's endpoint allowlist."
        ),
        "mutation_capability": "none",
        "permitted_post_endpoints": list(_ALLOWED_POST_SUFFIXES),
        "kill_switch_engaged": kill_switch_engaged(),
    }
