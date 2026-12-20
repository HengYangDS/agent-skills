# Cleaning log

- **Duplicates:** ID 2 appeared twice with identical fields. Kept the first copy, leaving 5 unique rows from 6.
- **Dates:** Standardized to `YYYY-MM-DD`. Read `Jan 16 2023` as `2023-01-16` and `15/01/23` as `2023-01-15` (day/month/year).
- **Countries:** Mapped `USA` and `U.S.A.` to `United States`.
- **Amounts:** Removed dollar signs and thousands separators, keeping two decimal places. No currency conversion was made.
- **Missing amounts:** Kept both rows and used empty fields for ID 3 (blank) and ID 4 (`NA`). Only 3 of 5 rows have known amounts.
