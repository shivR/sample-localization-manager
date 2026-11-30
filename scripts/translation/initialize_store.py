#!/usr/bin/env python3
"""
Initialize Phase 3.1 & 3.1.1 Central Translation Store Architecture
Generates:
  - translation-store/locales/{en,id,vi,th,pl}/bundle.json (509 eligible GLOBAL_UI keys)
  - translation-store/researcher-content/catalog.json (80 segregated RESEARCHER_CONTENT keys)
  - translation-store/metadata/translation-memory.json (509 contextual GLOBAL_UI segments)
  - translation-store/metadata/translation-status.json
  - translation-store/manifests/development.json
  - reports/translation-coverage-baseline.json
"""

import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CATALOG_PATH = REPO_ROOT / "catalog" / "master-catalog.json"
STORE_ROOT = REPO_ROOT / "translation-store"
AUDIT_JSON_PATH = REPO_ROOT / "reports" / "content-classification-audit.json"

NOW_ISO = "2026-11-06T22:45:00Z"

TARGET_LOCALES = [
    {"locale": "id", "name": "Indonesian", "native_name": "Bahasa Indonesia"},
    {"locale": "vi", "name": "Vietnamese", "native_name": "Tiếng Việt"},
    {"locale": "th", "name": "Thai", "native_name": "ไทย"},
    {"locale": "pl", "name": "Polish", "native_name": "Polski"}
]

ALL_LOCALES = [{"locale": "en", "name": "English", "native_name": "English"}] + TARGET_LOCALES

def load_classification_map():
    with open(AUDIT_JSON_PATH, "r", encoding="utf-8") as f:
        audit = json.load(f)
    cls_map = {}
    for cls, items in audit["classifications"].items():
        for item in items:
            cls_map[item["semantic_key"]] = {
                "classification": cls,
                "rationale": item["rationale"]
            }
    return cls_map

def main():
    print(f"Loading master catalog from {CATALOG_PATH}...")
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)
        
    raw_catalog_bytes = CATALOG_PATH.read_bytes()
    catalog_sha256 = hashlib.sha256(raw_catalog_bytes).hexdigest()
    print(f"Master catalog SHA-256: {catalog_sha256}")
    
    all_keys = catalog["keys"]
    assert len(all_keys) == 604, f"Expected 604 keys in catalog, got {len(all_keys)}"
    
    cls_map = load_classification_map()
    assert len(cls_map) == 604, f"Expected 604 classifications, got {len(cls_map)}"
    
    gui_keys = [k for k in all_keys if cls_map[k["semantic_key"]]["classification"] == "GLOBAL_UI"]
    rc_keys = [k for k in all_keys if cls_map[k["semantic_key"]]["classification"] == "RESEARCHER_CONTENT"]
    rt_keys = [k for k in all_keys if cls_map[k["semantic_key"]]["classification"] == "RUNTIME_PARAMETER"]
    tech_keys = [k for k in all_keys if cls_map[k["semantic_key"]]["classification"] == "TECHNICAL"]
    
    print(f"Content breakdown:")
    print(f"  GLOBAL_UI: {len(gui_keys)} (eligible for global bundles)")
    print(f"  RESEARCHER_CONTENT: {len(rc_keys)} (segregated to researcher-content)")
    print(f"  RUNTIME_PARAMETER: {len(rt_keys)} (excluded from translation values)")
    print(f"  TECHNICAL: {len(tech_keys)} (excluded from translation values)")
    assert len(gui_keys) == 509, f"Expected 509 GLOBAL_UI keys, got {len(gui_keys)}"
    assert len(rc_keys) == 80, f"Expected 80 RESEARCHER_CONTENT keys, got {len(rc_keys)}"
    assert len(rt_keys) == 11, f"Expected 11 RUNTIME_PARAMETER keys, got {len(rt_keys)}"
    assert len(tech_keys) == 4, f"Expected 4 TECHNICAL keys, got {len(tech_keys)}"

    # 1. Generate researcher-content catalog
    rc_dir = STORE_ROOT / "researcher-content"
    rc_dir.mkdir(parents=True, exist_ok=True)
    
    rc_catalog = {
        "schema_version": "1.0.0",
        "description": "Segregated catalog of researcher-authored study content, survey templates, moderator messages, and tour guides",
        "generated_at": NOW_ISO,
        "master_catalog_hash": catalog_sha256,
        "total_records": len(rc_keys),
        "records": {}
    }
    
    for k in rc_keys:
        sk = k["semantic_key"]
        rc_catalog["records"][sk] = {
            "semantic_key": sk,
            "module": k.get("module"),
            "default_text": k["default_text"],
            "source_hash": k["source_hash"],
            "classification": "RESEARCHER_CONTENT",
            "description": k.get("description", ""),
            "placeholders": k.get("placeholders", []),
            "references": k.get("references", {})
        }
        
    rc_cat_file = rc_dir / "catalog.json"
    with open(rc_cat_file, "w", encoding="utf-8") as f:
        json.dump(rc_catalog, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"\nWrote segregated researcher content: {rc_cat_file} ({len(rc_keys)} keys)")

    # 2. Generate global UI bundles
    bundle_summaries = {}
    for loc_info in ALL_LOCALES:
        locale = loc_info["locale"]
        name = loc_info["name"]
        native_name = loc_info["native_name"]
        is_source = (locale == "en")
        
        print(f"\nGenerating global UI bundle for {name} ({locale})...")
        translations = {}
        
        for k_obj in gui_keys:
            sem_key = k_obj["semantic_key"]
            source_text = k_obj["default_text"]
            source_hash = k_obj["source_hash"]
            module = k_obj.get("module", "Common")
            desc = k_obj.get("description", "")
            placeholders = k_obj.get("placeholders", [])
            
            plural_def = k_obj.get("pluralization", {"enabled": False})
            plural_enabled = plural_def.get("enabled", False)
            
            if plural_enabled:
                if locale == "pl":
                    forms = {"one": None, "few": None, "many": None, "other": None}
                elif locale == "en":
                    forms = {"one": source_text, "other": source_text}
                else:
                    forms = {"other": None}
            else:
                forms = None
                
            ios_refs = k_obj.get("references", {}).get("ios", [])
            android_refs = k_obj.get("references", {}).get("android", [])
            
            # Content classification for eligible global UI
            k_lower = sem_key.lower()
            t_lower = source_text.lower()
            if ".acc." in k_lower or "contentdesc" in k_lower:
                category = "accessibility"
                high_impact = False
            elif "perm." in k_lower or "permission" in t_lower or "terms" in t_lower or "privacy" in t_lower:
                category = "legal_consent"
                high_impact = True
            elif "error" in k_lower or "alert" in k_lower or "fail" in t_lower or "warning" in t_lower:
                category = "error_alert"
                high_impact = True
            elif "dialog" in k_lower or "modal" in k_lower:
                category = "dialog_modal"
                high_impact = False
            elif "nav" in k_lower or "tab" in k_lower or "header" in k_lower or "menu" in k_lower:
                category = "navigation"
                high_impact = False
            else:
                category = "ui_string"
                high_impact = False
                
            content_cls = {
                "category": category,
                "high_impact": high_impact,
                "researcher_study_content": False
            }
            
            if is_source:
                rec = {
                    "semantic_key": sem_key,
                    "locale": "en",
                    "source_text": source_text,
                    "translated_text": source_text,
                    "source_hash": source_hash,
                    "translation_status": "APPROVED",
                    "key_lifecycle": "approved",
                    "translator_type": "CATALOG_BASELINE",
                    "translator_metadata": {
                        "name": "EthOS Localization Master Catalog Baseline",
                        "service": "cross-platform-reconciliation",
                        "model_version": "Phase-2.2.4"
                    },
                    "reviewer_status": "APPROVED",
                    "reviewer_metadata": {
                        "reviewer_id": "human_reviewer",
                        "reviewed_at": "2026-11-06T22:00:00Z",
                        "notes": "Approved in Phase 2.2.4 human semantic review"
                    },
                    "last_updated": NOW_ISO,
                    "revision": 1,
                    "module": module,
                    "description": desc,
                    "placeholders": placeholders,
                    "runtime_arguments": [],
                    "pluralization": {
                        "enabled": plural_enabled,
                        "forms": forms
                    },
                    "content_classification": content_cls,
                    "references_summary": {
                        "ios_count": len(ios_refs),
                        "android_count": len(android_refs)
                    },
                    "change_history": [
                        {
                            "revision": 1,
                            "timestamp": NOW_ISO,
                            "previous_translated_text": None,
                            "previous_status": "APPROVED",
                            "changed_by": "master-catalog-ingestion",
                            "reason": "Initial baseline from approved cross-platform master catalog (Phase 3.1.1 audited)"
                        }
                    ]
                }
            else:
                rec = {
                    "semantic_key": sem_key,
                    "locale": locale,
                    "source_text": source_text,
                    "translated_text": None,
                    "source_hash": source_hash,
                    "translation_status": "NOT_TRANSLATED",
                    "key_lifecycle": "approved",
                    "translator_type": "NONE",
                    "translator_metadata": None,
                    "reviewer_status": "NOT_REVIEWED",
                    "reviewer_metadata": None,
                    "last_updated": NOW_ISO,
                    "revision": 0,
                    "module": module,
                    "description": desc,
                    "placeholders": placeholders,
                    "runtime_arguments": [],
                    "pluralization": {
                        "enabled": plural_enabled,
                        "forms": forms
                    },
                    "content_classification": content_cls,
                    "references_summary": {
                        "ios_count": len(ios_refs),
                        "android_count": len(android_refs)
                    },
                    "change_history": []
                }
            translations[sem_key] = rec
            
        payload_bytes = json.dumps(translations, sort_keys=True, ensure_ascii=False).encode("utf-8")
        payload_hash = hashlib.sha256(payload_bytes).hexdigest()
        
        bundle = {
            "schema_version": "1.0.0",
            "bundle_id": f"bundle-{locale}-v1.0.0",
            "locale": locale,
            "language_name": name,
            "native_language_name": native_name,
            "bundle_version": "1.0.0",
            "revision": 1 if is_source else 0,
            "target_platform": "all",
            "fallback_locale": "en",
            "generated_at": NOW_ISO,
            "total_keys": len(translations),
            "approved_keys_count": len(translations) if is_source else 0,
            "translated_keys_count": len(translations) if is_source else 0,
            "untranslated_keys_count": 0 if is_source else len(translations),
            "stale_keys_count": 0,
            "payload_hash": payload_hash,
            "delivery_metadata": {
                "storage_path": f"locales/{locale}/bundle-v1.0.0.json",
                "content_type": "application/json",
                "immutable": True,
                "cache_control": "public, max-age=31536000, immutable"
            },
            "translations": translations
        }
        
        bundle_file = STORE_ROOT / "locales" / locale / "bundle.json"
        bundle_file.parent.mkdir(parents=True, exist_ok=True)
        with open(bundle_file, "w", encoding="utf-8") as f:
            json.dump(bundle, f, indent=2, ensure_ascii=False)
            f.write("\n")
            
        bundle_bytes = bundle_file.read_bytes()
        bundle_sha256 = hashlib.sha256(bundle_bytes).hexdigest()
        print(f"  Wrote {bundle_file} ({len(translations)} keys)")
        print(f"  Payload SHA-256: {payload_hash}")
        print(f"  Bundle File SHA-256: {bundle_sha256}")
        
        bundle_summaries[locale] = {
            "language_name": name,
            "native_name": native_name,
            "role": "source" if is_source else "target",
            "total_keys": len(translations),
            "approved_count": len(translations) if is_source else 0,
            "translated_count": len(translations) if is_source else 0,
            "untranslated_count": 0 if is_source else len(translations),
            "stale_count": 0,
            "coverage_percent": 100.0 if is_source else 0.0,
            "high_impact_coverage_percent": 100.0 if is_source else 0.0,
            "bundle_file": f"translation-store/locales/{locale}/bundle.json",
            "bundle_sha256": bundle_sha256,
            "payload_hash": payload_hash,
            "last_updated": NOW_ISO
        }

    # 3. Generate translation-status.json
    print("\nGenerating metadata/translation-status.json...")
    status_doc = {
        "schema_version": "1.0.0",
        "generated_at": NOW_ISO,
        "master_catalog_hash": catalog_sha256,
        "total_semantic_keys": len(gui_keys),
        "locales": {}
    }
    
    for loc, s in bundle_summaries.items():
        status_doc["locales"][loc] = {
            "locale": loc,
            "language_name": s["language_name"],
            "role": s["role"],
            "total_keys": s["total_keys"],
            "approved_count": s["approved_count"],
            "translated_count": s["translated_count"],
            "untranslated_count": s["untranslated_count"],
            "stale_count": s["stale_count"],
            "coverage_percent": s["coverage_percent"],
            "high_impact_coverage_percent": s["high_impact_coverage_percent"],
            "bundle_file": s["bundle_file"],
            "bundle_sha256": s["bundle_sha256"],
            "last_updated": s["last_updated"]
        }
        
    status_file = STORE_ROOT / "metadata" / "translation-status.json"
    with open(status_file, "w", encoding="utf-8") as f:
        json.dump(status_doc, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"  Wrote {status_file}")

    # 4. Generate translation-memory.json for GLOBAL_UI only
    # Ensure distinct segments for distinct semantic actions (e.g. chat.composer.send vs chat.btn.next_step)
    print("\nGenerating metadata/translation-memory.json for GLOBAL_UI...")
    tm_segments = []
    seg_idx = 1
    
    # Sort keys for deterministic output
    for k_obj in sorted(gui_keys, key=lambda x: (x.get("module", "Common"), x["semantic_key"])):
        sk = k_obj["semantic_key"]
        text = k_obj["default_text"]
        mod = k_obj.get("module", "Common")
        sh = k_obj["source_hash"]
        pl = [p["name"] for p in k_obj.get("placeholders", [])]
        
        slug = "".join([c if c.isalnum() else "_" for c in sk.lower()]).strip("_")
        seg_id = f"tm-{seg_idx:04d}-{slug[:28]}"
        seg_idx += 1
        
        tm_trans = {
            "en": {
                "locale": "en",
                "translated_text": text,
                "status": "APPROVED",
                "quality_score": 1.0,
                "approved_by": "master-catalog-baseline",
                "verified_at": NOW_ISO
            }
        }
        for loc in ["id", "vi", "th", "pl"]:
            tm_trans[loc] = {
                "locale": loc,
                "translated_text": None,
                "status": "PENDING",
                "quality_score": 0.0,
                "approved_by": None,
                "verified_at": None
            }
            
        tm_segments.append({
            "segment_id": seg_id,
            "source_text": text,
            "source_hash": sh,
            "semantic_context": mod,
            "associated_keys": [sk],
            "placeholders": pl,
            "translations": tm_trans
        })
        
    tm_doc = {
        "schema_version": "1.0.0",
        "description": "EthOS Localization Contextual Translation Memory Segment Repository (Global UI Scope)",
        "generated_at": NOW_ISO,
        "total_segments": len(tm_segments),
        "reuse_policy": {
            "require_semantic_context_match": True,
            "require_source_hash_match": True,
            "allow_cross_domain_reuse": False,
            "min_confidence_threshold": 1.0
        },
        "segments": tm_segments
    }
    
    tm_file = STORE_ROOT / "metadata" / "translation-memory.json"
    with open(tm_file, "w", encoding="utf-8") as f:
        json.dump(tm_doc, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"  Wrote {tm_file} ({len(tm_segments)} contextual segments)")

    # 5. Generate manifests/development.json
    print("\nGenerating manifests/development.json...")
    dev_manifest = {
        "schema_version": "1.0.0",
        "manifest_type": "distribution",
        "environment": "development",
        "generated_at": NOW_ISO,
        "manifest_purpose": "Development tier release manifest for EthOS centralized translation store (Global UI Scope)",
        "master_catalog": {
            "sha256": catalog_sha256,
            "total_keys": 604,
            "eligible_global_ui_keys": len(gui_keys),
            "source_locale": "en"
        },
        "distribution_delivery": {
            "storage_provider": "Firebase Storage",
            "storage_bucket": "ethos-localization-dev.appspot.com",
            "base_url": "https://firebasestorage.googleapis.com/v0/b/ethos-localization-dev.appspot.com/o/",
            "database_manifest_provider": "Firebase Realtime Database",
            "manifest_database_path": "/localization/environments/development/manifest",
            "auth_model": "Firebase App Check + Authenticated Participant Token (read-only)",
            "credentials_security": "Zero service-account credentials embedded in client applications; strict App Check enforcement prevents unauthorized scraping",
            "update_protocol": "Atomic two-phase deployment: (1) Immutable bundle uploaded to Storage; (2) Manifest in Database atomically updated with new checksum and bundle URI"
        },
        "locales": {},
        "summary": {
            "total_locales": len(ALL_LOCALES),
            "source_locale": "en",
            "total_keys": len(gui_keys),
            "approved_bundles": 1
        }
    }
    
    for loc, s in bundle_summaries.items():
        dev_manifest["locales"][loc] = {
            "locale": loc,
            "bundle_file": s["bundle_file"],
            "bundle_version": "1.0.0",
            "revision": 1 if loc == "en" else 0,
            "storage_path": f"locales/{loc}/bundle-v1.0.0.json",
            "bundle_sha256": s["bundle_sha256"],
            "payload_hash": s["payload_hash"],
            "total_keys": s["total_keys"],
            "coverage_percent": s["coverage_percent"],
            "status": "APPROVED" if loc == "en" else "NOT_TRANSLATED"
        }
        
    dev_manifest_file = STORE_ROOT / "manifests" / "development.json"
    with open(dev_manifest_file, "w", encoding="utf-8") as f:
        json.dump(dev_manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"  Wrote {dev_manifest_file}")

    # 6. Generate baseline coverage report JSON
    coverage_report = {
        "generated_at": NOW_ISO,
        "master_catalog_hash": catalog_sha256,
        "catalog_total_keys": 604,
        "eligible_global_ui_keys": len(gui_keys),
        "locales": {
            loc: {
                "name": s["language_name"],
                "role": s["role"],
                "total_keys": len(gui_keys),
                "approved_keys": s["approved_count"],
                "untranslated_keys": s["untranslated_count"],
                "coverage_percent": s["coverage_percent"],
                "bundle_sha256": s["bundle_sha256"]
            }
            for loc, s in bundle_summaries.items()
        }
    }
    cov_file = REPO_ROOT / "reports" / "translation-coverage-baseline.json"
    with open(cov_file, "w", encoding="utf-8") as f:
        json.dump(coverage_report, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"  Wrote {cov_file}")

    print("\nPhase 3.1.1 Store re-generation complete!")

if __name__ == "__main__":
    main()
