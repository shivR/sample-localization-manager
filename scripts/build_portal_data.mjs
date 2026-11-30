#!/usr/bin/env node
/**
 * Build-time Portal Data Generator for EthOS Localization Manager.
 * Compiles the canonical master catalog (catalog/master-catalog.json),
 * content classifications (reports/content-classification-audit.json),
 * and translation-store locale bundles (translation-store/locales/*\/bundle.json)
 * into lightweight static JSON assets under docs/data/ for Cloudflare Pages.
 */

import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, "..");

const MASTER_CATALOG_PATH = path.join(REPO_ROOT, "catalog", "master-catalog.json");
const CLASSIFICATION_AUDIT_PATH = path.join(REPO_ROOT, "reports", "content-classification-audit.json");
const LOCALES_SOURCE_DIR = path.join(REPO_ROOT, "translation-store", "locales");
const OUTPUT_DIR = path.join(REPO_ROOT, "docs", "data");
const OUTPUT_LOCALES_DIR = path.join(OUTPUT_DIR, "locales");

function readJsonStrict(filePath) {
  if (!fs.existsSync(filePath)) {
    throw new Error(`Required source file not found: ${filePath}`);
  }
  const raw = fs.readFileSync(filePath, "utf8");
  return { raw, data: JSON.parse(raw) };
}

export function buildPortalData() {
  const { raw: catalogRaw, data: masterCatalog } = readJsonStrict(MASTER_CATALOG_PATH);
  const { data: classificationAudit } = readJsonStrict(CLASSIFICATION_AUDIT_PATH);

  if (!Array.isArray(masterCatalog.keys) || masterCatalog.keys.length === 0) {
    throw new Error("Master catalog contains no keys.");
  }

  const catalogSha256 = crypto.createHash("sha256").update(catalogRaw, "utf8").digest("hex");

  // Map semantic_key -> classification (GLOBAL_UI, RESEARCHER_CONTENT, RUNTIME_PARAMETER, TECHNICAL)
  const classificationByKey = new Map();
  const classificationCounts = {};
  const classifications = classificationAudit.classifications || {};
  for (const [clsName, items] of Object.entries(classifications)) {
    if (!Array.isArray(items)) continue;
    classificationCounts[clsName] = items.length;
    for (const item of items) {
      if (item?.semantic_key) {
        classificationByKey.set(item.semantic_key, clsName);
      }
    }
  }

  // Build keys map & module list from all 606 master catalog keys
  const keysMap = {};
  const modulesSet = new Set();

  for (const entry of masterCatalog.keys) {
    const key = entry.semantic_key;
    if (!key) continue;

    const classification = classificationByKey.get(key) || entry.classification || "GLOBAL_UI";
    const mod = entry.module || "Common";
    modulesSet.add(mod);

    keysMap[key] = {
      source: entry.default_text ?? "",
      cat: classification,
      module: mod,
      desc: entry.description ?? "",
      source_hash: entry.source_hash ?? "",
      placeholders: Array.isArray(entry.placeholders) ? entry.placeholders : []
    };
  }

  // Discover all locales in translation-store/locales/*/bundle.json
  if (!fs.existsSync(LOCALES_SOURCE_DIR)) {
    throw new Error(`Translation store locales directory not found: ${LOCALES_SOURCE_DIR}`);
  }

  const localeDirs = fs
    .readdirSync(LOCALES_SOURCE_DIR, { withFileTypes: true })
    .filter((d) => d.isDirectory())
    .map((d) => d.name)
    .sort((a, b) => {
      if (a === "en") return -1;
      if (b === "en") return 1;
      return a.localeCompare(b);
    });

  if (localeDirs.length === 0) {
    throw new Error(`No locale directories found in ${LOCALES_SOURCE_DIR}`);
  }

  fs.rmSync(OUTPUT_DIR, { recursive: true, force: true });
  fs.mkdirSync(OUTPUT_LOCALES_DIR, { recursive: true });

  const localesSummary = [];

  for (const loc of localeDirs) {
    const bundlePath = path.join(LOCALES_SOURCE_DIR, loc, "bundle.json");
    if (!fs.existsSync(bundlePath)) continue;

    const { data: bundle } = readJsonStrict(bundlePath);
    const srcTranslations = bundle.translations || {};
    const outTranslations = {};

    for (const [k, rec] of Object.entries(srcTranslations)) {
      outTranslations[k] = {
        text: rec.translated_text ?? "",
        status: rec.translation_status || "NOT_TRANSLATED",
        translator_type: rec.translator_type || null,
        source_hash: rec.source_hash || null,
        last_updated: rec.last_updated || null
      };
    }

    const localeOut = {
      locale: bundle.locale || loc,
      language_name: bundle.language_name || loc.toUpperCase(),
      native_language_name: bundle.native_language_name || bundle.language_name || loc,
      bundle_version: bundle.bundle_version || "1.0.0",
      generated_at: bundle.generated_at || null,
      translations: outTranslations
    };

    fs.writeFileSync(
      path.join(OUTPUT_LOCALES_DIR, `${loc}.json`),
      JSON.stringify(localeOut),
      "utf8"
    );

    localesSummary.push({
      code: localeOut.locale,
      name: localeOut.language_name,
      native_name: localeOut.native_language_name,
      bundle_version: localeOut.bundle_version
    });
  }

  const catalogOut = {
    schema_version: masterCatalog.schema_version || "1.0.0",
    generated_at: masterCatalog.generated_at || new Date().toISOString(),
    catalog_sha256: catalogSha256,
    total_keys: Object.keys(keysMap).length,
    eligible_global_ui_keys: classificationCounts.GLOBAL_UI || 0,
    classification_counts: classificationCounts,
    modules: Array.from(modulesSet).sort(),
    locales: localesSummary,
    keys: keysMap
  };

  fs.writeFileSync(
    path.join(OUTPUT_DIR, "catalog.json"),
    JSON.stringify(catalogOut),
    "utf8"
  );

  return {
    totalKeys: catalogOut.total_keys,
    globalUiKeys: catalogOut.eligible_global_ui_keys,
    localesCount: localesSummary.length
  };
}

if (process.argv[1] && path.resolve(process.argv[1]) === __filename) {
  const stats = buildPortalData();
  console.log(
    `[build_portal_data] Generated docs/data/catalog.json (${stats.totalKeys} master keys, ` +
    `${stats.globalUiKeys} GLOBAL_UI) and ${stats.localesCount} locale files.`
  );
}
