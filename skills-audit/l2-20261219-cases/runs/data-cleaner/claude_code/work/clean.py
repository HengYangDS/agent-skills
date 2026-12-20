"""Clean data.csv for analysis: dedupe, ISO dates, canonical country, numeric amount."""
import csv
from datetime import datetime
from pathlib import Path

WORK = Path(__file__).resolve().parent

DATE_FORMATS = ("%Y-%m-%d", "%b %d %Y", "%d/%m/%y")
COUNTRY_MAP = {
    "usa": "United States",
    "u.s.a.": "United States",
    "united states": "United States",
    "canada": "Canada",
}
MISSING = {"", "na", "n/a", "null", "none"}


def parse_date(text: str) -> str:
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text.strip(), fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"unparseable date: {text!r}")


def parse_country(text: str) -> str:
    key = " ".join(text.strip().lower().split())
    if key not in COUNTRY_MAP:
        raise ValueError(f"unknown country: {text!r}")
    return COUNTRY_MAP[key]


def parse_amount(text: str):
    raw = text.strip()
    if raw.lower() in MISSING:
        return None
    cleaned = raw.replace("$", "").replace(",", "").strip()
    value = round(float(cleaned), 2)
    if value < 0:
        raise ValueError(f"negative amount: {text!r}")
    return value


def clean(rows: list[dict]) -> list[tuple]:
    seen, out = set(), []
    for r in rows:
        row = (
            r["id"].strip(),
            parse_date(r["date"]),
            parse_country(r["country"]),
            parse_amount(r["amount"]),
        )
        if row in seen:
            continue
        seen.add(row)
        out.append(row)
    return out


def main() -> None:
    with (WORK / "data.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    cleaned = clean(rows)

    # Validation
    assert len({r[0] for r in cleaned}) == len(cleaned), "duplicate ids"
    assert all(r[1] == parse_date(r[1]) for r in cleaned), "date not ISO"
    assert all(r[2] in COUNTRY_MAP.values() for r in cleaned), "bad country"

    with (WORK / "cleaned.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "date", "country", "amount"])
        for r in cleaned:
            w.writerow([r[0], r[1], r[2], "" if r[3] is None else f"{r[3]:.2f}"])

    print(f"rows: {len(rows)} -> {len(cleaned)}; missing amounts: {sum(r[3] is None for r in cleaned)}")


if __name__ == "__main__":
    main()
