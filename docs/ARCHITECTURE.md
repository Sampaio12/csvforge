# Architecture

Data flows in one direction: `io_utils.read_csv` → in-memory `(fieldnames, rows)` → one pure transform/profiler/validator → `io_utils.write_csv` or a report renderer. Transforms never mutate their input rows. All user-facing failures raise `CSVForgeError`, which the CLI converts to exit code 2 with a single-line stderr message; validation failure is data, not an exception, and maps to exit code 1. There is no network, subprocess or dynamic-evaluation code anywhere in the package.
