from __future__ import annotations
from collections import Counter
from .types_infer import infer_value_type, combine_types, parse_number

def profile(fieldnames, rows):
    columns = []
    for name in fieldnames:
        values = [r.get(name, "") for r in rows]
        non_empty = [v for v in values if str(v).strip() != ""]
        types = combine_types(infer_value_type(v) for v in non_empty)
        col = {
            "name": name, "type": types,
            "count": len(values), "missing": len(values) - len(non_empty),
            "missing_pct": round(100.0 * (len(values)-len(non_empty)) / len(values), 2) if values else 0.0,
            "unique": len(set(non_empty)),
        }
        if types in ("integer","float") and non_empty:
            nums = [parse_number(v) for v in non_empty]
            nums = [n for n in nums if n is not None]
            if nums:
                col["min"] = min(nums); col["max"] = max(nums)
                col["mean"] = round(sum(nums)/len(nums), 6)
                s = sorted(nums); col["median"] = s[len(s)//2] if len(s)%2 else (s[len(s)//2-1]+s[len(s)//2])/2
        if non_empty:
            col["top_values"] = [{"value": v, "count": c} for v, c in Counter(non_empty).most_common(5)]
            col["min_length"] = min(len(v) for v in non_empty)
            col["max_length"] = max(len(v) for v in non_empty)
        columns.append(col)
    seen = set(); dup = 0
    for r in rows:
        key = tuple(r.get(f,"") for f in fieldnames)
        if key in seen: dup += 1
        seen.add(key)
    return {"rows": len(rows), "columns_count": len(fieldnames), "columns": columns,
            "duplicate_rows": dup, "empty_rows": sum(1 for r in rows if all(str(v).strip()=="" for v in r.values()))}
