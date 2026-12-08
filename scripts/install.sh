#!/usr/bin/env bash
# skills/ 以下の各スキルを ~/.claude/skills/ にシンボリックリンクする。
# 既に同名のフォルダやリンクがある場合は上書きせず、知らせて飛ばす。
#
# 使い方:
#   ./scripts/install.sh            # リンクを作る
#   ./scripts/install.sh --dry-run  # 何をするかだけ表示する
set -euo pipefail

DRY_RUN=0
[[ "${1:-}" == "--dry-run" ]] && DRY_RUN=1

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="${HOME}/.claude/skills"
mkdir -p "$DEST"

for src in "$REPO"/skills/*/; do
  name="$(basename "$src")"
  target="$DEST/$name"
  if [[ -L "$target" ]]; then
    if [[ "$(readlink -f "$target")" == "$(readlink -f "$src")" ]]; then
      echo "済み    $name（既にこのリポジトリにリンク済み）"
    else
      echo "飛ばす  $name（別の場所へのリンクがある: $(readlink "$target")）"
    fi
    continue
  fi
  if [[ -e "$target" ]]; then
    echo "飛ばす  $name（同名のフォルダがある。退避してから再実行する）"
    continue
  fi
  if [[ $DRY_RUN -eq 1 ]]; then
    echo "作る予定 $target -> ${src%/}"
  else
    ln -s "${src%/}" "$target"
    echo "作成    $target -> ${src%/}"
  fi
done

echo
echo "Claude Code で /skills を開き、スキルが表示されることを確認してください。"
