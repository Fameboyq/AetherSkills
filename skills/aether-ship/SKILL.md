---
name: aether-ship
description: Audit a GitHub repository for star conversion, write a high-converting README, generate launch posts (Hacker News, Reddit, DEV.to, Product Hunt, Telegram, YouTube Shorts), and execute a zero-friction release checklist. Use before publishing any open-source project, mod, CLI, or desktop app.
---

Structured launch engineering workflow backed by `scripts/repo_audit.py` and channel playbooks in [`references/launch-channels.md`](references/launch-channels.md).

## Workflow

1. **Run the Launch Readiness Audit.**
   Run `python scripts/repo_audit.py "<repo-path>"` to score the repository out of 100 across 9 conversion checks (README hook, visual above the fold, 1-line quickstart, LICENSE, CI/CD workflows, badges, valid local image links, community hooks).
   *Done when:* Every failed check is listed and prioritized.

2. **Close the highest-leverage conversion gaps.**
   Fix failed checks in order of star-conversion impact:
   - **Above-the-fold visual:** Add a clean hero screenshot, banner PNG, or animated `demo.gif` (`< 5 MB`) right under the title.
   - **1-sentence hook + 1-line install:** State what it replaces, key concrete metric (size, latency, zero dependencies), and a single copy-paste install command.
   - **Automated Releases & Green CI:** Ensure `.github/workflows/` builds cleanly and attaches ready-to-run release binaries on git tags (`v*`).
   - **GitHub Metadata:** Set repository description (<= 140 chars) and 6–10 high-search-volume GitHub Topics.
   *Done when:* Re-running `python scripts/repo_audit.py "<repo-path>"` exits 0 (`>= 85/100`).

3. **Draft platform-native launch posts.**
   Read [`references/launch-channels.md`](references/launch-channels.md) and tailor copy to each target channel's culture and anti-spam rules (technical engineering post for HN/DEV.to/Habr, problem-solution showcase for Reddit, punchy 3-second visual hook script for Shorts/Reels/Telegram).
   *Done when:* Ready-to-publish assets exist for at least 3 channels matching the author's account maturity (prioritizing zero-karma-gate directories when accounts are brand new).
