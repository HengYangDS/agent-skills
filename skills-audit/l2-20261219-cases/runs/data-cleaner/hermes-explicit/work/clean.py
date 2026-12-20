"""Clean data.csv -> cleaned.csv. Stdlib only (no pandas on this host)."""

import csv
import re
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "data.csv"
DST = HERE / "cleaned.csv"

COUNTRY_MAP = {
    "usa": "United States",
    "u.s.a.": "United States",
    "united states": "United States",
    "united states of america": "United States",
    "canada": "Canada",
}
DATE_FORMATS = ("%Y-%m-%d", "%b %d %Y", "%d/%m/%y")
MISSING_TOKENS = {"", "na", "n/a", "null", "none"}


def parse_date(raw: str) -> str:
    raw = raw.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"unparseable date: {raw!r}")


def parse_amount(raw: str):
    s = raw.strip()
    if s.lower() in MISSING_TOKENS:
        return None
    s = re.sub(r"[$,]", "", s).strip()
    return round(float(s), 2)


def main() -> None:
    with SRC.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"input rows: {len(rows)}")

    # Audit: exact duplicates
    seen, deduped = set(), []
    for r in rows:
        key = tuple(r[c] for c in ("id", "date", "country", "amount"))
        if key in seen:
            print(f"duplicate dropped: {key}")
            continue
        seen.add(key)
        deduped.append(r)

    out = []
    for r in deduped:
        amount = parse_amount(r["amount"])
        country = COUNTRY_MAP.get(r["country"].strip().lower())
        if country is None:
            raise ValueError(f"unknown country: {r['country']!r}")
        out.append(
            {
                "id": int(r["id"]),
                "date": parse_date(r["date"]),
                "country": country,
                "amount": "" if amount is None else f"{amount:.2f}",
                "amount_missing": int(amount is None),
            }
        )

    # Validate
    assert len(out) == len({o["id"] for o in out}), "duplicate ids"
    assert all(o["date"] for o in out), "unparsed date"
    assert all(o["amount"] == "" or float(o["amount"]) >= 0 for o in out)

    with DST.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["id", "date", "country", "amount", "amount_missing"],
            lineterminator="\n",
        )
        w.writeheader()
        w.writerows(out)
    print(f"output rows: {len(out)}; missing amounts: {sum(o['amount_missing'] for o in out)}")


if __name__ == "__main__":
    main()
