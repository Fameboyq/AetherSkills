#!/usr/bin/env python3
"""
AetherDesign Auditor — Static UI quality & WCAG 2.2 contrast checker.
Detects generic AI-slop styling patterns and computes real contrast ratios.
Zero external dependencies (Python 3 standard library).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SCAN_EXTS = {".html", ".htm", ".css", ".scss", ".jsx", ".tsx", ".vue", ".svelte"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "target", ".venv", "__pycache__"}

SLOP_RULES: list[tuple[str, str, int, re.Pattern[str], str]] = [
    (
        "purple-indigo-gradient",
        "Generic purple/indigo gradient detected (strong AI-template signal).",
        12,
        re.compile(
            r"(from-(?:purple|violet|indigo|fuchsia)-\d+|to-(?:purple|violet|indigo|fuchsia)-\d+|"
            r"linear-gradient\([^)]*(?:#(?:7c3aed|8b5cf6|6366f1|a855f7|9333ea|4f46e5)|purple|indigo|violet))",
            re.IGNORECASE,
        ),
        "Use a solid neutral surface (#09090B / #111113) with a single restrained functional accent.",
    ),
    (
        "neon-box-shadow",
        "Heavy colored neon glow shadow detected.",
        8,
        re.compile(r"box-shadow\s*:[^;]*(?:0\s+0\s+(?:1[5-9]|[2-9]\d)px)[^;]*(?:rgba?\(|#)", re.IGNORECASE),
        "Replace outer neon glow with a crisp 1px border (e.g. #27272A) or subtle elevation shadow.",
    ),
    (
        "over-rounded-card",
        "Excessive pill/bubble radius on container (rounded-3xl / >=24px).",
        5,
        re.compile(r"(?:rounded-3xl|border-radius\s*:\s*(?:2[4-9]|[3-9]\d)px)", re.IGNORECASE),
        "Keep structural card radii tight (6px–12px / rounded-lg) so layouts feel crisp.",
    ),
    (
        "cliche-copy",
        "Generic AI marketing cliché copy detected.",
        6,
        re.compile(
            r"\b(?:revolutionize your|supercharge your|unleash the power|elevate your workflow|"
            r"next-generation ai-powered|seamlessly transform|game-changing solution)\b",
            re.IGNORECASE,
        ),
        "Replace buzzwords with specific numbers, concrete capabilities, or user outcomes.",
    ),
    (
        "outline-none-no-focus",
        "Focus outline removed without a visible focus replacement.",
        10,
        re.compile(r"outline\s*:\s*(?:none|0)\s*;", re.IGNORECASE),
        "Preserve keyboard accessibility using :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }.",
    ),
]


def hex_to_rgb(hex_color: str) -> tuple[int, int, int] | None:
    h = hex_color.lstrip("#").strip()
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        return None
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    fg = hex_to_rgb(fg_hex)
    bg = hex_to_rgb(bg_hex)
    if fg is None or bg is None:
        raise ValueError("Invalid hex color. Expected #RGB or #RRGGBB.")
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def iter_ui_files(root: Path) -> list[Path]:
    if root.is_file():
        return [root]
    found: list[Path] = []
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file() and p.suffix.lower() in SCAN_EXTS:
            found.append(p)
    return sorted(found)


def audit_path(target: Path) -> dict[str, Any]:
    files = iter_ui_files(target)
    findings: list[dict[str, Any]] = []
    score = 100
    has_reduced_motion = False
    has_focus_visible = False
    css_file_count = 0

    for file_path in files:
        content = file_path.read_text(encoding="utf-8", errors="replace")
        if file_path.suffix.lower() in {".css", ".scss", ".html", ".htm"}:
            css_file_count += 1
        if "prefers-reduced-motion" in content:
            has_reduced_motion = True
        if "focus-visible" in content:
            has_focus_visible = True

        lines = content.splitlines()
        for lineno, line in enumerate(lines, start=1):
            for rule_id, message, penalty, pattern, fix in SLOP_RULES:
                if pattern.search(line):
                    if rule_id == "outline-none-no-focus" and "focus-visible" in content:
                        continue
                    findings.append(
                        {
                            "rule": rule_id,
                            "file": str(file_path),
                            "line": lineno,
                            "message": message,
                            "fix": fix,
                            "penalty": penalty,
                        }
                    )
                    score = max(0, score - penalty)

    if css_file_count > 0 and not has_focus_visible:
        findings.append(
            {
                "rule": "missing-focus-visible",
                "file": str(target),
                "line": 0,
                "message": "No :focus-visible styling found across stylesheets.",
                "fix": "Add explicit :focus-visible ring styles for interactive controls.",
                "penalty": 6,
            }
        )
        score = max(0, score - 6)

    if css_file_count > 0 and not has_reduced_motion:
        findings.append(
            {
                "rule": "missing-reduced-motion",
                "file": str(target),
                "line": 0,
                "message": "No @media (prefers-reduced-motion: reduce) fallback found.",
                "fix": "Add a prefers-reduced-motion media query to disable non-essential transitions.",
                "penalty": 4,
            }
        )
        score = max(0, score - 4)

    return {
        "target": str(target),
        "files_scanned": len(files),
        "score": score,
        "grade": "A" if score >= 90 else ("B" if score >= 75 else ("C" if score >= 60 else "D")),
        "findings": findings,
    }


def main() -> None:
    parser = argparse.ArgumentParser(prog="design_audit", description="Audit UI code for AI-slop & WCAG contrast.")
    sub = parser.add_subparsers(dest="command", required=True)

    sa = sub.add_parser("audit", help="Scan a file or directory for AI-slop & accessibility issues")
    sa.add_argument("path", default=".", nargs="?")
    sa.add_argument("--json", action="store_true", dest="as_json")

    sc = sub.add_parser("contrast", help="Calculate exact WCAG 2.2 contrast ratio between two hex colors")
    sc.add_argument("foreground")
    sc.add_argument("background")

    args = parser.parse_args()
    if args.command == "contrast":
        ratio = contrast_ratio(args.foreground, args.background)
        result = {
            "foreground": args.foreground,
            "background": args.background,
            "ratio": ratio,
            "wcag_aa_normal": ratio >= 4.5,
            "wcag_aa_large": ratio >= 3.0,
            "wcag_aaa_normal": ratio >= 7.0,
        }
        print(json.dumps(result, indent=2))
        sys.exit(0 if ratio >= 4.5 else 1)

    report = audit_path(Path(args.path))
    if args.as_json:
        print(json.dumps(report, indent=2))
    else:
        print(f"AetherDesign Audit — {report['files_scanned']} files | Score: {report['score']}/100 ({report['grade']})")
        if not report["findings"]:
            print("  PASS: Zero AI-slop or accessibility warnings detected.")
        for item in report["findings"]:
            loc = f"{item['file']}:{item['line']}" if item["line"] else item["file"]
            print(f"  [-{item['penalty']}] {item['rule']} ({loc})")
            print(f"        {item['message']}")
            print(f"        Fix: {item['fix']}")


if __name__ == "__main__":
    main()
