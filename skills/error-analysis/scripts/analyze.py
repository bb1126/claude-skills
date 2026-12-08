#!/usr/bin/env python3
"""エラー分析の集計スクリプト。

オープンコーディング／アキシャルコーディング済みの CSV を読み、
1) 合否の件数、2) 失敗モード別の件数と割合、3) 遷移失敗マトリクス
を Markdown で出力する。標準ライブラリのみで動く。

使い方:
    python3 analyze.py coding.csv
    python3 analyze.py coding.csv --steps "前処理,分類,生成,出力" --out result.md

CSV の必須列: id, pass_fail, failure_mode, last_ok_step, first_fail_step
（open_code, input_type, note は任意。Excel で保存した UTF-8 BOM 付きも読める）
"""
import argparse
import csv
import sys
from collections import Counter, OrderedDict

REQUIRED = ["id", "pass_fail", "failure_mode", "last_ok_step", "first_fail_step"]
UNCLASSIFIED = "(未分類)"
NONE_STEP = "(未記入)"


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"エラー: 必須列がありません: {', '.join(missing)}")
        return [{k: (v or "").strip() for k, v in row.items()} for row in reader]


def is_fail(row):
    return row["pass_fail"].lower() in {"fail", "ng", "x", "0", "失敗", "×"}


def pct(n, d):
    return f"{n / d * 100:.1f}%" if d else "-"


def order_steps(rows, explicit):
    if explicit:
        steps = [s.strip() for s in explicit.split(",") if s.strip()]
    else:
        seen = OrderedDict()
        for r in rows:
            for key in ("last_ok_step", "first_fail_step"):
                seen.setdefault(r[key] or NONE_STEP, None)
        steps = list(seen)
    for r in rows:  # 明示した一覧にない工程名も落とさない
        for key in ("last_ok_step", "first_fail_step"):
            name = r[key] or NONE_STEP
            if name not in steps:
                steps.append(name)
    return steps


def build(rows, steps_arg):
    total = len(rows)
    fails = [r for r in rows if is_fail(r)]
    out = []

    out.append("## 合否")
    out.append("")
    out.append("| 区分 | 件数 | 割合 |")
    out.append("| --- | --- | --- |")
    out.append(f"| 成功 | {total - len(fails)} | {pct(total - len(fails), total)} |")
    out.append(f"| 失敗 | {len(fails)} | {pct(len(fails), total)} |")
    out.append(f"| 合計 | {total} | {pct(total, total)} |")
    out.append("")

    modes = Counter(r["failure_mode"] or UNCLASSIFIED for r in fails)
    out.append("## 失敗モード（失敗件数に対する割合、多い順）")
    out.append("")
    out.append("| 失敗モード | 件数 | 割合 | 事例ID（先頭3件） |")
    out.append("| --- | --- | --- | --- |")
    for mode, n in modes.most_common():
        ids = [r["id"] for r in fails if (r["failure_mode"] or UNCLASSIFIED) == mode][:3]
        out.append(f"| {mode} | {n} | {pct(n, len(fails))} | {', '.join(ids)} |")
    out.append("")

    steps = order_steps(fails, steps_arg)
    matrix = Counter((r["last_ok_step"] or NONE_STEP, r["first_fail_step"] or NONE_STEP) for r in fails)
    used_rows = [s for s in steps if any(matrix[(s, c)] for c in steps)]
    used_cols = [s for s in steps if any(matrix[(r, s)] for r in steps)]
    out.append("## 遷移失敗マトリクス（行=最後に成功した工程、列=最初に失敗した工程）")
    out.append("")
    if not used_rows:
        out.append("工程が記入された失敗事例がありません。")
    else:
        out.append("| 最後に成功 ＼ 最初に失敗 | " + " | ".join(used_cols) + " | 計 |")
        out.append("| --- | " + " | ".join("---" for _ in used_cols) + " | --- |")
        for r in used_rows:
            cells = [str(matrix[(r, c)]) if matrix[(r, c)] else "" for c in used_cols]
            out.append(f"| {r} | " + " | ".join(cells) + f" | {sum(matrix[(r, c)] for c in used_cols)} |")
        top = matrix.most_common(1)[0]
        out.append("")
        out.append(f"最も多い遷移：{top[0][0]} → {top[0][1]}（{top[1]}件、失敗の{pct(top[1], len(fails))}）")
    out.append("")

    warnings = []
    if modes.get(UNCLASSIFIED):
        warnings.append(f"失敗モードが未分類の失敗事例が {modes[UNCLASSIFIED]} 件あります。")
    blank_steps = sum(1 for r in fails if not r["last_ok_step"] or not r["first_fail_step"])
    if blank_steps:
        warnings.append(f"工程が未記入の失敗事例が {blank_steps} 件あります。")
    if total < 50:
        warnings.append(f"事例数が {total} 件です。傾向を言うには少ない可能性があります（目安は約100件）。")
    if warnings:
        out.append("## 注意")
        out.append("")
        out.extend(f"- {w}" for w in warnings)
        out.append("")
    return "\n".join(out)


def main():
    p = argparse.ArgumentParser(description="エラー分析CSVの集計")
    p.add_argument("csv")
    p.add_argument("--steps", help="工程名をカンマ区切りで、フローの順に指定")
    p.add_argument("--out", help="Markdownの出力先（省略時は標準出力）")
    a = p.parse_args()
    text = build(load(a.csv), a.steps)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"書き出しました: {a.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
