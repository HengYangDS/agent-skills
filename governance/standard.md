# Agent Skill Source and Sync Standard

One invariant: every Skill package carries one source decision, one scope
decision and one channel; deployment to any harness derives from those three,
and acceptance runs on the actual consumer of that harness.

## Classification: two orthogonal axes

Ownership and scope are independent questions.

Vendor built-in Skills exist outside both axes and are excluded from this
classification: they are not library entries, and this workstation neither
adds on top of them nor removes them.

**Ownership** follows the two-state rule of the skills source repository
(`personal-agent-skills/AGENTS.md`): Upstream tracks an authoritative
publisher unchanged; Owned exists only when no upstream serves the need.

**Scope** is declared by the package itself, not inferred from where it was
found. The open Agent Skills specification carries a `compatibility`
frontmatter field for exactly this ("intended product, system packages,
network access"). A package is **portable** when it declares no intended
product; it is **bound to one harness** only when its own declaration names
that product, or its body provably requires facilities that exist only there
(harness-only tools, template variables, hook or plugin contracts). The
judgment is evidenced by the declaration or the exact body reference, never
by the publishing repository's name alone. When evidence is insufficient to
establish a binding judgment, classify as portable and let acceptance
determine harness fit; record the outcome in the registry.

Scope is judged on the installed library copy that the harnesses read, never
on a copy in a source repository; where the two differ, the installed copy is
the evidence. A product named in frontmatter that is not a managed harness
(for example `metadata.openclaw`) does not bind the package to a managed
harness; it is portable for the managed harnesses unless its body requires a
facility only one of them has.

Owned packages are written portable by default (owner's rule of 2026-12-15).
An Owned package may be bound only when the need itself is bound to one
harness; its lineage states that bound need, and it deploys only to that
harness.

## Channels: one per package kind

| Package kind                                                                                                  | Channel                                    | Rule                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| ------------------------------------------------------------------------------------------------------------- | ------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Portable (upstream or owned)                                                                                  | Central library                            | The library is the single distribution path: agent skill directories hold links to it, never copies. Updates flow publisher → library → links.                                                                                                                                                                                                                                                                                                                        |
| Harness-bound upstream                                                                                        | Central library, single-harness deployment | Stays in the library with its publisher source; deploys only to the harness it is bound to.                                                                                                                                                                                                                                                                                                                                                                           |
| Harness-bound owned                                                                                           | Central library, single-harness deployment | Same, with the lineage stating the bound need.                                                                                                                                                                                                                                                                                                                                                                                                                        |
| Publisher ships a cross-harness plugin whose package contains more than Skills (hooks, commands, MCP servers) | Each harness's official plugin channel     | The library does not duplicate its Skills. Every harness that uses it installs the publisher's plugin; versions are kept aligned and recorded in the registry. Where a harness has no plugin for a publisher, its plugin-channel skills are unavailable on that harness; no library entry substitutes for them. A version gap blocks deployment of the later version to the behind harness until alignment is confirmed or the owner accepts the gap in the registry. |
| Publisher distributes the same content as both a plain Skill directory and a plugin on one harness            | Central library                            | The plain directory is the library entry; the same-name plugin wrapper on that harness is a duplicate channel and is disabled there.                                                                                                                                                                                                                                                                                                                                  |
| Agent-vendor built-in Skills                                                                                  | None                                       | Excluded from classification; never added on top of or removed by this workstation.                                                                                                                                                                                                                                                                                                                                                                                   |
| Product-bundled Skill written by the product's own installer (Symphron, Hindsight)                            | The product's installer                    | The installer owns the folders it writes into each harness root (e.g. `~/.claude/skills/<name>`); the library neither duplicates nor deploys them, and the consistency audit accepts the unmanaged finding by that owner (first Symphron/Hindsight entries in `tools/skills-consistency.json`; Symphron accepted 2026-12-25).                                                                                                                                         |
| Product-bundled Skills written by another application's installer (Orca)                                      | The application's installer                | Orca writes `orca-cli`, `orca-computer-use` and `orchestration` under `~/.agents/skills` and links them from `~/.claude/skills`; Orca owns them, the library neither duplicates nor deploys them, and the consistency audit accepts the unmanaged findings by that owner (`unmanaged:claude_code:orca-*` and `unmanaged:claude_code:orchestration` in `tools/skills-consistency.json`).                                                                               |

## Sync rules

1. Each package's library name is globally unique, and is the same value as its
   library directory name and the basename of every deployed link. The name is
   `<publisher>--<upstream name>`, with a double hyphen between the parts (see
   `decisions/2026-12-25-namespace-prefix-identity.md`); a name that already
   carries its publisher's prefix stays, and the prefix is never applied twice
   (the consistency check reports `doubled_prefix`, owner 2026-12-25 20:26
   「hengyangds 的 skills 应该避免循环加前缀的情况」). Upstream `SKILL.md` frontmatter
   `name:` is upstream content and is not rewritten. Plugin namespaces never
   compete with the library name.
2. Deployment state has one source of record: the Manager library database
   and its CLI output (`deployed_to`). The empty database at
   `~/.skills-manager/skills-manager.db` is not it.
3. Each harness's second list is written down with what derives it, which
   command writes it, and when it runs:
   - Claude Code: plugin enable/disable state; Skill links are live per
     session.
   - Codex: the Skill catalog follows the roots automatically; plugin roots
     need a restart.
   - Hermes: `skills.external_dirs` holds only roots outside the library
     (`~/.agents/skills`, `~/.omh/skills`); deployments live as links under
     `~/.hermes/skills`; the curator archives only `created_by: agent`
     packages, and content writes through links write the library — report,
     do not silently keep such edits.
4. `~/.agents/skills` is shared by several harnesses and tools; it is never
   treated as one harness's target.
5. An upstream update enters the library once the package's latest upstream
   change is older than the host's release age
   (`mise settings get minimum_release_age`), the age the owner set for every
   tool update; until then it waits. A local source is not aged here: it is
   the owner's own package, which the age exempts, or one that its installer
   already brought in under the age. After an update, the package's ledger
   rows bind to the new content hash: a pending row stays pending, and a
   judged row returns to pending until a real task passes again at the new
   content.

## Acceptance

A deployment is effective only when, on that harness: the link resolves, the
catalog lists the package, and the body's paths and tool names work there.
Owned and newly ported packages additionally pass one real task on each
harness they target. Changed pairs rehearse withdrawal and restoration.
Library counts are diagnostics, never completion.

When an upstream package fails acceptance on a harness, the finding is
recorded in the registry. A harness-exclusive failure revises the scope to
bound. A host-wide failure makes the package Owned under the existing
two-state rule.

The installed `skill-stack-doctor` Skill is the operational procedure for
executing this standard.

## Registry

The current state is read from its owners (`mise run roster`,
`skills-consistency.py`, `intent.py --evaluate`), not from a record.
`records/` holds dated snapshots; registry text from 2026-12-15 to 2026-12-17
is in `records/standard-registry-history.md`.
