#!/usr/bin/env bash
set -euo pipefail

REPO_URL="${AETHER_REPO_URL:-https://github.com/Fameboyq/AetherSkills.git}"
TARGET="${1:-all}"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

echo "[AetherSkills] Cloning $REPO_URL ..."
git clone --depth 1 "$REPO_URL" "$TMP_DIR/AetherSkills" >/dev/null 2>&1

install_to() {
  local dest="$1"
  mkdir -p "$dest"
  for skill_dir in "$TMP_DIR/AetherSkills/skills/"*; do
    [ -d "$skill_dir" ] || continue
    local name
    name="$(basename "$skill_dir")"
    rm -rf "$dest/$name"
    cp -R "$skill_dir" "$dest/$name"
    echo "  -> Installed $name to $dest/$name"
  done
}

case "$TARGET" in
  claude)      install_to "$HOME/.claude/skills" ;;
  codex)       install_to "$HOME/.agents/skills" ;;
  cursor)      install_to "$HOME/.cursor/skills" ;;
  antigravity) install_to "$HOME/.gemini/config/skills" ;;
  all)
    install_to "$HOME/.claude/skills"
    install_to "$HOME/.agents/skills"
    install_to "$HOME/.cursor/skills"
    install_to "$HOME/.gemini/config/skills"
    ;;
  *)
    echo "Usage: ./install.sh [all|claude|codex|cursor|antigravity]"
    exit 1
    ;;
esac

echo "[AetherSkills] Done! Restart your agent session to load aether-cut, aether-design, and aether-ship."
