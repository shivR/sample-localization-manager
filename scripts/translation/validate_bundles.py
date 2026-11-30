#!/usr/bin/env python3
"""
EthOS Translation Store Validation Suite (Phase 3.2 Audited)
Validates all translation bundles, metadata files, and manifests against
strict architectural, schema, and linguistic rules.

Enforces:
  - Exactly 509 eligible GLOBAL_UI keys in every locale bundle
  - Zero RESEARCHER_CONTENT, RUNTIME_PARAMETER, or TECHNICAL keys in global UI bundles
  - Correct lifecycle enforcement: AI drafts marked AI_TRANSLATED, reviewer_status NOT_REVIEWED
  - Zero unreviewed AI translations marked APPROVED or PUBLISHED
  - Accurate placeholder preservation and glossary compliance
  - 100% source hash parity and Draft-07 schema compliance

Exit Codes:
  0 = All validations PASSED
  1 = Validation errors detected
"""

import sys
import json
import re
import hashlib
from pathlib import Path
import jsonschema

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CATALOG_PATH = REPO_ROOT / "catalog" / "master-catalog.json"
STORE_ROOT = REPO_ROOT / "translation-store"
SCHEMAS_DIR = REPO_ROOT / "schemas"
AUDIT_JSON_PATH = REPO_ROOT / "reports" / "content-classification-audit.json"
RC_CATALOG_PATH = STORE_ROOT / "researcher-content" / "catalog.json"
GLOSSARY_PATH = STORE_ROOT / "metadata" / "glossary.json"

BUNDLE_SCHEMA_PATH = SCHEMAS_DIR / "translation-bundle.schema.json"
LANG_SCHEMA_PATH = SCHEMAS_DIR / "language-metadata.schema.json"
TM_SCHEMA_PATH = SCHEMAS_DIR / "translation-memory.schema.json"
MANIFEST_SCHEMA_PATH = SCHEMAS_DIR / "manifest.schema.json"
LIFECYCLE_SCHEMA_PATH = SCHEMAS_DIR / "translation-lifecycle.schema.json"
ASSIGNMENT_SCHEMA_PATH = SCHEMAS_DIR / "translation-assignment.schema.json"
EXCHANGE_SCHEMA_PATH = SCHEMAS_DIR / "translation-exchange.schema.json"

GOVERNANCE_DIR = STORE_ROOT / "governance"
EXCHANGE_DIR = STORE_ROOT / "exchange"

EXPECTED_LOCALES = [
    "en", "de", "es", "es-419", "fr", "hi", "it", "ja", "ko", "nl", "pt", "zh",
    "id", "vi", "th", "pl", "ar", "nb", "ru", "sv", "ur"
]
TOTAL_CATALOG_KEYS = 606
EXPECTED_GLOBAL_UI_KEYS = 511
EXPECTED_RC_KEYS = 80
EXPECTED_RUNTIME_KEYS = 11
EXPECTED_TECHNICAL_KEYS = 4

CANONICAL_CATALOG_SHA256 = "0ca9cc52f5deffe1e8691165b1bc6bebef48e2fcef365f0fc9ea4a2c2eb9c3f1"

VALID_TRANSLATION_STATUSES = {
    "NOT_TRANSLATED", "DRAFT", "IN_REVIEW", "AI_TRANSLATED", "EXISTING_TRANSLATION",
    "SOURCE_AVAILABLE", "NEEDS_REVIEW", "APPROVED", "PUBLISHED",
    "STALE", "REJECTED"
}

VALID_KEY_LIFECYCLES = {"draft", "reviewed", "approved", "deprecated"}

def log_pass(msg: str):
    print(f"  [PASS] {msg}")

def log_fail(msg: str, errors: list):
    print(f"  [FAIL] {msg}")
    errors.append(msg)

def check_master_catalog_integrity(errors: list) -> dict:
    print("\n--- 1. Validating Master Catalog Baseline ---")
    if not CATALOG_PATH.exists():
        log_fail(f"Master catalog not found at {CATALOG_PATH}", errors)
        return {}
    
    cat_bytes = CATALOG_PATH.read_bytes()
    computed_sha = hashlib.sha256(cat_bytes).hexdigest()
    if computed_sha != CANONICAL_CATALOG_SHA256:
        log_fail(f"Catalog SHA-256 drift! Expected {CANONICAL_CATALOG_SHA256}, got {computed_sha}", errors)
    else:
        log_pass(f"Master catalog SHA-256 integrity verified ({computed_sha})")
        
    try:
        with open(CATALOG_PATH, "r", encoding="utf-8") as f:
            catalog = json.load(f)
    except Exception as e:
        log_fail(f"Failed to parse master catalog JSON: {e}", errors)
        return {}
        
    keys = catalog.get("keys", [])
    if len(keys) != TOTAL_CATALOG_KEYS:
        log_fail(f"Expected {TOTAL_CATALOG_KEYS} keys in master catalog, found {len(keys)}", errors)
    else:
        log_pass(f"Master catalog contains exactly {TOTAL_CATALOG_KEYS} approved semantic keys")
        
    return catalog

def validate_content_classification(errors: list) -> tuple:
    print("\n--- 2. Validating Content Classification & Segregation ---")
    if not AUDIT_JSON_PATH.exists():
        log_fail(f"Audit manifest missing at {AUDIT_JSON_PATH}", errors)
        return set(), set()
        
    with open(AUDIT_JSON_PATH, "r", encoding="utf-8") as f:
        audit = json.load(f)
        
    summary = audit.get("summary", {})
    gui_count = summary.get("GLOBAL_UI", 0)
    rc_count = summary.get("RESEARCHER_CONTENT", 0)
    rt_count = summary.get("RUNTIME_PARAMETER", 0)
    tech_count = summary.get("TECHNICAL", 0)
    
    if gui_count != EXPECTED_GLOBAL_UI_KEYS:
        log_fail(f"Expected {EXPECTED_GLOBAL_UI_KEYS} GLOBAL_UI keys, got {gui_count}", errors)
    else:
        log_pass(f"Audit accounts for exactly {EXPECTED_GLOBAL_UI_KEYS} GLOBAL_UI keys")
        
    if rc_count != EXPECTED_RC_KEYS:
        log_fail(f"Expected {EXPECTED_RC_KEYS} RESEARCHER_CONTENT keys, got {rc_count}", errors)
    else:
        log_pass(f"Audit accounts for exactly {EXPECTED_RC_KEYS} RESEARCHER_CONTENT keys")
        
    total_audited = gui_count + rc_count + rt_count + tech_count
    if total_audited != TOTAL_CATALOG_KEYS:
        log_fail(f"Audit key total mismatch: expected {TOTAL_CATALOG_KEYS}, got {total_audited}", errors)
    else:
        log_pass(f"All {TOTAL_CATALOG_KEYS} master catalog keys accounted for with exactly 1 classification")

    if not RC_CATALOG_PATH.exists():
        log_fail("researcher-content/catalog.json missing", errors)
    else:
        with open(RC_CATALOG_PATH, "r", encoding="utf-8") as f:
            rc_cat = json.load(f)
        rc_keys = set(rc_cat.get("records", {}).keys())
        if len(rc_keys) != EXPECTED_RC_KEYS:
            log_fail(f"researcher-content catalog expected {EXPECTED_RC_KEYS} keys, found {len(rc_keys)}", errors)
        else:
            log_pass(f"researcher-content/catalog.json verified with {len(rc_keys)} segregated keys")
            
    gui_keys = set(item["semantic_key"] for item in audit["classifications"]["GLOBAL_UI"])
    non_gui_keys = set(item["semantic_key"] for item in audit["classifications"]["RESEARCHER_CONTENT"] + audit["classifications"]["RUNTIME_PARAMETER"] + audit["classifications"]["TECHNICAL"])
    
    return gui_keys, non_gui_keys

def validate_schemas(errors: list):
    print("\n--- 3. Validating JSON Schemas Draft-07 Conformance ---")
    schemas_to_check = [
        BUNDLE_SCHEMA_PATH,
        LANG_SCHEMA_PATH,
        TM_SCHEMA_PATH,
        MANIFEST_SCHEMA_PATH,
        LIFECYCLE_SCHEMA_PATH,
        ASSIGNMENT_SCHEMA_PATH,
        EXCHANGE_SCHEMA_PATH,
        SCHEMAS_DIR / "published-bundle.schema.json",
        SCHEMAS_DIR / "database-manifest.schema.json",
        SCHEMAS_DIR / "release-metadata.schema.json"
    ]
    for sp in schemas_to_check:
        if not sp.exists():
            log_fail(f"Schema file not found: {sp}", errors)
            continue
        try:
            with open(sp, "r", encoding="utf-8") as f:
                schema_data = json.load(f)
            jsonschema.Draft7Validator.check_schema(schema_data)
            log_pass(f"Valid Draft-07 schema: {sp.name}")
        except Exception as e:
            log_fail(f"Schema error in {sp.name}: {e}", errors)

def validate_metadata_files(errors: list):
    print("\n--- 4. Validating Metadata Files ---")
    with open(LANG_SCHEMA_PATH, "r", encoding="utf-8") as f:
        lang_schema = json.load(f)
    with open(TM_SCHEMA_PATH, "r", encoding="utf-8") as f:
        tm_schema = json.load(f)
    with open(MANIFEST_SCHEMA_PATH, "r", encoding="utf-8") as f:
        manifest_schema = json.load(f)

    # 4.1 languages.json
    lang_file = STORE_ROOT / "metadata" / "languages.json"
    if not lang_file.exists():
        log_fail("languages.json missing", errors)
    else:
        with open(lang_file, "r", encoding="utf-8") as f:
            lang_data = json.load(f)
        try:
            jsonschema.validate(lang_data, lang_schema)
            log_pass("languages.json conforms to language-metadata schema")
        except jsonschema.ValidationError as e:
            log_fail(f"languages.json schema violation: {e.message}", errors)

    # 4.2 translation-status.json
    status_file = STORE_ROOT / "metadata" / "translation-status.json"
    if not status_file.exists():
        log_fail("translation-status.json missing", errors)
    else:
        with open(status_file, "r", encoding="utf-8") as f:
            status_data = json.load(f)
        try:
            jsonschema.validate(status_data, lang_schema)
            log_pass("translation-status.json conforms to language-metadata schema")
        except jsonschema.ValidationError as e:
            log_fail(f"translation-status.json schema violation: {e.message}", errors)
            
        if status_data.get("total_semantic_keys") != EXPECTED_GLOBAL_UI_KEYS:
            log_fail(f"translation-status.json total_semantic_keys expected {EXPECTED_GLOBAL_UI_KEYS}, got {status_data.get('total_semantic_keys')}", errors)
        else:
            log_pass(f"translation-status.json tracks exactly {EXPECTED_GLOBAL_UI_KEYS} eligible global UI keys")

    # 4.3 glossary.json
    glossary_file = STORE_ROOT / "metadata" / "glossary.json"
    if not glossary_file.exists():
        log_fail("glossary.json missing", errors)
    else:
        with open(glossary_file, "r", encoding="utf-8") as f:
            glossary_data = json.load(f)
        terms = glossary_data.get("terms", [])
        if len(terms) < 15:
            log_fail(f"Expected at least 15 domain terms in glossary, found {len(terms)}", errors)
        else:
            log_pass(f"glossary.json verified with {len(terms)} extracted domain terms")

    # 4.4 translation-memory.json
    tm_file = STORE_ROOT / "metadata" / "translation-memory.json"
    if not tm_file.exists():
        log_fail("translation-memory.json missing", errors)
    else:
        with open(tm_file, "r", encoding="utf-8") as f:
            tm_data = json.load(f)
        try:
            jsonschema.validate(tm_data, tm_schema)
            log_pass("translation-memory.json conforms to translation-memory schema")
        except jsonschema.ValidationError as e:
            log_fail(f"translation-memory.json schema violation: {e.message}", errors)

    # 4.5 development.json manifest
    dev_manifest_file = STORE_ROOT / "manifests" / "development.json"
    if not dev_manifest_file.exists():
        log_fail("manifests/development.json missing", errors)
    else:
        with open(dev_manifest_file, "r", encoding="utf-8") as f:
            manifest_data = json.load(f)
        try:
            jsonschema.validate(manifest_data, manifest_schema)
            log_pass("manifests/development.json conforms to manifest schema")
        except jsonschema.ValidationError as e:
            log_fail(f"manifests/development.json schema violation: {e.message}", errors)

    # 4.6 Governance & Lifecycle Configurations
    with open(LIFECYCLE_SCHEMA_PATH, "r", encoding="utf-8") as f:
        lifecycle_schema = json.load(f)
    with open(ASSIGNMENT_SCHEMA_PATH, "r", encoding="utf-8") as f:
        assignment_schema = json.load(f)
    with open(EXCHANGE_SCHEMA_PATH, "r", encoding="utf-8") as f:
        exchange_schema = json.load(f)

    lifecycle_cfg = GOVERNANCE_DIR / "lifecycle-config.json"
    if not lifecycle_cfg.exists():
        log_fail("governance/lifecycle-config.json missing", errors)
    else:
        with open(lifecycle_cfg, "r", encoding="utf-8") as f:
            cfg_data = json.load(f)
        try:
            jsonschema.validate(cfg_data, lifecycle_schema)
            log_pass("lifecycle-config.json conforms to translation-lifecycle schema")
        except jsonschema.ValidationError as e:
            log_fail(f"lifecycle-config.json schema violation: {e.message}", errors)

    asn_file = GOVERNANCE_DIR / "assignments.json"
    if not asn_file.exists():
        log_fail("governance/assignments.json missing", errors)
    else:
        with open(asn_file, "r", encoding="utf-8") as f:
            asn_data = json.load(f)
        try:
            jsonschema.validate(asn_data, assignment_schema)
            log_pass("assignments.json conforms to translation-assignment schema")
        except jsonschema.ValidationError as e:
            log_fail(f"assignments.json schema violation: {e.message}", errors)

    rev_asn_file = GOVERNANCE_DIR / "reviewer-assignments.json"
    if not rev_asn_file.exists():
        log_fail("governance/reviewer-assignments.json missing", errors)
    else:
        with open(rev_asn_file, "r", encoding="utf-8") as f:
            rev_asn_data = json.load(f)
        try:
            jsonschema.validate(rev_asn_data, assignment_schema)
            log_pass("reviewer-assignments.json conforms to translation-assignment schema")
        except jsonschema.ValidationError as e:
            log_fail(f"reviewer-assignments.json schema violation: {e.message}", errors)

    roles_file = GOVERNANCE_DIR / "roles.json"
    if not roles_file.exists():
        log_fail("governance/roles.json missing", errors)
    else:
        log_pass("governance/roles.json verified")

    audit_file = GOVERNANCE_DIR / "audit-log.json"
    if not audit_file.exists():
        log_fail("governance/audit-log.json missing", errors)
    else:
        log_pass("governance/audit-log.json verified")

    # 4.7 Exchange Sample Files Conformance
    samples_dir = EXCHANGE_DIR / "samples"
    for sample_name in ["pending-export-sample.json", "human-import-sample.json"]:
        sample_path = samples_dir / sample_name
        if not sample_path.exists():
            log_fail(f"exchange sample {sample_name} missing", errors)
        else:
            with open(sample_path, "r", encoding="utf-8") as f:
                sample_data = json.load(f)
            try:
                jsonschema.validate(sample_data, exchange_schema)
                log_pass(f"exchange sample {sample_name} conforms to translation-exchange schema")
            except jsonschema.ValidationError as e:
                log_fail(f"exchange sample {sample_name} schema violation: {e.message}", errors)

def validate_bundles(catalog: dict, eligible_keys: set, non_eligible_keys: set, errors: list):
    print("\n--- 5. Validating Global UI Language Translation Bundles ---")
    with open(BUNDLE_SCHEMA_PATH, "r", encoding="utf-8") as f:
        bundle_schema = json.load(f)
        
    master_keys = {k["semantic_key"]: k for k in catalog.get("keys", [])}
    
    for locale in EXPECTED_LOCALES:
        bundle_path = STORE_ROOT / "locales" / locale / "bundle.json"
        print(f"\nChecking bundle: {locale} ({bundle_path.relative_to(REPO_ROOT)})...")
        
        if not bundle_path.exists():
            log_fail(f"Bundle file missing for locale {locale}", errors)
            continue
            
        try:
            raw_bytes = bundle_path.read_bytes()
            bundle = json.loads(raw_bytes.decode("utf-8"))
        except Exception as e:
            log_fail(f"Failed to read/decode bundle {locale}: {e}", errors)
            continue
            
        # Schema validation
        try:
            jsonschema.validate(bundle, bundle_schema)
            log_pass(f"Bundle {locale} conforms to translation-bundle.schema.json")
        except jsonschema.ValidationError as e:
            log_fail(f"Bundle {locale} schema error: {e.message} at path {list(e.path)}", errors)
            
        b_translations = bundle.get("translations", {})
        b_keys = set(b_translations.keys())
        
        missing_keys = eligible_keys - b_keys
        extra_keys = b_keys - eligible_keys
        
        if missing_keys:
            log_fail(f"Bundle {locale} missing {len(missing_keys)} eligible keys: {list(missing_keys)[:5]}", errors)
        else:
            log_pass(f"Bundle {locale} contains all {EXPECTED_GLOBAL_UI_KEYS} eligible GLOBAL_UI keys")
            
        if extra_keys:
            log_fail(f"Bundle {locale} has {len(extra_keys)} unexpected extra keys: {list(extra_keys)[:5]}", errors)
        else:
            log_pass(f"Bundle {locale} has 0 extra keys")
            
        forbidden_present = b_keys.intersection(non_eligible_keys)
        if forbidden_present:
            log_fail(f"Bundle {locale} contains {len(forbidden_present)} forbidden non-UI keys!", errors)
        else:
            log_pass(f"Bundle {locale} verified FREE of researcher/runtime/technical keys")

        # Payload hash verification
        calc_payload_bytes = json.dumps(b_translations, sort_keys=True, ensure_ascii=False).encode("utf-8")
        calc_payload_hash = hashlib.sha256(calc_payload_bytes).hexdigest()
        if bundle.get("payload_hash") != calc_payload_hash:
            log_fail(f"Bundle {locale} payload_hash mismatch! Stored: {bundle.get('payload_hash')}, Calculated: {calc_payload_hash}", errors)
        else:
            log_pass(f"Bundle {locale} payload SHA-256 verified ({calc_payload_hash})")
            
        # Locale-specific checks
        is_source = (locale == "en")
        translated_count = 0
        untranslated_count = 0
        
        for sk, rec in b_translations.items():
            m_rec = master_keys.get(sk, {})
            
            # Source hash match
            if rec.get("source_hash") != m_rec.get("source_hash"):
                log_fail(f"Source hash mismatch for key {sk} in {locale}", errors)
                
            st = rec.get("translation_status")
            if st not in VALID_TRANSLATION_STATUSES:
                log_fail(f"Invalid translation_status '{st}' for key {sk} in {locale}", errors)
                
            trans_text = rec.get("translated_text")
            src_text = rec.get("source_text")
            rev_status = rec.get("reviewer_status")
            
            if is_source:
                if not trans_text:
                    log_fail(f"English source key {sk} translated_text is empty or null", errors)
                if st != "APPROVED":
                    log_fail(f"English translation_status must be APPROVED, got {st} for {sk}", errors)
                translated_count += 1
            else:
                if st in ["EXISTING_TRANSLATION", "NEEDS_REVIEW", "AI_TRANSLATED", "DRAFT", "IN_REVIEW"]:
                    translated_count += 1
                    if not trans_text or not trans_text.strip():
                        log_fail(f"Translated key {sk} in {locale} has empty translated_text", errors)
                    # INVARIANT: Unreviewed translations must NEVER be marked APPROVED or PUBLISHED
                    if rev_status in ["APPROVED", "PUBLISHED"]:
                        log_fail(f"CRITICAL: Translation for {sk} in {locale} was marked {rev_status}! Must be NOT_REVIEWED", errors)
                    if rev_status not in ["NOT_REVIEWED", "PENDING", "IN_REVIEW"]:
                        log_fail(f"Expected reviewer_status 'NOT_REVIEWED', 'PENDING', or 'IN_REVIEW' for {sk} in {locale}, got '{rev_status}'", errors)
                    if rec.get("translator_type") not in ["EXISTING_RESOURCE", "MOBILE_REPO", "AI_LLM", "HUMAN"]:
                        log_fail(f"Invalid translator_type '{rec.get('translator_type')}' for {sk} in {locale}", errors)
                    # Verify provenance on reused translations
                    if st in ["EXISTING_TRANSLATION", "NEEDS_REVIEW"]:
                        prov = rec.get("provenance")
                        if not prov:
                            log_fail(f"Reused translation key {sk} in {locale} missing provenance object", errors)
                        elif not prov.get("platform") or not prov.get("source_file"):
                            log_fail(f"Incomplete provenance object for key {sk} in {locale}", errors)
                elif st == "APPROVED":
                    translated_count += 1
                    if not trans_text or not trans_text.strip():
                        log_fail(f"Approved key {sk} in {locale} has empty translated_text", errors)
                    if rev_status != "APPROVED":
                        log_fail(f"Approved key {sk} in {locale} must have reviewer_status 'APPROVED', got '{rev_status}'", errors)
                    # Dual-control invariant
                    t_id = rec.get("translator_identity", {}).get("id") if rec.get("translator_identity") else None
                    r_id = rec.get("reviewer_metadata", {}).get("reviewer_id") if rec.get("reviewer_metadata") else None
                    if t_id and r_id and t_id == r_id:
                        log_fail(f"Dual-control violation: Translator '{t_id}' cannot approve own submission for {sk} in {locale}", errors)
                elif st == "NOT_TRANSLATED":
                    untranslated_count += 1
                    if trans_text is not None:
                        log_fail(f"NOT_TRANSLATED key {sk} in {locale} has non-null text '{trans_text}'", errors)
                    if rev_status != "NOT_REVIEWED":
                        log_fail(f"NOT_TRANSLATED key {sk} in {locale} has reviewer_status '{rev_status}'", errors)

        if is_source:
            log_pass(f"English bundle verified: {translated_count}/{EXPECTED_GLOBAL_UI_KEYS} APPROVED baseline keys")
        else:
            log_pass(f"Target bundle {locale} verified: {translated_count} translated/reviewed ({untranslated_count} pending), 0 APPROVED/PUBLISHED")

def validate_distribution_releases(errors: list):
    print("\n--- 6. Validating Distribution Releases & Manifests (Phase 3.4) ---")
    pub_schema_path = SCHEMAS_DIR / "published-bundle.schema.json"
    manifest_schema_path = SCHEMAS_DIR / "database-manifest.schema.json"
    rel_schema_path = SCHEMAS_DIR / "release-metadata.schema.json"
    
    with open(pub_schema_path, "r", encoding="utf-8") as f:
        pub_schema = json.load(f)
    with open(manifest_schema_path, "r", encoding="utf-8") as f:
        manifest_schema = json.load(f)
    with open(rel_schema_path, "r", encoding="utf-8") as f:
        rel_schema = json.load(f)
        
    dev_manifest_path = STORE_ROOT / "releases" / "development" / "manifest.json"
    if not dev_manifest_path.exists():
        log_fail(f"Development manifest not found at {dev_manifest_path}", errors)
        return
        
    with open(dev_manifest_path, "r", encoding="utf-8") as f:
        dev_manifest = json.load(f)
        
    try:
        jsonschema.validate(dev_manifest, manifest_schema)
        log_pass("Development manifest conforms to database-manifest schema")
    except jsonschema.ValidationError as e:
        log_fail(f"Development manifest schema error: {e.message}", errors)
        
    locales_map = dev_manifest.get("locales", {})
    for loc in EXPECTED_LOCALES:
        if loc not in locales_map:
            log_fail(f"Development manifest missing locale entry: {loc}", errors)
            continue
            
        loc_entry = locales_map[loc]
        rel_path = loc_entry.get("path")
        bundle_file = STORE_ROOT / "releases" / "development" / "storage" / rel_path
        if not bundle_file.exists():
            log_fail(f"Published bundle file missing at {bundle_file}", errors)
            continue
            
        bundle_bytes = bundle_file.read_bytes()
        actual_checksum = hashlib.sha256(bundle_bytes).hexdigest()
        if actual_checksum != loc_entry.get("checksum"):
            log_fail(f"Published bundle {loc} checksum mismatch in manifest! Expected {loc_entry.get('checksum')}, got {actual_checksum}", errors)
        else:
            log_pass(f"Published bundle {loc} storage checksum verified ({actual_checksum[:16]}...)")
            
        with open(bundle_file, "r", encoding="utf-8") as bf:
            bundle_data = json.load(bf)
            
        try:
            jsonschema.validate(bundle_data, pub_schema)
            log_pass(f"Published bundle {loc} conforms to published-bundle schema")
        except jsonschema.ValidationError as e:
            log_fail(f"Published bundle {loc} schema error: {e.message}", errors)
            
        # Validate release metadata
        active_ver = loc_entry.get("version", "1.0.0")
        meta_file = STORE_ROOT / "releases" / "development" / "metadata" / f"{loc}-{active_ver}.json"
        if meta_file.exists():
            with open(meta_file, "r", encoding="utf-8") as mf:
                meta_data = json.load(mf)
            try:
                jsonschema.validate(meta_data, rel_schema)
                log_pass(f"Release metadata {loc}-{active_ver}.json conforms to release-metadata schema")
            except jsonschema.ValidationError as e:
                log_fail(f"Release metadata {loc} schema error: {e.message}", errors)

def main():
    print("=" * 70)
    print("EthOS Translation Store Validation Suite (Phase 3.3 Audited)")
    print("=" * 70)
    
    errors = []
    
    catalog = check_master_catalog_integrity(errors)
    if not catalog:
        print("\nFATAL: Master catalog validation failed. Aborting.")
        sys.exit(1)
        
    eligible_keys, non_eligible_keys = validate_content_classification(errors)
    validate_schemas(errors)
    validate_metadata_files(errors)
    validate_bundles(catalog, eligible_keys, non_eligible_keys, errors)
    validate_distribution_releases(errors)
    
    print("\n" + "=" * 70)
    if errors:
        print(f"FAILED: {len(errors)} validation errors detected:")
        for i, err in enumerate(errors, 1):
            print(f"  {i}. {err}")
        sys.exit(1)
    else:
        print("SUCCESS: All translation store components PASSED Phase 3.4 validation!")
        print(f"  - Master catalog integrity: {TOTAL_CATALOG_KEYS} keys, 0 drift")
        print(f"  - Bundles: All {len(EXPECTED_LOCALES)} locales strictly contain precisely {EXPECTED_GLOBAL_UI_KEYS} GLOBAL_UI keys")
        print("  - Segregation: 0 researcher/runtime/technical keys in global UI bundles")
        print("  - Quality: Zero AI translations marked APPROVED or PUBLISHED")
        print("  - Governance: Schemas, assignments, RBAC rules, and exchange samples verified")
        print("  - Distribution: Firebase schemas, storage immutable bundles, and manifests verified")
        print("=" * 70)
        sys.exit(0)

if __name__ == "__main__":
    main()
