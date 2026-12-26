# Library names carry their publisher prefix

- Date: 2026-12-25
- Decided by: the owner (2026-12-25 17:56 「3」 and 「采用最范式一致，干净、完整、彻底的方式」,
  「不抱残守缺，追求理想终态」), after the expert committee
  (`records/2026-12-25-skills-committee.md`). At 18:43 the owner chose option 1
  on the open frontmatter question: upstream `SKILL.md` `name:` stays as the
  publisher wrote it.
- Scope: every library package, its directory, its deployed links, and every
  governance key that names a package (`evals/evidence.json` rows and
  candidates, `intent.toml` exceptions and pins, `skills-consistency.json`).

## Decision

1. Two identity layers. A package's stable identity is its source: for git,
   the repository URL plus the subpath inside it; for a local package, its
   source directory. Its name is a display alias derived from that identity.
2. Name rule: `name = <publisher>--<upstream name>`, joined by a double hyphen
   (the owner changed the single-hyphen form at 19:00 CST on 2026-12-25:
   「huggingface-hf-cli 这种方式，无法区分前缀和后缀，换个形式」). Skill name
   character sets allow only lowercase letters, digits and hyphens
   (underscore, dot and other symbols are outside the set), and single hyphens
   occur inside both parts, so `--` is the only separator inside the allowed
   set; neither a publisher nor an upstream name contains `--`, so the split is
   unambiguous. The publisher is the GitHub
   owner in lowercase, with characters outside `[a-z0-9-]` folded to `-` and
   repeated hyphens collapsed. Local sources use a fixed table:

   | Source                                                   | Publisher                                        |
   | -------------------------------------------------------- | ------------------------------------------------ |
   | `~/projects/personal-agent-skills/`                      | `hengyangds`                                     |
   | `~/projects/agentic-workstation-notes/` (`owner-intent`) | `hengyangds`                                     |
   | `~/.local/share/openmontage/`                            | `calesthio` (`github.com/calesthio/OpenMontage`) |
   | `/opt/homebrew/lib/node_modules/rea-agents/`             | `morluto` (`github.com/morluto/rea`)             |

   The rule is idempotent: a name that already starts with `<publisher>--`, or
   equals it, stays. Each side matches `^[a-z0-9]+(-[a-z0-9]+)*$`; the full
   name stays under the Agent Skills spec's 64-character limit (longest
   result: 45). The prefix is never applied twice; on 2026-12-25 20:26 the
   owner said 「hengyangds 的 skills 应该避免循环加前缀的情况」. The consistency
   check reports `doubled_prefix` for a library name with more than one `--`,
   or whose part after `--` starts with `<publisher>-` again. The live
   library had none on 2026-12-25 20:30, and a Manager update of a local
   hengyangds package kept its single prefix.

3. One name everywhere in the library layer: the library name, the library
   directory basename and the basename of every deployed link are the same
   value. Ledger and intent keys use the same name.
4. Upstream `SKILL.md` frontmatter `name:` is not rewritten: it is upstream
   content, `skills update` re-fetches it, and changing it changes the content
   hash and every ledger row bound to it. Harness behaviour under this rule:
   Claude Code keys a skill by its deployed directory name; Codex and Hermes
   key by the frontmatter name (Hermes also accepts the directory name as an
   alias, and lists a skill by its directory name when its frontmatter name is
   ambiguous). Claude Code loaded all 221 `--` directories in this session's
   skill list on 2026-12-25 after the rename.
5. The old-name to new-name map is the dated record
   `records/2026-12-25-library-name-map.json` (226 rows: 221 changed, 5 kept).

## Reason

The library held 226 packages whose names were the upstream names; two
mattpocock packages collided with existing library names (`code-review` with
getsentry's, `prototype` with emilkowalski's), and the Manager neither checks
nor renames (install with a duplicate name only appends `-2`). A name derived
from the publisher cannot collide across publishers. A single library name for
directory and links also retires the 7 cases where library name and directory
differed and the 13 links whose basename differed from the library name.

## Not changed

- Upstream file contents, including the frontmatter `name:`.
- The Manager: no rename command; the migration edits the stopped library
  under a backup (`decisions/2026-12-25-library-rename-migration.md`).
- Environment variables and credentials; the managed harness set.

## Evidence

`records/2026-12-25-skills-committee.md`;
`records/2026-12-25-library-name-map.json`.
