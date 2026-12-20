# What I did

1. Wrote `invoice.typ`, a Typst source for an A4 page with the heading
   "Invoice 1042", the customer line "Bill to: Acme Ltd", and a two-column
   table listing Design 1200, Hosting 300 and Total 1500.
2. Compiled it with `typst compile invoice.typ report.pdf`. `pdfinfo` reports
   one page, A4 (595.276 x 841.89 pts).
3. Extracted the text with `pdftotext -layout report.pdf extracted.txt`.
   The output contains "Invoice 1042", "Acme Ltd", "Design 1200",
   "Hosting 300" and "Total 1500".

Files produced in this directory: `invoice.typ` (source), `report.pdf`,
`extracted.txt`, `out.md`.
