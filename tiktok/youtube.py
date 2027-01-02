"""Uploads videos to the owner's YouTube channel (YouTube Data API v3).

python -m tiktok.youtube connect   # sends a login link and a code to Telegram and waits for the login
python -m tiktok.youtube stats     # prints subscribers and the public numbers of the newest videos
python -m tiktok.youtube test      # makes the first haunted house video, uploads it, reports if it is public

The login is kept encrypted (key = YOUTUBE_CLIENT_SECRET) as youtube.enc on the branch of poster.py.
Logs of this repository are public, so codes, tokens and replies are never printed.
"""
from __future__ import annotations

import os
import sys
import time

import requests

from . import poster, schedule

AUTH = "https://oauth2.googleapis.com"
API = "https://www.googleapis.com"
SCOPE = "https://www.googleapis.com/auth/youtube"  # the upload-only scope is not offered for this kind of login
ACCOUNT = "youtube"
UPLOADED = {0}  # running numbers that are already on the channel (the test of 2027-01-01)


def _secret() -> str:
    return os.environ["YOUTUBE_CLIENT_SECRET"].strip()


def enabled() -> bool:
    return bool(os.environ.get("YOUTUBE_CLIENT_ID", "").strip() and os.environ.get("YOUTUBE_CLIENT_SECRET", "").strip())


def _post(path: str, **data) -> dict:
    data["client_id"] = os.environ["YOUTUBE_CLIENT_ID"].strip()
    return requests.post(AUTH + path, data=data, timeout=30).json()


def _checked(r: requests.Response) -> dict:
    if r.status_code >= 400:
        try:
            e = r.json()["error"]
            text = f"{e.get('message')} ({e['errors'][0].get('reason')})"
        except Exception:  # noqa: BLE001
            text = "unbekannter Fehler"
        raise RuntimeError(f"YouTube: {r.status_code} {text}")
    return r.json() if r.content else {}


def connect(notify, sleep=time.sleep) -> str:
    """Login on any device with a code; returns the name of the channel."""
    d = _post("/device/code", scope=SCOPE)
    if "device_code" not in d:
        raise RuntimeError(f"Google: {d.get('error')} {d.get('error_description', '')}")
    notify(f"YouTube verbinden:\n1. Öffne {d.get('verification_url') or d.get('verification_uri')}\n"
           f"2. Gib diesen Code ein: {d['user_code']}\n3. Wähle den Kanal Spukhaus aus und erlaube den Zugriff.")
    wait, end = d.get("interval", 5), time.time() + min(d.get("expires_in", 1800), 1500)
    while time.time() < end:
        sleep(wait)
        t = _post("/token", client_secret=_secret(), device_code=d["device_code"],
                  grant_type="urn:ietf:params:oauth:grant-type:device_code")
        if "refresh_token" in t:
            name = channel(t["access_token"])
            poster.save(ACCOUNT, {"refresh_token": t["refresh_token"]}, _secret())
            return name
        if t.get("error") == "slow_down":
            wait += 5
        elif t.get("error") != "authorization_pending":
            raise RuntimeError(f"Google: {t.get('error')} {t.get('error_description', '')}")
    raise RuntimeError("Google: Der Code ist abgelaufen, bitte noch einmal starten.")


def access_token() -> str:
    saved = poster.load(ACCOUNT, _secret())
    if not saved:
        raise RuntimeError("YouTube ist noch nicht verbunden.")
    t = _post("/token", client_secret=_secret(), refresh_token=saved["refresh_token"], grant_type="refresh_token")
    if "access_token" not in t:
        raise RuntimeError(f"YouTube-Anmeldung abgelaufen: {t.get('error')}")
    return t["access_token"]


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def channel(token: str) -> str:
    items = _checked(requests.get(f"{API}/youtube/v3/channels", params={"part": "snippet", "mine": "true"},
                                  headers=_auth(token), timeout=30)).get("items")
    if not items:
        raise RuntimeError("YouTube: Zu diesem Konto gehört kein Kanal. Bitte den Kanal Spukhaus auswählen.")
    return items[0]["snippet"]["title"]


def upload(token: str, path: str, title: str, description: str, at: str = "") -> str:
    """Uploads the video, public from the UTC time `at` on (at once if empty), and returns its id. Never repeated, or it could appear twice."""
    body = {"snippet": {"title": title[:100], "description": description, "categoryId": "24",
                        "defaultLanguage": "de", "defaultAudioLanguage": "de"},
            "status": {**({"privacyStatus": "private", "publishAt": at} if at else {"privacyStatus": "public"}),
                       "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
    r = requests.post(f"{API}/upload/youtube/v3/videos", json=body, timeout=60,
                      params={"uploadType": "resumable", "part": "snippet,status"},
                      headers={**_auth(token), "X-Upload-Content-Type": "video/mp4",
                               "X-Upload-Content-Length": str(os.path.getsize(path))})
    if r.status_code >= 400:
        _checked(r)
    with open(path, "rb") as f:
        done = requests.put(r.headers["Location"], data=f, timeout=600,
                            headers={**_auth(token), "Content-Type": "video/mp4"})
    return _checked(done)["id"]


def privacy(token: str, video: str) -> str:
    items = _checked(requests.get(f"{API}/youtube/v3/videos", params={"part": "status", "id": video},
                                  headers=_auth(token), timeout=30)).get("items")
    return items[0]["status"]["privacyStatus"] if items else "unbekannt"


def stats(token: str) -> str:
    """Subscribers, then one line per video (newest first): date, views, likes, comments, title."""
    def get(what: str, **params) -> dict:
        return _checked(requests.get(f"{API}/youtube/v3/{what}", params=params, headers=_auth(token), timeout=30))

    me = get("channels", part="statistics,contentDetails", mine="true")["items"][0]
    lines = [f"Abonnenten {me['statistics'].get('subscriberCount', '?')}, Aufrufe {me['statistics'].get('viewCount', '?')}"]
    found = get("playlistItems", part="contentDetails", maxResults=50,
                playlistId=me["contentDetails"]["relatedPlaylists"]["uploads"]).get("items", [])
    ids = ",".join(i["contentDetails"]["videoId"] for i in found)
    for v in get("videos", part="snippet,statistics,status", id=ids).get("items", []) if ids else []:
        if v["status"]["privacyStatus"] == "public":  # the log is public too
            n = v["statistics"]
            lines.append(f"{v['snippet']['publishedAt'][:16]} | {n.get('viewCount', 0)} Aufrufe | {n.get('likeCount', 0)} Likes"
                         f" | {n.get('commentCount', 0)} Kommentare | {v['snippet']['title']}")
    return "\n".join(lines)


def post(path: str, title: str, description: str, at: str = "", sleep=time.sleep) -> str:
    token = access_token()
    at = at if schedule.ahead(at) else ""
    video = upload(token, path, title, description, at)
    if at:
        return f"geplant für {schedule.berlin(at)}"
    sleep(60)  # YouTube may lock the video shortly after the upload
    state = privacy(token, video)
    words = {"public": "öffentlich ✅", "private": "auf privat gesperrt ❌"}.get(state, state)
    return f"{words} https://youtube.com/shorts/{video}"


def title(index: int) -> str:
    from . import grusel
    story, part = grusel.by_number(index)
    return f"{story.title} – Teil {part} 👻 #shorts"


def _test() -> str:
    import argparse

    from .__main__ import build_grusel
    path, caption = build_grusel(argparse.Namespace(index=0, date=None, tts=None, out="videos"))
    return "YouTube-Test: " + post(path, title(0), caption)


if __name__ == "__main__":
    from .__main__ import _notify
    try:
        if not enabled():
            raise RuntimeError("YouTube: YOUTUBE_CLIENT_ID oder YOUTUBE_CLIENT_SECRET fehlt als GitHub-Secret")
        if sys.argv[1:] == ["connect"]:
            _notify(f"YouTube verbunden: {connect(_notify)}")
        elif sys.argv[1:] == ["test"]:
            _notify(_test())
        elif sys.argv[1:] == ["stats"]:
            print(stats(access_token()))
            sys.exit(0)
        else:
            sys.exit("usage: python -m tiktok.youtube connect|test|stats")
        print("OK, Ergebnis steht in Telegram")
    except Exception as e:  # noqa: BLE001
        _notify(str(e))
        sys.exit(f"FEHLER: {type(e).__name__}, Details in Telegram")
