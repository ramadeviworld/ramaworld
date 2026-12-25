# Order Data Processing — Independent Demonstration

> Synthetic example data only. This is a demonstration, not client work.

## Processing results
- Source rows: 24
- Accepted rows: 20
- Rows requiring correction: 4
- Completed orders included in revenue: 18

## Completed revenue by region
| Region | Revenue |
|---|---:|
| East | 180.25 |
| North | 97.00 |
| South | 258.25 |
| West | 214.50 |

## Quality controls
- unique non-empty order ID
- ISO date
- positive integer quantity
- non-negative decimal unit price
- region and product required
- status must be Completed, Pending or Cancelled

Rows with validation issues are excluded from the cleaned output and listed in `exceptions.csv` with their source row and issue codes.
Revenue includes only rows marked Completed. Pending and Cancelled orders are retained in the cleaned file but excluded from completed revenue.

## Files
- `sample_orders.csv`: synthetic source data
- `cleaned_orders.csv`: accepted and normalized rows
- `exceptions.csv`: rejected rows and reasons
- `quality_report.json`: machine-readable counts and summary
- `summary_report.md`: this report
- `process_orders.py`: reproducible processing script
