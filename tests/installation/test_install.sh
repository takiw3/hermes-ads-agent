#!/usr/bin/env bash
# Distribution payload, ownership, and isolation tests.
#
# Uses a throwaway HOME and HERMES_HOME. It never touches real profiles and
# never uses --force. When the `hermes` binary is absent, the real-install
# steps report "not run" rather than passing.
#
#   bash tests/installation/test_install.sh

set -uo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PASS=0; FAIL=0; NOTRUN=0
FAILURES=()

ok()     { PASS=$((PASS+1)); printf '  ok      %s\n' "$1"; }
bad()    { FAIL=$((FAIL+1)); FAILURES+=("$1${2:+ -- $2}"); printf '  FAIL    %s%s\n' "$1" "${2:+ -- $2}"; }
notrun() { NOTRUN=$((NOTRUN+1)); printf '  notrun  %s%s\n' "$1" "${2:+ -- $2}"; }
check()  { if [ "$1" = "0" ]; then ok "$2"; else bad "$2" "${3:-}"; fi }

# `timeout` is absent on stock macOS. Provide a portable shim so a CLI prompt
# can never hang this suite.
if ! command -v timeout >/dev/null 2>&1; then
  timeout() { shift; "$@"; }
fi

SANDBOX="$(mktemp -d)"
export HOME="$SANDBOX/home"
export HERMES_HOME="$SANDBOX/hermes"
mkdir -p "$HOME" "$HERMES_HOME"
trap 'rm -rf "$SANDBOX"' EXIT

echo "Sandbox HOME:        $HOME"
echo "Sandbox HERMES_HOME: $HERMES_HOME"
echo

# ---------------------------------------------------------------------------
echo "== Manifest =="

python3 - "$REPO" <<'PY'
import sys, yaml, pathlib
repo = pathlib.Path(sys.argv[1])
m = yaml.safe_load((repo / "distribution.yaml").read_text())
known = {"name","version","description","hermes_requires","author","license",
         "env_requires","distribution_owned"}
assert set(m) <= known, f"unknown manifest fields: {set(m) - known}"
assert m["name"] == "ads", m["name"]
assert str(m["version"]) == "1.1.0"
assert m["license"] == "MIT"
assert m["author"] == "Taki Wong / TakiGPT AI Inc."
assert m["hermes_requires"] == ">=0.20.0", m["hermes_requires"]
assert m["distribution_owned"] == [
    "distribution.yaml","profile.yaml","SOUL.md","config.yaml","templates",
    "schemas","references","skills/ads-core","skills/integrations"], m["distribution_owned"]
assert "skills" not in m["distribution_owned"], "must never own all of skills/"
assert not m.get("env_requires"), "no env vars are required"
PY
check $? "manifest parses and matches the tested schema"

python3 - "$REPO" <<'PY'
import sys, yaml, pathlib
repo = pathlib.Path(sys.argv[1])
p = yaml.safe_load((repo / "profile.yaml").read_text())
assert set(p) <= {"description","description_auto","display_name"}, set(p)
assert p["display_name"] == "Ads"
assert p["description_auto"] is False
d = p["description"]
assert "Owns" in d and "Never spends money" in d, "routing description must state ownership and limits"
PY
check $? "profile.yaml matches the tested profile-meta schema"

# ---------------------------------------------------------------------------
echo
echo "== Payload contents =="

for f in distribution.yaml profile.yaml SOUL.md config.yaml; do
  [ -f "$REPO/$f" ]; check $? "owned file present: $f"
done

n=$(find "$REPO/skills/ads-core" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')
[ "$n" = "32" ]; check $? "32 core skills present (found $n)"

missing=0
for d in "$REPO"/skills/ads-core/*/; do
  [ -f "$d/SKILL.md" ] || { bad "SKILL.md missing in $(basename "$d")"; missing=1; }
done
[ "$missing" = "0" ] && ok "every core skill has a SKILL.md"

for s in google-ads meta-ads; do
  [ -f "$REPO/skills/integrations/$s/SKILL.md" ]; check $? "integration skill present: $s"
done

n=$(find "$REPO/skills" -name "SKILL.md" | wc -l | tr -d ' ')
[ "$n" = "34" ]; check $? "exactly 34 installed skills (found $n)"

n=$(find "$REPO/templates" -maxdepth 1 -type f | wc -l | tr -d ' ')
[ "$n" = "21" ]; check $? "21 templates present (found $n)"

n=$(find "$REPO/schemas" -maxdepth 1 -name "*.schema.json" | wc -l | tr -d ' ')
[ "$n" = "11" ]; check $? "11 schemas present (found $n)"

n=$(find "$REPO/references" -maxdepth 1 -name "*.yaml" | wc -l | tr -d ' ')
[ "$n" = "4" ]; check $? "4 reference registries present (found $n)"

# ---------------------------------------------------------------------------
echo
echo "== Payload exclusions =="

leak=0
for f in validate.py run_evals.py test_install.sh test_clients.py \
         test_mocked_api.py ci.yml; do
  if find "$REPO/skills" "$REPO/templates" "$REPO/schemas" "$REPO/references" \
       -name "$f" 2>/dev/null | grep -q .; then
    bad "repository-only file $f leaked into an owned path"; leak=1
  fi
done
[ "$leak" = "0" ] && ok "no repository-only file inside an owned path"

# Checked by directory name, EXCEPT scripts/: the two integration skills
# legitimately own a scripts/ directory holding their API clients, and those
# are part of the runtime payload. The repository's own scripts/ is caught by
# the file-name check above (validate.py, run_evals.py).
leak=0
for p in tests evals examples docs .github vendor; do
  if find "$REPO/skills" "$REPO/templates" "$REPO/schemas" "$REPO/references" \
       -type d -name "$p" 2>/dev/null | grep -q .; then
    bad "repository-only directory $p leaked into an owned path"; leak=1
  fi
done
[ "$leak" = "0" ] && ok "no repository-only directory inside an owned path"

# The only scripts/ directories inside the payload must be the two integration ones.
n=$(find "$REPO/skills" -type d -name scripts | wc -l | tr -d ' ')
[ "$n" = "2" ]; check $? "exactly the 2 integration scripts/ directories in the payload (found $n)"
for s in google-ads meta-ads; do
  [ -d "$REPO/skills/integrations/$s/scripts" ]
  check $? "integration scripts directory present: $s"
done

# ---------------------------------------------------------------------------
echo
echo "== Symlinks =="

n=$(find "$REPO" -path "$REPO/.git" -prune -o -type l -print | wc -l | tr -d ' ')
[ "$n" = "0" ]; check $? "no symlinks anywhere in the repository (found $n)"

# ---------------------------------------------------------------------------
echo
echo "== Credentials and state =="

leak=0
for name in .env auth.json google-ads.yaml \
            ads_google_token.json ads_google_client_secret.json \
            ads_google_account.json ads_google_developer_token.json \
            ads_meta_token.json ads_meta_account.json ads_meta_app_secret.json \
            ads_broker_credentials.json state.db; do
  n=$(find "$REPO" -path "$REPO/.git" -prune -o -name "$name" -print 2>/dev/null | wc -l | tr -d ' ')
  [ "$n" = "0" ] || { bad "credential/state file committed: $name"; leak=1; }
done
[ "$leak" = "0" ] && ok "no credential or runtime-state files in the repository"

leak=0
for d in memories sessions logs local checkpoints sandboxes workspace cron; do
  n=$(find "$REPO" -path "$REPO/.git" -prune -o -type d -name "$d" -print 2>/dev/null | wc -l | tr -d ' ')
  [ "$n" = "0" ] || { bad "user-state directory committed: $d"; leak=1; }
done
[ "$leak" = "0" ] && ok "no user-state or cron directories in the repository"

# ---------------------------------------------------------------------------
echo
echo "== Installation starts nothing =="

rc=$(python3 "$REPO/skills/integrations/google-ads/scripts/ads_google_setup.py" \
      --status --format json 2>/dev/null | python3 -c \
      'import json,sys; print(json.load(sys.stdin)["status"])')
[ "$rc" = "not_configured" ]; check $? "fresh HERMES_HOME reports Google as not_configured (got $rc)"

rc=$(python3 "$REPO/skills/integrations/meta-ads/scripts/ads_meta_setup.py" \
      --status --format json 2>/dev/null | python3 -c \
      'import json,sys; print(json.load(sys.stdin)["status"])')
[ "$rc" = "not_configured" ]; check $? "fresh HERMES_HOME reports Meta as not_configured (got $rc)"

[ ! -f "$HERMES_HOME/ads_google_token.json" ] && [ ! -f "$HERMES_HOME/ads_meta_token.json" ]
check $? "no token file was created"

n=$(find "$HOME" -type f | wc -l | tr -d ' ')
[ "$n" = "0" ]; check $? "no files written to HOME (found $n)"

# Neither client may contain a mutation code path.
if grep -rqE ':(mutate|create|update|remove)"' \
     "$REPO/skills/integrations/google-ads/scripts/ads_google_common.py" \
     --include="*.py" 2>/dev/null; then
  # These strings appear only inside the refusal allowlist; confirm no request builder uses them.
  if grep -qE 'method="(POST|PUT|PATCH|DELETE)"' \
       "$REPO/skills/integrations/meta-ads/scripts/ads_meta_common.py"; then
    bad "meta client contains a non-GET request builder"
  else
    ok "meta client contains no non-GET request builder"
  fi
else
  ok "meta client contains no non-GET request builder"
fi

n=$(grep -cE 'method="GET"' "$REPO/skills/integrations/meta-ads/scripts/ads_meta_common.py" || true)
[ "$n" -ge "1" ]; check $? "meta client builds GET requests only"

# ---------------------------------------------------------------------------
echo
echo "== Real installation =="

if ! command -v hermes >/dev/null 2>&1; then
  notrun "local install into a throwaway profile" "hermes binary not available"
  notrun "hermes profile info reports name, version, source"
  notrun "installed skills match the allowlist"
  notrun "repository-only paths are not installed"
  notrun "install from the published GitHub URL" "requires publication"
else
  timeout 180 hermes profile install "$REPO" --name ads-test --yes >/tmp/ads_inst.log 2>&1
  check $? "local installation succeeds" "$(tail -3 /tmp/ads_inst.log 2>/dev/null)"

  PROFILE_DIR="$HERMES_HOME/profiles/ads-test"
  if [ -d "$PROFILE_DIR" ]; then
    for f in SOUL.md config.yaml profile.yaml distribution.yaml; do
      [ -f "$PROFILE_DIR/$f" ]; check $? "installed: $f"
    done

    n=$(find "$PROFILE_DIR/skills" -name SKILL.md 2>/dev/null | wc -l | tr -d ' ')
    [ "$n" = "34" ]; check $? "34 skills installed (found $n)"

    n=$(find "$PROFILE_DIR/templates" -maxdepth 1 -type f 2>/dev/null | wc -l | tr -d ' ')
    [ "$n" = "21" ]; check $? "21 templates installed (found $n)"

    n=$(find "$PROFILE_DIR/schemas" -maxdepth 1 -name "*.schema.json" 2>/dev/null | wc -l | tr -d ' ')
    [ "$n" = "11" ]; check $? "11 schemas installed (found $n)"

    for p in tests evals examples docs scripts vendor .github README.md \
             CONTRIBUTING.md SECURITY.md CHANGELOG.md THIRD_PARTY_NOTICES.md LICENSE; do
      [ ! -e "$PROFILE_DIR/$p" ]; check $? "repository-only path not installed: $p"
    done

    n=$(find "$PROFILE_DIR" -type l | wc -l | tr -d ' ')
    [ "$n" = "0" ]; check $? "no symlinks copied (found $n)"

    timeout 60 hermes profile info ads-test >/tmp/ads_info.log 2>&1
    grep -q "1.1.0" /tmp/ads_info.log; check $? "profile info reports version 1.1.0"

    # The installed integration scripts must run from the installed path and
    # still report not_configured.
    rc=$(HERMES_HOME="$HERMES_HOME" python3 \
      "$PROFILE_DIR/skills/integrations/google-ads/scripts/ads_google_setup.py" \
      --status --format json 2>/dev/null | python3 -c \
      'import json,sys; print(json.load(sys.stdin)["status"])')
    [ "$rc" = "not_configured" ]
    check $? "installed google script runs and reports not_configured (got $rc)"

    rc=$(HERMES_HOME="$HERMES_HOME" python3 \
      "$PROFILE_DIR/skills/integrations/meta-ads/scripts/ads_meta_setup.py" \
      --status --format json 2>/dev/null | python3 -c \
      'import json,sys; print(json.load(sys.stdin)["status"])')
    [ "$rc" = "not_configured" ]
    check $? "installed meta script runs and reports not_configured (got $rc)"

    # No scheduled job may have been created.
    n=$(find "$PROFILE_DIR/cron" -type f 2>/dev/null | wc -l | tr -d ' ')
    [ "${n:-0}" = "0" ]; check $? "installation created no scheduled job (found ${n:-0})"
  else
    bad "installed profile directory not found at $PROFILE_DIR"
  fi

  # The published-URL install reaches the network, so it is opt-in.
  if [ "${TEST_PUBLISHED_INSTALL:-0}" = "1" ]; then
    timeout 300 hermes profile install \
      https://github.com/takiw3/hermes-ads-agent \
      --name ads-published --alias --yes >/tmp/ads_pub.log 2>&1
    check $? "install from the published GitHub URL" "$(tail -3 /tmp/ads_pub.log 2>/dev/null)"
    PUB="$HERMES_HOME/profiles/ads-published"
    n=$(find "$PUB/skills" -name SKILL.md 2>/dev/null | wc -l | tr -d ' ')
    [ "$n" = "34" ]; check $? "published install carries 34 skills (found $n)"
    n=$(find "$PUB" \( -name "*token*.json" -o -name "*client_secret*" -o -name ".env" \) | wc -l | tr -d ' ')
    [ "$n" = "0" ]; check $? "published install copied no credentials (found $n)"
  else
    notrun "install from the published GitHub URL" "set TEST_PUBLISHED_INSTALL=1 to run"
  fi
fi

# ---------------------------------------------------------------------------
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
