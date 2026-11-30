#!/usr/bin/env python3
"""
EthOS Localization Publishing Pipeline & Firebase Distribution Test Suite (Phase 3.4)

Tests all 12 required distribution scenarios:
1. Successful bundle generation
2. Schema rejection
3. Placeholder mismatch
4. Missing checksum
5. Upload failure
6. Manifest update failure
7. Rollback
8. Invalid version
9. Unauthorized publishing
10. Cross-environment access rejection
11. Partial locale coverage
12. No approval leakage
"""

import os
import sys
import json
import shutil
import tempfile
import unittest
import jsonschema

WORKSPACE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS_DIR = os.path.join(WORKSPACE_DIR, "scripts", "publish")
SCHEMAS_DIR = os.path.join(WORKSPACE_DIR, "schemas")

sys.path.insert(0, SCRIPTS_DIR)
from generate_release_bundle import (
    generate_bundle,
    load_master_catalog,
    compute_sha256,
    extract_placeholders,
    EXPECTED_CATALOG_SHA256,
    EXPECTED_GLOBAL_UI_KEYS
)
import firebase_publisher
import rollback_locale

class TestPublishingPipeline(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        cls.catalog, cls.global_ui_keys = load_master_catalog()
        
        with open(os.path.join(SCHEMAS_DIR, "published-bundle.schema.json"), "r") as f:
            cls.bundle_schema = json.load(f)
        with open(os.path.join(SCHEMAS_DIR, "database-manifest.schema.json"), "r") as f:
            cls.manifest_schema = json.load(f)
        with open(os.path.join(SCHEMAS_DIR, "release-metadata.schema.json"), "r") as f:
            cls.release_schema = json.load(f)

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.orig_releases_dir = firebase_publisher.RELEASES_DIR
        self.orig_rollback_releases_dir = rollback_locale.RELEASES_DIR
        self.orig_gov_dir = firebase_publisher.GOVERNANCE_DIR
        self.orig_rollback_gov_dir = rollback_locale.GOVERNANCE_DIR
        
        firebase_publisher.RELEASES_DIR = self.temp_dir
        rollback_locale.RELEASES_DIR = self.temp_dir
        
        temp_gov = os.path.join(self.temp_dir, "governance")
        os.makedirs(temp_gov, exist_ok=True)
        shutil.copy(os.path.join(self.orig_gov_dir, "audit-log.json"), temp_gov)
        firebase_publisher.GOVERNANCE_DIR = temp_gov
        rollback_locale.GOVERNANCE_DIR = temp_gov

    def tearDown(self):
        firebase_publisher.RELEASES_DIR = self.orig_releases_dir
        rollback_locale.RELEASES_DIR = self.orig_rollback_releases_dir
        firebase_publisher.GOVERNANCE_DIR = self.orig_gov_dir
        rollback_locale.GOVERNANCE_DIR = self.orig_rollback_gov_dir
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    # 1. Successful bundle generation
    def test_01_successful_bundle_generation(self):
        bundle = generate_bundle(
            locale="en",
            version="1.0.0",
            environment="development",
            actor="ci_publisher",
            catalog=self.catalog,
            global_ui_keys=self.global_ui_keys
        )
        self.assertEqual(bundle["bundle_id"], "bundle-en-v1.0.0")
        self.assertEqual(bundle["locale"], "en")
        self.assertEqual(bundle["version"], "1.0.0")
        self.assertEqual(bundle["environment"], "development")
        self.assertEqual(bundle["source_catalog_sha256"], EXPECTED_CATALOG_SHA256)
        self.assertEqual(len(bundle["strings"]), EXPECTED_GLOBAL_UI_KEYS)
        self.assertEqual(bundle["translation_coverage"]["approved_keys_count"], EXPECTED_GLOBAL_UI_KEYS)
        self.assertEqual(bundle["translation_coverage"]["coverage_percent"], 100.0)
        self.assertEqual(bundle["translation_coverage"]["status"], "COMPLETE")
        self.assertTrue(bundle["translation_coverage"]["is_complete"])
        
        # Validate schema
        jsonschema.validate(instance=bundle, schema=self.bundle_schema)

    # 2. Schema rejection
    def test_02_schema_rejection(self):
        bundle = generate_bundle(
            locale="en",
            version="1.0.0",
            environment="development",
            actor="ci_publisher",
            catalog=self.catalog,
            global_ui_keys=self.global_ui_keys
        )
        # Corrupt bundle by deleting required field
        del bundle["payload_hash"]
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=bundle, schema=self.bundle_schema)
            
        # Corrupt bundle by invalid type
        bundle["payload_hash"] = 12345
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=bundle, schema=self.bundle_schema)

    # 3. Placeholder mismatch
    def test_03_placeholder_mismatch(self):
        src_text = "Welcome {0}, you have {count} messages."
        tgt_text_bad = "Welcome, you have messages."  # Missing {0} and {count}
        src_ph = extract_placeholders(src_text)
        tgt_ph = extract_placeholders(tgt_text_bad)
        self.assertNotEqual(src_ph, tgt_ph)
        
        # Test printf style
        src_printf = "Error code: %d in %@."
        tgt_printf_bad = "Error code: %@ in %d."  # Inverted
        self.assertNotEqual(extract_placeholders(src_printf), extract_placeholders(tgt_printf_bad))

    # 4. Missing checksum
    def test_04_missing_checksum(self):
        bundle = generate_bundle(
            locale="en",
            version="1.0.0",
            environment="development",
            actor="ci_publisher",
            catalog=self.catalog,
            global_ui_keys=self.global_ui_keys
        )
        bundle["bundle_checksum"] = ""
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=bundle, schema=self.bundle_schema)

    # 5. Upload failure
    def test_05_upload_failure(self):
        with self.assertRaises(IOError) as ctx:
            firebase_publisher.publish_locale(
                locale="en",
                version="1.0.0",
                environment="development",
                actor="ci_publisher",
                simulate_upload_failure=True
            )
        self.assertIn("Simulated Storage upload network failure", str(ctx.exception))
        
        # Verify manifest was NOT created or activated
        manifest_path = firebase_publisher.get_manifest_path("development")
        self.assertFalse(os.path.exists(manifest_path))

    # 6. Manifest update failure (Readback failure triggers abort)
    def test_06_manifest_update_failure_on_readback(self):
        with self.assertRaises(ValueError) as ctx:
            firebase_publisher.publish_locale(
                locale="en",
                version="1.0.0",
                environment="development",
                actor="ci_publisher",
                simulate_readback_failure=True
            )
        self.assertIn("Simulated read-back verification checksum mismatch", str(ctx.exception))
        
        # Verify manifest was NOT created
        manifest_path = firebase_publisher.get_manifest_path("development")
        self.assertFalse(os.path.exists(manifest_path))

    # 7. Rollback
    def test_07_rollback(self):
        # 1. Publish 1.0.0
        firebase_publisher.publish_locale(
            locale="en",
            version="1.0.0",
            environment="development",
            actor="ci_publisher"
        )
        manifest_path = firebase_publisher.get_manifest_path("development")
        with open(manifest_path) as f:
            m1 = json.load(f)
        self.assertEqual(m1["locales"]["en"]["version"], "1.0.0")
        v1_checksum = m1["locales"]["en"]["checksum"]
        
        # 2. Publish 1.0.1
        firebase_publisher.publish_locale(
            locale="en",
            version="1.0.1",
            environment="development",
            actor="ci_publisher"
        )
        with open(manifest_path) as f:
            m2 = json.load(f)
        self.assertEqual(m2["locales"]["en"]["version"], "1.0.1")
        self.assertEqual(m2["locales"]["en"]["previous_version"], "1.0.0")
        
        # 3. Rollback to 1.0.0
        rb_rec = rollback_locale.rollback(
            locale="en",
            to_version="1.0.0",
            environment="development",
            reason="Reverting regression detected in 1.0.1",
            actor="admin_user"
        )
        self.assertEqual(rb_rec["active_version"], "1.0.0")
        self.assertEqual(rb_rec["rolled_back_from"], "1.0.1")
        
        # Verify manifest points to 1.0.0
        with open(manifest_path) as f:
            m3 = json.load(f)
        self.assertEqual(m3["locales"]["en"]["version"], "1.0.0")
        self.assertEqual(m3["locales"]["en"]["checksum"], v1_checksum)
        self.assertTrue(m3["locales"]["en"]["rollback_metadata"]["is_rollback"])
        self.assertEqual(m3["locales"]["en"]["rollback_metadata"]["rolled_back_from"], "1.0.1")
        
        # Verify both 1.0.0 and 1.0.1 bundles still exist in storage (immutable history preserved)
        v1_file = os.path.join(self.temp_dir, "development", "storage", "localization", "locales", "en", "1.0.0", "bundle.json")
        v2_file = os.path.join(self.temp_dir, "development", "storage", "localization", "locales", "en", "1.0.1", "bundle.json")
        self.assertTrue(os.path.exists(v1_file))
        self.assertTrue(os.path.exists(v2_file))

    # 8. Invalid version
    def test_08_invalid_version(self):
        invalid_versions = ["1.0", "v1.0.0", "beta-1", "1.0.0.0", "1.a.0"]
        for bad_ver in invalid_versions:
            with self.assertRaises(ValueError):
                generate_bundle(
                    locale="en",
                    version=bad_ver,
                    environment="development",
                    actor="ci_publisher",
                    catalog=self.catalog,
                    global_ui_keys=self.global_ui_keys
                )

    # 9. Unauthorized publishing
    def test_09_unauthorized_publishing(self):
        unauthorized_actors = ["translator_guest", "mobile_app_client", "external_api", ""]
        for actor in unauthorized_actors:
            with self.assertRaises(PermissionError):
                firebase_publisher.publish_locale(
                    locale="en",
                    version="1.0.0",
                    environment="development",
                    actor=actor
                )

    # 10. Cross-environment access rejection
    def test_10_cross_environment_access_rejection(self):
        # Invalid environment
        with self.assertRaises(ValueError):
            generate_bundle(
                locale="en",
                version="1.0.0",
                environment="invalid_prod",
                actor="ci_publisher",
                catalog=self.catalog,
                global_ui_keys=self.global_ui_keys
            )

    # 11. Partial locale coverage
    def test_11_partial_locale_coverage(self):
        target_locales = ["id", "vi", "th", "pl"]
        for loc in target_locales:
            bundle = generate_bundle(
                locale=loc,
                version="1.0.0",
                environment="development",
                actor="ci_publisher",
                catalog=self.catalog,
                global_ui_keys=self.global_ui_keys
            )
            cov = bundle["translation_coverage"]
            self.assertEqual(cov["approved_keys_count"], 0)
            self.assertEqual(cov["coverage_percent"], 0.0)
            self.assertEqual(cov["status"], "PENDING_TRANSLATION")
            self.assertFalse(cov["is_complete"])
            self.assertEqual(len(bundle["strings"]), 0)
            self.assertEqual(bundle["fallback_locale"], "en")
            
            # Conforms to schema
            jsonschema.validate(instance=bundle, schema=self.bundle_schema)

    # 12. No approval leakage
    def test_12_no_approval_leakage(self):
        # Thai and Polish have 40 EXISTING_TRANSLATION and 8 NEEDS_REVIEW entries.
        # Neither should leak into published strings since they are not APPROVED!
        for loc in ["th", "pl"]:
            bundle = generate_bundle(
                locale=loc,
                version="1.0.0",
                environment="development",
                actor="ci_publisher",
                catalog=self.catalog,
                global_ui_keys=self.global_ui_keys
            )
            # Ensure none of the 48 unapproved entries were included
            self.assertEqual(len(bundle["strings"]), 0)
            self.assertNotIn("chat.composer.send", bundle["strings"])

if __name__ == "__main__":
    unittest.main()
