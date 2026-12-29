# CSV to JSON CLI status

Step 1 of 3 is complete. The proposed command and example are in [findings.md](findings.md). Python 3.14 converted two rows in memory and matched the expected JSON, preserving leading zeros, a quoted comma and Unicode.

The CLI and automated tests remain pending. Next, implement `csv2json.py` and compare its output with the same example.
