import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiktok import cancel  # noqa: E402


def test_only_the_one_fitting_post():
    when = cancel.utc("2099-01-02 20:30")
    found = [{"id": "a", "text": "Es klopft – Teil 2", "at": "2099-01-02T19:30:00.000Z"},
             {"id": "b", "text": "Es klopft – Teil 2", "at": "2099-01-03T19:30:00Z"},
             {"id": "c", "text": "Anderes", "at": "2099-01-02T19:30:00Z"}, {"id": "d", "text": "Es klopft – Teil 2", "at": ""}]
    assert cancel.pick(found, when, "Es klopft – Teil 2")["id"] == "a"
    for bad in ((found, when, ""), (found, when, "Nichts"), (found + found[:1], when, "Es klopft"), (found, cancel.utc("2020-01-01 10:00"), "Es")):
        with pytest.raises(RuntimeError):
            cancel.pick(*bad)
