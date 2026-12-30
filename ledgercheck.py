"""Offline CSV ledger validation for Arabic/English numeric data."""
from __future__ import annotations
import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_PATTERN = re.compile(r"[+-]?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]+)?\Z")

def normalize_digits(value: str) -> str:
    """Translate Arabic-Indic and Eastern Arabic-Indic decimal digits."""
    return value.translate(_DIGITS)

def parse_amount(value: str, places: int = 3) -> Decimal:
    """Accept explicit decimal separators; reject ambiguous or overprecision data."""
    if not 0 <= places <= 9:
        raise ValueError("places must be from 0 to 9")
    value = normalize_digits(value.strip()).replace("٫", ".").replace("٬", ",")
    if not _PATTERN.fullmatch(value):
        raise ValueError("invalid amount format")
    amount = Decimal(value.replace(",", ""))
    decimals = max(0, -amount.as_tuple().exponent)
    if decimals > places:
        raise ValueError("amount has more decimal places than allowed")
    return amount

def validate(path: Path, places: int = 3) -> dict:
    """Report row numbers and issue types only. Never print ledger contents."""
    issues = []
    references = defaultdict(list)
    rows = 0
    with path.open(encoding="utf-8-sig", newline="") as fp:
        reader = csv.DictReader(fp, strict=True)
        fields = reader.fieldnames or []
        if not {"reference", "amount", "currency"}.issubset(fields):
            raise ValueError("required columns: reference, amount, currency")
        if len(fields) != len(set(fields)):
            raise ValueError("duplicate column headers")
        for row in reader:
            rows += 1
            line = reader.line_num
            if None in row or any(v is None for v in row.values()):
                issues.append({"line": line, "issue": "column_count"})
                continue
            ref = normalize_digits(row["reference"].strip())
            currency = row["currency"].strip().upper()
            if not ref:
                issues.append({"line": line, "issue": "missing_reference"})
            if not re.fullmatch(r"[A-Z]{3}", currency):
                issues.append({"line": line, "issue": "invalid_currency"})
            try:
                parse_amount(row["amount"], places)
            except ValueError:
                issues.append({"line": line, "issue": "invalid_amount"})
            if ref and re.fullmatch(r"[A-Z]{3}", currency):
                references[(currency, ref)].append(line)
    for lines in references.values():
        if len(lines) > 1:
            issues.append({"lines": lines, "issue": "repeated_reference"})
    return {"rows": rows, "issue_count": len(issues), "issues": issues}

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--places", type=int, default=3, choices=range(10))
    args = parser.parse_args(argv)
    try:
        report = validate(args.csv_file, args.places)
    except (OSError, UnicodeError, csv.Error, ValueError) as err:
        print(f"Cannot validate CSV: {type(err).__name__}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return int(bool(report["issues"]))

if __name__ == "__main__":
    sys.exit(main())
