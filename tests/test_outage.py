import pytest
from app import main

def test_site_down_saves_nothing(monkeypatch):
    class Db:
        def __enter__(self): return self
        def __exit__(self, *a): pass
        def execute(self, sql, *a):
            assert "insert" not in sql
            return self
        def fetchone(self): return None
    monkeypatch.setattr(main, "db", Db)
    monkeypatch.setattr(main, "is_public", lambda url: True)
    monkeypatch.setattr(main, "browse", lambda url: [{"ok": False, "error": "timeout"}])
    monkeypatch.setattr(main, "judge", lambda *a: pytest.fail("Gemini was called"))
    with pytest.raises(main.SiteUnreachable):
        main.process(None, "r1", "Acme", "acme.example")
