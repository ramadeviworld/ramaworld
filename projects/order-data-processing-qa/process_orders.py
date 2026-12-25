#!/usr/bin/env python3
"""Deterministic sample order-data pipeline. Uses only Python standard library."""
from __future__ import annotations
import argparse, csv, json
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

REQUIRED = ["order_id", "order_date", "region", "product", "quantity", "unit_price", "status"]

def process(source: Path, outdir: Path) -> dict:
    outdir.mkdir(parents=True, exist_ok=True)
    cleaned, exceptions, seen = [], [], set()
    with source.open("r", newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        headers = [h.strip().lower() for h in (reader.fieldnames or [])]
        if headers != REQUIRED:
            raise ValueError(f"Expected headers exactly: {REQUIRED}; got: {headers}")
        for line_no, raw in enumerate(reader, start=2):
            row = {k: (raw.get(k) or "").strip() for k in REQUIRED}
            issues = []
            if not row["order_id"]: issues.append("missing_order_id")
            elif row["order_id"] in seen: issues.append("duplicate_order_id")
            else: seen.add(row["order_id"])
            try: date.fromisoformat(row["order_date"])
            except ValueError: issues.append("invalid_order_date")
            try:
                qty = int(row["quantity"])
                if qty <= 0: issues.append("quantity_must_be_positive")
            except ValueError:
                qty = None
                issues.append("invalid_quantity")
            try:
                price = Decimal(row["unit_price"])
                if price < 0: issues.append("unit_price_must_not_be_negative")
            except InvalidOperation:
                price = None
                issues.append("invalid_unit_price")
            if not row["region"]: issues.append("missing_region")
            if not row["product"]: issues.append("missing_product")
            if row["status"].lower() not in {"completed", "pending", "cancelled"}:
                issues.append("unknown_status")
            if issues:
                exceptions.append({"source_row": line_no, "order_id": row["order_id"],
                                   "issues": ";".join(issues)})
                continue
            row["quantity"] = qty
            row["unit_price"] = str(price.quantize(Decimal("0.01")))
            row["line_total"] = str((price * qty).quantize(Decimal("0.01")))
            cleaned.append(row)

    with (outdir/"cleaned_orders.csv").open("w", newline="", encoding="utf-8") as fh:
        fields = REQUIRED + ["line_total"]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader(); writer.writerows(cleaned)
    with (outdir/"exceptions.csv").open("w", newline="", encoding="utf-8") as fh:
        fields = ["source_row", "order_id", "issues"]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader(); writer.writerows(exceptions)

    revenue_by_region = defaultdict(Decimal)
    completed_count = 0
    for row in cleaned:
        if row["status"].lower() == "completed":
            revenue_by_region[row["region"]] += Decimal(row["line_total"])
            completed_count += 1
    summary = {
        "source_rows": rows_in_source(source),
        "accepted_rows": len(cleaned),
        "exception_rows": len(exceptions),
        "completed_orders": completed_count,
        "completed_revenue_by_region": {
            k: str(v.quantize(Decimal("0.01"))) for k, v in sorted(revenue_by_region.items())
        },
        "validation_rules": [
            "unique non-empty order ID", "ISO date", "positive integer quantity",
            "non-negative decimal unit price", "region and product required",
            "status must be Completed, Pending or Cancelled"
        ]
    }
    (outdir/"quality_report.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    report = [
        "# Order Data Processing — Independent Demonstration",
        "",
        "> Synthetic example data only. This is a demonstration, not client work.",
        "",
        "## Processing results",
        f"- Source rows: {summary['source_rows']}",
        f"- Accepted rows: {summary['accepted_rows']}",
        f"- Rows requiring correction: {summary['exception_rows']}",
        f"- Completed orders included in revenue: {summary['completed_orders']}",
        "",
        "## Completed revenue by region",
        "| Region | Revenue |",
        "|---|---:|",
    ]
    report += [f"| {k} | {v} |" for k, v in summary["completed_revenue_by_region"].items()]
    report += [
        "",
        "## Quality controls",
        *[f"- {rule}" for rule in summary["validation_rules"]],
        "",
        "Rows with validation issues are excluded from the cleaned output and listed in `exceptions.csv` with their source row and issue codes.",
        "Revenue includes only rows marked Completed. Pending and Cancelled orders are retained in the cleaned file but excluded from completed revenue.",
        "",
        "## Files",
        "- `sample_orders.csv`: synthetic source data",
        "- `cleaned_orders.csv`: accepted and normalized rows",
        "- `exceptions.csv`: rejected rows and reasons",
        "- `quality_report.json`: machine-readable counts and summary",
        "- `summary_report.md`: this report",
        "- `process_orders.py`: reproducible processing script",
    ]
    (outdir/"summary_report.md").write_text("\n".join(report)+"\n", encoding="utf-8")
    return summary

def rows_in_source(path: Path) -> int:
    with path.open("r", newline="", encoding="utf-8-sig") as fh:
        return max(sum(1 for _ in csv.reader(fh))-1, 0)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="sample_orders.csv")
    parser.add_argument("--output-dir", default="output")
    args = parser.parse_args()
    result = process(Path(args.input), Path(args.output_dir))
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
