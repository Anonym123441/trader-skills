import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiktok import buffer, photo, schedule  # noqa: E402
from tiktok import __main__ as cli  # noqa: E402


def test_one_picture_a_day_and_account():
    day = (datetime.now(schedule.BERLIN) + timedelta(days=3)).strftime("%Y-%m-%d")
    for kind, want in (("stories", "10:30"), ("finance", "11:15"), ("grusel", "16:00")):
        found = []
        for clock in schedule.TIMES[kind]:
            t = datetime.fromisoformat(f"{day}T{clock}").replace(tzinfo=schedule.BERLIN)
            utc = t.astimezone(schedule.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
            found.append(photo.time_for(kind, utc))
        found = [schedule.berlin(f)[-9:] for f in found if f]
        assert found == [want + " Uhr"]
    assert photo.time_for("stories", "") == "" and photo.time_for("stories", "2020-01-01T08:00:00.000Z") == ""


def test_pictures_are_made(tmp_path):
    from PIL import Image
    for kind, n in (("stories", 66), ("grusel", 4), ("finance", 2219949)):
        out = str(tmp_path / f"{kind}.jpg")
        assert "#" in photo.daily(kind, n, out)
        assert Image.open(out).size == (1080, 1920)


def test_a_broken_picture_does_not_stop_the_run(monkeypatch):
    import argparse
    monkeypatch.setenv("BUFFER_API_KEY", "k")
    monkeypatch.setattr(photo, "daily", lambda *a: 1 / 0)
    monkeypatch.setattr(buffer, "post", lambda *a, **k: 1 / 0)
    monkeypatch.setattr(photo, "time_for", lambda *a: "2999-01-01T00:00:00.000Z")
    said = []
    monkeypatch.setattr(cli, "_notify", said.append)
    cli.post_photo(argparse.Namespace(kind="stories", at="x", index=1, out="."))
    assert "FEHLER" in said[0]
