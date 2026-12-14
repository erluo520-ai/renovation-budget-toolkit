#!/usr/bin/env python3
"""Renovation Budget Toolkit.

A small, dependency-free CLI for home-renovation budget estimation.
Reads a CSV of budget line items and prints a category summary with
optional management / design fees.

CSV columns: category,name,unit,quantity,unit_price
Example:     Demolition,Wall removal,m2,12.5,45

Usage:
    python3 budget.py items.csv
    python3 budget.py items.csv --management-rate 0.05 --design-rate 0.05
    python3 budget.py items.csv --json
"""

import argparse
import csv
import json
import sys
from collections import OrderedDict


def load_items(path):
    items = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"category", "name", "unit", "quantity", "unit_price"}
        if reader.fieldnames is None or not required.issubset(
            {h.strip() for h in reader.fieldnames}
        ):
            raise ValueError(
                "CSV must have columns: category,name,unit,quantity,unit_price"
            )
        for lineno, row in enumerate(reader, start=2):
            try:
                quantity = float(row["quantity"])
                unit_price = float(row["unit_price"])
            except (TypeError, ValueError):
                raise ValueError(f"line {lineno}: quantity/unit_price not numeric")
            items.append(
                {
                    "category": row["category"].strip(),
                    "name": row["name"].strip(),
                    "unit": row["unit"].strip(),
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "amount": round(quantity * unit_price, 2),
                }
            )
    return items


def summarize(items, management_rate=0.0, design_rate=0.0):
    categories = OrderedDict()
    for item in items:
        categories.setdefault(item["category"], []).append(item)
    subtotal = round(sum(i["amount"] for i in items), 2)
    management_fee = round(subtotal * management_rate, 2)
    design_fee = round(subtotal * design_rate, 2)
    total = round(subtotal + management_fee + design_fee, 2)
    return {
        "categories": {
            name: {
                "items": rows,
                "subtotal": round(sum(r["amount"] for r in rows), 2),
            }
            for name, rows in categories.items()
        },
        "subtotal": subtotal,
        "management_fee": management_fee,
        "design_fee": design_fee,
        "total": total,
    }


def print_report(summary):
    for category, data in summary["categories"].items():
        print(f"\n[{category}]")
        for item in data["items"]:
            print(
                f"  {item['name']:<28} {item['quantity']:>10g} {item['unit']:<6}"
                f" x {item['unit_price']:>10.2f} = {item['amount']:>12.2f}"
            )
        print(f"  {'Subtotal':<28} {'':>10} {'':<6}   {'':>10}   {data['subtotal']:>12.2f}")
    print("\n" + "-" * 72)
    print(f"Subtotal:        {summary['subtotal']:>12.2f}")
    if summary["management_fee"]:
        print(f"Management fee:  {summary['management_fee']:>12.2f}")
    if summary["design_fee"]:
        print(f"Design fee:      {summary['design_fee']:>12.2f}")
    print(f"TOTAL:           {summary['total']:>12.2f}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Home renovation budget estimator")
    parser.add_argument("csv_file", help="CSV file of budget line items")
    parser.add_argument("--management-rate", type=float, default=0.0,
                        help="management fee rate, e.g. 0.05 for 5%%")
    parser.add_argument("--design-rate", type=float, default=0.0,
                        help="design fee rate, e.g. 0.05 for 5%%")
    parser.add_argument("--json", action="store_true", help="output JSON")
    args = parser.parse_args(argv)

    try:
        items = load_items(args.csv_file)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    summary = summarize(items, args.management_rate, args.design_rate)
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print_report(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
