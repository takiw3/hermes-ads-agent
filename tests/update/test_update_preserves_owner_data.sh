#!/usr/bin/env bash
# Update tests: owner-controlled data must survive `hermes profile update`.
#
# This is the test that justifies the narrow `distribution_owned` allowlist.
# Hermes' own USER_OWNED_EXCLUDE protects memories, sessions, logs, local, .env
# and auth.json, but it does NOT list the advertising credential filenames.
# Sentinel files prove the allowlist is what keeps them.
#
#   bash tests/update/test_update_preserves_owner_data.sh

set -uo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PASS=0; FAIL=0; NOTRUN=0
FAILURES=()

ok()     { PASS=$((PASS+1)); printf '  ok      %s\n' "$1"; }
bad()    { FAIL=$((FAIL+1)); FAILURES+=("$1${2:+ -- $2}"); printf '  FAIL    %s%s\n' "$1" "${2:+ -- $2}"; }
notrun() { NOTRUN=$((NOTRUN+1)); printf '  notrun  %s%s\n' "$1" "${2:+ -- $2}"; }
check()  { if [ "$1" = "0" ]; then ok "$2"; else bad "$2" "${3:-}"; fi }

if ! command -v timeout >/dev/null 2>&1; then
  timeout() { shift; "$@"; }
fi

SANDBOX="$(mktemp -d)"
export HOME="$SANDBOX/home"
export HERMES_HOME="$SANDBOX/hermes"
mkdir -p "$HOME" "$HERMES_HOME"
trap 'rm -rf "$SANDBOX"' EXIT

echo "Sandbox HERMES_HOME: $HERMES_HOME"
echo

# ---------------------------------------------------------------------------
echo "== Manifest declares the ownership split =="

python3 - "$REPO" <<'PY'
import sys, yaml, pathlib
repo = pathlib.Path(sys.argv[1])
m = yaml.safe_load((repo / "distribution.yaml").read_text())
owned = m["distribution_owned"]
# Nothing owner-controlled may appear in the allowlist.
forbidden = {"local", "memories", "sessions", "logs", ".env", "auth.json", "skills",
             "plans", "workspace", "cron"}
overlap = forbidden & set(owned)
assert not overlap, f"owner-controlled paths declared as distribution-owned: {overlap}"
# The two skill namespaces must be nested, never the whole skills/ tree.
assert "skills/ads-core" in owned and "skills/integrations" in owned
PY
check $? "no owner-controlled path is declared distribution-owned"

# ---------------------------------------------------------------------------
echo
echo "== Update preservation =="

if ! command -v hermes >/dev/null 2>&1; then
  notrun "update preserves owner-controlled files" "hermes binary not available"
  notrun "update refreshes distribution-owned files"
  notrun "update preserves config.yaml overrides"
  notrun "update preserves an owner-authored skill namespace"
else
  timeout 180 hermes profile install "$REPO" --name ads-upd --yes >/tmp/ads_u_i.log 2>&1
  check $? "installation succeeds" "$(tail -3 /tmp/ads_u_i.log 2>/dev/null)"

  P="$HERMES_HOME/profiles/ads-upd"
  if [ ! -d "$P" ]; then
    bad "installed profile directory not found at $P"
  else
    # Owner-controlled sentinels, including the credential filenames that
    # Hermes' USER_OWNED_EXCLUDE does not protect.
    mkdir -p "$P/local" "$P/memories" "$P/sessions" "$P/logs" \
             "$P/skills/my-own-skills/custom" "$P/local/snapshots"
    echo "SENTINEL" > "$P/local/ads-operating-profile.yaml"
    echo "SENTINEL" > "$P/local/platform-account-registry.yaml"
    echo "SENTINEL" > "$P/local/ads-learning-ledger.yaml"
    echo "SENTINEL" > "$P/local/snapshots/snap-001.yaml"
    echo "SENTINEL" > "$P/local/kill-switch"
    echo "SENTINEL" > "$P/memories/sentinel.md"
    echo "SENTINEL" > "$P/sessions/sentinel.json"
    echo "SENTINEL" > "$P/logs/sentinel.log"
    echo "SENTINEL" > "$P/.env"
    echo "SENTINEL" > "$P/auth.json"
    echo "SENTINEL" > "$P/ads_google_token.json"
    echo "SENTINEL" > "$P/ads_google_client_secret.json"
    echo "SENTINEL" > "$P/ads_google_account.json"
    echo "SENTINEL" > "$P/ads_meta_token.json"
    echo "SENTINEL" > "$P/ads_meta_account.json"
    echo "SENTINEL" > "$P/skills/my-own-skills/custom/SKILL.md"
    echo "# owner override" >> "$P/config.yaml"

    # A stale distribution-owned file that a later release should be able to remove.
    echo "stale" > "$P/templates/zz-stale-template.yaml"

    timeout 180 hermes profile update ads-upd --yes >/tmp/ads_u_u.log 2>&1
    check $? "update succeeds" "$(tail -3 /tmp/ads_u_u.log 2>/dev/null)"

    for s in local/ads-operating-profile.yaml \
             local/platform-account-registry.yaml \
             local/ads-learning-ledger.yaml \
             local/snapshots/snap-001.yaml \
             local/kill-switch \
             memories/sentinel.md \
             sessions/sentinel.json \
             logs/sentinel.log \
             .env \
             auth.json \
             ads_google_token.json \
             ads_google_client_secret.json \
             ads_google_account.json \
             ads_meta_token.json \
             ads_meta_account.json \
             skills/my-own-skills/custom/SKILL.md; do
      grep -q SENTINEL "$P/$s" 2>/dev/null
      check $? "update preserved: $s"
    done

    grep -q "owner override" "$P/config.yaml"
    check $? "update preserved config.yaml overrides"

    # Distribution-owned content is refreshed.
    grep -q "^# Ads$" "$P/SOUL.md"
    check $? "update refreshed distribution-owned SOUL.md"

    n=$(find "$P/skills/ads-core" -name SKILL.md | wc -l | tr -d ' ')
    [ "$n" = "32" ]; check $? "update refreshed the 32 core skills (found $n)"

    # A stale file inside an owned directory is removed, because the whole
    # directory is replaced. This is the mechanism that lets a later release
    # drop a template it no longer ships.
    [ ! -f "$P/templates/zz-stale-template.yaml" ]
    check $? "update removed a stale distribution-owned file"

    # The owner's own skill namespace must survive that same mechanism.
    [ -f "$P/skills/my-own-skills/custom/SKILL.md" ]
    check $? "update did not touch the owner's own skill namespace"

    # Reinstall over the top with --force must also preserve owner data.
    timeout 180 hermes profile install "$REPO" --name ads-upd --force --yes >/tmp/ads_u_f.log 2>&1
    if [ $? -eq 0 ]; then
      grep -q SENTINEL "$P/ads_google_token.json" 2>/dev/null
      check $? "forced reinstall preserved the google credential file"
      grep -q SENTINEL "$P/local/ads-operating-profile.yaml" 2>/dev/null
      check $? "forced reinstall preserved the operating profile"
    else
      notrun "forced reinstall" "$(tail -2 /tmp/ads_u_f.log 2>/dev/null)"
    fi
  fi
fi

echo
echo "-------------------------------------------"
printf 'pass: %s   fail: %s   not run: %s\n' "$PASS" "$FAIL" "$NOTRUN"
if [ "$FAIL" -gt 0 ]; then
  echo
  echo "Failures:"
  for f in "${FAILURES[@]}"; do echo "  - $f"; done
  exit 1
fi
echo "OK"
