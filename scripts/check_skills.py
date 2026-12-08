#!/usr/bin/env python3
"""スキルの形式と、公開してはいけない情報の混入を検査する。

使い方:
    python3 scripts/check_skills.py

検査内容:
  1. skills/<名前>/SKILL.md の frontmatter（name がフォルダ名と一致、description がある、など）
  2. SKILL.md から相対リンクしているファイルが存在するか
  3. *.local.md がリポジトリに含まれていないか（git管理下にないか）
  4. 秘密情報らしい文字列（APIキーなど）がないか
  5. .denylist.local に書いた語（顧客名・社内用語など）が含まれていないか
     .denylist.local は .gitignore 対象。公開しない手元のファイルに1行1語で書く。

問題があれば一覧を表示して終了コード1で終わる。標準ライブラリのみで動く。
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DESC_MAX = 1024  # Agent Skills 仕様に合わせた上限
BODY_MAX_LINES = 500  # Claude Code のドキュメントが推奨する SKILL.md の上限
TEXT_SUFFIXES = {".md", ".py", ".sh", ".json", ".yml", ".yaml", ".csv", ".txt", ""}
SECRET_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{30,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
]
LINK_RE = re.compile(r"\]\(([^)#\s]+)\)")


def parse_frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            meta = {}
            for line in lines[1:i]:
                if ":" in line and not line.startswith((" ", "\t", "-")):
                    key, value = line.split(":", 1)
                    meta[key.strip()] = value.strip()
            return meta, "\n".join(lines[i + 1:])
    return None, text


def check_skill(skill_dir, errors):
    md = skill_dir / "SKILL.md"
    if not md.exists():
        errors.append(f"{skill_dir.name}: SKILL.md がない")
        return
    text = md.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(text)
    rel = md.relative_to(ROOT)
    if meta is None:
        errors.append(f"{rel}: 1行目から始まる frontmatter（---）がない")
        return
    name = meta.get("name", "")
    if name != skill_dir.name:
        errors.append(f"{rel}: name「{name}」がフォルダ名「{skill_dir.name}」と一致しない")
    if not NAME_RE.match(skill_dir.name):
        errors.append(f"{rel}: フォルダ名は小文字・数字・ハイフンのみにする")
    desc = meta.get("description", "")
    if not desc:
        errors.append(f"{rel}: description がない")
    if len(desc) > DESC_MAX:
        errors.append(f"{rel}: description が {len(desc)} 文字（上限 {DESC_MAX}）")
    if "<" in desc or ">" in desc:
        errors.append(f"{rel}: description に山かっこ（< >）を使わない")
    if len(body.splitlines()) > BODY_MAX_LINES:
        errors.append(f"{rel}: 本文が {BODY_MAX_LINES} 行を超えている。詳細は別ファイルに分ける")
    for target in LINK_RE.findall(body):
        if "://" in target:
            continue
        if not (skill_dir / target).exists():
            errors.append(f"{rel}: リンク先「{target}」が存在しない")


def tracked_files():
    try:
        out = subprocess.run(
            ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout
        return [ROOT / p for p in out.splitlines() if p]
    except (subprocess.CalledProcessError, FileNotFoundError):
        return [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts]


def load_denylist():
    path = ROOT / ".denylist.local"
    if not path.exists():
        return []
    words = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            words.append(line)
    return words


def check_files(errors):
    denylist = [w.lower() for w in load_denylist()]
    for path in tracked_files():
        rel = path.relative_to(ROOT)
        if path.name.endswith(".local.md") or path.name == ".denylist.local":
            errors.append(f"{rel}: ローカル専用のファイルが git 管理下にある")
            continue
        if path.suffix not in TEXT_SUFFIXES or not path.is_file():
            continue
        if rel.as_posix() == "scripts/check_skills.py":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"{rel}: 秘密情報らしい文字列がある（{pattern.pattern[:30]}…）")
        lowered = text.lower()
        for word in denylist:
            if word in lowered:
                errors.append(f"{rel}: 公開禁止の語が含まれている（.denylist.local の語）")
                break


def main():
    errors = []
    if not SKILLS.is_dir():
        sys.exit("skills/ フォルダが見つからない")
    skill_dirs = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    for skill_dir in skill_dirs:
        check_skill(skill_dir, errors)
    check_files(errors)
    if errors:
        print("問題が見つかりました:")
        for e in errors:
            print(f"- {e}")
        sys.exit(1)
    print(f"OK: {len(skill_dirs)} スキルを検査しました")


if __name__ == "__main__":
    main()
