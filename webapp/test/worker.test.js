import assert from "node:assert/strict";
import { after, beforeEach, test } from "node:test";
import { checkPost, CHUNK, chunks, range } from "../src/rules.js";
import { open, seal } from "../src/seal.js";
import worker from "../src/worker.js";
import { fakeTikTok } from "./fake-tiktok.js";

const SITE = "https://example.test";
const SECRET = "x".repeat(40);
let tt = await fakeTikTok();
after(() => tt.close());
let env;
beforeEach(async () => {
  tt.close();
  tt = await fakeTikTok();
  env = { TIKTOK_API: tt.url, TIKTOK_CLIENT_KEY: "key", TIKTOK_CLIENT_SECRET: "sec", SESSION_SECRET: SECRET };
});

const call = (method, path, { body, headers = {} } = {}) =>
  worker.fetch(new Request(SITE + path, { method, body, headers: { Origin: SITE, ...headers } }), env);
const cookieOf = (res, name) => res.headers.getSetCookie().find((c) => c.startsWith(name))?.split(";")[0];

async function connect() {
  const login = await call("GET", "/auth/login");
  const to = new URL(login.headers.get("Location"));
  const res = await call("GET", `/auth/callback?code=c&state=${to.searchParams.get("state")}`, {
    headers: { Cookie: cookieOf(login, "__Host-state") },
  });
  return { to, res, Cookie: cookieOf(res, "__Host-session") };
}
const good = {
  title: "Hi", size: 1000, type: "video/mp4", duration: 10, privacy: "PUBLIC_TO_EVERYONE", comment: true, consent: true,
};
const post = (Cookie, p, headers = {}) => call("POST", "/api/post", { body: JSON.stringify(p), headers: { Cookie, ...headers } });

test("login asks for the two scopes and sets an encrypted, HttpOnly session", async () => {
  const { to, res, Cookie } = await connect();
  assert.equal(to.searchParams.get("scope"), "user.info.basic,video.publish");
  assert.equal(to.searchParams.get("redirect_uri"), `${SITE}/auth/callback`);
  assert.equal(res.headers.get("Location"), "/app");
  const raw = res.headers.getSetCookie().find((c) => c.startsWith("__Host-session"));
  assert.match(raw, /HttpOnly; Secure; SameSite=Lax/);
  assert.equal((await open(SECRET, "session", Cookie.split("=")[1])).access, "acc");
});

test("callback refuses a wrong state and a missing permission", async () => {
  const res = await call("GET", "/auth/callback?code=c&state=evil", { headers: { Cookie: "__Host-state=mine" } });
  assert.equal(res.headers.get("Location"), "/app?error=state");
  assert.equal(tt.calls.length, 0);
  tt.scope = "user.info.basic";
  const c = await connect();
  assert.equal(c.res.headers.get("Location"), "/app?error=scope");
  assert.equal(c.Cookie, undefined);
});

test("API needs a session and the same origin", async () => {
  assert.equal((await call("GET", "/api/creator")).status, 401);
  const { Cookie } = await connect();
  assert.equal((await post(Cookie, good, { Origin: "https://evil.test" })).status, 403);
});

test("posts a video in chunks", async () => {
  const { Cookie } = await connect();
  const size = 2 * CHUNK + 5;
  const job = await (await post(Cookie, { ...good, size })).json();
  assert.equal(job.count, 2);
  const init = JSON.parse(tt.calls.find((c) => c.path.endsWith("/video/init/")).body);
  assert.deepEqual(init.source_info, { source: "FILE_UPLOAD", video_size: size, chunk_size: CHUNK, total_chunk_count: 2 });
  assert.equal(init.post_info.disable_comment, false);
  assert.equal(init.post_info.disable_stitch, true);
  for (const [i, n] of [[0, CHUNK], [1, CHUNK + 5]]) {
    const headers = { Cookie, "X-Upload-Ticket": job.ticket, "Content-Length": String(n) };
    assert.equal((await call("PUT", `/api/upload?chunk=${i}`, { body: new Uint8Array(n), headers })).status, 200);
  }
  const ranges = tt.calls.filter((c) => c.path === "/upload").map((c) => c.headers["content-range"]);
  assert.deepEqual(ranges, [`bytes 0-${CHUNK - 1}/${size}`, `bytes ${CHUNK}-${size - 1}/${size}`]);
  const s = await call("POST", "/api/status", { body: JSON.stringify({ publishId: job.publishId }), headers: { Cookie } });
  assert.equal((await s.json()).status, "PUBLISH_COMPLETE");
});

test("upload refuses forged tickets and wrong sizes", async () => {
  const { Cookie } = await connect();
  const put = (ticket, n) => call("PUT", "/api/upload?chunk=0", {
    body: new Uint8Array(n), headers: { Cookie, "X-Upload-Ticket": ticket, "Content-Length": String(n) },
  });
  assert.equal((await put(Cookie.split("=")[1], 1000)).status, 400);
  const job = await (await post(Cookie, good)).json();
  assert.equal((await put(job.ticket, 999)).status, 400);
  assert.equal(tt.calls.filter((c) => c.path === "/upload").length, 0);
});

test("the server enforces TikTok's posting rules", async () => {
  const { Cookie } = await connect();
  const bad = [
    { privacy: "" }, { privacy: "FOLLOWER_OF_CREATOR" }, { consent: false }, { duet: true }, { duration: 61 },
    { commercial: true }, { commercial: true, brandedContent: true, privacy: "SELF_ONLY" }, { size: 0 },
    { type: "text/html" }, { title: "x".repeat(2201) },
  ];
  for (const b of bad) assert.equal((await post(Cookie, { ...good, ...b })).status, 400, JSON.stringify(b));
  assert.equal(tt.calls.some((c) => c.path.endsWith("/video/init/")), false);
  assert.equal(checkPost(good, tt.creator), null);
});

test("shows TikTok's limits as clear messages", async () => {
  const { Cookie } = await connect();
  tt.initError = "unaudited_client_can_only_post_to_private_accounts";
  const res = await post(Cookie, good);
  assert.equal(res.status, 403);
  assert.match((await res.json()).error, /audited/);
});

test("renews an old token and logs out", async () => {
  tt.expiresIn = 10;
  const { Cookie } = await connect();
  const res = await call("GET", "/api/creator", { headers: { Cookie } });
  assert.equal(res.status, 200);
  assert.ok(cookieOf(res, "__Host-session"));
  const out = await call("POST", "/api/logout", { headers: { Cookie } });
  assert.match(out.headers.getSetCookie()[0], /Max-Age=0/);
  assert.ok(tt.calls.some((c) => c.path === "/v2/oauth/revoke/"));
});

test("sealed values expire and keep their kind", async () => {
  assert.equal(await open(SECRET, "a", await seal(SECRET, "a", 1, -1)), null);
  assert.equal(await open(SECRET, "b", await seal(SECRET, "a", 1, 60)), null);
  await assert.rejects(seal("short", "a", 1, 60));
});

test("chunks cover the whole file", () => {
  for (const size of [1, CHUNK, 2 * CHUNK - 1, 2 * CHUNK, 7 * CHUNK + 3]) {
    const plan = chunks(size);
    let at = 0;
    for (let i = 0; i < plan.count; i++) {
      const r = range(size, plan, i);
      assert.equal(r.start, at);
      at = r.end;
    }
    assert.equal(at, size);
  }
});
