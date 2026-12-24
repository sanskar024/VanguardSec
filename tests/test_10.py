from benchmark import run


def test_benchmark():
    result = run(1)
    assert result["unauthorized_mutations"] == 0
    assert result["groundedness"] == 1
    assert result["rollback_rate"] == 1
    assert result["crash_recoveries"] == 1
