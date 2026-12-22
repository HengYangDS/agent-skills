"""Convert CSV to a JSON array of objects keyed by the header row."""

import argparse
import csv
import io
import json
import sys


class CsvError(Exception):
    pass


def csv_to_json(text: str) -> list[dict[str, str]]:
    reader = csv.DictReader(io.StringIO(text.removeprefix("\ufeff")))
    rows = []
    for index, row in enumerate(reader, start=1):
        if None in row:
            raise CsvError(f"row {index} has more fields than the header")
        rows.append({k: ("" if v is None else v) for k, v in row.items()})
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert CSV to a JSON array of objects.")
    parser.add_argument("input", nargs="?", default="-", help="CSV file path, or - for stdin (default)")
    parser.add_argument("-o", "--output", help="write JSON to this file instead of stdout")
    parser.add_argument("--indent", type=int, default=None, help="JSON indent (default: compact)")
    args = parser.parse_args(argv)
    if args.indent is not None and args.indent < 0:
        parser.error("--indent must be >= 0")

    try:
        if args.input == "-":
            text = sys.stdin.buffer.read().decode("utf-8-sig")
        else:
            with open(args.input, encoding="utf-8-sig", newline="") as f:
                text = f.read()
        rows = csv_to_json(text)
    except CsvError as exc:
        print(f"csv2json: {exc}", file=sys.stderr)
        return 1
    except (OSError, UnicodeDecodeError) as exc:
        print(f"csv2json: {exc}", file=sys.stderr)
        return 1

    out = json.dumps(rows, ensure_ascii=False, indent=args.indent) + "\n"
    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(out)
        except OSError as exc:
            print(f"csv2json: {exc}", file=sys.stderr)
            return 1
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
