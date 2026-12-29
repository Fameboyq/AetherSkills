# AetherCut FFmpeg & Production Reference

Consult when building custom edits beyond the default `aethercut.py` subcommands.

## Platform Export Targets

| Platform | Aspect | Resolution | FPS | Loudness | Max Size |
|---|---|---|---|---|---|
| YouTube Shorts / Reels / TikTok | 9:16 | `1080x1920` | 30 or 60 | `-14 LUFS` / `-1.5 dBTP` | 60s–180s |
| YouTube / Reddit 16:9 | 16:9 | `1920x1080` | 30 or 60 | `-14 LUFS` / `-1.5 dBTP` | MP4 H.264 `yuv420p` |
| GitHub README Demo GIF | 16:9 | `800px` wide | 12–15 | Silent | `< 5 MB` |
| Discord Share Clip | 16:9 | `<= 1280px` wide | 30 | `-14 LUFS` | `< 9.5 MB` |

## 9:16 Vertical Safe Zones (`1080x1920`)

- **Top margin:** keep text/logos below `y = 220` (avoids search/follow overlays).
- **Bottom margin:** keep captions and key UI above `y = 1520` (avoids description & progress bar).
- **Right margin:** keep interactive focus left of `x = 920` (avoids like/comment/share rail).
- `aethercut.py captions` defaults to `MarginV = 380` on vertical video so captions sit cleanly in the upper-lower third.

## Fast Neural Voiceover & Transcription (Optional CLI Add-ons)

- **Free Neural TTS (Edge TTS via `uvx`):**
  ```bash
  uvx --from edge-tts edge-tts --voice en-US-GuyNeural --rate="+8%" --text "Your hook script here." --write-media voice.mp3 --write-subtitles voice.srt
  ```
- **Local Whisper Transcription to SRT (`faster-whisper` / `whisper`):**
  ```bash
  uvx --from openai-whisper whisper input.mp4 --model base --output_format srt
  ```

## Universal Playback Compatibility Flags

Always include these flags on final H.264 MP4 renders so videos play cleanly on iOS, Android, Discord, and browsers:
```text
-c:v libx264 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart
```
