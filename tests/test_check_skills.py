import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check_skills", ROOT / "scripts" / "check_skills.py")
check_skills = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_skills)


def test_repository_skills_pass():
    errors = []
    for d in sorted(p for p in check_skills.SKILLS.iterdir() if p.is_dir()):
        check_skills.check_skill(d, errors)
    assert errors == []


def test_detects_bad_skill(tmp_path, monkeypatch):
    bad = tmp_path / "skills" / "Bad_Name"
    bad.mkdir(parents=True)
    (bad / "SKILL.md").write_text(
        "---\nname: other\ndescription: <x>\n---\n\n[missing](nope.md)\n", encoding="utf-8"
    )
    monkeypatch.setattr(check_skills, "ROOT", tmp_path)
    errors = []
    check_skills.check_skill(bad, errors)
    joined = "\n".join(errors)
    assert "フォルダ名" in joined
    assert "一致しない" in joined
    assert "山かっこ" in joined
    assert "nope.md" in joined
