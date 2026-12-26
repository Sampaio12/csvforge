from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from .errors import CSVForgeError
from .io_utils import read_csv, write_csv
from .profiler import profile
from .validator import load_schema, validate
from .transform import clean_rows, dedupe_rows, filter_rows, sort_rows, sample_rows, split_rows
from .convert import rows_to_json, rows_to_markdown, json_to_rows
from .report import profile_text, profile_html, to_json
from . import __version__

def _out(text, output):
    if output: Path(output).write_text(text, encoding="utf-8"); print(f"wrote {output}")
    else: print(text, end="" if text.endswith("\n") else "\n")

def build_parser():
    p = argparse.ArgumentParser(prog="csvforge", description="Profile, validate, clean and convert CSV files (stdlib only).")
    p.add_argument("--version", action="version", version=f"csvforge {__version__}")
    sub = p.add_subparsers(dest="command", required=True)
    def add(name, help_):
        s = sub.add_parser(name, help=help_); s.add_argument("input"); s.add_argument("--delimiter"); s.add_argument("--encoding", default="utf-8-sig"); return s
    s = add("profile", "profile a CSV"); s.add_argument("--format", choices=["text","json","html"], default="text"); s.add_argument("--output")
    s = add("validate", "validate against a JSON schema"); s.add_argument("--schema", required=True); s.add_argument("--format", choices=["text","json"], default="text"); s.add_argument("--output")
    s = add("clean", "trim whitespace and drop empty rows"); s.add_argument("--output", required=True); s.add_argument("--keep-empty-rows", action="store_true"); s.add_argument("--no-trim", action="store_true")
    s = add("dedupe", "remove duplicate rows"); s.add_argument("--output", required=True); s.add_argument("--keys"); s.add_argument("--keep", choices=["first","last"], default="first")
    s = add("filter", "keep rows matching a condition"); s.add_argument("--output", required=True); s.add_argument("--column", required=True); s.add_argument("--op", required=True); s.add_argument("--value", required=True)
    s = add("sort", "sort rows by a column"); s.add_argument("--output", required=True); s.add_argument("--column", required=True); s.add_argument("--reverse", action="store_true"); s.add_argument("--numeric", action="store_true")
    s = add("sample", "sample rows deterministically"); s.add_argument("--output", required=True); s.add_argument("--count", type=int, required=True); s.add_argument("--seed", type=int, default=42)
    s = add("split", "split into chunks of N rows"); s.add_argument("--output-dir", required=True); s.add_argument("--size", type=int, required=True)
    s = sub.add_parser("merge", help="merge CSVs with identical headers"); s.add_argument("inputs", nargs="+"); s.add_argument("--output", required=True); s.add_argument("--delimiter"); s.add_argument("--encoding", default="utf-8-sig")
    s = add("convert", "convert CSV to json/jsonl/markdown, or JSON to CSV"); s.add_argument("--to", choices=["json","jsonl","markdown","csv"], required=True); s.add_argument("--output"); s.add_argument("--typed", action="store_true")
    return p

def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "merge":
            fields = None; all_rows = []
            for inp in args.inputs:
                f, r, _ = read_csv(inp, args.delimiter, args.encoding)
                if fields is None: fields = f
                elif f != fields: raise CSVForgeError(f"header mismatch in {inp}: {f} != {fields}")
                all_rows.extend(r)
            write_csv(args.output, fields, all_rows); print(f"merged {len(all_rows)} row(s) into {args.output}"); return 0
        if args.command == "convert" and args.to == "csv":
            fields, rows = json_to_rows(args.input)
            if not args.output: raise CSVForgeError("--output is required when converting to csv")
            write_csv(args.output, fields, rows); print(f"wrote {len(rows)} row(s) to {args.output}"); return 0
        fields, rows, _delim = read_csv(args.input, getattr(args, "delimiter", None), getattr(args, "encoding", "utf-8-sig"))
        if args.command == "profile":
            prof = profile(fields, rows)
            _out(to_json(prof) if args.format=="json" else profile_html(prof) if args.format=="html" else profile_text(prof), args.output); return 0
        if args.command == "validate":
            result = validate(fields, rows, load_schema(args.schema))
            if args.format == "json": _out(to_json(result), args.output)
            else:
                lines = [f"valid: {result['valid']}", f"errors: {result['error_count']}", f"rows checked: {result['rows_checked']}"]
                lines += [f"row {e['row']} column {e['column']} [{e['rule']}]: {e['message']} (value={e['value']!r})" for e in result["errors"]]
                _out("\n".join(lines)+"\n", args.output)
            return 0 if result["valid"] else 1
        if args.command == "clean":
            out, changed = clean_rows(rows, trim=not args.no_trim, drop_empty=not args.keep_empty_rows)
            write_csv(args.output, fields, out); print(f"cleaned: {len(rows)} -> {len(out)} row(s), {changed} change(s); wrote {args.output}"); return 0
        if args.command == "dedupe":
            keys = [k.strip() for k in args.keys.split(",")] if args.keys else None
            out, removed = dedupe_rows(rows, fields, keys, args.keep)
            write_csv(args.output, fields, out); print(f"deduped: removed {removed} row(s); wrote {len(out)} row(s) to {args.output}"); return 0
        if args.command == "filter":
            out = filter_rows(rows, fields, args.column, args.op, args.value)
            write_csv(args.output, fields, out); print(f"filtered: kept {len(out)} of {len(rows)} row(s); wrote {args.output}"); return 0
        if args.command == "sort":
            out = sort_rows(rows, fields, args.column, args.reverse, args.numeric)
            write_csv(args.output, fields, out); print(f"sorted {len(out)} row(s) by {args.column}; wrote {args.output}"); return 0
        if args.command == "sample":
            out = sample_rows(rows, args.count, args.seed)
            write_csv(args.output, fields, out); print(f"sampled {len(out)} row(s); wrote {args.output}"); return 0
        if args.command == "split":
            chunks = split_rows(rows, args.size); outdir = Path(args.output_dir); outdir.mkdir(parents=True, exist_ok=True)
            stem = Path(args.input).stem
            for i, chunk in enumerate(chunks, 1):
                if not chunk and rows: continue
                write_csv(outdir / f"{stem}_part{i}.csv", fields, chunk)
            print(f"split into {len([c for c in chunks if c or not rows])} file(s) in {outdir}"); return 0
        if args.command == "convert":
            if args.to == "json": _out(to_json(rows_to_json(rows, args.typed)), args.output)
            elif args.to == "jsonl": _out("".join(json.dumps(r, ensure_ascii=False)+"\n" for r in rows_to_json(rows, args.typed)), args.output)
            elif args.to == "markdown": _out(rows_to_markdown(fields, rows), args.output)
            return 0
        raise CSVForgeError(f"unknown command: {args.command}")
    except CSVForgeError as e:
        print(f"csvforge: error: {e}", file=sys.stderr); return 2
    except BrokenPipeError:
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
