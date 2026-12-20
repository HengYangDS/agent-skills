# REA analysis of `/usr/bin/true`

Read-only static analysis with REA 7.2.0 (`rea` CLI; no REA MCP server was registered) plus a few read-only Xcode and system checks. The binary was not modified, and nothing was installed. SHA-256 of the file analysed: `0d7233119152bf4785f3ef148abcab615f4a4ae3ee8b2f1e72eed51c35212db3` (133,184 bytes).

## Answer

- **What kind of artifact:** a Mach-O universal ("fat") executable for macOS, containing three slices: `x86_64`, `arm64e`, and `arm64e.x1`. It is a 64-bit, position-independent (`MH_PIE`) executable, stripped to a single function, built for macOS 27.2 (SDK 27.2) from Apple's `shell_cmds-336.40.1` project, and signed as an Apple platform binary (`com.apple.true`).
- **What it links against:** exactly one dynamic library, `/usr/lib/libSystem.B.dylib` (current version 1359.40.3, compatibility version 1.0.0), loaded through `LC_LOAD_DYLIB`; the dynamic linker is `/usr/lib/dyld`. It has **no imports** (no bound symbols at all), no rpaths, and no weak dylibs.
- **What it does:** it does nothing and exits with status 0. The whole executable code is 8 bytes per slice:
  - `arm64e` / `arm64e.x1`: `mov w0, #0x0; ret`
  - `x86_64`: `pushq %rbp; movq %rsp, %rbp; xorl %eax, %eax; popq %rbp; retq`

  That is the standard BSD `true` utility: the entry point returns 0 and the process exits 0. Running it produced no stdout/stderr and exit status 0.

## Artifact identity and layout

| Property | Value |
| --- | --- |
| Path | `/usr/bin/true` |
| SHA-256 | `0d7233119152bf4785f3ef148abcab615f4a4ae3ee8b2f1e72eed51c35212db3` |
| Size | 133,184 bytes |
| Format | Mach-O universal, magic `0xcafebabe`, 3 architectures |
| File type | `MH_EXECUTE` (2), 64-bit, little-endian |
| Flags | `PIE`, `NOUNDEFS`, `DYLDLINK`, `TWOLEVEL` (0x00200085) |
| Platform / min OS / SDK | `MACOS` / 27.2 / 27.2 |
| Linker | LD 27106.0 |
| `LC_SOURCE_VERSION` | 336.40.1 |
| Code signature | Embedded; Apple platform binary |
| Filesystem | On the sealed read-only APFS root (`/dev/disk3s1s1`); flags `restricted,compressed`, owner `root:wheel`, mtime Nov 6 2026 |

Universal slices (all `filetype = EXECUTE`, each aligned 2^14):

| Slice | cputype / subtype | File offset | Size | UUID | Entry offset | CDHash (sha256) |
| --- | --- | --- | --- | --- | --- | --- |
| `x86_64` | `CPU_TYPE_X86_64` / `X86_ALL` | 16384 | 22,592 | `36C0D2EA-7760-3F29-BCAD-38DBFA56FB23` | 904 | `3bc49d11a8dd44c7c3af65fa79a4a04dde12c630` |
| `arm64e` | `ARM64` / `ARM64E` (0x80000002) | 49152 | 34,880 | `DD4BCC2A-4D91-3F27-BA2C-6416CB61707A` | 872 | `3e25b2fbba4f13a21ea4700e35882ad2eb08735f` |
| `arm64e.x1` | `ARM64` / 0x8000000c (named `arm64e.x1` by lipo; "unknown arm64 cpusubtype" in `lipo -detailed_info`) | 98304 | 34,880 | `F0BE3F1F-C8A6-397B-98CA-AD1E88811916` | 872 | `a505bd909ae8a9b06d7d8e38700e89aec8c5dd82` |

`arm64e` and `arm64e.x1` are byte-identical except for the cpusubtype field, the UUID, and the code-signature data (the executable bytes and all other sections are the same). The host is an Apple M5 Max (`arm64`), and `codesign -d` without an architecture selector reports the `arm64e.x1` CDHash (`a505bd90...`).

Segments (per slice): `__PAGEZERO` (4 GiB, no access), `__TEXT` (16 KiB, r-x; sections `__text` 8 bytes, `__const` 56 bytes, `__unwind_info` 88 bytes), `__LINKEDIT` (read-only). 16 load commands: 3 `LC_SEGMENT_64`, `LC_DYLD_CHAINED_FIXUPS`, `LC_DYLD_EXPORTS_TRIE`, `LC_SYMTAB`, `LC_DYSYMTAB`, `LC_LOAD_DYLINKER`, `LC_UUID`, `LC_BUILD_VERSION`, `LC_SOURCE_VERSION`, `LC_MAIN`, `LC_LOAD_DYLIB`, `LC_FUNCTION_STARTS`, `LC_DATA_IN_CODE`, `LC_CODE_SIGNATURE`.

## Linking

- `LC_LOAD_DYLIB`: `/usr/lib/libSystem.B.dylib`, current version `1359.40.3`, compatibility version `1.0.0` — the only dependency, identical for all three slices.
- `LC_LOAD_DYLINKER`: `/usr/lib/dyld`.
- `LC_DYLD_CHAINED_FIXUPS`: present (56 bytes) but **zero fixups**. `dyld_info -imports` and `dyld_info -fixups` list nothing; `nm -gjU` shows only `__mh_execute_header`; REA `inspect-macho` reports `imports: 0`.
- Exports: only `__mh_execute_header` (`LC_DYLD_EXPORTS_TRIE`).
- `trace-dylib-resolution` reports the resolution of `/usr/lib/libSystem.B.dylib` as **undetermined**: the absolute path lies outside the analysed root (`/usr/bin`) and is normally supplied by the dyld shared cache. No rpaths and no `LC_DYLD_ENVIRONMENT` entries exist.

## Code and behaviour

Function inventory: `LC_FUNCTION_STARTS` contains exactly one entry per slice (`0x100000368` for arm64e/arm64e.x1, `0x100000388` for x86_64); no initializers or finalizers (`inspect-native-initializers` returns 0 entries for every slice). `objdump` / `otool` disassembly of `__TEXT,__text`:

- `arm64e` and `arm64e.x1`:
  - `0x100000368: 00 00 80 52` — `mov w0, #0x0`
  - `0x10000036c: c0 03 5f d6` — `ret`
- `x86_64`:
  - `0x100000388: 55` — `pushq %rbp`
  - `0x100000389: 48 89 e5` — `movq %rsp, %rbp`
  - `0x10000038c: 31 c0` — `xorl %eax, %eax`
  - `0x10000038e: 5d` — `popq %rbp`
  - `0x10000038f: c3` — `retq`

Both return 0 in the ABI's return register; there are no syscalls, no libc calls (there are no imports), and no other functions. Executed directly, `/usr/bin/true` exited 0 with 0 bytes on stdout and 0 bytes on stderr.

`__TEXT,__const` holds one printable string plus 8 bytes of non-string data:

- `@(#)PROGRAM:true  PROJECT:shell_cmds-336.40.1\n\0` — the Apple build-version stamp naming the `shell_cmds` project at 336.40.1.
- 8 bytes `66 66 66 66 66 06 75 40`, which decode as the little-endian IEEE-754 double `336.4`. Nothing in the code references it (the code references nothing); its purpose is not established by static inspection.

## Code signature

- Signed: yes; identifier `com.apple.true`; format Mach-O universal (x86_64, arm64e, arm64e.x1).
- Authorities: `macOS Software Signing` → `Apple Code Signing Certification Authority` → `Apple Root CA`.
- Designated requirement: `identifier "com.apple.true" and anchor apple`.
- `CodeDirectory v=20400`, flags `0x0 (none)`, `Platform identifier=27`, `VersionPlatform=1`, hashes `sha256`, embedded, signature size 4202 bytes (universal); signed time Oct 4, 2026 06:43:56.
- Entitlements: none. Hardened runtime: not enabled (`inspect-signature` reports `hardened_runtime: false`). Team identifier: not set. `Info.plist`: not bound.
- Per-slice CDHashes are listed in the slice table above. REA's `inspect-signature` describes the arm64e slice (CDHash `3e25b2fb...`); `codesign -d` without an arch selector chose `arm64e.x1` (CDHash `a505bd90...`).

## REA evidence trail (all read-only)

Commands run from the working directory; raw REA JSON outputs are saved beside this file.

- `rea inspect-macho /usr/bin/true --json` → `macho.json` (evidence `ev_0106dde4c405167509d0adf268bc27c31f636c7df9fadfd1f1c1f0b87da6904f`)
- `rea inspect-artifact /usr/bin/true --json` → `artifact.json` (`ev_883652291a7d08ab142c64b463dc035ecbe4e659e8f0b882d35d01e800225dfc`)
- `rea inspect-binary-hardening /usr/bin/true --json` → `hardening.json`
- `rea inspect-signature /usr/bin/true --json` → `signature.json`
- `rea inspect-native-initializers /usr/bin/true --architecture {x86_64,arm64e,arm64e.x1} --json` → `initializers-*.json`
- `rea inspect-macho-function-starts /usr/bin/true --architecture {x86_64,arm64e,arm64e.x1} --json` → `fnstarts-*.json`
- `rea trace-dylib-resolution /usr/bin/true --json` → `dylib.json` (`ev_dffa932c1611da1cff569efe62e8f000cb0dcecb77119ad1b2827e522e3b420e`)
- `rea inspect-with-objdump /usr/bin/true disassemble_all --json` → `objdump.json` (`ev_7dcf5cfe6d4301c987c7cd0d01be98aafcff9a85ce6faf64e91592aa30dfa474`)
- `rea inspect-file-strings /usr/bin/true --json` → `strings.json`
- `rea inspect-byte-entropy /usr/bin/true --json` → file entropy 1.276 (output not saved separately)
- Supplemental read-only checks: `otool`, `lipo -detailed_info`, `dyld_info`, `nm`, `codesign -d`, `stat`, `mount`, and one execution of `/usr/bin/true` to record exit status and output lengths.

## Limitations and unproven items

- Behaviour was established from the complete disassembly of the only function plus one direct run; the binary was not traced under a debugger or runtime observer.
- Cryptographic signature validity was not verified beyond what `codesign -d` and REA `inspect-signature` report; REA states signature presence and identity, not a trust verdict.
- Resolution of `/usr/lib/libSystem.B.dylib` inside the dyld shared cache was not determined (REA reports `undetermined`; absolute paths outside the analysed root are not followed).
- The 8-byte constant `336.4` in `__const` has no identified purpose; it is unreferenced by the code.
- `arm64e.x1` (cpusubtype 0x8000000c) is labelled "unknown arm64 cpusubtype" by `lipo`; REA's `inspect-signature` did not return metadata for that slice, though `codesign -d -a arm64e.x1` read its signature and CDHash.
