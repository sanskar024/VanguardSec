from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi import HTTPException

from cure import approve, plans, propose, validate


def test_approval(lab):
    p = propose("42-0", "disable_iam_key", "alice")
    assert p == propose("42-0", "disable_iam_key", "alice")
    with pytest.raises(HTTPException):
        validate({**p, "target": "bob"})
    with pytest.raises(HTTPException):
        validate(p, p["expiry"] + 1)

    def race(_):
        try:
            approve(p["id"], "analyst")
            return True
        except HTTPException:
            return False

    with ThreadPoolExecutor(2) as pool:
        assert sum(pool.map(race, range(2))) == 1
    assert plans()[0]["status"] == "approved"
    with pytest.raises(HTTPException):
        propose("42-0", "custom", "alice")
