import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from budget import load_items, summarize


def write_csv(text):
    fd, path = tempfile.mkstemp(suffix=".csv")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    return path


class LoadItemsTest(unittest.TestCase):
    def test_spaced_header_and_blank_lines(self):
        path = write_csv(
            "category, name, unit, quantity, unit_price\n"
            "Masonry, Wall plastering, m2, 120, 38\n"
            "\n"
            "Painting, Primer and paint, m2, 210, 32\n"
        )
        self.addCleanup(os.unlink, path)
        items = load_items(path)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["amount"], 4560.00)

    def test_negative_quantity_rejected(self):
        path = write_csv(
            "category,name,unit,quantity,unit_price\n"
            "Masonry,Plastering,m2,-1,38\n"
        )
        self.addCleanup(os.unlink, path)
        with self.assertRaises(ValueError):
            load_items(path)

    def test_missing_column_rejected(self):
        path = write_csv("category,name,quantity\nMasonry,Plastering,1\n")
        self.addCleanup(os.unlink, path)
        with self.assertRaises(ValueError):
            load_items(path)


class SummarizeTest(unittest.TestCase):
    def test_category_subtotals_and_fees(self):
        items = [
            {"category": "A", "name": "x", "unit": "m2",
             "quantity": 2, "unit_price": 50, "amount": 100.0},
            {"category": "B", "name": "y", "unit": "m2",
             "quantity": 1, "unit_price": 100, "amount": 100.0},
        ]
        summary = summarize(items, management_rate=0.05, design_rate=0.05)
        self.assertEqual(summary["subtotal"], 200.0)
        self.assertEqual(summary["management_fee"], 10.0)
        self.assertEqual(summary["total"], 220.0)
        self.assertEqual(list(summary["categories"]), ["A", "B"])

    def test_negative_fee_rate_rejected(self):
        with self.assertRaises(ValueError):
            summarize([], management_rate=-0.05)


if __name__ == "__main__":
    unittest.main()
