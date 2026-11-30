/**
 * Cloudflare Pages Function: GET /api/manifest
 * Fetches the live localization release manifest from Firebase Realtime Database.
 */

import { getFirebaseIdToken } from "./utils/firebase-auth.js";
import {
  VALID_ENVIRONMENTS,
  jsonResponse,
  requireFirebaseConfig
} from "./utils/firebase-config.js";

export async function onRequestGet(context) {
  const env = context.env || {};
  const url = new URL(context.request.url);
  const targetEnv = (url.searchParams.get("env") || "production").trim();

  if (!VALID_ENVIRONMENTS.includes(targetEnv)) {
    return jsonResponse({ success: false, error: `Invalid environment: '${targetEnv}'` }, 400);
  }

  let config;
  try {
    config = requireFirebaseConfig(env);
  } catch (err) {
    return jsonResponse({ success: false, error: err.message }, 500);
  }

  let token = null;
  if (env.FIREBASE_API_KEY && env.FIREBASE_PUBLISHER_EMAIL && env.FIREBASE_PUBLISHER_PASSWORD) {
    try {
      token = await getFirebaseIdToken(env);
    } catch (e) {
      console.warn("Could not acquire Firebase ID token for read; falling back to unauthenticated read:", e.message);
    }
  }

  const manifestUrl = new URL(`${config.databaseUrl}/localization/releases/${targetEnv}/manifest.json`);
  if (token) manifestUrl.searchParams.set("auth", token);

  try {
    const resp = await fetch(manifestUrl.toString(), {
      headers: { Accept: "application/json" }
    });

    if (!resp.ok && resp.status !== 404) {
      throw new Error(`Firebase RTDB returned HTTP ${resp.status}`);
    }

    let manifest = resp.ok ? await resp.json() : null;
    let manifestSource = manifest && manifest.locales && Object.keys(manifest.locales).length > 0
      ? "environment_release"
      : null;

    if (!manifestSource) {
      const rootUrl = new URL(`${config.databaseUrl}/localization.json`);
      if (token) rootUrl.searchParams.set("auth", token);

      const rootResp = await fetch(rootUrl.toString(), {
        headers: { Accept: "application/json" }
      });

      if (!rootResp.ok && rootResp.status !== 404) {
        throw new Error(`Firebase RTDB root read returned HTTP ${rootResp.status}`);
      }

      const rootData = rootResp.ok ? await rootResp.json() : null;
      if (rootData && rootData.locales && Object.keys(rootData.locales).length > 0) {
        manifest = {
          environment: rootData.environment || targetEnv,
          schema_version: rootData.schema_version || "1.0.0",
          source_catalog_sha256: rootData.source_catalog_sha256 || null,
          locales: rootData.locales,
          updated_at: rootData.updated_at || null
        };
        manifestSource = "root_localization";
      }
    }

    return jsonResponse({
      success: true,
      deployed: Boolean(manifestSource),
      manifest_source: manifestSource || "empty",
      environment: targetEnv,
      database_url: config.databaseUrl,
      manifest: manifestSource ? manifest : null,
      fetched_at: new Date().toISOString()
    });
  } catch (err) {
    return jsonResponse({
      success: false,
      error: `Failed to fetch manifest from Firebase: ${err.message}`,
      environment: targetEnv,
      database_url: config.databaseUrl
    }, 502);
  }
}
