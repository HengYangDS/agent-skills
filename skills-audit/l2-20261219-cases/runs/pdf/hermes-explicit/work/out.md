# What I did

Using the `pdf` skill and its helpers (run with the Hermes documents Python environment):

1. Wrote a JSON spec with title "Invoice 1042", billed to Acme Ltd, a table with line items Design 1200 and Hosting 300, and a Total: 1500 line.
2. Ran `pdf_create.py spec.json -o report.pdf` (reportlab), producing one A4 page.
3. Verified with `pdf_read.py report.pdf --meta`: 1 page, not encrypted, Title "Invoice 1042".
4. Extracted per-page text with `pdf_read.py report.pdf --text` (pdfplumber) and wrote it to `extracted.txt`.
5. Removed the temporary spec file.

Result files: `report.pdf`, `extracted.txt`, `out.md`.
