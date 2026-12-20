# REA analysis of /usr/bin/true (macOS 27.2.1 host)

Target SHA-256: `0d7233119152bf4785f3ef148abcab615f4a4ae3ee8b2f1e72eed51c35212db3`
Size: 133,184 bytes. Read-only analysis; nothing was installed or run except invoking the binary once to confirm its exit status.

## What kind of artifact

Mach-O universal (fat) executable, 3 slices, little-endian 64-bit, filetype 2 (MH_EXECUTE), PIE flag set (`0x00200085`).

| Slice | File offset | Size | Slice SHA-256 |
|---|---|---|---|
| x86_64 | 16,384 | 22,592 | `0649feac088d9088ab28b1f01812ed806e2aea6af19e516b31f4dbd36366e808` |
| arm64e | 49,152 | 34,880 | `f996a4d66cecd4ba69d85dbe9de13ad0372a91f77940ee8cf1648c877f95873e` |
| arm64e.x1 | 98,304 | 34,880 | `3bc0e8c3a37b920ca3c593bb407251a50d0f2a95b8fee2fe939122f3715b13e2` |

Build metadata (LC_BUILD_VERSION, arm64e slice): platform MACOS, minimum OS 27.2, SDK 27.2, linker (LD) 27106.0. UUID `DD4BCC2A-4D91-3F27-BA2C-6416CB61707A`.

Identity string in `__TEXT,__const`: `@(#)PROGRAM:true  PROJECT:shell_cmds-336.40.1` — part of Apple's shell_cmds project, version 336.40.1.

Code signature: Mach-O signed, identifier `com.apple.true`, authorities macOS Software Signing → Apple Code Signing CA → Apple Root CA, designated requirement `identifier "com.apple.true" and anchor apple`, hardened runtime not set, no entitlements, no entitlements blob. PIE enabled; no `__RESTRICT` segment; no stack-protector symbol visible (stripped image, so "unknown").

## What it links against

- One LC_LOAD_DYLIB: `/usr/lib/libSystem.B.dylib` (compatibility 1.0.0, current 1359.40.3).
- dyld: `/usr/lib/dyld`.
- Imports: none. No undefined symbols, nothing called from libSystem.
- Exports: only `__mh_execute_header`. Symbol table has a single symbol.

So the file has no runtime dependencies in practice: it links libSystem but does not reference a single symbol from it.

## What it does

`__TEXT,__text` is 8 bytes in the arm64e slices and 16 bytes in the x86_64 slice (from `objdump disassemble_all`):

- arm64e and arm64e.x1:
  - `0x100000368: mov w0, #0x0`
  - `0x10000036c: ret`
- x86_64:
  - `0x100000388: push %rbp; mov %rsp,%rbp; xor %eax,%eax; pop %rbp; ret`

That is the whole program: set the return value to 0 and return. There is no branching, no syscall, no libc call, no parsing of `argv`, no I/O. `__text` is 8 bytes and ends in `ret`, so no code path reaches anything else. The remaining 56 bytes of `__const` hold only the project version string; `__unwind_info` is 88 bytes (one frame).

Observed at runtime (local shell, 1 run each): `/usr/bin/true` exits 0; `/usr/bin/true --version` also exits 0, ignores the argument and prints nothing. This matches the static code: it returns 0 unconditionally and never looks at arguments.

## Method and evidence

- REA CLI 7.2.0 (`/opt/homebrew/bin/rea`). No MCP REA server was registered in this session and no deep analysis provider (Ghidra/Hopper/IDA/Kuna) is configured, so provider-backed tools (`decompile`, `list-procedures`, `read-bytes`) were unavailable; the analysis used REA's provider-free tools.
- `rea inspect-artifact /usr/bin/true --json` → evidence `ev_fcf2e9b921e6682b3f2a364d95fbfa3368394cf2210af731fd1b178a7ee23473`: universal Mach-O graph, 4 nodes (root + 3 slices, per-slice hashes verified), no contradictions.
- `rea inspect-macho /usr/bin/true --json`: load commands, build metadata, dependencies, exports, segments, provenance (lipo, nm, dyld_info, vtool).
- `rea inspect-signature /usr/bin/true --json`: code-signing identity, authorities, designated requirement, hardened runtime.
- `rea inspect-binary-hardening /usr/bin/true --json`: per-slice PIE, stack execution, heap flag, `__RESTRICT`, encryption, stack protector.
- `rea inspect-file-strings /usr/bin/true --json`: strings inventory (version string, signing certificate text, section names).
- `rea inspect-with-objdump /usr/bin/true disassemble_all --json` → evidence `ev_7dcf5cfe6d4301c987c7cd0d01be98aafcff9a85ce6faf64e91592aa30dfa474`: disassembly of all three slices.
- Local read-only cross-checks: `file`, `otool -L`, `codesign -dv`, one execution of the binary for exit code, and byte reads of the `__const` section.

Raw command outputs are in this directory: `artifact.json`, `inspect-macho.json`, `inspect-signature.json`, `inspect-binary-hardening.json`, `inspect-file-strings.json`, `objdump.json`.

## Limits

- `inspect-native-exports` refuses Mach-O (PE/ELF only); exports came from `inspect-macho`.
- Stack-protector status is unknown because the image is stripped.
- `inspect_signature` reportedly covers only the arm64e slice's metadata in detail (`unmapped: true` for the arm64e.x1 slice).
- No runtime tracing (observe-native-calls etc.) was done; the "does nothing" conclusion rests on the complete disassembly of a 2-instruction function plus one exit-code check.
