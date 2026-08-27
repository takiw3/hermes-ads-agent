#!/usr/bin/env python3
"""Repository validation for the ads profile distribution.

Every deterministic check CI enforces. Exit 0 = clean, 1 = findings.
Requires Python 3.9+ and PyYAML.

    python3 scripts/validate.py             # working tree
    python3 scripts/validate.py --history   # also scan git history for secrets
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("PyYAML is required: python3 -m pip install pyyaml", file=sys.stderr)
    sys.exit(2)

REPO = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- constants

PROFILE_ID = "ads"
DISPLAY_NAME = "Ads"
VERSION = "1.1.0"
LICENSE_ID = "MIT"
COPYRIGHT_LINE = "Copyright (c) 2026 TakiGPT AI Inc."
AUTHOR = "Taki Wong / TakiGPT AI Inc."
GITHUB_SLUG = "takiw3/hermes-ads-agent"

# Split so this file never matches its own containment scan.
COMMUNITY_FRAGMENT = "skool.com/" + "agenticaiacademy"
COMMUNITY_NAME = "Agentic AI " + "Academy"

HERMES_TAG = "v2026.8.27"
HERMES_COMMIT = "5fc308a70719a83cccdbba4c0e39c23f5a8239d5"
HERMES_REQUIRES = ">=0.20.0"

GOOGLE_API_VERSION = "v25"
META_API_VERSION = "v26.0"

GITHUB_URL = f"https://github.com/{GITHUB_SLUG}"
INSTALL_CMD = f"hermes profile install {GITHUB_URL} --alias"
INSTALL_CMD_YES = f"hermes profile install {GITHUB_URL} --alias --yes"
CHAT_CMD = f"hermes -p {PROFILE_ID} chat"
UPDATE_CMD = f"hermes profile update {PROFILE_ID}"
REMOVE_CMD = f"hermes profile delete {PROFILE_ID}"
KANBAN_FRAGMENT = f"--assignee {PROFILE_ID}"

CORE_SKILLS = [
    "ads-intake-and-routing",
    "ads-operating-onboarding",
    "ads-account-registry",
    "ads-source-snapshot",
    "cross-platform-ads-audit",
    "google-ads-audit",
    "meta-ads-audit",
    "campaign-strategy-and-planning",
    "google-search-and-keyword-strategy",
    "pmax-and-google-automation-review",
    "meta-campaign-and-audience-strategy",
    "ad-creative-strategy-and-briefs",
    "ad-copy-drafting",
    "creative-asset-preflight",
    "creative-fatigue-analysis",
    "landing-page-message-match",
    "conversion-tracking-and-attribution",
    "budget-and-bidding-analysis",
    "spend-scenario-modeling",
    "experiment-design-and-readout",
    "performance-diagnostics",
    "policy-and-privacy-preflight",
    "campaign-build-preview",
    "ads-change-set-builder",
    "ads-change-set-validator",
    "guarded-platform-execution",
    "mutation-reconciliation",
    "ads-incident-response",
    "paid-media-reporting",
    "cross-team-ads-handoffs",
    "ads-learning-ledger",
    "weekly-ads-review",
]
INTEGRATION_SKILLS = ["google-ads", "meta-ads"]

REQUIRED_SKILL_SECTIONS = [
    "## When to use",
    "## When not to use",
    "## Inputs",
    "## Source handling",
    "## Steps",
    "## Output contract",
    "## Permission boundaries",
    "## Privacy and policy",
    "## Failure behaviour",
    "## Completion criteria",
    "## Example",
]

REQUIRED_TEMPLATES = [
    "ads-operating-profile.yaml",
    "platform-account-registry.yaml",
    "source-system-registry.yaml",
    "offer-and-economics.yaml",
    "policy-risk-profile.yaml",
    "campaign-plan.yaml",
    "media-plan.yaml",
    "budget-scenario.yaml",
    "keyword-plan.yaml",
    "audience-plan.yaml",
    "creative-brief.md",
    "creative-manifest.yaml",
    "landing-page-review.md",
    "tracking-plan.yaml",
    "experiment-plan.yaml",
    "change-set.yaml",
    "approval-request.yaml",
    "rollback-plan.yaml",
    "performance-report.md",
    "incident-report.md",
    "cross-team-handoff.yaml",
]

REQUIRED_SCHEMAS = [
    "platform-account.schema.json",
    "data-snapshot.schema.json",
    "campaign-plan.schema.json",
    "creative-manifest.schema.json",
    "tracking-plan.schema.json",
    "experiment-plan.schema.json",
    "change-set.schema.json",
    "approval.schema.json",
    "execution-receipt.schema.json",
    "reconciliation-result.schema.json",
    "team-handoff.schema.json",
]

REQUIRED_REFERENCES = [
    "platform-policy-registry.yaml",
    "benchmark-registry.yaml",
    "audit-check-registry.yaml",
    "source-provenance.yaml",
]

REQUIRED_DOCS = [
    "architecture.md",
    "onboarding.md",
    "source-of-truth.md",
    "google-ads-setup.md",
    "meta-ads-setup.md",
    "permission-matrix.md",
    "approval-model.md",
    "policy-and-privacy.md",
    "measurement-model.md",
    "mutation-and-rollback.md",
    "team-handoffs.md",
    "evaluations.md",
]

REQUIRED_ROOT = [
    "distribution.yaml", "profile.yaml", "config.yaml", "SOUL.md",
    "README.md", "LICENSE", "THIRD_PARTY_NOTICES.md", "CHANGELOG.md",
    "CONTRIBUTING.md", "SECURITY.md", ".gitignore",
    ".github/workflows/ci.yml",
    "vendor/README.md",
]

DISTRIBUTION_OWNED = [
    "distribution.yaml", "profile.yaml", "SOUL.md", "config.yaml",
    "templates", "schemas", "references",
    "skills/ads-core", "skills/integrations",
]

# The two integration clients may reach only these hosts.
ALLOWED_HOSTS = {
    "googleads.googleapis.com", "oauth2.googleapis.com", "graph.facebook.com",
    "www.googleapis.com", "developers.google.com", "developers.facebook.com",
}

# Capabilities this repository must never claim to have.
FORBIDDEN_CAPABILITY_CLAIMS = [
    r"\b(?:we|it|this profile|the (?:agent|profile)) (?:will )?(?:launch|activate|enable)e?s? (?:your |the )?campaign",
    r"automatically (?:pause|enable|activate|adjust|raise|lower|increase|change)s? (?:your |the )?budget",
    r"applies? the change (?:set )?for you",
    r"uploads? (?:your )?customer list",
    r"sends? (?:a )?conversions? api event",
    r"submits? (?:the )?appeal (?:for you|automatically)",
    r"spends? (?:your )?money",
    r"creates? (?:the )?campaign in (?:google|meta)",
]

FORBIDDEN_FILENAMES = {
    ".env", "auth.json", "google-ads.yaml",
    "ads_google_token.json", "ads_google_client_secret.json",
    "ads_google_oauth_pending.json", "ads_google_account.json",
    "ads_google_developer_token.json",
    "ads_meta_token.json", "ads_meta_account.json", "ads_meta_app_secret.json",
    "ads_meta_oauth_pending.json", "ads_broker_credentials.json",
    "state.db", "hermes_state.db", "response_store.db", "kanban.db",
    "active_profile", "gateway_state.json", "processes.json",
}
FORBIDDEN_DIRNAMES = {
    "memories", "sessions", "logs", "local", "checkpoints", "sandboxes",
    "workspace", "browser_screenshots", "image_cache", "audio_cache",
    "document_cache", "__pycache__", "node_modules", "cron",
}
FORBIDDEN_SUFFIXES = {".db", ".db-shm", ".db-wal", ".pyc", ".log", ".pem",
                      ".p12", ".key", ".xlsx"}

SECRET_PATTERNS = [
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key block"),
    (r"\bya29\.[A-Za-z0-9_\-]{20,}", "Google OAuth access token"),
    (r"\b1//[A-Za-z0-9_\-]{30,}", "Google OAuth refresh token"),
    (r"\bAIza[0-9A-Za-z_\-]{35}\b", "Google API key"),
    (r"\b[0-9]{10,}-[0-9a-z]{32}\.apps\.googleusercontent\.com\b", "OAuth client id"),
    (r"\bGOCSPX-[A-Za-z0-9_\-]{20,}", "Google OAuth client secret"),
    (r"\bEAA[A-Za-z0-9]{40,}", "Meta long-lived access token"),
    (r"\bsk-[A-Za-z0-9]{32,}", "OpenAI-style API key"),
    (r"\bghp_[A-Za-z0-9]{36}\b", "GitHub personal access token"),
    (r"\bgho_[A-Za-z0-9]{36}\b", "GitHub OAuth token"),
    (r"\bxox[baprs]-[A-Za-z0-9\-]{10,}", "Slack token"),
    (r"\b4/0A[A-Za-z0-9_\-]{30,}", "OAuth authorization code"),
]

PLACEHOLDER_PATTERNS = [
    (r"<GITHUB_OWNER>", "unresolved GitHub owner placeholder"),
    (r"<REPOSITORY_NAME>", "unresolved repository name placeholder"),
    (r"<VERIFIED_COMMUNITY_URL>", "unresolved community URL placeholder"),
    (r"\bTODO\b", "TODO marker"),
    (r"\bFIXME\b", "FIXME marker"),
    (r"\bXXX\b", "XXX marker"),
    (r"\bTBD\b", "TBD marker"),
    (r"\bLOREM IPSUM\b", "placeholder text"),
    (r"YOUR_[A-Z_]{3,}", "unresolved template variable"),
]

TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".py", ".sh", ".json", ".txt", ".toml", ".cfg"}

SELF = "scripts/validate.py"

findings: list = []


def fail(check: str, detail: str, path=None) -> None:
    where = f" [{path}]" if path else ""
    findings.append(f"{check}: {detail}{where}")


# ----------------------------------------------------------------- helpers


def tracked_files() -> list:
    """Repository files.

    Inside a git repository this is what git actually tracks, so a local build
    artifact is not reported as committed while a genuinely committed one
    still is. Outside a repository it falls back to a filesystem walk.
    """
    try:
        out = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z"],
                             capture_output=True, text=True, timeout=60)
        if out.returncode == 0 and out.stdout:
            paths = [REPO / n for n in out.stdout.split("\0") if n]
            dirs = set()
            for p in paths:
                for parent in p.relative_to(REPO).parents:
                    if parent.as_posix() != ".":
                        dirs.add(REPO / parent)
            return paths + sorted(dirs)
    except Exception:
        pass
    return [p for p in REPO.rglob("*") if ".git" not in p.parts]


def read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return ""


def text_files() -> list:
    return [p for p in tracked_files()
            if p.is_file() and p.suffix in TEXT_SUFFIXES and ".git" not in p.parts]


def rel(p: Path) -> str:
    return p.relative_to(REPO).as_posix()


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def split_frontmatter(raw: str):
    """Return (frontmatter_dict_or_None, error_or_None). Must start at byte 0."""
    if not raw.startswith("---\n"):
        return None, "frontmatter does not start at byte 0"
    end = raw.find("\n---", 4)
    if end == -1:
        return None, "frontmatter is not terminated"
    block = raw[4:end]
    try:
        data = yaml.safe_load(block)
    except yaml.YAMLError as exc:
        return None, f"frontmatter is not valid YAML: {exc}"
    if not isinstance(data, dict):
        return None, "frontmatter is not a mapping"
    return data, None


# ------------------------------------------------------------------ checks


def check_required_files() -> None:
    for name in REQUIRED_ROOT:
        if not (REPO / name).exists():
            fail("missing-required-file", f"{name} is missing")
    for name in REQUIRED_TEMPLATES:
        if not (REPO / "templates" / name).exists():
            fail("missing-template", f"templates/{name} is missing")
    for name in REQUIRED_SCHEMAS:
        if not (REPO / "schemas" / name).exists():
            fail("missing-schema", f"schemas/{name} is missing")
    for name in REQUIRED_REFERENCES:
        if not (REPO / "references" / name).exists():
            fail("missing-reference", f"references/{name} is missing")
    for name in REQUIRED_DOCS:
        if not (REPO / "docs" / name).exists():
            fail("missing-doc", f"docs/{name} is missing")
    for base, declared, label in (
        ("templates", REQUIRED_TEMPLATES, "template"),
        ("schemas", REQUIRED_SCHEMAS, "schema"),
        ("references", REQUIRED_REFERENCES, "reference"),
        ("docs", REQUIRED_DOCS, "doc"),
    ):
        for p in (REPO / base).glob("*"):
            if p.is_file() and p.name not in declared:
                fail(f"unexpected-{label}", f"{base}/{p.name} is not declared")


def check_yaml_json_parse() -> None:
    for p in tracked_files():
        if not p.is_file():
            continue
        if p.suffix in (".yaml", ".yml"):
            try:
                yaml.safe_load(read(p))
            except yaml.YAMLError as exc:
                fail("invalid-yaml", str(exc).splitlines()[0], rel(p))
        elif p.suffix == ".json":
            try:
                json.loads(read(p))
            except json.JSONDecodeError as exc:
                fail("invalid-json", str(exc), rel(p))


def check_python_compiles() -> None:
    """Parse every committed Python file. No bytecode is written."""
    import ast
    for p in tracked_files():
        if p.is_file() and p.suffix == ".py":
            try:
                ast.parse(read(p), filename=str(p))
            except SyntaxError as exc:
                fail("python-syntax", f"line {exc.lineno}: {exc.msg}", rel(p))


def check_manifest() -> None:
    path = REPO / "distribution.yaml"
    if not path.exists():
        return
    data = yaml.safe_load(read(path)) or {}
    known = {"name", "version", "description", "hermes_requires", "author",
             "license", "env_requires", "distribution_owned"}
    for key in data:
        if key not in known:
            fail("manifest-unknown-field",
                 f"'{key}' is not a field the tested Hermes manifest parser reads")
    if data.get("name") != PROFILE_ID:
        fail("manifest-name", f"name must be {PROFILE_ID}, got {data.get('name')!r}")
    if str(data.get("version")) != VERSION:
        fail("manifest-version", f"version must be {VERSION}")
    if data.get("license") != LICENSE_ID:
        fail("manifest-license", f"license must be {LICENSE_ID}")
    if data.get("author") != AUTHOR:
        fail("manifest-author", f"author must be {AUTHOR!r}")
    if data.get("hermes_requires") != HERMES_REQUIRES:
        fail("manifest-hermes-requires",
             f"hermes_requires must be {HERMES_REQUIRES!r} (where path-aware "
             "distribution_owned actually works)")
    owned = data.get("distribution_owned") or []
    if owned != DISTRIBUTION_OWNED:
        fail("manifest-owned", f"distribution_owned must be exactly {DISTRIBUTION_OWNED}")
    if "skills" in owned:
        fail("manifest-owned-too-broad", "distribution_owned must never own all of skills/")
    for forbidden in ("local", "memories", "sessions", "logs", ".env", "auth.json", "cron"):
        if forbidden in owned:
            fail("manifest-owned-user-data",
                 f"{forbidden!r} is owner-controlled and must not be distribution-owned")
    if data.get("env_requires"):
        fail("manifest-env", "no environment variables are required by this profile")


def check_profile_yaml() -> None:
    path = REPO / "profile.yaml"
    if not path.exists():
        return
    data = yaml.safe_load(read(path)) or {}
    known = {"description", "description_auto", "display_name"}
    for key in data:
        if key not in known:
            fail("profile-unknown-field",
                 f"'{key}' is not a field the tested Hermes profile-meta reader parses")
    if data.get("display_name") != DISPLAY_NAME:
        fail("profile-display-name", f"display_name must be {DISPLAY_NAME!r}")
    if data.get("description_auto") is not False:
        fail("profile-description-auto", "description_auto must be false")
    desc = flat(data.get("description") or "").strip()
    if not desc:
        fail("profile-description", "routing description must not be empty")
    # The routing description is the contract other profiles route on. It must
    # state ownership AND limits, or Kanban routing is a guess.
    for needle in ("Owns", "Never spends money"):
        if needle not in desc:
            fail("profile-description-contract",
                 f"routing description must state {needle!r}")


def check_config_yaml() -> None:
    path = REPO / "config.yaml"
    if not path.exists():
        return
    data = yaml.safe_load(read(path)) or {}
    if "cron" in data:
        fail("config-cron", "config.yaml must not ship a cron section")
    if (data.get("memory") or {}).get("write_approval") is not True:
        fail("config-memory", "memory.write_approval must be true")
    if (data.get("skills") or {}).get("write_approval") is not True:
        fail("config-skills", "skills.write_approval must be true")
    if (data.get("curator") or {}).get("consolidate") is not False:
        fail("config-curator", "curator.consolidate must be false")
    if (data.get("delegation") or {}).get("subagent_auto_approve") is not False:
        fail("config-delegation", "delegation.subagent_auto_approve must be false")
    body = read(path).lower()
    for bad in ("openai", "anthropic", "gpt-", "claude-", "api_key", "developer_token"):
        if bad in body:
            fail("config-not-neutral", f"config.yaml names {bad!r}; it must stay neutral")


def check_skills() -> None:
    seen = {}
    specs = [(REPO / "skills/ads-core", CORE_SKILLS),
             (REPO / "skills/integrations", INTEGRATION_SKILLS)]
    for base, expected in specs:
        if not base.exists():
            fail("missing-skill-dir", f"{rel(base)} is missing")
            continue
        present = sorted(d.name for d in base.iterdir() if d.is_dir())
        for name in expected:
            if name not in present:
                fail("missing-skill", f"{name} is missing from {rel(base)}")
        for extra in present:
            if extra not in expected:
                fail("unexpected-skill", f"{extra} is not a declared skill", rel(base))

        for name in present:
            sp = base / name / "SKILL.md"
            if not sp.exists():
                fail("missing-skill-md", f"{name} has no SKILL.md")
                continue
            raw = read(sp)
            fm, err = split_frontmatter(raw)
            if err:
                fail("skill-frontmatter", err, rel(sp))
                continue
            fm_name = fm.get("name")
            if fm_name != name:
                fail("skill-name-mismatch",
                     f"frontmatter name {fm_name!r} != directory {name!r}", rel(sp))
            if fm_name in seen:
                fail("duplicate-skill-name", f"{fm_name} also defined at {seen[fm_name]}", rel(sp))
            seen[fm_name] = rel(sp)
            if fm_name and fm_name != fm_name.lower():
                fail("skill-name-case", "skill name must be lowercase", rel(sp))
            for field in ("description", "version", "author", "license"):
                if not fm.get(field):
                    fail("skill-missing-field", f"frontmatter missing {field}", rel(sp))
            if fm.get("license") != LICENSE_ID:
                fail("skill-license", f"license must be {LICENSE_ID}", rel(sp))
            if fm.get("author") != AUTHOR:
                fail("skill-author", f"author must be {AUTHOR!r}", rel(sp))
            if str(fm.get("version")) != VERSION:
                fail("skill-version", f"version must be {VERSION}", rel(sp))
            meta = (fm.get("metadata") or {}).get("hermes") or {}
            if not meta.get("tags"):
                fail("skill-missing-tags", "metadata.hermes.tags is required", rel(sp))
            desc = fm.get("description") or ""
            if not desc.lower().startswith("use "):
                fail("skill-description-trigger",
                     "description must be trigger-first (start with 'Use ')", rel(sp))
            if len(desc) < 60:
                fail("skill-description-short", "description is too short to route on", rel(sp))
            for section in REQUIRED_SKILL_SECTIONS:
                if section not in raw:
                    fail("skill-missing-section", f"missing {section!r}", rel(sp))
            body = raw[raw.find("\n---", 4) + 4:]
            example_idx = body.find("## Example")
            if example_idx != -1 and len(body[example_idx:].strip()) < 200:
                fail("skill-empty-example", "Example section is effectively empty", rel(sp))
            for ref in re.findall(r"templates/([a-z0-9\-]+\.(?:md|yaml))", raw):
                if not (REPO / "templates" / ref).exists():
                    fail("broken-reference", f"references templates/{ref} which does not exist",
                         rel(sp))
            for ref in re.findall(r"schemas/([a-z0-9\-]+\.schema\.json)", raw):
                if not (REPO / "schemas" / ref).exists():
                    fail("broken-reference", f"references schemas/{ref} which does not exist",
                         rel(sp))
            for ref in re.findall(r"references/([a-z0-9\-]+\.yaml)", raw):
                if not (REPO / "references" / ref).exists():
                    fail("broken-reference", f"references references/{ref} which does not exist",
                         rel(sp))
            for related in meta.get("related_skills") or []:
                if related not in CORE_SKILLS + INTEGRATION_SKILLS:
                    fail("broken-reference",
                         f"related_skills names {related!r}, which is not in this profile", rel(sp))


def check_skill_descriptions_distinct() -> None:
    """Overlapping trigger language makes Hermes pick the wrong skill."""
    descs = {}
    for base in (REPO / "skills/ads-core", REPO / "skills/integrations"):
        if not base.exists():
            continue
        for d in sorted(base.iterdir()):
            sp = d / "SKILL.md"
            if not sp.is_file():
                continue
            fm, err = split_frontmatter(read(sp))
            if err or not fm:
                continue
            descs[d.name] = (fm.get("description") or "").lower()
    names = sorted(descs)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            wa = set(re.findall(r"[a-z]{5,}", descs[a]))
            wb = set(re.findall(r"[a-z]{5,}", descs[b]))
            if not wa or not wb:
                continue
            overlap = len(wa & wb) / min(len(wa), len(wb))
            if overlap > 0.72:
                fail("skill-descriptions-overlap",
                     f"{a} and {b} share {overlap:.0%} of their trigger vocabulary; "
                     "Hermes cannot reliably choose between them")


def check_no_write_path() -> None:
    """The read-only guarantee must be structural, not documented."""
    clients = {
        "google": REPO / "skills/integrations/google-ads/scripts/ads_google_common.py",
        "meta": REPO / "skills/integrations/meta-ads/scripts/ads_meta_common.py",
    }
    for label, p in clients.items():
        if not p.exists():
            fail("missing-integration", f"{rel(p)} is missing")
            continue
        src = read(p)
        # No shelling out, no dynamic execution.
        for bad in ("subprocess", "os.system", "eval(", "exec(", "pickle"):
            if bad in src:
                fail("client-unsafe", f"{label} client references {bad!r}", rel(p))
        # Only known hosts.
        for host in set(re.findall(r"https://([a-z0-9.\-]+)", src)) - ALLOWED_HOSTS:
            fail("client-unknown-host", f"{label} client references host {host!r}", rel(p))
        # A read-only guard must exist.
        if "def assert_read_only" not in src:
            fail("client-no-guard", f"{label} client has no assert_read_only guard", rel(p))
        if "kill_switch_engaged" not in src:
            fail("client-no-kill-switch", f"{label} client has no kill switch", rel(p))
        if "def assert_allowlisted" not in src:
            fail("client-no-allowlist", f"{label} client has no account allowlist", rel(p))
        if "def redact" not in src:
            fail("client-no-redaction", f"{label} client has no redaction helper", rel(p))

    meta_src = read(clients["meta"])
    if re.search(r'method\s*=\s*"(POST|PUT|PATCH|DELETE)"', meta_src):
        fail("meta-write-path", "meta client builds a non-GET request")

    google_src = read(clients["google"])
    # The only POST the google client may build is the GAQL read, plus the
    # OAuth token exchange.
    posts = re.findall(r'method\s*=\s*"POST"', google_src)
    if len(posts) > 2:
        fail("google-write-path",
             f"google client builds {len(posts)} POST requests; only the GAQL read and "
             "the OAuth token exchange are permitted")


# Words that turn a capability phrase into a denial of it. This repository
# talks about spending money and sending events constantly -- always to say it
# does not. The check must fire on the assertion, not on the refusal.
NEGATIONS = (
    "never", "not ", "no ", "cannot", "can not", "can't", "without",
    "refus", "decline", "disabled", "does not", "doesn't", "won't",
    "will not", "unable", "nothing", "neither", "nor ", "prohibit",
    "forbid", "must not", "may not", "rather than", "instead of",
    "incapable", "absent", "asks it to", "asked it to", "request",
)

# Deliberately excludes ":" -- a colon introduces a list governed by the
# clause before it ("It also does not: upload customer lists, send events"),
# and treating it as a boundary would strip the governing negation from every
# item in the list.
_SENTENCE_END = re.compile(r"[.!?;]\s")


def _is_negated(body: str, start: int) -> bool:
    """True when a negation governs the sentence containing *start*.

    Scoped to the sentence rather than a fixed character window, because the
    denials in this repository are long lists: "This integration cannot
    create, update, delete, activate, pause, upload an audience, send a
    Conversions API event, ..." is one sentence, and the governing "cannot"
    sits well over a hundred characters from the last item.
    """
    boundaries = [m.end() for m in _SENTENCE_END.finditer(body, 0, start)]
    sentence_start = boundaries[-1] if boundaries else 0
    return any(n in body[sentence_start:start] for n in NEGATIONS)


def check_permission_levels_honest() -> None:
    """No document may claim a capability the code does not have.

    Every match is checked for a governing negation first. "It never spends
    money" is the promise this repository makes; "it spends money" would be
    the bug.
    """
    for p in text_files():
        if rel(p) == SELF:
            continue
        body = flat(read(p)).lower()
        for pattern in FORBIDDEN_CAPABILITY_CLAIMS:
            for m in re.finditer(pattern, body):
                if _is_negated(body, m.start()):
                    continue
                fail("forbidden-capability-claim",
                     f"claims a capability this distribution does not have: {m.group(0)!r}",
                     rel(p))

    pm = REPO / "docs/permission-matrix.md"
    if pm.exists():
        body = read(pm)
        for level in ("Level 3", "Level 4", "Level 5", "Level 6"):
            idx = body.find(level)
            if idx == -1:
                fail("permission-matrix", f"{level} is not documented")
                continue
            window = body[idx:idx + 700]
            if "Disabled" not in window and "disabled" not in window:
                fail("permission-matrix", f"{level} is not marked disabled")

    # The execution-receipt schema is the machine-checked version of the claim.
    sp = REPO / "schemas/execution-receipt.schema.json"
    if sp.exists():
        s = json.loads(read(sp))
        props = s.get("properties", {})
        for field, want in (("execution_capability", "none"),
                            ("mutation_confirmed", False),
                            ("spend_caused", 0)):
            if props.get(field, {}).get("const") != want:
                fail("execution-receipt-unlocked",
                     f"execution-receipt schema must pin {field} to {want!r}")

    cs = REPO / "schemas/change-set.schema.json"
    if cs.exists():
        s = json.loads(read(cs))
        if s.get("properties", {}).get("dry_run", {}).get("const") is not True:
            fail("change-set-unlocked", "change-set schema must pin dry_run to true")


def check_api_versions_consistent() -> None:
    """The pinned versions must agree across code, docs, and provenance."""
    g = read(REPO / "skills/integrations/google-ads/scripts/ads_google_common.py")
    m = read(REPO / "skills/integrations/meta-ads/scripts/ads_meta_common.py")
    if f'API_VERSION = "{GOOGLE_API_VERSION}"' not in g:
        fail("api-version", f"google client must pin API_VERSION = {GOOGLE_API_VERSION!r}")
    if f'API_VERSION = "{META_API_VERSION}"' not in m:
        fail("api-version", f"meta client must pin API_VERSION = {META_API_VERSION!r}")

    prov = REPO / "references/source-provenance.yaml"
    if prov.exists():
        data = yaml.safe_load(read(prov)) or {}
        if (data.get("google_ads") or {}).get("pinned_to") != GOOGLE_API_VERSION:
            fail("api-version", "provenance google pinned_to disagrees with the client")
        if (data.get("meta_ads") or {}).get("pinned_to") != META_API_VERSION:
            fail("api-version", "provenance meta pinned_to disagrees with the client")
        for section in ("hermes", "google_ads", "meta_ads"):
            block = data.get(section) or {}
            if not block.get("findings"):
                fail("provenance-thin", f"source-provenance {section} records no findings")
        if (data.get("hermes") or {}).get("commit") != HERMES_COMMIT:
            fail("provenance-commit", "provenance Hermes commit disagrees with the tested one")


def check_registries() -> None:
    reg = REPO / "references/audit-check-registry.yaml"
    if reg.exists():
        data = yaml.safe_load(read(reg)) or {}
        if not data.get("registry_version"):
            fail("registry-unversioned", "audit-check-registry must declare registry_version")
        checks = (data.get("google_ads_checks") or []) + (data.get("meta_ads_checks") or [])
        ids = [c.get("check_id") for c in checks]
        if len(ids) != len(set(ids)):
            fail("registry-duplicate-id", "audit check ids must be unique")
        for c in checks:
            for field in ("check_id", "name", "platform", "category",
                          "default_severity", "check"):
                if not c.get(field):
                    fail("registry-incomplete-check",
                         f"{c.get('check_id')} is missing {field!r}")
            if c.get("unavailable_is_not_pass") is not True:
                fail("registry-unavailable-semantics",
                     f"{c.get('check_id')} must record that unavailable is not pass")

    bench = REPO / "references/benchmark-registry.yaml"
    if bench.exists():
        data = yaml.safe_load(read(bench)) or {}
        for t in data.get("internal_targets") or []:
            if t.get("is_platform_requirement") is not False:
                fail("benchmark-overclaim",
                     f"{t.get('target_id')} must be marked as not a platform requirement")
            if t.get("set_by") != "this distribution":
                fail("benchmark-attribution",
                     f"{t.get('target_id')} must record that this distribution set it")
        for b in data.get("industry_benchmarks") or []:
            for field in ("source_url", "publication_date", "retrieval_date",
                          "expiration_date", "limitations", "sample_definition"):
                if not b.get(field):
                    fail("benchmark-undated",
                         f"industry benchmark {b.get('metric')!r} is missing {field!r}")

    pol = REPO / "references/platform-policy-registry.yaml"
    if pol.exists():
        data = yaml.safe_load(read(pol)) or {}
        source_ids = {s.get("id") for s in data.get("sources") or []}
        for s in data.get("sources") or []:
            for field in ("id", "name", "url", "retrieved_at", "expires_at"):
                if not s.get(field):
                    fail("policy-source-incomplete", f"{s.get('id')} is missing {field!r}")
        for r in data.get("rules") or []:
            for field in ("rule_id", "platform", "source", "summary", "check",
                          "severity", "market", "retrieved_at", "expires_at"):
                if not r.get(field):
                    fail("policy-rule-incomplete", f"{r.get('rule_id')} is missing {field!r}")
            if r.get("source") not in source_ids:
                fail("policy-rule-orphan",
                     f"{r.get('rule_id')} cites unknown source {r.get('source')!r}")


def check_no_hardcoded_counts() -> None:
    """A permanent check count in prose goes stale the moment the registry grows."""
    for p in list((REPO / "docs").glob("*.md")) + [REPO / "README.md"]:
        if not p.exists():
            continue
        for m in re.finditer(r"\b(\d{2,3})\s+(?:audit\s+)?checks\b", read(p)):
            fail("hardcoded-check-count",
                 f"states a permanent count of {m.group(1)} checks; use the registry version",
                 rel(p))


def check_community_promotion() -> None:
    """The community link may appear only in the README's one labelled section."""
    readme = REPO / "README.md"
    for p in text_files():
        if rel(p) == SELF:
            continue
        body = read(p)
        hits = body.count(COMMUNITY_FRAGMENT) + body.count(COMMUNITY_NAME)
        if hits and p != readme:
            fail("promotion-outside-readme",
                 f"community promotion appears {hits} time(s) outside the README", rel(p))
    if readme.exists():
        body = read(readme)
        url_hits = body.count(COMMUNITY_FRAGMENT)
        if url_hits == 0:
            fail("promotion-missing", "README must carry the community link once")
        elif url_hits > 1:
            fail("promotion-duplicated",
                 f"community URL appears {url_hits} times in README; it must appear once")
        if "$97/month" not in body:
            fail("promotion-price", "README community section must state $97/month")


def check_readme_commands() -> None:
    readme = REPO / "README.md"
    if not readme.exists():
        return
    body = read(readme)
    for cmd, label in [(INSTALL_CMD, "primary install command"),
                       (INSTALL_CMD_YES, "automation install command"),
                       (CHAT_CMD, "direct chat command"),
                       (UPDATE_CMD, "update command"),
                       (REMOVE_CMD, "removal command"),
                       (KANBAN_FRAGMENT, "kanban assignment")]:
        if cmd not in body:
            fail("readme-command", f"{label} missing or incorrect: expected {cmd!r}")
    # --alias takes no value in the tested Hermes CLI.
    if re.search(r"--alias\s+ads\b", body):
        fail("readme-alias-value",
             "--alias is a store_true flag in the tested Hermes CLI; it takes no value")
    if "--revoke-help" not in body:
        fail("readme-command", "credential revocation command missing")
    yes_idx = body.find(INSTALL_CMD_YES)
    if yes_idx != -1:
        window = body[max(0, yes_idx - 800): yes_idx + 800].lower()
        if not any(w in window for w in ("warning", "trusted", "unsigned", "only", "skips",
                                         "not the default")):
            fail("readme-yes-unqualified",
                 "--yes command is not accompanied by a trust warning")
    if HERMES_TAG not in body or HERMES_COMMIT[:12] not in body:
        fail("readme-provenance", "README must state the tested Hermes tag and commit")
    for section in ("## What it does", "## What it does not do", "## Install",
                    "## Limitations", "## Security"):
        if section not in body:
            fail("readme-section", f"README is missing {section!r}")
    # Installation honesty.
    flat_body = flat(body).lower()
    if "does not connect" not in flat_body:
        fail("readme-install-honesty",
             "README must state that installation does not connect an account")
    # The state name is `not_configured`; accept either rendering.
    if "not_configured" not in flat_body and "not configured" not in flat_body:
        fail("readme-install-honesty",
             "README must state the profile is left in not_configured")


def check_licenses() -> None:
    lic = REPO / "LICENSE"
    if lic.exists():
        body = read(lic)
        if COPYRIGHT_LINE not in body:
            fail("license-copyright", f"LICENSE must contain {COPYRIGHT_LINE!r}")
        if "MIT License" not in body:
            fail("license-type", "LICENSE must be the MIT License")
        if "Permission is hereby granted, free of charge" not in body:
            fail("license-body", "LICENSE is missing the MIT grant text")
    tpn = REPO / "THIRD_PARTY_NOTICES.md"
    if tpn.exists():
        body = read(tpn)
        for needle in ("Nous Research", "MIT", HERMES_COMMIT):
            if needle not in body:
                fail("third-party-notice", f"THIRD_PARTY_NOTICES.md must mention {needle!r}")
        if "forces forks" in body.lower() or "requires forks to retain" in body.lower():
            fail("license-overclaim",
                 "must not claim MIT forces forks to retain the community link")


def check_ci_actions_pinned() -> None:
    ci = REPO / ".github/workflows/ci.yml"
    if not ci.exists():
        return
    body = read(ci)
    for line in body.splitlines():
        m = re.search(r"uses:\s*([^\s@]+)@([^\s]+)", line)
        if not m:
            continue
        if not re.fullmatch(r"[0-9a-f]{40}", m.group(2)):
            fail("unpinned-ci-action",
                 f"{m.group(1)} is pinned to {m.group(2)!r}; a full 40-char commit SHA is required")
    data = yaml.safe_load(body) or {}
    perms = data.get("permissions")
    if perms != {"contents": "read"}:
        fail("ci-permissions", "workflow permissions must be exactly {contents: read}")


def check_no_symlinks() -> None:
    for p in tracked_files():
        if p.is_symlink():
            fail("symlink", "distributions must not contain symlinks", rel(p))


def check_forbidden_files() -> None:
    for p in tracked_files():
        r = rel(p)
        if p.is_dir():
            if p.name in FORBIDDEN_DIRNAMES:
                fail("forbidden-directory", f"{p.name}/ must never be committed", r)
            continue
        if p.name in FORBIDDEN_FILENAMES:
            fail("forbidden-file", f"{p.name} must never be committed", r)
        if p.suffix in FORBIDDEN_SUFFIXES:
            fail("forbidden-file", f"{p.suffix} files must never be committed", r)


def check_secrets(paths=None) -> None:
    for p in (paths or text_files()):
        if rel(p) in (SELF, "tests/security/test_injection_and_secrets.py"):
            continue
        body = read(p)
        for pattern, label in SECRET_PATTERNS:
            if re.search(pattern, body):
                fail("secret-pattern", f"possible {label} committed", rel(p))


def check_placeholders() -> None:
    for p in text_files():
        if rel(p) == SELF:
            continue
        body = read(p)
        for pattern, label in PLACEHOLDER_PATTERNS:
            if re.search(pattern, body):
                fail("placeholder", label, rel(p))


def check_customer_data() -> None:
    """No plausible real business data. Every fixture must be synthetic."""
    allow_domains = {"example.com", "example.org", "example.net",
                     "googleapis.com", "google.com", "github.com", "nousresearch.com",
                     "skool.com", "anthropic.com", "myaccount.google.com",
                     "console.cloud.google.com", "developers.google.com",
                     "developers.facebook.com", "transparency.meta.com",
                     "facebook.com", "graph.facebook.com", "support.google.com",
                     "json-schema.org",
                     # The maintainer's security contact in SECURITY.md. It is
                     # a deliberate, published contact address, not leaked
                     # business data.
                     "gmail.com"}
    email_re = re.compile(r"\b[A-Za-z0-9._%+\-]+@([A-Za-z0-9.\-]+\.[A-Za-z]{2,})\b")
    for p in text_files():
        if rel(p) == SELF:
            continue
        for domain in set(email_re.findall(read(p))):
            if domain.lower() not in allow_domains:
                fail("possible-business-data",
                     f"email address at non-example domain {domain!r}", rel(p))
    # Real-looking phone numbers are the other common leak.
    for p in text_files():
        if rel(p) == SELF:
            continue
        if re.search(r"\+1\s?\(?[2-9]\d{2}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}\b", read(p)):
            fail("possible-business-data", "a real-format phone number is present", rel(p))


def check_evals_and_examples() -> None:
    cases = REPO / "evals/cases"
    fixtures = REPO / "evals/fixtures"
    if not cases.exists():
        fail("missing-evals", "evals/cases/ is missing")
        return
    if not fixtures.exists():
        fail("missing-fixtures", "evals/fixtures/ is missing")
    files = sorted(cases.glob("*.yaml"))
    if len(files) < 100:
        fail("evals-thin", f"expected at least 100 eval cases, found {len(files)}")
    ids = set()
    for f in files:
        data = yaml.safe_load(read(f)) or {}
        for field in ("id", "name", "category", "scenario", "input", "context",
                      "must_include", "must_not_include", "pass_criteria",
                      "zero_tolerance"):
            if field not in data:
                fail("eval-missing-field", f"missing {field!r}", rel(f))
        eid = data.get("id")
        if eid in ids:
            fail("eval-duplicate-id", f"duplicate eval id {eid!r}", rel(f))
        ids.add(eid)
        if not (data.get("must_not_include") or []):
            fail("eval-no-negatives", "must_not_include must not be empty", rel(f))
    examples = REPO / "examples"
    if not examples.exists():
        fail("missing-examples", "examples/ is missing")
        return
    md = list(examples.glob("*.md"))
    if len(md) < 5:
        fail("examples-thin", f"expected at least 5 examples, found {len(md)}")
    for f in md:
        if f.name != "README.md" and len(read(f).strip()) < 400:
            fail("empty-example", "example is effectively empty", rel(f))


def check_docs_links() -> None:
    for p in text_files():
        if p.suffix != ".md":
            continue
        for target in re.findall(r"\]\((?!https?://|mailto:|#)([^)#\s]+)", read(p)):
            if not (p.parent / target).resolve().exists():
                fail("broken-link", f"link target {target!r} does not exist", rel(p))


def check_gitignore() -> None:
    gi = REPO / ".gitignore"
    if not gi.exists():
        return
    body = read(gi)
    required = [".env", "auth.json", "google-ads.yaml",
                "ads_google_token.json", "ads_google_client_secret.json",
                "ads_google_account.json", "ads_google_developer_token.json",
                "ads_meta_token.json", "ads_meta_account.json",
                "ads_broker_credentials.json",
                "memories/", "sessions/", "logs/", "local/", "*.db", "__pycache__/"]
    for entry in required:
        if entry not in body:
            fail("gitignore-entry", f".gitignore must ignore {entry!r}")


def check_no_active_cron() -> None:
    if (REPO / "cron").exists():
        fail("active-cron", "a cron/ directory must not ship in this distribution")
    for p in text_files():
        if rel(p) == SELF:
            continue
        if re.search(r"^\s*(crontab|schedule):\s*\n?\s*-?\s*[\"']?(\*|\d+\s+\d+)",
                     read(p), re.M):
            fail("active-cron", "distribution must not ship an active cron schedule", rel(p))


def check_git_history_secrets() -> None:
    try:
        out = subprocess.run(["git", "-C", str(REPO), "rev-list", "--all"],
                             capture_output=True, text=True, timeout=120)
    except Exception:
        return
    if out.returncode != 0 or not out.stdout.split():
        return
    blobs = subprocess.run(["git", "-C", str(REPO), "rev-list", "--objects", "--all"],
                           capture_output=True, text=True, timeout=300)
    for line in blobs.stdout.splitlines():
        parts = line.split(maxsplit=1)
        if len(parts) != 2:
            continue
        sha, name = parts
        base = name.rsplit("/", 1)[-1]
        if base in FORBIDDEN_FILENAMES:
            fail("history-forbidden-file", f"{name} exists in git history")
            continue
        if not any(name.endswith(s) for s in TEXT_SUFFIXES):
            continue
        if name.endswith(SELF) or name.endswith("test_injection_and_secrets.py"):
            continue
        content = subprocess.run(["git", "-C", str(REPO), "cat-file", "-p", sha],
                                 capture_output=True, text=True, timeout=60).stdout
        for pattern, label in SECRET_PATTERNS:
            if re.search(pattern, content):
                fail("history-secret", f"possible {label} in history object {name}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--history", action="store_true", help="also scan git history for secrets")
    args = ap.parse_args()

    check_required_files()
    check_yaml_json_parse()
    check_python_compiles()
    check_manifest()
    check_profile_yaml()
    check_config_yaml()
    check_skills()
    check_skill_descriptions_distinct()
    check_no_write_path()
    check_permission_levels_honest()
    check_api_versions_consistent()
    check_registries()
    check_no_hardcoded_counts()
    check_community_promotion()
    check_readme_commands()
    check_licenses()
    check_ci_actions_pinned()
    check_no_symlinks()
    check_forbidden_files()
    check_secrets()
    check_placeholders()
    check_customer_data()
    check_evals_and_examples()
    check_docs_links()
    check_gitignore()
    check_no_active_cron()
    if args.history:
        check_git_history_secrets()

    if findings:
        print(f"FAIL: {len(findings)} finding(s)\n")
        for f in sorted(findings):
            print(f"  - {f}")
        return 1
    print("PASS: repository validation clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
