#!/usr/bin/env python3
"""Fail if a draft contains wording that must not be used.

Checks the given Markdown files (default: the dataspace drafts under
linkedin/dataspace/ and devto/dataspace/) for banned phrases,
case-insensitively. Lines are joined within a paragraph (and blockquote
markers removed) before matching, so a phrase split across a line break is
still caught. Blockquotes are checked like any other text. The only
exemption is a paragraph that contains the marker "[third-party quote]",
for verbatim third-party text.

Exit codes: 0 ok, 1 banned phrase found, missing file or nothing to check.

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
EXEMPT_MARKER = "[third-party quote]"


def paragraphs(path):
    """Yield (first_line_number, joined_text) for each paragraph."""
    start, buf = 0, []
    with open(path, encoding="utf-8") as f:
        for no, line in enumerate(f, 1):
            text = re.sub(r"^\s*(>\s*)+", "", line).strip()
            if text:
                if not buf:
                    start = no
                buf.append(text)
            elif buf:
                yield start, " ".join(buf)
                buf = []
    if buf:
        yield start, " ".join(buf)


def check(path):
    hits = []
    for no, para in paragraphs(path):
        if EXEMPT_MARKER in para:
            continue
        flat = re.sub(r"\s+", " ", para)
        for phrase in BANNED:
            if re.search(re.escape(phrase), flat, re.IGNORECASE):
                hits.append((no, phrase, flat))
    return hits


def main(argv):
    files = argv or [p for g in DEFAULT_GLOBS for p in sorted(glob.glob(g))]
    if not files:
        print("error: no files to check", file=sys.stderr)
        return 1
    failed = False
    for path in files:
        try:
            hits = check(path)
        except OSError as e:
            print(f"error: cannot read {path}: {e.strerror}", file=sys.stderr)
            failed = True
            continue
        for no, phrase, text in hits:
            failed = True
            print(f"{path}:{no}: banned phrase '{phrase}': {text[:100]}")
    print(f"checked {len(files)} file(s): {'FAIL' if failed else 'ok'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
