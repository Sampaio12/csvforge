# Changelog

All notable changes follow [Keep a Changelog](https://keepachangelog.com/).

## [1.0.0] - 2026-12-26

- Initial release: profile (text/JSON/HTML), schema validation, clean, dedupe,
  filter, sort, sample, split, merge and convert (JSON/JSONL/Markdown/CSV).
- Real RFC-4180 CSV parsing via the Python `csv` module — quoted fields with
  embedded commas and newlines are never split naively.
- Zero runtime dependencies; exit codes 0 (ok), 1 (validation failed), 2 (usage/input error).
