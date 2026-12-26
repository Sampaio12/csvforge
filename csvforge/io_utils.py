from __future__ import annotations
import csv, io
from pathlib import Path
from .errors import CSVForgeError

SNIFF_SAMPLE = 8192

def detect_dialect(text_sample: str, delimiter: str | None = None):
    if delimiter:
        if len(delimiter) != 1:
            raise CSVForgeError("delimiter must be a single character")
        return csv.excel, delimiter
    try:
        dialect = csv.Sniffer().sniff(text_sample, delimiters=",;\t|")
        return dialect, dialect.delimiter
    except csv.Error:
        return csv.excel, ","

def read_csv(path, delimiter=None, encoding="utf-8-sig"):
    """Read a CSV with a real RFC-4180 parser. Returns (fieldnames, rows, delimiter).
    Rows are dicts; missing trailing cells become '' and extra cells raise."""
    p = Path(path)
    if not p.is_file():
        raise CSVForgeError(f"file not found: {path}")
    try:
        raw = p.read_bytes()
    except OSError as e:
        raise CSVForgeError(f"cannot read {path}: {e}") from e
    if not raw.strip():
        raise CSVForgeError(f"file is empty: {path}")
    try:
        text = raw.decode(encoding)
    except (UnicodeDecodeError, LookupError) as e:
        raise CSVForgeError(f"cannot decode {path} as {encoding}: {e}") from e
    dialect, delim = detect_dialect(text[:SNIFF_SAMPLE], delimiter)
    reader = csv.DictReader(io.StringIO(text), dialect=dialect)
    if not reader.fieldnames:
        raise CSVForgeError(f"no header row found in {path}")
    fields = [f.strip() if isinstance(f, str) else f for f in reader.fieldnames]
    if len(set(fields)) != len(fields):
        raise CSVForgeError(f"duplicate column names in header: {fields}")
    if any(not f for f in fields):
        raise CSVForgeError("header contains an empty column name")
    rows = []
    for i, row in enumerate(reader, start=2):
        if None in row:
            raise CSVForgeError(f"line {i}: more cells than header columns ({len(fields)})")
        clean = {}
        for k, v in row.items():
            key = k.strip() if isinstance(k, str) else k
            clean[key] = "" if v is None else v
        rows.append(clean)
    return fields, rows, delim

def write_csv(path, fieldnames, rows, delimiter=","):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, delimiter=delimiter, extrasaction="raise")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: ("" if r.get(k) is None else r.get(k, "")) for k in fieldnames})

def is_empty_row(row):
    return all(str(v).strip() == "" for v in row.values())
