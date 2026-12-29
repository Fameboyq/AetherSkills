---
name: aether-design
description: Design and audit crisp, production-grade web and desktop UIs (Linear, Modrinth, Vercel monochrome aesthetic) with verified WCAG 2.2 contrast and zero AI-template clichés. Use when building landing pages, dashboards, web apps, component libraries, or fixing a UI that looks generic or "vibecoded".
---

Deliberate, restrained interface engineering backed by the static auditor `scripts/design_audit.py` and drop-in token presets in [`references/design-tokens.css`](references/design-tokens.css).

## Design System Rules

1. **Commit to a tight monochrome surface hierarchy.**
   Use 3 distinct neutral elevations (canvas, elevated panel, subtle hover surface) separated by crisp `1px` borders (`#27272A` on obsidian dark, `#E4E4E7` on editorial light). Pick **one** functional accent color (`#22C55E` emerald, `#38BDF8` sky, or pure `#FAFAFA` monochrome) reserved exclusively for primary actions and active states.

2. **Enforce strict geometry & spacing scale.**
   - Spacing multiples of `4px` (`4, 8, 12, 16, 24, 32, 48, 64`).
   - Card radius `8px–12px`, button/input radius `6px–8px`, badge radius `4px–6px`.
   - Hairline borders (`1px solid var(--border)`) instead of heavy outer glow shadows.

3. **Pair high-craft typography with real data density.**
   - Use crisp geometric sans (`Inter`, `Geist`, `Plus Jakarta Sans`, or system UI stack) with `tabular-nums` for numbers, metrics, and prices, plus monospace (`JetBrains Mono`, `Geist Mono`) for commands, paths, and statuses.
   - Keep headline tracking tight (`-0.025em` to `-0.03em`) and body line-height airy (`1.55–1.65`).
   - Write concrete, factual copy with real numbers and specific user outcomes.

4. **Build accessibility and motion restraint in from line one.**
   - Verify text/background contrast `>= 4.5:1` (normal text) and `>= 3.0:1` (large text / UI controls).
   - Provide visible `:focus-visible` outlines on every interactive element.
   - Include `@media (prefers-reduced-motion: reduce)` for transitions and animations.

## Verification Workflow

1. Load token presets from [`references/design-tokens.css`](references/design-tokens.css) when starting a new interface or refactoring colors.
2. Check every custom foreground/background color pair with:
   `python scripts/design_audit.py contrast "#FAFAFA" "#09090B"`
3. Audit all modified UI files:
   `python scripts/design_audit.py audit "<path-to-ui-dir>"`

*Done when:* Every custom color pair passes WCAG AA (`>= 4.5:1`) and `design_audit.py audit` scores `>= 90/100` (Grade A) with zero unaddressed findings.
