# What I did

1. Wrote the invoice content as Markdown (title "Invoice 1042", Acme Ltd, table with Design 1200, Hosting 300, Total 1500) and converted it to `report.pdf` with `pandoc --pdf-engine=typst`. Verified the PDF is one letter page.
2. Extracted the text with `pdftotext -layout report.pdf extracted.txt`; the file contains the title, client, both line items and the total 1500.
