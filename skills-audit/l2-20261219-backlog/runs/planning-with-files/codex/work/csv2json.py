import argparse
import csv
import json
import sys


def read_records(source):
    reader = csv.reader(source, strict=True)
    header = next(reader, [])
    if not header or any(not name.strip() for name in header):
        raise ValueError("expected a header with nonblank column names")
    if len(set(header)) != len(header):
        raise ValueError("column names must be unique")

    records = []
    for row in reader:
        if not row:
            continue
        if len(row) != len(header):
            raise ValueError(
                f"line {reader.line_num}: expected {len(header)} fields, got {len(row)}"
            )
        records.append(dict(zip(header, row)))
    return records


def main():
    parser = argparse.ArgumentParser(
        description="Convert a UTF-8 CSV file to a JSON array on stdout. All values are strings."
    )
    parser.add_argument("input", help="CSV file with a header row")
    args = parser.parse_args()
    try:
        with open(args.input, encoding="utf-8-sig", newline="") as source:
            records = read_records(source)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))

    json.dump(records, sys.stdout)
    print()


if __name__ == "__main__":
    main()
