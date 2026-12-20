import argparse
import csv
import json


def read_records(source):
    reader = csv.reader(source, strict=True)
    headers = next(reader, None)
    if not headers or not all(name.strip() for name in headers):
        raise ValueError("a header row with nonblank names is required")
    if len(set(headers)) != len(headers):
        raise ValueError("column names must be unique")

    records = []
    for row in reader:
        if len(row) != len(headers):
            raise ValueError(
                f"line {reader.line_num}: expected {len(headers)} fields, got {len(row)}"
            )
        records.append(dict(zip(headers, row)))
    return records


def main():
    parser = argparse.ArgumentParser(
        description="Write CSV rows to stdout as a JSON array, keeping values as strings."
    )
    parser.add_argument("input", help="UTF-8 CSV file with a header row")
    args = parser.parse_args()
    try:
        with open(args.input, encoding="utf-8-sig", newline="") as source:
            records = read_records(source)
    except (OSError, csv.Error, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(records))


if __name__ == "__main__":
    main()
