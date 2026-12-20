# Behavior to confirm before changing the report

These observations come from the [reporting scripts](../legacy/). The [open questions](unknowns.md) separate observed effects from business intent. Each item is a possible defect, pending confirmation by the maintainer.

## Working directory

`legacy/run.sh:2` does not check whether the directory change succeeded, so the next command can look for the program and input in the caller's directory.

## Row handling

`legacy/report.py:10` catches every ordinary exception in the row calculation, so a misspelled header can yield a successful zero report.

## Precision

`legacy/report.py:9` accumulates binary floats before integer formatting at `legacy/report.py:13`, which can [reduce a decimal amount by a scaled unit](processes.md#calculation).

## Write order

`legacy/report.py:13` clears the previous report before integer formatting can fail, leaving no usable result at that path.
