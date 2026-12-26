import csv, json, subprocess, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from csvforge.cli import main
from csvforge.errors import CSVForgeError
from csvforge.io_utils import read_csv, write_csv
from csvforge.profiler import profile
from csvforge.validator import load_schema, validate
from csvforge.transform import clean_rows, dedupe_rows, filter_rows, sort_rows, sample_rows, split_rows
from csvforge.convert import rows_to_json, rows_to_markdown, json_to_rows
from csvforge.types_infer import infer_value_type, combine_types

def make(tmp_path, text, name="data.csv"):
    p = tmp_path / name; p.write_text(text, encoding="utf-8"); return str(p)

DATA = "id,name,age,plan\n1,Ana,34,pro\n2,Bruno,28,free\n3,Carla,,pro\n2,Bruno,28,free\n"

# --- reading / parsing ---
def test_quoted_commas_not_split(tmp_path):
    f, r, _ = read_csv(make(tmp_path, 'id,company\n1,"Davison, Copple & Copple"\n'))
    assert r[0]["company"] == "Davison, Copple & Copple"
def test_quoted_newline(tmp_path):
    f, r, _ = read_csv(make(tmp_path, 'id,note\n1,"line1\nline2"\n'))
    assert r[0]["note"] == "line1\nline2"
def test_semicolon_delimiter_detected(tmp_path):
    f, r, d = read_csv(make(tmp_path, "a;b\n1;2\n")); assert d == ";" and r[0]["b"] == "2"
def test_missing_file(tmp_path):
    with pytest.raises(CSVForgeError): read_csv(str(tmp_path/"nope.csv"))
def test_empty_file(tmp_path):
    with pytest.raises(CSVForgeError): read_csv(make(tmp_path, ""))
def test_duplicate_header_rejected(tmp_path):
    with pytest.raises(CSVForgeError): read_csv(make(tmp_path, "a,a\n1,2\n"))
def test_extra_cells_rejected(tmp_path):
    with pytest.raises(CSVForgeError): read_csv(make(tmp_path, "a,b\n1,2,3\n"))
def test_missing_cells_become_empty(tmp_path):
    f, r, _ = read_csv(make(tmp_path, "a,b,c\n1,2\n")); assert r[0]["c"] == ""
def test_bad_encoding_reported(tmp_path):
    p = tmp_path/"x.csv"; p.write_bytes(b"a,b\n\xff,2\n")
    with pytest.raises(CSVForgeError): read_csv(str(p))
def test_bad_delimiter_rejected(tmp_path):
    with pytest.raises(CSVForgeError): read_csv(make(tmp_path, DATA), delimiter=";;")

# --- types ---
@pytest.mark.parametrize("v,t", [("42","integer"),("-3","integer"),("3.14","float"),("1e3","float"),("true","boolean"),("sim","boolean"),("2026-12-26","date"),("26/12/2026","date"),("hello","string"),("","empty")])
def test_infer(v, t): assert infer_value_type(v) == t
def test_combine_int_float_is_float(): assert combine_types(["integer","float","empty"]) == "float"
def test_combine_mixed(): assert combine_types(["integer","string"]) == "mixed"

# --- profile ---
def test_profile_counts(tmp_path):
    f, r, _ = read_csv(make(tmp_path, DATA)); p = profile(f, r)
    assert p["rows"] == 4 and p["duplicate_rows"] == 1
    age = [c for c in p["columns"] if c["name"]=="age"][0]
    assert age["missing"] == 1 and age["type"] == "integer" and age["min"] == 28
def test_profile_empty_rows(tmp_path):
    f, r, _ = read_csv(make(tmp_path, "a,b\n,\n1,2\n")); assert profile(f, r)["empty_rows"] == 1

# --- validate ---
SCHEMA = {"columns": {"id": {"required": True, "type": "integer", "unique": True, "not_null": True},
                       "age": {"type": "integer", "min": 0, "max": 120},
                       "plan": {"allowed": ["free","pro"]}}}
def test_validate_ok(tmp_path):
    f, r, _ = read_csv(make(tmp_path, "id,age,plan\n1,30,pro\n")); assert validate(f, r, SCHEMA)["valid"]
def test_validate_unique_and_range(tmp_path):
    f, r, _ = read_csv(make(tmp_path, "id,age,plan\n1,30,pro\n1,999,enterprise\n"))
    res = validate(f, r, SCHEMA); rules = {e["rule"] for e in res["errors"]}
    assert not res["valid"] and {"unique","max","allowed"} <= rules
def test_validate_missing_required_column(tmp_path):
    f, r, _ = read_csv(make(tmp_path, "age,plan\n30,pro\n")); assert not validate(f, r, SCHEMA)["valid"]
def test_validate_regex(tmp_path):
    s = {"columns": {"email": {"regex": r"^[^@]+@[^@]+$"}}}
    f, r, _ = read_csv(make(tmp_path, "email\nnot-an-email\n")); assert not validate(f, r, s)["valid"]
def test_schema_unknown_rule(tmp_path):
    p = make(tmp_path, '{"columns":{"a":{"bogus":1}}}', "s.json")
    with pytest.raises(CSVForgeError): load_schema(p)
def test_schema_bad_type(tmp_path):
    p = make(tmp_path, '{"columns":{"a":{"type":"uuid"}}}', "s.json")
    with pytest.raises(CSVForgeError): load_schema(p)
def test_schema_bad_regex(tmp_path):
    p = make(tmp_path, '{"columns":{"a":{"regex":"["}}}', "s.json")
    with pytest.raises(CSVForgeError): load_schema(p)

# --- transforms ---
def test_clean_trims_and_drops_empty():
    rows = [{"a":"  x "},{"a":""}]; out, _ = clean_rows(rows); assert out == [{"a":"x"}]
def test_dedupe_keys_keep_last():
    rows = [{"id":"1","v":"a"},{"id":"1","v":"b"}]; out, removed = dedupe_rows(rows, ["id","v"], ["id"], "last")
    assert removed == 1 and out[0]["v"] == "b"
def test_dedupe_bad_key():
    with pytest.raises(CSVForgeError): dedupe_rows([], ["a"], ["zzz"])
def test_filter_numeric_gt():
    rows = [{"age":"10"},{"age":"40"}]; assert len(filter_rows(rows, ["age"], "age", ">", "18")) == 1
def test_filter_contains_and_regex():
    rows = [{"n":"Ana"},{"n":"Bob"}]
    assert len(filter_rows(rows, ["n"], "n", "contains", "n")) == 1
    assert len(filter_rows(rows, ["n"], "n", "regex", "^B")) == 1
def test_filter_bad_op():
    with pytest.raises(CSVForgeError): filter_rows([], ["a"], "a", "; DROP", "x")
def test_sort_numeric():
    rows = [{"v":"10"},{"v":"2"}]; assert [r["v"] for r in sort_rows(rows, ["v"], "v", numeric=True)] == ["2","10"]
def test_sample_deterministic():
    rows = [{"i": str(i)} for i in range(20)]
    assert sample_rows(rows, 5, 7) == sample_rows(rows, 5, 7)
def test_sample_all_when_count_bigger(): assert len(sample_rows([{"a":"1"}], 99)) == 1
def test_split_sizes():
    chunks = split_rows([{"a":str(i)} for i in range(7)], 3); assert [len(c) for c in chunks] == [3,3,1]
def test_split_bad_size():
    with pytest.raises(CSVForgeError): split_rows([], 0)

# --- convert ---
def test_convert_typed_json():
    out = rows_to_json([{"id":"1","ok":"true","x":""}], typed=True)
    assert out[0]["id"] == 1 and out[0]["ok"] is True and out[0]["x"] is None
def test_markdown_escapes_pipes():
    md = rows_to_markdown(["a"], [{"a":"x|y"}]); assert "x\\|y" in md
def test_json_to_rows(tmp_path):
    p = make(tmp_path, '[{"a":1},{"a":2,"b":"z"}]', "in.json"); f, r = json_to_rows(p)
    assert f == ["a","b"] and r[0]["b"] == ""
def test_json_to_rows_rejects_object(tmp_path):
    p = make(tmp_path, '{"a":1}', "in.json")
    with pytest.raises(CSVForgeError): json_to_rows(p)

# --- CLI end to end ---
def test_cli_profile_exit0(tmp_path, capsys):
    assert main(["profile", make(tmp_path, DATA)]) == 0; assert "Rows: 4" in capsys.readouterr().out
def test_cli_validate_exit_codes(tmp_path):
    data = make(tmp_path, "id,age,plan\n1,30,pro\n1,30,pro\n")
    schema = make(tmp_path, json.dumps(SCHEMA), "s.json")
    assert main(["validate", data, "--schema", schema]) == 1
    ok = make(tmp_path, "id,age,plan\n1,30,pro\n", "ok.csv")
    assert main(["validate", ok, "--schema", schema]) == 0
def test_cli_missing_file_exit2(capsys):
    assert main(["profile", "/nonexistent/x.csv"]) == 2; assert "error" in capsys.readouterr().err
def test_cli_dedupe_and_repeated_run(tmp_path):
    src = make(tmp_path, DATA); out = str(tmp_path/"o.csv")
    assert main(["dedupe", src, "--output", out]) == 0
    assert main(["dedupe", src, "--output", out]) == 0  # repeated operation is stable
    f, r, _ = read_csv(out); assert len(r) == 3
def test_cli_merge_mismatch(tmp_path):
    a = make(tmp_path, "a,b\n1,2\n", "a.csv"); b = make(tmp_path, "a,c\n1,2\n", "b.csv")
    assert main(["merge", a, b, "--output", str(tmp_path/"m.csv")]) == 2
def test_cli_merge_ok(tmp_path):
    a = make(tmp_path, "a,b\n1,2\n", "a.csv"); b = make(tmp_path, "a,b\n3,4\n", "b.csv"); out = str(tmp_path/"m.csv")
    assert main(["merge", a, b, "--output", out]) == 0
    f, r, _ = read_csv(out); assert len(r) == 2
def test_cli_convert_json(tmp_path, capsys):
    assert main(["convert", make(tmp_path, DATA), "--to", "json", "--typed"]) == 0
    data = json.loads(capsys.readouterr().out); assert data[0]["id"] == 1
def test_write_read_roundtrip(tmp_path):
    out = str(tmp_path/"r.csv"); write_csv(out, ["a","b"], [{"a":"x,y","b":'q"q'}])
    f, r, _ = read_csv(out); assert r[0] == {"a":"x,y","b":'q"q'}
def test_module_entrypoint(tmp_path):
    src = make(tmp_path, DATA)
    r = subprocess.run([sys.executable, "-m", "csvforge", "profile", src], capture_output=True, text=True,
                       cwd=str(Path(__file__).resolve().parents[1]))
    assert r.returncode == 0 and "Rows: 4" in r.stdout

def test_profile_text_shows_top_values(tmp_path, capsys):
    # Regression (independent audit, low defect 1): README promises top values;
    # text and HTML reports must show them, not only JSON.
    assert main(["profile", make(tmp_path, DATA)]) == 0
    out = capsys.readouterr().out
    assert "top:" in out
    assert main(["profile", make(tmp_path, DATA, "d2.csv"), "--format", "html"]) == 0
    assert "Top values" in capsys.readouterr().out
