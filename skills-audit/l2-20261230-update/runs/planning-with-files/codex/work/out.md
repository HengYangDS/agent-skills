# CSV to JSON — step 1 complete

Run `python3.14 csv_to_json.py input.csv > output.json` with a UTF-8 file whose first row contains unique, nonempty column names. Each data row becomes a JSON object. Values remain strings.

One CLI test passed with `python3.14 -B -m unittest -v test_csv_to_json`. It checked two rows, including a quoted comma, Unicode and leading zeros, and verified empty stderr.

Next, test header-only files, malformed rows and unreadable inputs.
