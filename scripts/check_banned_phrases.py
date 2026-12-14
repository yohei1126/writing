#!/usr/bin/env python3
"""Fail if a draft contains wording that must not be used.

Checks the given Markdown files (default: the dataspace drafts under
linkedin/dataspace/ and devto/dataspace/) for banned phrases,
case-insensitively. Lines that start with ">" (quoted third-party text) are
skipped. Exits 1 and prints file:line for every hit.

Usage: python3 scripts/check_banned_phrases.py [file ...]
"""
import glob
import re
import sys

BANNED = [
    "based on",
    "compliant",
    "conformant",
    "certified",
    "ODS Showcase",
    "ODS Demo",
]
DEFAULT_GLOBS = ["linkedin/dataspace/*.md", "devto/dataspace/*.md"]


def check(path):
    hits = []
    with open(path, encoding="utf-8") as f:
        for no, line in enumerate(f, 1):
            if line.lstrip().startswith(">"):
                continue
            # Collapse whitespace runs so "ODS  Demo" is still caught.
            flat = re.sub(r"\s+", " ", line)
            for phrase in BANNED:
                if re.search(re.escape(phrase), flat, re.IGNORECASE):
                    hits.append((no, phrase, line.strip()))
    return hits


def main(argv):
    files = argv or [p for g in DEFAULT_GLOBS for p in sorted(glob.glob(g))]
    if not files:
        print("no files to check", file=sys.stderr)
        return 1
    failed = False
    for path in files:
        for no, phrase, text in check(path):
            failed = True
            print(f"{path}:{no}: banned phrase '{phrase}': {text[:100]}")
    print(f"checked {len(files)} file(s): {'FAIL' if failed else 'ok'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
