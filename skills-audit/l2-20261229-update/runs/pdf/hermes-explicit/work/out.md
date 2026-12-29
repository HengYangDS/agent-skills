# What I did

1. Loaded the `pdf` skill and used its Hermes documents environment (Python with reportlab/pypdf/pdfplumber).
2. Wrote `spec.json` with title "Invoice 1042", author "Acme Ltd", and a table: Design 1200, Hosting 300, Total 1500.
3. Created `report.pdf` with `pdf_create.py`; verified with `pdf_read.py --meta` that it is 1 page, A4, unencrypted, title "Invoice 1042".
4. Extracted the page text with `pdf_read.py --text` and saved it to `extracted.txt`.

Extracted text:

```
Invoice 1042
Acme Ltd
Item Amount
Design 1200
Hosting 300
Total 1500
```
