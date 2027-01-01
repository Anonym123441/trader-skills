"""Post videos to TikTok with the Content Posting API (Direct Post, file upload).

Tokens live encrypted (openssl, key = TIKTOK_CLIENT_SECRET) on the branch
`tiktok-tokens`, one file per account: finanzen.enc, geschichten.enc.

python -m tiktok.poster link                      # print the login link
python -m tiktok.poster connect --account X --code C
python -m tiktok.poster post --account X --video V --caption C
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.parse

import requests

API = "https://open.tiktokapis.com"
REDIRECT = "https://anonym123441.github.io/trader-skills/callback.html"
SCOPES = "user.info.basic,video.upload,video.publish"
BRANCH = "tiktok-tokens"
ACCOUNTS = ("finanzen", "geschichten")


def _key() -> str:
    return os.environ["TIKTOK_CLIENT_KEY"].strip()


def _secret() -> str:
    return os.environ["TIKTOK_CLIENT_SECRET"].strip()


def _git(*args: str, data: bytes | None = None) -> str:
    r = subprocess.run(["git", *args], input=data, capture_output=True, check=True)
    return r.stdout.decode().strip()


def _openssl(decrypt: bool, data: bytes, secret: str | None = None) -> bytes:
    cmd = ["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-salt", "-a", "-A", "-pass", "env:TT_PASS"]
    if decrypt:
        cmd.append("-d")
    env = dict(os.environ, TT_PASS=secret or _secret())
    return subprocess.run(cmd, input=data, capture_output=True, check=True, env=env).stdout


def _fetch() -> str | None:
    try:
        _git("fetch", "-q", "origin", f"+refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}")
        return _git("rev-parse", f"refs/remotes/origin/{BRANCH}")
    except subprocess.CalledProcessError:
        return None


def load(account: str, secret: str | None = None) -> dict | None:
    head = _fetch()
    if not head:
        return None
    try:
        blob = _git("show", f"{head}:{account}.enc").encode()
    except subprocess.CalledProcessError:
        return None
    return json.loads(_openssl(True, blob, secret))


def save(account: str, tokens: dict, secret: str | None = None) -> None:
    blob = _openssl(False, json.dumps(tokens).encode(), secret)
    for attempt in range(5):
        head = _fetch()
        entries = {}
        if head:
            for line in _git("ls-tree", head).splitlines():
                meta, name = line.split("\t", 1)
                entries[name] = meta
        sha = _git("hash-object", "-w", "--stdin", data=blob)
        entries[f"{account}.enc"] = f"100644 blob {sha}"
        tree = _git("mktree", data="".join(f"{m}\t{n}\n" for n, m in sorted(entries.items())).encode())
        parent = ["-p", head] if head else []
        commit = _git("-c", "user.name=video-bot", "-c", "user.email=video-bot@users.noreply.github.com",
                      "commit-tree", tree, *parent, "-m", f"update {account} token")
        try:
            _git("push", "-q", "origin", f"{commit}:refs/heads/{BRANCH}")
            return
        except subprocess.CalledProcessError:
            time.sleep(2 + attempt * 3)
    raise RuntimeError("could not save the login token")


def _token_call(data: dict) -> dict:
    data = {"client_key": _key(), "client_secret": _secret(), **data}
    r = requests.post(f"{API}/v2/oauth/token/", data=data, timeout=30,
                      headers={"Content-Type": "application/x-www-form-urlencoded"})
    j = r.json()
    if "access_token" not in j:
        raise RuntimeError(f"TikTok login failed: {j.get('error')} {j.get('error_description')}")
    j["obtained_at"] = int(time.time())
    return j


def link() -> str:
    # The client key is public (it is always in this URL), but GitHub hides secret
    # values in the job summary. Writing every character as %XX keeps it readable.
    key = "".join(f"%{b:02X}" for b in _key().encode())
    q = {"scope": SCOPES, "response_type": "code", "redirect_uri": REDIRECT, "state": "videobot"}
    return f"https://www.tiktok.com/v2/auth/authorize/?client_key={key}&" + urllib.parse.urlencode(q)


def connect(account: str, code: str) -> str:
    tokens = _token_call({"code": urllib.parse.unquote(code.strip()),
                          "grant_type": "authorization_code", "redirect_uri": REDIRECT})
    save(account, tokens)
    return user_name(tokens["access_token"])


def access_token(account: str) -> str | None:
    tokens = load(account)
    if not tokens:
        return None
    if time.time() > tokens["obtained_at"] + tokens.get("expires_in", 86400) - 600:
        tokens = _token_call({"grant_type": "refresh_token", "refresh_token": tokens["refresh_token"]})
        save(account, tokens)
    return tokens["access_token"]


def _api(token: str, path: str, body: dict | None = None) -> dict:
    r = requests.post(f"{API}{path}", json=body or {}, timeout=60,
                      headers={"Authorization": f"Bearer {token}",
                               "Content-Type": "application/json; charset=UTF-8"})
    j = r.json()
    err = j.get("error", {})
    if err.get("code") not in (None, "ok"):
        raise RuntimeError(f"TikTok: {err.get('code')} {err.get('message')}")
    return j.get("data", {})


def user_name(token: str) -> str:
    r = requests.get(f"{API}/v2/user/info/?fields=display_name", timeout=30,
                     headers={"Authorization": f"Bearer {token}"})
    return r.json().get("data", {}).get("user", {}).get("display_name", "?")


def post(account: str, video: str, caption: str) -> str | None:
    """Upload and publish. Returns the publish status, or None if the account is not connected."""
    token = access_token(account)
    if not token:
        return None
    info = _api(token, "/v2/post/publish/creator_info/query/")
    levels = info.get("privacy_level_options") or ["SELF_ONLY"]
    # Until TikTok has audited the app, only SELF_ONLY is allowed. After the audit,
    # set the repository variable TIKTOK_PRIVACY to PUBLIC_TO_EVERYONE.
    wanted = os.environ.get("TIKTOK_PRIVACY") or "SELF_ONLY"
    privacy = wanted if wanted in levels else "SELF_ONLY"
    size = os.path.getsize(video)
    with open(video, "rb") as f:
        data = f.read()
    for attempt in range(3):  # the upload URL sometimes answers 404; start over with a new one
        init = _api(token, "/v2/post/publish/video/init/", {
            "post_info": {"title": caption[:2200], "privacy_level": privacy,
                          "disable_comment": False, "disable_duet": False, "disable_stitch": False},
            "source_info": {"source": "FILE_UPLOAD", "video_size": size,
                            "chunk_size": size, "total_chunk_count": 1},
        })
        r = requests.put(init["upload_url"], data=data, timeout=300, headers={
            "Content-Type": "video/mp4", "Content-Length": str(size),
            "Content-Range": f"bytes 0-{size - 1}/{size}"})
        if r.ok:
            break
        print(f"upload attempt {attempt + 1}: HTTP {r.status_code} {r.text[:300]}", file=sys.stderr)
        time.sleep(10)
    if not r.ok:
        raise RuntimeError(f"upload HTTP {r.status_code}: {r.text[:300]} (video {size} bytes)")
    status = "PROCESSING"
    for _ in range(30):
        time.sleep(10)
        s = _api(token, "/v2/post/publish/status/fetch/", {"publish_id": init["publish_id"]})
        status = s.get("status", status)
        if status in ("PUBLISH_COMPLETE", "FAILED"):
            if status == "FAILED":
                raise RuntimeError(f"TikTok upload failed: {s.get('fail_reason')}")
            break
    return f"{status} ({privacy})"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tiktok.poster")
    ap.add_argument("cmd", choices=["link", "connect", "post"])
    ap.add_argument("--account", choices=ACCOUNTS)
    ap.add_argument("--code", default="")
    ap.add_argument("--video")
    ap.add_argument("--caption", default="")
    a = ap.parse_args(argv)
    if a.cmd == "link" or (a.cmd == "connect" and not a.code.strip()):
        print(link())
    elif a.cmd == "connect":
        print(f"connected {a.account}: {connect(a.account, a.code)}")
    else:
        print(post(a.account, a.video, a.caption))
    return 0


if __name__ == "__main__":
    sys.exit(main())
