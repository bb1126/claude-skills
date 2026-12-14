#!/usr/bin/env bash
# Claude Code が読み込みうるファイルの「種類・場所・量」だけを一覧にする。
# ファイルの中身は表示しない。リポジトリ外のスキル名・ファイル名は既定で伏せる。
#
# 使い方（WSL で、ふだん Claude Code を起動するリポジトリのフォルダで実行）:
#   bash context_inventory.sh            # 名前を伏せて表示（共有用）
#   bash context_inventory.sh --names    # 名前も表示（手元で見る用。共有しない）
set -uo pipefail
SHOW=0; [[ "${1:-}" == "--names" ]] && SHOW=1
H="$HOME/.claude"
nm() { # 公開リポジトリ由来の名前はそのまま、それ以外は名前から作った短い記号に置き換える
  case "$1" in report-writer|error-analysis|pr-review) echo "$1";;
    *) if [[ $SHOW -eq 1 ]]; then echo "$1"; else echo "x-$(printf %s "$1" | sha1sum | cut -c1-6)"; fi;; esac; }
sz() { [[ -f "$1" ]] && printf "%5s行 %7sB" "$(wc -l <"$1")" "$(wc -c <"$1")"; }
row() { [[ -e "$2" ]] && printf "%-34s %s  %s\n" "$1" "$(sz "$2")" "${3:-}"; }

echo "## 1. 起動時に必ず入る指示（CLAUDE.md 系）"
row "組織の管理CLAUDE.md" /etc/claude-code/CLAUDE.md
row "ユーザー ~/.claude/CLAUDE.md" "$H/CLAUDE.md"
d="$PWD"; while [[ "$d" != "/" ]]; do
  for f in CLAUDE.md .claude/CLAUDE.md CLAUDE.local.md AGENTS.md; do
    [[ -f "$d/$f" ]] && row "上位/現在フォルダ $f" "$d/$f" "$( [[ $d == "$PWD" ]] && echo 現在 || echo 上位)"; done
  d="$(dirname "$d")"; done
echo "  @で始まる行（インポートの可能性）: $(cat "$H/CLAUDE.md" ./CLAUDE.md ./CLAUDE.local.md ./.claude/CLAUDE.md 2>/dev/null | grep -cE '^[[:space:]]*@[~./A-Za-z]')行"

echo; echo "## 2. ルール（.claude/rules。paths 指定なしは起動時、ありは該当ファイルを触ったとき）"
for base in "$H/rules" ./.claude/rules; do [[ -d "$base" ]] || continue
  find -L "$base" -name '*.md' -type f | while read -r f; do
    p=$(head -20 "$f" | grep -q '^paths:' && echo "paths指定あり" || echo "常時")
    row "$( [[ $base == $H/rules ]] && echo ユーザー || echo プロジェクト)ルール $(nm "$(basename "$f" .md)")" "$f" "$p"; done; done

echo; echo "## 3. スキル（説明文は起動時に常に入る。本文は呼ばれたときだけ）"
for base in "$H/skills" "$H/skills/synced" ./.claude/skills; do [[ -d "$base" ]] || continue
  for s in "$base"/*/; do [[ -f "$s/SKILL.md" ]] || continue
    n=$(basename "$s"); [[ "$base" == "$H/skills" && "$n" == synced ]] && continue
    dmi=$(grep -q '^disable-model-invocation: *true' "$s/SKILL.md" && echo "説明文は入らない(/で呼ぶ専用)" || echo "説明文が常時入る")
    dl=$(awk '/^description:/{sub(/^description: */,"");print $0;exit}' "$s/SKILL.md" | LC_ALL=C.UTF-8 tr -d "\n" | LC_ALL=C.UTF-8 wc -m)
    src=$([[ -L "${s%/}" ]] && { readlink -f "${s%/}" | grep -q claude-skills && echo "リンク→公開リポジトリ" || echo "リンク→別の場所"; } || echo "実フォルダ")
    loc=$(nm "$n"); gl=$([[ -f "$s/gotchas.local.md" ]] && echo "gotchas.local.md $(wc -l <"$s/gotchas.local.md")行" || echo "")
    printf "%-10s %-16s 説明%4s字 %s / %s %s\n" "$(case $base in *synced) echo claude.ai同期;; $H/skills) echo ユーザー;; *) echo プロジェクト;; esac)" "$loc" "$dl" "$dmi" "$src" "$gl"; done; done

echo; echo "## 4. その他の読み込み元"
for x in commands agents output-styles; do
  c=$(find -L "$H/$x" ./.claude/$x -name '*.md' -type f 2>/dev/null | wc -l); echo "  $x: ${c}件"; done
if command -v python3 >/dev/null; then python3 - "$H/settings.json" ./.claude/settings.json ./.claude/settings.local.json <<'PY'
import json,sys,os
for p in sys.argv[1:]:
    if not os.path.exists(p): continue
    try: d=json.load(open(p))
    except Exception as e: print(f"  {p.replace(os.path.expanduser('~'),'~')}: 読めない({e.__class__.__name__})"); continue
    hooks=sorted((d.get("hooks") or {}).keys()); plugins=[k for k,v in (d.get("enabledPlugins") or {}).items() if v]
    print(f"  {p.replace(os.path.expanduser('~'),'~')}: hooks={hooks} 有効プラグイン数={len(plugins)} skillOverrides={len(d.get('skillOverrides') or {})} MCP許可={'enableAllProjectMcpServers' in d} autoMemory={d.get('autoMemoryEnabled','既定')}")
PY
fi
[[ -f .mcp.json ]] && echo "  .mcp.json（プロジェクトのMCPサーバー）あり"
m=$(ls -d "$H"/projects/*/memory 2>/dev/null | wc -l); echo "  自動メモリのあるプロジェクト: ${m}個"
for md in "$H"/projects/*/memory/MEMORY.md; do [[ -f "$md" ]] && echo "    MEMORY.md $(wc -l <"$md")行（先頭200行/25KBまで起動時に入る）、トピック$(ls "$(dirname "$md")" | grep -vc MEMORY.md)件"; done
echo; echo "Claude Code: $(claude --version 2>/dev/null || echo 不明)"
