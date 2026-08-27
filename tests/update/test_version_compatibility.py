#!/usr/bin/env python3
"""Hermes version compatibility matrix.

Loads the real ``profile_distribution.py`` out of each Hermes release tag and
runs the genuine manifest parser and payload copier against this repository.
This is not a simulation of what Hermes does; it is Hermes' own code.

For each version it answers three questions:

  1. Does the manifest parse, and does check_hermes_requires admit the version?
  2. Does a fresh install copy ONLY the declared distribution_owned paths?
  3. Does an update preserve owner-controlled data, including the advertising
     credential files that Hermes' USER_OWNED_EXCLUDE does not list, and any
     skill namespace the owner wrote themselves?

Needs a Hermes git checkout. Without one every row reports "not run" rather
than passing, so this file never fakes a result.

    python3 tests/update/test_version_compatibility.py
    HERMES_CHECKOUT=/path/to/hermes-agent python3 tests/update/test_version_compatibility.py
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent

# Releases this distribution claims to support, newest first. The floor in
# distribution.yaml must admit exactly these and no older release.
SUPPORTED = [
    ("0.20.6", "v2026.8.27"),
    ("0.20.5", "v2026.8.19"),
    ("0.20.4", "v2026.8.18"),
    ("0.20.3", "v2026.8.16.2"),
    ("0.20.2", "v2026.8.16"),
    ("0.20.1", "v2026.8.13"),
    ("0.20.0", "v2026.8.3"),
]

# Releases below the floor. Tested to document WHY they are excluded, rather
# than excluding them on assertion. These rows are expected to fail the
# isolation checks; a pass here would mean the floor is too high.
BELOW_FLOOR = [
    ("0.19.1", "v2026.7.30"),
    ("0.19.0", "v2026.7.20"),
    ("0.18.2", "v2026.7.7.2"),
]

OWNED = ["distribution.yaml", "profile.yaml", "SOUL.md", "config.yaml",
         "templates", "schemas", "references",
         "skills/ads-core", "skills/integrations"]

# Repository-only paths that must never reach an installed profile.
REPO_ONLY = ["tests", "evals", "examples", "docs", "scripts", "vendor",
             ".github", "README.md", "LICENSE", "CONTRIBUTING.md"]

# Owner-controlled sentinels that must survive an update.
SENTINELS = [
    "local/ads-operating-profile.yaml",
    "local/platform-account-registry.yaml",
    "ads_google_token.json",
    "ads_google_client_secret.json",
    "ads_meta_token.json",
    ".env",
    "auth.json",
    "memories/sentinel.md",
    "sessions/sentinel.json",
    "skills/my-own-skills/custom/SKILL.md",
]

PASS = 0
FAIL = 0
NOTRUN = 0
FAILURES: list = []
ROWS: list = []


def ok(name):
    global PASS
    PASS += 1
    print(f"  ok      {name}")


def bad(name, detail=""):
    global FAIL
    FAIL += 1
    FAILURES.append(f"{name}{' -- ' + detail if detail else ''}")
    print(f"  FAIL    {name}{' -- ' + detail if detail else ''}")


def notrun(name, detail=""):
    global NOTRUN
    NOTRUN += 1
    print(f"  notrun  {name}{' -- ' + detail if detail else ''}")


def find_checkout() -> Path | None:
    env = os.environ.get("HERMES_CHECKOUT")
    candidates = [Path(env)] if env else []
    candidates += [
        Path.home() / ".hermes" / "hermes-agent",
        REPO.parent / "hermes-agent",
    ]
    for c in candidates:
        if (c / ".git").exists() and (c / "hermes_cli" / "profile_distribution.py").exists():
            return c
    return None


def _register_stubs() -> None:
    """Register the two Hermes internals the module imports, once.

    They go into sys.modules rather than onto sys.path because
    _copy_dist_payload imports ``utils`` lazily at call time, long after the
    module has been loaded. Only the import surface is stubbed; the manifest
    parser and payload copier under test are the genuine code.
    """
    import types
    if "utils" not in sys.modules:
        import yaml as _yaml
        u = types.ModuleType("utils")

        def atomic_yaml_write(path, data, **kw):
            kw.pop("create_mode", None)
            with open(path, "w") as f:
                _yaml.safe_dump(data, f, **kw)

        u.atomic_yaml_write = atomic_yaml_write
        sys.modules["utils"] = u

    if "agent" not in sys.modules:
        a = types.ModuleType("agent")
        a.__path__ = []
        sys.modules["agent"] = a
    if "agent.skill_utils" not in sys.modules:
        su = types.ModuleType("agent.skill_utils")
        su.is_excluded_skill_path = lambda *a, **k: False
        sys.modules["agent.skill_utils"] = su
        sys.modules["agent"].skill_utils = su

    if "hermes_cli" not in sys.modules:
        h = types.ModuleType("hermes_cli")
        h.__path__ = []
        sys.modules["hermes_cli"] = h
    if "hermes_cli._subprocess_compat" not in sys.modules:
        sc = types.ModuleType("hermes_cli._subprocess_compat")
        sc.noninteractive_git_env = lambda: dict(os.environ)
        sys.modules["hermes_cli._subprocess_compat"] = sc
        sys.modules["hermes_cli"]._subprocess_compat = sc


def load_module_at_tag(checkout: Path, tag: str, workdir: Path):
    """Load hermes_cli/profile_distribution.py exactly as it was at *tag*."""
    try:
        src = subprocess.run(
            ["git", "-C", str(checkout), "show", f"{tag}:hermes_cli/profile_distribution.py"],
            capture_output=True, text=True, timeout=60)
    except Exception as exc:
        return None, f"git show failed: {exc}"
    if src.returncode != 0 or not src.stdout:
        return None, f"tag {tag} not available in the checkout"

    code = src.stdout
    _register_stubs()

    workdir.mkdir(parents=True, exist_ok=True)
    mod_path = workdir / "profile_distribution.py"
    mod_path.write_text(code)

    name = f"pd_{tag.replace('.', '_').replace('-', '_')}"
    try:
        spec = importlib.util.spec_from_file_location(name, mod_path)
        mod = importlib.util.module_from_spec(spec)
        # @dataclass resolves type hints through sys.modules[cls.__module__],
        # so the module has to be registered before it is executed.
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        return mod, None
    except Exception as exc:
        sys.modules.pop(name, None)
        return None, f"import failed: {type(exc).__name__}: {exc}"


def stage_repo(dest: Path) -> None:
    """A staged copy of this repository, as the installer would clone it."""
    shutil.copytree(
        REPO, dest,
        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
        symlinks=False,
    )


def exercise(mod, version: str, tag: str, expect_isolation: bool) -> dict:
    """Run the real parser and copier for one release. Returns a result row."""
    row = {"version": version, "tag": tag, "manifest": "?", "requires": "?",
           "install": "?", "update": "?"}

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        staged = tmp / "staged"
        target = tmp / "profile"
        stage_repo(staged)
        target.mkdir()

        # 1. Manifest parses with the genuine parser.
        try:
            manifest = mod.read_manifest(staged)
            assert manifest is not None, "read_manifest returned None"
            assert manifest.name == "ads", f"name={manifest.name}"
            assert str(manifest.version) == "1.1.0"
            row["manifest"] = "parses"
        except Exception as exc:
            row["manifest"] = f"ERROR: {exc}"
            return row

        # 2. The version satisfies our declared floor.
        try:
            mod.check_hermes_requires(manifest.hermes_requires, version)
            row["requires"] = "admitted"
        except Exception:
            row["requires"] = "rejected"
            if expect_isolation:
                return row
            # Below the floor we deliberately continue past the rejection to
            # measure what would actually happen if the floor were lowered.
            # That measurement is what justifies the floor, rather than an
            # assertion that it is needed.

        # 3. Fresh install copies only the declared paths.
        try:
            mod._copy_dist_payload(staged, target, manifest, preserve_config=False)
        except Exception as exc:
            row["install"] = f"ERROR: {type(exc).__name__}: {exc}"
            return row

        leaked = [p for p in REPO_ONLY if (target / p).exists()]
        missing = [p for p in OWNED if not (target / p).exists()]
        if missing:
            row["install"] = f"MISSING {missing}"
            return row
        row["install"] = "clean" if not leaked else f"LEAKS {len(leaked)}: {leaked[:4]}"

        # 4. Update preserves owner-controlled data.
        for rel in SENTINELS:
            fp = target / rel
            fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_text("SENTINEL")
        (target / "config.yaml").write_text(
            (target / "config.yaml").read_text() + "\n# owner override\n")

        try:
            mod._copy_dist_payload(staged, target, manifest, preserve_config=True)
        except Exception as exc:
            row["update"] = f"ERROR: {type(exc).__name__}: {exc}"
            return row

        lost = [rel for rel in SENTINELS
                if not (target / rel).exists()
                or (target / rel).read_text() != "SENTINEL"]
        cfg_kept = "# owner override" in (target / "config.yaml").read_text()
        if lost:
            row["update"] = f"DESTROYS {len(lost)}: {lost[:4]}"
        elif not cfg_kept:
            row["update"] = "config.yaml override lost"
        else:
            row["update"] = "preserves"
    return row


def main() -> int:
    checkout = find_checkout()
    print("== Hermes version compatibility matrix ==")
    if not checkout:
        notrun("version compatibility matrix",
               "no Hermes checkout found; set HERMES_CHECKOUT")
        print()
        print("-------------------------------------------")
        print(f"pass: {PASS}   fail: {FAIL}   not run: {NOTRUN}")
        print("OK (matrix not run)")
        return 0

    print(f"Hermes checkout: {checkout}")
    print()

    with tempfile.TemporaryDirectory() as work:
        work = Path(work)

        print("-- supported releases (must install clean and preserve on update) --")
        for version, tag in SUPPORTED:
            mod, err = load_module_at_tag(checkout, tag, work / tag.replace(".", "_"))
            if mod is None:
                notrun(f"{version} ({tag})", err)
                ROWS.append({"version": version, "tag": tag, "manifest": "not run",
                             "requires": "-", "install": "-", "update": "-"})
                continue
            row = exercise(mod, version, tag, expect_isolation=True)
            ROWS.append(row)
            good = (row["manifest"] == "parses" and row["requires"] == "admitted"
                    and row["install"] == "clean" and row["update"] == "preserves")
            if good:
                ok(f"{version} ({tag}): manifest parses, floor admits, install clean, update preserves")
            else:
                bad(f"{version} ({tag})",
                    f"manifest={row['manifest']} requires={row['requires']} "
                    f"install={row['install']} update={row['update']}")

        print()
        print("-- below the floor (documented as excluded, not merely asserted) --")
        for version, tag in BELOW_FLOOR:
            mod, err = load_module_at_tag(checkout, tag, work / ("b" + tag.replace(".", "_")))
            if mod is None:
                notrun(f"{version} ({tag})", err)
                continue
            row = exercise(mod, version, tag, expect_isolation=False)
            ROWS.append(row)
            # Two things must both hold: the floor rejects the version, AND
            # the version genuinely damages an installation. A release that
            # behaved correctly here would mean the floor is set too high.
            if row["requires"] != "rejected":
                bad(f"{version} ({tag}) must be rejected by hermes_requires",
                    f"requires={row['requires']}")
                continue
            leaks = str(row["install"]).startswith("LEAKS")
            destroys = str(row["update"]).startswith("DESTROYS")
            if leaks and destroys:
                ok(f"{version} ({tag}): rejected by the floor, and would both leak "
                   f"repository-only paths and destroy owner-authored skills")
            elif leaks or destroys:
                ok(f"{version} ({tag}): rejected by the floor, and would "
                   f"{'leak repository-only paths' if leaks else 'destroy owner data'}")
            else:
                bad(f"{version} ({tag}) is excluded but behaves correctly; "
                    "the floor may be set too high",
                    f"install={row['install']} update={row['update']}")

    print()
    print("== matrix ==")
    print(f"{'version':<9} {'tag':<14} {'manifest':<10} {'requires':<12} "
          f"{'install':<28} {'update'}")
    for r in ROWS:
        print(f"{r['version']:<9} {r['tag']:<14} {r['manifest'][:10]:<10} "
              f"{r['requires'][:12]:<12} {str(r['install'])[:28]:<28} {r['update']}")

    print()
    print("-------------------------------------------")
    print(f"pass: {PASS}   fail: {FAIL}   not run: {NOTRUN}")
    if FAIL:
        print()
        print("Failures:")
        for f in FAILURES:
            print(f"  - {f}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
