from __future__ import annotations
import json
from .errors import CSVForgeError
from .types_infer import infer_value_type, parse_typed

def rows_to_json(rows, typed=False):
    out = []
    for r in rows:
        if not typed: out.append(dict(r)); continue
        nr = {}
        for k, v in r.items():
            t = infer_value_type(str(v))
            if t in ("integer","float","boolean","date"):
                try:
                    p = parse_typed(str(v), t)
                    nr[k] = p.isoformat() if t == "date" else p; continue
                except ValueError: pass
            nr[k] = None if str(v).strip()=="" else v
        out.append(nr)
    return out

def rows_to_markdown(fieldnames, rows):
    def esc(v): return str(v).replace("|","\\|").replace("\n"," ")
    lines = ["| " + " | ".join(esc(f) for f in fieldnames) + " |",
             "|" + "|".join("---" for _ in fieldnames) + "|"]
    for r in rows: lines.append("| " + " | ".join(esc(r.get(f,"")) for f in fieldnames) + " |")
    return "\n".join(lines) + "\n"

def json_to_rows(path):
    import pathlib
    p = pathlib.Path(path)
    if not p.is_file(): raise CSVForgeError(f"file not found: {path}")
    try: data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e: raise CSVForgeError(f"invalid JSON: {e}") from e
    if not isinstance(data, list) or not all(isinstance(x, dict) for x in data):
        raise CSVForgeError("JSON input must be an array of objects")
    fields = []
    for item in data:
        for k in item:
            if k not in fields: fields.append(k)
    rows = [{k: ("" if item.get(k) is None else str(item.get(k,""))) for k in fields} for item in data]
    return fields, rows
