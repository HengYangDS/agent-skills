# What I did

Used the `pdf` skill (pdf_create.py / pdf_read.py) with the Hermes documents environment.

1. Wrote `spec.json`: title "Invoice 1042", author "Acme Ltd", a heading, a paragraph naming Acme Ltd, and a table with line items Design 1200 and Hosting 300 plus Total 1500.
2. Ran `pdf_create.py spec.json -o report.pdf` to build `report.pdf`.
3. Verified with `pdf_read.py report.pdf --meta`: 1 page, A4, not encrypted, Title "Invoice 1042", no scanned pages.
4. Ran `pdf_read.py report.pdf --text` and saved the extracted page text to `extracted.txt`.

Extracted text:

    Invoice 1042
    Acme Ltd
    Item Amount
    Design 1200
    Hosting 300
    Total 1500
    Page 1
