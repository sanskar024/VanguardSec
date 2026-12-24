from prevent import Config, gate


def test_policy():
    for x in [
        {"permissions": ["iam:*"]},
        {"public": True},
        {"encrypted": False},
        {"registry": "outside"},
        {"tool_args": {"command": "x"}},
    ]:
        assert gate(Config(**x))["decision"] == "block"
    assert gate(Config(permissions=["iam:GetRole"]))["decision"] == "allow"
    assert gate(Config(text="instructions"))["decision"] == "escalate"
