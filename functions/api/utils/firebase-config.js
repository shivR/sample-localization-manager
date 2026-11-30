/**
 * Shared Firebase configuration & crypto helpers for Cloudflare Pages Functions.
 */

export const VALID_ENVIRONMENTS = ["development", "staging", "production"];
export const LOCALE_REGEX = /^[a-z]{2}(-[A-Z]{2}|-[A-Za-z0-9]+)?$/;

export function jsonResponse(payload, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(payload, null, 2), {
    status,
    headers: {
      "Content-Type": "application/json",
      "Cache-Control": "no-store, no-cache, must-revalidate",
      ...extraHeaders
    }
  });
}

export function requireFirebaseConfig(env, { requireBucket = false } = {}) {
  const databaseUrl = env?.FIREBASE_DATABASE_URL?.trim();
  const storageBucket = env?.FIREBASE_STORAGE_BUCKET?.trim();

  if (!databaseUrl) {
    throw new Error("FIREBASE_DATABASE_URL is not configured in environment variables.");
  }
  if (requireBucket && !storageBucket) {
    throw new Error("FIREBASE_STORAGE_BUCKET is not configured in environment variables.");
  }

  return {
    databaseUrl: databaseUrl.replace(/\/+$/, ""),
    storageBucket: storageBucket || null
  };
}

export async function sha256Hex(bufferOrString) {
  const data = typeof bufferOrString === "string"
    ? new TextEncoder().encode(bufferOrString)
    : bufferOrString;
  const hashBuffer = await crypto.subtle.digest("SHA-256", data);
  const hashArray = Array.from(new Uint8Array(hashBuffer));
  return hashArray.map((b) => b.toString(16).padStart(2, "0")).join("");
}
