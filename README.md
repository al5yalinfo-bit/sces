# CSV Ledger Check | مدقق CSV

A small, dependency-free Python CLI for checking Arabic and English CSV data before importing it into bookkeeping software. It runs on your machine and does not upload data.

## Features

- Supports Western, Arabic-Indic and Eastern Arabic-Indic digits, explicit decimal separators, and grouped thousands.
- Parses amounts as exact Decimal values; defaults to three decimal places (e.g. Omani rial and baisa). Use `--places 2` for two-place files.
- Keeps leading zeros in reference identifiers.
- Flags missing references, improperly formatted currency codes, invalid amounts, malformed row widths and repeated reference–currency pairs. A repeated reference is a warning, not proof of a duplicate transaction.
- Reports only line numbers and issue types, never the values of your records.
- Reads UTF-8 CSV files with or without a BOM. It does not modify the input or reconcile payments.

## Quick start

Python 3.10+; no third-party packages required.

```sh
python ledgercheck.py demo.csv
python -m unittest discover -v
```

Required columns: `reference,amount,currency`. Currency validation checks three-letter format only, not currency membership. All rows use the same configured decimal scale; split files or choose an appropriate scale for mixed currency data. Decimal commas are not supported, and commas used as thousands separators must be correctly CSV-quoted.

Exit codes: 0 = no issues; 1 = validation warnings; 2 = file or header error. The example deliberately contains a repeated reference and an overprecision amount.

## بالعربي

أداة مجانية تعمل محليًا لفحص ملفات CSV قبل استيرادها. تدعم الأرقام العربية والإنجليزية، وتحافظ على الأصفار في بداية المراجع، وتنبّه إلى الصيغ غير الصحيحة والمراجع المكررة. لا ترفع البيانات للإنترنت، ولا تعتمد الصرف أو تعدّل الملف.

## Status and contributions

Initial public release (0.1.0). This is a new project, not an established or widely adopted project. Issues, reproducible bug examples using fictional data, and tests are welcome. Never include actual bank statements, identifiers, credentials or personal data in public reports.

MIT license.
