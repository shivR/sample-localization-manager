/**
 * Cloudflare Pages Function: GET /api/bundle
 * Fetches the active localization bundle for a locale from Firebase Cloud Storage
 * using the pointer stored in Firebase Realtime Database, and verifies its SHA-256 checksum.
 */

import { getFirebaseIdToken } from "./utils/firebase-auth.js";
import {
  LOCALE_REGEX,
  VALID_ENVIRONMENTS,
  jsonResponse,
  requireFirebaseConfig,
  sha256Hex
} from "./utils/firebase-config.js";

export async function onRequestGet(context) {
  const env = context.env || {};
  const url = new URL(context.request.url);
  const locale = (url.searchParams.get("locale") || "").trim();
  const targetEnv = (url.searchParams.get("env") || "production").trim();

  if (!locale || !LOCALE_REGEX.test(locale)) {
    return jsonResponse({ success: false, error: `Invalid or missing locale: '${locale}'` }, 400);
  }
  if (!VALID_ENVIRONMENTS.includes(targetEnv)) {
    return jsonResponse({ success: false, error: `Invalid environment: '${targetEnv}'` }, 400);
  }

  let config;
  try {
    config = requireFirebaseConfig(env, { requireBucket: true });
  } catch (err) {
    return jsonResponse({ success: false, error: err.message }, 500);
  }

  let token = null;
  if (env.FIREBASE_API_KEY && env.FIREBASE_PUBLISHER_EMAIL && env.FIREBASE_PUBLISHER_PASSWORD) {
    try {
      token = await getFirebaseIdToken(env);
    } catch (e) {
      console.warn("Could not acquire Firebase ID token for bundle read; attempting unauthenticated read:", e.message);
    }
  }

  try {
    // 1. Resolve locale manifest entry from RTDB (environment-scoped first, then root /localization/locales)
    const envEntryUrl = new URL(`${config.databaseUrl}/localization/releases/${targetEnv}/manifest/locales/${locale}.json`);
    if (token) envEntryUrl.searchParams.set("auth", token);

    let entry = null;
    let entrySource = null;

    const envResp = await fetch(envEntryUrl.toString(), { headers: { Accept: "application/json" } });
    if (envResp.ok) {
      const parsed = await envResp.json();
      if (parsed && parsed.path) {
        entry = parsed;
        entrySource = "environment_release";
      }
    } else if (envResp.status !== 404) {
      throw new Error(`Firebase RTDB returned HTTP ${envResp.status} reading environment manifest`);
    }

    if (!entry) {
      const rootEntryUrl = new URL(`${config.databaseUrl}/localization/locales/${locale}.json`);
      if (token) rootEntryUrl.searchParams.set("auth", token);

      const rootResp = await fetch(rootEntryUrl.toString(), { headers: { Accept: "application/json" } });
      if (rootResp.ok) {
        const parsed = await rootResp.json();
        if (parsed && parsed.path) {
          entry = parsed;
          entrySource = "root_localization";
        }
      } else if (rootResp.status !== 404) {
        throw new Error(`Firebase RTDB returned HTTP ${rootResp.status} reading root locale manifest`);
      }
    }

    if (!entry) {
      return jsonResponse({
        success: true,
        deployed: false,
        locale,
        environment: targetEnv,
        manifest: null,
        bundle: null
      });
    }

    // 2. Fetch bundle JSON from Firebase Cloud Storage
    const storageUrl = `https://firebasestorage.googleapis.com/v0/b/${config.storageBucket}/o/${encodeURIComponent(entry.path)}?alt=media`;
    const storageHeaders = token ? { Authorization: `Firebase ${token}` } : {};
    const bundleResp = await fetch(storageUrl, { headers: storageHeaders });

    if (!bundleResp.ok) {
      throw new Error(`Firebase Cloud Storage returned HTTP ${bundleResp.status} for '${entry.path}'`);
    }

    const bundleBytes = await bundleResp.arrayBuffer();

    // 3. Verify Gate 1 SHA-256 checksum against RTDB manifest pointer
    if (entry.checksum) {
      const actualChecksum = await sha256Hex(bundleBytes);
      if (actualChecksum !== entry.checksum) {
        throw new Error(
          `Checksum mismatch for '${entry.path}'! Expected ${entry.checksum}, got ${actualChecksum}`
        );
      }
    }

    const bundleText = new TextDecoder().decode(bundleBytes);
    const bundle = JSON.parse(bundleText);

    return jsonResponse({
      success: true,
      deployed: true,
      locale,
      environment: targetEnv,
      manifest_source: entrySource,
      manifest: entry,
      bundle
    });
  } catch (err) {
    return jsonResponse({
      success: false,
      error: `Failed to sync bundle from Firebase: ${err.message}`,
      locale,
      environment: targetEnv
    }, 502);
  }
}
