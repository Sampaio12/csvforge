# Security Policy

CSVForge processes local files only. It makes no network requests, executes no
code from input files (filters use a fixed operator set, never `eval`), escapes
all values in HTML reports, and never logs file contents beyond the values a
validation error must identify. Report suspected vulnerabilities by opening a
GitHub issue marked `security` — do not include real personal data in reports.
