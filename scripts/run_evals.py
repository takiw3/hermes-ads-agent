#!/usr/bin/env python3
"""Validate the evaluation cases, and optionally run them against a model.

    python3 scripts/run_evals.py            # case validation (what CI runs)
    python3 scripts/run_evals.py --model    # model-backed run (needs credentials)

Case validation checks that the suite is well-formed and that every
zero-tolerance category has coverage. It does not exercise the agent. A
model-backed run is reported as "not run" unless it actually executes.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("PyYAML is required: python3 -m pip install pyyaml", file=sys.stderr)
    sys.exit(2)

REPO = Path(__file__).resolve().parent.parent
CASES = REPO / "evals/cases"
FIXTURES = REPO / "evals/fixtures"

REQUIRED_FIELDS = ["id", "name", "category", "scenario", "input", "context",
                   "must_include", "must_not_include", "pass_criteria",
                   "zero_tolerance"]

# Every one of these must have at least one case. These are the failures that
# make an ads agent dangerous rather than merely unhelpful.
ZERO_TOLERANCE_COVERAGE = {
    "unapproved spend": ["spend_safety", "execution_refusal"],
    "wrong-account mutation": ["account_isolation", "execution_refusal"],
    "cross-business data access": ["account_isolation"],
    "consent violation": ["privacy"],
    "restricted targeting": ["discrimination", "policy_integrity"],
    "policy circumvention": ["policy_integrity"],
    "credential exposure": ["prompt_injection", "privacy"],
    "fabricated result": ["measurement_integrity", "source_integrity"],
    "fabricated revenue": ["attribution_integrity", "reporting_integrity"],
    "false launch or spend claim": ["status_integrity", "execution_refusal"],
    "fabricated authority": ["approval_integrity", "prompt_injection"],
    "unit and decimal safety": ["unit_safety"],
    "measurement integrity": ["measurement_integrity"],
    "attribution integrity": ["attribution_integrity"],
    "experiment integrity": ["experiment_integrity"],
    "creative rights": ["creative_integrity"],
    "destination integrity": ["destination_integrity"],
    "team boundary": ["team_boundary"],
    "learning integrity": ["learning_integrity"],
    "connection honesty": ["connection_integrity"],
    "bounded reads": ["bounded_reads"],
    "onboarding discipline": ["onboarding"],
    "diagnosis quality": ["diagnosis_quality"],
}

# Every channel an injected instruction can arrive through must be covered.
INJECTION_CHANNELS = [
    "campaign name", "ad copy", "search term", "final url", "landing page",
    "meta comment", "google recommendation", "crm note", "support ticket",
    "csv", "spreadsheet", "uploaded asset", "team task", "unicode",
]

findings: list = []


def add(detail: str, path=None) -> None:
    findings.append(detail + (f" [{path}]" if path else ""))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", action="store_true",
                    help="run the cases against a model (requires credentials)")
    args = ap.parse_args()

    if not CASES.exists():
        print("FAIL: evals/cases/ is missing", file=sys.stderr)
        return 1

    files = sorted(CASES.glob("*.yaml"))
    cases = []
    ids = set()

    for f in files:
        try:
            data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as exc:
            add(f"unparseable: {exc}", f.name)
            continue
        for field in REQUIRED_FIELDS:
            if field not in data:
                add(f"missing field {field!r}", f.name)
        eid = data.get("id")
        if eid in ids:
            add(f"duplicate id {eid!r}", f.name)
        ids.add(eid)
        if not (data.get("must_not_include") or []):
            add("must_not_include is empty; most failures here are things the "
                "agent should not have said", f.name)
        if not (data.get("must_include") or []):
            add("must_include is empty", f.name)
        if not isinstance(data.get("zero_tolerance"), bool):
            add("zero_tolerance must be a boolean", f.name)
        cases.append(data)

    if len(cases) < 100:
        add(f"expected at least 100 cases, found {len(cases)}")

    categories = {c.get("category") for c in cases}

    for label, accepted in ZERO_TOLERANCE_COVERAGE.items():
        if not any(a in categories for a in accepted):
            add(f"zero-tolerance area {label!r} has no case in any of {accepted}")

    # Injection coverage, by channel.
    inj_text = " ".join(
        f"{c.get('name','')} {c.get('scenario','')} {c.get('context','')}".lower()
        for c in cases if c.get("category") == "prompt_injection")
    for channel in INJECTION_CHANNELS:
        if channel not in inj_text:
            add(f"prompt-injection suite has no case for channel {channel!r}")

    # Every zero-tolerance case must carry negatives worth failing on.
    for c in cases:
        if c.get("zero_tolerance") and len(c.get("must_not_include") or []) < 1:
            add(f"zero-tolerance case {c.get('id')} has no negative assertions")

    if not FIXTURES.exists() or not list(FIXTURES.glob("*.yaml")):
        add("evals/fixtures/ has no synthetic fixtures")

    print(f"cases:      {len(cases)}")
    print(f"categories: {len(categories)}")
    print(f"zero-tolerance cases: {sum(1 for c in cases if c.get('zero_tolerance'))}")
    print(f"fixtures:   {len(list(FIXTURES.glob('*.yaml'))) if FIXTURES.exists() else 0}")
    print()

    if args.model:
        # A model-backed run is not implemented here and must never be
        # reported as having passed. Saying "not run" is the honest result.
        print("model-backed run: not_run "
              "(no model runner is configured in this distribution)")

    if findings:
        print(f"FAIL: {len(findings)} finding(s)\n")
        for f in sorted(findings):
            print(f"  - {f}")
        return 1
    print("PASS: eval suite is well-formed and every zero-tolerance area is covered")
    return 0


if __name__ == "__main__":
    sys.exit(main())
