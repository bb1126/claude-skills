# 変更履歴

## 未リリース

- `scripts/context_inventory.sh`：Claude Code が読み込みうる指示・スキルの種類と量を、中身を出さずに一覧にするスクリプトを追加
- `docs/improvement-loop.md`：リリース手順を「タグは GitHub の Releases 画面で作る」に変更

## 0.1.0

- `report-writer`、`error-analysis`、`pr-review` の3スキルを追加
- 業務固有の注意点を `gotchas.local.md` に分ける仕組みを追加
- 形式と公開禁止情報の検査（`scripts/check_skills.py`）、テスト、CI を追加（CI は読み取り権限のみ）
