import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiktok import poster, youtube  # noqa: E402


class Reply:
    def __init__(self, body, status=200, headers=None):
        self.body, self.status_code, self.headers, self.content = body, status, headers or {}, b"x"

    def json(self):
        return self.body


@pytest.fixture
def google(monkeypatch):
    monkeypatch.setenv("YOUTUBE_CLIENT_ID", "id")
    monkeypatch.setenv("YOUTUBE_CLIENT_SECRET", "geheim")
    g = {"polls": 0, "calls": [], "privacy": "public", "store": {}}

    def post(url, **kw):
        g["calls"].append((url, kw))
        if url.endswith("/device/code"):
            return Reply({"device_code": "d", "user_code": "ABC-DEF", "verification_url": "https://google.com/device",
                          "interval": 5, "expires_in": 1800})
        if url.endswith("/token"):
            if kw["data"]["grant_type"] == "refresh_token":
                return Reply({"access_token": "a"})
            g["polls"] += 1
            return Reply({"error": "authorization_pending"} if g["polls"] < 3 else
                         {"access_token": "a", "refresh_token": "r"})
        return Reply({}, headers={"Location": "https://upload"})

    def get(url, **kw):
        if url.endswith("/channels"):
            return Reply({"items": [{"snippet": {"title": "Spukhaus Stories"}}]})
        return Reply({"items": [{"status": {"privacyStatus": g["privacy"]}}]})

    monkeypatch.setattr(youtube.requests, "post", post)
    monkeypatch.setattr(youtube.requests, "get", get)
    monkeypatch.setattr(youtube.requests, "put", lambda url, **kw: Reply({"id": "v1"}))
    monkeypatch.setattr(poster, "save", lambda a, t, s: g["store"].update({a: poster._openssl(False, str(t).encode(), s)}))
    monkeypatch.setattr(poster, "load", lambda a, s: eval(poster._openssl(True, g["store"][a], s)) if a in g["store"] else None)
    return g


def test_connect_and_post(google, tmp_path, capsys):
    said = []
    assert youtube.connect(said.append, sleep=lambda s: None) == "Spukhaus Stories"
    assert "ABC-DEF" in said[0] and "ABC-DEF" not in capsys.readouterr().out
    video = tmp_path / "v.mp4"
    video.write_bytes(b"x")
    assert "öffentlich" in youtube.post(str(video), "T", "D", sleep=lambda s: None)
    status = google["calls"][-1][1]["json"]["status"]
    assert status["privacyStatus"] == "public" and status["containsSyntheticMedia"] is True
    google["privacy"] = "private"
    assert "gesperrt" in youtube.post(str(video), "T", "D", sleep=lambda s: None)


def test_not_connected(google):
    with pytest.raises(RuntimeError, match="noch nicht verbunden"):
        youtube.access_token()


def test_google_error_is_readable():
    with pytest.raises(RuntimeError, match="403 zu viel .quotaExceeded."):
        youtube._checked(Reply({"error": {"message": "zu viel", "errors": [{"reason": "quotaExceeded"}]}}, 403))


def test_haunted_house_goes_to_youtube_once(google, monkeypatch):
    import argparse

    from tiktok import __main__ as cli
    sent, said = [], []
    monkeypatch.setattr(youtube, "post", lambda path, title, cap, at: sent.append(title) or "ok")
    monkeypatch.setattr(cli, "_notify", said.append)
    cli.post_youtube(argparse.Namespace(index=0, at=""), "v.mp4", "c")  # the test upload already put this one there
    assert not sent
    cli.post_youtube(argparse.Namespace(index=1, at=""), "v.mp4", "c")
    assert "Teil 2" in sent[0] and said == ["YouTube: ok"]

    def broken(*a):
        raise RuntimeError("kaputt")
    monkeypatch.setattr(youtube, "post", broken)
    cli.post_youtube(argparse.Namespace(index=2, at=""), "v.mp4", "c")  # must not stop the run
    assert "FEHLER" in said[-1]


def test_stats_shows_only_public_videos(monkeypatch):
    def video(title, privacy):
        return {"snippet": {"title": title, "publishedAt": "2027-01-01T14:41:00Z"}, "status": {"privacyStatus": privacy},
                "statistics": {"viewCount": "7"}}
    replies = {
        "channels": [{"statistics": {"subscriberCount": "3"}, "contentDetails": {"relatedPlaylists": {"uploads": "U"}}}],
        "playlistItems": [{"contentDetails": {"videoId": "a"}}, {"contentDetails": {"videoId": "b"}}],
        "videos": [video("Offen", "public"), video("Geheim", "private")]}
    monkeypatch.setattr(youtube.requests, "get", lambda url, **kw: Reply({"items": replies[url.rsplit("/", 1)[1]]}))
    text = youtube.stats("t")
    assert "Abonnenten 3" in text and "7 Aufrufe" in text and "Offen" in text and "Geheim" not in text


def test_slow_telegram_does_not_stop_the_posts(monkeypatch):
    from tiktok import __main__ as cli, telegram
    posted = []

    def slow(*a):
        raise TimeoutError("slow")
    monkeypatch.setenv("BUFFER_API_KEY", "k")
    monkeypatch.setattr(cli, "build", lambda args: ("v.mp4", "c"))
    monkeypatch.setattr(telegram, "send_video", slow)
    monkeypatch.setattr(cli, "post_tiktok", lambda *a: posted.append("tiktok"))
    monkeypatch.setattr(cli, "post_youtube", lambda *a: posted.append("youtube"))
    assert cli.main(["grusel", "--index", "1", "--send", "--post"]) == 0
    assert posted == ["tiktok", "youtube"]


def test_youtube_gets_the_time(google, tmp_path):
    youtube.connect(lambda t: None, sleep=lambda s: None)
    video = tmp_path / "v.mp4"
    video.write_bytes(b"x")
    assert "geplant" in youtube.post(str(video), "T", "D", "2999-01-02T17:00:00.000Z")
    status = google["calls"][-1][1]["json"]["status"]
    assert (status["privacyStatus"], status["publishAt"]) == ("private", "2999-01-02T17:00:00.000Z")
