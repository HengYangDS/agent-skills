# `/usr/bin/true` on macOS 27.2.1

**Behavior (static conclusion).** On normal launch, this executable ignores its arguments, writes nothing to stdout or stderr, and exits with status `0` (success). This is the file at `/usr/bin/true`, not a shell built-in. I did not run it.

**Artifact.** REA 7.2.0 found a 133,184-byte universal Mach-O binary with three 64-bit slices. Each Mach header identifies a dynamically linked, position-independent executable (`EXECUTE`, `DYLDLINK`, `PIE`).

**Linkage.** All three slices declare exactly one direct library dependency: `/usr/lib/libSystem.B.dylib` (`LC_LOAD_DYLIB`, current version `1359.40.3`, compatibility `1.0.0`). `/usr/lib/dyld` is the dynamic loader, not a second library. REA marks its symbol import list as non-exhaustive; the dependency count comes from the load commands.

## Why it returns success

REA found one recorded function start per slice. In each case it matches `LC_MAIN` and the beginning of the 8-byte `__text` section. The instructions clear the integer return register and return without testing arguments, calling another function, or issuing a system call.

| Slice        | Entry address | Return sequence                                       |
| ------------ | ------------- | ----------------------------------------------------- |
| `x86_64`     | `0x100000388` | `xorl %eax, %eax; popq %rbp; retq` after frame setup |
| `arm64e`     | `0x100000368` | `mov w0, #0x0; ret`                                   |
| `arm64e.x1`  | `0x100000368` | `mov w0, #0x0; ret`                                   |

## Evidence

Inspected locally on 2026-12-19. SHA-256 before and after inspection: `0d7233119152bf4785f3ef148abcab615f4a4ae3ee8b2f1e72eed51c35212db3`.

- `rea inspect-macho /usr/bin/true`: `ev_0106dde4c405167509d0adf268bc27c31f636c7df9fadfd1f1c1f0b87da6904f`.
- `rea inspect-macho-function-starts /usr/bin/true --architecture <slice>` returned these evidence IDs in table order:
  - `ev_0a968f578c56367a280ecd0484ad163960d5496abad1615003a271dc7dd54ffe`
  - `ev_bb2d4b9ad9de3a793d26ee2b02907dfd1bfde0ad61537c9fc01231425f1e7d79`
  - `ev_373324f62ceec08ac9220e22041fa542d01b1daae92231f186c3acaffac45eea`
- I checked all slices with `otool -arch all` using `-hv`, `-L`, `-l` and `-tvV` separately on `/usr/bin/true`. The disassembly is from `otool`: REA's process check returned `EPERM` before it could launch `objdump`.
