# Order Data Processing — Independent Demonstration

**Status:** independent proof-of-work using synthetic records; not client work.

## Purpose
Show a repeatable process for validating structured business data, normalizing valid records, isolating exceptions and producing a concise operational summary.

## Run
Requires Python 3.9+ and only the standard library.

```bash
python process_orders.py --input sample_orders.csv --output-dir output
python -m unittest test_process_orders.py
```

## Outputs
- `output/cleaned_orders.csv`
- `output/exceptions.csv`
- `output/quality_report.json`
- `output/summary_report.md`

## Controls
- Required headers are checked before processing.
- Order IDs must be unique.
- Dates must be ISO-formatted.
- Quantities must be positive integers.
- Prices must be non-negative decimal values.
- Invalid rows are not silently dropped: each is listed with its source row and issue codes.
- Revenue is calculated only for Completed orders.
- Decimal arithmetic avoids floating-point currency rounding errors.

## Limitations
This sample uses a small, synthetic CSV. It does not establish performance on scanned PDFs, large datasets, client systems, live integrations or regulated data. Those require separate scoped tests and client-approved access.
