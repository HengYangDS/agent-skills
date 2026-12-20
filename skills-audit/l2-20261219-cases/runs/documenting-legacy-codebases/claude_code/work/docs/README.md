# Documentation index

This tree documents the legacy reporting tool in `legacy/`: how it works, its entry points, its data flow, and the behaviors most likely to surprise a caller. The code remains the authority on how the tool is implemented; every descriptive document names the module it describes in its opening and sits still while that module is refactored.

Status: drafted. Claims were measured against the code in this working tree on 2026-12-19; a second-reader review of the tree is pending (see [coverage.md](coverage.md)).

## How to read this

- **Measured**: reproduced by running the code in this tree. All behavior claims in this tree are Measured unless marked otherwise; the survey commands are in [coverage.md](coverage.md).
- **Sourced**: taken from a named file in the repository.
- **Estimated**: not used; no claim in this tree is an estimate.

Surprising but real behavior is described in the owning document as behavior. Behavior that looks like a defect is listed once, with its source location, in [findings.md](findings.md) for the owner to classify. The repository-level `README.md` is kept as found.

## Documents

| Document | Purpose |
| --- | --- |
| [overview.md](overview.md) | System boundary, entry points, dependency map, and data flow at a glance |
| [report-pipeline.md](report-pipeline.md) | Processing steps, accumulation and input quirks, wrapper behavior, error behavior |
| [api-reference.md](api-reference.md) | Entry points, arguments, input CSV format, and output file format |
| [config-reference.md](config-reference.md) | Every input knob and fixed value, with defaults and binding evidence |
| [data-model.md](data-model.md) | Input record shape, output value, ownership, and lifecycle |
| [processes.md](processes.md) | End-to-end report run and its failure paths |
| [diagrams/README.md](diagrams/README.md) | Process diagram index and source file |
| [integrations.md](integrations.md) | External systems touched (none) |
| [history.md](history.md) | What repository history shows (no version-control metadata exists) |
| [findings.md](findings.md) | Suspected defects, one line each with source location |
| [coverage.md](coverage.md) | Inventory denominators, survey commands, measured probes, per-document status |
| [unknowns.md](unknowns.md) | What was not determined and what was checked before stopping |
