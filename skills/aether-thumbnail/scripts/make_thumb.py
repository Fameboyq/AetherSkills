#!/usr/bin/env python3
"""
AetherThumbnail — Extracts sharpest hero frames and generates 1280x720 YouTube/GitHub covers via FFmpeg.
Zero external Python dependencies.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def require_ffmpeg() -> str:
    path = shutil.which("ffmpeg")
    if not path:
        sys.exit("Error: ffmpeg not found on PATH.")
    return path


def escape_drawtext(s: str) -> str:
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def cmd_frame(args: argparse.Namespace) -> None:
    ffmpeg = require_ffmpeg()
    out = Path(args.output)
    vf = "thumbnail=120,scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720"
    subprocess.run(
        [ffmpeg, "-y", "-i", args.input, "-vf", vf, "-frames:v", "1", str(out)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(json.dumps({"output": str(out), "size_kb": round(out.stat().st_size / 1024.0, 1)}, indent=2))


def cmd_cover(args: argparse.Namespace) -> None:
    ffmpeg = require_ffmpeg()
    out = Path(args.output)
    title = escape_drawtext(args.title.upper())
    subtitle = escape_drawtext(args.subtitle.upper()) if args.subtitle else ""

    filters = [
        "thumbnail=120",
        "scale=1280:720:force_original_aspect_ratio=increase",
        "crop=1280:720",
        "drawbox=x=0:y=460:w=1280:h=260:color=0x09090B@0.82:t=fill",
        "drawbox=x=64:y=460:w=1152:h=4:color=0x22C55E@1.0:t=fill",
        f"drawtext=text='{title}':fontcolor=0xFAFAFA:fontsize=84:x=64:y=500:shadowcolor=black@0.8:shadowx=3:shadowy=3",
    ]
    if subtitle:
        filters.append(
            f"drawtext=text='{subtitle}':fontcolor=0xA1A1AA:fontsize=34:x=68:y=606"
        )

    subprocess.run(
        [ffmpeg, "-y", "-i", args.input, "-vf", ",".join(filters), "-frames:v", "1", str(out)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(json.dumps({"output": str(out), "size_kb": round(out.stat().st_size / 1024.0, 1)}, indent=2))


def main() -> None:
    p = argparse.ArgumentParser(prog="make_thumb", description="Extract hero frames and build 1280x720 thumbnails.")
    sub = p.add_subparsers(dest="command", required=True)

    sf = sub.add_parser("frame", help="Extract best 1280x720 frame from a video")
    sf.add_argument("input")
    sf.add_argument("output")
    sf.set_defaults(func=cmd_frame)

    sc = sub.add_parser("cover", help="Build a 1280x720 thumbnail with obsidian band and bold title")
    sc.add_argument("input")
    sc.add_argument("output")
    sc.add_argument("--title", required=True)
    sc.add_argument("--subtitle", default="")
    sc.set_defaults(func=cmd_cover)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
