from correlate import detect, walk


def test_chain(lab):
    chains = detect.invoke({"events": lab})["chains"]
    assert [e["id"] for e in chains[0]["timeline"]] == ["42-0", "42-2", "42-3", "42-5"]
    assert walk({"a": "b", "b": "a"}, "a") == ["a", "b"]
    assert len(walk({"a": "b", "b": "c"}, "a", 2)) == 2
