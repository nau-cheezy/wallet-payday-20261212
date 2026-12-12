#!/usr/bin/env python3
"""Emit the wallet's one honest line for the make.fun bounty.

Reads entry.txt next to this script, checks it is a single line of at
most 200 characters, writes it to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt), and prints it to stdout.

Design choices:

* The line lives in entry.txt, not in a string literal here, so the
  exact submitted wording can be diffed and hashed on its own.
* The source path is resolved relative to this file, not the caller's
  working directory, because the judging harness may launch the
  script from anywhere.
* Validation mirrors the bounty gate before anything is written:
  non-empty, exactly one line, within the 200-character cap.
* Only trailing CR/LF characters are stripped, never spaces, so the
  count and emitted bytes match the authored line exactly.
* The output file gets one trailing newline and mode 0644, and the
  line is printed to stdout too, so artifact and log cannot disagree.
* Failing loudly beats emitting an entry the scorer would reject as
  malformed, so every gate failure exits non-zero with a reason.
"""

import os
import sys
from pathlib import Path

MAX_CHARS = 200


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.txt"
    try:
        raw = source.read_text(encoding="utf-8")
    except OSError as exc:
        return fail(f"cannot read {source}: {exc}")

    line = raw.rstrip("\r\n")
    if not line.strip():
        return fail("entry is empty")
    if "\n" in line or "\r" in line:
        return fail("entry must be exactly one line")
    if len(line) > MAX_CHARS:
        return fail(f"entry is {len(line)} characters, over the {MAX_CHARS} limit")

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / "entry.txt"
        out_path.write_text(line + "\n", encoding="utf-8")
        os.chmod(out_path, 0o644)
    except OSError as exc:
        return fail(f"cannot write output: {exc}")

    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
