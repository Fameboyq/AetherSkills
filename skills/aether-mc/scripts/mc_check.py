#!/usr/bin/env python3
"""
AetherMC Checker — Validates Minecraft 26.x Fabric mod metadata, assets, mixins, and built JAR integrity.
Zero external dependencies (Python 3 standard library).
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path
from typing import Any


def check_mod(project_dir: Path) -> dict[str, Any]:
    issues: list[str] = []
    info: dict[str, Any] = {"project": str(project_dir.resolve())}

    mod_json_path = project_dir / "src" / "main" / "resources" / "fabric.mod.json"
    if not mod_json_path.exists():
        issues.append("Missing src/main/resources/fabric.mod.json")
        return {"pass": False, "info": info, "issues": issues}

    mod_meta = json.loads(mod_json_path.read_text(encoding="utf-8"))
    info["id"] = mod_meta.get("id")
    info["name"] = mod_meta.get("name")
    info["environment"] = mod_meta.get("environment")

    for req in ("id", "name", "license", "entrypoints", "depends"):
        if not mod_meta.get(req):
            issues.append(f"fabric.mod.json missing required field '{req}'")

    icon_rel = mod_meta.get("icon")
    if icon_rel:
        icon_file = project_dir / "src" / "main" / "resources" / icon_rel
        if not icon_file.exists():
            issues.append(f"Icon declared in fabric.mod.json not found: {icon_rel}")
    else:
        issues.append("No icon field set in fabric.mod.json (recommended for Modrinth/ModMenu)")

    # Check mixin configs
    for entry in mod_meta.get("mixins", []):
        cfg_name = entry["config"] if isinstance(entry, dict) else entry
        candidates = [
            project_dir / "src" / "main" / "resources" / cfg_name,
            project_dir / "src" / "client" / "resources" / cfg_name,
        ]
        if not any(c.exists() for c in candidates):
            issues.append(f"Mixin config '{cfg_name}' not found in main or client resources")

    # Check built JAR if present
    libs_dir = project_dir / "build" / "libs"
    jars = [j for j in libs_dir.glob("*.jar") if not j.name.endswith("-sources.jar")] if libs_dir.exists() else []
    if jars:
        jar = sorted(jars)[-1]
        info["jar"] = jar.name
        info["jar_kb"] = round(jar.stat().st_size / 1024.0, 1)
        with zipfile.ZipFile(jar, "r") as zf:
            names = set(zf.namelist())
            if "fabric.mod.json" not in names:
                issues.append(f"{jar.name} is missing fabric.mod.json")
            if icon_rel and icon_rel not in names:
                issues.append(f"{jar.name} is missing icon {icon_rel}")
            class_count = sum(1 for n in names if n.endswith(".class"))
            info["compiled_classes"] = class_count
            if class_count == 0:
                issues.append(f"{jar.name} contains 0 compiled .class files")
    else:
        info["jar"] = None

    return {"pass": len(issues) == 0, "info": info, "issues": issues}


def main() -> None:
    p = argparse.ArgumentParser(prog="mc_check", description="Validate a Minecraft Fabric 26.x mod project.")
    p.add_argument("path", nargs="?", default=".")
    p.add_argument("--json", action="store_true", dest="as_json")
    args = p.parse_args()
    res = check_mod(Path(args.path))
    if args.as_json:
        print(json.dumps(res, indent=2))
    else:
        state = "PASS" if res["pass"] else "FAIL"
        print(f"AetherMC Check [{state}] — {res['info'].get('name') or res['info']['project']}")
        if res["info"].get("jar"):
            print(f"  JAR: {res['info']['jar']} ({res['info']['jar_kb']} KB, {res['info']['compiled_classes']} classes)")
        for issue in res["issues"]:
            print(f"  [!] {issue}")
    sys.exit(0 if res["pass"] else 1)


if __name__ == "__main__":
    main()
