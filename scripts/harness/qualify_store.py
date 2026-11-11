#!/usr/bin/env python3
"""
Salla Store and Project Pre-Flight Qualification Inspector
Detects theme engine (React/Vite vs Twig/Webpack), project classification
(Type A Paid Theme Customization vs Type B Bespoke Theme Engineering),
and enforces account prerequisite checklists.
"""

import sys
import json
from pathlib import Path
from typing import Dict, Any, List, Tuple


class StoreQualifier:
    def __init__(self, theme_root: Path):
        self.theme_root = theme_root.resolve()
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.checks_passed: List[str] = []
        self.details: Dict[str, Any] = {}

    def detect_engine(self) -> str:
        # Check for Twilight React (Vite, app/ directory)
        has_app_dir = (self.theme_root / "app").is_dir()
        has_vite_config = (
            (self.theme_root / "vite.config.js").exists()
            or (self.theme_root / "vite.config.ts").exists()
        )
        has_twig_views = (self.theme_root / "src" / "views").is_dir()
        has_webpack = (self.theme_root / "webpack.config.js").exists()

        if has_app_dir and has_vite_config:
            engine = "TWILIGHT_REACT_VITE"
            self.checks_passed.append("Detected modern Salla Twilight React engine (Vite + app/)")
        elif has_twig_views and has_webpack:
            engine = "TWILIGHT_TWIG_WEBPACK"
            self.checks_passed.append("Detected legacy Salla Twilight Twig engine (Webpack + src/views/)")
            self.warnings.append(
                "Theme runs on legacy Twig architecture. Be aware Salla Twilight transitioned to React in late 2026."
            )
        elif not has_twig_views and not has_app_dir:
            engine = "EXTERNAL_PAID_THEME_INSPECTION"
            self.checks_passed.append(
                "No local theme source detected. Classified as Project Type A (Paid Theme CSS/JS Customization)."
            )
        else:
            engine = "HYBRID_OR_UNKNOWN"
            self.warnings.append("Ambiguous theme structure detected.")

        self.details["engine"] = engine
        return engine

    def classify_project_type(self) -> str:
        # If repository has twilight.json, package.json, and theme registration, it is Type B
        has_twilight_json = (self.theme_root / "twilight.json").exists()
        has_package_json = (self.theme_root / "package.json").exists()

        if has_twilight_json and has_package_json:
            p_type = "TYPE_B_BESPOKE_THEME"
            self.checks_passed.append(
                "Project classified as Type B (Bespoke Salla Theme Development with local source code)."
            )
        else:
            p_type = "TYPE_A_PAID_THEME_CUSTOMIZATION"
            self.checks_passed.append(
                "Project classified as Type A (Paid Theme Customization via Merchant Dashboard & Custom CSS/JS)."
            )

        self.details["project_type"] = p_type
        return p_type

    def check_type_a_prerequisites(self, merchant_meta: Dict[str, Any]) -> None:
        """
        Validates merchant account eligibility for CSS/JS customization.
        """
        plan = merchant_meta.get("plan", "").lower()
        has_custom_domain = merchant_meta.get("has_custom_domain", False)
        has_design_permission = merchant_meta.get("has_design_permission", False)

        if plan in ["pro", "special", "plus"]:
            self.checks_passed.append(f"Subscription plan '{plan}' qualifies for code customization.")
        elif plan:
            self.errors.append(
                f"Store plan '{plan}' does not support custom CSS/JS. Salla Pro or Special subscription required."
            )
        else:
            self.warnings.append("Store plan unconfirmed. Verify store runs Salla Pro or Special.")

        if has_custom_domain:
            self.checks_passed.append("Active custom domain verified.")
        else:
            self.warnings.append("Custom domain not confirmed. Custom domain required for production launch.")

        if has_design_permission:
            self.checks_passed.append("Staff account has verified 'Store Design' permissions.")
        else:
            self.warnings.append("Staff permissions unverified. Request 'Store Design' permission from merchant.")

    def run(self, merchant_meta: Dict[str, Any] = None) -> Tuple[bool, Dict[str, Any]]:
        self.detect_engine()
        p_type = self.classify_project_type()

        if p_type == "TYPE_A_PAID_THEME_CUSTOMIZATION" and merchant_meta:
            self.check_type_a_prerequisites(merchant_meta)

        is_valid = len(self.errors) == 0
        summary = {
            "valid": is_valid,
            "project_type": self.details.get("project_type"),
            "engine": self.details.get("engine"),
            "errors": self.errors,
            "warnings": self.warnings,
            "passed_checks": self.checks_passed,
            "details": self.details,
        }
        return is_valid, summary


def main():
    root = Path.cwd()
    if len(sys.argv) > 1:
        root = Path(sys.argv[1])

    qualifier = StoreQualifier(root)
    valid, summary = qualifier.run()

    print("=" * 66)
    print(" SALLA PROJECT AND STORE PRE-FLIGHT QUALIFIER")
    print("=" * 66)
    print(f"Project Type: {summary.get('project_type')}")
    print(f"Theme Engine: {summary.get('engine')}")
    print()

    for p in summary["passed_checks"]:
        print(f"[PASS] {p}")
    for w in summary["warnings"]:
        print(f"[WARN] {w}")
    for e in summary["errors"]:
        print(f"[FAIL] {e}")

    print("=" * 66)
    sys.exit(0 if valid else 1)


if __name__ == "__main__":
    main()
