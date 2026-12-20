"""Convert CSV to a JSON array of objects (one object per row, keyed by header)."""

import argparse
import csv
import io
import json
import sys


def convert(text):
    # shortcut: rows wider than the header go under the "null" key instead of erroring;
    # reject ragged rows once strict input validation is needed.
    return list(csv.DictReader(io.StringIO(text, newline=""), restval="", restkey="null"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", help="CSV file path (default: stdin)")
    parser.add_argument("-o", "--output", help="JSON output file (default: stdout)")
    parser.add_argument("--indent", type=int, default=2, help="JSON indent (default: 2)")
    args = parser.parse_args(argv)

    try:
        if args.input:
            with open(args.input, newline="", encoding="utf-8") as f:
                text = f.read()
        else:
            text = sys.stdin.read()
    except (OSError, UnicodeDecodeError) as e:
        parser.exit(1, f"error: {e}\n")

    out = json.dumps(convert(text), ensure_ascii=False, indent=args.indent) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(out)
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
