"""Post videos to TikTok through Buffer (buffer.com), using a personal API key.

Docs: https://developers.buffer.com (guides/hosting-media, examples/create-video-post)

python -m tiktok.buffer check     # test the key and send the channel names to Telegram
"""
from __future__ import annotations

import base64
import os
import sys
import time

import requests

from . import schedule

API = "https://api.buffer.com"
UPLOADS = "https://uploads.buffer.com/uploads"
MAX_UPLOAD = 100_000_000  # larger files would need a multi-part upload

CREATE = """mutation CreatePost($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess { post { id } }
    ... on MutationError { message }
  }
}"""


def enabled() -> bool:
    return bool(os.environ.get("BUFFER_API_KEY", "").strip())


def _auth() -> dict:
    return {"Authorization": f"Bearer {os.environ['BUFFER_API_KEY'].strip()}"}


def _query(query: str, variables: dict | None = None) -> dict:
    r = requests.post(API, json={"query": query, "variables": variables or {}}, headers=_auth(), timeout=60)
    try:
        j = r.json()
    except ValueError:
        j = {}
    if r.status_code == 401:
        raise RuntimeError("Buffer: API-Schlüssel ungültig oder abgelaufen (BUFFER_API_KEY erneuern)")
    if j.get("errors"):
        raise RuntimeError("Buffer: " + "; ".join(str(e.get("message")) for e in j["errors"]))
    if not r.ok or not j.get("data"):
        raise RuntimeError(f"Buffer: HTTP {r.status_code} {r.text[:200]}")
    return j["data"]


def channels() -> list[dict]:
    """All TikTok channels: id, name, org."""
    out = []
    for org in _query("query { account { organizations { id } } }")["account"]["organizations"]:
        found = _query("query($org: OrganizationId!) { channels(input: {organizationId: $org}) { id name service } }",
                       {"org": org["id"]})["channels"]
        out += [{"id": c["id"], "name": c["name"], "org": org["id"]} for c in found if c["service"].lower() == "tiktok"]
    return out


def find_channel(wanted: str, found: list[dict]) -> dict:
    key = wanted.strip().lstrip("@").lower()
    hits = [c for c in found if key in (c["id"].lower(), c["name"].lstrip("@").lower())]
    if len(hits) != 1:
        names = ", ".join(c["name"] for c in found) or "keine"
        raise RuntimeError(f"Buffer: TikTok-Kanal {wanted!r} nicht gefunden. Verbunden: {names}")
    return hits[0]


def upload(video: str, org: str) -> str:
    size = os.path.getsize(video)
    if size > MAX_UPLOAD:
        raise RuntimeError(f"Buffer: Video zu groß ({size} Bytes)")
    meta = {"filename": "photo.jpg" if video.endswith(".jpg") else "video.mp4", "organizationId": org}
    headers = {**_auth(), "Tus-Resumable": "1.0.0", "Upload-Length": str(size),
               "Content-Type": "application/offset+octet-stream",
               "Upload-Metadata": ",".join(f"{k} {base64.b64encode(v.encode()).decode()}" for k, v in meta.items())}
    with open(video, "rb") as f:
        data = f.read()
    r = requests.post(UPLOADS, data=data, headers=headers, timeout=300)
    if r.status_code != 201:
        raise RuntimeError(f"Buffer: Upload HTTP {r.status_code} {r.text[:200]}")
    asset = r.json()
    if asset.get("status", "ready") != "ready":
        raise RuntimeError(f"Buffer: Upload nicht fertig ({asset.get('status')})")
    return asset["id"]


def post_status(post_id: str) -> tuple[str, str]:
    p = _query("query($id: PostId!) { post(input: {id: $id}) { status error { message } } }", {"id": post_id})["post"]
    return str(p["status"]), (p.get("error") or {}).get("message") or ""


def post(account: str, video: str, caption: str, at: str = "", kind: str = "video") -> str | None:
    """Publish at the UTC time `at` (now if it is empty or over). Returns the status, or None if no Buffer channel is set for this account."""
    wanted = os.environ.get(f"BUFFER_CHANNEL_{account.upper()}", "").strip()
    if not wanted:
        return None
    channel = find_channel(wanted, channels())
    asset = upload(video, channel["org"])
    later = schedule.ahead(at)
    # Never repeated automatically: a second try could publish the video twice.
    res = _query(CREATE, {"input": {
        "channelId": channel["id"], "text": caption[:2200], "schedulingType": "automatic",
        **({"mode": "customScheduled", "dueAt": at} if later else {"mode": "shareNow"}),
        "assets": [{kind: {"id": asset}}],
        "metadata": {"tiktok": {"isAiGenerated": True}},  # computer-generated voice
    }})["createPost"]
    if not res.get("post"):
        raise RuntimeError(f"Buffer: {res.get('message') or 'Post wurde nicht angelegt'}")
    if later:
        return f"geplant für {schedule.berlin(at)}"
    status = "an Buffer übergeben"
    for _ in range(18):
        time.sleep(10)
        try:
            state, error = post_status(res["post"]["id"])
        except (RuntimeError, requests.RequestException, KeyError, TypeError) as e:
            print(f"buffer status: {e}", file=sys.stderr)  # the post itself exists already
            return f"{status}, Status unbekannt"
        if state.lower() == "error":
            raise RuntimeError(f"Buffer: TikTok hat das Video nicht angenommen: {error}")
        if state.lower() == "sent":
            return "veröffentlicht"
    return f"{status}, wird noch verarbeitet"


def check() -> str:
    found = channels()
    if not found:
        return "Buffer: Schlüssel funktioniert, aber es ist kein TikTok-Kanal verbunden."
    lines = ["Buffer: Schlüssel funktioniert. TikTok-Kanäle:", *(f"- {c['name']}" for c in found)]
    for account in ("finanzen", "geschichten", "fuchs"):
        wanted = os.environ.get(f"BUFFER_CHANNEL_{account.upper()}", "").strip()
        lines.append(f"{account}: " + (find_channel(wanted, found)["name"] if wanted else "noch kein Kanal eingetragen"))
    return "\n".join(lines)


if __name__ == "__main__":
    if sys.argv[1:] != ["check"]:
        sys.exit("usage: python -m tiktok.buffer check")
    from .__main__ import _notify
    try:
        if not enabled():
            raise RuntimeError("Buffer: BUFFER_API_KEY fehlt als GitHub-Secret")
        _notify(check())
        print("OK, Ergebnis steht in Telegram")
    except Exception as e:  # noqa: BLE001
        _notify(str(e))
        sys.exit(f"FEHLER: {type(e).__name__}, Details in Telegram")
