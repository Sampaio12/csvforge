from __future__ import annotations
import random, re
from .errors import CSVForgeError
from .io_utils import is_empty_row
from .types_infer import parse_number

def clean_rows(rows, trim=True, drop_empty=True, normalize_empty=None):
    out = []; changed = 0
    for r in rows:
        nr = dict(r)
        if trim:
            for k, v in nr.items():
                if isinstance(v, str) and v != v.strip(): nr[k] = v.strip(); changed += 1
        if normalize_empty is not None:
            for k, v in nr.items():
                if str(v).strip() == "": nr[k] = normalize_empty
        if drop_empty and is_empty_row(nr): changed += 1; continue
        out.append(nr)
    return out, changed

def dedupe_rows(rows, fieldnames, keys=None, keep="first"):
    if keep not in ("first","last"): raise CSVForgeError("keep must be 'first' or 'last'")
    keys = keys or list(fieldnames)
    for k in keys:
        if k not in fieldnames: raise CSVForgeError(f"dedupe key column not found: {k}")
    seen = {}; order = []
    for r in rows:
        key = tuple(r.get(k,"") for k in keys)
        if key not in seen: order.append(key)
        if keep == "first" and key in seen: continue
        seen[key] = r
    out = [seen[k] for k in order]
    return out, len(rows) - len(out)

OPS = {"==","!=" ,">",">=","<","<=","contains","startswith","regex"}
def _compare(cell, op, value):
    if op == "contains": return value in cell
    if op == "startswith": return cell.startswith(value)
    if op == "regex": return re.search(value, cell) is not None
    cn, vn = parse_number(cell), parse_number(value)
    if cn is not None and vn is not None:
        a, b = cn, vn
    else: a, b = cell, value
    return {"==": a==b, "!=": a!=b, ">": a>b, ">=": a>=b, "<": a<b, "<=": a<=b}[op]

def filter_rows(rows, fieldnames, column, op, value):
    if column not in fieldnames: raise CSVForgeError(f"filter column not found: {column}")
    if op not in OPS: raise CSVForgeError(f"unsupported operator '{op}'; use one of {sorted(OPS)}")
    if op == "regex":
        try: re.compile(value)
        except re.error as e: raise CSVForgeError(f"bad regex: {e}") from e
    return [r for r in rows if _compare(str(r.get(column,"")), op, value)]

def sort_rows(rows, fieldnames, column, reverse=False, numeric=False):
    if column not in fieldnames: raise CSVForgeError(f"sort column not found: {column}")
    def key(r):
        v = str(r.get(column,""))
        if numeric:
            n = parse_number(v)
            return (0, n) if n is not None else (1, 0)
        n = parse_number(v)
        return (0, n, "") if n is not None else (1, 0, v.lower())
    return sorted(rows, key=key, reverse=reverse)

def sample_rows(rows, count, seed=42):
    if count < 0: raise CSVForgeError("sample count must be >= 0")
    if count >= len(rows): return list(rows)
    return random.Random(seed).sample(rows, count)

def split_rows(rows, size):
    if size <= 0: raise CSVForgeError("split size must be > 0")
    return [rows[i:i+size] for i in range(0, len(rows), size)] or [[]]
