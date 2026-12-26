# Usage guide

## Exit codes
`0` success · `1` validation failed (`validate` only) · `2` input/usage error with a message on stderr.

## Delimiters and encodings
The delimiter is sniffed from `, ; TAB |` unless `--delimiter X` is given. Default encoding is `utf-8-sig` (BOM-tolerant); pass `--encoding latin-1` for legacy files. A file with duplicate or empty header names, or a row with more cells than the header, is rejected with the line number — never silently truncated. Rows with fewer cells get empty strings for the missing trailing columns.

## Validation semantics
Empty values skip type/range/regex/allowed checks (use `not_null` to forbid them). `unique` reports the row where a value was first seen. Numeric `min`/`max` apply to integer/float columns.

## Filter operators
`== != > >= < <= contains startswith regex`. When both sides parse as numbers the comparison is numeric (`10 > 2` is true; as strings it would be false).

## Reproducibility
`sample --seed N` is deterministic: the same file, count and seed always return the same rows.
