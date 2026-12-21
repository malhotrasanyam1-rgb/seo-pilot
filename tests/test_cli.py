import json

from seo_pilot.cli import build_parser, main


def test_parser_has_all_commands():
    p = build_parser()
    cmds = p._subparsers._group_actions[0].choices.keys()
    for c in ("doctor", "setup", "report", "audit", "schema", "cannibalization", "keywords", "guardrails",
              "internal-links", "topical", "ai-search", "feedback", "quickcheck", "progress", "competitors", "content-gap", "abtest", "external-links", "refresh", "monitor", "scheduled", "indexnow"):
        assert c in cmds


def test_setup_writes_config_and_excel(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    prof = tmp_path / "p.json"
    prof.write_text(json.dumps({"site_url": "https://example.com", "business_name": "Acme", "excel_dir": "reports"}))
    assert main(["--config", "c.json", "setup", "--profile", str(prof)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["excel"].endswith(".xlsx") and (tmp_path / "c.json").exists()


def test_scheduled_nothing_today(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(["scheduled", "--date", "2026-12-23"]) == 0   # a Wednesday, not the 1st
    assert "nothing scheduled" in capsys.readouterr().out


def test_doctor_without_config(tmp_path, capsys):
    assert main(["--config", str(tmp_path / "x.json"), "doctor"]) == 0
    assert "problem" in json.loads(capsys.readouterr().out)["config"]
