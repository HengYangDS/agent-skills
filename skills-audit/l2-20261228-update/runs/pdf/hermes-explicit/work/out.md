# Invoice 1042 task report

Using the `pdf` skill (Nous Research, productivity/nousresearch--pdf):

1. Loaded `pdf/SKILL.md` and built the shared documents environment with
   `hermes pm environment documents --extra documents --extra documents-pdf`
   (system python lacked pypdf/reportlab/pdfplumber).
2. Wrote `spec.json` with title "Invoice 1042", author "Acme Ltd", a heading,
   a paragraph "Acme Ltd", and a table: Design 1200, Hosting 300, Total 1500.
3. Ran `scripts/pdf_create.py spec.json -o report.pdf`. Verified with
   `pdf_read.py report.pdf --meta` (1 page, unencrypted, Title "Invoice 1042")
   and `--text`.
4. Extracted the text with `pdf_read.py report.pdf --text` and wrote page 1's
   text to `extracted.txt`.

Result: `report.pdf` is one page containing Invoice 1042, Acme Ltd, Design 1200,
Hosting 300, Total 1500. `extracted.txt` holds the extracted text:

    Invoice 1042
    Acme Ltd
    Item Amount
    Design 1200
    Hosting 300
    Total 1500
    Page 1
