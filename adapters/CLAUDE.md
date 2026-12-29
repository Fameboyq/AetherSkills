# AetherSkills — Project Agent Instructions

This project follows the **AetherSkills** production standards:

- **Video & Media (`skills/aether-cut/SKILL.md`):** Use `python skills/aether-cut/scripts/aethercut.py` for probing, silence removal, 9:16 vertical Shorts reframing, word-highlighted ASS captions, `-14 LUFS` sidechain audio mixing, README GIFs, Discord `< 10 MB` compression, and mandatory post-render `qa`.
- **UI Engineering (`skills/aether-design/SKILL.md`):** Use monochrome neutral surface hierarchy (`references/design-tokens.css`), tight geometry (`4px` grid, `6px–12px` radius), concrete factual copy, `:focus-visible`, and `prefers-reduced-motion`. Verify with `python skills/aether-design/scripts/design_audit.py`.
- **Open-Source Launch (`skills/aether-ship/SKILL.md`):** Verify every repository before release with `python skills/aether-ship/scripts/repo_audit.py` (target score >= 85/100) and tailor channel copy from `references/launch-channels.md`.
