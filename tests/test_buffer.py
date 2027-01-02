import argparse
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiktok import __main__ as app  # noqa: E402
from tiktok import buffer, poster  # noqa: E402


class Res:
    def __init__(self, data, status=200):
        self.data, self.status_code, self.ok, self.text = data, status, status < 400, json.dumps(data)

    def json(self):
        return self.data


@pytest.fixture
def fake(monkeypatch):
    f = argparse.Namespace(calls=[], create={"post": {"id": "p1"}}, status={"status": "sent", "error": None}, upload=201)

    def post(url, json=None, data=None, headers=None, timeout=None):
        f.calls.append((url, json, data, headers))
        if url == buffer.UPLOADS:
            return Res({"id": "a1", "status": "ready"}, f.upload)
        q = json["query"]
        if "organizations" in q:
            return Res({"data": {"account": {"organizations": [{"id": "o1"}]}}})
        if "channels" in q:
            return Res({"data": {"channels": [{"id": "c1", "name": "Stories", "service": "tiktok"},
                                              {"id": "c2", "name": "Stories", "service": "instagram"}]}})
        if "createPost" in q:
            return Res({"data": {"createPost": f.create}})
        return Res({"data": {"post": f.status}} if f.status else {"errors": [{"message": "x"}]})

    monkeypatch.setattr(buffer.requests, "post", post)
    monkeypatch.setattr(buffer.time, "sleep", lambda s: None)
    monkeypatch.setenv("BUFFER_API_KEY", "k")
    monkeypatch.setenv("BUFFER_CHANNEL_GESCHICHTEN", "@stories")
    monkeypatch.delenv("BUFFER_CHANNEL_FINANZEN", raising=False)
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    return f


@pytest.fixture
def video(tmp_path):
    p = tmp_path / "v.mp4"
    p.write_bytes(b"12345")
    return str(p)


def creates(f):
    return [c for c in f.calls if c[1] and "createPost" in c[1]["query"]]


def test_posts_to_the_right_channel(fake, video):
    assert buffer.post("geschichten", video, "Hi") == "veröffentlicht"
    up = next(c for c in fake.calls if c[0] == buffer.UPLOADS)
    assert up[2] == b"12345" and up[3]["Upload-Length"] == "5"
    assert up[3]["Upload-Metadata"] == "filename dmlkZW8ubXA0,organizationId bzE="
    i = creates(fake)[0][1]["variables"]["input"]
    assert (i["channelId"], i["mode"], i["schedulingType"]) == ("c1", "shareNow", "automatic")
    assert i["assets"] == [{"video": {"id": "a1"}}] and i["metadata"]["tiktok"]["isAiGenerated"]


def test_account_without_channel_is_skipped(fake, video):
    assert buffer.post("finanzen", video, "Hi") is None
    assert fake.calls == []


def test_wrong_channel_posts_nothing(fake, video, monkeypatch):
    monkeypatch.setenv("BUFFER_CHANNEL_GESCHICHTEN", "other")
    with pytest.raises(RuntimeError, match="nicht gefunden"):
        buffer.post("geschichten", video, "Hi")
    assert not creates(fake)


def test_errors_are_reported(fake, video):
    fake.create = {"message": "limit"}
    with pytest.raises(RuntimeError, match="limit"):
        buffer.post("geschichten", video, "Hi")
    fake.create, fake.status = {"post": {"id": "p"}}, {"status": "error", "error": {"message": "bad"}}
    with pytest.raises(RuntimeError, match="bad"):
        buffer.post("geschichten", video, "Hi")
    fake.upload = 403
    with pytest.raises(RuntimeError, match="403"):
        buffer.post("geschichten", video, "Hi")


def test_unknown_status_does_not_post_again(fake, video):
    fake.status = None
    assert "Status unbekannt" in buffer.post("geschichten", video, "Hi")
    assert len(creates(fake)) == 1


def test_buffer_replaces_the_direct_upload(fake, video, monkeypatch):
    monkeypatch.setattr(poster, "post", lambda *a: pytest.fail("direct upload used"))
    app.post_tiktok(argparse.Namespace(kind="grusel", at=""), video, "Hi")
    app.post_tiktok(argparse.Namespace(kind="finance", at=""), video, "Hi")
    assert len(creates(fake)) == 1


def test_check(fake):
    assert "geschichten: Stories" in buffer.check()


def test_video_is_handed_over_with_its_time(fake, video):
    status = buffer.post("geschichten", video, "Hi", "2999-01-02T17:00:00.000Z")
    sent = creates(fake)[0][1]["variables"]["input"]
    assert "geplant für 02.01. 18:00 Uhr" == status
    assert (sent["mode"], sent["dueAt"]) == ("customScheduled", "2999-01-02T17:00:00.000Z")
    buffer.post("geschichten", video, "Hi", "2020-01-02T17:00:00.000Z")  # too late: at once
    assert creates(fake)[1][1]["variables"]["input"]["mode"] == "shareNow" and "dueAt" not in creates(fake)[1][1]["variables"]["input"]


def test_photo_is_sent_as_an_image(fake, tmp_path):
    p = tmp_path / "a.jpg"
    p.write_bytes(b"1")
    assert buffer.post("geschichten", str(p), "Hi", kind="image") == "veröffentlicht"
    assert creates(fake)[0][1]["variables"]["input"]["assets"] == [{"image": {"id": "a1"}}]
