#!/usr/bin/env python3
"""Unit tests for the order-data-processing-qa demonstration."""
from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from process_orders import process


class TestProcessOrders(unittest.TestCase):
    """Verify deterministic processing, exception isolation, and validation rules."""

    def test_sample_orders_reproducible(self) -> None:
        sample_path = Path(__file__).parent / "sample_orders.csv"
        with tempfile.TemporaryDirectory() as tmpdir:
            outdir = Path(tmpdir)
            summary = process(sample_path, outdir)

            self.assertEqual(summary["source_rows"], 24)
            self.assertEqual(summary["accepted_rows"], 20)
            self.assertEqual(summary["exception_rows"], 4)
            self.assertEqual(summary["completed_orders"], 18)
            self.assertEqual(
                summary["completed_revenue_by_region"],
                {
                    "East": "180.25",
                    "North": "97.00",
                    "South": "258.25",
                    "West": "214.50",
                },
            )
            for fname in (
                "cleaned_orders.csv",
                "exceptions.csv",
                "quality_report.json",
                "summary_report.md",
            ):
                self.assertTrue((outdir / fname).is_file())

    def test_invalid_headers_raise_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_csv = Path(tmpdir) / "bad.csv"
            bad_csv.write_text("id,date\n1,2026-01-01\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                process(bad_csv, Path(tmpdir) / "out")

    def test_validation_issues_isolated_to_exceptions(self) -> None:
        rows = [
            ["ORD-1", "2026-01-10", "North", "Widget", "2", "10.50", "Completed"],
            ["ORD-1", "2026-01-11", "North", "Widget", "1", "10.50", "Completed"],  # duplicate
            ["", "bad-date", "", "", "0", "-5.00", "Shipped"],  # multiple errors
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            src = Path(tmpdir) / "orders.csv"
            with src.open("w", newline="", encoding="utf-8") as fh:
                writer = csv.writer(fh)
                writer.writerow(
                    ["order_id", "order_date", "region", "product", "quantity", "unit_price", "status"]
                )
                writer.writerows(rows)

            outdir = Path(tmpdir) / "out"
            summary = process(src, outdir)
            self.assertEqual(summary["source_rows"], 3)
            self.assertEqual(summary["accepted_rows"], 1)
            self.assertEqual(summary["exception_rows"], 2)

            with (outdir / "exceptions.csv").open("r", encoding="utf-8") as fh:
                exc_rows = list(csv.DictReader(fh))
            self.assertEqual(exc_rows[0]["issues"], "duplicate_order_id")
            self.assertEqual(
                exc_rows[1]["issues"],
                "missing_order_id;invalid_order_date;quantity_must_be_positive;unit_price_must_not_be_negative;missing_region;missing_product;unknown_status",
            )


if __name__ == "__main__":
    unittest.main()
