#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="$REPO_ROOT/skills"
SKILLS=("panduan-kti-unila" "riset-dan-sidang-ilmiah")

TARGET_ROOTS=(
  "$HOME/.gemini/config/skills"
  "$HOME/.gemini/antigravity/skills"
  "$HOME/.gemini/skills"
  "$HOME/.agents/skills"
  "$HOME/.claude/skills"
  "$HOME/.codex/skills"
)

FORCE=0
[[ "${1:-}" == "--force" || "${1:-}" == "-f" ]] && FORCE=1

for root in "${TARGET_ROOTS[@]}"; do
  # Lewati Codex/Gemini yang tidak terpasang di komputer ini
  case "$root" in
    "$HOME/.codex/"*|"$HOME/.gemini/"*) [[ -d "$(dirname "$root")" ]] || continue ;;
  esac
  mkdir -p "$root"
  for name in "${SKILLS[@]}"; do
    if [[ -e "$root/$name" && $FORCE -eq 0 ]]; then
      read -r -p "Timpa $root/$name ? [y/N] " a
      [[ "$a" =~ ^[yY] ]] || { echo "[LEWATI] $root/$name"; continue; }
    fi
    rm -rf "$root/$name"
    cp -R "$SKILLS_SRC/$name" "$root/$name"
    echo "[OK] Terpasang: $root/$name"
  done
done

echo ""
echo "Seluruh skill berhasil dipasang! Silakan mulai ulang sesi chat AI Agent Anda."
