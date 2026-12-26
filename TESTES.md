# Test matrix — CSVForge 1.0.0

Runner: `python -m pytest` (pytest, Python 3.12) — **56 passed, 0 failed** on 2026-12-26. Evidence: the pytest run in this delivery's run log; every row below maps to a test in `tests/test_csvforge.py` with the stated result obtained.

| ID | Scenario | Expected | Obtained | Status |
|---|---|---|---|---|
| T01 | Quoted field with embedded commas | Parsed as one field | `Davison, Copple & Copple` intact | PASSOU |
| T02 | Quoted field with embedded newline | One row, newline preserved | As expected | PASSOU |
| T03 | Semicolon-delimited file | Delimiter sniffed as `;` | As expected | PASSOU |
| T04 | Missing file | CSVForgeError, CLI exit 2 | As expected | PASSOU |
| T05 | Empty file | CSVForgeError | As expected | PASSOU |
| T06 | Duplicate header names | Rejected | As expected | PASSOU |
| T07 | Row with extra cells | Rejected with line number | As expected | PASSOU |
| T08 | Row with missing trailing cells | Filled with empty strings | As expected | PASSOU |
| T09 | Invalid UTF-8 bytes | Decode error reported | As expected | PASSOU |
| T10 | Multi-char delimiter option | Rejected | As expected | PASSOU |
| T11–T20 | Type inference (int/float/bool/date/string/empty, pt-BR bool) | Each value classified | 10/10 as expected | PASSOU |
| T21 | Type combination int+float | `float` | As expected | PASSOU |
| T22 | Type combination int+string | `mixed` | As expected | PASSOU |
| T23 | Profile counts, missing %, numeric stats, duplicates | Exact values | As expected | PASSOU |
| T24 | Profile empty-row counting | 1 empty row | As expected | PASSOU |
| T25 | Validation of a valid file | `valid: true`, exit 0 | As expected | PASSOU |
| T26 | Unique + max + allowed violations together | All three rules reported | As expected | PASSOU |
| T27 | Missing required column | Invalid | As expected | PASSOU |
| T28 | Regex rule on e-mail | Invalid value flagged | As expected | PASSOU |
| T29 | Schema with unknown rule | Schema rejected | As expected | PASSOU |
| T30 | Schema with unknown type | Schema rejected | As expected | PASSOU |
| T31 | Schema with invalid regex | Schema rejected | As expected | PASSOU |
| T32 | Clean trims and drops empty rows | Exact output rows | As expected | PASSOU |
| T33 | Dedupe by key, keep last | Last occurrence kept, 1 removed | As expected | PASSOU |
| T34 | Dedupe with unknown key column | Error | As expected | PASSOU |
| T35 | Numeric filter `age > 18` | Only matching row | As expected | PASSOU |
| T36 | Filter contains / regex | Correct subsets | As expected | PASSOU |
| T37 | Filter with injection-like operator | Rejected (fixed operator set) | As expected | PASSOU |
| T38 | Numeric sort | `2` before `10` | As expected | PASSOU |
| T39 | Deterministic sample (same seed twice) | Identical samples | As expected | PASSOU |
| T40 | Sample count larger than file | Whole file returned | As expected | PASSOU |
| T41 | Split 7 rows by 3 | Chunks 3/3/1 | As expected | PASSOU |
| T42 | Split size 0 | Error | As expected | PASSOU |
| T43 | Typed JSON conversion | int/bool real types, empty → null | As expected | PASSOU |
| T44 | Markdown conversion escapes pipes | `\\|` in output | As expected | PASSOU |
| T45 | JSON array → rows, ragged keys | Union of keys, missing → empty | As expected | PASSOU |
| T46 | JSON object (not array) input | Rejected | As expected | PASSOU |
| T47 | CLI profile end-to-end | Exit 0, `Rows: 4` printed | As expected | PASSOU |
| T48 | CLI validate exit codes | 1 on invalid, 0 on valid | As expected | PASSOU |
| T49 | CLI dedupe run twice (repeated operation) | Stable result, 3 rows | As expected | PASSOU |
| T50 | Merge with mismatched headers | Exit 2 | As expected | PASSOU |
| T51 | Merge with matching headers | 2 rows merged, exit 0 | As expected | PASSOU |
| T52 | CLI convert to typed JSON | Parseable JSON, typed id | As expected | PASSOU |
| T53 | Write→read round-trip with commas/quotes | Values byte-identical | As expected | PASSOU |
| T54 | `python -m csvforge` entrypoint | Exit 0 (caught the merge `--delimiter` wiring defect before the fix) | As expected after fix | PASSOU |
| T55 | Demo script end-to-end | profile/validate(exit 1 by design)/dedupe outputs in `docs/demo-output.txt` | As expected | PASSOU |
| T56 | Top values in text and HTML profile reports (audit regression) | `top:` line in text; `Top values` column in HTML | As expected | PASSOU |

Known limitations: whole file is loaded in memory (documented; intended for small/medium CSVs); date inference covers the five formats in `types_infer.py`.
