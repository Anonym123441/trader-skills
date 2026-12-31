// TikTok's rules for a Direct Post, checked on the server as well as in the page.
const MB = 1024 * 1024;
export const CHUNK = 10 * MB;
export const MAX_SIZE = 1024 * MB;

export function chunks(size) {
  const count = Math.floor(size / CHUNK);
  return count <= 1 ? { chunkSize: size, count: 1 } : { chunkSize: CHUNK, count };
}

// The last chunk also carries the remainder.
export function range(size, { chunkSize, count }, index) {
  const start = index * chunkSize;
  return { start, end: index === count - 1 ? size : start + chunkSize };
}

export function checkPost(p, creator) {
  if (!p || typeof p !== "object") return "Invalid request.";
  if (typeof p.title !== "string" || p.title.length > 2200) return "The caption can have at most 2200 characters.";
  if (!Number.isInteger(p.size) || p.size <= 0 || p.size > MAX_SIZE) return "The video must be smaller than 1 GB.";
  if (!["video/mp4", "video/quicktime", "video/webm"].includes(p.type)) return "Use an MP4, MOV or WebM video.";
  if (!(p.duration > 0)) return "The length of the video could not be read.";
  if (p.duration > creator.max_video_post_duration_sec)
    return `This account can post videos of up to ${creator.max_video_post_duration_sec} seconds.`;
  if (!creator.privacy_level_options?.includes(p.privacy)) return "Choose who can view this video.";
  for (const k of ["comment", "duet", "stitch"]) {
    if (p[k] && creator[`${k}_disabled`]) return `This account has turned off: ${k}.`;
  }
  if (p.commercial && !p.yourBrand && !p.brandedContent)
    return "Say whether the video promotes yourself, a third party, or both.";
  if (p.commercial && p.brandedContent && p.privacy === "SELF_ONLY") return "Branded content cannot be private.";
  if (p.consent !== true) return "Your consent is needed before the video is sent to TikTok.";
  return null;
}

export function postInfo(p) {
  return {
    title: p.title,
    privacy_level: p.privacy,
    disable_comment: !p.comment,
    disable_duet: !p.duet,
    disable_stitch: !p.stitch,
    brand_organic_toggle: Boolean(p.commercial && p.yourBrand),
    brand_content_toggle: Boolean(p.commercial && p.brandedContent),
    is_aigc: Boolean(p.aigc),
  };
}
