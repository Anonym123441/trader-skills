const $ = (id) => document.getElementById(id);
const PRIVACY = {
  PUBLIC_TO_EVERYONE: "Everyone",
  MUTUAL_FOLLOW_FRIENDS: "Friends",
  FOLLOWER_OF_CREATOR: "Followers",
  SELF_ONLY: "Only me",
};
const LOGIN_ERRORS = {
  state: "The login could not be verified. Please try again.",
  denied: "TikTok was not connected because access was not allowed.",
  login: "The login with TikTok failed. Please try again.",
  scope: "Video Poster needs the permission to post videos. Please connect again and allow it.",
};
const MUSIC = ["Music Usage Confirmation", "https://www.tiktok.com/legal/page/global/music-usage-confirmation/en"];
const BRANDED = ["Branded Content Policy", "https://www.tiktok.com/legal/page/global/bc-policy/en"];

let creator = null;
let file = null;
let duration = 0;
let busy = false;

function say(text, kind = "") {
  $("message").textContent = text;
  $("message").className = `msg ${kind}`;
  $("message").hidden = !text;
}

async function call(method, path, body, headers = {}) {
  const res = await fetch(path, { method, body, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw Object.assign(new Error(data.error || "The connection failed. Please try again."), { status: res.status });
  return data;
}
const send = (path, data) => call("POST", path, JSON.stringify(data), { "Content-Type": "application/json" });

function showConnect() {
  $("poster").hidden = true;
  $("connect").hidden = false;
}

function link([text, href]) {
  const a = document.createElement("a");
  Object.assign(a, { textContent: text, href, target: "_blank", rel: "noopener" });
  return a;
}

function missing() {
  if (!file) return "Choose a video.";
  if (!duration) return "The video is being read.";
  if (duration > creator.maxDuration) return `The video is too long. This account can post up to ${creator.maxDuration} seconds.`;
  if (!$("privacy").value) return "Choose who can view this video.";
  if ($("commercial").checked && !$("yourBrand").checked && !$("brandedContent").checked)
    return "Say whether the video promotes yourself, a third party, or both.";
  if (!$("consent").checked) return "Confirm the declaration above.";
  return "";
}

function update() {
  const commercial = $("commercial").checked;
  $("brands").hidden = !commercial;
  if (!commercial) $("yourBrand").checked = $("brandedContent").checked = false;
  const branded = $("brandedContent").checked;
  $("brandHint").textContent = branded
    ? "Your video will be labeled “Paid partnership”."
    : $("yourBrand").checked ? "Your video will be labeled “Promotional content”." : "";

  const onlyMe = $("privacy").querySelector('[value="SELF_ONLY"]');
  if (onlyMe) {
    onlyMe.disabled = branded;
    if (branded && onlyMe.selected) $("privacy").value = "";
  }
  $("privacyHint").hidden = !branded;

  const parts = branded ? [link(BRANDED), " and ", link(MUSIC)] : [link(MUSIC)];
  $("declaration").replaceChildren("I agree to send this video to TikTok. By posting, I agree to TikTok's ", ...parts, ".");

  const gap = missing();
  $("missing").textContent = busy ? "" : gap;
  $("submit").disabled = busy || Boolean(gap);
}

async function loadCreator() {
  try {
    creator = await call("GET", "/api/creator");
  } catch (e) {
    if (e.status === 401) {
      showConnect();
      const reason = new URLSearchParams(location.search).get("error");
      if (LOGIN_ERRORS[reason]) say(LOGIN_ERRORS[reason], "bad");
    } else say(e.message, "bad");
    return;
  }
  $("nickname").textContent = creator.nickname;
  $("username").textContent = creator.username ? `@${creator.username}` : "";
  $("avatar").hidden = !creator.avatar;
  if (creator.avatar) $("avatar").src = creator.avatar;
  $("limit").textContent = `MP4, MOV or WebM, up to ${creator.maxDuration} seconds and 1 GB.`;
  $("privacy").replaceChildren(new Option("Please choose", ""), ...creator.privacy.map((p) => new Option(PRIVACY[p] || p, p)));
  for (const k of ["comment", "duet", "stitch"]) {
    $(k).checked = false;
    $(k).disabled = creator[`${k}Disabled`];
    $(k).parentElement.classList.toggle("off", $(k).disabled);
  }
  $("connect").hidden = true;
  $("poster").hidden = false;
  update();
}

$("file").addEventListener("change", () => {
  file = $("file").files[0] || null;
  duration = 0;
  $("consent").checked = false;
  URL.revokeObjectURL($("preview").src);
  $("preview").hidden = !file;
  if (file) $("preview").src = URL.createObjectURL(file);
  else $("preview").removeAttribute("src");
  say("");
  update();
});
$("preview").addEventListener("loadedmetadata", () => {
  duration = Number.isFinite($("preview").duration) ? $("preview").duration : 0;
  if (!duration) say("The length of this video could not be read. Please use another file.", "bad");
  update();
});
$("preview").addEventListener("error", () => {
  if (file) say("This video cannot be read. Please use another file.", "bad");
});
$("form").addEventListener("input", update);

$("logout").addEventListener("click", async () => {
  try {
    await send("/api/logout", {});
    showConnect();
    say("Your account is disconnected.");
  } catch (e) {
    say(e.message, "bad");
  }
});

function setBusy(on) {
  busy = on;
  for (const el of $("form").querySelectorAll("input,select,textarea")) {
    if (on) {
      el.dataset.was = el.disabled;
      el.disabled = true;
    } else el.disabled = el.dataset.was === "true";
  }
  $("logout").disabled = on;
  $("progress").hidden = !on;
  update();
}

async function waitForResult(publishId) {
  for (let i = 0; i < 36; i++) {
    await new Promise((r) => setTimeout(r, i ? 10000 : 2000));
    const s = await send("/api/status", { publishId });
    if (s.status === "PUBLISH_COMPLETE") return say("Your video is posted. It can take a few minutes until it is visible.", "good");
    if (s.status === "FAILED") throw new Error(`TikTok did not accept the video (${s.reason || "no reason given"}).`);
  }
  say("TikTok is still processing the video. Please check your profile in a few minutes.");
}

$("form").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (busy || missing()) return;
  const value = { title: $("title").value, privacy: $("privacy").value, size: file.size, type: file.type, duration };
  for (const k of ["comment", "duet", "stitch", "aigc", "commercial", "yourBrand", "brandedContent", "consent"]) value[k] = $(k).checked;
  $("progress").value = 0;
  setBusy(true);
  say("Uploading. Please keep this page open.");
  try {
    const job = await send("/api/post", value);
    for (let i = 0; i < job.count; i++) {
      const end = i === job.count - 1 ? file.size : (i + 1) * job.chunkSize;
      await call("PUT", `/api/upload?chunk=${i}`, file.slice(i * job.chunkSize, end), {
        "X-Upload-Ticket": job.ticket,
        "Content-Type": "application/octet-stream",
      });
      $("progress").value = (i + 1) / job.count;
    }
    say("Uploaded. TikTok is processing the video.");
    await waitForResult(job.publishId);
    $("consent").checked = false;
  } catch (e) {
    say(e.message, "bad");
    if (e.status === 401) showConnect();
  } finally {
    setBusy(false);
  }
});

loadCreator();
