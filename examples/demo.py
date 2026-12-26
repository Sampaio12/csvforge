"""Runnable demo: profile, validate and dedupe the sample customers file."""
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
def run(*args):
    print("$ csvforge", *args)
    r = subprocess.run([sys.executable, "-m", "csvforge", *args], capture_output=True, text=True)
    print(r.stdout, end=""); print(r.stderr, end="", file=sys.stderr)
    print(f"[exit {r.returncode}]\n")
    return r
if __name__ == "__main__":
    run("profile", str(HERE / "customers.csv"))
    run("validate", str(HERE / "customers.csv"), "--schema", str(HERE / "schema.json"))
    run("dedupe", str(HERE / "customers.csv"), "--keys", "id", "--output", "/tmp/customers-deduped.csv")
