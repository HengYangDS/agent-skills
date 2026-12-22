import argparse
import csv
import json


def main():
    parser = argparse.ArgumentParser(
        description="Convert a UTF-8 CSV file to a JSON array on standard output."
    )
    parser.add_argument("source", help="CSV file with unique column names")
    args = parser.parse_args()

    records = []
    try:
        with open(args.source, encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source, strict=True)
            header = next(reader, [])
            if not header or any(not name.strip() for name in header):
                parser.error("expected a header with nonempty column names")
            if len(set(header)) != len(header):
                parser.error("column names must be unique")
            for row in reader:
                if len(row) != len(header):
                    parser.error(
                        f"line {reader.line_num}: expected {len(header)} fields, got {len(row)}"
                    )
                records.append(dict(zip(header, row)))
    except (OSError, UnicodeError, csv.Error) as error:
        parser.error(str(error))

    print(json.dumps(records))


if __name__ == "__main__":
    main()
