# CSVForge

**Profile, validate, clean, dedupe and convert CSV files — with a real RFC-4180 parser, zero runtime dependencies, and CI-ready exit codes.**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)
[![Zero runtime dependencies](https://img.shields.io/badge/runtime%20dependencies-0-brightgreen.svg)](#installation)

![CSVForge running the bundled demo — real captured output](assets/demo.png)

> The image above is rendered from `docs/demo-output.txt`, captured by actually running `examples/demo.py`. Nothing in it was typed by hand.

## Why CSVForge?

Spreadsheets and hand-rolled `split(",")` scripts silently corrupt real CSVs: quoted fields contain commas (`"Davison, Copple & Copple"`), line breaks and escaped quotes. CSVForge is built on Python's `csv` module (RFC 4180) and answers the questions every data import should answer *before* the data lands in a database, a CRM or a report:

- What is actually in this file? (types, missing values, duplicates, distributions)
- Does it obey my contract? (JSON schema: types, required/unique columns, ranges, regex, allowed values)
- Can I clean and reshape it safely? (trim, dedupe, filter, sort, sample, split, merge, convert)

For data engineers, analysts, support/ops teams and anyone who receives CSVs from other people — which is everyone.

## Features

| Command | What it does |
|---|---|
| `profile` | Rows/columns, inferred type per column (integer, float, boolean, date, string, mixed), missing counts and %, unique counts, numeric min/max/mean/median, top values, duplicate and empty rows. Output: text, JSON or an HTML report (all values escaped). |
| `validate` | Checks a file against a JSON schema: `required`, `not_null`, `unique`, `type`, `min`/`max`, `regex`, `allowed`, `min_length`/`max_length`. Every error names the row, column, rule and value. Exit 1 when invalid. |
| `clean` | Trims whitespace, drops fully-empty rows, reports how much changed. |
| `dedupe` | Removes duplicate rows, optionally by key columns, keeping first or last. |
| `filter` | Keeps rows matching `==, !=, >, >=, <, <=, contains, startswith, regex` — a fixed operator set, never `eval`. Numeric comparisons compare numbers, not strings. |
| `sort` | Sorts by a column (lexical or numeric), ascending or descending. |
| `sample` | Deterministic random sample (same seed → same rows, reproducible audits). |
| `split` | Splits a large CSV into numbered chunks of N rows, header preserved. |
| `merge` | Merges CSVs, refusing files whose headers differ. |
| `convert` | CSV → JSON (optionally typed: numbers/booleans/dates become real JSON types, empty becomes `null`), JSONL or Markdown table; JSON array → CSV. |

Exit codes everywhere: **0** success · **1** validation failed · **2** input/usage error (clear message on stderr, no traceback).

## Installation

```bash
git clone https://github.com/Sampaio12/csvforge.git
cd csvforge
pip install -e .
# development (tests only): pip install -e ".[dev]"
```

Zero runtime dependencies — Python 3.9+ standard library only. Without installing, run it from the repo root as `python -m csvforge ...`.

## Quick start

```bash
csvforge profile examples/customers.csv
csvforge validate examples/customers.csv --schema examples/schema.json   # exit 1: duplicate id found — by design, the sample contains one
csvforge dedupe examples/customers.csv --keys id --output customers-clean.csv
csvforge filter examples/customers.csv --column age --op ">" --value 30 --output over30.csv
csvforge convert examples/customers.csv --to json --typed
python examples/demo.py        # profile + validate + dedupe, end to end
```

Excerpt of the real output of the first command (full capture in `docs/demo-output.txt`):

```text
Rows: 6
Columns: 6
Duplicate rows: 1
Empty rows: 0
...
- age: type=integer missing=1 (16.67%) unique=4 min=28 max=45 mean=33.2 median=31
  top: '28' x2, '34' x1, '45' x1
...
```

## Schema example

```json
{
  "columns": {
    "id":    {"required": true, "type": "integer", "unique": true, "not_null": true},
    "email": {"required": true, "regex": "^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$"},
    "age":   {"type": "integer", "min": 0, "max": 120},
    "plan":  {"allowed": ["free", "pro", "enterprise"]}
  }
}
```

Unknown rules, unknown types and invalid regexes in a schema are rejected up front — a typo in your contract never silently passes.

## Architecture

```text
csvforge/
  io_utils.py     RFC-4180 reading/writing, delimiter sniffing, strict header checks
  types_infer.py  value type inference and typed parsing (int/float/bool/date)
  profiler.py     per-column statistics and duplicate detection
  validator.py    schema loading (strict) and row-by-row validation
  transform.py    clean / dedupe / filter / sort / sample / split
  convert.py      JSON / JSONL / Markdown / CSV conversion
  report.py       text, JSON and escaped-HTML reports
  cli.py          argparse front-end, exit-code contract
tests/            56 tests (pytest) — see TESTES.md for the full matrix
examples/         customers.csv (with a deliberate duplicate), schema.json, demo.py
docs/             USAGE.md, ARCHITECTURE.md, demo-output.txt (real capture)
```

## Security

Local files only, no network, no code execution from inputs, HTML reports escape every value, filters use a fixed operator set. See `SECURITY.md`.

## Tests

```bash
pip install -e ".[dev]"
python -m pytest        # 56 passed
```

The full test matrix (id, scenario, expected, obtained, evidence, status) is in `TESTES.md`.

## Contributing

See `CONTRIBUTING.md`. The `main` branch is protected: branch → tests → independent review → pull request → maintainer approval → merge.

## License

MIT © 2026 Marcelo Sampaio Rego — see `LICENSE`.
