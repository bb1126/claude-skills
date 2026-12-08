import csv
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "analyze", ROOT / "skills" / "error-analysis" / "scripts" / "analyze.py"
)
analyze = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analyze)

HEADER = ["id", "input_type", "pass_fail", "open_code", "failure_mode",
          "last_ok_step", "first_fail_step", "note"]


def write_csv(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(rows)


def test_counts_and_matrix(tmp_path):
    p = tmp_path / "c.csv"
    write_csv(p, [
        ["1", "A", "pass", "", "", "", "", ""],
        ["2", "A", "fail", "x", "形式崩れ", "生成", "出力", ""],
        ["3", "B", "fail", "x", "形式崩れ", "生成", "出力", ""],
        ["4", "B", "fail", "x", "", "前処理", "分類", ""],
    ])
    out = analyze.build(analyze.load(p), "前処理,分類,生成,出力")
    assert "| 失敗 | 3 | 75.0% |" in out
    assert "| 形式崩れ | 2 | 66.7% | 2, 3 |" in out
    assert "| (未分類) | 1 |" in out
    assert "最も多い遷移：生成 → 出力（2件" in out


def test_empty_template_does_not_crash():
    out = analyze.build(
        analyze.load(ROOT / "skills" / "error-analysis" / "assets" / "coding_template.csv"), None
    )
    assert "| 合計 | 0 | - |" in out
