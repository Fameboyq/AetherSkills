---
name: aether-thumbnail
description: Extract sharp hero frames from videos and generate high-CTR 1280x720 YouTube, Modrinth, or GitHub cover thumbnails with bold text overlays using FFmpeg (`scripts/make_thumb.py`). Use when creating video covers, poster frames, or visual previews.
---

Fast, reproducible thumbnail & poster-frame workflow backed by `scripts/make_thumb.py` (Python stdlib + FFmpeg).

## Workflow

1. **Extract the best frame or build a 1280×720 cover.**
   - Extract representative hero frame (uses FFmpeg's `thumbnail` histogram picker):
     `python scripts/make_thumb.py frame "<video.mp4>" "<cover.png>"`
   - Generate a stylized `1280x720` cover with obsidian gradient band + bold 2–4 word hook text:
     `python scripts/make_thumb.py cover "<video.mp4>" "<thumb.png>" --title "315 KB AIRDROP" --subtitle "RUST · ZERO PHONE APP"`
2. **Verify readability at small size.**
   Inspect `<thumb.png>` and confirm the headline is 2–4 punchy words, legible at mobile card width, with high contrast against the dark lower gradient band.

*Done when:* Output PNG is `1280x720` (`< 2 MB` YouTube limit) and visually verified.
