#!/usr/bin/env python3
"""
Salla Product Catalog and Ingestion Validator
Enforces Salla API v2 rules for product creation:
- 'price' for base price, 'sale_price' for discount (bans 'regular_price' in creation payloads).
- At least one image required (or product remains hidden).
- Quantity required (or product marks as out of stock).
- Valid product_type required (warns that product type is immutable after creation).
- Recommends the 5-product pilot checkpoint before full 100-product batch execution.
"""

import sys
import json
from pathlib import Path
from typing import Dict, Any, List, Tuple


class CatalogValidator:
    def __init__(self):
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.checks_passed: List[str] = []

    def validate_product_record(self, item: Dict[str, Any], index: int) -> bool:
        record_id = item.get("sku") or item.get("name") or f"Index {index}"
        valid = True

        # 1. Product Name
        name = item.get("name")
        if not name:
            self.errors.append(f"Product [{record_id}] missing mandatory 'name'")
            valid = False
        else:
            self.checks_passed.append(f"Product [{record_id}] has valid name: '{name}'")

        # 2. Price Payload Key Check
        if "regular_price" in item and "price" not in item:
            self.errors.append(
                f"Product [{record_id}] uses 'regular_price'. Salla API creation requires 'price' for base price."
            )
            valid = False
        elif "price" not in item:
            self.errors.append(f"Product [{record_id}] missing mandatory 'price'")
            valid = False
        else:
            try:
                base_price = float(item["price"])
                if base_price < 0:
                    self.errors.append(f"Product [{record_id}] price cannot be negative")
                    valid = False
            except (ValueError, TypeError):
                self.errors.append(f"Product [{record_id}] invalid numeric price: {item['price']}")
                valid = False

        # 3. Sale Price Check
        if "sale_price" in item and item["sale_price"] is not None:
            try:
                sale_price = float(item["sale_price"])
                base_price = float(item.get("price", 0))
                if sale_price >= base_price:
                    self.warnings.append(
                        f"Product [{record_id}] sale_price ({sale_price}) is >= base price ({base_price})."
                    )
            except (ValueError, TypeError):
                self.errors.append(f"Product [{record_id}] invalid numeric sale_price: {item['sale_price']}")
                valid = False

        # 4. Images Requirement Check (Product hidden if empty)
        images = item.get("images")
        if not images or not isinstance(images, list) or len(images) == 0:
            self.warnings.append(
                f"Product [{record_id}] has no images attached. Salla keeps products hidden until at least one image exists."
            )

        # 5. Quantity / Stock Check
        quantity = item.get("quantity")
        if quantity is None:
            self.warnings.append(
                f"Product [{record_id}] has no quantity specified. Product will be marked out of stock by default."
            )

        # 6. Product Type Check (Immutable after creation)
        p_type = item.get("product_type") or item.get("type")
        valid_types = ["physical", "digital", "service", "food", "booking"]
        if not p_type:
            self.warnings.append(
                f"Product [{record_id}] missing 'product_type'. Defaulting to physical. Note: product type cannot be changed after creation."
            )
        elif str(p_type).lower() not in valid_types:
            self.warnings.append(
                f"Product [{record_id}] unrecognized product_type: '{p_type}'. Expected one of {valid_types}."
            )

        return valid

    def validate_catalog(self, products: List[Dict[str, Any]]) -> Tuple[bool, Dict[str, Any]]:
        total = len(products)
        if total == 0:
            self.errors.append("Catalog payload contains 0 product records.")
            return False, {"valid": False, "errors": self.errors, "warnings": self.warnings}

        if total > 5:
            self.warnings.append(
                f"PILOT BATCH WARNING: Catalog size is {total} products. Execute a 5-product pilot import first to verify variants, images, and tax before full batch."
            )

        all_valid = True
        for idx, item in enumerate(products):
            record_valid = self.validate_product_record(item, idx)
            if not record_valid:
                all_valid = False

        summary = {
            "valid": all_valid and len(self.errors) == 0,
            "total_products": total,
            "errors": self.errors,
            "warnings": self.warnings,
            "passed_checks": self.checks_passed,
        }
        return summary["valid"], summary


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_catalog.py <path_to_products.json>")
        sys.exit(1)

    file_path = Path(sys.argv[1])
    if not file_path.exists():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    products = data if isinstance(data, list) else data.get("products", [])
    validator = CatalogValidator()
    valid, summary = validator.validate_catalog(products)

    print("=" * 66)
    print(" SALLA PRODUCT CATALOG VALIDATOR")
    print("=" * 66)
    print(f"Total Products Evaluated: {summary['total_products']}")
    print(f"Status: {'VALID' if valid else 'INVALID'}")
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
