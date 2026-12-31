// Encrypts small JSON values (AES-256-GCM) so they can be handed to the browser.
const enc = new TextEncoder();
const b64 = (u8) => btoa(String.fromCharCode(...u8)).replaceAll("+", "-").replaceAll("/", "_").replaceAll("=", "");
const unb64 = (s) => Uint8Array.from(atob(s.replaceAll("-", "+").replaceAll("_", "/")), (c) => c.charCodeAt(0));

async function key(secret) {
  if (!secret || secret.length < 32) throw new Error("SESSION_SECRET must have at least 32 characters");
  const hash = await crypto.subtle.digest("SHA-256", enc.encode(secret));
  return crypto.subtle.importKey("raw", hash, "AES-GCM", false, ["encrypt", "decrypt"]);
}

// `kind` is authenticated, so an upload ticket can never be used as a session.
export async function seal(secret, kind, value, ttlSeconds) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const plain = enc.encode(JSON.stringify({ exp: Date.now() + ttlSeconds * 1000, value }));
  const data = await crypto.subtle.encrypt({ name: "AES-GCM", iv, additionalData: enc.encode(kind) }, await key(secret), plain);
  return `${b64(iv)}.${b64(new Uint8Array(data))}`;
}

export async function open(secret, kind, sealed) {
  const k = await key(secret);
  try {
    const [iv, data] = sealed.split(".").map(unb64);
    const plain = await crypto.subtle.decrypt({ name: "AES-GCM", iv, additionalData: enc.encode(kind) }, k, data);
    const { exp, value } = JSON.parse(new TextDecoder().decode(plain));
    return exp > Date.now() ? value : null;
  } catch {
    return null;
  }
}
