#!/usr/bin/env python3
"""
Unit tests for Salla Twilight Verification Harness and Delivery Diagnostics
"""

import sys
import json
import shutil
import tempfile
import unittest
from pathlib import Path

# Add scripts/harness to sys.path
HARNESS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HARNESS_DIR))

from validate_theme import ThemeValidator
from inspect_env import EnvironmentInspector
from salla_harness import SallaHarness
from qualify_store import StoreQualifier
from validate_catalog import CatalogValidator
from verify_tracking import TrackingAuditor
from scan_secrets import SecretScanner


class TestSallaHarness(unittest.TestCase):
    def setUp(self):
        self.theme_root = HARNESS_DIR.parent.parent

    def test_validator_on_active_theme(self):
        validator = ThemeValidator(self.theme_root)
        valid, summary = validator.run()
        self.assertTrue(valid, f"Active theme validation failed: {summary.get('errors')}")
        self.assertEqual(len(summary.get("errors", [])), 0)
        self.assertGreaterEqual(len(summary.get("passed_checks", [])), 10)

    def test_validator_detects_missing_twilight_json(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            validator = ThemeValidator(tmp_path)
            valid, summary = validator.run()
            self.assertFalse(valid)
            self.assertTrue(any("twilight.json not found" in err for err in summary.get("errors", [])))

    def test_validator_detects_missing_component_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            tj = {
                "name": {"ar": "تجربة", "en": "Test"},
                "author_email": "test@example.com",
                "components": [
                    {"name": "ghost_component", "path": "home.non_existent_file"}
                ]
            }
            (tmp_path / "twilight.json").write_text(json.dumps(tj), encoding="utf-8")
            views_dir = tmp_path / "src" / "views" / "pages"
            views_dir.mkdir(parents=True)
            (views_dir / "index.twig").write_text("{% component home %}", encoding="utf-8")
            layout_dir = tmp_path / "src" / "views" / "layouts"
            layout_dir.mkdir(parents=True)
            (layout_dir / "master.twig").write_text("{% hook head %}{% hook 'body:end' %}{{ 'app.css' | asset }}", encoding="utf-8")

            validator = ThemeValidator(tmp_path)
            valid, summary = validator.run()
            self.assertFalse(valid)
            self.assertTrue(any("physical file missing" in err for err in summary.get("errors", [])))

    def test_validator_detects_banned_functions(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            tj = {
                "name": {"ar": "تجربة", "en": "Test"},
                "author_email": "test@example.com",
                "components": []
            }
            (tmp_path / "twilight.json").write_text(json.dumps(tj), encoding="utf-8")
            views_dir = tmp_path / "src" / "views" / "pages"
            views_dir.mkdir(parents=True)
            (views_dir / "index.twig").write_text("{% component home %}{{ salla_header() }}", encoding="utf-8")
            layout_dir = tmp_path / "src" / "views" / "layouts"
            layout_dir.mkdir(parents=True)
            (layout_dir / "master.twig").write_text("{% hook head %}{% hook 'body:end' %}{{ 'app.css' | asset }}", encoding="utf-8")

            validator = ThemeValidator(tmp_path)
            valid, summary = validator.run()
            self.assertFalse(valid)
            self.assertTrue(any("Banned Twig function 'salla_header()'" in err for err in summary.get("errors", [])))

    def test_env_inspector_finds_cli(self):
        inspector = EnvironmentInspector(self.theme_root)
        inspector.inspect_cli()
        self.assertIsNotNone(inspector.details.get("cli_version"))
        self.assertNotEqual(inspector.details.get("cli_version"), "unknown")

    def test_matrix_evaluation_states(self):
        harness = SallaHarness(self.theme_root)
        secret_pass = {"valid": True, "errors": [], "passed_checks": ["Clean"]}
        qualify_pass = {
            "valid": True,
            "project_type": "TYPE_B_BESPOKE_THEME",
            "engine": "TWILIGHT_TWIG_WEBPACK",
            "errors": [],
            "warnings": [],
        }
        val_pass = {"valid": True, "errors": [], "passed_checks": []}
        build_pass = {"valid": True, "errors": [], "passed_checks": []}
        env_pass = {
            "valid": True,
            "errors": [],
            "details": {
                "authenticated": True,
                "registered_themes": [{"id": "123", "name": "Theme", "status": "dev"}],
                "preview_daemon_active": False,
            }
        }
        git_pass = {"valid": True, "errors": [], "warnings": []}

        report = harness.evaluate_matrix(val_pass, build_pass, env_pass, git_pass, secret_pass, qualify_pass)
        self.assertEqual(report["overall_status"], "READY_FOR_PREVIEW")
        self.assertEqual(report["matrix"]["0_SECRETS_CLEAN"]["status"], "PASS")
        self.assertEqual(report["matrix"]["1_ENGINE_QUALIFIED"]["status"], "PASS")
        self.assertEqual(report["matrix"]["2_SYNTAX_VALID"]["status"], "PASS")
        self.assertEqual(report["matrix"]["8_STORE_VERIFIED"]["status"], "PENDING_CONFIRMATION")


class TestStoreQualifier(unittest.TestCase):
    def setUp(self):
        self.theme_root = HARNESS_DIR.parent.parent

    def test_detect_engine_legacy_twig_on_active_repo(self):
        qualifier = StoreQualifier(self.theme_root)
        engine = qualifier.detect_engine()
        self.assertEqual(engine, "TWILIGHT_TWIG_WEBPACK")

    def test_detect_engine_modern_react(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            (tmp_path / "app").mkdir()
            (tmp_path / "vite.config.js").write_text("// vite config", encoding="utf-8")
            qualifier = StoreQualifier(tmp_path)
            engine = qualifier.detect_engine()
            self.assertEqual(engine, "TWILIGHT_REACT_VITE")

    def test_classify_project_type(self):
        qualifier = StoreQualifier(self.theme_root)
        ptype = qualifier.classify_project_type()
        self.assertEqual(ptype, "TYPE_B_BESPOKE_THEME")

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            qualifier_a = StoreQualifier(tmp_path)
            ptype_a = qualifier_a.classify_project_type()
            self.assertEqual(ptype_a, "TYPE_A_PAID_THEME_CUSTOMIZATION")

    def test_check_type_a_prerequisites_pro_passes(self):
        qualifier = StoreQualifier(self.theme_root)
        meta = {
            "plan": "pro",
            "has_custom_domain": True,
            "has_design_permission": True,
        }
        qualifier.check_type_a_prerequisites(meta)
        self.assertEqual(len(qualifier.errors), 0)

    def test_check_type_a_prerequisites_basic_plan_fails(self):
        qualifier = StoreQualifier(self.theme_root)
        meta = {
            "plan": "basic",
            "has_custom_domain": False,
            "has_design_permission": False,
        }
        qualifier.check_type_a_prerequisites(meta)
        self.assertTrue(any("does not support custom CSS/JS" in err for err in qualifier.errors))


class TestCatalogValidator(unittest.TestCase):
    def setUp(self):
        self.validator = CatalogValidator()

    def test_valid_product_record(self):
        product = {
            "name": "Luxury Abaya Noir",
            "price": 450.0,
            "sale_price": 380.0,
            "quantity": 25,
            "images": ["https://cdn.example.com/abaya1.jpg"],
            "product_type": "physical",
        }
        valid = self.validator.validate_product_record(product, 0)
        self.assertTrue(valid)
        self.assertEqual(len(self.validator.errors), 0)

    def test_rejects_regular_price_key(self):
        product = {
            "name": "Classic Kaftan",
            "regular_price": 500.0,
            "quantity": 10,
            "images": ["https://cdn.example.com/k1.jpg"],
        }
        valid = self.validator.validate_product_record(product, 0)
        self.assertFalse(valid)
        self.assertTrue(any("uses 'regular_price'" in err for err in self.validator.errors))

    def test_rejects_negative_price(self):
        product = {
            "name": "Faulty Item",
            "price": -10.0,
            "quantity": 5,
        }
        valid = self.validator.validate_product_record(product, 0)
        self.assertFalse(valid)
        self.assertTrue(any("price cannot be negative" in err for err in self.validator.errors))

    def test_warns_on_missing_images_and_quantity(self):
        product = {
            "name": "Item Without Photos",
            "price": 120.0,
        }
        valid = self.validator.validate_product_record(product, 0)
        self.assertTrue(valid)
        self.assertTrue(any("no images attached" in w for w in self.validator.warnings))
        self.assertTrue(any("no quantity specified" in w for w in self.validator.warnings))

    def test_pilot_batch_enforcement(self):
        products = [
            {"name": f"Product {i}", "price": 100 + i, "quantity": 10, "images": ["https://img.jpg"]}
            for i in range(10)
        ]
        valid, summary = self.validator.validate_catalog(products)
        self.assertTrue(valid)
        self.assertTrue(any("PILOT BATCH WARNING" in w for w in summary.get("warnings", [])))

    def test_empty_catalog_fails(self):
        valid, summary = self.validator.validate_catalog([])
        self.assertFalse(valid)
        self.assertTrue(any("0 product records" in err for err in summary.get("errors", [])))


class TestTrackingAuditor(unittest.TestCase):
    def setUp(self):
        self.theme_root = HARNESS_DIR.parent.parent
        self.auditor = TrackingAuditor(self.theme_root)

    def test_audit_custom_js_event_listeners(self):
        valid, summary = self.auditor.run()
        self.assertTrue(valid)

    def test_audit_tracking_configuration_dedup_pass(self):
        config = {
            "meta": {"pixel_id": "123456789", "has_capi": True, "event_deduplication": True},
            "snapchat": {"pixel_id": "snap-987", "has_capi": True, "event_deduplication": True},
            "tiktok": {"pixel_id": "tt-456", "has_capi": False},
            "thank_you_page_refresh_guarded": True,
        }
        valid, summary = self.auditor.run(config)
        self.assertTrue(valid)
        self.assertEqual(len(summary.get("errors", [])), 0)
        self.assertGreaterEqual(len(summary.get("passed_checks", [])), 4)

    def test_audit_tracking_detects_missing_deduplication(self):
        config = {
            "meta": {"pixel_id": "123456789", "has_capi": True, "event_deduplication": False},
        }
        valid, summary = self.auditor.run(config)
        self.assertFalse(valid)
        self.assertTrue(any("event_id deduplication is unverified" in err for err in summary.get("errors", [])))


class TestSecretScanner(unittest.TestCase):
    def setUp(self):
        self.theme_root = HARNESS_DIR.parent.parent

    def test_active_repo_secrets_clean(self):
        scanner = SecretScanner(self.theme_root)
        valid, summary = scanner.run()
        self.assertTrue(valid, f"Secret scanner reported errors in active repo: {summary.get('errors')}")
        self.assertEqual(len(summary.get("errors", [])), 0)

    def test_detects_unmasked_access_token(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            leaked_file = tmp_path / "leaked_doc.md"
            token_query = "access_" + "token="
            leaked_file.write_text(f"Visit https://store.salla.sa/?{token_query}TEST_SAMPLE_TOKEN_SECRET_1234567890", encoding="utf-8")
            scanner = SecretScanner(tmp_path)
            valid, summary = scanner.run()
            self.assertFalse(valid)
            self.assertTrue(any("Unmasked Salla access_token detected" in err for err in summary.get("errors", [])))


if __name__ == "__main__":
    unittest.main()
