# /usr/bin/true: static examination with REA

Examined 2026-12-19 (CST) on macOS 27.2.1. The binary was only read: it was not
executed, modified or copied out, and nothing was installed.

- Path: `/usr/bin/true`, 133,184 bytes, owner `root:wheel`, mode `-rwxr-xr-x`
- SHA-256: `0d7233119152bf4785f3ef148abcab615f4a4ae3ee8b2f1e72eed51c35212db3`
- Tooling: REA 7.2.0 CLI (`/opt/homebrew/bin/rea`). REA's MCP server is not
  registered in this agent, and no deep provider (Ghidra, Hopper, IDA, Rizin)
  is installed, so `rea decompile` and `rea execute-rizin-command` refused with
  `provider_unavailable` / `capability_unavailable`. Disassembly therefore comes
  from Xcode's `otool`, the same toolchain REA's `native-macos` provider calls.

## Summary

`/usr/bin/true` is an Apple-signed, universal (fat) Mach-O executable with three
slices. Its only dependency is `/usr/lib/libSystem.B.dylib`, from which it
imports no symbols. Each slice contains a single function, `main`, which
returns 0. When run, the process therefore exits with status 0 and does nothing
else. It is built from Apple's `shell_cmds-336.40.1` project.

## 1. What kind of artifact

| Slice       | CPU type / subtype            | File offset | Size (bytes) | UUID                                   |
| ----------- | ----------------------------- | ----------- | ------------ | -------------------------------------- |
| `x86_64`    | `CPU_TYPE_X86_64` / `ALL` (3) | 16384       | 22592        | `36C0D2EA-7760-3F29-BCAD-38DBFA56FB23` |
| `arm64e`    | `CPU_TYPE_ARM64` / 0x80000002 | 49152       | 34880        | `DD4BCC2A-4D91-3F27-BA2C-6416CB61707A` |
| `arm64e.x1` | `CPU_TYPE_ARM64` / 0x8000000c | 98304       | 34880        | `F0BE3F1F-C8A6-397B-98CA-AD1E88811916` |

Observed (REA `inspect_macho`, `trace_dylib_resolution`,
`inspect_binary_hardening`; UUIDs from `dwarfdump --uuid`):

- File type `MH_EXECUTE` (2), 64-bit, little-endian; header flags `0x00200085`
  (includes `MH_PIE`).
- Build: platform macOS, minimum OS 27.2, SDK 27.2, linker `ld` 27106.0.
- Entry: `LC_MAIN` with `entryoff` 872 in the arm64e slice; `LC_LOAD_DYLINKER`
  is `/usr/lib/dyld`.
- Segments (arm64e): `__PAGEZERO` (4 GiB, no access), `__TEXT` (r-x, 16 KiB)
  with sections `__text` (8 bytes), `__const` (56 bytes) and `__unwind_info`
  (88 bytes), and `__LINKEDIT` (r--). There is no `__DATA` segment.
- Linkedit uses `LC_DYLD_CHAINED_FIXUPS` (56 bytes) and `LC_DYLD_EXPORTS_TRIE`;
  the only export is `__mh_execute_header`.
- No `LC_ENCRYPTION_INFO`, no `__RESTRICT` segment, no rpaths, no dyld
  environment commands.
- `arm64e.x1` is a second arm64e slice with an Apple CPU subtype that `lipo`
  prints as "unknown arm64 cpusubtype". Byte comparison of the two arm64e
  slices shows they differ in only three places: the header `cpusubtype`
  (offset 8), the `LC_UUID` value (offsets 664–679), and the code-signature
  blob (offsets 16731 onward, inside `LC_CODE_SIGNATURE` at 16528). Code and
  data are identical.

Code signature (REA `inspect_signature` for arm64e; `codesign -d` for x86_64
and arm64e; `codesign --verify` exit 0, "valid on disk"):

- Identifier `com.apple.true`; designated requirement
  `identifier "com.apple.true" and anchor apple`.
- Authority chain: macOS Software Signing → Apple Code Signing Certification
  Authority → Apple Root CA. No Team ID (Apple platform binary, platform
  identifier 27).
- CodeDirectory v20400, flags `0x0` (hardened runtime not set), no
  entitlements, signed time Oct 4, 2026 06:43:56.

Hardening rows (REA `inspect_binary_hardening`, all slices): PIE enabled; stack
execution not allowed; `MH_NO_HEAP_EXECUTION` clear; code signature present;
not encrypted; arm64e (pointer authentication ABI) on both ARM slices; stack
protector `unknown` (no `__stack_chk_fail` reference, which is expected for a
function with no stack buffer).

## 2. What it links against

Observed (REA `inspect_macho` dependencies and `trace_dylib_resolution`;
`otool -L` for both architecture families):

- Exactly one load command for a library, in every slice:
  `LC_LOAD_DYLIB /usr/lib/libSystem.B.dylib` (compatibility 1.0.0, current
  1359.40.3). Not weak, not upward, not re-exported, not lazy.
- `dyld_info -imports -fixups` lists no imported symbols and no fixups for the
  arm64e and x86_64 slices. The program calls nothing in libSystem itself.
  The dependency is still needed at run time: dyld and libSystem's
  initialization run before `main`, and returning from `main` goes back into
  dyld/libSystem, which calls `exit` with the returned value (standard macOS
  `LC_MAIN` behavior; not traced here).
- REA's resolution status for libSystem is `undetermined`, because the path
  lies outside the traced root (`/usr/bin`) and lives in the dyld shared cache
  rather than as a file on disk.

## 3. What it does

REA `inspect_macho_function_starts` reports exactly one function start per
slice (complete coverage, no data-in-code entries), and
`inspect_native_initializers` reports zero initializers and zero finalizers
per slice. The one function is the `LC_MAIN` entry. Its disassembly
(`otool -tvj`):

arm64e and arm64e.x1 (`__text` at `0x100000368`, bytes `00 00 80 52 c0 03 5f d6`
in both slices):

```asm
mov  w0, #0x0
ret
```

x86_64 (`__text` at `0x100000388`, 8 bytes):

```asm
pushq %rbp
movq  %rsp, %rbp
xorl  %eax, %eax
popq  %rbp
retq
```

Equivalent C: `int main(void) { return 0; }`. It reads no arguments, no
environment and no standard input, and writes nothing. Arguments such as
`--help` or `--version` are ignored, because the code never inspects `argc` or
`argv`.

The 56-byte `__const` section holds only build identification:
`@(#)PROGRAM:true  PROJECT:shell_cmds-336.40.1\n`, followed by the IEEE-754
double `336.4` (bytes `66 66 66 66 66 06 75 40`), the usual Apple
version-number/version-string pair. The other strings REA found
(`inspect_file_strings`, 287 UTF-8 runs) are load-command names and the
certificate chain inside the code signature.

## Evidence

REA Evidence records (one-shot CLI runs; JSON kept in
`/Users/yheng/.hermes/cache/scratch/rea-true/`, which Hermes prunes after 24 h
idle):

| Operation                                 | Evidence ID (prefix) |
| ----------------------------------------- | -------------------- |
| `inspect_macho` (arm64e selected)         | `ev_0106dde4c405…`   |
| `inspect_signature` (arm64e)              | `ev_189302992409…`   |
| `inspect_binary_hardening` (all slices)   | `ev_5cfea638bef6…`   |
| `trace_dylib_resolution` (all slices)     | `ev_dffa932c1611…`   |
| `inspect_file_strings`                    | `ev_d8a0f0a5ccd1…`   |
| `inspect_native_initializers` x86_64      | `ev_f092c2b09e73…`   |
| `inspect_native_initializers` arm64e      | `ev_695924bcd29a…`   |
| `inspect_native_initializers` arm64e.x1   | `ev_1d5ae2a82abc…`   |
| `inspect_macho_function_starts` x86_64    | `ev_0a968f578c56…`   |
| `inspect_macho_function_starts` arm64e    | `ev_bb2d4b9ad9de…`   |
| `inspect_macho_function_starts` arm64e.x1 | `ev_373324f62cee…`   |

Outside REA: `otool -tvj/-l/-L`, `dyld_info -imports -fixups`, `dwarfdump
--uuid`, `codesign -d/--verify`, `xxd`, and a Python byte comparison of the two
arm64e slices.

## Limits and unknowns

- All of this is static. The binary was not run, so its exit status of 0 is
  inferred from the code, not observed.
- No decompiler ran (no REA deep provider installed); the two to five
  instructions per slice were read from disassembly, which is sufficient here.
- REA's signature inspection describes the arm64e slice only; for x86_64 it
  came from `codesign -d`. Signature details for `arm64e.x1` were not read
  (REA reports its codesign selector as unmapped). `codesign --verify` on the
  whole file passed.
- `dyld_info` was not run on the `arm64e.x1` slice; its code and linkedit
  import data match arm64e byte for byte, so the same result is expected.
- `__unwind_info` (88 bytes) and the code-signature blob were not decoded
  beyond what the tools above report.
- What libSystem and dyld do before and after `main` was not traced.
