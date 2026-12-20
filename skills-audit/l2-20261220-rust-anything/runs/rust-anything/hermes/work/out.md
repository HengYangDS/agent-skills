# Rust migration plan: work (Python)

1 package, 1 source file (11 lines), 0 test files, 0 UI files, grouped into 1 unit.

| Ready | Caution | Blocked | Keep in source language |
| ---: | ---: | ---: | ---: |
| 1 | 0 | 0 | 0 |

## Start here

Check runtime dependencies and side effects before porting. Priority combines readiness, loops, tests and size. Test counts show direct runtime imports.

| # | Unit | Status | Next step | Lines | Priority | Readiness | Tests | Bridge | Main risks |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| 1 | `src/pricing.py` | ready | record | 11 | 68 | 96 | 0 | PyO3 | Dynamic typing (2) |

### `src/pricing.py`

11 lines in 1 file, full import wave 0, priority 68, readiness 96, bridge **PyO3**.

- Leaf: imports no other unit.
- No tests found: write characterization tests against the original code first.
- Dynamic typing x2: `src/pricing.py:1`, `src/pricing.py:7`

## Why these picks, and what is left to decide

- `src/pricing.py`: Pick 1 of 1: priority 68, readiness 96, 11 lines, status ready. Runtime wave 0. Record representative inputs and expected outputs before porting.

## Order by package

The full import wave includes type-only dependencies. Use the runtime plan under Start here for port order.

### 1. root (`.`, portable, 0 test files)

| Full import wave | Unit | Status | Lines | Readiness | Bridge | Main risks |
| ---: | --- | --- | ---: | ---: | --- | --- |
| 0 | `src/pricing.py` | ready | 11 | 96 | PyO3 | Dynamic typing (2) |

## Risk guide

- **Dynamic typing** (Medium): Values whose shape is checked at runtime need an explicit Rust enum or `serde_json::Value`.

## First to port

`rust-anything analyze` ranks `src/pricing.py` first (the only unit: ready, priority 68, readiness 96).

Its first step is **record**: record representative inputs and expected outputs from the original code before porting. The tool also notes there are no tests, so write characterization tests against the original first.
