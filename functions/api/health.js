/**
 * Cloudflare Pages Function: GET /api/health
 * Returns environment health status and configuration availability.
 */

import { jsonResponse } from "./utils/firebase-config.js";

export async function onRequestGet(context) {
  const env = context.env || {};

  const databaseUrl = env.FIREBASE_DATABASE_URL?.trim() || null;
  const storageBucket = env.FIREBASE_STORAGE_BUCKET?.trim() || null;
  const hasOpenAI = Boolean(env.OPENAI_API_KEY);
  const hasGemini = Boolean(env.GEMINI_API_KEY);

  const hasFirebaseAuth = Boolean(
    env.FIREBASE_API_KEY &&
    env.FIREBASE_PUBLISHER_EMAIL &&
    env.FIREBASE_PUBLISHER_PASSWORD
  );

  const hasFirebaseConfig = Boolean(databaseUrl && storageBucket);

  const status = {
    status: "ok",
    runtime: "cloudflare_pages",
    version: "v2.2.0-master-catalog-sync",
    timestamp: new Date().toISOString(),
    config: {
      auth_mode: "pure_firebase_id_token",
      has_firebase_config: hasFirebaseConfig,
      has_firebase_auth: hasFirebaseAuth,
      publisher_email: env.FIREBASE_PUBLISHER_EMAIL || null,
      has_service_account: false,
      database_url: databaseUrl,
      storage_bucket: storageBucket,
      has_openai_key: hasOpenAI,
      has_gemini_key: hasGemini
    }
  };

  return jsonResponse(status);
}
