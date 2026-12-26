from __future__ import annotations
import json, re
from pathlib import Path
from .errors import CSVForgeError
from .types_infer import parse_typed

KNOWN_RULES = {"type","required","not_null","unique","regex","min","max","allowed","min_length","max_length"}
KNOWN_TYPES = {"integer","float","string","boolean","date"}

def load_schema(path):
    p = Path(path)
    if not p.is_file(): raise CSVForgeError(f"schema file not found: {path}")
    try: data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e: raise CSVForgeError(f"invalid schema JSON: {e}") from e
    if not isinstance(data, dict) or not isinstance(data.get("columns"), dict) or not data["columns"]:
        raise CSVForgeError("schema must be an object with a non-empty 'columns' object")
    for col, rules in data["columns"].items():
        if not isinstance(rules, dict): raise CSVForgeError(f"schema column '{col}': rules must be an object")
        unknown = set(rules) - KNOWN_RULES
        if unknown: raise CSVForgeError(f"schema column '{col}': unknown rule(s): {sorted(unknown)}")
        if "type" in rules and rules["type"] not in KNOWN_TYPES:
            raise CSVForgeError(f"schema column '{col}': unknown type '{rules['type']}'")
        if "regex" in rules:
            try: re.compile(rules["regex"])
            except re.error as e: raise CSVForgeError(f"schema column '{col}': bad regex: {e}") from e
    return data

def validate(fieldnames, rows, schema):
    errors = []
    cols = schema["columns"]
    for col in cols:
        if cols[col].get("required") and col not in fieldnames:
            errors.append({"row": 0, "column": col, "rule": "required", "value": "", "message": f"required column '{col}' is missing"})
    seen = {c: {} for c, r in cols.items() if r.get("unique")}
    for idx, row in enumerate(rows, start=2):
        for col, rules in cols.items():
            if col not in fieldnames: continue
            value = row.get(col, "")
            stripped = str(value).strip()
            if rules.get("not_null") and stripped == "":
                errors.append({"row": idx, "column": col, "rule": "not_null", "value": value, "message": f"column '{col}' must not be empty"})
                continue
            if stripped == "": continue
            if "type" in rules:
                try: parsed = parse_typed(stripped, rules["type"])
                except ValueError:
                    errors.append({"row": idx, "column": col, "rule": "type", "value": value, "message": f"value is not a valid {rules['type']}"}); parsed = None
                if parsed is not None:
                    if "min" in rules and isinstance(parsed,(int,float)) and parsed < rules["min"]:
                        errors.append({"row": idx, "column": col, "rule": "min", "value": value, "message": f"value below min {rules['min']}"})
                    if "max" in rules and isinstance(parsed,(int,float)) and parsed > rules["max"]:
                        errors.append({"row": idx, "column": col, "rule": "max", "value": value, "message": f"value above max {rules['max']}"})
            if "regex" in rules and not re.search(rules["regex"], stripped):
                errors.append({"row": idx, "column": col, "rule": "regex", "value": value, "message": "value does not match regex"})
            if "allowed" in rules and stripped not in [str(a) for a in rules["allowed"]]:
                errors.append({"row": idx, "column": col, "rule": "allowed", "value": value, "message": f"value not in allowed list {rules['allowed']}"})
            if "min_length" in rules and len(stripped) < rules["min_length"]:
                errors.append({"row": idx, "column": col, "rule": "min_length", "value": value, "message": "value shorter than min_length"})
            if "max_length" in rules and len(stripped) > rules["max_length"]:
                errors.append({"row": idx, "column": col, "rule": "max_length", "value": value, "message": "value longer than max_length"})
            if col in seen:
                if stripped in seen[col]:
                    errors.append({"row": idx, "column": col, "rule": "unique", "value": value, "message": f"duplicate value (first seen at row {seen[col][stripped]})"})
                else: seen[col][stripped] = idx
    return {"valid": not errors, "errors": errors, "error_count": len(errors), "rows_checked": len(rows)}
