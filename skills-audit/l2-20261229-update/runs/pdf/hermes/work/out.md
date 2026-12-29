# Invoice 1042 task

Created `report.pdf` (one page) and `extracted.txt` from it.

- Written a plain-text invoice for Acme Ltd: title "Invoice 1042", items Design 1200 and Hosting 300, total 1500.
- Converted it to PDF with macOS `cupsfilter` (no PDF generation library was installed; pandoc had no PDF engine).
- Extracted the PDF text with `pdftotext -layout report.pdf extracted.txt`; verified with `pdfinfo` that the PDF is one page and that the extracted text contains the title, both items and the total.
