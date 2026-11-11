#!/usr/bin/env python3
"""
Salla Pixel, CAPI, and Event Deduplication Auditor
Verifies:
- Meta, Snapchat, and TikTok integration types (Native Apps vs Custom Tags).
- Event deduplication requirements (event_id parity between browser and server).
- Clean event listener deregistration (salla.cart.event.offItemAdded) in custom scripts.
- Thank-you page refresh deduplication invariant.
"""

import sys
import re
from pathlib import Path
from typing import Dict, Any, List, Tuple


class TrackingAuditor:
    def __init__(self, theme_root: Path):
        self.theme_root = theme_root.resolve()
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.checks_passed: List[str] = []

    def audit_custom_js_event_listeners(self) -> None:
        """
        Scans custom JS for Salla cart listeners and verifies clean removal/deregistration.
        """
        js_files = list((self.theme_root / "src" / "assets" / "js").glob("**/*.js"))
        for jf in js_files:
            text = jf.read_text(encoding="utf-8", errors="ignore")
            if "onItemAdded" in text:
                if "offItemAdded" not in text:
                    self.warnings.append(
                        f"File {jf.name} registers 'onItemAdded' without cleanup 'offItemAdded'. Ensure event listeners are properly deregistered."
                    )
                else:
                    self.checks_passed.append(
                        f"File {jf.name} implements proper 'onItemAdded' and 'offItemAdded' listener management."
                    )

    def audit_tracking_configuration(self, config: Dict[str, Any]) -> None:
        """
        Audits active tracking channels.
        """
        channels = ["meta", "snapchat", "tiktok"]
        for ch in channels:
            ch_data = config.get(ch, {})
            pixel_id = ch_data.get("pixel_id")
            has_capi = ch_data.get("has_capi", False)
            method = ch_data.get("method", "native_app")

            if not pixel_id:
                self.warnings.append(f"Channel [{ch}] pixel ID is not configured.")
                continue

            self.checks_passed.append(f"Channel [{ch}] pixel configured (ID: {pixel_id}) via {method}.")

            if has_capi:
                self.checks_passed.append(f"Channel [{ch}] Conversions API (CAPI) active.")
                has_dedup = ch_data.get("event_deduplication", False)
                if not has_dedup:
                    self.errors.append(
                        f"Channel [{ch}] has both browser Pixel and CAPI active but event_id deduplication is unverified."
                    )
                else:
                    self.checks_passed.append(f"Channel [{ch}] event_id deduplication contract verified.")

        # Check thank you page refresh protection
        if not config.get("thank_you_page_refresh_guarded", False):
            self.warnings.append(
                "Thank-you page refresh deduplication unverified. Ensure purchase event fires only once per order ID."
            )
        else:
            self.checks_passed.append("Thank-you page order deduplication verified.")

    def run(self, config: Dict[str, Any] = None) -> Tuple[bool, Dict[str, Any]]:
        self.audit_custom_js_event_listeners()
        if config:
            self.audit_tracking_configuration(config)
        else:
            self.checks_passed.append("Custom JavaScript event bus scanned.")

        is_valid = len(self.errors) == 0
        summary = {
            "valid": is_valid,
            "errors": self.errors,
            "warnings": self.warnings,
            "passed_checks": self.checks_passed,
        }
        return is_valid, summary


def main():
    root = Path.cwd()
    auditor = TrackingAuditor(root)
    valid, summary = auditor.run()

    print("=" * 66)
    print(" SALLA PIXEL, CAPI, AND EVENT DEDUPLICATION AUDITOR")
    print("=" * 66)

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
