from triage import grounded, triage


def test_triage(lab):
    hits = triage.invoke({"events": lab})["alerts"]
    assert len(hits) == 8
    assert hits[0]["techniques"] == ["T1110.004"]
    assert not grounded({**hits[0], "events": ["missing"]})
    assert not triage.invoke({"events": [lab[1]] * 100})["alerts"]
