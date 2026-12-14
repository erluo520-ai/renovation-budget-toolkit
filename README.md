# Renovation Budget Toolkit

A small, dependency-free command-line tool for home-renovation budget
estimation, built from real interior-design practice. Feed it a CSV of
budget line items and it prints a per-category summary with optional
management and design fees.

## Why

Renovation budgets are usually maintained in spreadsheets where totals,
category subtotals, and fee rates drift out of sync. This tool keeps the
line items in a plain CSV (easy to version, diff, and generate from other
tools) and computes every total deterministically.

## Usage

```bash
python3 budget.py examples/sample_items.csv
python3 budget.py items.csv --management-rate 0.05 --design-rate 0.05
python3 budget.py items.csv --json
```

CSV format (header required):

```csv
category,name,unit,quantity,unit_price
Demolition,Wall removal,m2,12.5,45
Masonry,Wall plastering,m2,120,38
```

Example output (sample data, 5% management + 5% design fee):

```text
Subtotal:            22147.50
Management fee:       1107.38
Design fee:           1107.38
TOTAL:               24362.26
```

## Features

- Per-category subtotals in input order
- Management / design fee rates applied to the subtotal
- Human-readable report or JSON output for downstream tooling
- Tolerates spaced CSV headers and blank lines; rejects negative
  quantities, prices, and fee rates with a clear error
- Zero dependencies, Python 3.8+

## Tests

```bash
python3 -m unittest discover -s tests
```

## Roadmap

- Quota-library import (standard unit-price tables)
- Main-materials list with specification-based aggregation
- Client-facing export (values-only spreadsheet + PDF)

## License

MIT
