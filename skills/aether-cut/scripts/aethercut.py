#!/usr/bin/env python3
"""
AetherCut — Zero-dependency Python + FFmpeg video editing CLI for AI coding agents.
Supports: probe, desilence, shorts, captions, mix, gif, discord, qa.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


def require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        sys.exit(f"Error: '{name}' not found on PATH. Install FFmpeg first (https://ffmpeg.org).")
    return path


def run_cmd(cmd: list[str], capture: bool = False) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        cmd,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "").strip()
        tail = "\n".join(err.splitlines()[-15:]) if err else f"exit code {proc.returncode}"
        sys.exit(f"Command failed: {' '.join(cmd[:6])} ...\n{tail}")
    return proc


def probe_media(path: Path) -> dict[str, Any]:
    ffprobe = require_tool("ffprobe")
    proc = run_cmd(
        [
            ffprobe,
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(path),
        ],
        capture=True,
    )
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    fmt = data.get("format", {})
    vstream = next((s for s in streams if s.get("codec_type") == "video"), None)
    astream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    fps = 0.0
    if vstream and vstream.get("avg_frame_rate") and "/" in vstream["avg_frame_rate"]:
        num, den = vstream["avg_frame_rate"].split("/", 1)
        if float(den) > 0:
            fps = round(float(num) / float(den), 3)

    return {
        "file": str(path),
        "size_mb": round(path.stat().st_size / (1024 * 1024), 2) if path.exists() else 0.0,
        "duration_sec": round(float(fmt.get("duration", 0.0)), 3),
        "bit_rate_kbps": round(float(fmt.get("bit_rate", 0.0)) / 1000.0, 1) if fmt.get("bit_rate") else 0.0,
        "video": {
            "codec": vstream.get("codec_name"),
            "width": vstream.get("width"),
            "height": vstream.get("height"),
            "fps": fps,
            "pix_fmt": vstream.get("pix_fmt"),
        }
        if vstream
        else None,
        "audio": {
            "codec": astream.get("codec_name"),
            "sample_rate": int(astream["sample_rate"]) if astream.get("sample_rate") else None,
            "channels": astream.get("channels"),
        }
        if astream
        else None,
    }


def cmd_probe(args: argparse.Namespace) -> None:
    info = probe_media(Path(args.input))
    print(json.dumps(info, indent=2))


def detect_speech_segments(
    input_path: Path, noise_db: float, min_silence: float, pad: float
) -> list[tuple[float, float]]:
    ffmpeg = require_tool("ffmpeg")
    meta = probe_media(input_path)
    duration = meta["duration_sec"]
    if duration <= 0:
        sys.exit("Error: input duration is 0.")

    proc = subprocess.run(
        [
            ffmpeg,
            "-i",
            str(input_path),
            "-af",
            f"silencedetect=noise={noise_db}dB:d={min_silence}",
            "-f",
            "null",
            "-",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    stderr = proc.stderr or ""
    starts = [float(m) for m in re.findall(r"silence_start:\s*([0-9.]+)", stderr)]
    ends = [float(m) for m in re.findall(r"silence_end:\s*([0-9.]+)", stderr)]

    silences: list[tuple[float, float]] = []
    for idx, s in enumerate(starts):
        e = ends[idx] if idx < len(ends) else duration
        silences.append((s, e))

    if not silences:
        return [(0.0, duration)]

    speech: list[tuple[float, float]] = []
    cursor = 0.0
    for s, e in silences:
        seg_start = max(0.0, cursor - pad)
        seg_end = min(duration, s + pad)
        if seg_end - seg_start >= 0.08:
            speech.append((seg_start, seg_end))
        cursor = e
    if cursor < duration:
        seg_start = max(0.0, cursor - pad)
        if duration - seg_start >= 0.08:
            speech.append((seg_start, duration))

    # Merge overlapping segments caused by padding
    merged: list[tuple[float, float]] = []
    for start, end in speech:
        if merged and start <= merged[-1][1] + 0.04:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged or [(0.0, duration)]


def cmd_desilence(args: argparse.Namespace) -> None:
    ffmpeg = require_tool("ffmpeg")
    inp = Path(args.input)
    out = Path(args.output)
    meta = probe_media(inp)
    segments = detect_speech_segments(inp, args.noise_db, args.min_silence, args.pad)
    has_audio = meta["audio"] is not None

    parts: list[str] = []
    concat_inputs: list[str] = []
    for i, (s, e) in enumerate(segments):
        parts.append(f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS[v{i}]")
        if has_audio:
            parts.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS[a{i}]")
            concat_inputs.append(f"[v{i}][a{i}]")
        else:
            concat_inputs.append(f"[v{i}]")

    if has_audio:
        parts.append(f"{''.join(concat_inputs)}concat=n={len(segments)}:v=1:a=1[vout][aout]")
    else:
        parts.append(f"{''.join(concat_inputs)}concat=n={len(segments)}:v=1:a=0[vout]")

    filter_complex = ";".join(parts)
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(inp),
        "-filter_complex",
        filter_complex,
        "-map",
        "[vout]",
    ]
    if has_audio:
        cmd += ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"]
    cmd += [
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "19",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out),
    ]
    run_cmd(cmd)

    out_meta = probe_media(out)
    saved = round(meta["duration_sec"] - out_meta["duration_sec"], 2)
    print(
        json.dumps(
            {
                "output": str(out),
                "segments_kept": len(segments),
                "before_sec": meta["duration_sec"],
                "after_sec": out_meta["duration_sec"],
                "silence_removed_sec": max(0.0, saved),
            },
            indent=2,
        )
    )


def cmd_shorts(args: argparse.Namespace) -> None:
    ffmpeg = require_tool("ffmpeg")
    inp = Path(args.input)
    out = Path(args.output)
    w, h = 1080, 1920

    if args.mode == "blur":
        vf = (
            f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h},boxblur=24:4,eq=brightness=-0.12:saturation=0.85[bg];"
            f"[0:v]scale={w}:-2:force_original_aspect_ratio=decrease[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={args.fps},format=yuv420p[vout]"
        )
        filter_args = ["-filter_complex", vf, "-map", "[vout]", "-map", "0:a?"]
    else:
        vf = (
            f"scale={w}:{h}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h},fps={args.fps},format=yuv420p"
        )
        filter_args = ["-vf", vf]

    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(inp),
        *filter_args,
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "19",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        str(out),
    ]
    run_cmd(cmd)
    print(json.dumps(probe_media(out), indent=2))


def parse_srt(srt_path: Path) -> list[tuple[float, float, str]]:
    text = srt_path.read_text(encoding="utf-8-sig", errors="replace")
    blocks = re.split(r"\r?\n\r?\n+", text.strip())
    entries: list[tuple[float, float, str]] = []
    ts_re = re.compile(
        r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})"
    )
    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if len(lines) < 2:
            continue
        m = ts_re.search(lines[1]) or ts_re.search(lines[0])
        if not m:
            continue
        h1, m1, s1, ms1, h2, m2, s2, ms2 = map(int, m.groups())
        start = h1 * 3600 + m1 * 60 + s1 + ms1 / 1000.0
        end = h2 * 3600 + m2 * 60 + s2 + ms2 / 1000.0
        body_start = 2 if ts_re.search(lines[1]) else 1
        body = " ".join(lines[body_start:])
        if body:
            entries.append((start, end, body))
    return entries


def format_ass_ts(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - math.floor(sec)) * 100))
    if cs >= 100:
        cs = 99
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_viral_ass(entries: list[tuple[float, float, str]], width: int, height: int, style: str) -> str:
    is_vertical = height > width
    font_size = 76 if is_vertical else 52
    margin_v = 380 if is_vertical else 70

    if style == "emerald":
        accent = "&H005EC522&"  # BGR for #22C55E
    elif style == "amber":
        accent = "&H000B9EF5&"  # BGR for #F59E0B
    else:
        accent = "&H00FFFFFF&"

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial Black,{font_size},&H00FAFAFA&,{accent},&H0009090B&,&H80000000&,-1,0,0,0,100,100,0,0,1,6,2,2,60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events: list[str] = []
    for start, end, body in entries:
        words = body.split()
        if not words:
            continue
        # Chunk into 3-word punchy phrases with word-level active highlight
        chunk_size = 3
        chunks = [words[i : i + chunk_size] for i in range(0, len(words), chunk_size)]
        total_dur = max(0.2, end - start)
        per_chunk = total_dur / len(chunks)
        for ci, chunk in enumerate(chunks):
            c_start = start + ci * per_chunk
            per_word = per_chunk / len(chunk)
            for wi in range(len(chunk)):
                w_start = c_start + wi * per_word
                w_end = c_start + (wi + 1) * per_word
                rendered: list[str] = []
                for idx, token in enumerate(chunk):
                    safe = token.replace("{", "").replace("}", "")
                    if idx == wi:
                        rendered.append(f"{{\\c{accent}\\fscx108\\fscy108}}{safe.upper()}{{\\r}}")
                    else:
                        rendered.append(safe.upper())
                events.append(
                    f"Dialogue: 0,{format_ass_ts(w_start)},{format_ass_ts(w_end)},Default,,0,0,0,,{' '.join(rendered)}"
                )
    return header + "\n".join(events) + "\n"


def escape_ffmpeg_filter_path(path: Path) -> str:
    s = str(path.resolve()).replace("\\", "/")
    s = s.replace(":", "\\:")
    s = s.replace("'", "\\'")
    return s


def cmd_captions(args: argparse.Namespace) -> None:
    ffmpeg = require_tool("ffmpeg")
    inp = Path(args.input)
    srt = Path(args.srt)
    out = Path(args.output)
    meta = probe_media(inp)
    if not meta["video"]:
        sys.exit("Error: input file has no video stream.")
    w = meta["video"]["width"] or 1080
    h = meta["video"]["height"] or 1920
    entries = parse_srt(srt)
    if not entries:
        sys.exit("Error: no subtitle cues parsed from SRT file.")

    ass_content = build_viral_ass(entries, w, h, args.style)
    with tempfile.TemporaryDirectory() as tmpdir:
        ass_file = Path(tmpdir) / "captions.ass"
        ass_file.write_text(ass_content, encoding="utf-8")
        escaped = escape_ffmpeg_filter_path(ass_file)
        run_cmd(
            [
                ffmpeg,
                "-y",
                "-i",
                str(inp),
                "-vf",
                f"ass='{escaped}'",
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "19",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "copy",
                "-movflags",
                "+faststart",
                str(out),
            ]
        )
    print(json.dumps({"output": str(out), "cues_burned": len(entries), "style": args.style}, indent=2))


def cmd_mix(args: argparse.Namespace) -> None:
    ffmpeg = require_tool("ffmpeg")
    video = Path(args.video)
    voice = Path(args.voice)
    music = Path(args.music)
    out = Path(args.output)
    vid_meta = probe_media(video)
    dur = vid_meta["duration_sec"]
    fade_out_start = max(0.0, dur - 1.2)

    # Sidechain-ducked background music under normalized voiceover (-14 LUFS, -1.5 dBTP)
    fc = (
        f"[1:a]highpass=f=80,loudnorm=I=-14:TP=-1.5:LRA=9,asplit=2[vo_mix][vo_sc];"
        f"[2:a]volume={args.music_db}dB,afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_start:.2f}:d=1.2[bg_base];"
        f"[bg_base][vo_sc]sidechaincompress=threshold=0.03:ratio=6:attack=25:release=260[bg_ducked];"
        f"[vo_mix][bg_ducked]amix=inputs=2:duration=first:normalize=0,"
        f"loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
    )
    run_cmd(
        [
            ffmpeg,
            "-y",
            "-i",
            str(video),
            "-i",
            str(voice),
            "-stream_loop",
            "-1",
            "-i",
            str(music),
            "-filter_complex",
            fc,
            "-map",
            "0:v:0",
            "-map",
            "[aout]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(out),
        ]
    )
    print(json.dumps(probe_media(out), indent=2))


def cmd_gif(args: argparse.Namespace) -> None:
    ffmpeg = require_tool("ffmpeg")
    inp = Path(args.input)
    out = Path(args.output)
    vf = (
        f"fps={args.fps},scale={args.width}:-1:flags=lanczos,"
        f"split[s0][s1];[s0]palettegen=max_colors={args.colors}:stats_mode=diff[p];"
        f"[s1][p]paletteuse=dither=bayer:bayer_scale=3"
    )
    cmd = [ffmpeg, "-y"]
    if args.start is not None:
        cmd += ["-ss", str(args.start)]
    if args.duration is not None:
        cmd += ["-t", str(args.duration)]
    cmd += ["-i", str(inp), "-vf", vf, "-loop", "0", str(out)]
    run_cmd(cmd)
    print(json.dumps({"output": str(out), "size_mb": round(out.stat().st_size / (1024 * 1024), 2)}, indent=2))


def cmd_discord(args: argparse.Namespace) -> None:
    ffmpeg = require_tool("ffmpeg")
    inp = Path(args.input)
    out = Path(args.output)
    meta = probe_media(inp)
    dur = max(1.0, meta["duration_sec"])

    target_bytes = args.target_mb * 1024 * 1024 * 0.94  # safety margin for container overhead
    audio_kbps = 96 if meta["audio"] else 0
    total_kbps = (target_bytes * 8.0) / (dur * 1000.0)
    video_kbps = max(250, int(total_kbps - audio_kbps))

    with tempfile.TemporaryDirectory() as tmpdir:
        passlog = str(Path(tmpdir) / "ffmpeg2pass")
        null_sink = "NUL" if os.name == "nt" else "/dev/null"
        vf = f"scale='min({args.max_width},iw)':-2,format=yuv420p"

        run_cmd(
            [
                ffmpeg,
                "-y",
                "-i",
                str(inp),
                "-vf",
                vf,
                "-c:v",
                "libx264",
                "-b:v",
                f"{video_kbps}k",
                "-pass",
                "1",
                "-passlogfile",
                passlog,
                "-an",
                "-f",
                "mp4",
                null_sink,
            ]
        )
        cmd2 = [
            ffmpeg,
            "-y",
            "-i",
            str(inp),
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-b:v",
            f"{video_kbps}k",
            "-pass",
            "2",
            "-passlogfile",
            passlog,
            "-movflags",
            "+faststart",
        ]
        if meta["audio"]:
            cmd2 += ["-c:a", "aac", "-b:a", f"{audio_kbps}k"]
        else:
            cmd2 += ["-an"]
        cmd2.append(str(out))
        run_cmd(cmd2)

    out_meta = probe_media(out)
    print(
        json.dumps(
            {
                "output": str(out),
                "target_mb": args.target_mb,
                "actual_mb": out_meta["size_mb"],
                "video_kbps": video_kbps,
                "fits_target": out_meta["size_mb"] <= args.target_mb,
            },
            indent=2,
        )
    )


def cmd_qa(args: argparse.Namespace) -> None:
    ffmpeg = require_tool("ffmpeg")
    inp = Path(args.input)
    meta = probe_media(inp)

    # Check black frames & loudness in a single pass
    filters = ["blackdetect=d=0.4:pix_th=0.10"]
    af_args = ["-af", "ebur128=peak=true"] if meta["audio"] else []
    proc = subprocess.run(
        [
            ffmpeg,
            "-i",
            str(inp),
            "-vf",
            ",".join(filters),
            *af_args,
            "-f",
            "null",
            "-",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    stderr = proc.stderr or ""
    black_segments = re.findall(r"black_start:([0-9.]+)\s+black_end:([0-9.]+)", stderr)
    lufs_match = re.findall(r"I:\s*(-?[0-9.]+)\s*LUFS", stderr)
    peak_match = re.findall(r"Peak:\s*(-?[0-9.]+)\s*dBFS", stderr)

    integrated_lufs = float(lufs_match[-1]) if lufs_match else None
    true_peak = float(peak_match[-1]) if peak_match else None

    issues: list[str] = []
    if meta["video"]:
        if (meta["video"]["width"] or 0) % 2 != 0 or (meta["video"]["height"] or 0) % 2 != 0:
            issues.append("Odd video dimensions (may fail playback on mobile/social platforms).")
        if meta["video"]["pix_fmt"] not in ("yuv420p", "yuvj420p"):
            issues.append(f"Pixel format '{meta['video']['pix_fmt']}' may not play universally (prefer yuv420p).")
    if black_segments:
        issues.append(f"Detected {len(black_segments)} black frame segment(s).")
    if integrated_lufs is not None and not (-18.0 <= integrated_lufs <= -11.0):
        issues.append(f"Loudness {integrated_lufs} LUFS is outside social target (-16 to -13 LUFS).")
    if true_peak is not None and true_peak > -0.5:
        issues.append(f"Audio peak {true_peak} dBFS risks clipping (target <= -1.0 dBTP).")

    contact_sheet = None
    if args.contact_sheet:
        cs_path = Path(args.contact_sheet)
        dur = max(0.5, meta["duration_sec"])
        sample_fps = 6.0 / dur
        run_cmd(
            [
                ffmpeg,
                "-y",
                "-i",
                str(inp),
                "-vf",
                f"fps={sample_fps:.4f},scale=360:-1,tile=3x2",
                "-frames:v",
                "1",
                str(cs_path),
            ]
        )
        contact_sheet = str(cs_path)

    report = {
        "pass": len(issues) == 0,
        "media": meta,
        "loudness_lufs": integrated_lufs,
        "peak_dbfs": true_peak,
        "black_segments": [{"start": float(a), "end": float(b)} for a, b in black_segments],
        "contact_sheet": contact_sheet,
        "issues": issues,
    }
    print(json.dumps(report, indent=2))
    if issues and args.strict:
        sys.exit(2)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="aethercut", description="Agent-ready FFmpeg video editing toolkit.")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("probe", help="Inspect video/audio streams as JSON")
    sp.add_argument("input")
    sp.set_defaults(func=cmd_probe)

    sd = sub.add_parser("desilence", help="Auto-cut silent pauses from talking videos or screencasts")
    sd.add_argument("input")
    sd.add_argument("output")
    sd.add_argument("--noise-db", type=float, default=-32.0)
    sd.add_argument("--min-silence", type=float, default=0.45)
    sd.add_argument("--pad", type=float, default=0.08)
    sd.set_defaults(func=cmd_desilence)

    ss = sub.add_parser("shorts", help="Convert 16:9 video to 9:16 1080x1920 Shorts/Reels/TikTok")
    ss.add_argument("input")
    ss.add_argument("output")
    ss.add_argument("--mode", choices=["blur", "crop"], default="blur")
    ss.add_argument("--fps", type=int, default=30)
    ss.set_defaults(func=cmd_shorts)

    sc = sub.add_parser("captions", help="Burn word-highlighted viral ASS captions from an SRT file")
    sc.add_argument("input")
    sc.add_argument("srt")
    sc.add_argument("output")
    sc.add_argument("--style", choices=["emerald", "amber", "mono"], default="emerald")
    sc.set_defaults(func=cmd_captions)

    sm = sub.add_parser("mix", help="Mix voiceover + sidechain-ducked background music at -14 LUFS")
    sm.add_argument("video")
    sm.add_argument("voice")
    sm.add_argument("music")
    sm.add_argument("output")
    sm.add_argument("--music-db", type=float, default=-16.0)
    sm.set_defaults(func=cmd_mix)

    sg = sub.add_parser("gif", help="Generate a crisp high-palette GitHub README GIF")
    sg.add_argument("input")
    sg.add_argument("output")
    sg.add_argument("--width", type=int, default=800)
    sg.add_argument("--fps", type=int, default=15)
    sg.add_argument("--colors", type=int, default=128)
    sg.add_argument("--start", type=float, default=None)
    sg.add_argument("--duration", type=float, default=None)
    sg.set_defaults(func=cmd_gif)

    sdisc = sub.add_parser("discord", help="2-pass compress any clip under Discord's 10 MB limit")
    sdisc.add_argument("input")
    sdisc.add_argument("output")
    sdisc.add_argument("--target-mb", type=float, default=9.5)
    sdisc.add_argument("--max-width", type=int, default=1280)
    sdisc.set_defaults(func=cmd_discord)

    sq = sub.add_parser("qa", help="Run post-render quality check (black frames, LUFS, codec, contact sheet)")
    sq.add_argument("input")
    sq.add_argument("--contact-sheet", default=None)
    sq.add_argument("--strict", action="store_true")
    sq.set_defaults(func=cmd_qa)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
