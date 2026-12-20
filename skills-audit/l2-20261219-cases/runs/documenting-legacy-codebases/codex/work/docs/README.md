# Legacy reporting

The [reporting tool](../legacy/) turns a CSV of orders into a single integer total in `summary.txt`. It runs once per invocation. A successful exit can still mean that the report left out orders.

Start with the [worked example](processes.md#try-a-report). It uses temporary files so you can check the result without replacing an existing report.

## System boundary

The [shell wrapper](../legacy/run.sh) chooses a working directory and input file, then starts the [Python program](../legacy/report.py). Running Python directly lets you choose the input. The two commands can read and write different files even when you launch them from the same directory.

Python's standard library handles CSV input, calculation and text output. The filesystem is the only data exchange visible in the scripts. The [project note](../README.md) names the person to consult before changing the tool.

## Reading guide

- [Commands and files](reference.md): choose an entry point, set `OUT_DIR` and check the file formats.
- [From orders to a report](processes.md): reproduce a total and diagnose missing rows, unexpected numbers or stale output.
- [Findings](findings.md): locate behavior that needs a maintainer's judgment before a fix.
- [Open questions](unknowns.md): distinguish local behavior from business rules and deployment details.
- [Evidence and coverage](coverage.md): identify the source snapshot, local checks and review status.

## How to read the evidence

Descriptions are **sourced** from the linked files unless marked **measured**. Measured results come from local runs with synthetic data. Neither establishes what runs in production.

An **estimate** would depend on stated assumptions. The open questions identify missing evidence instead of estimating business rules.
