# Unknowns

- **History.** The directory is not a git repository and holds no old docs or changelog, so when or why the tool was written, and what "Ask Dana before changing" refers to, could not be determined. Checked: `git status` (not a repository), `ls -la legacy` (only the two files).
- **Who uses it and what runs it.** No scheduler entry, wrapper, or caller exists in this tree. Whether anything invokes `run.sh` on a schedule was not checked outside this directory.
- **Real input data.** No `orders.csv` is present, so the real column set, size, and value formats (currency symbols, thousands separators, negative amounts) are unknown. The code only parses plain floats.
- **Non-UTF-8 or non-Unix input.** Not tested; the code relies on the host's default encoding and CSV newline handling.
- **Why the total is scaled by 100 and truncated.** Intent is not stated in the code; the docs report the behaviour without inferring a purpose.
