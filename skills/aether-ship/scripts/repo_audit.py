#!/usr/bin/env python3
"""
AetherShip Repo Auditor — Scores any GitHub project (0-100) for launch & star conversion readiness.
Zero external dependencies (Python 3 standard library).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


def audit_repo(repo_dir: Path) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    score = 0

    def record(check_id: str, passed: bool, weight: int, detail: str, fix: str) -> None:
        nonlocal score
        if passed:
            score += weight
        checks.append(
            {
                "id": check_id,
                "passed": passed,
                "weight": weight,
                "detail": detail,
                "fix": None if passed else fix,
            }
        )

    readme_path = next((repo_dir / name for name in ("README.md", "readme.md") if (repo_dir / name).exists()), None)
    readme = readme_path.read_text(encoding="utf-8", errors="replace") if readme_path else ""

    record(
        "readme-exists",
        readme_path is not None and len(readme.strip()) >= 300,
        15,
        "README.md exists and has substantive documentation." if readme_path else "README.md missing or too short.",
        "Create a clear README.md with a 1-sentence value proposition, features, and install command.",
    )

    has_visual = bool(
        re.search(r"!\[[^\]]*\]\([^)]+\)|<img\s+[^>]*src=|demo\.gif|banner\.png|screenshot", readme, re.IGNORECASE)
    )
    record(
        "visual-above-fold",
        has_visual,
        20,
        "Visual preview (banner, screenshot, or demo GIF) found in README.",
        "Add a hero screenshot or animated demo.gif near the top of README.md (biggest driver of GitHub stars).",
    )

    has_install = bool(
        re.search(r"```(?:bash|sh|powershell|pwsh|shell|cmd)?\s*\n.*(?:install|clone|npx|pip|cargo|brew|curl)", readme, re.IGNORECASE | re.DOTALL)
    )
    record(
        "copy-paste-quickstart",
        has_install,
        15,
        "Copy-pasteable quickstart/install command block present.",
        "Include a copy-pasteable 1-line install or quickstart code block in README.md.",
    )

    has_license = any((repo_dir / name).exists() for name in ("LICENSE", "LICENSE.md", "LICENSE.txt"))
    record(
        "license-file",
        has_license,
        10,
        "Open-source LICENSE file present.",
        "Add an MIT or Apache-2.0 LICENSE file so developers can legally adopt your project.",
    )

    has_gitignore = (repo_dir / ".gitignore").exists()
    record(
        "gitignore-present",
        has_gitignore,
        5,
        ".gitignore present.",
        "Add a .gitignore to keep build artifacts and local secrets out of git.",
    )

    workflows_dir = repo_dir / ".github" / "workflows"
    workflow_files = list(workflows_dir.glob("*.yml")) + list(workflows_dir.glob("*.yaml")) if workflows_dir.exists() else []
    record(
        "ci-cd-workflows",
        len(workflow_files) > 0,
        15,
        f"Found {len(workflow_files)} GitHub Actions workflow(s).",
        "Add a GitHub Actions workflow (.github/workflows/ci.yml or release.yml) for automated builds/releases.",
    )

    has_badges = bool(re.search(r"img\.shields\.io|github\.com/[^/]+/[^/]+/actions/workflows", readme, re.IGNORECASE))
    record(
        "status-badges",
        has_badges,
        5,
        "README includes trust badges (CI, license, version).",
        "Add 2-4 crisp shields.io badges (License, CI status, Version) under the title.",
    )

    has_no_broken_local_imgs = True
    broken_refs: list[str] = []
    for match in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", readme):
        ref = match.strip().split()[0]
        if ref.startswith(("http://", "https://", "#")):
            continue
        if not (repo_dir / ref).exists():
            has_no_broken_local_imgs = False
            broken_refs.append(ref)
    record(
        "local-image-links-valid",
        has_no_broken_local_imgs,
        10,
        "All local README image links resolve to real files.",
        f"Fix missing local image reference(s): {', '.join(broken_refs)}",
    )

    has_contributing_or_issues = bool(re.search(r"issues|contributing|roadmap|license", readme, re.IGNORECASE))
    record(
        "community-hooks",
        has_contributing_or_issues,
        5,
        "README includes community/issue/license signposts.",
        "Add links to GitHub Issues, Releases, or Contributing guidelines at the bottom of README.md.",
    )

    return {
        "repo": str(repo_dir.resolve()),
        "score": score,
        "ready_to_launch": score >= 85,
        "checks": checks,
    }


def main() -> None:
    parser = argparse.ArgumentParser(prog="repo_audit", description="Audit a GitHub repo for launch readiness.")
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()

    report = audit_repo(Path(args.path))
    if args.as_json:
        print(json.dumps(report, indent=2))
    else:
        status = "READY TO SHIP" if report["ready_to_launch"] else "NEEDS POLISH"
        print(f"AetherShip Launch Audit — Score: {report['score']}/100 ({status})")
        for c in report["checks"]:
            mark = "[PASS]" if c["passed"] else "[FAIL]"
            print(f"  {mark} (+{c['weight']:2d}) {c['id']}: {c['detail']}")
            if c["fix"]:
                print(f"         Fix: {c['fix']}")
    sys.exit(0 if report["ready_to_launch"] else 1)


if __name__ == "__main__":
    main()
