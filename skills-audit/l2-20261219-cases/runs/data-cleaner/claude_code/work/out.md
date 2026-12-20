# Cleaning log: data.csv -> cleaned.csv

6 data rows in, 5 out. Script: `clean.py` (stdlib only).

| Issue | Found | Fix |
| --- | --- | --- |
| Duplicate row | id 2 appeared twice, identical | Removed one copy |
| Mixed date formats | `2023-01-15`, `Jan 16 2023`, `15/01/23` | Normalized to ISO `YYYY-MM-DD`; `15/01/23` read as day/month/year -> `2023-01-15` |
| Country name variants | `USA`, `U.S.A.`, `United States` | All mapped to `United States`; `Canada` kept as is |
| Currency strings | `"$1,200.00"`, `"$980.00"`, `"$2,400.00"` | Stripped `$` and `,`, stored as float with 2 decimals |
| Missing amounts | id 3 was empty, id 4 was `NA` | Both stored as blank (missing); not imputed, since the true value is unknown |

Notes:
- 2 of 5 cleaned rows have no amount. Drop them or exclude them per analysis rather than treating blank as 0.
- Date formats `MM/DD/YY` (e.g. `01/15/23`) would be misread by the day-first rule; this file only has `15/01/23`, which is unambiguous.
