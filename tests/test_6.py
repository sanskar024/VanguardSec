import pytest
from fastapi import HTTPException

from store import state
from workflow import demo, execute


def test_demo(lab):
    result = demo()
    assert result["prevention"]["decision"] == "block"
    assert [p["status"] for p in result["results"]] == ["verified", "rolled_back"]
    assert state("demo")["resources"]["reports"]["config"] == {}
    with pytest.raises(HTTPException):
        execute(result["results"][0]["id"])
