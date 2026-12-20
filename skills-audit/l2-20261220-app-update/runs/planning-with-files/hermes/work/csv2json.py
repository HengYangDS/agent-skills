#!/usr/bin/env python3
"""Convert a CSV file to a JSON array of row objects."""

import argparse
import csv
import json
import sys


def convert(reader):
    """Return rows as dicts of strings; header-only or empty input gives []."""
    r = csv.DictReader(reader, restval="")
    rows = []
    for row in r:
        if None in row:
            raise ValueError(f"line {r.line_num}: more fields than header")
        rows.append({k: ("" if v is None else v) for k, v in row.items()})
    return rows


def main(argv=None):
    p = argparse.ArgumentParser(description="Convert CSV to JSON")
    p.add_argument("input", help="CSV file, or - for stdin")
    p.add_argument("output", nargs="?", help="JSON file (default: stdout)")
    args = p.parse_args(argv)

    src = sys.stdin if args.input == "-" else open(args.input, newline="", encoding="utf-8")
    try:
        rows = convert(src)
    except ValueError as e:
        p.error(str(e))
    finally:
        if src is not sys.stdin:
            src.close()

    out = json.dumps(rows, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(out)
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
