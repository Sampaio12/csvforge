from __future__ import annotations
import re
from datetime import datetime

_INT = re.compile(r"^[+-]?\d+$")
_FLOAT = re.compile(r"^[+-]?(\d+\.\d*|\.\d+|\d+)([eE][+-]?\d+)?$")
_DATE_FORMATS = ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y", "%m/%d/%Y")
_BOOL = {"true","false","yes","no","sim","não","nao"}

def infer_value_type(value: str) -> str:
    v = value.strip()
    if v == "":
        return "empty"
    if _INT.match(v):
        return "integer"
    if _FLOAT.match(v):
        try: float(v); return "float"
        except ValueError: pass
    if v.lower() in _BOOL:
        return "boolean"
    for fmt in _DATE_FORMATS:
        try: datetime.strptime(v, fmt); return "date"
        except ValueError: continue
    return "string"

def combine_types(types) -> str:
    s = set(types) - {"empty"}
    if not s: return "empty"
    if s == {"integer"}: return "integer"
    if s <= {"integer","float"}: return "float"
    if len(s) == 1: return next(iter(s))
    return "mixed"

def parse_number(value: str):
    v = value.strip().replace(",", "") if value.strip().count(",") == 1 and "." in value else value.strip()
    try:
        if _INT.match(v): return int(v)
        return float(v)
    except ValueError:
        return None

def parse_typed(value: str, type_name: str):
    v = value.strip()
    if type_name == "integer":
        if not _INT.match(v): raise ValueError(v)
        return int(v)
    if type_name == "float":
        n = parse_number(v)
        if n is None: raise ValueError(v)
        return float(n)
    if type_name == "boolean":
        low = v.lower()
        if low not in _BOOL: raise ValueError(v)
        return low in {"true","yes","sim"}
    if type_name == "date":
        for fmt in _DATE_FORMATS:
            try: return datetime.strptime(v, fmt)
            except ValueError: continue
        raise ValueError(v)
    if type_name == "string":
        return value
    raise ValueError(f"unknown type: {type_name}")
