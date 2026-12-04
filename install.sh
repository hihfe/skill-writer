#!/usr/bin/env bash
# Install skill-writer into an OpenCode skills directory.
# Usage: ./install.sh [skills-dir]
#   default skills-dir: ~/.config/opencode/skills
set -euo pipefail

target_root="${1:-$HOME/.config/opencode/skills}"
src_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest_dir="$target_root/skill-writer"

mkdir -p "$target_root"

if [ -e "$dest_dir" ]; then
  backup="$dest_dir.bak.$(date +%Y%m%d%H%M%S)"
  mv "$dest_dir" "$backup"
  echo "已备份旧版本到 $backup"
fi

cp -r "$src_dir" "$dest_dir"
rm -rf "$dest_dir/.git" "$dest_dir/.github" "$dest_dir/.pytest_cache"
find "$dest_dir" -name '__pycache__' -type d -prune -exec rm -rf {} +

echo "已安装到 $dest_dir"
echo "重启 OpenCode 会话后生效，或用 @skill-writer 显式加载。"
