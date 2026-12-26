from __future__ import annotations
import html, json

def profile_text(p):
    lines = [f"Rows: {p['rows']}", f"Columns: {p['columns_count']}", f"Duplicate rows: {p['duplicate_rows']}", f"Empty rows: {p['empty_rows']}", ""]
    for c in p["columns"]:
        extra = ""
        if "mean" in c: extra = f" min={c['min']} max={c['max']} mean={c['mean']} median={c['median']}"
        lines.append(f"- {c['name']}: type={c['type']} missing={c['missing']} ({c['missing_pct']}%) unique={c['unique']}{extra}")
        if c.get("top_values"):
            tops = ", ".join(f"{t['value']!r} x{t['count']}" for t in c["top_values"][:3])
            lines.append(f"  top: {tops}")
    return "\n".join(lines) + "\n"

def profile_html(p):
    rows_html = "".join(
        f"<tr><td>{html.escape(c['name'])}</td><td>{html.escape(c['type'])}</td><td>{c['missing']}</td><td>{c['missing_pct']}%</td><td>{c['unique']}</td><td>{html.escape(', '.join(str(t['value']) + ' x' + str(t['count']) for t in c.get('top_values', [])[:3]))}</td></tr>"
        for c in p["columns"])
    return ("<!DOCTYPE html>\n<html lang='en'><head><meta charset='utf-8'>"
            f"<title>CSVForge profile</title></head><body><h1>CSVForge profile</h1>"
            f"<p>Rows: {p['rows']} &middot; Columns: {p['columns_count']} &middot; Duplicate rows: {p['duplicate_rows']}</p>"
            f"<table border='1' cellspacing='0' cellpadding='6'><tr><th>Column</th><th>Type</th><th>Missing</th><th>Missing %</th><th>Unique</th><th>Top values</th></tr>{rows_html}</table></body></html>\n")

def to_json(obj): return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
