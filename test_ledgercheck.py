import csv
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from ledgercheck import parse_amount, normalize_digits, validate, main

class LedgerCheckTests(unittest.TestCase):
    def test_arabic_and_persian_digits(self):
        self.assertEqual(parse_amount("١٬٢٣٤٫٥٦٧"), Decimal("1234.567"))
        self.assertEqual(parse_amount("۱۲۳٫۴۵"), Decimal("123.45"))
        self.assertEqual(normalize_digits("٠٠١٢"), "0012")

    def test_bad_amounts(self):
        for value in ("1,25", "1.2345", "1e3", "NaN", "1,00,0", "", "1 234"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_amount(value)
        self.assertEqual(parse_amount("-1,234.50", 2), Decimal("-1234.50"))

    def test_duplicate_reference_and_invalid_values(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "test.csv"
            with path.open("w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerows([
                    ["reference", "amount", "currency"],
                    ["0012", "10.500", "OMR"],
                    ["٠٠١٢", "10.500", "omr"],
                    ["12", "10.500", "OMR"],
                    ["0012", "10.00", "USD"],
                    ["", "2.0001", "x"],
                ])
            result = validate(path)
            self.assertEqual(result["rows"], 5)
            self.assertEqual(result["issue_count"], 4)
            self.assertIn({"lines": [2, 3], "issue": "repeated_reference"}, result["issues"])
            self.assertNotIn("0012", str(result))

    def test_malformed_csv(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "broken.csv"
            path.write_text("reference,amount,currency\n0012,6\n", encoding="utf-8")
            self.assertEqual(validate(path)["issues"], [{"line": 2, "issue": "column_count"}])
            path.write_text("wrong,amount,currency\n", encoding="utf-8")
            self.assertEqual(main([str(path)]), 2)

if __name__ == "__main__":
    unittest.main()
