// A small stand-in for TikTok's API, for tests only.
import http from "node:http";

export async function fakeTikTok() {
  const calls = [];
  const state = {
    calls,
    scope: "user.info.basic,video.publish",
    expiresIn: 86400,
    creator: {
      creator_nickname: "Test Creator", creator_username: "testcreator", creator_avatar_url: "",
      privacy_level_options: ["PUBLIC_TO_EVERYONE", "MUTUAL_FOLLOW_FRIENDS", "SELF_ONLY"],
      comment_disabled: false, duet_disabled: true, stitch_disabled: false, max_video_post_duration_sec: 60,
    },
    initError: null,
  };
  const server = http.createServer(async (req, res) => {
    const parts = [];
    for await (const p of req) parts.push(p);
    const body = Buffer.concat(parts);
    const path = req.url.split("?")[0];
    calls.push({ method: req.method, path, headers: req.headers, body });
    const reply = (data, status = 200) => res.writeHead(status, { "Content-Type": "application/json" }).end(JSON.stringify(data));
    const ok = (data) => reply({ data, error: { code: "ok" } });
    if (path === "/v2/oauth/token/")
      return reply({ access_token: "acc", refresh_token: "ref", expires_in: state.expiresIn, scope: state.scope, open_id: "o" });
    if (path === "/v2/oauth/revoke/") return reply({});
    if (path.endsWith("/creator_info/query/")) return ok(state.creator);
    if (path.endsWith("/video/init/")) {
      if (state.initError) return reply({ error: { code: state.initError } }, 403);
      return ok({ publish_id: "pub1", upload_url: `${state.url}/upload` });
    }
    if (path === "/upload") return res.writeHead(201).end();
    if (path.endsWith("/status/fetch/")) return ok({ status: "PUBLISH_COMPLETE" });
    reply({}, 404);
  });
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  state.url = `http://127.0.0.1:${server.address().port}`;
  state.close = () => server.close();
  return state;
}
