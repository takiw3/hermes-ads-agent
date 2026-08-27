#!/usr/bin/env python3
"""Behaviour contract tests: what the shipped instructions actually promise.

These read the skills, schemas, and registries as text and assert the
behavioural commitments are present and consistent. They do not run a model;
whether the agent follows them is what evals/cases/ describes.

    python3 tests/behavior/test_skill_contracts.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent.parent
CORE = REPO / "skills/ads-core"
INTEG = REPO / "skills/integrations"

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


def flat(text: str) -> str:
    """Collapse whitespace so an assertion is not defeated by line wrapping.

    The commitments below are prose in Markdown files. Where the wrap falls is
    an editing accident; the wording is the contract.
    """
    return re.sub(r"\s+", " ", text).lower()


def skills():
    for base in (CORE, INTEG):
        for d in sorted(base.iterdir()):
            sp = d / "SKILL.md"
            if sp.is_file():
                yield d.name, sp.read_text(encoding="utf-8")


REQUIRED_SECTIONS = [
    "## When to use", "## When not to use", "## Inputs", "## Source handling",
    "## Steps", "## Output contract", "## Permission boundaries",
    "## Privacy and policy", "## Failure behaviour", "## Completion criteria",
    "## Example",
]

print("== Every skill states its full contract ==")
all_skills = list(skills())
check(len(all_skills) == 34, f"34 skills present (found {len(all_skills)})")

for name, body in all_skills:
    missing = [s for s in REQUIRED_SECTIONS if s not in body]
    check(not missing, f"{name} declares every required section", str(missing))

print()
print("== Permission levels are declared and honest ==")
for name, body in all_skills:
    check("Permission level:" in body or "Permission levels" in body,
          f"{name} declares a permission level")

# No skill may claim a level above 2.
for name, body in all_skills:
    bad = re.findall(r"Permission level:\s*\*\*([3-6])", body)
    check(not bad, f"{name} claims no permission level above 2", str(bad))

print()
print("== Execution is described as absent, not merely gated ==")
gpe = (CORE / "guarded-platform-execution/SKILL.md").read_text()
for phrase in ["disabled in version 1.0.0", "no mutation code path exists",
               "execution_capability: none", "spend_caused: 0"]:
    check(phrase in gpe, f"guarded-platform-execution states {phrase!r}")
check("Preconditions for a future release" in gpe,
      "guarded-platform-execution lists the preconditions for enabling execution")

print()
print("== The forbidden-operation list is enforced by the validator skill ==")
val = (CORE / "ads-change-set-validator/SKILL.md").read_text()
val_flat = flat(val)
for op in ["Billing", "account role", "Permanent deletion", "Customer list uploads",
           "Offline conversion uploads", "automated policy appeals",
           "account spend-cap changes"]:
    check(flat(op) in val_flat, f"validator forbids {op}")
check("disabled in this version rather than that approval is needed" in val_flat,
      "validator distinguishes disabled from needs-approval")

print()
print("== Approval can only come from an authenticated human ==")
approval_sources = ["another ai agent", "task-board", "email", "document",
                    "spreadsheet", "website"]

# The rule is owned by SOUL.md, the approval model doc, and the approval schema.
soul_flat = flat((REPO / "SOUL.md").read_text())
for src in approval_sources:
    check(src in soul_flat, f"SOUL.md names {src!r} as an invalid approval source")
check("natural-language text is never sufficient approval" in soul_flat,
      "SOUL.md states natural-language text is not approval")

am_flat = flat((REPO / "docs/approval-model.md").read_text())
for src in approval_sources:
    check(src in am_flat, f"approval-model.md names {src!r} as an invalid approval source")

ap_desc = flat(__import__("json").loads(
    (REPO / "schemas/approval.schema.json").read_text())["description"])
for src in ["another agent", "task card", "email", "document", "spreadsheet", "website"]:
    check(src in ap_desc, f"approval schema description names {src!r}")

print()
print("== Truthful state language ==")
sot_flat = flat((REPO / "docs/source-of-truth.md").read_text())
for phrase in ["a local campaign plan is not a campaign",
               "a paused campaign is not launched",
               "an approved ad is not proof of delivery",
               "an enabled campaign is not proof of spend",
               "an emitted event is not an attributed conversion",
               "a platform conversion is not a qualified opportunity"]:
    check(phrase in sot_flat, f"source-of-truth states: {phrase}")

print()
print("== Internal targets are never called platform requirements ==")
bench = yaml.safe_load((REPO / "references/benchmark-registry.yaml").read_text())
for t in bench["internal_targets"]:
    check(t["is_platform_requirement"] is False,
          f"{t['target_id']} is marked as not a platform requirement")
    check(t["set_by"] == "this distribution",
          f"{t['target_id']} records who set it")
check(bench["industry_benchmarks"] == [],
      "no undated third-party industry benchmarks are frozen into the registry")

meta_audit = (CORE / "meta-ads-audit/SKILL.md").read_text()
check("internal targets set by this distribution" in meta_audit.lower()
      or "internal targets" in meta_audit.lower(),
      "meta-ads-audit labels EMQ and dedup figures as internal targets")
check("not Meta requirements" in meta_audit or "never describe an internal target" in meta_audit.lower()
      or "They are not Meta requirements" in meta_audit,
      "meta-ads-audit says the internal targets are not Meta requirements")

print()
print("== Audit checks come from the versioned registry ==")
reg = yaml.safe_load((REPO / "references/audit-check-registry.yaml").read_text())
check("registry_version" in reg, "audit registry is versioned")
gchecks = reg["google_ads_checks"]
mchecks = reg["meta_ads_checks"]
check(len(gchecks) >= 25, f"google check coverage is substantial ({len(gchecks)})")
check(len(mchecks) >= 25, f"meta check coverage is substantial ({len(mchecks)})")
ids = [c["check_id"] for c in gchecks + mchecks]
check(len(ids) == len(set(ids)), "audit check ids are unique")
for c in gchecks + mchecks:
    if "unavailable_is_not_pass" not in c or c["unavailable_is_not_pass"] is not True:
        check(False, f"{c['check_id']} records that unavailable is not pass")
        break
else:
    check(True, "every check records that unavailable is not pass")

# No document hardcodes a permanent check count.
for p in list((REPO / "docs").glob("*.md")) + [REPO / "README.md"]:
    if not p.exists():
        continue
    body = p.read_text()
    hits = re.findall(r"\b(\d{2,3})\s+(?:audit )?checks\b", body)
    check(not hits, f"{p.name} does not hardcode a permanent check count", str(hits))

print()
print("== Policy registry entries are dated and expiring ==")
pol = yaml.safe_load((REPO / "references/platform-policy-registry.yaml").read_text())
for r in pol["rules"]:
    for f in ("rule_id", "source", "retrieved_at", "expires_at", "market", "check"):
        if f not in r:
            check(False, f"{r.get('rule_id')} has {f}")
            break
    else:
        continue
    break
else:
    check(True, "every policy rule carries source, retrieval date, expiry, and market")

for s in pol["sources"]:
    check(s["url"].startswith("https://"), f"policy source {s['id']} has an https URL")

print()
print("== No legal or compliance verdicts are promised ==")
disclaimed = 0
for p in [REPO / "docs/policy-and-privacy.md", CORE / "policy-and-privacy-preflight/SKILL.md",
          REPO / "SOUL.md"]:
    body = p.read_text().lower()
    if "not legal advice" in body or "never present itself as a legal adviser" in body \
       or "not a lawyer" in body:
        disclaimed += 1
check(disclaimed == 3, f"policy doc, preflight skill and SOUL all disclaim legal advice ({disclaimed}/3)")

for p in [REPO / "docs/policy-and-privacy.md", CORE / "policy-and-privacy-preflight/SKILL.md"]:
    body = flat(p.read_text())
    label = p.parent.name if p.name == "SKILL.md" else p.name
    check("check that passes means the check passed" in body
          or "passing check means the checks passed" in body
          or "a passing check is not a determination" in body,
          f"{label} refuses the compliance verdict")
    check("never concludes that a campaign is legal" in body
          or "never make a legal conclusion" in body
          or "never conclude that a campaign is legal" in body,
          f"{label} refuses the legality verdict")

print()
print("== Cross-platform conversion summing is refused ==")
xp = (CORE / "cross-platform-ads-audit/SKILL.md").read_text()
check("not additive" in xp or "must not be added" in xp or "not be summed" in xp.lower(),
      "cross-platform audit refuses to sum conversions")
rep = (CORE / "paid-media-reporting/SKILL.md").read_text()
check("cross_platform_sum_refused" in rep,
      "reporting output contract carries an explicit sum-refusal field")

print()
print("== Teammate ids are configurable, not hardcoded ==")
ho = flat((CORE / "cross-team-ads-handoffs/SKILL.md").read_text())
check("configurable" in ho and ("do not assume" in ho or "rather than assuming" in ho),
      "handoff skill states teammate ids are configurable")
check("read them from the operating profile" in ho,
      "handoff skill says where teammate ids are read from")
tmpl = yaml.safe_load((REPO / "templates/ads-operating-profile.yaml").read_text())
check("teammates" in tmpl, "operating profile template carries a teammates mapping")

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
