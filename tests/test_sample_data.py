"""The sample-data filler: wipes students and stacks, adds 30 students and dated history, puts settings back."""
from station import auth, config, db, sample_data


def test_sample_data_fills_kumark_and_restores_settings(kumark, monkeypatch, tmp_path):
    auth.create_account("Richa Arora", "richa@example.com", "password123")
    db.insert("student", {"name": "Old Student", "level": "C", "created_at": 1})
    config.update_settings({"ai_provider": "gemini", "printer_name": "Brother DCP-L2550DW series", "scanner_mode": "one_side"})
    monkeypatch.setattr(sample_data, "WEEKS", 1)
    monkeypatch.setattr(sample_data, "CLASS_DAYS", (0,))
    monkeypatch.setattr(sample_data, "PER_STACK", (2, 3))
    monkeypatch.setattr(sample_data.server, "PORT", 1)  # nothing listens there
    assert sample_data.main(["--yes"]) == 0
    studs = db.q("SELECT name, subject FROM student")
    assert len(studs) == 30 and sum(s["subject"] == "reading" for s in studs) == 12
    assert "Old Student" not in {s["name"] for s in studs}
    stacks = db.q("SELECT status, created_at FROM stack ORDER BY created_at")
    assert stacks and stacks[-1]["status"] != "printed" and all(s["status"] == "printed" for s in stacks[:-1])
    assert len({round(s["created_at"] / 86400) for s in stacks}) == len(stacks)  # each dated to its own day
    s = config.get_settings()
    assert (s.ai_provider, s.printer_name, s.scanner_mode) == ("gemini", "Brother DCP-L2550DW series", "one_side")
    assert list((config.DATA / "backups").glob("*.db"))
    assert not db.q("SELECT 1 FROM session")  # the run's own sign-in is gone
