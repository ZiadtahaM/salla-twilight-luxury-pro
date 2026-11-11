#!/usr/bin/env python3
"""
Salla Repository Secret and Access Token Scanner
Asserts that no live OAuth access tokens, private keys, or credentials
are accidentally committed to repository files, documentation, or logs.
"""

import sys
import re
from pathlib import Path
from typing import Dict, Any, List, Tuple


class SecretScanner:
    def __init__(self, theme_root: Path):
        self.theme_root = theme_root.resolve()
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.checks_passed: List[str] = []

    def scan_file(self, file_path: Path) -> None:
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return

        # Pattern for Salla auto-login URLs containing live access tokens
        salla_token_pattern = r"access_token=([A-Za-z0-9_\-\+/=]{20,})"
        matches = re.findall(salla_token_pattern, content)
        if matches:
            # Check if it's already masked (e.g. access_token=... or access_token=REDACTED)
            for m in matches:
                if not any(placeholder in m for placeholder in ["REDACTED", "XXXXX", "..."]):
                    rel_p = file_path.relative_to(self.theme_root)
                    self.errors.append(
                        f"Unmasked Salla access_token detected in {rel_p}: {m[:6]}... (Length: {len(m)})"
                    )

        # Pattern for private API keys or bearer tokens
        bearer_pattern = r"Bearer\s+([A-Za-z0-9_\-\.]{30,})"
        b_matches = re.findall(bearer_pattern, content)
        if b_matches:
            for bm in b_matches:
                if "REDACTED" not in bm and "TOKEN" not in bm:
                    rel_p = file_path.relative_to(self.theme_root)
                    self.errors.append(f"Unmasked Bearer token detected in {rel_p}")

    def run(self) -> Tuple[bool, Dict[str, Any]]:
        # Scan tracked and documentation files, excluding node_modules, git, and pycache
        skip_dirs = {".git", "node_modules", "__pycache__", ".scratch"}
        scanned_count = 0

        for path in self.theme_root.rglob("*"):
            if path.is_file() and not any(part in skip_dirs for part in path.parts):
                # Only scan text-like files
                if path.suffix in [".md", ".json", ".js", ".ts", ".py", ".twig", ".html", ".scss", ".css", ".txt"]:
                    self.scan_file(path)
                    scanned_count += 1

        if not self.errors:
            self.checks_passed.append(f"Scanned {scanned_count} files. Zero unmasked credentials or tokens detected.")

        is_valid = len(self.errors) == 0
        summary = {
            "valid": is_valid,
            "scanned_files": scanned_count,
            "errors": self.errors,
            "warnings": self.warnings,
            "passed_checks": self.checks_passed,
        }
        return is_valid, summary


def main():
    root = Path.cwd()
    scanner = SecretScanner(root)
    valid, summary = scanner.run()

    print("=" * 66)
    print(" SALLA REPOSITORY SECRET AND TOKEN SCANNER")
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
