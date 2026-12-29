<div align="center">

<img src="assets/banner.png" alt="AetherSkills — Executable AI Agent Skills for Video, UI & Shipping" width="100%" />

# AetherSkills

**Executable Agent Skills for Claude Code, Codex, Cursor, Antigravity & ChatGPT — AI Video Editing, Anti-Slop UI Engineering, and Open-Source Launch Auditing.**

[![CI](https://github.com/Fameboyq/AetherSkills/actions/workflows/ci.yml/badge.svg)](https://github.com/Fameboyq/AetherSkills/actions/workflows/ci.yml)
[![Skills: 6](https://img.shields.io/badge/Skills-6%20Executable%20Packs-22C55E?style=flat-square&labelColor=111114)](#included-skills)
[![Zero Dependencies](https://img.shields.io/badge/Python-Stdlib%20Only-FAFAFA?style=flat-square&labelColor=111114)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-18181B?style=flat-square)](LICENSE)

*Not vague prompt fluff — every skill ships with a real, tested, zero-dependency Python CLI your AI agent actually runs and verifies.*

</div>

---

## Quick Install (1 Command)

### Via `skills` CLI (Claude Code, Codex, Cursor, Antigravity)
```bash
npx skills add Fameboyq/AetherSkills
```

### Windows (PowerShell)
```powershell
irm https://raw.githubusercontent.com/Fameboyq/AetherSkills/main/install.ps1 | iex
```

### macOS / Linux
```bash
curl -fsSL https://raw.githubusercontent.com/Fameboyq/AetherSkills/main/install.sh | bash
```

### Claude Code Plugin Marketplace
```bash
/plugin marketplace add Fameboyq/AetherSkills
/plugin install aether-skills@aether-skills-marketplace
```

### ChatGPT Projects / Custom GPTs
Copy the ready-to-use system instructions from [`adapters/CHATGPT_CUSTOM_INSTRUCTIONS.md`](adapters/CHATGPT_CUSTOM_INSTRUCTIONS.md). Drop-in [`adapters/CLAUDE.md`](adapters/CLAUDE.md) and [`adapters/.cursorrules`](adapters/.cursorrules) are also included.

---

## Included Skills

| Skill | What It Turns Your Agent Into | Bundled CLI Tool |
|---|---|---|
| **[`aether-cut`](skills/aether-cut/SKILL.md)** | **1-Command AI Video & Shorts Editor** — Auto-cut silence, 16:9 → 9:16 vertical Shorts/Reels/TikTok reframing, word-highlighted `.ass` captions, `-14 LUFS` sidechain-ducked music mixing, GitHub README GIFs, Discord `< 10 MB` 2-pass compression, and post-render QA with contact sheets. | [`aethercut.py`](skills/aether-cut/scripts/aethercut.py) |
| **[`aether-design`](skills/aether-design/SKILL.md)** | **Anti-Slop Production UI Engineer** — Enforces crisp Linear / Modrinth / Vercel monochrome surface hierarchy, tight geometry, real WCAG 2.2 luminance contrast checks, `:focus-visible`, and `prefers-reduced-motion` while catching generic AI gradients & clichés. | [`design_audit.py`](skills/aether-design/scripts/design_audit.py) |
| **[`aether-ship`](skills/aether-ship/SKILL.md)** | **Open-Source Launch & Growth Auditor** — Scores any repository `0–100` for GitHub star conversion (above-the-fold visuals, copy-paste quickstart, CI/CD, broken local images, license) and pairs with platform-native launch playbooks (HN, Reddit, DEV.to, Modrinth, Shorts). | [`repo_audit.py`](skills/aether-ship/scripts/repo_audit.py) |
| **[`aether-mc`](skills/aether-mc/SKILL.md)** | **Minecraft 26.x Mod Engineer & Validator** — Up-to-date Java 25 / Fabric 26.3 API rules (SDL3, `GuiGraphicsExtractor`, `HudElementRegistry`) plus pre-Modrinth JAR, icon & mixin validation. | [`mc_check.py`](skills/aether-mc/scripts/mc_check.py) |
| **[`aether-rust-exe`](skills/aether-rust-exe/SKILL.md)** | **Sub-MB Single-EXE Rust Optimizer** — Audits `Cargo.toml` release profiles (`opt-level="z"`, `lto`, `strip`, `panic="abort"`) and measures standalone binary size. | [`rust_size_audit.py`](skills/aether-rust-exe/scripts/rust_size_audit.py) |
| **[`aether-thumbnail`](skills/aether-thumbnail/SKILL.md)** | **High-CTR Video Thumbnail Generator** — Picks the sharpest hero frame from any video and renders `1280×720` obsidian-styled covers via FFmpeg. | [`make_thumb.py`](skills/aether-thumbnail/scripts/make_thumb.py) |

---

## Real CLI Usage (What Your Agent Runs Under the Hood)

### 1. AetherCut — Video, Shorts, Captions & QA
```bash
# Auto-cut dead air / silent pauses from a talking video or screencast
python skills/aether-cut/scripts/aethercut.py desilence raw.mp4 tight.mp4

# Reframe 16:9 gameplay or demo to 9:16 1080x1920 YouTube Shorts / Reels
python skills/aether-cut/scripts/aethercut.py shorts tight.mp4 vertical.mp4 --mode blur

# Burn punchy 3-word active-highlight viral captions from an SRT file
python skills/aether-cut/scripts/aethercut.py captions vertical.mp4 voice.srt captioned.mp4 --style emerald

# Mix voiceover + sidechain-ducked background music normalized to -14 LUFS
python skills/aether-cut/scripts/aethercut.py mix captioned.mp4 voice.mp3 beat.mp3 final.mp4

# Compress any clip under Discord's 10 MB limit (2-pass exact bitrate)
python skills/aether-cut/scripts/aethercut.py discord final.mp4 share_discord.mp4 --target-mb 9.5

# Run automated post-render QA (black frames, LUFS, codec, 3x2 contact sheet)
python skills/aether-cut/scripts/aethercut.py qa final.mp4 --contact-sheet qa_sheet.png
```

### 2. AetherDesign — UI Slop & WCAG 2.2 Contrast Auditor
```bash
# Audit any frontend directory (HTML/CSS/JSX/TSX/Vue/Svelte)
python skills/aether-design/scripts/design_audit.py audit ./src

# Verify exact WCAG 2.2 AA/AAA contrast ratio for any color pair
python skills/aether-design/scripts/design_audit.py contrast "#FAFAFA" "#09090B"
```

Drop-in Obsidian, Modrinth, and Editorial Light CSS tokens live in [`skills/aether-design/references/design-tokens.css`](skills/aether-design/references/design-tokens.css).

### 3. AetherShip — GitHub Launch Readiness Audit
```bash
# Score any local repository out of 100 before publishing
python skills/aether-ship/scripts/repo_audit.py .
```

---

## Requirements

- **Python 3.10+** (zero third-party `pip` packages required — 100% standard library)
- **FFmpeg + FFprobe** on `PATH` *(only required for `aether-cut`)*

---

## Run Tests Locally

```bash
python -m unittest discover -s tests -v
```

---

## Part of the Aether Suite

- **[AetherEngine](https://github.com/Fameboyq/AetherEngine)** — Lightweight 2.7 MB open-source live wallpaper engine for Windows 10/11 written in Rust
- **[AetherHUD](https://github.com/Fameboyq/AetherHUD)** — Minimalist client-side HUD, drag-and-drop editor, smooth zoom & Fullbright for Minecraft 26.3 (Fabric)
- **[AetherAssist](https://github.com/Fameboyq/AetherAssist)** — Client-side in-game AI assistant for Minecraft 26.3 (Fabric)

---

## Issues & License

Found a bug or want to propose a new skill? Open an issue in [GitHub Issues](https://github.com/Fameboyq/AetherSkills/issues).

MIT License © 2026 [Fameboyq](https://github.com/Fameboyq)
