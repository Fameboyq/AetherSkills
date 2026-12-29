---
name: aether-cut
description: Edit, trim, caption, mix audio, compress, or convert videos into 9:16 Shorts/Reels/TikTok and GitHub README GIFs using the bundled Python + FFmpeg CLI (`scripts/aethercut.py`). Use whenever a user asks to cut silence, reframe vertical clips, burn word-highlighted captions, duck music under voiceover, compress under 10 MB for Discord, or quality-check a rendered video.
---

Deterministic, self-checking video production workflow backed by `scripts/aethercut.py` (standard-library Python 3 + FFmpeg).

## Workflow

1. **Probe the source first.**
   Run `python scripts/aethercut.py probe "<input>"` to confirm resolution, FPS, pixel format, duration, and audio presence before editing.
   *Done when:* JSON stream metadata is confirmed and matches the requested output format.

2. **Run the target edit command.**
   Pick the matching subcommand (chain outputs cleanly when combining steps, e.g. `desilence` → `shorts` → `captions` → `mix`):
   - **Cut dead air / pauses:**
     `python scripts/aethercut.py desilence "<in>" "<out.mp4>" --noise-db -32 --min-silence 0.45 --pad 0.08`
   - **Reframe 16:9 to 9:16 Shorts/Reels/TikTok (`1080x1920`):**
     `python scripts/aethercut.py shorts "<in>" "<out.mp4>" --mode blur --fps 30` *(use `--mode crop` for full-bleed center crop)*
   - **Burn word-highlighted viral captions from `.srt`:**
     `python scripts/aethercut.py captions "<in>" "<subs.srt>" "<out.mp4>" --style emerald` *(styles: `emerald`, `amber`, `mono`)*
   - **Mix voiceover + sidechain-ducked music at `-14 LUFS`:**
     `python scripts/aethercut.py mix "<video.mp4>" "<voice.mp3>" "<music.mp3>" "<out.mp4>" --music-db -16`
   - **Export high-palette GitHub README GIF:**
     `python scripts/aethercut.py gif "<in>" "<demo.gif>" --width 800 --fps 15`
   - **2-pass compress under Discord's 10 MB limit:**
     `python scripts/aethercut.py discord "<in>" "<clip_discord.mp4>" --target-mb 9.5`

   For custom FFmpeg filter graphs, platform safe zones, or neural TTS voiceover setup (`edge-tts` / `faster-whisper`), read [`references/ffmpeg-recipes.md`](references/ffmpeg-recipes.md).
   *Done when:* Output file exists on disk and exits with code 0.

3. **Run mandatory post-render QA.**
   Run:
   `python scripts/aethercut.py qa "<out.mp4>" --contact-sheet "<qa_sheet.png>"`
   Verify `"pass": true` (even dimensions, `yuv420p`, zero accidental black segments, integrated loudness `-16` to `-13 LUFS`, true peak `<= -1.0 dBTP`). Inspect `<qa_sheet.png>` when visual framing or captions changed.
   *Done when:* QA reports `"pass": true` or every flagged issue has been resolved and re-verified.
