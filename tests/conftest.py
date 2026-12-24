import pytest

from store import Event, generate, ingest, migrate


@pytest.fixture
def lab(tmp_path, monkeypatch):
    monkeypatch.setenv("LAB_DB", str(tmp_path / "scratch.db"))
    migrate()
    for e in generate():
        ingest(Event(**e))
    return generate()
