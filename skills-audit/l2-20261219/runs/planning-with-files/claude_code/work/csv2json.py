#!/usr/bin/env python3
"""Convert CSV to a JSON array of objects keyed by the header row."""

import argparse
import csv
import io
import json
import sys


def convert(text):
    """Return rows of CSV text as dicts; values stay strings. Raises ValueError on a row wider than the header."""
    reader = csv.DictReader(io.StringIO(text, newline=""))
    rows = []
    for lineno, row in enumerate(reader, start=2):
        if None in row:
            raise ValueError(f"row {lineno} has more fields than the header")
        rows.append({k: ("" if v is None else v) for k, v in row.items()})
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description="Convert CSV to JSON.")
    parser.add_argument("input", nargs="?", default="-", help="CSV file, or - for stdin (default)")
    parser.add_argument("-o", "--output", help="JSON file to write (default: stdout)")
    parser.add_argument("--indent", type=int, default=2, help="JSON indent width (default: 2)")
    args = parser.parse_args(argv)

    try:
        if args.input == "-":
            text = sys.stdin.read()
        else:
            with open(args.input, encoding="utf-8-sig", newline="") as f:
                text = f.read()
        data = json.dumps(convert(text), ensure_ascii=False, indent=args.indent or None) + "\n"
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(data)
        else:
            sys.stdout.write(data)
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
