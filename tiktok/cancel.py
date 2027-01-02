"""Takes one planned post of the bot back before it is published (wrong or outdated video).

python -m tiktok.cancel ACCOUNT "2027-01-02 20:30=start of the text | 2027-01-03 09:00=other text" [--really]

Without --really it only says what it would do. It acts only if exactly one planned post of this account has this time
and a text that starts like that. Buffer: the post is deleted. YouTube (only for "geschichten"): the video stays on the
channel as private, it just loses its time, so nothing is lost. Posts that are public already are never touched.
"""
from __future__ import annotations

import os
import sys
import time
from datetime import datetime, timezone

import requests

from . import buffer, schedule, youtube

POSTS = """query($org: OrganizationId!, $channels: [ChannelId!]) {
  posts(first: 100, input: {organizationId: $org, filter: {status: [scheduled], channelIds: $channels}}) {
    edges { node { id text dueAt status } }
  }
}"""
DELETE = """mutation($id: PostId!) {
  deletePost(input: {id: $id}) { __typename ... on MutationError { message } }
}"""


def utc(key: str) -> datetime:
    return datetime.strptime(key, "%Y-%m-%d %H:%M").replace(tzinfo=schedule.BERLIN).astimezone(timezone.utc)


def pick(found: list[dict], when: datetime, start: str) -> dict:
    """The only one of [{id, text, at}] that fits."""
    hits = [p for p in found if p["at"] and p["text"].startswith(start)
            and datetime.fromisoformat(p["at"].replace("Z", "+00:00")) == when]
    if len(hits) != 1 or not start or when <= datetime.now(timezone.utc):
        raise RuntimeError(f"{len(hits)} of {len(found)} planned posts fit, nothing done")
    return hits[0]


def on_buffer(account: str, when: datetime, start: str, really: bool) -> str:
    channel = buffer.find_channel(os.environ[f"BUFFER_CHANNEL_{account.upper()}"], buffer.channels())
    found = buffer._query(POSTS, {"org": channel["org"], "channels": [channel["id"]]})["posts"]["edges"]
    post = pick([{"id": e["node"]["id"], "text": e["node"]["text"] or "", "at": e["node"]["dueAt"]} for e in found], when, start)
    if not really:
        return "found"
    done = buffer._query(DELETE, {"id": post["id"]})["deletePost"]
    if "Success" not in done["__typename"]:
        raise RuntimeError(f"Buffer: {done.get('message') or done['__typename']}")
    return "deleted"


def on_youtube(when: datetime, start: str, really: bool) -> str:
    token = youtube.access_token()

    def get(what: str, **params) -> dict:
        return youtube._checked(requests.get(f"{youtube.API}/youtube/v3/{what}", params=params, headers=youtube._auth(token), timeout=30))

    uploads = get("channels", part="contentDetails", mine="true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = ",".join(i["contentDetails"]["videoId"] for i in get("playlistItems", part="contentDetails", maxResults=50, playlistId=uploads)["items"])
    videos = [v for v in get("videos", part="snippet,status", id=ids)["items"] if v["status"]["privacyStatus"] == "private"]
    video = pick([{"id": v["id"], "text": v["snippet"]["title"], "at": v["status"].get("publishAt", ""), "status": v["status"]}
                  for v in videos], when, start)
    if not really:
        return "found"
    keep = {k: video["status"][k] for k in ("selfDeclaredMadeForKids", "containsSyntheticMedia", "license", "embeddable",
                                            "publicStatsViewable") if k in video["status"]}
    youtube._checked(requests.put(f"{youtube.API}/youtube/v3/videos", params={"part": "status"}, timeout=30, headers=youtube._auth(token),
                                  json={"id": video["id"], "status": {**keep, "privacyStatus": "private"}}))
    time.sleep(8)  # the answer is old for a moment
    after = get("videos", part="status", id=video["id"])["items"][0]["status"]
    if after["privacyStatus"] != "private" or after.get("publishAt"):
        raise RuntimeError("YouTube: the time is still set")
    return "stays private without a time"


def main(argv: list[str]) -> int:
    really = "--really" in argv
    account, posts = [a for a in argv if a != "--really"]
    steps = []
    for key, start in (p.strip().split("=", 1) for p in posts.split(" | ")):
        steps.append((f"tiktok {key}", lambda key=key, start=start: on_buffer(account, utc(key), start, really)))
        if account == "geschichten":
            steps.append((f"youtube {key}", lambda key=key, start=start: on_youtube(utc(key), start, really)))
    bad = 0
    for name, step in steps:
        try:
            print(f"{name}: {step()}")
        except Exception as e:  # noqa: BLE001
            bad = 1
            print(f"{name} ERROR: {type(e).__name__}: {str(e)[:300]}")
    return bad


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
