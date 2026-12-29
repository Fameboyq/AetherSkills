---
name: aether-rust-exe
description: Optimize Rust desktop and CLI applications into tiny single-file portable executables (< 3 MB, zero external DLLs) and audit Cargo.toml release profiles. Use when shipping standalone Windows/macOS/Linux Rust utilities, shrinking bloated release binaries, or configuring GitHub Actions release builds.
---

Workflow for shipping ultra-lightweight single-file Rust binaries backed by `scripts/rust_size_audit.py`.

## Release Profile Baseline

Configure `[profile.release]` in `Cargo.toml` for maximum size reduction with zero runtime penalty on small utilities:

```toml
[profile.release]
opt-level = "z"
lto = true
codegen-units = 1
strip = true
panic = "abort"
```

## Verification Workflow

1. Run `python scripts/rust_size_audit.py "<cargo-project-dir>"` to audit `[profile.release]` settings, check `Cargo.toml` for heavy accidental defaults, and inspect built `target/release/` executable sizes.
2. Embed static UI assets with `include_str!` / `include_bytes!` so the shipped binary requires zero companion folders.
3. Build with `cargo build --release` and re-run `rust_size_audit.py`.

*Done when:* `rust_size_audit.py` exits 0 (`score >= 90/100`) and the standalone binary runs from any working directory without external asset folders.
