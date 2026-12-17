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

## Sync rules

1. Frontmatter `name` is globally unique in the library; plugin namespaces
   never compete with it.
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
   - opencode: the `permission.skill` allowlist is generated by
     `tools/derive-opencode-allowlist.py` from the `deployed_to: opencode` list
     in the Manager, the skills of the enabled plugins named in
     `tools/skills-consistency.json` (superpowers 15, ponytail 7), and the two
     skills the Hindsight installer writes into `~/.agents/skills`, declared
     there as `opencode_allow_extra`; `"*": "deny"` closes the rest. Run it
     without arguments to see the difference; `--apply` writes the file. Never
     hand-edit the allowlist. opencode matches a skill by its folder name
     (`notion-meeting-intelligence`, not `notion-meeting-prep`). opencode 2.5.1
     (installed 2026-12-14) no longer ships `customize-opencode`, so the
     generator dropped the stale entry on 2026-12-17. Its built-in skills are
     `opencode`, `report` and `browser`, all closed by `"*": "deny"`.
4. `~/.agents/skills` is shared by several harnesses and tools; it is never
   treated as one harness's target.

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

The current snapshot lives in `records/`; the latest is
`records/2026-12-17-stage1.md`. Registry text before this edit (snapshots,
plugin versions, open items, 2026-12-15 to 2026-12-17) is in
`records/standard-registry-history.md`.
