---
name: aether-mc
description: Build, verify, and ship Minecraft 26.x Fabric and NeoForge mods on Java 25 (unobfuscated Mojang mappings). Use when scaffolding a 26.x mod, validating fabric.mod.json and mixin configs, checking JAR contents before Modrinth upload, or debugging 26.3 API changes (SDL3 input, GuiGraphicsExtractor, client.gui.setScreen, HudElementRegistry).
---

Focused Minecraft 26.x mod engineering and pre-upload validation workflow backed by `scripts/mc_check.py`.

## Key Minecraft 26.x Facts (Do Not Copy 1.21.x Patterns)

- **Java 25 + Unobfuscated JARs:** Fabric 26.x uses `net.fabricmc.fabric-loom` with `implementation` (not `modImplementation`) and official Mojang names directly.
- **26.3 Breaking Changes:**
  - `Screen` rendering uses `extractRenderState(GuiGraphicsExtractor, int, int, float)` and `MouseButtonEvent` / `KeyEvent` records.
  - Active screen moved to `client.gui.screen()` and `client.gui.setScreen(Screen)`.
  - SDL3 replaced GLFW constants: use `InputConstants.KEY_*` with the 3-arg `KeyMapping(name, keyCode, category)` and `KeyMappingHelper.registerKeyMapping(...)`.
  - HUD overlays use `HudElementRegistry.attachElementAfter(VanillaHudElements.HOTBAR, id, (graphics, delta) -> ...)`.
  - World clock moved from `getDayTime()` to `getOverworldClockTime()`.
  - Camera FOV lives in `net.minecraft.client.Camera.calculateFov(float)`; lighting state lives in `LightmapRenderStateExtractor.extract(LightmapRenderState, float)`.

## Pre-Release Verification Workflow

1. Build with Java 25 (`./gradlew build --no-daemon`).
2. Run `python scripts/mc_check.py "<mod-project-dir>"` to verify `gradle.properties`, `fabric.mod.json`, icon asset, mixin config references, and built `.jar` integrity.

*Done when:* `mc_check.py` exits 0 with zero failed checks and the release `.jar` under `build/libs/` contains `fabric.mod.json`, the icon, and all compiled classes.
