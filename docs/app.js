/**
 * EthOS Dynamic Localization Dashboard Application Script
 * Loads the real Master Catalog (docs/data/catalog.json) and locale bundles (docs/data/locales/*.json),
 * synchronizes live manifest & Cloud Storage bundles with Firebase RTDB/Storage (/api/manifest, /api/bundle),
 * stores unsaved local browser edits in localStorage until deployed, and publishes via /api/deploy.
 */

const LOCAL_EDITS_STORAGE_KEY = "ethos_portal_edits_v2";
const TRANSLATE_BATCH_SIZE = 40;

let catalogMeta = null;
let catalog = {};
let repoTranslationsByLocale = {};
let firebaseBundlesByLocale = {};
let localEdits = loadLocalEdits();

let currentEnv = "production";
let currentLocale = "es";
let currentFilter = "ALL";
let currentClassification = "ALL";
let currentModule = "ALL";
let stagingCSVRows = null;

function loadLocalEdits() {
  try {
    const raw = localStorage.getItem(LOCAL_EDITS_STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      return {
        translations: parsed.translations || {},
        addedKeys: parsed.addedKeys || {},
        addedLocales: parsed.addedLocales || {}
      };
    }
  } catch (e) {
    console.warn("Failed to parse local edits from localStorage:", e);
  }
  return { translations: {}, addedKeys: {}, addedLocales: {} };
}

function saveLocalEdits() {
  localStorage.setItem(LOCAL_EDITS_STORAGE_KEY, JSON.stringify(localEdits));
  updateLocalEditsBadge();
  updateStats();
}

function getEnvLocaleKey(env = currentEnv, loc = currentLocale) {
  return `${env}::${loc}`;
}

function getLocalLocaleTranslations(loc = currentLocale, env = currentEnv) {
  return localEdits.translations[getEnvLocaleKey(env, loc)] || {};
}

function setLocalTranslation(key, entry, loc = currentLocale, env = currentEnv) {
  const bucket = getEnvLocaleKey(env, loc);
  if (!localEdits.translations[bucket]) {
    localEdits.translations[bucket] = {};
  }
  localEdits.translations[bucket][key] = entry;
  saveLocalEdits();
}

function hasAnyLocalEditsForCurrentLocale() {
  const bucket = getEnvLocaleKey(currentEnv, currentLocale);
  const transEdits = localEdits.translations[bucket];
  const hasTrans = transEdits && Object.keys(transEdits).length > 0;
  const hasKeys = Object.keys(localEdits.addedKeys).length > 0;
  const hasLocales = Object.keys(localEdits.addedLocales).length > 0;
  return Boolean(hasTrans || hasKeys || hasLocales);
}

function updateLocalEditsBadge() {
  const badge = document.getElementById("localEditsBadge");
  if (!badge) return;
  if (hasAnyLocalEditsForCurrentLocale()) {
    badge.classList.remove("hidden");
  } else {
    badge.classList.add("hidden");
  }
}

function getLanguageName(loc) {
  if (localEdits.addedLocales[loc]?.name) {
    return localEdits.addedLocales[loc].name;
  }
  const metaMatch = catalogMeta?.locales?.find((l) => l.code === loc);
  if (metaMatch?.name) {
    return metaMatch.name;
  }
  const repoBundle = repoTranslationsByLocale[loc];
  if (repoBundle?.language_name) {
    return repoBundle.language_name;
  }
  try {
    const displayNames = new Intl.DisplayNames(["en"], { type: "language" });
    return displayNames.of(loc) || loc.toUpperCase();
  } catch {
    return loc.toUpperCase();
  }
}

function getEffectiveTranslation(key, loc = currentLocale, env = currentEnv) {
  const localBucket = getLocalLocaleTranslations(loc, env);
  if (localBucket[key]) {
    return {
      ...localBucket[key],
      sourceLayer: "LOCAL_EDIT"
    };
  }

  const fbEntry = firebaseBundlesByLocale[`${env}::${loc}`];
  const fbStrings = fbEntry?.bundle?.strings;
  if (fbStrings && Object.prototype.hasOwnProperty.call(fbStrings, key)) {
    return {
      text: fbStrings[key],
      status: "APPROVED",
      sourceLayer: "FIREBASE_LIVE"
    };
  }

  const repoTrans = repoTranslationsByLocale[loc]?.translations;
  if (repoTrans && repoTrans[key]) {
    return {
      text: repoTrans[key].text || "",
      status: repoTrans[key].status || "NOT_TRANSLATED",
      translator_type: repoTrans[key].translator_type || null,
      sourceLayer: "REPO_STORE"
    };
  }

  return {
    text: "",
    status: "NOT_TRANSLATED",
    sourceLayer: "MASTER_CATALOG"
  };
}

function buildEffectiveTranslationsMap(loc = currentLocale, env = currentEnv) {
  const result = {};
  for (const key of Object.keys(catalog)) {
    result[key] = getEffectiveTranslation(key, loc, env);
  }
  return result;
}

function showSyncError(title, detail) {
  const banner = document.getElementById("syncErrorBanner");
  const titleEl = document.getElementById("syncErrorTitle");
  const detailEl = document.getElementById("syncErrorDetail");
  if (titleEl) titleEl.textContent = title;
  if (detailEl) detailEl.textContent = detail;
  if (banner) banner.classList.remove("hidden");
}

function clearSyncError() {
  const banner = document.getElementById("syncErrorBanner");
  if (banner) banner.classList.add("hidden");
}

// Non-blocking Toast Notification
function showToast(message, type = "info", duration = 3000) {
  const container = document.getElementById("toastContainer");
  if (!container) return;

  const toast = document.createElement("div");
  toast.className = "pointer-events-auto flex items-center gap-2.5 px-4 py-2.5 rounded-xl shadow-lg text-xs font-semibold text-white transition-all transform duration-300 translate-y-2 opacity-0";

  let icon = "fa-circle-info";
  if (type === "success") {
    toast.classList.add("bg-emerald-600");
    icon = "fa-circle-check";
  } else if (type === "warning") {
    toast.classList.add("bg-amber-600");
    icon = "fa-triangle-exclamation";
  } else if (type === "error") {
    toast.classList.add("bg-rose-600");
    icon = "fa-circle-xmark";
  } else {
    toast.classList.add("bg-slate-800");
  }

  toast.innerHTML = `<i class="fa-solid ${icon}"></i> <span>${escapeHtml(message)}</span>`;
  container.appendChild(toast);

  requestAnimationFrame(() => {
    toast.classList.remove("translate-y-2", "opacity-0");
  });

  setTimeout(() => {
    toast.classList.add("opacity-0", "translate-y-2");
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

function isApprovedStatus(item) {
  return Boolean(
    item &&
    (item.status === "APPROVED" || item.status === "PUBLISHED") &&
    item.text &&
    item.text.trim().length > 0
  );
}

function getScopedCatalogKeys() {
  return Object.keys(catalog).filter((key) => {
    const item = catalog[key];
    if (currentClassification !== "ALL" && item.cat !== currentClassification) return false;
    if (currentModule !== "ALL" && item.module !== currentModule) return false;
    return true;
  });
}

// Live Statistics Calculator & UI Updater
function updateStats() {
  const allMasterKeys = Object.keys(catalog);
  const globalUiKeys = allMasterKeys.filter((k) => catalog[k].cat === "GLOBAL_UI");
  const scopedKeys = getScopedCatalogKeys();

  let approved = 0;
  let needsReview = 0;
  let rejected = 0;

  scopedKeys.forEach((k) => {
    const item = getEffectiveTranslation(k);
    if (isApprovedStatus(item)) {
      approved++;
    } else if (item.status === "REJECTED") {
      rejected++;
    } else {
      needsReview++;
    }
  });

  const totalScoped = scopedKeys.length;
  const percent = totalScoped > 0 ? ((approved / totalScoped) * 100).toFixed(1) : "0.0";

  // Deploy modal coverage is always computed over eligible GLOBAL_UI keys
  let globalApproved = 0;
  globalUiKeys.forEach((k) => {
    if (isApprovedStatus(getEffectiveTranslation(k))) {
      globalApproved++;
    }
  });
  const globalTotal = globalUiKeys.length;
  const globalPercent = globalTotal > 0 ? ((globalApproved / globalTotal) * 100).toFixed(1) : "0.0";

  const totalEl = document.getElementById("totalKeysCount");
  if (totalEl) totalEl.textContent = allMasterKeys.length;

  const totalSubEl = document.getElementById("totalKeysSubtext");
  if (totalSubEl) totalSubEl.textContent = `${globalTotal} GLOBAL_UI • ${totalScoped} Shown`;

  const approvedEl = document.getElementById("approvedKeysCount");
  if (approvedEl) approvedEl.textContent = approved;

  const approvedPctEl = document.getElementById("approvedPercent");
  if (approvedPctEl) approvedPctEl.textContent = `${percent}% of ${totalScoped}`;

  const pendingEl = document.getElementById("pendingKeysCount");
  if (pendingEl) pendingEl.textContent = needsReview;

  const btnAll = document.getElementById("filterBtnALL");
  if (btnAll) btnAll.textContent = `All (${totalScoped})`;

  const btnReview = document.getElementById("filterBtnNEEDS_REVIEW");
  if (btnReview) btnReview.textContent = `Needs Review (${needsReview})`;

  const btnApproved = document.getElementById("filterBtnAPPROVED");
  if (btnApproved) btnApproved.textContent = `Approved (${approved})`;

  const btnRejected = document.getElementById("filterBtnREJECTED");
  if (btnRejected) btnRejected.textContent = `Rejected (${rejected})`;

  const tableLangHeader = document.getElementById("tableLangHeader");
  if (tableLangHeader) tableLangHeader.textContent = currentLocale;

  const deployLocaleTag = document.getElementById("deployLocaleTag");
  if (deployLocaleTag) deployLocaleTag.textContent = `${getLanguageName(currentLocale)} (${currentLocale})`;

  const deployCoverageTag = document.getElementById("deployCoverageTag");
  if (deployCoverageTag) deployCoverageTag.textContent = `${globalApproved} / ${globalTotal} (${globalPercent}%)`;
}

function syncFilterDropdowns() {
  const clsSelect = document.getElementById("classificationFilter");
  if (clsSelect && catalogMeta) {
    const counts = catalogMeta.classification_counts || {};
    const total = Object.keys(catalog).length;
    clsSelect.innerHTML = `<option value="ALL">All Classifications (${total})</option>`;
    for (const [clsName, count] of Object.entries(counts)) {
      const opt = document.createElement("option");
      opt.value = clsName;
      opt.textContent = `${clsName} (${count})`;
      if (clsName === currentClassification) opt.selected = true;
      clsSelect.appendChild(opt);
    }
  }

  const modSelect = document.getElementById("moduleFilter");
  if (modSelect) {
    const modules = new Set(catalogMeta?.modules || []);
    for (const item of Object.values(catalog)) {
      if (item.module) modules.add(item.module);
    }
    modSelect.innerHTML = `<option value="ALL">All Modules (${modules.size})</option>`;
    Array.from(modules)
      .sort()
      .forEach((mod) => {
        const opt = document.createElement("option");
        opt.value = mod;
        opt.textContent = mod;
        if (mod === currentModule) opt.selected = true;
        modSelect.appendChild(opt);
      });
  }
}

function syncLocaleDropdown() {
  const select = document.getElementById("localeSelect");
  if (!select) return;

  const localeSet = new Set();
  if (Array.isArray(catalogMeta?.locales)) {
    catalogMeta.locales.forEach((l) => localeSet.add(l.code));
  }
  if (window.liveManifest?.locales) {
    Object.keys(window.liveManifest.locales).forEach((l) => localeSet.add(l));
  }
  Object.keys(localEdits.addedLocales).forEach((l) => localeSet.add(l));

  const sortedLocales = Array.from(localeSet).sort((a, b) => {
    if (a === "en") return -1;
    if (b === "en") return 1;
    return a.localeCompare(b);
  });

  if (sortedLocales.length > 0 && !localeSet.has(currentLocale)) {
    currentLocale = sortedLocales.includes("es") ? "es" : sortedLocales[0];
  }

  select.innerHTML = "";
  sortedLocales.forEach((loc) => {
    const opt = document.createElement("option");
    opt.value = loc;
    opt.className = "bg-slate-900";
    const name = getLanguageName(loc);
    const liveEntry = window.liveManifest?.locales?.[loc];
    const verSuffix = liveEntry?.version ? ` • v${liveEntry.version}` : "";
    opt.textContent = loc === "en" ? `${name} (en) [Source]${verSuffix}` : `${name} (${loc})${verSuffix}`;
    if (loc === currentLocale) opt.selected = true;
    select.appendChild(opt);
  });
}

async function ensureRepoLocaleLoaded(loc) {
  if (repoTranslationsByLocale[loc]) return;
  const knownInCatalog = catalogMeta?.locales?.some((l) => l.code === loc);
  if (!knownInCatalog) {
    repoTranslationsByLocale[loc] = { locale: loc, translations: {} };
    return;
  }

  const resp = await fetch(`data/locales/${encodeURIComponent(loc)}.json`, { cache: "no-store" });
  if (!resp.ok) {
    throw new Error(`Failed to load locale data for '${loc}' (HTTP ${resp.status})`);
  }
  repoTranslationsByLocale[loc] = await resp.json();
}

async function fetchFirebaseBundleForLocale(loc, env = currentEnv) {
  const cacheKey = `${env}::${loc}`;
  const resp = await fetch(`/api/bundle?locale=${encodeURIComponent(loc)}&env=${encodeURIComponent(env)}`, {
    cache: "no-store"
  });
  const data = await resp.json();
  if (!resp.ok || !data.success) {
    throw new Error(data.error || `HTTP ${resp.status} fetching Firebase bundle for '${loc}'`);
  }
  firebaseBundlesByLocale[cacheKey] = data;
  return data;
}

async function switchEnvironment(env) {
  currentEnv = env;
  const headerSel = document.getElementById("envSelect");
  if (headerSel && headerSel.value !== env) headerSel.value = env;
  const modalSel = document.getElementById("deployEnvSelect");
  if (modalSel && modalSel.value !== env) modalSel.value = env;

  await syncWithFirebase(true);
}

async function switchLocale(loc) {
  if (!loc) return;
  currentLocale = loc;

  try {
    await ensureRepoLocaleLoaded(loc);
  } catch (err) {
    showSyncError(`Failed to load locale '${loc}'`, err.message);
    showToast(err.message, "error");
  }

  try {
    await fetchFirebaseBundleForLocale(loc, currentEnv);
  } catch (err) {
    showToast(`Firebase bundle sync warning: ${err.message}`, "warning");
  }

  updateLocalEditsBadge();
  updateStats();
  renderTable();
  updateLiveVersionBadge();
  showToast(`Switched view to ${getLanguageName(loc)} (${loc})`, "info", 1500);
}

function setFilter(filter) {
  currentFilter = filter;
  ["ALL", "NEEDS_REVIEW", "APPROVED", "REJECTED"].forEach((f) => {
    const btn = document.getElementById(`filterBtn${f}`);
    if (!btn) return;
    btn.className = f === filter
      ? "px-3 py-1.5 rounded-lg text-xs font-bold bg-indigo-600 text-white shadow-sm"
      : "px-3 py-1.5 rounded-lg text-xs font-semibold bg-white text-slate-600 hover:bg-slate-100 border border-slate-200";
  });
  renderTable();
}

function setClassificationFilter(cls) {
  currentClassification = cls;
  updateStats();
  renderTable();
}

function setModuleFilter(mod) {
  currentModule = mod;
  updateStats();
  renderTable();
}

function getBadgeStyle(status, hasText) {
  if ((status === "APPROVED" || status === "PUBLISHED") && hasText) {
    return { badgeClass: "badge-approved", badgeLabel: "APPROVED" };
  }
  if (status === "EXISTING_TRANSLATION") {
    return { badgeClass: "badge-existing", badgeLabel: "EXISTING" };
  }
  if (status === "NEEDS_REVIEW") {
    return { badgeClass: "badge-review", badgeLabel: "NEEDS REVIEW" };
  }
  if (status === "AI_GENERATED") {
    return { badgeClass: "badge-ai", badgeLabel: "AI DRAFT" };
  }
  if (status === "IMPORTED_DRAFT") {
    return { badgeClass: "badge-imported", badgeLabel: "MODIFIED" };
  }
  if (status === "REJECTED") {
    return { badgeClass: "badge-rejected", badgeLabel: "REJECTED" };
  }
  return { badgeClass: "badge-pending", badgeLabel: "NOT TRANSLATED" };
}

function renderTable() {
  const tbody = document.getElementById("translationsTableBody");
  if (!tbody) return;
  tbody.innerHTML = "";

  if (!catalogMeta && Object.keys(catalog).length === 0) {
    return;
  }

  const query = (document.getElementById("searchInput")?.value || "").toLowerCase().trim();
  const keys = getScopedCatalogKeys();
  const fragment = document.createDocumentFragment();
  let renderedCount = 0;

  keys.forEach((key) => {
    const catItem = catalog[key];
    const transItem = getEffectiveTranslation(key);
    const hasText = Boolean(transItem.text && transItem.text.trim().length > 0);

    // Apply Filter
    if (currentFilter === "APPROVED" && !isApprovedStatus(transItem)) return;
    if (currentFilter === "REJECTED" && transItem.status !== "REJECTED") return;
    if (currentFilter === "NEEDS_REVIEW" && (isApprovedStatus(transItem) || transItem.status === "REJECTED")) return;

    // Apply Search
    if (query) {
      const match =
        key.toLowerCase().includes(query) ||
        (catItem.source || "").toLowerCase().includes(query) ||
        (catItem.module || "").toLowerCase().includes(query) ||
        (transItem.text && transItem.text.toLowerCase().includes(query));
      if (!match) return;
    }

    renderedCount++;
    const tr = document.createElement("tr");
    tr.id = `row-${escapeBadgeId(key)}`;
    tr.className = "hover:bg-slate-50 transition border-b border-slate-100";

    const { badgeClass, badgeLabel } = getBadgeStyle(transItem.status, hasText);
    const sourceBadge = transItem.sourceLayer === "FIREBASE_LIVE"
      ? `<span class="block mt-1 text-[9px] font-bold text-indigo-600">LIVE IN FIREBASE</span>`
      : (transItem.sourceLayer === "LOCAL_EDIT"
        ? `<span class="block mt-1 text-[9px] font-bold text-amber-600">LOCAL EDIT</span>`
        : "");

    const clsBadgeColor = catItem.cat === "GLOBAL_UI"
      ? "bg-slate-100 text-slate-600 border-slate-200"
      : "bg-amber-50 text-amber-700 border-amber-200";

    tr.innerHTML = `
      <td class="py-3 px-4 align-top">
        <p class="font-mono font-bold text-slate-800 break-all">${escapeHtml(key)}</p>
        <div class="flex flex-wrap gap-1 mt-1">
          <span class="inline-block text-[10px] font-semibold px-1.5 py-0.5 rounded border ${clsBadgeColor}">${escapeHtml(catItem.cat)}</span>
          <span class="inline-block text-[10px] text-indigo-700 font-semibold bg-indigo-50 px-1.5 py-0.5 rounded border border-indigo-200">${escapeHtml(catItem.module || "Common")}</span>
        </div>
        <p class="text-[11px] text-slate-500 mt-1">${escapeHtml(catItem.desc || "")}</p>
      </td>
      <td class="py-3 px-4 align-top text-slate-700 font-medium">
        ${escapeHtml(catItem.source)}
      </td>
      <td class="py-3 px-4 align-top">
        <textarea data-key="${escapeHtml(key)}" oninput="handleTextChange(this.dataset.key, this.value)" rows="2" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-indigo-500 focus:outline-none transition">${escapeHtml(transItem.text || "")}</textarea>
      </td>
      <td class="py-3 px-3 align-top text-center">
        <span id="badge-${escapeBadgeId(key)}" class="inline-block text-[10px] font-bold px-2 py-0.5 rounded-full ${badgeClass}">${badgeLabel}</span>
        <div id="source-${escapeBadgeId(key)}">${sourceBadge}</div>
      </td>
      <td class="py-3 px-4 align-top text-right space-x-1 whitespace-nowrap">
        <button data-key="${escapeHtml(key)}" onclick="approveKey(this.dataset.key)" title="Approve" class="p-1.5 bg-emerald-50 hover:bg-emerald-100 text-emerald-600 rounded border border-emerald-200 transition">
          <i class="fa-solid fa-check"></i>
        </button>
        <button data-key="${escapeHtml(key)}" onclick="rejectKey(this.dataset.key)" title="Reject" class="p-1.5 bg-rose-50 hover:bg-rose-100 text-rose-600 rounded border border-rose-200 transition">
          <i class="fa-solid fa-xmark"></i>
        </button>
      </td>
    `;

    fragment.appendChild(tr);
  });

  if (renderedCount === 0) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td colspan="5" class="py-8 text-center text-slate-400">
        <i class="fa-solid fa-filter-circle-xmark text-2xl mb-2 text-slate-300"></i>
        <p class="text-xs font-semibold">No strings matching current filter or search query</p>
      </td>
    `;
    fragment.appendChild(tr);
  }

  tbody.appendChild(fragment);
}

function escapeHtml(text) {
  if (text === null || text === undefined) return "";
  return String(text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function escapeBadgeId(key) {
  return String(key).replace(/[^a-zA-Z0-9_-]/g, "_");
}

function filterTable() {
  const input = document.getElementById("searchInput");
  const clearBtn = document.getElementById("clearSearchBtn");
  if (clearBtn) {
    clearBtn.classList.toggle("hidden", !(input && input.value.trim().length > 0));
  }
  renderTable();
}

function clearSearch() {
  const input = document.getElementById("searchInput");
  if (input) input.value = "";
  const clearBtn = document.getElementById("clearSearchBtn");
  if (clearBtn) clearBtn.classList.add("hidden");
  renderTable();
}

function updateRowBadge(key, status, hasText = true, sourceLayer = "LOCAL_EDIT") {
  const badge = document.getElementById(`badge-${escapeBadgeId(key)}`);
  if (badge) {
    const { badgeClass, badgeLabel } = getBadgeStyle(status, hasText);
    badge.className = `inline-block text-[10px] font-bold px-2 py-0.5 rounded-full ${badgeClass}`;
    badge.textContent = badgeLabel;
  }
  const sourceEl = document.getElementById(`source-${escapeBadgeId(key)}`);
  if (sourceEl) {
    sourceEl.innerHTML = sourceLayer === "LOCAL_EDIT"
      ? `<span class="block mt-1 text-[9px] font-bold text-amber-600">LOCAL EDIT</span>`
      : "";
  }
}

function handleTextChange(key, newText) {
  setLocalTranslation(key, {
    text: newText,
    status: "IMPORTED_DRAFT"
  });
  updateRowBadge(key, "IMPORTED_DRAFT", newText.trim().length > 0, "LOCAL_EDIT");
}

function approveKey(key) {
  const current = getEffectiveTranslation(key);
  if (!current.text || !current.text.trim()) {
    showToast("Cannot approve an empty translation!", "warning");
    return;
  }
  setLocalTranslation(key, {
    text: current.text,
    status: "APPROVED"
  });
  updateRowBadge(key, "APPROVED", true, "LOCAL_EDIT");
  showToast(`Approved '${key}'`, "success", 1800);
}

function rejectKey(key) {
  const current = getEffectiveTranslation(key);
  setLocalTranslation(key, {
    text: current.text || "",
    status: "REJECTED"
  });
  updateRowBadge(key, "REJECTED", Boolean(current.text), "LOCAL_EDIT");
  showToast(`Rejected '${key}'`, "info", 1800);
}

function approveAllVisible() {
  const keys = getScopedCatalogKeys();
  const query = (document.getElementById("searchInput")?.value || "").toLowerCase().trim();
  let count = 0;

  keys.forEach((k) => {
    const catItem = catalog[k];
    const item = getEffectiveTranslation(k);
    if (currentFilter === "APPROVED" && !isApprovedStatus(item)) return;
    if (currentFilter === "REJECTED" && item.status !== "REJECTED") return;
    if (currentFilter === "NEEDS_REVIEW" && (isApprovedStatus(item) || item.status === "REJECTED")) return;
    if (query) {
      const match =
        k.toLowerCase().includes(query) ||
        (catItem.source || "").toLowerCase().includes(query) ||
        (catItem.module || "").toLowerCase().includes(query) ||
        (item.text && item.text.toLowerCase().includes(query));
      if (!match) return;
    }

    if (item.text && item.text.trim().length > 0 && !isApprovedStatus(item)) {
      setLocalTranslation(k, { text: item.text, status: "APPROVED" });
      count++;
    }
  });

  renderTable();
  updateStats();
  showToast(`Approved ${count} visible translations for ${getLanguageName(currentLocale)}!`, "success");
}

async function translateBatchWithOpenAI(textsBatch, locale, langName, localKey) {
  const resp = await fetch("/api/translate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      texts: textsBatch,
      target_locale: locale,
      language_name: langName,
      api_key: localKey || undefined
    })
  });

  const data = await resp.json();
  if (!resp.ok || !data.success) {
    throw new Error(data.error || `Translation failed with HTTP ${resp.status}`);
  }
  return data;
}

// AI Translation via Edge Function (Strict — no offline mock fallback)
async function triggerGeminiTranslation() {
  const stringsToTranslate = {};
  const langName = getLanguageName(currentLocale);
  const scopedKeys = getScopedCatalogKeys();

  for (const key of scopedKeys) {
    const item = catalog[key];
    if (item.cat !== "GLOBAL_UI") continue;
    const trans = getEffectiveTranslation(key);
    if (!isApprovedStatus(trans)) {
      stringsToTranslate[key] = item.source;
    }
  }

  let keysToTranslate = Object.keys(stringsToTranslate);
  if (keysToTranslate.length === 0) {
    const eligibleScoped = scopedKeys.filter((k) => catalog[k].cat === "GLOBAL_UI");
    if (eligibleScoped.length === 0) {
      showToast("No GLOBAL_UI strings in current filter to translate.", "warning");
      return;
    }
    const retranslate = confirm(
      `All ${eligibleScoped.length} GLOBAL_UI strings in ${langName} (${currentLocale}) are already approved.\n\nDo you want to re-translate them with OpenAI?`
    );
    if (!retranslate) return;
    for (const key of eligibleScoped) {
      stringsToTranslate[key] = catalog[key].source;
    }
    keysToTranslate = Object.keys(stringsToTranslate);
  }

  const localKey = localStorage.getItem("ethos_openai_api_key") || localStorage.getItem("ethos_gemini_api_key") || "";
  if (!localKey && !window.serverHasOpenAIKey && !window.serverHasGeminiKey) {
    showToast("Configure an OpenAI API key to run translation.", "warning");
    openGeminiKeyModal();
    return;
  }

  const aiBtn = document.getElementById("aiTranslateBtn");
  const originalHtml = aiBtn ? aiBtn.innerHTML : "";
  if (aiBtn) {
    aiBtn.disabled = true;
    aiBtn.classList.add("opacity-75");
  }

  let appliedCount = 0;
  let lastEngine = "OPENAI";

  try {
    for (let i = 0; i < keysToTranslate.length; i += TRANSLATE_BATCH_SIZE) {
      const batchKeys = keysToTranslate.slice(i, i + TRANSLATE_BATCH_SIZE);
      const batchPayload = {};
      batchKeys.forEach((k) => {
        batchPayload[k] = stringsToTranslate[k];
      });

      if (aiBtn) {
        const end = Math.min(i + TRANSLATE_BATCH_SIZE, keysToTranslate.length);
        aiBtn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Translating ${i + 1}-${end} of ${keysToTranslate.length}...`;
      }

      const data = await translateBatchWithOpenAI(batchPayload, currentLocale, langName, localKey);
      lastEngine = data.engine ? data.engine.replace(/_/g, " ").toUpperCase() : "OPENAI";

      for (const [key, res] of Object.entries(data.translations || {})) {
        setLocalTranslation(key, {
          text: res.text,
          status: "AI_GENERATED",
          type: res.type || lastEngine
        });
        appliedCount++;
      }
    }

    renderTable();
    updateStats();
    showToast(`Translated ${appliedCount} strings using ${lastEngine}!`, "success");
  } catch (err) {
    console.error("Translation error:", err);
    showToast(`Translation error: ${err.message}`, "error", 5000);
  } finally {
    if (aiBtn) {
      aiBtn.disabled = false;
      aiBtn.innerHTML = originalHtml;
      aiBtn.classList.remove("opacity-75");
    }
  }
}

// CSV Export
function exportCSV() {
  const transMap = buildEffectiveTranslationsMap();
  let csvContent = `key,source_english,translation_${currentLocale},description,classification,module,status\n`;

  for (const [k, item] of Object.entries(catalog)) {
    const tr = transMap[k] || { text: "", status: "NOT_TRANSLATED" };
    const safeSource = `"${(item.source || "").replace(/"/g, '""')}"`;
    const safeTrans = `"${(tr.text || "").replace(/"/g, '""')}"`;
    const safeDesc = `"${(item.desc || "").replace(/"/g, '""')}"`;
    csvContent += `${k},${safeSource},${safeTrans},${safeDesc},${item.cat || "GLOBAL_UI"},${item.module || "Common"},${tr.status}\n`;
  }

  const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `${currentLocale}_translations_${Date.now()}.csv`;
  a.click();
  URL.revokeObjectURL(url);
  showToast(`Exported ${currentLocale} (${Object.keys(catalog).length} keys) to CSV`, "info");
}

// CSV Import with Breaking-Change Detection
function handleCSVUpload(event) {
  const file = event.target.files[0];
  if (!file) return;

  const reader = new FileReader();
  reader.onload = function (e) {
    parseAndValidateCSV(e.target.result);
  };
  reader.readAsText(file);
}

function parseAndValidateCSV(csvText) {
  const lines = csvText.split(/\r?\n/).filter((l) => l.trim().length > 0);
  if (lines.length < 2) {
    showToast("CSV file is empty or missing headers!", "error");
    return;
  }

  const headers = parseCSVRow(lines[0]).map((h) => h.trim().toLowerCase());
  let transIndex = headers.findIndex((h) => h.startsWith("translation") || h === "target");
  if (transIndex === -1) transIndex = 2;
  const statusIndex = headers.indexOf("status");

  const importedMap = {};
  for (let i = 1; i < lines.length; i++) {
    const row = parseCSVRow(lines[i]);
    const key = (row[0] || "").trim();
    if (key) {
      importedMap[key] = {
        text: (row[transIndex] || "").trim(),
        status: ((statusIndex !== -1 ? row[statusIndex] : row[5]) || "IMPORTED_DRAFT").trim()
      };
    }
  }

  const catalogKeys = Object.keys(catalog);
  const missingKeys = catalogKeys.filter((k) => !(k in importedMap));

  if (missingKeys.length > 0) {
    stagingCSVRows = importedMap;
    const countEl = document.getElementById("missingKeysCount");
    if (countEl) countEl.textContent = missingKeys.length;
    const listEl = document.getElementById("missingKeysList");
    if (listEl) {
      listEl.innerHTML = "";
      missingKeys.slice(0, 100).forEach((k) => {
        const p = document.createElement("div");
        p.className = "text-rose-700 flex items-center gap-1.5";
        p.innerHTML = `<i class="fa-solid fa-circle-xmark text-rose-500"></i> ${escapeHtml(k)}`;
        listEl.appendChild(p);
      });
      if (missingKeys.length > 100) {
        const more = document.createElement("div");
        more.className = "text-slate-500 italic";
        more.textContent = `...and ${missingKeys.length - 100} more keys.`;
        listEl.appendChild(more);
      }
    }
    document.getElementById("missingKeysModal")?.classList.remove("hidden");
  } else {
    applyImportedTranslations(importedMap);
  }
}

function parseCSVRow(rowText) {
  const result = [];
  let current = "";
  let inQuotes = false;
  for (let i = 0; i < rowText.length; i++) {
    const char = rowText[i];
    if (char === '"') {
      if (inQuotes && rowText[i + 1] === '"') {
        current += '"';
        i++;
      } else {
        inQuotes = !inQuotes;
      }
    } else if (char === "," && !inQuotes) {
      result.push(current);
      current = "";
    } else {
      current += char;
    }
  }
  result.push(current);
  return result;
}

function cancelCSVImport() {
  stagingCSVRows = null;
  document.getElementById("missingKeysModal")?.classList.add("hidden");
  const fileInput = document.getElementById("csvFileInput");
  if (fileInput) fileInput.value = "";
}

function confirmCSVImportOverride() {
  if (stagingCSVRows) {
    applyImportedTranslations(stagingCSVRows);
  }
  document.getElementById("missingKeysModal")?.classList.add("hidden");
}

function applyImportedTranslations(importedMap) {
  let count = 0;
  for (const [k, val] of Object.entries(importedMap)) {
    if (val.text && catalog[k]) {
      setLocalTranslation(k, {
        text: val.text,
        status: val.status === "APPROVED" ? "APPROVED" : "IMPORTED_DRAFT"
      });
      count++;
    }
  }

  renderTable();
  updateStats();
  showToast(`Imported ${count} translations from CSV into local workspace!`, "success");
}

// Add New Language
function openNewLanguageModal() {
  const nameEl = document.getElementById("newLangName");
  const codeEl = document.getElementById("newLangCode");
  if (nameEl) nameEl.value = "";
  if (codeEl) codeEl.value = "";
  const chk = document.getElementById("autoTranslateNewLang");
  if (chk) chk.checked = false;
  document.getElementById("newLanguageModal")?.classList.remove("hidden");
  if (nameEl) nameEl.focus();
}

function closeNewLanguageModal() {
  document.getElementById("newLanguageModal")?.classList.add("hidden");
}

async function handleCreateNewLanguage(event) {
  event.preventDefault();
  const name = document.getElementById("newLangName")?.value.trim();
  const code = document.getElementById("newLangCode")?.value.trim();
  const autoTranslate = document.getElementById("autoTranslateNewLang")?.checked;

  if (!code || !name) return;

  const existing =
    catalogMeta?.locales?.some((l) => l.code === code) ||
    Boolean(window.liveManifest?.locales?.[code]) ||
    Boolean(localEdits.addedLocales[code]);

  if (existing) {
    showToast(`Locale '${code}' (${name}) already exists!`, "warning");
    return;
  }

  localEdits.addedLocales[code] = { code, name };
  saveLocalEdits();

  currentLocale = code;
  repoTranslationsByLocale[code] = { locale: code, language_name: name, translations: {} };

  syncLocaleDropdown();
  closeNewLanguageModal();
  updateStats();
  renderTable();
  updateLiveVersionBadge();

  showToast(`Created language '${name} (${code})'`, "success");
  if (autoTranslate) {
    await triggerGeminiTranslation();
  }
}

// Add New String
function openAddKeyModal() {
  document.getElementById("addKeyModal")?.classList.remove("hidden");
  document.getElementById("newKeyName")?.focus();
}

function closeAddKeyModal() {
  document.getElementById("addKeyModal")?.classList.add("hidden");
}

function handleAddNewKey(event) {
  event.preventDefault();
  const key = document.getElementById("newKeyName")?.value.trim();
  const english = document.getElementById("newKeyEnglish")?.value.trim();
  const desc = document.getElementById("newKeyDesc")?.value.trim();
  const mod = document.getElementById("newKeyModule")?.value.trim() || "Common";
  const cls = document.getElementById("newKeyClassification")?.value || "GLOBAL_UI";

  if (!key || !english) return;

  if (catalog[key]) {
    showToast(`Key '${key}' already exists in catalog!`, "warning");
    return;
  }

  const newEntry = {
    source: english,
    cat: cls,
    module: mod,
    desc: desc || ""
  };

  localEdits.addedKeys[key] = newEntry;
  catalog[key] = newEntry;
  setLocalTranslation(key, { text: english, status: "APPROVED" }, "en", currentEnv);

  saveLocalEdits();
  syncFilterDropdowns();
  closeAddKeyModal();
  renderTable();
  updateStats();
  showToast(`Added key '${key}' to local workspace`, "success");
}

// Discard browser edits & reload from Master Catalog + Firebase DB
async function reloadFromMasterAndFirebase() {
  const confirmed = confirm(
    "Discard all unsaved local browser edits and reload directly from the Master Catalog & Firebase DB?"
  );
  if (!confirmed) return;

  localStorage.removeItem(LOCAL_EDITS_STORAGE_KEY);
  localEdits = { translations: {}, addedKeys: {}, addedLocales: {} };
  repoTranslationsByLocale = {};
  firebaseBundlesByLocale = {};

  await initializePortal(true);
  showToast("Reloaded directly from Master Catalog & Firebase DB", "info");
}

// Deploy to Firebase
function openDeployModal() {
  const currentVer = window.liveManifest?.locales?.[currentLocale]?.version || null;

  const currentVerEl = document.getElementById("deployCurrentVersionTag");
  if (currentVerEl) currentVerEl.textContent = currentVer ? `v${currentVer}` : "Not Deployed";

  const baseVer = currentVer || "0.0.0";
  const parts = baseVer.split(".").map((n) => parseInt(n, 10) || 0);
  const patchVer = `${parts[0]}.${parts[1]}.${parts[2] + 1}`;
  const minorVer = `${parts[0]}.${parts[1] + 1}.0`;
  const majorVer = `${parts[0] + 1}.0.0`;

  const verSelect = document.getElementById("deployVersionSelect");
  if (verSelect) {
    if (!currentVer) {
      verSelect.innerHTML = `
        <option value="1.0.0" selected>v1.0.0 (Initial Release)</option>
        <option value="1.1.0">v1.1.0 (Minor)</option>
      `;
    } else {
      verSelect.innerHTML = `
        <option value="${patchVer}">v${patchVer} (Patch - Text Revision)</option>
        <option value="${minorVer}" selected>v${minorVer} (Minor - New Strings Added)</option>
        <option value="${majorVer}">v${majorVer} (Major - Catalog Restructure)</option>
      `;
    }
  }

  const deployEnvSel = document.getElementById("deployEnvSelect");
  if (deployEnvSel) deployEnvSel.value = currentEnv;

  const progressBox = document.getElementById("deployProgressBox");
  if (progressBox) progressBox.classList.add("hidden");

  const executeBtn = document.getElementById("executeDeployBtn");
  if (executeBtn) {
    executeBtn.disabled = false;
    executeBtn.innerHTML = '<i class="fa-solid fa-paper-plane"></i> Deploy Now';
  }
  const cancelBtn = document.getElementById("cancelDeployBtn");
  if (cancelBtn) {
    cancelBtn.disabled = false;
    cancelBtn.textContent = "Cancel";
  }

  updateStats();
  document.getElementById("deployModal")?.classList.remove("hidden");
}

function closeDeployModal() {
  document.getElementById("deployModal")?.classList.add("hidden");
}

async function executeDeploy() {
  const env = document.getElementById("deployEnvSelect")?.value || currentEnv;
  const version = document.getElementById("deployVersionSelect")?.value || "1.0.0";

  const progressBox = document.getElementById("deployProgressBox");
  const statusTitle = document.getElementById("deployStatusTitle");
  const statusDetails = document.getElementById("deployStatusDetails");
  const spinner = document.getElementById("deploySpinner");
  const executeBtn = document.getElementById("executeDeployBtn");
  const cancelBtn = document.getElementById("cancelDeployBtn");

  if (progressBox) {
    progressBox.classList.remove("hidden");
    progressBox.className = "mb-4 p-3 rounded-lg border border-indigo-200 bg-indigo-50/50 text-xs space-y-2";
  }
  if (statusTitle) statusTitle.textContent = `Publishing ${currentLocale.toUpperCase()} v${version} to Firebase...`;
  if (statusDetails) statusDetails.textContent = "Compiling GLOBAL_UI bundle & calculating SHA-256 checksum...";
  if (spinner) spinner.className = "fa-solid fa-circle-notch fa-spin text-indigo-600";
  if (executeBtn) executeBtn.disabled = true;
  if (cancelBtn) cancelBtn.disabled = true;

  const effectiveTranslations = buildEffectiveTranslationsMap(currentLocale, env);

  const payload = {
    locale: currentLocale,
    version,
    environment: env,
    actor: "cloudflare_dashboard",
    translations: effectiveTranslations,
    catalog,
    catalog_sha256: catalogMeta?.catalog_sha256 || null
  };

  try {
    const resp = await fetch("/api/deploy", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const data = await resp.json();
    if (!resp.ok || !data.success) {
      throw new Error(data.error || `Deployment failed with HTTP ${resp.status}`);
    }

    // Clear deployed local translation edits for this env/locale now that Firebase is updated
    delete localEdits.translations[getEnvLocaleKey(env, currentLocale)];
    saveLocalEdits();

    if (progressBox) progressBox.className = "mb-4 p-3 rounded-lg border border-emerald-300 bg-emerald-50 text-xs space-y-2";
    if (statusTitle) statusTitle.innerHTML = `<span class="text-emerald-700 font-bold">Successfully Deployed v${escapeHtml(data.version)}!</span>`;
    if (spinner) spinner.className = "fa-solid fa-check text-emerald-600 text-base";
    if (statusDetails) {
      statusDetails.innerHTML = `
        <div class="space-y-1.5 text-[11px] text-emerald-900 mt-1">
          <p><strong>Cloud Storage:</strong> <code class="bg-white/90 px-1 py-0.5 rounded border border-emerald-200 font-mono">${escapeHtml(data.storage_path)}</code></p>
          <p><strong>Gate 1 Checksum:</strong> <code class="bg-white/90 px-1 py-0.5 rounded border border-emerald-200 font-mono">${escapeHtml(data.checksum.substring(0, 16))}...</code></p>
          <p><strong>Realtime Database:</strong> Updated manifest pointer at <code class="bg-white/90 px-1 py-0.5 rounded border border-emerald-200 font-mono">/localization/locales/${escapeHtml(data.locale)}</code></p>
        </div>
      `;
    }

    if (cancelBtn) {
      cancelBtn.disabled = false;
      cancelBtn.textContent = "Done";
    }

    showToast(`Deployed ${getLanguageName(currentLocale)} v${data.version} to Firebase!`, "success", 4000);
    setTimeout(() => syncWithFirebase(false), 600);
  } catch (err) {
    if (progressBox) progressBox.className = "mb-4 p-3 rounded-lg border border-rose-300 bg-rose-50 text-xs space-y-2";
    if (statusTitle) statusTitle.innerHTML = `<span class="text-rose-700 font-bold">Deployment Error</span>`;
    if (spinner) spinner.className = "fa-solid fa-triangle-exclamation text-rose-600 text-base";
    if (statusDetails) {
      statusDetails.innerHTML = `<p class="text-rose-800 font-medium">${escapeHtml(err.message)}</p>`;
    }
    if (executeBtn) executeBtn.disabled = false;
    if (cancelBtn) cancelBtn.disabled = false;
    showToast(`Deploy error: ${err.message}`, "error", 4000);
  }
}

function updateLiveVersionBadge() {
  const liveEntry = window.liveManifest?.locales?.[currentLocale];
  const verTag = document.getElementById("activeVersionTag");
  const verSub = document.getElementById("activeVersionSubtext");
  const curVerTag = document.getElementById("deployCurrentVersionTag");

  if (liveEntry?.version) {
    if (verTag) verTag.textContent = `v${liveEntry.version}`;
    if (verSub) verSub.textContent = `${currentEnv} • ${liveEntry.coverage_percent ?? 0}% Live`;
    if (curVerTag) curVerTag.textContent = `v${liveEntry.version}`;
  } else {
    if (verTag) verTag.textContent = "Not Deployed";
    if (verSub) verSub.textContent = `${currentEnv} • Not in RTDB`;
    if (curVerTag) curVerTag.textContent = "Not Deployed";
  }
}

// Synchronize Manifest + Live Active Bundle from Firebase RTDB & Storage
async function syncWithFirebase(userInitiated = false) {
  const dot = document.getElementById("firebaseStatusDot");
  const text = document.getElementById("firebaseStatusText");

  if (dot) dot.className = "fa-solid fa-circle text-[8px] text-amber-400 animate-pulse";
  if (text) text.textContent = "Syncing Firebase...";

  try {
    const resp = await fetch(`/api/manifest?env=${encodeURIComponent(currentEnv)}`, { cache: "no-store" });
    const data = await resp.json();
    if (!resp.ok || !data.success) {
      throw new Error(data.error || `Manifest API returned HTTP ${resp.status}`);
    }

    clearSyncError();
    window.liveManifest = data.manifest || { environment: currentEnv, locales: {} };

    if (data.deployed && data.manifest) {
      if (dot) dot.className = "fa-solid fa-circle text-[8px] text-emerald-400 animate-pulse";
      if (text) text.textContent = `RTDB Live (${currentEnv})`;
    } else {
      if (dot) dot.className = "fa-solid fa-circle text-[8px] text-amber-400";
      if (text) text.textContent = `RTDB Empty (${currentEnv})`;
    }

    syncLocaleDropdown();

    // Pull live Storage bundle for the active locale if deployed in RTDB
    await fetchFirebaseBundleForLocale(currentLocale, currentEnv);

    updateLiveVersionBadge();
    updateStats();
    renderTable();

    if (userInitiated) {
      showToast(`Synchronized with Firebase (${currentEnv})!`, "success", 2000);
    }
  } catch (err) {
    window.liveManifest = null;
    if (dot) dot.className = "fa-solid fa-circle text-[8px] text-rose-500";
    if (text) text.textContent = "Firebase Error";
    updateLiveVersionBadge();
    showSyncError("Firebase Synchronization Failed", err.message);
    if (userInitiated) {
      showToast(`Firebase sync failed: ${err.message}`, "error", 4000);
    }
  }

  try {
    const healthResp = await fetch("/api/health", { cache: "no-store" });
    if (healthResp.ok) {
      const healthData = await healthResp.json();
      window.serverHasOpenAIKey = Boolean(healthData.config?.has_openai_key);
      window.serverHasGeminiKey = Boolean(healthData.config?.has_gemini_key);
    }
  } catch {
    // ignore health check error
  }

  updateGeminiPill();
}

// OpenAI API Key Management
function updateGeminiPill() {
  const dot = document.getElementById("geminiStatusDot");
  const text = document.getElementById("geminiStatusText");
  const localKey = localStorage.getItem("ethos_openai_api_key") || localStorage.getItem("ethos_gemini_api_key");

  if (window.serverHasOpenAIKey || window.serverHasGeminiKey) {
    if (dot) dot.className = "fa-solid fa-sparkles text-[9px] text-emerald-400";
    if (text) text.textContent = "OpenAI Cloud";
  } else if (localKey) {
    if (dot) dot.className = "fa-solid fa-sparkles text-[9px] text-emerald-400";
    if (text) text.textContent = "OpenAI Active";
  } else {
    if (dot) dot.className = "fa-solid fa-sparkles text-[9px] text-amber-400";
    if (text) text.textContent = "OpenAI Key";
  }
}

function openGeminiKeyModal() {
  const modal = document.getElementById("geminiKeyModal");
  const input = document.getElementById("geminiApiKeyInput");
  if (input) {
    input.value = localStorage.getItem("ethos_openai_api_key") || localStorage.getItem("ethos_gemini_api_key") || "";
  }
  if (modal) modal.classList.remove("hidden");
  if (input) input.focus();
}

function closeGeminiKeyModal() {
  document.getElementById("geminiKeyModal")?.classList.add("hidden");
}

function saveGeminiKey() {
  const input = document.getElementById("geminiApiKeyInput");
  const key = input ? input.value.trim() : "";
  if (key) {
    localStorage.setItem("ethos_openai_api_key", key);
    showToast("OpenAI API Key saved in browser!", "success");
  } else {
    localStorage.removeItem("ethos_openai_api_key");
    localStorage.removeItem("ethos_gemini_api_key");
    showToast("OpenAI API Key removed", "info");
  }
  closeGeminiKeyModal();
  updateGeminiPill();
}

function clearGeminiKey() {
  localStorage.removeItem("ethos_openai_api_key");
  localStorage.removeItem("ethos_gemini_api_key");
  const input = document.getElementById("geminiApiKeyInput");
  if (input) input.value = "";
  showToast("OpenAI API Key removed from browser", "info");
  closeGeminiKeyModal();
  updateGeminiPill();
}

// Bootstrap portal from real Master Catalog + Repo Store + Firebase DB
async function initializePortal(userInitiated = false) {
  try {
    const resp = await fetch("data/catalog.json", { cache: "no-store" });
    if (!resp.ok) {
      throw new Error(`Failed to load data/catalog.json (HTTP ${resp.status}). Run 'npm run build'.`);
    }
    catalogMeta = await resp.json();
    catalog = { ...(catalogMeta.keys || {}), ...localEdits.addedKeys };

    syncLocaleDropdown();
    syncFilterDropdowns();
    await ensureRepoLocaleLoaded(currentLocale);

    updateLocalEditsBadge();
    updateStats();
    renderTable();

    await syncWithFirebase(userInitiated);
  } catch (err) {
    console.error("Portal initialization failed:", err);
    showSyncError("Failed to Load Master Catalog", err.message);
    const tbody = document.getElementById("translationsTableBody");
    if (tbody) {
      tbody.innerHTML = `
        <tr>
          <td colspan="5" class="py-10 text-center text-rose-600">
            <i class="fa-solid fa-circle-xmark text-2xl mb-2"></i>
            <p class="text-xs font-bold">Could not load real Master Catalog</p>
            <p class="text-[11px] text-rose-500 mt-1">${escapeHtml(err.message)}</p>
          </td>
        </tr>
      `;
    }
  }
}

document.addEventListener("DOMContentLoaded", () => {
  initializePortal(false);
});
