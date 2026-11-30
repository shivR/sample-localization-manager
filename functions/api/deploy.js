/**
 * Cloudflare Pages Function: POST /api/deploy
 * Executes the atomic localization bundle publishing workflow using Option B:
 * Pure Firebase Authentication (Zero Service Account).
 * 1. Validates bundle parameters and approved GLOBAL_UI translations
 * 2. Compiles bundle and calculates SHA-256 checksums
 * 3. Authenticates via Firebase Auth REST API (Identity Toolkit) for an ID token
 * 4. Uploads immutable bundle to Firebase Cloud Storage via REST API with ID token
 * 5. Executes read-back verification against Gate 1 SHA-256 checksum
 * 6. Atomically updates Firebase Realtime Database release manifest via REST with ID token
 */

import { getFirebaseIdToken } from "./utils/firebase-auth.js";
import {
  LOCALE_REGEX,
  VALID_ENVIRONMENTS,
  jsonResponse,
  requireFirebaseConfig,
  sha256Hex
} from "./utils/firebase-config.js";

/**
 * Updates the Realtime Database manifest for a single locale via REST API using a Firebase ID token.
 * Adheres to Section 8 of EthOS_Localization_Restricted_Firebase_Access.pdf.
 *
 * @param {Object} env - Cloudflare environment variables
 * @param {string} locale - Target locale code (e.g. "es", "fr", "th")
 * @param {Object} manifest - Locale manifest entry payload
 * @returns {Promise<Object>} Response JSON from RTDB
 */
export async function updateManifest(env, locale, manifest) {
  if (!locale || !LOCALE_REGEX.test(locale)) {
    throw new Error(`Invalid locale format: '${locale}'`);
  }

  const { databaseUrl } = requireFirebaseConfig(env);
  const token = await getFirebaseIdToken(env);
  const url = new URL(`${databaseUrl}/localization/locales/${locale}.json`);
  url.searchParams.set("auth", token);

  const response = await fetch(url.toString(), {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(manifest)
  });

  if (!response.ok) {
    let errDetail = "";
    try {
      const errJson = await response.json();
      errDetail = errJson.error || JSON.stringify(errJson);
    } catch {
      errDetail = await response.text();
    }
    throw new Error(`Manifest write failed for locale '${locale}' (HTTP ${response.status}): ${errDetail}`);
  }

  return response.json();
}

export async function onRequestPost(context) {
  const env = context.env || {};

  let config;
  try {
    config = requireFirebaseConfig(env, { requireBucket: true });
  } catch (err) {
    return jsonResponse({ success: false, error: err.message }, 500);
  }

  let body;
  try {
    body = await context.request.json();
  } catch {
    return jsonResponse({ success: false, error: "Invalid JSON request body" }, 400);
  }

  const {
    locale,
    version,
    environment = "production",
    actor = "cloudflare_dashboard",
    translations = {},
    catalog = {},
    catalog_sha256: clientCatalogSha256 = null
  } = body;

  // 1. Validation
  if (!locale || !LOCALE_REGEX.test(locale)) {
    return jsonResponse({ success: false, error: `Invalid locale format: '${locale}'` }, 400);
  }

  if (!version || !/^[0-9]+\.[0-9]+\.[0-9]+$/.test(version)) {
    return jsonResponse({
      success: false,
      error: `Invalid semantic version: '${version}'. Must be format X.Y.Z`
    }, 400);
  }

  if (!VALID_ENVIRONMENTS.includes(environment)) {
    return jsonResponse({ success: false, error: `Invalid environment: '${environment}'` }, 400);
  }

  try {
    // 2. Filter to eligible GLOBAL_UI keys & strictly APPROVED/PUBLISHED translations
    const catalogMap = catalog.keys || catalog || {};
    const eligibleKeys = Object.keys(catalogMap).filter((k) => {
      const entry = catalogMap[k];
      return !entry?.cat || entry.cat === "GLOBAL_UI";
    });
    const eligibleKeySet = new Set(eligibleKeys);
    const totalCatalogKeys = eligibleKeys.length > 0 ? eligibleKeys.length : Object.keys(translations).length;

    const stringsMap = {};
    let approvedCount = 0;

    for (const [k, v] of Object.entries(translations)) {
      if (eligibleKeySet.size > 0 && !eligibleKeySet.has(k)) continue;

      const text = typeof v === "object" ? (v.text || v.translated_text || "") : String(v);
      const status = typeof v === "object" ? (v.status || v.translation_status || "") : "APPROVED";
      if ((status === "APPROVED" || status === "PUBLISHED") && text.trim() !== "") {
        stringsMap[k] = text;
        approvedCount++;
      }
    }

    if (approvedCount === 0) {
      return jsonResponse({
        success: false,
        error: `No APPROVED GLOBAL_UI translations found for locale '${locale}'. Approve at least one string before deploying.`
      }, 400);
    }

    const coveragePercent = totalCatalogKeys > 0 ? Math.round((approvedCount / totalCatalogKeys) * 1000) / 10 : 100.0;
    const isComplete = approvedCount >= totalCatalogKeys;
    const statusStr = isComplete ? "COMPLETE" : "PARTIAL";

    // 3. Compute payload_hash & catalog SHA-256
    const sortedKeys = Object.keys(stringsMap).sort();
    const sortedPayload = {};
    for (const k of sortedKeys) {
      sortedPayload[k] = stringsMap[k];
    }
    const payloadHash = await sha256Hex(JSON.stringify(sortedPayload));
    const sourceCatalogSha256 = (clientCatalogSha256 && /^[0-9a-fA-F]{64}$/.test(clientCatalogSha256))
      ? clientCatalogSha256
      : await sha256Hex(JSON.stringify(catalog));

    // 4. Build Bundle
    const nowIso = new Date().toISOString();
    const bundleSkeleton = {
      schema_version: "1.0.0",
      bundle_id: `bundle-${locale}-v${version}`,
      locale,
      version,
      environment,
      source_catalog_version: catalog.schema_version || "1.0.0",
      source_catalog_sha256: sourceCatalogSha256,
      generated_at: nowIso,
      target_platform: "all",
      fallback_locale: "en",
      payload_hash: payloadHash,
      bundle_checksum: "0".repeat(64),
      translation_coverage: {
        total_catalog_keys: totalCatalogKeys,
        approved_keys_count: approvedCount,
        coverage_percent: coveragePercent,
        is_complete: isComplete,
        status: statusStr
      },
      approved_revision_metadata: {
        bundle_revision: 1,
        last_updated: nowIso,
        approver: actor
      },
      strings: stringsMap,
      plurals: {}
    };

    const serializedBundle = JSON.stringify(bundleSkeleton, null, 2);
    bundleSkeleton.bundle_checksum = await sha256Hex(serializedBundle);

    const finalBundleBytes = new TextEncoder().encode(JSON.stringify(bundleSkeleton, null, 2));
    const storageFileChecksum = await sha256Hex(finalBundleBytes);

    // 5. Authenticate via Firebase Auth REST API for ID token
    const idToken = await getFirebaseIdToken(env);

    // 6. Upload immutable bundle to Firebase Cloud Storage CDN via REST API
    const storageRelPath = `localization/locales/${locale}/${version}/bundle.json`;
    const firebaseStorageUploadUrl = `https://firebasestorage.googleapis.com/v0/b/${config.storageBucket}/o?uploadType=media&name=${encodeURIComponent(storageRelPath)}`;

    const uploadResp = await fetch(firebaseStorageUploadUrl, {
      method: "POST",
      headers: {
        Authorization: `Firebase ${idToken}`,
        "Content-Type": "application/json"
      },
      body: finalBundleBytes
    });

    if (!uploadResp.ok) {
      let uploadErr = "";
      try {
        const errJson = await uploadResp.json();
        uploadErr = errJson.error?.message || JSON.stringify(errJson);
      } catch {
        uploadErr = await uploadResp.text();
      }
      throw new Error(`Firebase Cloud Storage upload failed (HTTP ${uploadResp.status}): ${uploadErr}`);
    }

    // 7. Read-back verification from Cloud Storage
    const fbReadBackUrl = `https://firebasestorage.googleapis.com/v0/b/${config.storageBucket}/o/${encodeURIComponent(storageRelPath)}?alt=media`;
    const readBackResp = await fetch(fbReadBackUrl, {
      headers: { Authorization: `Firebase ${idToken}` }
    });

    if (!readBackResp.ok) {
      throw new Error(`Read-back verification from Cloud Storage failed (HTTP ${readBackResp.status})`);
    }

    const downloadedBytes = await readBackResp.arrayBuffer();
    const downloadedChecksum = await sha256Hex(downloadedBytes);

    if (downloadedChecksum !== storageFileChecksum) {
      throw new Error(
        `Gate 1 Checksum Mismatch during read-back verification! Expected: ${storageFileChecksum}, Got: ${downloadedChecksum}. Publish aborted.`
      );
    }

    // 8. Atomically update Firebase Realtime Database manifest
    const releaseId = `rel-${environment}-${locale}-${version}-${Date.now()}`;
    const manifestEntry = {
      locale,
      version,
      path: storageRelPath,
      checksum: storageFileChecksum,
      payload_hash: payloadHash,
      status: "ACTIVE",
      coverage_percent: coveragePercent,
      approved_keys_count: approvedCount,
      total_catalog_keys: totalCatalogKeys,
      published_at: nowIso,
      publisher_id: actor,
      min_client_version: "2.0.0",
      previous_version: null,
      rollback_metadata: {
        is_rollback: false,
        rolled_back_at: null,
        rolled_back_from: null,
        reason: null,
        actor: null
      }
    };

    // Ensure root /localization has required fields per database.rules.json before child updates
    const rootCheckUrl = new URL(`${config.databaseUrl}/localization/schema_version.json`);
    rootCheckUrl.searchParams.set("auth", idToken);
    const rootCheckResp = await fetch(rootCheckUrl.toString());
    const existingSchemaVersion = rootCheckResp.ok ? await rootCheckResp.json() : null;

    if (!existingSchemaVersion) {
      const initRootUrl = new URL(`${config.databaseUrl}/localization.json`);
      initRootUrl.searchParams.set("auth", idToken);
      const initResp = await fetch(initRootUrl.toString(), {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          schema_version: "1.0.0",
          environment,
          default_locale: "en",
          updated_at: nowIso,
          source_catalog_version: catalog.schema_version || "1.0.0",
          source_catalog_sha256: sourceCatalogSha256,
          locales: {
            [locale]: manifestEntry
          }
        })
      });
      if (!initResp.ok) {
        throw new Error(`Failed to initialize /localization RTDB root (HTTP ${initResp.status})`);
      }
    } else {
      await updateManifest(env, locale, manifestEntry);

      const rtdbMetaUrl = new URL(`${config.databaseUrl}/localization.json`);
      rtdbMetaUrl.searchParams.set("auth", idToken);
      await fetch(rtdbMetaUrl.toString(), {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          updated_at: nowIso,
          source_catalog_sha256: sourceCatalogSha256
        })
      });
    }

    // Update environment-scoped release manifest pointer & history ledger
    const envManifestMetaUrl = new URL(`${config.databaseUrl}/localization/releases/${environment}/manifest.json`);
    envManifestMetaUrl.searchParams.set("auth", idToken);
    await fetch(envManifestMetaUrl.toString(), {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        schema_version: "1.0.0",
        environment,
        default_locale: "en",
        updated_at: nowIso,
        source_catalog_sha256: sourceCatalogSha256
      })
    }).catch((e) => console.warn("Environment manifest metadata write omitted:", e.message));

    const envLocaleUrl = new URL(`${config.databaseUrl}/localization/releases/${environment}/manifest/locales/${locale}.json`);
    envLocaleUrl.searchParams.set("auth", idToken);
    await fetch(envLocaleUrl.toString(), {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(manifestEntry)
    }).catch((e) => console.warn("Environment locale pointer write omitted:", e.message));

    const historyUrl = new URL(`${config.databaseUrl}/localization/releases/${environment}/history/${releaseId}.json`);
    historyUrl.searchParams.set("auth", idToken);
    await fetch(historyUrl.toString(), {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        release_id: releaseId,
        locale,
        version,
        bundle_path: storageRelPath,
        checksum: storageFileChecksum,
        published_at: nowIso,
        publisher: actor,
        coverage_percent: coveragePercent
      })
    }).catch((e) => console.warn("Optional history ledger write omitted:", e.message));

    return jsonResponse({
      success: true,
      bundle_id: bundleSkeleton.bundle_id,
      locale,
      version,
      environment,
      checksum: storageFileChecksum,
      storage_path: storageRelPath,
      coverage_percent: coveragePercent,
      approved_keys: approvedCount,
      total_keys: totalCatalogKeys,
      published_at: nowIso,
      status: "ACTIVE"
    });
  } catch (err) {
    console.error("Deploy failed:", err.message);
    return jsonResponse({ success: false, error: err.message }, 500);
  }
}
