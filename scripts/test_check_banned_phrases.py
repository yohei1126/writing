#!/usr/bin/env python3
"""Self-test: the wording check must fail on the files in scripts/testdata."""
import subprocess
import sys

CHECK = "scripts/check_banned_phrases.py"
CASES = [
    ("scripts/testdata/banned-linebreak.md", 1),
    ("scripts/testdata/banned-blockquote.md", 1),
    ("scripts/testdata/missing.md", 1),
    ("scripts/testdata/exempt-quote.md", 0),
]

bad = 0
for path, want in CASES:
    r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
    if r.returncode != want or "Traceback" in r.stderr:
        bad += 1
        print(f"FAIL {path}: exit {r.returncode}, expected {want}\n{r.stderr}")
    else:
        print(f"ok   {path}: exit {r.returncode}")
sys.exit(1 if bad else 0)
