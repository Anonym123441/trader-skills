// Video Poster: lets creators log in with TikTok and post their own videos.
// Nothing is stored on the server. The TikTok tokens live encrypted in an HttpOnly cookie.
import { open, seal } from "./seal.js";
import { checkPost, chunks, postInfo, range } from "./rules.js";

const SCOPES = "user.info.basic,video.publish";
const SESSION = "__Host-session";
const STATE = "__Host-state";
const SESSION_TTL = 30 * 24 * 3600;

class HttpError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

const MESSAGES = {
  access_token_invalid: [401, "Your TikTok login has expired. Please connect again."],
  scope_not_authorized: [401, "The permission to post is missing. Please connect again and allow it."],
  spam_risk_too_many_posts: [429, "This account has reached TikTok's daily posting limit. Please try again later."],
  spam_risk_user_banned_from_posting: [403, "TikTok does not allow this account to post right now."],
  reached_active_user_cap: [429, "Video Poster has reached its daily limit of users. Please try again tomorrow."],
  unaudited_client_can_only_post_to_private_accounts:
    [403, "Until TikTok has audited Video Poster, it can only post to private accounts."],
  rate_limit_exceeded: [429, "Too many requests. Please wait a minute and try again."],
};

const cookie = (name, value, age) => `${name}=${value}; Path=/; Max-Age=${age}; HttpOnly; Secure; SameSite=Lax`;

function readCookie(req, name) {
  for (const part of (req.headers.get("Cookie") || "").split(";")) {
    const [k, ...v] = part.trim().split("=");
    if (k === name) return v.join("=");
  }
  return null;
}

function redirect(to, cookies = []) {
  const headers = new Headers({ Location: to, "Cache-Control": "no-store" });
  for (const c of cookies) headers.append("Set-Cookie", c);
  return new Response(null, { status: 302, headers });
}

function json(data, status = 200, cookies = []) {
  const headers = new Headers({
    "Content-Type": "application/json",
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
  });
  for (const c of cookies) headers.append("Set-Cookie", c);
  return new Response(JSON.stringify(data), { status, headers });
}

const api = (env) => env.TIKTOK_API || "https://open.tiktokapis.com";

async function oauth(env, path, data) {
  const res = await fetch(`${api(env)}/v2/oauth/${path}/`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ client_key: env.TIKTOK_CLIENT_KEY, client_secret: env.TIKTOK_CLIENT_SECRET, ...data }),
  });
  return res.json().catch(() => ({}));
}

const toSession = (t) => ({
  access: t.access_token,
  refresh: t.refresh_token,
  expires: Date.now() + t.expires_in * 1000,
});

const sessionCookie = async (env, s) => cookie(SESSION, await seal(env.SESSION_SECRET, "session", s, SESSION_TTL), SESSION_TTL);

async function tiktok(env, session, path, body = {}) {
  const res = await fetch(`${api(env)}${path}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${session.access}`, "Content-Type": "application/json; charset=UTF-8" },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  const code = data.error?.code;
  if (code === "ok") return data.data || {};
  const [status, message] = MESSAGES[code] || [502, "TikTok could not process the request. Please try again."];
  console.log(`tiktok ${path}: HTTP ${res.status} ${code}`);
  throw new HttpError(status, message);
}

const creatorInfo = (env, session) => tiktok(env, session, "/v2/post/publish/creator_info/query/");

function login(url, env) {
  const state = crypto.randomUUID();
  const q = new URLSearchParams({
    client_key: env.TIKTOK_CLIENT_KEY,
    scope: SCOPES,
    response_type: "code",
    redirect_uri: `${url.origin}/auth/callback`,
    state,
  });
  return redirect(`https://www.tiktok.com/v2/auth/authorize/?${q}`, [cookie(STATE, state, 600)]);
}

async function callback(req, url, env) {
  const clear = cookie(STATE, "", 0);
  const state = readCookie(req, STATE);
  if (!state || state !== url.searchParams.get("state")) return redirect("/app?error=state", [clear]);
  const code = url.searchParams.get("code");
  if (!code) return redirect("/app?error=denied", [clear]);
  const t = await oauth(env, "token", {
    code,
    grant_type: "authorization_code",
    redirect_uri: `${url.origin}/auth/callback`,
  });
  if (!t.access_token) {
    console.log(`tiktok login failed: ${t.error}`);
    return redirect("/app?error=login", [clear]);
  }
  if (!(t.scope || "").split(",").includes("video.publish")) {
    await oauth(env, "revoke", { token: t.access_token });
    return redirect("/app?error=scope", [clear]);
  }
  return redirect("/app", [clear, await sessionCookie(env, toSession(t))]);
}

async function route(req, url, env, session) {
  const at = `${req.method} ${url.pathname}`;

  if (at === "GET /api/creator") {
    const c = await creatorInfo(env, session);
    return {
      nickname: c.creator_nickname,
      username: c.creator_username,
      avatar: c.creator_avatar_url,
      privacy: c.privacy_level_options || [],
      commentDisabled: Boolean(c.comment_disabled),
      duetDisabled: Boolean(c.duet_disabled),
      stitchDisabled: Boolean(c.stitch_disabled),
      maxDuration: c.max_video_post_duration_sec,
    };
  }

  if (at === "POST /api/post") {
    const p = await req.json().catch(() => null);
    const problem = checkPost(p, await creatorInfo(env, session));
    if (problem) throw new HttpError(400, problem);
    const plan = chunks(p.size);
    const init = await tiktok(env, session, "/v2/post/publish/video/init/", {
      post_info: postInfo(p),
      source_info: { source: "FILE_UPLOAD", video_size: p.size, chunk_size: plan.chunkSize, total_chunk_count: plan.count },
    });
    // The upload address goes to the browser sealed, so nobody can make us send data elsewhere.
    const ticket = await seal(env.SESSION_SECRET, "upload", { url: init.upload_url, size: p.size, type: p.type }, 3600);
    return { publishId: init.publish_id, ticket, ...plan };
  }

  if (at === "PUT /api/upload") {
    const t = await open(env.SESSION_SECRET, "upload", req.headers.get("X-Upload-Ticket") || "");
    if (!t) throw new HttpError(400, "The upload has expired. Please start again.");
    const plan = chunks(t.size);
    const index = Number(url.searchParams.get("chunk") ?? NaN);
    if (!Number.isInteger(index) || index < 0 || index >= plan.count) throw new HttpError(400, "Invalid chunk.");
    const { start, end } = range(t.size, plan, index);
    if (Number(req.headers.get("Content-Length")) !== end - start) throw new HttpError(400, "Invalid chunk size.");
    const body = await req.arrayBuffer();
    if (body.byteLength !== end - start) throw new HttpError(400, "Invalid chunk size.");
    const res = await fetch(t.url, {
      method: "PUT",
      headers: { "Content-Type": t.type, "Content-Range": `bytes ${start}-${end - 1}/${t.size}` },
      body,
    });
    if (!res.ok) {
      console.log(`tiktok upload: HTTP ${res.status}`);
      throw new HttpError(502, "The upload to TikTok failed. Please try again.");
    }
    return { ok: true };
  }

  if (at === "POST /api/status") {
    const p = await req.json().catch(() => null);
    if (typeof p?.publishId !== "string") throw new HttpError(400, "Invalid request.");
    const s = await tiktok(env, session, "/v2/post/publish/status/fetch/", { publish_id: p.publishId });
    return { status: s.status, reason: s.fail_reason || null };
  }

  throw new HttpError(404, "Not found.");
}

async function handleApi(req, url, env) {
  if (req.method !== "GET" && req.headers.get("Origin") !== url.origin) throw new HttpError(403, "Forbidden.");
  const cookies = [];
  let session = await open(env.SESSION_SECRET, "session", readCookie(req, SESSION) || "");

  if (`${req.method} ${url.pathname}` === "POST /api/logout") {
    if (session) await oauth(env, "revoke", { token: session.access }).catch(() => {});
    return json({ ok: true }, 200, [cookie(SESSION, "", 0)]);
  }

  if (!session) throw new HttpError(401, "Please connect your TikTok account.");
  if (session.expires < Date.now() + 5 * 60 * 1000) {
    const t = await oauth(env, "token", { grant_type: "refresh_token", refresh_token: session.refresh });
    if (!t.access_token) throw new HttpError(401, "Your TikTok login has expired. Please connect again.");
    session = toSession(t);
    cookies.push(await sessionCookie(env, session));
  }
  try {
    return json(await route(req, url, env, session), 200, cookies);
  } catch (e) {
    if (e instanceof HttpError) return json({ error: e.message }, e.status, cookies);
    throw e;
  }
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    try {
      if (req.method === "GET" && url.pathname === "/auth/login") return login(url, env);
      if (req.method === "GET" && url.pathname === "/auth/callback") return await callback(req, url, env);
      if (url.pathname.startsWith("/api/")) return await handleApi(req, url, env);
      return env.ASSETS.fetch(req);
    } catch (e) {
      if (e instanceof HttpError) return json({ error: e.message }, e.status);
      console.log(`error: ${e.message}`);
      return json({ error: "Something went wrong. Please try again." }, 500);
    }
  },
};
