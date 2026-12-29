#!/usr/bin/env python3
"""
AetherRust Size Auditor — Checks Cargo.toml [profile.release] for single-exe size optimization
and measures built binaries in target/release/.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


def audit_cargo(project_dir: Path) -> dict[str, Any]:
    cargo_toml = project_dir / "Cargo.toml"
    if not cargo_toml.exists():
        return {"pass": False, "score": 0, "issues": ["Cargo.toml not found"], "binaries": []}

    text = cargo_toml.read_text(encoding="utf-8", errors="replace")
    checks = [
        ("profile-release-section", r"\[profile\.release\]", 20, "Add [profile.release] section."),
        ("opt-level", r'opt-level\s*=\s*["\']?[zs3]["\']?', 20, 'Set opt-level = "z" (or "s").'),
        ("lto-enabled", r'lto\s*=\s*(?:true|"fat"|"thin")', 20, "Set lto = true for link-time optimization."),
        ("strip-symbols", r'strip\s*=\s*(?:true|"symbols")', 20, "Set strip = true to strip debug symbols."),
        ("codegen-units-1", r"codegen-units\s*=\s*1", 10, "Set codegen-units = 1 for tighter optimization."),
        ("panic-abort", r'panic\s*=\s*"abort"', 10, 'Set panic = "abort" to remove unwinding tables.'),
    ]

    score = 0
    issues: list[str] = []
    for cid, pat, weight, fix in checks:
        if re.search(pat, text):
            score += weight
        else:
            issues.append(f"{cid}: {fix}")

    binaries: list[dict[str, Any]] = []
    rel_dir = project_dir / "target" / "release"
    if rel_dir.exists():
        for p in sorted(rel_dir.iterdir()):
            if p.is_file() and (p.suffix.lower() == ".exe" or (p.suffix == "" and not p.name.startswith("."))):
                if p.stat().st_size > 10_000:
                    binaries.append(
                        {
                            "name": p.name,
                            "size_kb": round(p.stat().st_size / 1024.0, 1),
                            "size_mb": round(p.stat().st_size / (1024.0 * 1024.0), 2),
                        }
                    )

    return {
        "project": str(project_dir.resolve()),
        "score": score,
        "pass": score >= 90,
        "binaries": binaries,
        "issues": issues,
    }


def main() -> None:
    p = argparse.ArgumentParser(prog="rust_size_audit", description="Audit Cargo.toml for single-exe optimization.")
    p.add_argument("path", nargs="?", default=".")
    p.add_argument("--json", action="store_true", dest="as_json")
    args = p.parse_args()
    res = audit_cargo(Path(args.path))
    if args.as_json:
        print(json.dumps(res, indent=2))
    else:
        print(f"AetherRust Size Audit — Score: {res['score']}/100 ({'PASS' if res['pass'] else 'NEEDS TUNING'})")
        for b in res["binaries"]:
            print(f"  Binary: {b['name']} — {b['size_kb']} KB ({b['size_mb']} MB)")
        for issue in res["issues"]:
            print(f"  [!] {issue}")
    sys.exit(0 if res["pass"] else 1)


if __name__ == "__main__":
    main()
