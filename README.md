# claude-skills

Claude Code で使う、検証作業とレビューのためのスキル集です。

| スキル | 使う場面 | 呼び出し |
| --- | --- | --- |
| `report-writer` | 検証レポートを書く・直す・短くする | 依頼に応じて自動、または `/report-writer` |
| `error-analysis` | LLM の検証結果のエラー分析（分類・件数・遷移失敗マトリクス） | 依頼に応じて自動、または `/error-analysis` |
| `pr-review` | PR を「要件→振る舞い→テスト→実装」の順で検証する資料を作る | `/pr-review <PR番号>` のみ |

## 導入

```bash
git clone https://github.com/bb1126/claude-skills.git ~/claude-skills
cd ~/claude-skills
./scripts/install.sh --dry-run   # 何が作られるか確認
./scripts/install.sh             # ~/.claude/skills/ にシンボリックリンクを作る
```

Claude Code で `/skills` を開き、3つのスキルが表示されれば完了です。

## 更新

```bash
cd ~/claude-skills && git pull
```

シンボリックリンクなので、`git pull` だけでスキルが最新になります。

## 手元だけの注意点（公開しない）

業務固有の注意点は、各スキルのフォルダに `gotchas.local.md` として書きます。スキルは実行時にこのファイルを読みます。`.gitignore` の対象なので、コミットされず、`git pull` でも消えません。

## 完了通知フック（任意）

エージェントの応答が終わったときにベルを鳴らす設定例を [examples/settings.hooks.json](examples/settings.hooks.json) に置いています。`~/.claude/settings.json` に `hooks` の部分を追記して使います。

## 読み込まれる指示の棚卸し（任意）

`./scripts/context_inventory.sh` を、ふだん Claude Code を起動するフォルダで実行すると、読み込まれうる CLAUDE.md・ルール・スキル・自動メモリの場所と量を一覧にします。ファイルの中身は表示せず、このリポジトリ以外のスキル名やルール名は記号に置き換えます（`--names` で名前も表示）。

## 改善のしかた

[docs/improvement-loop.md](docs/improvement-loop.md) を参照してください。変更の前に `python3 scripts/check_skills.py` と `pytest -q` を通します。

## ライセンス

MIT
