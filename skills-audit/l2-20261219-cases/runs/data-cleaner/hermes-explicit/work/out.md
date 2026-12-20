# Cleaning log: data.csv → cleaned.csv

Input: 6 rows, 4 columns (`id, date, country, amount`). Output: 5 rows, 5 columns (added `amount_missing`). Script: `clean.py` (stdlib only; pandas is not installed on this host).

## Issues found and fixes

1. **Exact duplicate row.** `id=2` (`Jan 16 2023, U.S.A., $980.00`) appeared twice. Dropped the second copy, kept the first.
2. **Mixed date formats.** `2023-01-15` (ISO), `Jan 16 2023` (month name), `15/01/23` (DD/MM/YY), `2023-02-01`. Parsed each with its format and wrote ISO `YYYY-MM-DD`. `15/01/23` is unambiguous because 15 cannot be a month; it becomes `2023-01-15`.
3. **Inconsistent country names.** `USA`, `U.S.A.`, `United States` all map to `United States`; `Canada` is already canonical. Case-insensitive mapping; an unknown value would raise.
4. **Currency strings in `amount`.** `"$1,200.00"`, `"$980.00"`, `"$2,400.00"` → numeric `1200.00`, `980.00`, `2400.00` (stripped `$` and commas).
5. **Missing amounts.** `id=3` (blank) and `id=4` (`NA`) have no amount — 2 of 5 rows (40%). Left blank (NaN), not imputed: the skill's guide suggests dropping or advanced imputation above 30% missing, and with n=5 a median fill would invent 40% of the values. Added `amount_missing` (1 = missing) so downstream code can filter or exclude explicitly.
6. **Type checks.** `id` is an integer column; dates validated by parsing; amounts validated non-negative; no duplicate ids after dedup (asserted in `clean.py`).

## Not done

- No outlier handling: 3 non-null amounts (980, 1200, 2400) are too few for a meaningful IQR/Z-score check.
- No imputation or row removal for the two missing amounts; the choice is left to the analysis via `amount_missing`.
