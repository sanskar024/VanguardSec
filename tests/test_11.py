from store import Event, ingest, state


def test_replay_cannot_create_resource(lab):
    ingest(Event(**{**lab[0], "resource": "ghost"}))
    assert "ghost" not in state("demo")["resources"]
